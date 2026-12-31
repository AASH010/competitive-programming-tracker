"""Identify problems from API data and lay out training/ and contests/."""
import re, shutil
from datetime import datetime, timezone
from pathlib import Path

CONTEST_TYPES = {"CONTESTANT", "OUT_OF_COMPETITION", "VIRTUAL"}


def pid(problem: dict) -> str:
    return f"{problem.get('contestId', 'X')}{problem['index']}"


def norm(name: str) -> str:
    return re.sub(r"[^a-z0-9+]", "", name.lower())


def parse_filename(stem: str) -> tuple[str | None, str]:
    """'eslam A Laptops' -> ('A', 'laptops'); 'B. Three Piles-div3' -> ('B', 'threepiles')."""
    stem = re.sub(r"\s*-\s*(div\s*\d|copy|sliding window|dp potintial)\b.*$", "", stem, flags=re.I)
    match = re.match(r"^(?:eslam\s+)?([A-H]\d?)(?:\.|\s)\s*(.+)$", stem)
    return (match[1], norm(match[2])) if match else (None, norm(stem))


def identify(stem: str, solved: dict, catalog: dict) -> tuple[str | None, str]:
    if stem.upper() in solved or stem.upper() in catalog:
        return stem.upper(), "problem id in filename"
    index, name = parse_filename(stem)
    for source, label in ((solved, "name in your submissions"), (catalog, "name in problemset only")):
        hits = [k for k, p in source.items() if norm(p["name"]) == name]
        if len(hits) > 1 and index:
            hits = [k for k in hits if source[k]["index"] == index]
        if len(hits) == 1:
            return hits[0], label
        if hits:
            return None, f"ambiguous: {', '.join(hits)}"
    return None, "no problem with this name"


def summarize(submissions: list[dict]) -> dict:
    """One record per solved problem: first AC, failed attempts before it, mode."""
    records, failed = {}, {}
    for sub in sorted(submissions, key=lambda s: s["creationTimeSeconds"]):
        key, verdict = pid(sub["problem"]), sub.get("verdict")
        if key in records:
            continue
        if verdict != "OK":
            if verdict not in (None, "TESTING", "COMPILATION_ERROR", "SKIPPED"):
                failed.setdefault(key, []).append(verdict)
            continue
        problem, author = sub["problem"], sub.get("author", {})
        gym = problem.get("contestId", 0) >= 100000
        in_contest = author.get("participantType") in CONTEST_TYPES and not gym
        day = datetime.fromtimestamp(sub["creationTimeSeconds"], timezone.utc).date().isoformat()
        records[key] = {
            "id": key, "name": problem["name"], "index": problem["index"],
            "contestId": problem.get("contestId"), "rating": problem.get("rating"),
            "tags": problem.get("tags", []), "date": day, "failed": failed.get(key, []),
            "mode": "contest" if in_contest else "training",
            "minute": sub.get("relativeTimeSeconds", 0) // 60 if in_contest else None,
        }
    return records


def division(name: str) -> str:
    found = sorted(set(re.findall(r"Div\.\s*(\d)", name)))
    label = " + ".join(f"Div. {n}" for n in found)
    if "Educational" in name:
        return f"Educational ({label})" if label else "Educational"
    return label or "Other"


def fill(template: str, record: dict) -> str:
    values = {
        "Problem Name": record["name"], "Platform": "Codeforces",
        "Problem Rating": record["rating"] or "", "Problem Tags": ", ".join(record["tags"]),
        "Date": record["date"], "Number of Attempts": len(record["failed"]) + 1,
    }
    for key, value in values.items():
        template = re.sub(rf"^{key}:.*$", lambda _: f"{key}: {value}  ", template, count=1, flags=re.M)
    return re.sub(r"^Verdict:.*$", "Verdict: AC  ", template, count=1, flags=re.M)


def folder_for(root: Path, record: dict, contests: dict) -> Path:
    if record["mode"] == "contest":
        name = contests.get(str(record["contestId"]), "")
        return root / "contests" / division(name) / str(record["contestId"]) / record["index"]
    return root / "training" / str(record["rating"] or "unrated") / record["id"]


def layout(root: Path, records: dict, contests: dict) -> None:
    """Create missing folders and forms. Existing answers are never rewritten."""
    templates = {n: (root / f"templates/{n}_TEMPLATE.md").read_text("utf-8") for n in ("TRAINING", "CONTEST")}
    for key, record in records.items():
        folder = folder_for(root, record, contests)
        if record["mode"] == "training":
            # A rating published later moves the folder, keeping its contents.
            for old in root.glob(f"training/*/{key}"):
                if old != folder and not folder.exists():
                    folder.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(old, folder)
        folder.mkdir(parents=True, exist_ok=True)
        if record["mode"] == "training":
            review, text = folder / "review.md", fill(templates["TRAINING"], record)
        else:
            review, text = folder.parent / "review.md", templates["CONTEST"]
            title = contests.get(str(record["contestId"]), "")
            text = text.replace("Contest Name:", f"Contest Name: {title}", 1)
            text = text.replace("Contest ID:", f"Contest ID: {record['contestId']}", 1)
        if not review.exists():
            review.write_text(text, "utf-8")
        record["path"] = folder.relative_to(root).as_posix()


def import_inbox(root: Path, records: dict, catalog: dict, overrides: dict) -> list[dict]:
    """Copy inbox solutions next to their reviews. Originals stay untouched."""
    unresolved = []
    for file in sorted((root / "inbox").rglob("*.py")):
        rel = file.relative_to(root / "inbox").as_posix()
        code = file.read_bytes()
        if not code.strip():
            unresolved.append({"file": rel, "reason": "empty file"})
            continue
        key, how = (overrides[rel], "manual override") if rel in overrides else identify(file.stem, records, catalog)
        if key not in records:
            reason = how if key is None else f"{key}: no accepted submission on this account"
            unresolved.append({"file": rel, "reason": reason})
            continue
        folder = root / records[key]["path"]
        copies = list(folder.glob("solution*.py"))
        if all(c.read_bytes() != code for c in copies):
            name = f"solution_{len(copies) + 1}.py" if copies else "solution.py"
            (folder / name).write_bytes(code)
        records[key]["identified_by"] = how
    return unresolved
