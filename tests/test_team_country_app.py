"""incC3 — a country per step (batch 2026-12-11-batch-01 · US-5403 · HLR-5421..5426 ·
AT-5421..5424).

The independent tester's AT file: the four black-box acceptance tests, driven through
`TaskboardApp` with real keys (`a`, `e`, `p`, `P`, `+`, `m`, `u`, `alt+s`) over a board
file in `tmp_path`. Every expected date and shading column is read from
`incC3/examples/examples.json`; none is retyped by hand. Today is frozen through the
`models.date` seam (2026-12-11 by default; the gantt AT freezes 2027-01-27 so the daily
window is the examples' 2027-01-18..01-29), and boards live under `tmp_path` only
(`tests/conftest.py` fakes `Path.home`). The `#f-team` select does not exist on base, so
AT-5421 and AT-5422 error RED there (a `NoMatches`); the gantt draws no slot and shades
the board's set on base, so AT-5423 fails RED; the moves use the board calendar on base,
so AT-5424 fails RED.
"""

from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

import pytest
from textual.widgets import OptionList, Select

from taskboard import views
from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project, Task
from taskboard.views import WEEKEND_BG, gantt_columns

TODAY = date(2026, 12, 11)
GANTT_TODAY = date(2027, 1, 27)

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES = json.loads((_REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC3"
                        / "examples" / "examples.json").read_text(encoding="utf-8"))

# the project dialog's exact hint string (R-E1-17, R-E1-28)
PROJECT_HINT = "(board: Mexico + United States)"

# R-E5-3: the task dialog's hint is gone; the first option names what `Default`
# resolves to.
DEFAULT_BOARD = "Default (board)"
DEFAULT_INDIA = "Default (India)"
TASK_NAMES = ["Mexico", "United States", "Germany", "India", "Czech Republic"]
TASK_OPTIONS = [DEFAULT_BOARD] + TASK_NAMES
PROJECT_OPTIONS = ["Board", "Mexico", "United States", "Germany", "India", "Czech Republic"]


def _first_option(sel: Select) -> str:
    """The first option's label, as the dialog composed it."""
    return str(sel._options[0][0])


def _default_value(sel: Select):
    """The value of the first option — the one `Default` saves."""
    return sel._options[0][1]


def _freeze(monkeypatch, today: date) -> None:
    class _Today(date):
        @classmethod
        def today(cls):
            return today
    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


@pytest.fixture
def frozen(monkeypatch):
    def _set(today: date) -> None:
        _freeze(monkeypatch, today)
    _set(TODAY)
    return _set


def _project(name: str, pid: str, *, extra: dict | None = None) -> Project:
    return Project(name=name, color="amber", id=pid, extra=dict(extra or {}))


def _task(title: str, pid: str | None, tid: str, *, due: str | None = None,
          deps: list[str] | None = None, extra: dict | None = None) -> Task:
    return Task(title=title, project_id=pid, phase="Doing", due_date=due,
                depends_on=list(deps or []), extra=dict(extra or {}), id=tid)


def _app(tmp_path, projects, tasks) -> TaskboardApp:
    b = Board(projects, tasks, tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    return TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)


def _screen_text(screen) -> str:
    return "\n".join(w.render().plain for w in screen.query("Label"))


def _option_value(sel: Select, label: str):
    return next(v for (p, v) in sel._options if str(p) == label)


def _bg(text, row: int, x0: int, n: int) -> set[int]:
    plain = text.plain
    starts = [0]
    for ln in plain.split("\n"):
        starts.append(starts[-1] + len(ln) + 1)
    lo, hi = starts[row], starts[row + 1] - 1
    out = set()
    from rich.style import Style
    for s in text.spans:
        # compare the painted BACKGROUND colour itself: `str(style)` spells it
        # `rgb(26,29,34)`, never the hex, so a string match could never be true
        st = s.style if isinstance(s.style, Style) else Style.parse(str(s.style))
        bg = st.bgcolor.get_truecolor().hex.lower() if st.bgcolor else ""
        if bg == WEEKEND_BG.lower() and lo <= s.start < hi:
            out |= {x - lo - x0 for x in range(s.start, s.end)}
    return {c for c in out if c < n}


# =========================================================================== #
# AT-5421 — the task dialog (HLR-5423; LLR-5423.1, .3, .4, .5, .6, .7, LLR-5421.4)
# =========================================================================== #
async def test_AT_5421_the_task_dialog_sets_and_clears_the_country(frozen, tmp_path):
    """AT-5421 (R-E5-3): `a` lists the `Default (board)` option + the five names
    and composes no hint label; changing `#f-project` to P2 rewrites the first
    option at once to `Default (India)`; India saves `extra["country"] == "IN"`;
    `e` preselects India; `Default` clears it. RED on base: no `#f-team`."""
    app = _app(tmp_path,
               [_project("P1", "P1"), _project("P2", "P2", extra={"country": "IN"})], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        assert [str(p) for p, _ in sel._options] == TASK_OPTIONS
        assert _first_option(sel) == DEFAULT_BOARD
        assert not app.screen.query("#team-hint")
        app.screen.query_one("#f-project", Select).value = "P2"
        await pilot.pause()
        assert _first_option(sel) == DEFAULT_INDIA
        sel.value = _option_value(sel, "India")
        await pilot.press("alt+s")
        await pilot.pause()
        task = app.selected_task
        assert task.extra.get("country") == "IN"
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        sel2 = app.screen.query_one("#f-team", Select)
        assert sel2.value == "IN"
        sel2.value = _default_value(sel2)
        await pilot.press("alt+s")
        await pilot.pause()
        assert "country" not in app.board.task_by_id(task.id).extra


# =========================================================================== #
# AT-5422 — the project dialog (HLR-5424; LLR-5424.1–.5, LLR-5421.4)
# =========================================================================== #
async def test_AT_5422_the_project_dialog_sets_and_clears_the_country(frozen, tmp_path):
    """AT-5422: `p` lists `Board` + the five names with the board hint; Germany saves
    `extra["country"] == "DE"`; `P`/`e` preselects Germany; `Board` clears it. RED on
    base: no `#f-team`."""
    app = _app(tmp_path, [], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        assert [str(p) for p, _ in sel._options] == PROJECT_OPTIONS
        assert PROJECT_HINT in _screen_text(app.screen)
        sel.value = _option_value(sel, "Germany")
        await pilot.press("alt+s")
        await pilot.pause()
        proj = app.board.projects[-1]
        assert proj.extra.get("country") == "DE"
        await pilot.press("P")
        await pilot.pause()
        app.screen.query_one("#proj-list", OptionList).highlighted = \
            app.board.projects.index(proj)
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        sel2 = app.screen.query_one("#f-team", Select)
        assert sel2.value == "DE"
        sel2.value = _option_value(sel2, "Board")
        await pilot.press("alt+s")
        await pilot.pause()
        assert "country" not in proj.extra


# =========================================================================== #
# AT-5423 — the gantt (HLR-5425; LLR-5425.1, .3)
# =========================================================================== #
async def test_AT_5423_the_gantt_shows_the_code_and_shades_its_row(frozen, tmp_path):
    """AT-5423: key `3` on a board with A (IN) and B (no country) at the daily window
    2027-01-18..01-29 — A's slot reads `IN `, B's `·` + two spaces; A's row shades
    columns 5, 6, 8, B's row and the ruler shade 0, 5, 6. RED on base: no slot and the
    board's set shades every row."""
    frozen(GANTT_TODAY)
    ex = _EXAMPLES
    app = _app(tmp_path, [_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-27", extra={"country": "IN"}),
                _task("Beta", "P", "B", due="2027-01-20")])
    async with app.run_test(size=(40, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        content = app.query_one("#board").render()
        lines = content.plain.split("\n")
        assert "IN Alpha" in lines[app._line_map["A"]]
        assert "·  Beta" in lines[app._line_map["B"]]
        label_w, _chip, _field_w = gantt_columns(len(lines[0]))
        x0 = label_w + 1
        n = ex["gantt_window"]["cells"]
        assert _bg(content, app._line_map["A"], x0, n) == set(ex["gantt_shading"]["india_cols"])
        assert _bg(content, app._line_map["B"], x0, n) == set(ex["gantt_shading"]["board_cols"])
        assert _bg(content, 2, x0, n) == set(ex["gantt_shading"]["board_cols"])


# =========================================================================== #
# AT-5424 — the moves (HLR-5426; LLR-5426.1, .2, LLR-5422.1)
# =========================================================================== #
async def test_AT_5424_the_moves_follow_each_steps_calendar(frozen, tmp_path):
    """AT-5424: A (no country, due 01-22) with dependent B (IN, due 01-25); `+` then `m`
    to `together` -> A 01-25 and B 01-27 (Republic Day skipped); one `u` restores both;
    `+` on B -> 01-27. RED on base: B lands on 01-26."""
    ex = _EXAMPLES
    app = _app(tmp_path, [_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-22"),
                _task("Beta", "P", "B", due="2027-01-25", deps=["A"],
                      extra={"country": "IN"})])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = "A"
        app.refresh_view()
        await pilot.press("+")
        await pilot.pause()
        await pilot.press("m")
        await pilot.pause()
        assert app.board.task_by_id("A").due_date == ex["cascade_in"]["a_due_after"]
        assert app.board.task_by_id("B").due_date == ex["cascade_in"]["b_due_after_india"]
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id("A").due_date == "2027-01-22"
        assert app.board.task_by_id("B").due_date == "2027-01-25"
        app.selected_task_id = "B"
        app.refresh_view()
        await pilot.press("+")
        await pilot.pause()
        assert app.board.task_by_id("B").due_date == ex["plus_from_2027_01_25"]["india"]
