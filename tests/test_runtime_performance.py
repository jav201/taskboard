"""Focused runtime-performance regressions for the Linux desktop app."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

from taskboard import app as app_module
from taskboard import team_sync as team_sync_module
from taskboard import views as views_module
from taskboard.app import BoardsHome, Ribbon, TaskboardApp
from taskboard.models import Board, Task
from taskboard.team_sync import TeamState


async def test_static_grid_skips_ticks_and_refreshes_once_when_home_uncovers_it(
        tmp_path, monkeypatch):
    """A static grid must not do animated waves' work, visible or covered."""
    board_path = tmp_path / "board.json"
    Board.load(str(board_path))
    app = TaskboardApp(board_path=str(board_path), team_sync_interval=1e9)
    monkeypatch.setattr(app, "set_interval",
                        lambda *args, **kwargs: SimpleNamespace(stop=lambda: None))

    renders = []
    real_render = app_module.render_view

    def counted_render(mode, *args, **kwargs):
        renders.append(mode)
        return real_render(mode, *args, **kwargs)

    clock_ticks = []
    real_clock = Ribbon.update_clock

    def counted_clock(ribbon):
        clock_ticks.append(ribbon)
        return real_clock(ribbon)

    monkeypatch.setattr(app_module, "render_view", counted_render)
    monkeypatch.setattr(Ribbon, "update_clock", counted_clock)

    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        assert app.view_mode == "swimlanes"
        assert app.lanes_presentation == "grid"

        renders.clear()
        clock_ticks.clear()
        for _ in range(4):
            app._tick()
        visible = len(renders)

        app.action_toggle_presentation()
        renders.clear()
        app._tick()
        waves = len(renders)
        app.action_toggle_presentation()

        app.action_boards()
        await pilot.pause()
        assert isinstance(app.screen, BoardsHome)
        renders.clear()
        for _ in range(4):
            app._tick()
        covered = len(renders)

        renders.clear()
        app.pop_screen()
        await pilot.pause()
        uncovered = len(renders)

    assert (visible, covered, uncovered) == (0, 0, 1)
    assert waves == 1
    assert len(clock_ticks) == 9


async def test_static_grid_repaints_once_on_date_rollover(tmp_path, monkeypatch):
    """Date-derived lanes change at midnight without restoring per-second work."""
    class FakeDate(date):
        current = date(2026, 12, 3)

        @classmethod
        def today(cls):
            return cls.current

    monkeypatch.setattr(app_module, "date", FakeDate)
    monkeypatch.setattr(views_module, "date", FakeDate)
    board_path = tmp_path / "board.json"
    Board.load(str(board_path))
    app = TaskboardApp(board_path=str(board_path), team_sync_interval=1e9)
    monkeypatch.setattr(app, "set_interval",
                        lambda *args, **kwargs: SimpleNamespace(stop=lambda: None))
    renders = []
    real_render = app_module.render_view

    def counted_render(mode, *args, **kwargs):
        renders.append(mode)
        return real_render(mode, *args, **kwargs)

    monkeypatch.setattr(app_module, "render_view", counted_render)

    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        renders.clear()
        app._tick()
        app._tick()
        same_day = len(renders)

        FakeDate.current += timedelta(days=1)
        renders.clear()
        app._tick()
        app._tick()
        rollover_and_next_day = len(renders)

    assert (same_day, rollover_and_next_day) == (0, 1)


async def test_setup_health_probes_only_on_entry_and_configuration_changes(
        tmp_path, monkeypatch):
    """Painting Setup must not repeat its filesystem health check."""
    shared = tmp_path / "shared"
    shared.mkdir()
    config = {
        "version": 1,
        "phases": ["Backlog", "Doing", "Done"],
        "projects": [{"id": "plat", "name": "Platform", "color": "sky"}],
        "roster": [{"id": "u0", "name": "Self", "hue": "sky"}],
    }
    (shared / "team.json").write_text(json.dumps(config), encoding="utf-8")
    board_path = tmp_path / "board.json"
    board = Board.load(str(board_path))
    board.settings["team_shared_dir"] = str(shared)
    board.settings["team_user_id"] = "u0"
    board.save()

    app = TaskboardApp(board_path=str(board_path), team_sync_interval=1e9)
    monkeypatch.setattr(app, "set_interval",
                        lambda *args, **kwargs: SimpleNamespace(stop=lambda: None))
    probes = []
    real_probe = team_sync_module.probe_setup_health

    def counted_probe(staged, team_state):
        probes.append(staged)
        return real_probe(staged, team_state)

    monkeypatch.setattr(team_sync_module, "probe_setup_health", counted_probe)
    monkeypatch.setattr(app_module, "probe_setup_health", counted_probe)

    io_counts = dict(reads=0, writes=0, unlinks=0, listings=0)
    health_dirs = {shared}
    real_read = Path.read_text
    real_write = Path.write_text
    real_unlink = Path.unlink
    real_iterdir = Path.iterdir

    def counted_read(path, *args, **kwargs):
        if any(path == directory / "team.json" for directory in health_dirs):
            io_counts["reads"] += 1
        return real_read(path, *args, **kwargs)

    def counted_write(path, *args, **kwargs):
        if path.parent in health_dirs and path.name.startswith(".taskboard_probe_"):
            io_counts["writes"] += 1
        return real_write(path, *args, **kwargs)

    def counted_unlink(path, *args, **kwargs):
        if path.parent in health_dirs and path.name.startswith(".taskboard_probe_"):
            io_counts["unlinks"] += 1
        return real_unlink(path, *args, **kwargs)

    def counted_iterdir(path, *args, **kwargs):
        if path in health_dirs:
            io_counts["listings"] += 1
        return real_iterdir(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", counted_read)
    monkeypatch.setattr(Path, "write_text", counted_write)
    monkeypatch.setattr(Path, "unlink", counted_unlink)
    monkeypatch.setattr(Path, "iterdir", counted_iterdir)

    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        probes.clear()
        io_counts.update(dict.fromkeys(io_counts, 0))
        app.action_view("setup")
        entry_probes = len(probes)
        entry_io = tuple(io_counts.values())

        probes.clear()
        io_counts.update(dict.fromkeys(io_counts, 0))
        painted = []
        for _ in range(3):
            app.refresh_view()
            painted.append(str(app.query_one("#board").render()))
        repeat_probes = len(probes)
        repeat_io = tuple(io_counts.values())

        other = tmp_path / "other"
        other.mkdir()
        health_dirs.add(other)
        (other / "team.json").write_text(json.dumps(config), encoding="utf-8")
        probes.clear()
        io_counts.update(dict.fromkeys(io_counts, 0))
        app._on_setup_folder_edited(str(other))
        change_probes = len(probes)
        change_io = tuple(io_counts.values())

        probes.clear()
        app.action_setup_save()
        save_probes = len(probes)

    direct_state = {
        "enabled": True,
        "shared_dir": str(shared),
        "interval_minutes": 30,
        "user_id": "u0",
        "projects": [],
        "roster": config["roster"],
    }
    probes.clear()
    direct_paint = str(views_module.render_setup(direct_state, app.board))
    direct_probes = len(probes)

    assert (entry_probes, repeat_probes, change_probes, save_probes, repeat_io) == (
        1, 0, 1, 1, (0, 0, 0, 0))
    assert direct_probes == 1
    assert "team.json valid, v1" in direct_paint
    assert entry_io == (1, 1, 1, 1)
    assert change_io == (1, 1, 1, 1)
    assert painted[0] == painted[1] == painted[2]
    assert "team.json valid, v1" in painted[0]


def test_team_sync_tick_refreshes_setup_health_before_repaint(tmp_path, monkeypatch):
    """The daemon must publish its new sync state to an open Setup screen."""
    app = TaskboardApp(board_path=str(tmp_path / "board.json"))
    app.team_state = TeamState(tmp_path, user_id="u0", last_push_at="stale")
    app._setup_state = {"health": {"sync": (False, "stale")}}
    events = []

    def sync():
        app.team_state.last_push_at = "fresh"
        events.append("sync")

    def health(_staged, team_state):
        events.append(("health", team_state.last_push_at))
        return {"sync": (True, team_state.last_push_at)}

    def repaint():
        events.append(("paint", app._setup_state["health"]))

    monkeypatch.setattr(app, "_run_team_sync", sync)
    monkeypatch.setattr(app_module, "probe_setup_health", health)
    monkeypatch.setattr(app, "refresh_view", repaint)
    app._team_sync_tick()

    assert events == [
        "sync",
        ("health", "fresh"),
        ("paint", {"sync": (True, "fresh")}),
    ]


def test_team_views_parse_each_foreign_task_once_per_render_or_navigation_pass(
        tmp_path, monkeypatch):
    """Ten roster members and twelve tasks need one materialization, not nine."""
    board = Board.load(str(tmp_path / "board.json"))
    board.projects.clear()
    board.tasks = [Task("Self task", "plat", "Doing", id="self-task",
                        due_date="2026-12-21")]
    state = TeamState(tmp_path, user_id="u0")
    state.config = {
        "projects": [{"id": "plat"}],
        "roster": [{"id": f"u{i}", "name": f"Member {i}", "hue": "sky"}
                   for i in range(10)],
    }
    state.others = {f"u{i}": {"tasks": []} for i in range(1, 10)}
    for i in range(12):
        owner = f"u{1 + i % 9}"
        state.others[owner]["tasks"].append({
            "id": f"foreign-{i}",
            "title": f"Foreign task {i:02d}",
            "project_id": "plat" if i % 2 == 0 else "personal",
            "phase": "Doing",
            "priority": "normal",
            "due_date": (date(2026, 12, 20) - timedelta(days=i)).isoformat(),
        })
    original_others = deepcopy(state.others)
    original_board_tasks = deepcopy(board.tasks)

    operations = {
        "standup": lambda: str(views_module.render_standup(
            board, False, None, width=100, team_state=state, team_filter="todo")),
        "people": lambda: str(views_module.render_people(
            board, False, None, width=100, team_state=state, team_filter="todo")),
        "navigation": lambda: views_module.nav_model(
            "people", board, False, team_state=state, team_filter="todo"),
    }

    foreign_calls = []
    parses = []
    real_foreign_tasks = TeamState.foreign_tasks
    real_from_dict = Task.from_dict.__func__

    def counted_foreign_tasks(team_state):
        foreign_calls.append(team_state)
        return real_foreign_tasks(team_state)

    def counted_from_dict(cls, data):
        parses.append(data)
        return real_from_dict(cls, data)

    monkeypatch.setattr(TeamState, "foreign_tasks", counted_foreign_tasks)
    monkeypatch.setattr(Task, "from_dict", classmethod(counted_from_dict))

    observed = {}
    actual = {}
    for name, operation in operations.items():
        foreign_calls.clear()
        parses.clear()
        actual[name] = operation()
        observed[name] = (len(foreign_calls), len(parses))

    assert observed == {"standup": (1, 12), "people": (1, 12), "navigation": (1, 12)}

    expected_ids = [
        "self-task",
        "foreign-9", "foreign-0",
        "foreign-10", "foreign-1",
        "foreign-11", "foreign-2",
        "foreign-3", "foreign-4", "foreign-5",
        "foreign-6", "foreign-7", "foreign-8",
    ]
    assert actual["navigation"] == [expected_ids]

    expected_top = {
        "Member 0": "Self task",
        "Member 1": "Foreign task 09",
        "Member 2": "Foreign task 10",
        "Member 3": "Foreign task 11",
        "Member 4": "Foreign task 03",
        "Member 5": "Foreign task 04",
        "Member 6": "Foreign task 05",
        "Member 7": "Foreign task 06",
        "Member 8": "Foreign task 07",
        "Member 9": "Foreign task 08",
    }
    standup_lines = actual["standup"].splitlines()
    for member, title in expected_top.items():
        row = next(line for line in standup_lines if member in line)
        assert title in row
    assert all(f"Foreign task {i:02d}" not in actual["standup"] for i in range(3))

    ordered_titles = ["Self task" if task_id == "self-task" else
                      f"Foreign task {int(task_id.rsplit('-', 1)[1]):02d}"
                      for task_id in expected_ids]
    positions = [actual["people"].index(title) for title in ordered_titles]
    assert positions == sorted(positions)
    assert all(actual["people"].count(title) == 1 for title in ordered_titles)
    assert state.others == original_others
    assert board.tasks == original_board_tasks
