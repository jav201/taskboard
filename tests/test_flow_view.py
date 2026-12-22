"""Tests for the flow view (key 7): cycle time, heatmap, throughput."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from taskboard import history
from taskboard.app import TaskboardApp
from taskboard.models import Board, Project, Task
from taskboard.views import nav_model, render_flow


def _write_history(board_path: Path, records: list[dict]) -> None:
    path = history.history_path(board_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )


def _fixture_board(tmp_path):
    """A board with three tasks and a hand-crafted history."""
    board_path = tmp_path / "board.json"
    p = Project("P", "sky")
    a = Task("Alpha", project_id=p.id, phase="Done")
    b = Task("Beta", project_id=p.id, phase="Done")
    c = Task("Gamma", project_id=p.id, phase="Doing")
    board = Board([p], [a, b, c], board_path)
    board.save()
    _write_history(board_path, [
        {"task": a.id, "from": None, "to": "Backlog", "at": "2026-08-01T10:00:00"},
        {"task": a.id, "from": "Backlog", "to": "Doing", "at": "2026-08-03T10:00:00"},
        {"task": a.id, "from": "Doing", "to": "Done", "at": "2026-08-06T10:00:00"},
        {"task": b.id, "from": None, "to": "Backlog", "at": "2026-08-02T10:00:00"},
        {"task": b.id, "from": "Backlog", "to": "Doing", "at": "2026-08-04T10:00:00"},
        {"task": b.id, "from": "Doing", "to": "Done", "at": "2026-08-07T10:00:00"},
        {"task": c.id, "from": None, "to": "Backlog", "at": "2026-08-10T10:00:00"},
        {"task": c.id, "from": "Backlog", "to": "Doing", "at": "2026-08-12T10:00:00"},
    ])
    return board, (a, b, c)


# AT-B1: fixture history with known intervals -> the three artifacts carry
# the computed values.
def test_flow_renders_cycle_heatmap_and_throughput(tmp_path):
    board, (a, b, c) = _fixture_board(tmp_path)
    today = date(2026, 8, 15)
    text = str(render_flow(board, False, None, today=today, width=80, height=0))

    # cycle time: integer working-day median per closed interval (B9-1, LLR-6013.1)
    assert "Backlog" in text
    assert "Doing" in text
    assert "2wd" in text         # Backlog median (1, 2, 2 wd -> 2wd)
    assert "3wd" in text         # Doing median (two closed 3-wd intervals -> 3wd)

    # heatmap glyphs present
    assert any(ch in text for ch in "░▒▓█")

    # throughput: two tasks reached Done in week 32
    assert "THROUGHPUT" in text
    assert "total 2" in text


# AT-B2: empty history -> the sentence, no metric glyphs.
def test_flow_empty_history_shows_sentence_and_no_ramp(tmp_path):
    board_path = tmp_path / "board.json"
    board = Board([], [Task("T")], board_path)
    board.save()

    text = str(render_flow(board, False, None, today=date(2026, 8, 15),
                           width=80, height=0))
    assert "no history yet — it builds from today" in text  # English since batch 2026-10-02-batch-02 (HLR-204)
    assert not any(ch in text for ch in "░▒▓█")
    assert "CYCLE" not in text
    assert "HEATMAP" not in text
    assert "THROUGHPUT" not in text


# AT-B3: single transition -> renders without error and "open n=1".
def test_flow_single_transition_renders_and_shows_open(tmp_path):
    board_path = tmp_path / "board.json"
    t = Task("Only", phase="Doing")
    board = Board([], [t], board_path)
    board.save()
    _write_history(board_path, [
        {"task": t.id, "from": None, "to": "Backlog", "at": "2026-08-10T10:00:00"},
        {"task": t.id, "from": "Backlog", "to": "Doing", "at": "2026-08-11T10:00:00"},
    ])

    text = str(render_flow(board, False, None, today=date(2026, 8, 15),
                           width=80, height=0))
    assert "FLOW" in text
    assert "open n=1" in text  # English since batch 2026-10-02-batch-02 (HLR-204)


# AT-B4: width sweep cell-exact (1..120) + keymap contains key 7 -> view('flow').
@pytest.mark.parametrize("width", range(1, 121))
def test_flow_width_sweep_is_cell_exact(width, tmp_path):
    from taskboard.views import MIN_WIDTH
    board, _ = _fixture_board(tmp_path)
    text = render_flow(board, False, None, today=date(2026, 8, 15),
                       width=width, height=0)
    from rich.cells import cell_len
    expected = max(MIN_WIDTH, width)
    for line in text.plain.split("\n"):
        assert cell_len(line) == expected, f"width {width}: {line!r}"


async def test_key_7_switches_to_flow_view(tmp_path):
    app = TaskboardApp(board_path=str(tmp_path / "board.json"))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.press("7")
        assert app.view_mode == "flow"
        text = str(app.query_one("#board").render())
        assert "FLOW" in text


def test_flow_nav_model_has_no_selectable_rows(tmp_path):
    board, _ = _fixture_board(tmp_path)
    assert nav_model("flow", board, False, today=date(2026, 8, 15)) == []


# R-E4-B9-16 F2 (00-e3-rulings.md, batch 2026-12-18-batch-02; LLR-5729.4's rule for every
# hostile stored date): a legacy history line at the edge of Python's date range (`9999-12-31`,
# `0001-01-01`, both accepted by the history reader) never makes the FLOW view raise, and the
# heatmap walks only its eight weeks, never the stored span (unclamped, the `0001` line walks
# 740,000 days and the `9999` line ~2.9 million before `OverflowError`). Pre-existing on `main`
# 6c7221d (`d += timedelta(days=1)` past `date.max` in `_flow_heatmap`).
def _edge_history(tmp_path, edge_at: str):
    board_path = tmp_path / "board.json"
    p = Project("P", "sky")
    t = Task("Edge", project_id=p.id, phase="Doing")
    board = Board([p], [t], board_path)
    board.save()
    _write_history(board_path, [
        {"task": t.id, "from": None, "to": "Backlog", "at": "2026-12-10T10:00:00"},
        {"task": t.id, "from": "Backlog", "to": "Doing", "at": edge_at},
    ])
    assert len(history.read(board_path)[0]) == 2       # the reader keeps the edge line
    return board


@pytest.mark.parametrize("edge_at", ["9999-12-31T23:59:59", "0001-01-01T00:00:00"])
def test_R_E4_B9_16_F2_flow_never_raises_on_an_edge_history_day(edge_at, tmp_path, monkeypatch):
    from taskboard import views
    board = _edge_history(tmp_path, edge_at)
    calls = []
    week_key = views._flow_week_key
    monkeypatch.setattr(views, "_flow_week_key", lambda d: (calls.append(d), week_key(d))[1])
    text = str(render_flow(board, False, None, today=date(2026, 12, 19), width=80, height=0))
    assert "HEATMAP" in text and "THROUGHPUT" in text
    # eight weeks of days per interval at most, plus the weeks and the throughput's lookups
    assert len(calls) < 200, len(calls)


def test_R_E4_B9_16_F2_edge_days_keep_the_in_window_counts():
    from datetime import datetime
    from taskboard.views import _flow_heatmap, _flow_last_weeks
    weeks = _flow_last_weeks(date(2026, 12, 19))          # 2026-W44 … 2026-W51
    intervals = {
        "a": [("Doing", datetime(1, 1, 1), datetime(2026, 12, 15, 10))],
        "b": [("Backlog", datetime(2026, 12, 10, 10), datetime(9999, 12, 31, 23, 59, 59))],
    }
    got = _flow_heatmap(intervals, ["Backlog", "Doing"], weeks)
    # each day of the window inside the stored interval counts once, the edge day as a day
    # beyond the window: Doing every day from W44's Monday to Dec 15, Backlog Dec 10 → W51's end
    assert got["Doing"] == [7.0, 7.0, 7.0, 7.0, 7.0, 7.0, 7.0, 2.0]
    assert got["Backlog"] == [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 4.0, 7.0]


async def test_R_E4_B9_16_F2_key_7_opens_the_flow_over_an_edge_history_day(tmp_path):
    board = _edge_history(tmp_path, "9999-12-31T23:59:59")
    app = TaskboardApp(board_path=str(board.path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.press("7")
        await pilot.pause()
        assert app.view_mode == "flow"
        assert "HEATMAP" in str(app.query_one("#board").render())


# E5-B9-9 (batch 2026-12-18-batch-02 E5 fix pass, `00-e5-rulings.md`; pre-existing on `main`
# 6c7221d, the sibling of R-E4-B9-16 F2): the legacy reader keeps any `at` text, so a
# hand-edited or foreign history line with a UTC offset reaches the FLOW view beside R1's naive
# lines; sorting a task's records by both raised `TypeError` inside the render and view 7
# ended the app. The FLOW view now reads a time the way R1 does (LLR-5922.4: a time with no
# zone): a line with an offset is left out, like a malformed one, and nothing raises.
_NAIVE = [
    {"from": None, "to": "Backlog", "at": "2026-12-01T09:00:00"},
    {"from": "Backlog", "to": "Doing", "at": "2026-12-03T09:00:00"},
    {"from": "Doing", "to": "Done", "at": "2026-12-09T09:00:00"},
]
_AWARE = {"from": "Backlog", "to": "Done", "at": "2026-12-02T09:00:00+00:00"}


def _offset_board(tmp_path, name: str, with_offset: bool):
    board_path = tmp_path / name / "board.json"
    board_path.parent.mkdir(parents=True)
    p = Project("P", "sky")
    t = Task("Zona", project_id=p.id, phase="Done", id="t-zona")
    board = Board([p], [t], board_path)
    board.save()
    lines = [dict(r, task=t.id) for r in _NAIVE]
    if with_offset:
        lines.insert(1, dict(_AWARE, task=t.id))
    _write_history(board_path, lines)
    assert len(history.read(board_path)[0]) == len(lines)     # the reader keeps the line
    return board


def test_TC_E5_B9_9_flow_reads_lines_with_and_without_a_utc_offset(tmp_path):
    """TC-E5-B9-9: one task's history mixes a line with a UTC offset (`+00:00`) into three
    naive lines → `render_flow` paints CYCLE, HEATMAP and THROUGHPUT, and draws exactly what
    it draws over the three naive lines alone (the offset line left out). NC parse the offset
    as before: `TypeError: can't compare offset-naive and offset-aware datetimes`: RED."""
    today = date(2026, 12, 18)
    mixed = _offset_board(tmp_path, "mixed", with_offset=True)
    plain = _offset_board(tmp_path, "plain", with_offset=False)
    got = render_flow(mixed, False, None, today=today, width=80, height=0)
    want = render_flow(plain, False, None, today=today, width=80, height=0)
    assert all(word in got.plain for word in ("CYCLE", "HEATMAP", "THROUGHPUT"))
    assert got.plain == want.plain


async def test_TC_E5_B9_9_key_7_opens_the_flow_over_an_offset_line(tmp_path):
    """TC-E5-B9-9 (the app): the same mixed history, `7` → the FLOW view is shown with its
    HEATMAP and the app runs. NC as above: the render raises and the app ends: RED."""
    board = _offset_board(tmp_path, "app", with_offset=True)
    app = TaskboardApp(board_path=str(board.path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.press("7")
        await pilot.pause()
        assert app.view_mode == "flow" and app.is_running
        assert "HEATMAP" in str(app.query_one("#board").render())
