"""The Plan view (batch 2026-12-18-batch-01, incP2): `p` on a project with no stage opens a
full screen where the owner types its stages, one per line, and each typed line has its bar
on its own row at the right, redrawn once the typing pauses.

The grammar, the sizing ladder and the scheduling are P1's (`taskboard/plan.py`); this
module reads the text through them and paints the result. It reads no board file while open
(the index of finished stages and the solo slots are built once, when the Plan opens) and
writes none (the keep is P3's). Every renderer returns a Rich `Text` built from pieces
(`Text()`, `Text.assemble`, `append`), never a markup parser over a typed or stored string
(LLR-5846.3), and every stored or typed string goes through `views._plain_line` and a cell
cut before it is painted (E3-P2-12).

Requirements: HLR-5840..HLR-5847, HLR-5852 (`incP2/01-requirements.md`).
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from datetime import date, timedelta
from typing import NamedTuple

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Static, TextArea
from textual.widgets.text_area import Edit, EditResult

from . import dates, entries, models, plan, views
from .keymap import key_line
from .ribbon import Ribbon, StatusLine, StatusRow
from .views import HEX

# --- constants ------------------------------------------------------------------------------
IDLE_MS = 120                   # the preview runs once this long after the last key (R-E3-B8-6)
TEXT_MAX = 20_000               # characters the field takes (LLR-5846.1)
FIELD_MIN_ROWS = 8
HEAD_ROWS = 5                   # header, legend, month row, day row, project row
BOTTOM_ROWS = 3                 # clock row, status line, key line
FOOT_MIN_ROWS = 2
GANTT_MIN = 10                  # the gantt field's least width (LLR-5841.8)
EMPTY_AXIS_DAYS = 60            # the empty text's axis: TODAY to TODAY + 60 days
BUSY_REACH_DAYS = 21            # a slot is on the axis when it starts before the finish + 21
CURSOR_LINE_BG = "#161b22"      # the cursor line's bar area (as the field's own cursor line)
WHERE_NAME = 22                 # the WHERE rows' step name, in cells
CUE_TYPED = 18                  # the HOW TO WRITE IT rows' typed form, in cells
NOTICE_TITLE = "Plan"

# --- the copy (every fixed text; exact, `incP2/examples/examples.json` `copy`) ----------------
# (the legend's copy is written once, in `legend_text`'s pieces: E5-B8-6)
HINT = "← type the project's stages, one per line — no dates, no sizes needed"
TASK_CHIP = "task"
DEADLINE_CHIP = "deadline"
READBACK_NONE = ("a stage per line · - task · ! solo · | alongside · 3d / 2w size · "
                 "~ size from history · by <day> deadline")
NO_CLEAR = "no start day clears the solo slots"
PREVIEW_FAILED = "plan preview failed: "
OVERFLOW = "… {n} more rows: a taller window shows every source; the cursor line's is above"
UNREADABLE_ONE = "1 board could not be read: its finished stages are not counted"
UNREADABLE_MANY = "{n} boards could not be read: their finished stages are not counted"
CUES = (("Diseño", "a stage; with no size it takes one from finished stages (~)"),
        ("Desarrollo 3w", "a size: 3 or 3d working days, 2w weeks"),
        # R-E4-B8-13: the cue is English (`test_english`), the owner's `Fase 2 ~` reads the same
        ("Phase 2 ~", "a name that ends in a number: ~ takes the size from history"),
        ("  - Mockups", "a task inside the stage above"),
        ("! QA", "solo: never overlaps another solo stage, here or in another project"),
        ("| Integración", "runs alongside the stage above"),
        ("by mar 26", "a deadline: the plan is laid back from it"))
REFUSE_NOT_KANBAN = "The Plan opens from the kanban: press 4, select a card of the project, then p."
REFUSE_NO_PROJECT = "Select a card of a project, or focus a project with F, then p."
REFUSE_HAS_STAGES = "{name} already has stages: the Plan opens on a project without stages."
TEXT_CAP = "The Plan takes at most 20,000 characters — the edit was not made."

# `ctrl+s` is bound here and drawn here; its action `keep` is P3's. `alt+7`..`alt+9` are not
# bound: Windows Terminal delivers them as `¶ • ª` (LLR-5845.7).
KEY_PAIRS = [("ctrl+s", "Keep"), ("esc", "Close · the draft waits"), ("alt+1…6", "Size"),
             ("alt+0", "Size from history ~"), ("alt+s", "Solo"), ("↵", "New line")]


# --- the shape of the screen ----------------------------------------------------------------
class PlanWidths(NamedTuple):
    """The columns: field | gutter | size chip | gutter | gantt field | gutter | end chip."""
    field: int
    chip: int
    end: int
    gantt: int

    @property
    def label(self) -> int:
        """The label column of the ruler and the foot: the field, a gutter and the chip."""
        return self.field + self.chip + 1

    @property
    def bars(self) -> int:
        """The width of one bar row (`#pv-bars`): gutter, chip, gutter, gantt, gutter, end."""
        return 1 + self.chip + 1 + self.gantt + 1 + self.end


def plan_widths(width: int) -> PlanWidths:
    """The width tiers (LLR-5841.2, .8): field 34/30/24 and chip 10/9/8 by width ≥ 150 /
    ≥ 100 / less, the end chip 7 from 100 columns else 6, the gantt field the rest after
    three gutters and never under `GANTT_MIN`: under 80 columns the 80 tier stays and the
    terminal clips what passes."""
    if width >= 150:
        fld, chip = 34, 10
    elif width >= 100:
        fld, chip = 30, 9
    else:
        fld, chip = 24, 8                      # 8 cells: `deadline` whole (LLR-5908.1)
    end = 7 if width >= 100 else 6
    return PlanWidths(fld, chip, end, max(GANTT_MIN, width - fld - chip - end - 3))


def field_height(lines: int, height: int) -> int:
    """The field's rows (LLR-5841.3): the text's lines and one more, at least 8, at most what
    leaves the foot two rows."""
    return max(FIELD_MIN_ROWS, min(lines + 1, height - HEAD_ROWS - BOTTOM_ROWS - FOOT_MIN_ROWS))


def clean_paste(text: str) -> str:
    """A paste as the field takes it (LLR-5846.2): CR LF and CR read as LF, every other control
    character removed by the shipped `models.strip_controls` (tab and newline kept)."""
    return models.strip_controls(text.replace("\r\n", "\n").replace("\r", "\n"))


# --- the reading ----------------------------------------------------------------------------
@dataclass(frozen=True)
class PlanReading:
    """The Plan's reading of its text. `kinds` maps a 1-based line number to `("stage", i)`,
    `("task", i)` (`i` the index of the row it belongs to), `("deadline", -1)` or
    `("problem", -1)`; any other line is plain. `finished` is the index built once on mount,
    `slots` P1's `busy_solo` (on mount and at the date change)."""
    text: str
    plan: plan.PlanText
    sizes: tuple
    schedule: plan.Schedule
    kinds: dict
    finished: tuple
    slots: tuple
    cal: object
    today: date
    board_key: str


def read_text(text: str, today: date, finished, slots, cal, board_key: str) -> PlanReading:
    """P1's `read_plan`, `size_of` for each step and `schedule`, and the line-kind map. Total
    over any text P1 reads; reads no file."""
    pt = plan.read_plan(text, today)
    sizes = tuple(plan.size_of(step, finished, board_key) for step in pt.steps)
    sch = plan.schedule(pt.steps, sizes, slots, cal, today, pt.deadline)
    kinds: dict = {}
    for i, row in enumerate(sch.rows):
        kinds[row.step.line_no] = ("stage", i)
        for ln in row.step.task_lines:
            kinds[ln] = ("task", i)
    if pt.deadline_line is not None:
        kinds[pt.deadline_line] = ("deadline", -1)
    for ln, _msg in pt.problems:
        kinds[ln] = ("problem", -1)
    return PlanReading(text, pt, sizes, sch, kinds, tuple(finished), tuple(slots), cal, today,
                       board_key)


def readable_boards(app) -> tuple[list, int]:
    """`(key, name, board, models.board_calendar(board))` for the open board as held and for
    every other active registry board that `read_board_quiet` reads (one read each, regular
    files only), and the count of the others that cannot be read (LLR-5844.2, .3, .8). The
    key is the registry id, or the path when the open board is unlisted."""
    from . import app as app_module            # lazy: app imports this module
    board = app._real_board()
    key = app.board_id if app.board_id is not None else str(board.path)
    quads = [(key, app._board_name(), board, models.board_calendar(board))]
    unreadable = 0
    for entry in app.registry.active():
        if entry.id == app.board_id:
            continue
        other, _state = app_module.read_board_quiet(entry.path)
        if other is None:
            unreadable += 1
            continue
        quads.append((entry.id, entry.name, other, models.board_calendar(other)))
    return quads, unreadable


# --- small pieces ---------------------------------------------------------------------------
def _st(key: str, bold: bool = False) -> str:
    return f"bold {HEX[key]}" if bold else HEX[key]


def _lit(text, width: int) -> str:
    """A stored or typed string as one plain line cut to `width` cells (`…` when cut)."""
    return views._stage_cut(text, width)


def _pad(row: Text, width: int) -> Text:
    """`row` exactly `width` cells: padded, or cut when it is wider."""
    out = row.copy()
    out.truncate(max(0, width), overflow="crop", pad=True)
    out.no_wrap = True
    out.end = ""
    return out


def _piece(*parts) -> Text:
    return Text.assemble(*parts, no_wrap=True, end="")


def _stack(rows: list) -> Text:
    """Rows one under another (a newline between)."""
    parts: list = []
    for i, row in enumerate(rows):
        if i:
            parts.append("\n")
        parts.append(row)
    return Text.assemble(*parts, no_wrap=True, end="")


def _plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def _would_start(row, cal) -> date:
    """The day a waiting row would have started: its start less its wait in working days
    (IP-5, item (d))."""
    try:
        return dates.add_workdays(row.start, -row.wait, cal)
    except (OverflowError, ValueError):
        return row.start


def _span(reading: PlanReading):
    """`(start, finish, working days)` of the plan, or None with no row."""
    rows = reading.schedule.rows
    if not rows:
        return None
    a, z = min(r.start for r in rows), max(r.end for r in rows)
    return a, z, dates.workdays_between(a - timedelta(days=1), z, reading.cal)


def _deadline_tone(reading: PlanReading) -> str:
    """The deadline marks' tone key: `over` when the plan does not fit, else `bright`."""
    return "over" if reading.schedule.fits is False else "bright"


def plan_axis(reading: PlanReading, field_w: int, today: date, slots=None):
    """The Plan's axis (LLR-5841.5, LLR-5846.4): the shipped fitted axis over TODAY, every
    row's start and end, the deadline and each solo slot that starts before the finish + 21
    days, one day before and two days after, every day clamped to the calendar's limits less
    8 days as the stage gantt clamps (`_stage_axis`); the empty text: TODAY to TODAY + 60."""
    slots = reading.slots if slots is None else slots
    floor, ceiling = date.min + views.STAGE_AXIS_ROOM, date.max - views.STAGE_AXIS_ROOM

    def clamp(d: date) -> date:
        return min(max(d, floor), ceiling)

    rows = reading.schedule.rows
    days = [clamp(today)]
    if rows:
        for r in rows:
            days += [clamp(r.start), clamp(r.end)]
    else:
        days.append(clamp(today + timedelta(days=EMPTY_AXIS_DAYS)))
    if reading.plan.deadline is not None:
        days.append(clamp(reading.plan.deadline))
    finish = max(days)
    for a, z, _label in slots:
        if clamp(a) <= finish + timedelta(days=BUSY_REACH_DAYS):
            days += [clamp(a), clamp(z)]
    lo, hi = min(days) - timedelta(days=1), max(days) + timedelta(days=2)
    return views.gantt_axis(field_w, today, lo, hi, lo)


# --- the head -------------------------------------------------------------------------------
def header_text(project, n_tasks: int, chip, reading: PlanReading, width: int) -> Text:
    """The header row (LLR-5843.1, .2): the board's chip, `◆ PLAN · `, the project, its task
    count; at the right `plan finish …`, `start by … · deadline …` or `▲ <k> wd past the
    deadline`, then ` · <E> of <S> sizes ~`; the right part is dropped when it does not
    fit (the shipped `views.header` rule)."""
    hue = views._stage_hue(project)
    name = _lit(getattr(project, "name", ""), 60)
    title = _piece(views.board_chip_text(chip), ("◆ PLAN · ", _st("bright", True)),
                   (name, _st(hue, True)),
                   (f" · {_plural(n_tasks, 'task')}, no stages", HEX["mut"]))
    right = Text(no_wrap=True, end="")
    span = _span(reading)
    if span is not None:
        a, z, wd = span
        sch, deadline = reading.schedule, reading.plan.deadline
        if deadline is None:
            right.append("plan finish ", HEX["mut"])
            right.append(entries.day_label(z), _st("bright", True))
            right.append(f" · {wd} wd", HEX["mut"])
        elif sch.fits:
            right.append("start by ", HEX["mut"])
            right.append(entries.day_label(sch.latest_start), _st("bright", True))
            right.append(f" · deadline {entries.mon_d(deadline)}", HEX["mut"])
        else:
            right.append(f"▲ {sch.short} wd past the deadline", _st("over", True))
        est = sum(1 for z_ in reading.sizes if z_.estimated)
        if est:
            right.append(f" · {est} of {len(reading.sizes)} sizes ~", HEX["mut"])
    tvis, rvis = title.cell_len, right.cell_len
    if tvis + rvis + 3 > width:
        right, rvis = Text(), 0
    if tvis + 2 > width:
        return _pad(title, width)
    return _pad(_piece(title, " " * max(1, width - tvis - rvis - 1), right, " "), width)


def legend_text(width: int, hue: str = "dim") -> Text:
    """The legend row (LLR-5841.1, LLR-5852.2): `STEPS · one per line` and, right-aligned,
    the full key, else the short one, else nothing, by what fits."""
    left = _piece((" ", ""), ("STEPS", _st("bright", True)),
                  (" · one per line", HEX["mut"]))

    def key(full: bool) -> Text:
        # E4-P23-5: no second person (test_prism_laws' register law; R-E4-B8-13's rule: a law
        # guard gets no exemption, the copy changes)
        if full:
            return _piece(("┣━┫", HEX[hue]), (" typed size  ", HEX["dim"]),
                          ("┣╍┫", HEX[hue]), (" ~ from finished stages  ", HEX["dim"]),
                          ("┄", HEX["soon"]), (" waits for a solo slot  ", HEX["dim"]),
                          ("▼", _st("bright", True)), (" deadline", HEX["dim"]))
        return _piece(("┣━┫", HEX[hue]), (" typed  ", HEX["dim"]), ("┣╍┫", HEX[hue]),
                      (" ~  ", HEX["dim"]), ("┄", HEX["soon"]), (" waits  ", HEX["dim"]),
                      ("▼", _st("bright", True)))

    right = key(True)
    if left.cell_len + right.cell_len + 3 > width:
        right = key(False)
    if left.cell_len + right.cell_len + 3 > width:
        right = Text()
    gap = max(1, width - left.cell_len - right.cell_len - 1) if right.cell_len else 0
    return _pad(_piece(left, " " * gap, right, " " if right.cell_len else ""), width)


def ruler_texts(ax, today: date, deadline: date | None, fits, widths: PlanWidths,
                width: int) -> list[Text]:
    """The month row and the day row (LLR-5841.5): the shipped ruler on the Plan's axis, the
    label `today <Ddd Mon D>` right-aligned in the label column, `▼` on the month row at the
    deadline's cell (bright when the plan fits, `over` when not)."""
    marks: dict = {}
    if deadline is not None:
        x = ax.cell(deadline)
        if 0 <= x < ax.w:
            marks[x] = ("▼", "over" if fits is False else "bright")
    month, day = views.gantt_ruler_texts(ax, today, marks)
    cut = views.fit(f"today {entries.day_label(today)}", widths.label - 1, "right")
    body = cut.lstrip()                 # only the words are accent: the padding is blank
    label = _piece(cut[:len(cut) - len(body)], (body, HEX["accent"]), " ")
    tail = " " * (widths.end + 1)
    return [_pad(_piece(label, " ", month, tail), width),
            _pad(_piece(" " * widths.label, " ", day, tail), width)]


def project_row(project, reading: PlanReading, ax, widths: PlanWidths, today: date,
                geo=None) -> Text:
    """The project row (LLR-5842.6): `▾ <project>` in its hue, the chip `<wd>wd`, `●` at the
    plan's start cell, `─` through, `┤` at its finish, the end chip bright; with no row the
    label and the blank ground only."""
    hue = views._stage_hue(project)
    geo = geo or (ax.guides(), ax.weekends())
    label = _piece((" ▾ ", HEX[hue]),
                   (_lit(getattr(project, "name", ""), widths.field - 3), _st(hue, True)))
    cells = [(" ", "dim")] * ax.w
    chip, end = " " * widths.chip, " " * widths.end
    span = _span(reading)
    if span is not None:
        a, z, wd = span
        x0, x1 = ax.cell(a), ax.end_cell(z)
        for x in range(max(0, x0), min(ax.w, x1 + 1)):
            cells[x] = ("─", hue)
        if 0 <= x0 < ax.w:
            cells[x0] = ("●", hue)
        if 0 <= x1 < ax.w:
            cells[x1] = ("┤", hue)
        chip = views.fit(f"{wd}wd", widths.chip, "right")
        end = views.fit(entries.mon_d(z), widths.end, "right")
    return _piece(_pad(label, widths.field), " ", (chip, HEX["mut"]), " ",
                  views.gantt_field_text(cells, ax, *geo), " ", (end, HEX["bright"]))


# --- the bars -------------------------------------------------------------------------------
def _chip_text(row, width: int) -> Text:
    """A stage's size chip right-aligned: `<n>d` bold bright typed, `~` muted and `<n>d` for an
    estimated size, ` !` bold for a solo one (LLR-5842.1, .2)."""
    z = row.size
    if z.estimated:
        parts = [("~", HEX["mut"]), (f"{z.days}d", HEX["hd"])]
    else:
        parts = [(f"{z.days}d", _st("bright", True))]
    if row.step.solo:
        parts += [" ", ("!", _st("hd", True))]
    body = Text.assemble(*parts, no_wrap=True, end="")
    return _piece(" " * max(0, width - body.cell_len), body)


def line_row(line_no: int, reading: PlanReading, ax, hue: str, widths: PlanWidths,
             today: date, cursor: bool, geo=None) -> Text:
    """One bar row by the line's kind (LLR-5842.1–.5, LLR-5844.7): a stage's chip, bar (`━`
    typed, `╍` estimated), `┄` wait run and end chip; a task's `╶─╴` on its stage's cells; the
    deadline's `▼` and chip; a problem's `? <message>`; a plain line's ground; on
    `CURSOR_LINE_BG` when `cursor`. Past the text the caller draws a blank row."""
    geo = geo or (ax.guides(), ax.weekends())
    kind, idx = reading.kinds.get(line_no, ("plain", -1))
    deadline = reading.plan.deadline
    tone = "bold:" + _deadline_tone(reading)
    chip, end = Text(" " * widths.chip), Text(" " * widths.end)
    cells = [(" ", "dim")] * ax.w
    if kind == "problem":
        msg = next((m for ln, m in reading.plan.problems if ln == line_no), "")
        room = widths.chip + 1 + widths.gantt + 1 + widths.end
        row = _piece(" ", (views.fit(_plain("? " + msg), room), HEX["over"]))
        return _finish(row, widths, cursor)
    if kind == "stage":
        row = reading.schedule.rows[idx]
        fill = "╍" if row.size.estimated else "━"
        cells = views.stage_cells(ax, row.start, row.end, hue, today, fill)
        chip = _chip_text(row, widths.chip)
        end = _piece((views.fit(entries.mon_d(row.end), widths.end, "right"), HEX["mut"]))
        _guide(cells, ax, deadline, tone)
        if row.wait > 0:
            a, b = ax.cell(_would_start(row, reading.cal)), ax.cell(row.start)
            for x in range(max(0, a), min(ax.w, b)):
                if cells[x][0] == " ":
                    cells[x] = ("┄", "soon")
    elif kind == "task":
        row = reading.schedule.rows[idx]
        a, b = ax.cell(row.start), ax.end_cell(row.end)
        if a == b and 0 <= a < ax.w and ax.w >= 2:      # `╶╴` under a one-cell stage's `┣┫`
            a, b = (a, a + 1) if a + 1 < ax.w else (a - 1, a)
        for x in range(max(0, a), min(ax.w, b + 1)):
            cells[x] = ("─", "dim")
        if 0 <= a < ax.w:
            cells[a] = ("╶", "dim")
        if 0 <= b < ax.w:
            cells[b] = ("╴", "dim")
        chip = _piece((views.fit(TASK_CHIP, widths.chip, "right"), HEX["dim"]))
        _guide(cells, ax, deadline, tone)
    elif kind == "deadline" and deadline is not None:
        x = ax.cell(deadline)
        if 0 <= x < ax.w:
            cells[x] = ("▼", tone)
        chip = _piece((views.fit(DEADLINE_CHIP, widths.chip, "right"),
                       _st(_deadline_tone(reading), True)))
        end = _piece((views.fit(entries.mon_d(deadline), widths.end, "right"),
                      _st(_deadline_tone(reading), True)))
    else:
        _guide(cells, ax, deadline, tone)
    return _finish(_piece(" ", chip, " ", views.gantt_field_text(cells, ax, *geo), " ", end),
                   widths, cursor)


@functools.lru_cache(maxsize=8192)
def _plain_str(text: str) -> str:
    return views._plain_line(text)


def _plain(text) -> str:
    """A stored or typed string as one plain line (the shipped `views._plain_line`); the
    stored names repeat across rows, so the answer is kept for a `str`."""
    return _plain_str(text) if isinstance(text, str) else views._plain_line(text)


def _guide(cells: list, ax, deadline: date | None, tone: str) -> None:
    """`┊` at the deadline's cell on a row whose cell is blank (LLR-5842.4)."""
    if deadline is None:
        return
    x = ax.cell(deadline)
    if 0 <= x < ax.w and cells[x][0] == " ":
        cells[x] = ("┊", tone)


def _finish(row: Text, widths: PlanWidths, cursor: bool) -> Text:
    out = _pad(row, widths.bars)
    if cursor:
        out.stylize(f"on {CURSOR_LINE_BG}")
    return out


# --- the foot -------------------------------------------------------------------------------
def rule_text(title: list, width: int) -> Text:
    """`── ` + the title pieces + ` ` + `─` to the width (LLR-5843.4): a piece is `(text, "head")`
    bold bright, `(text, "tail")` muted or `(name, "name")` a stored name, drawn literally."""
    parts: list = [("── ", HEX["frame"])]
    for text, role in title:
        if role == "head":
            parts.append((text, _st("bright", True)))
        else:
            parts.append((_plain(text), HEX["mut"]))
    parts.append((" ", ""))
    head = Text.assemble(*parts, no_wrap=True, end="")
    if head.cell_len > width:
        head = _pad(head, max(0, width - 1))
        head.append(" ")
    return _pad(_piece(head, ("─" * max(0, width - head.cell_len), HEX["frame"])), width)


def _source(z, width: int, partial: bool = False) -> str:
    """Where a `~` comes from (LLR-5844.1): the median of the similar stages with their
    projects' days while it fits `width` cells, the board's median, or the default. With
    `partial` (a row the caller cuts with `…` anyway) a detail that does not fit is kept as
    far as `width` reaches. The detail is built piece by piece and stops once `width` is
    passed, so a basis of hundreds of stages costs what the row shows."""
    if z.rung == "similar":
        names: list = []
        seen: set = set()
        for f in z.basis:
            if f.stage in seen:
                continue
            seen.add(f.stage)
            name = _plain(f.stage)
            if name not in names:
                names.append(name)
            if len(names) > 2:
                break
        n = len(z.basis)
        head = (f"median of {n} finished {'stage' if n == 1 else 'stages'} like "
                + ", ".join(f"«{x}»" for x in names[:2]) + ("…" if len(names) > 2 else ""))
        room, used, pieces = width - views.vis(head), 0, []
        for f in z.basis:
            piece = f" · {_plain(f.project)} {f.days}"
            used += views.vis(piece)
            pieces.append(piece)
            if used > room:
                return head + "".join(pieces) if partial else head
        return head + "".join(pieces)
    if z.rung == "board":
        lo, hi = min(f.days for f in z.basis), max(f.days for f in z.basis)
        head = f"board median: {len(z.basis)} finished stages on {_plain(z.basis[0].board)}"
        tail = f" ({lo}–{hi} wd)"
        return head + tail if partial or views.vis(head + tail) <= width else head
    return "default: no finished stage to learn from"


def readback_text(line_no: int, reading: PlanReading, width: int) -> Text:
    """The cursor line's read-back (LLR-5843.3): `▸ ` and the line's words by kind, cut with `…`
    to the width."""
    sch = reading.schedule
    kind, idx = reading.kinds.get(line_no, ("plain", -1))
    if kind == "stage":
        r = sch.rows[idx]
        z = r.size
        parts = [_plain(r.step.name), f"~{z.days}d" if z.estimated else f"{z.days}d typed"]
        if r.step.solo:
            parts.append("solo")
        parts.append(f"{entries.day_label(r.start)} → {entries.day_label(r.end)}")
        said = " · ".join(parts)
        if r.wait:
            said += f" · waits {r.wait} wd: {_plain(r.behind)} is solo too"
        elif z.estimated:
            said += " · " + _source(z, width, True)
        elif r.step.alongside:
            said += " · runs alongside the stage above"
    elif kind == "task":
        r = sch.rows[idx]
        said = (f"a task of {_plain(r.step.name)} · due {entries.day_label(r.end)} "
                "with the stage")
    elif kind == "deadline":
        said = " · ".join(t for t, _tone in _verdict(reading))
    elif kind == "problem":
        msg = next((m for ln, m in reading.plan.problems if ln == line_no), "")
        said = f"line {line_no} is not read: {_plain(msg)}"
    else:
        said = READBACK_NONE
    tone = "dim" if kind == "plain" else "ink"
    return _pad(_piece(" ", ("▸", HEX["accent"]), " ",
                       (_lit(said, max(0, width - 4)), HEX[tone])), width)


def _verdict(reading: PlanReading) -> list:
    """The two PLAN verdict lines with their tone keys (LLR-5843.4)."""
    span = _span(reading)
    if span is None:
        return []
    a, z, wd = span
    sch, deadline = reading.schedule, reading.plan.deadline
    if deadline is None:
        return [(f"start {entries.day_label(a)} → plan finish {entries.day_label(z)}", "bright"),
                (f"{wd} working days · no deadline (type «by feb 26»)", "bright")]
    if sch.fits:
        room = dates.workdays_between(reading.today, sch.latest_start, reading.cal)
        return [(f"deadline {entries.day_label(deadline)} · fits", "done"),
                (f"laid back from it: start by {entries.day_label(sch.latest_start)} "
                 f"({room} wd from today)", "done")]
    first = (f"it needed to start {entries.day_label(sch.latest_start)}"
             if sch.latest_start is not None else NO_CLEAR)
    return [(f"deadline {entries.day_label(deadline)} · ▲ {sch.short} wd short", "over"),
            (f"{first} · from today it ends {entries.day_label(z)}", "over")]


def verdict_rows(reading: PlanReading, width: int) -> list[Text]:
    """The PLAN rule and its two verdict rows (LLR-5843.4)."""
    sch = reading.schedule
    n_tasks = sum(len(r.step.tasks) for r in sch.rows)
    rows = [rule_text([("PLAN", "head"),
                       (f" · {_plural(len(sch.rows), 'stage')} · {_plural(n_tasks, 'task')}",
                        "tail")], width)]
    for text, tone in _verdict(reading):
        rows.append(_pad(_piece("  ", (_lit(text, max(0, width - 3)), HEX[tone])), width))
    return rows


def wait_rows(reading: PlanReading, slots, width: int) -> list[Text]:
    """One `┄ <stage> waits <w> wd: <behind> is solo too (<Mon D> instead of <Mon D>)` per row
    that waited (LLR-5843.5)."""
    out = []
    for r in reading.schedule.rows:
        if not r.wait:
            continue
        said = (f"{_plain(r.step.name)} waits {r.wait} wd: {_plain(r.behind)} is solo too "
                f"({entries.mon_d(r.start)} instead of "
                f"{entries.mon_d(_would_start(r, reading.cal))})")
        out.append(_pad(_piece("  ", ("┄ ", HEX["soon"]),
                               (_lit(said, max(0, width - 5)), HEX["mut"])), width))
    return out


def where_rows(reading: PlanReading, board_name: str, unreadable: int, width: int) -> list[Text]:
    """The WHERE rule and one row per estimated step in text order (LLR-5844.1), then the
    unreadable-boards row (LLR-5844.3); nothing without an estimated step."""
    rows = [r for r in reading.schedule.rows if r.size.estimated]
    if not rows:
        return []
    out = [rule_text([("WHERE EACH ~ COMES FROM", "head"),
                      (" · real working days of finished stages", "tail")], width)]
    room = max(0, width - (2 + WHERE_NAME + 1 + 6 + 1))
    for r in rows:
        src = _source(r.size, room)
        out.append(_pad(_piece("  ", (views.fit(_plain(r.step.name), WHERE_NAME), HEX["ink"]),
                               " ", (views.fit(f"~{r.size.days}d", 6), HEX["hd"]), " ",
                               (_lit(src, room), HEX["mut"])), width))
    if unreadable >= 1:
        said = UNREADABLE_ONE if unreadable == 1 else UNREADABLE_MANY.format(n=unreadable)
        out.append(_pad(_piece("  ", (_lit(said, max(0, width - 3)), HEX["mut"])), width))
    return out


def slot_rows(slots, ax, widths: PlanWidths, today: date, width: int, geo=None) -> list[Text]:
    """One row per solo slot (LLR-5844.4): `! <label>`, the slot's bar on the axis, its end
    chip."""
    geo = geo or (ax.guides(), ax.weekends())
    out = []
    for start, end, label in slots:
        cells = views.stage_cells(ax, start, end, "dim", today)
        lab = _piece(" ", ("! ", _st("hd", True)),
                     (_lit(label, max(0, widths.label - 3)), HEX["dim"]))
        out.append(_pad(_piece(_pad(lab, widths.label), " ",
                               views.gantt_field_text(cells, ax, *geo), " ",
                               (views.fit(entries.mon_d(end), widths.end, "right"),
                                HEX["mut"])), width))
    return out


def board_rows(board, project_id: str, ax, widths: PlanWidths, today: date, width: int,
               board_name: str = "", geo=None) -> list[Text]:
    """The BOARD rule and one row per other unarchived project with a stage not done
    (LLR-5844.5): `▾ <project>` in its hue, every stage through the shared bar drawing
    (`reached` when done, an active stage past its end through its overrun), `!` at a solo
    stage's start cell, the latest stage end as the end chip."""
    geo = geo or (ax.guides(), ax.weekends())
    rows = []
    for project in board.projects:
        if project.id == project_id or getattr(project, "archived", False):
            continue
        stages = models.project_stages(project)
        if not any(st.state != "done" for st in stages):
            continue
        hue = views._stage_hue(project)
        cells = [(" ", "dim")] * ax.w
        latest = None
        solo_at = []
        for st in stages:
            s, e = models.parse_iso(st.start), models.parse_iso(st.end)
            if s is None or e is None:
                continue
            closed = today if (st.state == "active" and e < today) else None
            part = views.stage_cells(ax, s, e, "reached" if st.state == "done" else hue,
                                     today, "━", closed, form=False)
            for x, cell in enumerate(part):
                if cell[0] != " ":
                    cells[x] = cell
            if st.solo and 0 <= ax.cell(s) < ax.w:
                solo_at.append(ax.cell(s))
            latest = e if latest is None else max(latest, e)
        for x in solo_at:
            cells[x] = ("!", "bold:hd")
        label = _piece(" ▾ ", (_lit(project.name, max(0, widths.label - 3)), _st(hue)))
        end = views.fit(entries.mon_d(latest), widths.end, "right") if latest else " " * widths.end
        rows.append(_pad(_piece(_pad(label, widths.label), " ",
                                views.gantt_field_text(cells, ax, *geo), " ",
                                (end, HEX["mut"])), width))
    if not rows:
        return []
    return [rule_text([("THE BOARD IN THOSE WEEKS", "head"),
                       (" · ", "tail"), (board_name, "name"), ("'s other projects", "tail")],
                      width)] + rows


def cue_rows(width: int) -> list[Text]:
    """The HOW TO WRITE IT rule and the cues (LLR-5844.7): the typed form bright cut to 18
    cells, the words muted."""
    out = [rule_text([("HOW TO WRITE IT", "head")], width)]
    for typed, says in CUES:
        out.append(_pad(_piece("  ", (views.fit(typed, CUE_TYPED), HEX["bright"]), "  ",
                               (_lit(says, max(0, width - 2 - CUE_TYPED - 2)), HEX["mut"])),
                        width))
    return out


def foot_rows(sections: list, rows: int, width: int) -> list[Text]:
    """The sections' rows in order; when they exceed `rows`, the first `rows − 1` and the
    overflow row counting the rest (LLR-5844.6)."""
    flat = [r for section in sections for r in section]
    if len(flat) <= rows:
        return flat
    keep = flat[:max(0, rows - 1)]
    said = OVERFLOW.format(n=len(flat) - len(keep))
    if rows >= 1:
        keep.append(_pad(_piece("  ", (_lit(said, max(0, width - 2)), HEX["dim"])), width))
    return keep


# --- the field ------------------------------------------------------------------------------
class PlanArea(TextArea):
    """The Plan's one text input: no soft wrap (one line of text is one row), no line numbers,
    the text held to `TEXT_MAX` characters and a paste cleaned of control characters."""

    def edit(self, edit: Edit) -> EditResult:
        """Refuse an edit whose result would pass `TEXT_MAX` characters: the text as it was and
        the notice (LLR-5846.1); else Textual's own."""
        removed = len(self.get_text_range(edit.top, edit.bottom))
        if len(self.text) - removed + len(edit.text) > TEXT_MAX:
            self.app.notify(TEXT_CAP, title=NOTICE_TITLE, severity="warning", markup=False)
            return EditResult(end_location=self.cursor_location, replaced_text="")
        return super().edit(edit)

    async def _on_paste(self, event) -> None:
        event.prevent_default()
        event.stop()
        if self.read_only:
            return
        clean = clean_paste(event.text)
        if not clean:
            return
        if result := self._replace_via_keyboard(clean, *self.selection):
            self.move_cursor(result.end_location)
            self.focus()

    def watch_scroll_y(self, old_value: float, new_value: float) -> None:
        super().watch_scroll_y(old_value, new_value)
        screen = self.screen
        if isinstance(screen, PlanView):
            screen.on_field_scrolled()


# --- the screen -----------------------------------------------------------------------------
class PlanView(Screen[None]):
    """`p` on a project without stages (HLR-5840): the Plan. Every key of the Plan is a
    PRIORITY binding, so the terminal form of `alt+<key>` inserts nothing into the field;
    `ctrl+s` is bound here and its action `keep` is P3's."""

    BINDINGS = [Binding("ctrl+s", "keep", "", priority=True),
                Binding("escape", "close", "", priority=True),
                *[Binding(f"alt+{n}", f"size({n})", "", priority=True) for n in range(7)],
                Binding("alt+s", "solo", "", priority=True)]

    DEFAULT_CSS = """
    PlanView { background: #0d1117; overflow: hidden; }
    PlanView #pv-head { height: 5; text-wrap: nowrap; text-overflow: clip; }
    PlanView #pv-body { height: 10; }
    PlanView #pv-field { width: 34; height: 10; border: none; padding: 0 0 0 1;
                         background: #0d1117; scrollbar-size: 0 0; }
    PlanView #pv-field:focus { border: none; background-tint: #0d1117 0%; }
    PlanView #pv-field > .text-area--cursor-line { background: #161b22; }
    PlanView #pv-bars { width: 1fr; height: 10; text-wrap: nowrap; text-overflow: clip; }
    PlanView #pv-foot { height: 1fr; text-wrap: nowrap; text-overflow: clip; }
    PlanView #pv-bottom { dock: bottom; height: 3; }
    PlanView #pv-keys { height: 1; padding: 0 1; background: #0b0f17; }
    """

    def __init__(self, project_id: str, board_path: str, draft: str = "") -> None:
        super().__init__()
        self.project_id = project_id
        self.board_path = board_path
        self.draft = draft
        self.reading: PlanReading | None = None
        self.unreadable = 0
        self._finished: tuple = ()
        self._slots: tuple = ()
        self._cal = None
        self._board_key = ""
        self._idle = None
        self._failed = False
        self.today = date.today()
        self._frame_rows: dict = {}
        self._frame_cache: dict = {}
        self._shown: dict = {}      # the text each widget shows now
        self.previews = 0           # how many previews have run (the burst arm counts them)

    # -- composition -------------------------------------------------------------------------
    def compose(self) -> ComposeResult:
        yield Static(id="pv-head", markup=False)
        with Horizontal(id="pv-body"):
            yield PlanArea("", id="pv-field", soft_wrap=False, show_line_numbers=False,
                           tab_behavior="focus")
            yield Static(id="pv-bars", markup=False)
        yield Static(id="pv-foot", markup=False)
        with Vertical(id="pv-bottom"):
            yield Ribbon(id="ribbon")
            yield StatusRow(id="statusrow")
            yield Static(id="pv-keys", markup=False)

    @property
    def field(self) -> PlanArea:
        return self.query_one("#pv-field", PlanArea)

    def _project(self):
        return self.app.board.project_by_id(self.project_id)

    def on_mount(self) -> None:
        app = self.app
        quads, self.unreadable = readable_boards(app)
        self._finished = tuple(plan.finished_stages(quads))
        self._board_key = quads[0][0]
        board = app._real_board()
        self._cal = quads[0][3]
        self.today = date.today()
        self._slots = plan.busy_solo(board, self.project_id, self.today)
        ribbon = self.query_one("#ribbon", Ribbon)
        ribbon.clock1_key, ribbon.clock2_key = board.get_clocks()
        ribbon.update_clock()
        field = self.field
        field.load_text(self.draft)
        field.move_cursor(field.document.end)
        field.focus()
        self._layout()
        self._preview()

    def on_resize(self, _event) -> None:
        self._layout()
        self._paint()

    def _dims(self) -> tuple[int, int]:
        size = self.size
        return (size.width or self.app.size.width, size.height or self.app.size.height)

    def _layout(self) -> None:
        """The column widths and the field's height from the screen's size and the text's
        lines (LLR-5841.2, .3)."""
        w, h = self._dims()
        widths = plan_widths(w)
        rows = field_height(self.field.document.line_count, h)
        self.field.styles.width = widths.field
        self.field.styles.height = rows
        self.query_one("#pv-body").styles.height = rows
        self.query_one("#pv-bars").styles.height = rows
        self.query_one("#pv-foot").styles.height = max(0, h - HEAD_ROWS - BOTTOM_ROWS - rows)

    # -- the draft and the preview -----------------------------------------------------------
    def _hold(self, text: str) -> None:
        """The text as the draft of this board's project (LLR-5847.1, .3): held before any
        preview, the entry updated in place (P3 adds its `kept` key to it)."""
        drafts = self.app.plan_drafts
        key = (self.board_path, self.project_id)
        if key not in drafts and not text:
            return
        entry = drafts.setdefault(key, {})
        entry["text"] = text
        project = self._project()
        entry["project"] = getattr(project, "name", "") if project is not None else ""

    def on_text_area_changed(self, event) -> None:
        text = self.field.text
        self._hold(text)
        self._layout()
        if self._idle is not None:
            self._idle.stop()
            self._idle = None
        if self.reading is not None and text == self.reading.text and not self._failed:
            return          # the text is the one already read (the draft loaded on mount)
        self._idle = self.set_timer(IDLE_MS / 1000, self._preview)

    def on_text_area_selection_changed(self, _event) -> None:
        self._paint()

    def on_field_scrolled(self) -> None:
        if self.reading is not None:
            self._paint()

    def _preview(self) -> None:
        """The idle timer's callback, total (LLR-5842.7, LLR-5843.6): read the text through P1's
        engine and repaint every row; any exception keeps the rows last painted, says so on the
        Plan's status line and raises nothing."""
        self._idle = None
        try:
            self.previews += 1
            reading = read_text(self.field.text, self.today, self._finished, self._slots,
                                self._cal, self._board_key)
            frame = self._compose_frame(reading)
        except Exception as exc:
            self._say_failed(exc)
            return
        self.reading = reading
        self._apply(frame)
        if self._failed:
            self._failed = False
            self.query_one("#statusline", StatusLine).clear()

    def _say_failed(self, exc: Exception) -> None:
        reason = f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__
        self._failed = True
        self.query_one("#statusline", StatusLine).show(PREVIEW_FAILED + reason, False)

    def on_date_change(self, today: date) -> None:
        """The shared `_tick` tells the Plan the date changed (LLR-5842.10): the solo slots again
        from the boards as held, the index unchanged, then the preview; reads no file."""
        self.today = today
        self._slots = plan.busy_solo(self.app._real_board(), self.project_id, today)
        self._preview()

    def _paint(self) -> None:
        """Repaint from the last reading (a cursor move, a scroll, a resize); total."""
        if self.reading is None:
            return
        try:
            frame = self._compose_frame(self.reading)
        except Exception as exc:
            self._say_failed(exc)
            return
        self._apply(frame)

    # -- the frame ---------------------------------------------------------------------------
    def _compose_frame(self, reading: PlanReading) -> dict:
        """Every row of the frame from the reading at the screen's size (LLR-5841.1): built
        whole before anything is painted, so a failure leaves the last frame. Caches
        reading/size-invariant sections across cursor moves and vertical scrolls (B8-4,
        HLR-6222) and clips bars horizontally below 80 columns (B8-7, HLR-6223)."""
        w, h = self._dims()
        widths = plan_widths(w)
        field = self.field
        board = self.app.board
        lines = field.document.line_count
        blank_text = not field.text.strip()
        n_tasks = sum(1 for t in board.tasks if t.project_id == self.project_id
                      and not t.archived)
        cache_key = (id(reading), w, h, lines, blank_text, n_tasks, self.unreadable)
        cached = self._frame_cache.get("entry")
        if cached is None or cached["key"] != cache_key:
            project = self._project()
            hue = views._stage_hue(project)
            today = reading.today
            ax = plan_axis(reading, widths.gantt, today)
            geo = (ax.guides(), ax.weekends())
            rows_n = field_height(lines, h)
            foot_n = max(0, h - HEAD_ROWS - BOTTOM_ROWS - rows_n)
            head = [header_text(project, n_tasks, getattr(board, "label", None), reading, w),
                    legend_text(w, hue)]
            head += ruler_texts(ax, today, reading.plan.deadline, reading.schedule.fits, widths, w)
            head.append(project_row(project, reading, ax, widths, today, geo))
            empty = (not reading.schedule.rows and not reading.plan.problems)
            if empty:
                foot_tail = [cue_rows(w)]
            else:
                foot_tail = [slot_rows(reading.slots, ax, widths, today, w, geo),
                             [Text(" " * w, no_wrap=True, end="")]]
                if reading.schedule.rows:
                    verdicts = verdict_rows(reading, w) + wait_rows(reading, reading.slots, w)
                    foot_tail.append(verdicts)
                    bname = self.app._board_name()
                    foot_tail.append(where_rows(reading, bname, self.unreadable, w))
                    foot_tail.append(board_rows(board, self.project_id, ax, widths, today, w,
                                                bname, geo))
                foot_tail.append(cue_rows(w))
            bars_w = min(widths.bars, max(0, w - widths.field))
            blank_bar = Text(" " * bars_w, no_wrap=True, end="")
            hint_bar = (
                _pad(_piece(" ", (_lit(HINT, widths.bars - 2), HEX["mut"])), widths.bars)
                if empty and blank_text and reading.plan.deadline is None else None
            )
            if hint_bar is not None and bars_w < widths.bars:
                hint_bar = _pad(hint_bar, bars_w)
            cached = {
                "key": cache_key, "ax": ax, "geo": geo, "hue": hue, "today": today,
                "rows_n": rows_n, "foot_n": foot_n, "head": head, "empty": empty,
                "foot_tail": foot_tail, "keys": key_line(KEY_PAIRS, max(0, w - 2)),
                "bars_w": bars_w, "blank_bar": blank_bar, "hint_bar": hint_bar,
                "bar_cache": {},
            }
            self._frame_cache["entry"] = cached

        cursor_line = field.cursor_location[0] + 1
        top = int(field.scroll_offset.y)
        rows_n = cached["rows_n"]
        bars_w = cached["bars_w"]
        bar_cache = cached["bar_cache"]
        bars = []
        for r in range(rows_n):
            ln = top + r + 1
            if cached["hint_bar"] is not None and ln == 1:
                bars.append(cached["hint_bar"])
            elif ln <= lines:
                is_cur = ln == cursor_line
                bk = (ln, is_cur)
                row_txt = bar_cache.get(bk)
                if row_txt is None:
                    row_txt = line_row(ln, reading, cached["ax"], cached["hue"], widths,
                                       cached["today"], is_cur, cached["geo"])
                    if bars_w < widths.bars:
                        row_txt = _pad(row_txt, bars_w)
                    bar_cache[bk] = row_txt
                bars.append(row_txt)
            else:
                bars.append(cached["blank_bar"])

        if cached["empty"]:
            sections = cached["foot_tail"]
        else:
            sections = [[readback_text(cursor_line, reading, w)], *cached["foot_tail"]]
        return {"head": cached["head"], "bars": bars,
                "foot": foot_rows(sections, cached["foot_n"], w),
                "keys": cached["keys"]}

    def _apply(self, frame: dict) -> None:
        """Set each widget's text, only when it differs from what it shows: a cursor move or
        a key inside the line changes the cursor row and the read-back and leaves the rest."""
        self._frame_rows = frame
        shown = self._shown
        head = self._head_text()
        if head != shown.get("head"):
            self.query_one("#pv-head", Static).update(head)
            shown["head"] = head
        bars = self._bars_text()
        if bars != shown.get("bars"):
            self.query_one("#pv-bars", Static).update(bars)
            shown["bars"] = bars
        foot = self._foot_text()
        if foot != shown.get("foot"):
            self.query_one("#pv-foot", Static).update(foot)
            shown["foot"] = foot
        keys = self._keys_text()
        if keys != shown.get("keys"):
            self.query_one("#pv-keys", Static).update(keys)
            shown["keys"] = keys

    def _head_text(self) -> Text:
        return _stack(self._frame_rows["head"])

    def _bars_text(self) -> Text:
        return _stack(self._frame_rows["bars"])

    def _foot_text(self) -> Text:
        return _stack(self._frame_rows["foot"])

    def _keys_text(self) -> Text:
        return Text.assemble(self._frame_rows["keys"], no_wrap=True, end="")

    # -- keys --------------------------------------------------------------------------------
    KEEP_PROBLEM = "Nothing kept — line {n}: {message}"
    KEEP_PROBLEM_MORE = "Nothing kept — line {n}: {message} (and {k} more {lines} not read)"
    KEEP_EMPTY = "Nothing kept — the plan has no stages yet."

    def action_keep(self) -> None:
        """`ctrl+s` (HLR-5848, HLR-5849): read the field as it is now, refuse on a problem line
        or on no stage, else hand P1's records to `TaskboardApp.keep_plan`, which writes."""
        if self._idle is not None:
            self._idle.stop()
            self._idle = None
        reading = read_text(self.field.text, self.today, self._finished, self._slots,
                            self._cal, self._board_key)
        pt = reading.plan

        def refuse(text: str) -> None:
            self.app.notify(text, title=NOTICE_TITLE, severity="warning", markup=False)

        if pt.problems:
            n, message = pt.problems[0]
            more = len(pt.problems) - 1
            if more:
                return refuse(self.KEEP_PROBLEM_MORE.format(
                    n=n, message=message, k=more, lines="line" if more == 1 else "lines"))
            return refuse(self.KEEP_PROBLEM.format(n=n, message=message))
        if not reading.schedule.rows:
            return refuse(self.KEEP_EMPTY)
        board = self.app._real_board()
        stages, tasks = plan.plan_records(reading.schedule, self.project_id, board.phases[0])
        self.app.keep_plan(self.project_id, stages, tasks, self.field.text, pt.deadline)

    def action_close(self) -> None:
        """`esc`: the Plan closes (the draft is already held); the kanban as it was."""
        if self._idle is not None:
            self._idle.stop()
            self._idle = None
        self.app.pop_screen()

    def _rewrite_line(self, make) -> None:
        """Replace the cursor's line with `make(line)` when that differs, through the field (so
        the cap and the idle preview apply), the cursor at the line's end; else nothing."""
        field = self.field
        row = field.cursor_location[0]
        line = field.document[row]
        new = make(line)
        if new == line:
            return
        field.replace(new, (row, 0), (row, len(line)), maintain_selection_offset=False)
        if field.document[row] == new:
            field.move_cursor((row, len(new)))

    def action_size(self, n: int) -> None:
        """`alt+1`…`alt+6` size the cursor's line, `alt+0` gives it back to the history (`~`):
        P1's `with_size` (LLR-5845.2, .3, .5)."""
        self._rewrite_line(lambda line: plan.with_size(line, n if n else None))

    def action_solo(self) -> None:
        """`alt+s`: P1's `with_solo` on, or off when it was on already (LLR-5845.4, .5)."""
        def make(line: str) -> str:
            new = plan.with_solo(line, True)
            return new if new != line else plan.with_solo(line, False)
        self._rewrite_line(make)
