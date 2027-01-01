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
from textual import events
from textual.app import ComposeResult
from textual.containers import Horizontal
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


def undo_suffix_span(text: str, undo: bool, width: int) -> tuple[int, int] | None:
    """Exact half-open display-cell span `(x0, x1)` of `SUFFIX` in `format_outcome`, or `None`."""
    if (not undo or isinstance(width, bool)
            or not isinstance(width, int) or width <= 0):
        return None
    clean = strip_controls(text).replace("\t", " ").replace("\n", " ")
    room = width - vis(SUFFIX)
    outcome = clip(clean, room) if room > 0 else ""
    x0 = vis(outcome)
    x1 = min(width, x0 + vis(SUFFIX))
    return (x0, x1) if x1 > x0 else None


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
    cells: int = 0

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
        plain = [now.strftime("%H:%M:%S"), now.strftime("%a %d %b %Y"), week]
        for city in (self.clock1_key, self.clock2_key):
            iana = CITY_TO_ZONE.get(city, "UTC")
            hhmm = clock_hhmm(iana, utc_now)
            parts.append(_c(city, "mut") + " " + _c(hhmm, "hd"))
            plain.append(f"{city} {hhmm}")
        sep = _c(" · ", "frame")
        markup = " " + sep.join(parts) + " "
        self.update(markup)
        # the Ribbon's left padding plus its painted clock text: the toast room's `C`
        self.cells = 1 + vis(" " + " · ".join(plain) + " ")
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
    _hover: str = ""

    def __init__(self, *, id: str | None = None, classes: str | None = None) -> None:
        super().__init__("", id=id, classes=classes, markup=False)

    @property
    def outcome(self) -> tuple[str, bool]:
        return (self._text, self._undo)

    def _content_width(self) -> int:
        """The outcome room beside `#counter` (LLR-5804.3) from the row's width and the
        counter's cells now, not `#statusline`'s width from the last layout: a counter span
        that changes width and the outcome are laid out from the same room in one refresh
        (CI windows-latest 2026-12-19, TC-6201: a late layout left the old cut)."""
        row = self.parent
        if isinstance(row, StatusRow) and row.size.width:
            return outcome_room(row.size.width - 2, sum(c.cells for c in row.query(Counter)))
        return self.content_size.width or max(0, self.size.width - 2)

    def _paint(self) -> None:
        w = self._content_width()
        if self._text:
            self.update(format_outcome(self._text, self._undo, w))
        elif self._hover and w > 0:
            clean = strip_controls(self._hover).replace("\t", " ").replace("\n", " ")
            self.update(Text(clip(clean, w), style=HEX["mut"]))
        else:
            self.update(Text(""))

    def set_hover(self, text: str) -> None:
        """Set or clear passive hover text without clobbering an active outcome."""
        if not isinstance(text, str):
            text = ""
        if text == self._hover:
            return
        self._hover = text
        if not self._text:
            self._paint()

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def show(self, text: str, undo: bool = True) -> None:
        self._text = text
        self._undo = undo
        self._hover = ""
        self._paint()

    def clear(self) -> None:
        self._text = ""
        self._undo = False
        self._hover = ""
        self._paint()

    async def on_click(self, event: events.Click) -> None:
        """Left-clicking the active ` · u undo` suffix invokes undo on the main screen."""
        if (isinstance(event.button, bool) or event.button != 1
                or isinstance(event.x, bool) or isinstance(event.y, bool)
                or not isinstance(event.x, int) or not isinstance(event.y, int)):
            return
        if (len(self.app.screen_stack) != 1
                or self.screen is not self.app.screen
                or not self._text or not self._undo):
            return
        if event.y != self.styles.padding.top:
            return
        span = undo_suffix_span(self._text, self._undo, self._content_width())
        if span is None:
            return
        cx = event.x - self.styles.padding.left
        if span[0] <= cx < span[1]:
            event.stop()
            await self.app.run_action("undo")


# --- the counter (batch 2026-12-18-batch-01, incP0) ---------------------------------
def format_counter(n: int, m: int, y_part: bool, width: int) -> Text:
    """The counter's pure formatter: `▲ <n> without follow-up · <m> new  y notices`.

    `width` is the status row's content width (screen width - 2). Parts by width
    (>= 150: long, >= 100: medium, else short); P1 (`n`) and P2 (`m`) only while their
    count is above 0, P3 (`y`) only while `y_part` (a row exists and the counter is on
    the main screen). P1 and P2 joined by ` · `, two spaces before P3."""
    if width >= 150:
        p1, p2, p3 = f"▲ {n} without follow-up", f"{m} new", "y notices"
    elif width >= 100:
        p1, p2, p3 = f"▲ {n}", f"{m} new", "y notices"
    else:
        p1, p2, p3 = f"▲{n}", f"{m}", "y"
    out = Text(no_wrap=True)
    if n > 0:
        head = p1[:p1.index(str(n)) + len(str(n))]      # `▲ <n>` / `▲<n>`
        out.append(head, style=f"bold {HEX['over']}")
        out.append(p1[len(head):], style=HEX["over"])
    if m > 0:
        if n > 0:
            out.append(" · ", style=HEX["frame"])
        out.append(p2, style=f"bold {HEX['bright']}")
    if y_part:
        if n > 0 or m > 0:
            out.append("  ")
        out.append("y", style=f"bold {HEX['bright']}")
        out.append(p3[1:], style=HEX["mut"])
    return out


def outcome_room(content_width: int, counter_cells: int) -> int:
    """The `#statusline`'s content width beside the counter span `#counter` (the
    counter's cells plus one padding cell each side); the whole row's content width with
    no counter (E3-P0-5)."""
    return content_width - counter_cells - 2 if counter_cells > 0 else content_width


class Counter(Static):
    """`#counter`: the counter's own cell span at the right end of the status row.
    Not displayed while its text is empty."""

    DEFAULT_CSS = """
    Counter {
        height: 1;
        width: auto;
        padding: 0 1;
        background: #0b0f17;
        color: #e6edf3;
        display: none;
    }
    """

    cells: int = 0          # the painted counter's cells; 0 while not displayed

    def __init__(self, *, id: str | None = None) -> None:
        super().__init__("", id=id, markup=False)

    def _paint(self) -> None:
        make = getattr(self.app, "_counter_text", None)
        text = make(self.screen) if make is not None else Text("")
        self.update(Text.assemble(text))        # a Text piece, never parsed (LLR-401.1)
        self.display = bool(text.plain)
        self.cells = text.cell_len if text.plain else 0
        # the outcome beside it is re-cut to the room this span leaves, in this same call
        if self.parent is not None:
            for line in self.parent.query(StatusLine):
                line._paint()

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    async def on_click(self, event: events.Click) -> None:
        """Left-clicking the visible counter toggles the notice tray on the main screen."""
        if (isinstance(event.button, bool) or event.button != 1
                or isinstance(event.x, bool) or isinstance(event.y, bool)
                or not isinstance(event.x, int) or not isinstance(event.y, int)):
            return
        if (len(self.app.screen_stack) != 1
                or self.screen is not self.app.screen
                or not self.display or self.cells <= 0):
            return
        if event.y != self.styles.padding.top:
            return
        cx = event.x - self.styles.padding.left
        if 0 <= cx < self.cells:
            event.stop()
            await self.app.run_action("tray")


class StatusRow(Horizontal):
    """The status line's row: `#statusline` (the outcome) beside `#counter`."""

    DEFAULT_CSS = """
    StatusRow {
        height: 1;
        width: 1fr;
        background: #0b0f17;
    }
    """

    def compose(self) -> ComposeResult:
        yield StatusLine(id="statusline")
        yield Counter(id="counter")

    def on_resize(self, _event) -> None:
        for counter in self.query(Counter):
            counter._paint()
