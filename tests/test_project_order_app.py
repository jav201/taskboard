"""incT2 — kanban project order: the app through keys (pilot) tests.

US-5602 · HLR-5611..5619 · AT-5611..AT-5619 · TC-5944..TC-5960, TC-5965..TC-5968,
TC-5970..TC-5975.

Every expected order, notice, refusal, propagation value, selection fact and
key-seat row is read from the committed examples
(`.dev-flow/2026-12-17-batch-01/incT2/examples/examples.json`).  Every arm drives
a real `TaskboardApp` in `run_test` over a board written to `tmp_path`; the new
`Board.move_project`/`action_project_move` names are never imported at module
level, so the base tree collects every node and fails it RED on an assertion.
"""
from __future__ import annotations

import importlib
import re

from textual.widgets import Button, Input, OptionList

from project_order_fixture import (EXAMPLES, archived_positions, ids, make_archived_pair,
                                   make_board, make_duplicate_board, make_tall_matrix_board,
                                   names)
from taskboard.app import TaskboardApp
from taskboard.models import Board, Project

SIZE = (118, 30)


def _need(module_name: str, symbol: str):
    mod = importlib.import_module(module_name)
    obj = getattr(mod, symbol, None)
    assert obj is not None, f"{module_name}.{symbol} is missing"
    return obj


def _move(board, project_id, delta: int) -> bool:
    cls = _need("taskboard.models", "Board")
    fn = getattr(cls, "move_project", None)
    assert callable(fn), "Board.move_project is missing"
    return fn(board, project_id, delta)


def _app(path) -> TaskboardApp:
    return TaskboardApp(board_path=str(path), team_sync_interval=1e9)


async def _settle(pilot, n: int = 2):
    for _ in range(n):
        await pilot.pause()


async def _press(pilot, *keys):
    for key in keys:
        await pilot.press(key)
        await _settle(pilot)


async def _select(app, pilot, tid):
    app.selected_task_id = tid
    app.refresh_view()
    await _settle(pilot)


async def _enter_kanban(pilot, app, tid=None):
    await _settle(pilot)
    await _press(pilot, "4")
    if tid is not None:
        await _select(app, pilot, tid)


def _notes_since(app, before: int) -> list[tuple[str, str | None, object]]:
    return [(str(n.message), n.title, n.markup) for n in list(app._notifications)[before:]]


def _assert_notice(app, before: int, message: str, *, title: str = "Order"):
    notes = _notes_since(app, before)
    assert notes, "no notification was shown"
    for _msg, ntitle, markup in notes:
        assert ntitle == title, (ntitle, notes)
        assert markup is False, (markup, notes)
    assert any(msg == message for msg, _t, _m in notes), (message, notes)


def _status(app) -> str:
    """incS3: main-screen outcomes live on the status line (I-S3-1)."""
    widget = app.query_one("#statusline")
    rendered = widget.render()
    return getattr(rendered, "plain", str(rendered))


def _assert_outcome(app, before: int, message: str):
    """The exact move/undo outcome is on the status line, not a toast."""
    from taskboard.ribbon import format_outcome
    widget = app.query_one("#statusline")
    suffix = " · u undo"
    undo = message.endswith(suffix)
    raw = message[:-len(suffix)] if undo else message
    assert widget.outcome == (raw, undo), widget.outcome
    width = widget.content_size.width or max(0, widget.size.width - 2)
    assert _status(app) == format_outcome(raw, undo, width).plain, _status(app)
    assert _notes_since(app, before) == [], _notes_since(app, before)


def _painted(app) -> list[str]:
    return str(app.query_one("#board").render()).split("\n")


def _row_labels(app) -> list[str]:
    out = []
    for line in _painted(app):
        if line.startswith("▐ "):
            out.append(line.split("│", 1)[0].rstrip())
    return out


def _band_names(app, all_names) -> list[str]:
    out = []
    for line in _painted(app):
        if line.startswith("▐ "):
            text = line[2:]
            match = next((n for n in all_names if text.startswith(n)), None)
            if match is not None:
                out.append(match)
    return out


def _gantt_group_names(app, all_names) -> list[str]:
    out = []
    for line in _painted(app):
        if line.startswith(("▾ ", "▸ ")):
            text = line[2:]
            match = next((n for n in all_names if text.startswith(n)), None)
            if match is not None:
                out.append(match)
    return out


def _names_in_order(text: str, wanted: list[str]) -> list[str]:
    present = [(text.index(name), name) for name in wanted if name in text]
    return [name for _pos, name in sorted(present)]


def _snapshot(app, path):
    return (ids(app.board), path.read_bytes(), path.stat().st_mtime_ns,
            len(app._undo_stack), app.selected_task_id, app.view_mode,
            app.kanban_presentation, app.kanban_group, dict(app._line_map))


# --------------------------------------------------------------------------- #
# HLR-5612 — the selected card's project (TC-5944..TC-5947)
# --------------------------------------------------------------------------- #
async def test_TC_5944_every_kanban_card_kind_resolves_its_project(tmp_path):
    """TC-5944 (HLR-5612, LLR-5612.1) — open, done-rail, high-band, matrix, lanes, archived task."""
    ex = EXAMPLES
    cards = ex["cards"]
    arms = [
        ("open_card", "K", 0, False, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("done_rail_title", "K", 0, False, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("high_band_card", "J", 0, False, ex["high_band"]["order_after"], ex["high_band"]["message"]),
        ("matrix_row", "K", 1, False, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("lanes_card", "K", 2, False, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("archived_task_in_active_project", "K", 0, True, ex["orders"]["app_up"],
         ex["messages"]["outcome_up"]),
    ]
    for kind, key, tabs, show_archived, expected_order, expected_msg in arms:
        board = make_board(tmp_path, name=f"{kind}.json")
        app = _app(board.path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await _settle(pilot)
            await _press(pilot, "4")
            if show_archived:
                await _press(pilot, "v")
            for _ in range(tabs):
                await _press(pilot, "tab")
            await _select(app, pilot, cards[kind]["task"])
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == expected_order, (kind, ids(app.board))
            _assert_outcome(app, before, expected_msg)


async def test_TC_5945_inbox_and_ghost_cards_refuse_to_move(tmp_path):
    """TC-5945 (LLR-5612.2) — Inbox and ghost-project cards show messages.inbox, unchanged."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="inbox.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        for kind in ("inbox_task", "ghost_project_task"):
            await _select(app, pilot, ex["cards"][kind]["task"])
            for key in ("K", "J"):
                before = len(app._notifications)
                await _press(pilot, key)
                assert ids(app.board) == ex["orders"]["initial"]
                _assert_notice(app, before, ex["cards"][kind]["refusal"])
    for key in ("inbox", "missing"):
        case = ex["refusals"][key]
        fresh = make_board(tmp_path, name=f"{key}.json")
        assert ids(fresh) == case["order"]
        assert _move(fresh, case["project_id"], case["delta"]) is case["ok"]
        assert ids(fresh) == case["order"]


async def test_TC_5946_no_selection_refuses(tmp_path):
    """TC-5946 (LLR-5612.3) — no selected card shows messages.none; nothing changes."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="none.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        app.selected_task_id = None
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_notice(app, before, ex["messages"]["none"])
    empty = make_board(tmp_path, name="empty.json", tasks=[])
    app2 = _app(empty.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2)
        assert app2.selected_task_id is None
        before = len(app2._notifications)
        await _press(pilot, "K")
        assert ids(app2.board) == ex["orders"]["initial"]
        _assert_notice(app2, before, ex["messages"]["none"])


async def test_TC_5947_search_filter_moves_in_the_real_board_order(tmp_path):
    """TC-5947 (LLR-5612.4) — with `inicio` active, K moves in the real board order."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="search.json")
    views = importlib.import_module("taskboard.views")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        query = ex["search"]["query"]
        await _press(pilot, "/")
        assert type(app.screen).__name__ == "SearchPrompt"
        app.screen.query_one("#f-text", Input).value = query
        app.screen.query_one("#save", Button).press()
        await _settle(pilot)
        assert app.search_query == query
        filtered_before = [p.id for p in views.filtered_board(app.board, query, False).projects]
        assert filtered_before == ex["search"]["filtered_projects_before"]
        assert ids(app.board) == ex["search"]["real_order_before"]
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["search"]["real_order_after"]
        filtered_after = [p.id for p in views.filtered_board(app.board, query, False).projects]
        assert filtered_after == ex["search"]["filtered_projects_after"]
        _assert_outcome(app, before, ex["messages"]["outcome_up"])


# --------------------------------------------------------------------------- #
# HLR-5613 — refusals at the two ends (TC-5948..TC-5950)
# --------------------------------------------------------------------------- #
async def test_TC_5948_the_first_project_refuses_to_move_up(tmp_path):
    """TC-5948 (LLR-5613.1) — K/shift+up on the first project shows messages.top."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="top.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, "t-portal-1")
        for key in ("K", "shift+up"):
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == ex["orders"]["initial"]
            _assert_notice(app, before, ex["messages"]["top"])


async def test_TC_5949_the_last_project_refuses_to_move_down(tmp_path):
    """TC-5949 (LLR-5613.2) — J/shift+down on the last project shows messages.bottom."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="bottom.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, "t-infra-1")
        for key in ("J", "shift+down"):
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == ex["orders"]["initial"]
            _assert_notice(app, before, ex["messages"]["bottom"])


async def test_TC_5950_refusals_change_nothing(tmp_path):
    """TC-5950 (LLR-5613.3) — six refusals leave order, file, stack, selection and view identical."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="refusals.json")
    path = board.path
    app = _app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        arms = [
            ("t-portal-1", "K", "top", False),
            ("t-infra-1", "J", "bottom", False),
            ("t-inbox", "K", "inbox", False),
            ("t-ghost", "K", "missing", False),
        ]
        refusal_msgs = {"top": "top", "bottom": "bottom", "inbox": "inbox", "missing": "inbox"}
        for tid, key, refusal_key, _archived in arms:
            await _select(app, pilot, tid)
            snap = _snapshot(app, path)
            before = len(app._notifications)
            await _press(pilot, key)
            assert _snapshot(app, path) == snap, (tid, key)
            assert ex["refusals"][refusal_key]["ok"] is False
            _assert_notice(app, before, ex["messages"][refusal_msgs[refusal_key]])
        await _press(pilot, "v")
        await _select(app, pilot, "t-old-1")
        for key in ("K", "J"):
            snap = _snapshot(app, path)
            before = len(app._notifications)
            await _press(pilot, key)
            assert _snapshot(app, path) == snap, key
            _assert_notice(app, before, ex["messages"]["archived"])


# --------------------------------------------------------------------------- #
# HLR-5615 — undo (TC-5955..TC-5958)
# --------------------------------------------------------------------------- #
async def test_TC_5955_one_undo_entry_per_move(tmp_path):
    """TC-5955 (LLR-5615.1) — one entry per move; two moves then two undos."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="undo.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app.board) == ex["undo"]["after_first"]
        assert len(app._undo_stack) == 1
        assert app._undo_stack[-1].get("project_order") == ex["undo"]["initial"]
        await _select(app, pilot, "t-portal-1")
        await _press(pilot, "J")
        assert ids(app.board) == ex["undo"]["after_second"]
        assert len(app._undo_stack) == 2
        assert app._undo_stack[-1].get("project_order") == ex["undo"]["after_first"]
        before = len(app._notifications)
        await _press(pilot, "u")
        assert ids(app.board) == ex["undo"]["one_undo"]
        assert len(app._undo_stack) == 1
        _assert_outcome(app, before, ex["messages"]["undo"])
        before = len(app._notifications)
        await _press(pilot, "u")
        assert ids(app.board) == ex["undo"]["two_undos"]
        assert len(app._undo_stack) == 0
        _assert_outcome(app, before, ex["messages"]["undo"])


async def test_TC_5956_undo_restores_archived_places(tmp_path):
    """TC_5956 (LLR-5615.2) — `u` restores the archived project's place (1 and 2 archived)."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="undo-arch.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["app_up"]
        await _press(pilot, "u")
        assert ids(app.board) == ex["undo"]["initial"]
        assert archived_positions(app.board) == ex["archived_places"]["before"]
        assert ids(Board.load(board.path)) == ex["undo"]["initial"]

    pair = make_archived_pair(tmp_path)
    app2 = _app(pair.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, "t-p3")
        await _press(pilot, "K")
        assert ids(app2.board) == ex["archived_pair"]["after"]
        await _press(pilot, "u")
        assert ids(app2.board) == ex["archived_pair"]["before"]
        assert archived_positions(app2.board) == ex["archived_pair"]["archived_before"]
        assert archived_positions(app2.board) == ex["archived_pair"]["archived_after"]


async def test_TC_5957_undo_restores_stale_and_duplicate_members(tmp_path):
    """TC-5957 (LLR-5615.3) — stale restore keeps new members; duplicate ids keep every object."""
    ex = EXAMPLES
    stale = ex["undo"]["stale"]
    board = make_board(tmp_path, name="stale.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app.board) == ex["undo"]["after_first"]
        recorded = stale["recorded"]
        after_change = stale["after_change"]
        removed = next(x for x in recorded if x not in after_change)
        new_id = next(x for x in after_change if x not in recorded)
        app.board.projects = [p for p in app.board.projects if p.id != removed]
        app.board.projects.append(Project("Nueva", id=new_id))
        assert ids(app.board) == stale["after_change"]
        await _press(pilot, "u")
        assert ids(app.board) == stale["restored"]
        assert ids(Board.load(board.path)) == stale["restored"]

    dup_ex = ex["undo"]["duplicate_ids"]
    dup = make_duplicate_board(tmp_path)
    app2 = _app(dup.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, "t-dup-1")
        await _press(pilot, "J")
        assert len(app2._undo_stack) == 1
        removed = next(x for x in dup_ex["recorded"] if x not in dup_ex["after_change"])
        new_id = next(x for x in dup_ex["after_change"] if x not in dup_ex["recorded"])
        app2.board.projects = [p for p in app2.board.projects if p.id != removed]
        app2.board.projects.append(Project("New", id=new_id))
        assert ids(app2.board) == dup_ex["after_change"]
        await _press(pilot, "u")
        assert ids(app2.board) == dup_ex["restored"]
        assert names(app2.board) == dup_ex["restored_names"]
        reloaded = Board.load(dup.path)
        assert ids(reloaded) == dup_ex["restored"]
        assert names(reloaded) == dup_ex["restored_names"]


async def test_TC_5958_undo_shows_the_project_order_notice(tmp_path):
    """TC-5958 (LLR-5615.4) — the undo notice is messages.undo; no single-task notice."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="undo-notice.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        before = len(app._notifications)
        await _press(pilot, "u")
        _assert_outcome(app, before, ex["messages"]["undo"])
        notes = _notes_since(app, before)
        assert not any("Undone —" in msg for msg, _t, _m in notes), notes
        assert "Undone —" not in _status(app), _status(app)


# --------------------------------------------------------------------------- #
# HLR-5616 — selection and visibility (TC-5959, TC-5960)
# --------------------------------------------------------------------------- #
async def test_TC_5959_selection_stays_on_the_same_task(tmp_path):
    """TC-5959 (LLR-5616.1) — done-rail title, open card and the folded 80×24 F-3 move."""
    ex = EXAMPLES
    sel = ex["selection"]
    board = make_board(tmp_path, name="sel-done.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, sel["selected_task"])
        assert app.selected_task_id == sel["selected_task"]
        await _press(pilot, "K")
        assert app.selected_task_id == sel["after"]
        assert app.board.task_by_id(app.selected_task_id).project_id == sel["project_after"]
        assert ids(app.board) == sel["order_after"]
        assert app.selected_task_id in app._line_map

    board2 = make_board(tmp_path, name="sel-open.json")
    app2 = _app(board2.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, "t-app-1")
        await _press(pilot, "K")
        assert app2.selected_task_id == "t-app-1"
        await _press(pilot, "u")
        assert app2.selected_task_id == "t-app-1"

    folded = sel["folded_80"]
    board3 = make_board(tmp_path, name="sel-folded.json")
    app3 = _app(board3.path)
    async with app3.run_test(size=tuple(folded["size"]), notifications=True) as pilot:
        await _enter_kanban(pilot, app3)
        app3.selected_task_id = folded["selected_before"]
        app3.refresh_view()
        await _settle(pilot)
        assert app3.selected_task_id == folded["selected_after"]
        assert app3._line_map.get(app3.selected_task_id) == folded["row"]
        assert app3.query_one("#viewport").size.height == folded["viewport_height"]


async def test_TC_5960_selection_stays_drawn_and_scrolled(tmp_path):
    """TC-5960 (LLR-5616.2) — tall matrix at 80×24 scrolls row 27 into [7,29); open card stays in view."""
    ex = EXAMPLES
    tall = ex["selection"]["tall_80"]
    board = make_board(tmp_path, name="view.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, "t-app-1")
        await _press(pilot, "K")
        assert app.selected_task_id in app._line_map
        vp = app.query_one("#viewport")
        row = app._line_map[app.selected_task_id]
        top = vp.scroll_offset.y
        assert top <= row < top + vp.size.height

    tall_board = make_tall_matrix_board(tmp_path)
    app2 = _app(tall_board.path)
    async with app2.run_test(size=tuple(tall["size"])) as pilot:
        await _enter_kanban(pilot, app2)
        await _press(pilot, "tab")
        assert app2.kanban_presentation == tall["presentation"]
        await _select(app2, pilot, tall["selected_task"])
        vp = app2.query_one("#viewport")
        assert vp.size.height == tall["viewport_height"]
        assert app2._line_map.get(tall["selected_task"]) == tall["row_before"]
        assert vp.scroll_offset.y == tall["top_before"]
        await _press(pilot, "K")
        assert app2.selected_task_id == tall["selected_task"]
        row = app2._line_map.get(tall["selected_task"])
        top = vp.scroll_offset.y
        assert row == tall["row_after"]
        assert top == tall["top_after"] and top > 0
        assert (top <= row < top + vp.size.height) is tall["in_view"]
        assert (row >= vp.size.height) is tall["row_ge_viewport"]


# --------------------------------------------------------------------------- #
# HLR-5617 — the keys (TC-5965, TC-5966)
# --------------------------------------------------------------------------- #
async def test_TC_5965_K_and_J_and_shift_arrows_move(tmp_path):
    """TC-5965 (LLR-5617.5) — K, J, shift+up and shift+down each move through the pilot."""
    ex = EXAMPLES
    arms = [("K", ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
            ("J", ex["orders"]["app_down"], ex["messages"]["outcome_down"]),
            ("shift+up", ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
            ("shift+down", ex["orders"]["app_down"], ex["messages"]["outcome_down"])]
    for i, (key, expected, message) in enumerate(arms):
        board = make_board(tmp_path, name=f"key-{i}.json")
        app = _app(board.path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == expected, key
            _assert_outcome(app, before, message)


async def test_TC_5966_presentation_K_reorders_without_moving_board(tmp_path):
    """TC-5966 (LLR-5617.6) — the presentation's own K/J stay reorder and never move board.projects."""
    ex = EXAMPLES
    keymap = importlib.import_module("taskboard.keymap")
    for direction in ("up", "down"):
        want = ex["keys"]["presentation"][direction]
        assert any(pair == (want["keys"], want["action"])
                   for row in keymap.PRESENT_KEYS for pair in row.binds), want
    models = importlib.import_module("taskboard.models")
    board = make_board(tmp_path, name="present.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "R")
        assert type(app.screen).__name__ == "PresentScreen"
        await _press(pilot, "3")
        before_present = [p.id for p in models.present_order(app.board)]
        project_id = app.board.task_by_id(app.selected_task_id).project_id
        i = before_present.index(project_id)
        expected_order = list(before_present)
        if i > 0:
            expected_order.insert(i - 1, expected_order.pop(i))
        await _press(pilot, "K")
        assert [p.id for p in models.present_order(app.board)] == expected_order
        assert ids(app.board) == ex["orders"]["initial"]
        reloaded = Board.load(board.path)
        ranks = {p.id: p.present_rank for p in reloaded.projects
                 if p.present_rank is not None}
        assert ranks == {pid: idx for idx, pid in enumerate(expected_order)}


# --------------------------------------------------------------------------- #
# HLR-5618 — durable save, failure, hostile ids and literal names
# --------------------------------------------------------------------------- #
async def test_TC_5967_move_and_undo_write_atomically(tmp_path, monkeypatch):
    """TC-5967 (LLR-5618.1) — write_atomic called once on the move and once on its undo."""
    ex = EXAMPLES
    models = importlib.import_module("taskboard.models")
    board = make_board(tmp_path, name="atomic.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        real = models.write_atomic
        calls = []

        def spy(path, text):
            calls.append(path)
            return real(path, text)

        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", spy)
            await _press(pilot, "K")
            assert len(calls) == 1
            assert ids(app.board) == ex["saved"]["order"]
            assert ids(Board.load(board.path)) == ex["saved"]["reloaded_order"]
            await _press(pilot, "u")
            assert len(calls) == 2
            assert ids(Board.load(board.path)) == ex["orders"]["initial"]


async def test_TC_5968_failed_save_rolls_back(tmp_path, monkeypatch):
    """TC-5968 (LLR-5618.2) — failed move/undo restore memory, stack and file; duplicate rollback."""
    ex = EXAMPLES
    models = importlib.import_module("taskboard.models")
    reason = ex["messages"]["save_failed"][len("The project order could not be saved: "):-1]

    def failing(path, text):
        raise PermissionError(reason)

    board = make_board(tmp_path, name="fail-move.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", failing)
            snap = _snapshot(app, board.path)
            before = len(app._notifications)
            await _press(pilot, "K")
            assert ids(app.board) == ex["orders"]["initial"]
            assert _snapshot(app, board.path)[:4] == snap[:4]
            _assert_notice(app, before, ex["messages"]["save_failed"])

    board2 = make_board(tmp_path, name="fail-undo.json")
    app2 = _app(board2.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app2.board) == ex["undo"]["after_first"]
        assert len(app2._undo_stack) == 1
        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", failing)
            snap = _snapshot(app2, board2.path)
            before = len(app2._notifications)
            await _press(pilot, "u")
            assert ids(app2.board) == ex["undo"]["after_first"]
            assert len(app2._undo_stack) == 1
            assert _snapshot(app2, board2.path)[:4] == snap[:4]
            _assert_notice(app2, before, ex["messages"]["save_failed"])

    dup_ex = ex["undo"]["duplicate_ids"]
    dup = make_duplicate_board(tmp_path)
    app3 = _app(dup.path)
    async with app3.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app3, "t-dup-1")
        await _press(pilot, "J")
        assert len(app3._undo_stack) == 1
        removed = next(x for x in dup_ex["recorded"] if x not in dup_ex["after_change"])
        new_id = next(x for x in dup_ex["after_change"] if x not in dup_ex["recorded"])
        app3.board.projects = [p for p in app3.board.projects if p.id != removed]
        app3.board.projects.append(Project("New", id=new_id))
        assert names(app3.board) == dup_ex["after_change_names"]
        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", failing)
            before = len(app3._notifications)
            await _press(pilot, "u")
            assert ids(app3.board) == dup_ex["after_change"]
            assert names(app3.board) == dup_ex["after_change_names"]
            assert len(app3._undo_stack) == 1
            _assert_notice(app3, before, ex["messages"]["save_failed"])


async def _run_literal_checks(tmp_path, monkeypatch, prefix: str):
    ex = EXAMPLES
    lit = ex["literal"]
    app_name = lit["outcome"].split(" moved up", 1)[0]
    legacy_name = lit["refusal"].split(" is archived", 1)[0]
    portal_name = lit["top"].split(" is already first.", 1)[0]
    infra_name = lit["bottom"].split(" is already last.", 1)[0]
    names_override = {"p-app": app_name, "p-old": legacy_name,
                      "p-portal": portal_name, "p-infra": infra_name}

    board = make_board(tmp_path, name=f"{prefix}-literal.json", names=names_override)
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        await _select(app, pilot, "t-portal-1")
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_notice(app, before, lit["top"])
        await _select(app, pilot, "t-infra-1")
        before = len(app._notifications)
        await _press(pilot, "J")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_notice(app, before, lit["bottom"])
        await _press(pilot, "v")
        await _select(app, pilot, "t-old-1")
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_notice(app, before, lit["refusal"])
        await _select(app, pilot, "t-app-1")
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["app_up"]
        _assert_outcome(app, before, lit["outcome"])

    models = importlib.import_module("taskboard.models")
    reason = lit["save_failed"][len("The project order could not be saved: "):-1]

    def denied(path, text):
        raise PermissionError(reason)

    board2 = make_board(tmp_path, name=f"{prefix}-savefail.json", names=names_override)
    app2 = _app(board2.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, "t-app-1")
        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", denied)
            before = len(app2._notifications)
            await _press(pilot, "K")
            assert ids(app2.board) == ex["orders"]["initial"]
            _assert_notice(app2, before, lit["save_failed"])

    views = importlib.import_module("taskboard.views")
    assert views.clip(lit["long_name"], 40) == lit["clipped_name"]
    board3 = make_board(tmp_path, name=f"{prefix}-long.json",
                        names={"p-portal": lit["long_name"]})
    app3 = _app(board3.path)
    async with app3.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app3, "t-portal-1")
        before = len(app3._notifications)
        await _press(pilot, "K")
        assert ids(app3.board) == ex["orders"]["initial"]
        _assert_notice(app3, before, lit["long_top"])


async def test_TC_5970_literal_names_and_clipping_in_notices(tmp_path, monkeypatch):
    """TC-5970 (LLR-5618.4) — every notice shows the stored name literally, clipped to 40 cells."""
    await _run_literal_checks(tmp_path, monkeypatch, "tc5970")


# --------------------------------------------------------------------------- #
# HLR-5619 — grouping, focus and archived shown (TC-5971..TC-5975)
# --------------------------------------------------------------------------- #
async def test_TC_5971_non_project_grouping_refuses(tmp_path):
    """TC-5971 (LLR-5619.1) — grouped/lanes with priority or horizon show messages.group."""
    ex = EXAMPLES
    specs = {"grouped_priority": (0, 1), "grouped_horizon": (0, 2),
             "lanes_priority": (2, 1), "lanes_horizon": (2, 2)}
    for name, (tabs, groups) in specs.items():
        spec = ex["group_modes"][name]
        board = make_board(tmp_path, name=f"{name}.json")
        app = _app(board.path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await _enter_kanban(pilot, app)
            for _ in range(tabs):
                await _press(pilot, "tab")
            for _ in range(groups):
                await _press(pilot, "g")
            assert app.kanban_presentation == spec["presentation"]
            assert app.kanban_group == spec["group"]
            await _select(app, pilot, ex["fixture"]["selected_task"])
            for key in ("K", "J"):
                before = len(app._notifications)
                await _press(pilot, key)
                assert ids(app.board) == ex["orders"]["initial"], name
                _assert_notice(app, before, spec["message"])


async def test_TC_5972_matrix_allows_the_move(tmp_path):
    """TC-5972 (LLR-5619.2) — matrix with priority grouping still moves the project."""
    ex = EXAMPLES
    spec = ex["group_modes"]["matrix_priority"]
    board = make_board(tmp_path, name="matrix.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        await _press(pilot, "g")
        await _press(pilot, "tab")
        assert app.kanban_presentation == spec["presentation"]
        assert app.kanban_group == spec["group"]
        await _select(app, pilot, ex["fixture"]["selected_task"])
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["app_up"]
        _assert_outcome(app, before, ex["messages"]["outcome_up"])


async def test_TC_5973_focus_moves_among_all_non_archived(tmp_path):
    """TC-5973 (LLR-5619.3) — focused on p-app, K still moves in the full board order."""
    ex = EXAMPLES
    focus = ex["focus"]
    board = make_board(tmp_path, name="focus.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, focus["selected_task"])
        await _press(pilot, "F")
        await _press(pilot, "F")
        assert app.focused_project_id == focus["focused_project"]
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == focus["order_after_up"]
        _assert_outcome(app, before, focus["message"])


async def test_TC_5974_archived_project_card_refuses(tmp_path):
    """TC-5974 (LLR-5619.4) — with `v` on, an archived project's card refuses with messages.archived."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="arch-refuse.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        await _press(pilot, "v")
        assert app.show_archived is True
        await _select(app, pilot, ex["cards"]["archived_project_task"]["task"])
        for key in ("K", "J"):
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == ex["orders"]["initial"]
            _assert_notice(app, before, ex["archived_shown"]["archived_refusal"])
    for key in ("archived", "archived_down"):
        case = ex["refusals"][key]
        fresh = make_board(tmp_path, name=f"{key}.json")
        assert _move(fresh, case["project_id"], case["delta"]) is False
        assert ids(fresh) == case["order"]


async def test_TC_5975_show_archived_active_project_moves(tmp_path):
    """TC-5975 (LLR-5619.5) — `v` on, an active project moves down skipping archived p-old."""
    ex = EXAMPLES
    shown = ex["archived_shown"]
    board = make_board(tmp_path, name="arch-move.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, shown["selected_task"])
        await _press(pilot, "v")
        assert app.show_archived is shown["show_archived"]
        before = len(app._notifications)
        await _press(pilot, "J")
        assert ids(app.board) == shown["order_after_down"]
        assert archived_positions(app.board) == shown["archived_positions"]
        _assert_outcome(app, before, ex["messages"]["outcome_down"])


# --------------------------------------------------------------------------- #
# AT-5611..AT-5619 — acceptance tests through keys
# --------------------------------------------------------------------------- #
async def test_AT_5611_the_move_and_the_file(tmp_path):
    """AT-5611 (HLR-5611, LLR-5611.1-.3) — K/J/shift move, save, reload; incoming archived."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="at5611.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["app_up"]
        assert ids(Board.load(board.path)) == ex["saved"]["reloaded_order"]
        _assert_outcome(app, before, ex["messages"]["outcome_up"])
        before = len(app._notifications)
        await _press(pilot, "J")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_outcome(app, before, ex["messages"]["outcome_down"])
        before = len(app._notifications)
        await _press(pilot, "shift+up")
        assert ids(app.board) == ex["orders"]["app_up"]
        assert ids(Board.load(board.path)) == ex["saved"]["reloaded_order"]
        _assert_outcome(app, before, ex["messages"]["outcome_up"])
        before = len(app._notifications)
        await _press(pilot, "shift+down")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_outcome(app, before, ex["messages"]["outcome_down"])
        await _select(app, pilot, "t-ingest-1")
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["ingest_up_crosses_archived"]
        assert archived_positions(app.board) == ex["archived_places"]["after_app_up"]

    pair = make_archived_pair(tmp_path)
    app2 = _app(pair.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, "t-p3")
        await _press(pilot, "K")
        assert ids(app2.board) == ex["archived_pair"]["after"]
        assert archived_positions(app2.board) == ex["archived_pair"]["archived_after"]


async def test_AT_5612_the_selected_cards_project(tmp_path):
    """AT-5612 (HLR-5612, LLR-5612.1-.4) — every card kind, Inbox/ghost, no selection, search."""
    ex = EXAMPLES
    cards = ex["cards"]
    card_arms = [
        ("open_card", "K", 0, None, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("high_band_card", "J", 0, None, ex["high_band"]["order_after"], ex["high_band"]["message"]),
        ("done_rail_title", "K", 0, None, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("matrix_row", "K", 1, None, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
        ("lanes_card", "K", 2, None, ex["orders"]["app_up"], ex["messages"]["outcome_up"]),
    ]
    for kind, key, tabs, _arch, expected_order, expected_msg in card_arms:
        board = make_board(tmp_path, name=f"at5612-{kind}.json")
        app = _app(board.path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await _enter_kanban(pilot, app)
            for _ in range(tabs):
                await _press(pilot, "tab")
            await _select(app, pilot, cards[kind]["task"])
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == expected_order, kind
            _assert_outcome(app, before, expected_msg)

    board = make_board(tmp_path, name="at5612-inbox.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app)
        for kind in ("inbox_task", "ghost_project_task"):
            await _select(app, pilot, cards[kind]["task"])
            for key in ("K", "J"):
                before = len(app._notifications)
                await _press(pilot, key)
                assert ids(app.board) == ex["orders"]["initial"]
                _assert_notice(app, before, ex["messages"]["inbox"])
        app.selected_task_id = None
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_notice(app, before, ex["messages"]["none"])

    empty = make_board(tmp_path, name="at5612-empty.json", tasks=[])
    app_empty = _app(empty.path)
    async with app_empty.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app_empty)
        before = len(app_empty._notifications)
        await _press(pilot, "K")
        assert ids(app_empty.board) == ex["orders"]["initial"]
        _assert_notice(app_empty, before, ex["messages"]["none"])

    views = importlib.import_module("taskboard.views")
    search_board = make_board(tmp_path, name="at5612-search.json")
    app_search = _app(search_board.path)
    async with app_search.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app_search, ex["fixture"]["selected_task"])
        await _press(pilot, "/")
        app_search.screen.query_one("#f-text", Input).value = ex["search"]["query"]
        app_search.screen.query_one("#save", Button).press()
        await _settle(pilot)
        assert app_search.search_query == ex["search"]["query"]
        assert [p.id for p in views.filtered_board(app_search.board,
                                                   ex["search"]["query"], False).projects] \
            == ex["search"]["filtered_projects_before"]
        before = len(app_search._notifications)
        await _press(pilot, "K")
        assert ids(app_search.board) == ex["search"]["real_order_after"]
        assert [p.id for p in views.filtered_board(app_search.board,
                                                   ex["search"]["query"], False).projects] \
            == ex["search"]["filtered_projects_after"]
        _assert_outcome(app_search, before, ex["messages"]["outcome_up"])


async def test_AT_5613_the_two_ends(tmp_path):
    """AT-5613 (HLR-5613, LLR-5613.1-.3) — both ends refuse and leave everything untouched."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="at5613.json")
    path = board.path
    app = _app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, "t-portal-1")
        for key in ("K", "shift+up"):
            snap = _snapshot(app, path)
            before = len(app._notifications)
            await _press(pilot, key)
            assert _snapshot(app, path) == snap, key
            _assert_notice(app, before, ex["messages"]["top"])
        await _select(app, pilot, "t-infra-1")
        for key in ("J", "shift+down"):
            snap = _snapshot(app, path)
            before = len(app._notifications)
            await _press(pilot, key)
            assert _snapshot(app, path) == snap, key
            _assert_notice(app, before, ex["messages"]["bottom"])


async def test_AT_5614_the_order_propagates(tmp_path):
    """AT-5614 (HLR-5614, LLR-5614.1-.4) — bands, gantt, matrix/lanes painted; ranked/unranked."""
    ex = EXAMPLES
    prop = ex["propagation"]
    present = ex["present"]
    all_names = [ex["fixture"]["names"][pid] for pid in ex["fixture"]["order"]] + ["Inbox"]
    views = importlib.import_module("taskboard.views")
    models = importlib.import_module("taskboard.models")

    board = make_board(tmp_path, name="at5614-ranked.json", ranks=True)
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == present["board_order_after"]
        _assert_outcome(app, before, ex["messages"]["outcome_up"])
        await _settle(pilot)
        assert _band_names(app, all_names) == prop["after"]["kanban_bands"]
        await _press(pilot, "3")
        await _settle(pilot)
        assert _gantt_group_names(app, all_names) == prop["after"]["gantt_groups"]
        await _press(pilot, "4")
        await _press(pilot, "tab")
        await _settle(pilot)
        assert _row_labels(app) == prop["after"]["matrix_rows"]
        await _press(pilot, "tab")
        await _settle(pilot)
        assert _row_labels(app) == prop["after"]["kanban_lanes"]
        await _press(pilot, "R")
        await _press(pilot, "3")
        await _settle(pilot)
        frame = app.screen.query_one("#present-frame").content.plain
        want_names = [ex["fixture"]["names"][pid] for pid in present["order_after"]]
        assert _names_in_order(frame, want_names) == want_names
        reloaded = Board.load(board.path)
        assert {p.id: p.present_rank for p in reloaded.projects} == present["ranks_after"]
        assert present["ranks_after"] == present["ranks_before"]
        assert [p.id for p in models.present_order(reloaded)] == present["order_after"]

    unranked = make_board(tmp_path, name="at5614-unranked.json", ranks=False)
    app2 = _app(unranked.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app2.board) == present["unranked_board_order_after"]
        await _press(pilot, "R")
        await _press(pilot, "3")
        await _settle(pilot)
        frame = app2.screen.query_one("#present-frame").content.plain
        want_names = [ex["fixture"]["names"][pid] for pid in present["unranked_order_after"]]
        assert _names_in_order(frame, want_names) == want_names
        reloaded = Board.load(unranked.path)
        assert {p.id: p.present_rank for p in reloaded.projects} \
            == present["unranked_ranks_after"]
        assert present["unranked_ranks_after"] == present["unranked_ranks_before"]


async def _delete_project_through_app(app, pilot, pid):
    await _press(pilot, "P")
    assert type(app.screen).__name__ == "ProjectPicker"
    ol = app.screen.query_one("#proj-list", OptionList)
    ol.highlighted = next(i for i, p in enumerate(app.board.projects) if p.id == pid)
    await _press(pilot, "d")
    assert type(app.screen).__name__ == "ConfirmModal"
    app.screen.query_one("#yes", Button).press()
    await _settle(pilot)
    await _press(pilot, "escape")


async def _add_project_through_app(app, pilot, name: str) -> str:
    await _press(pilot, "Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
    assert type(app.screen).__name__ == "ProjectModal"
    app.screen.query_one("#f-name", Input).value = name
    app.screen.query_one("#save", Button).press()
    await _settle(pilot)
    return app.board.projects[-1].id


async def test_AT_5615_one_undo_entry_per_move(tmp_path):
    """AT-5615 (HLR-5615, LLR-5615.1-.4) — moves, two undos, stale delete+add, file matches."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="at5615.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app.board) == ex["undo"]["after_first"]
        assert len(app._undo_stack) == 1
        await _select(app, pilot, "t-portal-1")
        await _press(pilot, "J")
        assert ids(app.board) == ex["undo"]["after_second"]
        assert len(app._undo_stack) == 2
        before = len(app._notifications)
        await _press(pilot, "u")
        assert ids(app.board) == ex["undo"]["one_undo"]
        _assert_outcome(app, before, ex["messages"]["undo"])
        assert ids(Board.load(board.path)) == ex["undo"]["one_undo"]
        before = len(app._notifications)
        await _press(pilot, "u")
        assert ids(app.board) == ex["undo"]["two_undos"]
        _assert_outcome(app, before, ex["messages"]["undo"])
        assert ids(Board.load(board.path)) == ex["undo"]["two_undos"]

        stale = ex["undo"]["stale"]
        recorded = stale["recorded"]
        after_change = stale["after_change"]
        restored = stale["restored"]
        removed = next(x for x in recorded if x not in after_change)
        new_placeholder = next(x for x in after_change if x not in recorded)
        await _select(app, pilot, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        assert ids(app.board) == ex["undo"]["after_first"]
        stack_len = len(app._undo_stack)
        await _delete_project_through_app(app, pilot, removed)
        assert removed not in ids(app.board)
        assert len(app._undo_stack) == stack_len
        new_id = await _add_project_through_app(app, pilot, "Nueva")
        assert len(app._undo_stack) == stack_len
        expected_after = [new_id if x == new_placeholder else x for x in after_change]
        expected_restored = [new_id if x == new_placeholder else x for x in restored]
        assert ids(app.board) == expected_after
        before = len(app._notifications)
        await _press(pilot, "u")
        assert ids(app.board) == expected_restored
        _assert_outcome(app, before, ex["messages"]["undo"])
        assert ids(Board.load(board.path)) == expected_restored


async def test_AT_5616_the_selection_stays(tmp_path):
    """AT-5616 (HLR-5616, LLR-5616.1-.2) — selection stays drawn/in view; F-3 folded; tall matrix."""
    ex = EXAMPLES
    sel = ex["selection"]
    tall = sel["tall_80"]
    board = make_board(tmp_path, name="at5616-open.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, "t-app-1")
        await _press(pilot, "K")
        assert app.selected_task_id == "t-app-1"
        title = app.board.task_by_id(app.selected_task_id).title
        assert title in "\n".join(_painted(app))
        row = app._line_map[app.selected_task_id]
        vp = app.query_one("#viewport")
        top = vp.scroll_offset.y
        assert top <= row < top + vp.size.height

    board2 = make_board(tmp_path, name="at5616-done.json")
    app2 = _app(board2.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, sel["selected_task"])
        await _press(pilot, "K")
        assert app2.selected_task_id == sel["after"]
        assert ids(app2.board) == sel["order_after"]
        await _press(pilot, "u")
        assert app2.selected_task_id == sel["after"]

    folded = sel["folded_80"]
    board3 = make_board(tmp_path, name="at5616-folded.json")
    app3 = _app(board3.path)
    async with app3.run_test(size=tuple(folded["size"]), notifications=True) as pilot:
        await _enter_kanban(pilot, app3)
        app3.selected_task_id = folded["selected_before"]
        app3.refresh_view()
        await _settle(pilot)
        assert app3.selected_task_id == folded["selected_after"]
        assert app3._line_map.get(app3.selected_task_id) == folded["row"]

    tall_board = make_tall_matrix_board(tmp_path)
    app4 = _app(tall_board.path)
    async with app4.run_test(size=tuple(tall["size"])) as pilot:
        await _enter_kanban(pilot, app4)
        await _press(pilot, "tab")
        await _select(app4, pilot, tall["selected_task"])
        vp = app4.query_one("#viewport")
        assert vp.size.height == tall["viewport_height"]
        await _press(pilot, "K")
        row = app4._line_map.get(tall["selected_task"])
        top = vp.scroll_offset.y
        assert row == tall["row_after"] and row >= tall["viewport_height"]
        assert top == tall["top_after"] and top > 0
        assert (top <= row < top + vp.size.height) is tall["in_view"]


async def test_AT_5617_the_keys_and_the_maps(tmp_path):
    """AT-5617 (HLR-5617, LLR-5617.1-.6) — raw rows, bars/help, widths, README, keys, presentation."""
    ex = EXAMPLES
    keymap = importlib.import_module("taskboard.keymap")
    for direction in ("up", "down"):
        want = ex["keys"][direction]
        row = next((k for k in keymap.KEYMAP if k.keys == want["keys"]), None)
        assert row is not None, want["keys"]
        assert {"keys": row.keys, "show": row.show, "action": row.action,
                "label": row.label,
                "views": list(row.views) if row.views is not None else None,
                "group": row.group, "bar": row.bar} == want
    up = ("K", ex["keys"]["up"]["label"], ex["keys"]["up"]["action"])
    down = ("J", ex["keys"]["down"]["label"], ex["keys"]["down"]["action"])
    kanban_more = [(k.show, k.label, k.action) for k in keymap.bar_keys("kanban", "more")]
    assert up in kanban_more and down in kanban_more
    # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
    # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
    palette = [(k.show, k.label, k.action) for k in keymap.palette_rows("kanban")]
    assert up in palette and down in palette
    primary = [(k.show, k.label, k.action) for k in keymap.bar_keys("kanban", "primary")]
    assert not any(show in ("K", "J") for show, _l, _a in primary)
    for view in ("swimlanes", "agenda", "gantt", "focus"):
        more = [(k.show, k.label, k.action) for k in keymap.bar_keys(view, "more")]
        assert not any(show in ("K", "J") for show, _l, _a in more), view
    for width_key, expected in ex["keys"]["bar"]["widths"].items():
        width = int(width_key)
        entries, dropped = keymap.fit_bar(width, "kanban", "more")
        assert keymap.key_bar_plain(width, "kanban", "more") == expected["plain"]
        assert dropped == expected["dropped"]
        assert any(show == "K" for show, _label in entries) is expected["shows_K"]
        assert any(show == "J" for show, _label in entries) is expected["shows_J"]
    text = (importlib.import_module("project_order_fixture").ROOT / "README.md").read_text(
        encoding="utf-8")
    rows = [ln for ln in text.splitlines() if ln.startswith("| `")]
    assert any(f"`{ex['keys']['up']['keys']}`" in ln for ln in rows)
    assert any(f"`{ex['keys']['down']['keys']}`" in ln for ln in rows)

    board = make_board(tmp_path, name="at5617.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "?")
        assert type(app.screen).__name__ == "HelpModal"
        await _settle(pilot, 4)
        help_text = app.screen.query_one("#help-keys").content.plain
        assert ex["keys"]["up"]["label"] in help_text, help_text
        assert ex["keys"]["down"]["label"] in help_text, help_text
        await _press(pilot, "escape")
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["app_up"]
        await _press(pilot, "J")
        assert ids(app.board) == ex["orders"]["initial"]
        await _press(pilot, "shift+up")
        assert ids(app.board) == ex["orders"]["app_up"]
        await _press(pilot, "shift+down")
        assert ids(app.board) == ex["orders"]["initial"]
        models = importlib.import_module("taskboard.models")
        await _press(pilot, "R")
        await _press(pilot, "3")
        before_present = [p.id for p in models.present_order(app.board)]
        project_id = app.board.task_by_id(app.selected_task_id).project_id
        i = before_present.index(project_id)
        expected = list(before_present)
        if i > 0:
            expected.insert(i - 1, expected.pop(i))
        await _press(pilot, "K")
        assert [p.id for p in models.present_order(app.board)] == expected
        assert ids(app.board) == ex["orders"]["initial"]
        await _press(pilot, "escape")

    board2 = make_board(tmp_path, name="at5617-views.json")
    app2 = _app(board2.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _settle(pilot)
        for view_key in ("1", "2", "3", "5"):
            await _press(pilot, view_key)
            app2.selected_task_id = ex["fixture"]["selected_task"]
            app2.refresh_view()
            await _settle(pilot)
            before = len(app2._notifications)
            await _press(pilot, "K")
            await _press(pilot, "J")
            assert ids(app2.board) == ex["orders"]["initial"], view_key
            assert len(app2._notifications) == before, view_key


async def test_AT_5618_save_failure_hostile_ids_and_literal_names(tmp_path, monkeypatch):
    """AT-5618 (HLR-5618, LLR-5618.1-.4) — atomic save/failure, hostile ids, literal names."""
    ex = EXAMPLES
    models = importlib.import_module("taskboard.models")
    board = make_board(tmp_path, name="at5618.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        real = models.write_atomic
        calls = []

        def spy(path, text):
            calls.append(path)
            return real(path, text)

        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", spy)
            await _press(pilot, "K")
            assert len(calls) == 1
            assert ids(Board.load(board.path)) == ex["saved"]["reloaded_order"]
            await _press(pilot, "u")
            assert len(calls) == 2
            assert ids(app.board) == ex["orders"]["initial"]

    reason = ex["messages"]["save_failed"][len("The project order could not be saved: "):-1]

    def failing(path, text):
        raise PermissionError(reason)

    board2 = make_board(tmp_path, name="at5618-fail.json")
    app2 = _app(board2.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, ex["fixture"]["selected_task"])
        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", failing)
            snap = _snapshot(app2, board2.path)
            before = len(app2._notifications)
            await _press(pilot, "K")
            assert ids(app2.board) == ex["orders"]["initial"]
            assert _snapshot(app2, board2.path)[:4] == snap[:4]
            _assert_notice(app2, before, ex["messages"]["save_failed"])

    board3 = make_board(tmp_path, name="at5618-fail-undo.json")
    app3 = _app(board3.path)
    async with app3.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app3, ex["fixture"]["selected_task"])
        await _press(pilot, "K")
        with monkeypatch.context() as m:
            m.setattr(models, "write_atomic", failing)
            snap = _snapshot(app3, board3.path)
            before = len(app3._notifications)
            await _press(pilot, "u")
            assert ids(app3.board) == ex["undo"]["after_first"]
            assert len(app3._undo_stack) == 1
            assert _snapshot(app3, board3.path)[:4] == snap[:4]
            _assert_notice(app3, before, ex["messages"]["save_failed"])

    for i, case in enumerate(ex["hostile_ids"]):
        fresh = make_board(tmp_path, name=f"at5618-hostile-{i}.json")
        assert _move(fresh, case["project_id"], case["delta"]) is False
        assert ids(fresh) == case["order"]

    await _run_literal_checks(tmp_path, monkeypatch, "at5618")


async def test_AT_5619_grouping_focus_and_archived_shown(tmp_path):
    """AT-5619 (HLR-5619, LLR-5619.1-.5) — group refusals, matrix, focus, v moves and refuses."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="at5619-group.json")
    app = _app(board.path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app, ex["fixture"]["selected_task"])
        await _press(pilot, "g")
        assert app.kanban_group == "priority"
        for key in ("K", "J"):
            before = len(app._notifications)
            await _press(pilot, key)
            assert ids(app.board) == ex["orders"]["initial"]
            _assert_notice(app, before, ex["messages"]["group"])
        await _press(pilot, "g")
        assert app.kanban_group == "horizon"
        before = len(app._notifications)
        await _press(pilot, "K")
        assert ids(app.board) == ex["orders"]["initial"]
        _assert_notice(app, before, ex["messages"]["group"])

    matrix = make_board(tmp_path, name="at5619-matrix.json")
    app2 = _app(matrix.path)
    async with app2.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app2, ex["fixture"]["selected_task"])
        await _press(pilot, "g")
        await _press(pilot, "tab")
        before = len(app2._notifications)
        await _press(pilot, "K")
        assert ids(app2.board) == ex["orders"]["app_up"]
        _assert_outcome(app2, before, ex["messages"]["outcome_up"])

    focused = make_board(tmp_path, name="at5619-focus.json")
    app3 = _app(focused.path)
    async with app3.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app3, ex["focus"]["selected_task"])
        await _press(pilot, "F")
        await _press(pilot, "F")
        assert app3.focused_project_id == ex["focus"]["focused_project"]
        before = len(app3._notifications)
        await _press(pilot, "K")
        assert ids(app3.board) == ex["focus"]["order_after_up"]
        _assert_outcome(app3, before, ex["focus"]["message"])

    shown = make_board(tmp_path, name="at5619-v.json")
    app4 = _app(shown.path)
    async with app4.run_test(size=SIZE, notifications=True) as pilot:
        await _enter_kanban(pilot, app4, ex["archived_shown"]["selected_task"])
        await _press(pilot, "v")
        before = len(app4._notifications)
        await _press(pilot, "J")
        assert ids(app4.board) == ex["archived_shown"]["order_after_down"]
        assert archived_positions(app4.board) == ex["archived_shown"]["archived_positions"]
        _assert_outcome(app4, before, ex["messages"]["outcome_down"])
        await _select(app4, pilot, ex["cards"]["archived_project_task"]["task"])
        for key in ("K", "J"):
            before = len(app4._notifications)
            await _press(pilot, key)
            assert ids(app4.board) == ex["archived_shown"]["order_after_down"]
            _assert_notice(app4, before, ex["archived_shown"]["archived_refusal"])
