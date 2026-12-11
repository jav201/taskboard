"""Compute the holiday examples quoted in incB4/01-requirements.md.

Uses the `holidays` package (the owner's choice, R-E1-10) at national level, observed days
included, and restates the working-day rules of incB3 with a holiday set. Run with the
project interpreter; it prints the package version it used.
"""
import json
from datetime import date, timedelta

import holidays

D = date.fromisoformat
YEARS = range(2025, 2035)          # today.year - 1 .. today.year + 8 for TODAY 2026-12-09 (R-E1-11)

def national(codes):
    out = set()
    for c in codes:
        out |= set(holidays.country_holidays(c, years=YEARS).keys())
    return out

def work(d, hol):
    return d.weekday() < 5 and d not in hol

def add_wd(d, n, hol):
    step = 1 if n > 0 else -1
    while n:
        d += timedelta(step)
        if work(d, hol):
            n -= step
    return d

def wd_between(a, b, hol):
    if b < a:
        return -wd_between(b, a, hol)
    return sum(1 for i in range(1, (b - a).days + 1) if work(a + timedelta(i), hol))

mxus = national(["MX", "US"])
o = {"holidays_version": holidays.__version__, "years": [YEARS.start, YEARS.stop - 1]}
o["mx_us_2027"] = sorted(d.isoformat() for d in mxus if d.year == 2027)
o["is_holiday_default"] = {x: D(x) in mxus for x in ("2027-02-01", "2027-11-25", "2027-10-04", "2027-10-29", "2027-03-29")}
o["plus_over_mx_feb_1"] = add_wd(D("2027-01-29"), 1, mxus).isoformat()
o["plus_over_thanksgiving"] = add_wd(D("2027-11-24"), 1, mxus).isoformat()
o["gap_across_feb_1"] = wd_between(D("2027-01-29"), D("2027-02-03"), mxus)
de = national(["DE"]); cz = national(["CZ"]); ind = national(["IN"])
o["de_2027_easter_monday"] = D("2027-03-29") in de
o["in_2027_diwali"] = D("2027-10-29") in ind
o["cz_2027_jan_hus"] = D("2027-07-06") in cz
with_de = national(["MX", "US", "DE"])
o["plus_over_easter_monday_with_de"] = add_wd(D("2027-03-26"), 1, with_de).isoformat()   # Good Friday is a DE holiday too
o["plus_from_thu_2027_03_25_with_de"] = add_wd(D("2027-03-25"), 1, with_de).isoformat()
o["plus_from_thu_2027_03_25_mxus"] = add_wd(D("2027-03-25"), 1, mxus).isoformat()
# the board's own dates: add 2027-01-28 (a Thursday), drop 2027-02-01 (MX Constitution Day)
own = (mxus | {D("2027-01-28")}) - {D("2027-02-01")}
o["own_add_drop"] = {"plus_from_2027_01_27": add_wd(D("2027-01-27"), 1, own).isoformat(),
                     "plus_from_2027_01_29": add_wd(D("2027-01-29"), 1, own).isoformat()}
o["count_2027"] = {c: len([d for d in national([c]) if d.year == 2027]) for c in ("MX", "US", "DE", "IN", "CZ")}
o["2036_01_01_weekday"] = D("2036-01-01").strftime("%A")
o["2027_01_29_weekday"] = D("2027-01-29").strftime("%A")
o["2027_03_25_weekday"] = D("2027-03-25").strftime("%A")
o["in_2027_11_25"] = D("2027-11-25") in ind
o["default_2027_10_04_and_03_29_working"] = [work(D("2027-10-04"), mxus), work(D("2027-03-29"), mxus)]
print(json.dumps(o, indent=1, ensure_ascii=False))
