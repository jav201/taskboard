"""Bottom status ribbon: local time, date, ISO week, and two city clocks.

The two clocks are chosen by CITY from the `c` menu (see modals.ClockModal) and
show real, DST-aware local time via ``zoneinfo``. The chosen cities persist in
board.json. Updated once per second by the app's single shared ``set_interval``
(pitfall: one clock interval for the whole app, never one per widget).
"""

from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from rich.text import Text
from textual.widgets import Static

from .models import CITY_TO_ZONE, DEFAULT_CLOCK1, DEFAULT_CLOCK2, strip_controls
from .views import HEX, clip, vis


def _c(text: str, key: str, bold: bool = False) -> str:
    b = "b " if bold else ""
    return f"[{b}{HEX[key]}]{text}[/]"


SUFFIX = " · u undo"


def format_outcome(text: str, undo: bool, width: int) -> Text:
    """The status line's pure one-row formatter (incS3, I-S3-1).

    `width` is the status line's content width (screen width - 2). The text is
    cleaned of controls, each remaining tab/newline becomes one space, and the
    outcome is measured/cut in display cells (`views.vis`/`views.clip`). The
    suffix stays whole when `undo` is true. The result is a markup-inert Rich
    `Text` piece: brackets and tag-like text stay literal, with no parser.
    """
    if width <= 0:
        return Text("")
    clean = strip_controls(text).replace("\t", " ").replace("\n", " ")
    if undo:
        room = width - vis(SUFFIX)
        outcome = clip(clean, room) if room > 0 else ""
        line = Text(outcome, style=HEX["ink"])
        line.append(SUFFIX, style=HEX["mut"])
        return line
    return Text(clip(clean, width), style=HEX["ink"])


def clock_hhmm(iana: str, utc_now: datetime) -> str:
    """A city's HH:MM for a given aware-UTC instant (DST-aware, pure/testable)."""
    try:
        return utc_now.astimezone(ZoneInfo(iana)).strftime("%H:%M")
    except (ZoneInfoNotFoundError, ValueError):
        return "--:--"


class Ribbon(Static):
    """A one-line docked status bar. The app sets the two clock cities on mount."""

    clock1_key: str = DEFAULT_CLOCK1   # a city display name
    clock2_key: str = DEFAULT_CLOCK2

    def on_mount(self) -> None:
        self.update_clock()

    def update_clock(self, now: datetime | None = None) -> str:
        now = now or datetime.now()
        utc_now = datetime.now(timezone.utc)
        week = f"W{now.isocalendar().week:02d}"
        parts = [
            # the local time leads in bold bright; the city clocks follow in
            # quieter tones (colour budget, batch 2026-10-02-batch-02, HLR-202)
            _c(now.strftime("%H:%M:%S"), "bright", bold=True),
            _c(now.strftime("%a %d %b %Y"), "ink"),
            # `mut`, not `amber`: amber IS the due-today hue, hex for hex
            # (#fbbf24 == `soon`). An ISO week number judges nothing and names
            # nobody — it is a calendar fact subordinate to the date beside it,
            # so it sits in the same muted house as the city labels.
            _c(week, "mut"),
        ]
        for city in (self.clock1_key, self.clock2_key):
            iana = CITY_TO_ZONE.get(city, "UTC")
            parts.append(_c(city, "mut") + " " + _c(clock_hhmm(iana, utc_now), "hd"))
        sep = _c(" · ", "frame")
        markup = " " + sep.join(parts) + " "
        self.update(markup)
        return markup


class StatusLine(Static):
    """One-row outcome seat under the ribbon clock and above the key bar.

    Keeps the stored `(text, undo)` outcome and paints it through
    `format_outcome` at its current content width; blank while nothing is set.
    No bindings, no timer: the outcome stays until the next show, a clear, a
    press of `u` or a board switch.
    """

    DEFAULT_CSS = """
    StatusLine {
        height: 1;
        width: 1fr;
        padding: 0 1;
        background: #0b0f17;
        color: #e6edf3;
    }
    """

    _text: str = ""
    _undo: bool = False

    def __init__(self, *, id: str | None = None, classes: str | None = None) -> None:
        super().__init__("", id=id, classes=classes, markup=False)

    @property
    def outcome(self) -> tuple[str, bool]:
        return (self._text, self._undo)

    def _content_width(self) -> int:
        return self.content_size.width or max(0, self.size.width - 2)

    def _paint(self) -> None:
        self.update(format_outcome(self._text, self._undo, self._content_width()))

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def show(self, text: str, undo: bool = True) -> None:
        self._text = text
        self._undo = undo
        self._paint()

    def clear(self) -> None:
        self._text = ""
        self._undo = False
        self._paint()
