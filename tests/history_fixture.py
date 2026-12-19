"""Shared seams for incR1's tests (batch 2026-12-18-batch-02 · US-5902, US-5903): the action log.

HLR-5910..5925 · LLR-5910.1..LLR-5925.4 · AT-5910..5925 · TC-7100..7168.

Every expected value is read from `incR1/examples/examples.json` (`EX`), never retyped. The
fixture board is the one `compute_examples.py` built every route from (`fixture()`): Portal
Acme (`p-acme`, three stages, one roadblock) and Sitio Initech (`p-init`), five tasks, the
default phases. It is written by the product's own serializer (`Board.save`) under `tmp_path`;
the suite's conftest fakes `Path.home`.

The clocks (`frozen`): `date.today()` is the examples' Friday (`today`) in every module that
reads it; the log's clock `history.now` reads `now`; the created clock `models.datetime.now`
reads `created`. A test may move either clock through the `Clock` the fixture yields.

R1's seams (`history.append_records`, `snapshot`, `changes`, `deleted`, `note_failure`,
`LAST_FAILURE`, `FAILURES`, `STOPPED`, `MEMO`, `Board.log_next`, …) are reached lazily with
`need()` inside each test body, so every file collects on the base tree and each node fails
RED there on its own. Fixtures never require a seam that may be absent.

The autouse `r1_history_state` resets `history.HISTORY_ERROR` to None and empties
`history.STOPPED` and `history.MEMO` (when they exist) before and after each test, and leaves
`history.FAILURES` and `history.LAST_FAILURE` alone: LLR-5923.2 is what makes a stale count
harmless (e3-corrections addendum 1).
"""
from __future__ import annotations

import builtins
import copy
import importlib
import io
import json
import os
from datetime import date, datetime
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
_INC = _REPO / ".dev-flow" / "2026-12-18-batch-02" / "incR1"
EX = json.loads((_INC / "examples" / "examples.json").read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])
assert TODAY.strftime("%A") == EX["today_weekday"]
NOW = datetime.fromisoformat(EX["now"])
CREATED = datetime.fromisoformat(EX["created"])
C = EX["constants"]
KINDS = C["kinds"]
ROUTES = EX["routes"]
SIZE = (196, 62)                                           # the owner's terminal


def ex(*path):
    """One committed expected value, by its path (a deep copy)."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def hist():
    return importlib.import_module("taskboard.history")


# --------------------------------------------------------------------------- #
# the history file, read as bytes (the product's reader is under test)
# --------------------------------------------------------------------------- #
def hist_path(board_path) -> Path:
    """`history.jsonl` beside the board file (the shipped `history_path`, unchanged)."""
    return hist().history_path(board_path)


def hist_bytes(board_path) -> bytes:
    p = hist_path(board_path)
    return p.read_bytes() if p.is_file() else b""


def hist_lines(board_path) -> list[str]:
    """The file's non-blank lines, as text (an absent file has none). A trailing CR is
    dropped: the board move copies lines in text mode (CRLF on Windows, HLR-2206); the LF-only
    bytes of R1's own writer are checked on the bytes (TC-7139)."""
    data = hist_bytes(board_path)
    return [ln.rstrip(b"\r").decode("utf-8") for ln in data.split(b"\n") if ln.strip()]


def canonical(line: str) -> str:
    """A written line is the writer's exact form: `json.dumps(record, ensure_ascii=True)`."""
    assert json.dumps(json.loads(line), ensure_ascii=True) == line, line
    return line


def _swap(value, ids: dict):
    if isinstance(value, str):
        return ids.get(value, value)
    if isinstance(value, dict):
        return {k: _swap(v, ids) for k, v in value.items()}
    if isinstance(value, list):
        return [_swap(v, ids) for v in value]
    return value


def remap(line: str, ids: dict | None = None) -> str:
    """`line` checked to be in the writer's exact form, then with each generated id (a value
    equal to a key of `ids`) replaced by the examples' id — keys and their order kept — so it
    compares to the committed line text for text."""
    canonical(line)
    if not ids:
        return line
    return json.dumps(_swap(json.loads(line), ids), ensure_ascii=True)


def lines_as(board_path, ids: dict | None = None, since: int = 0) -> list[str]:
    """The history lines from index `since`, each remapped (see `remap`)."""
    return [remap(ln, ids) for ln in hist_lines(board_path)[since:]]


def decoded(lines) -> list[dict]:
    return [json.loads(ln) for ln in lines]


def new_ids(before, after) -> list:
    """The ids in `after` not in `before`, in `after`'s order."""
    seen = set(before)
    return [i for i in after if i not in seen]


# --------------------------------------------------------------------------- #
# the fixture board (compute_examples.py `fixture()`), written by the product
# --------------------------------------------------------------------------- #
def board_settings() -> dict:
    """The settings that keep start-up modals away (none of them is tracked)."""
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True, "seen_view_renumber_2026_07": True}


def fixture_objects():
    """The examples' projects and tasks (compute_examples.py `fixture()`), fresh objects."""
    from taskboard.models import Project, Task
    acme = Project("Portal Acme", "sky", id="p-acme", start_date="2026-12-01",
                   due_date="2027-01-29")
    acme.stages = [
        {"id": "s-dis", "name": "Diseño", "start": "2026-12-01", "end": "2026-12-11",
         "state": "done", "closed": "2026-12-14"},
        {"id": "s-dev", "name": "Desarrollo", "start": "2026-12-14", "end": "2027-01-15",
         "state": "active", "closed": None},
        {"id": "s-qa", "name": "QA", "start": "2027-01-18", "end": "2027-01-22",
         "state": "planned", "closed": None, "solo": True},
    ]
    acme.extra["entries"] = [
        {"id": "e-rb1", "stage": "s-dev", "kind": "roadblock", "at": "2026-12-15",
         "text": "API de pagos sin credenciales", "owner": "maria", "next": "2026-12-17",
         "stakeholders": [], "parent": None, "task_id": None},
    ]
    init = Project("Sitio Initech", "violet", id="p-init")
    tasks = [
        Task("Maquetas", "p-acme", "Done", start_date="2026-12-01", due_date="2026-12-11",
             id="t-maq", stage="s-dis", created="2026-11-30T09:00:00"),
        Task("API pagos", "p-acme", "Doing", start_date="2026-12-14", due_date="2026-12-22",
             id="t-api", stage="s-dev", created="2026-12-01T09:00:00"),
        Task("Checkout", "p-acme", "Backlog", start_date="2026-12-23", due_date="2026-12-30",
             id="t-chk", stage="s-dev", depends_on=["t-api"], created="2026-12-01T09:00:00"),
        Task("Pruebas", "p-acme", "Backlog", start_date="2027-01-18", due_date="2027-01-22",
             id="t-qa", stage="s-qa", created="2026-12-01T09:00:00"),
        Task("Llamar a Globex", None, "Backlog", id="t-inbox",
             created="2026-12-17T16:00:00"),
    ]
    return [acme, init], tasks


def build_fixture(path: Path, mutate=None) -> Path:
    """The fixture board saved at `path` (no history file is written by the build: a board
    built and saved by its own object holds no difference). `mutate(projects, tasks)` may
    change the objects before the save."""
    from taskboard.models import Board
    projects, tasks = fixture_objects()
    if mutate is not None:
        mutate(projects, tasks)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Board(projects, tasks, path, board_settings()).save()
    hp = hist_path(path)
    if hp.is_file():                       # a build is not a change of the owner's
        hp.unlink()
    return path


def load_fixture(tmp_path, name: str = "main", mutate=None):
    """The fixture board on disk, loaded (`Board.load`): the baseline is its load."""
    from taskboard.models import Board
    path = build_fixture(Path(tmp_path) / name / "board.json", mutate)
    return Board.load(path)


def make_app(path: Path):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(path), team_sync_interval=1e9)


# --------------------------------------------------------------------------- #
# the clocks
# --------------------------------------------------------------------------- #
class Clock:
    """The two clocks the tests hold: the log's (`history.now`) and the created one
    (`models.datetime.now`). `tick` moves the log's clock one second per read (TC-7141)."""

    def __init__(self):
        self.log = NOW
        self.created = CREATED
        self.tick = False
        self.log_reads = 0

    def read_log(self):
        self.log_reads += 1
        out = self.log
        if self.tick:
            from datetime import timedelta
            self.log = self.log + timedelta(seconds=1)
        return out


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


_DATE_MODULES = ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
                 "taskboard.dates", "taskboard.strip", "taskboard.ribbon", "taskboard.entries",
                 "taskboard.lens", "taskboard.boards", "taskboard.tray", "taskboard.plan",
                 "taskboard.plan_view", "taskboard.inbox", "taskboard.history",
                 "taskboard.team_sync", "taskboard.capture")


def _clear_caches():
    models = importlib.import_module("taskboard.models")
    for name in ("_country_calendar", "_board_holidays"):
        cache = getattr(models, name, None)
        if cache is not None and hasattr(cache, "cache_clear"):
            cache.cache_clear()


@pytest.fixture
def frozen(monkeypatch):
    """TODAY in every module that reads `date.today()`; `history.now` → the clock's `log`
    (`now`, set with `raising=False`: the seam is checked in the test body, never here);
    `models.datetime.now` → the clock's `created`. Yields the `Clock`."""
    clock = Clock()
    for name in _DATE_MODULES:
        try:
            mod = importlib.import_module(name)
        except ImportError:
            continue
        if isinstance(getattr(mod, "date", None), type) and issubclass(mod.date, date):
            monkeypatch.setattr(mod, "date", _Today)
    models = importlib.import_module("taskboard.models")

    class _Created(datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is not None:
                return datetime.now(tz)
            return clock.created

    monkeypatch.setattr(models, "datetime", _Created)
    monkeypatch.setattr(hist(), "now", clock.read_log, raising=False)
    _clear_caches()
    yield clock
    _clear_caches()


# --------------------------------------------------------------------------- #
# the module state (e3-corrections addendum 1)
# --------------------------------------------------------------------------- #
def _reset_history_state():
    h = hist()
    h.HISTORY_ERROR = None
    for name in ("STOPPED", "MEMO"):
        value = getattr(h, name, None)
        if isinstance(value, dict):
            value.clear()


@pytest.fixture(autouse=True)
def r1_history_state():
    _reset_history_state()
    yield
    _reset_history_state()


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """The operator's clipboard is never touched: every seam records its calls."""
    calls: list[tuple[str, tuple]] = []

    def _rec(name, result):
        def fn(*args, **kwargs):
            calls.append((name, args))
            return result
        return fn

    for modname in ("taskboard.models", "taskboard.app", "taskboard.modals", "taskboard.inbox"):
        mod = importlib.import_module(modname)
        for name, result in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                             ("grab_clipboard_image", None)):
            if hasattr(mod, name):
                monkeypatch.setattr(mod, name, _rec(name, result))
    return calls


# --------------------------------------------------------------------------- #
# spies: opens, reads and writes of watched files, and the order of the writes
# --------------------------------------------------------------------------- #
def _as_path(file) -> Path | None:
    if isinstance(file, (str, os.PathLike)):
        try:
            return Path(os.fsdecode(file)).resolve()
        except (OSError, ValueError, TypeError):
            return None
    return None


class _Proxy:
    """A file object of a watched path: its `write` calls and the bytes its reads return are
    recorded; everything else is the file's own."""

    def __init__(self, f, spy, path):
        object.__setattr__(self, "_f", f)
        object.__setattr__(self, "_spy", spy)
        object.__setattr__(self, "_p", path)

    def write(self, data):
        self._spy.events.append(("write", self._p, len(data)))
        return self._f.write(data)

    def writelines(self, lines):
        lines = list(lines)
        self._spy.events.append(("write", self._p, sum(len(x) for x in lines)))
        return self._f.writelines(lines)

    def read(self, *a):
        out = self._f.read(*a)
        self._spy.events.append(("read", self._p, len(out)))
        return out

    def readline(self, *a):
        out = self._f.readline(*a)
        self._spy.events.append(("read", self._p, len(out)))
        return out

    def readlines(self, *a):
        out = self._f.readlines(*a)
        self._spy.events.append(("read", self._p, sum(len(x) for x in out)))
        return out

    def readinto(self, b):
        n = self._f.readinto(b)
        self._spy.events.append(("read", self._p, n or 0))
        return n

    def __iter__(self):
        for line in self._f:
            self._spy.events.append(("read", self._p, len(line)))
            yield line

    def __enter__(self):
        self._f.__enter__()
        return self

    def __exit__(self, *exc):
        return self._f.__exit__(*exc)

    def __getattr__(self, name):
        return getattr(self._f, name)

    def __setattr__(self, name, value):
        setattr(self._f, name, value)


class IoSpy:
    """Ordered events on watched paths: `open` (any opener: `open`, `io.open`, `Path.open`,
    `os.open`), `write` (calls, bytes), `read` (bytes returned), and `board_written` when a
    board file's write returned (`Path.write_text` or `write_atomic`)."""

    def __init__(self):
        self.events: list[tuple] = []
        self.watched: set[Path] = set()
        self.boards: set[Path] = set()
        self._fds: dict[int, Path] = {}

    def watch(self, *paths) -> None:
        for p in paths:
            self.watched.add(Path(p).resolve())

    def watch_board(self, *paths) -> None:
        for p in paths:
            self.boards.add(Path(p).resolve())

    def reset(self) -> None:
        self.events.clear()

    def of(self, kind: str, path=None) -> list[tuple]:
        rp = Path(path).resolve() if path is not None else None
        return [e for e in self.events if e[0] == kind and (rp is None or e[1] == rp)]

    def opens(self, path) -> int:
        return len(self.of("open", path))

    def writes(self, path) -> int:
        return len(self.of("write", path))

    def bytes_read(self, path) -> int:
        return sum(e[2] for e in self.of("read", path))

    def first(self, kind: str, path) -> int | None:
        rp = Path(path).resolve()
        for i, e in enumerate(self.events):
            if e[0] == kind and e[1] == rp:
                return i
        return None


@pytest.fixture
def io_spy(monkeypatch):
    spy = IoSpy()
    real_open = builtins.open
    real_os_open, real_os_write, real_os_read, real_os_close = (os.open, os.write, os.read,
                                                               os.close)

    def spy_open(file, mode="r", *args, **kwargs):
        f = real_open(file, mode, *args, **kwargs)
        p = _as_path(file)
        if p is not None and p in spy.watched:
            spy.events.append(("open", p, mode))
            return _Proxy(f, spy, p)
        return f

    def spy_os_open(path, flags, *args, **kwargs):
        fd = real_os_open(path, flags, *args, **kwargs)
        p = _as_path(path)
        if p is not None and p in spy.watched:
            spy.events.append(("open", p, flags))
            spy._fds[fd] = p
        return fd

    def spy_os_write(fd, data):
        if fd in spy._fds:
            spy.events.append(("write", spy._fds[fd], len(data)))
        return real_os_write(fd, data)

    def spy_os_read(fd, n):
        out = real_os_read(fd, n)
        if fd in spy._fds:
            spy.events.append(("read", spy._fds[fd], len(out)))
        return out

    def spy_os_close(fd):
        spy._fds.pop(fd, None)
        return real_os_close(fd)

    monkeypatch.setattr(builtins, "open", spy_open)
    monkeypatch.setattr(io, "open", spy_open)
    monkeypatch.setattr(os, "open", spy_os_open)
    monkeypatch.setattr(os, "write", spy_os_write)
    monkeypatch.setattr(os, "read", spy_os_read)
    monkeypatch.setattr(os, "close", spy_os_close)

    models = importlib.import_module("taskboard.models")
    real_write_text = Path.write_text
    real_atomic = models.write_atomic

    def write_text(self, *args, **kwargs):
        out = real_write_text(self, *args, **kwargs)
        rp = Path(self).resolve()
        if rp in spy.boards:
            spy.events.append(("board_written", rp, 0))
        return out

    def write_atomic(path, text):
        out = real_atomic(path, text)
        rp = Path(path).resolve()
        if rp in spy.boards:
            spy.events.append(("board_written", rp, 0))
        return out

    monkeypatch.setattr(Path, "write_text", write_text)
    for modname in ("taskboard.models", "taskboard.app", "taskboard.boards", "taskboard.inbox"):
        mod = importlib.import_module(modname)
        if getattr(mod, "write_atomic", None) is real_atomic:
            monkeypatch.setattr(mod, "write_atomic", write_atomic)
    return spy


# --------------------------------------------------------------------------- #
# the pilot
# --------------------------------------------------------------------------- #
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for key in keys:
        await pilot.press(key)
        await settle(pilot, 2)


async def boot(pilot) -> None:
    """Leave the boards home if it opened, close any start-up modal, and start clean."""
    app = pilot.app
    await settle(pilot)
    for _ in range(4):
        name = type(app.screen).__name__
        if name in ("BoardsHome", "MilestoneOffer"):
            await press(pilot, "escape")
            continue
        break
    assert type(app.screen).__name__ not in ("BoardsHome", "MilestoneOffer")
    app.clear_notifications()
    await settle(pilot)


@pytest.fixture
def notices(monkeypatch):
    """Every app notice `(message, title, severity, markup)`, whichever screen raised it."""
    from taskboard.app import TaskboardApp
    seen: list[tuple] = []
    real = TaskboardApp.notify

    def notify(self, message, *, title="", severity="information", timeout=None, markup=True):
        seen.append((str(message), title, severity, markup))
        return real(self, message, title=title, severity=severity, timeout=timeout,
                    markup=markup)

    monkeypatch.setattr(TaskboardApp, "notify", notify)
    return seen


def log_notices(seen, since: int = 0) -> list[tuple]:
    """The notices titled `Transition log` (`constants.notice_title`) since index `since`."""
    return [n for n in seen[since:] if n[1] == C["notice_title"]]
