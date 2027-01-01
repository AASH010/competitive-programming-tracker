"""Dark 'one fact per panel' SVG cards built from submission data."""
import base64
from collections import Counter
from datetime import datetime, timezone
from html import escape

BG, PANEL, INK, MUTED, DIM = "#19191b", "#222529", "#f4f4f5", "#9ca3af", "#3a3a3e"
GREEN, TEAL, ORANGE, PURPLE, RED, GREY = "#3ccb6c", "#03bdb2", "#f59f1a", "#9775e0", "#c93f3f", "#8c8c8c"
MONO = "DejaVu Sans Mono, Consolas, monospace"
SHORT = {"WRONG_ANSWER": ("WA", RED), "TIME_LIMIT_EXCEEDED": ("TL", ORANGE),
         "RUNTIME_ERROR": ("RE", PURPLE), "MEMORY_LIMIT_EXCEEDED": ("ML", "#3b82f6")}
LEVELS = {"strong": GREEN, "developing": TEAL, "weak": RED, "needs reviews": ORANGE}


def colour(rating):
    for top, value in ((1200, GREY), (1400, "#00c800"), (1600, TEAL), (1900, "#3b82f6"),
                       (2100, "#c084fc"), (2400, ORANGE)):
        if (rating or 0) < top:
            return value
    return RED


def t(x, y, value, size=14, fill=INK, bold=False, anchor="start", mono=False):
    font = f' font-family="{MONO}"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
            f' font-weight="{700 if bold else 400}"{font}>{escape(str(value))}</text>')


def r(x, y, w, h, fill, radius=6, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def panel(height, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 {height}" width="480" '
            'font-family="DejaVu Sans, Verdana, sans-serif">' + r(0, 0, 480, height, BG, 16)
            + r(24, 22, 28, 4, TEAL, 2) + t(460, 29, label, 11, MUTED, anchor="end", mono=True)
            + body + "</svg>\n")


def build(summary, info, records, submissions, history, reviews, tags, title, zone, rank, photo):
    """Return {file name: svg}."""
    first = {}
    for s in sorted(submissions, key=lambda s: s["creationTimeSeconds"]):
        key = f"{s['problem'].get('contestId', 'X')}{s['problem']['index']}"
        if s.get("verdict") == "OK" and key in records:
            first.setdefault(key, s["creationTimeSeconds"])
    local = lambda sec: datetime.fromtimestamp(sec, zone)
    solved = [records[k] for k in sorted(first, key=first.get)]
    days = {local(s["creationTimeSeconds"]).date() for s in submissions}
    months = Counter((local(first[x["id"]]).year, local(first[x["id"]]).month, x["mode"]) for x in solved)
    live = sum(x["mode"] == "contest" for x in solved)
    handle, official, out = info["handle"], summary["official"], {}
    end = local(max(first.values())) if first else datetime.now(timezone.utc)
    window = [divmod(end.year * 12 + end.month - 1 - i, 12) for i in range(11, -1, -1)]
    window = [(y, m + 1) for y, m in window]

    def terminal(y):
        body = r(24, y, 432, 220, "#0b0b0d", 6, "#444") + t(40, y + 26, f"{handle} · all time", 11, MUTED, mono=True)
        body += r(40, y + 40, 400, 5, GREEN, 0)
        for i, (k, v) in enumerate((("Verdict", "Accepted"), ("Solved", f"{len(solved)} problems"),
                                    ("Time", f"{len(days)} active days"), ("Memory", f"{len(submissions)} submissions"))):
            body += t(40, y + 74 + i * 26, k, 13, mono=True)
            body += t(440, y + 74 + i * 26, v, 14, GREEN if i == 0 else INK, True, "end", True)
        for i, (yy, mm) in enumerate(window[-3:]):
            body += t(40, y + 180 + i * 17, datetime(yy, mm, 1).strftime("%B"), 11, MUTED, mono=True)
            body += t(440, y + 180 + i * 17, f"+{months[yy, mm, 'training'] + months[yy, mm, 'contest']}", 11, MUTED,
                      anchor="end", mono=True)
        return body

    size = min(34, int(700 / max(len(title), 1)))
    out["title"] = panel(360, "tracker", t(24, 82, title, size, INK, True)
                         + t(24, 112, "Every submission leaves a trace.", 15, MUTED) + terminal(122))
    head = t(124, 82, handle, 22, INK, True) + t(124, 108, rank, 14, colour(official))
    if photo:
        head += (f'<image x="24" y="52" width="86" height="86" href="data:image/png;base64,'
                 f'{base64.b64encode(photo).decode()}"/>')
    out["hero"] = panel(402, "profile", head + terminal(160))

    body = t(24, 66, "You solved", 20) + t(20, 172, len(solved), 108, INK, True)
    body += (r(320, 106, 14, 14, DIM, 3) + t(342, 118, f"{len(solved) - live} practice", 13)
             + r(320, 134, 14, 14, GREY, 3) + t(342, 146, f"{live} in contest", 13))
    top = max([months[y, m, 'training'] + months[y, m, 'contest'] for y, m in window] + [1])
    step = min(9, 190 / top)
    for i, (y, m) in enumerate(window):
        x, contest = 26 + i * 36, months[y, m, "contest"]
        total = contest + months[y, m, "training"]
        body += r(x, 392, 30, 3, DIM, 1) + t(x + 15, 412, "JFMAMJJASOND"[m - 1], 11, MUTED, anchor="middle")
        body += "".join(r(x, 388 - (j + 1) * step, 30, step - 1.5, GREY if j < contest else DIM, 1.5) for j in range(total))
        if total:
            body += t(x + 15, 382 - total * step, total, 11, INK, anchor="middle")
    out["solved"] = panel(430, "by month", body)

    rated = Counter(x["rating"] for x in solved if x["rating"])
    if rated:
        best = max((x for x in solved if x["rating"]), key=lambda x: x["rating"])
        body = t(24, 72, "Your hardest solve.", 28) + r(24, 94, 432, 128, PANEL, 8)
        body += t(40, 118, best["id"], 12, MUTED) + t(440, 118, "Accepted", 12, GREEN, True, "end")
        body += t(240, 156, f"{best['index']}. {best['name']}"[:34], 22, INK, True, "middle")
        body += t(40, 206, ", ".join(best["tags"][:3]), 11, MUTED)
        body += r(372, 184, 68, 28, colour(best["rating"]), 4) + t(406, 203, f"*{best['rating']}", 14, INK, True, "middle")
        levels = sorted(rated)
        width = 432 / len(levels)
        for i, level in enumerate(levels):
            x, h = 24 + i * width, 140 * rated[level] / max(rated.values())
            body += r(x + 2, 390 - h, width - 4, h, colour(level), 2)
            body += t(x + width / 2, 384 - h, rated[level], 10, MUTED, anchor="middle")
            body += t(x + width / 2, 408, level, 9, MUTED, anchor="middle")
        out["hardest"] = panel(428, "difficulty", body)

    if solved:
        by_day = {}
        for x in solved:
            by_day.setdefault(local(first[x["id"]]).date(), []).append(x)
        day, items = max(by_day.items(), key=lambda kv: (len(kv[1]), kv[0]))
        body = (t(24, 66, "Your best day", 18, MUTED) + t(24, 106, f"{day:%B} {day.day}", 34)
                + t(20, 184, len(items), 76, INK, True) + t(130, 184, "problem" if len(items) == 1 else "problems", 30))
        for i, x in enumerate(items[:6]):
            y = 208 + i * 46
            body += r(24, y, 432, 1, DIM, 0) + t(24, y + 27, f"{local(first[x['id']]):%H:%M}", 12, MUTED)
            body += t(86, y + 22, x["name"][:30], 15) + t(86, y + 38, f"{x['id']} · tries: {len(x['failed']) + 1}", 10, MUTED)
            body += t(456, y + 29, x["rating"] or "–", 18, colour(x["rating"]), True, "end")
        out["bestday"] = panel(220 + 46 * min(len(items), 6), "best day", body)

        hard = max(solved, key=lambda x: len(x["failed"]))
        verdicts = (hard["failed"] + ["OK"])[-10:]
        body = t(24, 78, "Finally", 30) + t(160, 78, "Accepted", 30, GREEN, True)
        body += t(20, 188, len(hard["failed"]) + 1, 100, INK, True) + t(160, 150, "tries on", 28)
        body += t(160, 184, hard["name"][:20], 22, MUTED)
        width = 432 / len(verdicts)
        for i, v in enumerate(verdicts):
            name, fill = ("OK", GREEN) if v == "OK" else SHORT.get(v, ("X", GREY))
            x = 24 + i * width
            body += r(x + 2, 212 if v == "OK" else 226, width - 4, 130 if v == "OK" else 116, fill, 4)
            body += t(x + width / 2, 250, name, 13, INK, True, "middle")
        usual = sum(len(x["failed"]) + 1 for x in solved) / len(solved)
        body += t(24, 376, f"You usually need {usual:.1f} tries.", 14, MUTED)
        out["fight"] = panel(398, "hardest fight", body)

        run, longest = [], []
        for x in solved:
            run = [] if x["failed"] else run + [x]
            longest = max(longest, run, key=len)
        body = t(24, 66, "Solved on the first try", 19) + t(20, 172, len(longest), 100, INK, True)
        body += t(160, 170, "in a row", 28)
        for i, x in enumerate(longest[-16:]):
            bx, by = 24 + (i % 4) * 110, 196 + (i // 4) * 66
            body += r(bx, by, 102, 58, "none", 4, GREY) + t(bx + 51, by + 27, x["id"], 15, INK, True, "middle")
            body += t(bx + 51, by + 45, x["rating"] or "–", 11, MUTED, anchor="middle")
        out["streak"] = panel(212 + 66 * max(1, (min(len(longest), 16) + 3) // 4), "streak", body)

    body = t(24, 66, "Rated rounds", 19, MUTED) + t(20, 172, len(history), 100, INK, True)
    if history:
        values = [c["newRating"] for c in history]
        low, span = min(values), max(max(values) - min(values), 1)
        points = [(40 + i * 400 / max(len(values) - 1, 1), 360 - (v - low) / span * 150) for i, v in enumerate(values)]
        body += f'<polyline fill="none" stroke="{GREY}" stroke-width="5" points="' + " ".join(
            f"{x:.0f},{y:.0f}" for x, y in points) + '"/>'
        body += "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{GREY}"/>' for x, y in points)
        body += t(40, 388, values[0], 15, MUTED, True) + t(440, points[-1][1] - 16, values[-1], 17, INK, True, "end")
    out["rating"] = panel(408, "contests", body)

    est, ai = summary["estimate"], summary["ai"]
    body = t(24, 66, "Estimated skill", 19, MUTED) + t(20, 164, est["value"] or "–", 92, colour(est["value"]), True)
    spread = f"range {est['range'][0]}–{est['range'][1]}" if est["range"] else "not enough evidence"
    body += t(24, 194, f"{spread} · {est['confidence']} confidence", 13, MUTED)
    body += t(24, 228, f"Reviewed {summary['reviewed']} of {summary['solved']}", 15, INK, True)
    for i, (k, label, fill) in enumerate((("independent", "on your own", GREEN), ("hints", "small hints", ORANGE),
                                          ("substantial", "heavy AI help", RED))):
        body += r(24, 244 + i * 28, 14, 14, fill, 3) + t(48, 256 + i * 28, label, 13) + t(456, 256 + i * 28, ai[k], 15, fill, True, "end")
    out["estimate"] = panel(332, "diagnosis", body)

    body = t(24, 72, "Your tags.", 28)
    for i, (tag, level, count) in enumerate(tags[:10]):
        y, fill = 96 + i * 40, LEVELS.get(level, DIM)
        body += r(24, y, 432, 34, PANEL) + r(24, y, 5, 34, fill, 2) + t(42, y + 22, tag[:24], 13)
        body += t(292, y + 22, count, 13, INK, True, "end") + t(444, y + 22, level, 11, fill if fill != DIM else MUTED, True, "end")
    out["tags"] = panel(108 + 40 * max(1, len(tags[:10])), "by tag", body)
    return {f"{k}.svg": v for k, v in out.items()}
