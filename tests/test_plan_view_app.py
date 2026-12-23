"""incP2 — the Plan view through the pilot (batch 2026-12-18-batch-01 · US-5808..US-5810).

AT-5840..AT-5847, AT-5852 · HLR-5840..HLR-5847, HLR-5852 · LLR-5840.1-.5, .7, LLR-5841.1-.8,
LLR-5842.1-.8, .10, LLR-5843.1-.6, LLR-5844.1-.8, LLR-5845.1-.6, LLR-5846.1-.4,
LLR-5847.1-.3, LLR-5852.1-.2 · TC-6800..TC-6846 (TC-6820 and TC-6839 are layer 0, in
`test_plan_view_units.py`), TC-6864, TC-6865, TC-6868..TC-6872.

Why it matters: the owner plans a project by typing its stages, one per line, and reads each
line's bar on the same row while he types. If `p` opened the Plan on the wrong project, a bar
sat on another line's row, a `~` hid where it came from, a key the terminal mangles did
something else, a pasted control byte reached the board, or the draft were lost on `esc`, he
would plan on wrong dates or lose his typing — and the capture he shows would lie if one glyph
took two cells.

Every frame is the painted screen of the running `TaskboardApp` (`render_strips`), at the
owner's terminal sizes; every expected value is read from `incP2/examples/examples.json` or
computed from P1's real engine (`taskboard.plan`) through the formats the requirements pin.
`taskboard.plan_view` is reached lazily (`pv`), so on the base tree each node fails on its own.
"""
from __future__ import annotations

import os
import platform
import sys
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len

from plan_view_fixture import (BAR_GLYPHS, KEYS, OPEN, PROJECT, PROJECT_ID, SAP_CARD,
                               SIZES, SMALL, STAGED_CARD, TEXT, TODAY, FileSpy,
                               bar_row, bar_span, bg, bold, boot, build, busy_of, card_of,
                               cursor_to, ddd, draft_of, ex, fg, field, fill, foot_rows,
                               freeze, grid, home_bytes, idle, index_of, lines, make_app,
                               mon_d, notes_since, open_plan, p1, patch_engine, plan_note,
                               plan_screen, plural, post_key, press, put, pv, round_projects,
                               row_named, scn, select, settle, shipped_ruler, spy_engine,
                               status_text, text_of, timed_lines, tree_holds, type_keys,
                               wall, write_board)
from plan_view_fixture import Geo as _P2Geo, axis as _p2_axis
from taskboard import models, views

SIZE_IDS = list(SIZES)


class Geo(_P2Geo):
    """P2's columns at a size (`layout`), re-baselined for incR0b (batch 2026-12-18-batch-02,
    R-E1-B9-1: R0b owns `plan_widths`): LLR-5908.1 amends LLR-5841.2 — under 100 columns
    the size chip is 8 cells (R0b's `plan_80x24.widths_r0b`, so `deadline` reads whole) and
    the gantt field gives the cell, never under `gantt_min_cells`; from 100 as P2's."""

    def __init__(self, size: str):
        super().__init__(size)
        if self.W < 100:
            from r0b_fixture import ex as r0b_ex
            chip = r0b_ex("plan_80x24", "widths_r0b")[1]
            grow = chip - self.chip
            self.chip, self.label = chip, self.label + grow
            self.gantt = max(ex("constants", "gantt_min_cells"), self.gantt - grow)
            self.gantt_at = self.field + self.chip + 2
            self.end_at = self.gantt_at + self.gantt + 1


def _form(first: int, last: int, w: int) -> tuple[int, int]:
    """A bar's first and last cell, re-baselined for incR0b (R-E3-B9-4, LLR-5907.1/.2 amend
    LLR-5722.2): a stage whose span falls in one cell of a field of 2 or more draws `┣┫` on
    that cell and the next (the one before at the field's last cell)."""
    if first == last and 0 <= first < w and w >= 2:
        return (first, first + 1) if first + 1 < w else (first - 1, first)
    return (first, last)


def axis(size: str, which: str | None = None) -> views.GanttAxis:
    """P2's axis at `size` (`axis.<size>[.<which>]`), its width the re-baselined gantt field
    (incR0b, LLR-5908.1): the same start and days per cell, one cell fewer under 100."""
    ax = _p2_axis(size, which)
    return views.GanttAxis(ax.start, ax.k, Geo(size).gantt, ax.today)
HEX = views.HEX
HUE = HEX[next(p["colour"] for p in ex("fixture", "projects", OPEN) if p["id"] == PROJECT_ID)]


def json_copy(value):
    """A deep copy through JSON (a stored settings object, as a board file holds it)."""
    import json
    return json.loads(json.dumps(value))


def _size(name: str) -> tuple[int, int]:
    return SIZES.get(name) or SMALL[name]


async def _plan(tmp_path, monkeypatch, size="196x62", text=None, cursor=None, **kw):
    """Boot the fixture app at `size`; returns (app, built) for an `async with` caller."""
    freeze(monkeypatch)
    built = build(tmp_path / "round", **kw)
    return make_app(built), built


async def _open(pilot, app, text=None, cursor=None, tid=SAP_CARD):
    await boot(pilot, app)
    await open_plan(pilot, app, tid, draft=text)
    if cursor is not None:
        await cursor_to(pilot, app, cursor)


def _foot(app) -> list[str]:
    rows = lines(app)
    return [rows[i] for i in foot_rows(app)]


def _rule(title: str) -> str:
    """A section rule's head: `── <title> ─` (the rule runs to the width)."""
    return f"── {title} ─"


# =========================================================================== #
# HLR-5840 — `p` opens the Plan from the kanban (TC-6800..TC-6804, TC-6868)
# =========================================================================== #
@pytest.mark.parametrize("arm", ["selected-card", "focused-F"])
async def test_tc_6800_p_opens_the_plan_for_the_planned_project(tmp_path, monkeypatch, arm):
    """TC-6800 (LLR-5840.1): kanban, `Accesos a SAP` selected, `p` → the screen on top is the
    Plan for `fixture.project_id`, the field holds `""` and has the focus; with `F` focusing
    Portal Globex and no card of it selected → the same (that arm's Portal Globex holds no
    card, so the focus selects none: `select(None)` is re-selected by the kanban). NC: the
    project resolved by the selected card only — the `F` arm opens nothing."""
    boards = None
    if arm == "focused-F":
        boards = {n: round_projects(n) for n in KEYS}
        boards[OPEN] = [dict(p, cards=[]) if p["id"] == PROJECT_ID else p for p in boards[OPEN]]
    app, _b = await _plan(tmp_path, monkeypatch, boards=boards)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        if arm == "selected-card":
            await select(pilot, app, SAP_CARD)
        else:
            for _ in range(len(app.board.projects) + 2):
                if app.focused_project_id == PROJECT_ID:
                    break
                await press(pilot, "F")
            assert app.focused_project_id == PROJECT_ID
            assert app.selected_task_id is None
        under = [type(s).__name__ for s in app.screen_stack]
        await press(pilot, "p")
        assert type(app.screen).__name__ == "PlanView", [type(s).__name__
                                                         for s in app.screen_stack]
        assert isinstance(app.screen, pv("PlanView"))
        assert [type(s).__name__ for s in app.screen_stack[:-1]] == under
        f = field(app)
        assert f.text == ""
        assert app.focused is f
        n = 3 if arm == "selected-card" else 0
        assert fill(ex("copy", "title").replace("<N> task(s)", plural(n, "task")),
                    project=PROJECT) in lines(app)[0]


@pytest.mark.parametrize("view", ["1", "2", "3", "5", "6", "7", "8", "9", "0"])
async def test_tc_6801_p_outside_the_kanban_refuses(tmp_path, monkeypatch, view):
    """TC-6801 (LLR-5840.2): views 1, 2, 3, 5, 6, 7, 8, 9 and 0 each → the notice
    `copy.refuse_not_kanban` once, the screen stack unchanged. NC: the Plan opens from the
    gantt too."""
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        await select(pilot, app, SAP_CARD)
        await press(pilot, view)
        stack = [type(s).__name__ for s in app.screen_stack]
        before = len(app._notifications)
        await press(pilot, "p")
        notes = notes_since(app, before)
        assert notes.count(plan_note(ex("copy", "refuse_not_kanban"))) == 1, notes
        assert [type(s).__name__ for s in app.screen_stack] == stack
        assert not any(type(s).__name__ == "PlanView" for s in app.screen_stack)
        pv("PlanView")


@pytest.mark.parametrize("arm", ["nothing-selected", "inbox-card"])
async def test_tc_6802_p_with_no_project_refuses(tmp_path, monkeypatch, arm):
    """TC-6802 (LLR-5840.3): a board with no card selected and no focus (its projects hold no
    card: the kanban re-selects a card when one exists); a selected Inbox card (no project) →
    the notice `copy.refuse_no_project` once and no Plan. NC: the first visible project
    (`present_project_id`) as a fallback."""
    if arm == "nothing-selected":
        boards = {n: round_projects(n) for n in KEYS}
        boards[OPEN] = [dict(p, cards=[]) for p in boards[OPEN]]
        app, _b = await _plan(tmp_path, monkeypatch, boards=boards)
    else:
        extra = {OPEN: [{"title": "Nota suelta", "project_id": None, "id": "inbox-1"}]}
        app, _b = await _plan(tmp_path, monkeypatch, extra=extra)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        assert app.focused_project_id is None
        if arm == "inbox-card":
            await select(pilot, app, "inbox-1")
        assert app.selected_task_id == (None if arm == "nothing-selected" else "inbox-1")
        before = len(app._notifications)
        await press(pilot, "p")
        notes = notes_since(app, before)
        assert notes.count(plan_note(ex("copy", "refuse_no_project"))) == 1, notes
        assert not any(type(s).__name__ == "PlanView" for s in app.screen_stack)
        pv("PlanView")


async def test_tc_6803_p_on_a_staged_project_refuses(tmp_path, monkeypatch):
    """TC-6803 (LLR-5840.4): card `Pruebas de carga` (Portal Acme, four stages) selected →
    exactly `copy_examples.refuse_has_stages`, no Plan. NC: the Plan opens on a staged
    project."""
    staged = ex("fixture", "staged_card")
    acme = next(p for p in ex("fixture", "projects", OPEN) if p["name"] == staged["project"])
    assert len(acme["stages"]) == staged["stages"]
    want = fill(ex("copy", "refuse_has_stages"), project=staged["project"])
    assert want == ex("copy_examples", "refuse_has_stages")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        await select(pilot, app, STAGED_CARD)
        before = len(app._notifications)
        await press(pilot, "p")
        notes = notes_since(app, before)
        assert notes.count(plan_note(want)) == 1, notes
        assert not any(type(s).__name__ == "PlanView" for s in app.screen_stack)
        pv("PlanView")


async def _pick_lens(pilot, app, tag: str):
    """`#`, the cursor down to `# <tag>`, `↵` (the shipped picker, as the owner presses it)."""
    await press(pilot, "number_sign")
    for _ in range(12):
        if any(f"▶ # {tag}" in r for r in lines(app)):
            break
        await press(pilot, "down")
    await press(pilot, "enter")
    await settle(pilot, 3)


@pytest.mark.parametrize("row", ["open-board-row", "other-board-row"])
async def test_tc_6804_p_in_a_lens_refuses(tmp_path, monkeypatch, row):
    """TC-6804 (LLR-5840.5, LLR-5624.5 amended): the `#` lens on an open-board row and on
    another board's row → the notice `copy.refuse_lens_plan`, title `# <tag>`, the lens kept,
    no Plan. NC: no lens check — the Plan opens on a lens copy. (The lens fixture is the
    shipped three-board one of `lens_fixture.py`, whose projects carry the tag `acme`.)"""
    from lens_fixture import app_three
    freeze(monkeypatch)
    app, _built = app_three(tmp_path / "lens")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await boot(pilot, app)
        await _pick_lens(pilot, app, "acme")
        assert app.lens_tag == "acme"
        await select(pilot, app, "t-sso" if row == "open-board-row" else "ops:t-mesa")
        before = len(app._notifications)
        await press(pilot, "p")
        notes = notes_since(app, before)
        assert notes.count(plan_note(ex("copy", "refuse_lens_plan"), "# acme")) == 1, notes
        assert app.lens_tag == "acme"
        assert not any(type(s).__name__ == "PlanView" for s in app.screen_stack)
        pv("PlanView")


@pytest.mark.parametrize("layout", ["swimlanes", "matrix"])
async def test_tc_6868_the_empty_board_hint_names_q(tmp_path, monkeypatch, layout):
    """TC-6868 (LLR-5840.7): a board with no project, in the swimlane layout (view 1, its
    `waves` presentation: `render_swimlanes`) and in the kanban's matrix layout
    (`_kanban_matrix`) → the hint row reads `views_hints.after`. NC: one site changed only."""
    hints = ex("views_hints")
    freeze(monkeypatch)
    built = build(tmp_path / "empty", boards={OPEN: []})
    app = make_app(built)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await boot(pilot, app, "1" if layout == "swimlanes" else "4")
        if layout == "swimlanes":
            for _ in range(3):
                if app.lanes_presentation == "waves":
                    break
                await press(pilot, "tab")
            assert app.lanes_presentation == "waves"
        if layout == "matrix":
            for _ in range(3):
                if app.kanban_presentation == "matrix":
                    break
                await press(pilot, "tab")
            assert app.kanban_presentation == "matrix"
        rows = [r.strip() for r in lines(app) if "(no projects" in r]
        assert rows == [hints["after"].strip()], rows


# =========================================================================== #
# HLR-5841 — the frame at 196×62, 194×29 and 80×24 (TC-6805..TC-6811, TC-6869)
# =========================================================================== #
@pytest.mark.parametrize("size", SIZE_IDS)
async def test_tc_6805_rows_in_order_each_exactly_the_width(tmp_path, monkeypatch, size):
    """TC-6805 (LLR-5841.1): with `scenarios.typed.text` at each size → rows 1–5 are the
    header, the legend, the month row, the day row and the project row; the field rows follow
    (`layout.<size>.field_rows_9_lines`), then the foot rows (`foot_rows_9_lines`), then the
    clock row, the status line and the key line; every painted row is the width in cells and
    no row of the Plan is wrapped (the end chips sit whole in their column). NC: the ruler's
    day row dropped — the project row moves to row 4."""
    g = Geo(size)
    typed = scn("typed")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        cells = grid(app)
        rows = [text_of(r) for r in cells]
        assert len(rows) == g.H
        assert all(cell_len(r) == g.W for r in rows)
        assert typed["header_left"] in rows[0]
        assert ex("copy", "legend_left") in rows[1]
        assert ex("ruler_label") in rows[2]
        month, day_row = shipped_ruler(axis(size))
        assert text_of(cells[3], g.gantt_at, g.gantt_at + g.gantt) == day_row
        assert g.label_of(cells[4]).startswith(f" ▾ {PROJECT}")  # E4-P23-1: the margin of the approved A (v_plan_a.py)
        f = field(app)
        assert (f.region.y, f.region.height) == (5, g.lay["field_rows_9_lines"])
        assert len(foot_rows(app)) == g.lay["foot_rows_9_lines"]
        assert rows[foot_rows(app)[0]].startswith(" ▸ ")  # E4-P23-1: the margin of the approved A (v_plan_a.py)
        assert rows[-1].strip() == ex("key_line", size)
        sl = plan_screen(app).query_one("#statusline")
        assert sl.region.y == g.H - 2
        assert plan_screen(app).query_one("#ribbon").region.y == g.H - 3
        for r in typed["rows"]:
            assert g.end_of(cells[bar_row(app, r["line"])]).strip() == r["end_chip"], r


@pytest.mark.parametrize("size", SIZE_IDS)
async def test_tc_6806_columns_by_width_tier(tmp_path, monkeypatch, size):
    """TC-6806 (LLR-5841.2): (field, chip, gantt, end) = `layout.<size>`, measured on the painted
    rows: the field's width, each chip right-aligned ending on the chip column's last cell, each
    bar on the gantt field of `axis.<size>` (its first and last cell), each end chip in the end
    column. NC: one tier for every width — the 80×24 gantt field is not 40."""
    g = Geo(size)
    rows_ax = ex("axis", size, "rows")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        cells = grid(app)
        assert field(app).region.width == g.field
        assert g.field + 1 + g.chip + 1 + g.gantt + 1 + g.end == g.W
        for r in scn("typed")["rows"]:
            row = cells[bar_row(app, r["line"])]
            chip = g.chip_of(row)
            assert chip.strip() == r["chip"] and chip.endswith(r["chip"]), (r["name"], chip)
            span = bar_span(g.gantt_of(row))
            assert span is not None, r["name"]
            assert span[:2] == _form(rows_ax[r["name"]]["first_cell"],
                                     rows_ax[r["name"]]["last_cell"], g.gantt), (r["name"], span)
            assert g.end_of(row).strip() == r["end_chip"]


@pytest.mark.parametrize("size", SIZE_IDS)
@pytest.mark.parametrize("lines_", [0, 9, 40])
async def test_tc_6807_the_field_height(tmp_path, monkeypatch, lines_, size):
    """TC-6807 (LLR-5841.3): the field is `max(8, min(lines + 1, H − 10))` rows tall —
    `layout.<size>.field_rows_<0|9|40>_lines` for the empty text, the round's 9 lines and 40
    lines; the three bottom rows stay on the screen. NC: the field grows with the text."""
    g = Geo(size)
    text = {0: "", 9: TEXT, 40: ex("scroll", "text")}[lines_]
    assert len(text.split("\n")) == (lines_ or 1)
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, text or None)
        f = field(app)
        assert f.region.height == g.lay[f"field_rows_{lines_}_lines"]
        assert lines(app)[-1].strip() == ex("key_line", size)
        assert plan_screen(app).query_one("#statusline").region.y == g.H - 2


@pytest.mark.parametrize("arm", ["cursor-40", "cursor-1"])
async def test_tc_6808_bars_follow_the_scroll(tmp_path, monkeypatch, arm):
    """TC-6808 (LLR-5841.4): `scroll.text` (40 lines) at 194×29, the cursor on line 40 → each
    bar row `r` holds the end chip of the line the field shows there
    (`scroll.end_chips[scroll_y + r]`, `scroll_y` read from the field); the cursor back on line
    1 → the first bar row holds `scroll.end_chips["1"]`. NC: the bars drawn from line 1
    whatever the scroll."""
    sc = ex("scroll")
    g = Geo(sc["size"])
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(sc["size"]), notifications=True) as pilot:
        await _open(pilot, app, sc["text"])
        f = field(app)
        assert f.region.height == sc["field_rows"]
        if arm == "cursor-1":
            await cursor_to(pilot, app, 1)
            await idle(pilot)
            assert int(f.scroll_y) == 0
        else:
            assert f.cursor_location[0] + 1 == sc["cursor_line"]
            assert int(f.scroll_y) > 0, "40 lines in 19 rows: the field scrolled"
        cells = grid(app)
        checked = 0
        for r in range(f.region.height):
            line = int(f.scroll_y) + r + 1
            want = sc["end_chips"].get(str(line))
            if want is None:
                continue
            assert g.end_of(cells[f.region.y + r]).strip() == want, (r, line)
            checked += 1
        assert checked >= 5
        if arm == "cursor-1":
            assert g.end_of(cells[f.region.y]).strip() == sc["end_chips"]["1"]


_AXIS_ARMS = SIZE_IDS + ["empty", "deadline-mark", "deadline-axis"]


@pytest.mark.parametrize("arm", _AXIS_ARMS)
async def test_tc_6809_the_axis_and_the_ruler(tmp_path, monkeypatch, arm):
    """TC-6809 (LLR-5841.5): the month and day rows are the shipped gantt ruler on the Plan's
    axis — `axis.<size>` for `scenarios.typed`, `axis.<size>.empty` for the empty text,
    `axis.<size>.deadline` for `scenarios.deadline` — with `ruler_label` right-aligned in the
    label column and, with a deadline, `▼` on the month row at the deadline's cell. NC: the axis
    built from the plan's rows without TODAY."""
    size = arm if arm in SIZES else "196x62"
    g = Geo(size)
    text = {"empty": None, "deadline-mark": scn("deadline")["text"],
            "deadline-axis": scn("deadline")["text"]}.get(arm, TEXT)
    which = {"empty": "empty", "deadline-mark": "deadline", "deadline-axis": "deadline"}.get(arm)
    ax = axis(size, which)
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, text)
        cells = grid(app)
        label = g.label_of(cells[2]).rstrip()
        assert label.endswith(ex("ruler_label")), label
        assert len(label) >= g.label - 2, "right-aligned in the label column: " + repr(label)
        month = text_of(cells[2], g.gantt_at, g.gantt_at + g.gantt)
        day_row = text_of(cells[3], g.gantt_at, g.gantt_at + g.gantt)
        marks = {}
        if which == "deadline":
            dc = ax.cell(day(scn("deadline")["deadline"]))
            marks = {dc: ("▼", "bright")}
            assert month[dc] == "▼", month
        want_month, want_day = shipped_ruler(ax, marks)
        assert day_row == want_day
        if arm != "deadline-mark":
            assert month == want_month
        if arm in SIZES:
            for name, r in ex("axis", size, "rows").items():
                row = cells[bar_row(app, row_named(scn("typed"), name)["line"])]
                assert bar_span(g.gantt_of(row))[:2] == \
                    _form(r["first_cell"], r["last_cell"], g.gantt), name


def day(text):
    return date.fromisoformat(text)


@pytest.mark.parametrize("arm", ["same-text", "ticks-through-the-shared-clock", "status-row"])
async def test_tc_6810_the_bottom_rows_and_the_clock(tmp_path, monkeypatch, arm):
    """TC-6810 (LLR-5841.6): at 196×62 the third-from-last row equals the main screen's ribbon
    text for the same (frozen) instant; after one `_tick` with the clock one second later it
    shows the new second, and the Plan's screen runs no interval of its own; the
    second-from-last row is P0's `StatusRow` (`#statusline`, `#counter`) whose counter has no
    `y` part, and the clock row is the Plan's toast seat. NC: `_tick` updating the default
    screen's `#ribbon` only."""
    PlanView = pv("PlanView")
    clock = freeze(monkeypatch)
    built = build(tmp_path / "round")
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        main_ribbon = app.screen_stack[0].query_one("#ribbon")
        if arm == "status-row":
            await press(pilot, "3", "p", "4")            # a refusal: the tray holds a notice
        app._tick()
        await settle(pilot)
        main_row = lines(app)[main_ribbon.region.y].rstrip()
        await open_plan(pilot, app)
        app._tick()
        await settle(pilot)
        rows = lines(app)
        if arm == "same-text":
            assert rows[-3].rstrip() == main_row
        elif arm == "ticks-through-the-shared-clock":
            clock.now = clock.now + timedelta(seconds=1)
            app._tick()
            await settle(pilot)
            assert clock.now.strftime("%H:%M:%S") in lines(app)[-3]
            screen = plan_screen(app)
            # E4-P23-2: Textual 8.2.8 gives every Screen its own `screen_update` interval
            # (`Screen._update_timer`); it is the toolkit's, not an interval the Plan runs
            own = [t for t in screen._timers if getattr(t, "_repeat", 0) != 0
                   and t.name != "screen_update"]
            for rib in screen.query("#ribbon"):
                own += [t for t in rib._timers if getattr(t, "_repeat", 0) != 0]
            assert own == [], own
        else:
            screen = plan_screen(app)
            line, counter = screen.query_one("#statusline"), screen.query_one("#counter")
            assert line.region.y == 62 - 2
            if counter.display:
                assert counter.region.y == 62 - 2
            assert "y notices" not in rows[-2], rows[-2]
            app.notify("probe toast on the Plan", title="Plan", severity="warning",
                       markup=False)
            await settle(pilot, 3)
            assert "probe toast on the Plan" in lines(app)[-3]
            assert isinstance(app.screen, PlanView)


_GLYPH_ARMS = [(s, z) for s in ("typed", "deadline", "late") for z in SIZE_IDS]


@pytest.mark.parametrize("scenario,size", _GLYPH_ARMS,
                         ids=[f"{s}-{z}" for s, z in _GLYPH_ARMS])
async def test_tc_6811_every_own_glyph_is_one_cell(tmp_path, monkeypatch, scenario, size):
    """TC-6811 (LLR-5841.7, COMMISSION "Capture honesty" — the owner's capture worry): the
    characters painted on the Plan for `scenarios.<typed|deadline|late>` at each size, minus
    the characters of the text and of stored names (and letters and digits, which are text),
    are a subset of `glyphs`; every one measures one cell (`rich.cell_len`) with East Asian
    Width N, Na or A; no row is one cell too wide (each stage row's end chip sits whole in its
    column). NC: the solo mark drawn as `🚩` (two cells, W)."""
    g = Geo(size)
    s = scn(scenario)
    glyphs = ex("glyphs")
    copy_chars = set("".join(v for v in ex("copy").values() if isinstance(v, str)))
    copy_chars |= set("".join(k + w for k, w in ex("key_line", "pairs")))
    stored = set(s["text"])
    for projects in ex("fixture", "projects").values():
        for p in projects:
            stored |= set(p["name"]) | set("".join(p["cards"]))
            stored |= set("".join(st["name"] for st in p["stages"]))
    stored |= set("".join(KEYS))
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"])
        cells = grid(app)
        painted = {ch for row in cells for ch, _st in row if ch}
        own = {ch for ch in painted
               if ord(ch) > 127 and ch not in stored
               and not unicodedata.category(ch).startswith(("L", "N"))}
        # the key line's `↵` and the copy's `—` are in `glyphs` (R-E4-B8-15, the tester's
        # finding 2); every own glyph is held to the one-cell rule below
        assert own <= set(glyphs) | copy_chars, sorted(own - set(glyphs) - copy_chars)
        for ch in own:
            assert cell_len(ch) == 1 and unicodedata.east_asian_width(ch) in ("N", "Na", "A"), ch
        for r in s["rows"]:
            row = cells[bar_row(app, r["line"])]
            assert sum(cell_len(ch) for ch, _ in row if ch) == g.W
            assert g.end_of(row).strip() == r["end_chip"], r["name"]


@pytest.mark.parametrize("size", list(SMALL))
async def test_tc_6869_under_80x24(tmp_path, monkeypatch, size):
    """TC-6869 (LLR-5841.8): at 60×16 and 40×12 with `scenarios.typed.text` → the Plan paints
    with the 80 tier's field (`layout_small.<size>.field`), no exception reaches the app, the
    key line reads `key_line.<size>`. NC: the gantt field unclamped — at 40 columns the axis
    raises."""
    PlanView = pv("PlanView")
    g = Geo(size)
    app, _b = await _plan(tmp_path, monkeypatch)
    widths = []                       # the gantt field of every axis the Plan draws
    real_axis = views.gantt_axis

    def gantt_axis(field_w, *a, **kw):
        widths.append(field_w)
        return real_axis(field_w, *a, **kw)
    monkeypatch.setattr(views, "gantt_axis", gantt_axis)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        assert isinstance(app.screen, PlanView)
        assert field(app).region.width == g.field
        rows = lines(app)
        assert any(r.strip() == ex("key_line", size) for r in rows), rows
        assert app.return_code is None
        # E5 (R-E4-B8-26, LLR-5841.8's mutant gap): the gantt field is the tier's, never
        # under `gantt_min_cells` — at 40 columns 10 cells, 10 of them clipped by the terminal
        assert widths and set(widths) == {g.gantt}, (widths, g.gantt)
        assert g.gantt >= ex("constants", "gantt_min_cells")
        assert g.lay["sum"] - g.W == g.lay["clipped_cells"]
    assert app.return_code in (None, 0)


# =========================================================================== #
# HLR-5842 — each line's bar on its own row, live (TC-6812..TC-6819, TC-6872)
# =========================================================================== #
_TYPED_NAMES = [r["name"] for r in ex("scenarios", "typed", "rows")]


@pytest.mark.parametrize("name", _TYPED_NAMES)
async def test_tc_6812_stage_line_bar_and_chips(tmp_path, monkeypatch, name):
    """TC-6812 (LLR-5842.1): each stage line of `scenarios.typed` at 196×62 → on its own row the
    chip (`<n>d` typed, `~<n>d` estimated) right-aligned, the bar through the stage gantt's one
    drawing (`axis.196x62.rows.<name>`: first and last cell, the shipped glyphs) with the fill
    `bar_fill` (`━` typed, `╍` estimated) in the project's hue, and the end chip `<Mon D>`. NC:
    every bar drawn with `━`."""
    g = Geo("196x62")
    r = row_named(scn("typed"), name)
    ax_row = ex("axis", "196x62", "rows", name)
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        row = grid(app)[bar_row(app, r["line"])]
        assert name in text_of(row, 0, g.field)
        chip = g.chip_of(row)
        assert chip.strip() == r["chip"] and chip.endswith(r["chip"])
        first, last, glyphs = bar_span(g.gantt_of(row))
        assert (first, last) == (ax_row["first_cell"], ax_row["last_cell"])
        want = ax_row["glyphs_shipped"]
        want = want[0] + want[1:-1].replace("━", r["bar_fill"]) + want[-1]
        assert glyphs == want, (glyphs, want)
        for ch, st in g.gantt_of(row)[first:last + 1]:
            if ch in BAR_GLYPHS:
                assert fg(st) == HUE.lower(), (ch, fg(st))
        assert g.end_of(row).strip() == r["end_chip"]


@pytest.mark.parametrize("arm", ["QA-waits", "Mudanza-no-wait"])
async def test_tc_6813_solo_chip_and_wait_run(tmp_path, monkeypatch, arm):
    """TC-6813 (LLR-5842.2): `scenarios.typed` line 7 (`QA`): chip `~5d !`, `┄` from the cell of
    `rows[QA].would_start` to the cell before `rows[QA].start`; `scenarios.default` line 3
    (`Mudanza`, no wait): chip `~3d !` and no `┄`. NC: the wait run drawn after the bar."""
    g = Geo("196x62")
    freeze(monkeypatch)
    built = build(tmp_path / "round", open_board="Operación" if arm != "QA-waits" else OPEN)
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        if arm == "QA-waits":
            r = row_named(scn("typed"), "QA")
            await _open(pilot, app, TEXT)
            row = grid(app)[bar_row(app, r["line"])]
            assert g.chip_of(row).strip() == r["chip"]
            ax = axis("196x62")
            runs = [x for x, (ch, _s) in enumerate(g.gantt_of(row)) if ch == "┄"]
            assert runs == list(range(ax.cell(day(r["would_start"])), ax.cell(day(r["start"])))),\
                runs
        else:
            d = scn("default")
            r = row_named(d, "Mudanza")
            await _open(pilot, app, d["text"], tid=card_of("Cotizar camión"))
            row = grid(app)[bar_row(app, r["line"])]
            assert r["wait"] == 0
            assert g.chip_of(row).strip() == r["chip"]
            assert "┄" not in text_of(row)


@pytest.mark.parametrize("line", [3, 4], ids=["line-3", "line-4"])
async def test_tc_6814_task_line_run(tmp_path, monkeypatch, line):
    """TC-6814 (LLR-5842.3): lines 3 and 4 of `scenarios.typed` (`task_lines` of `Diseño`) →
    chip `task`, the run `╶`, `─`…, `╴` on `Diseño`'s cells, the end chip column blank. NC: the
    task run drawn on its own dates (none)."""
    g = Geo("196x62")
    dis = row_named(scn("typed"), "Diseño")
    assert line in dis["task_lines"]
    ax_row = ex("axis", "196x62", "rows", "Diseño")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        row = grid(app)[bar_row(app, line)]
        assert g.chip_of(row).strip() == ex("copy", "task_chip")
        gantt = text_of(g.gantt_of(row))
        a, b = ax_row["first_cell"], ax_row["last_cell"]
        assert gantt[a] == "╶" and gantt[b] == "╴", gantt[a:b + 1]
        assert set(gantt[a + 1:b]) <= {"─"}, gantt[a:b + 1]
        assert "╶" not in gantt[:a] + gantt[b + 1:]
        assert g.end_of(row).strip() == ""


@pytest.mark.parametrize("arm", ["deadline-row", "guide-on-other-rows"])
async def test_tc_6815_deadline_line_and_guide(tmp_path, monkeypatch, arm):
    """TC-6815 (LLR-5842.4): `scenarios.deadline` line 10: chip `deadline`, `▼` at the cell of
    `scenarios.deadline.deadline`, end chip `deadline_chip`; `┊` on the rows of lines 1–9 at
    that cell except where a bar covers it. NC: no guide on the other rows."""
    g = Geo("196x62")
    d = scn("deadline")
    ax = axis("196x62", "deadline")
    dc = ax.cell(day(d["deadline"]))
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, d["text"], d["deadline_line"])
        cells = grid(app)
        if arm == "deadline-row":
            row = cells[bar_row(app, d["deadline_line"])]
            assert g.chip_of(row).strip() == ex("copy", "deadline_chip")
            assert text_of(g.gantt_of(row))[dc] == "▼"
            assert g.end_of(row).strip() == d["deadline_chip"]
        else:
            seen = []
            for line in range(1, d["deadline_line"]):
                ch = text_of(g.gantt_of(cells[bar_row(app, line)]))[dc]
                seen.append(ch)
                if ch not in BAR_GLYPHS | set("╶─╴┄"):
                    assert ch == "┊", (line, ch)
            assert seen[0] == "┊", seen
            assert seen.count("┊") >= 6, seen


@pytest.mark.parametrize("arm", ["by-banana", "long-cut"])
async def test_tc_6816_problem_line(tmp_path, monkeypatch, arm):
    """TC-6816 (LLR-5842.5): `scenarios.problem` (`Diseño\\nby banana`) → line 2's row reads
    `scenarios.problem.row` (P1's message verbatim) within the chip, field and end-chip columns;
    a problem text longer than those columns → cut to them, ending in `…`. (P1 holds no
    400-character problem text — it drops a long word from its message — so the cut arm runs
    the same text at 80×24, where P1's real message is longer than the columns.) NC: nothing
    drawn on a problem line."""
    size = "196x62" if arm == "by-banana" else "80x24"
    g = Geo(size)
    pr = scn("problem")
    text = pr["text"]
    msg = next(m for n, m in p1("read_plan")(text, TODAY).problems if n == pr["line"])
    assert f"? {msg}" == pr["row"]
    if arm == "long-cut":
        assert cell_len(pr["row"]) > g.W - g.chip_at
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, text, 1)
        row = grid(app)[bar_row(app, pr["line"])]
        area = g.bar_area(row).rstrip()
        if arm == "by-banana":
            assert area == pr["row"]
        else:
            assert area.startswith(pr["row"][:20]) and area.endswith("…"), area
            assert pr["row"].startswith(area[:-1].rstrip()), area
            assert cell_len(area) <= g.W - g.chip_at


@pytest.mark.parametrize("arm", ["typed", "empty"])
async def test_tc_6817_project_row(tmp_path, monkeypatch, arm):
    """TC-6817 (LLR-5842.6): the project row `▾ <project>`, the chip `<wd>wd`, `●` at the
    plan's start cell, `─` through, `┤` at its finish cell, the end chip `<Mon D>` of the finish
    (`scenarios.typed.project_row`); the empty text → `▾ Portal Globex`, no chip, no `●`. NC:
    calendar days counted in the chip."""
    g = Geo("196x62")
    pr = scn("typed")["project_row"]
    ax = axis("196x62")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT if arm == "typed" else None)
        row = grid(app)[field(app).region.y - 1]
        assert g.label_of(row).startswith(f" ▾ {PROJECT}")  # E4-P23-1: the margin of the approved A (v_plan_a.py)
        gantt = text_of(g.gantt_of(row))
        if arm == "typed":
            assert g.chip_of(row).strip() == pr["chip"]
            a, b = ax.cell(day(pr["start"])), ax.cell(day(pr["finish"]))
            assert gantt[a] == "●" and gantt[b] == "┤", gantt[a:b + 1]
            assert set(gantt[a + 1:b]) == {"─"}, gantt[a:b + 1]
            assert g.end_of(row).strip() == pr["end_chip"]
        else:
            assert g.chip_of(row).strip() == ""
            assert "●" not in text_of(row)


_LIVE = ex("scenarios", "live")


async def _run_burst_deterministic(pilot, screen, keys: str, monkeypatch,
                                   *, stall_s: float = 0.0):
    """Type `keys` into PlanView with `set_timer` intercepted for `screen._preview`,
    eliminating wall-clock <120 ms CI flakes while proving every intermediate timer is
    stopped and only the final timer triggers a preview (inc12B, LLR-6212.1)."""
    pv_mod = sys.modules["taskboard.plan_view"]
    want_ms = ex("constants", "idle_ms")
    assert pv_mod.IDLE_MS == want_ms, (pv_mod.IDLE_MS, want_ms)
    want_s = want_ms / 1000

    class _FakeTimer:
        def __init__(self, delay, cb):
            self.delay = delay
            self.cb = cb
            self.stopped = False

        def stop(self):
            self.stopped = True

    timers: list[_FakeTimer] = []
    real_set_timer = screen.set_timer

    def fake_set_timer(delay, callback=None, *a, **kw):
        if callback == screen._preview:
            t = _FakeTimer(delay, callback)
            timers.append(t)
            return t
        return real_set_timer(delay, callback, *a, **kw)

    monkeypatch.setattr(screen, "set_timer", fake_set_timer)
    try:
        mid = len(keys) // 2
        for idx, ch in enumerate(keys):
            await pilot.press("enter" if ch == "\n" else ch)
            if stall_s and idx == mid:
                await pilot.pause(stall_s)
        await settle(pilot)
        assert len(timers) == len(keys), (len(timers), len(keys))
        assert all(t.delay == want_s for t in timers), [t.delay for t in timers]
        assert all(t.stopped for t in timers[:-1]), [t.stopped for t in timers]
        assert not timers[-1].stopped
        live = timers[-1]
    finally:
        monkeypatch.setattr(screen, "set_timer", real_set_timer)
    return timers, live


@pytest.mark.parametrize("n", list(range(1, len(_LIVE) + 1)) + ["burst-one-preview"],
                         ids=[str(i) for i in range(1, len(_LIVE) + 1)] + ["burst-one-preview"])
async def test_tc_6818_the_preview_after_each_idle(tmp_path, monkeypatch, n):
    """TC-6818 (LLR-5842.7): the keys of `scenarios.burst.keys` typed on line 10, each followed
    by a 200 ms pause → after each, line 10's row shows that entry's chip (`scenarios.live`) and
    a bar (10 arms, the rungs `board`, `similar` and `typed`); the same keys with no pause → the
    reading runs exactly `burst.recomputes` time, after the last key, and line 10's row shows
    `burst.final_chip`. NC: a preview on every keystroke."""
    g = Geo("196x62")
    burst = ex("scenarios", "burst")
    pv("PlanView")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT + "\n")
        readings = spy_engine(monkeypatch, "read_plan")
        if n == "burst-one-preview":
            _timers, live = await _run_burst_deterministic(
                pilot, app.screen, burst["keys"], monkeypatch
            )
            assert readings == [], "no reading before the idle"
            live.cb()
            await settle(pilot)
            assert len(readings) == burst["recomputes"], len(readings)
            assert readings[0][0][0] == TEXT + "\n" + burst["keys"]
            chip = burst["final_chip"]
        else:
            await type_keys(pilot, burst["keys"][:n], pause=0.2)
            await idle(pilot)
            assert readings and readings[-1][0][0] == TEXT + "\n" + _LIVE[n - 1]["typed"]
            chip = _LIVE[n - 1]["chip"]
        row = grid(app)[bar_row(app, 10)]
        assert g.chip_of(row).strip() == chip
        assert bar_span(g.gantt_of(row)) is not None


@pytest.mark.parametrize("platform_", ["linux", "windows-latest"])
async def test_tc_6819_the_preview_cost(tmp_path, monkeypatch, platform_):
    """TC-6819 (LLR-5842.8, R-E3-B8-6, A2): the `perf` fixture — a board of 500 tasks and 40
    projects (20 staged, 4 stages each), two other boards of 200 tasks, one of them holding P1's
    keystroke history (`perf.index_finished` finished stages, the index built at opening),
    `perf.plan_text` at 196×62 → the preview (from the idle timer's call of `_preview` to the end
    of its repaint) takes at most `perf.threshold_s`, the second fastest of `perf.runs`, on Linux
    and on windows-latest (each arm runs on its platform; the other is skipped there, stated).
    NC: the index rebuilt in each preview."""
    PlanView = pv("PlanView")
    want = "Windows" if platform_ == "windows-latest" else "Linux"
    if platform.system() != want:
        pytest.skip(f"LLR-5842.8's {platform_} arm is measured on {want} (A2)")
    import plan_fixture as p1fx
    perf = ex("perf")
    hist = p1fx.hist_board()
    finished = [st for p in hist.projects for st in p.stages]
    assert len(finished) >= perf["index_finished"]
    colours = models.PROJECT_COLORS
    open_projects = []
    for k in range(perf["projects"]):
        stages = []
        if k < perf["staged_projects"]:
            for j in range(perf["stages_each"]):
                a = TODAY + timedelta(days=14 * j + k)
                stages.append({"id": f"s{k}-{j}", "name": f"Etapa {j}", "start": a.isoformat(),
                               "end": (a + timedelta(days=9)).isoformat(),
                               "state": "planned", "closed": None, "solo": j == 2})
        open_projects.append({"id": f"p{k}", "name": f"Proyecto {k}",
                              "colour": colours[k % len(colours)], "stages": stages,
                              "cards": [f"Tarea {k}-{i}" for i in range(
                                  perf["tasks"] // perf["projects"]
                                  + (k < perf["tasks"] % perf["projects"]))]})
    plan_id = open_projects[-1]["id"]
    others = {"Comercial": [{"id": "c1", "name": "Ventas", "colour": "pink", "stages": [],
                             "cards": [f"Venta {i}" for i in range(perf["other_board_tasks"])]}],
              "Operación": [{"id": h.id, "name": h.name, "colour": "green",
                             "stages": h.stages, "cards": []} for h in hist.projects]
              + [{"id": "o1", "name": "Ops", "colour": "indigo", "stages": [],
                  "cards": [f"Op {i}" for i in range(perf["other_board_tasks"])]}]}
    freeze(monkeypatch)
    built = build(tmp_path / "perf", boards={OPEN: open_projects, **others})
    assert sum(len(p["cards"]) for p in open_projects) == perf["tasks"]
    times: list[float] = []
    real = PlanView._preview

    def timed_preview(self, *a, **kw):
        t0 = wall()
        try:
            return real(self, *a, **kw)
        finally:
            times.append(wall() - t0)
    monkeypatch.setattr(PlanView, "_preview", timed_preview)
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        await open_plan(pilot, app, card_id_of(plan_id), draft=p1fx.keystroke_text())
        times.clear()
        for k in range(perf["runs"] + 1):
            await press(pilot, "end")
            await pilot.press("x" if k % 2 == 0 else "backspace")
            await idle(pilot)
    runs = times[1:perf["runs"] + 1]                 # the first one warms up
    assert len(runs) == perf["runs"], times
    timed_lines(f"preview ({platform_})", perf["threshold_s"], runs)
    assert sorted(runs)[1] <= perf["threshold_s"]


def card_id_of(project_id: str) -> str:
    return f"{project_id}-t0"


async def test_tc_6872_the_date_change_re_reads(tmp_path, monkeypatch):
    """TC-6872 (LLR-5842.10, E3-P2-13): `scenarios.typed.text` open; the clock moved to
    `date_change.today` 00:00:01 and one `_tick` → the ruler label reads
    `date_change.ruler_label`, line 1's row starts on `date_change.first_start`, the header right
    reads `date_change.header_right`; the read spy counts 0 board reads on the Plan's path. NC:
    recompute only on a key."""
    pv("PlanView")
    dc = ex("date_change")
    clock = freeze(monkeypatch)
    built = build(tmp_path / "round")
    spy = FileSpy(monkeypatch, [built["root"], Path.home()])
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT, 1)
        spy.clear()
        new = day(dc["today"])
        clock.today = new
        clock.now = datetime(new.year, new.month, new.day, 0, 0, 1)
        app._tick()
        await idle(pilot)
        rows = lines(app)
        assert dc["ruler_label"] in rows[2]
        assert rows[0].rstrip().endswith(dc["header_right"]), rows[0]
        rb = rows[foot_rows(app)[0]]
        assert f"{ddd(day(dc['first_start']))} →" in rb, rb
        assert spy.of("read", plan_only=True) == []


# =========================================================================== #
# HLR-5843 — the header, the read-back and the PLAN summary (TC-6821..TC-6825, TC-6870)
# =========================================================================== #
@pytest.mark.parametrize("arm", ["typed", "default", "one-task"])
async def test_tc_6821_header_left(tmp_path, monkeypatch, arm):
    """TC-6821 (LLR-5843.1): the header opens with the board's chip and
    `◆ PLAN · <project> · <N> task(s), no stages`, `<N>` the project's unarchived tasks —
    `scenarios.typed.header_left`, `scenarios.default.header_left` (2 tasks), a one-task project
    (one archived card beside it) → `· 1 task, no stages`. NC: archived tasks counted."""
    freeze(monkeypatch)
    if arm == "one-task":
        solo = {"id": "p-uno", "name": "Proyecto Uno", "colour": "lime", "stages": [],
                "cards": ["Única tarea"]}
        boards = {n: round_projects(n) for n in KEYS}
        boards[OPEN] = boards[OPEN] + [solo]
        extra = {OPEN: [{"title": "Archivada", "project_id": "p-uno", "id": "p-uno-arch",
                         "archived": True}]}
        built = build(tmp_path / "round", boards=boards, extra=extra)
        want = fill(ex("copy", "title").replace("<N> task(s)", plural(1, "task")),
                    project=solo["name"])
        tid, text = "p-uno-t0", None
    elif arm == "default":
        built = build(tmp_path / "round", open_board="Operación")
        want, tid, text = scn("default")["header_left"], card_of("Cotizar camión"), None
    else:
        built = build(tmp_path / "round")
        want, tid, text = scn("typed")["header_left"], SAP_CARD, TEXT
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, text, tid=tid)
        head = lines(app)[0]
        assert want in head, head
        assert head.index(want) > 0, "the board's chip comes first"


_HEADER_ARMS = {"no-deadline": "typed", "fits": "deadline", "short": "late",
                "sizekey": "sizekey", "empty": None, "80x24-drop": "typed"}


@pytest.mark.parametrize("arm", list(_HEADER_ARMS))
async def test_tc_6822_header_right(tmp_path, monkeypatch, arm):
    """TC-6822 (LLR-5843.2): the header ends with `plan finish …`, `start by … · deadline …` or
    `▲ <k> wd past the deadline`, then ` · <E> of <S> sizes ~` — `scenarios.<typed|deadline|
    late|sizekey>.header_right` at 196×62; nothing for the empty text; at 80×24 the right segment
    drops when it does not fit (the shipped `views.header` rule). NC: `plan finish` shown while
    a deadline fits."""
    name = _HEADER_ARMS[arm]
    size = "80x24" if arm == "80x24-drop" else "196x62"
    s = scn(name) if name else None
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, s["text"] if s else None)
        head = lines(app)[0].rstrip()
        left = scn("typed")["header_left"]
        if arm == "empty":
            assert head.endswith(left), head
        elif arm == "80x24-drop":
            from rich.text import Text
            shipped = Text.from_markup(views.header(left, s["header_right"], 80)).plain
            assert s["header_right"] not in shipped, "the arm needs a segment that does not fit"
            assert s["header_right"] not in head and left in head, head
            for part in ("plan finish", "sizes ~"):
                assert part not in head
        else:
            assert head.endswith(s["header_right"]), head
            assert left in head


_READBACK_ARMS = {"estimated": ("typed", None), "waits": ("late", None),
                  "typed": ("sizekey", None), "deadline": ("deadline", None),
                  "default": ("default", None), "task": ("typed", 3), "plain": ("typed", 10)}


@pytest.mark.parametrize("arm", list(_READBACK_ARMS))
async def test_tc_6823_readback_by_line_kind(tmp_path, monkeypatch, arm):
    """TC-6823 (LLR-5843.3): the first foot row is `▸ ` and the cursor line's read-back —
    `scenarios.typed.readback` (line 2, estimated), `scenarios.late.readback` (line 7, waits),
    `scenarios.sizekey.readback` (line 8, typed), `scenarios.deadline.readback` (line 10, the
    verdict), `scenarios.default.readback` (line 1), a task line (`copy.readback_task`), a blank
    line (`copy.readback_none`); cut with `…` to the width. NC: line 1 read back whatever the
    cursor."""
    name, line = _READBACK_ARMS[arm]
    s = scn(name)
    text = s["text"] + ("\n" if arm == "plain" else "")
    cursor = line or s["cursor_line"]
    if arm == "task":
        dis = row_named(s, "Diseño")
        want = fill(ex("copy", "readback_task").replace("<Ddd Mon D>", ddd(day(dis["end"]))),
                    stage="Diseño")
    elif arm == "plain":
        want = ex("copy", "readback_none")
    else:
        want = s["readback"]
    freeze(monkeypatch)
    built = build(tmp_path / "round", open_board="Operación" if name == "default" else OPEN)
    app = make_app(built)
    tid = card_of("Cotizar camión") if name == "default" else SAP_CARD
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, text, cursor, tid=tid)
        first = lines(app)[foot_rows(app)[0]].rstrip()
        full = " ▸ " + want  # E4-P23-1: the margin of the approved A (v_plan_a.py)
        if cell_len(full) <= 196:
            assert first == full, (first, full)
        else:
            assert first.startswith(full[:100]) and first.endswith("…"), first


_VERDICT_ARMS = {"no-deadline": "typed", "fits": "deadline", "short": "late",
                 "no-clear": "no_clear"}


def _eterno_boards() -> dict:
    """`scenarios.no_clear`'s board (P1's `deadline.no_clear`): a solo stage of another project
    holds 2024-01-01 → 2027-12-31 on the open board; Portal Globex with its three cards."""
    globex = next(p for p in round_projects(OPEN) if p["id"] == PROJECT_ID)
    eterno = {"id": "e-eterno", "name": "Eterno", "colour": "pink",
              "stages": [{"id": "e1", "name": "QA", "start": "2024-01-01", "end": "2027-12-31",
                          "state": "active", "closed": None, "solo": True}], "cards": []}
    return {OPEN: [eterno, globex]}


@pytest.mark.parametrize("arm", list(_VERDICT_ARMS))
async def test_tc_6824_plan_verdict(tmp_path, monkeypatch, arm):
    """TC-6824 (LLR-5843.4): the PLAN rule `── PLAN · <S> stage(s) · <T> task(s) ──…` and the two
    verdict rows — `scenarios.typed.plan_rule`/`verdict`, `scenarios.deadline.verdict`,
    `scenarios.late.verdict`, `scenarios.no_clear.verdict` (`copy.no_clear` when P1 gives no
    latest start). NC: `<k>` computed in calendar days."""
    s = scn(_VERDICT_ARMS[arm])
    freeze(monkeypatch)
    built = build(tmp_path / "round", boards=_eterno_boards() if arm == "no-clear" else None)
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"])
        foot = _foot(app)
        i = index_of(foot, _rule(s["plan_rule"]))
        assert foot[i].rstrip().endswith("─") and foot[i].strip().startswith("── PLAN")
        assert [foot[i + 1].strip(), foot[i + 2].strip()] == s["verdict"]
        if arm == "no-clear":
            assert ex("copy", "no_clear") in foot[i + 2]


@pytest.mark.parametrize("arm,name", [("one", "typed"), ("none", "deadline"),
                                      ("behind-a-long-slot", "no_clear")],
                         ids=["one", "none", "behind-a-long-slot"])
async def test_tc_6825_wait_rows(tmp_path, monkeypatch, arm, name):
    """TC-6825 (LLR-5843.5): under the verdict, one row per row that waited —
    `┄ <stage> waits <w> wd: <behind> is solo too (<Mon D> instead of <Mon D>)`, `<behind>` P1's
    `Row.behind`: `scenarios.typed.waits` (one), `scenarios.deadline.waits` (none),
    `scenarios.no_clear.waits` (the 265-day wait behind `Eterno · QA`). NC: the board's first
    solo slot named whatever `Row.behind` says."""
    s = scn(name)
    freeze(monkeypatch)
    built = build(tmp_path / "round", boards=_eterno_boards() if name == "no_clear" else None)
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"])
        foot = _foot(app)
        i = index_of(foot, _rule(s["plan_rule"]))
        got = []
        for row in foot[i + 3:]:
            if not row.strip().startswith("┄ "):
                break
            got.append(row.strip())
        assert got == s["waits"], (got, s["waits"])
        assert not any(r.strip().startswith("┄ ") for r in foot[:i]), "the waits follow PLAN"


async def test_tc_6825_the_wait_names_row_behind_among_two_slots(tmp_path, monkeypatch):
    """TC-6825 (LLR-5843.5; E5, R-E4-B8-26's mutant gap): the open board with two solo slots
    — Portal Acme's `Pruebas` (Jan 4–8, the board's first slot) and App móvil's `QA` (Feb 8–12)
    — and `scenarios.typed.text`: `! QA` would start Feb 10, so it waits behind App móvil's QA,
    not behind the first slot. The wait row names P1's `Row.behind` —
    `scenarios.typed.waits` unchanged. Why: the row tells the owner which other project's solo
    stage pushed his; naming the board's first slot would send him to the wrong project.
    NC: name the first slot whatever `Row.behind` says → `Portal Acme · Pruebas`: RED."""
    s = scn("typed")
    boards = {n: round_projects(n) for n in KEYS}
    extra = {"id": "s5", "name": "Pruebas", "start": "2027-01-04", "end": "2027-01-08",
             "state": "planned", "closed": None, "solo": True}
    boards[OPEN] = [dict(p, stages=p["stages"] + [extra]) if p["id"] == "p-portal" else p
                    for p in boards[OPEN]]
    freeze(monkeypatch)
    app = make_app(build(tmp_path / "round", boards=boards))
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"])
        reading = plan_screen(app).reading
        slots = [label for _a, _z, label in reading.slots]
        waited = [r for r in reading.schedule.rows if r.wait]
        assert len(slots) >= 2 and len(waited) == 1, (slots, waited)
        assert slots[0] == "Portal Acme · Pruebas" != waited[0].behind, (slots, waited)
        foot = _foot(app)
        i = index_of(foot, _rule(s["plan_rule"]))
        got = [r.strip() for r in foot[i + 3:i + 3 + len(s["waits"]) + 1]
               if r.strip().startswith("┄ ")]
        assert got == s["waits"], (got, s["waits"])
        assert waited[0].behind in got[0]


class _Boom(Exception):
    pass


@pytest.mark.parametrize("arm", ["raises", "no-text", "recovers"])
async def test_tc_6870_a_failed_preview_loses_nothing(tmp_path, monkeypatch, arm):
    """TC-6870 (LLR-5843.6, R-E3-B8-9): `plan.schedule` patched to raise
    `ZeroDivisionError("division by zero")`, one key, the idle → the Plan's status line reads
    `copy_examples.preview_failed_zero`, the field's text and the draft hold the key, the Plan
    stays on top and the app runs; an exception with no text → `preview_failed_bare`; the patch
    removed, one key, the idle → the status line is empty and the rows follow the new reading.
    NC: the exception let out of the idle callback."""
    PlanView = pv("PlanView")
    g = Geo("196x62")
    live = ex("scenarios", "live")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT + "\n")
        exc = _Boom() if arm == "no-text" else ZeroDivisionError("division by zero")

        def boom(*_a, **_k):
            raise exc
        real = patch_engine(monkeypatch, "schedule", boom)
        await press(pilot, "Q")
        await idle(pilot)
        want = ex("copy_examples", "preview_failed_bare" if arm == "no-text"
                  else "preview_failed_zero")
        assert status_text(app) == want
        assert isinstance(app.screen, PlanView)
        assert field(app).text == TEXT + "\nQ"
        assert draft_of(app)["text"] == TEXT + "\nQ"
        if arm == "recovers":
            patch_engine(monkeypatch, "schedule", real)
            await press(pilot, "A")
            await idle(pilot)
            assert status_text(app) == ""
            row = grid(app)[bar_row(app, 10)]
            assert g.chip_of(row).strip() == live[1]["chip"]
        assert app.return_code is None


# =========================================================================== #
# HLR-5844 — where each `~` comes from and the board in those weeks (TC-6826..TC-6832,
# TC-6871)
# =========================================================================== #
def _section(foot: list[str], title: str) -> list[str]:
    """The rows of the foot section under the rule `── <title>`, up to the next rule or a
    blank row."""
    i = index_of(foot, _rule(title))
    out = []
    for row in foot[i + 1:]:
        if not row.strip() or row.strip().startswith("── "):
            break
        out.append(row)
    return out


@pytest.mark.parametrize("arm", ["typed", "default", "sizekey", "80x24"])
async def test_tc_6826_where_rows(tmp_path, monkeypatch, arm):
    """TC-6826 (LLR-5844.1): the rule `── WHERE EACH ~ COMES FROM · …` and one row per estimated
    step in text order — the name cut to 22 cells, `~<n>d`, its source:
    `scenarios.typed.where` (4 similar, 1 board), `scenarios.default.where` (4 default),
    `scenarios.sizekey.where` (4: the typed `Capacitación 5` leaves); at the 80 tier the detail
    after the head drops. (The 80-column arm runs at 80×62: at 80×24 the foot holds
    `layout.80x24.foot_rows_9_lines` rows and WHERE sits below the overflow — a finding against
    the requirement's wording.) NC: typed steps listed too."""
    name = {"80x24": "typed"}.get(arm, arm)
    s = scn(name)
    size = (80, 62) if arm == "80x24" else (196, 62)
    freeze(monkeypatch)
    built = build(tmp_path / "round", open_board="Operación" if name == "default" else OPEN)
    app = make_app(built)
    tid = card_of("Cotizar camión") if name == "default" else SAP_CARD
    async with app.run_test(size=size, notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"], tid=tid)
        rows = _section(_foot(app), s.get("rule_where") or ex("copy", "rule_where"))
        assert len(rows) == len(s["where"]), rows
        for row, w in zip(rows, s["where"]):
            assert row.strip().startswith(w["name"][:22]), (row, w)
            assert f" {w['size']} " in row or f" {w['size']}" in row, (row, w)
            if arm == "80x24":
                for basis in w["basis"]:
                    assert f" · {basis[0]} {basis[3]}" not in row, row
                head = w["source"].split(" · ")[0].split(" (")[0]
                assert head[:12] in row, (row, head)
            else:
                assert row.rstrip().endswith(w["source"]), (row, w["source"])
        typed_names = [r["name"] for r in s["rows"] if not r["estimated"]]
        assert not any(row.strip().startswith(n) for row in rows for n in typed_names)


@pytest.mark.parametrize("arm", ["open-reads-once", "typing-reads-0-writes-0"])
async def test_tc_6827_no_file_read_or_written_while_open(tmp_path, monkeypatch, arm):
    """TC-6827 (LLR-5844.2, R-E3-B8-8, E3-P2-17): without team mode, a spy on reads and writes
    of the board files and the home folder: opening the Plan reads each other active board's
    file exactly once, through `read_board_quiet`, and calls neither `peek_board` nor
    `Board.load` on the Plan's path; then 20 keys with their previews, 3 `alt` keys and `esc`
    read 0 and write 0. NC: the other boards read through `board_lanes` (`peek_board`)."""
    pv("PlanView")
    freeze(monkeypatch)
    built = build(tmp_path / "round")
    spy = FileSpy(monkeypatch, [built["root"], Path.home()])
    app = make_app(built)
    others = [built["paths"][n] for n in KEYS if n != OPEN]
    files = {n: p.read_bytes() for n, p in built["paths"].items()}
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        await select(pilot, app, SAP_CARD)
        files = {n: p.read_bytes() for n, p in built["paths"].items()}
        spy.clear()
        await press(pilot, "p")
        await idle(pilot)
        plan_screen(app)
        if arm == "open-reads-once":
            reads = spy.of("read", plan_only=True)
            for path in others:
                mine = [e for e in reads if e["path"] == path.resolve()]
                assert len(mine) == 1, (path, mine)
                assert mine[0]["quiet"], "read through read_board_quiet"
            assert spy.of("peek_board", plan_only=True) == []
            assert spy.of("Board.load", plan_only=True) == []
            assert spy.of("write", plan_only=True) == []
        else:
            spy.clear()
            for k, ch in enumerate("Diseño\nQA 3\nFin x yz"):
                await pilot.press("enter" if ch == "\n" else ch)
                if k % 5 == 4:
                    await idle(pilot)
            await idle(pilot)
            for key, char in (("alt+3", "3"), ("alt+s", "s"), ("alt+0", "0")):
                await post_key(pilot, key, char)
            await idle(pilot)
            await press(pilot, "escape")
            assert spy.of("read", plan_only=True) == []
            assert spy.of("write", plan_only=True) == [], spy.of("write", plan_only=True)
            assert {n: p.read_bytes() for n, p in built["paths"].items()} == files


def _blocked_reader(monkeypatch, paths):
    """`Path.read_text` raising `PermissionError` for `paths` (a board the user cannot read),
    on every platform."""
    real = Path.read_text
    blocked = {Path(p).resolve() for p in paths}

    def read_text(self, *a, **kw):
        if Path(self).resolve() in blocked:
            raise PermissionError(13, "Permission denied", str(self))
        return real(self, *a, **kw)
    monkeypatch.setattr(Path, "read_text", read_text)


@pytest.mark.parametrize("arm", ["one", "two", "fifo"])
async def test_tc_6828_unreadable_boards(tmp_path, monkeypatch, arm):
    """TC-6828 (LLR-5844.3): the fixture's registry plus one board whose file raises
    `PermissionError` → the last WHERE row `copy.unreadable_one`, the sizes those of
    `scenarios.typed.where`; two such boards → `copy_examples.unreadable_two`; a FIFO registered
    as a board (Linux, `os.mkfifo`; A3: skipped on Windows, stated) → the Plan opens within 1 s
    with `copy.unreadable_one` and the FIFO is never opened. NC: the unreadable board raises."""
    pv("PlanView")
    if arm == "fifo" and not hasattr(os, "mkfifo"):
        pytest.skip("A3: the FIFO arm needs os.mkfifo (Linux); Windows has none")
    freeze(monkeypatch)
    root = tmp_path / "round"
    more, bad = [], []
    for k in range({"one": 1, "two": 2, "fifo": 1}[arm]):
        path = root / "boards" / f"locked{k}" / "board.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        if arm == "fifo":
            pass        # made after the start (E4-P23-4): the home's start-up peek is B8-3
        else:
            write_board(path, [{"id": f"x{k}", "name": f"Cerrado {k}", "colour": "sky",
                                "stages": [{"id": "z", "name": "Diseño", "start": "2026-11-02",
                                            "end": "2026-11-06", "state": "done",
                                            "closed": "2026-11-06"}], "cards": []}])
        more.append((f"locked{k}", f"Bloqueado {k}", "sky", path))
        bad.append(path)
    built = build(root, more=more)
    spy = FileSpy(monkeypatch, [root])     # the FIFO is blocked once made (E4-P23-4)
    if arm != "fifo":
        _blocked_reader(monkeypatch, bad)
    app = make_app(built)
    s = scn("typed")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        if arm == "fifo":
            # E4-P23-4 (R-E4-B8-17): `BoardsHome._load` → `peek_board` opens a FIFO registered
            # at start-up (pre-existing, backlog B8-3); the FIFO is made once the home is left,
            # so this arm checks the Plan's own path, which never opens it
            os.mkfifo(bad[0])
            spy.blocked = {bad[0].resolve()}
        await select(pilot, app, SAP_CARD)
        spy.clear()
        t0 = wall()
        await press(pilot, "p")
        plan_screen(app)
        opened = wall() - t0
        await put(pilot, app, s["text"])
        await cursor_to(pilot, app, s["cursor_line"])
        rows = _section(_foot(app), s["rule_where"])
        want = (ex("copy_examples", "unreadable_two") if arm == "two"
                else ex("copy", "unreadable_one"))
        assert rows[-1].strip() == want, rows
        assert len(rows) == len(s["where"]) + 1
        for row, w in zip(rows, s["where"]):
            assert f" {w['size']}" in row and row.rstrip().endswith(w["source"]), row
        if arm == "fifo":
            assert opened <= 1.0, opened
            assert [e for e in spy.events if e["path"] == bad[0].resolve()
                    and e["plan"]] == []


@pytest.mark.parametrize("arm", ["Desarrollo", "Operación", "overdue-active"])
async def test_tc_6829_solo_slot_rows(tmp_path, monkeypatch, arm):
    """TC-6829 (LLR-5844.4): after the read-back, one row per solo slot (P1's `busy_solo`):
    `! <label>`, the slot's bar on the Plan's axis and its end chip — `scenarios.typed.busy_rows`
    (`! App móvil · QA`, `Feb 12`); the Operación board → no row; an overdue `active` solo stage
    of another project (P1's `busy_solo.overdue_active` shape) → its row ends on TODAY. NC: P2's
    own slot rule (not done, end on or after TODAY)."""
    g = Geo("196x62")
    freeze(monkeypatch)
    boards = None
    if arm == "overdue-active":
        boards = {n: round_projects(n) for n in KEYS}
        boards[OPEN] = boards[OPEN] + [{
            "id": "b1", "name": "Abierto", "colour": "green", "cards": [],
            "stages": [{"id": "y3", "name": "Solo vencido", "start": "2026-12-14",
                        "end": "2026-12-17", "state": "active", "closed": None,
                        "solo": True}]}]
    built = build(tmp_path / "round", boards=boards,
                  open_board="Operación" if arm == "Operación" else OPEN)
    app = make_app(built)
    if arm == "Operación":
        text, tid, want = scn("default")["text"], card_of("Cotizar camión"), []
        assert list(busy_of(built["open"], "o-mudanza")) == []
    elif arm == "Desarrollo":
        text, tid, want = TEXT, SAP_CARD, scn("typed")["busy_rows"]
    else:
        slots = busy_of(built["open"], PROJECT_ID)
        mine = [x for x in slots if x[2].startswith("Abierto")]
        assert len(mine) == 1 and mine[0][1] == TODAY, slots
        text, tid = TEXT, SAP_CARD
        want = [{"label": f"! {lab}", "start": a.isoformat(), "end": z.isoformat(),
                 "end_chip": mon_d(z)} for a, z, lab in slots]
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, text, 1, tid=tid)
        cells = grid(app)
        foot = foot_rows(app)
        got = []
        for i in foot[1:]:
            if not text_of(cells[i]).strip():
                break
            got.append(cells[i])
        assert len(got) == len(want), [text_of(r) for r in got]
        for row, w in zip(got, want):
            assert g.label_of(row).strip() == w["label"], text_of(row)
            assert g.end_of(row).strip() == w["end_chip"]
            assert bar_span(g.gantt_of(row)) is not None


@pytest.mark.parametrize("arm", ["rows", "rule"])
async def test_tc_6830_board_rows(tmp_path, monkeypatch, arm):
    """TC-6830 (LLR-5844.5): under `── THE BOARD IN THOSE WEEKS · <board>'s other projects ──…`
    (`scenarios.typed.rule_board`), one row per other unarchived project of the open board with
    a stage not done — `scenarios.typed.board_rows` (`▾ Portal Acme` `Jan 15`, `▾ App móvil`
    `Feb 26`; no `Sitio Initech`, all done), each stage through the shared drawing and `!` at a
    solo stage's start cell. NC: the planned project itself listed."""
    g = Geo("196x62")
    s = scn("typed")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT, s["cursor_line"])
        foot = _foot(app)
        i = index_of(foot, _rule(s["rule_board"]))
        assert foot[i].rstrip().endswith("─")
        if arm == "rule":
            assert foot[i].strip().startswith(_rule(s["rule_board"]))
            return
        cells = grid(app)
        rows = []
        for k in foot_rows(app)[i + 1:]:
            if not text_of(cells[k]).strip() or text_of(cells[k]).strip().startswith("── "):
                break
            rows.append(cells[k])
        assert [g.label_of(r).strip() for r in rows] == [b["label"] for b in s["board_rows"]]
        assert [g.end_of(r).strip() for r in rows] == [b["end_chip"] for b in s["board_rows"]]
        app_row = rows[[b["label"] for b in s["board_rows"]].index("▾ App móvil")]
        qa = next(st for p in round_projects(OPEN) if p["name"] == "App móvil"
                  for st in p["stages"] if st.get("solo"))
        assert text_of(g.gantt_of(app_row))[axis("196x62").cell(day(qa["start"]))] == "!"
        assert not any("Sitio Initech" in text_of(r) or f"▾ {PROJECT}" in text_of(r)
                       for r in rows)


async def test_a5_the_board_row_reaches_today_like_its_slot(tmp_path, monkeypatch):
    """Addendum A5 (LLR-5844.5 with P1's item (c)): an overdue `active` solo stage of another
    project — its slot row runs to TODAY (P1's `busy_solo`); its board row must paint the same
    interval, reaching TODAY through the shared drawing's overrun (`┅`). A gap is a finding for
    LLR-5844.5. (Stage Dec 7–10, active, so the gap spans cells on the Plan's axis.)"""
    g = Geo("196x62")
    freeze(monkeypatch)
    boards = {n: round_projects(n) for n in KEYS}
    boards[OPEN] = boards[OPEN] + [{
        "id": "b1", "name": "Abierto", "colour": "green", "cards": [],
        "stages": [{"id": "y3", "name": "Solo vencido", "start": "2026-12-07",
                    "end": "2026-12-10", "state": "active", "closed": None, "solo": True}]}]
    built = build(tmp_path / "round", boards=boards)
    slot = [x for x in busy_of(built["open"], PROJECT_ID) if x[2].startswith("Abierto")]
    assert slot and slot[0][1] == TODAY, slot
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT, 1)
        cells = grid(app)
        foot = [cells[i] for i in foot_rows(app)]
        slot_row = next(r for r in foot if g.label_of(r).strip().startswith("! Abierto"))
        board_row = next(r for r in foot if g.label_of(r).strip() == "▾ Abierto")
        ink = set("┣━┫┅◂▸╍")
        slot_cells = {x for x, (ch, _s) in enumerate(g.gantt_of(slot_row)) if ch in ink}
        board_cells = {x for x, (ch, _s) in enumerate(g.gantt_of(board_row)) if ch in ink | {"!"}}
        assert slot_cells <= board_cells, sorted(slot_cells - board_cells)


@pytest.mark.parametrize("size", SIZE_IDS)
async def test_tc_6831_foot_order_and_overflow(tmp_path, monkeypatch, size):
    """TC-6831 (LLR-5844.6): the foot in the order read-back, solo slots, one blank row, PLAN
    (with its waits), WHERE, THE BOARD IN THOSE WEEKS, HOW TO WRITE IT; at 196×62 every section of
    `scenarios.typed` drawn whole; at 194×29 and 80×24 the foot holds
    `layout.<size>.foot_rows_9_lines` rows, the last `copy.overflow` with `<N>` = composed rows −
    (foot rows − 1). The composed count is read off the examples (1 read-back + busy rows + 1
    blank + 3 PLAN + waits + 1 + where + 1 + board rows + 1 + cues). NC: rows dropped with no
    overflow row."""
    g = Geo(size)
    s = scn("typed")
    composed = (1 + len(s["busy_rows"]) + 1 + 3 + len(s["waits"]) + 1 + len(s["where"])
                + 1 + len(s["board_rows"]) + 1 + len(ex("copy", "cues")))
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, TEXT, s["cursor_line"])
        foot = _foot(app)
        assert len(foot) == g.lay["foot_rows_9_lines"]
        if size == "196x62":
            used = [r for r in foot if r.strip()]
            assert len(used) == composed - 1, used          # the blank row is blank
            order = [index_of(foot, "▸ "), index_of(foot, s["busy_rows"][0]["label"]),
                     index_of(foot, _rule(s["plan_rule"])), index_of(foot, _rule(s["rule_where"])),
                     index_of(foot, _rule(s["rule_board"])),
                     index_of(foot, _rule(ex("copy", "rule_how")))]
            assert order == sorted(order), order
            assert foot[order[1] + 1].strip() == ""
            assert not any("more rows" in r for r in foot)
        else:
            n = composed - (len(foot) - 1)
            want = "  " + fill(ex("copy", "overflow"), N=n)  # E4-P23-1: the margin of the approved A (v_plan_a.py)
            last = foot[-1].rstrip()
            if cell_len(want) <= g.W:
                assert last == want, (last, want)
            else:
                assert last.startswith(f"  … {n} more rows") and last.endswith("…"), last


@pytest.mark.parametrize("arm", ["196x62", "194x29", "cues-read-as-written"])
async def test_tc_6832_the_empty_plan(tmp_path, monkeypatch, arm):
    """TC-6832 (LLR-5844.7, R-OWN-8-1): the empty text at 196×62 and 194×29 → `copy.hint` on the
    first field row's bar area and, as the foot, only `── HOW TO WRITE IT ──…` and the seven
    `copy.cues` rows; each cue's typed form as painted, read by P1, reads as its words say
    (`cue_readings`: `Fase 2 ~` is the stage `Fase 2` with no typed size). NC: the PLAN rule
    drawn with `0 stages`."""
    size = "194x29" if arm == "194x29" else "196x62"
    g = Geo(size)
    cues = ex("copy", "cues")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, None)
        cells = grid(app)
        assert ex("copy", "hint") in text_of(cells[field(app).region.y], g.chip_at)
        foot = _foot(app)
        assert foot[0].strip().startswith(_rule(ex("copy", "rule_how"))), foot[0]
        assert foot[0].rstrip().endswith("─")
        body = foot[1:1 + len(cues)]
        cols = set()
        for row, (typed, words) in zip(body, cues):
            assert typed.strip() in row and row.rstrip().endswith(words), (row, typed)
            cols.add(row.index(words))
        assert len(cols) == 1, "the words start on one column"
        assert all(not r.strip() for r in foot[1 + len(cues):])
        assert not any("PLAN" in r for r in foot)
        if arm == "cues-read-as-written":
            read = p1("read_plan")
            readings = ex("cue_readings")
            for row, (typed, words) in zip(body, cues):
                assert row[:row.index(words)].strip() == typed.strip(), row
                pt = read(typed, TODAY)
                st = pt.steps[0] if pt.steps else None
                got = {"name": st.name if st else None, "size": st.size if st else None,
                       "solo": st.solo if st else None,
                       "alongside": st.alongside if st else None,
                       "problem": pt.problems[0][1] if pt.problems else None}
                assert got == readings[typed], (typed, got)


@pytest.mark.parametrize("arm", ["quads", "board-key"])
async def test_tc_6871_the_index_per_board(tmp_path, monkeypatch, arm):
    """TC-6871 (LLR-5844.8, I-P1-3): the index is built from one `(registry id, name, board,
    models.board_calendar(board))` per readable board → `fixture.index` (12 finished stages, keys
    `desarrollo` and `comercial`); `Capacitación`'s source names `Desarrollo` and P1's `size_of`
    receives the key `desarrollo`. NC: every board given the open board's calendar."""
    pv("PlanView")
    idx = ex("fixture", "index")
    app, _b = await _plan(tmp_path, monkeypatch)
    real_fs = p1("finished_stages")
    fin = []

    def finished_stages(boards, *a, **kw):
        boards = list(boards)
        out = list(real_fs(boards, *a, **kw))
        fin.append((boards, out))
        return out
    patch_engine(monkeypatch, "finished_stages", finished_stages)
    sizes = spy_engine(monkeypatch, "size_of")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT, 8)
        assert len(fin) == 1, "the index is built once, at opening"
        quads, result = fin[0]
        assert sorted(q[0] for q in quads) == sorted(KEYS.values())
        for key, name, board, cal in quads:
            assert KEYS[name] == key
            assert cal.holidays == models.board_calendar(board).holidays, name
        if arm == "quads":
            assert len(result) == idx["finished"]
            assert sorted({f.board for f in result}) == idx["boards"]
            assert sorted({f.board_key for f in result}) == idx["keys"]
        else:
            keys = {c[0][2] if len(c[0]) > 2 else list(c[1].values())[-1] for c in sizes}
            assert keys == {ex("fixture", "open_board_key")}, keys
            cap = next(w for w in scn("typed")["where"] if w["name"] == "Capacitación")
            rows = _section(_foot(app), scn("typed")["rule_where"])
            assert any(r.rstrip().endswith(cap["source"]) for r in rows), rows


async def test_tc_6871_each_board_on_its_own_calendar(tmp_path, monkeypatch):
    """TC-6871 (LLR-5844.8; E5, R-E4-B8-26's mutant gap): Comercial's file holds a US-only
    calendar (`quiet_calendar.stored_settings`) while the open Desarrollo keeps Mexico's: the
    index's quad for Comercial carries Comercial's own calendar — `quiet_calendar.probe`
    (2027-02-01, a Mexican holiday) is a working day there — and Desarrollo's has it as a
    holiday. Why: another board's finished stages are counted in its own working days; on the
    open board's calendar its sizes would be learned wrong. NC: every board given the open
    board's calendar → Comercial's quad has the probe as a holiday: RED."""
    pv("PlanView")
    qc = ex("quiet_calendar")
    probe = date.fromisoformat(qc["probe"])
    freeze(monkeypatch)
    built = build(tmp_path / "round")
    settings = json_copy(models.Board.load(built["paths"]["Comercial"]).settings)
    settings["calendar"] = json_copy(qc["stored_settings"]["calendar"])
    write_board(built["paths"]["Comercial"], round_projects("Comercial"), settings=settings)
    app = make_app(built)
    real_fs = p1("finished_stages")
    fin = []

    def finished_stages(boards, *a, **kw):
        boards = list(boards)
        fin.append(boards)
        return real_fs(boards, *a, **kw)
    patch_engine(monkeypatch, "finished_stages", finished_stages)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT, 8)
        assert len(fin) == 1
        cals = {key: cal for key, _name, _board, cal in fin[0]}
        assert (probe in cals[KEYS["Comercial"]].holidays) is qc["holiday_with_settings"]
        assert (probe in cals[KEYS[OPEN]].holidays) is qc["holiday_without_settings"]


# =========================================================================== #
# HLR-5845 — the Plan's keys (TC-6833..TC-6838; TC-6839 is layer 0)
# =========================================================================== #
@pytest.mark.parametrize("size", SIZE_IDS)
async def test_tc_6833_the_key_line(tmp_path, monkeypatch, size):
    """TC-6833 (LLR-5845.1): the Plan's key line is the shipped `keymap.key_line` of
    `key_line.pairs` at the width less 2 — `key_line.<size>` (the words dropped from the
    right). NC: `alt+1…9` listed."""
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=_size(size), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        assert lines(app)[-1].strip() == ex("key_line", size)
        for gone in ex("key_line", "dropped"):
            assert gone not in lines(app)[-1]


async def _one_line(pilot, app, before: str):
    """The Plan with the one line `before`, the cursor at its end."""
    await _open(pilot, app, before or None)
    await cursor_to(pilot, app, 1, len(before))


def _char(key: str) -> str:
    """The printable character a terminal sends with `alt+<x>` (`ESC <x>` → Key(alt+x, x))."""
    return key.split("+")[1]


_SIZE_ARMS = {"alt5": "alt5_on_capacitacion", "alt3-replaces": "alt3_replaces_3w",
              "alt3-upper-W": "alt3_replaces_upper_W", "alt5-on-tilde": "alt5_on_tilde",
              "fixes-a-problem": "alt2_fixes_a_problem", "reading-typed": None}


@pytest.mark.parametrize("arm", list(_SIZE_ARMS))
async def test_tc_6834_alt_digit_sizes_the_line(tmp_path, monkeypatch, arm):
    """TC-6834 (LLR-5845.2, R-E3-B8-5): `alt+<n>` (posted as Windows Terminal sends it,
    `Key("alt+<n>", "<n>")`) replaces the cursor's line with P1's `plan.with_size(line, n)` —
    `keys_on_line.<case>.after` — and puts the cursor at the line's end; a stage line with a
    problem is rewritten and then reads; on the round's text `alt+5` on `Capacitación` makes the
    step typed (`scenarios.sizekey`: chip `5d`, bar `━`, header right). NC: P2's own size rule —
    `QA 2W` becomes `QA 2W 3`."""
    g = Geo("196x62")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        if arm == "reading-typed":
            sk = scn("sizekey")
            line = row_named(sk, "Capacitación")["line"]
            await _open(pilot, app, TEXT, line)
            await post_key(pilot, "alt+5", "5")
            await idle(pilot)
            assert field(app).text == sk["text"]
            row = grid(app)[bar_row(app, line)]
            r = row_named(sk, "Capacitación")
            assert g.chip_of(row).strip() == r["chip"]
            assert r["bar_fill"] in bar_span(g.gantt_of(row))[2]
            assert lines(app)[0].rstrip().endswith(sk["header_right"])
            return
        case = ex("keys_on_line", _SIZE_ARMS[arm])
        await _one_line(pilot, app, case["before"])
        await post_key(pilot, case["key"], _char(case["key"]))
        f = field(app)
        assert f.text == case["after"]
        assert f.cursor_location == (0, len(case["after"]))
        await idle(pilot)
        if arm == "fixes-a-problem":
            assert case["reads_before"]["problem"] and not case["reads_after"]["problem"]
            row = grid(app)[bar_row(app, 1)]
            assert g.chip_of(row).strip() == f"{case['reads_after']['size']}d"


_ZERO_ARMS = {"drops": "alt0_drops_size", "none": "alt0_no_size",
              "number-in-name": "alt0_keeps_number_in_name", "tilde-unchanged": "alt0_on_tilde"}


@pytest.mark.parametrize("arm", list(_ZERO_ARMS))
async def test_tc_6835_alt0_gives_the_size_back(tmp_path, monkeypatch, arm):
    """TC-6835 (LLR-5845.3, R-OWN-8-1): `alt+0` replaces the cursor's line with P1's
    `plan.with_size(line, None)` when that differs — `keys_on_line.alt0_drops_size`,
    `alt0_no_size` (unchanged), `alt0_keeps_number_in_name` (`Fase 2 5d` → `Fase 2 ~`, the stage
    `Fase 2` with no typed size), `alt0_on_tilde` (unchanged); no `0` is ever typed. NC: the
    last word of digits dropped — `Fase 2 5d` becomes `Fase 2`."""
    case = ex("keys_on_line", _ZERO_ARMS[arm])
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _one_line(pilot, app, case["before"])
        f = field(app)
        before_cursor = f.cursor_location
        await post_key(pilot, "alt+0", "0")
        assert f.text == case["after"]
        if case["unchanged"]:
            assert f.cursor_location == before_cursor
        else:
            assert f.cursor_location == (0, len(case["after"]))
        pt = p1("read_plan")(f.text, TODAY)
        if case["reads_after"]["name"] is not None:
            assert (pt.steps[0].name, pt.steps[0].size) == (case["reads_after"]["name"],
                                                           case["reads_after"]["size"])


_SOLO_ARMS = {"adds": "alts_adds_solo", "drops": "alts_drops_solo",
              "drops-unspaced": "alts_drops_solo_unspaced", "drops-run": "alts_drops_solo_run",
              "drops-keeps-bar": "alts_drops_solo_keeps_bar",
              "alongside": "alts_keeps_alongside", "indent": "alts_keeps_indent"}


@pytest.mark.parametrize("arm", list(_SOLO_ARMS))
async def test_tc_6836_alt_s_toggles_solo(tmp_path, monkeypatch, arm):
    """TC-6836 (LLR-5845.4): `alt+s` replaces the cursor's line with P1's
    `plan.with_solo(line, True)`, or `with_solo(line, False)` when the first leaves it as it is —
    `keys_on_line.alts_*` (7 shapes); the cursor at the line's end; no `s` typed. NC: a leading
    `! ` toggled as text — `!QA` becomes `! !QA`."""
    case = ex("keys_on_line", _SOLO_ARMS[arm])
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _one_line(pilot, app, case["before"])
        await post_key(pilot, "alt+s", "s")
        f = field(app)
        assert f.text == case["after"]
        assert f.cursor_location == (0, len(case["after"]))


@pytest.mark.parametrize("before", ["! by mar 26", "! - Mockups 3"], ids=["by", "dash"])
async def test_tc_e5_b8_3_alt_s_keeps_the_stage_kind(tmp_path, monkeypatch, before):
    """TC-E5-B8-3 (LLR-5845.4 through LLR-5820.14, E5-B8-3): `alt+s` on a solo stage whose name
    starts `by` or `-` (P1's `line_helpers.solo_kind_kept`) leaves the line as it is — no `s`
    typed — so the reading still holds that one solo stage and no deadline or task appears.
    Why: dropping the mark would turn `! by mar 26` into the deadline Mar 26, which a keep
    writes as the project's due date (R-OWN-8-2). NC: the E4 tree's `with_solo` → the line
    reads `by mar 26`, a deadline: RED."""
    from plan_fixture import EX as P1_EX
    assert before in P1_EX["line_helpers"]["solo_kind_kept"]
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _one_line(pilot, app, before)
        f = field(app)
        cur = f.cursor_location
        await post_key(pilot, "alt+s", "s")
        await idle(pilot)
        assert f.text == before
        assert f.cursor_location == cur
        reading = plan_screen(app).reading.plan
        assert reading.deadline is None and reading.problems == ()
        assert [(s.name, s.solo) for s in reading.steps] == [(before[2:].rsplit(" ", 1)[0],
                                                                True)]


_LEAVE_ARMS = {"task": "alt5_on_task", "deadline": "alt5_on_deadline", "blank": "alt5_on_blank",
               "alt-s-task": "alts_on_task"}


@pytest.mark.parametrize("arm", list(_LEAVE_ARMS))
async def test_tc_6837_alt_keys_leave_other_lines(tmp_path, monkeypatch, arm):
    """TC-6837 (LLR-5845.5): `alt+5` / `alt+s` on a line the helper returns unchanged — a task
    line, the deadline line, a blank line — leave the text and the cursor as they are and insert
    no character (`5`, `s`). NC: the key's character inserted — `  - Mockups` gains a `5`."""
    case = ex("keys_on_line", _LEAVE_ARMS[arm])
    assert case["unchanged"]
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _one_line(pilot, app, case["before"])
        f = field(app)
        cur = f.cursor_location
        await post_key(pilot, case["key"], _char(case["key"]))
        await idle(pilot)
        assert f.text == case["before"]
        assert f.cursor_location == cur


@pytest.mark.parametrize("arm", ["letters", "tab"])
async def test_tc_6838_the_seat_is_held(tmp_path, monkeypatch, arm):
    """TC-6838 (LLR-5845.6): while the Plan is open no action of the seat but `quit` runs for a
    key pressed — typing `qayu4?;BjkhlE` puts exactly those characters in the field, and the
    view mode, the selection, the focus, the undo stack and the screens below the Plan are
    unchanged; `tab` changes nothing. NC: the Plan left out of `check_action`'s holders — `j`
    moves the hidden board's selection."""
    typed = "qayu4?;BjkhlE"
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        state = (app.view_mode, app.selected_task_id, app.focused_project_id,
                 len(app._undo_stack), [type(s).__name__ for s in app.screen_stack])
        if arm == "letters":
            await type_keys(pilot, typed)
            await idle(pilot)
            assert field(app).text == typed
        else:
            await put(pilot, app, "Diseño")
            await press(pilot, "tab")
            await idle(pilot)
            assert field(app).text == "Diseño"
            assert app.focused is field(app)
        assert (app.view_mode, app.selected_task_id, app.focused_project_id,
                len(app._undo_stack), [type(s).__name__ for s in app.screen_stack]) == state


# =========================================================================== #
# HLR-5846 — hostile text in the field (TC-6840..TC-6843)
# =========================================================================== #
@pytest.mark.parametrize("arm", ["at-cap", "past-cap-typed", "paste-past-cap"])
async def test_tc_6840_the_text_cap(tmp_path, monkeypatch, arm):
    """TC-6840 (LLR-5846.1): a 19,999-character text plus a typed `x` → accepted (20,000); then a
    typed `y` → refused, the notice `copy_examples.text_cap` once, the text unchanged; a
    25,000-character paste into an empty field → refused, the field empty. NC: the paste cut
    at the cap."""
    from textual import events
    cap = ex("constants", "text_max")
    want = plan_note(ex("copy_examples", "text_cap"))
    assert fill(ex("copy", "text_cap")) == want[0]
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        f = field(app)
        if arm == "paste-past-cap":
            before = len(app._notifications)
            app.post_message(events.Paste("z" * 25_000))
            await idle(pilot)
            assert f.text == ""
            assert notes_since(app, before).count(want) == 1
            return
        await put(pilot, app, "a" * (cap - 1))
        await press(pilot, "end", "x")
        assert len(f.text) == cap and f.text.endswith("x")
        if arm == "past-cap-typed":
            before = len(app._notifications)
            await press(pilot, "y")
            await idle(pilot)
            assert len(f.text) == cap and "y" not in f.text
            assert notes_since(app, before).count(want) == 1


@pytest.mark.parametrize("arm", ["mixed", "only-controls", "tab"])
async def test_tc_6841_paste_is_cleaned(tmp_path, monkeypatch, arm):
    """TC-6841 (LLR-5846.2): a paste (posted as the terminal's parser does) is inserted with
    `\\r\\n` and `\\r` read as `\\n` and every other control removed by the shipped
    `models.strip_controls` (tab and newline kept) — `paste.<case>.raw` → `paste.<case>.clean`.
    NC: the paste inserted raw — the text holds `\\x07`."""
    from textual import events
    case = ex("paste", {"mixed": "mixed", "only-controls": "only_controls",
                        "tab": "tab_kept"}[arm])
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        app.post_message(events.Paste(case["raw"]))
        await idle(pilot)
        assert field(app).text == case["clean"]


def _hostile_boards() -> tuple[dict, dict]:
    """A board named `[b]Dev[/b]` holding Portal Globex and a project named `[on red]Acme`
    with a stage not done; the round's other boards."""
    boards = {n: round_projects(n) for n in KEYS}
    boards[OPEN] = [p for p in boards[OPEN] if p["id"] == PROJECT_ID] + [{
        "id": "p-red", "name": "[on red]Acme", "colour": "pink", "cards": [],
        "stages": [{"id": "r1", "name": "Diseño", "start": "2026-11-02", "end": "2026-11-13",
                    "state": "done", "closed": "2026-11-13"},
                   {"id": "r2", "name": "Desarrollo", "start": "2026-12-21",
                    "end": "2027-01-15", "state": "planned", "closed": None}]}]
    return boards, {OPEN: "[b]Dev[/b]"}


@pytest.mark.parametrize("arm", ["markup", "wide", "census", "newline-and-tab"])
async def test_tc_6842_text_is_painted_literally(tmp_path, monkeypatch, arm):
    """TC-6842 (LLR-5846.3, E3-P2-12): steps named `[LINK=http://e]x`, `:smile: [b]y[/b]` and
    `x\\\\\\`, a board named `[b]Dev[/b]` and a project named `[on red]Acme` → the screen stays up
    and each string is painted as typed in the read-back, the WHERE rows and the board rows; a
    step named `日本語 🚀 Diseño` → every row exactly the width; a project named
    `plain_line.stored` with a finished `Diseño` on another board and a solo stage on the open
    board → its WHERE detail and its slot row read `plain_line.painted` / `plain_line.slot_label`
    on one row each; the markup census finds every Plan sink markup-inert with no new exemption.
    NC: the read-back built with `Text.from_markup`."""
    PlanView = pv("PlanView")
    g = Geo("196x62")
    if arm == "census":
        import test_markup_census as census
        sources = census._sources()
        assert "plan_view.py" in sources, sorted(sources)
        sites = [x for x in census.census({"plan_view.py": sources["plan_view.py"]})
                 if not x["safe"]]
        assert sites == [], census._report(sites)
        assert not [k for k in census.EXEMPT if k[0] == "plan_view.py"]
        return
    freeze(monkeypatch)
    names, boards = None, None
    if arm == "markup":
        boards, names = _hostile_boards()
        steps = ["[LINK=http://e]x", ":smile: [b]y[/b]", "x\\\\\\"]
        text = "\n".join(steps)
    elif arm == "wide":
        steps = ["日本語 🚀 Diseño"]
        text = TEXT + "\n" + steps[0]
    else:
        pl = ex("plain_line")
        boards = {n: round_projects(n) for n in KEYS}
        boards[OPEN] = boards[OPEN] + [{
            "id": "p-nl", "name": pl["stored"], "colour": "lime", "cards": [],
            "stages": [{"id": "n1", "name": "QA", "start": "2027-01-11", "end": "2027-01-15",
                        "state": "planned", "closed": None, "solo": True}]}]
        boards["Comercial"] = boards["Comercial"] + [{
            "id": "c-nl", "name": pl["stored"], "colour": "lime", "cards": [],
            "stages": [{"id": "m1", "name": "Diseño", "start": "2026-11-02",
                        "end": "2026-11-13", "state": "done", "closed": "2026-11-13"}]}]
        text = "Diseño"
    built = build(tmp_path / "round", boards=boards, names=names)
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, text, 1)
        assert isinstance(app.screen, PlanView)
        if arm == "markup":
            for k, name in enumerate(steps, 1):
                await cursor_to(pilot, app, k)
                assert lines(app)[foot_rows(app)[0]].startswith(f" ▸ {name} · "), name  # E4-P23-1: the margin of the approved A (v_plan_a.py)
            foot = _foot(app)
            where = _section(foot, ex("copy", "rule_where"))
            assert [r.strip()[:len(n)] for r, n in zip(where, steps)] == steps, where
            assert any("[b]Dev[/b]'s other projects" in r for r in foot)
            assert any(r.strip().startswith("▾ [on red]Acme") for r in foot)
            assert "[b]Dev[/b]" in lines(app)[0]
        elif arm == "wide":
            cells = grid(app)
            assert all(len(r) == g.W for r in cells)
            row = cells[bar_row(app, 10)]
            assert steps[0] in text_of(row, 0, g.field)
            assert g.chip_of(row).strip().endswith("d")
            assert g.end_of(row).strip() != ""
            for r in scn("typed")["rows"]:
                assert g.end_of(cells[bar_row(app, r["line"])]).strip() == r["end_chip"]
        else:
            pl = ex("plain_line")
            foot = _foot(app)
            assert sum(pl["painted"] in r for r in _section(foot, ex("copy", "rule_where"))) == 1
            assert any(r.strip().startswith(f"! {pl['slot_label']}") for r in foot), foot
            assert not any(r.strip() in ("X", "X Y", "Y") for r in foot)


@pytest.mark.parametrize("arm,word", [("max", "by 9999-12-30"), ("min", "by 0001-01-02")],
                         ids=["max", "min"])
async def test_tc_6843_dates_at_the_calendar_ends(tmp_path, monkeypatch, arm, word):
    """TC-6843 (LLR-5846.4, R-E3-B8-7): `Diseño 3\\n<by …>` at the calendar's ends (each read by
    P1 as a deadline or a problem) → the Plan paints, no `OverflowError` reaches the app. NC: the
    two-day margin added unclamped."""
    PlanView = pv("PlanView")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, f"Diseño 3\n{word}", 2)
        assert isinstance(app.screen, PlanView)
        rows = lines(app)
        assert scn("typed")["header_left"] in rows[0]
        assert rows[foot_rows(app)[0]].startswith(" ▸ ")  # E4-P23-1: the margin of the approved A (v_plan_a.py)
        assert status_text(app) == ""
        assert app.return_code is None


@pytest.mark.parametrize("edge", ["max", "min"])
async def test_tc_6843_a_solo_slot_at_the_calendar_ends(tmp_path, monkeypatch, edge):
    """TC-6843 (LLR-5846.4; E5, R-E4-B8-26's mutant gap): a solo slot of another project that
    reaches the calendar's end on the Plan of `Diseño 3`. `max`: a slot to `date.max` in the
    reading (P1's `busy_solo` stood in to return it: P1 holds no slot past 20 years from
    TODAY, R-E3-B8-7, so the clamp is the guard behind P1's) → the Plan paints, its status line
    stays empty, nothing reaches the app. `min` (partial: P1's schedule is not built for a slot
    from `date.min`, which its guard never yields): the Plan's own reading with a slot from
    `date.min` given to `plan_axis` → an axis that starts inside the calendar. NC: the two-day
    margin unclamped → `date.max + 2 days` / `date.min − 1 day` raise `OverflowError`: RED."""
    PlanView = pv("PlanView")
    near = TODAY + timedelta(days=3)
    slot = (near, date.max, "Eterno · QA") if edge == "max" else (date.min, near, "Eterno · QA")
    if edge == "max":
        real = p1("busy_solo")

        def busy_solo(*a, **kw):
            return tuple(sorted(tuple(real(*a, **kw)) + (slot,)))
        patch_engine(monkeypatch, "busy_solo", busy_solo)
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, "Diseño 3", 1)
        assert isinstance(app.screen, PlanView)
        assert status_text(app) == ""
        reading = plan_screen(app).reading
        if edge == "max":
            assert slot in tuple(reading.slots)
        else:
            g = Geo("196x62")
            ax = pv("plan_axis")(reading, g.gantt, TODAY, slots=(slot,))
            assert date.min < ax.start <= TODAY, ax.start
        assert scn("typed")["header_left"] in lines(app)[0]
        assert status_text(app) == ""
        assert app.return_code is None


# =========================================================================== #
# HLR-5847 — the draft waits for the session (TC-6844..TC-6846)
# =========================================================================== #
@pytest.mark.parametrize("arm", ["each-key-before-the-idle", "a-failed-preview", "esc-then-p"])
async def test_tc_6844_the_draft_is_held(tmp_path, monkeypatch, arm):
    """TC-6844 (LLR-5847.1, R-E3-B8-9): typing `scenarios.typed.text` → after each key, before
    the idle, the draft's `text` equals the field's text; with the preview raising the draft
    still equals the text; `esc` → the kanban with `Accesos a SAP` selected, the view mode, the
    focus and the board file's bytes unchanged, and `p` reopens with that text. NC: the draft
    held only on `esc`."""
    app, built = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        f = field(app)
        if arm == "each-key-before-the-idle":
            for ch in TEXT:
                await pilot.press("enter" if ch == "\n" else ch)
                d = draft_of(app)
                assert (d["text"], d["project"]) == (f.text, PROJECT), ch
            assert f.text == TEXT
        elif arm == "a-failed-preview":
            def boom(*_a, **_k):
                raise ZeroDivisionError("division by zero")
            patch_engine(monkeypatch, "schedule", boom)
            await press(pilot, "Q")
            await idle(pilot)
            assert status_text(app) == ex("copy_examples", "preview_failed_zero")
            assert draft_of(app)["text"] == f.text == "Q"
        else:
            await put(pilot, app, TEXT)
            board_bytes = built["open"].read_bytes()
            await press(pilot, "escape")
            assert len(app.screen_stack) == 1 and app.view_mode == "kanban"
            assert app.selected_task_id == SAP_CARD
            assert app.focused_project_id is None
            assert built["open"].read_bytes() == board_bytes
            await press(pilot, "p")
            await settle(pilot)
            assert field(app).text == TEXT


@pytest.mark.parametrize("arm", ["same-project", "other-project"])
async def test_tc_6845_p_restores_the_draft(tmp_path, monkeypatch, arm):
    """TC-6845 (LLR-5847.2): after TC-6844, `p` → the field holds `scenarios.typed.text`, the
    cursor at (`draft_cursor.row`, `draft_cursor.column`); another project (`Mudanza de oficina`
    after a board switch) → empty. NC: the draft of the last project opened loaded."""
    cur = ex("draft_cursor")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        await cursor_to(pilot, app, 1)
        await press(pilot, "escape")
        if arm == "same-project":
            await press(pilot, "p")
            await idle(pilot)
            f = field(app)
            assert f.text == TEXT
            assert f.cursor_location == (cur["row"], cur["column"])
        else:
            app.switch_board(KEYS["Operación"])
            await settle(pilot, 3)
            await open_plan(pilot, app, card_of("Cotizar camión"))
            assert field(app).text == ""
            assert ex("scenarios", "default", "header_left") in lines(app)[0]


@pytest.mark.parametrize("spelling", ["relative", "case"])
async def test_tc_e5_b8_4_the_draft_by_the_board_key(tmp_path, monkeypatch, spelling):
    """TC-E5-B8-4 (LLR-5847.3, E5-B8-4): Desarrollo opened by `taskboard --open` with a typed
    path — relative to the working folder, or (windows-latest) with its letters' case changed
    — the scenario typed in the Plan of Portal Globex, `esc`, a switch to Comercial and back
    (the board now held at the registry's spelling), `p` → the field holds the typed text;
    the drafts hold one entry, keyed by the board's `boards._key`, and the quit question names
    Portal Globex once. Why: the draft is the owner's typing for the session; a second spelling
    of the same file must not hide it while the quit question keeps naming it. NC: key the
    draft by `str(board.path)` (the E4 tree) → the field is empty after the switch back: RED."""
    if spelling == "case" and os.name != "nt":
        pytest.skip("a case-changed path names another file on POSIX (runs on windows-latest)")
    from taskboard import __main__ as cli
    from taskboard.boards import _key
    freeze(monkeypatch)
    built = build(tmp_path / "round")
    if spelling == "relative":
        monkeypatch.chdir(built["root"])
        typed = os.path.relpath(built["open"], built["root"])
    else:
        typed = str(built["open"]).swapcase()
    monkeypatch.setattr(cli, "registry_path", lambda: built["reg_path"])
    app = cli.open_app(None, unlisted=typed)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        assert app.board_id == KEYS[OPEN]
        assert str(app.board.path) == str(Path(typed))
        await _open(pilot, app, TEXT)
        await press(pilot, "escape")
        app.switch_board(KEYS["Comercial"])
        await settle(pilot, 3)
        app.switch_board(KEYS[OPEN])
        await settle(pilot, 3)
        assert str(app.board.path) != str(Path(typed))     # the registry's spelling now
        await open_plan(pilot, app, SAP_CARD)
        assert field(app).text == TEXT
        await press(pilot, "escape")
        assert list(app.plan_drafts) == [(_key(built["open"]), PROJECT_ID)]
        assert app.waiting_drafts() == [PROJECT]


@pytest.mark.parametrize("arm", ["per-board", "never-written", "project-name"])
async def test_tc_6846_drafts_per_board_never_written(tmp_path, monkeypatch, arm):
    """TC-6846 (LLR-5847.3): two boards each with a project id `p-globex`, a draft typed on each →
    each reopens with its own, each entry keyed `(str(app.board.path), project_id)` holds its
    board's project name; after quitting, no file under the home folder or the boards' folders
    holds a draft line (byte search for `Revisión con Globex`). NC: drafts keyed by project id
    only."""
    globex = next(p for p in round_projects(OPEN) if p["id"] == PROJECT_ID)
    twin = dict(globex, name="Globex Norte", cards=["Accesos norte"])
    boards = {n: round_projects(n) for n in KEYS}
    boards["Comercial"] = boards["Comercial"] + [twin]
    freeze(monkeypatch)
    built = build(tmp_path / "round", boards=boards)
    app = make_app(built)
    needle = "Revisión con Globex"
    assert needle in TEXT
    home_before = home_bytes()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        await press(pilot, "escape")
        app.switch_board(KEYS["Comercial"])
        await settle(pilot, 3)
        await open_plan(pilot, app, "p-globex-t0")
        assert field(app).text == "", "the other board's p-globex has no draft yet"
        await put(pilot, app, "Norte 3")
        await press(pilot, "escape")
        drafts = dict(app.plan_drafts)
        app.switch_board(KEYS[OPEN])
        await settle(pilot, 3)
        await open_plan(pilot, app, SAP_CARD)
        if arm == "per-board":
            assert field(app).text == TEXT
            await press(pilot, "escape")
            app.switch_board(KEYS["Comercial"])
            await settle(pilot, 3)
            await open_plan(pilot, app, "p-globex-t0")
            assert field(app).text == "Norte 3"
        elif arm == "project-name":
            from taskboard.boards import _key           # the registry key (E5-B8-4)
            keys = {(_key(built["paths"][OPEN]), PROJECT_ID): PROJECT,
                    (_key(built["paths"]["Comercial"]), PROJECT_ID): twin["name"]}
            assert {k: v["project"] for k, v in drafts.items()} == keys, drafts
        await press(pilot, "escape")
    if arm == "never-written":                       # the app has quit (run_test's exit)
        assert tree_holds(Path.home(), needle) == []
        assert tree_holds(built["root"], needle) == []
        changed = {k for k, v in home_bytes().items() if home_before.get(k) != v}
        for k in changed:
            assert needle.encode() not in Path(k).read_bytes(), k


# =========================================================================== #
# HLR-5852 — the colour budget on the Plan (TC-6864, TC-6865)
# =========================================================================== #
ACCENT = HEX["accent"].lower()


def _accent_cells(app) -> list[tuple[int, int, str]]:
    out = []
    for y, row in enumerate(grid(app)):
        for x, (ch, st) in enumerate(row):
            if ACCENT in (fg(st), bg(st)):
                out.append((y, x, ch))
    return out


@pytest.mark.parametrize("arm", ["typed", "deadline", "late", "empty"])
async def test_tc_6864_accent_only_on_focus_roles(tmp_path, monkeypatch, arm):
    """TC-6864 (LLR-5852.1, HLR-201): every accent-painted cell of the Plan at 196×62 lies on a
    focus role of `accent_roles` — the ruler's today label and today marks, the field's today
    rule (`╎` on the today column), the read-back's `▸`, the field's own cursor and focus — and
    the census sees at least one (non-vacuity). NC: the hint row painted in the accent."""
    g = Geo("196x62")
    s = scn(arm) if arm != "empty" else None
    which = "deadline" if arm == "deadline" else ("empty" if arm == "empty" else None)
    tc = axis("196x62", which).cell(TODAY)
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, s["text"] if s else None, s["cursor_line"] if s else None)
        f = field(app).region
        rows = lines(app)
        label = ex("ruler_label")
        lab_at = rows[2].find(label)
        today_num = str(TODAY.day)
        cells = _accent_cells(app)
        assert cells, "the census sees the accent"
        foot0 = foot_rows(app)[0] if s else None
        bad = []
        for y, x, ch in cells:
            in_field = f.x <= x < f.x + f.width and f.y <= y < f.y + f.height
            col = x - g.gantt_at
            if in_field:
                continue
            if y == 2 and (lab_at <= x < lab_at + len(label)
                           or (ch.isdigit() and abs(col - tc) <= len(today_num))):
                continue
            if y == 3 and abs(col - tc) <= len(today_num):
                continue
            if ch == views.RULE and col == tc:
                continue
            if y == foot0 and ch == "▸" and x == 1:  # E4-P23-1: the margin of the approved A (v_plan_a.py)
                continue
            bad.append((y, x, ch))
        assert bad == [], bad


@pytest.mark.parametrize("arm", ["typed", "late"])
async def test_tc_6865_each_mark_in_its_tone(tmp_path, monkeypatch, arm):
    """TC-6865 (LLR-5852.2): at 196×62 the painted style of each mark of `scenarios.typed` and
    `scenarios.late` equals its `tones` entry's hex (and bold where pinned): the title, the typed
    and estimated bars (the project's hue), the wait run `┄` (`soon`), the solo `!` (`hd`,
    bold), the task run (`dim`), the deadline `▼`/`┊`/chip (`over` when short), the chips, the end
    chips, the read-back's `▸`, the ruler's today label, the verdict, the sources, the header's
    `▲` segment, and the cursor line's bar area on `cursor_line_bg`. NC: `┄` in the project's
    hue."""
    g = Geo("196x62")
    s = scn(arm)
    tones = ex("tones")
    ax = axis("196x62")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"])
        cells = grid(app)
        rows = [text_of(r) for r in cells]

        def tone_at(y, x, key, *, check_bold=False):
            ch, st = cells[y][x]
            t = tones[key]
            want = (t["hex"] or HUE).lower()
            assert fg(st) == want, (key, y, x, ch, fg(st), want)
            if check_bold:
                assert bold(st) == t["bold"], (key, ch)

        head = rows[0]
        tone_at(0, head.index("◆"), "title", check_bold=True)
        if arm == "late":
            tone_at(0, head.index("▲"), "header_short", check_bold=True)
        for r in s["rows"]:
            y = bar_row(app, r["line"])
            first, last, _gl = bar_span(g.gantt_of(cells[y]))
            fill_x = g.gantt_at + first + 1
            tone_at(y, fill_x, "estimated_bar" if r["estimated"] else "typed_bar")
            chip = g.chip_of(cells[y])
            x0 = g.chip_at + chip.index(r["chip"])
            if r["estimated"]:
                tone_at(y, x0, "chip_tilde")
                tone_at(y, x0 + 1, "chip_estimated_days")
            else:
                tone_at(y, x0, "chip_typed", check_bold=True)
            if r["solo"]:
                tone_at(y, g.chip_at + chip.rindex("!"), "solo_mark", check_bold=True)
            end = g.end_of(cells[y])
            tone_at(y, g.end_at + end.index(r["end_chip"]), "end_chip")
            if r["wait"]:
                tone_at(y, g.gantt_at + ax.cell(day(r["would_start"])), "wait_run")
            for t in r["task_lines"]:
                ty = bar_row(app, t)
                tone_at(ty, g.gantt_at + text_of(g.gantt_of(cells[ty])).index("╶"), "task_run")
        if arm == "late":
            y = bar_row(app, s["deadline_line"])
            dax = axis("196x62", "deadline")
            tone_at(y, g.gantt_at + dax.cell(day(s["deadline"])), "deadline_short",
                    check_bold=True)
        fy = foot_rows(app)[0]
        tone_at(fy, rows[fy].index("▸"), "readback_marker")
        tone_at(2, rows[2].index(ex("ruler_label")), "ruler_today_label")
        foot = foot_rows(app)
        i = index_of([rows[k] for k in foot], _rule(s["plan_rule"]))
        vy = foot[i + 1]
        if arm == "typed":
            tone_at(vy, len(rows[vy]) - len(rows[vy].lstrip()), "verdict_plain")
        else:
            tone_at(vy, rows[vy].index("▲"), "verdict_short")
        w0 = s["where"][0]
        # E4-P23-3: the rule's words are `copy.rule_where`; only `scenarios.typed` repeats them
        wy = foot[index_of([rows[k] for k in foot], _rule(ex("copy", "rule_where"))) + 1]
        tone_at(wy, rows[wy].index(w0["source"]), "source")
        cy = bar_row(app, s["cursor_line"])
        for x in range(g.chip_at, g.chip_at + g.chip):
            assert bg(cells[cy][x][1]) == ex("cursor_line_bg").lower(), x
        other = bar_row(app, 1 if s["cursor_line"] != 1 else 2)
        assert bg(cells[other][g.chip_at][1]) != ex("cursor_line_bg").lower()


# =========================================================================== #
# The acceptance tests (black-box, through keys): AT-5840..AT-5847, AT-5852
# =========================================================================== #
async def test_at_5840_p_opens_the_plan_and_refuses(tmp_path, monkeypatch):
    """AT-5840 (HLR-5840, LLR-5840.1-.7): kanban, `Accesos a SAP` selected, `p` → the Plan for
    Portal Globex, empty, focused; `esc`; `3`, `p` → `copy.refuse_not_kanban`; `4`, `Pruebas de
    carga`, `p` → `copy_examples.refuse_has_stages`; an Inbox card, `p` →
    `copy.refuse_no_project`; `#` lens, `p` → `copy.refuse_lens_plan`; the `?` help pins
    `p Plan`; a board with no project → the hint names `Q`."""
    PlanView = pv("PlanView")
    freeze(monkeypatch)
    boards = {n: round_projects(n) for n in KEYS}
    boards[OPEN] = [dict(p, tags=["acme"]) if p["id"] == "p-portal" else p
                    for p in boards[OPEN]]
    extra = {OPEN: [{"title": "Nota suelta", "project_id": None, "id": "inbox-1"}]}
    built = build(tmp_path / "round", boards=boards, extra=extra)
    app = make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        await open_plan(pilot, app, SAP_CARD)
        assert ex("scenarios", "typed", "header_left") in lines(app)[0]
        assert field(app).text == "" and app.focused is field(app)
        await press(pilot, "escape")
        for keys, tid, want in (("3", SAP_CARD, ex("copy", "refuse_not_kanban")),
                                ("4", STAGED_CARD, ex("copy_examples", "refuse_has_stages")),
                                ("4", "inbox-1", ex("copy", "refuse_no_project"))):
            await select(pilot, app, tid)
            await press(pilot, keys)
            before = len(app._notifications)
            await press(pilot, "p")
            assert notes_since(app, before).count(plan_note(want)) == 1, want
            assert not any(isinstance(s, PlanView) for s in app.screen_stack)
            await press(pilot, "4")
        await _pick_lens(pilot, app, "acme")
        assert app.lens_tag == "acme"
        before = len(app._notifications)
        await press(pilot, "p")
        assert notes_since(app, before).count(
            plan_note(ex("copy", "refuse_lens_plan"), "# acme")) == 1
        await press(pilot, "escape")
        await press(pilot, "question_mark")
        painted = "\n".join(lines(app))
        assert "p Plan" in painted and "p New proj" not in painted
    empty = models.Board([], [], tmp_path / "none.json")
    hint = views.render_swimlanes(empty, False, None, TODAY, 118)
    plain = getattr(hint, "plain", None) or "\n".join(str(x) for x in hint)
    assert ex("views_hints", "after").strip() in plain


async def test_at_5841_the_frame_at_three_sizes(tmp_path, monkeypatch):
    """AT-5841 (HLR-5841, LLR-5841.1-.8): `scenarios.typed.text` at 196×62, 194×29 and 80×24
    (the terminal resized under the open Plan) → the row order, the widths (`layout`), the field
    heights, the axis (`axis`), the ruler label, the bottom rows (the clock row through `_tick`,
    P0's status row, the key line); 40 lines at 194×29 scrolled → each row's bar is its line's;
    every painted glyph one cell; 60×16 and 40×12 paint."""
    from plan_view_fixture import replace_text
    PlanView = pv("PlanView")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT)
        for size in SIZE_IDS + list(SMALL):
            await pilot.resize_terminal(*_size(size))
            await idle(pilot)
            g = Geo(size)
            cells = grid(app)
            rows = [text_of(r) for r in cells]
            assert isinstance(app.screen, PlanView), size
            assert any(r.strip() == ex("key_line", size) for r in rows), size
            assert field(app).region.width == g.field, size
            if size in SIZES:
                assert field(app).region.height == g.lay["field_rows_9_lines"], size
                assert ex("ruler_label") in rows[2]
                assert text_of(cells[3], g.gantt_at, g.gantt_at + g.gantt) == \
                    shipped_ruler(axis(size))[1], size
                for r in scn("typed")["rows"]:
                    row = cells[bar_row(app, r["line"])]
                    assert g.end_of(row).strip() == r["end_chip"], (size, r["name"])
                app._tick()
                await settle(pilot)
                assert NOW_TEXT() in lines(app)[-3]
                for ch in {c for row in cells for c, _s in row if c and ord(c) > 127}:
                    assert cell_len(ch) == 1 or ch in TEXT, (size, ch)
        await pilot.resize_terminal(194, 29)
        await replace_text(pilot, app, ex("scroll", "text"))
        f = field(app)
        assert int(f.scroll_y) > 0
        g = Geo("194x29")
        cells = grid(app)
        for r in range(f.region.height):
            want = ex("scroll", "end_chips").get(str(int(f.scroll_y) + r + 1))
            if want:
                assert g.end_of(cells[f.region.y + r]).strip() == want


def NOW_TEXT() -> str:
    from plan_view_fixture import Clock
    return Clock.now.strftime("%H:%M:%S")


async def test_at_5842_the_bars_live(tmp_path, monkeypatch):
    """AT-5842 (HLR-5842, LLR-5842.1-.10): the round's text, then line 10 key by key with
    pauses → after each idle the row follows (`scenarios.live`), and in a burst one preview
    runs; the `deadline` and `late` rows (chips, `▼`, the wait run); the date change re-reads.
    (The stage gantt's byte-identity and the cost are TC-6820 and TC-6819.)"""
    from plan_view_fixture import replace_text
    pv("PlanView")
    g = Geo("196x62")
    live = ex("scenarios", "live")
    clock = freeze(monkeypatch)
    app = make_app(build(tmp_path / "round"))
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT + "\n")
        for k, entry in enumerate(live):
            await type_keys(pilot, ex("scenarios", "burst", "keys")[k])
            await idle(pilot)
            assert g.chip_of(grid(app)[bar_row(app, 10)]).strip() == entry["chip"], entry
        readings = spy_engine(monkeypatch, "read_plan")
        await replace_text(pilot, app, TEXT + "\n")
        readings.clear()
        _timers, live_t = await _run_burst_deterministic(
            pilot, app.screen, ex("scenarios", "burst", "keys"), monkeypatch
        )
        assert readings == [], "no reading before the idle"
        live_t.cb()
        await settle(pilot)
        assert len(readings) == ex("scenarios", "burst", "recomputes")
        d = scn("deadline")
        await replace_text(pilot, app, d["text"])
        row = grid(app)[bar_row(app, d["deadline_line"])]
        assert text_of(g.gantt_of(row))[axis("196x62", "deadline").cell(day(d["deadline"]))] \
            == "▼"
        late = scn("late")
        await replace_text(pilot, app, late["text"])
        qa = row_named(late, "QA")
        row = grid(app)[bar_row(app, qa["line"])]
        assert "┄" in text_of(g.gantt_of(row)) and g.chip_of(row).strip() == qa["chip"]
        await replace_text(pilot, app, TEXT)
        new = day(ex("date_change", "today"))
        clock.today, clock.now = new, datetime(new.year, new.month, new.day, 0, 0, 1)
        app._tick()
        await idle(pilot)
        assert ex("date_change", "ruler_label") in lines(app)[2]
        assert lines(app)[0].rstrip().endswith(ex("date_change", "header_right"))


async def test_at_5843_the_words(tmp_path, monkeypatch):
    """AT-5843 (HLR-5843, LLR-5843.1-.6): the header (left and three right forms), the
    read-back on line kinds, the PLAN verdicts, the wait row named by `Row.behind`, a failing
    preview on the status line."""
    from plan_view_fixture import replace_text
    pv("PlanView")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        for name in ("typed", "deadline", "late", "sizekey"):
            s = scn(name)
            await replace_text(pilot, app, s["text"])
            await cursor_to(pilot, app, s["cursor_line"])
            rows = lines(app)
            assert s["header_left"] in rows[0]
            assert rows[0].rstrip().endswith(s["header_right"]), name
            assert rows[foot_rows(app)[0]].rstrip() == " ▸ " + s["readback"], name  # E4-P23-1: the margin of the approved A (v_plan_a.py)
            foot = _foot(app)
            i = index_of(foot, _rule(s["plan_rule"]))
            assert [foot[i + 1].strip(), foot[i + 2].strip()] == s["verdict"], name
            assert [r.strip() for r in foot[i + 3:i + 3 + len(s["waits"])]] == s["waits"]

        def boom(*_a, **_k):
            raise ZeroDivisionError("division by zero")
        patch_engine(monkeypatch, "schedule", boom)
        await press(pilot, "end", "x")
        await idle(pilot)
        assert status_text(app) == ex("copy_examples", "preview_failed_zero")


async def test_at_5844_the_foot(tmp_path, monkeypatch):
    """AT-5844 (HLR-5844, LLR-5844.1-.8): the foot on a registry with one unreadable board and
    a FIFO (two unreadable: `copy_examples.unreadable_two`) — the WHERE rows and the unreadable
    row, the solo slot, the board rows, the overflow at 194×29 and 80×24, the empty Plan's seven
    cues; each other board read once, quietly; nothing read or written while typing."""
    from plan_view_fixture import replace_text
    pv("PlanView")
    freeze(monkeypatch)
    root = tmp_path / "round"
    locked = root / "boards" / "locked" / "board.json"
    write_board(locked, [])
    more = [("locked", "Bloqueado", "sky", locked)]
    blocked = []
    if hasattr(os, "mkfifo"):
        fifo = root / "boards" / "fifo" / "board.json"
        fifo.parent.mkdir(parents=True)        # the FIFO itself is made after the start
        more.append(("fifo", "Tubería", "sky", fifo))
        blocked.append(fifo)
    built = build(root, more=more)
    spy = FileSpy(monkeypatch, [root])     # the FIFO is blocked once made (E4-P23-4)
    _blocked_reader(monkeypatch, [locked])
    app = make_app(built)
    s = scn("typed")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await boot(pilot, app)
        for f in blocked:
            os.mkfifo(f)        # E4-P23-4 (R-E4-B8-17): after the home's start-up peek (B8-3)
        spy.blocked = {f.resolve() for f in blocked}
        await select(pilot, app, SAP_CARD)
        spy.clear()
        await press(pilot, "p")
        await idle(pilot)
        for name in KEYS:
            if name != OPEN:
                path = built["paths"][name].resolve()
                assert len([e for e in spy.of("read", plan_only=True)
                            if e["path"] == path]) == 1, name
        await replace_text(pilot, app, s["text"])
        await cursor_to(pilot, app, s["cursor_line"])
        foot = _foot(app)
        where = _section(foot, s["rule_where"])
        want_last = (ex("copy_examples", "unreadable_two") if blocked
                     else ex("copy", "unreadable_one"))
        assert where[-1].strip() == want_last
        assert any(r.strip().startswith(s["busy_rows"][0]["label"]) for r in foot)
        board = _section(foot, s["rule_board"])
        assert [r.strip()[:len(b["label"])] for r, b in zip(board, s["board_rows"])] == \
            [b["label"] for b in s["board_rows"]]
        spy.clear()
        await type_keys(pilot, " x")
        await idle(pilot)
        assert spy.of("read", plan_only=True) == [] and spy.of("write") == []
        for size in ("194x29", "80x24"):
            await pilot.resize_terminal(*_size(size))
            await idle(pilot)
            assert "more rows" in _foot(app)[-1], size
        await pilot.resize_terminal(196, 62)
        await replace_text(pilot, app, "")
        foot = _foot(app)
        assert foot[0].strip().startswith(_rule(ex("copy", "rule_how")))
        assert len([r for r in foot if r.strip()]) == 1 + len(ex("copy", "cues"))


async def test_at_5845_the_keys_as_the_terminals_send_them(tmp_path, monkeypatch):
    """AT-5845 (HLR-5845, LLR-5845.1-.7): `alt+5` on Capacitación (shot `sizekey`), `alt+3` on
    `Desarrollo 3w` and `QA 2W`, `alt+0` on `Fase 2 5d`, `alt+s` on the seven shapes, the keys on
    a task, a deadline and a blank line — each posted as Windows Terminal sends it; letters and
    `~` typed are text; the key line at the three sizes; the delivery table."""
    from plan_view_fixture import replace_text
    pv("PlanView")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, TEXT, 8)
        await post_key(pilot, "alt+5", "5")
        assert field(app).text == scn("sizekey")["text"]
        for case in ex("keys_on_line").values():
            await replace_text(pilot, app, case["before"])
            await cursor_to(pilot, app, 1, len(case["before"]))
            await post_key(pilot, case["key"], _char(case["key"]))
            assert field(app).text == case["after"], case
        await replace_text(pilot, app, "")
        await type_keys(pilot, "Fase 2 ~")
        assert field(app).text == "Fase 2 ~"
        for size in SIZE_IDS:
            await pilot.resize_terminal(*_size(size))
            await settle(pilot)
            assert lines(app)[-1].strip() == ex("key_line", size)
    import taskboard.modals  # noqa: F401  (the shipped unshadowing, LLR-4203.16)
    from textual._xterm_parser import XTermParser
    for key, forms in ex("key_delivery").items():
        for form, (seq, want) in forms.items():
            parser = XTermParser()
            raw = seq.encode().decode("unicode_escape")
            got = [e.key for e in parser.feed(raw) if hasattr(e, "key")]
            got += [e.key for e in parser.feed("") if hasattr(e, "key")]
            assert got == want, (key, form, got)


async def test_at_5846_hostile_text(tmp_path, monkeypatch):
    """AT-5846 (HLR-5846, LLR-5846.1-.4): the cap (typed and pasted), the cleaned paste, markup
    and wide payloads painted literally, the calendar-end dates."""
    from textual import events

    from plan_view_fixture import replace_text
    PlanView = pv("PlanView")
    cap = ex("constants", "text_max")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        app.post_message(events.Paste("z" * (cap + 1)))
        await idle(pilot)
        assert field(app).text == ""
        app.post_message(events.Paste(ex("paste", "mixed", "raw")))
        await idle(pilot)
        assert field(app).text == ex("paste", "mixed", "clean")
        for name in ("[LINK=http://e]x", ":smile: [b]y[/b]", "日本語 🚀 Diseño"):
            await replace_text(pilot, app, name)
            assert lines(app)[foot_rows(app)[0]].startswith(f" ▸ {name} · ")  # E4-P23-1: the margin of the approved A (v_plan_a.py)
            assert all(len(r) == 196 for r in grid(app))
        for word in ("by 9999-12-30", "by 0001-01-02"):
            await replace_text(pilot, app, f"Diseño 3\n{word}")
            assert isinstance(app.screen, PlanView)
        await replace_text(pilot, app, "a" * (cap - 1))
        await press(pilot, "end", "x", "y")
        assert len(field(app).text) == cap


async def test_at_5847_the_draft_waits(tmp_path, monkeypatch):
    """AT-5847 (HLR-5847, LLR-5847.1-.3): type → held on each key; `esc`, `p` again → the text
    back with the cursor at its end; a board switch and another project → empty; nothing
    written to a file."""
    pv("PlanView")
    app, built = await _plan(tmp_path, monkeypatch)
    needle = "Revisión con Globex"
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, None)
        for ch in TEXT[:12]:
            await pilot.press(ch)
            assert draft_of(app)["text"] == field(app).text
        await put(pilot, app, TEXT[12:])
        await press(pilot, "escape")
        await press(pilot, "p")
        await settle(pilot)
        assert field(app).text == TEXT
        assert field(app).cursor_location == (ex("draft_cursor", "row"),
                                              ex("draft_cursor", "column"))
        await press(pilot, "escape")
        app.switch_board(KEYS["Operación"])
        await settle(pilot, 3)
        await open_plan(pilot, app, card_of("Cotizar camión"))
        assert field(app).text == ""
    assert tree_holds(built["root"], needle) == [] and tree_holds(Path.home(), needle) == []


async def test_at_5852_the_colour_census(tmp_path, monkeypatch):
    """AT-5852 (HLR-5852, LLR-5852.1-.2): the colour census of the Plan — accent only on the
    focus roles (the read-back's `▸`, the ruler's today label among them), the wait run in
    `soon`, the bars in the project's hue."""
    pv("PlanView")
    g = Geo("196x62")
    s = scn("typed")
    tones = ex("tones")
    app, _b = await _plan(tmp_path, monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _open(pilot, app, s["text"], s["cursor_line"])
        cells = grid(app)
        rows = [text_of(r) for r in cells]
        acc = _accent_cells(app)
        assert acc
        allowed = {"▸", views.RULE} | set(ex("ruler_label")) | set(str(TODAY.day))
        assert all(ch in allowed or field(app).region.contains(x, y) for y, x, ch in acc), acc
        qa = row_named(s, "QA")
        y = bar_row(app, qa["line"])
        x = g.gantt_at + axis("196x62").cell(day(qa["would_start"]))
        assert fg(cells[y][x][1]) == tones["wait_run"]["hex"].lower()
        y = bar_row(app, 1)
        first = bar_span(g.gantt_of(cells[y]))[0]
        assert fg(cells[y][g.gantt_at + first + 1][1]) == HUE.lower()
        assert rows
