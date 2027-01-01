"""Batch 14, inc14b tests: KEYMAP context menu, passive hover echo, clickable StatusRow/chips/CalendarModal.

Covers US-6403..US-6404 (LLR-6403.1..LLR-6404.5, TC-8301..TC-8310).
"""
from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace

from textual import events

from taskboard import keymap, modals, ribbon, views
from taskboard.app import TaskboardApp
from taskboard.modals import CalendarModal, TaskDetails, TaskModal
from taskboard.models import Board, Project, Task
from taskboard.tray import Notice


TODAY = date(2026, 12, 18)


def _board(tmp_path: Path, *, title1: str = "Alpha Backlog") -> tuple[Board, Project, Project, list[Task]]:
    p1 = Project("Alpha", "sky")
    p2 = Project("Beta", "pink")
    t1 = Task(title1, p1.id, "Backlog", "normal",
              start_date="2026-12-14", due_date="2026-12-19")
    t2 = Task("Alpha Doing", p1.id, "Doing", "normal",
              start_date="2026-12-15", due_date="2026-12-20")
    t3 = Task("Alpha Done", p1.id, "Done", "normal",
              start_date="2026-12-10", due_date="2026-12-12")
    t4 = Task("Beta Backlog", p2.id, "Backlog", "normal",
              start_date="2026-12-14", due_date="2026-12-21")
    b = Board([p1, p2], [t1, t2, t3, t4], tmp_path / "board.json",
              phases=["Backlog", "Doing", "Review", "Done"])
    b.save()
    return b, p1, p2, [t1, t2, t3, t4]


def _staged_board(tmp_path: Path) -> tuple[Board, Project, Project, Task]:
    p1 = Project("Launch", "sky")
    p1.stages = [
        {"id": "s1", "name": "Build", "start": "2026-12-10", "end": "2026-12-18"},
        {"id": "s2", "name": "Verify", "start": "2026-12-19", "end": "2026-12-28"},
    ]
    p1.extra["entries"] = [
        {"id": "rb1", "stage": "s1", "kind": "roadblock", "at": "2026-12-12",
         "text": "Staging firewall open", "owner": "ana", "next": "2026-12-15",
         "stakeholders": [], "parent": None, "task_id": None},
    ]
    p2 = Project("Loose", "pink")
    t1 = Task("Ship API", p1.id, "Doing", "normal",
              start_date="2026-12-11", due_date="2026-12-17", stage="s1")
    t2 = Task("Loose Task", p2.id, "Backlog", "normal",
              start_date="2026-12-12", due_date="2026-12-20")
    b = Board([p1, p2], [t1, t2], tmp_path / "staged.json",
              phases=["Backlog", "Doing", "Done"])
    b.save()
    return b, p1, p2, t1


def _find_span(hit_map: dict, kind: str, target) -> tuple[int, int, int] | None:
    for y, spans in sorted(hit_map.get("rows", {}).items()):
        for x0, x1, k, tgt in spans:
            if k == kind and tgt == target:
                return y, x0, x1
    return None


async def test_tc_8301_llr_6403_1_right_click_context_menu_from_keymap(tmp_path, monkeypatch):
    """TC-8301 (LLR-6403.1): right-click selects task and opens KEYMAP-derived ContextMenu filtered by view, stage scope, and parsed check_action."""
    ctx_cls = getattr(modals, "ContextMenu", None)
    assert ctx_cls is not None, "modals.ContextMenu missing"
    b, p1, p2, tasks = _board(tmp_path)
    t1, t2 = tasks[0], tasks[1]
    app = TaskboardApp(board_path=str(b.path))
    by_action = {k.action: (k.show, k.label) for k in keymap.KEYMAP}

    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = t1.id
        app.refresh_view()
        await pilot.pause()
        s2 = _find_span(app._hit_map, "task", t2.id)
        assert s2 is not None
        await pilot.click("#board", offset=(s2[1] + 2, s2[0]), button=3)
        await pilot.pause()
        assert app.selected_task_id == t2.id
        assert isinstance(app.screen, ctx_cls)
        actions = [act for _show, _lbl, act in app.screen._items]
        assert "details" in actions and "edit" in actions and "due" in actions and "delete" in actions
        assert "stage_move(-1)" not in actions
        for show, lbl, act in app.screen._items:
            assert by_action[act] == (show, lbl)
        await pilot.press("escape")
        await pilot.pause()
        assert len(app.screen_stack) == 1

        # Double-click still opens TaskDetails
        await pilot.click("#board", offset=(s2[1] + 2, s2[0]), times=2)
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        await pilot.press("escape")
        await pilot.pause()

        # check_action filtering honors parsed base action name (e.g. "phase_move")
        orig_check = app.check_action

        def deny_phase(action: str, parameters: tuple[object, ...]):
            if action == "phase_move":
                return False
            return orig_check(action, parameters)

        monkeypatch.setattr(app, "check_action", deny_phase)
        filtered = [act for _, _, act in app._context_menu_items()]
        assert "phase_move(1)" not in filtered and "phase_move(-1)" not in filtered

    # Stage Gantt: right-click task syncs stage_sel and includes stage_move items
    sb, sp1, sp2, st1 = _staged_board(tmp_path)
    app2 = TaskboardApp(board_path=str(sb.path))
    async with app2.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        st_span = _find_span(app2._hit_map, "task", st1.id)
        assert st_span is not None
        await pilot.click("#board", offset=(4, st_span[0]), button=3)
        await pilot.pause()
        assert app2.stage_sel == ("task", st1.id)
        assert app2.selected_task_id == st1.id
        assert isinstance(app2.screen, ctx_cls)
        stg_actions = [act for _, _, act in app2.screen._items]
        assert "stage_move(-1)" in stg_actions and "stage_move(1)" in stg_actions


async def test_tc_8302_llr_6403_2_context_menu_click_and_enter_dispatch(tmp_path):
    """TC-8302 (LLR-6403.2): activating a ContextMenu item via click or Enter dismisses and dispatches asynchronously guarded against overlays."""
    ctx_cls = getattr(modals, "ContextMenu", None)
    assert ctx_cls is not None, "modals.ContextMenu missing"
    b, p1, p2, tasks = _board(tmp_path)
    t1 = tasks[0]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        s1 = _find_span(app._hit_map, "task", t1.id)
        assert s1 is not None

        # 1. Left-click "Edit" item -> opens TaskModal
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert isinstance(app.screen, ctx_cls)
        edit_idx = next(i for i, (_, _, act) in enumerate(app.screen._items) if act == "edit")
        items_w = app.screen.query_one("#ctx-items")
        await pilot.click(items_w, offset=(2, edit_idx))
        await pilot.pause()
        assert isinstance(app.screen, TaskModal)
        await pilot.press("escape")
        await pilot.pause()

        # 2. Enter on default first item ("Details") -> opens TaskDetails
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert isinstance(app.screen, ctx_cls)
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        await pilot.press("escape")
        await pilot.pause()

        # 3. Click "Blocked" -> toggles t1.blocked without leaving modal open
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        blk_idx = next(i for i, (_, _, act) in enumerate(app.screen._items) if act == "toggle_blocked")
        items_w = app.screen.query_one("#ctx-items")
        await pilot.click(items_w, offset=(2, blk_idx))
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.board.task_by_id(t1.id).blocked is True

        # 4. Intervening overlay before dismiss callback executes blocks action safely
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert isinstance(app.screen, ctx_cls)
        app._tray_open = True
        app.screen.dismiss("due")
        await pilot.pause()
        assert getattr(app, "_when_strip", None) is None
        app._tray_open = False


async def test_tc_8303_llr_6403_3_context_menu_escape_and_outside_click_dismiss(tmp_path):
    """TC-8303 (LLR-6403.3): Escape or outside click dismisses ContextMenu without side effects; inside border/title clicks are no-ops."""
    ctx_cls = getattr(modals, "ContextMenu", None)
    assert ctx_cls is not None, "modals.ContextMenu missing"
    b, p1, p2, tasks = _board(tmp_path)
    t1 = tasks[0]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        s1 = _find_span(app._hit_map, "task", t1.id)
        assert s1 is not None

        # 1. Escape dismisses cleanly
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert isinstance(app.screen, ctx_cls)
        await pilot.press("escape")
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.board.task_by_id(t1.id).blocked is False

        # 2. Click inside title row does NOT dismiss or fire an action
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert isinstance(app.screen, ctx_cls)
        title_w = app.screen.query_one("#ctx-title")
        await pilot.click(title_w, offset=(1, 0))
        await pilot.pause()
        assert isinstance(app.screen, ctx_cls)

        # 3. Click outside #ctx-box dismisses with None and no side effects
        box_reg = app.screen.query_one("#ctx-box").region
        out_x = 115 if box_reg.right < 110 else 0
        out_y = 28 if box_reg.bottom < 25 else 0
        await pilot.click(offset=(out_x, out_y))
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.board.task_by_id(t1.id).blocked is False


async def test_tc_8304_llr_6403_4_passive_hover_echo_zero_repaints_no_clobber(tmp_path, monkeypatch):
    """TC-8304 (LLR-6403.4): hover echoes summary on StatusLine with zero BoardView repaints, never clobbers outcomes, and clears on empty/refresh/leave."""
    assert hasattr(ribbon.StatusLine, "set_hover"), "StatusLine.set_hover missing"
    b, p1, p2, tasks = _board(tmp_path)
    t1, t2 = tasks[0], tasks[1]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        s1 = _find_span(app._hit_map, "task", t1.id)
        s2 = _find_span(app._hit_map, "task", t2.id)
        assert s1 is not None and s2 is not None

        counts = {"render_line": 0, "refresh": 0}
        orig_rl = board.render_line
        orig_rf = board.refresh

        def spy_rl(y):
            counts["render_line"] += 1
            return orig_rl(y)

        def spy_rf(*a, **kw):
            counts["refresh"] += 1
            return orig_rf(*a, **kw)

        monkeypatch.setattr(board, "render_line", spy_rl)
        monkeypatch.setattr(board, "refresh", spy_rf)

        # 1. Hover t1 echoes summary with 0 BoardView repaints
        await pilot.hover(board, offset=(s1[1] + 2, s1[0]))
        await pilot.pause()
        assert counts == {"render_line": 0, "refresh": 0}
        assert sl.outcome == ("", False)
        assert "Alpha Backlog" in str(sl.render())

        # 2. Active outcome is NEVER clobbered by hovering t2 (even across _paint / resize)
        app.say_outcome("Moved task", True)
        await pilot.pause()
        await pilot.hover(board, offset=(s2[1] + 2, s2[0]))
        await pilot.pause()
        sl._paint()
        assert counts == {"render_line": 0, "refresh": 0}
        assert "Moved task" in str(sl.render())
        assert "u undo" in str(sl.render())

        # 3. Clearing outcome allows subsequent hover on t2 to echo cleanly
        app._clear_outcome()
        await pilot.pause()
        await pilot.hover(board, offset=(s2[1] + 3, s2[0]))
        await pilot.pause()
        assert "Alpha Doing" in str(sl.render())

        # 4. Empty canvas clears hover echo
        await pilot.hover(board, offset=(2, 0))
        await pilot.pause()
        assert str(sl.render()).strip() == ""

        # 5. Pointer leave clears hover echo
        await pilot.hover(board, offset=(s1[1] + 2, s1[0]))
        await pilot.pause()
        assert "Alpha Backlog" in str(sl.render())
        board.on_leave(events.Leave(board))
        await pilot.pause()
        assert str(sl.render()).strip() == ""

        # 6. Board refresh / view switch clears stale hover echo
        await pilot.hover(board, offset=(s1[1] + 2, s1[0]))
        await pilot.pause()
        assert "Alpha Backlog" in str(sl.render())
        await pilot.press("3")
        await pilot.pause()
        assert str(sl.render()).strip() == ""

        # 7. Hovering chip and setup targets echoes summaries without repainting BoardView
        await pilot.press("4")
        await pilot.pause()
        kz = _find_span(app._hit_map, "chip", "collapse_toggle")
        assert kz is not None
        await pilot.hover(board, offset=(kz[1] + 1, kz[0]))
        await pilot.pause()
        assert "done rail" in str(sl.render())

        await pilot.press("0")
        await pilot.pause()
        sr = _find_span(app._hit_map, "setup", (0, 0))
        assert sr is not None
        await pilot.hover(board, offset=(4, sr[0]))
        await pilot.pause()
        assert "setup row" in str(sl.render())

    # 8. Stage Gantt stage + entry hover targets (and malformed extra['entries']=None safety)
    sb, sp1, _sp2, _st1 = _staged_board(tmp_path)
    app_s = TaskboardApp(board_path=str(sb.path))
    async with app_s.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        sl_s = app_s.query_one("#statusline", ribbon.StatusLine)
        board_s = app_s.query_one("#board")
        st_sp = _find_span(app_s._hit_map, "stage", ("stage", sp1.id, "s1"))
        en_sp = _find_span(app_s._hit_map, "entry", ("entry", sp1.id, "rb1"))
        assert st_sp is not None and en_sp is not None
        await pilot.hover(board_s, offset=(4, st_sp[0]))
        await pilot.pause()
        assert "stage · Build" in str(sl_s.render())
        await pilot.hover(board_s, offset=(4, en_sp[0]))
        await pilot.pause()
        assert "roadblock · Staging firewall open" in str(sl_s.render())

        # Malformed entries=None must never raise TypeError on hover
        app_s.board.project_by_id(sp1.id).extra["entries"] = None
        app_s._last_hover_hit = None
        app_s._board_hover(4, en_sp[0])
        await pilot.pause()
        assert str(sl_s.render()).strip() == ""


async def test_tc_8305_llr_6403_5_hostile_right_click_hover_clamping_and_markup(tmp_path):
    """TC-8305 (LLR-6403.5): hostile titles stay markup-inert, ContextMenu clamps on narrow terminals, overlays block right-click/hover, and bool/OOB coords are rejected."""
    ctx_cls = getattr(modals, "ContextMenu", None)
    assert ctx_cls is not None, "modals.ContextMenu missing"
    hostile = "Bad\x07 [red][@click=app.quit]x[/]"
    b, p1, p2, tasks = _board(tmp_path, title1=hostile)
    t1 = tasks[0]

    # 1. Narrow terminal (40x14): hostile title + right-click near corner clamps strictly inside bounds
    app_n = TaskboardApp(board_path=str(b.path))
    async with app_n.run_test(size=(40, 14)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        board = app_n.query_one("#board")
        sl = app_n.query_one("#statusline", ribbon.StatusLine)
        s1 = _find_span(app_n._hit_map, "task", t1.id)
        assert s1 is not None

        # Hover over hostile title strips \x07 and keeps bracket text literal
        await pilot.hover(board, offset=(s1[1] + 2, s1[0]))
        await pilot.pause()
        painted_sl = str(sl.render())
        assert "\x07" not in painted_sl
        assert "[red]" in painted_sl

        # Right-click near bottom-right clamps ContextMenu completely inside (40, 14)
        assert app_n._board_context_menu(s1[1] + 2, s1[0], 999, 999) is True
        await pilot.pause()
        assert isinstance(app_n.screen, ctx_cls)
        reg = app_n.screen.query_one("#ctx-box").region
        assert 0 <= reg.x and reg.right <= 40
        assert 0 <= reg.y and reg.bottom <= 14
        title_txt = str(app_n.screen.query_one("#ctx-title").render())
        assert "\x07" not in title_txt
        assert "[red]" in title_txt
        await pilot.press("escape")
        await pilot.pause()

    # 2. Overlay guards + empty canvas + bool/negative coords
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(130, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        board = app.query_one("#board")
        sl = app.query_one("#statusline", ribbon.StatusLine)
        app.selected_task_id = t1.id
        app.refresh_view()
        await pilot.pause()
        s1 = _find_span(app._hit_map, "task", t1.id)
        s2 = _find_span(app._hit_map, "task", tasks[1].id)
        assert s1 is not None and s2 is not None

        # Empty header right-click returns False
        assert app._board_context_menu(2, 0, 2, 0) is False

        # Bool / negative synthetic coords (SimpleNamespace bypasses Textual int coercion) on unselected t2
        board.on_click(SimpleNamespace(button=3, x=True, y=s2[0], screen_x=0, screen_y=0, chain=1, stop=lambda: None))
        board.on_click(SimpleNamespace(button=True, x=s2[1] + 2, y=s2[0], screen_x=0, screen_y=0, chain=1, stop=lambda: None))
        board.on_mouse_move(SimpleNamespace(x=True, y=-1))
        await pilot.pause()
        assert app.selected_task_id == t1.id
        assert len(app.screen_stack) == 1

        # Blocked behind Notice Tray (y), Project Info drawer (D), WhenStrip (d), and modal (enter) for BOTH right-click and hover
        for key in ("y", "D", "d", "enter"):
            await pilot.press(key)
            await pilot.pause()
            assert app._board_context_menu(s1[1] + 2, s1[0], 10, 10) is False
            app._board_hover(s1[1] + 2, s1[0])
            await pilot.pause()
            assert "[red]" not in str(sl.render())
            await pilot.press("escape")
            await pilot.pause()


async def test_tc_8306_llr_6404_1_clickable_counter_and_undo_suffix(tmp_path):
    """TC-8306 (LLR-6404.1): left-clicking visible Counter opens tray and active undo suffix invokes undo; non-suffix/padding/hidden/modal clicks ignored."""
    span_fn = getattr(ribbon, "undo_suffix_span", None)
    assert callable(span_fn), "ribbon.undo_suffix_span missing"
    # 1. Pure undo_suffix_span checks including CJK and narrow widths
    for text, w in [("Moved to Done", 60), ("日本語タスク名", 20), ("Short", 12)]:
        rendered = ribbon.format_outcome(text, True, w).plain
        sp = span_fn(text, True, w)
        assert sp is not None
        x0, x1 = sp
        assert 0 <= x0 < x1 <= w
        assert rendered[len(rendered) - len(ribbon.SUFFIX):] == ribbon.SUFFIX
        assert views.vis(rendered[:len(rendered) - len(ribbon.SUFFIX)]) == x0
    assert span_fn("Moved", False, 60) is None
    assert span_fn("Moved", True, 0) is None
    assert span_fn("Moved", True, True) is None

    # 2. Live app: undo suffix click and counter click
    b, p1, p2, tasks = _board(tmp_path)
    t1 = tasks[0]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = t1.id
        app.refresh_view()
        await pilot.pause()
        sl = app.query_one("#statusline", ribbon.StatusLine)
        cnt = app.query_one("#counter", ribbon.Counter)
        pad_l = sl.styles.padding.left

        # Counter hidden click is ignored when tray has zero notices
        app.tray.notices.clear()
        app._tray_changed()
        await pilot.pause()
        assert cnt.display is False
        ev_hid = events.Click(cnt, 1, 0, 0, 0, 1, False, False, False, 1, 28)
        await cnt.on_click(ev_hid)
        await pilot.pause()
        assert app._tray_open is False

        # Hover echo (no active outcome) does not trigger undo
        sl.set_hover("Alpha Backlog · Backlog")
        await pilot.pause()
        orig_due = app.board.task_by_id(t1.id).due_date
        await pilot.click("#statusline", offset=(pad_l + 2, 0))
        await pilot.pause()
        assert app.board.task_by_id(t1.id).due_date == orig_due

        # Make undoable change with status-line outcome: due_bump (+1d)
        await pilot.press("+")
        await pilot.pause()
        changed_due = app.board.task_by_id(t1.id).due_date
        assert changed_due != orig_due
        assert sl.outcome[1] is True
        sp = span_fn(sl.outcome[0], True, sl._content_width())
        assert sp is not None

        # Clicking left padding, outcome text BEFORE suffix, or right-clicking suffix does NOT undo
        await pilot.click("#statusline", offset=(0, 0))
        await pilot.click("#statusline", offset=(pad_l + 1, 0))
        await pilot.click("#statusline", offset=(pad_l + sp[0] + 2, 0), button=3)
        await pilot.pause()
        assert app.board.task_by_id(t1.id).due_date == changed_due

        # Clicking behind modal is blocked
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        ev_mod = events.Click(sl, pad_l + sp[0] + 1, 0, 0, 0, 1, False, False, False, pad_l + sp[0] + 1, 28)
        await sl.on_click(ev_mod)
        await pilot.pause()
        assert app.board.task_by_id(t1.id).due_date == changed_due
        await pilot.press("escape")
        await pilot.pause()

        # Clicking inside " · u undo" invokes undo and reverts due_date
        await pilot.click("#statusline", offset=(pad_l + sp[0] + 2, 0))
        await pilot.pause()
        assert app.board.task_by_id(t1.id).due_date == orig_due

        # Populate a notice so #counter becomes visible; left-click toggles tray
        app.tray.record(Notice(at=datetime(2026, 12, 18, 9, 0), severity="warn",
                               source="sync", text="Follow-up overdue",
                               board="board", target=None, undo=False, seen=False))
        app._tray_changed()
        await pilot.pause()
        assert cnt.display is True and cnt.cells > 0
        cpad = cnt.styles.padding.left

        # Right-click and padding click ignored
        await pilot.click("#counter", offset=(cpad + 1, 0), button=3)
        await pilot.click("#counter", offset=(0, 0))
        await pilot.pause()
        assert app._tray_open is False

        # Blocked behind WhenStrip
        await pilot.press("d")
        await pilot.pause()
        await pilot.click("#counter", offset=(cpad + 1, 0))
        await pilot.pause()
        assert app._tray_open is False
        await pilot.press("escape")
        await pilot.pause()

        # Left-click on visible #counter opens tray, second click closes it
        await pilot.click("#counter", offset=(cpad + 1, 0))
        await pilot.pause()
        assert app._tray_open is True
        await pilot.click("#counter", offset=(cpad + 1, 0))
        await pilot.pause()
        assert app._tray_open is False


def test_tc_8307_llr_6404_2_renderer_header_and_rail_chip_spans(tmp_path):
    """TC-8307 (LLR-6404.2): renderer records exact header and done-rail chip spans with byte-identical output and zero phantom ellipsis spans."""
    b, p1, p2, tasks = _board(tmp_path)
    t1 = tasks[0]
    sb, sp1, sp2, st1 = _staged_board(tmp_path)

    # 1. Classic Gantt with focus + staged_hint + multi-board chip
    sb.label = ("Alpha Board", "sky")
    hm_g: dict = {}
    f_none = views.render_view("gantt", sb, False, st1.id, today=TODAY, width=118, height=30,
                               gantt_presentation="tasks", gantt_focus=sp1.id, hit_map=None)
    f_hit = views.render_view("gantt", sb, False, st1.id, today=TODAY, width=118, height=30,
                              gantt_presentation="tasks", gantt_focus=sp1.id, hit_map=hm_g)
    assert f_hit.plain == f_none.plain and f_hit.spans == f_none.spans
    assert all(not getattr(sp.style, "meta", None) for sp in f_hit.spans)
    row0 = f_hit.plain.splitlines()[0]
    fc = _find_span(hm_g, "chip", "focus_exit")
    tc = _find_span(hm_g, "chip", "toggle_presentation")
    assert fc is not None and fc[0] == 0 and "focused: Launch" in row0[fc[1]:fc[2]]
    assert tc is not None and tc[0] == 0 and "⇥ stages" in row0[tc[1]:tc[2]]

    # 1b. Filtered-out focus in classic Gantt still emits focus_exit chip
    hm_gf: dict = {}
    f_gf = views.render_view("gantt", sb, False, st1.id, today=TODAY, width=118, height=30,
                             gantt_presentation="tasks", gantt_focus="missing-proj", hit_map=hm_gf)
    fcf = _find_span(hm_gf, "chip", "focus_exit")
    assert fcf is not None and "(focused)" in f_gf.plain.splitlines()[0][fcf[1]:fcf[2]]

    # 2. Stage Gantt with unstaged project + lens chip
    sb.label = ("#ops · 2 boards", "lens")
    hm_s: dict = {}
    f_s = views.render_view("gantt", sb, False, st1.id, today=TODAY, width=140, height=30,
                            gantt_presentation="stages", stage_sel=("task", st1.id), hit_map=hm_s)
    st_chip = _find_span(hm_s, "chip", "toggle_presentation")
    assert st_chip is not None and st_chip[0] == 0
    assert "⇥ all" in f_s.plain.splitlines()[0][st_chip[1]:st_chip[2]]

    # 3. Kanban grouped: focus chip on row 0, done rail chip on row 1 (expanded, collapsed, empty focused, search overlay)
    b.label = ("Alpha Board", "sky")
    hm_k: dict = {}
    f_k0 = views.render_view("kanban", b, False, t1.id, today=TODAY, width=118, height=30,
                             presentation="grouped", kanban_focus=p1.id, hit_map=None)
    f_k = views.render_view("kanban", b, False, t1.id, today=TODAY, width=118, height=30,
                            presentation="grouped", kanban_focus=p1.id, hit_map=hm_k)
    assert f_k.plain == f_k0.plain and f_k.spans == f_k0.spans
    k_lines = f_k.plain.splitlines()
    kf = _find_span(hm_k, "chip", "focus_exit")
    kz = _find_span(hm_k, "chip", "collapse_toggle")
    assert kf is not None and kf[0] == 0 and "focus: Alpha" in k_lines[0][kf[1]:kf[2]]
    assert kz is not None and kz[0] == 1 and "✓" in k_lines[1][kz[1]:kz[2]]

    # Collapsed done rail keeps clickable chip on row 1
    hm_kc: dict = {}
    f_kc = views.render_view("kanban", b, False, t1.id, today=TODAY, width=118, height=30,
                             presentation="grouped", kanban_collapsed=True, hit_map=hm_kc)
    kzc = _find_span(hm_kc, "chip", "collapse_toggle")
    assert kzc is not None and kzc[0] == 1 and "✓" in f_kc.plain.splitlines()[1][kzc[1]:kzc[2]]

    # Empty focused project still emits row-0 focus chip and row-1 collapse chip
    p_empty = Project("Empty", "green")
    b_empty = Board([p_empty], [], tmp_path / "empty.json", phases=["Backlog", "Done"])
    hm_ke: dict = {}
    views.render_view("kanban", b_empty, False, None, today=TODAY, width=118, height=24,
                      presentation="grouped", kanban_focus=p_empty.id, hit_map=hm_ke)
    assert _find_span(hm_ke, "chip", "focus_exit") is not None
    assert _find_span(hm_ke, "chip", "collapse_toggle") is not None

    # Search overlay keeps row-0 focus chip at y=0 and shifts row-1 done-rail chip to y=3
    hm_kq: dict = {}
    f_kq = views.render_view("kanban", b, False, t1.id, today=TODAY, width=118, height=30,
                             presentation="grouped", kanban_focus=p1.id, search_query="Alpha",
                             hit_map=hm_kq)
    assert _find_span(hm_kq, "chip", "focus_exit")[0] == 0
    kzq = _find_span(hm_kq, "chip", "collapse_toggle")
    assert kzq is not None and kzq[0] == 3 and "✓" in f_kq.plain.splitlines()[3][kzq[1]:kzq[2]]

    # Narrow truncation: unconditional ellipsis exclusion on both fully dropped (w=31) and partially clamped (w=40) chips
    hm_kn: dict = {}
    f_kn = views.render_view("kanban", b, False, t1.id, today=TODAY, width=31, height=24,
                             presentation="grouped", kanban_focus=p1.id, hit_map=hm_kn)
    row0_n = f_kn.plain.splitlines()[0]
    assert "…" in row0_n
    assert views.hit_at(hm_kn, views.vis(row0_n[:row0_n.index("…")]), 0) is None

    hm_kp: dict = {}
    f_kp = views.render_view("kanban", b, False, t1.id, today=TODAY, width=40, height=24,
                             presentation="grouped", kanban_focus=p1.id, hit_map=hm_kp)
    row0_p = f_kp.plain.splitlines()[0]
    assert "…" in row0_p
    fcp = _find_span(hm_kp, "chip", "focus_exit")
    assert fcp is not None and fcp[2] == 39
    assert views.hit_at(hm_kp, 39, 0) is None

    # CJK and bracketed [v2] project name display-cell alignment
    p_cjk = Project("計画 [v2]", "green")
    t_cjk = Task("Work", p_cjk.id, "Backlog", "normal")
    b_cjk = Board([p_cjk], [t_cjk], tmp_path / "cjk.json", phases=["Backlog", "Done"])
    b_cjk.label = ("日本語 [v1]", "sky")
    hm_cjk: dict = {}
    f_cjk = views.render_view("kanban", b_cjk, False, t_cjk.id, today=TODAY, width=118, height=24,
                              presentation="grouped", kanban_focus=p_cjk.id, hit_map=hm_cjk)
    fc_cjk = _find_span(hm_cjk, "chip", "focus_exit")
    row0_cjk = f_cjk.plain.splitlines()[0]
    assert fc_cjk is not None
    expected_chip = " · focus: 計画 [v2]"
    chip_start_cells = views.vis(row0_cjk[:row0_cjk.index(expected_chip)])
    assert fc_cjk[1] == chip_start_cells and fc_cjk[2] == chip_start_cells + views.vis(expected_chip)

    # 4. Kanban lanes focus chip on row 0
    hm_kl: dict = {}
    f_kl = views.render_view("kanban", b, False, t1.id, today=TODAY, width=118, height=30,
                             presentation="lanes", kanban_focus=p1.id, hit_map=hm_kl)
    klf = _find_span(hm_kl, "chip", "focus_exit")
    assert klf is not None and klf[0] == 0 and "focus: Alpha" in f_kl.plain.splitlines()[0][klf[1]:klf[2]]


async def test_tc_8308_llr_6404_3_chip_click_dispatch_and_allowlist(tmp_path):
    """TC-8308 (LLR-6404.3): clicking focus chip clears focus without eating search_query or double-firing; layout/collapse chips toggle; non-allowlisted chips rejected."""
    sb, sp1, sp2, st1 = _staged_board(tmp_path)
    app = TaskboardApp(board_path=str(sb.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()

        # 1. Focus + search active: clicking focus chip clears focus WITHOUT clearing search_query (F-4)
        app.focused_project_id = sp1.id
        app.search_query = "Ship"
        app.refresh_view()
        await pilot.pause()
        fc = _find_span(app._hit_map, "chip", "focus_exit")
        assert fc is not None and fc[0] == 0
        await pilot.click("#board", offset=(fc[1] + 2, 0), times=2)
        await pilot.pause()
        assert app.focused_project_id is None
        assert app.search_query == "Ship"

        # 2. Done rail header chip (shifted to y=3 under search) toggles kanban_collapsed
        kz = _find_span(app._hit_map, "chip", "collapse_toggle")
        assert kz is not None and kz[0] == 3
        before_col = app.kanban_collapsed
        await pilot.click("#board", offset=(kz[1] + 1, kz[0]))
        await pilot.pause()
        assert app.kanban_collapsed is (not before_col)
        kz2 = _find_span(app._hit_map, "chip", "collapse_toggle")
        assert kz2 is not None
        await pilot.click("#board", offset=(kz2[1] + 1, kz2[0]))
        await pilot.pause()
        assert app.kanban_collapsed is before_col
        app.search_query = None

        # 3. Stage Gantt layout chip toggles stages <-> tasks
        await pilot.press("3")
        await pilot.pause()
        assert app.gantt_presentation == "stages"
        tc1 = _find_span(app._hit_map, "chip", "toggle_presentation")
        assert tc1 is not None
        await pilot.click("#board", offset=(tc1[1] + 2, 0))
        await pilot.pause()
        assert app.gantt_presentation == "tasks"
        tc2 = _find_span(app._hit_map, "chip", "toggle_presentation")
        assert tc2 is not None
        await pilot.click("#board", offset=(tc2[1] + 2, 0))
        await pilot.pause()
        assert app.gantt_presentation == "stages"

        # 4. Injected non-allowlisted or unhashable chip target is rejected
        app._hit_map["rows"][0].append((0, 5, "chip", "quit"))
        assert app._board_click(1, 0, chain=1) is False
        app._hit_map["rows"][0] = [(0, 5, "chip", [])]
        assert app._board_click(1, 0, chain=1) is False


async def test_tc_8309_llr_6404_4_clickable_calendar_modal_days_and_arrows(tmp_path):
    """TC-8309 (LLR-6404.4): CalendarModal single-click moves day, double-click picks (including adjacent-month dim days without drift), and arrows step months."""
    day_at = getattr(modals, "calendar_day_at", None)
    arrow_at = getattr(modals, "calendar_month_arrow_at", None)
    assert callable(day_at), "modals.calendar_day_at missing"
    assert callable(arrow_at), "modals.calendar_month_arrow_at missing"

    # 1. Pure coordinate checks for Dec 2026 (Nov 30 at col 0 row 1, Dec 1 at col 1 row 1)
    assert day_at(2026, 12, 0, 1) == date(2026, 11, 30)
    assert day_at(2026, 12, 3, 1) == date(2026, 12, 1)
    assert day_at(2026, 12, 4, 1) == date(2026, 12, 1)
    title_sample = "‹ December 2026 ›  —  ←→ day · ↑↓ week · [ ] month · t today · enter pick"
    assert arrow_at(title_sample, 0, 0) == -1
    assert arrow_at(title_sample, title_sample.index("›"), 0) == 1
    assert arrow_at(title_sample, title_sample.index("["), 0) == -1
    assert arrow_at(title_sample, title_sample.index("]"), 0) == 1

    # 2. Live CalendarModal clicks (accounting for #cal-grid padding: 0 1)
    b, *_ = _board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        picked: dict[str, str | None] = {}
        app.push_screen(CalendarModal("2026-12-18"), lambda r: picked.__setitem__("v", r))
        await pilot.pause()
        assert isinstance(app.screen, CalendarModal)
        title_w = app.screen.query_one("#cal-title")
        grid_w = app.screen.query_one("#cal-grid")
        t_plain = str(title_w.render())
        assert "December 2026" in t_plain and "[ ] month" in t_plain and "\\" not in t_plain
        assert "‹" in t_plain and "›" in t_plain

        # Click "›" advances to Jan 2027, click "‹" returns to Dec 2026
        tx_next = title_w.content_region.x + t_plain.index("›")
        ty = title_w.content_region.y
        await pilot.click(offset=(tx_next, ty))
        await pilot.pause()
        assert app.screen._sel.year == 2027 and app.screen._sel.month == 1
        t_plain2 = str(title_w.render())
        tx_prev = title_w.content_region.x + t_plain2.index("‹")
        await pilot.click(offset=(tx_prev, ty))
        await pilot.pause()
        assert app.screen._sel.year == 2026 and app.screen._sel.month == 12

        # Single-click Dec 22 (row 4, col 1 -> gx=3, gy=4)
        gx_22 = grid_w.content_region.x + 3
        gy_22 = grid_w.content_region.y + 4
        await pilot.click(offset=(gx_22, gy_22), times=1)
        await pilot.pause()
        assert isinstance(app.screen, CalendarModal)
        assert app.screen._sel == date(2026, 12, 22)

        # Double-click Dec 24 (row 4, col 3 -> gx=9, gy=4) dismisses "2026-12-24"
        await pilot.click(offset=(grid_w.content_region.x + 9, grid_w.content_region.y + 4), times=2)
        await pilot.pause()
        assert picked.get("v") == "2026-12-24"

        # Double-click out-of-month dim day Nov 30 (gx=0, gy=1 in Dec 2026) picks "2026-11-30" without drift (F-1)
        picked2: dict[str, str | None] = {}
        app.push_screen(CalendarModal("2026-12-18"), lambda r: picked2.__setitem__("v", r))
        await pilot.pause()
        grid_w2 = app.screen.query_one("#cal-grid")
        await pilot.click(offset=(grid_w2.content_region.x, grid_w2.content_region.y + 1), times=2)
        await pilot.pause()
        assert picked2.get("v") == "2026-11-30"

    # 3. 6-week -> 5-week bottom-row adjacent-month double-click at odd height (118, 31) (F-12)
    app_odd = TaskboardApp(board_path=str(b.path))
    async with app_odd.run_test(size=(118, 31)) as pilot:
        await pilot.pause()
        picked3: dict[str, str | None] = {}
        app_odd.push_screen(CalendarModal("2026-11-15"), lambda r: picked3.__setitem__("v", r))
        await pilot.pause()
        grid_w3 = app_odd.screen.query_one("#cal-grid")
        # Nov 2026 has 6 weeks; row 6 col 1 (gx=3, gy=6) is trailing 2026-12-01
        await pilot.click(offset=(grid_w3.content_region.x + 3, grid_w3.content_region.y + 6), times=2)
        await pilot.pause()
        assert picked3.get("v") == "2026-12-01"

    # 4. Scrolled CalendarModal at compact (60, 10) still maps visible day clicks accurately
    app_sc = TaskboardApp(board_path=str(b.path))
    async with app_sc.run_test(size=(60, 10)) as pilot:
        await pilot.pause()
        app_sc.push_screen(CalendarModal("2026-12-18"))
        await pilot.pause()
        cal_sc = app_sc.screen
        box_sc = cal_sc.query_one("#cal-box")
        box_sc.scroll_to(y=2, animate=False)
        await pilot.pause()
        grid_sc = cal_sc.query_one("#cal-grid")
        # Click visible day Dec 24 (gx=9, gy=4) after scrolling #cal-box
        target_y = grid_sc.content_region.y + 4
        assert box_sc.content_region.y <= target_y < box_sc.content_region.bottom
        await pilot.click(offset=(grid_sc.content_region.x + 9, target_y), times=1)
        await pilot.pause()
        assert cal_sc._sel == date(2026, 12, 24)


async def test_tc_8310_llr_6404_5_calendar_and_status_hostile_clicks_ignored(tmp_path):
    """TC-8310 (LLR-6404.5): CalendarModal and StatusRow reject bool/negative/OOB coords, weekday headers, gaps, scrolled-off titles, and non-left clicks."""
    day_at = getattr(modals, "calendar_day_at", None)
    arrow_at = getattr(modals, "calendar_month_arrow_at", None)
    assert callable(day_at) and callable(arrow_at)

    # 1. Pure hostile coordinate rejection
    assert day_at(2026, 12, 0, 0) is None
    assert day_at(2026, 12, 2, 1) is None
    assert day_at(2026, 12, -1, 1) is None
    assert day_at(2026, 12, 0, -1) is None
    assert day_at(2026, 12, 21, 1) is None
    assert day_at(2026, 12, 0, 99) is None
    assert day_at(2026, 12, True, 1) is None
    assert day_at(2026, 12, 3, False) is None
    assert arrow_at("‹ Dec 2026 ›", 0, 1) is None
    assert arrow_at("‹ Dec 2026 ›", True, 0) is None
    assert arrow_at("‹ Dec 2026 ›", -1, 0) is None
    assert arrow_at("‹ Dec 2026 ›", 3, 0) is None

    # 2. Live CalendarModal hostile clicks + scrolled-off #cal-title at compact (60, 10)
    b, *_ = _board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(60, 10)) as pilot:
        await pilot.pause()
        app.push_screen(CalendarModal("2026-12-18"))
        await pilot.pause()
        cal = app.screen
        assert isinstance(cal, CalendarModal)
        grid_w = cal.query_one("#cal-grid")
        # Weekday header click, gap click, left padding click, right-click on day
        await pilot.click(offset=(grid_w.content_region.x, grid_w.content_region.y))
        await pilot.click(offset=(grid_w.content_region.x + 2, grid_w.content_region.y + 1))
        await pilot.click(offset=(grid_w.region.x, grid_w.content_region.y + 1))
        await pilot.click(offset=(grid_w.content_region.x + 3, grid_w.content_region.y + 1), button=3)
        await pilot.pause()
        assert cal._sel == date(2026, 12, 18)
        assert isinstance(app.screen, CalendarModal)

        # Scroll #cal-box down so #cal-title scrolls above box.content_region (F-3)
        box = cal.query_one("#cal-box")
        box.scroll_to(y=2, animate=False)
        await pilot.pause()
        title_w = cal.query_one("#cal-title")
        assert title_w.content_region.y < box.content_region.y
        await pilot.click(offset=(title_w.content_region.x, title_w.content_region.y))
        await pilot.pause()
        assert cal._sel == date(2026, 12, 18)

        # Synthetic bool coords on CalendarModal (SimpleNamespace avoids Textual int coercion)
        cal.on_click(SimpleNamespace(button=True, x=0, y=0, screen_x=True, screen_y=0, chain=1, stop=lambda: None))
        await pilot.pause()
        assert cal._sel == date(2026, 12, 18)
        await pilot.press("escape")
        await pilot.pause()

        # 3. Synthetic bool and vpad coords on StatusLine and Counter (with counter visible)
        app.tray.record(Notice(at=datetime(2026, 12, 18, 9, 0), severity="warn",
                               source="sync", text="Follow-up", board="board",
                               target=None, undo=False, seen=False))
        app._tray_changed()
        await pilot.pause()
        sl = app.query_one("#statusline", ribbon.StatusLine)
        cnt = app.query_one("#counter", ribbon.Counter)
        assert cnt.display is True and cnt.cells > 0
        await sl.on_click(SimpleNamespace(button=1, x=True, y=False, stop=lambda: None))
        await sl.on_click(events.Click(sl, 1, 1, 0, 0, 1, False, False, False, 0, 0))
        await cnt.on_click(SimpleNamespace(button=1, x=True, y=0, stop=lambda: None))
        await cnt.on_click(SimpleNamespace(button=True, x=1, y=0, stop=lambda: None))
        await cnt.on_click(events.Click(cnt, 1, 1, 0, 0, 1, False, False, False, 0, 0))
        assert app._tray_open is False
