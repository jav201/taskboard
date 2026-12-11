"""Compute the calendar-section examples quoted in incC1/01-requirements.md.

Mirrors `board_calendar` (taskboard/models.py): the holiday set of a country
set is `national_holidays(codes, year-1, year+8)` from the `holidays` package
(national level, observed days included), weekend {5, 6}. TODAY is the frozen
2026-12-11 (a Friday). Run with the project interpreter; it prints the package
version it used.
"""
import json
from datetime import date, timedelta

import holidays

TODAY = date(2026, 12, 11)
HOLIDAY_CODES = ("MX", "US", "DE", "IN", "CZ")
COUNTRY_NAMES = {"MX": "Mexico", "US": "United States", "DE": "Germany",
                 "IN": "India", "CZ": "Czech Republic"}
YEARS = range(TODAY.year - 1, TODAY.year + 9)          # year-1 .. year+8 (R-E3 board window)


def national(codes):
    out = set()
    for c in codes:
        out |= set(holidays.country_holidays(c, years=YEARS).keys())
    return out


def is_off(d, hol):
    """A day the staged calendar takes off and that is not a weekend day."""
    return d in hol and d.weekday() < 5


def mon_d(d):
    return f"{d:%b} {d.day}"


def mon_d_yyyy(d):
    return f"{d:%b} {d.day} {d.year}"


def next_off(codes, n=5):
    return _next_off_with(codes, set(), set(), n)


def _next_off_with(codes, add, drop, n=5):
    hol = (national(codes) | set(add)) - set(drop)
    out, d = [], TODAY
    for _ in range(366):                       # bounded to the 366-day window (R-E3-2)
        d += timedelta(days=1)
        if is_off(d, hol):
            out.append(d)
            if len(out) == n:
                break
    return [mon_d(x) for x in out]


def first_on_country(d, on_codes):
    """The first on country in HOLIDAY_CODES order whose set holds `d`, else None."""
    for c in HOLIDAY_CODES:
        if c in on_codes and d in national((c,)):
            return c
    return None


def tag(d, on_codes):
    c = first_on_country(d, on_codes)
    return f"{mon_d_yyyy(d)} ({COUNTRY_NAMES[c]})" if c else mon_d_yyyy(d)


o = {
    "holidays_version": holidays.__version__,
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "country_names": COUNTRY_NAMES,
}

# per-country 2027 national holidays (for the tag examples and counts)
o["country_2027"] = {
    c: sorted(d.isoformat() for d in national((c,)) if d.year == 2027)
    for c in HOLIDAY_CODES
}

# the "next off" preview, default MX+US and MX only (LLR-5407.1, .2)
o["next_off_default"] = next_off(("MX", "US"))
o["next_off_mx"] = next_off(("MX",))

# the empty preview (R-E1-22, LLR-5407.3): with every country off and nothing
# added or dropped, the staged calendar takes off only weekends, so no
# non-weekend day is off and the line reads the fixed word instead of dates.
o["next_off_none"] = "next off: none"

# the first weekend days after today (the NC of LLR-5407.1 would start here)
o["next_weekend_days"] = [mon_d(TODAY + timedelta(days=1)), mon_d(TODAY + timedelta(days=2))]

# the dropped-date row tag examples (LLR-5402.5): MX+US on, plus one example
# with the later country also on (to name Germany / India / Czech Republic)
for iso in ("2027-02-01", "2027-11-25", "2027-10-04", "2027-12-25"):
    d = date.fromisoformat(iso)
    o[f"tag_{iso}"] = {
        "row": tag(d, ("MX", "US")),
        "on_countries": [c for c in HOLIDAY_CODES if d in national((c,))],
    }
for iso, on in (("2027-10-03", ("MX", "US", "DE")),
                ("2027-01-26", ("MX", "US", "IN")),
                ("2027-05-08", ("MX", "US", "CZ"))):
    d = date.fromisoformat(iso)
    o[f"tag_{iso}_with_{on[-1]}"] = {"row": tag(d, on)}

# the preview reads the staged state (LLR-5407.2): an added date and a dropped
# date each move the preview
o["next_off_add_2026_12_28"] = _next_off_with(("MX", "US"), {date(2026, 12, 28)}, set())
o["next_off_drop_2026_12_25"] = _next_off_with(("MX", "US"), set(), {date(2026, 12, 25)})

# the "fewer than five" preview (R-E3-2): every country off, one added weekday
# date — exactly one non-weekend day is off in the next 366 days, so the line
# lists that one date and nothing else
o["next_off_fewer"] = _next_off_with((), {date(2027, 3, 4)}, set())

# date-row / notice formats (LLR-5402.3/.4, LLR-5405.2)
o["fmt_jan_28_2027"] = mon_d_yyyy(date(2027, 1, 28))
o["fmt_feb_1_2027"] = mon_d_yyyy(date(2027, 2, 1))
o["already_listed_notice"] = f"Calendar: {mon_d_yyyy(date(2027, 1, 28))} is already listed"

# the save format (LLR-5406.4): MX off, DE on, add 2027-01-28 then 2027-01-27,
# drop 2027-02-01
o["save_example"] = {
    "weekend": [5, 6],
    "countries": ["US", "DE"],
    "add": ["2027-01-27", "2027-01-28"],
    "drop": ["2027-02-01"],
}

# the save format with empty date lists (R-E1-25, LLR-5406.4): `add` and
# `drop` are written as [] when nothing was added or dropped.
o["save_example_empty"] = {
    "weekend": [5, 6],
    "countries": ["MX", "US"],
    "add": [],
    "drop": [],
}

# the refusal notices (LLR-5404.5), exactly as refusal_notice produces them
o["refusal_full"] = 'Not a date: date "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD'
o["refusal_short"] = "Not a date: date — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD"

print(json.dumps(o, indent=1, ensure_ascii=False))
