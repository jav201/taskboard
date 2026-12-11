"""Date words and the refusal notice (incB2) and the working day (incB3).

A date field reads the verdicted prototype engine's date words (R-E3-1) and
nothing else: `today`, `tomorrow`, `eom`, `+<N>d` / `+<N>w` (1 to 4 digits),
an ISO `YYYY-MM-DD`, a weekday (full or 3-letter), and a month and day in
either order. Calendar arithmetic only, no working-day input and no calendar
(R-E3-2): the working-day functions below sit beside these, unchanged, and
take a `Calendar` argument.

Anything else is refused in place: `read_date_word` raises `DateWordError`,
and `refusal_notice` builds the exact notice the dialogs toast as plain text.
A date word that names a day outside the 20-year bound is refused too, so no
construction ever nears year 9999 and the pure contract holds for every
`today` (R-E3-5).

Pure and stdlib only.

Requirements: HLR-5111, HLR-5112, LLR-5111.1-.9, LLR-5112.1-.5, LLR-5112.8;
HLR-5121, LLR-5121.1-.3.
"""

from __future__ import annotations

import calendar
import re
import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache

# the 20-year bound, 366 days × 20 (LLR-5112.8, R-E3-5): a date word naming a
# day outside it is refused, so every result stays far from 9999-12-31.
LIMIT_DAYS = 366 * 20

_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday",
             "saturday", "sunday")
_MONTHS = ("january", "february", "march", "april", "may", "june", "july",
           "august", "september", "october", "november", "december")

# the tail both notices share (LLR-5112.2); the caller paints it as plain text.
_NOTICE_TAIL = "use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD"


class DateWordError(ValueError):
    """A date field's text is neither empty nor a date word (LLR-5112.1).

    It carries nothing but the message `not a date word`: the caller owns the
    field's text and builds the notice from it.
    """

    def __init__(self) -> None:
        super().__init__("not a date word")


def read_date_word(text: str, today: date) -> date | None:
    """The date `text` names, `None` for an empty or spaces-only field, else
    `DateWordError` (LLR-5111.1-.9, LLR-5112.1, LLR-5112.4, LLR-5112.5,
    LLR-5112.8).

    Case is ignored and spaces at the ends are dropped, inner runs read as
    one (`" ".join(text.lower().split())`). A character outside printable
    ASCII is refused before any form is matched. The month-and-day form picks
    the year before the day is checked: `date(year, m, d)` fails for a day the
    month does not have, and that failure is a refusal, never a roll-over
    (LLR-5112.4).
    """
    w = " ".join(text.lower().split())
    if not w:
        return None
    if any(not (" " <= ch <= "~") for ch in w):
        raise DateWordError()
    found: date | None = None
    try:
        if w == "today":
            found = today
        elif w == "tomorrow":
            found = today + timedelta(days=1)
        elif w == "eom":
            found = date(today.year, today.month,
                         calendar.monthrange(today.year, today.month)[1])
        elif m := re.fullmatch(r"\+([0-9]{1,4})([dw])", w):
            found = today + timedelta(days=int(m[1]) * (7 if m[2] == "w" else 1))
        elif re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", w):
            found = date.fromisoformat(w)
        else:
            for i, name in enumerate(_WEEKDAYS):
                if w in (name, name[:3]):
                    # the next weekday strictly after today (R-E3-1)
                    found = today + timedelta(days=(i - today.weekday()) % 7 or 7)
                    break
            if found is None:
                m = re.fullmatch(r"([a-z]+) ([0-9]{1,2})", w)
                if m is not None:
                    month_word, day = m[1], int(m[2])
                else:
                    m = re.fullmatch(r"([0-9]{1,2}) ([a-z]+)", w)
                    if m is None:
                        raise DateWordError()
                    month_word, day = m[2], int(m[1])
                for i, name in enumerate(_MONTHS):
                    if month_word in (name, name[:3]):
                        year = today.year + ((i + 1, day) < (today.month, today.day))
                        found = date(year, i + 1, day)
                        break
                if found is None:
                    raise DateWordError()
    except (ValueError, OverflowError):
        raise DateWordError() from None
    if abs((found - today).days) > LIMIT_DAYS:
        raise DateWordError()
    return found


def refusal_notice(field: str, text: str) -> str:
    """The exact refusal notice, full or short (LLR-5112.2, LLR-5112.3).

    The text is stripped of its end spaces first. When it is at most 32
    characters and holds no control character (Unicode category Cc), the full
    notice echoes it in quotes; otherwise the short notice drops the text
    entirely — an over-long or control-holding text is never echoed. Plain
    text, never markup: the caller toasts it with `markup=False`.
    """
    text = text.strip()
    if len(text) <= 32 and not any(unicodedata.category(ch) == "Cc" for ch in text):
        return f'Not a date: {field} "{text}" — {_NOTICE_TAIL}'
    return f"Not a date: {field} — {_NOTICE_TAIL}"


# --- the working day (batch 2026-12-10-batch-01, incB3; I-B3-1) ---------------
# Monday to Friday are working days on every board (HLR-5121, R-E1-7): the
# weekend is fixed to {5, 6} and no holidays exist yet — incB4 fills
# `Calendar.holidays`. These are pure and take the calendar as an argument
# (R-E3-2), so the incB2 date-word reader above stays calendar arithmetic only.


@dataclass(frozen=True)
class Calendar:
    """Which days count as working days (LLR-5121.1).

    `weekend` holds weekday numbers (Monday = 0) that are non-working;
    `holidays` holds non-working dates (incB4 fills it). A calendar whose
    weekend covers all seven days cannot be built — a board never builds one
    (R-E1-7, I-B3-1).
    """

    weekend: frozenset[int] = frozenset({5, 6})
    holidays: frozenset[date] = frozenset()

    def __post_init__(self) -> None:
        if {0, 1, 2, 3, 4, 5, 6} <= self.weekend:
            raise ValueError("the weekend cannot cover every day")

    def is_workday(self, d: date) -> bool:
        return d.weekday() not in self.weekend and d not in self.holidays


def add_workdays(d: date, n: int, cal: Calendar) -> date:
    """`d` moved by `n` working days (LLR-5121.2): step one day at a time in
    `n`'s direction, counting a step only when it lands on a working day, until
    `|n|` are counted. `n == 0` returns `d` itself, even when `d` is not a
    working day — a zero move pulls nothing (R-E3-10, I-B3-1)."""
    if n == 0:
        return d
    step = 1 if n > 0 else -1
    cur = d
    while n:
        cur += timedelta(days=step)
        if cal.is_workday(cur):
            n -= step
    return cur


def workdays_between(a: date, b: date, cal: Calendar) -> int:
    """The working days strictly after `a` and not after `b`, negated when
    `b < a` (LLR-5121.3, I-B3-1)."""
    if b < a:
        return -workdays_between(b, a, cal)
    return sum(1 for i in range(1, (b - a).days + 1)
               if cal.is_workday(a + timedelta(days=i)))


def last_workday_on_or_before(d: date, cal: Calendar) -> date:
    """`d` when `d` is a working day, else the latest working day before it."""
    cur = d
    while not cal.is_workday(cur):
        cur -= timedelta(days=1)
    return cur


def first_workday_after(d: date, cal: Calendar) -> date:
    """The earliest working day strictly later than `d`."""
    return add_workdays(d, 1, cal)


# --- national holidays (incB4; I-B4-2) ---------------------------------------
# The board's holiday set comes from the `holidays` package at national level,
# observed days included (R-E1-10). This is the ONE seat that imports it, and it
# does so lazily on the first call (R-E3-17), so an app that computes no
# calendar pays nothing. The result is cached (functools.lru_cache); only the
# five country codes are passed to the package, any other code is ignored
# (R-E1-14, I-B4-2).

HOLIDAY_CODES = ("MX", "US", "DE", "IN", "CZ")

# one table maps the offered codes to the names shown on screen (R-E1-1,
# I-C1-1): the screen shows the name, the file keeps the code (R-E1-7).
# Insertion order follows `HOLIDAY_CODES`.
COUNTRY_NAMES: dict[str, str] = {
    "MX": "Mexico",
    "US": "United States",
    "DE": "Germany",
    "IN": "India",
    "CZ": "Czech Republic",
}

HOLIDAYS_UNAVAILABLE: str | None = None
"""Why the `holidays` package could not be loaded, else None (LLR-5133.8).

Set by `national_holidays` when the import fails; the app reads it to say once
per session that weekends-only counting is in force. A short reason, never a
traceback. The tests reset it and clear the caches around the seams.
"""


@lru_cache(maxsize=None)
def national_holidays(codes: tuple[str, ...], first_year: int,
                      last_year: int) -> frozenset[date]:
    """The national holidays of `codes` over `first_year..last_year`, as a
    `frozenset[date]` (I-B4-2). A code outside the five country codes is
    ignored, never passed to the package (R-E1-14). The `holidays` import is
    lazy and the result is cached (R-E3-17). With no kept code the package is
    never imported (LLR-5133.8); when it cannot be loaded the reason is
    recorded in `HOLIDAYS_UNAVAILABLE` and the empty set is returned, so the
    board counts weekends only (LLR-5133.8)."""
    kept = tuple(code for code in codes if code in HOLIDAY_CODES)
    if not kept:
        return frozenset()
    global HOLIDAYS_UNAVAILABLE
    try:
        import holidays
    except Exception as exc:   # ImportError, or a broken wheel raising at import
        HOLIDAYS_UNAVAILABLE = str(exc) or type(exc).__name__
        return frozenset()
    days: set[date] = set()
    for code in kept:
        days.update(holidays.country_holidays(
            code, years=range(first_year, last_year + 1)).keys())
    return frozenset(days)
