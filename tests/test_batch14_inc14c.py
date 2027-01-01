"""Batch 14, inc14c tests: Gantt bar drag cascade preview and Kanban card column drag.

Covers US-6405..US-6406 (LLR-6405.1..LLR-6406.4, TC-8401..TC-8409).
"""
from __future__ import annotations

import math
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

from textual import events
from textual.geometry import Offset

from taskboard import lens, ribbon, views
from taskboard.app import TaskboardApp
from taskboard.lens import LensBoard, Origin
from taskboard.modals import HelpModal
from taskboard.models import Board, LINKS_MIGRATION, MILESTONES_MIGRATION, Project, Task
from taskboard.plan_view import PlanView


TODAY = date(2026, 12, 18)


def _gantt_board(tmp_path: Path, *, mode: str = "push_delta") -> tuple[Board, Project, dict[str, Task]]:
    p1 = Project("Alpha", "sky")
    p1.extra["date_links"] = mode
    t1 = Task("Lead Task", p1.id, "Doing", "normal",
              start_date="2026-12-14", due_date="2026-12-19")
    t2 = Task("Follower Task", p1.id, "Backlog", "normal",
              start_date="2026-12-20", due_date="2026-12-22",
              depends_on=[t1.id])
    t_due = Task("Due Only", p1.id, "Backlog", "normal",
                 start_date=None, due_date="2026-12-20")
    t_start = Task("Start Only", p1.id, "Doing", "normal",
                   start_date="2026-12-14", due_date=None)
    t_ms = Task("Launch Gate", p1.id, "Backlog", "normal",
                due_date="2026-12-21", milestone=True)
    t_1d = Task("One Day", p1.id, "Doing", "normal",
                start_date="2026-12-16", due_date="2026-12-16")
    t_inbox = Task("Loose Inbox", None, "Backlog", "normal",
                   start_date="2026-12-15", due_date="2026-12-18")
    t_done = Task("Done Work", p1.id, "Done", "normal",
                  start_date="2026-12-10", due_date="2026-12-12")
    tasks = [t1, t2, t_due, t_start, t_ms, t_1d, t_inbox, t_done]
    b = Board([p1], tasks, tmp_path / "gantt.json",
              phases=["Backlog", "Doing", "Review", "Done"],
              settings={"migrations": {"links": LINKS_MIGRATION,
                                       "milestones": MILESTONES_MIGRATION}})
    b.save()
    return b, p1, {
        "lead": t1, "follow": t2, "due_only": t_due, "start_only": t_start,
        "ms": t_ms, "one_day": t_1d, "inbox": t_inbox, "done": t_done,
    }


def _staged_board(tmp_path: Path) -> tuple[Board, Project, Task]:
    p = Project("Launch", "sky")
    p.stages = [
        {"id": "s1", "name": "Build", "start": "2026-12-10", "end": "2026-12-20"},
        {"id": "s2", "name": "Verify", "start": "2026-12-21", "end": "2026-12-30"},
    ]
    t1 = Task("Ship API", p.id, "Doing", "normal",
              start_date="2026-12-12", due_date="2026-12-17", stage="s1")
    b = Board([p], [t1], tmp_path / "staged.json",
              phases=["Backlog", "Doing", "Done"])
    b.save()
    return b, p, t1


def _find_span(hit_map: dict, kind: str, target) -> tuple[int, int, int] | None:
    for y, spans in sorted(hit_map.get("rows", {}).items()):
        for x0, x1, k, tgt in spans:
            if k == kind and tgt == target:
                return y, x0, x1
    return None


def test_tc_8401_llr_6405_1_gantt_drag_mode_delta_and_bounds(tmp_path):
    """TC-8401 (LLR-6405.1): _task_bar_bounds aligns with milestone/1-day/ranged bars, gantt_drag_mode splits move vs resize, and gantt_drag_delta computes exact day shifts."""
    mode_fn = getattr(views, "gantt_drag_mode", None)
    delta_fn = getattr(views, "gantt_drag_delta", None)
    assert callable(mode_fn), "views.gantt_drag_mode missing"
    assert callable(delta_fn), "views.gantt_drag_delta missing"

    b, p1, ts = _gantt_board(tmp_path)
    ax = views.GanttAxis(date(2026, 12, 10), 0.5, 30, TODAY)
    # Milestone and same-day bar are 1 cell wide even at k=0.5 (F-4)
    ms_b = views._task_bar_bounds(ts["ms"], ax, 25)
    assert ms_b is not None and ms_b[1] - ms_b[0] == 1
    d1_b = views._task_bar_bounds(ts["one_day"], ax, 25)
    assert d1_b is not None and d1_b[1] - d1_b[0] == 1
    # Due-only bar reaches between today and due_date; start-only reaches between start_date and today
    due_b = views._task_bar_bounds(ts["due_only"], ax, 25)
    assert due_b is not None and due_b[1] - due_b[0] > 2
    st_b = views._task_bar_bounds(ts["start_only"], ax, 25)
    assert st_b is not None and st_b[1] - st_b[0] > 2
    # Off-window 1-day bars and narrow milestones (ax.w < 3) return None (F-13)
    t_1d_off_l = Task("Off Left", p1.id, "Doing", "normal", start_date="2026-12-01", due_date="2026-12-01")
    t_1d_off_r = Task("Off Right", p1.id, "Doing", "normal", start_date="2027-02-01", due_date="2027-02-01")
    assert views._task_bar_bounds(t_1d_off_l, ax, 25) is None
    assert views._task_bar_bounds(t_1d_off_r, ax, 25) is None
    assert views._task_bar_bounds(ts["ms"], views.GanttAxis(date(2026, 12, 10), 1.0, 2, TODAY), 25) is None
    assert views._task_bar_bounds(ts["lead"], views.GanttAxis(TODAY, 1.0, 0, TODAY), 25) is None

    # Mode classification: body vs right edge vs 1-cell bar
    ax1 = views.GanttAxis(date(2026, 12, 10), 1.0, 40, TODAY)
    hm = {
        "gantt": {
            "ax": ax1, "field_x0": 25, "chip_w": 8,
            "bars": {"t1": (4, 30, 36), "t_1c": (5, 30, 31)},
        }
    }
    assert mode_fn(hm, 30, 4) == ("move", "t1")
    assert mode_fn(hm, 34, 4) == ("move", "t1")
    assert mode_fn(hm, 35, 4) == ("resize", "t1")
    assert mode_fn(hm, 30, 5) == ("move", "t_1c")
    assert mode_fn(hm, 29, 4) is None
    assert mode_fn(hm, 36, 4) is None

    # Exact calendar-day deltas across k=1.0, k=0.5, k=2.0
    assert delta_fn(hm, 30, 33) == 3
    assert delta_fn(hm, 30, 27) == -3
    assert delta_fn(hm, 30, 30) == 0
    hm_half = {"gantt": {"ax": views.GanttAxis(date(2026, 12, 10), 0.5, 40, TODAY), "field_x0": 25, "chip_w": 8}}
    assert delta_fn(hm_half, 30, 34) == 2
    hm_two = {"gantt": {"ax": views.GanttAxis(date(2026, 12, 10), 2.0, 40, TODAY), "field_x0": 25, "chip_w": 8}}
    assert delta_fn(hm_two, 30, 32) == 4


async def test_tc_8402_llr_6405_2_gantt_live_cascade_preview_non_mutating(tmp_path, monkeypatch):
    """TC-8402 (LLR-6405.2): Gantt drag shows live pure cascade finish preview, preserves due/start-only tasks, clamps resize >= start, and repaints BoardView 0 times."""
    assert callable(getattr(views, "gantt_drag_mode", None)), "views.gantt_drag_mode missing"
    b, p1, ts = _gantt_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        bars = app._hit_map["gantt"]["bars"]
        by, bx0, bx1 = bars[ts["lead"].id]
        ax = app._hit_map["gantt"]["ax"]
        step = max(4, int(math.ceil(4 / ax.k)))

        counts = {"render_line": 0, "refresh": 0}
        orig_rl, orig_rf = board.render_line, board.refresh
        monkeypatch.setattr(board, "render_line", lambda y: (counts.__setitem__("render_line", counts["render_line"] + 1), orig_rl(y))[1])
        monkeypatch.setattr(board, "refresh", lambda *a, **kw: (counts.__setitem__("refresh", counts["refresh"] + 1), orig_rf(*a, **kw))[1])

        orig_lead_due = app.board.task_by_id(ts["lead"].id).due_date
        orig_fol_due = app.board.task_by_id(ts["follow"].id).due_date

        # 1. Drag lead bar body rightward: pure preview without mutating board or repainting BoardView during move
        await pilot.mouse_down(board, offset=(bx0, by))
        await pilot.pause()
        counts["render_line"] = 0
        counts["refresh"] = 0
        await pilot.hover(board, offset=(bx0 + step, by))
        await pilot.pause()
        assert counts == {"render_line": 0, "refresh": 0}
        preview = str(sl.render())
        assert "ends " in preview and "→" in preview and "pushed" in preview
        assert app.board.task_by_id(ts["lead"].id).due_date == orig_lead_due
        assert app.board.task_by_id(ts["follow"].id).due_date == orig_fol_due
        await pilot.press("escape")
        await pilot.pause()

        # 2. Due-only task dragged from right edge dx1-1 coerces to "move" and preserves start_date is None;
        # start-only task dragged from right edge coerces to "move" and preserves due_date is None
        dy, dx0, dx1 = app._hit_map["gantt"]["bars"][ts["due_only"].id]
        await pilot.mouse_down(board, offset=(dx1 - 1, dy))
        await pilot.hover(board, offset=(dx1 - 1 + step, dy))
        await pilot.pause()
        assert app._drag is not None and app._drag["mode"] == "move"
        assert app.board.task_by_id(ts["due_only"].id).start_date is None
        await pilot.mouse_up(board, offset=(dx1 - 1 + step, dy))
        await pilot.pause()
        assert app.board.task_by_id(ts["due_only"].id).start_date is None
        assert app.board.task_by_id(ts["due_only"].id).due_date != "2026-12-20"
        await pilot.press("u")
        await pilot.pause()

        sy, sx0, sx1 = app._hit_map["gantt"]["bars"][ts["start_only"].id]
        await pilot.mouse_down(board, offset=(sx1 - 1, sy))
        await pilot.hover(board, offset=(sx1 - 1 + step, sy))
        await pilot.pause()
        assert app._drag is not None and app._drag["mode"] == "move"
        assert app.board.task_by_id(ts["start_only"].id).due_date is None
        await pilot.mouse_up(board, offset=(sx1 - 1 + step, sy))
        await pilot.pause()
        assert app.board.task_by_id(ts["start_only"].id).due_date is None
        assert app.board.task_by_id(ts["start_only"].id).start_date != "2026-12-14"
        await pilot.press("u")
        await pilot.pause()

        # Inverted dates (start_date > due_date) coerce right-edge drag to "move" (F-12)
        t_inv = Task("Inverted", p1.id, "Doing", "normal", start_date="2026-12-22", due_date="2026-12-15")
        app.board.tasks.append(t_inv)
        app.refresh_view()
        await pilot.pause()
        inv_bar = app._hit_map["gantt"]["bars"].get(t_inv.id)
        if inv_bar is not None:
            assert app._board_drag_start(inv_bar[2] - 1, inv_bar[0]) is True
            assert app._drag["mode"] == "move"
            app._drag_cancel()
        app.board.tasks.remove(t_inv)
        app.refresh_view()
        await pilot.pause()

        # 3. Right-edge resize dragged far left clamps due_date >= start_date
        by2, bx0_2, bx1_2 = app._hit_map["gantt"]["bars"][ts["lead"].id]
        await pilot.mouse_down(board, offset=(bx1_2 - 1, by2))
        await pilot.hover(board, offset=(max(app._hit_map["gantt"]["field_x0"], bx0_2 - 10), by2))
        await pilot.pause()
        assert app._drag is not None and app._drag["mode"] == "resize"
        await pilot.mouse_up(board, offset=(max(app._hit_map["gantt"]["field_x0"], bx0_2 - 10), by2))
        await pilot.pause()
        lead_after = app.board.task_by_id(ts["lead"].id)
        assert lead_after.due_date >= lead_after.start_date
        await pilot.press("u")
        await pilot.pause()

        # 4. Flag mode preview shows conflict count; inbox task (no project finish) previews cleanly without AttributeError
        app.board.project_by_id(p1.id).extra["date_links"] = "flag"
        by3, bx0_3, _ = app._hit_map["gantt"]["bars"][ts["lead"].id]
        await pilot.mouse_down(board, offset=(bx0_3, by3))
        await pilot.hover(board, offset=(bx0_3 + step, by3))
        await pilot.pause()
        assert "conflict" in str(sl.render())
        await pilot.press("escape")
        await pilot.pause()

        iy, ix0, _ = app._hit_map["gantt"]["bars"][ts["inbox"].id]
        await pilot.mouse_down(board, offset=(ix0, iy))
        await pilot.hover(board, offset=(ix0 + step, iy))
        await pilot.pause()
        assert "Loose Inbox" in str(sl.render())
        await pilot.press("escape")
        await pilot.pause()

    # 5. Stage Gantt live preview with zero BoardView repaints + extreme 9999-12-30 OverflowError safety (F-12)
    sb, sp, st1 = _staged_board(tmp_path)
    t_max = Task("Far Future", sp.id, "Doing", "normal",
                 start_date="9999-12-29", due_date="9999-12-30", stage="s2")
    sb.tasks.append(t_max)
    sb.save()
    app_st = TaskboardApp(board_path=str(sb.path))
    async with app_st.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        board_st = app_st.query_one("#board")
        sl_st = app_st.query_one("#statusline", ribbon.StatusLine)
        sby, sbx0, _ = app_st._hit_map["gantt"]["bars"][st1.id]
        st_counts = {"render_line": 0, "refresh": 0}
        orig_srl, orig_srf = board_st.render_line, board_st.refresh
        monkeypatch.setattr(board_st, "render_line", lambda y: (st_counts.__setitem__("render_line", st_counts["render_line"] + 1), orig_srl(y))[1])
        monkeypatch.setattr(board_st, "refresh", lambda *a, **kw: (st_counts.__setitem__("refresh", st_counts["refresh"] + 1), orig_srf(*a, **kw))[1])
        await pilot.mouse_down(board_st, offset=(sbx0, sby))
        await pilot.pause()
        st_counts["render_line"] = 0
        st_counts["refresh"] = 0
        await pilot.hover(board_st, offset=(sbx0 + 4, sby))
        await pilot.pause()
        assert st_counts == {"render_line": 0, "refresh": 0}
        assert "Ship API" in str(sl_st.render())
        await pilot.press("escape")
        await pilot.pause()
        # Extreme 9999-12-30 bar never raises OverflowError
        assert app_st._gantt_effective_deltas(app_st.board.task_by_id(t_max.id), "move", 10) == (0, 0)


async def test_tc_8403_llr_6405_3_gantt_drag_commit_single_undo_and_outcome_preservation(tmp_path):
    """TC-8403 (LLR-6405.3): Gantt move/resize commit as 1 undo entry in classic and Stage Gantt while preserving post-drop outcome across trailing release clicks."""
    assert callable(getattr(views, "gantt_drag_mode", None)), "views.gantt_drag_mode missing"
    b, p1, ts = _gantt_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        by, bx0, bx1 = app._hit_map["gantt"]["bars"][ts["lead"].id]
        ax = app._hit_map["gantt"]["ax"]
        step = max(4, int(math.ceil(4 / ax.k)))
        orig_start = app.board.task_by_id(ts["lead"].id).start_date
        orig_due = app.board.task_by_id(ts["lead"].id).due_date
        orig_fol_due = app.board.task_by_id(ts["follow"].id).due_date
        undo_before = len(app._undo_stack)

        # 1. Body shift commits both start and due + cascades follower as 1 undo entry
        await pilot.mouse_down(board, offset=(bx0, by))
        await pilot.hover(board, offset=(bx0 + step, by))
        await pilot.mouse_up(board, offset=(bx0 + step, by))
        await pilot.pause()
        assert len(app._undo_stack) == undo_before + 1
        assert app.board.task_by_id(ts["lead"].id).start_date != orig_start
        assert app.board.task_by_id(ts["lead"].id).due_date != orig_due
        assert app.board.task_by_id(ts["follow"].id).due_date != orig_fol_due
        assert sl.outcome[1] is True
        saved_outcome = sl.outcome

        # Trailing synthetic left Click + MouseMove must NOT clobber post-drop outcome (PLAN-A #48)
        board.on_click(events.Click(board, bx0 + step, by, 0, 0, 1, False, False, False, bx0 + step, by))
        board.on_mouse_move(events.MouseMove(board, bx0 + step, by, 0, 0, 0, False, False, False, bx0 + step, by))
        await pilot.pause()
        assert sl.outcome == saved_outcome
        assert "u undo" in str(sl.render())

        # Subsequent fresh single-click still selects normally (no sticky _suppress_click, F-1)
        f_span = _find_span(app._hit_map, "task", ts["follow"].id)
        assert f_span is not None
        await pilot.click("#board", offset=(4, f_span[0]))
        await pilot.pause()
        assert app.selected_task_id == ts["follow"].id

        # One undo reverts BOTH lead and follower
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id(ts["lead"].id).due_date == orig_due
        assert app.board.task_by_id(ts["follow"].id).due_date == orig_fol_due

        # 2. Right-edge resize shifts ONLY due_date, leaving start_date unchanged
        by2, bx0_2, bx1_2 = app._hit_map["gantt"]["bars"][ts["lead"].id]
        assert bx1_2 - bx0_2 >= 2
        await pilot.mouse_down(board, offset=(bx1_2 - 1, by2))
        await pilot.hover(board, offset=(bx1_2 - 1 + step, by2))
        await pilot.mouse_up(board, offset=(bx1_2 - 1 + step, by2))
        await pilot.pause()
        assert app.board.task_by_id(ts["lead"].id).start_date == orig_start
        assert app.board.task_by_id(ts["lead"].id).due_date != orig_due

    # 3. Stage Gantt drag commits and syncs stage_sel
    sb, sp, st1 = _staged_board(tmp_path)
    app2 = TaskboardApp(board_path=str(sb.path))
    async with app2.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        board2 = app2.query_one("#board")
        sby, sbx0, _ = app2._hit_map["gantt"]["bars"][st1.id]
        sax = app2._hit_map["gantt"]["ax"]
        sstep = max(2, int(round(2 / sax.k)))
        orig_sd = app2.board.task_by_id(st1.id).due_date
        await pilot.mouse_down(board2, offset=(sbx0, sby))
        await pilot.hover(board2, offset=(sbx0 + sstep, sby))
        await pilot.mouse_up(board2, offset=(sbx0 + sstep, sby))
        await pilot.pause()
        assert app2.stage_sel == ("task", st1.id)
        assert app2.selected_task_id == st1.id
        assert app2.board.task_by_id(st1.id).due_date != orig_sd

    # 4. Composed LensBoard own-task Gantt commit writes real_board and recomposes lens with 1 undo
    b_lens, p_lens, ts_lens = _gantt_board(tmp_path / "lens_g")
    p_lens.tags = ["ops"]
    b_lens.save()
    app3 = TaskboardApp(board_path=str(b_lens.path))
    async with app3.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        real_b = app3.board
        srcs = [("main", "Main", "sky", real_b, "")]
        composed = lens.compose(srcs, "main", "ops")
        app3.board_id = "main"
        app3._lens_sources = srcs
        app3.lens_tag = "ops"
        app3._lens_home_board = real_b
        app3.board = composed
        app3.refresh_view()
        await pilot.pause()
        board3 = app3.query_one("#board")
        lby, lbx0, _ = app3._hit_map["gantt"]["bars"][ts_lens["lead"].id]
        lax = app3._hit_map["gantt"]["ax"]
        lstep = max(4, int(math.ceil(4 / lax.k)))
        orig_ld = real_b.task_by_id(ts_lens["lead"].id).due_date
        await pilot.mouse_down(board3, offset=(lbx0, lby))
        await pilot.hover(board3, offset=(lbx0 + lstep, lby))
        await pilot.mouse_up(board3, offset=(lbx0 + lstep, lby))
        await pilot.pause()
        assert real_b.task_by_id(ts_lens["lead"].id).due_date != orig_ld
        assert isinstance(app3.board, LensBoard)
        await pilot.press("u")
        await pilot.pause()
        assert real_b.task_by_id(ts_lens["lead"].id).due_date == orig_ld


async def test_tc_8404_llr_6405_4_gantt_drag_cancel_zero_delta_escape_and_interruption(tmp_path):
    """TC-8404 (LLR-6405.4): Gantt zero-delta drop, clamped-zero resize, Escape (keeping search/focus), MouseRelease, and refresh cancel cleanly."""
    assert callable(getattr(views, "gantt_drag_mode", None)), "views.gantt_drag_mode missing"
    b, p1, ts = _gantt_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        app.say_outcome("Prior Gantt outcome", True)
        await pilot.pause()
        by, bx0, bx1 = app._hit_map["gantt"]["bars"][ts["lead"].id]
        orig_due = app.board.task_by_id(ts["lead"].id).due_date
        undo_n = len(app._undo_stack)

        # 1. Zero-delta drop (move right then back to bx0) cancels and restores prior outcome
        await pilot.mouse_down(board, offset=(bx0, by))
        await pilot.hover(board, offset=(bx0 + 4, by))
        await pilot.hover(board, offset=(bx0, by))
        await pilot.mouse_up(board, offset=(bx0, by))
        await pilot.pause()
        assert app.board.task_by_id(ts["lead"].id).due_date == orig_due
        assert len(app._undo_stack) == undo_n
        assert sl.outcome == ("Prior Gantt outcome", True)

        # 2. Escape during active drag preserves focused_project_id & search_query and restores prior outcome
        app.focused_project_id = p1.id
        app.search_query = "Lead"
        app.refresh_view()
        await pilot.pause()
        by_s, bx0_s, _ = app._hit_map["gantt"]["bars"][ts["lead"].id]
        await pilot.mouse_down(board, offset=(bx0_s, by_s))
        await pilot.hover(board, offset=(bx0_s + 5, by_s))
        await pilot.pause()
        assert app._drag is not None and app._drag["active"] is True
        await pilot.press("escape")
        await pilot.pause()
        assert app._drag is None
        assert app.focused_project_id == p1.id
        assert app.search_query == "Lead"
        assert app.board.task_by_id(ts["lead"].id).due_date == orig_due
        assert sl.outcome == ("Prior Gantt outcome", True)
        assert app._suppress_click is True
        # Physical release trailing click is swallowed without clobbering state
        board.on_click(events.Click(board, bx0_s + 5, by_s, 0, 0, 1, False, False, False, bx0_s + 5, by_s))
        assert app._suppress_click is False

        # 3. Mid-drag right-click release does NOT open ContextMenu; modal push triggers genuine MouseRelease cancelling drag (F-6, F-11)
        await pilot.mouse_down(board, offset=(bx0_s, by_s))
        await pilot.hover(board, offset=(bx0_s + 5, by_s))
        await pilot.pause()
        assert app._drag is not None
        board.on_mouse_up(events.MouseUp(board, bx0_s + 5, by_s, 0, 0, 3, False, False, False, bx0_s + 5, by_s))
        board.on_click(events.Click(board, bx0_s + 5, by_s, 0, 0, 3, False, False, False, bx0_s + 5, by_s))
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app._drag is not None
        app.push_screen(HelpModal("gantt", app.board))
        await pilot.pause()
        assert app._drag is None
        assert app.mouse_captured is None
        assert sl.outcome == ("Prior Gantt outcome", True)
        await pilot.press("escape")
        await pilot.pause()

        # 4. Mid-drag refresh_view cancels drag cleanly and releases capture (F-6)
        await pilot.mouse_down(board, offset=(bx0_s, by_s))
        await pilot.hover(board, offset=(bx0_s + 5, by_s))
        await pilot.pause()
        assert app._drag is not None
        app.refresh_view()
        await pilot.pause()
        assert app._drag is None
        assert app.mouse_captured is None

        # 5. Stale active drag cancelled before _suppress_click reset on fresh MouseDown (F-11)
        app._drag = {"kind": "gantt", "active": True, "prior_outcome": ("Prior Gantt outcome", True)}
        board.on_mouse_down(events.MouseDown(board, 0, 0, 0, 0, 1, False, False, False, 0, 0))
        assert app._drag is None
        assert app._suppress_click is False


async def test_tc_8405_llr_6405_5_gantt_hostile_coords_lens_and_overlay_guards(tmp_path):
    """TC-8405 (LLR-6405.5): Gantt drag rejects bool/OOB/non-finite inputs, non-left buttons, foreign lens tasks, and overlay screens."""
    mode_fn = getattr(views, "gantt_drag_mode", None)
    delta_fn = getattr(views, "gantt_drag_delta", None)
    assert callable(mode_fn) and callable(delta_fn)

    # 1. Pure hostile coordinate/axis validation (zero OverflowError!)
    ax_ok = views.GanttAxis(date(2026, 12, 10), 1.0, 40, TODAY)
    hm_ok = {"gantt": {"ax": ax_ok, "field_x0": 25, "chip_w": 8, "bars": {"t1": (4, 30, 36)}}}
    assert mode_fn(hm_ok, True, 4) is None
    assert mode_fn(hm_ok, 30, False) is None
    assert mode_fn(hm_ok, -1, 4) is None
    assert mode_fn("bad", 30, 4) is None
    assert delta_fn(hm_ok, True, 33) == 0
    assert delta_fn(hm_ok, 30, False) == 0
    assert delta_fn(hm_ok, 30, 10**9) == 0
    assert delta_fn(hm_ok, -5, 30) == 0
    ax_nan = views.GanttAxis(date(2026, 12, 10), 1.0, 40, TODAY)
    ax_nan.k = float("nan")
    assert delta_fn({"gantt": {"ax": ax_nan, "field_x0": 25}}, 30, 33) == 0
    ax_inf = views.GanttAxis(date(2026, 12, 10), 1.0, 40, TODAY)
    ax_inf.k = math.inf
    assert delta_fn({"gantt": {"ax": ax_inf, "field_x0": 25}}, 30, 33) == 0

    # 2. Live app: overlays, non-left button, bool synthetic MouseDown, and LensBoard foreign task refusal
    b, p1, ts = _gantt_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(130, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        board = app.query_one("#board")
        by, bx0, _ = app._hit_map["gantt"]["bars"][ts["lead"].id]

        # Non-left button and bool coords do not arm drag
        board.on_mouse_down(SimpleNamespace(button=3, x=bx0, y=by, stop=lambda: None))
        board.on_mouse_down(SimpleNamespace(button=True, x=bx0, y=by, stop=lambda: None))
        board.on_mouse_down(SimpleNamespace(button=1, x=True, y=by, stop=lambda: None))
        assert app._drag is None

        # Malformed GanttAxis (NaN, 0, inf, negative, bool) and non-dict _hit_map rejected in _board_drag_start (F-9)
        saved_hm = app._hit_map
        app._hit_map = "bad"
        assert app._board_drag_start(bx0, by) is False
        for bad_k in (float("nan"), 0.0, math.inf, -1.0, True):
            ax_bad = views.GanttAxis(date(2026, 12, 10), 1.0, 40, TODAY)
            ax_bad.k = bad_k
            app._hit_map = {"gantt": {"ax": ax_bad, "field_x0": 25, "bars": {ts["lead"].id: (by, bx0, bx0 + 4)}}}
            assert app._board_drag_start(bx0, by) is False
            assert app._drag is None
        app._hit_map = saved_hm

        # Blocked behind tray (y), drawer (D), WhenStrip (d), modal (enter), and pushed PlanView (p)
        for key in ("y", "D", "d", "enter"):
            await pilot.press(key)
            await pilot.pause()
            assert app._board_drag_start(bx0, by) is False
            await pilot.press("escape")
            await pilot.pause()
        app.push_screen(HelpModal("gantt", app.board))
        await pilot.pause()
        assert app._board_drag_start(bx0, by) is False
        await pilot.press("escape")
        await pilot.pause()

        # LensBoard foreign task silently refuses drag without crashing or arming (F-3)
        p_ext = Project("External", "pink")
        t_ext = Task("Foreign Bar", p_ext.id, "Doing", "normal",
                     start_date="2026-12-14", due_date="2026-12-19")
        real_b = app.board
        lens = LensBoard(
            [p1, p_ext], [ts["lead"], t_ext],
            real_b, list(real_b.phases),
            origins={("task", t_ext.id): Origin("other", "OtherBoard", "pink", False, t_ext.id),
                     ("task", ts["lead"].id): Origin("own", "Main", "sky", True, ts["lead"].id)},
        )
        app.lens_tag = "ops"
        app._lens_home_board = real_b
        app.board = lens
        app.refresh_view()
        await pilot.pause()
        ext_bar = app._hit_map["gantt"]["bars"].get(t_ext.id)
        assert ext_bar is not None
        assert app._board_drag_start(ext_bar[1], ext_bar[0]) is False
        assert app._drag is None


def test_tc_8406_llr_6406_1_kanban_col_at_bounds_and_shift(tmp_path):
    """TC-8406 (LLR-6406.1): kanban_col_at resolves body columns and done rail while rejecting headers, fold rows, bottom rules, gaps, OOB, and bools."""
    col_fn = getattr(views, "kanban_col_at", None)
    assert callable(col_fn), "views.kanban_col_at missing"

    b, p1, ts = _gantt_board(tmp_path)
    # Add several projects to guarantee fold row in grouped Kanban at compact height
    for i in range(6):
        pi = Project(f"Proj {i}", "green")
        b.projects.append(pi)
        b.tasks.append(Task(f"Work {i}", pi.id, "Backlog", "normal"))

    hm_g: dict = {}
    fr_g = views.render_view("kanban", b, False, ts["lead"].id, today=TODAY,
                             width=118, height=14, presentation="grouped", hit_map=hm_g)
    kb_g = hm_g["kanban"]
    assert "body_y1" in kb_g and kb_g["body_y1"] > kb_g["body_y0"]
    c0x0, c0x1, ph0, r0 = kb_g["cols"][0]
    rx0, rx1, phr, rr = kb_g["cols"][-1]
    assert r0 is False and rr is True
    assert col_fn(hm_g, c0x0 + 1, kb_g["body_y0"]) == (ph0, False)
    assert col_fn(hm_g, rx0 + 1, kb_g["body_y0"]) == (phr, True)
    assert col_fn(hm_g, c0x0 + 1, kb_g["body_y0"] - 1) is None
    assert col_fn(hm_g, c0x1, kb_g["body_y0"]) is None
    assert col_fn(hm_g, c0x0 + 1, kb_g["body_y1"]) is None
    assert col_fn(hm_g, c0x0 + 1, 10**9) is None
    assert col_fn(hm_g, True, kb_g["body_y0"]) is None
    assert col_fn(hm_g, c0x0 + 1, False) is None
    assert col_fn("bad", 5, 5) is None

    # Search overlay shifts both body_y0 and body_y1 by +2
    hm_q: dict = {}
    views.render_view("kanban", b, False, ts["lead"].id, today=TODAY,
                      width=118, height=14, presentation="grouped",
                      search_query="Lead", hit_map=hm_q)
    assert hm_q["kanban"]["body_y0"] == kb_g["body_y0"] + 2
    assert hm_q["kanban"]["body_y1"] >= kb_g["body_y1"]
    hm_s = {"rows": {}, "kanban": {"body_y0": 3, "body_y1": 13, "cols": []}}
    views._shift_hit_map(hm_s, 2, min_y=1)
    assert hm_s["kanban"]["body_y0"] == 5 and hm_s["kanban"]["body_y1"] == 15

    # Kanban lanes excludes bottom feet rule via body_y1
    hm_l: dict = {}
    fr_l = views.render_view("kanban", b, False, ts["lead"].id, today=TODAY,
                             width=118, height=24, presentation="lanes", hit_map=hm_l)
    kb_l = hm_l["kanban"]
    assert "body_y1" in kb_l
    l_lines = fr_l.plain.splitlines()
    assert col_fn(hm_l, kb_l["cols"][0][0] + 1, kb_l["body_y1"]) is None
    assert col_fn(hm_l, kb_l["cols"][0][0] + 1, kb_l["body_y0"]) == (kb_l["cols"][0][2], False)
    assert len(l_lines) > kb_l["body_y1"]


async def test_tc_8407_llr_6406_2_kanban_card_drag_preview_commit_rail_and_rollback(tmp_path, monkeypatch):
    """TC-8407 (LLR-6406.2): Kanban drag previews target column, commits with 1 undo entry in grouped/lanes/collapsed rail, rolls back on write error, rejects foreign-only lens phases, and preserves outcome."""
    assert callable(getattr(views, "kanban_col_at", None)), "views.kanban_col_at missing"
    b, p1, ts = _gantt_board(tmp_path)
    t_bk = ts["follow"]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        cols = app._hit_map["kanban"]["cols"]
        sp_bk = _find_span(app._hit_map, "task", t_bk.id)
        assert sp_bk is not None
        doing_col = next(c for c in cols if c[2] == "Doing")
        done_col = next(c for c in cols if c[2] == "Done")
        tx = doing_col[0] + 2

        # 1. Drag from Backlog to Doing: preview without mutating board, commit with 1 undo entry + outcome preservation
        counts = {"render_line": 0, "refresh": 0}
        orig_rl, orig_rf = board.render_line, board.refresh
        monkeypatch.setattr(board, "render_line", lambda y: (counts.__setitem__("render_line", counts["render_line"] + 1), orig_rl(y))[1])
        monkeypatch.setattr(board, "refresh", lambda *a, **kw: (counts.__setitem__("refresh", counts["refresh"] + 1), orig_rf(*a, **kw))[1])
        undo_before = len(app._undo_stack)

        await pilot.mouse_down(board, offset=(sp_bk[1] + 2, sp_bk[0]))
        await pilot.pause()
        counts["render_line"] = 0
        counts["refresh"] = 0
        await pilot.hover(board, offset=(tx, sp_bk[0]))
        await pilot.pause()
        assert counts == {"render_line": 0, "refresh": 0}
        assert "Backlog → Doing" in str(sl.render())
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"

        await pilot.mouse_up(board, offset=(tx, sp_bk[0]))
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Doing"
        assert app.board.task_by_id(t_bk.id).phase_changed is not None
        assert len(app._undo_stack) == undo_before + 1
        assert sl.outcome[1] is True
        saved_out = sl.outcome

        # Trailing Click + MouseMove must NOT clobber post-drop outcome (PLAN-A #48), and fresh subsequent click works
        board.on_click(events.Click(board, tx, sp_bk[0], 0, 0, 1, False, False, False, tx, sp_bk[0]))
        board.on_mouse_move(events.MouseMove(board, tx, sp_bk[0], 0, 0, 0, False, False, False, tx, sp_bk[0]))
        await pilot.pause()
        assert sl.outcome == saved_out
        sp_lead = _find_span(app._hit_map, "task", ts["lead"].id)
        assert sp_lead is not None
        await pilot.click("#board", offset=(sp_lead[1] + 2, sp_lead[0]))
        await pilot.pause()
        assert app.selected_task_id == ts["lead"].id

        # Undo reverts to Backlog
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"

        # 1b. Dropping predecessor lead onto Done triggers _say_ready readiness notice for Follower Task
        sp_l0 = _find_span(app._hit_map, "task", ts["lead"].id)
        assert sp_l0 is not None
        notices_before = len(app.tray.notices)
        await pilot.mouse_down(board, offset=(sp_l0[1] + 2, sp_l0[0]))
        await pilot.hover(board, offset=(done_col[0] + 1, sp_l0[0]))
        await pilot.mouse_up(board, offset=(done_col[0] + 1, sp_l0[0]))
        await pilot.pause()
        assert app.board.task_by_id(ts["lead"].id).phase == "Done"
        assert len(app.tray.notices) > notices_before
        await pilot.press("u")
        await pilot.pause()

        # 2. Collapsed done rail drop: moves to Done, relocates cursor away from collapsed task, says rail outcome
        await pilot.press("z")
        await pilot.pause()
        assert app.kanban_collapsed is True
        app.selected_task_id = t_bk.id
        app.refresh_view()
        await pilot.pause()
        sp_bk2 = _find_span(app._hit_map, "task", t_bk.id)
        done_col2 = next(c for c in app._hit_map["kanban"]["cols"] if c[3] is True)
        await pilot.mouse_down(board, offset=(sp_bk2[1] + 2, sp_bk2[0]))
        await pilot.hover(board, offset=(done_col2[0] + 1, sp_bk2[0]))
        await pilot.mouse_up(board, offset=(done_col2[0] + 1, sp_bk2[0]))
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Done"
        assert app.selected_task_id != t_bk.id
        assert "✓ rail" in sl.outcome[0]
        await pilot.press("u")
        await pilot.press("z")
        await pilot.pause()

        # 3. Save failure rollback leaves phase and undo stack untouched (F-7)
        sp_bk3 = _find_span(app._hit_map, "task", t_bk.id)
        undo_pre_err = len(app._undo_stack)
        orig_save = app.board.save_atomic
        monkeypatch.setattr(app.board, "save_atomic", lambda: (_ for _ in ()).throw(OSError("disk full")))
        await pilot.mouse_down(board, offset=(sp_bk3[1] + 2, sp_bk3[0]))
        await pilot.hover(board, offset=(tx, sp_bk3[0]))
        await pilot.mouse_up(board, offset=(tx, sp_bk3[0]))
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"
        assert len(app._undo_stack) == undo_pre_err
        assert "Could not save the board" in sl.outcome[0] and sl.outcome[1] is False
        monkeypatch.setattr(app.board, "save_atomic", orig_save)

        # 4. Lanes presentation drag commits cleanly
        app.kanban_presentation = "lanes"
        app.refresh_view()
        await pilot.pause()
        sp_l = _find_span(app._hit_map, "task", t_bk.id)
        rev_col = next(c for c in app._hit_map["kanban"]["cols"] if c[2] == "Review")
        await pilot.mouse_down(board, offset=(sp_l[1] + 2, sp_l[0]))
        await pilot.hover(board, offset=(rev_col[0] + 2, sp_l[0]))
        await pilot.mouse_up(board, offset=(rev_col[0] + 2, sp_l[0]))
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Review"

        # 5. Real composed LensBoard: own-task Kanban drop commits + recomposes, foreign-only merged phase rejected (F-3)
        real_b = app.board
        real_b.projects[0].tags = ["ops"]
        p_ext = Project("ExtProj", "pink")
        p_ext.tags = ["ops"]
        t_ext = Task("Ext Task", p_ext.id, "QA", "normal")
        b_ext = Board([p_ext], [t_ext], tmp_path / "ext_k.json", phases=["Backlog", "QA", "Done"])
        srcs = [
            ("main", "Main", "sky", real_b, ""),
            ("ext", "Ext", "pink", b_ext, ""),
        ]
        composed = lens.compose(srcs, "main", "ops")
        app.kanban_presentation = "grouped"
        app.board_id = "main"
        app._lens_sources = srcs
        app.lens_tag = "ops"
        app._lens_home_board = real_b
        app.board = composed
        app.refresh_view()
        await pilot.pause()
        qa_col = next(c for c in app._hit_map["kanban"]["cols"] if c[2] == "QA")
        doing_lcol = next(c for c in app._hit_map["kanban"]["cols"] if c[2] == "Doing")
        sp_own = _find_span(app._hit_map, "task", t_bk.id)
        assert sp_own is not None
        # Drop own task onto foreign-only QA column -> rejected without demoting to Backlog
        await pilot.mouse_down(board, offset=(sp_own[1] + 2, sp_own[0]))
        await pilot.hover(board, offset=(qa_col[0] + 2, sp_own[0]))
        await pilot.mouse_up(board, offset=(qa_col[0] + 2, sp_own[0]))
        await pilot.pause()
        assert real_b.task_by_id(t_bk.id).phase == "Review"
        # Drop own task onto own Doing column -> commits on real_board and recomposes lens
        await pilot.mouse_down(board, offset=(sp_own[1] + 2, sp_own[0]))
        await pilot.hover(board, offset=(doing_lcol[0] + 2, sp_own[0]))
        await pilot.mouse_up(board, offset=(doing_lcol[0] + 2, sp_own[0]))
        await pilot.pause()
        assert real_b.task_by_id(t_bk.id).phase == "Doing"


async def test_tc_8408_llr_6406_3_kanban_drag_cancel_same_col_outside_and_escape(tmp_path):
    """TC-8408 (LLR-6406.3): Kanban same-col, gap, header, outside-viewport drop, Escape (preserving search/focus), and MouseRelease cancel cleanly."""
    assert callable(getattr(views, "kanban_col_at", None)), "views.kanban_col_at missing"
    b, p1, ts = _gantt_board(tmp_path)
    t_bk = ts["follow"]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        app.say_outcome("Keep me", True)
        await pilot.pause()
        sp = _find_span(app._hit_map, "task", t_bk.id)
        cols = app._hit_map["kanban"]["cols"]
        gap_x = cols[0][1]
        doing_x = cols[1][0] + 2
        undo_n = len(app._undo_stack)

        # 1. Same-column drop cancels with 0 undo entries and restores "Keep me"
        await pilot.mouse_down(board, offset=(sp[1] + 2, sp[0]))
        await pilot.hover(board, offset=(sp[1] + 5, sp[0]))
        await pilot.mouse_up(board, offset=(sp[1] + 5, sp[0]))
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"
        assert len(app._undo_stack) == undo_n
        assert sl.outcome == ("Keep me", True)

        # 2. Separator gap drop and header row drop cancel
        for drop_xy in ((gap_x, sp[0]), (doing_x, 0)):
            await pilot.mouse_down(board, offset=(sp[1] + 2, sp[0]))
            await pilot.hover(board, offset=drop_xy)
            await pilot.mouse_up(board, offset=drop_xy)
            await pilot.pause()
            assert app.board.task_by_id(t_bk.id).phase == "Backlog"
            assert sl.outcome == ("Keep me", True)

        # 3. Outside-#viewport release (over #statusline) cancels cleanly (F-5)
        await pilot.mouse_down(board, offset=(sp[1] + 2, sp[0]))
        await pilot.hover(board, offset=(doing_x, sp[0]))
        board.on_mouse_up(events.MouseUp(board, doing_x, sp[0], 0, 0, 1, False, False, False, doing_x, 29))
        await pilot.pause()
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"
        assert sl.outcome == ("Keep me", True)

        # 4. Escape during Kanban drag cancels ONLY drag, keeping focused_project_id & search_query
        app.focused_project_id = p1.id
        app.search_query = "Follower"
        app.refresh_view()
        await pilot.pause()
        sp2 = _find_span(app._hit_map, "task", t_bk.id)
        await pilot.mouse_down(board, offset=(sp2[1] + 2, sp2[0]))
        await pilot.hover(board, offset=(doing_x, sp2[0]))
        await pilot.pause()
        assert app._drag is not None and app._drag["active"] is True
        await pilot.press("escape")
        await pilot.pause()
        assert app._drag is None
        assert app.focused_project_id == p1.id
        assert app.search_query == "Follower"
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"
        assert sl.outcome == ("Keep me", True)
        assert app.mouse_captured is None

        # 5. Mid-drag modal push triggers genuine Textual MouseRelease cancelling Kanban drag (F-6)
        await pilot.mouse_down(board, offset=(sp2[1] + 2, sp2[0]))
        await pilot.hover(board, offset=(doing_x, sp2[0]))
        await pilot.pause()
        assert app._drag is not None
        app.push_screen(HelpModal("kanban", app.board))
        await pilot.pause()
        assert app._drag is None
        assert app.mouse_captured is None
        assert app.board.task_by_id(t_bk.id).phase == "Backlog"
        assert sl.outcome == ("Keep me", True)


async def test_tc_8409_llr_6406_4_kanban_hostile_planview_matrix_and_no_text_select(tmp_path):
    """TC-8409 (LLR-6406.4): Kanban drag never arms in PlanView, matrix, behind overlays, on foreign lens tasks, or on hostile/non-left inputs, keeping ALLOW_SELECT False."""
    assert callable(getattr(views, "kanban_col_at", None)), "views.kanban_col_at missing"
    b, p1, ts = _gantt_board(tmp_path)
    t_bk = ts["follow"]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        board = app.query_one("#board")
        assert board.ALLOW_SELECT is False
        sp = _find_span(app._hit_map, "task", t_bk.id)
        cols = app._hit_map["kanban"]["cols"]

        # 1. Card drag keeps ALLOW_SELECT False and zero Textual text selection
        await pilot.mouse_down(board, offset=(sp[1] + 2, sp[0]))
        await pilot.hover(board, offset=(cols[1][0] + 2, sp[0]))
        await pilot.pause()
        assert board.ALLOW_SELECT is False
        assert app.screen._select_state is None
        assert app.screen._selecting is False
        await pilot.press("escape")
        await pilot.pause()

        # 2. PlanView (read-only planning screen): drags NEVER arm
        await pilot.press("p")
        await pilot.pause()
        assert isinstance(app.screen, PlanView)
        assert app._board_mouse_active() is False
        assert app._board_drag_start(sp[1] + 2, sp[0]) is False
        assert app._drag is None
        await pilot.press("escape")
        await pilot.pause()

        # 3. Matrix presentation: drags NEVER arm (F-7)
        app.kanban_presentation = "matrix"
        app.refresh_view()
        await pilot.pause()
        sp_m = _find_span(app._hit_map, "task", t_bk.id)
        assert sp_m is not None
        assert app._board_drag_start(sp_m[1] + 2, sp_m[0]) is False
        assert app._drag is None

        # 4. Non-left buttons, bool/negative/OOB coords, malformed geometry, overlays, and foreign lens tasks rejected (F-10)
        app.kanban_presentation = "grouped"
        app.refresh_view()
        await pilot.pause()
        sp_g = _find_span(app._hit_map, "task", t_bk.id)
        board.on_mouse_down(SimpleNamespace(button=2, x=sp_g[1] + 2, y=sp_g[0], stop=lambda: None))
        board.on_mouse_down(SimpleNamespace(button=3, x=sp_g[1] + 2, y=sp_g[0], stop=lambda: None))
        board.on_mouse_down(SimpleNamespace(button=True, x=sp_g[1] + 2, y=sp_g[0], stop=lambda: None))
        board.on_mouse_down(SimpleNamespace(button=1, x=True, y=sp_g[0], stop=lambda: None))
        assert app._board_drag_start(-1, sp_g[0]) is False
        assert app._board_drag_start(9999, 9999) is False
        assert app._drag is None

        # Non-dict _hit_map and malformed kanban dict never arm Kanban drag (F-10)
        saved_khm = app._hit_map
        app._hit_map = "bad"
        assert app._board_drag_start(sp_g[1] + 2, sp_g[0]) is False
        app._hit_map = {"rows": {sp_g[0]: [(0, 40, "task", t_bk.id)]}, "kanban": {"body_y0": True, "cols": "bad"}}
        assert app._board_drag_start(sp_g[1] + 2, sp_g[0]) is False
        app._hit_map = saved_khm

        # Overlay guards in Kanban (tray, drawer, WhenStrip, TaskDetails)
        for key in ("y", "D", "d", "enter"):
            await pilot.press(key)
            await pilot.pause()
            assert app._board_drag_start(sp_g[1] + 2, sp_g[0]) is False
            await pilot.press("escape")
            await pilot.pause()

        # Foreign lens task in Kanban silently refused
        real_kb = app.board
        p_fk = Project("ForeignK", "pink")
        t_fk = Task("Foreign Card", p_fk.id, "Backlog", "normal")
        lens_k = LensBoard(
            [p1, p_fk], [t_bk, t_fk], real_kb, list(real_kb.phases),
            origins={("task", t_fk.id): Origin("ext", "Ext", "pink", False, t_fk.id),
                     ("task", t_bk.id): Origin("own", "Main", "sky", True, t_bk.id)},
        )
        app.lens_tag = "ops"
        app._lens_home_board = real_kb
        app.board = lens_k
        app.refresh_view()
        await pilot.pause()
        sp_fk = _find_span(app._hit_map, "task", t_fk.id)
        assert sp_fk is not None
        assert app._board_drag_start(sp_fk[1] + 2, sp_fk[0]) is False
        assert app._drag is None
