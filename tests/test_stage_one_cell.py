"""incR0b (batch 2026-12-18-batch-02 · US-5901, R0b's part): a stage whose plan span falls in
one cell, at layer 0 — HLR-5907, LLR-5907.1–.7 (TC-7031..TC-7035, TC-7074, TC-7075).

Why it matters: at 80×24 the Plan drew a 2-day stage as a lone `┫` — a closing bracket with no
opening, which reads as a stage that ends but never started — and a task under it as a lone
`╴`. The two-cell form `┣┫` (and the task's `╶╴` on the same cells) says "a stage, short"; it
must not change any other bar (every other span as shipped), and it must not appear where
several stages share one row (the Plan's BOARD rows), where a form spills into the next
stage's cell and reads as a lone `┣` (E3-R0-7, R-E3-B9-4).

Every expected glyph string and tone is read from `incR0b/examples/examples.json`
(`bar_units`, `board_rows`), its axis rebuilt from the example's own `start`, `k`, `w`. The
seeded sweep (LLR-5907.5) compares against the drawing as shipped at the base: a copy of the
shipped `views._stage_cells` kept here as the reference (`_shipped_stage_cells`), since the
product's own function is the one that changes. The `form` flag does not exist on base: it is
reached through `need_param` inside each test, so each node fails RED there alone.
"""
from __future__ import annotations

import random
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from r0b_fixture import TODAY, ex, glyphs, need_param, no_clipboard  # noqa: F401

ONE = timedelta(days=1)
BAR = "┣━┫┅◂▸!"            # the bar's glyphs; anything else in a painted field is ground


def _views():
    from taskboard import views
    return views


def _axis():
    """The examples' 20-cell axis at 3 days per cell (`bar_units.axis`)."""
    a = ex("bar_units", "axis")
    ax = _views().GanttAxis(date.fromisoformat(a["start"]), a["k"], a["w"], TODAY)
    assert ax.tc == a["tc"]
    return ax


def _stage(start, end, closed=None):
    from taskboard import models
    iso = (lambda d: d if isinstance(d, str) or d is None else d.isoformat())
    return models.Stage(id="x", name="", start=iso(start), end=iso(end), closed=iso(closed))


def _cells(ax, case: dict, *, form=None):
    fn = _views()._stage_cells
    st = _stage(case["start"], case["end"], case["closed"])
    if form is None:
        need_param(fn, "form")
        return fn(ax, st, "violet", TODAY, None, "━")
    return need_param(fn, "form")(ax, st, "violet", TODAY, None, "━", form=form)


def _shipped_stage_cells(ax, stage, tone, today=None, state=None, fill="━"):
    """The reference: `views._stage_cells` as shipped at the base (views.py:4294-4327,
    LLR-5722.2/.3 before the amendment), which LLR-5907.5 says every span that is not one
    cell keeps."""
    from taskboard.models import parse_iso
    v = _views()
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(stage.start), parse_iso(stage.end)
    if s is None or e is None:
        return cells
    a, b = ax.cell(s), ax.end_cell(e)
    for x in range(max(0, a), min(ax.w, b + 1)):
        cells[x] = (fill, tone)
    if 0 <= a < ax.w:
        cells[a] = ("┣", tone)
    if 0 <= b < ax.w:
        cells[b] = ("┫", tone)
    closed = parse_iso(stage.closed)
    if closed is not None and closed > e:
        z = ax.end_cell(closed)
        for x in range(max(0, b + 1), min(ax.w, z + 1)):
            cells[x] = ("┅", "soon")
        if 0 <= z < ax.w:
            cells[z] = ("┫", "soon")
        b = z
    if a < 0:
        cells[0] = (v.OFF_LEFT, "mut")
    if b >= ax.w:
        cells[-1] = (v.OFF_RIGHT, "mut")
    if a < ax.tc <= b and 0 <= ax.tc < ax.w:
        cells[ax.tc] = (" ", "dim")
    return cells


def _sweep():
    """`bar_units.sweep`'s seeded spans (seed `sweep.seed`, the examples' generator): each
    `(axis, stage, one_cell)`."""
    v = _views()
    rnd = random.Random(ex("bar_units", "sweep", "seed"))
    out = []
    for _ in range(ex("bar_units", "sweep", "cases")):
        w = rnd.choice([2, 3, 10, 39, 40, 120])
        k_days = rnd.choice([10, 30, 60, 200, 700])
        axr = v.gantt_axis(w, TODAY, TODAY, TODAY + timedelta(days=k_days), TODAY)
        s0 = TODAY + timedelta(days=rnd.randint(-40, k_days + 40))
        e0 = s0 + timedelta(days=rnd.randint(0, 30))
        c0 = e0 + timedelta(days=rnd.randint(1, 30)) if rnd.random() < 0.3 else None
        one = axr.cell(s0) == axr.end_cell(e0) and 0 <= axr.cell(s0) < axr.w and axr.w >= 2
        out.append((axr, _stage(s0, e0, c0), one))
    return out


# =========================================================================== #
# LLR-5907.1 — the form `┣┫`
# =========================================================================== #
@pytest.mark.parametrize("variant", ["units"])
def test_tc_7031_one_cell_form(variant):
    """TC-7031 (LLR-5907.1/1, AT-5907): a stage whose start and end fall in one cell draws `┣`
    there and `┫` in the next, in the stage's tone — `bar_units.mid`, `first_cell`,
    `today_in_cell` (`r0b`, tones `r0b_tones`). NC: the shipped drawing → `bar_units.mid.
    shipped` (a lone `┫`): RED."""
    ax = _axis()
    for name in ("mid", "first_cell", "today_in_cell"):
        case = ex("bar_units", name)
        assert ax.cell(date.fromisoformat(case["start"])) == case["a"]
        cells = _cells(ax, case)
        assert glyphs(cells) == case["r0b"], (name, glyphs(cells))
        assert [t for g, t in cells if g != " "] == case["r0b_tones"], name
        assert glyphs(cells) != case["shipped"], name


# =========================================================================== #
# LLR-5907.2 — the field's last cell
# =========================================================================== #
def test_tc_7032_last_cell():
    """TC-7032 (LLR-5907.2/1): the one-cell stage in the field's last cell draws `┣` in the
    cell before and `┫` in it: `bar_units.last_cell.r0b`. NC: always draw into the next cell
    → the `┫` falls past the edge: RED."""
    ax = _axis()
    case = ex("bar_units", "last_cell")
    assert case["a"] == ax.w - 1 == case["b"]
    cells = _cells(ax, case)
    assert glyphs(cells) == case["r0b"]
    assert [t for g, t in cells if g != " "] == case["r0b_tones"]


# =========================================================================== #
# LLR-5907.3 — the overrun after the form
# =========================================================================== #
@pytest.mark.parametrize("name", ["far", "next", "same"])
def test_tc_7033_overrun(name):
    """TC-7033 (LLR-5907.3/1–3): a one-cell stage closed after its plan end draws the overrun
    `┅` in `soon` from the cell after the form's `┫` through the closed day's cell, closing
    `┫` in `soon` (`overrun_far`); when the closed day's cell is not past the form's `┫`, the
    form's `┫` turns `soon` (`overrun_next`, `overrun_same`). NC: start the overrun after the
    stage's own cell → `overrun_far` reads `┣┅┅┅┫`: RED."""
    case = ex("bar_units", f"overrun_{name}")
    cells = _cells(_axis(), case)
    assert glyphs(cells) == case["r0b"], glyphs(cells)
    assert [t for g, t in cells if g != " "] == case["r0b_tones"]


# =========================================================================== #
# LLR-5907.4 — the today rule on a form
# =========================================================================== #
def test_tc_7034_today_rule():
    """TC-7034 (LLR-5907.4/1): the form's `┫` on the today column stays drawn, because TODAY
    is not in the stage's own span: `bar_units.today_next_cell.r0b`. NC: read the form's
    cells as the span → the `┫` on the today column is blanked: RED."""
    t = ex("bar_units", "today_next_cell")
    ax = _views().GanttAxis(TODAY - timedelta(days=t["tc"] * t["k"]), t["k"], ex(
        "bar_units", "axis", "w"), TODAY)
    assert ax.tc == t["tc"]
    s = ax.day(t["a"])
    assert ax.cell(s) == ax.cell(s + ONE) == t["a"] and t["a"] + 1 == t["tc"]
    cells = need_param(_views()._stage_cells, "form")(ax, _stage(s, s + ONE), "violet", TODAY)
    assert glyphs(cells) == t["r0b"]
    assert cells[ax.tc] == ("┫", "violet")


# =========================================================================== #
# LLR-5907.5 — every other span as shipped
# =========================================================================== #
@pytest.mark.parametrize("variant", ["sweep", "edges"])
def test_tc_7035_other_spans_as_shipped(variant):
    """TC-7035 (LLR-5907.5/1–2): `bar_units.sweep` — 4,000 seeded spans, the
    `same_as_shipped` ones that are not one cell drawn cell for cell (glyph and tone) as
    shipped; a one-cell field (`one_cell_field`, `┫`) and a two-cell span (`two_cells`) as
    shipped. NC: widen every span by one cell → the sweep differs: RED."""
    fn = need_param(_views()._stage_cells, "form")
    if variant == "sweep":
        spans = _sweep()
        others = [(ax, st) for ax, st, one in spans if not one]
        assert len(spans) - len(others) == ex("bar_units", "sweep", "one_cell_forms")
        assert len(others) == ex("bar_units", "sweep", "same_as_shipped")
        differ = [(ax.w, ax.k, st.start, st.end, st.closed) for ax, st in others
                  if fn(ax, st, "violet", TODAY) != _shipped_stage_cells(ax, st, "violet",
                                                                         TODAY)]
        assert len(differ) == ex("bar_units", "sweep", "differ"), differ[:5]
        return
    one = ex("bar_units", "one_cell_field")
    ax1 = _views().gantt_axis(one["w"], TODAY, TODAY, TODAY + ONE, TODAY)
    assert ax1.w == one["w"]
    got = "".join(g for g, _t in fn(ax1, _stage(TODAY, TODAY + ONE), "violet"))
    assert got == one["r0b"] == one["shipped"]
    case = ex("bar_units", "two_cells")
    assert glyphs(_cells(_axis(), case)) == case["r0b"] == case["shipped"]


# =========================================================================== #
# LLR-5907.6 — the Plan's BOARD rows as shipped
# =========================================================================== #
def _board_with(spans):
    """A board whose plan project `p-plan` stands beside `p-other`, holding one stage per
    span (todo, in the violet hue), in order."""
    from taskboard import models
    other = models.Project("Otro", "violet", id="p-other")
    other.stages = [{"id": f"s{i}", "name": f"S{i}", "start": s.isoformat(),
                     "end": e.isoformat(), "state": "planned"}
                    for i, (s, e) in enumerate(spans)]
    plan = models.Project("Plan", "sky", id="p-plan")
    return models.Board([plan, other], [], None, {})


def _board_row_spans(name: str, ax) -> list[tuple[date, date]]:
    """The input of the examples' composed row `board_rows.<name>`, rebuilt on the axis from
    its `shipped` row (the examples hold the rows, not the spans): each run `┣…┫` is a stage
    from its first cell's first day to its last cell's first day, each lone `┫` a two-day
    stage inside one cell. Self-check: composed as shipped, the spans redraw that row."""
    raw = ex("board_rows", name, "shipped")
    cells, x = [], 0
    while x < len(raw):
        if raw[x] == "┣":
            y = raw.index("┫", x)
            cells.append((x, y))
            x = y + 1
        elif raw[x] == "┫":
            cells.append((x, x))
            x += 1
        else:
            x += 1
    spans = [(ax.day(a), ax.day(a) + ONE if a == b else ax.day(b)) for a, b in cells]
    redraw = [(" ", "dim")] * ax.w
    for s, e in spans:
        for i, cell in enumerate(_shipped_stage_cells(ax, _stage(s, e), "violet", TODAY)):
            if cell[0] != " ":
                redraw[i] = cell
    assert glyphs(redraw) == raw, (name, glyphs(redraw))
    return spans


@pytest.mark.parametrize("variant", ["composed", "form-off"])
def test_tc_7074_board_rows_as_shipped(variant):
    """TC-7074 (LLR-5907.6/1–2): the Plan's BOARD rows draw every stage as shipped, the form
    off: the three composed rows through `plan_view.board_rows` read `board_rows.<name>.r0b`
    (= `shipped`); `_stage_cells(…, form=False)` gives `bar_units.<case>.r0b_form_off` (=
    `shipped`) and the sweep's one-cell spans the shipped cells. NC: the form in every row
    (E1's rule) → `board_rows.one_cell_then_next.e1_form_everywhere` (a lone `┣`): RED."""
    v = _views()
    ax = _axis()
    if variant == "form-off":
        fn = need_param(v._stage_cells, "form")
        for name in ("mid", "last_cell", "first_cell", "two_cells", "overrun_far",
                     "overrun_next", "overrun_same", "today_in_cell"):
            case = ex("bar_units", name)
            assert glyphs(_cells(ax, case, form=False)) == case["r0b_form_off"] == \
                case["shipped"], name
        ones = [(axr, st) for axr, st, one in _sweep() if one]
        assert len(ones) == ex("bar_units", "sweep", "form_off_equals_shipped")
        assert all(fn(axr, st, "violet", TODAY, form=False)
                   == _shipped_stage_cells(axr, st, "violet", TODAY) for axr, st in ones)
        return
    from taskboard import plan_view
    need_param(v.stage_cells, "form")
    widths = plan_view.PlanWidths(24, 8, 6, ax.w)
    at = widths.label + 1
    for name in ("one_cell_then_next", "last_cell_after_stage", "two_one_cell_stages"):
        spans = _board_row_spans(name, ax)
        rows = plan_view.board_rows(_board_with(spans), "p-plan", ax, widths, TODAY,
                                    widths.label + 1 + ax.w + 1 + widths.end,
                                    geo=(frozenset(), frozenset()))
        field = rows[1].plain[at:at + ax.w]
        got = "".join(g if g in BAR else "." for g in field)
        assert got == ex("board_rows", name, "r0b") == ex("board_rows", name, "shipped"), \
            (name, got)
        assert got != ex("board_rows", name, "e1_form_everywhere"), name


# =========================================================================== #
# LLR-5907.7 — a task under a one-cell stage: `╶╴` on the form's cells
# =========================================================================== #
def _task_field(ax, start: date, end: date) -> str:
    """`plan_view.line_row`'s task branch for a task row whose stage spans `start`–`end` (a
    stand-in reading: one task line of row 0), its gantt field as glyphs, ground as `.`."""
    from taskboard import plan_view
    reading = SimpleNamespace(
        kinds={1: ("task", 0)}, plan=SimpleNamespace(deadline=None, problems=()),
        schedule=SimpleNamespace(rows=[SimpleNamespace(start=start, end=end)], fits=None))
    widths = plan_view.PlanWidths(24, 8, 6, ax.w)
    row = plan_view.line_row(1, reading, ax, "violet", widths, TODAY, False,
                             geo=(frozenset(), frozenset()))
    at = 1 + widths.chip + 1
    return "".join(g if g in "╶─╴" else "." for g in row.plain[at:at + ax.w])


@pytest.mark.parametrize("variant", ["units"])
def test_tc_7075_task_form(variant):
    """TC-7075 (LLR-5907.7/1, partial: a stand-in reading): a task whose span falls in one
    cell draws `╶╴` on the two cells its stage's form takes — `bar_units.task_units.<case>.
    r0b` under `stage_r0b` (`mid`, `last_cell`, `first_cell`), `two_cells` as shipped. NC:
    the shipped task branch → `task_units.mid.shipped` (a lone `╴`): RED."""
    ax = _axis()
    for name, tu in ex("bar_units", "task_units").items():
        case = ex("bar_units", name)
        got = _task_field(ax, date.fromisoformat(case["start"]),
                          date.fromisoformat(case["end"]))
        assert got == tu["r0b"], (name, got)
        stage = tu["stage_r0b"]
        assert [i for i, g in enumerate(got) if g != "."] == \
            [i for i, g in enumerate(stage) if g != "."], name
