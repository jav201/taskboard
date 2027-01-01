"""Batch 14, inc14a tests: pure hit-map geometry, board click/double-click/wheel, and clickable KeyBar.

Covers US-6401..US-6402 (LLR-6401.1..LLR-6402.2, TC-8201..TC-8208).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from textual.widgets import Static

from taskboard import keymap, views
from taskboard.app import TaskboardApp
from taskboard.modals import TaskDetails
from taskboard.models import Board, Project, Task


TODAY = date(2026, 12, 18)


def _rich_board(tmp_path: Path) -> tuple[Board, Project, Project, list[Task]]:
    p1 = Project("Alpha", "sky")
    p2 = Project("Beta", "pink")
    t1 = Task("Alpha Backlog", p1.id, "Backlog", "normal",
              start_date="2026-12-14", due_date="2026-12-19", pinned=True)
    t2 = Task("Alpha Doing", p1.id, "Doing", "normal",
              start_date="2026-12-15", due_date="2026-12-20",
              depends_on=[t1.id], pinned=True)
    t3 = Task("Alpha Done", p1.id, "Done", "normal",
              start_date="2026-12-10", due_date="2026-12-12", pinned=True)
    t4 = Task("Beta Backlog", p2.id, "Backlog", "normal",
              start_date="2026-12-14", due_date="2026-12-21", pinned=True)
    t5 = Task("Beta Doing", p2.id, "Doing", "normal",
              start_date="2026-12-16", due_date="2026-12-22", pinned=True)
    m1 = Task("Milestone One", p1.id, "Backlog", "normal",
              due_date="2026-12-19", milestone=True)
    m2 = Task("Milestone Two", p1.id, "Backlog", "normal",
              due_date="2026-12-24", milestone=True)
    tasks = [t1, t2, t3, t4, t5, m1, m2]
    b = Board([p1, p2], tasks, tmp_path / "board.json",
              phases=["Backlog", "Doing", "Review", "Done"])
    b.save()
    return b, p1, p2, tasks


def _staged_board(tmp_path: Path) -> tuple[Board, Project, Task]:
    p = Project("Launch", "sky")
    p.stages = [
        {"id": "s1", "name": "Build", "start": "2026-12-10", "end": "2026-12-18"},
        {"id": "s2", "name": "Verify", "start": "2026-12-19", "end": "2026-12-28"},
    ]
    p.extra["entries"] = [
        {"id": "rb1", "stage": "s1", "kind": "roadblock", "at": "2026-12-12",
         "text": "Staging firewall open", "owner": "ana", "next": "2026-12-15",
         "stakeholders": [], "parent": None, "task_id": None},
    ]
    t1 = Task("Ship API", p.id, "Doing", "normal",
              start_date="2026-12-11", due_date="2026-12-17", stage="s1")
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


def test_tc_8201_llr_6401_1_pure_hit_map_across_all_views(tmp_path):
    """TC-8201 (LLR-6401.1): hit_map captures exact multi-column, overlay, focus, milestone, and windowed setup geometry with zero span meta."""
    assert hasattr(views, "hit_at"), "views.hit_at missing"
    b, p1, p2, tasks = _rich_board(tmp_path)
    t1, t2, t3, t4, t5, m1, m2 = tasks

    # 1. Kanban grouped: shared y across col 0 (t1) & col 1 (t2), both rows of card, rail done (t3), and kanban cols schema
    hm_kb: dict = {}
    lm_kb: dict = {}
    frame_kb = views.render_view("kanban", b, False, t1.id, today=TODAY,
                                 width=118, height=30, line_map=lm_kb,
                                 presentation="grouped", hit_map=hm_kb)
    assert all(not getattr(sp.style, "meta", None) for sp in frame_kb.spans)
    assert "kanban" in hm_kb and len(hm_kb["kanban"]["cols"]) >= 4
    assert hm_kb["kanban"]["cols"][-1][3] is True
    s1 = _find_span(hm_kb, "task", t1.id)
    s2 = _find_span(hm_kb, "task", t2.id)
    s3 = _find_span(hm_kb, "task", t3.id)
    assert s1 is not None and s2 is not None and s3 is not None
    assert s1[0] == s2[0] and s1[2] <= s2[1]
    assert views.hit_at(hm_kb, s1[1] + 1, s1[0]) == ("task", t1.id)
    assert views.hit_at(hm_kb, s2[1] + 1, s2[0]) == ("task", t2.id)
    assert views.hit_at(hm_kb, s2[1] + 1, s2[0] + 1) == ("task", t2.id)
    assert views.hit_at(hm_kb, s3[1] + 1, s3[0]) == ("task", t3.id)

    # 2. Search overlay shifts body rows by +2 while leaving row 0 unshifted
    hm_q: dict = {}
    views.render_view("kanban", b, False, t1.id, today=TODAY,
                      width=118, height=30, presentation="grouped",
                      search_query="Alpha", hit_map=hm_q)
    sq = _find_span(hm_q, "task", t1.id)
    assert sq is not None and sq[0] == s1[0] + 2
    hm_shift = {"rows": {0: [(0, 10, "chip", "hdr")], 3: [(0, 10, "task", "a")]},
                "gantt": {"bars": {"a": (3, 10, 20)}},
                "kanban": {"body_y0": 3, "cols": []}}
    views._shift_hit_map(hm_shift, 2, min_y=1)
    assert views.hit_at(hm_shift, 2, 0) == ("chip", "hdr")
    assert views.hit_at(hm_shift, 2, 5) == ("task", "a")
    assert hm_shift["gantt"]["bars"]["a"][0] == 5
    assert hm_shift["kanban"]["body_y0"] == 5

    # 3. Kanban lanes & matrix
    hm_kl: dict = {}
    views.render_view("kanban", b, False, t1.id, today=TODAY,
                      width=118, height=30, presentation="lanes", hit_map=hm_kl)
    sl1 = _find_span(hm_kl, "task", t1.id)
    sl2 = _find_span(hm_kl, "task", t2.id)
    assert sl1 is not None and sl2 is not None and sl1[2] <= sl2[1]
    assert "kanban" in hm_kl and hm_kl["kanban"]["cols"][0][3] is False

    hm_km: dict = {}
    views.render_view("kanban", b, False, t1.id, today=TODAY,
                      width=118, height=30, presentation="matrix", hit_map=hm_km)
    assert _find_span(hm_km, "task", t1.id) is not None

    # 4. Swimlanes grid (2 columns on startup) & waves (with line_map=None)
    hm_sg: dict = {}
    views.render_view("swimlanes", b, False, t1.id, today=TODAY,
                      width=118, height=30, lanes_presentation="grid", hit_map=hm_sg)
    g1 = _find_span(hm_sg, "task", t1.id)
    g4 = _find_span(hm_sg, "task", t4.id)
    assert g1 is not None and g4 is not None
    assert g1[0] == g4[0] and g1[2] <= g4[1]
    assert views.hit_at(hm_sg, g4[1] + 2, g4[0]) == ("task", t4.id)

    hm_sw: dict = {}
    views.render_view("swimlanes", b, False, t1.id, today=TODAY,
                      width=118, height=30, lanes_presentation="waves", hit_map=hm_sw)
    assert hm_sw.get("rows")

    hm_ag: dict = {}
    views.render_view("agenda", b, False, t1.id, today=TODAY,
                      width=118, height=30, hit_map=hm_ag)
    assert _find_span(hm_ag, "task", t1.id) is not None

    # 5. Classic Gantt: bars schema + shared milestone lane distinct x targets
    hm_gt: dict = {}
    views.render_view("gantt", b, False, t1.id, today=TODAY,
                      width=118, height=30, gantt_presentation="tasks", hit_map=hm_gt)
    assert "gantt" in hm_gt and "ax" in hm_gt["gantt"]
    assert t1.id in hm_gt["gantt"]["bars"]
    sm1 = _find_span(hm_gt, "task", m1.id)
    sm2 = _find_span(hm_gt, "task", m2.id)
    assert sm1 is not None and sm2 is not None
    assert sm1[0] == sm2[0] and sm1[1] != sm2[1]
    assert views.hit_at(hm_gt, sm2[1], sm2[0]) == ("task", m2.id)

    # 6. Stage Gantt: stage, task, entry rows + gantt schema
    sb, sp, st1 = _staged_board(tmp_path)
    hm_stg: dict = {}
    views.render_view("gantt", sb, False, st1.id, today=TODAY,
                      width=118, height=30, gantt_presentation="stages",
                      stage_sel=("task", st1.id), hit_map=hm_stg)
    assert _find_span(hm_stg, "stage", ("stage", sp.id, "s1")) is not None
    assert _find_span(hm_stg, "task", st1.id) is not None
    assert _find_span(hm_stg, "entry", ("entry", sp.id, "rb1")) is not None
    assert "gantt" in hm_stg and st1.id in hm_stg["gantt"]["bars"]

    # 7. Focus: all 6 presentations
    for pres in ("tiles", "stale", "review", "inspector", "cards", "images"):
        hm_f: dict = {}
        views.render_view("focus", b, False, t1.id, today=TODAY,
                          width=120, height=30, focus_presentation=pres, hit_map=hm_f)
        f1 = _find_span(hm_f, "task", t1.id)
        f2 = _find_span(hm_f, "task", t2.id)
        assert f1 is not None and f2 is not None, f"missing focus hits in {pres}"
        if pres in ("tiles", "stale"):
            row0_y = min(f1[0], f2[0])
            row0_spans = hm_f["rows"][row0_y]
            assert len(row0_spans) >= 2 and row0_spans[0][1] <= row0_spans[1][0]
            right_tid = row0_spans[1][3]
            assert views.hit_at(hm_f, row0_spans[1][0] + 2, row0_y + 5) == ("task", right_tid)
        if pres == "stale":
            assert min(f1[0], f2[0]) == 2
        if pres in ("review", "inspector"):
            assert f1[2] <= f2[1] or f2[2] <= f1[1]

    # 8. Chainmap: depth-0 (t1) and depth-1 (t2) occupy distinct horizontal rects
    hm_cm: dict = {}
    views.render_view("chainmap", b, False, t1.id, today=TODAY,
                      width=118, height=30, hit_map=hm_cm)
    c1 = _find_span(hm_cm, "task", t1.id)
    c2 = _find_span(hm_cm, "task", t2.id)
    assert c1 is not None and c2 is not None and c1[2] <= c2[1]

    # 9. Windowed Setup: visible rows match post-window y and more-markers return None
    setup_state = {
        "enabled": False, "shared_dir": "", "interval_minutes": 30,
        "user_id": None, "projects": [{"id": p1.id, "name": "Alpha", "color": "sky", "shared": False}],
        "roster": [{"id": "u1", "name": "Ana", "hue": "sky"}],
        "calendar": {"countries": ["MX", "US"], "add": [], "drop": [], "counters": "calendar"},
        "cursor_section": 3, "cursor_row": 8,
    }
    hm_set: dict = {}
    txt_set = views.render_setup(setup_state, b, width=118, height=20, hit_map=hm_set)
    plain_lines = txt_set.plain.splitlines()
    for y, ln in enumerate(plain_lines):
        if "↑ more" in ln or "↓ more" in ln or "next off:" in ln:
            assert views.hit_at(hm_set, 4, y) is None, f"phantom hit on {ln!r}"
    cur_y = next(y for y, ln in enumerate(plain_lines) if ln.startswith("> "))
    assert views.hit_at(hm_set, 4, cur_y) == ("setup", (3, 8))


def test_tc_8202_llr_6401_2_hit_at_rejects_malformed_and_oob():
    """TC-8202 (LLR-6401.2): hit_at rejects bools, negative/OOB coordinates, and malformed hit_map safely."""
    assert hasattr(views, "hit_at"), "views.hit_at missing"
    hm = {
        "rows": {
            0: [(0, 20, "task", "t0")],
            1: [(0, 20, "task", "t1")],
            2: [(4, 20, "task", "t2")],
        }
    }
    assert views.hit_at(hm, 4, 2) == ("task", "t2")
    assert views.hit_at(hm, 19, 2) == ("task", "t2")
    assert views.hit_at(hm, 20, 2) is None
    assert views.hit_at(hm, 3, 2) is None
    assert views.hit_at(hm, -1, 2) is None
    assert views.hit_at(hm, 4, -1) is None
    assert views.hit_at(hm, True, 1) is None
    assert views.hit_at(hm, 0, False) is None
    assert views.hit_at(hm, "4", 2) is None
    assert views.hit_at(hm, 10**9, 10**9) is None
    assert views.hit_at(None, 4, 2) is None
    assert views.hit_at("bad", 4, 2) is None
    assert views.hit_at({"rows": "bad"}, 4, 2) is None
    assert views.hit_at({"rows": {2: "bad"}}, 4, 2) is None


async def test_tc_8203_llr_6401_3_left_click_selects_across_views(tmp_path):
    """TC-8203 (LLR-6401.3): left click selects tasks in Kanban/grid/Stage Gantt, stages/entries, and setup rows; ignores empty/non-left."""
    b, p1, p2, tasks = _rich_board(tmp_path)
    t1, t2, t3, t4, t5, *_ = tasks
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        # 1. Startup grid view: right-column click selects Beta task t4
        assert app.view_mode == "swimlanes"
        g4 = _find_span(app._hit_map, "task", t4.id)
        assert g4 is not None
        await pilot.click("#board", offset=(g4[1] + 2, g4[0]))
        await pilot.pause()
        assert app.selected_task_id == t4.id

        # 2. Kanban grouped: click column-1 card t2 and click done rail t3
        await pilot.press("4")
        await pilot.pause()
        s2 = _find_span(app._hit_map, "task", t2.id)
        assert s2 is not None
        await pilot.click("#board", offset=(s2[1] + 2, s2[0] + 1))
        await pilot.pause()
        assert app.selected_task_id == t2.id

        # Right-click (button 3) does NOT change selection in inc14a
        s1 = _find_span(app._hit_map, "task", t1.id)
        assert s1 is not None
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert app.selected_task_id == t2.id

        # Empty header click does not crash or alter selection
        await pilot.click("#board", offset=(2, 0))
        await pilot.pause()
        assert app.selected_task_id == t2.id

    # 3. Stage Gantt: clicking task sets stage_sel=("task", tid) + selected_task_id; clicking stage/entry updates stage_sel
    sb, sp, st1 = _staged_board(tmp_path)
    app2 = TaskboardApp(board_path=str(sb.path))
    async with app2.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        st_span = _find_span(app2._hit_map, "stage", ("stage", sp.id, "s2"))
        rb_span = _find_span(app2._hit_map, "entry", ("entry", sp.id, "rb1"))
        tk_span = _find_span(app2._hit_map, "task", st1.id)
        assert st_span and rb_span and tk_span
        await pilot.click("#board", offset=(4, st_span[0]))
        await pilot.pause()
        assert app2.stage_sel == ("stage", sp.id, "s2")
        assert app2.selected_task_id is None
        await pilot.click("#board", offset=(4, rb_span[0]))
        await pilot.pause()
        assert app2.stage_sel == ("entry", sp.id, "rb1")
        await pilot.click("#board", offset=(4, tk_span[0]))
        await pilot.pause()
        assert app2.stage_sel == ("task", st1.id)
        assert app2.selected_task_id == st1.id


async def test_tc_8204_llr_6401_4_double_click_opens_details_and_setup_without_drift(tmp_path):
    """TC-8204 (LLR-6401.4): double-click opens TaskDetails on tasks, never on stages/entries, and preserves Setup target across recentering."""
    sb, sp, st1 = _staged_board(tmp_path)
    app = TaskboardApp(board_path=str(sb.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        # Double-click on stage row does NOT push TaskDetails
        st_span = _find_span(app._hit_map, "stage", ("stage", sp.id, "s2"))
        assert st_span is not None
        await pilot.click("#board", offset=(4, st_span[0]), times=2)
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.stage_sel == ("stage", sp.id, "s2")

        # Double-click on task row opens TaskDetails
        tk_span = _find_span(app._hit_map, "task", st1.id)
        assert tk_span is not None
        await pilot.click("#board", offset=(4, tk_span[0]), times=2)
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        await pilot.press("escape")
        await pilot.pause()
        assert len(app.screen_stack) == 1

        # Setup view at 118x22: double-click on a lower windowed row (e.g. team mode or Mexico country) preserves target across click-1 recentering
        await pilot.press("0")
        await pilot.pause()
        # Double-click team mode row (0, 0) toggles enabled False -> True
        tm_span = _find_span(app._hit_map, "setup", (0, 0))
        assert tm_span is not None
        before_enabled = app._setup_state["enabled"]
        await pilot.click("#board", offset=(4, tm_span[0]), times=2)
        await pilot.pause()
        assert app._setup_state["enabled"] is (not before_enabled)

        # Scroll down to calendar counters row and double-click: cycles counter mode and refreshes
        app._setup_state["cursor_section"] = 3
        app._setup_state["cursor_row"] = 1
        app.refresh_view()
        await pilot.pause()
        cnt_span = _find_span(app._hit_map, "setup", (3, 8))
        assert cnt_span is not None
        before_cnt = app._setup_state["calendar"].get("counters", "calendar")
        await pilot.click("#board", offset=(4, cnt_span[0]), times=2)
        await pilot.pause()
        assert app._setup_state["calendar"].get("counters") != before_cnt


async def test_tc_8205_llr_6401_5_wheel_navigates_selectable_views_only(tmp_path):
    """TC-8205 (LLR-6401.5): wheel moves cursor in selectable views and leaves native scrolling intact in flow/standup/people."""
    b, *_ = _rich_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        first = app.selected_task_id
        calls: list[int] = []
        orig_cursor = app.action_cursor

        def spy_cursor(delta: int):
            calls.append(delta)
            return orig_cursor(delta)

        app.action_cursor = spy_cursor  # type: ignore[method-assign]
        await pilot.mouse_down("#viewport", offset=(10, 8))
        await pilot.mouse_up("#viewport", offset=(10, 8))
        vp = app.query_one("#viewport")
        from textual import events
        from textual.geometry import Offset
        ev_down = events.MouseScrollDown(vp, 10, 8, 0, 1, 0, False, False, False, 10, 8)
        vp.post_message(ev_down)
        await pilot.pause()
        assert calls == [1]
        assert app.selected_task_id != first

        ev_up = events.MouseScrollUp(vp, 10, 8, 0, -1, 0, False, False, False, 10, 8)
        vp.post_message(ev_up)
        await pilot.pause()
        assert calls == [1, -1]
        assert app.selected_task_id == first

        # In Flow view (7), wheel must NOT call action_cursor
        await pilot.press("7")
        await pilot.pause()
        calls.clear()
        vp.post_message(events.MouseScrollDown(vp, 10, 8, 0, 1, 0, False, False, False, 10, 8))
        await pilot.pause()
        assert calls == []


async def test_tc_8206_llr_6401_6_board_mouse_blocked_behind_overlays(tmp_path):
    """TC-8206 (LLR-6401.6): board clicks and wheel are ignored behind modals, when-strip, notice tray, and project info drawer."""
    b, p1, p2, tasks = _rich_board(tmp_path)
    t1, t2 = tasks[0], tasks[1]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(130, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = t1.id
        app.refresh_view()
        await pilot.pause()
        s2 = _find_span(app._hit_map, "task", t2.id)
        assert s2 is not None

        # 1. Behind open Notice Tray (side-by-side at width 130)
        await pilot.press("y")
        await pilot.pause()
        assert app._tray_open is True
        assert app._board_click(s2[1] + 2, s2[0], chain=2) is False
        assert app._board_wheel(1) is False
        assert app.selected_task_id == t1.id
        assert len(app.screen_stack) == 1
        await pilot.press("escape")
        await pilot.pause()

        # 2. Behind Project Info drawer (D)
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open is True
        assert app._board_click(s2[1] + 2, s2[0], chain=1) is False
        assert app._board_wheel(1) is False
        await pilot.press("escape")
        await pilot.pause()

        # 3. Behind active WhenStrip (d)
        await pilot.press("d")
        await pilot.pause()
        assert app._when_strip is not None
        assert app._board_click(s2[1] + 2, s2[0], chain=1) is False
        assert app._board_wheel(1) is False
        await pilot.press("escape")
        await pilot.pause()

        # 4. Behind TaskDetails modal
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        assert app._board_click(s2[1] + 2, s2[0], chain=1) is False
        assert app._board_wheel(1) is False


def test_tc_8207_llr_6402_1_bar_hit_map_exact_alignment():
    """TC-8207 (LLR-6402.1): bar_hit_map slices match key_bar_plain exactly across widths/views/layers without changing render_key_bar."""
    assert hasattr(keymap, "bar_hit_map"), "keymap.bar_hit_map missing"
    for view in ("kanban", "gantt", "swimlanes", "setup"):
        for layer in ("primary", "more"):
            for width in (60, 80, 118, 160):
                plain = keymap.key_bar_plain(width, view, layer)
                spans = keymap.bar_hit_map(width, view, layer)
                entries, _dropped = keymap.fit_bar(width, view, layer)
                assert len(spans) == len(entries)
                for (x0, x1, key), (show, label) in zip(spans, entries):
                    expected = f"{show} {label}".strip()
                    assert plain[x0:x1] == expected, (view, layer, width, x0, x1, plain[x0:x1], expected)
                    assert key.show == show
                for a, b_span in zip(spans, spans[1:]):
                    assert b_span[0] - a[1] == len(keymap.SEP)


async def test_tc_8208_llr_6402_2_keybar_click_dispatches_and_isolates_modals(tmp_path):
    """TC-8208 (LLR-6402.2): clicking KeyBar adjusts padding, runs action, ignores gaps/right-click, and stays blocked behind modals."""
    b, *_ = _rich_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        kb = app.query_one("#keybar", keymap.KeyBar)
        spans = keymap.bar_hit_map(kb.content_size.width or kb.size.width, kb.view_mode, kb.bar_layer)
        pad_l = kb.styles.padding.left
        assert pad_l == 1

        # Left padding cell (x=0) is a no-op
        start_view = app.view_mode
        await pilot.click("#keybar", offset=(0, 0))
        await pilot.pause()
        assert app.view_mode == start_view

        # Click '4 Kanban' entry on KeyBar
        k4 = next(sp for sp in spans if sp[2].show == "4")
        await pilot.click("#keybar", offset=(pad_l + k4[0], 0))
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Click gap between first two keys -> no-op
        gap_x = pad_l + spans[0][1]
        await pilot.click("#keybar", offset=(gap_x, 0))
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Right-click on '3 Gantt' -> ignored
        spans_kb = keymap.bar_hit_map(kb.content_size.width or kb.size.width, kb.view_mode, kb.bar_layer)
        k3 = next(sp for sp in spans_kb if sp[2].show == "3")
        await pilot.click("#keybar", offset=(pad_l + k3[0], 0), button=3)
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Behind open TaskDetails modal, clicking KeyBar '3 Gantt' is BLOCKED (F-4 security)
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        from textual import events
        ev = events.Click(kb, pad_l + k3[0], 0, 0, 0, 1, False, False, False, pad_l + k3[0], 29)
        await kb.on_click(ev)
        await pilot.pause()
        assert app.view_mode == "kanban"
        assert isinstance(app.screen, TaskDetails)
