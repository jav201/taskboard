"""Shared seams for incP3's tests (batch 2026-12-18-batch-01 · US-5809 keep, US-5810 `Q`):
`ctrl+s` keep, its refusals, the one undo, the deadline as the due date (R-OWN-8-2), the quit
question while a Plan draft waits (R-OWN-8-3) and `Q` New project.

Every expected value is read from `incP3/examples/examples.json` (`EX`) or from
`incP2/examples/examples.json` (`EX2`, the keys the requirements write `P2:<key>`), never
retyped. Two older records are read for values this batch did not restate: P0's `y` seat row
(`incP0/examples/examples.json` `keys.new_row`, merged before this increment) and the stage
gantt's focused head (`2026-12-17-batch-03/incG3/examples/examples.json` `headers.project`).

The boards are P2's fixture (`EX2["fixture"]`): Desarrollo, Comercial and Operación with
P1's stages, P2's hues and cards, Mexico's holidays, under registry ids `desarrollo`,
`comercial`, `operacion` — so the Plan's reading (its index of finished stages, its ladder on
the open board's key, its solo slots) is the one the examples were computed from. They are
written with the product's own serializer (`Board.save`) under `tmp_path`; the suite's
conftest fakes `Path.home`. TODAY is frozen at `EX2["fixture"]["today"]` (Friday
2026-12-18) in every module that reads `date.today()`.

The Plan screen is P2's (`taskboard.plan_view.PlanView`, written in parallel) and
`TaskboardApp.keep_plan` / `waiting_drafts` are P3's: both are reached lazily (`need()` inside
the test body), so every file collects on the base tree and each node fails RED there on its
own. Fixtures never touch a seam that may be absent (a fixture error is not a RED).

No real clipboard is read or written (`no_clipboard`, autouse in every incP3 file).
"""
from __future__ import annotations

import copy
import importlib
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from rich.text import Text

_REPO = Path(__file__).resolve().parents[1]
_BATCH = _REPO / ".dev-flow" / "2026-12-18-batch-01"
EX = json.loads((_BATCH / "incP3" / "examples" / "examples.json").read_text(encoding="utf-8"))
EX2 = json.loads((_BATCH / "incP2" / "examples" / "examples.json").read_text(encoding="utf-8"))
EX0 = json.loads((_BATCH / "incP0" / "examples" / "examples.json").read_text(encoding="utf-8"))
G3 = json.loads((_REPO / ".dev-flow" / "2026-12-17-batch-03" / "incG3" / "examples"
                 / "examples.json").read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX2["fixture"]["today"])
assert TODAY.strftime("%A") == EX2["fixture"]["today_weekday"]
PID = EX2["fixture"]["project_id"]                         # p-globex, the planned project
PROJECT = EX2["fixture"]["project"]                        # Portal Globex
OPEN = EX2["fixture"]["open_board"]                        # Desarrollo
KEYS = EX2["fixture"]["registry_keys"]                     # board name -> registry id
PHASES = EX["phase"]["board_phases"]
SIZE = (196, 62)                                           # the owner's terminal


def ex(*path):
    """One committed P3 expected value, by its path (a deep copy)."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def ex2(*path):
    """One committed P2 expected value (`P2:<key>`), by its path (a deep copy)."""
    node = EX2
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def fill_copy(template: str, **values) -> str:
    """A `copy` template with its `<placeholders>` filled."""
    out = template
    for key, value in values.items():
        out = out.replace(f"<{key}>", str(value))
    assert not re.search(r"<[A-Za-z][A-Za-z ]*>", out), out
    return out


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def plan_view_cls():
    """P2's Plan screen (`taskboard.plan_view.PlanView`)."""
    return need("taskboard.plan_view", "PlanView")


def need_app(name: str):
    """A P3 method of `TaskboardApp` (`keep_plan`, `waiting_drafts`)."""
    from taskboard.app import TaskboardApp
    assert hasattr(TaskboardApp, name), f"TaskboardApp.{name} does not exist"
    return getattr(TaskboardApp, name)


# --------------------------------------------------------------------------- #
# the inputs the examples were computed from
# --------------------------------------------------------------------------- #
DEADLINE_TEXT = ex("keep", "deadline", "text")              # P2:scenarios.deadline.text
assert DEADLINE_TEXT == ex2("scenarios", "deadline", "text")
TYPED_TEXT = ex2("scenarios", "typed", "text")              # no deadline
DEFAULT_TEXT = ex("keep", "default", "text")                # Mudanza de oficina, no tasks
BY_LINE = DEADLINE_TEXT.splitlines()[-1]                    # the round's `by mar 26`
assert BY_LINE.startswith("by ")


def stage_lines(n: int) -> str:
    """`n` stage lines of one day each, as `compute_examples.py` built the 32/33 arms."""
    return "\n".join(f"Etapa {k} 1" for k in range(1, n + 1))


# --------------------------------------------------------------------------- #
# frozen today, recorded clipboard
# --------------------------------------------------------------------------- #
class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


_DATE_MODULES = ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
                 "taskboard.dates", "taskboard.strip", "taskboard.ribbon", "taskboard.entries",
                 "taskboard.lens", "taskboard.boards", "taskboard.tray", "taskboard.plan",
                 "taskboard.plan_view")


def _clear_caches():
    models = importlib.import_module("taskboard.models")
    for name in ("_country_calendar", "_board_holidays"):
        cache = getattr(models, name, None)
        if cache is not None and hasattr(cache, "cache_clear"):
            cache.cache_clear()


@pytest.fixture
def frozen(monkeypatch):
    """`date.today()` is the examples' Friday in every module that reads it (a module that
    does not exist on this tree is passed over: the seam is checked in the test body)."""
    for name in _DATE_MODULES:
        try:
            mod = importlib.import_module(name)
        except ImportError:
            continue
        if isinstance(getattr(mod, "date", None), type) and issubclass(mod.date, date):
            monkeypatch.setattr(mod, "date", _Today)
    _clear_caches()
    yield TODAY
    _clear_caches()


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
# P2's fixture boards on disk, with a registry
# --------------------------------------------------------------------------- #
def board_settings() -> dict:
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True, "seen_view_renumber_2026_07": True,
            "calendar": ex2("fixture", "calendar")}


def build_board(name: str, path: Path, *, project_fields=None, extra_projects=(),
                no_projects: bool = False):
    """One board of P2's fixture, saved by the product's serializer. `project_fields` maps a
    project id to fields set on it (a due date, tags); `extra_projects` are `(id, name,
    [card titles])` stageless projects added after the fixture's."""
    from taskboard.models import Board, Project, Task
    project_fields = project_fields or {}
    projects, tasks = [], []
    specs = [] if no_projects else ex2("fixture", "projects", name)
    specs += [{"id": pid, "name": pname, "colour": "teal", "stages": [], "cards": cards}
              for pid, pname, cards in extra_projects]
    for spec in specs:
        p = Project(name=spec["name"], color=spec["colour"], id=spec["id"])
        p.stages = copy.deepcopy(spec["stages"])
        for field, value in project_fields.get(spec["id"], {}).items():
            setattr(p, field, value)
        projects.append(p)
        for i, title in enumerate(spec["cards"]):
            tasks.append(Task(title, project_id=spec["id"], phase=PHASES[0],
                              id=f"{spec['id']}-t{i}", created="2026-12-01T09:00:00"))
    path.parent.mkdir(parents=True, exist_ok=True)
    board = Board(projects, tasks, path, board_settings(), list(PHASES))
    board.save()
    return path


def build_registry(root: Path, *, open_name: str = OPEN, **kwargs) -> dict:
    """The three boards under `root` and their registry (ids = the examples' registry keys);
    `kwargs` go to the board named `open_name` (see `build_board`)."""
    from taskboard.boards import Registry
    root = Path(root)
    paths = {}
    for name, key in KEYS.items():
        paths[name] = build_board(name, root / key / "board.json",
                                  **(kwargs if name == open_name else {}))
    reg = root / "boards.json"
    reg.write_text(json.dumps({"version": 1, "last": KEYS[open_name], "boards": [
        {"id": KEYS[name], "name": name, "color": "sky", "path": str(path),
         "last_opened": "2026-12-17T09:00", "archived": False}
        for name, path in paths.items()]}, indent=2, ensure_ascii=False), encoding="utf-8")
    registry = Registry.load(reg, paths[open_name])
    return {"paths": paths, "registry": registry, "open": paths[open_name], "root": root}


def make_app(root: Path, **kwargs):
    from taskboard.app import TaskboardApp
    built = build_registry(root, **kwargs)
    app = TaskboardApp(board_path=str(built["open"]), registry=built["registry"],
                       team_sync_interval=1e9)
    return app, built


# --------------------------------------------------------------------------- #
# recorders: notices, writes, exit
# --------------------------------------------------------------------------- #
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


class Writes:
    """Counts `Board.save`, `Board.save_atomic`, a `write_atomic` not made by `save_atomic`
    and `history.append` while armed (LLR-5848.3's spy). `appends` holds the calls of R1's
    writer `history.append_records` (re-baselined by incR1 F-2 / LLR-5913.1, LLR-5918.1: the
    keep also appends its records once); it is kept apart from `calls` so the other spies'
    exact `calls` stay as they were."""

    def __init__(self):
        self.calls: list[tuple[str, str]] = []
        self.appends: list[tuple[str, str]] = []
        self.armed = False
        self._depth = 0

    def count(self, kind: str) -> int:
        return sum(1 for k, _p in self.calls if k == kind)

    def reset(self):
        self.calls.clear()
        self.appends.clear()


@pytest.fixture
def writes(monkeypatch):
    from taskboard import history, models
    w = Writes()
    real_save, real_atomic = models.Board.save, models.Board.save_atomic
    real_write, real_append = models.write_atomic, history.append

    def save(self):
        if w.armed:
            w.calls.append(("save", str(self.path)))
        return real_save(self)

    def save_atomic(self):
        if w.armed:
            w.calls.append(("save_atomic", str(self.path)))
        w._depth += 1
        try:
            return real_atomic(self)
        finally:
            w._depth -= 1

    def write_atomic(path, text):
        if w.armed and not w._depth:
            w.calls.append(("write_atomic", str(path)))
        return real_write(path, text)

    def append(path, *args, **kwargs):
        if w.armed:
            w.calls.append(("history.append", str(path)))
        return real_append(path, *args, **kwargs)

    monkeypatch.setattr(models.Board, "save", save)
    monkeypatch.setattr(models.Board, "save_atomic", save_atomic)
    for modname in ("taskboard.models", "taskboard.app", "taskboard.boards", "taskboard.inbox"):
        mod = importlib.import_module(modname)
        if getattr(mod, "write_atomic", None) is real_write:
            monkeypatch.setattr(mod, "write_atomic", write_atomic)
    monkeypatch.setattr(history, "append", append)
    # incR1 (batch 2026-12-18-batch-02) F-2 / LLR-5913.1, LLR-5918.1, ruling R-E1-R1-1
    # (accepted by 00-e1-rulings.md): R1's writer is spied when it exists (absent on base).
    real_records = getattr(history, "append_records", None)
    if real_records is not None:
        def append_records(path, *args, **kwargs):
            if w.armed:
                w.appends.append(("history.append_records", str(path)))
            return real_records(path, *args, **kwargs)

        monkeypatch.setattr(history, "append_records", append_records)
    return w


def spy_exit(app) -> list:
    """`app.exit` recorded and NOT run, so the app stays up to be read after a quit."""
    calls: list = []
    app.exit = lambda *a, **k: calls.append((a, k))
    return calls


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


async def kanban_on(pilot, pid: str = PID) -> None:
    """The kanban (`4`) with a card of `pid` selected (P2's planned project)."""
    app = pilot.app
    await press(pilot, "4")
    assert app.view_mode == "kanban", app.view_mode
    card = next(t for t in app.board.tasks if t.project_id == pid and not t.archived)
    app.selected_task_id = card.id
    app.refresh_view()
    await settle(pilot)


async def open_plan(pilot, pid: str = PID):
    """`p` in the kanban on `pid`'s card → P2's Plan on top (lazy seam: RED on base)."""
    PlanView = plan_view_cls()
    await kanban_on(pilot, pid)
    await press(pilot, "p")
    assert isinstance(pilot.app.screen, PlanView), type(pilot.app.screen).__name__
    return pilot.app.screen


def field(app):
    """The Plan's one text field (P2: a `TextArea`)."""
    from textual.widgets import TextArea
    return app.screen.query_one(TextArea)


async def idle(pilot) -> None:
    """Past the Plan's 120 ms idle (`P2:constants.idle_ms`), so the preview has run."""
    await pilot.pause(ex2("constants", "idle_ms") / 1000 + 0.15)
    await settle(pilot)


async def type_plan(pilot, text: str) -> None:
    """Text into the field as an edit at the cursor (`TextArea.insert`, the route typing and
    a paste share: P2's cap applies, `TextArea.Changed` is posted), then past the idle."""
    area = field(pilot.app)
    area.focus()
    await pilot.pause()
    area.insert(text)
    await idle(pilot)


async def plan_with(pilot, text: str, pid: str = PID):
    screen = await open_plan(pilot, pid)
    if text:
        await type_plan(pilot, text)
    return screen


async def keep(pilot) -> None:
    await press(pilot, "ctrl+s")
    await idle(pilot)


async def keep_text(pilot, text: str, pid: str = PID) -> None:
    """The Plan on `pid`, `text`, `ctrl+s`: the keep is accepted (the Plan is gone)."""
    PlanView = plan_view_cls()
    await plan_with(pilot, text, pid)
    await keep(pilot)
    assert not isinstance(pilot.app.screen, PlanView), "the keep left the Plan open"


def project(app, pid: str = PID):
    return app.board.project_by_id(pid)


def real_project(app, pid: str = PID):
    return app._real_board().project_by_id(pid)


def stored(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def stored_project(path: Path, pid: str = PID) -> dict | None:
    return next((p for p in stored(path)["projects"] if p.get("id") == pid), None)


def draft(app, pid: str = PID) -> dict:
    """P2's draft entry `plan_drafts[(boards._key(app.board.path), project id)]` (LLR-5847.3,
    the board file's registry key since E5-B8-4)."""
    from taskboard.boards import _key
    drafts = getattr(app, "plan_drafts")
    return drafts[(_key(app._real_board().path), pid)]


def status_outcome(app) -> tuple[str, bool]:
    """The main screen's status line outcome `(text, undo)` (the outcome seat, I-S3-1)."""
    from taskboard.ribbon import StatusLine
    line = app.query_one("#statusline", StatusLine)
    return line.outcome


def status_painted(app) -> str:
    from taskboard.ribbon import StatusLine
    rendered = app.query_one("#statusline", StatusLine).render()
    return rendered.plain if isinstance(rendered, Text) else str(rendered)


def frame_head(app) -> str:
    """The first row of the delivered `#board` frame."""
    rendered = app.query_one("#board").render()
    if not isinstance(rendered, Text):
        content = getattr(app.query_one("#board"), "content", None)
        rendered = content if isinstance(content, Text) else Text(str(rendered))
    return rendered.plain.split("\n")[0]


def quit_questions(app) -> list:
    """The `ConfirmModal`s on the stack that carry the quit question's confirm button."""
    from taskboard.modals import ConfirmModal
    return [s for s in app.screen_stack
            if isinstance(s, ConfirmModal) and s.confirm == ex("copy", "quit_confirm")]


def plan_notices(seen, since: int = 0) -> list[tuple]:
    return [n for n in seen[since:] if n[1] == ex("copy", "notice_title")]


def warned(seen, text: str, since: int = 0, title: str | None = None) -> list[tuple]:
    """The notices whose text is exactly `text`; each a plain warning with the title."""
    want_title = ex("copy", "notice_title") if title is None else title
    hits = [n for n in seen[since:] if n[0] == text]
    for n in hits:
        assert (n[1], n[2], n[3]) == (want_title, "warning", False), n
    return hits


def masked(stages: list[dict]) -> list[dict]:
    return [{k: v for k, v in s.items() if k != "id"} for s in stages]


def task_shape(task, stage_ids: list[str]) -> dict:
    """A task in `keep.deadline.tasks`' shape (its stage as its stage's index)."""
    return {"title": task.title,
            "stage_index": stage_ids.index(task.stage) if task.stage in stage_ids else None,
            "phase": task.phase, "start_date": task.start_date, "due_date": task.due_date,
            "created": None, "project_id": task.project_id}


async def open_picker(pilot, pid: str = PID):
    """`P` → Projects with `pid` highlighted."""
    from textual.widgets import OptionList
    app = pilot.app
    if type(app.screen).__name__ != "ProjectPicker":
        await press(pilot, "P")
    assert type(app.screen).__name__ == "ProjectPicker", type(app.screen).__name__
    app.screen.query_one("#proj-list", OptionList).highlighted = \
        [p.id for p in app.board.projects].index(pid)
    await settle(pilot)
    return app.screen


async def open_edit(pilot, pid: str = PID):
    """`P` → `e`: the shipped project form on `pid`."""
    await open_picker(pilot, pid)
    await press(pilot, "e")
    assert type(pilot.app.screen).__name__ == "ProjectModal", type(pilot.app.screen).__name__
    return pilot.app.screen


async def post_key(pilot, key: str, char: str | None) -> None:
    """`events.Key(key, char)` through the driver, as a terminal delivers it (`ESC n`
    arrives as Key("alt+n", "n"))."""
    from textual import events
    ev = events.Key(key, char)
    ev.set_sender(pilot.app)
    pilot.app._driver.send_message(ev)
    await settle(pilot, 2)


async def fill(pilot, screen, wid: str, value: str) -> None:
    from textual.widgets import Input
    inp = screen.query_one(f"#{wid}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = value
    await settle(pilot, 2)


async def form_stage(pilot, screen, index: int) -> None:
    from textual.widgets import OptionList
    screen.query_one("#f-stages", OptionList).highlighted = index
    await settle(pilot, 2)


async def form_save_and_close(pilot) -> None:
    """`alt+s` saves the form (the picker stays open), `esc` closes the picker."""
    await press(pilot, "alt+s")
    assert type(pilot.app.screen).__name__ != "ProjectModal", "the form did not save"
    if type(pilot.app.screen).__name__ == "ProjectPicker":
        await press(pilot, "escape")


async def form_delete_stages(pilot, pid: str, names: list[str]) -> None:
    """`P` → `e`, the named stages deleted with `alt+x` (no undo entry, HLR-5706), saved."""
    screen = await open_edit(pilot, pid)
    for name in names:
        await form_stage(pilot, screen, form_names(screen).index(name))
        await post_key(pilot, "alt+x", "x")
        assert name not in form_names(screen), name
    await form_save_and_close(pilot)


def form_names(screen) -> list[str]:
    """The stage names the open project form holds, in its list's order."""
    return [d["name"] for d in screen._stages]


def snapshot(paths) -> dict:
    return {str(p): (Path(p).read_bytes(), Path(p).stat().st_mtime_ns) for p in paths}


def stamp_now() -> str:
    from taskboard.models import stamp
    return stamp()


class Ticking(datetime):
    """A clock that moves one second per read (LLR-5848.2's negative control)."""
    _t = None

    @classmethod
    def now(cls, tz=None):
        if tz is not None:
            return datetime.now(tz)
        base = cls._t or datetime.now()
        cls._t = base + timedelta(seconds=1)
        return cls(base.year, base.month, base.day, base.hour, base.minute, base.second)


# the shipped empty-stack notice of `u` (batch 2026-12-11-batch-02, incD2)
NOTHING_TO_UNDO = json.loads((_REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD2" / "examples"
                              / "examples.json").read_text(encoding="utf-8"))[
    "notices"]["nothing_to_undo"]


async def pick_tag(pilot, tag: str | None) -> None:
    """`#`, then walk the picker's own cursor to `tag` (None = `* every board`), `↵`."""
    app = pilot.app
    if app.view_mode not in ("kanban", "gantt"):        # the lens lives in these two
        await press(pilot, "4")
    await press(pilot, "number_sign")
    scr = app.screen
    rows = scr.rows
    target = next(i for i, r in enumerate(rows) if r.tag == tag)
    step = "down" if target > scr.cursor else "up"
    for _ in range(abs(target - scr.cursor)):
        await press(pilot, step)
    await press(pilot, "enter")
    assert app._lens_on(), "the lens did not open"


def kept_tasks(app, before_ids) -> list:
    return [t for t in app._real_board().tasks if t.id not in before_ids]


async def set_text(pilot, text: str) -> None:
    """The field's whole text replaced through edits (clear, then insert)."""
    area = field(pilot.app)
    area.focus()
    await pilot.pause()
    area.clear()
    await pilot.pause()
    if text:
        area.insert(text)
    await idle(pilot)


# --------------------------------------------------------------------------- #
# the README (LLR-5851.3) and the product-string law (LLR-5851.5), at layer 0
# --------------------------------------------------------------------------- #
README = _REPO / "README.md"


def keys_section(text: str) -> str:
    """The README's `## Keys` section (to the next `## ` heading)."""
    heading = ex("readme", "keys_table_heading")
    start = text.index("\n" + heading + "\n")
    end = text.find("\n## ", start + 1)
    return text[start:] if end < 0 else text[start:end]


def readme_rows() -> list[str]:
    """`readme.rows`, re-baselined (integrator ruling R-E4-B9-I1 under R-E4-B9-7/8, batch
    2026-12-18-batch-02 incR0a; HLR-5851 amended, «the README naming `Q` New project»): the
    `Q` / `P` row's Name cell names `Q` by its seat label (`seat_r0a.q_label.after`) before
    `Projects`; every other row as committed."""
    import palette_fixture as r0a
    old = "| `Q` / `P` | Projects |"
    rows = ex("readme", "rows")
    assert sum(r.startswith(old) for r in rows) == 1, rows
    new = f"| `Q` / `P` | {r0a.ex('seat_r0a', 'q_label', 'after')} / Projects |"
    return [r.replace(old, new, 1) for r in rows]


def readme_rows_hold() -> None:
    """The `## Keys` table holds `readme.rows` (as `readme_rows` re-baselines them) and not
    `row_replaced`; the Key Reference cell and the Projects line say `Q`; none of the places
    that taught `p` still does."""
    text = README.read_text(encoding="utf-8")
    keys = keys_section(text)
    for row in readme_rows():
        assert keys.count(row) == 1, row
    assert ex("readme", "row_replaced") not in text
    ref, prose = ex("readme", "key_reference_cell"), ex("readme", "projects_prose")
    assert text.count(ref["after"]) == 1 and ref["before"] not in text
    assert text.count(prose["after"]) == 1 and prose["before"] not in text
    assert ex("readme", "teaches_p_for_new_project_before") == \
        len([ex("readme", "row_replaced"), ref["before"], prose["before"]])


def law_hits() -> list[str]:
    """Every `taskboard/*.py` line matched by `law.pattern` (`file:line`)."""
    law = re.compile(ex("law", "pattern"))
    hits = []
    for f in sorted((_REPO / "taskboard").glob("*.py")):
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if law.search(line):
                hits.append(f"taskboard/{f.name}:{no}")
    return hits


def help_entries() -> list[str]:
    """The help's pinned entries: `help_global.after_p3`. R-E4-B8-14/23 (E4 integration): the
    examples are re-run on the integrated tree, their base (P2/P3's) holding P0, so they hold
    P0's `y` row (`incP0 keys.new_row`) in its seat place, right after `S`: checked here, no
    longer merged in (merging it again would pin it twice)."""
    row = EX0["keys"]["new_row"]
    out = list(ex("help_global", "after_p3"))
    at = next(i for i, e in enumerate(out) if e.startswith("S "))
    assert out[at + 1] == f"{row['show']} {row['label']}", out
    return out
