"""The notice tray (batch 2026-12-18-batch-01, incP0).

Every `notify` call and every status-line outcome is kept as a `Notice` in a
session-only `Tray`; a notice says itself once as a one-line toast row on its
screen's toast seat; the panel (`y`) lists the live groups (roadblocks without
follow-up, follow-ups due today, unreadable boards) and then this session's
notices. This module holds the pure formatters and the two small widgets
(`NoticeLine`, `TrayPanel`); the wiring is in `app.py` and the counter in
`ribbon.py`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import NamedTuple

from rich.console import Console
from rich.text import Text
from textual import events
from textual.markup import to_content
from textual.widget import Widget
from textual.widgets import Static

from . import entries, models
from .models import strip_controls
from .views import HEX, clip, silent_wd, vis

NOTICES_MAX = 1000            # notices kept; the oldest goes first
NOTICE_TEXT_MAX = 1000        # cells kept of a notice's one-line text
TOAST_SECONDS = 6             # how long a toast row shows
TOAST_MIN = 60                # the toast's least room before it may cover the date and cities
LEAD_CELLS = 10               # the Ribbon's padding, the leading space and HH:MM:SS: never covered
PANEL_W = 56                  # the side panel's width, its border and padding included
PANEL_SIDE_MIN = 120          # from this terminal width the panel sits on the right
PANEL_GUTTER = 3              # left border (1) + padding (1 + 1)
WRAP_LINES = 4                # the cursor notice row's wrapped text lines at most
TOAST_BG = "#1b2431"          # the command palette's highlighted option
CURSOR_BG = "#1b2431"

GLYPH = {"information": ("•", "mut"), "warning": ("!", "amber"),
         "error": ("✗", "over"), "outcome": ("✓", "done")}
START_GLYPH = ("▲", "over")
TOAST_SUFFIX = "  · y "
OFF_MAIN_SUFFIX = " "         # no `y` hint where `y` is not the tray's key (E3-P0-11)
UNDO_SUFFIX = " · u undo"


class Target(NamedTuple):
    """Where a notice goes: the conductor's field order (I-P0-2, E3-P0-15)."""
    board_path: str
    project_id: str | None
    kind: str                 # "task", "stage" or "entry"
    id: str


@dataclass
class Notice:
    at: datetime
    severity: str             # information | warning | error | outcome
    source: str
    text: str
    board: str
    target: Target | None = None
    undo: bool = False
    seen: bool = False


@dataclass(frozen=True)
class LiveRow:
    """One roadblock of the live groups."""
    board: str
    path: str
    project_id: str
    project: str
    entry_id: str
    text: str
    owner: str
    stage: str
    last_note: str
    next: str | None
    silent_days: int | None
    silent_wd: int | None = None    # working days on the roadblock's own board (R-OWN-9-2)

    @property
    def target(self) -> Target:
        return Target(self.path, self.project_id, "entry", self.entry_id)


class BadBoard(NamedTuple):
    board: str
    state: str                # "file missing" | "file unreadable"


@dataclass(frozen=True)
class LiveGroups:
    silent: tuple[LiveRow, ...] = ()
    due_today: tuple[LiveRow, ...] = ()
    bad: tuple[BadBoard, ...] = ()

    @property
    def any(self) -> bool:
        return bool(self.silent or self.due_today or self.bad)


# ---- one-line form -----------------------------------------------------------------
def one_line(value: str) -> str:
    """`models.strip_controls`, split at newlines, each line's whitespace runs made
    one space and trimmed, empty lines dropped, the lines joined with ` · `."""
    lines = strip_controls(str(value)).split("\n")
    return " · ".join(" ".join(ln.split()) for ln in lines if ln.split())


def kept_text(message: str, markup: bool = True) -> str:
    """A notice's text: the plain text Textual's content markup reads (the raw message
    when it does not parse) for a markup-on call, the message as given otherwise; in
    one-line form, cut to 1,000 cells."""
    text = str(message)
    if markup:
        try:
            text = to_content(text).plain       # what the toolkit's own toast reads
        except Exception:
            text = str(message)
    return clip(one_line(text), NOTICE_TEXT_MAX)


def source_of(title: str) -> str:
    """A notice's source: the title's one-line form cut as the text is (E3-P0-17)."""
    return clip(one_line(title), NOTICE_TEXT_MAX)


# ---- the session list --------------------------------------------------------------
class Tray:
    """The session's notices, newest first, in memory only."""

    def __init__(self) -> None:
        self.notices: list[Notice] = []

    def record(self, notice: Notice) -> None:
        self.notices.insert(0, notice)
        del self.notices[NOTICES_MAX:]

    def unseen(self) -> int:
        return sum(1 for n in self.notices if not n.seen)

    def mark_seen(self) -> None:
        for n in self.notices:
            n.seen = True


# ---- the live groups ---------------------------------------------------------------
def _flat(value) -> str:
    return " ".join(str(strip_controls(value or "")).split())


def live_groups(lanes, today: date) -> LiveGroups:
    """G1 (open roadblocks without follow-up, then a row per missing or unreadable
    board) and G2 (follow-up due today) over `notice_lanes`' `(name, colour, board,
    state)` in order, archived projects left out."""
    silent, due, bad = [], [], []
    for name, _colour, board, state in lanes:
        if state or board is None:
            bad.append(BadBoard(_flat(name), state or "file unreadable"))
            continue
        cal = models.board_calendar(board)       # the lane's own board, once
        for p in board.projects:
            if p.archived:
                continue
            stage_names = {s.id: s.name for s in models.project_stages(p)}
            for rb in entries.open_roadblocks(p, today):
                if rb.silent_days is None and rb.next != today.isoformat():
                    continue
                owner = _flat(rb.owner)
                row = LiveRow(board=_flat(name), path=str(board.path), project_id=p.id,
                              project=_flat(p.name), entry_id=rb.entry.id,
                              text=_flat(rb.entry.text),
                              owner=f"@{owner}" if owner else "no owner",
                              stage=_flat(stage_names.get(rb.entry.stage, "no stage")),
                              last_note=rb.last_note, next=rb.next,
                              silent_days=rb.silent_days,
                              silent_wd=(silent_wd(rb.next, today, cal)
                                         if rb.silent_days is not None else None))
                (silent if rb.silent_days is not None else due).append(row)
    return LiveGroups(tuple(silent), tuple(due), tuple(bad))


# ---- the toast row -----------------------------------------------------------------
def toast_room(width: int, clock_cells: int) -> int:
    """The cells a toast row may hold: the clock row's free end less one gap cell, at
    least 60 cells, but never the local time."""
    return max(1, max(width - clock_cells - 1, min(TOAST_MIN, width - LEAD_CELLS - 1)))


def _distribute(plain: str, pieces: list[tuple[int, str]]) -> Text:
    """`plain` painted by consecutive pieces `(length, style)`; the last takes the rest."""
    out = Text()
    at = 0
    for i, (n, style) in enumerate(pieces):
        end = len(plain) if i == len(pieces) - 1 else min(len(plain), at + n)
        if end > at:
            out.append(plain[at:end], style=style)
        at = end
    return out


def _row(glyph: str, tone: str, source: str, text: str, suffix: str,
         suffix_pieces: list[tuple[str, str]], room: int) -> Text:
    bg = f" on {TOAST_BG}"
    prefix = f"▌ {glyph} "
    if source and text:
        body = f"{source}: {text}"
        body_pieces = [(len(source) + 1, HEX["hd"] + bg), (len(body) - len(source) - 1,
                                                            HEX["ink"] + bg)]
    else:
        body = source or text
        body_pieces = [(len(body), (HEX["hd"] if source else HEX["ink"]) + bg)]
    head = [(len(prefix), HEX[tone] + bg)]
    tail = [(len(s), st + bg) for s, st in suffix_pieces]
    full = prefix + body + suffix
    if vis(full) <= room:
        return _distribute(full, head + body_pieces + tail)
    fixed = vis(prefix) + vis(suffix)
    if room >= fixed + 1:
        out = _distribute(prefix, head)
        out.append_text(_distribute(clip(body, room - fixed), body_pieces))
        out.append_text(_distribute(suffix, tail))
        return out
    return _distribute(clip(full, room), head + body_pieces + tail)


def _suffix(main: bool, hint: str) -> tuple[str, list[tuple[str, str]]]:
    if not main:
        return OFF_MAIN_SUFFIX, [(OFF_MAIN_SUFFIX, HEX["dim"])]
    pieces = [("  · ", HEX["dim"]), ("y", f"bold {HEX['bright']}")]
    rest = hint[len("  · y"):]
    if rest:
        pieces.append((rest, HEX["dim"]))
    return hint, pieces


def toast_row(severity: str, source: str, text: str, room: int, main: bool) -> Text:
    """`▌ <glyph> <source>: <text>  · y ` (a one-space tail off the main screen), the
    body cut so the row fills `room` with the fixed parts whole, the whole row cut only
    when the room is narrower than they are."""
    glyph, tone = GLYPH.get(severity, GLYPH["information"])
    suffix, pieces = _suffix(main, TOAST_SUFFIX)
    return _row(glyph, tone, source, text, suffix, pieces, room)


def start_toast_row(n: int, room: int, main: bool) -> Text:
    """The start toast: `▲ <n> roadblock[s] without follow-up  · y lists it|them `."""
    glyph, tone = START_GLYPH
    hint = "  · y lists it " if n == 1 else "  · y lists them "
    suffix, pieces = _suffix(main, hint)
    return _row(glyph, tone, "", f"{n} roadblock{'' if n == 1 else 's'} without follow-up",
                suffix, pieces, room)


# ---- the panel ---------------------------------------------------------------------
class PanelLine(str):
    """One panel line: the plain text, exactly the panel's width in cells, and the
    styled `Text` it paints as."""
    styled: Text

    @classmethod
    def of(cls, text: Text) -> "PanelLine":
        line = str.__new__(cls, text.plain)
        line.styled = text
        return line

    @property
    def plain(self) -> str:
        return str(self)


def _line(pieces: list[tuple[str, str]], w: int, on: bool) -> PanelLine:
    t = Text()
    for s, style in pieces:
        t.append(s, style=style or None)
    pad = w - t.cell_len
    if pad > 0:
        t.append(" " * pad)
    elif pad < 0:
        t.truncate(w, overflow="crop")      # a narrow panel shows what fits (E5-B8-5)
    if on:
        t.stylize(f"on {CURSOR_BG}")
    return PanelLine.of(t)


def _title(w: int) -> PanelLine:
    left, right = "NOTICES", "↑↓ ↵ go · y esc close"
    bold = f"bold {HEX['bright']}"
    if vis(left) + 1 + vis(right) <= w:
        gap = w - vis(left) - vis(right)
        return _line([(left, bold), (" " * gap, ""), (right, HEX["mut"])], w, False)
    return _line([(clip(left, w), bold)], w, False)


def _rule(pieces: list[tuple[str, str]], w: int) -> PanelLine:
    """`── <title> ───…` exactly `w` cells in `frame` (the board's section rule, built from
    explicit pieces): the title cut when it does not fit, as `views._frame_rule` does."""
    frame = HEX["frame"]
    head = 3 + sum(vis(s) for s, _ in pieces) + 1
    if head > w:
        title = "".join(s for s, _ in pieces)
        pieces = [(clip(title, max(0, w - 4)), f"bold {HEX['bright']}")]
        head = 3 + vis(pieces[0][0]) + 1
    out = [("── ", frame)] + pieces + [(" ", ""), ("─" * max(0, w - head), frame)]
    return _line(out, w, False)


def _roadblock_lines(x: LiveRow, kind: str, w: int, on: bool) -> list[PanelLine]:
    head, right = ("▲ ", f"{x.silent_wd}wd silent") if kind == "silent" else \
        ("◇ ", "follow-up today")
    tone = HEX["over"] if kind == "silent" else HEX["amber"]
    room = w - vis(head) - vis(right) - 1
    text = clip(x.text, max(1, room))
    gap = " " * max(1, w - vis(head) - vis(text) - vis(right))
    out = [_line([(head, tone), (text, HEX["ink"]), (gap, ""), (right, tone)], w, on),
           _line([("  " + clip(f"{x.owner} · {x.stage} · {x.project} · {x.board}", w - 2),
                   HEX["mut"])], w, on)]
    if on:
        bits = "last note " + _day_label(x.last_note)
        if kind == "silent" and x.next:
            bits += " · follow-up was due " + _day_label(x.next)
        out.append(_line([("  " + clip(bits, w - 2), HEX["dim"])], w, on))
    return out


def _day_label(iso: str) -> str:
    try:
        return entries.day_label(date.fromisoformat(iso))
    except (TypeError, ValueError):
        return str(iso)


def _at_label(n: Notice, today: date) -> str:
    hhmm = n.at.strftime("%H:%M")
    return hhmm if n.at.date() == today else f"{entries.mon_d(n.at.date())} {hhmm}"


def _notice_lines(n: Notice, w: int, on: bool, undo_shown: bool,
                  today: date) -> list[PanelLine]:
    glyph, tone = GLYPH.get(n.severity, GLYPH["information"])
    lead = f"{_at_label(n, today)} "
    glead = f"{glyph} "
    body = (f"{n.source}  " if n.source else "") + n.text
    suffix = UNDO_SUFFIX if undo_shown else ""
    room = max(1, w - vis(lead) - vis(glead))     # never 0: the wrap raises (E5-B8-5)
    if not on:
        text = clip(body, room - vis(suffix)) + suffix
        return [_line([(lead, HEX["mut"]), (glead, HEX[tone]), (text, HEX["ink"])], w, on)]
    wrapped = [ln.plain.rstrip() for ln in
               Text(body + suffix).wrap(Console(width=room, legacy_windows=False), room)]
    if len(wrapped) > WRAP_LINES:
        wrapped = wrapped[:WRAP_LINES]
        wrapped[-1] = clip(wrapped[-1] + "…", room)
    indent = " " * (vis(lead) + vis(glead))
    out = [_line([(lead, HEX["mut"]), (glead, HEX[tone]), (wrapped[0], HEX["ink"])], w, on)]
    out += [_line([(indent + x, HEX["ink"])], w, on) for x in wrapped[1:]]
    where = n.board + (" · ↵ goes there" if n.target else "")
    out.append(_line([(indent + clip(where, room), HEX["dim"])], w, on))
    return out


def panel_lines(live: LiveGroups, notices: list[Notice], cursor: int, width: int,
                today: date, undo_notice: Notice | None
                ) -> tuple[list[PanelLine], list[int | None]]:
    """The panel's lines, each exactly `width` cells, and the row each line belongs to
    (`None` for the title and the rules). Rows: G1 (roadblocks, then bad boards), G2,
    G3 (the notices, newest first); the cursor row is expanded."""
    w = max(1, width)
    lines: list[PanelLine] = [_title(w)]
    row_of_line: list[int | None] = [None]
    k = 0

    def add(ls: list[PanelLine]) -> None:
        nonlocal k
        lines.extend(ls)
        row_of_line.extend([k] * len(ls))
        k += 1

    def rule(pieces: list[tuple[str, str]]) -> None:
        lines.append(_rule(pieces, w))
        row_of_line.append(None)

    if live.silent or live.bad:
        rule([(f"WITHOUT FOLLOW-UP {len(live.silent)}", f"bold {HEX['over']}")])
        for x in live.silent:
            add(_roadblock_lines(x, "silent", w, cursor == k))
        for b in live.bad:
            add([_line([(clip(f"{b.board}: {b.state}", w), HEX["ink"])], w, cursor == k)])
    if live.due_today:
        rule([(f"FOLLOW-UP DUE TODAY {len(live.due_today)}", f"bold {HEX['amber']}")])
        for x in live.due_today:
            add(_roadblock_lines(x, "due", w, cursor == k))
    if notices:
        rule([(f"THIS SESSION {len(notices)}", f"bold {HEX['bright']}"),
              (" · newest first", HEX["mut"])])
        for n in notices:
            add(_notice_lines(n, w, cursor == k, n is undo_notice, today))
    if k == 0:
        lines.append(_line([("  no notices this session", HEX["dim"])], w, False))
        row_of_line.append(None)
    return lines, row_of_line


def panel_window(row_of_line: list[int | None], cursor: int, height: int) -> list[int]:
    """The line indices the panel shows in `height` rows: the title pinned, the list
    scrolled just enough to show every line of the cursor row (from the top when it
    fits)."""
    room = max(0, height - 1)
    body = list(range(1, len(row_of_line)))
    idx = [i for i in body if row_of_line[i] == cursor]
    top = 0
    if idx and (idx[-1] - 1) >= room:
        top = idx[-1] - 1 - room + 1
    if idx and (idx[0] - 1) < top:
        top = idx[0] - 1
    return [0] + body[top:top + room]


# ---- the widgets ---------------------------------------------------------------------
class NoticeLine(Static):
    """A screen's toast row: one line on the screen's toast seat, on its own layer, sized
    to its text and pushed right by its left margin so its last cell is the screen's last
    column. It never takes a row from the screen (`dock`, own layer)."""

    DEFAULT_CSS = """
    NoticeLine {
        layer: _loading;
        dock: bottom;
        height: 1;
        width: auto;
        display: none;
    }
    """

    def __init__(self) -> None:
        super().__init__("", markup=False)
        self.deadline: float | None = None
        self._timer = None
        self._size_at_show: tuple[int, int] | None = None
        self._held: tuple | None = None     # a row waiting for its screen's next paint

    def show_row(self, row: Text, clock_seat: bool, screen=None, *,
                 after_paint: bool = False) -> None:
        """Show `row` on the seat; its 6 s count from now. `after_paint` (a row another screen
        of the stack has just ended, E3-P0-2): the row is held until `screen` has painted what
        is pending — the ended row's cells — so the two never share a frame; a row shown while
        one is held is held too, and replaces it."""
        screen = screen or self.screen
        deadline = self.app._tray_clock() + TOAST_SECONDS
        if after_paint or self._held is not None:
            self._held = (row, clock_seat, screen, deadline)
            self._size_at_show = tuple(self.app.size)
            screen.call_after_refresh(self._show_held)
            return
        self._paint_row(row, clock_seat, screen, deadline)

    def _show_held(self) -> None:
        held, self._held = self._held, None
        if held is not None:
            self._paint_row(*held)

    def _paint_row(self, row: Text, clock_seat: bool, screen, deadline: float) -> None:
        app = self.app
        width = screen.size.width
        self.update(Text.assemble(row))     # a Text piece, never parsed (LLR-401.1)
        self.styles.margin = (0, 0, 2 if clock_seat else 0, max(0, width - row.cell_len))
        self.deadline = deadline
        self._size_at_show = tuple(app.size)
        if self._timer is not None:
            self._timer.stop()
        self._timer = app.set_timer(TOAST_SECONDS, self.check)
        self.display = True

    def check(self) -> None:
        if self.deadline is not None and self.app._tray_clock() >= self.deadline:
            self.expire()

    def expire(self) -> None:
        """Remove the row (and a held one): its seat paints as with no notice."""
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        self.deadline = None
        self._held = None
        self.display = False

    def expire_on_resize(self, size) -> None:
        """A resize to another size ends the row: its margin was set for the old width."""
        if ((self.deadline is not None or self._held is not None)
                and tuple(size) != self._size_at_show):
            self.expire()


class TrayPanel(Widget):
    """`#tray`: the notice panel. It paints `panel_lines` at its content width in the
    rows it has; a click on a line is `↵` on the line's row."""

    DEFAULT_CSS = f"""
    TrayPanel {{
        dock: right;
        display: none;
        width: {PANEL_W};
        border-left: solid {HEX['frame']};
        padding: 0 1;
        background: #0d1117;
    }}
    TrayPanel.-full {{
        width: 1fr;
    }}
    """

    def __init__(self, *, id: str | None = None) -> None:
        super().__init__(id=id)
        self._shown: list[int] = []
        self._row_of_line: list[int | None] = []

    def render(self) -> Text:
        app = self.app
        width = self.content_size.width or max(1, self.size.width - PANEL_GUTTER)
        height = self.content_size.height or self.size.height or 1
        live, notices, cursor, today, undo = app._tray_panel_data()
        lines, row_of_line = panel_lines(live, notices, cursor, width, today, undo)
        self._row_of_line = row_of_line
        self._shown = panel_window(row_of_line, cursor, height)
        return Text("\n").join(lines[i].styled for i in self._shown)

    def on_click(self, event: events.Click) -> None:
        if event.button != 1 or not 0 <= event.y < len(self._shown):
            return
        row = self._row_of_line[self._shown[event.y]]
        if row is not None:
            event.stop()
            self.app._tray_click(row)
