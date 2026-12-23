"""Batch 12 inc12A tests — Gantt (3) Tab layout toggle (Stages <-> Tasks all-projects view).

Requirements: .dev-flow/2026-12-23-batch-01/inc12A/01-requirements.md
  US-6201 · HLR-6201..6204 · LLR-6201.1..6204.2 · AT-6201..6204 · TC-8001..8010
"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

from rich.cells import cell_len
from textual.widgets import Static

from taskboard import boards, keymap, models, views
from taskboard.app import TaskboardApp
from taskboard.ribbon import StatusLine

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-23-batch-01/inc12A/examples/examples.json").read_text(
        encoding="utf-8"
    )
)
TODAY = date(2026, 12, 23)


def _settings() -> dict:
    return {
        "migrations": {"links": 1, "milestones": 1},
        "seen_view_renumber_2026_07": True,
        "calendar": {"weekend": [5, 6], "countries": ["MX", "US"]},
    }


def _stageless_board(tmp_path: Path) -> models.Board:
    tmp_path.mkdir(parents=True, exist_ok=True)
    p1 = models.Project(name="Alpha Unstaged", color="sky", id="p-alpha", due_date="2027-01-20")
    p2 = models.Project(name="Beta Unstaged", color="lime", id="p-beta", due_date="2027-01-28")
    tasks = [
        models.Task(id="t1", project_id="p-alpha", title="API cleanup", phase="Doing",
                    start_date="2026-12-21", due_date="2027-01-05"),
        models.Task(id="t2", project_id="p-beta", title="Migrate auth", phase="Backlog",
                    due_date="2027-01-12"),
        models.Task(id="t3", project_id=None, title="Inbox note", phase="Backlog"),
    ]
    b = models.Board([p1, p2], tasks, path=tmp_path / "board.json", settings=_settings())
    b.save_atomic()
    return b


def _mixed_board(tmp_path: Path) -> models.Board:
    """1 staged project + 2 unstaged projects + 1 Inbox task."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    p_staged = models.Project(
        name="Portal Staged", color="violet", id="p-staged",
        start_date="2026-12-10", due_date="2027-01-25",
        tags=["q1"],
        stages=[
            {"id": "st1", "name": "Build", "start": "2026-12-14",
             "end": "2027-01-08", "state": "active"},
            {"id": "st2", "name": "Ship", "start": "2027-01-11",
             "end": "2027-01-25", "state": "planned"},
        ],
    )
    p_u1 = models.Project(name="Mobile Unstaged", color="sky", id="p-u1",
                          due_date="2027-01-20", tags=["q1"])
    p_u2 = models.Project(name="Ops Unstaged", color="lime", id="p-u2",
                          due_date="2027-01-28")
    tasks = [
        models.Task(id="ts1", project_id="p-staged", title="Auth flow", phase="Doing",
                    start_date="2026-12-14", due_date="2027-01-05", stage="st1"),
        models.Task(id="tu1", project_id="p-u1", title="Cart screen", phase="Doing",
                    start_date="2026-12-21", due_date="2027-01-10"),
        models.Task(id="tu2", project_id="p-u2", title="Backup job", phase="Backlog",
                    due_date="2027-01-18"),
        models.Task(id="tinx", project_id=None, title="Standalone inbox", phase="Backlog"),
    ]
    b = models.Board([p_staged, p_u1, p_u2], tasks, path=tmp_path / "board.json",
                     settings=_settings())
    b.save_atomic()
    return b


def _all_staged_board(tmp_path: Path) -> models.Board:
    tmp_path.mkdir(parents=True, exist_ok=True)
    p_staged = models.Project(
        name="Only Staged", color="violet", id="p-only",
        start_date="2026-12-10", due_date="2027-01-25",
        stages=[
            {"id": "st1", "name": "Build", "start": "2026-12-14",
             "end": "2027-01-08", "state": "active"},
        ],
    )
    tasks = [
        models.Task(id="ts1", project_id="p-only", title="Core work", phase="Doing",
                    start_date="2026-12-14", due_date="2027-01-05", stage="st1"),
    ]
    b = models.Board([p_staged], tasks, path=tmp_path / "board.json", settings=_settings())
    b.save_atomic()
    return b


def _board_plain(app: TaskboardApp) -> str:
    return app.query_one("#board", Static).render().plain


# --------------------------------------------------------------------------- #
# HLR-6201 / LLR-6201.1..2 — Keymap Tab scoping & README
# --------------------------------------------------------------------------- #
def test_tc_8001_tab_keymap_views_bar_and_palette():
    """TC-8001 (LLR-6201.1): Tab Layout includes gantt in KEYMAP, bar_keys, and palette_rows."""
    seat = EXAMPLES["seat"]
    assert len(keymap.KEYMAP) == seat["keymap_len"]
    tab = next(k for k in keymap.KEYMAP if k.action == seat["tab_action"])
    assert tab.views == tuple(seat["tab_views_after"])
    assert tab.bar is True and tab.primary is True and tab.priority is True
    assert tab.show in {k.show for k in keymap.bar_keys("gantt")}
    gantt_pal = keymap.palette_rows("gantt")
    live_gantt = [k.action for k in gantt_pal if k.views is None or "gantt" in k.views]
    assert "toggle_presentation" in live_gantt
    assert list(keymap.works_in(tab)) == seat["works_in_after"]
    assert keymap.refuse_view(tab) == seat["refuse_view_after"]


def test_tc_8002_readme_tab_row_names_gantt():
    """TC-8002 (LLR-6201.2): README ## Keys Tab row documents gantt alongside kanban/focus/lanes."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    keys_sec = text[text.index("## Keys"):]
    tab_line = next(ln for ln in keys_sec.splitlines() if ln.startswith("| `Tab` |"))
    low = tab_line.lower()
    for word in ("kanban", "gantt", "focus", "lanes"):
        assert word in low, tab_line


def test_at_6201_tab_seat_keymap_palette_and_readme():
    """AT-6201 (HLR-6201): Tab seat in keymap, Gantt keybar/palette, and README."""
    test_tc_8001_tab_keymap_views_bar_and_palette()
    test_tc_8002_readme_tab_row_names_gantt()


# --------------------------------------------------------------------------- #
# HLR-6202 / LLR-6202.1..3 — App Tab toggle, stageless refusal, handoff
# --------------------------------------------------------------------------- #
async def test_tc_8003_tab_cycles_stages_and_tasks_sticky_across_esc(tmp_path):
    """TC-8003 (LLR-6202.1): Tab toggles stages <-> tasks on mixed board; Esc keeps tasks mode."""
    b = _mixed_board(tmp_path)
    app = TaskboardApp(board_path=b.path)
    async with app.run_test(size=(130, 32)) as pilot:
        await pilot.press("3")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        p0 = _board_plain(app)
        assert "◆ GANTT · STAGES" in p0.splitlines()[0]
        assert "Mobile Unstaged" not in p0

        # First Tab -> classic all-projects Gantt ("tasks")
        await pilot.press("tab")
        await pilot.pause()
        assert app.gantt_presentation == "tasks"
        p1 = _board_plain(app)
        assert "◆ GANTT · STAGES" not in p1
        assert "Portal Staged" in p1
        assert "Mobile Unstaged" in p1
        assert "Ops Unstaged" in p1
        assert "Inbox" in p1

        # Esc must NOT snap back to stages
        await pilot.press("escape")
        await pilot.pause()
        assert app.gantt_presentation == "tasks"
        assert "Mobile Unstaged" in _board_plain(app)

        # Second Tab -> returns to Stage Gantt ("stages")
        await pilot.press("tab")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        assert "◆ GANTT · STAGES" in _board_plain(app).splitlines()[0]


async def test_tc_8004_tab_on_stageless_board_keeps_stages_and_reports_outcome(tmp_path, monkeypatch):
    """TC-8004 (LLR-6202.2): Tab on stageless board keeps stages and emits status outcome (no notify)."""
    b = _stageless_board(tmp_path)
    app = TaskboardApp(board_path=b.path)
    notifies: list = []
    monkeypatch.setattr(app, "notify", lambda *a, **kw: notifies.append((a, kw)))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.press("3")
        await pilot.pause()
        notifies.clear()
        await pilot.press("tab")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        assert notifies == []
        sl = app.query_one("#statusline", StatusLine)
        assert EXAMPLES["empty_stages_outcome"] in sl.render().plain


async def test_tc_8005_tab_preserves_selection_and_clears_unstaged_focus(tmp_path):
    """TC-8005 (LLR-6202.3): stages->tasks selects project task; tasks->stages clears unstaged focus."""
    b = _mixed_board(tmp_path)
    # Place unstaged project and its earlier-due task FIRST so classic Gantt's default
    # selection would land on tu1 unless stages->tasks hands off p-staged's task (ts1).
    b.projects = [b.projects[1], b.projects[0], b.projects[2]]
    b.tasks[1].due_date = "2026-12-26"
    b.tasks = [b.tasks[1], b.tasks[0], b.tasks[2], b.tasks[3]]
    b.save_atomic()
    app = TaskboardApp(board_path=b.path)
    async with app.run_test(size=(130, 32)) as pilot:
        await pilot.press("3")
        await pilot.pause()
        # Move onto a stage row (selected_task_id becomes None)
        app.stage_sel = ("stage", "p-staged", "st1")
        app.selected_task_id = None
        app.refresh_view()
        await pilot.pause()

        # stages -> tasks preserves p-staged context by selecting ts1 (not default tu1)
        await pilot.press("tab")
        await pilot.pause()
        assert app.gantt_presentation == "tasks"
        assert app.selected_task_id == "ts1"

        # tasks -> stages with a staged task selected seeds stage_sel on that task
        await pilot.press("tab")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        assert app.stage_sel == ("task", "ts1")

        # Return to tasks, focus an unstaged project, then press Tab -> must open Stage Gantt
        await pilot.press("tab")
        await pilot.pause()
        app.focused_project_id = "p-u1"
        app.refresh_view()
        await pilot.pause()
        assert "Mobile Unstaged" in _board_plain(app)

        await pilot.press("tab")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        assert app.focused_project_id is None
        assert "◆ GANTT · STAGES" in _board_plain(app).splitlines()[0]


async def test_at_6202_tab_toggles_gantt_modes_and_preserves_posture(tmp_path, monkeypatch):
    """AT-6202 (HLR-6202): Tab cycling, stageless outcome, and focus/selection handoff."""
    await test_tc_8003_tab_cycles_stages_and_tasks_sticky_across_esc(tmp_path / "a")
    await test_tc_8004_tab_on_stageless_board_keeps_stages_and_reports_outcome(
        tmp_path / "b", monkeypatch
    )
    await test_tc_8005_tab_preserves_selection_and_clears_unstaged_focus(tmp_path / "c")


# --------------------------------------------------------------------------- #
# HLR-6203 / LLR-6203.1..3 — views.render_view dispatch & subtle header cues
# --------------------------------------------------------------------------- #
def test_tc_8006_render_view_gantt_presentation_dispatch(tmp_path):
    """TC-8006 (LLR-6203.1): render_view honors gantt_presentation='tasks' and keeps stageless identical."""
    mixed = _mixed_board(tmp_path / "m")
    st_txt = views.render_view("gantt", mixed, False, "ts1", today=TODAY, width=130, height=32)
    tk_txt = views.render_view("gantt", mixed, False, "ts1", today=TODAY, width=130, height=32,
                               gantt_presentation="tasks")
    assert "◆ GANTT · STAGES" in st_txt.plain.splitlines()[0]
    assert "Mobile Unstaged" not in st_txt.plain
    assert "◆ GANTT · STAGES" not in tk_txt.plain
    assert "Portal Staged" in tk_txt.plain and "Mobile Unstaged" in tk_txt.plain
    assert "Ops Unstaged" in tk_txt.plain and "Inbox" in tk_txt.plain

    bare = _stageless_board(tmp_path / "b")
    b1 = views.render_view("gantt", bare, False, "t1", today=TODAY, width=118, height=30,
                           gantt_presentation="stages")
    b2 = views.render_view("gantt", bare, False, "t1", today=TODAY, width=118, height=30,
                           gantt_presentation="tasks")
    assert b1.plain == b2.plain


def test_tc_8007_stage_gantt_unstaged_cue_and_narrow_shed(tmp_path):
    """TC-8007 (LLR-6203.2): Stage Gantt shows unstaged cue when N>0 & unfocused, sheds when narrow."""
    mixed = _mixed_board(tmp_path / "m")
    cue = EXAMPLES["cues"]["stages_unstaged_2"]

    # Wide unfocused -> shows cue and preserves right summary
    txt_wide = views.render_view("gantt", mixed, False, "ts1", today=TODAY, width=130, height=30)
    head_wide = txt_wide.plain.splitlines()[0].rstrip()
    assert "◆ GANTT · STAGES" in head_wide
    assert cue in head_wide
    assert head_wide.endswith("0 open roadblocks")
    assert all(cell_len(ln) <= 130 for ln in txt_wide.plain.splitlines())

    # Very narrow -> sheds cue cleanly without clipping right summary
    txt_narrow = views.render_view("gantt", mixed, False, "ts1", today=TODAY, width=56, height=24)
    head_narrow = txt_narrow.plain.splitlines()[0].rstrip()
    assert cue not in head_narrow
    assert head_narrow.endswith("0 open roadblocks")
    assert all(cell_len(ln) <= 56 for ln in txt_narrow.plain.splitlines())

    # Focused -> omits unstaged cue
    txt_foc = views.render_view("gantt", mixed, False, "ts1", today=TODAY, width=130, height=30,
                                gantt_focus="p-staged")
    assert "without stages" not in txt_foc.plain.splitlines()[0]

    # All-staged board (N == 0) -> omits unstaged cue
    all_st = _all_staged_board(tmp_path / "a")
    txt_all = views.render_view("gantt", all_st, False, "ts1", today=TODAY, width=130, height=30)
    assert "without stages" not in txt_all.plain.splitlines()[0]


def test_tc_8008_render_gantt_staged_hint_and_baseline_identity(tmp_path):
    """TC-8008 (LLR-6203.3): staged_hint=True shows ⇥ stages cue; False matches baseline SHA-256."""
    bare = _stageless_board(tmp_path / "b")
    for label, (w, h) in (("118x30", (118, 30)), ("80x24", (80, 24))):
        txt = views.render_gantt(bare, False, "t1", today=TODAY, width=w, height=h)
        assert hashlib.sha256(txt.plain.encode("utf-8")).hexdigest() == \
            EXAMPLES["stageless_gantt_sha256"][label]
        assert "⇥ stages" not in txt.plain.splitlines()[0]

    mixed = _mixed_board(tmp_path / "m")
    tk_unfoc = views.render_gantt(mixed, False, "ts1", today=TODAY, width=118, height=30,
                                  staged_hint=True)
    head_u = tk_unfoc.plain.splitlines()[0].rstrip()
    assert EXAMPLES["cues"]["tasks_unfocused"] in head_u
    assert all(cell_len(ln) <= 118 for ln in tk_unfoc.plain.splitlines())

    tk_foc = views.render_gantt(mixed, False, "ts1", today=TODAY, width=118, height=30,
                                focus="p-u1", staged_hint=True)
    head_f = tk_foc.plain.splitlines()[0].rstrip()
    assert EXAMPLES["cues"]["tasks_focused"] in head_f

    # Narrow -> sheds cue cleanly without overflowing
    tk_nar = views.render_gantt(mixed, False, "ts1", today=TODAY, width=48, height=24,
                                staged_hint=True)
    assert EXAMPLES["cues"]["tasks_unfocused"] not in tk_nar.plain.splitlines()[0]
    assert all(cell_len(ln) <= 48 for ln in tk_nar.plain.splitlines())


def test_at_6203_gantt_render_dispatch_and_header_cues(tmp_path):
    """AT-6203 (HLR-6203): render_view dispatch and subtle header cues."""
    test_tc_8006_render_view_gantt_presentation_dispatch(tmp_path / "a")
    test_tc_8007_stage_gantt_unstaged_cue_and_narrow_shed(tmp_path / "b")
    test_tc_8008_render_gantt_staged_hint_and_baseline_identity(tmp_path / "c")


# --------------------------------------------------------------------------- #
# HLR-6204 / LLR-6204.1..2 — Tasks-mode actions, palette & # tag lens
# --------------------------------------------------------------------------- #
async def test_tc_8009_tasks_mode_focus_cursor_stage_move_and_palette(tmp_path):
    """TC-8009 (LLR-6204.1): F cycles all projects, cursor moves, > refuses, palette toggles."""
    b = _mixed_board(tmp_path)
    app = TaskboardApp(board_path=b.path)
    async with app.run_test(size=(130, 32)) as pilot:
        await pilot.press("3")
        await pilot.pause()
        # Toggle via palette_run("toggle_presentation")
        await app.palette_run("toggle_presentation")
        await pilot.pause()
        assert app.gantt_presentation == "tasks"
        assert app._stage_scope() is None

        # F cycles through ALL visible projects including unstaged p-u1 and p-u2
        seen_focus: list[str | None] = []
        for _ in range(4):
            await pilot.press("F")
            await pilot.pause()
            seen_focus.append(app.focused_project_id)
        assert seen_focus == ["p-staged", "p-u1", "p-u2", None]

        # Cursor walks classic Gantt tasks
        before_sel = app.selected_task_id
        await pilot.press("down")
        await pilot.pause()
        assert app.selected_task_id != before_sel

        # stage_move (>) refuses cleanly in tasks mode without mutating Task.stage
        app.selected_task_id = "ts1"
        app.refresh_view()
        await pilot.pause()
        before_stage = app.board.task_by_id("ts1").stage
        app.action_stage_move(1)
        await pilot.pause()
        assert app.board.task_by_id("ts1").stage == before_stage

        # palette_run toggles back to stages
        await app.palette_run("toggle_presentation")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        assert app._stage_scope() is not None


async def test_tc_8010_tab_works_inside_cross_board_tag_lens(tmp_path):
    """TC-8010 (LLR-6204.2): Tab inside # tag lens toggles staged/all lens projects cleanly."""
    reg_dir = tmp_path / ".taskboard"
    b1 = _mixed_board(reg_dir / "boards" / "b1")
    b2_dir = reg_dir / "boards" / "b2"
    b2_dir.mkdir(parents=True, exist_ok=True)
    p_foreign = models.Project(name="Foreign Unstaged", color="orange", id="p-for",
                               due_date="2027-01-22", tags=["q1"])
    t_foreign = models.Task(id="tf1", project_id="p-for", title="Foreign task", phase="Doing",
                            start_date="2026-12-20", due_date="2027-01-10")
    b2 = models.Board([p_foreign], [t_foreign], path=b2_dir / "board.json", settings=_settings())
    b2.save_atomic()

    reg = boards.Registry(
        entries=[
            boards.BoardEntry(id="b1", name="Main", color="violet", path=str(b1.path),
                              last_opened="2026-12-23T09:00", archived=False),
            boards.BoardEntry(id="b2", name="Partner", color="orange", path=str(b2.path),
                              last_opened="2026-12-23T09:00", archived=False),
        ],
        last="b1",
        path=reg_dir / "boards.json",
    )
    reg.save()

    app = TaskboardApp(board_path=b1.path, registry=reg)
    async with app.run_test(size=(130, 32)) as pilot:
        await pilot.pause()
        if len(app.screen_stack) > 1:
            await pilot.press("escape")
            await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        # Activate # tag lens on "q1" (contains p-staged, p-u1, and p-for)
        app.enter_lens("q1")
        await pilot.pause()
        assert app.lens_tag == "q1"
        assert "◆ GANTT · STAGES" in _board_plain(app).splitlines()[0]
        assert "Foreign Unstaged" not in _board_plain(app)

        # Tab -> classic Gantt shows all lens projects (including Foreign Unstaged) & keeps lens!
        await pilot.press("tab")
        await pilot.pause()
        assert app.lens_tag == "q1"
        assert app.gantt_presentation == "tasks"
        plain_tasks = _board_plain(app)
        assert "Portal Staged" in plain_tasks
        assert "Foreign Unstaged" in plain_tasks

        # Second Tab -> back to Stage Gantt inside lens
        await pilot.press("tab")
        await pilot.pause()
        assert app.lens_tag == "q1"
        assert app.gantt_presentation == "stages"
        assert "◆ GANTT · STAGES" in _board_plain(app).splitlines()[0]


async def test_at_6204_tasks_mode_actions_palette_and_lens_coexistence(tmp_path):
    """AT-6204 (HLR-6204): tasks-mode navigation, palette toggle, and # tag lens coexistence."""
    await test_tc_8009_tasks_mode_focus_cursor_stage_move_and_palette(tmp_path / "a")
    await test_tc_8010_tab_works_inside_cross_board_tag_lens(tmp_path / "b")
