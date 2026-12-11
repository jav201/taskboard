"""Compute the date examples quoted in incB2/01-requirements.md (stdlib only).

The grammar is the verdicted prototype engine's date words (ruling R-E3-1):
`prototypes/ux_revamp/engine.py::_read_date`. This file restates that rule; when the
prototype is present it also runs the engine on every example and reports agreement.
"""
import calendar, json, re, sys
from datetime import date, timedelta
from pathlib import Path

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december")
LIMIT = 366 * 20

def read(text, today):
    """A date, None for empty, or 'REFUSED'."""
    w = " ".join(text.lower().split())
    if not w:
        return None
    if any(not (" " <= ch <= "~") for ch in w):
        return "REFUSED"
    found = None
    try:
        if w == "today":
            found = today
        elif w == "tomorrow":
            found = today + timedelta(1)
        elif w == "eom":
            found = date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])
        elif m := re.fullmatch(r"\+([0-9]{1,4})([dw])", w):
            found = today + timedelta(days=int(m[1]) * (7 if m[2] == "w" else 1))
        elif re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", w):
            found = date.fromisoformat(w)
        else:
            for i, name in enumerate(WEEKDAYS):
                if w in (name, name[:3]):
                    return today + timedelta(days=(i - today.weekday()) % 7 or 7)
            m = re.fullmatch(r"([a-z]+) ([0-9]{1,2})", w)
            if m:
                mw, d = m[1], int(m[2])
            elif m := re.fullmatch(r"([0-9]{1,2}) ([a-z]+)", w):
                mw, d = m[2], int(m[1])
            else:
                return "REFUSED"
            for i, name in enumerate(MONTHS):
                if mw in (name, name[:3]):
                    year = today.year + ((i + 1, d) < (today.month, today.day))
                    found = date(year, i + 1, d)
                    break
            else:
                return "REFUSED"
    except (ValueError, OverflowError):
        return "REFUSED"
    if found is None or abs((found - today).days) > LIMIT:
        return "REFUSED"
    return found

CASES = {
    "2026-12-09": ["2026-01-31", "2028-02-29", "today", "tomorrow", "fri", "friday", "wed", "MON",
                   "+3d", "+1000d", "+9999d", "+999w", "+1046w", "+2w", "+1W",
                   "jan 11", "11 jan", "January 11", "Jan  11", "dec 9", "dec 1", "feb 29", "eom",
                   "", "   ", "  FRI ", "Eom",
                   "junk", "+3", "-3d", "2026-1-31", "jan", "+10000d", "next fri", "sept 3",
                   "2026-02-30", "feb 30", "apr 31", "jan 0", "2026-13-01", "2050-01-01", "2000-01-01",
                   "+３d", "ｆri", "fri​"],
    "2027-02-10": ["eom", "feb 29"],
    "2027-12-01": ["feb 29"],
}
out = {}
for t, texts in CASES.items():
    today = date.fromisoformat(t)
    out[t] = {x: (r.isoformat() if isinstance(r, date) else r) for x in texts for r in [read(x, today)]}
out["limit_days"] = LIMIT

engine = Path(__file__).resolve().parents[4] / "prototypes" / "ux_revamp" / "engine.py"
if engine.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("engine", engine)
    eng = importlib.util.module_from_spec(spec); sys.modules["engine"] = eng; spec.loader.exec_module(eng)
    disagree = []
    for t, texts in CASES.items():
        today = date.fromisoformat(t)
        for x in texts:
            try:
                e = eng._read_date(x, today)
                e = e.isoformat() if e else ("REFUSED" if " ".join(x.split()) else None)
            except ValueError:
                e = "REFUSED"
            if e != out[t][x] and not (x.strip() == "" and e is None):
                disagree.append((t, x, out[t][x], e))
    out["engine_check"] = {"engine": "prototypes/ux_revamp/engine.py::_read_date", "disagreements": disagree}
print(json.dumps(out, indent=1, ensure_ascii=False))
