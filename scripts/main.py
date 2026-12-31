"""Entry point: fetch, organize, analyse, write reports."""
import json, logging, os, re, sys
from datetime import date
from pathlib import Path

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

    (root / "PROFILE.md").write_text(report.profile(summary, info, submissions, history), "utf-8")
    (root / "DIAGNOSIS.md").write_text(
        report.diagnosis(summary, records, reviews, contest_reviews, history, findings), "utf-8")
    title = os.environ.get("GITHUB_REPOSITORY", "").split("/")[-1] or "Competitive Programming Tracker"
    assets = root / "assets"
    assets.mkdir(exist_ok=True)
    photo = assets / "profile.png"
    (assets / "banner.svg").write_text(cards.banner(title), "utf-8")
    (assets / "card.svg").write_text(cards.card(
        summary, info, len(history), report.rank(summary["official"]), report.rank(summary["max"]),
        photo.read_bytes() if photo.exists() else None), "utf-8")
    readme = root / "README.md"
    block = (f"<!--CF:START-->\n![{title}](assets/banner.svg)\n\n"
             f"[![Codeforces profile](assets/card.svg)](https://codeforces.com/profile/{info['handle']})\n<!--CF:END-->")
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
