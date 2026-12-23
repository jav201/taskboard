"""The postmortem view (batch 2026-12-18-batch-02, incR3a): `r` on a project with stages opens a
full screen with the project's closing numbers, every time-based row on the stage gantt's day
axis, in seven sections (PLAN VS ACTUAL, ROADBLOCKS, BY OWNER, ENTRIES BY KIND, ADDED AFTER THE
START, DATE SLIPS, PHASE LEAD TIMES) and a foot.

The numbers are R2's (`taskboard/postmortem.py`): this module reads the compilation's fields by
name and counts no working day. It reads the history once, when the view opens (the app does it,
`compile_for`), and once more at a date change; a resize repaints from the held compilation. Every
painter returns a Rich `Text` built from pieces (`Text()`, `append`, `Text.assemble`), never a
markup parser over a stored string (LLR-5981.4); every stored string goes through
`views._plain_line` and a cell cut before it is painted.

The pure names `axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`,
`stage_names`, `task_stage`, `COPY`, `SCOPE_WORDS`, `KIND_LABEL` and `ROW_CAP` are exported for
the report section of R3b, which never re-implements them (R-E3-B9-17).

Requirements: HLR-5970..HLR-5983 (`incR3a/01-requirements.md`).
"""

from __future__ import annotations

from datetime import date, timedelta
import os
from typing import NamedTuple

from rich.cells import cell_len
from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen, Screen
from textual.widgets import Static

from . import entries, history, models, views
from . import postmortem as _engine
from .keymap import KEY_STYLE, key_line
from .plan_view import _lit, _pad, _piece, _st
from .ribbon import Ribbon, StatusRow
from .views import HEX

# --- constants (`incR3a/examples/examples.json` `constants`) --------------------------------
PINNED_ROWS = 4             # head, legend, month row, day row
BOTTOM_ROWS = 3             # clock row, status line, key line
SCROLLBAR = 1               # the body's vertical scrollbar column
ROW_CAP = 50                # rows a list section paints before its "more" line
HEAD_NAME = 40              # the head's project name, in cells
NOT_STARTED_CHIP = 11       # the least chip width that holds `not started`
SECTIONS = ("stages", "roadblocks", "owners", "entries", "added", "slips", "phases")
TITLES = {"roadblocks": "ROADBLOCKS", "owners": "BY OWNER", "entries": "ENTRIES BY KIND",
          "added": "ADDED AFTER THE START", "slips": "DATE SLIPS", "phases": "PHASE LEAD TIMES"}
KIND_LABEL = {"roadblock": "roadblocks", "followup": "follow-ups", "resolved": "resolved",
              "task": "tasks", "note": "notes"}
KIND_TONE = {"roadblock": "over", "followup": "soon", "resolved": "done", "task": "bright",
             "note": "hd"}
SCOPE_WORDS = {"task": "task due", "stage": "stage end", "project": "project due"}
EIGHTHS = " ▁▂▃▄▅▆▇█"
FOOT_NOUNS = {"lines": ("history line", "history lines"),
              "records": ("history record", "history records"),
              "entries": ("entry", "entries"),
              "left_out": ("phase move", "phase moves")}

# THE POSTMORTEM'S SEAT: its bindings, its key line and its `?` window are generated from these
# rows, so the window lists exactly the keys that act. (binds, show, label, does)
PM_KEYS = (
    ((("escape", "close"),), "esc", "Close", "closes the postmortem"),
    ((("tab", "section(1)"), ("shift+tab", "section(-1)")), "⇥ ⇧⇥", "Section",
     "jumps to the next / previous section"),
    ((("down,j", "scroll(1)"), ("up,k", "scroll(-1)"), ("pagedown", "page(1)"),
      ("pageup", "page(-1)")), "↑↓ j k pgup pgdn", "Scroll",
     "scrolls a row or a page (mouse wheel too)"),
    ((("H", "report"),), "H", "Report", "writes this project's report"),
    ((("o", "open_export"),), "o", "Open", "opens the report H wrote (10 s)"),
    ((("question_mark", "keys"),), "?", "Keys", "lists these keys"),
)
KEY_PAIRS = [(show, label) for _binds, show, label, _does in PM_KEYS]
# the seat rows whose key the postmortem binds itself: their palette rows name its own key
PALETTE_OWN = {"report_export": "H", "open_url": "o", "legend": "?"}

# --- the copy (every fixed text; exact, `examples.json` `copy`) -----------------------------
COPY = {
    'title': 'Postmortem',
    'refuse_view': 'Opens from the kanban or the gantt: focus a project with F, then r.',
    'refuse_no_project': 'Select a card of a project, or focus a project with F, then r.',
    'refuse_no_stages': '{name} has no stages: the postmortem compares stages planned against '
                        'actual — p plans them.',
    'refuse_no_stages_list': '{name} has no stages: the postmortem compares stages planned '
                             'against actual — focus it in the kanban and press p.',
    'refuse_failed': 'The postmortem could not be compiled: {reason}',
    'no_compilation': 'no compilation',
    'lens': 'Postmortem works on one board — esc leaves the lens first.',
    'unknown': '—',
    'not_started': 'not started',
    'head_core': '◆ POSTMORTEM · {name}',
    'head_closed': ' · {status} {day}',
    'head_closed_last': ' · {status} — last activity {day}',
    'head_closed_unknown': ' · {status} — closing day unknown',
    'head_open': ' · OPEN — numbers to {day}',
    'head_extra': ' · {tasks} · {stages}',
    'right_closed': 'plan {p} wd → actual {a} wd · {d} wd ({pct:+d}%)',
    'right_closed_nopct': 'plan {p} wd → actual {a} wd · {d} wd',
    'right_closed_short': '{p}→{a}wd {d}',
    'right_unknown': 'plan {p} wd → actual {a} wd',
    'right_open': 'plan {p} wd to {end} · {a} wd so far',
    'right_open_short': '{a} of {p} wd',
    'right_open_not_started': 'plan {p} wd to {end} · not started',
    'legend_lead': ' PLAN VS ACTUAL · plan = ',
    'plan_kept': 'the plan as kept',
    'plan_stored': "the stages' dates as they are now (no plan was kept)",
    'plan_mixed': 'the plan as kept · {n} of {m} stages as they are now',
    'legend_key_full': '╌ plan  ┣━┫ actual, within its planned size  ┅ past it  ▽ plan end',
    'legend_key_end': {'closed': '  ▼ closed', 'last activity': '  ▼ last activity'},
    'legend_key_short': '╌ plan  ━ actual  ┅ past',
    'proj_right_closed': 'plan end {pe} · closed {d} wd',
    'proj_right_last': 'plan end {pe} · last activity {d} wd',
    'proj_right_today': 'plan end {pe} · {d} wd to today',
    'proj_right_open': 'plan end {pe} · {a} wd so far',
    'proj_right_not_started': 'not started · plan end {pe}',
    'rb_tail': ' · {n} · {open} wd open · {silent} wd without follow-up',
    'rb_still': ' · {k} still open',
    'rb_key': '▲ opened  • follow-up  ┄ no follow-up past the promised day  ✓ resolved',
    'rb_empty': '   no roadblock was logged',
    'owners_tail': ' · who held them, and how long nobody followed up',
    'entries_tail': ' · {n} in {w} · one column per week, height = entries that week '
                    '(tallest {t})',
    'added_tail': ' · {n} of {total} tasks ({pct}%) · after {day}',
    'added_empty': '   no task was added after the start',
    'slips_tail': ' · {s} dates moved later, {i} items',
    'slips_project': " · the project's due {n}× (+{d} wd)",
    'slips_nodata': ' · no data',
    'slips_key': '◇ first kept  ◆ each later date',
    'phases_tail': ' · working days each task sat in a phase (median, and the slowest 10%)',
    'phases_key': '━ median  ╌┤ p90',
    'lead_label': 'lead time  {a} → {z}',
    'first_phase_note': 'made by the plan, they wait for their stage',
    'note_row': '   ◌ {note}',
    'more': '   … {n} more {what} — H writes them all',
    'deleted': '(deleted task)',
    'removed_stage': '(removed stage)',
    'moved_in': 'moved in',
    'foot': '   numbers from the board (stages, entries, tasks) and its history (plan kept, date '
            "changes, stage states, phase moves) · working days on the board's calendar "
            "({codes})",
    'foot_counts': '   ◌ {pieces}',
    'foot_lines': '{n} skipped',
    'foot_records': "{n} out of the calendar's reach",
    'foot_entries': "{n} out of the calendar's reach",
    'foot_left_out': '{n} into a removed phase',
    'foot_unreadable': 'the history could not be read',
    'no_owner_label': 'no owner',
    'keys_title': 'POSTMORTEM KEYS',
    'keys_foot': '? / esc close',
    'palette_own': 'On the postmortem, {key} {does}.',
    'cut_mark': '◂',
    'clip_mark': '▸',
}
NOTICE_TITLE = COPY["title"]
ONE = timedelta(days=1)


def palette_own(action: str) -> str | None:
    """The notice for a palette row whose key the postmortem binds itself (`H`, `o`, `?`), naming
    its own key and what it does; None for any other action (R-E3-B9-20, E3-R3-6)."""
    key = PALETTE_OWN.get(action)
    if key is None:
        return None
    does = next(d for _b, show, _l, d in PM_KEYS if show == key)
    return COPY["palette_own"].format(key=key, does=does)


# --- small pieces ---------------------------------------------------------------------------
class Cols(NamedTuple):
    label: int
    chip: int
    field: int
    end: int
    right: int
    gutters: int


def _t(*parts) -> Text:
    return _piece(*parts)


def _plural(n: int, word: str, many: str | None = None) -> str:
    return f"{n} {word if n == 1 else (many or word + 's')}"


def _cut(text: Text, width: int) -> Text:
    """`text` exactly `width` cells: cut with `…`, or padded (the shipped `views.fit`, styled)."""
    if width <= 0:
        return Text(no_wrap=True, end="")
    if text.cell_len > width:
        out = text.copy()
        out.truncate(width - 1, overflow="crop")
        out.append("…")
        return _pad(out, width)
    return _pad(text, width)


def _inert(text: Text) -> Text:
    """A painted `Text`, handed to a Static as a Text piece: no markup parser reads it."""
    return _t(text)


def _fitted(plain: str, width: int, style: str = "", align: str = "left") -> Text:
    return Text(views.fit(plain, width, align), style=style, no_wrap=True, end="")


def num(n) -> str | int:
    """An unknown count (R2's `None`) is `—`, never the text `None` (E3-R3-4)."""
    return COPY["unknown"] if n is None else n


def sgn(n) -> str:
    return COPY["unknown"] if n is None else f"{n:+d}"


def mon_d(d) -> str:
    return entries.mon_d(d) if d is not None else COPY["unknown"]


def day_label(d) -> str:
    return entries.day_label(d)


def not_started(pm) -> bool:
    """An open project none of whose stages has a start (E3-R3-4)."""
    return (not pm.closed) and all(r.start is None for r in pm.stages.rows)


def end_mark(pm) -> str | None:
    """The basis that earns a `▼` and its legend words: `closed` or `last activity` on a
    closed project; None for an open project or the basis `today` (E3-R3-3)."""
    return pm.end_basis if pm.closed and pm.end_basis in COPY["legend_key_end"] else None


def baseline(pm) -> str:
    """Where the plan the stages are measured against came from (kept / stored / mixed)."""
    froms = [r.planned_from for r in pm.stages.rows]
    stored = sum(1 for x in froms if x != "history")
    if stored == 0:
        return COPY["plan_kept"]
    if stored == len(froms):
        return COPY["plan_stored"]
    return COPY["plan_mixed"].format(n=stored, m=len(froms))


def stage_names(board, project_id: str) -> dict:
    p = board.project_by_id(project_id)
    return {s.id: s.name for s in models.project_stages(p)} if p else {}


def task_stage(board, task_id: str, tasks: dict | None = None):
    """The task's stage TODAY (`models.task_stage`, E3-R3-11): a task that left the board, the
    project or its stage counts on no stage. `tasks`: the board's tasks by id (`task_index`), so
    a section looks each one up once, not by a scan per row (LLR-5983.2)."""
    t = tasks.get(task_id) if tasks is not None else board.task_by_id(task_id)
    return models.task_stage(board.project_by_id(t.project_id), t) if t else None


def owner_label(handle) -> str:
    return f"@{views._plain_line(handle)}" if handle else COPY["no_owner_label"]


def slip_name(scope: str, title) -> str:
    """A slip with no title (R2's None): `(removed stage)` for a stage end, `(deleted task)`
    otherwise (E3-R3-13)."""
    if title is not None:
        return title
    return COPY["removed_stage"] if scope == "stage" else COPY["deleted"]


# --- the axis and the columns ---------------------------------------------------------------
def axis_span(pm) -> tuple[date, date, list]:
    """(lo, hi, clipped slip values): the days drawn, less one day plus two; a stage-end or
    project-due slip value farther than one span-width out is left out and drawn clipped."""
    days = [pm.end] + [d for d in (pm.start, pm.summary.planned_start,
                                   pm.summary.planned_end) if d]
    for r in pm.stages.rows:
        days += [d for d in (r.planned_start, r.planned_end, r.start, r.closed) if d]
    for r in pm.roadblocks.rows:
        days += [d for d in (r.opened, r.resolved) if d]
    days += [a.added for a in pm.unforeseen.rows if a.added]
    lo0, hi0 = min(days), max(days)
    width = hi0 - lo0
    clipped = []
    for r in pm.slips.rows:
        if r.scope in ("stage", "project"):
            for v in r.values:
                if lo0 - width <= v <= hi0 + width:
                    days.append(v)
                else:
                    clipped.append(v)
    return min(days) - ONE, max(days) + 2 * ONE, sorted(set(clipped))


def cols_for(bw: int, pm, today: date | None = None):
    """(Cols, GanttAxis, cut) by the body width `bw` (LLR-5973.2)."""
    today = today or date.today()
    if bw >= 150:
        label, chip, end, right_min = 26, 12, 7, 40
    elif bw >= 100:
        label, chip, end, right_min = 24, 11, 7, 0
    else:
        label, chip, end, right_min = 15, 7, 0, 0
    gut = 4 if end else 3
    lo, hi, _clipped = axis_span(pm)
    avail = max(10, bw - label - chip - end - gut - right_min)
    need = (hi - lo).days + 1
    k = next((s for s in views.GANTT_SCALES if need <= avail * s), views.GANTT_SCALES[-1])
    field_w = min(avail, int(need / k) + 2)
    right = bw - label - chip - end - field_w - gut
    if right < 12:
        right = 0
    cut = need > avail * views.GANTT_SCALES[-1]
    if cut:     # even the largest scale cannot hold it: the axis ends on `hi`, `◂` marks its start
        lo_cut = hi - timedelta(days=int(field_w * views.GANTT_SCALES[-1]) - 8)
        ax = views.gantt_axis(field_w, today, lo_cut, hi, lo_cut)
    else:
        ax = views.gantt_axis(field_w, today, lo, hi, lo)
    return Cols(label, chip, field_w, end, right, gut), ax, cut


# --- rows -----------------------------------------------------------------------------------
class Ctx(NamedTuple):
    """What a section's painter reads: the compilation, the board it was compiled from, the
    columns, the axis, the calendar and the project's hue."""
    pm: object
    board: object
    cols: Cols
    ax: object
    bw: int
    hue: str
    cal: object
    ground: tuple = ()      # (guides, weekends) of `ax`, worked out once per paint (LLR-5983.2)


def _fit_text(text: Text, width: int) -> Text:
    """`text` padded or cropped to `width` cells without copying when it already fits."""
    w = max(0, width)
    if text.cell_len == w:
        return text
    return _pad(text, w)


def _join_rows(rows: list[Text]) -> Text:
    """Join painted rows with newlines as one Rich Text (single pass; markup-inert for the
    markup census)."""
    out = Text(no_wrap=True, end="")
    if rows:
        out.append_text(Text("\n", no_wrap=True, end="").join(rows))
    return out


def _stage_ids_by_project(board) -> dict:
    """Valid stage id set per project id, built once per paint/tally (first project wins, as
    `Board.project_by_id`, R-CI-B9-3)."""
    return {p.id: {s.id for s in models.project_stages(p)}
            for p in reversed(getattr(board, "projects", None) or ())}


def _task_stage_fast(tasks: dict, valid_by_proj: dict, task_id: str) -> str | None:
    """Same contract as `task_stage(board, task_id, tasks)` without re-normalising the project's
    stages on every task lookup."""
    t = tasks.get(task_id)
    if t is None or isinstance(t, models._STAGE_REJECTED):
        return None
    if hasattr(t, "stage"):
        raw = getattr(t, "stage")
    else:
        extra = getattr(t, "extra", None)
        raw = extra.get("stage") if isinstance(extra, dict) else None
    sid = models.normalise_stage_id(raw)
    if sid is None:
        return None
    pid = getattr(t, "project_id", None)
    if pid is not None:
        valid = valid_by_proj.get(pid)
        if valid is not None and sid not in valid:
            return None
    return sid


def row(c: Cols, label: Text, chip: Text, field: Text, end: Text, right: Text, bw: int) -> Text:
    """label, space, chip, space, field, space, (end, space), (right), padded or cut to `bw`."""
    out = Text(no_wrap=True, end="")
    out.append_text(_fit_text(label, c.label))
    out.append(" ")
    out.append_text(_fit_text(chip, c.chip))
    out.append(" ")
    out.append_text(field)
    out.append(" ")
    if c.end:
        out.append_text(_fit_text(end, c.end))
        out.append(" ")
    if c.right:
        out.append_text(_cut(right, c.right))
    if out.cell_len != bw:
        out.truncate(max(0, bw), overflow="crop", pad=True)
    return out


def _blank(bw: int) -> Text:
    return Text(" " * bw, no_wrap=True, end="")


def _field(cells: list, x: Ctx) -> Text:
    guides, weekends = x.ground or (x.ax.guides(), x.ax.weekends(x.cal))
    return views.gantt_field_text(cells, x.ax, guides, weekends)


def _empty(ax) -> list:
    return [(" ", "dim")] * ax.w


def _put(cells: list, ax, x: int, glyph: str, tone: str) -> None:
    if 0 <= x < ax.w:
        cells[x] = (glyph, tone)


def key_text(key: str, glyph_tones: dict, hue: str = "dim") -> Text:
    """A rule's or the legend's key: items split by two spaces, each a glyph then its words."""
    out = Text(no_wrap=True, end="")
    for i, item in enumerate(key.split("  ")):
        if i:
            out.append("  ")
        glyph, _sp, words = item.partition(" ")
        tone = glyph_tones.get(glyph, "dim")
        out.append(glyph, style=_tone(tone, hue))
        if words:
            out.append(" " + words, style=HEX["dim"])
    return out


def _tone(tone: str, hue: str = "violet") -> str:
    if tone == "hue":
        tone = hue
    if tone.startswith("bold:"):
        key = hue if tone[5:] == "hue" else tone[5:]
        return f"bold {HEX[key]}"
    return HEX[tone]


def rule_row(title: str, tail: str, key: Text | None, bw: int) -> Text:
    """`── <TITLE><tail> ` + `─` to the width + ` <key> ` at the right when bw >= 150; cut to
    bw - 1 with `…` and a space when the title and tail do not fit."""
    head_len = cell_len(f"── {title}{tail} ")
    if head_len + 1 > bw:
        plain = views.fit(f"── {title}{tail}", bw - 1) + " "
        return _pad(_t((plain, HEX["mut"])), bw)
    show = key if key is not None and bw >= 150 else None
    fill = max(1, bw - head_len - (show.cell_len + 2 if show is not None else 0))
    out = _t(("── ", HEX["frame"]), (title, _st("bright", True)), (tail, HEX["mut"]),
             (" ", ""), ("─" * fill, HEX["frame"]))
    if show is not None:
        out.append(" ")
        out.append_text(show)
        out.append(" ")
    return _pad(out, bw)


def note_rows(notes, bw: int) -> list[Text]:
    return [_pad(_t((COPY["note_row"].format(note=views._plain_line(n)), HEX["soon"])), bw)
            for n in notes]


def _more(n: int, what: str, bw: int) -> Text:
    return _pad(_t((COPY["more"].format(n=n, what=what), HEX["dim"])), bw)


# --- PLAN VS ACTUAL -------------------------------------------------------------------------
def stage_chip(stage, width: int, so_far=None) -> str:
    """`<planned>→<actual>wd +d` (the actual: R2's days, or its days so far for an active
    stage); only the sign part under 10 cells (LLR-5975.2)."""
    actual = stage.actual_days if stage.actual_days is not None else so_far
    if actual is None:
        return views.fit(f"{stage.planned_days}wd" if stage.planned_days is not None else "",
                         width, "right")
    if stage.planned_days is None:
        return views.fit(f"{COPY['unknown']}→{actual}wd", width, "right")
    d = actual - stage.planned_days
    tail = f" {d:+d}" if d else " ="
    body = f"{stage.planned_days}→{actual}wd{tail}"
    if width < 10:
        body = tail.strip()
    return views.fit(body, width, "right")


def _chip_style(chip: str) -> str:
    s = chip.strip()
    if s.endswith("="):
        return HEX["done"]
    last = s.rsplit(" ", 1)[-1]
    if last.startswith("+") and last[1:].isdigit():
        return _st("soon", True)
    if last.startswith("-") and last[1:].isdigit():
        return HEX["done"]
    return HEX["mut"]


def stage_cells(ax, stage, end: date, hue: str) -> list:
    """The stage's cells: reads R2's `size_end`; counts no working day (R-E3-B9-19). `end` is
    the day an active stage runs to."""
    cells = _empty(ax)
    if stage.planned_start and stage.planned_end:
        a, z = ax.cell(stage.planned_start), ax.end_cell(stage.planned_end)
        for x in range(max(0, a), min(ax.w, z + 1)):
            cells[x] = ("╌", "mut")
        _put(cells, ax, a, "╶", "mut")
        _put(cells, ax, z, "╴", "mut")
    if stage.start is None:
        return cells
    last = stage.closed or end
    a2, z2 = ax.cell(stage.start), ax.end_cell(last)
    size_end = stage.size_end
    k = z2 if size_end is None else ax.end_cell(min(size_end, last))
    for x in range(max(0, a2), min(ax.w, z2 + 1)):
        cells[x] = ("━", hue) if x <= k else ("┅", "soon")
    _put(cells, ax, a2, "┣", hue)
    if stage.closed is not None:
        _put(cells, ax, z2, "┫", hue if z2 <= k else "soon")
    else:
        _put(cells, ax, z2, "▶", "bold:" + hue)
    return cells


def project_cells(ax, pm, hue: str) -> list:
    cells = _empty(ax)
    s = pm.summary
    if s.planned_start and s.planned_end:
        a, z = ax.cell(s.planned_start), ax.end_cell(s.planned_end)
        for x in range(max(0, a), min(ax.w, z + 1)):
            cells[x] = ("╌", "mut")
    else:
        z = ax.w
    if pm.start is None or not_started(pm):
        return cells
    a2, z2 = ax.cell(pm.start), ax.end_cell(pm.end)
    for x in range(max(0, a2), min(ax.w, z2 + 1)):
        cells[x] = ("─", hue) if x <= z else ("┄", "soon")
    _put(cells, ax, a2, "●", hue)
    if pm.closed:
        _put(cells, ax, z2, "┤", "soon" if z2 > z else hue)
    else:
        _put(cells, ax, z2, "▶", hue)
    return cells


def project_row_parts(pm, c: Cols) -> tuple[str, str, str]:
    """(chip, end, right) of the project row by R2's end basis and the None rule."""
    s = pm.summary
    pe = mon_d(s.planned_end)
    if pm.closed:
        chip = f"{num(s.planned_days)}→{num(s.actual_days)}wd"
        end = mon_d(pm.end) if end_mark(pm) else COPY["unknown"]
        key = {"closed": "proj_right_closed", "last activity": "proj_right_last"}.get(
            pm.end_basis, "proj_right_today")
        right = COPY[key].format(pe=pe, d=sgn(s.delta))
    elif not_started(pm):
        chip = COPY["not_started"] if c.chip >= NOT_STARTED_CHIP else COPY["unknown"]
        end = "open"
        right = COPY["proj_right_not_started"].format(pe=pe)
    else:
        chip = f"{num(s.actual_days)}/{num(s.planned_days)}wd"
        end = "open"
        right = COPY["proj_right_open"].format(pe=pe, a=num(s.actual_days))
    return chip, end, right


def task_index(board) -> dict:
    """The board's tasks by id, the first of a repeated id kept (as `Board.task_by_id`)."""
    return {t.id: t for t in reversed(board.tasks)}


def per_stage(pm, board) -> tuple[dict, dict, dict]:
    """Per stage id, by the task's stage TODAY (E3-R3-11): roadblocks by their `stage_id`; the
    dates moved later (`SlipRow.slips`) of a stage end by its `ref_id` and of a task due by the
    task's stage today; added tasks by the task's stage today."""
    rb_by, slip_by, add_by = {}, {}, {}
    tasks = task_index(board)
    valid_by_proj = _stage_ids_by_project(board)
    for r in pm.roadblocks.rows:
        rb_by[r.stage_id] = rb_by.get(r.stage_id, 0) + 1
    for r in pm.slips.rows:
        sid = (r.ref_id if r.scope == "stage"
               else _task_stage_fast(tasks, valid_by_proj, r.ref_id)
               if r.scope == "task" else None)
        if sid is not None:
            slip_by[sid] = slip_by.get(sid, 0) + r.slips
    for a in pm.unforeseen.rows:
        sid = _task_stage_fast(tasks, valid_by_proj, a.task_id)
        if sid is not None:
            add_by[sid] = add_by.get(sid, 0) + 1
    return rb_by, slip_by, add_by


def stage_right(stage, shift, slips: int, added: int, rbs: int) -> Text:
    bits = []
    if stage.state == "active":
        bits.append("still open")
    elif stage.actual_days is None and stage.why:
        bits.append(stage.why)
    if shift and shift > 0:
        bits.append(f"started {shift} wd late")
    if rbs:
        bits.append(f"▲ {rbs}")
    if slips:
        bits.append(_plural(slips, "slip"))
    if added:
        bits.append(f"+{added} added")
    return Text(" · ".join(bits), style=HEX["mut"], no_wrap=True, end="")


def stage_rows(x: Ctx) -> list[Text]:
    pm, c, ax, bw = x.pm, x.cols, x.ax, x.bw
    out = note_rows(pm.stages.notes, bw)
    chip, end, right = project_row_parts(pm, c)
    if pm.closed and pm.summary.delta is not None:
        chip_style = _st("soon", True) if pm.summary.delta > 0 else _st("done", True)
    else:
        chip_style = HEX["mut"]
    out.append(row(c, _t((" ▾ " + _lit(pm.name, c.label - 3), _st(x.hue, True))),
                   _fitted(chip, c.chip, chip_style, "right"),
                   _field(project_cells(ax, pm, x.hue), x),
                   _fitted(end, c.end, HEX["mut"], "right"),
                   Text(right, style=HEX["mut"], no_wrap=True, end=""), bw))
    rb_by, slip_by, add_by = per_stage(pm, x.board)
    for r in pm.stages.rows:
        endtxt = mon_d(r.closed) if r.closed else (
            "so far" if r.state == "active" and r.start else "—")
        chip = stage_chip(r, c.chip, r.so_far)
        out.append(row(c, _t(("  " + _lit(r.name, c.label - 2), HEX["hd"])),
                       Text(chip, style=_chip_style(chip), no_wrap=True, end=""),
                       _field(stage_cells(ax, r, pm.end, x.hue), x),
                       _fitted(endtxt, c.end, HEX["mut"], "right"),
                       stage_right(r, r.start_shift, slip_by.get(r.stage_id, 0),
                                   add_by.get(r.stage_id, 0), rb_by.get(r.stage_id, 0)), bw))
    return out


# --- ROADBLOCKS and BY OWNER ----------------------------------------------------------------
def roadblock_cells(ax, r, end: date) -> list:
    cells = _empty(ax)
    stop = r.resolved or end
    a, z = ax.cell(r.opened), ax.end_cell(stop)
    for x in range(max(0, a), min(ax.w, z + 1)):
        cells[x] = ("─", "over")
    for span in r.silent:
        for x in range(max(0, ax.cell(span.start)), min(ax.w, ax.end_cell(span.end) + 1)):
            cells[x] = ("┄", "bold:over")
    for d in r.followups:
        _put(cells, ax, ax.cell(d), "•", "ink")
    _put(cells, ax, a, "▲", "bold:over")
    if z != a:
        _put(cells, ax, z, "✓" if r.resolved else "▶", "bold:done" if r.resolved else "bold:over")
    return cells


_RB_KEY = {"▲": "bold:over", "•": "ink", "┄": "bold:over", "✓": "bold:done"}


def roadblock_rows(x: Ctx) -> list[Text]:
    pm, c, ax, bw = x.pm, x.cols, x.ax, x.bw
    rows = pm.roadblocks.rows
    s = pm.summary
    still = sum(1 for r in rows if r.resolved is None)
    tail = COPY["rb_tail"].format(n=s.roadblocks, open=s.days_open, silent=s.days_silent)
    if still:
        tail += COPY["rb_still"].format(k=still)
    out = [rule_row(TITLES["roadblocks"], tail, key_text(COPY["rb_key"], _RB_KEY), bw)]
    out += note_rows(pm.roadblocks.notes, bw)
    if not rows:
        out.append(_pad(_t((COPY["rb_empty"], HEX["mut"])), bw))
        return out
    names = stage_names(x.board, pm.project_id)
    for r in rows[:ROW_CAP]:
        right = _t((owner_label(r.owner), _st("soon", True) if not r.owner else HEX["hd"]),
                   (" · " + _lit(names.get(r.stage_id, "—"), 40), HEX["mut"]),
                   ((f" · {r.days_silent} wd silent") if r.days_silent else "", HEX["mut"]))
        out.append(row(c, _t((" ▲ ", _st("over", True)),
                             (_lit(r.text, c.label - 3), HEX["hd"])),
                       _fitted(f"{r.days_open}wd", c.chip, HEX["mut"], "right"),
                       _field(roadblock_cells(ax, r, pm.end), x),
                       _fitted(mon_d(r.resolved) if r.resolved else "open", c.end,
                               HEX["mut"], "right"), right, bw))
    if len(rows) > ROW_CAP:
        out.append(_more(len(rows) - ROW_CAP, "roadblocks", bw))
    return out


def owner_bar(days_open: int, days_silent: int, per: int, width: int) -> Text:
    n = min(width, max(1, days_open * per))
    s = min(n, days_silent * per)
    return _pad(_t(("━" * (n - s), HEX["over"]), ("┄" * s, _st("over", True))), width)


def owner_rows(x: Ctx) -> list[Text]:
    pm, c, ax, bw = x.pm, x.cols, x.ax, x.bw
    owners = list(pm.roadblocks.owners)
    out = [rule_row(TITLES["owners"], COPY["owners_tail"], None, bw)]
    if not owners:
        out.append(_pad(_t((COPY["rb_empty"], HEX["mut"])), bw))
        return out
    top = max(o.days_open for o in owners) or 1
    per = max(1, min(2, ax.w // top))
    for o in owners[:ROW_CAP]:
        right = f"{o.days_open} wd open · {o.days_silent} wd without follow-up" + (
            f" · {o.open} open" if o.open else "")
        label = views._plain_line(o.label)
        out.append(row(c, _t(("   " + _lit(label, c.label - 3),
                              _st("soon", True) if o.owner is None else HEX["hd"])),
                       _fitted(_plural(o.count, "block") if c.chip >= 10 else str(o.count),
                               c.chip, HEX["mut"], "right"),
                       owner_bar(o.days_open, o.days_silent, per, ax.w), Text(),
                       Text(right, style=HEX["mut"], no_wrap=True, end=""), bw))
    if len(owners) > ROW_CAP:
        out.append(_more(len(owners) - ROW_CAP, "owners", bw))
    return out


# --- ENTRIES BY KIND ------------------------------------------------------------------------
def kind_cells(ax, weeks, index: int, top: int, tone: str) -> list:
    cells = _empty(ax)
    for w in weeks:
        n = w.counts[index]
        if not n:
            continue
        glyph = EIGHTHS[max(1, round(8 * n / top))]
        for i in range(5):
            _put(cells, ax, ax.cell(w.monday + timedelta(days=i)), glyph, tone)
    return cells


def entry_rows(x: Ctx) -> list[Text]:
    ew, c, ax, bw = x.pm.entries, x.cols, x.ax, x.bw
    top = max((n for w in ew.weeks for n in w.counts), default=1) or 1
    out = [rule_row(TITLES["entries"], COPY["entries_tail"].format(
        n=sum(ew.totals), w=_plural(len(ew.weeks), "week"), t=top), None, bw)]
    out += note_rows(ew.notes, bw)
    for i, kind in enumerate(ew.kinds):
        total = ew.totals[i]
        busiest = max(ew.weeks, key=lambda w: w.counts[i]) if ew.weeks else None
        right = f"{total} {KIND_LABEL[kind]}" + (
            f" · busiest week {mon_d(busiest.monday)}" if busiest and busiest.counts[i] else "")
        out.append(row(c, _t(("   " + KIND_LABEL[kind], HEX[KIND_TONE[kind]])),
                       _fitted(str(total), c.chip, HEX["mut"], "right"),
                       _field(kind_cells(ax, ew.weeks, i, top, KIND_TONE[kind]), x), Text(),
                       Text(right, style=HEX["mut"], no_wrap=True, end=""), bw))
    return out


# --- ADDED AFTER THE START ------------------------------------------------------------------
def added_rows(x: Ctx) -> list[Text]:
    pm, c, ax, bw = x.pm, x.cols, x.ax, x.bw
    u = pm.unforeseen
    n, total = pm.summary.unforeseen, pm.summary.tasks
    pct = round(100 * n / total) if total else COPY["unknown"]
    tail = COPY["added_tail"].format(n=n, total=total, pct=pct,
                                     day=day_label(u.start) if u.start else COPY["unknown"])
    out = [rule_row(TITLES["added"], tail, None, bw)]
    out += note_rows(u.notes, bw)
    if not u.rows:
        out.append(_pad(_t((COPY["added_empty"], HEX["mut"])), bw))
        return out
    names = stage_names(x.board, pm.project_id)
    tasks = task_index(x.board)
    valid_by_proj = _stage_ids_by_project(x.board)
    for a in u.rows[:ROW_CAP]:
        cells = _empty(ax)
        _put(cells, ax, ax.cell(a.added), "+", "bold:bright")
        title = a.title if a.title is not None else COPY["deleted"]
        right = _lit(names.get(_task_stage_fast(tasks, valid_by_proj, a.task_id), "—"), 40) + (
            f" · {COPY['moved_in']}" if a.source == "moved" else "")
        out.append(row(c, _t((" + ", _st("bright", True)), (_lit(title, c.label - 3), HEX["hd"])),
                       Text(), _field(cells, x), _fitted(mon_d(a.added), c.end, HEX["mut"],
                                                         "right"),
                       Text(right, style=HEX["mut"], no_wrap=True, end=""), bw))
    if len(u.rows) > ROW_CAP:
        out.append(_more(len(u.rows) - ROW_CAP, "tasks", bw))
    return out


# --- DATE SLIPS -----------------------------------------------------------------------------
def slip_cells(ax, values) -> list:
    """`◇` the first value, `╌` to the last, `◆` between, `◆` bold on the last; a value off the
    field on its edge cell as `◂` / `▸` (E3-R3-12)."""
    cells = _empty(ax)

    def at(v):
        x = ax.cell(v)
        if x < 0:
            return 0, COPY["cut_mark"]
        if x >= ax.w:
            return ax.w - 1, COPY["clip_mark"]
        return x, None

    (a, ca), (z, cz) = at(values[0]), at(values[-1])
    for x in range(max(0, a), min(ax.w, z + 1)):
        cells[x] = ("╌", "soon")
    for v in values[1:-1]:
        x, c = at(v)
        _put(cells, ax, x, c or "◆", "soon")
    _put(cells, ax, z, cz or "◆", "soon" if cz else "bold:soon")
    _put(cells, ax, a, ca or "◇", "soon" if ca else "mut")
    return cells


_SLIP_KEY = {"◇": "mut", "◆": "soon"}


def slip_rows(x: Ctx) -> list[Text]:
    pm, c, ax, bw = x.pm, x.cols, x.ax, x.bw
    s = pm.slips
    proj = next((r for r in s.rows if r.scope == "project"), None)
    if s.notes and not s.rows:
        tail = COPY["slips_nodata"]
    else:
        tail = COPY["slips_tail"].format(s=s.slips, i=len(s.rows))
        if proj:
            tail += COPY["slips_project"].format(n=proj.slips, d=proj.days)
    out = [rule_row(TITLES["slips"], tail, key_text(COPY["slips_key"], _SLIP_KEY), bw)]
    out += note_rows(s.notes, bw)
    for r in s.rows[:ROW_CAP]:
        if not r.values:
            continue
        lead = f"{SCOPE_WORDS[r.scope]} · {r.slips}× · "
        chain = views.fit(" → ".join(mon_d(v) for v in r.values), max(1, c.right - len(lead)))
        out.append(row(c, _t(("   " + _lit(slip_name(r.scope, r.title), c.label - 3),
                              _st("bright", True) if r.scope == "project" else HEX["hd"])),
                       _fitted(f"+{r.days}wd", c.chip, HEX["soon"], "right"),
                       _field(slip_cells(ax, r.values), x),
                       _fitted(mon_d(r.values[-1]), c.end, HEX["mut"], "right"),
                       Text(lead + chain.rstrip(), style=HEX["mut"], no_wrap=True, end=""), bw))
    if len(s.rows) > ROW_CAP:
        out.append(_more(len(s.rows) - ROW_CAP, "slips", bw))
    return out


# --- PHASE LEAD TIMES -----------------------------------------------------------------------
def phase_bar(median, p90, top: int, width: int) -> Text:
    scale = max(1, min(4, (width - 2) // max(1, top)))
    m = max(1, round((median or 0) * scale))
    q = max(m, (p90 if p90 is not None else (median or 0)) * scale)
    clipped = q > width - 1
    m, q = min(m, width - 1), min(q, width - 1)
    return _pad(_t(("━" * m, HEX["hd"]), ("╌" * (q - m), HEX["mut"]),
                   ("▸" if clipped else "┤", HEX["mut"])), width)


_PH_KEY = {"━": "hd", "╌┤": "mut"}


def phase_rows(x: Ctx) -> list[Text]:
    pm, c, ax, bw = x.pm, x.cols, x.ax, x.bw
    ph = pm.phases
    out = [rule_row(TITLES["phases"], COPY["phases_tail"], key_text(COPY["phases_key"], _PH_KEY),
                    bw)]
    out += note_rows(ph.notes, bw)
    lead = ph.lead if ph.lead is not None and getattr(ph.lead, "count", 0) else None
    allp = [(r, r.p90, False) for r in ph.rows] + ([(lead, lead.p90, True)] if lead else [])
    rest = list(allp[1:]) or allp
    top = max(((p90 if p90 is not None else (r.max or 0)) for r, p90, _l in rest), default=1) or 1
    phases = list(getattr(x.board, "phases", ()) or ())
    first = phases[0] if phases else None
    for r, p90, is_lead in allp:
        if r.median is None:
            chip, fld = "—", _pad(Text(), ax.w)
        else:
            chip, fld = f"{r.median:g}wd", phase_bar(r.median, p90, top, ax.w)
        p90_txt = "—" if p90 is None else p90
        right = (f"{_plural(r.count, 'task')} · p90 {p90_txt} · max "
                 f"{r.max if r.max is not None else '—'}")
        if not is_lead and r.open:
            right += f" · {r.open} still in it"
        if not is_lead and r.phase == first:
            right += " · " + COPY["first_phase_note"]
        if is_lead:
            a = phases[1] if len(phases) > 1 else "—"
            z = phases[-1] if phases else "—"
            label = COPY["lead_label"].format(a=a, z=z)
        else:
            label = r.phase
        out.append(row(c, _t(("   " + _lit(label, c.label - 3),
                              _st("bright", True) if is_lead else HEX["hd"])),
                       _fitted(chip, c.chip, _st("bright", True) if is_lead else HEX["mut"],
                               "right"), fld, Text(),
                       Text(right, style=HEX["mut"], no_wrap=True, end=""), bw))
    return out


# --- the foot and the body ------------------------------------------------------------------
def foot_rows(codes, reader_skipped: int, unreadable: bool, pm, bw: int) -> list[Text]:
    rows = [_fitted(COPY["foot"].format(codes=", ".join(codes) or "no holidays"), bw, HEX["dim"])]
    pieces = []
    if unreadable:
        pieces.append(COPY["foot_unreadable"])
    elif reader_skipped:
        pieces.append(COPY["foot_lines"].format(n=_plural(reader_skipped, *FOOT_NOUNS["lines"])))
    for key, n in (("records", pm.skipped_records), ("entries", pm.skipped_entries),
                   ("left_out", pm.phases.left_out)):
        if n:
            pieces.append(COPY[f"foot_{key}"].format(n=_plural(n, *FOOT_NOUNS[key])))
    if pieces:
        rows.append(_fitted(COPY["foot_counts"].format(pieces=" · ".join(pieces)), bw,
                            HEX["soon"]))
    return rows


_RENDER = {"stages": stage_rows, "roadblocks": roadblock_rows, "owners": owner_rows,
           "entries": entry_rows, "added": added_rows, "slips": slip_rows,
           "phases": phase_rows}


def body_rows(pm, board, cols: Cols, ax, bw: int, reader_skipped: int = 0,
              unreadable: bool = False, cal=None):
    """(rows, anchors): the seven sections in order, a blank row before each but the first, then a
    blank row and the foot; `anchors` = each section's first row. The day is the axis's own."""
    cal = cal if cal is not None else models.board_calendar(board)
    hue = views._stage_hue(board.project_by_id(pm.project_id))
    x = Ctx(pm, board, cols, ax, bw, hue, cal, (ax.guides(), ax.weekends(cal)))
    out, anchors = [], {}
    for i, name in enumerate(SECTIONS):
        if i:
            out.append(_blank(bw))
        anchors[name] = len(out)
        out += _RENDER[name](x)
    out.append(_blank(bw))
    out += foot_rows(models.staged_calendar(board)[0], reader_skipped, unreadable, pm, bw)
    return out, anchors


# --- the head, the legend, the ruler --------------------------------------------------------
def _right_pieces(pm, full: bool) -> list:
    """The head's right part as (text, style) pieces: the delta tinted, the rest muted."""
    s = pm.summary
    mut = HEX["mut"]
    p, a = num(s.planned_days), num(s.actual_days)
    if not_started(pm):
        text = (COPY["right_open_not_started"].format(p=p, end=mon_d(s.planned_end))
                if full and s.planned_end else COPY["not_started"])
        return [(text, mut)]
    if pm.closed and s.delta is not None and s.actual_days is not None:
        tone = _st("soon", True) if s.delta > 0 else _st("done", True)
        if full:
            if s.planned_days:
                pct = round(100 * s.delta / s.planned_days)
                text = COPY["right_closed"].format(p=p, a=a, d=sgn(s.delta), pct=pct)
            else:
                text = COPY["right_closed_nopct"].format(p=p, a=a, d=sgn(s.delta))
            cut = text.rfind(" · ") + 3
        else:
            text = COPY["right_closed_short"].format(p=p, a=a, d=sgn(s.delta))
            cut = text.rfind(" ") + 1
        return [(text[:cut], mut), (text[cut:], tone)]
    if not pm.closed and s.planned_end and s.actual_days is not None:
        key = "right_open" if full else "right_open_short"
        return [(COPY[key].format(p=p, end=mon_d(s.planned_end), a=a), mut)]
    return [(COPY["right_unknown"].format(p=p, a=a), mut)]


def head_text(pm, chip: Text, width: int, today: date | None = None,
              hue: str = "violet") -> Text:
    """The head row: the board chip, `◆ POSTMORTEM · <name>`, the status piece by the end basis,
    the tasks and stages, and at the right the plan against actual; the pieces drop in the order
    of LLR-5974.3 until it fits with 3 cells to spare."""
    today = today or date.today()
    pre, _brace, _rest = COPY["head_core"].partition("{name}")
    core = [(pre, _st("bright", True)),
            (_lit(pm.name, HEAD_NAME), _st(hue, True))]
    if pm.closed:
        key = {"closed": "head_closed", "last activity": "head_closed_last"}.get(
            pm.end_basis, "head_closed_unknown")
        state = [(COPY[key].format(status=pm.status, day=day_label(pm.end)), HEX["mut"])]
    else:
        state = [(COPY["head_open"].format(day=day_label(today)), _st("soon", True))]
    extra = [(COPY["head_extra"].format(tasks=_plural(pm.summary.tasks, "task"),
                                        stages=_plural(len(pm.stages.rows), "stage")),
              HEX["mut"])]
    full, short = _right_pieces(pm, True), _right_pieces(pm, False)

    def length(pieces) -> int:
        return _t(*pieces).cell_len if pieces else 0

    for title, right in ((core + state + extra, full), (core + state, full),
                         (core + state, short), (core, short), (core, [])):
        if chip.cell_len + length(title) + length(right) + 3 <= width or not right:
            break
    out = Text(no_wrap=True, end="")
    out.append_text(chip)
    out.append_text(_t(*title))
    if right:
        out.append(" " * max(1, width - out.cell_len - length(right) - 1))
        out.append_text(_t(*right))
    return _pad(out, width)


def legend_text(pm, width: int, hue: str = "violet") -> Text:
    """` PLAN VS ACTUAL · plan = <source>` and, right-aligned, the key by what fits."""
    source = baseline(pm)
    kept = source == COPY["plan_kept"]
    left = _t((" ", ""), ("PLAN VS ACTUAL", _st("bright", True)), (" · plan = ", HEX["mut"]),
              (source, HEX["mut"] if kept else _st("soon", True)))
    basis = end_mark(pm)
    tones = {"╌": "mut", "┣━┫": "hue", "━": "hue", "┅": "soon", "▽": "mut", "▼": "bright"}
    full = COPY["legend_key_full"] + (COPY["legend_key_end"][basis] if basis else "")
    for key in (full, COPY["legend_key_short"], ""):
        if left.cell_len + len(key) + 3 <= width or not key:
            break
    if not key:
        return _pad(left, width)
    right = key_text(key, tones, hue)
    left.append(" " * max(1, width - left.cell_len - right.cell_len - 1))
    left.append_text(right)
    return _pad(left, width)


def ruler_texts(ax, pm, cols: Cols, width: int, today: date | None = None,
                cut: bool = False) -> list[Text]:
    """The shipped month and day rows on the axis with `▽` at the planned end, `▼` at the end day
    when the basis gives one, `◂` when the axis is cut; `today <Ddd Mon D>` at the left."""
    today = today or date.today()
    marks = {}
    pe = pm.summary.planned_end
    if pe:
        x = ax.end_cell(pe)
        if 0 <= x < ax.w:
            marks[x] = ("▽", "mut")
    if end_mark(pm):
        x = ax.end_cell(pm.end)
        if 0 <= x < ax.w:
            marks[x] = ("▼", "bright")
    if cut:
        marks[0] = (COPY["cut_mark"], "mut")
    month, day = views.gantt_ruler_texts(ax, today, marks)
    for x in marks:          # the shipped ruler bolds its marks; these are in their tone alone
        month.stylize("not bold", x, x + 1)          # (LLR-5973.4: `mut`, `bright`, `mut`)
    lw = cols.label + 1 + cols.chip
    words = views.fit(f"today {day_label(today)}", lw - 1, "right")
    body = words.lstrip()
    label = _t((words[:len(words) - len(body)], ""), (body, HEX["accent"]))
    return [_pad(_t(label, "  ", month), width), _pad(_t(" " * (lw + 1), day), width)]


# --- compiling ------------------------------------------------------------------------------
_HISTORY_CACHE_MAX = 16
# resolved history.jsonl path -> (st_mtime_ns, st_size, id(history.read), records, skipped)
_HISTORY_CACHE: dict[str, tuple[int, int, int, list[dict], int]] = {}


def _clear_history_cache() -> None:
    """Clear the stat-keyed postmortem history cache (inc12C, B9-8)."""
    _HISTORY_CACHE.clear()


def compile_postmortem(board, records, project_id, cal, today):
    """R2's engine, called through this name (one seam for the app, the view and the tests)."""
    return _engine.compile_postmortem(board, records, project_id, cal, today)


def compile_for(board, board_path, project_id: str, today: date):
    """(Postmortem or None, reader_skipped, unreadable): one history read (cached by
    `(resolved_path, st_mtime_ns, st_size, id(history.read))`, B9-8 / LLR-6224.1) and one
    compile (LLR-5970.6). The records list is passed even when empty, never None (R-E3-B9-13)."""
    read_fn = history.read
    cache_key: str | None = None
    stat_sig: tuple[int, int, int] | None = None
    try:
        hpath = history.history_path(board_path)
        cache_key = str(hpath.resolve())
        st = os.stat(hpath)
        stat_sig = (st.st_mtime_ns, st.st_size, id(read_fn))
    except OSError:
        if cache_key is not None:
            _HISTORY_CACHE.pop(cache_key, None)
    hit = _HISTORY_CACHE.get(cache_key) if cache_key is not None and stat_sig is not None else None
    if hit is not None and hit[:3] == stat_sig:
        records, skipped = list(hit[3]), hit[4]
    else:
        raw_records, skipped = read_fn(board_path, every_kind=True)
        cached_list = list(raw_records) if raw_records else []
        if cache_key is not None and stat_sig is not None:
            if cache_key not in _HISTORY_CACHE and len(_HISTORY_CACHE) >= _HISTORY_CACHE_MAX:
                _HISTORY_CACHE.pop(next(iter(_HISTORY_CACHE)))
            _HISTORY_CACHE[cache_key] = (*stat_sig, cached_list, skipped)
        records = list(cached_list)
    pm = compile_postmortem(board, records, project_id, models.board_calendar(board), today)
    return pm, skipped, (not records and skipped >= 1)


# --- the screen -----------------------------------------------------------------------------
class _PmScroll(VerticalScroll):
    can_focus = False


def _bindings() -> list:
    out = []
    for binds, _show, _label, _does in PM_KEYS:
        for keys, action in binds:
            out.append(Binding(keys, action, "", priority=True))
    return out


def keys_window() -> Text:
    out = Text(no_wrap=True, end="")
    out.append(COPY["keys_title"], style=_st("bright", True))
    for _binds, show, _label, does in PM_KEYS:
        out.append("\n  ")
        out.append(f"{show:<18}", style=KEY_STYLE)
        out.append(does, style=HEX["ink"])
    out.append("\n" + COPY["keys_foot"], style=HEX["dim"])
    return out


class PostmortemKeys(ModalScreen[None]):
    """`?` on the postmortem: its keys, generated from `PM_KEYS` (E3-R3-6)."""

    BINDINGS = [Binding("escape,question_mark,q", "dismiss", "", priority=True)]
    DEFAULT_CSS = """
    PostmortemKeys { align: center middle; }
    #pmk-box { width: 72; max-width: 96%; height: auto; max-height: 96%; padding: 0 2;
               background: #0d1219; border: round #334154; }
    """

    def compose(self) -> ComposeResult:
        yield VerticalScroll(Static(keys_window(), id="pmk-text", markup=False), id="pmk-box")

    def action_dismiss(self) -> None:
        self.dismiss(None)


class PostmortemView(Screen[None]):
    """`r`: the project's postmortem. Every key of it is a PRIORITY binding generated from
    `PM_KEYS`; the seat's keys do not act over it (the app's `check_action`)."""

    BINDINGS = _bindings()

    DEFAULT_CSS = """
    PostmortemView { background: #0d1117; overflow: hidden; }
    PostmortemView #pm-head { height: 1; }
    PostmortemView #pm-legend { height: 1; }
    PostmortemView #pm-ruler { height: 2; }
    PostmortemView #pm-scroll { height: 1fr; overflow-y: scroll; overflow-x: hidden;
                                scrollbar-size-vertical: 1; }
    PostmortemView #pm-body { height: auto; }
    PostmortemView #pm-bottom { dock: bottom; height: 3; }
    PostmortemView #pm-keys { height: 1; padding: 0 1; background: #0b0f17; }
    """

    def __init__(self, project_id: str, board_path: str, pm=None,
                 reader_skipped: int = 0) -> None:
        super().__init__()
        self.project_id = project_id
        self.board_path = board_path
        self.pm = pm
        self.reader_skipped = reader_skipped
        self.unreadable = False
        self.anchors: dict = {}
        self.section = 0
        self.today = date.today()
        self._shown: dict = {}
        self._painted_key: tuple | None = None
        self._painted_pm = None

    def compose(self) -> ComposeResult:
        yield Static(id="pm-head", markup=False)
        yield Static(id="pm-legend", markup=False)
        yield Static(id="pm-ruler", markup=False)
        with _PmScroll(id="pm-scroll"):
            yield Static(id="pm-body", markup=False)
        with Vertical(id="pm-bottom"):
            yield Ribbon(id="ribbon")
            yield StatusRow(id="statusrow")
            yield Static(id="pm-keys", markup=False)

    def _board(self):
        return self.app._real_board()

    def _compile(self, today: date):
        """One history read and one compile; keeps the reader's skipped count."""
        pm, skipped, unreadable = compile_for(self._board(), self.board_path, self.project_id,
                                              today)
        self.reader_skipped, self.unreadable = skipped, unreadable
        if pm is not None:
            self.pm = pm
        return pm

    def on_mount(self) -> None:
        ribbon = self.query_one("#ribbon", Ribbon)
        ribbon.clock1_key, ribbon.clock2_key = self._board().get_clocks()
        ribbon.update_clock()
        self.today = date.today()
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def on_date_change(self, today: date) -> None:
        """The shared `_tick` tells the view the date changed (LLR-5983.3): read and compile
        again with the new day, then repaint. A compilation that raises is refused as opening
        refuses it (LLR-5970.7): the held compilation and its day stay, one notice says why, and
        nothing leaves the timer callback (LLR-5983.6, E5-B9-7)."""
        try:
            self._compile(today)
        except Exception as exc:
            self.app.notify(COPY["refuse_failed"].format(reason=type(exc).__name__),
                            title=NOTICE_TITLE, severity="warning", markup=False)
        else:
            self.today = today
        self._paint()

    def _dims(self) -> tuple[int, int]:
        size = self.size
        return (size.width or self.app.size.width, size.height or self.app.size.height)

    def _set(self, widget: str, content: Text) -> None:
        if content != self._shown.get(widget):
            self.query_one(widget, Static).update(_inert(content))
            self._shown[widget] = content

    def _paint(self) -> None:
        """Repaint from the held compilation at the screen's size; reads no file."""
        pm = self.pm
        if pm is None:
            return
        w, _h = self._dims()
        board = self._board()
        today = self.today
        key = (w, today, self.reader_skipped, self.unreadable, getattr(board, "writes", 0))
        if self._painted_pm is pm and self._painted_key == key:
            return
        self._painted_pm = pm
        self._painted_key = key
        bw = max(1, w - SCROLLBAR)
        cols, ax, cut = cols_for(bw, pm, today)
        hue = views._stage_hue(board.project_by_id(pm.project_id))
        chip = views.board_chip_text(getattr(board, "label", None))
        rows, self.anchors = body_rows(pm, board, cols, ax, bw, self.reader_skipped,
                                       self.unreadable)
        head = head_text(pm, chip, w, today, hue)
        ruler = ruler_texts(ax, pm, cols, w, today, cut)
        stack = _join_rows(rows)
        self.query_one("#pm-body", Static).styles.width = bw
        self._set("#pm-head", head)
        self._set("#pm-legend", legend_text(pm, w, hue))
        self._set("#pm-ruler", _t(ruler[0], "\n", ruler[1]))
        if stack != self._shown.get("#pm-body"):
            self.query_one("#pm-body", Static).update(stack)
            self._shown["#pm-body"] = stack
        self._set("#pm-keys", _t(key_line(KEY_PAIRS, max(0, w - 2))))

    def _scroller(self):
        return self.query_one("#pm-scroll", _PmScroll)

    def action_close(self) -> None:
        self.app.pop_screen()

    def action_section(self, step: int) -> None:
        """`tab` / `shift+tab`: the next or previous of the seven sections, wrapping; the body
        scrolls to its first row (as far as it scrolls)."""
        self.section = (self.section + step) % len(SECTIONS)
        self._scroller().scroll_to(y=self.anchors.get(SECTIONS[self.section], 0), animate=False)

    def action_scroll(self, step: int) -> None:
        sc = self._scroller()
        sc.scroll_to(y=max(0, sc.scroll_y + step), animate=False)

    def action_page(self, step: int) -> None:
        sc = self._scroller()
        page = max(1, sc.size.height - 2)
        sc.scroll_to(y=max(0, sc.scroll_y + step * page), animate=False)

    def action_report(self) -> None:
        self.app.postmortem_report(self.project_id)

    def action_open_export(self) -> None:
        """`o`: open the last export while its toast is up (10 s): the app's single-use offer."""
        offer = self.app._report_offer
        self.app._report_offer = None
        if offer is not None and self.app._report_clock() < offer[1]:
            self.app._open_report(offer[0])

    def action_keys(self) -> None:
        self.app.push_screen(PostmortemKeys())
