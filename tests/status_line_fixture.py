"""Fixture data and seams for incS3 (US-5653, one status line).

Every expected width, content width, line, outcome label, clean line, clock
string, key bar and binding snapshot is loaded from
`incS3/examples/examples.json` (never retyped).  The date seam keeps
`date.today()` at the examples' Friday 2026-12-11; boards live under `tmp_path`
and the suite's `Path.home` seam keeps the operator's home untouched.
"""
from __future__ import annotations

import importlib
import json
from datetime import date, datetime, timezone
from pathlib import Path

import kg_board as _kg
from taskboard.boards import BoardEntry, Registry
from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-17-batch-02" / "incS3"
                  / "examples" / "examples.json")

EXAMPLES = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EXAMPLES["today"])
SETTINGS = {
    "calendar": {"weekend": [5, 6], "countries": []},
    "migrations": {"links": 1, "milestones": 1},
    "seen_view_renumber_2026_07": True,
}
PHASES = ["Backlog", "Doing", "Done"]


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
    """Freeze `date.today()` in every module that reads it."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app",
                 "taskboard.modals", "taskboard.dates", "taskboard.strip",
                 "taskboard.ribbon", "kg_board"):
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


class _FixedDateTime(datetime):
    """The examples' clock instant: local 2026-12-11 12:34:56 (UTC 18:34:56)."""

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls(2026, 12, 11, 12, 34, 56)
        return cls(2026, 12, 11, 18, 34, 56, tzinfo=timezone.utc)


def freeze_clock(monkeypatch):
    ribbon = importlib.import_module("taskboard.ribbon")
    monkeypatch.setattr(ribbon, "datetime", _FixedDateTime)


def make_board(path: Path, projects, tasks, *, settings=None, phases=None) -> Board:
    b = Board(projects, tasks, path, dict(SETTINGS if settings is None else settings),
              phases or PHASES)
    for t in b.tasks:
        if not t.phase:
            t.phase = b.phases[0]
    b.save()
    return b


def cascade_board(path: Path) -> Board:
    proj = Project("Web", "sky")
    task = Task("Build component library", proj.id, "Doing",
                start_date="2026-12-10", due_date="2026-12-10", id="t1")
    return make_board(path, [proj], [task])


def cascade_band_board(path: Path) -> Board:
    ex_band = ex("outcomes", "cascade_band")
    proj = Project("Web", "sky", id="bp")
    task = Task(ex_band["title"], proj.id, "Doing",
                start_date="2026-12-10", due_date="2026-12-10", id="bt1")
    dependent = Task(ex_band["dependent"], proj.id, "Doing",
                     start_date="2026-12-11", due_date="2026-12-11",
                     depends_on=["bt1"], id="bd1")
    anchor = Task("Anchor", proj.id, "Doing", due_date="2026-12-31", id="ba1")
    return make_board(path, [proj], [task, dependent, anchor])


def kept_board(path: Path) -> Board:
    proj = Project("Web", "sky")
    task = Task("Build component library", proj.id, "Doing",
                start_date="2026-12-10", due_date="2026-12-10", id="t1")
    return make_board(path, [proj], [task])


def counted_board(path: Path) -> Board:
    proj = Project("Web", "sky")
    tasks = [
        Task("Build component library", proj.id, "Doing",
             start_date="2026-12-10", due_date="2026-12-10", id="t1"),
        Task("Other card", proj.id, "Doing",
             start_date="2026-12-12", due_date="2026-12-12", id="t2"),
    ]
    return make_board(path, [proj], tasks)


def reached_board(path: Path) -> Board:
    proj = Project("Plat", "sky", id="mp")
    tasks = [
        Task("Rate limiting", proj.id, "Doing", start_date="2026-12-11",
             due_date="2026-12-11", milestone=True, id="m1"),
        Task("Open work", proj.id, "Doing", start_date="2026-12-14",
             due_date="2026-12-16", id="o1"),
    ]
    return make_board(path, [proj], tasks)


def milestone_board(path: Path, *, start: str, due: str,
                    milestone: bool = False) -> Board:
    proj = Project("Plat", "sky", id="mp")
    task = Task("Rate limiting", proj.id, "Doing", start_date=start, due_date=due,
                milestone=milestone, id="m1")
    return make_board(path, [proj], [task])


def link_board(path: Path) -> Board:
    proj = Project("Web", "sky", id="pw")
    tasks = [
        Task("Launch new homepage", proj.id, "Backlog", id="l1"),
        Task("Crash reporting", proj.id, "Review", id="c1"),
    ]
    return make_board(path, [proj], tasks)


def legacy_board(path: Path) -> Board:
    """The kg legacy board (six tasks change under the link migration); the
    milestone offer is marked done so only the link migration is under test."""
    b = _kg.legacy(path)
    b.settings["migrations"] = {"milestones": 1}
    b.save()
    return b


def legacy_one_board(path: Path) -> Board:
    """A legacy board whose link migration changes exactly one task."""
    proj = Project("Web", "sky", id="pw")
    tasks = [
        Task("Target", proj.id, "Doing", id="t2"),
        Task("Legacy: write release notes", proj.id, "Doing", blocked=False,
             depends_on=["t2"], id="t1"),
    ]
    return make_board(path, [proj], tasks, settings={
        "calendar": {"weekend": [5, 6], "countries": []},
        "migrations": {"milestones": 1},
        "seen_view_renumber_2026_07": True,
    })


def offer_board(path: Path) -> Board:
    """The one-day board with no milestones mark: the offer opens."""
    b = _kg.one_day(_kg.shifted(path), TODAY)
    b.settings = {
        "calendar": {"weekend": [5, 6], "countries": []},
        "migrations": {"links": 1},
        "seen_view_renumber_2026_07": True,
    }
    b.save()
    return b


def template_board(path: Path) -> Board:
    proj = Project("Plat", "sky", id="pp")
    task = Task("Existing task", proj.id, "Doing", id="e1")
    b = make_board(path, [proj], [task], settings={
        **SETTINGS,
        "templates": [{"name": "Two step", "tasks": [{"title": "A"}, {"title": "B"}]}],
    })
    return b


def two_board_registry(tmp_path: Path) -> tuple[Path, Path, Registry]:
    """Two registered boards a and b; returns (path_a, path_b, registry)."""
    a_dir, b_dir = tmp_path / "a", tmp_path / "b"
    a_dir.mkdir(parents=True, exist_ok=True)
    b_dir.mkdir(parents=True, exist_ok=True)
    pa, pb = a_dir / "board.json", b_dir / "board.json"
    make_board(pa, [Project("Alpha", "sky", id="pa")],
               [Task("Alpha task", "pa", "Doing", id="ta")])
    make_board(pb, [Project("Beta", "lime", id="pb")],
               [Task("Beta task", "pb", "Doing", id="tb")])
    reg_path = tmp_path / "boards.json"
    reg = Registry(
        path=reg_path,
        entries=[
            BoardEntry("a", "Board A", "sky", str(pa)),
            BoardEntry("b", "Board B", "lime", str(pb)),
        ],
        last="a",
        main_path=str(pa),
    )
    return pa, pb, reg


# --- reading the product's surfaces ---------------------------------------
def status_widget(app):
    """The mounted `#statusline` on the main screen (whatever screen is on top)."""
    for screen in app.screen_stack:
        found = list(screen.query("#statusline"))
        if found:
            return found[0]
    raise AssertionError("no #statusline is mounted (incS3 seat missing)")


def _render_plain(widget) -> str:
    rendered = widget.render()
    plain = getattr(rendered, "plain", None)
    if plain is not None:
        return str(plain)
    return str(rendered)


def status_text(app) -> str:
    return _render_plain(status_widget(app))


def toast_texts(app) -> list[str]:
    out = []
    for t in app.screen.query("Toast"):
        rendered = t.render()
        plain = getattr(rendered, "plain", None)
        out.append(str(plain if plain is not None else rendered))
    return out


def notification_texts(app) -> list[str]:
    return [str(n.message) for n in app._notifications]


def painted_cells(app, widget) -> list[list[tuple[str, str | None]]]:
    """Per painted cell of `widget`: (char, foreground hex or None)."""
    r = widget.region
    strips = app.screen._compositor.render_strips(app.screen.size)
    rows = []
    for y in range(r.y, r.y + r.height):
        cells = []
        s = strips[y]
        row = s.crop(r.x, r.x + r.width)
        for seg in row:
            style = seg.style
            hx = (style.color.triplet.hex.lower()
                  if style and style.color and style.color.triplet else None)
            cells += [(ch, hx) for ch in seg.text]
        rows.append(cells)
    return rows


def status_row_cells(app) -> list[tuple[str, str | None]]:
    return painted_cells(app, status_widget(app))[0]


def outcome_app(board: Board):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def outcome_app_registry(board_path: Path, registry: Registry):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(board_path), registry=registry,
                        team_sync_interval=1e9)
