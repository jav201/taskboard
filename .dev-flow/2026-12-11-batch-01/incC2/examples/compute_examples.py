"""Compute the counter examples quoted in incC2/01-requirements.md.

incC2 — the counters setting (US-5402, rulings R-E1-8..13). TODAY is the
frozen Friday 2026-12-11. For a fixed set of dues and phase stamps around the
weekend and the Dec 25 / Jan 1 holidays, this computes each counter's count in
the three modes — `calendar` (the default, byte-identical to today), `workdays`
(weekends only, R-E1-12) and `workdays_holidays` (weekends plus the board's MX
and US national holidays, R-E1-12) — and the exact on-screen token each mode
paints. Every count is the gap rule of R-E1-11:
`workdays_between(back(a), back(b), cal)` with `back = last_workday_on_or_before`.

It restates the working-day rules of incB3 with a holiday set (the `holidays`
package at national level, observed days included — R-E1-1), and proves the
arithmetic whole-weeks-plus-remainder-minus-holidays form (R-E1-13) equals the
linear reference on every example. Run with the project interpreter from the
folder root; it prints the package version it used.
"""
import json
from datetime import date, timedelta

import holidays

D = date.fromisoformat
TODAY = D("2026-12-11")                    # frozen today, a Friday
YEARS = range(2025, 2035)                  # today.year-1 .. today.year+8 (board_calendar)
WEEKEND = frozenset({5, 6})


def national(codes):
    out = set()
    for c in codes:
        out |= set(holidays.country_holidays(c, years=YEARS).keys())
    return out


MXUS = national(["MX", "US"])              # the default board (MX and US on)


def is_workday(d, hol):
    return d.weekday() not in WEEKEND and d not in hol


def back(d, hol):
    while not is_workday(d, hol):
        d -= timedelta(days=1)
    return d


def wd_between(a, b, hol):
    """The linear reference (incB3's definition): working days strictly after
    `a` and not after `b`, negated when b < a."""
    if b < a:
        return -wd_between(b, a, hol)
    return sum(1 for i in range(1, (b - a).days + 1)
               if is_workday(a + timedelta(days=i), hol))


def wd_between_fast(a, b, hol):
    """The arithmetic form R-E1-13 allows: whole weeks plus the remainder,
    minus the weekday holidays in the range. O(holidays), no day walk."""
    if b < a:
        return -wd_between_fast(b, a, hol)
    n = (b - a).days // 7 * 5
    rem = (b - a).days % 7
    for i in range(1, rem + 1):
        if (a + timedelta(days=(b - a).days // 7 * 7 + i)).weekday() < 5:
            n += 1
    n -= sum(1 for h in hol if a < h <= b and h.weekday() < 5)
    return n


def sign(n):
    return "-" if n < 0 else "+"


def due_tok(n, unit):                       # reldue_token / -2d / today / +5d
    return "today" if n == 0 else f"{sign(n)}{abs(n)}{unit}"


def late_tok(n, unit):                      # ▲Nd  (n = today - due > 0)
    return f"▲{n}{unit}"


def ahead_tok(n, unit):                     # in Nd (n = due - today > 0)
    return f"in {n}{unit}"


def late_fact(n, unit):                     # Nd late
    return f"{n}{unit} late"


def due_fact(n, unit):                      # due +Nd  (n > 0)
    return f"due {sign(n)}{abs(n)}{unit}"


def age_tok(n, unit):                       # ·Nd
    return f"·{n}{unit}"


def ago_tok(n, unit):                       # Nd ago
    return f"{n}{unit} ago"


def done_ago_tok(n, unit):                  # done Nd ago
    return f"done {n}{unit} ago"


def label(d):                               # date_chip's month-day label
    return d.strftime("%b %d").replace(" 0", " ")


def chip(n, d, unit):                       # date_chip: "Dec 14 +3d" / "Dec 8 -2d"
    if n == 0:
        return f"{label(d)} today"
    return f"{label(d)} {sign(n)}{abs(n)}{unit}"


CAL = "d"      # calendar mode unit (byte-identical to today)
WD = "wd"      # working-day unit (R-E1-10)


def counter(due_iso, today, mxus):
    """One due counter: the signed counts and every token, in the three modes."""
    d = D(due_iso)
    n_cal = (d - today).days
    n_wd = wd_between(back(today, frozenset()), back(d, frozenset()), frozenset())
    n_wh = wd_between(back(today, MXUS), back(d, MXUS), MXUS)
    return {
        "n_calendar": n_cal,
        "n_workdays": n_wd,
        "n_workdays_holidays": n_wh,
        "due_token": {"calendar": due_tok(n_cal, CAL),
                      "workdays": due_tok(n_wd, WD),
                      "workdays_holidays": due_tok(n_wh, WD)},
        "late_chip": {"calendar": late_tok(-n_cal, CAL) if n_cal < 0 else None,
                      "workdays": late_tok(-n_wd, WD) if n_wd < 0 else None,
                      "workdays_holidays": late_tok(-n_wh, WD) if n_wh < 0 else None},
        "ahead_chip": {"calendar": ahead_tok(n_cal, CAL) if n_cal > 0 else None,
                       "workdays": ahead_tok(n_wd, WD) if n_wd > 0 else None,
                       "workdays_holidays": ahead_tok(n_wh, WD) if n_wh > 0 else None},
        "late_fact": {"calendar": late_fact(-n_cal, CAL) if n_cal < 0 else None,
                      "workdays": late_fact(-n_wd, WD) if n_wd < 0 else None,
                      "workdays_holidays": late_fact(-n_wh, WD) if n_wh < 0 else None},
        "due_fact": {"calendar": due_fact(n_cal, CAL) if n_cal > 0 else None,
                     "workdays": due_fact(n_wd, WD) if n_wd > 0 else None,
                     "workdays_holidays": due_fact(n_wh, WD) if n_wh > 0 else None},
        "date_chip": {"calendar": chip(n_cal, d, CAL),
                      "workdays": chip(n_wd, d, WD),
                      "workdays_holidays": chip(n_wh, d, WD)},
    }


def age(stamp_iso, today, mxus):
    """One age counter (·Nd / Nd ago / done Nd ago): a = stamp, b = today."""
    s = D(stamp_iso)
    n_cal = max(0, (today - s).days)        # days_in_phase clamps to >= 0
    n_wd = max(0, wd_between(back(s, frozenset()), back(today, frozenset()), frozenset()))
    n_wh = max(0, wd_between(back(s, MXUS), back(today, MXUS), MXUS))
    return {
        "n_calendar": n_cal,
        "n_workdays": n_wd,
        "n_workdays_holidays": n_wh,
        "age_dot": {"calendar": age_tok(n_cal, CAL),
                    "workdays": age_tok(n_wd, WD),
                    "workdays_holidays": age_tok(n_wh, WD)},
        "ago": {"calendar": ago_tok(n_cal, CAL),
                "workdays": ago_tok(n_wd, WD),
                "workdays_holidays": ago_tok(n_wh, WD)},
        "done_ago": {"calendar": done_ago_tok(n_cal, CAL),
                     "workdays": done_ago_tok(n_wd, WD),
                     "workdays_holidays": done_ago_tok(n_wh, WD)},
    }


DUES = ["2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-18",
        "2026-12-25", "2027-01-01", "2026-12-04", "2026-12-07"]
STAMPS = ["2026-12-08", "2026-12-05", "2026-12-04"]

out = {
    "holidays_version": holidays.__version__,
    "years": [YEARS.start, YEARS.stop - 1],
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "weekend": [5, 6],
    "mx_us_holidays_near": sorted(
        h.isoformat() for h in MXUS
        if D("2026-12-01") <= h <= D("2027-01-31")),
    "units": {"calendar": CAL, "workdays": WD, "workdays_holidays": WD},
    "due": {iso: counter(iso, TODAY, MXUS) for iso in DUES},
    "age": {iso: age(iso, TODAY, MXUS) for iso in STAMPS},
}

# the far range for the perf-floor threshold (R-E1-13), both forms must agree
FAR = ("2026-12-11", "2028-12-11")
a, b = D(FAR[0]), D(FAR[1])
far_lin = wd_between(back(a, MXUS), back(b, MXUS), MXUS)
far_fast = wd_between_fast(back(a, MXUS), back(b, MXUS), MXUS)
out["far_range"] = {
    "a": FAR[0], "b": FAR[1],
    "n_workdays_holidays_linear": far_lin,
    "n_workdays_holidays_arithmetic": far_fast,
    "arithmetic_matches_linear": far_lin == far_fast,
}

# prove the arithmetic form equals the linear reference on every example
bad = []
for iso in DUES:
    d = D(iso)
    for hol, name in ((frozenset(), "workdays"), (MXUS, "workdays_holidays")):
        lin = wd_between(back(TODAY, hol), back(d, hol), hol)
        fast = wd_between_fast(back(TODAY, hol), back(d, hol), hol)
        if lin != fast:
            bad.append((iso, name, lin, fast))
for iso in STAMPS:
    s = D(iso)
    for hol, name in ((frozenset(), "workdays"), (MXUS, "workdays_holidays")):
        lin = wd_between(back(s, hol), back(TODAY, hol), hol)
        fast = wd_between_fast(back(s, hol), back(TODAY, hol), hol)
        if lin != fast:
            bad.append((iso, name, lin, fast))
out["arithmetic_verified"] = not bad
out["arithmetic_mismatches"] = bad

print(json.dumps(out, indent=1, ensure_ascii=False))
