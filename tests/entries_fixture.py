"""Shared seams for incG2's tests (batch 2026-12-17-batch-03 · US-5702): the entry log on `E`.

Every expected value is read from `incG2/examples/examples.json` (`EX`), never retyped.
The fixture INPUTS (the stages, the twelve stored entries, the people, the tasks, the
hostile stored values, the lines typed for each echo/plan/outcome and the selection they
were computed with) are read from the committed examples script itself: its top-level
definitions are extracted with `ast` (nothing in it is run but those literal
definitions), so a line or a selection is never retyped either.

Boards are raw JSON files under `tmp_path` (the suite's conftest fakes `Path.home`), with
`people.json` beside them (the app's people directory sits beside the registry, and an app
built without a registry has its registry beside the board). The new product seams
(`taskboard.entries`, `strip.echo_entry`, `strip.EntryPlan`, `TaskboardApp._entry_selection`,
the `E` row) are reached lazily inside the tests (`need`), so the suite collects on the
base tree and each node fails RED on its own.

No real clipboard is ever read or written (`no_clipboard`, autouse wherever imported) and
no connection is opened (`nothing_sent`).
"""
from __future__ import annotations

import ast
import copy
import importlib
import json
import socket
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from rich.text import Text

_REPO = Path(__file__).resolve().parents[1]
INC = _REPO / ".dev-flow" / "2026-12-17-batch-03" / "incG2"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))
SCRIPT = INC / "examples" / "compute_examples.py"

TODAY = date.fromisoformat(EX["today"])
KEYS = EX["constants"]["entry_keys"]
MSG = EX["messages"]
CAL = {"weekend": [5, 6], "countries": ["MX", "US"]}        # the examples' default codes


import re
from datetime import timedelta

_RESOLVE_OPEN_RE = re.compile(r"(resolves «[^»]+» · open )(\d+) days")


def _rebase_resolve(value):
    """Re-baseline incG2 resolve echoes for inc10B (B9-2, LLR-6011.1):
    `open <N> days` -> `open <W> wd` counted on the fixture calendar."""
    if isinstance(value, str):
        if "resolves «" not in value:
            return value
        from taskboard import dates, models
        cal = models.board_calendar(models.Board([], [], Path("unused.json"), {"calendar": CAL}))
        return _RESOLVE_OPEN_RE.sub(
            lambda m: f"{m.group(1)}{dates.workdays_between(TODAY - timedelta(days=int(m.group(2))), TODAY, cal)} wd",
            value,
        )
    if isinstance(value, dict):
        return {k: _rebase_resolve(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_rebase_resolve(v) for v in value]
    return value


def ex(*path):
    """One committed expected value, by its path in `examples.json`
    (resolve echoes re-baselined to working days for inc10B, LLR-6011.1)."""
    node = EX
    for key in path:
        node = node[key]
    return _rebase_resolve(copy.deepcopy(node))


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


# --------------------------------------------------------------------------- #
# the committed inputs, read from the examples script (never retyped)
# --------------------------------------------------------------------------- #
_TREE = ast.parse(SCRIPT.read_text(encoding="utf-8"))
_INPUT_NAMES = {"ENTRIES_MAX", "ENTRY_FIELD_MAX", "STAKEHOLDERS_MAX", "STAGES", "ENTRIES",
                "PEOPLE", "TASKS", "PROJECT", "PROJECTS", "hostile_cases", "hostile_entry",
                "many", "exact", "_new", "_valid", "followed_after_due", "_full", "_ghost",
                "followups_out_of_order", "followups_same_day",
                "alone", "_sel_cases"}


def _inputs() -> dict:
    keep, seen = [], set()
    for node in _TREE.body:
        if isinstance(node, ast.FunctionDef) and node.name in ("entry", "person"):
            keep.append(node)
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id in _INPUT_NAMES and node.targets[0].id not in seen):
            seen.add(node.targets[0].id)        # the first definition only (PROJECTS)
            keep.append(node)
    ns: dict = {"SimpleNamespace": SimpleNamespace}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(SCRIPT), "exec"), ns)
    missing = _INPUT_NAMES - set(ns)
    assert not missing, f"the examples script no longer defines {sorted(missing)}"
    return ns


FX = _inputs()


def _path(node) -> list:
    out = []
    while isinstance(node, ast.Subscript):
        sl = node.slice
        out.append(sl.value if isinstance(sl, ast.Constant) else None)
        node = node.value
    if isinstance(node, ast.Name):
        out.append(node.id)
    return out[::-1]


def _call(node):
    """`(line, selection)` of `echo_entry(line, selection, TODAY)[...]` / `plan_of(...)`."""
    if isinstance(node, ast.Subscript):
        node = node.value
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in ("echo_entry", "plan_of")):
        return ast.literal_eval(node.args[0]), ast.literal_eval(node.args[1])
    return None


def _calls():
    named, echo, ghost, plans, outcomes, clean, commit = {}, {}, {}, {}, {}, {}, {}
    for node in _TREE.body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1):
            continue
        tgt, val = node.targets[0], node.value
        if isinstance(tgt, ast.Name):
            c = _call(val)
            if c is not None:
                named.setdefault(tgt.id, c)
            continue
        p = _path(tgt)
        if p == ["o", "echo"] and isinstance(val, ast.Dict):
            for k, v in zip(val.keys, val.values):
                if (c := _call(v)) is not None:
                    echo[k.value] = c
        elif len(p) == 3 and p[:2] == ["o", "echo"]:
            if (c := _call(val)) is not None:
                echo[p[2]] = c
        elif p == ["o", "ghost"] and isinstance(val, ast.Dict):
            for k, v in zip(val.keys, val.values):
                if (c := _call(v)) is not None:
                    ghost[k.value] = c
                elif isinstance(v, ast.Subscript) and isinstance(v.value, ast.Name):
                    ghost[k.value] = v.value.id                # resolved below
        elif p == ["o", "plans"] and isinstance(val, ast.Dict):
            for k, v in zip(val.keys, val.values):
                if isinstance(v, ast.Name):
                    plans[k.value] = v.id
        elif p == ["o", "outcomes"] and isinstance(val, ast.Dict):
            for k, v in zip(val.keys, val.values):
                if isinstance(v, ast.Call) and v.args and isinstance(v.args[0], ast.Name):
                    outcomes[k.value] = v.args[0].id
        elif p == ["o", "clean"] and isinstance(val, ast.Dict):
            for k, v in zip(val.keys, val.values):
                inner = next(n for n in ast.walk(v) if isinstance(n, ast.Call)
                             and isinstance(n.func, ast.Attribute)
                             and n.func.attr == "clean_line")
                clean[k.value] = eval(compile(ast.Expression(inner.args[0]), "clean", "eval"))
        elif p == ["o", "commit_hostile"] and isinstance(val, ast.Dict):
            for k, v in zip(val.keys, val.values):
                inner = next((n for n in ast.walk(v) if isinstance(n, ast.Call)
                              and isinstance(n.func, ast.Name)
                              and n.func.id == "commit_entries"), None)
                if inner is not None:
                    commit[k.value] = eval(compile(ast.Expression(inner.args[0]),
                                                   "commit", "eval"), dict(FX))
    ghost = {k: (named[v] if isinstance(v, str) else v) for k, v in ghost.items()
             if not isinstance(v, str) or v in named}
    plans = {k: named[v] for k, v in plans.items() if v in named}
    outcomes = {k: named[v] for k, v in outcomes.items()}
    return named, echo, ghost, plans, outcomes, clean, commit


NAMED, ECHO_IN, GHOST_IN, PLAN_IN, OUTCOME_IN, CLEAN_IN, COMMIT_IN = _calls()


def _targets_in() -> list:
    """The `(name, selection)` pairs of the examples' `targets` loop."""
    for node in _TREE.body:
        if isinstance(node, ast.For) and any(isinstance(n, ast.Constant) and n.value == "targets"
                                             for n in ast.walk(node)):
            return list(ast.literal_eval(node.iter))
    raise AssertionError("the examples script has no targets loop")


TARGETS_IN = dict(_targets_in())
SEL_CASES = FX["_sel_cases"]
STAGE_NAMES = {s.id: s.name for s in FX["STAGES"]}
PORTAL = FX["PROJECT"]
APP_PROJECT = FX["PROJECTS"][1]


def sel(value):
    """A selection literal as the product takes it (a tuple or None)."""
    return tuple(value) if isinstance(value, (list, tuple)) else value


# --------------------------------------------------------------------------- #
# frozen today, recorded clipboard, no network
# --------------------------------------------------------------------------- #
class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


def _caches():
    models = importlib.import_module("taskboard.models")
    return [getattr(models, n) for n in ("_country_calendar", "_board_holidays")
            if hasattr(getattr(models, n, None), "cache_clear")]


@pytest.fixture
def frozen(monkeypatch):
    """`date.today()` is the examples' Thursday in every module that reads it."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
                 "taskboard.dates", "taskboard.strip", "taskboard.entries"):
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:          # `entries` on the base tree
            continue
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", _Today)
    for cache in _caches():
        cache.cache_clear()
    yield TODAY
    for cache in _caches():
        cache.cache_clear()


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """Rule 4: the operator's clipboard is never touched. Every seam records its calls."""
    calls: list = []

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


@pytest.fixture
def nothing_sent(monkeypatch):
    """The stakeholder's email is never sent: no connection is opened.

    One connect is not the app's and passes: the stdlib's own `socket.socketpair()`.
    Windows has no AF_UNIX pair, so it builds one by connecting two of this process's
    sockets over loopback, and asyncio's event loop makes its self-pipe that way at
    the test's setup — refusing it stopped the loop from starting (CI, windows-latest).
    Every other `connect` and `create_connection` is still refused and recorded."""
    calls: list = []
    real_connect, real_socketpair = socket.socket.connect, socket.socketpair
    pairing: list = []

    def refuse(*args, **kwargs):
        calls.append(args)
        raise OSError("no network in this test")

    def connect(sock, *args, **kwargs):
        if pairing:                      # inside socket.socketpair() only
            return real_connect(sock, *args, **kwargs)
        return refuse(sock, *args, **kwargs)

    def socketpair(*args, **kwargs):
        pairing.append(True)
        try:
            return real_socketpair(*args, **kwargs)
        finally:
            pairing.pop()

    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "socketpair", socketpair)
    import webbrowser
    monkeypatch.setattr(webbrowser, "open", refuse)
    return calls


# --------------------------------------------------------------------------- #
# boards and the people directory on disk
# --------------------------------------------------------------------------- #
def settings(calendar_add=None) -> dict:
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    cal = dict(CAL)
    if calendar_add:
        cal["add"] = list(calendar_add)
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True, "calendar": cal}


def stage_rows(stages) -> list[dict]:
    return [dict(vars(s)) for s in stages]


def project_rec(p: dict, *, entries="keep") -> dict:
    """A board-file project record from one of the examples' projects. `entries`:
    "keep" writes the project's stored entries (none → no key), None writes no key,
    any other value is written verbatim (a hostile stored value)."""
    rec = {"id": p["id"], "name": p["name"], "color": "sky", "status": "on_track"}
    if p.get("stages"):
        rec["stages"] = stage_rows(p["stages"])
    if entries == "keep":
        if p.get("entries"):
            rec["entries"] = copy.deepcopy(p["entries"])
    elif entries is not None:
        rec["entries"] = copy.deepcopy(entries)
    return rec


def task_recs(tasks=None) -> list[dict]:
    out = []
    for t in (FX["TASKS"].values() if tasks is None else tasks):
        rec = {"id": t.id, "title": f"Task {t.id}", "project_id": t.project_id,
               "phase": "Doing"}
        if t.stage is not None:
            rec["stage"] = t.stage
        out.append(rec)
    return out


def write_people(folder: Path, people=None) -> Path:
    path = Path(folder) / "people.json"
    rows = []
    for p in (FX["PEOPLE"].values() if people is None else people):
        rec = {"id": p.id, "name": p.name, "role": p.role, "note": p.note}
        if p.email:
            rec["email"] = p.email
        rows.append(rec)
    path.write_text(json.dumps({"version": 1, "people": rows}, indent=2, ensure_ascii=False),
                    encoding="utf-8")
    return path


def write_board(path: Path, projects: list[dict], tasks=None, *, calendar_add=None,
                people=None) -> Path:
    """A raw board file plus the people directory beside it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"phases": ["Backlog", "Doing", "Review", "Done"], "projects": projects,
            "tasks": task_recs() if tasks is None else tasks,
            "settings": settings(calendar_add)}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    write_people(path.parent, people)
    return path


def main_board(path, *, portal_entries="keep", calendar_add=None, tasks=None) -> Path:
    """The examples' two-project board: `p-portal` (four stages, twelve entries) and
    `p-app` (no stage, no entry), plus the four fixture tasks. `tasks=[]` gives a board
    on which nothing is selected: the app's `_select_first` puts the selection on the
    first visible task whenever there is one, so "no selection" exists only there."""
    return write_board(path, [project_rec(PORTAL, entries=portal_entries),
                              project_rec(APP_PROJECT, entries=None)],
                       tasks, calendar_add=calendar_add)


def single_board(path, *, portal_entries="keep", tasks=None) -> Path:
    return write_board(path, [project_rec(PORTAL, entries=portal_entries)], tasks)


def full_board(path) -> Path:
    return write_board(path, [project_rec(FX["_full"])])


def ghost_board(path) -> Path:
    return write_board(path, [project_rec(FX["_ghost"]), project_rec(APP_PROJECT, entries=None)])


def alone_board(path) -> Path:
    return write_board(path, [project_rec(FX["alone"])])


def canonical(path: Path) -> Path:
    """The board as the product writes it (one load + save)."""
    from taskboard.models import Board
    Board.load(path).save()
    return Path(path)


def person_objects() -> dict:
    from taskboard.people import Person
    return {h: Person(p.id, p.name, p.role, p.note, email=p.email)
            for h, p in FX["PEOPLE"].items()}


def load(path: Path, people=None):
    """`Board.load` plus the people directory the app hands every board (E3-G2-11)."""
    from taskboard.models import Board
    board = Board.load(path)
    board.people = person_objects() if people is None else people
    return board


def records(path: Path, key: str = "projects") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))[key]


def record(path: Path, pid: str, key: str = "projects") -> dict:
    return next(r for r in records(path, key) if r.get("id") == pid)


# --------------------------------------------------------------------------- #
# reading the product's values
# --------------------------------------------------------------------------- #
def entries_mod():
    return importlib.import_module("taskboard.entries")


def entry_dict(e) -> dict:
    """An `Entry` as the stored record (keys in `entry_keys` order)."""
    out = {}
    for k in KEYS:
        v = e[k] if isinstance(e, dict) else getattr(e, k)
        out[k] = list(v) if k == "stakeholders" else v
    return out


def read_entries(project) -> list[dict]:
    got = need("taskboard.entries", "project_entries")(project)
    assert isinstance(got, tuple), type(got)
    return [entry_dict(e) for e in got]


def iso(v):
    return v.isoformat() if isinstance(v, date) else v


def plan_get(plan, key):
    v = plan[key] if isinstance(plan, dict) else getattr(plan, key)
    if key == "stakeholders" and v is not None:
        return list(v)
    return iso(v)


def plan_matches(plan, expected: dict, skip=()) -> None:
    assert plan is not None, "an accepted echo carries no plan"
    for key, want in expected.items():
        if key in skip:
            continue
        assert plan_get(plan, key) == want, (key, plan_get(plan, key), want)


def echo(board, selection, text, today=TODAY):
    fn = need("taskboard.strip", "echo_entry")
    return fn(board, sel(selection), text, today)


def plain(visual) -> str:
    return visual.plain if isinstance(visual, Text) else str(visual)


# --------------------------------------------------------------------------- #
# the app and the pilot
# --------------------------------------------------------------------------- #
def make_app(path: Path):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(path), team_sync_interval=1e9)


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


def select(app, *, stage_sel=None, task=None, project=None) -> None:
    """incG3's one selection seam `stage_sel` (set directly until incG3 lands, R-E3-3),
    the selected task and the focused project.

    incG3 has landed (E4 integration of incG3+G4): `stage_sel` lives only while the stage
    mode holds (LLR-5721.6 keeps it `None` elsewhere) and is healed to the drawn rows
    (LLR-5729.1), so a stage selection is set with the gantt showing — the action the `3`
    key runs — never in another view, where the next repaint clears it."""
    if stage_sel is not None and app.view_mode != "gantt":
        app.action_view("gantt")
    app.stage_sel = sel(stage_sel)
    app.selected_task_id = task
    app.focused_project_id = project


def strips(app) -> list:
    mod = importlib.import_module("taskboard.strip")
    out = []
    for screen in app.screen_stack:
        out.extend(screen.query(mod.WhenStrip))
    return out


def the_strip(app):
    """(strip, input, echo Static, hint Static) of the one open entry strip."""
    found = strips(app)
    assert len(found) == 1, f"expected one WhenStrip, found {len(found)}"
    st = found[0]
    assert getattr(st, "kind", None) == "entry", f"strip kind {getattr(st, 'kind', None)!r}"
    inp = st.query_one("#when-input")
    echo_w = st.query_one("#when-echo")
    hint_w = st.query_one("#when-hint")
    return st, inp, echo_w, hint_w


async def open_entry(pilot):
    await pilot.press("E")
    await settle(pilot)
    return the_strip(pilot.app)


async def put_line(pilot, line: str) -> None:
    """Set the entry line's text (one `Input.Changed`, as a paste posts it)."""
    _st, inp, _e, _h = the_strip(pilot.app)
    inp.value = line
    await settle(pilot, 2)


async def type_keys(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


def painted(app, widget) -> str:
    rows = app.screen._compositor.render_strips(app.screen.size)
    r = widget.region
    return "\n".join(rows[y].crop(r.x, r.x + r.width).text
                     for y in range(r.y, r.y + r.height)).rstrip()


def painted_echo(app, expected: str) -> tuple[str, str]:
    """(what the echo row paints, the expected text cut to that row's width)."""
    cut = need("taskboard.strip", "_cut")
    _st, _inp, echo_w, _h = the_strip(app)
    return painted(app, echo_w), cut(expected, echo_w.region.width).rstrip()


def status(app):
    """(the status line's plain text, its `(text, undo)` outcome)."""
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r)), w.outcome


def toasts_with(app, text: str) -> list:
    return [n for n in app._notifications if str(n.message) == text]


def project_of(app, pid: str = "p-portal"):
    return app.board.project_by_id(pid)


def stored_entries(app, pid: str = "p-portal"):
    return copy.deepcopy(project_of(app, pid).extra.get("entries", "<absent>"))


class SaveSpy:
    """Counts `Board.save` / `Board.save_atomic` / `Board.add_task` / `Board.delete_task`
    calls; `fail` makes both saves raise `PermissionError`. `add_task` records
    `models.task_stage(project, task)` at the call, before its own save."""

    def __init__(self, monkeypatch):
        from taskboard import models
        self.counts = {"save": 0, "save_atomic": 0, "add_task": 0, "delete_task": 0}
        self.fail = False
        self.stage_at_add: list = []
        real_save, real_atomic = models.Board.save, models.Board.save_atomic
        real_add, real_del = models.Board.add_task, models.Board.delete_task
        spy = self

        def save(board):
            spy.counts["save"] += 1
            if spy.fail:
                raise PermissionError("denied by the test")
            return real_save(board)

        def save_atomic(board):
            spy.counts["save_atomic"] += 1
            if spy.fail:
                raise PermissionError("denied by the test")
            return real_atomic(board)

        def add_task(board, task):
            spy.counts["add_task"] += 1
            task_stage = getattr(models, "task_stage", None)
            proj = board.project_by_id(task.project_id)
            spy.stage_at_add.append(task_stage(proj, task) if task_stage else None)
            return real_add(board, task)

        def delete_task(board, tid, *args, **kwargs):
            spy.counts["delete_task"] += 1
            return real_del(board, tid, *args, **kwargs)

        monkeypatch.setattr(models.Board, "save", save)
        monkeypatch.setattr(models.Board, "save_atomic", save_atomic)
        monkeypatch.setattr(models.Board, "add_task", add_task)
        monkeypatch.setattr(models.Board, "delete_task", delete_task)

    def reset(self):
        for k in self.counts:
            self.counts[k] = 0

    @property
    def saves(self) -> int:
        return self.counts["save"] + self.counts["save_atomic"]
