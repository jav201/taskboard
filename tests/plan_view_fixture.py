"""Shared seams for incP2's tests (batch 2026-12-18-batch-01 · US-5808..US-5810): the Plan
view (`taskboard.plan_view`), `p` on the seat, the empty-board hints and `read_board_quiet`.

Named `plan_view_fixture.py` (not the case table's `plan_fixture.py`): P1's tests already own
`tests/plan_fixture.py`, and P2 reuses its round only through the committed examples.

Every expected value is read from `incP2/examples/examples.json` (`EX`, `ex(...)`), or computed
in the test from P1's real engine (`taskboard.plan`) through the formats the requirements pin;
none is retyped, no position or width is counted by hand (tester card rule 2).

`taskboard.plan_view` does not exist on the base tree. It is reached lazily (`pv(name)` inside
each test body, never at import or in a pytest fixture), so every file collects on base and each
node fails RED there on its own.

TODAY is Friday 2026-12-18 (`fixture.today`), frozen in every `taskboard` module that reads the
date, and the clock row's instant is frozen too (`freeze`). Boards live under the test's own
`tmp_path`; `Path.home()` is faked by `tests/conftest.py`; no clipboard, no network.
"""
from __future__ import annotations

import builtins
import copy
import importlib
import io
import json
import sys
import threading
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from rich.cells import cell_len
from rich.text import Text

from taskboard import entries, models, views

_REPO = Path(__file__).resolve().parents[1]
EX_PATH = (_REPO / ".dev-flow" / "2026-12-18-batch-01" / "incP2" / "examples"
           / "examples.json")
EX = json.loads(EX_PATH.read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["fixture"]["today"])
assert TODAY.strftime("%A") == EX["fixture"]["today_weekday"], "TODAY is the examples' Friday"
ONE = timedelta(days=1)
NOW = datetime(TODAY.year, TODAY.month, TODAY.day, 10, 20, 30)   # the frozen clock instant
IDLE_S = EX["constants"]["idle_ms"] / 1000 + 0.08                # past the 120 ms idle
PROJECT = EX["fixture"]["project"]
PROJECT_ID = EX["fixture"]["project_id"]
KEYS = EX["fixture"]["registry_keys"]               # board name -> registry id
OPEN = EX["fixture"]["open_board"]                  # Desarrollo
SIZES = {name: tuple(int(x) for x in name.split("x")) for name in EX["layout"]}
SMALL = {name: tuple(int(x) for x in name.split("x")) for name in EX["layout_small"]}
TEXT = EX["scenarios"]["typed"]["text"]


def ex(*path):
    """One committed expected value, by its path in `examples.json` (a deep copy)."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def pv(name: str):
    """`taskboard.plan_view.<name>`, reached inside the test body."""
    return need("taskboard.plan_view", name)


def p1(name: str):
    """P1's engine, `taskboard.plan.<name>`, reached inside the test body."""
    return need("taskboard.plan", name)


def day(text):
    return None if text is None else date.fromisoformat(text)


def ddd(d: date) -> str:
    """`<Ddd Mon D>` — the shipped `entries.day_label`."""
    return entries.day_label(d)


def mon_d(d: date) -> str:
    """`<Mon D>` — the shipped `entries.mon_d`."""
    return entries.mon_d(d)


def plural(n: int, word: str) -> str:
    """The requirements' `<N> word(s)` form."""
    return f"{n} {word}{'' if n == 1 else 's'}"


def fill(template: str, **values) -> str:
    """A `copy` text with its `<placeholders>` filled."""
    out = template
    for k, v in values.items():
        out = out.replace(f"<{k}>", str(v))
    return out


# --------------------------------------------------------------------------- #
# the frozen date and clock (every taskboard module that reads them)
# --------------------------------------------------------------------------- #
class Clock:
    today: date = TODAY
    now: datetime = NOW


class _FrozenDate(date):
    @classmethod
    def today(cls):
        return _FrozenDate(Clock.today.year, Clock.today.month, Clock.today.day)


class _FrozenDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        n = Clock.now
        if tz is None:
            return cls(n.year, n.month, n.day, n.hour, n.minute, n.second)
        return cls(n.year, n.month, n.day, n.hour, n.minute, n.second, tzinfo=timezone.utc)

    @classmethod
    def today(cls):
        return cls.now()


def freeze(monkeypatch, today: date = TODAY, now: datetime | None = None) -> type:
    """Freeze `date.today()` and `datetime.now()` in every loaded `taskboard` module (the
    Plan's own module too, when it exists) and return the `Clock` to move them."""
    Clock.today = today
    Clock.now = now or datetime(today.year, today.month, today.day, NOW.hour, NOW.minute,
                                NOW.second)
    for name in ("taskboard.app", "taskboard.plan_view"):
        try:
            importlib.import_module(name)
        except ImportError:
            pass
    for name, mod in list(sys.modules.items()):
        if not (name == "taskboard" or name.startswith("taskboard.")) or mod is None:
            continue
        if getattr(mod, "date", None) is date:
            monkeypatch.setattr(mod, "date", _FrozenDate)
        if getattr(mod, "datetime", None) is datetime:
            monkeypatch.setattr(mod, "datetime", _FrozenDateTime)
    for cache in ("_country_calendar", "_board_holidays"):
        fn = getattr(models, cache, None)
        if fn is not None and hasattr(fn, "cache_clear"):
            fn.cache_clear()
    return Clock


# --------------------------------------------------------------------------- #
# the fixture boards: P1's round (three boards, Mexico's holidays) + P2's hues and cards,
# read from `fixture.projects`, written as real board files under the test's folder
# --------------------------------------------------------------------------- #
def _settings(calendar=None) -> dict:
    from taskboard.app import RENUMBER_NOTICE_KEY
    return {"migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True, RENUMBER_NOTICE_KEY: True,
            "calendar": copy.deepcopy(calendar if calendar is not None
                                      else EX["fixture"]["calendar"])}


def card_id(project_id: str, index: int) -> str:
    """The examples' card ids (`<project id>-t<i>`, in `cards` order)."""
    return f"{project_id}-t{index}"


def card_of(title: str) -> str:
    """The id of the fixture card titled `title`."""
    for projects in EX["fixture"]["projects"].values():
        for p in projects:
            if title in p["cards"]:
                return card_id(p["id"], p["cards"].index(title))
    raise KeyError(title)


SAP_CARD = card_of("Accesos a SAP")                 # a card of the planned Portal Globex
STAGED_CARD = card_of(EX["fixture"]["staged_card"]["title"])    # Pruebas de carga


def write_board(path: Path, projects: list[dict], *, extra_tasks=(), settings=None) -> Path:
    """Write a board file of `projects` (the examples' shape: id, name, colour, stored stages,
    card titles); `extra_tasks` are `Task` keyword dicts (an Inbox card, an archived card)."""
    ps, ts = [], []
    for spec in projects:
        p = models.Project(name=spec["name"], color=spec["colour"], id=spec["id"],
                           archived=spec.get("archived", False),
                           tags=list(spec.get("tags", [])))
        p.stages = copy.deepcopy(spec.get("stages", []))
        ps.append(p)
        for i, title in enumerate(spec.get("cards", [])):
            ts.append(models.Task(title, project_id=spec["id"], id=card_id(spec["id"], i)))
    for kw in extra_tasks:
        ts.append(models.Task(**kw))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    b = models.Board(ps, ts, path, settings if settings is not None else _settings())
    for t in b.tasks:
        if not t.phase:
            t.phase = b.phases[0]
    b.save()
    return path


def write_registry(root: Path, entries_: list[tuple], last: str) -> Path:
    """`<root>/boards.json` for `(id, name, colour, path)` entries."""
    root.mkdir(parents=True, exist_ok=True)
    data = {"version": 1, "last": last,
            "boards": [{"id": bid, "name": name, "color": color, "path": str(path),
                        "last_opened": "2026-12-17T09:00", "archived": False}
                       for bid, name, color, path in entries_]}
    reg = root / "boards.json"
    reg.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return reg


BOARD_HUES = {"Desarrollo": "violet", "Comercial": "pink", "Operación": "green"}


def round_projects(name: str) -> list[dict]:
    return ex("fixture", "projects", name)


def build(root: Path, *, open_board: str = OPEN, boards: dict | None = None,
          extra: dict | None = None, names: dict | None = None,
          more: list[tuple] = ()) -> dict:
    """The round's three boards (or `boards`: name -> project specs) written under `root`,
    their registry (ids `fixture.registry_keys`), and the open board. `extra` maps a board name
    to extra task kwargs; `names` renames a board in the registry; `more` adds registry entries
    `(id, name, colour, path)` written by the caller (an unreadable board, a FIFO)."""
    root = Path(root)
    boards = boards if boards is not None else {n: round_projects(n) for n in KEYS}
    paths, rows = {}, []
    for name, projects in boards.items():
        bid = KEYS.get(name, name.lower())
        path = root / "boards" / bid / "board.json"
        write_board(path, projects, extra_tasks=(extra or {}).get(name, ()))
        paths[name] = path
        rows.append((bid, (names or {}).get(name, name), BOARD_HUES.get(name, "sky"), path))
    rows += list(more)
    from taskboard.boards import Registry
    reg = write_registry(root, rows, KEYS.get(open_board, open_board.lower()))
    registry = Registry.load(reg, paths[open_board])
    return {"root": root, "paths": paths, "registry": registry, "reg_path": reg,
            "open": paths[open_board]}


def make_app(built: dict, open_board: str | None = None):
    from taskboard.app import TaskboardApp
    path = built["paths"][open_board] if open_board else built["open"]
    return TaskboardApp(board_path=str(path), registry=built["registry"],
                        team_sync_interval=1e9)


# --------------------------------------------------------------------------- #
# the pilot
# --------------------------------------------------------------------------- #
async def settle(pilot, n: int = 2):
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys):
    for key in keys:
        await pilot.press(key)
        await settle(pilot)


async def idle(pilot):
    """Past the 120 ms idle (`constants.idle_ms`), so a waiting preview has run."""
    await pilot.pause(IDLE_S)
    await settle(pilot)


async def boot(pilot, app, view: str = "4"):
    """Leave the multi-board home (if shown) and switch to `view` (the kanban by default)."""
    await settle(pilot)
    if type(app.screen).__name__ == "BoardsHome":
        await press(pilot, "escape")
    await press(pilot, view)


async def select(pilot, app, tid: str | None):
    app.selected_task_id = tid
    app.refresh_view()
    await settle(pilot)


async def open_plan(pilot, app, tid: str | None = SAP_CARD, *, draft: str | None = None):
    """The kanban, `tid` selected, `p`; with `draft`, the field then holds it (typed in through
    the field's own edit, so the cap and the idle preview apply) and the preview has run."""
    if app.view_mode != "kanban":
        await press(pilot, "4")
    await select(pilot, app, tid)
    await press(pilot, "p")
    plan_screen(app)
    if draft:
        await put(pilot, app, draft)
    else:
        await idle(pilot)


def plan_screen(app):
    PlanView = pv("PlanView")
    assert isinstance(app.screen, PlanView), [type(s).__name__ for s in app.screen_stack]
    return app.screen


def field(app):
    """The Plan's one text input (a Textual `TextArea`)."""
    from textual.widgets import TextArea
    areas = list(plan_screen(app).query(TextArea))
    assert len(areas) == 1, areas
    return areas[0]


async def put(pilot, app, text: str):
    """Insert `text` at the cursor through the field's own edit, then wait the idle."""
    f = field(app)
    f.insert(text)
    await idle(pilot)


async def cursor_to(pilot, app, line: int, column: int = 0):
    """Put the field's cursor on 1-based `line` (a cursor move repaints only)."""
    field(app).move_cursor((line - 1, column))
    await settle(pilot, 3)


def notes_since(app, before: int) -> list[tuple]:
    return [(str(n.message), n.title, n.severity, n.markup)
            for n in list(app._notifications)[before:]]


def plan_note(message: str, title: str | None = None) -> tuple:
    return (message, title if title is not None else ex("copy", "notice_title"), "warning",
            False)


def status_text(app) -> str:
    line = plan_screen(app).query_one("#statusline")
    r = line.render()
    return str(getattr(r, "plain", r)).strip()


# --------------------------------------------------------------------------- #
# the painted screen (`render_strips`): cells, rows and the Plan's columns
# --------------------------------------------------------------------------- #
def grid(app) -> list[list[tuple[str, object]]]:
    """Every painted row as cells `(char, Style)`; a wide character takes its second cell
    as `""` (so a column index is a cell index)."""
    out = []
    for strip in app.screen._compositor.render_strips(app.screen.size):
        row = []
        for seg in strip:
            for ch in seg.text:
                row.append((ch, seg.style))
                if cell_len(ch) == 2:
                    row.append(("", seg.style))
        out.append(row)
    return out


def text_of(cells, a: int = 0, b: int | None = None) -> str:
    return "".join(ch for ch, _s in cells[a:b])


def lines(app) -> list[str]:
    return [text_of(r) for r in grid(app)]


def fg(style) -> str | None:
    c = getattr(style, "color", None)
    return c.triplet.hex.lower() if c is not None and c.triplet is not None else None


def bg(style) -> str | None:
    c = getattr(style, "bgcolor", None)
    return c.triplet.hex.lower() if c is not None and c.triplet is not None else None


def bold(style) -> bool:
    return bool(getattr(style, "bold", False))


class Geo:
    """The Plan's columns at a size, from `layout` / `layout_small` (never counted by hand):
    field | gutter | size chip | gutter | gantt field | gutter | end chip."""

    def __init__(self, size: str):
        lay = ex("layout", size) if size in EX["layout"] else ex("layout_small", size)
        self.size = size
        self.W, self.H = (SIZES.get(size) or SMALL[size])
        self.field, self.chip, self.gantt, self.end = (lay["field"], lay["chip"], lay["gantt"],
                                                       lay["end"])
        self.label = lay["label"]
        self.chip_at = self.field + 1
        self.gantt_at = self.field + self.chip + 2
        self.end_at = self.gantt_at + self.gantt + 1
        self.lay = lay

    def chip_of(self, row) -> str:
        return text_of(row, self.chip_at, self.chip_at + self.chip)

    def gantt_of(self, row) -> list:
        return row[self.gantt_at:self.gantt_at + self.gantt]

    def end_of(self, row) -> str:
        return text_of(row, self.end_at, self.end_at + self.end)

    def label_of(self, row) -> str:
        return text_of(row, 0, self.label)

    def bar_area(self, row) -> str:
        """Chip, gantt and end-chip columns (the problem row's span)."""
        return text_of(row, self.chip_at, self.end_at + self.end)


def axis(size: str, which: str | None = None) -> views.GanttAxis:
    """The Plan's expected axis at `size` (`axis.<size>[.<which>]`: start, k, w)."""
    a = ex("axis", size) if which is None else ex("axis", size, which)
    return views.GanttAxis(date.fromisoformat(a["start"]), a["k"], a["w"], TODAY)


def scn(name: str) -> dict:
    return ex("scenarios", name)


def row_named(scenario: dict, name: str) -> dict:
    return next(r for r in scenario["rows"] if r["name"] == name)


def field_top(app) -> int:
    """The painted row of the field's first row (row 6 of the frame when the head holds 5)."""
    return field(app).region.y


def bar_row(app, line: int) -> int:
    """The painted row of text line `line` (1-based), the field's scroll applied."""
    f = field(app)
    return f.region.y + (line - 1) - int(f.scroll_y)


def foot_rows(app) -> list[int]:
    """The painted rows between the field and the three bottom rows."""
    f = field(app)
    start = f.region.y + f.region.height
    return list(range(start, app.screen.size.height - 3))


def index_of(rows: list[str], needle: str, start: int = 0) -> int:
    for i in range(start, len(rows)):
        if needle in rows[i]:
            return i
    raise AssertionError(f"no painted row holds {needle!r}:\n" + "\n".join(rows))


BAR_GLYPHS = set("┣━┫╍")


def bar_span(cells) -> tuple[int, int, str] | None:
    """The first and last gantt cell of a stage bar, and its glyphs from `┣` to `┫`."""
    xs = [x for x, (ch, _s) in enumerate(cells) if ch in BAR_GLYPHS]
    if not xs:
        return None
    return xs[0], xs[-1], text_of(cells, xs[0], xs[-1] + 1)


def shipped_ruler(ax: views.GanttAxis, marks: dict | None = None) -> tuple[str, str]:
    """The shipped month and day rows on `ax` (plain), as the gantt draws them."""
    month = Text.from_markup("".join(views.gantt_month_row(ax, TODAY if ax.today is None
                                                           else ax.today, marks or {}))).plain
    cells, _meta = views.gantt_day_row(ax, ax.today, None)
    return month, Text.from_markup("".join(cells)).plain


# --------------------------------------------------------------------------- #
# the read/write spy on board files and the home folder (LLR-5844.2, LLR-5842.10)
# --------------------------------------------------------------------------- #
class FileSpy:
    """Records every read and write of a watched path, with whether `plan_view.py` and
    `read_board_quiet` are on the stack; a path in `blocked` is never opened (a FIFO would
    block the test for ever): the attempt is recorded and raises `OSError`."""

    def __init__(self, monkeypatch, watched: list[Path], blocked: tuple[Path, ...] = ()):
        self.watched = [Path(p).resolve() for p in watched]
        self.blocked = {Path(p).resolve() for p in blocked}
        self.events: list[dict] = []
        self._local = threading.local()
        spy = self
        real_read_text, real_read_bytes = Path.read_text, Path.read_bytes
        real_write_text, real_write_bytes = Path.write_text, Path.write_bytes
        real_open, real_load = builtins.open, models.Board.load.__func__
        real_atomic = models.write_atomic

        def hit(path) -> Path | None:
            try:
                p = Path(path).resolve()
            except (TypeError, ValueError, OSError):
                return None
            for w in spy.watched:
                if p == w or w in p.parents:
                    return p
            return None

        def record(kind, path):
            p = hit(path)
            if p is None:
                return
            names, files = set(), set()
            f = sys._getframe(2)
            while f is not None:
                names.add(f.f_code.co_name)
                files.add(Path(f.f_code.co_filename).name)
                f = f.f_back
            spy.events.append({"kind": kind, "path": p, "plan": "plan_view.py" in files,
                               "quiet": "read_board_quiet" in names})
            if p in spy.blocked:
                raise OSError(f"the test blocked opening {p} (a FIFO)")

        def guarded(kind, real):
            def wrapper(self_, *a, **kw):
                depth = getattr(spy._local, "depth", 0)
                if depth == 0:
                    record(kind, self_)
                spy._local.depth = depth + 1
                try:
                    return real(self_, *a, **kw)
                finally:
                    spy._local.depth = depth
            return wrapper

        def fake_open(file, mode="r", *a, **kw):
            if getattr(spy._local, "depth", 0) == 0 and isinstance(file, (str, Path)):
                record("write" if any(m in mode for m in "wax+") else "read", file)
            return real_open(file, mode, *a, **kw)

        def fake_load(cls, path, *a, **kw):
            record("Board.load", path)
            return real_load(cls, path, *a, **kw)

        def fake_atomic(path, text, *a, **kw):
            record("write", path)
            return real_atomic(path, text, *a, **kw)

        monkeypatch.setattr(Path, "read_text", guarded("read", real_read_text))
        monkeypatch.setattr(Path, "read_bytes", guarded("read", real_read_bytes))
        monkeypatch.setattr(Path, "write_text", guarded("write", real_write_text))
        monkeypatch.setattr(Path, "write_bytes", guarded("write", real_write_bytes))
        monkeypatch.setattr(builtins, "open", fake_open)
        monkeypatch.setattr(io, "open", fake_open)
        monkeypatch.setattr(models.Board, "load", classmethod(fake_load))
        monkeypatch.setattr(models, "write_atomic", fake_atomic)
        for modname in ("taskboard.app", "taskboard.boards", "taskboard.plan_view"):
            mod = sys.modules.get(modname)
            if mod is not None and getattr(mod, "write_atomic", None) is real_atomic:
                monkeypatch.setattr(mod, "write_atomic", fake_atomic)
        boards = importlib.import_module("taskboard.boards")
        real_peek = boards.peek_board

        def fake_peek(path, *a, **kw):
            record("peek_board", path)
            return real_peek(path, *a, **kw)
        for modname in ("taskboard.boards", "taskboard.app", "taskboard.plan_view"):
            mod = sys.modules.get(modname)
            if mod is not None and getattr(mod, "peek_board", None) is real_peek:
                monkeypatch.setattr(mod, "peek_board", fake_peek)

    def clear(self):
        self.events.clear()

    def of(self, kind: str | None = None, *, plan_only: bool = False) -> list[dict]:
        return [e for e in self.events
                if (kind is None or e["kind"] == kind) and (e["plan"] or not plan_only)]


def home_bytes() -> dict[str, bytes]:
    """Every file under the (faked) home folder, by path."""
    home = Path.home()
    return {str(p): p.read_bytes() for p in sorted(home.rglob("*")) if p.is_file()}


def tree_holds(folder: Path, needle: str) -> list[str]:
    raw = needle.encode("utf-8")
    return [str(p) for p in Path(folder).rglob("*") if p.is_file() and raw in p.read_bytes()]


# --------------------------------------------------------------------------- #
# P1's real reading, for the values the examples do not store
# --------------------------------------------------------------------------- #
def busy_of(board_path: Path, project_id: str, today: date = TODAY):
    """P1's `busy_solo` over a board file as stored (the Plan's solo slots)."""
    return p1("busy_solo")(models.Board.load(board_path), project_id, today)


def timed_lines(case: str, threshold: float, times: list[float]) -> str:
    import platform
    where = f"{platform.system()} {platform.machine()}, Python {platform.python_version()}"
    runs = ", ".join(f"{t * 1000:.1f}" for t in times)
    second = sorted(times)[1] if len(times) > 1 else times[0]
    line = (f"{case}: second fastest of {len(times)} {second * 1000:.1f} ms, bound "
            f"{threshold * 1000:.0f} ms; runs [{runs}] ms; {where}")
    print("TIMING " + line)
    return line


def wall() -> float:
    return time.perf_counter()


# --------------------------------------------------------------------------- #
# keys as the terminals send them, typing, and P1's engine where the Plan reaches it
# --------------------------------------------------------------------------- #
async def post_key(pilot, key: str, char: str | None):
    """Post `events.Key(key, char)` through the driver, as a real terminal delivers it:
    Windows Terminal's `ESC 5` arrives (unshadowed) as `Key("alt+5", "5")`, a PRINTABLE key,
    so the field would take the `5` unless the Plan's binding answers first."""
    from textual import events
    app = pilot.app
    ev = events.Key(key, char)
    ev.set_sender(app)
    app._driver.send_message(ev)
    await settle(pilot, 3)


async def type_keys(pilot, text: str, pause: float = 0.0):
    """Type `text` key by key (`\\n` → enter); with `pause`, wait that long after each key."""
    for ch in text:
        await pilot.press("enter" if ch == "\n" else ch)
        if pause:
            await pilot.pause(pause)


def patch_engine(monkeypatch, name: str, fn):
    """Replace P1's `name` wherever the Plan can reach it: `taskboard.plan`, and a name
    `taskboard.plan_view` bound from it."""
    plan = importlib.import_module("taskboard.plan")
    real = getattr(plan, name)
    monkeypatch.setattr(plan, name, fn)
    pvm = sys.modules.get("taskboard.plan_view")
    if pvm is not None and getattr(pvm, name, None) is real:
        monkeypatch.setattr(pvm, name, fn)
    return real


def spy_engine(monkeypatch, name: str) -> list:
    """Record every call of P1's `name` made through the Plan: `(args, kwargs, result)`."""
    calls: list = []
    real = getattr(importlib.import_module("taskboard.plan"), name)

    def wrapper(*a, **kw):
        out = real(*a, **kw)
        calls.append((a, kw, out))
        return out
    patch_engine(monkeypatch, name, wrapper)
    return calls


def draft_of(app, project_id: str = PROJECT_ID):
    """The session draft of `project_id` on the open board (`plan_drafts`, LLR-5847.3), keyed
    by the board file's registry key (`boards._key`, E5-B8-4)."""
    from taskboard.boards import _key
    drafts = getattr(app, "plan_drafts", None)
    assert isinstance(drafts, dict), "TaskboardApp.plan_drafts does not exist"
    return drafts.get((_key(app.board.path), project_id))


async def replace_text(pilot, app, text: str):
    """Replace the whole text through the field's own edits (clear, then insert), then wait
    the idle."""
    f = field(app)
    f.clear()
    if text:
        f.insert(text)
    await idle(pilot)
