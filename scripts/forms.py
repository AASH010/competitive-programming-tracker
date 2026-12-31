"""Parse Markdown review forms. A blank or untouched answer is None, never 'No'."""
import re

_LINE = re.compile(r"^([A-Z][^?:]*(?:\([^)]*\))?)\s*[?:]\s*(.*)$")
_CHOICES = {"Yes / No", "AC / WA / TLE / RE", "Low / Medium / High"}


def parse(text: str) -> dict[str, str | None]:
    answers: dict[str, str | None] = {}
    for line in text.splitlines():
        match = _LINE.match(line.strip())
        if not match:
            continue
        key, value = match[1].strip(), match[2].strip()
        value = None if not value or value in _CHOICES else value
        if value is not None or key not in answers:
            answers[key] = value
    return answers


def yes_no(value: str | None) -> bool | None:
    return {"yes": True, "no": False}.get((value or "").strip(" .").lower())


def ai_level(answers: dict) -> int | None:
    value = answers.get("AI Usage Level (0-10)")
    if value and value.isdigit() and int(value) <= 10:
        return int(value)
    return 0 if yes_no(answers.get("Did I use AI")) is False else None


def errors(answers: dict) -> list[str]:
    value = answers.get("AI Usage Level (0-10)")
    if value and not (value.isdigit() and int(value) <= 10):
        return [f"AI Usage Level must be 0-10, got {value!r}"]
    return []
