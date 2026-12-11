"""Date words and the refusal notice (batch 2026-12-10-batch-01, incB2).

A date field reads the verdicted prototype engine's date words (R-E3-1) and
nothing else: `today`, `tomorrow`, `eom`, `+<N>d` / `+<N>w` (1 to 4 digits),
an ISO `YYYY-MM-DD`, a weekday (full or 3-letter), and a month and day in
either order. Calendar arithmetic only, no working-day input and no calendar
(R-E3-2): incB3 and incB4 add their functions beside these, unchanged.

Anything else is refused in place: `read_date_word` raises `DateWordError`,
and `refusal_notice` builds the exact notice the dialogs toast as plain text.
A date word that names a day outside the 20-year bound is refused too, so no
construction ever nears year 9999 and the pure contract holds for every
`today` (R-E3-5).

Pure and stdlib only.

Requirements: HLR-5111, HLR-5112, LLR-5111.1-.9, LLR-5112.1-.5, LLR-5112.8.
"""

from __future__ import annotations

import calendar
import re
import unicodedata
from datetime import date, timedelta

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
