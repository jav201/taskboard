"""Shared seams for incP0's tests (batch 2026-12-18-batch-01 · US-5801..5803): the notice
tray, the one-line toast row, the counter and the `y` panel.

Every expected value is read from `incP0/examples/examples.json` (`EX`), never retyped.
The fixture INPUTS (the projects Portal Acme, App móvil, Campaña Q4, Soporte Acme and
Portal Globex, which board holds which, the unreadable Calidad's bytes, the missing Legal,
the registry order) are read from the committed examples script itself: its literal
definitions are extracted with `ast` and only those run, so an input is never retyped.
The session's notices are `EX["session"]["recorded_oldest_first"]`. The tasks are this
file's own inputs (the examples hold none); their titles and ids are derived from the
session's outcome texts and targets, so they cannot drift from the oracle.

Boards are raw JSON files under `tmp_path`; the suite's conftest fakes `Path.home`. The new
product seams (`taskboard.tray`, `ribbon.format_counter`, `ribbon.outcome_room`,
`ribbon.StatusRow`, `ribbon.Counter`, `TaskboardApp.tray`, `_tray_clock`, `action_tray`)
are reached lazily inside the tests (`need`), so the suite collects on the base tree and
each node fails RED alone.

Clocks (the test-case table's "Rules kept"):
- `date.today()` is the examples' Friday in every module that reads it (`frozen`);
- the Ribbon's clock reads the examples' `now`, 12:34:56 local (`ribbon.datetime`);
- a notice's `at` is the stamp clock (`Stamp`): `datetime.now()` in `taskboard.app` and,
  once it exists, `taskboard.tray` — a test sets it to the session's `HH:MM` before each
  notice; it reads the examples' `now` otherwise;
- the toast's 6 s run on the product's `TaskboardApp._tray_clock` seam (E3-P0-12),
  replaced on the app instance by `ToastClock`; one `app._tick()` checks the deadline.

No real clipboard is ever read or written (`no_clipboard`, autouse wherever imported).
"""
from __future__ import annotations

import ast
import copy
import hashlib
import importlib
import io
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
INC = _REPO / ".dev-flow" / "2026-12-18-batch-01" / "incP0"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))
SCRIPT = INC / "examples" / "compute_examples.py"

TODAY = date.fromisoformat(EX["today"])
NOW = datetime.fromisoformat(EX["now"])
SIZES = ((196, 62), (194, 29), (120, 30), (118, 30), (80, 24))
WIDTHS = tuple(w for w, _h in SIZES)
SIZE_IDS = [f"{w}x{h}" for w, h in SIZES]
TOAST_SECONDS = EX["constants"]["toast_seconds"]
ACCENT = EX["constants"]["accent"]


def ex(*path):
    """One committed expected value, by its path in `examples.json`."""
    node = EX
    for key in path:
        node = node[str(key)] if isinstance(node, dict) else node[key]
    return copy.deepcopy(node)


def need(module: str, name: str | None = None):
    """A product seam, reached lazily: absent on base, so the test fails RED there
    (inside the test body, never at collection)."""
    mod = importlib.import_module(module)
    if name is None:
        return mod
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


# --------------------------------------------------------------------------- #
# the committed inputs, read from the examples script (never retyped)
# --------------------------------------------------------------------------- #
_TREE = ast.parse(SCRIPT.read_text(encoding="utf-8"))
_FUNCS = {"S", "E", "P"}
_PROJECTS = {"PORTAL", "APP_MOVIL", "CAMPAIGN", "SUPPORT", "GLOBEX"}


def _name_of(target) -> str | None:
    if isinstance(target, ast.Name):
        return target.id
    if isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name):
        return target.value.id
    return None


def _inputs() -> dict:
    """The projects (`S`/`E`/`P` and the five project literals, `GLOBEX["entries"]`
    included), then the board layout: `<VAR>_PATH = write_board("<stem>", [<projects>])`,
    the unreadable file's text (`CAL_PATH.write_text(...)`), the missing file's name
    (`LEG_PATH = BOARDS_DIR / "<name>"`) and `REGISTRY`'s order of `(name, <VAR>_PATH)`."""
    keep, boards, texts, missing, registry = [], {}, {}, {}, []
    for node in _TREE.body:
        if isinstance(node, ast.FunctionDef) and node.name in _FUNCS:
            keep.append(node)
        elif isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = _name_of(node.targets[0])
            v = node.value
            if name in _PROJECTS:
                keep.append(node)
            elif (isinstance(v, ast.Call) and isinstance(v.func, ast.Name)
                  and v.func.id == "write_board"):
                boards[name] = (v.args[0].value, [e.id for e in v.args[1].elts])
            elif (isinstance(v, ast.BinOp) and isinstance(v.right, ast.Constant)
                  and isinstance(v.left, ast.Name) and v.left.id == "BOARDS_DIR"):
                missing[name] = v.right.value
            elif name == "REGISTRY":
                registry = [(t.elts[0].value, t.elts[1].id) for t in v.elts]
        elif (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
              and isinstance(node.value.func, ast.Attribute)
              and node.value.func.attr == "write_text"
              and isinstance(node.value.func.value, ast.Name)):
            texts[node.value.func.value.id] = node.value.args[0].value
    ns: dict = {"__name__": "incp0_example_inputs"}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(SCRIPT), "exec"), ns)
    missing_names = (_FUNCS | _PROJECTS) - set(ns)
    assert not missing_names, f"the examples script no longer defines {sorted(missing_names)}"
    assert registry, "the examples script no longer defines REGISTRY"
    projects = {k: ns[k] for k in _PROJECTS}
    layout = []                      # (registry name, file name, projects | None, text | None)
    for reg_name, var in registry:
        if var in boards:
            stem, pvars = boards[var]
            layout.append((reg_name, f"{stem}.json", [projects[p] for p in pvars], None))
        elif var in texts and var in missing:
            layout.append((reg_name, missing[var], None, texts[var]))
        else:
            layout.append((reg_name, missing[var], None, None))
    return {"projects": projects, "layout": layout, "S": ns["S"], "E": ns["E"], "P": ns["P"]}


FX = _inputs()
PROJECTS = FX["projects"]
LAYOUT = FX["layout"]                # registry order, as `live.lanes` names it
assert [n for n, *_ in LAYOUT] == [lane["name"] for lane in EX["live"]["lanes"]]
NAMES = [n for n, *_ in LAYOUT]
BOARD_IDS = {name: f"b{i}" for i, name in enumerate(NAMES)}
SESSION = ex("session", "recorded_oldest_first")


def _outcome(text_key: str) -> dict:
    return next(n for n in SESSION if n["severity"] == "outcome" and text_key in n["text"])


# the tasks this file adds (its own inputs; titles derived from the session's outcomes)
_CARGA, _MANUAL = _outcome(" moved to "), _outcome(" due ")
CARGA_ID, CARGA_TITLE = _CARGA["target"]["id"], _CARGA["text"].split(" moved to ")[0]
STAGE_TO = _CARGA["text"].split(" moved to ")[1]
MANUAL_ID, MANUAL_TITLE = _MANUAL["target"]["id"], _MANUAL["text"].split(" due ")[0]
PORTAL_ID = PROJECTS["PORTAL"]["id"]
_STAGES = {s["name"]: s["id"] for s in PROJECTS["PORTAL"]["stages"]}
_STAGE_ORDER = [s["id"] for s in PROJECTS["PORTAL"]["stages"]]
STAGE_FROM = _STAGE_ORDER[_STAGE_ORDER.index(_STAGES[STAGE_TO]) - 1]
PHASES = ["Backlog", "Doing", "Review", "Done"]
TASKS = {
    PORTAL_ID: [
        {"id": CARGA_ID, "title": CARGA_TITLE, "phase": "Doing", "start_date": "2026-12-14",
         "due_date": "2026-12-23", "stage": STAGE_FROM},
        {"id": MANUAL_ID, "title": MANUAL_TITLE, "phase": "Doing", "start_date": "2026-12-16",
         "due_date": "2027-01-06", "stage": _STAGES[STAGE_TO]},
        {"id": "t-pagos", "title": "Pasarela de pagos", "phase": "Doing",
         "start_date": "2026-12-07", "due_date": "2026-12-21", "stage": _STAGES[STAGE_TO]},
    ],
    PROJECTS["APP_MOVIL"]["id"]: [
        {"id": "t-push", "title": "Notificaciones push", "phase": "Backlog",
         "start_date": "2027-02-08", "due_date": "2027-02-12"}],
    PROJECTS["CAMPAIGN"]["id"]: [
        {"id": "t-cierre", "title": "Informe de cierre", "phase": "Doing",
         "start_date": "2026-12-14", "due_date": "2026-12-19"}],
    PROJECTS["SUPPORT"]["id"]: [
        {"id": "t-mesa", "title": "Mesa de ayuda", "phase": "Doing",
         "start_date": "2026-12-14", "due_date": "2027-01-29"}],
}


def settings() -> dict:
    """A board that starts with no notice of its own: migrations done, the renumber
    notice seen, no holiday country (each would be a `notify`, so a notice)."""
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True,
            "calendar": {"weekend": [5, 6], "countries": []}}


def task_recs(pids, tasks=None) -> list[dict]:
    src = TASKS if tasks is None else tasks
    return [dict(t, project_id=pid) for pid in pids for t in src.get(pid, [])]


def write_board(path: Path, projects: list[dict], *, tasks=None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    projects = copy.deepcopy(projects)
    data = {"phases": PHASES, "projects": projects,
            "tasks": task_recs([p["id"] for p in projects], tasks), "settings": settings()}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return path


def write_registry(reg: Path, entries: list[tuple], last: str) -> Path:
    """`boards.json` for `(id, name, colour, path)` entries, in that order."""
    data = {"version": 1, "last": last,
            "boards": [{"id": bid, "name": name, "color": colour, "path": str(path),
                        "last_opened": "2026-12-17T09:00", "archived": False}
                       for bid, name, colour, path in entries]}
    reg.parent.mkdir(parents=True, exist_ok=True)
    reg.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return reg


def write_fixture(root: Path, *, names=None, extra=(), projects=None) -> dict:
    """The examples' boards on disk under `<root>/boards/` and registered in
    `<root>/.taskboard/boards.json` in `REGISTRY`'s order (Desarrollo, Comercial,
    Operación, the unreadable Calidad, the missing Legal), or only `names` of them.
    `extra` adds `(name, projects)` boards after them; `projects` overrides a board's
    projects by name."""
    root = Path(root)
    folder = root / "boards"
    folder.mkdir(parents=True, exist_ok=True)
    entries, paths = [], {}
    overrides = projects or {}
    for name, fname, projs, text in LAYOUT:
        if names is not None and name not in names:
            continue
        path = folder / fname
        if name in overrides:
            write_board(path, overrides[name])
        elif projs is not None:
            write_board(path, projs)
        elif text is not None:
            path.write_text(text, encoding="utf-8")
        entries.append((BOARD_IDS[name], name, "sky", path))
        paths[name] = path
    for i, (name, projs) in enumerate(extra):
        path = folder / f"extra{i}.json"
        write_board(path, projs)
        bid = f"x{i}"
        BOARD_IDS.setdefault(name, bid)
        entries.append((BOARD_IDS[name], name, "pink", path))
        paths[name] = path
    reg = write_registry(root / ".taskboard" / "boards.json", entries, entries[0][0])
    return {"root": root, "folder": folder, "paths": paths, "reg": reg, "entries": entries}


def make_app(built: dict, *, open_name: str | None = None, board_path=None):
    """The app over a written fixture: the registry loaded as `open_app` does, the board
    `open_name` (or the first) open. More than one active board → the home first."""
    from taskboard.app import TaskboardApp
    from taskboard.boards import Registry
    path = Path(board_path) if board_path is not None else \
        built["paths"][open_name or built["entries"][0][1]]
    registry = Registry.load(built["reg"], built["paths"][built["entries"][0][1]])
    if open_name is not None and board_path is None:
        registry.last = BOARD_IDS[open_name]
    return TaskboardApp(board_path=str(path), registry=registry, team_sync_interval=1e9)


def fixture_app(root: Path, **kw):
    """The full examples fixture (five boards, the home first)."""
    open_name = kw.pop("open_name", None)
    built = write_fixture(root, **kw)
    return make_app(built, open_name=open_name), built


def single_app(root: Path, name: str = "Desarrollo", **kw):
    """One registered board alone (no home: its start runs at mount)."""
    built = write_fixture(root, names=(name,), **kw)
    return make_app(built), built


def snapshot(root: Path) -> dict:
    """Every file under `root`: its bytes' digest and its mtime (ns)."""
    out = {}
    for p in sorted(Path(root).rglob("*")):
        if p.is_file():
            out[str(p.relative_to(root))] = (hashlib.sha256(p.read_bytes()).hexdigest(),
                                             p.stat().st_mtime_ns)
    return out


# --------------------------------------------------------------------------- #
# frozen today, the clock, the stamp of a notice, the toast clock, no clipboard
# --------------------------------------------------------------------------- #
class _Today(date):
    day = TODAY

    @classmethod
    def today(cls):
        return cls.day


_DATED = ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
          "taskboard.dates", "taskboard.strip", "taskboard.entries", "taskboard.ribbon",
          "taskboard.boards", "taskboard.lens", "taskboard.inbox")


class _RibbonClock(datetime):
    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return NOW
        return datetime(2026, 12, 18, 18, 34, 56, tzinfo=timezone.utc)


class Stamp:
    """The clock a notice's `at` is read from (`datetime.now()` in `taskboard.app` and in
    `taskboard.tray`); `set("HH:MM")` or `set(datetime)`."""

    def __init__(self, monkeypatch):
        self.mp = monkeypatch
        self._cls = type("_StampClock", (datetime,), {"at": NOW, "now": classmethod(
            lambda cls, tz=None: cls.at if tz is None
            else datetime(2026, 12, 18, 18, 34, 56, tzinfo=timezone.utc))})
        self.patch()

    def patch(self) -> None:
        for name in ("taskboard.app", "taskboard.tray"):
            try:
                mod = importlib.import_module(name)
            except ModuleNotFoundError:
                continue
            if hasattr(mod, "datetime"):
                self.mp.setattr(mod, "datetime", self._cls)

    def set(self, at) -> None:
        if isinstance(at, str):
            hh, mm = (int(x) for x in at.split(":"))
            at = datetime(TODAY.year, TODAY.month, TODAY.day, hh, mm)
        self._cls.at = at
        self.patch()                  # `taskboard.tray` may have been imported since


def set_today(monkeypatch, day: date) -> None:
    """Move `date.today()` (every dated module) to `day`."""
    cls = type("_Day", (date,), {"today": classmethod(lambda c: day)})
    for name in _DATED + ("taskboard.tray",):
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", cls)


@pytest.fixture
def frozen(monkeypatch):
    """TODAY in every module that reads `date.today()`, the Ribbon at 12:34:56, and the
    notice stamp clock (returned) at the examples' `now`."""
    set_today(monkeypatch, TODAY)
    monkeypatch.setattr(importlib.import_module("taskboard.ribbon"), "datetime", _RibbonClock)
    models = importlib.import_module("taskboard.models")
    for name in ("_country_calendar", "_board_holidays"):
        cache = getattr(models, name, None)
        if cache is not None and hasattr(cache, "cache_clear"):
            cache.cache_clear()
    return Stamp(monkeypatch)


class ToastClock:
    """The product's toast clock seam (`TaskboardApp._tray_clock`, E3-P0-12), replaced
    on the app instance; `advance(s)` moves it, `tick()` runs the app's one shared tick."""

    def __init__(self, app, start: float = 1000.0):
        assert hasattr(type(app), "_tray_clock"), "TaskboardApp._tray_clock does not exist"
        self.app, self.t = app, start
        app._tray_clock = lambda: self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds

    async def tick(self, pilot) -> None:
        self.app._tick()
        await settle(pilot)


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """Rule 4: the operator's clipboard is never touched; every seam records its calls."""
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


# --------------------------------------------------------------------------- #
# the pilot
# --------------------------------------------------------------------------- #
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for k in keys:
        await pilot.press(k)
        await settle(pilot, 2)


def screen_name(app) -> str:
    return type(app.screen).__name__


async def leave_home(pilot) -> None:
    """Start the board the home highlights (`enter`), as the owner does."""
    await settle(pilot)
    if screen_name(pilot.app) == "BoardsHome":
        await press(pilot, "enter")
    await settle(pilot)
    assert screen_name(pilot.app) != "BoardsHome"


async def start(pilot) -> None:
    """Past the home when it opened; the board's start has run."""
    await leave_home(pilot)


def tray_of(app):
    """The app's session tray (`TaskboardApp.tray`, I-P0-2)."""
    assert hasattr(app, "tray"), "TaskboardApp.tray does not exist"
    return app.tray


def notices(app) -> list:
    """The kept notices, newest first (`Tray.notices`)."""
    tray = tray_of(app)
    got = tray.notices
    return list(got() if callable(got) else got)


def field(obj, name):
    """A field of a product record (a dataclass, a NamedTuple or a dict)."""
    if isinstance(obj, dict):
        return obj[name]
    return getattr(obj, name)


def target_tuple(t) -> tuple | None:
    """A `Target` as `(board path, project id, kind, id)` (I-P0-2, E3-P0-15)."""
    if t is None:
        return None
    if isinstance(t, dict):
        return (t["board_path"], t.get("project_id"), t["kind"], t["id"])
    return tuple(t)


async def replay_session(app, pilot, stamp, items=None, *, settle_each: bool = True) -> None:
    """The examples' session, oldest first, through the product's own routes: each
    notice through `app.notify` (title = source, markup off), each outcome through
    `say_outcome` with its target task selected first; `at` set on the stamp clock."""
    for n in (SESSION if items is None else items):
        stamp.set(n["at"])
        if n["severity"] == "outcome":
            app.selected_task_id = n["target"]["id"] if n["target"] else None
            app.say_outcome(n["text"], n["undo"])
        else:
            app.notify(n["text"], title=n["source"], severity=n["severity"], markup=False)
        if settle_each:
            await pilot.pause()
    stamp.set(NOW)
    await settle(pilot)


# --------------------------------------------------------------------------- #
# the painted screen
# --------------------------------------------------------------------------- #
def _cells(strip) -> list[tuple]:
    """(char, fg hex, bg hex, bold) per CELL of a strip ("" for a wide glyph's 2nd cell)."""
    from rich.cells import cell_len
    out = []
    for seg in strip:
        st = seg.style
        fg = st.color.triplet.hex.lower() if st and st.color and st.color.triplet else None
        bg = (st.bgcolor.triplet.hex.lower()
              if st and st.bgcolor and st.bgcolor.triplet else None)
        bold = bool(st and st.bold)
        for ch in seg.text:
            out.append((ch, fg, bg, bold))
            out += [("", fg, bg, bold)] * (cell_len(ch) - 1)
    return out


def painted(app) -> list[list[tuple]]:
    """The top screen as painted now: per row, per cell (char, fg, bg, bold)."""
    return [_cells(s) for s in app.screen._compositor.render_strips(app.screen.size)]


def rows(app) -> list[str]:
    """The top screen's rows as plain text (one char per cell, wide glyphs once)."""
    return ["".join(c[0] for c in r) for r in painted(app)]


def seen_rows(app) -> list[str]:
    """What the terminal SHOWS: the top screen composited over the screens under it
    (`App.export_screenshot`'s path), as plain rows."""
    from rich.console import Console
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True,
                  color_system="truecolor", record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True,
                                                   screen_stack=app._background_screens))
    return con.export_text().splitlines()


# a toast row's mark, `▌ <glyph> ` (a modal's own `▐X▌` toggle holds a `▌` and is not one)
TOAST_MARKS = tuple([f"▌ {g['glyph']} " for g in EX["constants"]["glyphs"].values()]
                    + [f"▌ {EX['constants']['start_glyph']['glyph']} "])


def toast_rows(text_rows: list[str]) -> list[int]:
    """The indexes of the rows holding a toast row."""
    return [y for y, r in enumerate(text_rows) if any(m in r for m in TOAST_MARKS)]


class Terminal:
    """What the terminal shows, frame by frame (CI windows-latest 2026-12-19, AT-5803): every
    update the app writes goes through `App._display`; each is applied, in order, to a grid of
    the run's size, as the terminal applies it, and `frames` keeps the grid's rows after each
    write. `seen_rows` re-composites every screen from its current layout, so it never sees a
    region a write left unpainted; a frame here is what the owner sees until the next write.
    Built before `run_test`, so the grid holds every write from the first one."""

    def __init__(self, app, size: tuple[int, int]) -> None:
        self.w, self.h = size
        self.grid = [[" "] * self.w for _ in range(self.h)]
        self.frames: list[list[str]] = []
        write = app._display

        def display(screen, update) -> None:
            if update is not None and not app._batch_count:     # `_display`'s own guards
                assert tuple(app.size) == size, app.size
                self._apply(update)
                self.frames.append(["".join(r) for r in self.grid])
            write(screen, update)

        app._display = display

    def _put(self, x: int, y: int, strip) -> None:
        from rich.cells import cell_len
        for seg in strip:
            if seg.control:
                continue
            for ch in seg.text:
                n = cell_len(ch)
                if 0 <= y < self.h and 0 <= x < self.w:
                    self.grid[y][x] = ch
                    for k in range(1, min(n, self.w - x)):
                        self.grid[y][x + k] = ""          # a wide glyph's second cell
                x += n

    def _apply(self, update) -> None:
        """`LayoutUpdate` / `ChopsUpdate`, as their `render_segments` write them."""
        from textual._compositor import ChopsUpdate, LayoutUpdate
        if isinstance(update, LayoutUpdate):
            for y, line in enumerate(update.strips, update.region.y):
                x = update.region.x
                for strip in line:
                    self._put(x, y, strip)
                    x += strip.cell_length
            return
        assert isinstance(update, ChopsUpdate), type(update)
        for y, x1, x2 in update.spans:
            for end, (x, strip) in zip(update.chop_ends[y], update.chops[y].items()):
                if strip is None or x > x2 or end <= x1:
                    continue
                if not (x2 > x >= x1 and end <= x2):
                    strip = strip.crop(0, min(end, x2) - x)
                self._put(x, y, strip)


def clock_row(app) -> str:
    return rows(app)[app.size[1] - 3]


def status_content(app) -> str:
    """The status line's row as painted, its padding cell each side dropped (`W'`)."""
    return rows(app)[app.size[1] - 2][1:-1]


def region_rows(app, widget) -> list[str]:
    """`widget`'s content region as painted on the top screen, one string per row."""
    r = widget.content_region
    grid = painted(app)
    return ["".join(c[0] for c in grid[y][r.x:r.x + r.width])
            for y in range(r.y, r.y + r.height)]


def region_cells(app, widget) -> list[list[tuple]]:
    r = widget.content_region
    grid = painted(app)
    return [grid[y][r.x:r.x + r.width] for y in range(r.y, r.y + r.height)]


def panel(app):
    """The tray panel widget `#tray` (graph: `TrayPanel#tray`)."""
    got = app.query("#tray")
    assert got, "no #tray panel in the app"
    return got.first()


def panel_open(app) -> bool:
    got = app.query("#tray")
    return bool(got) and got.first().display and got.first().region.width > 0


def panel_rows(app) -> list[str]:
    """The open panel's painted content rows."""
    return region_rows(app, panel(app))


def counter_text(app, screen=None) -> str:
    """`#counter`'s plain text on `screen` (default: the main screen); "" when it is not
    displayed."""
    scr = screen if screen is not None else app.screen_stack[0]
    got = scr.query("#counter")
    assert got, "no #counter span on the screen"
    w = got.first()
    if not w.display:
        return ""
    r = w.render()
    return str(getattr(r, "plain", r)).strip()


def statusline_text(app, screen=None) -> str:
    scr = screen if screen is not None else app.screen_stack[0]
    r = scr.query_one("#statusline").render()
    return str(getattr(r, "plain", r))


def toolkit_notes(app) -> list:
    return list(app._notifications)


def expected_clock_row(w: int) -> str:
    """The clock row as painted with no notice: the Ribbon's left padding, its text."""
    plain = " " + EX["clock"]["plain"]
    return plain.ljust(w)[:w]
