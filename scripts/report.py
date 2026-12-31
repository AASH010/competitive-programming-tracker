"""Deterministic statistics, diagnosis, rating estimate and Markdown reports."""
from collections import Counter
from statistics import mean, median

from forms import ai_level, yes_no

BONUSES = [500, 350, 250, 150, 100, 50]  # new-account display offsets (codeforces.com/blog/entry/77890)
RANKS = [(1200, "Newbie"), (1400, "Pupil"), (1600, "Specialist"), (1900, "Expert"),
         (2100, "Candidate Master"), (2300, "Master"), (2400, "International Master"),
         (2600, "Grandmaster"), (3000, "International Grandmaster"), (9999, "Legendary Grandmaster")]
SKILLS = {
    "Observation": "Did I identify the important observations",
    "Own main idea": "Did I come up with the main idea myself",
    "Algorithm understanding": "Can I explain why the algorithm works",
    "Proof": "Can I prove the correctness of my solution",
    "Implementation": "Can I implement the solution again from scratch",
    "Debugging": "Did I debug my mistakes myself",
    "Edge cases": "Did I consider all important edge cases",
    "Complexity": "Did I understand why my solution is efficient enough",
    "Pattern recognition": "Can I recognize the same pattern in another problem",
}


def rank(rating: int | None) -> str:
    """Computed from the number: Codeforces lets users restyle titles around New Year."""
    return "Unrated" if rating is None else next(name for top, name in RANKS if rating < top)


def table(head: list[str], rows: list) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) if rows else "_No data yet._"


def estimate(official: int | None, contests: int, independent: list[int]) -> dict:
    """See README, 'Estimated rating'. Returns value None without evidence."""
    contest = official + sum(BONUSES[contests:]) if official is not None and contests else None
    training = median(sorted(independent)[-10:]) - 100 if len(independent) >= 5 else None
    if contest is not None and training is not None:
        weight = min(0.85, max(0.5, contests / 8))
        value = weight * contest + (1 - weight) * training
    else:
        value = contest if contest is not None else training
    strong = contests >= 6 and len(independent) >= 20
    medium = contests >= 3 and len(independent) >= 10
    confidence, spread = ("High", 100) if strong else ("Medium", 200) if medium else ("Low (preliminary)", 300)
    value = None if value is None else int(round(value / 50) * 50)
    return {"value": value, "range": None if value is None else [value - spread, value + spread],
            "confidence": confidence, "contest_signal": contest, "training_signal": training,
            "contests": contests, "independent_reviewed": len(independent)}


def tag_level(items: list, known: dict, overall: float) -> str:
    """known: problem id -> AI level, for reviewed problems only."""
    if len(items) < 5:
        return "not enough data"
    fails = mean(len(r["failed"]) for r in items)
    levels = [known[r["id"]] for r in items if r["id"] in known]
    share = levels.count(0) / len(levels) if len(levels) >= 3 else None
    if fails >= 1.5 or (share is not None and share < .4):
        return "weak"
    hardest = max((r["rating"] or 0 for r in items if known.get(r["id"]) == 0), default=0)
    if share is not None and share >= .7 and fails <= .7 and hardest >= overall + 200:
        return "strong"
    return "developing" if share is not None else "needs reviews"


def analyse(records: dict, reviews: dict, info: dict, history: list) -> dict:
    solved = list(records.values())
    levels = {k: ai_level(a) for k, a in reviews.items() if k in records}
    levels = {k: v for k, v in levels.items() if v is not None}
    independent = [records[k]["rating"] for k, v in levels.items() if v == 0 and records[k]["rating"]]
    return {
        "official": info.get("rating"), "max": info.get("maxRating"), "solved": len(solved),
        "by_rating": dict(sorted(Counter(str(r["rating"] or "unrated") for r in solved).items(),
                                 key=lambda x: int(x[0]) if x[0].isdigit() else 9999)),
        "by_tag": dict(Counter(t for r in solved for t in r["tags"]).most_common()),
        "reviewed": len(levels),
        "ai": {"independent": sum(v == 0 for v in levels.values()),
               "hints": sum(1 <= v <= 3 for v in levels.values()),
               "substantial": sum(v >= 4 for v in levels.values())},
        "estimate": estimate(info.get("rating"), len(history), independent),
    }


def diagnosis(summary: dict, records: dict, reviews: dict, contests: dict, history: list, findings: list) -> str:
    est, ai = summary["estimate"], summary["ai"]
    out = ["# Diagnosis", "", "## Estimated skill rating (not official)"]
    if est["value"] is None:
        out.append("Not enough evidence yet.")
    else:
        gap = f"{est['value'] - summary['official']:+d}" if summary["official"] is not None else "n/a"
        out += [f"**{est['value']}** (range {est['range'][0]}–{est['range'][1]}), confidence: **{est['confidence']}**.",
                f"Official: {summary['official']}. Difference: {gap}.",
                f"- Contest signal: {est['contest_signal']} from {est['contests']} rated contests.",
                f"- Training signal: {est['training_signal']} from {est['independent_reviewed']} reviewed independent solves (needs 5)."]
    out += ["", "## AI dependency", f"Reviewed: {summary['reviewed']}/{summary['solved']}. "
            f"Independent: {ai['independent']}, hints: {ai['hints']}, substantial help: {ai['substantial']}."]
    rows = []
    for skill, question in SKILLS.items():
        answers = [b for a in reviews.values() if (b := yes_no(a.get(question))) is not None]
        rate = sum(answers) / len(answers) if answers else 0
        verdict = "insufficient evidence" if len(answers) < 5 else "strength" if rate >= .8 else "weakness" if rate < .6 else "developing"
        rows.append((skill, len(answers), f"{rate:.0%}" if answers else "–", verdict))
    out += ["", "## Skills (from your review forms)", table(["Skill", "Answers", "Yes", "Verdict"], rows)]
    wrong = Counter(v for r in records.values() for v in r["failed"])
    out += ["", "## Attempts (from submissions)", table(["Failed verdict before AC", "Count"], wrong.most_common())]
    rows = []
    known = {k: v for k, a in reviews.items() if (v := ai_level(a)) is not None}
    overall = median([r["rating"] for r in records.values() if r["rating"]] or [0])
    for tag, count in summary["by_tag"].items():
        items = [r for r in records.values() if tag in r["tags"]]
        levels = [known[r["id"]] for r in items if r["id"] in known]
        rows.append((tag, tag_level(items, known, overall), count, max((r["rating"] or 0 for r in items), default=0),
                     f"{mean(len(r['failed']) for r in items):.1f}",
                     f"{levels.count(0)}/{len(levels)}" if levels else "–"))
    out += ["", "## Tags", table(["Tag", "Level", "Solved", "Hardest", "Avg fails", "Independent"], rows),
            "", "Weak: 1.5+ average fails, or under 40% independent. Strong: 70%+ independent, "
            "0.7 fails or fewer, and an independent solve 200+ above your median rating. "
            "Both need 5+ solves; independence needs 3+ reviews."]
    minutes = [r["minute"] for r in records.values() if r["mode"] == "contest"]
    out += ["", "## Contests", f"Solved during contests (incl. virtual): {len(minutes)}."
            + (f" Median solve time: minute {median(minutes):.0f}." if minutes else ""),
            table(["Contest", "Rank", "Old", "New"],
                  [(c["contestName"], c["rank"], c["oldRating"], c["newRating"]) for c in history[-10:]])]
    filled = [(k, a) for k, a in contests.items() if any(a.get(q) for q in ("Overall Performance", "Weakest Aspect"))]
    out += [f"- {k}: weakest: {a.get('Weakest Aspect') or '–'}; lesson: {a.get('Most Important Lesson') or '–'}" for k, a in filled]
    out += ["", "## Code findings (inferred from source only)"] + ([f"- {f}" for f in findings] or ["- None."])
    out += ["", "## Not yet established", "How you reason, and whether AI was used, cannot be known from code. Fill in `review.md` files."]
    return "\n".join(out) + "\n"


def stats_block(summary: dict, handle: str) -> str:
    est = summary["estimate"]
    return table(["Codeforces", f"[{handle}](https://codeforces.com/profile/{handle})"], [
        ("Official rating", f"{summary['official'] or 'Unrated'} ({rank(summary['official'])})"),
        ("Max rating", f"{summary['max'] or '–'} ({rank(summary['max'])})"),
        ("Unique problems solved", summary["solved"]),
        ("Estimated skill", f"{est['value'] or '–'} · {est['confidence']}"),
    ])


def chart(title: str, labels: list, values: list) -> str:
    if not values:
        return ""
    axis = ", ".join(f'"{x}"' for x in labels)
    return (f'\n```mermaid\nxychart-beta\n  title "{title}"\n  x-axis [{axis}]\n'
            f"  bar [{', '.join(map(str, values))}]\n```\n")


def profile(summary: dict, info: dict, submissions: list, history: list) -> str:
    name = " ".join(filter(None, (info.get("firstName"), info.get("lastName"))))
    accepted = sum(s.get("verdict") == "OK" for s in submissions)
    out = ["# Profile", "", '<img src="assets/profile.png" width="180" alt="profile">', "",
           stats_block(summary, info["handle"]), "",
           table(["Field", "Value"], [("Name", name or "–"), ("Organization", info.get("organization") or "–"),
                 ("Contribution", info.get("contribution", "–")), ("Total submissions", len(submissions)),
                 ("Accepted submissions", accepted), ("Rated contests", len(history))]),
           "", "## Solved by rating", table(["Rating", "Solved"], list(summary["by_rating"].items())),
           chart("Solved by rating", list(summary["by_rating"]), list(summary["by_rating"].values())),
           chart("Rating after each contest", list(range(1, len(history) + 1)), [c["newRating"] for c in history]),
           "## Solved by tag", table(["Tag", "Solved"], list(summary["by_tag"].items()))]
    return "\n".join(out) + "\n"
