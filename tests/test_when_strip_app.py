"""incS1 — the when strip through the running app (US-5651, HLR-5651..5659).

Covers AT-5651..AT-5659 and TC-6101..TC-6137 through the pilot: the docked
strip, its live echo, Enter commits with one undo entry, refusals in place,
hostile pasted/typed input, width cut, markup-inert echo line and Windows key
delivery.  Every expected value comes from incS1/examples/examples.json; the
new strip module is imported lazily inside the test bodies so the suite collects
on the base tree.
"""
from __future__ import annotations

import importlib
import json
from datetime import date, timedelta
from pathlib import Path

import pytest
from textual import events
from textual.screen import ModalScreen
from textual.widgets import Input, Static

from taskboard.app import TaskboardApp
from taskboard.models import Board, Project, Task, _md
from taskboard.views import clip as _clip

import when_strip_fixture as fx


@pytest.fixture
def frozen(monkeypatch):
    fx.freeze_today(monkeypatch)
    yield
    fx.clear_caches()


def _strip_mod():
    return importlib.import_module("taskboard.strip")


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


async def _boot(pilot, app) -> None:
    await pilot.pause()
    app.clear_notifications()


async def _select(pilot, app, tid: str) -> None:
    app.selected_task_id = tid
    app.refresh_view()
    await pilot.pause()


async def _type(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


def _probe(app):
    """(strip, input, echo_static, strip_module) for the one open strip."""
    mod = _strip_mod()
    strips = list(app.query(mod.WhenStrip))
    assert len(strips) == 1, (
        f"expected one WhenStrip, found {len(strips)} "
        f"(screen {type(app.screen).__name__})")
    strip = strips[0]
    inputs = list(strip.query(Input))
    assert len(inputs) == 1, f"expected one Input in the strip, found {len(inputs)}"
    echo_widgets = [w for w in strip.query(Static) if w is not strip]
    assert len(echo_widgets) == 1, (
        f"expected one echo Static in the strip, found {len(echo_widgets)}")
    return strip, inputs[0], echo_widgets[0], mod


def _painted(app, widget) -> str:
    strips = app.screen._compositor.render_strips(app.screen.size)
    r = widget.region
    rows = [strips[y].crop(r.x, r.x + r.width).text
            for y in range(r.y, r.y + r.height)]
    return "\n".join(rows).rstrip()


def _assert_main_focus(app, inp) -> None:
    """Focus is off the strip and on the main board surface (or unset)."""
    assert not inp.has_focus and app.focused is not inp
    assert app.focused is None or app.focused.id in ("board", "viewport"), \
        f"focus did not return to the board: {app.focused!r}"


def _notes(app):
    return list(app._notifications)


def _assert_notice(app, expected_text: str, *, title: str):
    matches = [n for n in app._notifications if str(n.message) == expected_text]
    assert matches, (
        f"no notification {expected_text!r}; got "
        f"{[(str(n.title), str(n.message)) for n in app._notifications]!r}")
    note = matches[-1]
    assert str(note.title) == title, (str(note.title), title)
    assert note.markup is False, "the outcome was sent as markup"
    return note


def _status(app):
    """incS3: the move outcome is the status line's plain text."""
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r))


def _assert_outcome(app, expected_text: str):
    """incS3: the move outcome draws on the status line and posts no toast."""
    assert _status(app) == expected_text
    assert not any(str(n.message) == expected_text for n in app._notifications)


def _dates(board: Board) -> dict[str, tuple[str | None, str | None]]:
    return {t.id: (t.start_date, t.due_date) for t in board.tasks}


def _saved_dates(path) -> dict[str, tuple[str | None, str | None]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {t["id"]: (t.get("start_date"), t.get("due_date"))
            for t in data["tasks"]}


def _assert_moved(board: Board, moved: dict) -> None:
    got = _dates(board)
    for tid, pair in moved.items():
        assert got[tid] == tuple(pair), (tid, got[tid], tuple(pair))


def _assert_plan(plan, expected: dict) -> None:
    assert plan is not None
    for key, value in expected.items():
        assert getattr(plan, key) == value, (key, getattr(plan, key), value)


# =========================================================================== #
# AT-5651 / HLR-5651, HLR-5652 — the key seat and the docked strip
# =========================================================================== #
async def test_TC_6101_TC_6136_LLR_5659_4_delete_confirms_and_d_opens_strip(frozen, tmp_path):
    """TC-6101 / TC-6136 (LLR-5651.1, LLR-5659.4): delete confirms, d opens the strip."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    tid = "t-solo"                      # no open waiter, so delete is not refused
    title = app.board.task_by_id(tid).title
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, tid)
        await pilot.press("delete")
        await pilot.pause()
        assert type(app.screen).__name__ == "ConfirmModal"
        assert app.screen.message == f"Delete '{title}'?"
        await pilot.press("n")
        await pilot.pause()
        assert len(app.screen_stack) == 1
        await pilot.press("d")
        await pilot.pause()
        assert type(app.screen).__name__ != "ConfirmModal", \
            "d is still a delete alias"
        strip, inp, echo_widget, mod = _probe(app)
        assert len(app.screen_stack) == 1
        await pilot.press("escape")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        # the shipped delete confirmation still deletes on y
        await pilot.press("delete")
        await pilot.pause()
        assert type(app.screen).__name__ == "ConfirmModal"
        await pilot.press("y")
        await pilot.pause()
        assert app.board.task_by_id(tid) is None


async def test_TC_6103_LLR_5652_1_d_opens_one_docked_focused_strip(frozen, tmp_path):
    """TC-6103 (LLR-5652.1): d opens one focused empty strip above #statusbar, no modal."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        await pilot.press("d")
        await pilot.pause()
        assert len(app.screen_stack) == 1, "d opened a modal"
        assert not any(isinstance(s, ModalScreen) for s in app.screen_stack)
        strip, inp, echo_widget, mod = _probe(app)
        assert inp.has_focus or app.focused is inp
        assert inp.value == ""
        assert getattr(inp, "cursor_position", 0) == len(inp.value)
        assert _painted(app, echo_widget) == fx.ex("echo", "empty", "text")
        status = app.query_one("#statusbar")
        viewport = app.query_one("#viewport")
        assert strip.region.y >= viewport.region.y
        assert strip.region.bottom <= status.region.y, \
            "the strip is not docked above the status bar"
        assert app.query_one("#board").region.height > 0
        # a second d is typed into the input, never a second strip
        await pilot.press("d")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert inp.value == "d"


async def test_TC_6104_LLR_5652_2_no_selection_opens_nothing(frozen, tmp_path):
    """TC-6104 (LLR-5652.2): d with no selection on a full or empty board opens nothing."""
    boards = []
    boards.append(fx.make_board(tmp_path / "full.json"))
    empty = Board([], [], tmp_path / "empty.json", settings=dict(fx.SETTINGS))
    empty.save()
    boards.append(empty)
    for board in boards:
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            app.selected_task_id = None        # no refresh: it re-selects
            await pilot.pause()
            before = app.board.path.read_bytes()
            app.clear_notifications()
            await pilot.press("d")
            await pilot.pause()
            mod = _strip_mod()
            assert list(app.query(mod.WhenStrip)) == []
            assert app.board.path.read_bytes() == before
            assert _notes(app) == []


async def test_TC_6105_LLR_5652_3_esc_closes_unchanged(frozen, tmp_path):
    """TC-6105 (LLR-5652.3): esc closes the strip, clears text, returns focus, changes nothing."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    start = fx.ex("ordering", "design", "start")
    due = fx.ex("ordering", "design", "due")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        before = app.board.path.read_bytes()
        undo = len(app._undo_stack)
        for raw in ("fri", "none"):
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, raw)
            assert inp.value == raw
            await pilot.press("escape")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            _assert_main_focus(app, inp)
            task = app.board.task_by_id("t-design")
            assert (task.start_date, task.due_date) == (start, due)
            assert app.board.path.read_bytes() == before
            assert len(app._undo_stack) == undo
            assert _notes(app) == []


# =========================================================================== #
# HLR-5653 / HLR-5654 — refusals, plan and the echo line
# =========================================================================== #
async def test_TC_6109_LLR_5653_4_refused_word_in_place_no_outcome(frozen, tmp_path):
    """TC-6109 (LLR-5653.4): blob and start blob show the notice; Enter changes nothing."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        before = app.board.path.read_bytes()
        for raw, key in (("blob", "refused"), ("start blob", "refused_start")):
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, raw)
            assert _painted(app, echo_widget) == fx.ex("echo", key, "text")
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 1
            assert inp.has_focus or app.focused is inp
            assert app.board.path.read_bytes() == before
            assert _notes(app) == [], "a refused Enter showed an outcome"
            await pilot.press("escape")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0


async def test_TC_6117_LLR_5654_5_typing_leaves_board_file_bytes(frozen, tmp_path):
    """TC-6117 (LLR-5654.5): typing fri then start fri leaves the board file bytes identical."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        before_bytes = app.board.path.read_bytes()
        before_dates = _dates(app.board)
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "fri")
        assert inp.value == "fri"
        assert app.board.path.read_bytes() == before_bytes
        assert _dates(app.board) == before_dates
        inp.value = ""
        await pilot.pause()
        await _type(pilot, "start fri")
        assert app.board.path.read_bytes() == before_bytes
        assert _dates(app.board) == before_dates


async def test_TC_6118_LLR_5654_6_echo_line_cut_and_markup_inert(frozen, tmp_path):
    """TC-6118 (LLR-5654.6): the echo line cuts with … at 118 and 80; [b]x[/b] renders literally."""
    board = fx.make_board(tmp_path / "board.json")
    width118 = fx.ex("echo", "long_cut_118", "width")
    width80 = fx.ex("echo", "long_cut_80", "width")
    app = _app(board)
    async with app.run_test(size=(width118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-long")
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "fri")
        assert _painted(app, echo_widget) == fx.ex("echo", "long_cut_118", "cut")
        await pilot.resize_terminal(width80, 30)
        await pilot.pause()
        await pilot.pause()
        assert _painted(app, echo_widget) == fx.ex("echo", "long_cut_80", "cut")

    markup_title = "[b]x[/b]"
    board2 = fx.make_board(tmp_path / "markup.json")
    board2.task_by_id("t-design").title = markup_title
    board2.save()
    expected = fx.ex("echo", "due_fri", "text").replace(
        fx.ex("ordering", "design", "title"), markup_title)
    app2 = _app(board2)
    async with app2.run_test(size=(width118, 30), notifications=True) as pilot:
        await _boot(pilot, app2)
        await _select(pilot, app2, "t-design")
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app2)
        await _type(pilot, "fri")
        painted = _painted(app2, echo_widget)
        assert painted == expected
        assert markup_title in painted
        content = getattr(echo_widget, "content", None)
        plain = content.plain if hasattr(content, "plain") else str(content)
        assert markup_title in plain
        if hasattr(content, "spans"):
            at = plain.index(markup_title)
            for span in content.spans:
                if span.start < at + len(markup_title) and span.end > at:
                    style = str(span.style).lower()
                    assert not any(word in style for word in ("bold", "link", "click", "action")), \
                        f"markup styled the echoed title: {style}"


# =========================================================================== #
# HLR-5655 — Enter commits, clears or keeps unchanged
# =========================================================================== #
async def test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start(frozen, tmp_path):
    """TC-6119 (LLR-5655.1): Enter commits due fri and start fri through the cascade, one undo."""
    for arm, tid, raw in (("due_fri", "t-design", "fri"),
                          ("start_fri", "t-startonly", "start fri")):
        board = fx.make_board(tmp_path / f"{arm}.json")
        app = _app(board)
        expected = fx.ex("echo", arm)
        toast = fx.ex("toasts", f"{arm}_118")
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, tid)
            before = _dates(app.board)
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, raw)
            assert _painted(app, echo_widget) == _clip(expected["text"], 118)
            preview = mod.echo_due(app.board, app.board.task_by_id(tid), raw, fx.TODAY)
            _assert_plan(preview.plan, expected["plan"])
            undo_before = len(app._undo_stack)
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert len(app._undo_stack) == undo_before + 1
            _assert_moved(app.board, expected["moved"])
            saved = _saved_dates(app.board.path)
            for moved_id, pair in expected["moved"].items():
                assert saved[moved_id] == tuple(pair), (arm, moved_id)
            # re-baselined (E3-P0-5 / R-E4-B8-8, incP0): cut beside the counter span
            _assert_outcome(app, fx.p0_cut(app, toast))
            await pilot.press("u")
            await pilot.pause()
            assert _dates(app.board) == before


async def test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start(frozen, tmp_path):
    """TC-6120 (LLR-5655.2): today on an absent field writes directly with one pre-mutation snapshot."""
    for field, raw, key in (("due", "today", "direct_due_today"),
                            ("start", "start today", "direct_start_today")):
        board = fx.make_board(tmp_path / f"{field}.json")
        app = _app(board)
        expected = fx.ex("echo", key)
        target = expected["plan"]["target_iso"]
        tid = "t-solo"
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, tid)
            before = _dates(app.board)
            assert before[tid] == (None, None)
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, raw)
            assert _painted(app, echo_widget) == expected["text"]
            undo_before = len(app._undo_stack)
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert len(app._undo_stack) == undo_before + 1
            task = app.board.task_by_id(tid)
            if field == "due":
                assert task.due_date == target and task.start_date is None
            else:
                assert task.start_date == target and task.due_date is None
            _assert_moved(app.board, expected["moved"])
            now_dates = _dates(app.board)
            assert all(now_dates[i] == before[i] for i in before if i != tid)
            entry = app._undo_stack[-1]
            assert entry["task_id"] == tid
            fields = entry["fields"]
            assert fields["start_date"] is None and fields["due_date"] is None, \
                "the snapshot was taken after the write"
            saved = _saved_dates(app.board.path)
            assert saved[tid] == tuple(expected["moved"][tid])
            _assert_outcome(app, fx.ex("toasts", key))
            await pilot.press("u")
            await pilot.pause()
            assert _dates(app.board) == before


async def test_TC_6121_LLR_5655_3_enter_clear_due_and_start(frozen, tmp_path):
    """TC-6121 (LLR-5655.3): none clears only that field, snapshots before mutating, one undo."""
    for field, tid, raw, key, toast_key in (
            ("due", "t-clear", "none", "due_clear", "clear_due"),
            ("start", "t-design", "start none", "start_clear", "clear_start")):
        board = fx.make_board(tmp_path / f"clear-{field}.json")
        app = _app(board)
        expected = fx.ex("echo", key)
        plan = expected["plan"]
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, tid)
            before = _dates(app.board)
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, raw)
            assert _painted(app, echo_widget) == expected["text"]
            undo_before = len(app._undo_stack)
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert len(app._undo_stack) == undo_before + 1
            task = app.board.task_by_id(tid)
            if field == "due":
                assert task.due_date is None and task.start_date == before[tid][0]
            else:
                assert task.start_date is None and task.due_date == before[tid][1]
            _assert_moved(app.board, expected["moved"])
            entry = app._undo_stack[-1]
            assert entry["task_id"] == tid
            fields = entry["fields"]
            assert fields["start_date"] == before[tid][0]
            assert fields["due_date"] == before[tid][1]
            if field == "due":
                assert fields["due_date"] == plan["old_iso"]
            else:
                assert fields["start_date"] == plan["old_iso"]
            saved = _saved_dates(app.board.path)
            assert saved[tid] == tuple(expected["moved"][tid])
            _assert_outcome(app, fx.ex("toasts", toast_key))
            await pilot.press("u")
            await pilot.pause()
            assert _dates(app.board) == before


async def test_TC_6138_E3_S1_14_direct_set_save_failure_rolls_back(frozen, tmp_path, monkeypatch):
    """TC-6138 (E3-S1-14): a failed direct-set write restores the pre-commit state and undo stack, warns plain."""
    from taskboard import models as models_mod
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    expected = fx.ex("echo", "direct_due_today")

    def boom(*_args, **_kwargs):
        raise PermissionError(13, "Permission denied")

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-solo")
        monkeypatch.setattr(Board, "save", boom)
        monkeypatch.setattr(Board, "save_atomic", boom)
        monkeypatch.setattr(models_mod, "write_atomic", boom)
        before = _dates(app.board)
        before_bytes = app.board.path.read_bytes()
        undo_before = len(app._undo_stack)
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "today")
        assert _painted(app, echo_widget) == expected["text"]
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert _dates(app.board) == before, "the failed write left the mutated task in memory"
        assert len(app._undo_stack) == undo_before, "the failed write kept its undo snapshot"
        assert app.board.path.read_bytes() == before_bytes
        notes = [n for n in app._notifications if n.markup is False]
        assert notes, "a failed board write showed no plain-text notice"
        assert any(n.severity == "warning" for n in notes), \
            "a failed board write was not a warning"
        assert not [n for n in app._notifications
                    if " · u undo" in str(n.message)], \
            "a failed board write was shown as an outcome"


async def test_TC_6139_E3_S1_14_clear_save_failure_rolls_back(frozen, tmp_path, monkeypatch):
    """TC-6139 (E3-S1-14): a failed clear write restores the stored date and undo stack, warns plain."""
    from taskboard import models as models_mod
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    expected = fx.ex("echo", "due_clear")

    def boom(*_args, **_kwargs):
        raise OSError(5, "Input/output error")

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-clear")
        monkeypatch.setattr(Board, "save", boom)
        monkeypatch.setattr(Board, "save_atomic", boom)
        monkeypatch.setattr(models_mod, "write_atomic", boom)
        before = _dates(app.board)
        before_bytes = app.board.path.read_bytes()
        undo_before = len(app._undo_stack)
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "none")
        assert _painted(app, echo_widget) == expected["text"]
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert _dates(app.board) == before, "the failed clear left the date cleared in memory"
        assert app.board.task_by_id("t-clear").due_date == expected["plan"]["old_iso"]
        assert len(app._undo_stack) == undo_before
        assert app.board.path.read_bytes() == before_bytes
        notes = [n for n in app._notifications if n.markup is False]
        assert notes, "a failed board write showed no plain-text notice"
        assert any(n.severity == "warning" for n in notes), \
            "a failed board write was not a warning"
        assert not [n for n in app._notifications
                    if " · u undo" in str(n.message)], \
            "a failed board write was shown as an outcome"


@pytest.mark.parametrize("arm,tid,raw", [("single", "t-solo", "fri"),
                                         ("multi", "t-design", "fri")])
async def test_TC_6140_LLR_5655_6_cascade_save_failure_rolls_back(
        frozen, tmp_path, monkeypatch, arm, tid, raw):
    """TC-6140 (LLR-5655.6): a failed cascade write restores dates and the undo
    stack, keeps the strip open and warns plain; single- and multi-task saves."""
    from taskboard import models as models_mod
    board = fx.make_board(tmp_path / f"cascade-{arm}.json")
    app = _app(board)
    expected = fx.ex("echo", "due_fri")

    def boom(*_args, **_kwargs):
        raise PermissionError(13, "Permission denied")

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, tid)
        monkeypatch.setattr(Board, "save", boom)
        monkeypatch.setattr(Board, "save_atomic", boom)
        monkeypatch.setattr(models_mod, "write_atomic", boom)
        before = _dates(app.board)
        before_bytes = app.board.path.read_bytes()
        undo_before = len(app._undo_stack)
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, raw)
        if arm == "multi":
            assert _painted(app, echo_widget) == _clip(expected["text"], 118)
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert _dates(app.board) == before, "the failed cascade left the move in memory"
        assert len(app._undo_stack) == undo_before, "the failed cascade kept its undo entry"
        assert app.board.path.read_bytes() == before_bytes
        assert len(list(app.query(mod.WhenStrip))) == 1, "the strip closed on a failed save"
        notes = [n for n in app._notifications if n.markup is False]
        assert any(n.severity == "warning"
                   and "Could not save the board" in str(n.message)
                   and "Permission denied" in str(n.message)
                   for n in notes), [(str(n.title), str(n.message), n.severity)
                                     for n in app._notifications]
        assert not [n for n in app._notifications
                    if " · u undo" in str(n.message)], \
            "a failed cascade write was shown as an outcome"


async def test_TC_6177_LLR_5656_4_milestone_start_only_one_date(frozen, tmp_path):
    """TC-6177 (LLR-5656.4): a start-only milestone treats its one date as its
    due: w/W move it whole, d fri reports unchanged and Enter invents no due,
    and a due word that moves it writes start equal to due."""
    start = "2026-12-18"
    proj = Project("Client A portal", "sky", due_date=start, id="p-portal")
    task = Task("Milestone M", "p-portal", start_date=start, due_date=None,
                milestone=True, id="t-m")
    board = fx.make_board(tmp_path / "m.json", projects=[proj], tasks=[task])
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-m")
        base = date.fromisoformat(start)
        undo_start = len(app._undo_stack)
        # w: the one date moves seven days later and start equals due
        await pilot.press("w")
        await pilot.pause()
        later = (base + timedelta(days=7)).isoformat()
        assert _dates(app.board)["t-m"] == (later, later), \
            "w did not move the start-only milestone as one date"
        assert len(app._undo_stack) == undo_start + 1
        await pilot.press("u")
        await pilot.pause()
        assert _dates(app.board)["t-m"] == (start, None)
        # W: seven days earlier, start equals due
        await pilot.press("W")
        await pilot.pause()
        earlier = (base - timedelta(days=7)).isoformat()
        assert _dates(app.board)["t-m"] == (earlier, earlier), \
            "W did not move the start-only milestone as one date"
        await pilot.press("u")
        await pilot.pause()
        assert _dates(app.board)["t-m"] == (start, None)
        # d + fri (the same date) is unchanged; Enter keeps it, invents no due
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "fri")
        assert _painted(app, echo_widget) == (
            f"due of Milestone M: {_md(base)} (unchanged) · ↵ keeps it")
        before_bytes = app.board.path.read_bytes()
        undo_before = len(app._undo_stack)
        await pilot.press("enter")
        await pilot.pause()
        assert _dates(app.board)["t-m"] == (start, None)
        assert len(app._undo_stack) == undo_before
        assert app.board.path.read_bytes() == before_bytes
        # d + mon moves the one date whole; start equals due (one date, no invention)
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "mon")
        moved_day = date.fromisoformat(fx.TODAY.isoformat()) + timedelta(days=3)
        moved = moved_day.isoformat()
        await pilot.press("enter")
        await pilot.pause()
        assert _dates(app.board)["t-m"] == (moved, moved), \
            "a due word invented a second date on the start-only milestone"
        assert len(app._undo_stack) == undo_before + 1
        await pilot.press("u")
        await pilot.pause()
        assert _dates(app.board)["t-m"] == (start, None)


async def test_TC_6122_LLR_5655_4_no_change_enter_closes_unchanged(frozen, tmp_path):
    """TC-6122 (LLR-5655.4): empty, same-date and clear-absent Enter close with no write."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    stored_due = fx.ex("ordering", "design", "due")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        undo = len(app._undo_stack)
        for tid, raw in (("t-design", ""), ("t-design", stored_due),
                         ("t-solo", "none")):
            await _select(pilot, app, tid)
            before = app.board.path.read_bytes()
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            if raw:
                await _type(pilot, raw)
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert app.board.path.read_bytes() == before
            assert len(app._undo_stack) == undo
            assert _notes(app) == []


async def test_TC_6123_LLR_5655_5_refusal_enter_keeps_strip_and_writes_nothing(frozen, tmp_path):
    """TC-6123 (LLR-5655.5): parser, ordering and milestone refusals keep the strip open on Enter."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    arms = [("t-design", "blob", fx.ex("echo", "refused", "text")),
            ("t-design", "start blob", fx.ex("echo", "refused_start", "text")),
            ("t-design", "2026-12-01", fx.ex("ordering", "due_before_start")),
            ("t-launch", "start fri", fx.ex("echo", "milestone_start", "text"))]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for tid, raw, expected_text in arms:
            await _select(pilot, app, tid)
            before = app.board.path.read_bytes()
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, raw)
            assert _painted(app, echo_widget) == expected_text, (tid, raw)
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 1, (tid, raw)
            assert inp.has_focus or app.focused is inp
            assert app.board.path.read_bytes() == before
            assert _notes(app) == [], f"a refused Enter showed an outcome ({raw})"
            await pilot.press("escape")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0


async def test_TC_6132_LLR_5658_1_strip_start_fri_on_undated_task(frozen, tmp_path):
    """TC-6132 (LLR-5658.1, app arm): start fri on an undated task writes the start, due None, one undo."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    expected = fx.ex("echo", "start_on_empty")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-solo")
        before = _dates(app.board)
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, "start fri")
        assert _painted(app, echo_widget) == expected["text"]
        undo_before = len(app._undo_stack)
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert len(app._undo_stack) == undo_before + 1
        _assert_moved(app.board, expected["moved"])
        task = app.board.task_by_id("t-solo")
        assert task.start_date == expected["moved"]["t-solo"][0]
        assert task.due_date is None
        saved = _saved_dates(app.board.path)
        assert saved["t-solo"] == tuple(expected["moved"]["t-solo"])
        await pilot.press("u")
        await pilot.pause()
        assert _dates(app.board) == before


# =========================================================================== #
# HLR-5657 — hostile typed and pasted input through the strip
# =========================================================================== #
async def test_TC_6127_LLR_5657_1_app_paste_keeps_the_cap(frozen, tmp_path):
    """TC-6127 (LLR-5657.1, app): bracketed paste and ctrl+v both hold strip_max_chars chars."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    raw = "x" * fx.ex("hostile", "long", "raw_len")
    cleaned = fx.ex("hostile", "long", "cleaned")
    expected_len = fx.ex("hostile", "long", "cleaned_len")
    expected_echo = fx.ex("hostile", "long", "echo", "text")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        inp.post_message(events.Paste(raw))
        await pilot.pause()
        assert inp.value == cleaned
        assert len(inp.value) == expected_len
        assert _painted(app, echo_widget) == expected_echo
        await pilot.press("escape")
        await pilot.pause()
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        app._clipboard = raw
        await pilot.press("ctrl+v")
        await pilot.pause()
        assert inp.value == cleaned
        assert len(inp.value) == expected_len
        assert _painted(app, echo_widget) == expected_echo


async def test_TC_6128_LLR_5657_2_app_paste_control_cleaned(frozen, tmp_path):
    """TC-6128 (LLR-5657.2, app): BEL and tab pasted into the strip clean to fri."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        for key in ("control", "control_tab"):
            raw = fx.ex("hostile", key, "raw")
            cleaned = fx.ex("hostile", key, "cleaned")
            expected_echo = fx.ex("hostile", key, "echo", "text")
            for path in ("paste", "ctrl_v"):
                await pilot.press("d")
                await pilot.pause()
                strip, inp, echo_widget, mod = _probe(app)
                if path == "paste":
                    inp.post_message(events.Paste(raw))
                else:
                    app._clipboard = raw
                    await pilot.press("ctrl+v")
                await pilot.pause()
                assert inp.value == cleaned, (key, path, inp.value)
                assert _painted(app, echo_widget) == _clip(expected_echo, 118)
                assert expected_echo == fx.ex("echo", "due_fri", "text")
                await pilot.press("escape")
                await pilot.pause()


async def test_TC_6129_LLR_5657_3_app_paste_line_breaks(frozen, tmp_path):
    """TC-6129 (LLR-5657.3, app): CRLF, LF and CR read as one space, refused in place."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        for key in ("crlf", "lf", "cr"):
            raw = fx.ex("hostile", key, "raw")
            cleaned = fx.ex("hostile", key, "cleaned")
            expected_echo = fx.ex("hostile", key, "echo", "text")
            before = app.board.path.read_bytes()
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            inp.post_message(events.Paste(raw))
            await pilot.pause()
            assert inp.value == cleaned == "fri junk", (key, inp.value)
            assert _painted(app, echo_widget) == expected_echo
            assert expected_echo == fx.ex("hostile", "crlf", "echo", "text")
            app.clear_notifications()
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 1
            assert inp.has_focus or app.focused is inp
            assert app.board.path.read_bytes() == before
            assert _notes(app) == []
            await pilot.press("escape")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0


async def test_TC_6130_LLR_5657_4_typed_ime_refused_in_place(frozen, tmp_path):
    """TC-6130 (LLR-5657.4, app): mañana shows the refusal notice and Enter does nothing."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    raw = fx.ex("hostile", "ime", "raw")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        before = app.board.path.read_bytes()
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, raw)
        assert inp.value == fx.ex("hostile", "ime", "cleaned")
        assert _painted(app, echo_widget) == fx.ex("hostile", "ime", "echo", "text")
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert app.board.path.read_bytes() == before
        assert _notes(app) == []


async def test_TC_6131_LLR_5657_5_typed_out_of_range_refused_in_place(frozen, tmp_path):
    """TC-6131 (LLR-5657.5, app): +9999d shows the refusal notice and Enter does nothing."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    raw = fx.ex("hostile", "out_of_range", "raw")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        before = app.board.path.read_bytes()
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        await _type(pilot, raw)
        assert inp.value == raw
        assert _painted(app, echo_widget) == fx.ex("hostile", "out_of_range", "echo", "text")
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert app.board.path.read_bytes() == before
        assert _notes(app) == []


# =========================================================================== #
# HLR-5659 — Windows key delivery in the one-line input
# =========================================================================== #
async def test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action(frozen, tmp_path):
    """TC-6133 (LLR-5659.1): d, w and W insert characters while the strip is focused."""
    board = fx.make_board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-design")
        before = _dates(app.board)
        before_bytes = app.board.path.read_bytes()
        await pilot.press("d")
        await pilot.pause()
        strip, inp, echo_widget, mod = _probe(app)
        keys = ("d", "w", "W")
        from taskboard.keymap import KEYMAP
        for key in keys:
            rows = [row for row in KEYMAP
                    if key in [part.strip() for part in row.keys.split(",")]]
            assert len(rows) == 1, (key, [row.action for row in rows])
            assert app.check_action(rows[0].action, ()) is False, (
                f"main-screen action {rows[0].action!r} stays allowed for {key!r}")
        for key in keys:
            await pilot.press(key)
            await pilot.pause()
        assert inp.value == "".join(keys)
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert app.selected_task_id == "t-design"
        assert _dates(app.board) == before
        assert app.board.path.read_bytes() == before_bytes
        assert len(app.screen_stack) == 1
        assert _notes(app) == []


async def test_TC_6134_LLR_5659_2_esc_on_gantt_and_kanban_keeps_focus_state(frozen, tmp_path):
    """TC-6134 (LLR-5659.2): esc closes the strip without running the view's focus-exit."""
    for key, view in (("3", "gantt"), ("4", "kanban")):
        board = fx.make_board(tmp_path / f"esc-{view}.json")
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await pilot.press(key)
            await pilot.pause()
            app.focused_project_id = "p-portal"
            await _select(pilot, app, "t-design")
            before = _dates(app.board)
            before_bytes = app.board.path.read_bytes()
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await pilot.press("escape")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert app.focused_project_id == "p-portal", \
                f"escape ran focus-exit in {view}"
            assert app.selected_task_id == "t-design"
            assert _dates(app.board) == before
            assert app.board.path.read_bytes() == before_bytes
            _assert_main_focus(app, inp)


async def test_TC_6135_LLR_5659_3_enter_and_ctrl_m_submit_no_details(frozen, tmp_path):
    """TC-6135 (LLR-5659.3): enter and ctrl+m submit the strip and open no TaskDetails."""
    for press_key in ("enter", "ctrl+m"):
        board = fx.make_board(tmp_path / f"submit-{press_key.replace('+', '_')}.json")
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, "t-design")
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            await _type(pilot, "fri")
            undo_before = len(app._undo_stack)
            app.clear_notifications()
            await pilot.press(press_key)
            await pilot.pause()
            assert type(app.screen).__name__ != "TaskDetails", press_key
            assert len(list(app.query(mod.WhenStrip))) == 0, press_key
            assert len(app._undo_stack) == undo_before + 1, press_key
            _assert_moved(app.board, fx.ex("echo", "due_fri", "moved"))
            # re-baselined (E3-P0-5 / R-E4-B8-8, incP0): cut beside the counter span
            _assert_outcome(app, fx.p0_cut(app, fx.ex("toasts", "due_fri_118")))


async def test_TC_6137_LLR_5659_5_tab_and_shift_tab_keep_focus_on_strip(frozen, tmp_path):
    """TC-6137 (LLR-5659.5): tab/shift+tab keep focus on the strip Input; escape still closes."""
    for key, view in (("3", "gantt"), ("2", "agenda"), ("6", "chainmap")):
        board = fx.make_board(tmp_path / f"tab-{view}.json")
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await pilot.press(key)
            await pilot.pause()
            await _select(pilot, app, "t-design")
            before = _dates(app.board)
            before_bytes = app.board.path.read_bytes()
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            assert inp.has_focus or app.focused is inp
            await pilot.press("tab")
            await pilot.pause()
            await pilot.press("shift+tab")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 1, view
            assert app.focused is inp, f"focus left the strip in {view}: {app.focused!r}"
            assert _dates(app.board) == before
            assert app.board.path.read_bytes() == before_bytes
            await pilot.press("escape")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0, view


# =========================================================================== #
# Batch-end R-BE-2 — the board fills the strip's rows when it closes (LLR-5652.4)
# =========================================================================== #
def _frame(app) -> list[str]:
    """Every painted row of the screen, as the compositor paints it."""
    strips = app.screen._compositor.render_strips(app.screen.size)
    return [s.text for s in strips]


@pytest.mark.parametrize("size", [(194, 29), (80, 24)], ids=["194x29", "80x24"])
async def test_R_BE_2_LLR_5652_4_the_board_fills_the_strip_rows_on_close(
        frozen, tmp_path, size):
    """Batch-end R-BE-2 (LLR-5652.4): the strip borrows its rows from
    `#viewport`; right after it closes — `esc`, a no-change Enter, a committing
    Enter, and the add strip's `esc` (the same `_close_when_strip`) — the board
    fills those rows again, on the kanban and the gantt. Why: a board left
    rendered for the shrunk viewport shows blank rows between its last row and
    the status line until some later repaint (`u`), so the board looks cut and
    its fold/`▼ below` tail sits in the wrong place. Oracle: the frame before
    the strip opened — every viewport row blank after the close was blank
    before; with no change the viewport rows equal the before-frame, and after
    a commit they equal the frame the next repaint draws."""
    mod = _strip_mod()
    arms = (("d", "", "escape"), ("d", "", "enter"),
            ("a", "", "escape"), ("d", "fri", "enter"))
    problems = []                            # every arm runs; all misses are reported
    for view in ("4", "3"):                  # kanban, gantt
        for opener, typed, closer in arms:
            arm = (view, opener, typed, closer)
            board = fx.make_board(
                tmp_path / f"rbe2-{view}-{opener}-{typed or 'x'}-{closer}.json")
            app = _app(board)
            async with app.run_test(size=size, notifications=True) as pilot:
                await _boot(pilot, app)
                await pilot.press(view)
                await pilot.pause()
                await _select(pilot, app, "t-design")
                viewport = app.query_one("#viewport")
                region = viewport.region
                rows = range(region.y, region.bottom)
                before = _frame(app)
                # the scene can show the defect: the board paints the viewport's last row
                assert before[region.bottom - 1].strip(), arm
                await pilot.press(opener)
                await pilot.pause()
                strip = app.query_one(mod.WhenStrip)
                # the strip took its rows from the viewport
                assert viewport.region.height == region.height - strip.region.height, arm
                if typed:
                    await _type(pilot, typed)
                await pilot.press(closer)
                for _ in range(2):
                    await pilot.pause()
                assert list(app.query(mod.WhenStrip)) == [], arm
                assert viewport.region == region, arm
                after = _frame(app)
                stale = [y for y in rows if not after[y].strip() and before[y].strip()]
                if stale:
                    problems.append((arm, "blank rows", stale))
                if typed:
                    app.refresh_view()
                    await pilot.pause()
                    oracle, what = _frame(app), "differs from the next repaint"
                else:
                    oracle, what = before, "differs from the frame before"
                moved = [y for y in rows if after[y] != oracle[y]]
                if moved:
                    problems.append((arm, what, moved))
    assert problems == [], "\n".join(map(str, problems))
