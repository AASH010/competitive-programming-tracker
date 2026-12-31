"""Minimal client for the official Codeforces API (max 1 request per 2 s)."""
import json, time, urllib.error, urllib.parse, urllib.request


class ApiError(RuntimeError):
    pass


class Codeforces:
    def __init__(self) -> None:
        self._last = 0.0

    def get(self, method: str, **params):
        url = f"https://codeforces.com/api/{method}?{urllib.parse.urlencode(params)}"
        error = ""
        for attempt in range(4):
            time.sleep(max(0, self._last + 2.1 - time.time()) + attempt * 5)
            self._last = time.time()
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "cp-tracker"})
                with urllib.request.urlopen(req, timeout=60) as res:
                    data = json.load(res)
                if data.get("status") == "OK":
                    return data["result"]
                error = data.get("comment", "unknown API error")
            except (urllib.error.URLError, TimeoutError, ValueError) as exc:
                error = str(exc)
        raise ApiError(f"{method} failed: {error}")
