"""incS1 — the week shift on `w` / `W` (US-5651, HLR-5656, LLR-5656.1-.3, TC-6124..6126).

The running app, frozen to the examples' Friday: each stored date moves seven
calendar days through the one cascade, one undo entry, the shipped move outcome
with `u undo`; no selection or an undated task gets the warning and no write.
Every expected map, toast and notice text is loaded from incS1/examples/examples.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from taskboard.app import TaskboardApp

import when_strip_fixture as fx


@pytest.fixture
def frozen(monkeypatch):
    fx.freeze_today(monkeypatch)
    yield
    fx.clear_caches()


def _app(board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


async def _boot(pilot, app) -> None:
    await pilot.pause()
    app.clear_notifications()


async def _select(pilot, app, tid: str | None) -> None:
    app.selected_task_id = tid
    if tid is not None:             # refresh re-selects the first task on None
        app.refresh_view()
    await pilot.pause()


def _dates(board) -> dict[str, tuple[str | None, str | None]]:
    return {t.id: (t.start_date, t.due_date) for t in board.tasks}


def _saved_dates(path) -> dict[str, tuple[str | None, str | None]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {t["id"]: (t.get("start_date"), t.get("due_date"))
            for t in data["tasks"]}


def _assert_notice(app, expected_text: str, *, title: str | None = "Move"):
    matches = [n for n in app._notifications if str(n.message) == expected_text]
    assert matches, (
        f"no notification {expected_text!r}; got "
        f"{[(str(n.title), str(n.message)) for n in app._notifications]!r}")
    note = matches[-1]
    if title is not None:
        assert str(note.title) == title
    assert note.markup is False
    return note


def _status(app):
    """incS3: the week-move outcome is the status line's plain text."""
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r))


async def _week_arm(tmp_path: Path, label: str, key: str) -> None:
    expected = fx.ex("week", label)
    tid = expected["task"]
    board = fx.make_board(tmp_path / f"{label}.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, tid)
        before = _dates(app.board)
        undo_before = len(app._undo_stack)
        app.clear_notifications()
        await pilot.press(key)
        await pilot.pause()
        assert len(app._undo_stack) == undo_before + 1
        now = _dates(app.board)
        moved = expected["moved"]
        for mid, pair in moved.items():
            assert now[mid] == tuple(pair), (label, mid, now[mid], tuple(pair))
        for other in before:
            if other not in moved:
                assert now[other] == before[other], (label, other)
        saved = _saved_dates(app.board.path)
        for mid, pair in moved.items():
            assert saved[mid] == tuple(pair), (label, mid)
        expected_line = expected["toast_118"]
        # re-baselined (B8-2 / LLR-6004.1, batch 2026-12-21-batch-01 inc10A): `_cascade_toast`
        # now measures against the post-notice room (96 at 118 cols, reserving `y notices`),
        # so `week_later_dueonly` degrades on the ladder (`m change`) and `week_later_milestone`
        # shortens the project name (`Client A portal` -> `Client`) — both fit with zero `…`
        # clipping instead of `fx.p0_cut`'s pre-B8-2 mid-word cut.
        b8_2_rungs = {
            "week_later_dueonly": expected_line.replace(" · m change for this move", " · m change"),
            "week_later_milestone": expected_line.replace("Client A portal", "Client"),
        }
        want_status = b8_2_rungs.get(label, fx.p0_cut(app, expected_line))
        assert _status(app) == want_status
        assert not any(str(n.message) == expected_line for n in app._notifications)
        await pilot.press("u")
        await pilot.pause()
        assert _dates(app.board) == before, f"{label}: one undo did not restore every moved date"


async def test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade(frozen, tmp_path):
    """TC-6124 (LLR-5656.1): w moves both dates, a due-only or start-only task and a milestone by 7 calendar days."""
    for label in ("week_later", "week_later_dueonly", "week_later_startonly",
                  "week_later_milestone"):
        await _week_arm(tmp_path, label, "w")


async def test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade(frozen, tmp_path):
    """TC-6125 (LLR-5656.2): W moves both dates seven calendar days earlier, pulling no dependent."""
    await _week_arm(tmp_path, "week_earlier", "W")
    moved = fx.ex("week", "week_earlier", "moved")
    assert set(moved) == {fx.ex("week", "week_earlier", "task")}, \
        "an earlier-move example unexpectedly pulled dependents"


async def test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing(frozen, tmp_path):
    """TC-6126 (LLR-5656.3): no selection or an undated task warns, writes nothing, adds no undo."""
    refusal = fx.ex("week", "refusal")
    arms = [("none-w", None, "w"), ("undated-w", "t-solo", "w"),
            ("undated-W", "t-solo", "W")]
    for hint, tid, key in arms:
        board = fx.make_board(tmp_path / f"{hint}.json")
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            if tid is None:
                await fx.hold_no_selection(pilot, app)
            else:
                await _select(pilot, app, tid)
            before = app.board.path.read_bytes()
            undo_before = len(app._undo_stack)
            app.clear_notifications()
            await pilot.press(key)
            await pilot.pause()
            note = _assert_notice(app, refusal, title=None)
            assert note.severity == "warning"
            assert app.board.path.read_bytes() == before
            assert len(app._undo_stack) == undo_before
            assert len(app.screen_stack) == 1
