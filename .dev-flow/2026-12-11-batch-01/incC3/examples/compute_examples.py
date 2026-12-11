"""Compute the country-calendar examples quoted in incC3/01-requirements.md.

incC3 (US-5403): a step's country (`task.extra["country"]`) and a project's
default (`project.extra["country"]`), both a code from `HOLIDAY_CODES`
(MX, US, DE, IN, CZ). A country calendar is the fixed weekend {5, 6} plus that
ONE country's national holidays (R-E1-15); the board's own `add`/`drop` dates
stay in the board's calendar only.

Uses the `holidays` package (the app's one seat, `dates.national_holidays`) at
national level, observed days included, and restates the working-day rules of
incB3/incB4 with a holiday set. Run with the project interpreter; it prints the
package version it used.

TODAY for every threshold is the frozen Friday 2026-12-11 (R-E1, batch 3).
Every date quoted in the requirements is a key of `examples.json`; none is
retyped by hand.
"""
import json
from datetime import date, timedelta

import holidays

D = date.fromisoformat
TODAY = D("2026-12-11")          # a Friday (frozen seam, batch 3)
WINDOW = (D("2026-12-01"), D("2027-02-28"))
# the gantt example's fixed window: daily cells (k = 1), 12 cells
GSTART, GCELLS = D("2027-01-18"), 12

YEARS = range(2026, 2028)        # the Dec 2026..Feb 2027 examples live here

o = {"holidays_version": holidays.__version__, "today": TODAY.isoformat()}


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
        d += timedelta(days=step)
        if work(d, hol):
            n -= step
    return d


def wd_between(a, b, hol):
    if b < a:
        return -wd_between(b, a, hol)
    return sum(1 for i in range(1, (b - a).days + 1)
               if work(a + timedelta(days=i), hol))


def off_cols(start, n, hol):
    """0-based columns x in [0, n) where start + x days is non-working."""
    return [x for x in range(n) if not work(start + timedelta(days=x), hol)]


def windowed(codes):
    return sorted(d for d in national(codes) if WINDOW[0] <= d <= WINDOW[1])


mxus = national(["MX", "US"])
ind = national(["IN"])
de = national(["DE"])
cz = national(["CZ"])

# 1. national holidays Dec 2026..Feb 2027 (dates + names)
for code, name, hset in (("IN", "India", ind), ("DE", "Germany", de),
                         ("CZ", "Czech Republic", cz)):
    o[f"{code.lower()}_dec_feb"] = [
        {"date": d.isoformat(), "weekday": d.strftime("%A"),
         "name": holidays.country_holidays(code, years=YEARS).get(d)}
        for d in sorted(x for x in hset if WINDOW[0] <= x <= WINDOW[1])
    ]
o["board_dec_feb"] = [
    {"date": d.isoformat(), "weekday": d.strftime("%A")}
    for d in windowed(("MX", "US"))
]

# 2. distinguishing dates across the calendars
o["is_holiday"] = {
    "2027-01-26_IN": D("2027-01-26") in ind,      # Republic Day
    "2027-01-26_board": D("2027-01-26") in mxus,
    "2026-12-26_DE": D("2026-12-26") in de,      # Second Day of Christmas
    "2026-12-26_board": D("2026-12-26") in mxus,
    "2027-01-18_board_mlk": D("2027-01-18") in mxus,   # US MLK Day
    "2027-01-18_IN": D("2027-01-18") in ind,
}
o["weekdays"] = {x: D(x).strftime("%A")
                 for x in ("2027-01-22", "2027-01-25", "2027-01-26", "2027-01-27")}

# 3. the bump: +1 working day from 2027-01-25 in India vs in the board
o["plus_from_2027_01_25"] = {
    "india": add_wd(D("2027-01-25"), 1, ind).isoformat(),     # skips Republic Day
    "board": add_wd(D("2027-01-25"), 1, mxus).isoformat(),    # lands on 01-26
}

# 4. the cascade: A (no country) due 01-22 bumped to 01-25; dependent B (IN)
#    due 01-25 moves by A's 1-working-day move in ITS OWN calendar -> 01-27.
o["cascade_in"] = {
    "a_due_after": add_wd(D("2027-01-22"), 1, mxus).isoformat(),   # 01-25
    "a_wd_move": wd_between(D("2027-01-22"), D("2027-01-25"), mxus),  # 1
    "b_due_after_india": add_wd(D("2027-01-25"), 1, ind).isoformat(),  # 01-27
    "b_due_after_board": add_wd(D("2027-01-25"), 1, mxus).isoformat(),  # 01-26 (the NC)
}

# 5. the board's own add date stays off the country calendar (R-E1-15):
#    board adds 2027-01-28 (a Thursday); India does not.
o["own_add"] = {
    "2027_01_28_weekday": D("2027-01-28").strftime("%A"),
    "board_off_2027_01_28": not work(D("2027-01-28"), mxus | {D("2027-01-28")}),
    "india_work_2027_01_28": work(D("2027-01-28"), ind),
}

# 6. E5-C3-4 — the date that tells the PROJECT fallback from the BOARD one: a
#    project-country holiday that is neither a weekend nor a board (MX + US)
#    holiday. A task with no own country inside a project that HAS one must read
#    it off; the board calendar must read the same date as a working day.
o["project_only_holiday"] = {}
for code, hset in (("DE", de), ("IN", ind), ("CZ", cz)):
    cand = [d for d in sorted(hset)
            if WINDOW[0] <= d <= WINDOW[1] and work(d, mxus)]
    if cand:
        d = cand[0]
        o["project_only_holiday"][code] = {
            "date": d.isoformat(),
            "weekday": d.strftime("%A"),
            "name": holidays.country_holidays(code, years=YEARS).get(d),
            "country_off": not work(d, hset),
            "board_workday": work(d, mxus),
        }

# 7. per-row gantt shading over the fixed window (daily, 12 cells from 01-18)
o["gantt_window"] = {"start": GSTART.isoformat(), "cells": GCELLS,
                    "last": (GSTART + timedelta(days=GCELLS - 1)).isoformat()}
o["gantt_shading"] = {
    "india_cols": off_cols(GSTART, GCELLS, ind),      # 01-23, 01-24, 01-26
    "board_cols": off_cols(GSTART, GCELLS, mxus),     # 01-18 (MLK), 01-23, 01-24
}

print(json.dumps(o, indent=1, ensure_ascii=False))
