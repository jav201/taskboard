"""Shared seams for incG1's tests (batch 2026-12-17-batch-03 · US-5701 · US-5702):
project stages in the model, the project form's stage editor and the people
directory's email.

Every expected value is read from `incG1/examples/examples.json` (`EX`), never retyped.
Boards are raw JSON files under `tmp_path` (the suite's conftest fakes `Path.home`), so
a board carries `stages`/`stage` keys on the base tree too (they ride `extra` there).
The new product seams (`models.project_stages`, `models.task_stage`,
`models.apply_project_stages`, the `#f-stage*` widgets, `Person.email`) are reached
lazily inside the tests (`need`), so the suite collects on the base tree and each node
fails RED on its own.

No real clipboard is ever read or written: `no_clipboard` (autouse in every incG1
file) replaces the three clipboard seams with recorders.
"""
from __future__ import annotations

import copy
import importlib
import json
from datetime import date
from pathlib import Path

import pytest
from rich.text import Text

_REPO = Path(__file__).resolve().parents[1]
EX_PATH = (_REPO / ".dev-flow" / "2026-12-17-batch-03" / "incG1" / "examples"
           / "examples.json")
EX = json.loads(EX_PATH.read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])
PORTAL = EX["stored_shape"]["with_stages"]["stages"]        # the three named stages
KEYS = EX["stored_shape"]["stage_record_keys"]
STATES = EX["stage_states"]
CAL = {"weekend": [5, 6], "countries": ["MX", "US"]}        # no calendar notice at start


def ex(*path):
    """One committed expected value, by its path in `examples.json`."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def stage_dict(stage) -> dict:
    """A `Stage` value as the stored record (keys in `stage_record_keys` order)."""
    if isinstance(stage, dict):
        return {k: stage[k] for k in KEYS}
    return {k: getattr(stage, k) for k in KEYS}


def stages_of(project) -> list[dict]:
    """`models.project_stages(project)` as records; asserts the reader returns a tuple."""
    out = need("taskboard.models", "project_stages")(project)
    assert isinstance(out, tuple), type(out)
    return [stage_dict(s) for s in out]


# --------------------------------------------------------------------------- #
# frozen today, recorded clipboard
# --------------------------------------------------------------------------- #
class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture
def frozen(monkeypatch):
    """`date.today()` is the examples' Thursday in every module that reads it."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app",
                 "taskboard.modals", "taskboard.dates"):
        mod = importlib.import_module(name)
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", _Today)
    models = importlib.import_module("taskboard.models")
    caches = [getattr(models, n) for n in ("_country_calendar", "_board_holidays")
              if hasattr(getattr(models, n, None), "cache_clear")]
    for cache in caches:
        cache.cache_clear()
    yield TODAY
    for cache in caches:
        cache.cache_clear()


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """Rule 4: the operator's clipboard is never touched. Every seam records its calls."""
    calls: list[tuple[str, tuple]] = []

    def _rec(name, result):
        def fn(*args, **kwargs):
            calls.append((name, args))
            return result
        return fn

    for modname in ("taskboard.models", "taskboard.app", "taskboard.modals"):
        mod = importlib.import_module(modname)
        for name, result in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                             ("grab_clipboard_image", None)):
            if hasattr(mod, name):
                monkeypatch.setattr(mod, name, _rec(name, result))
    return calls


# --------------------------------------------------------------------------- #
# boards on disk
# --------------------------------------------------------------------------- #
def settings() -> dict:
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True, "calendar": dict(CAL)}


def project(pid: str, name: str, stages=None, **extra) -> dict:
    d = {"id": pid, "name": name, "color": extra.pop("color", "sky"),
         "status": extra.pop("status", "on_track")}
    d.update(extra)
    if stages is not None:
        d["stages"] = copy.deepcopy(stages)
    return d


def task(tid: str, title: str, pid: str | None, stage=None, **extra) -> dict:
    d = {"id": tid, "title": title, "project_id": pid, "phase": extra.pop("phase", "Doing")}
    d.update(extra)
    if stage is not None:
        d["stage"] = stage
    return d


def write_board(path: Path, projects: list[dict], tasks: list[dict] | None = None) -> Path:
    """A raw board file: what an older or another taskboard, or a hand edit, left."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"phases": ["Backlog", "Doing", "Review", "Done"], "projects": projects,
            "tasks": tasks or [], "settings": settings()}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def portal_board(path: Path, *, stages=None, extra_projects=(), tasks=None) -> Path:
    """The examples' sample: project `p1` holding the three stages and four tasks staged
    `s2`/`s3`/`s9`/none (`form.orphan.before`), plus every shipped field off its
    default so an edit that changed one would show."""
    before = ex("form", "orphan", "before")
    rows = tasks if tasks is not None else [
        task(r["task"], f"Task {r['task']}", "p1", stage=r["stage"]) for r in before]
    p1 = project("p1", "Portal", PORTAL if stages is None else stages, color="fuchsia",
                 status="paused", pinned=True, start_date="2026-11-16",
                 due_date="2026-12-23", date_links="together", country="MX")
    return write_board(path, [p1, *extra_projects], rows)


def canonical(path: Path) -> Path:
    """The board as the product writes it (one load + save), so a later byte comparison
    measures the action under test, not the first rewrite of a hand-written file."""
    from taskboard.models import Board
    Board.load(path).save()
    return Path(path)


def write_registry(root: Path, entries: list[tuple], last: str) -> Path:
    """`<root>/boards.json` for `(id, name, colour, path)` entries."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    reg = root / "boards.json"
    reg.write_text(json.dumps({"version": 1, "last": last, "boards": [
        {"id": bid, "name": name, "color": color, "path": str(path),
         "last_opened": "2026-12-17T09:00", "archived": False}
        for bid, name, color, path in entries]}, indent=2), encoding="utf-8")
    return reg


def records(path: Path, key: str = "projects") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))[key]


def record(path: Path, pid: str, key: str = "projects") -> dict:
    return next(r for r in records(path, key) if r.get("id") == pid)


def record_named(path: Path, name: str) -> dict:
    return next(r for r in records(path) if r.get("name") == name)


def folder_snapshot(folder: Path):
    out = []
    for item in sorted(Path(folder).rglob("*")):
        rel = str(item.relative_to(folder))
        if item.is_dir():
            out.append((rel, "dir"))
        else:
            out.append((rel, "file", item.read_bytes(), item.stat().st_mtime_ns))
    return out


# --------------------------------------------------------------------------- #
# the app and the pilot
# --------------------------------------------------------------------------- #
def make_app(path: Path, registry=None):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(path), registry=registry, team_sync_interval=1e9)


async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def boot(pilot) -> None:
    """Leave the boards home if it opened, and clear any start-up toast."""
    await settle(pilot)
    if type(pilot.app.screen).__name__ == "BoardsHome":
        await pilot.press("escape")
        await settle(pilot)
    assert type(pilot.app.screen).__name__ != "BoardsHome"
    pilot.app.clear_notifications()


async def open_new(pilot):
    await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
    await settle(pilot)
    assert type(pilot.app.screen).__name__ == "ProjectModal", "`p` did not open the form"
    return pilot.app.screen


async def open_picker(pilot, pid: str):
    app = pilot.app
    if type(app.screen).__name__ != "ProjectPicker":     # a saved edit leaves it open
        await pilot.press("P")
        await settle(pilot)
    assert type(app.screen).__name__ == "ProjectPicker", "`P` did not open Projects"
    from textual.widgets import OptionList
    app.screen.query_one("#proj-list", OptionList).highlighted = \
        [p.id for p in app.board.projects].index(pid)
    await pilot.pause()
    return app.screen


async def open_edit(pilot, pid: str = "p1"):
    await open_picker(pilot, pid)
    await pilot.press("e")
    await settle(pilot)
    assert type(pilot.app.screen).__name__ == "ProjectModal", "`e` did not open the form"
    return pilot.app.screen


async def post_key(pilot, key: str, char: str | None):
    """`events.Key(key, char)` through the driver, as a terminal delivers it: `ESC n`
    arrives as Key("alt+n", "n") — a PRINTABLE key, so an input would take it unless the
    binding is a priority one (the pilot's own `press("alt+n")` sends char None)."""
    from textual import events
    app = pilot.app
    ev = events.Key(key, char)
    ev.set_sender(app)
    app._driver.send_message(ev)
    await settle(pilot, 2)


async def type_text(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


async def focus(pilot, screen, wid: str):
    w = screen.query_one(f"#{wid}")
    w.focus()
    await pilot.pause()
    return w


async def fill(pilot, screen, wid: str, value: str) -> None:
    """Set a field's whole text (one `Input.Changed`, as a paste would post)."""
    from textual.widgets import Input
    inp = screen.query_one(f"#{wid}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = value
    await settle(pilot, 2)


async def retype(pilot, screen, wid: str, text: str) -> None:
    """Clear a field and type `text` key by key."""
    from textual.widgets import Input
    inp = screen.query_one(f"#{wid}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = ""
    await pilot.pause()
    await type_text(pilot, text)


async def set_state(pilot, screen, state: str) -> None:
    from textual.widgets import Select
    screen.query_one("#f-stage-state", Select).value = state
    await settle(pilot, 2)


async def highlight(pilot, screen, index: int | None) -> None:
    from textual.widgets import OptionList
    screen.query_one("#f-stages", OptionList).highlighted = index
    await settle(pilot, 2)


async def add_stage(pilot, name: str = "", start: str = "", end: str = "",
                    state: str | None = None) -> None:
    """`alt+n` as the terminal sends it, then the four fields."""
    screen = pilot.app.screen
    await post_key(pilot, "alt+n", "n")
    if name:
        await fill(pilot, screen, "f-stage-name", name)
    if start:
        await fill(pilot, screen, "f-stage-start", start)
    if end:
        await fill(pilot, screen, "f-stage-end", end)
    if state is not None:
        await set_state(pilot, screen, state)


async def save(pilot) -> None:
    await pilot.press("alt+s")
    await settle(pilot)


# --------------------------------------------------------------------------- #
# reading the form
# --------------------------------------------------------------------------- #
def plain(visual) -> str:
    return visual.plain if isinstance(visual, Text) else str(visual)


def stage_list(screen):
    from textual.widgets import OptionList
    return screen.query_one("#f-stages", OptionList)


def rows(screen) -> list[str]:
    ol = stage_list(screen)
    return [plain(ol.get_option_at_index(i).prompt) for i in range(ol.option_count)]


def fields(screen) -> dict:
    from textual.widgets import Input, Select
    return {"name": screen.query_one("#f-stage-name", Input).value,
            "start": screen.query_one("#f-stage-start", Input).value,
            "end": screen.query_one("#f-stage-end", Input).value,
            "state": screen.query_one("#f-stage-state", Select).value}


def focused_id(app) -> str | None:
    return getattr(app.focused, "id", None)


def notes(app) -> list:
    return list(app._notifications)


def warnings_with(app, text: str) -> list:
    """The notices whose text is exactly `text`; each must be a plain-text warning."""
    hits = [n for n in app._notifications if str(n.message) == text]
    for n in hits:
        assert n.severity == "warning", (text, n.severity)
        assert n.markup is False, (text, "markup on")
    return hits


def undo_ids(app) -> list[int]:
    return [id(e) for e in app._undo_stack]


def task_stages(app, ids) -> list[dict]:
    """Each task's stored stage (the field, cleaned; no membership)."""
    task_stage = need("taskboard.models", "task_stage")
    return [{"task": tid, "stage": task_stage(None, app.board.task_by_id(tid))}
            for tid in ids]


def file_task_stages(path: Path, ids) -> list[dict]:
    recs = {r["id"]: r for r in records(path, "tasks")}
    return [{"task": tid, "stage": recs[tid].get("stage")} for tid in ids]
