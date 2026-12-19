"""Compute the examples quoted in incR3/01-requirements.md (US-5906, US-5907): the postmortem view
(`r`), its seat row, palette row and `?` legend row, and the `H` report's postmortem section and
«Closed projects» table.

Every value a requirement quotes is produced here and written to `examples.json` beside this
script, never typed. TODAY is frozen at Friday 2026-12-18. HOME is forced to a throwaway folder
before any `taskboard` import; the clipboard and the network are never touched; nothing under
`taskboard/` or `tests/` is edited; the only file written is `examples.json` beside this script.

The engine (interfaces.md §R2→R3). `taskboard/postmortem.py` is used when it is importable;
until then R2's own mirror (`incR2/examples/compute_examples.py`) is run in memory with a
non-`__main__` name, so it writes nothing, and its fixture (BOARD, RECORDS, CAL) is reused. No
R2 rule is restated here, with one declared exception: the fields R-E3-B9-15 orders R2 to add
and the mirror does not carry yet are filled by `standin()`, literally as E3-R2-8 proposes them
(listed in `provenance.standin`). A difference between a stand-in and R2's corrected engine is a
seam to rule on, never a value to retype: regenerate this file.

The view's own formats (the columns, the axis, the rows, the cells) are the reference painter
below, written to the requirements; the field ground (lattice, weekends, today rule) is the
shipped `views.gantt_field_text`, the ruler the shipped `views.gantt_ruler_texts`, the key line
the shipped `keymap.key_line`, the `?` Global line the shipped `modals.global_lines`.

Run from the worktree root:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-18-batch-02/incR3/examples/compute_examples.py`
"""
import dataclasses
import html
import json
import os
import runpy
import sys
import tempfile
import time
import unicodedata
from datetime import date, timedelta
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="incr3-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from rich.cells import cell_len  # noqa: E402

from taskboard import entries, keymap, models, views  # noqa: E402
from taskboard.keymap import KEYMAP, Key  # noqa: E402

assert Path(models.__file__).resolve().is_relative_to(ROOT), models.__file__

TODAY = date(2026, 12, 18)                       # a Friday
ONE = timedelta(days=1)
R2_SCRIPT = ROOT / ".dev-flow" / "2026-12-18-batch-02" / "incR2" / "examples" / "compute_examples.py"
SIZES = ((196, 62), (194, 29), (80, 24))
SMALL = ((60, 16), (40, 12))

# ================================================================================================
# The pinned constants and copy of R3 (the requirements quote these keys)
# ================================================================================================
PINNED_ROWS = 4            # head, legend, month row, day row
BOTTOM_ROWS = 3            # clock row, status line, key line
SCROLLBAR = 1              # the body's vertical scrollbar column
ROW_CAP = 50               # rows a list section paints before its "… more" line
HEAD_NAME = 40             # the head's project name, in cells
SECTIONS = ("stages", "roadblocks", "owners", "entries", "added", "slips", "phases")
TITLES = {"roadblocks": "ROADBLOCKS", "owners": "BY OWNER", "entries": "ENTRIES BY KIND",
          "added": "ADDED AFTER THE START", "slips": "DATE SLIPS",
          "phases": "PHASE LEAD TIMES"}
KIND_LABEL = {"roadblock": "roadblocks", "followup": "follow-ups", "resolved": "resolved",
              "task": "tasks", "note": "notes"}
KIND_TONE = {"roadblock": "over", "followup": "soon", "resolved": "done", "task": "bright",
             "note": "hd"}
SCOPE_WORDS = {"task": "task due", "stage": "stage end", "project": "project due"}
EIGHTHS = " ▁▂▃▄▅▆▇█"
KEY_PAIRS = [("esc", "Close"), ("tab / ⇧tab", "Next / previous section"),
             ("↑↓ pgup pgdn", "Scroll"), ("H", "Report with this section"),
             ("o", "Open it (10 s)")]
COPY = {
    "title": "Postmortem",
    "refuse_view": "Opens from the kanban or the gantt: focus a project with F, then r.",
    "refuse_no_project": "Select a card of a project, or focus a project with F, then r.",
    "refuse_no_stages": "{name} has no stages: the postmortem compares stages planned against "
                        "actual — p plans them.",
    "refuse_failed": "The postmortem could not be compiled: {reason}",
    "no_compilation": "no compilation",
    "lens": "Postmortem works on one board — esc leaves the lens first.",
    "head_core": "◆ POSTMORTEM · {name}",
    "head_closed": " · {status} {day}",
    "head_open": " · OPEN — numbers to {day}",
    "head_extra": " · {tasks} · {stages}",
    "right_closed": "plan {p} wd → actual {a} wd · {d:+d} wd ({pct:+d}%)",
    "right_closed_short": "{p}→{a}wd {d:+d}",
    "right_open": "plan {p} wd to {end} · {a} wd so far",
    "right_open_short": "{a} of {p} wd",
    "legend_lead": " PLAN VS ACTUAL · plan = ",
    "plan_kept": "the plan as kept",
    "plan_stored": "the stages' dates as they are now (no plan was kept)",
    "plan_mixed": "the plan as kept · {n} of {m} stages as they are now",
    "legend_key_full": "╌ plan  ┣━┫ actual, within its planned size  ┅ past it  ▽ plan end  "
                       "▼ closed",
    "legend_key_short": "╌ plan  ━ actual  ┅ past",
    "rb_tail": " · {n} · {open} wd open · {silent} wd without follow-up",
    "rb_still": " · {k} still open",
    "rb_key": "▲ opened  • follow-up  ┄ no follow-up past the promised day  ✓ resolved",
    "rb_empty": "   no roadblock was logged",
    "owners_tail": " · who held them, and how long nobody followed up",
    "entries_tail": " · {n} in {w} · one column per week, height = entries that week "
                    "(tallest {t})",
    "added_tail": " · {n} of {total} tasks ({pct}%) · after {day}",
    "added_empty": "   no task was added after the start",
    "slips_tail": " · {s} dates moved later, {i} items",
    "slips_project": " · the project's due {n}× (+{d} wd)",
    "slips_nodata": " · no data",
    "slips_key": "◇ first kept  ◆ each later date",
    "phases_tail": " · working days each task sat in a phase (median, and the slowest 10%)",
    "phases_key": "━ median  ╌┤ p90",
    "lead_label": "lead time  {a} → {z}",
    "first_phase_note": "made by the plan, they wait for their stage",
    "note_row": "   ◌ {note}",
    "more": "   … {n} more {what} — H writes them all",
    "deleted": "(deleted task)",
    "moved_in": "moved in",
    "foot": "   numbers from the board (stages, entries, tasks) and its history (plan kept, date "
            "changes, stage states, phase moves) · working days on the board's calendar "
            "({codes})",
    "foot_skipped": " · {n} history lines skipped",
    "no_owner_label": "no owner",
    "picker_title_1": "Projects  —  e edit · x archive · d delete",
    "picker_title_2": "m move to board · r postmortem · esc close",
    "picker_chip": "  ·  ✓ r",
    "report_h2_closed": "Postmortem · {name} · {status} {day}, {year}",
    "report_h2_open": "Postmortem · {name} · open — numbers to {day}",
    "report_sub": "Plan = {plan}. Working days on the board's calendar ({codes}). Every number "
                  "comes from the board and its history.",
    "closed_h2": "Closed projects",
    "closed_head": ["project", "board", "closed", "plan → actual", "Δ wd", "roadblocks",
                    "wd without follow-up", "dates moved later"],
    "stage_head": ["stage", "plan", "actual", "plan wd", "actual wd", "Δ", "start",
                   "roadblocks", "slips", "added"],
    "rb_head": ["roadblock", "stage", "owner", "opened", "resolved", "wd open",
                "without follow-up", "follow-ups"],
    "slip_head": ["item", "what", "dates", "slips", "+wd"],
    "added_head": ["task", "stage", "added", "how"],
    "tiles": ["past the plan · {p} → {a}", "roadblocks · {open} wd open", "without follow-up",
              "dates moved later", "tasks added after the start", "median lead time"],
}
SEAT_ROW = dict(keys="r", show="r", action="postmortem", label="Postmortem", group="misc",
                bar=False, views=("kanban", "gantt"),
                words=("retro", "metrics", "retrospectiva", "cierre", "métricas",
                       "lecciones aprendidas"))
README_ROW = ("| `r` | Postmortem | In the kanban or the gantt, with a project focused (`F`) or one "
              "of its cards selected, or on a row of `P`'s list: the project's closing numbers on "
              "the stage gantt's day axis — plan against actual per stage, roadblocks and who held "
              "them, entries per week, tasks added after the start, date slips, phase lead times. An "
              "open project shows its numbers to today. `tab` / `⇧tab` jump between sections, `H` "
              "writes the project's report with this section, `esc` closes |")
TONES = {
    "head_title": "bold bright", "head_name": "bold <project hue>", "head_closed": "mut",
    "head_open": "bold soon", "head_delta_over": "bold soon", "head_delta_within": "bold done",
    "legend_title": "bold bright", "legend_plan_stored": "bold soon", "ruler_today": "accent",
    "rule_dash": "frame", "rule_title": "bold bright", "rule_tail": "mut",
    "ghost": "mut", "actual": "<project hue>", "past": "soon", "active_end": "bold <project hue>",
    "rb_open": "over", "rb_silent": "bold over", "rb_follow": "ink", "rb_opened": "bold over",
    "rb_resolved": "bold done", "rb_still": "bold over", "owner_none": "bold soon",
    "added_mark": "bold bright", "slip_first": "mut", "slip_walk": "soon", "slip_last": "bold soon",
    "phase_median": "hd", "lead_median": "bold bright", "phase_p90": "mut",
    "note": "soon", "more": "dim", "picker_chip": "done", "kinds": KIND_TONE,
}
ACCENT_ROLES = ["the ruler's `today <Ddd Mon D>` label", "the field ground's today rule `╎` "
                "(shipped `gantt_field_text`)", "the month row's today mark (shipped "
                "`gantt_ruler_texts`)"]


# ================================================================================================
# The engine: taskboard.postmortem, else R2's mirror (run in memory, it writes nothing)
# ================================================================================================
def load_engine():
    ns = runpy.run_path(str(R2_SCRIPT), run_name="incr2_mirror")   # its fixture, always
    try:
        from taskboard import postmortem as pm_mod                  # noqa: F401
        return "taskboard.postmortem", pm_mod.compile_postmortem, ns
    except ImportError:
        return "incR2/examples/compute_examples.py (mirror, in memory)", ns["compile_postmortem"], ns


ENGINE, COMPILE, NS = load_engine()
os.environ["HOME"] = tempfile.mkdtemp(prefix="incr3-examples-")   # the mirror set its own
BOARD, RECORDS, CAL = NS["BOARD"], NS["RECORDS"], NS["CAL"]
WD = NS["Workdays"](CAL, TODAY)
STANDIN_USED: set = set()
HOSTILE_SECONDS: list = []


@dataclasses.dataclass
class Facts:
    """What the view reads, per the R2→R3 seam (I-R3-1): R2's fields, or a declared stand-in."""
    pm: object
    planned_start: date | None
    planned_end: date | None
    planned_days: int | None
    actual_days: int | None
    delta: int | None
    stages: list            # (row, start_shift, so_far)
    rbs: list               # (row, followups, silent)
    slips: list             # (row, values, scope, name)
    phases: list            # (row, p90)
    lead: object
    summary: dict


def _get(obj, name, fallback):
    if hasattr(obj, name):
        return getattr(obj, name)
    STANDIN_USED.add(f"{type(obj).__name__}.{name}")
    return fallback()


def standin(pm) -> Facts:
    """The view's reading of one compilation (I-R3-1): R2's fields by their corrected names
    (`Postmortem.summary`, `StageRow.start_shift` / `so_far`, `RoadblockRow.followups` /
    `silent`, `SlipRow.scope` / `ref_id` / `values`, `PhaseRow.p90`, `Phases.lead`). A field the
    engine does not carry is recorded in `STANDIN_USED` and read as absent (None / empty), never
    recomputed here."""
    s = _get(pm, "summary", lambda: None)

    def sv(name):
        return getattr(s, name, None) if s is not None else None

    stages = [(r, _get(r, "start_shift", lambda: None), _get(r, "so_far", lambda: None))
              for r in pm.stages.rows]
    rbs = []
    for r in pm.roadblocks.rows:
        fol = tuple(_get(r, "followups", lambda: ()))
        sil = tuple((x.start, x.end) for x in _get(r, "silent", lambda: ()))
        rbs.append((r, fol, sil))
    slips = []
    for r in pm.slips.rows:
        slips.append((r, tuple(_get(r, "values", lambda: ())), _get(r, "scope", lambda: "task"),
                      r.title))
    phases = [(r, _get(r, "p90", lambda: None)) for r in pm.phases.rows]
    lead = _get(pm.phases, "lead", lambda: None)
    if lead is not None and not getattr(lead, "count", 0):
        lead = None
    summary = dataclasses.asdict(s) if s is not None else {}
    return Facts(pm, sv("planned_start"), sv("planned_end"), sv("planned_days"),
                 sv("actual_days"), sv("delta"), stages, rbs, slips, phases, lead, summary)


# ================================================================================================
# The reference painter (plain text; the tones are the TONES table)
# ================================================================================================
def mon_d(d):
    return entries.mon_d(d)


def day_label(d):
    return entries.day_label(d)


def plural(n, word, many=None):
    return f"{n} {word if n == 1 else (many or word + 's')}"


def lit(text, w):
    return views._stage_cut(text, w)


def rj(text, w):
    return views.fit(text, w, "right")


def pad(s, w):
    """Exactly `w` cells: cut on the right, or padded."""
    if cell_len(s) > w:
        from rich.cells import set_cell_size
        return set_cell_size(s, w)
    return s + " " * (w - cell_len(s))


@dataclasses.dataclass
class Cols:
    label: int
    chip: int
    field: int
    end: int
    right: int
    gutters: int


def axis_span(f: Facts):
    pm = f.pm
    days = [pm.end] + [d for d in (pm.start, f.planned_start, f.planned_end) if d]
    for r, _s, _so in f.stages:
        days += [d for d in (r.planned_start, r.planned_end, r.start, r.closed) if d]
    for _r, values, scope, _n in f.slips:
        if scope in ("stage", "project"):
            days += list(values)
    return min(days) - ONE, max(days) + 2 * ONE


def cols_for(bw: int, f: Facts):
    if bw >= 150:
        label, chip, end, right_min = 26, 12, 7, 40
    elif bw >= 100:
        label, chip, end, right_min = 24, 11, 7, 0
    else:
        label, chip, end, right_min = 15, 7, 0, 0
    gut = 4 if end else 3
    lo, hi = axis_span(f)
    avail = max(10, bw - label - chip - end - gut - right_min)
    need = (hi - lo).days + 1
    k = next((s for s in views.GANTT_SCALES if need <= avail * s), views.GANTT_SCALES[-1])
    field_w = min(avail, int(need / k) + 2)
    right = bw - label - chip - end - field_w - gut
    if right < 12:
        right = 0
    ax = views.gantt_axis(field_w, TODAY, lo, hi, lo)
    return Cols(label, chip, field_w, end, right, gut), ax, (lo, hi)


def field_plain(cells, ax) -> str:
    return views.gantt_field_text(cells, ax, ax.guides(), ax.weekends(CAL)).plain


def row(c: Cols, label, chip, fld, end, right, bw):
    out = pad(label, c.label) + " " + pad(chip, c.chip) + " " + fld + " "
    if c.end:
        out += pad(end, c.end) + " "
    if c.right:
        out += views.fit(right, c.right)
    return pad(out, bw)


def rule(title, tail, key, bw):
    head = f"── {title}{tail} "
    if cell_len(head) + 1 > bw:
        return pad(views.fit(head.rstrip(), bw - 1) + " ", bw)
    k = key if key and bw >= 150 else ""
    fill = max(1, bw - cell_len(head) - (cell_len(k) + 2 if k else 0))
    out = head + "─" * fill + (f" {k} " if k else "")
    return pad(out, bw)


def empty_cells(ax):
    return [(" ", "dim")] * ax.w


def put(cells, ax, x, g, tone):
    if 0 <= x < ax.w:
        cells[x] = (g, tone)


def ghost_cells(ax, r, so_far_end, hue):
    cells = empty_cells(ax)
    if r.planned_start and r.planned_end:
        a, z = ax.cell(r.planned_start), ax.end_cell(r.planned_end)
        for x in range(max(0, a), min(ax.w, z + 1)):
            cells[x] = ("╌", "mut")
        put(cells, ax, a, "╶", "mut")
        put(cells, ax, z, "╴", "mut")
    if r.start is None:
        return cells
    end = r.closed or so_far_end
    size = r.planned_days or 0
    size_end = (models_add(r.start, max(0, size - 1)) if CAL.is_workday(r.start)
                else models_add(r.start, size))
    a2, z2 = ax.cell(r.start), ax.end_cell(end)
    k = ax.end_cell(min(size_end, end)) if size else a2 - 1
    for x in range(max(0, a2), min(ax.w, z2 + 1)):
        cells[x] = ("━", hue) if x <= k else ("┅", "soon")
    put(cells, ax, a2, "┣", hue)
    if r.closed is not None:
        put(cells, ax, z2, "┫", hue if z2 <= k else "soon")
    else:
        put(cells, ax, z2, "▶", "bold:" + hue)
    return cells


def models_add(d, n):
    from taskboard import dates
    return dates.add_workdays(d, n, CAL)


def project_cells(ax, f: Facts, hue):
    pm = f.pm
    cells = empty_cells(ax)
    if f.planned_start and f.planned_end:
        a, z = ax.cell(f.planned_start), ax.end_cell(f.planned_end)
        for x in range(max(0, a), min(ax.w, z + 1)):
            cells[x] = ("╌", "mut")
    else:
        z = ax.w
    if pm.start is None:
        return cells
    a2, z2 = ax.cell(pm.start), ax.end_cell(pm.end)
    for x in range(max(0, a2), min(ax.w, z2 + 1)):
        cells[x] = ("─", hue) if x <= z else ("┄", "soon")
    put(cells, ax, a2, "●", hue)
    if pm.closed:
        put(cells, ax, z2, "┤", "soon" if z2 > z else hue)
    else:
        put(cells, ax, z2, "▶", hue)
    return cells


def rb_cells(ax, r, fol, sil, end):
    cells = empty_cells(ax)
    stop = r.resolved or end
    a, z = ax.cell(r.opened), ax.end_cell(stop)
    for x in range(max(0, a), min(ax.w, z + 1)):
        cells[x] = ("─", "over")
    for s0, s1 in sil:
        for x in range(max(0, ax.cell(s0)), min(ax.w, ax.end_cell(s1) + 1)):
            cells[x] = ("┄", "bold:over")
    for d in fol:
        put(cells, ax, ax.cell(d), "•", "ink")
    put(cells, ax, a, "▲", "bold:over")
    if z != a:
        put(cells, ax, z, "✓" if r.resolved else "▶", "bold:done" if r.resolved else "bold:over")
    return cells


def kind_cells(ax, weeks, idx, top, tone):
    cells = empty_cells(ax)
    for w in weeks:
        n = w.counts[idx]
        if not n:
            continue
        g = EIGHTHS[max(1, round(8 * n / top))]
        for i in range(5):
            put(cells, ax, ax.cell(w.monday + timedelta(days=i)), g, tone)
    return cells


def slip_cells(ax, values):
    cells = empty_cells(ax)
    a, z = ax.cell(values[0]), ax.cell(values[-1])
    for x in range(max(0, a), min(ax.w, z + 1)):
        cells[x] = ("╌", "soon")
    for v in values[1:-1]:
        put(cells, ax, ax.cell(v), "◆", "soon")
    put(cells, ax, z, "◆", "bold:soon")
    put(cells, ax, a, "◇", "mut")
    return cells


def bar(units_total, units_silent, per, w):
    n = min(w, max(1, units_total * per))
    s = min(n, units_silent * per)
    return pad("━" * (n - s) + "┄" * s, w)


def phase_bar(median, p90, top, w):
    scale = max(1, min(4, (w - 2) // max(1, top)))
    m = max(1, round((median or 0) * scale))
    q = max(m, (p90 if p90 is not None else (median or 0)) * scale)
    clipped = q > w - 1
    m, q = min(m, w - 1), min(q, w - 1)
    return pad("━" * m + "╌" * (q - m) + ("▸" if clipped else "┤"), w)


def project_of(pid):
    return BOARD.project_by_id(pid)


def stage_names(pid):
    p = project_of(pid)
    return {s.id: s.name for s in models.project_stages(p)} if p else {}


def task_stage(tid):
    t = BOARD.task_by_id(tid)
    return getattr(t, "stage_id", None) if t else None


def head(f: Facts, w, chip):
    pm = f.pm
    core = chip + COPY["head_core"].format(name=lit(pm.name, HEAD_NAME))
    state = (COPY["head_closed"].format(status=pm.status, day=day_label(pm.end)) if pm.closed
             else COPY["head_open"].format(day=day_label(TODAY)))
    extra = COPY["head_extra"].format(tasks=plural(pm.unforeseen.total, "task"),
                                      stages=plural(len(f.stages), "stage"))
    p = "—" if f.planned_days is None else f.planned_days
    a = "—" if f.actual_days is None else f.actual_days
    if pm.closed and f.delta is not None:
        pct = round(100 * f.delta / f.planned_days) if f.planned_days else 0
        full = COPY["right_closed"].format(p=p, a=a, d=f.delta, pct=pct)
        short = COPY["right_closed_short"].format(p=p, a=a, d=f.delta)
    elif not pm.closed and f.planned_end:
        full = COPY["right_open"].format(p=p, end=mon_d(f.planned_end), a=a)
        short = COPY["right_open_short"].format(p=p, a=a)
    else:
        full = short = f"plan {p} wd → actual {a} wd"
    for title, right in ((core + state + extra, full), (core + state, full),
                         (core + state, short), (core, short), (core, "")):
        if cell_len(title) + cell_len(right) + 3 <= w or not right:
            break
    if not right:
        return pad(title, w)
    return pad(title + " " * max(1, w - cell_len(title) - cell_len(right) - 1) + right, w)


def baseline(f: Facts):
    froms = [r.planned_from for r, _s, _so in f.stages]
    stored = sum(1 for x in froms if x != "history")
    if stored == 0:
        return COPY["plan_kept"]
    if stored == len(froms):
        return COPY["plan_stored"]
    return COPY["plan_mixed"].format(n=stored, m=len(froms))


def legend(f: Facts, w):
    left = COPY["legend_lead"] + baseline(f)
    for key in (COPY["legend_key_full"], COPY["legend_key_short"], ""):
        if cell_len(left) + cell_len(key) + 3 <= w or not key:
            break
    if not key:
        return pad(left, w)
    return pad(left + " " * max(1, w - cell_len(left) - cell_len(key) - 1) + key, w)


def ruler(ax, f: Facts, c: Cols, w):
    marks = {}
    if f.planned_end:
        x = ax.end_cell(f.planned_end)
        if 0 <= x < ax.w:
            marks[x] = ("▽", "mut")
    if f.pm.closed:
        x = ax.end_cell(f.pm.end)
        if 0 <= x < ax.w:
            marks[x] = ("▼", "bright")
    month, day = views.gantt_ruler_texts(ax, TODAY, marks)
    lw = c.label + 1 + c.chip
    label = views.fit(f"today {day_label(TODAY)}", lw - 1, "right")
    return [pad(label + " " + " " + month.plain, w), pad(" " * lw + " " + day.plain, w)]


def stage_chip(r, w, so_far=None):
    actual = r.actual_days if r.actual_days is not None else so_far
    if actual is None or r.planned_days is None:
        return rj(f"{r.planned_days}wd" if r.planned_days is not None else "", w)
    d = actual - r.planned_days
    tail = f" {d:+d}" if d else " ="
    body = f"{r.planned_days}→{actual}wd{tail}"
    if w < 10:
        body = tail.strip()
    return rj(body, w)


def stage_right(f, r, shift, slips_n, added_n, rbs_n):
    bits = []
    if r.state == "active":
        bits.append("still open")
    elif r.actual_days is None and r.why:
        bits.append(r.why)
    if shift and shift > 0:
        bits.append(f"started {shift} wd late")
    if rbs_n:
        bits.append(f"▲ {rbs_n}")
    if slips_n:
        bits.append(plural(slips_n, "slip"))
    if added_n:
        bits.append(f"+{added_n} added")
    return " · ".join(bits)


def per_stage(f):
    """Rows per stage id: roadblocks by `stage_id`; slips by a stage end's `ref_id` or a task
    due's task's stage on the board; added tasks by their task's stage on the board."""
    rb_by, slip_by, add_by = {}, {}, {}
    for r, _fo, _si in f.rbs:
        rb_by[r.stage_id] = rb_by.get(r.stage_id, 0) + 1
    for r, _v, scope, _n in f.slips:
        sid = r.ref_id if scope == "stage" else (task_stage(r.ref_id) if scope == "task"
                                                 else None)
        if sid is not None:
            slip_by[sid] = slip_by.get(sid, 0) + 1
    for a in f.pm.unforeseen.rows:
        sid = task_stage(a.task_id)
        add_by[sid] = add_by.get(sid, 0) + 1
    return rb_by, slip_by, add_by


def sec_stages(f, c, ax, bw, hue):
    pm = f.pm
    out = []
    chip = (f"{f.planned_days}→{f.actual_days}wd" if pm.closed else
            f"{f.actual_days}/{f.planned_days}wd")
    end = mon_d(pm.end) if pm.closed else "open"
    if pm.closed and f.delta is not None:
        right = f"plan end {mon_d(f.planned_end)} · closed {f.delta:+d} wd" if f.planned_end \
            else f"closed {f.delta:+d} wd"
    else:
        right = (f"plan end {mon_d(f.planned_end)} · " if f.planned_end else "") + \
            f"{f.actual_days} wd so far"
    out.append(row(c, " ▾ " + lit(pm.name, c.label - 3), rj(chip, c.chip),
                   field_plain(project_cells(ax, f, hue), ax), rj(end, c.end), right, bw))
    rb_by, slip_by, add_by = per_stage(f)
    for r, shift, so_far in f.stages:
        end = (mon_d(r.closed) if r.closed else ("so far" if r.state == "active" and r.start
                                                 else "—"))
        out.append(row(c, "  " + lit(r.name, c.label - 2), stage_chip(r, c.chip, so_far),
                       field_plain(ghost_cells(ax, r, pm.end, hue), ax), rj(end, c.end),
                       stage_right(f, r, shift, slip_by.get(r.stage_id, 0),
                                   add_by.get(r.stage_id, 0), rb_by.get(r.stage_id, 0)), bw))
    return out


def notes_rows(notes, bw):
    return [pad(COPY["note_row"].format(note=views._plain_line(n)), bw) for n in notes]


def owner_label(h):
    return f"@{views._plain_line(h)}" if h else COPY["no_owner_label"]


def sec_roadblocks(f, c, ax, bw):
    pm = f.pm
    rows = f.rbs
    still = sum(1 for r, _f, _s in rows if r.resolved is None)
    tail = COPY["rb_tail"].format(n=len(rows), open=sum(r.days_open for r, _f, _s in rows),
                                  silent=sum(r.days_silent for r, _f, _s in rows))
    if still:
        tail += COPY["rb_still"].format(k=still)
    out = [rule(TITLES["roadblocks"], tail, COPY["rb_key"], bw)]
    out += notes_rows(pm.roadblocks.notes, bw)
    if not rows:
        out.append(pad(COPY["rb_empty"], bw))
        return out
    names = stage_names(pm.project_id)
    for r, fol, sil in rows[:ROW_CAP]:
        right = owner_label(r.owner) + (f" · {lit(names.get(r.stage_id, '—'), 40)}") + \
            (f" · {r.days_silent} wd silent" if r.days_silent else "")
        out.append(row(c, " ▲ " + lit(r.text, c.label - 3), rj(f"{r.days_open}wd", c.chip),
                       field_plain(rb_cells(ax, r, fol, sil, pm.end), ax),
                       rj(mon_d(r.resolved) if r.resolved else "open", c.end), right, bw))
    if len(rows) > ROW_CAP:
        out.append(pad(COPY["more"].format(n=len(rows) - ROW_CAP, what="roadblocks"), bw))
    return out


def sec_owners(f, c, ax, bw):
    owners = list(f.pm.roadblocks.owners)
    out = [rule(TITLES["owners"], COPY["owners_tail"], "", bw)]
    if not owners:
        out.append(pad(COPY["rb_empty"], bw))
        return out
    top = max(o.days_open for o in owners) or 1
    per = max(1, min(2, ax.w // top))
    for o in owners[:ROW_CAP]:
        right = f"{o.days_open} wd open · {o.days_silent} wd without follow-up" + \
            (f" · {o.open} open" if o.open else "")
        out.append(row(c, "   " + lit(views._plain_line(o.label), c.label - 3),
                       rj(plural(o.count, "block") if c.chip >= 10 else str(o.count), c.chip),
                       bar(o.days_open, o.days_silent,
                                                                 per, ax.w), "", right, bw))
    if len(owners) > ROW_CAP:
        out.append(pad(COPY["more"].format(n=len(owners) - ROW_CAP, what="owners"), bw))
    return out


def sec_entries(f, c, ax, bw):
    ew = f.pm.entries
    top = max((n for w in ew.weeks for n in w.counts), default=1) or 1
    out = [rule(TITLES["entries"], COPY["entries_tail"].format(
        n=sum(ew.totals), w=plural(len(ew.weeks), "week"), t=top), "", bw)]
    out += notes_rows(ew.notes, bw)
    for i, kind in enumerate(ew.kinds):
        total = ew.totals[i]
        busiest = max(ew.weeks, key=lambda w: w.counts[i]) if ew.weeks else None
        right = f"{total} {KIND_LABEL[kind]}" + (
            f" · busiest week {mon_d(busiest.monday)}" if busiest and busiest.counts[i] else "")
        out.append(row(c, "   " + KIND_LABEL[kind], rj(str(total), c.chip),
                       field_plain(kind_cells(ax, ew.weeks, i, top, KIND_TONE[kind]), ax),
                       "", right, bw))
    return out


def sec_added(f, c, ax, bw):
    u = f.pm.unforeseen
    n = len(u.rows)
    pct = round(100 * n / u.total) if u.total else 0
    tail = COPY["added_tail"].format(n=n, total=u.total, pct=pct,
                                     day=day_label(u.start) if u.start else "—")
    out = [rule(TITLES["added"], tail, "", bw)]
    out += notes_rows(u.notes, bw)
    if not u.rows:
        out.append(pad(COPY["added_empty"], bw))
        return out
    names = stage_names(f.pm.project_id)
    for a in u.rows[:ROW_CAP]:
        cells = empty_cells(ax)
        put(cells, ax, ax.cell(a.added), "+", "bold:bright")
        title = a.title if a.title is not None else COPY["deleted"]
        right = lit(names.get(task_stage(a.task_id), "—"), 40) + \
            (f" · {COPY['moved_in']}" if a.source == "moved" else "")
        out.append(row(c, " + " + lit(title, c.label - 3), "", field_plain(cells, ax),
                       rj(mon_d(a.added), c.end), right, bw))
    if n > ROW_CAP:
        out.append(pad(COPY["more"].format(n=n - ROW_CAP, what="tasks"), bw))
    return out


def sec_slips(f, c, ax, bw):
    s = f.pm.slips
    proj = next(((r, v) for r, v, scope, _n in f.slips if scope == "project"), None)
    if s.notes and not s.rows:
        tail = COPY["slips_nodata"]
    else:
        tail = COPY["slips_tail"].format(s=s.slips, i=len(s.rows))
        if proj:
            tail += COPY["slips_project"].format(n=proj[0].slips, d=proj[0].days)
    out = [rule(TITLES["slips"], tail, COPY["slips_key"], bw)]
    out += notes_rows(s.notes, bw)
    for r, values, scope, name in f.slips[:ROW_CAP]:
        if not values:
            continue
        lead = f"{SCOPE_WORDS[scope]} · {r.slips}× · "
        chain = views.fit(" → ".join(mon_d(x) for x in values), max(1, c.right - len(lead)))
        label = name if name is not None else COPY["deleted"]
        out.append(row(c, "   " + lit(label, c.label - 3), rj(f"+{r.days}wd", c.chip),
                       field_plain(slip_cells(ax, values), ax), rj(mon_d(values[-1]), c.end),
                       lead + chain.rstrip(), bw))
    if len(f.slips) > ROW_CAP:
        out.append(pad(COPY["more"].format(n=len(f.slips) - ROW_CAP, what="slips"), bw))
    return out


def sec_phases(f, c, ax, bw):
    ph = f.pm.phases
    out = [rule(TITLES["phases"], COPY["phases_tail"], COPY["phases_key"], bw)]
    out += notes_rows(ph.notes, bw)
    allp = [(r, p90, False) for r, p90 in f.phases] + (
        [(f.lead, f.lead.p90, True)] if f.lead else [])
    rest = [x for x in allp[1:]] or allp
    top = max(((p90 if p90 is not None else (r.max or 0)) for r, p90, _l in rest), default=1) or 1
    first = BOARD.phases[0] if BOARD.phases else None
    for r, p90, lead in allp:
        if r.median is None:
            chip, fld = "—", pad("", ax.w)
        else:
            chip, fld = f"{r.median:g}wd", phase_bar(r.median, p90, top, ax.w)
        p90_txt = "—" if p90 is None else p90
        right = f"{plural(r.count, 'task')} · p90 {p90_txt} · max {r.max if r.max is not None else '—'}"
        if not lead and r.open:
            right += f" · {r.open} still in it"
        if not lead and r.phase == first:
            right += " · " + COPY["first_phase_note"]
        label = (COPY["lead_label"].format(a=BOARD.phases[1], z=BOARD.phases[-1])
                 if lead else r.phase)
        out.append(row(c, "   " + lit(label, c.label - 3), rj(chip, c.chip), fld, "", right, bw))
    return out


def foot(bw, codes, skipped):
    text = COPY["foot"].format(codes=", ".join(codes) or "no holidays")
    if skipped:
        text += COPY["foot_skipped"].format(n=skipped)
    return pad(text, bw)


RENDER = {"stages": sec_stages, "roadblocks": sec_roadblocks, "owners": sec_owners,
          "entries": sec_entries, "added": sec_added, "slips": sec_slips, "phases": sec_phases}


def body(f, c, ax, bw, hue, codes, skipped):
    out, anchors = [], {}
    for i, name in enumerate(SECTIONS):
        if i and name != "owners":
            out.append(" " * bw)
        elif name == "owners":
            out.append(" " * bw)
        anchors[name] = len(out)
        if name == "stages":
            out += notes_rows(f.pm.stages.notes, bw) + RENDER[name](f, c, ax, bw, hue)
        else:
            out += RENDER[name](f, c, ax, bw)
    out.append(" " * bw)
    out.append(foot(bw, codes, skipped))
    return out, anchors


def frame(pid, w, h, records=None, skipped=0, chip=""):
    pm = COMPILE(BOARD, RECORDS if records is None else records, pid, CAL, TODAY)
    f = standin(pm)
    bw = w - SCROLLBAR
    c, ax, span = cols_for(bw, f)
    hue = views._stage_hue(project_of(pid))
    codes = models.staged_calendar(BOARD)[0]
    rows, anchors = body(f, c, ax, bw, hue, codes, skipped + pm.skipped_records)
    body_rows = max(0, h - PINNED_ROWS - BOTTOM_ROWS)
    return {
        "cols": dataclasses.asdict(c), "body_width": bw, "body_rows": body_rows,
        "axis": {"lo": span[0].isoformat(), "hi": span[1].isoformat(),
                 "start": ax.start.isoformat(), "k": ax.k, "w": ax.w, "today_cell": ax.tc},
        "head": head(f, w, chip), "legend": legend(f, w), "ruler": ruler(ax, f, c, w),
        "body": rows, "anchors": anchors, "rows_total": len(rows),
        "max_scroll": max(0, len(rows) - body_rows),
        "key_line": keymap.key_line(KEY_PAIRS, max(0, w - 2)).plain,
    }, f


# ================================================================================================
# The examples
# ================================================================================================
def glyph_table():
    own = set("◆▾╌╶╴┣━┫┅▶●─┄┤▲•✓▽▼◇◌…→·+▸⇧↑↓×") | set(EIGHTHS.strip()) | set("╎┆┃")
    out = {}
    for g in sorted(own):
        out[g] = {"cell_len": cell_len(g), "east_asian_width": unicodedata.east_asian_width(g),
                  "name": unicodedata.name(g, "?")}
    return out


def seat_examples():
    from taskboard.modals import global_lines
    new = Key(**SEAT_ROW)
    seat = list(KEYMAP)
    at = next(i for i, k in enumerate(seat) if k.action == "plan") + 1
    seat.insert(at, new)
    clash = [k.show for k in KEYMAP if "r" in k.keys.split(",")]

    def live(view, keys):
        return [k for k in keys if k.views is None or view in k.views]

    def globals_(view, keys):
        return [f"{k.show} {k.label}" for k in live(view, keys) if not k.bar]

    lines = {}
    for view in ("kanban", "gantt", "agenda", "swimlanes", "focus"):
        for width in (103, 69):
            before = global_lines(globals_(view, KEYMAP), width)
            after = global_lines(globals_(view, seat), width)
            lines.setdefault(view, {})[str(width)] = {
                "before_rows": len(before), "after_rows": len(after), "after": after,
                "has_r": any("r Postmortem" in x for x in after)}
    queries = {}
    for q in ("r", "post", "Postmortem", "retro", "metricas", "MÉTRICAS", "cierre",
              "lecciones", "retrospectiva", "plan"):
        cleaned = keymap.clean_query(q)
        folded = keymap._fold(cleaned)
        queries[q] = keymap.palette_tier(new, cleaned, folded)
    order = [k.action for k in sorted(
        [k for k in seat if k.action != "command_palette"],
        key=lambda k: (not (k.views is None or "kanban" in k.views),
                       not (k.universal and (k.views is None or "kanban" in k.views))))]
    return {
        "row": {k: (list(v) if isinstance(v, tuple) else v) for k, v in SEAT_ROW.items()},
        "after": "plan", "index_in_seat": at, "free_before": not clash, "clash": clash,
        "palette_display": f"{new.show}  {new.label}",
        "palette_help": keymap.help_line(new),
        "palette_refuse_view": keymap.refuse_view(new),
        "palette_refuse_screen": keymap.refuse_screen(new),
        "palette_kanban_position": order.index("postmortem"),
        "palette_tiers": queries,
        "global_lines": lines,
        "readme_row": README_ROW,
        "readme_after": "| `p` | Plan |",
    }


def picker_examples():
    out = {}
    for p in BOARD.projects:
        n = sum(1 for t in BOARD.tasks if t.project_id == p.id)
        line = f"{p.name}  ·  {p.status}" + ("  ·  archived" if p.archived else "") + \
            f"  ·  {plural(n, 'task')}"
        if p.status == "completed":
            line += COPY["picker_chip"]
        out[p.id] = line
    return {"lines": out, "title": [COPY["picker_title_1"], COPY["picker_title_2"]],
            "title_widths": [cell_len(COPY["picker_title_1"]), cell_len(COPY["picker_title_2"])]}


def refusals():
    out = {}
    for pid in ("p-acme", "p-initech", "p-hostil", "p-app", "p-globex"):
        p = project_of(pid)
        out[pid] = {"stages": len(models.project_stages(p)),
                    "refuse": COPY["refuse_no_stages"].format(name=views._plain_line(p.name))
                    if not models.project_stages(p) else None}
    return out


def hostile_project():
    """A project at the stored limits: a 300-character name with markup and control bytes,
    32 stages (STAGES_MAX), 1,000 roadblocks (ENTRIES_MAX), 2,000 tasks."""
    entry, stage, task = NS["entry"], NS["stage"], NS["task"]
    name = "[b]Hostil[/b] \x1b[31m" + "Proyecto muy largo " * 15 + ":smile: [@click=quit]x"
    first = date(2025, 1, 6)
    stages = [stage(f"h{k:02d}", f"[i]Etapa[/i] {k} " + "x" * 70, (first + timedelta(days=21 * k))
                    .isoformat(), (first + timedelta(days=21 * k + 18)).isoformat(), "done",
                    (first + timedelta(days=21 * k + 20)).isoformat()) for k in range(32)]
    es = [entry(f"hb{k:04d}", f"h{k % 32:02d}", "roadblock",
                (first + timedelta(days=(k * 7) % 640)).isoformat(),
                f"Bloqueo {k} [red]rojo[/red] \x07" + "y" * 50,
                owner=(f"owner{k % 60}" if k % 7 else None),
                nxt=(first + timedelta(days=(k * 7) % 640 + 2)).isoformat()) for k in range(1000)]
    proj = models.Project(id="p-big", name=name, status="completed", stages=stages)
    proj.extra["entries"] = es
    tasks = [task(f"hk{k:04d}", f"Tarea {k}", "p-big", "Done", f"2025-01-0{1 + k % 5}T09:00:00",
                  (first + timedelta(days=k % 600)).isoformat()) for k in range(2000)]
    board = models.Board(path=str(Path(os.environ["HOME"]) / "big.json"), projects=[proj],
                         tasks=tasks, phases=list(BOARD.phases))
    t0 = time.perf_counter()
    pm = COMPILE(board, [], "p-big", CAL, TODAY)
    t = time.perf_counter() - t0
    return board, pm, t, name


def html_examples(f: Facts):
    """The H section's facts (plain values; the HTML is built from them, escaped)."""
    pm = f.pm
    tiles = [
        (f"{f.delta:+d} wd" if f.delta is not None else "—",
         COPY["tiles"][0].format(p=f.planned_days, a=f.actual_days)),
        (str(len(f.rbs)), COPY["tiles"][1].format(open=sum(r.days_open for r, _f, _s in f.rbs))),
        (f"{sum(r.days_silent for r, _f, _s in f.rbs)} wd", COPY["tiles"][2]),
        (str(pm.slips.slips), COPY["tiles"][3]),
        (f"{len(pm.unforeseen.rows)}/{pm.unforeseen.total}", COPY["tiles"][4]),
        (f"{f.lead.median:g} wd" if f.lead and f.lead.median is not None else "—",
         COPY["tiles"][5]),
    ]
    names = stage_names(pm.project_id)
    rb_by, slip_by, add_by = per_stage(f)
    stage_rows = []
    for r, shift, _so in f.stages:
        stage_rows.append([
            r.name,
            f"{mon_d(r.planned_start)} – {mon_d(r.planned_end)}"
            if r.planned_start and r.planned_end else "—",
            (f"{mon_d(r.start)} – {mon_d(r.closed)}" if r.start and r.closed else
             (f"{mon_d(r.start)} – open" if r.start else "—")),
            r.planned_days if r.planned_days is not None else "—",
            r.actual_days if r.actual_days is not None else "—",
            (f"{r.delta:+d}" if r.delta else "=") if r.delta is not None else "—",
            f"{shift} wd late" if shift and shift > 0 else "on time" if shift is not None else "—",
            rb_by.get(r.stage_id, 0), slip_by.get(r.stage_id, 0), add_by.get(r.stage_id, 0)])
    rb_rows = [[r.text, names.get(r.stage_id, "—"), owner_label(r.owner), mon_d(r.opened),
                mon_d(r.resolved) if r.resolved else "open", r.days_open, r.days_silent,
                len(fol)] for r, fol, _s in f.rbs]
    slip_rows = [[n if n is not None else COPY["deleted"], SCOPE_WORDS[s],
                  " → ".join(mon_d(x) for x in v), r.slips, f"+{r.days}"]
                 for r, v, s, n in f.slips]
    added_rows = [[a.title if a.title is not None else COPY["deleted"],
                   names.get(task_stage(a.task_id), "—"), mon_d(a.added), a.source]
                  for a in pm.unforeseen.rows]
    h2 = (COPY["report_h2_closed"].format(name=pm.name, status=pm.status,
                                          day=day_label(pm.end), year=pm.end.year)
          if pm.closed else COPY["report_h2_open"].format(name=pm.name, day=day_label(TODAY)))
    return {"h2": h2, "h2_escaped": html.escape(h2),
            "sub": COPY["report_sub"].format(plan=baseline(f), codes=", ".join(
                models.staged_calendar(BOARD)[0])),
            "tiles": tiles, "stage_rows": stage_rows, "rb_rows": rb_rows,
            "slip_rows": slip_rows, "added_rows": added_rows,
            "notes": [n for sec in (pm.stages, pm.roadblocks, pm.entries, pm.unforeseen,
                                    pm.slips, pm.phases) for n in sec.notes]}


def closed_rows():
    out = []
    for p in BOARD.projects:
        if p.status not in ("completed", "cancelled"):
            continue
        pm = COMPILE(BOARD, RECORDS, p.id, CAL, TODAY)
        f = standin(pm)
        s = f.summary
        out.append({"project": f"dev:{p.id}", "name": p.name, "board": "Desarrollo",
                    "closed": pm.end.isoformat(), "closed_text": mon_d(pm.end),
                    "plan_actual": (f"{f.planned_days} → {f.actual_days}"
                                    if f.planned_days is not None and f.actual_days is not None
                                    else "—"),
                    "delta": f"{s['delta']:+d}" if s.get("delta") is not None else "—",
                    "roadblocks": f"{s['roadblocks']} · {s['days_open']} wd open",
                    "silent": s["days_silent"], "slips": s["slips"], "stages": len(f.stages)})
    out.sort(key=lambda r: r["closed"], reverse=True)
    return out


def format_examples():
    """Chosen inputs for the fields R2's mirror does not carry yet: the painting rules alone."""
    from types import SimpleNamespace as N
    f = Facts(N(end=date(2026, 12, 16), start=date(2026, 9, 14), closed=True), date(2026, 9, 14),
              date(2026, 12, 4), 58, 66, 8, [], [], [], [], None, {})
    c, ax, span = cols_for(195, f)
    rb = N(opened=date(2026, 10, 1), resolved=date(2026, 10, 13), stage_id="s2")
    fol = (date(2026, 10, 2), date(2026, 10, 7))
    sil = ((date(2026, 10, 9), date(2026, 10, 12)),)
    cells = rb_cells(ax, rb, fol, sil, date(2026, 12, 16))
    chain = (date(2026, 11, 18), date(2026, 11, 25), date(2026, 12, 1), date(2026, 12, 2))
    st = N(planned_start=date(2026, 9, 28), planned_end=date(2026, 10, 9), planned_days=10,
           start=date(2026, 9, 28), closed=date(2026, 10, 14), state="done")
    active = N(planned_start=date(2026, 11, 9), planned_end=date(2026, 12, 4), planned_days=19,
               start=date(2026, 11, 9), closed=None, state="active")
    return {
        "axis": {"lo": span[0].isoformat(), "hi": span[1].isoformat(), "k": ax.k, "w": ax.w,
                 "start": ax.start.isoformat(), "body_width": 195, "cols": dataclasses.asdict(c)},
        "roadblock": {"opened": "2026-10-01", "resolved": "2026-10-13",
                      "followups": [d.isoformat() for d in fol],
                      "silent": [[a.isoformat(), b.isoformat()] for a, b in sil],
                      "cells": "".join(g for g, _t in cells),
                      "field": field_plain(cells, ax),
                      "cell_of": {"opened": ax.cell(rb.opened), "resolved": ax.end_cell(rb.resolved),
                                  "followups": [ax.cell(d) for d in fol],
                                  "silent": [[ax.cell(a), ax.end_cell(b)] for a, b in sil]}},
        "slip": {"values": [d.isoformat() for d in chain],
                 "cells": "".join(g for g, _t in slip_cells(ax, chain)),
                 "cell_of": [ax.cell(d) for d in chain],
                 "right": f"task due · 3× · " + " → ".join(mon_d(d) for d in chain)},
        "stage_past": {"planned": ["2026-09-28", "2026-10-09"], "planned_days": 10,
                       "actual": ["2026-09-28", "2026-10-14"],
                       "cells": "".join(g for g, _t in ghost_cells(ax, st, date(2026, 12, 16),
                                                                    "sky")),
                       "size_end": models_add(st.start, 9).isoformat()},
        "stage_active": {"cells": "".join(g for g, _t in ghost_cells(ax, active, TODAY, "sky")),
                         "end_glyph": "▶"},
        "start_shift_right": stage_right(None, N(state="done", actual_days=5, why=""), 8, 1, 1, 1),
        "chips": {"over": stage_chip(N(planned_days=10, actual_days=13, delta=3), 12),
                  "within": stage_chip(N(planned_days=5, actual_days=5, delta=0), 12),
                  "under": stage_chip(N(planned_days=9, actual_days=7, delta=-2), 12),
                  "narrow_over": stage_chip(N(planned_days=10, actual_days=13, delta=3), 7),
                  "planned_only": stage_chip(N(planned_days=5, actual_days=None, delta=None), 12)},
        "phase_bars": {"median2_p90_3_top10_w100": phase_bar(2, 3, 10, 100).rstrip(),
                       "clipped_median20_p90_61_top10_w40": phase_bar(20, 61, 10, 40).rstrip()},
        "owner_bars": {"open14_silent3_per2_w40": bar(14, 3, 2, 40).rstrip(),
                       "over_field_open90_per1_w40": bar(90, 0, 1, 40).rstrip()},
    }


def variants(chip):
    """Compilations of R2's fixture with one field changed (`dataclasses.replace`): the rules for
    an unknown plan, a mixed plan source, a stages note, an empty lead, two entry heights."""
    R = dataclasses.replace
    pm = COMPILE(BOARD, RECORDS, "p-acme", CAL, TODAY)
    out = {}
    f = standin(R(pm, summary=R(pm.summary, planned_days=None, delta=None)))
    out["head_unknown_plan_196x62"] = head(f, 196, chip)
    rows = list(pm.stages.rows)
    rows[2] = R(rows[2], planned_from="stored")
    f = standin(R(pm, stages=R(pm.stages, rows=tuple(rows))))
    out["legend_mixed_196x62"] = legend(f, 196)
    f = standin(R(pm, stages=R(pm.stages, notes=("no data before 2026-09-01",))))
    c, ax, _span = cols_for(195, f)
    hue = views._stage_hue(project_of("p-acme"))
    out["stages_note_rows"] = [x.rstrip() for x in (notes_rows(f.pm.stages.notes, 195) +
                                                     sec_stages(f, c, ax, 195, hue))[:2]]
    f = standin(R(pm, phases=R(pm.phases, lead=R(pm.phases.lead, count=0))))
    out["lead_count_0_rows"] = [x.rstrip() for x in sec_phases(f, c, ax, 195)]
    ew = pm.entries
    weeks = list(ew.weeks)
    i = next(k for k, w in enumerate(weeks) if w.counts[0])
    counts = list(weeks[i].counts)
    counts[0] = 2
    weeks[i] = R(weeks[i], counts=tuple(counts))
    totals = list(ew.totals)
    totals[0] += 1
    f = standin(R(pm, entries=R(ew, weeks=tuple(weeks), totals=tuple(totals))))
    erows = sec_entries(f, c, ax, 195)
    out["entries_two_heights"] = {"week": weeks[i].monday.isoformat(), "rule": erows[0].rstrip(),
                                  "rows": [x.rstrip() for x in erows[1:]]}
    return out


def main():
    out = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A")}
    out["provenance"] = {"engine": ENGINE,
                         "r2_script": str(R2_SCRIPT.relative_to(ROOT)),
                         "fixture": "R2's: BOARD «Desarrollo», RECORDS, CAL (MX holidays)"}
    out["constants"] = {"pinned_rows": PINNED_ROWS, "bottom_rows": BOTTOM_ROWS,
                        "scrollbar": SCROLLBAR, "row_cap": ROW_CAP, "head_name": HEAD_NAME,
                        "sections": list(SECTIONS), "titles": TITLES,
                        "kind_label": KIND_LABEL, "scope_words": SCOPE_WORDS,
                        "eighths": EIGHTHS, "key_pairs": KEY_PAIRS,
                        "gantt_scales": list(views.GANTT_SCALES),
                        "stages_max": models.STAGES_MAX, "entries_max": entries.ENTRIES_MAX}
    out["copy"] = COPY
    out["copy_examples"] = {
        "refuse_no_stages_globex": COPY["refuse_no_stages"].format(name="Portal Globex"),
        "refuse_failed_value": COPY["refuse_failed"].format(reason="ValueError"),
        "refuse_failed_none": COPY["refuse_failed"].format(reason=COPY["no_compilation"]),
        "more_roadblocks_950": COPY["more"].format(n=950, what="roadblocks"),
    }
    chip = views.board_chip_text(("Desarrollo", "sky")).plain
    out["board_chip"] = chip
    frames = {}
    facts = {}
    for pid in ("p-acme", "p-initech", "p-app"):
        frames[pid] = {}
        for w, h in SIZES + SMALL:
            fr, f = frame(pid, w, h, chip=chip)
            frames[pid][f"{w}x{h}"] = fr
            facts[pid] = f
        frames[pid]["status"] = facts[pid].pm.status
        frames[pid]["closed"] = facts[pid].pm.closed
        frames[pid]["end"] = facts[pid].pm.end.isoformat()
        frames[pid]["end_basis"] = facts[pid].pm.end_basis
    out["frames"] = frames
    out["skipped_foot"] = frame("p-acme", 196, 62, skipped=3, chip=chip)[0]["body"][-1].rstrip()
    out["refusals"] = refusals()
    out["seat"] = seat_examples()
    out["picker"] = picker_examples()
    out["formats"] = format_examples()
    out["glyphs"] = glyph_table()
    out["tones"] = TONES
    out["accent_roles"] = ACCENT_ROLES
    out["html"] = {"p-acme": html_examples(facts["p-acme"]),
                   "p-initech": html_examples(facts["p-initech"])}
    out["closed_projects"] = closed_rows()
    board, pm, t, name = hostile_project()
    HOSTILE_SECONDS.append(t)
    hf = standin(pm)
    big_frames = {}
    for w, h in SIZES:
        bw = w - SCROLLBAR
        c, ax, span = cols_for(bw, hf)
        rows = sec_roadblocks(hf, c, ax, bw)
        orows = sec_owners(hf, c, ax, bw)
        big_frames[f"{w}x{h}"] = {"owner_rows": len(orows), "owner_last": orows[-1].rstrip(),
                                  "roadblock_rows": len(rows), "first": rows[1].rstrip(),
                                  "last": rows[-1].rstrip(), "cols": dataclasses.asdict(c),
                                  "axis_k": ax.k, "axis_w": ax.w,
                                  "head": head(hf, w, chip).rstrip()}
    out["hostile"] = {
        "name_len": len(name), "name_plain": views._plain_line(name)[:60],
        "name_head_cut": lit(name, HEAD_NAME), "roadblocks": len(pm.roadblocks.rows),
        "owners": len(pm.roadblocks.owners), "stages": len(pm.stages.rows),
        "tasks": len(board.tasks),
        "frames": big_frames,
        "markup_payloads": ["[b]Hostil[/b]", "[@click=quit]x", ":smile:", "\x1b[31m", "\x07"],
    }
    out["perf"] = {"open_seconds": 1.0, "paint_seconds": 0.15,
                   "h_project_seconds": 1.0, "h_closed_seconds_per_project": 0.25,
                   "convention": "tests/plan_fixture.py timed + assert_within (warm-up, best of "
                                 "5, GC paused, a printed TIMING line), R-E4-B8-12 / E3-R2-11",
                   "r2_bound_50k_records": 0.2}
    out["keys"] = {
        "view": {"escape": "close", "tab": "section(1)", "shift+tab": "section(-1)",
                 "down,j": "scroll(1)", "up,k": "scroll(-1)", "pagedown": "page(1)",
                 "pageup": "page(-1)", "H": "report", "o": "open_export"},
        "windows_first": "r, tab, shift+tab, pageup, pagedown, up, down, j, k, escape, H, o: every "
                         "one is already bound and delivered elsewhere in the app (KEYMAP `H`, "
                         "`j`/`k`, the arrows; PRESENT_KEYS tab / shift+tab / pgup / pgdn / o / "
                         "escape); `r` is a plain letter with no shift on the US and the latam "
                         "layouts",
    }
    out["variants"] = variants(chip)
    out["standin"] = sorted(STANDIN_USED)
    out["provenance"]["standin"] = sorted(STANDIN_USED)
    return out


if __name__ == "__main__":
    result = main()
    path = HERE / "examples.json"
    path.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n",
                    encoding="utf-8")
    print(f"wrote {path}")
    print("engine:", result["provenance"]["engine"])
    print("stand-in fields:", ", ".join(result["standin"]) or "none")
    print(f"reference compile of the hostile project (not stored): {HOSTILE_SECONDS[0]:.3f} s")
