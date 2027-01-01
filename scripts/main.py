"""Entry point: fetch, organize, analyse, write reports."""
import json, logging, os, re, sys
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import timezone

import cards, forms, organize, report
from codeforces import ApiError, Codeforces

ROOT = Path(__file__).resolve().parent.parent
log = logging.getLogger("cp-tracker")


def load(path: Path, default):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def save(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", "utf-8")


def code_findings(root: Path) -> list[str]:
    found = []
    for file in sorted((root / "inbox").rglob("*.py")):
        source, rel = file.read_text("utf-8", errors="replace"), file.relative_to(root).as_posix()
        if not source.strip():
            found.append(f"`{rel}` is empty.")
            continue
        try:
            compile(source, rel, "exec")
        except SyntaxError as exc:
            found.append(f"`{rel}` does not compile (line {exc.lineno}): unfinished or broken.")
    return found


def images(*names: str) -> str:
    return "\n".join(f'<p align="center"><img src="assets/{n}.svg" width="480" alt="{n}"></p>'
                     for n in names)


def page(root: Path, name: str, names: list[str], details: str) -> None:
    shown = [n for n in names if (root / "assets" / f"{n}.svg").exists()]
    text = f"{images(*shown)}\n\n<details>\n<summary>Full data</summary>\n\n{details}\n</details>\n"
    (root / name).write_text(text, "utf-8")


def run(root: Path, api) -> None:
    handle = load(root / "config.json", {})["handle"]
    data = root / "data"
    # Fetch everything first, so an API failure leaves the repository unchanged.
    info = api.get("user.info", handles=handle)[0]
    submissions = api.get("user.status", handle=handle)
    history = api.get("user.rating", handle=handle)
    records = organize.summarize(submissions)

    contests = load(data / "contests.json", {})
    wanted = {str(r["contestId"]) for r in records.values() if r["mode"] == "contest"}
    if wanted - contests.keys():
        names = {str(c["id"]): c["name"] for c in api.get("contest.list", gym="false")}
        contests.update({i: names.get(i, "") for i in wanted})

    overrides = load(data / "overrides.json", {})
    catalog = {}
    files = (root / "inbox").rglob("*.py")
    if any(f.read_bytes().strip() and organize.identify(f.stem, records, {})[0] is None for f in files):
        catalog = {organize.pid(p): p for p in api.get("problemset.problems")["problems"]}

    organize.layout(root, records, contests)
    unresolved = organize.import_inbox(root, records, catalog, overrides)

    reviews, contest_reviews, findings = {}, {}, code_findings(root)
    for key, record in records.items():
        folder = root / record["path"]
        if record["mode"] == "training":
            reviews[key] = forms.parse((folder / "review.md").read_text("utf-8"))
            findings += [f"`{record['path']}/review.md`: {e}" for e in forms.errors(reviews[key])]
        else:
            text = (folder.parent / "review.md").read_text("utf-8")
            contest_reviews[str(record["contestId"])] = forms.parse(text)

    summary = report.analyse(records, reviews, info, history)
    save(data / "profile.json", {k: v for k, v in info.items() if k not in ("lastOnlineTimeSeconds", "friendOfCount")})
    save(data / "problems.json", records)
    save(data / "contests.json", contests)
    save(data / "rating_history.json", history)
    save(data / "unresolved.json", unresolved)

    # Append-only snapshots: on change, or monthly (which also keeps the repo active).
    path = data / "progress_history.json"
    snapshots = load(path, [])
    last = snapshots[-1] if snapshots else None
    if not last or last["summary"] != summary or (date.today() - date.fromisoformat(last["date"])).days >= 30:
        save(path, snapshots + [{"date": date.today().isoformat(), "summary": summary}])

    try:
        zone = ZoneInfo(load(root / "config.json", {}).get("timezone", "Africa/Cairo"))
    except Exception:  # Windows without tzdata
        zone = timezone.utc
    title = os.environ.get("GITHUB_REPOSITORY", "").split("/")[-1] or "competitive-programming-tracker"
    known = {k: v for k, a in reviews.items() if (v := forms.ai_level(a)) is not None}
    ratings = sorted(r["rating"] for r in records.values() if r["rating"])
    overall = ratings[len(ratings) // 2] if ratings else 0
    tags = [(tag, report.tag_level([r for r in records.values() if tag in r["tags"]], known, overall), n)
            for tag, n in summary["by_tag"].items()]
    assets = root / "assets"
    assets.mkdir(exist_ok=True)
    photo = assets / "profile.png"
    for old in ("banner.svg", "card.svg"):
        (assets / old).unlink(missing_ok=True)
    for name, svg in cards.build(summary, info, records, submissions, history, reviews, tags, title, zone,
                                 report.rank(summary["official"]),
                                 photo.read_bytes() if photo.exists() else None).items():
        (assets / name).write_text(svg, "utf-8")

    page(root, "PROFILE.md", ["hero", "solved", "hardest", "bestday", "fight", "streak", "rating"],
         report.profile(summary, info, submissions, history))
    page(root, "DIAGNOSIS.md", ["estimate", "tags", "fight"],
         report.diagnosis(summary, records, reviews, contest_reviews, history, findings))
    readme = root / "README.md"
    block = (f"<!--CF:START-->\n{images('title', 'solved', 'hardest')}\n"
             f'<p align="center"><a href="https://codeforces.com/profile/{info["handle"]}">Codeforces profile</a></p>\n'
             "<!--CF:END-->")
    readme.write_text(re.sub(r"<!--CF:START-->.*?<!--CF:END-->", lambda _: block,
                             readme.read_text("utf-8"), flags=re.S), "utf-8")
    log.info("solved=%d reviewed=%d unresolved=%d", summary["solved"], summary["reviewed"], len(unresolved))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        run(ROOT, Codeforces())
    except ApiError as exc:
        log.error("%s", exc)
        sys.exit(1)
