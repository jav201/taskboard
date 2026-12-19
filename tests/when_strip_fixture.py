"""Fixture data and seams for incS1 (US-5651, the when strip and the week shift).

The boards mirror `incS1/examples/compute_examples.py` exactly; every expected
date, echo, cut, toast and moved map is loaded from
`incS1/examples/examples.json` (never retyped).  The date fixture uses the
suite's module-date seam so `date.today()` is the examples' Friday.
"""
from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-17-batch-02" / "incS1"
                  / "examples" / "examples.json")

EXAMPLES = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EXAMPLES["today"])
SETTINGS = {
    "calendar": {"weekend": [5, 6], "countries": []},
    "migrations": {"links": 1, "milestones": 1},
    "seen_view_renumber_2026_07": True,
}


def ex(*keys):
    """One value of examples.json by key path."""
    node = EXAMPLES
    for key in keys:
        node = node[key]
    return node


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


def freeze_today(monkeypatch):
    """Freeze `date.today()` in every module that reads it (the suite's seam)."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app",
                 "taskboard.modals", "taskboard.dates", "taskboard.strip"):
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", _Today)
    clear_caches()


def clear_caches():
    models = importlib.import_module("taskboard.models")
    for name in ("_country_calendar", "_board_holidays"):
        cache = getattr(models, name, None)
        if cache is not None and hasattr(cache, "cache_clear"):
            cache.cache_clear()


def make_board(path: Path, *, tasks=None, projects=None) -> Board:
    """The examples' board, saved at `path` (or the given tasks/projects)."""
    if projects is None and tasks is None:
        projects = [
            Project("Client A portal", "sky", due_date="2026-12-18", id="p-portal"),
            Project("Clearable project", "lime", id="p-clear"),
            Project("A very long project name for the echo width example",
                    "violet", id="p-long"),
            Project("Many links", "amber", id="p-many"),
        ]
        tasks = [
            Task("Design system", "p-portal", start_date="2026-12-08",
                 due_date="2026-12-10", id="t-design"),
            Task("Build portal pages", "p-portal", start_date="2026-12-14",
                 due_date="2026-12-18", depends_on=["t-design"], id="t-build"),
            Task("QA", "p-portal", start_date="2026-12-21",
                 due_date="2026-12-23", depends_on=["t-build"], id="t-qa"),
            Task("Launch", "p-portal", start_date="2026-12-24",
                 due_date="2026-12-24", milestone=True,
                 depends_on=["t-qa"], id="t-launch"),
            Task("Write notes", "p-portal", id="t-solo"),
            Task("Outline the work", "p-portal", start_date="2026-12-09",
                 id="t-startonly"),
            Task("Review the work", "p-portal", due_date="2026-12-18",
                 id="t-dueonly"),
            Task("Send invoice", "p-clear", due_date="2026-12-30", id="t-clear"),
            Task("A very long task title that will make the echo line wider than the "
                 "screen so it gets cut with an ellipsis", "p-long",
                 start_date="2026-12-08", due_date="2026-12-10", id="t-long"),
            Task("Lead of many", "p-many", due_date="2026-12-10", id="m-lead"),
            *[Task(f"Dependent {n}", "p-many", start_date="2026-12-14",
                   due_date="2026-12-18", depends_on=["m-lead"], id=f"m-d{n}")
              for n in range(1, 5)],
        ]
    b = Board(projects or [], tasks or [], path=Path(path), settings=dict(SETTINGS))
    for t in b.tasks:
        t.phase = b.phases[0]
    b.save()
    return b


def make_fixed7_board(path: Path) -> Board:
    """The FIXED 7 board: `Solo` has start None and the example's due."""
    due = ex("fixed7", "before", "due_date")
    b = Board([Project("P", "sky", id="p7")],
              [Task(ex("fixed7", "task"), "p7", due_date=due, id="t7")],
              path=Path(path), settings=dict(SETTINGS))
    for t in b.tasks:
        t.phase = b.phases[0]
    b.save()
    return b


def board_snapshot(board: Board) -> str:
    """Tasks, projects and settings as one comparable string."""
    from dataclasses import asdict
    return json.dumps({
        "projects": [asdict(p) for p in board.projects],
        "tasks": [asdict(t) for t in board.tasks],
        "settings": board.settings,
    }, sort_keys=True, default=str)


def p0_cut(app, expected: str) -> str:
    """An incS1 outcome as `#statusline` paints it beside incP0's counter span, re-baselined
    (E3-P0-5 / R-E4-B8-8, batch 2026-12-18-batch-01 incP0): the cascade ladder picks its rung
    before the tray's first row shows the counter's `y notices` (LLR-5804.6's first-outcome
    edge, accepted as MINOR B8-2), and the shipped formatter then cuts that rung to the
    outcome room `ribbon.outcome_room(W - 2, counter cells)`. A line that fits is unchanged."""
    from rich.cells import cell_len
    from taskboard.ribbon import SUFFIX, format_outcome, outcome_room
    counter = app.query_one("#counter")
    rendered = counter.render()
    cells = cell_len(getattr(rendered, "plain", str(rendered))) if counter.display else 0
    room = outcome_room(app.size.width - 2, cells)
    undo = expected.endswith(SUFFIX)
    return format_outcome(expected.removesuffix(SUFFIX) if undo else expected, undo, room).plain


async def hold_no_selection(pilot, app) -> None:
    """Establish and HOLD "no selection" before a key (CI Windows flake, B-6-win).

    `refresh_view` re-selects the first task whenever the selection is None, and
    the board's first `Resize` (BoardView / Viewport `on_resize`) calls it — on
    a slow runner that resize lands AFTER a bare `pilot.pause()`, so the cleared
    selection came back before the key. Wait until the app has stopped
    refreshing (the layout is settled), clear it, wait again, and fail loudly if
    anything re-selected: the precondition must hold when the key is pressed.
    """
    calls = []
    real = app.refresh_view

    def counted():
        calls.append(1)
        real()

    app.refresh_view = counted
    try:
        quiet = 0
        for _ in range(100):
            seen = len(calls)
            await pilot.pause(0.1)
            quiet = quiet + 1 if len(calls) == seen else 0
            if quiet >= 5 and app.query_one("#board").size.width:
                break
        else:
            raise AssertionError("the board never stopped refreshing")
        app.selected_task_id = None        # no refresh: it re-selects
        await pilot.pause(0.1)
    finally:
        del app.refresh_view
    assert app.selected_task_id is None, \
        f"a refresh re-selected {app.selected_task_id!r} before the key"
