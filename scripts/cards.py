"""Self-contained SVG cards (GitHub strips CSS from Markdown, but shows SVG images)."""
import base64
from html import escape

COLORS = {"Unrated": "#94a3b8", "Newbie": "#9ca3af", "Pupil": "#22c55e", "Specialist": "#14b8a6",
          "Expert": "#3b82f6", "Candidate Master": "#c084fc", "Master": "#fb923c",
          "International Master": "#fb923c"}


def text(x, y, value, size=14, color="#e2e8f0", bold=False, anchor="start"):
    weight = 700 if bold else 400
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(str(value))}</text>')


def rect(x, y, w, h, fill, radius=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>'


def svg(height, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" width="840" '
            f'font-family="Segoe UI, Helvetica, Arial, sans-serif">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e1b4b"/>'
            '<stop offset="1" stop-color="#0f766e"/></linearGradient>'
            '<clipPath id="c"><circle cx="90" cy="90" r="56"/></clipPath></defs>' + body + "</svg>\n")


def banner(title):
    size = min(40, int(1300 / max(len(title), 1)))
    return svg(120, rect(0, 0, 840, 120, "url(#g)", 16) + text(420, 64, title, size, "#ffffff", True, "middle")
               + text(420, 94, "Competitive programming journey", 15, "#99f6e4", anchor="middle"))


def card(summary, info, contests, rank, max_rank, photo=None):
    color = COLORS.get(rank, "#f87171")
    name = " ".join(filter(None, (info.get("firstName"), info.get("lastName"))))
    place = " · ".join(filter(None, (name, info.get("organization"), info.get("country"))))
    left = 170 if photo else 34
    body = rect(0, 0, 840, 470, "#0f172a", 18) + rect(0, 0, 840, 180, "url(#g)", 18)
    if photo:
        data = base64.b64encode(photo).decode()
        body += (f'<image href="data:image/png;base64,{data}" x="34" y="34" width="112" height="112" '
                 'preserveAspectRatio="xMidYMid slice" clip-path="url(#c)"/>'
                 f'<circle cx="90" cy="90" r="58" fill="none" stroke="{color}" stroke-width="4"/>')
    body += (text(left, 78, info["handle"], 32, "#ffffff", True) + text(left, 108, rank, 17, color, True)
             + text(left, 134, place, 13, "#cbd5e1"))
    estimate = summary["estimate"]
    tiles = [("RATING", summary["official"] or "–", rank, color),
             ("MAX RATING", summary["max"] or "–", max_rank, COLORS.get(max_rank, "#f87171")),
             ("SOLVED", summary["solved"], "unique problems", "#34d399"),
             ("CONTESTS", contests, "rated", "#fbbf24"),
             ("ESTIMATE", estimate["value"] or "–", estimate["confidence"].split()[0] + " confidence", "#f472b6")]
    for i, (label, value, note, accent) in enumerate(tiles):
        x = 24 + i * 160
        body += (rect(x, 196, 152, 92, "#1e293b") + rect(x, 196, 152, 4, accent, 2)
                 + text(x + 76, 222, label, 11, "#94a3b8", True, "middle")
                 + text(x + 76, 253, value, 28, accent, True, "middle")
                 + text(x + 76, 275, note, 11, "#94a3b8", anchor="middle"))
    groups = [("Solved by rating", list(summary["by_rating"].items()), "#38bdf8", 24),
              ("Top tags", list(summary["by_tag"].items())[:6], "#a78bfa", 432)]
    for title, rows, accent, x in groups:
        # keep the six largest groups, shown in their original order
        keep = sorted(rows, key=lambda r: -r[1])[:6]
        rows = [r for r in rows if r in keep]
        top = max((n for _, n in rows), default=1)
        body += text(x, 325, title, 16, "#ffffff", True)
        for i, (label, count) in enumerate(rows):
            y = 342 + i * 20
            body += (text(x, y + 9, label[:18], 12, "#cbd5e1") + rect(x + 128, y, 220, 10, "#1e293b", 5)
                     + rect(x + 128, y, round(220 * count / top), 10, accent, 5)
                     + text(x + 384, y + 9, count, 12, anchor="end"))
    return svg(470, body)
