"""Shared seams for incR3b's tests (batch 2026-12-18-batch-02 · US-5907): the `H` report's
postmortem section, the «Closed projects» table, the page's part and «Download this view».

HLR-5984..HLR-5988 · LLR-5984.1..LLR-5988.2 · AT-5984..AT-5988 · TC-7469..TC-7489, TC-7460,
TC-7493 (and R-E3-B9-22's call sites, under LLR-5984.7).

Every expected value is read from `incR3b/examples/examples.json` (`EX`, through `ex()`), never
retyped; the rest is computed in the test from R2's real compilation. The inputs the examples do
not store (the hostile board, the timed loads) are rebuilt here as the examples' scripts build
them, and each rebuild is checked against a number the examples state before it is used.

The route (R-E3-B9-11): R2's fixture board «Desarrollo» is written to `tmp_path` and loaded by
the shipped loader, and its history is written by R1's own writer and read back by R1's reader
(R2's shipped seams, `tests/postmortem_fixture.py`, reused unchanged: `load_board`,
`write_lines`, `LINES`). The hostile board is R3a's recipe (`incR3a/examples/compute_examples.py`
`hostile_project`) with its payload strings read from `EX["hostile"]["fields"]`, its history
written by R1's writer too (R-E3-B9-21).

R3a's `taskboard.postmortem_view` (the view, landing in parallel) and every new `report_html`
name are reached lazily (`need()` inside each test body, never at import or in a pytest
fixture), so every R3b file collects on base and each node fails RED there on its own.

TODAY is Friday 2026-12-18 (`EX["today"]`) and is passed to `extract`; where an app or the CLI
reads the clock, `frozen_today` makes every loaded `taskboard` module's `date.today()` return it.
`Path.home()` is faked by `tests/conftest.py`; every file lives under `tmp_path`.
"""
from __future__ import annotations

import builtins
import copy
import importlib
import inspect
import io
import json
import os
import pathlib
import random
import re
import sys
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path

import postmortem_fixture as PF

from taskboard import history, models

REPO = Path(__file__).resolve().parents[1]
_INC = REPO / ".dev-flow" / "2026-12-18-batch-02" / "incR3b"
EX = json.loads((_INC / "examples" / "examples.json").read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])
assert TODAY == PF.TODAY, "R3b's examples and R2's fixture share the Friday"
COPY = EX["copy"]
CLOSED = EX["closed_projects"]
KEY = EX["tc_7460"]["project_key"].split(":")[0]          # the examples' board key, "dev"
BOARD_NAME = CLOSED[0]["board"]
HOSTILE = EX["hostile"]
HOSTILE_KEY = "h"
HOSTILE_PID = "p-big"
DATA_RE = re.compile(r'<script id="board-data" type="application/json">(.*?)</script>', re.S)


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


def norm(s) -> str:
    """A cell's text as one line: runs of whitespace as one space, trimmed."""
    return " ".join(str(s).split())


def pkey(pid: str, key: str = KEY) -> str:
    return f"{key}:{pid}"


def closed_cells(row: dict) -> list[str]:
    """One `closed_projects` example as the row's cells, in `copy.closed_head`'s order."""
    assert len(COPY["closed_head"]) == 8
    return [norm(row[k]) for k in ("name", "board", "closed_text", "plan_actual", "delta",
                                   "roadblocks", "silent", "slips")]


def closed_by_key(key: str) -> dict:
    return next(r for r in CLOSED if r["project"] == key)


# --------------------------------------------------------------------------- #
# the boards
# --------------------------------------------------------------------------- #
def fixture_board(folder: Path, board_json=None, lines=None) -> models.Board:
    """R2's fixture board «Desarrollo» loaded from `folder/board.json`, its `history.jsonl`
    written beside it by R1's writer (R2's 135 lines unless `lines` is given)."""
    board = PF.load_board(Path(folder), board_json)
    PF.write_lines(Path(folder) / "board.json", PF.LINES if lines is None else lines)
    assert Path(board.path) == Path(folder) / "board.json"
    return board


def board_json(**edits) -> dict:
    """R2's fixture board JSON with `edits` applied per project id (dict updates)."""
    bj = copy.deepcopy(PF.FX["board_json"])
    for p in bj["projects"]:
        p.update(edits.get(p["id"], {}))
    return bj


def lane(board, key: str = KEY, name: str = BOARD_NAME, colour: str = "sky") -> tuple:
    return (key, name, colour, board)


def extract(boards: list, project: str | None = None, today: date = TODAY, **kw) -> dict:
    """`report_html.extract` with no people and no classes; `postmortem=` is the new keyword
    (LLR-5984.7), checked on the signature first so a base run fails on an assertion."""
    from taskboard import report_html
    if "postmortem" in kw:
        assert "postmortem" in inspect.signature(report_html.extract).parameters, \
            "report_html.extract takes no postmortem= keyword"
    return report_html.extract(boards, {}, {}, today, project=project, **kw)


def part_of(d: dict):
    assert "postmortem" in d, "the extraction holds no postmortem key (LLR-5984.1)"
    return d["postmortem"]


def project_part(d: dict, key: str) -> str:
    """The project part's `html`, after its kind and key are checked (LLR-5984.2)."""
    part = part_of(d)
    assert isinstance(part, dict), part
    assert part.get("kind") == EX["tc_7460"]["part_kind"] and part.get("project") == key, part
    assert isinstance(part.get("html"), str)
    return part["html"]


def closed_rows(d: dict) -> list[dict]:
    """The closed part's rows, after its kind is checked (LLR-5984.4)."""
    part = part_of(d)
    assert isinstance(part, dict) and part.get("kind") == "closed", part
    assert all(set(r) >= {"project", "html"} for r in part["rows"]), part["rows"]
    return part["rows"]


def write_page(d: dict, folder: Path) -> Path:
    from taskboard import report_html
    (path,) = report_html.write_reports(d, ("workspace",), Path(folder), TODAY)
    return path


def data_element(raw: str) -> tuple[str, dict]:
    found = DATA_RE.findall(raw)
    assert len(found) == 1, f"{len(found)} data elements"
    return found[0], json.loads(found[0])


def shell_of(raw: str) -> str:
    return DATA_RE.sub("", raw)


# --------------------------------------------------------------------------- #
# the HTML, parsed with the standard library's `html.parser` (R-E3-B9-21)
# --------------------------------------------------------------------------- #
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}


class Node:
    def __init__(self, tag: str, attrs: dict):
        self.tag, self.attrs, self.children = tag, attrs, []

    def text(self) -> str:
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)

    def walk(self):
        """Every element below this one, in document (pre-)order."""
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def find_all(self, tag: str) -> list:
        return [n for n in self.walk() if n.tag == tag]

    def classes(self) -> set:
        return set((self.attrs.get("class") or "").split())


class Tree(HTMLParser):
    """A small tree of one HTML text, plus every tag, attribute, comment and declaration the
    parser met, in order."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.stack = [self.root]
        self.tags, self.attrs, self.comments, self.decls, self.texts = [], [], [], [], []

    def _open(self, tag, attrs, push):
        n = Node(tag, {k: ("" if v is None else v) for k, v in attrs})
        self.stack[-1].children.append(n)
        self.tags.append(tag)
        self.attrs += [(k, "" if v is None else v) for k, v in attrs]
        if push and tag not in VOID:
            self.stack.append(n)

    def handle_starttag(self, tag, attrs):
        self._open(tag, attrs, True)

    def handle_startendtag(self, tag, attrs):
        self._open(tag, attrs, False)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)
        self.texts.append(data)

    def handle_comment(self, data):
        self.comments.append(data)

    def handle_decl(self, decl):
        self.decls.append(decl)

    def unknown_decl(self, data):
        self.decls.append(data)

    def handle_pi(self, data):
        self.decls.append(data)

    def text(self) -> str:
        return self.root.text()


def parse(text: str) -> Tree:
    t = Tree()
    t.feed(text)
    t.close()
    return t


def cells(tr: Node) -> list[str]:
    return [norm(c.text()) for c in tr.children if isinstance(c, Node) and c.tag in ("td", "th")]


def tables(root: Node) -> list[tuple[list, list]]:
    """Every table as (its first row's cells, its other rows' cells)."""
    out = []
    for t in root.find_all("table"):
        rows = [cells(tr) for tr in t.find_all("tr")]
        out.append((rows[0] if rows else [], rows[1:]))
    return out


def table_rows(root: Node, head: list) -> list:
    """The body rows of the one table whose head is `head`."""
    found = [body for h, body in tables(root) if h == [norm(x) for x in head]]
    assert len(found) == 1, f"{len(found)} tables headed {head}"
    return found[0]


def as_cells(rows: list) -> list:
    return [[norm(v) for v in row] for row in rows]


def in_order(root: Node, wanted: list[str]) -> bool:
    """`wanted` found, in order, among the texts of the elements below `root` (pre-order)."""
    it = (norm(n.text()) for n in root.walk())
    return all(any(t == w for t in it) for w in (norm(x) for x in wanted))


# --------------------------------------------------------------------------- #
# spies: one product name patched wherever a `taskboard` module holds it
# --------------------------------------------------------------------------- #
def patch_everywhere(monkeypatch, module: str, name: str, make) -> None:
    """Patch `module.name` with `make(original)`, and every alias of the same object held by a
    loaded `taskboard` module (`from .history import read` included)."""
    mod = importlib.import_module(module)
    orig = getattr(mod, name)
    new = make(orig)
    monkeypatch.setattr(mod, name, new)
    for mname, m in list(sys.modules.items()):
        if m is None or not mname.startswith("taskboard"):
            continue
        for attr, val in list(vars(m).items()):
            if val is orig:
                monkeypatch.setattr(m, attr, new)


def spy(monkeypatch, module: str, name: str, calls: list, before=None) -> None:
    """Record every call's (args, kwargs); `before(args, kwargs)` may raise or return a value
    that replaces the result (None: the real call runs)."""
    def make(orig):
        def wrapper(*args, **kwargs):
            calls.append((args, kwargs))
            if before is not None:
                out = before(orig, args, kwargs)
                if out is not None:
                    return out
            return orig(*args, **kwargs)
        return wrapper
    patch_everywhere(monkeypatch, module, name, make)


def read_spy(monkeypatch) -> list:
    calls: list = []
    spy(monkeypatch, "taskboard.history", "read", calls)
    return calls


def compile_spy(monkeypatch, before=None) -> list:
    importlib.import_module("taskboard.postmortem")
    calls: list = []
    spy(monkeypatch, "taskboard.postmortem", "compile_postmortem", calls, before)
    return calls


def compiled_pid(args, kwargs) -> str:
    """The project id of one `compile_postmortem(board, records, project_id, cal, today)`."""
    return kwargs.get("project_id", args[2] if len(args) > 2 else None)


class WriteSpy:
    """Every file opened for writing while armed: `open`/`io.open`/`os.open` with a write mode
    or flag, `Path.write_text`/`write_bytes`, `os.replace`/`os.rename`, R1's append."""

    def __init__(self, monkeypatch):
        self.mp, self.writes = monkeypatch, []

    def arm(self):
        mp, writes = self.mp, self.writes
        real_open, real_os_open = builtins.open, os.open

        def w_open(file, mode="r", *a, **k):
            if any(c in mode for c in "wax+"):
                writes.append(("open", str(file), mode))
            return real_open(file, mode, *a, **k)

        def w_os_open(path, flags, *a, **k):
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT):
                writes.append(("os.open", str(path), flags))
            return real_os_open(path, flags, *a, **k)

        mp.setattr(builtins, "open", w_open)
        mp.setattr(io, "open", w_open)
        mp.setattr(os, "open", w_os_open)
        mp.setattr(pathlib.Path, "write_text",
                   lambda self, *a, **k: writes.append(("write_text", str(self))))
        mp.setattr(pathlib.Path, "write_bytes",
                   lambda self, *a, **k: writes.append(("write_bytes", str(self))))
        mp.setattr(os, "replace", lambda *a, **k: writes.append(("replace",) + a))
        mp.setattr(os, "rename", lambda *a, **k: writes.append(("rename",) + a))
        mp.setattr(history, "append_records", lambda *a, **k: writes.append(("append",) + a))


def tree_state(folder: Path) -> dict:
    return {str(p.relative_to(folder)): (p.stat().st_size, p.stat().st_mtime_ns)
            for p in sorted(Path(folder).rglob("*")) if p.is_file()}


# --------------------------------------------------------------------------- #
# the frozen clock, for the app and the CLI (their `date.today()`)
# --------------------------------------------------------------------------- #
_REAL_DATE = date


class _DateMeta(type):
    def __instancecheck__(cls, obj):
        return isinstance(obj, _REAL_DATE)


class FrozenDate(_REAL_DATE, metaclass=_DateMeta):
    """`date` whose `today()` is the examples' Friday; every other use is the real class's."""

    @classmethod
    def today(cls):
        return TODAY


def frozen_today(monkeypatch) -> None:
    """Every loaded `taskboard` module's `date` reads TODAY (call it after the lazy imports)."""
    for name in ("app", "models", "views", "modals", "report", "report_html", "report_deck",
                 "entries", "dates", "plan", "postmortem", "history", "__main__"):
        importlib.import_module(f"taskboard.{name}")
    for mname, m in list(sys.modules.items()):
        if m is not None and mname.startswith("taskboard") and getattr(m, "date", None) is _REAL_DATE:
            monkeypatch.setattr(m, "date", FrozenDate)


# --------------------------------------------------------------------------- #
# the hostile board (R-E3-B9-21): R3a's recipe, the payloads read from the examples
# --------------------------------------------------------------------------- #
HOSTILE_FIRST = date(2025, 1, 6)


def _roadblocks(prefix: str, fields: dict | None) -> list:
    """1,000 roadblocks over 32 stages (R3a's `hostile_project` recipe): entry 1's text and
    entry 2's owner are the examples' payload fields when `fields` is given."""
    first = HOSTILE_FIRST
    out = []
    for k in range(1000):
        text = f"Bloqueo {k} [red]rojo[/red] \x07" + "y" * 50
        owner = f"owner{k % 60}" if k % 7 else None
        if fields is not None and k == 1:
            text = fields["roadblock_text"]
        if fields is not None and k == 2:
            owner = fields["owner_handle"]
        out.append(PF._entry(f"hb{k:04d}", f"{prefix}{k % 32:02d}", "roadblock",
                             (first + timedelta(days=(k * 7) % 640)).isoformat(), text,
                             owner=owner,
                             nxt=(first + timedelta(days=(k * 7) % 640 + 2)).isoformat()))
    return out


def hostile_board(folder: Path) -> models.Board:
    """A project at the stored limits whose names carry HTML and script payloads: the project,
    stage 0, roadblock 1, roadblock 2's owner, an added task and a slipped task (the board's own
    name is `HOSTILE["fields"]["board_name"]`, given to `extract` with the lane); 32 stages,
    1,000 roadblocks, 2,002 tasks; its history written by R1's writer."""
    f = HOSTILE["fields"]
    first = HOSTILE_FIRST
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stages = [PF._stage(f"h{k:02d}",
                        f["stage_name"] if k == 0 else f"[i]Etapa[/i] {k} " + "x" * 70,
                        (first + timedelta(days=21 * k)).isoformat(),
                        (first + timedelta(days=21 * k + 18)).isoformat(), "done",
                        (first + timedelta(days=21 * k + 20)).isoformat()) for k in range(32)]
    proj = models.Project(id=HOSTILE_PID, name=f["project_name"], status="completed",
                          stages=stages, start_date=first.isoformat())
    proj.extra["entries"] = _roadblocks("h", f)
    tasks = [models.Task(id=f"hk{k:04d}", title=f"Tarea {k}", project_id=HOSTILE_PID,
                         phase="Done", created=f"2025-01-0{1 + k % 5}T09:00:00",
                         due_date=(first + timedelta(days=k % 600)).isoformat())
             for k in range(2000)]
    tasks.append(models.Task(id="hk-add", title=f["added_task_title"], project_id=HOSTILE_PID,
                             phase="Done", created="2025-03-03T09:00:00", due_date="2025-03-20"))
    tasks.append(models.Task(id="hk-slip", title=f["slipped_task_title"],
                             project_id=HOSTILE_PID, phase="Done",
                             created="2025-01-02T09:00:00", due_date="2025-02-17"))
    board = models.Board([proj], tasks, folder / "board.json",
                         settings={"calendar": {"countries": ["MX"]}},
                         phases=list(PF.FX["phases"]))
    recs = [
        {"task": "hk-slip", "from": None, "to": "Backlog", "at": "2025-01-02T09:00:00"},
        {"kind": "date", "task": "hk-slip", "project": HOSTILE_PID, "field": "due",
         "from": None, "to": "2025-02-03", "at": "2025-01-02T09:05:00"},
        {"kind": "date", "task": "hk-slip", "project": HOSTILE_PID, "field": "due",
         "from": "2025-02-03", "to": "2025-02-17", "at": "2025-01-31T11:00:00"},
        {"task": "hk-add", "from": None, "to": "Backlog", "at": "2025-03-03T09:00:00"},
    ]
    for r in recs:
        assert history.append_records(board.path, [r]) == 1, r
    # the rebuild is the examples' hostile project: its compilation's counts and titles
    records, _skipped = history.read(board.path, every_kind=True)
    pm = need("taskboard.postmortem", "compile_postmortem")(
        board, records, HOSTILE_PID, models.board_calendar(board), TODAY)
    assert len(pm.roadblocks.rows) == HOSTILE["roadblocks"]
    assert (f["added_task_title"] in [a.title for a in pm.unforeseen.rows]) == \
        HOSTILE["added_title_in_compilation"]
    assert (f["slipped_task_title"] in [r.title for r in pm.slips.rows]) == \
        HOSTILE["slipped_title_in_compilation"]
    return board


def hostile_lane(board) -> tuple:
    return (HOSTILE_KEY, HOSTILE["fields"]["board_name"], "pink", board)


# --------------------------------------------------------------------------- #
# the timed loads (HLR-5988)
# --------------------------------------------------------------------------- #
def big_board(folder: Path):
    """LLR-5988.1's load: R2's `performance()` recipe (`build_load`: 2,000 tasks, 32 stages,
    50,000 records, project `p-perf`) with the hostile project's 1,000 roadblocks."""
    load = PF.build_load(Path(folder))
    proj = load.board.project_by_id("p-perf")
    proj.extra["entries"] = _roadblocks("st", None)
    assert len(load.records) == 50_000 and len(load.board.tasks) == 2_000
    return load.board


def closed_board(folder: Path, projects: int = 20, per: int = 100) -> models.Board:
    """LLR-5988.2's load: `projects` completed projects of `per` tasks and three done stages
    each on one board whose history holds 50,000 records (25 per task, `build_load`'s mix:
    a birth, 12 phase moves, 10 due changes, a reassignment, a block)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    phases = list(PF.FX["phases"])
    rnd = random.Random(5988)
    first = date(2025, 1, 6)
    projs, tasks, recs = [], [], []
    for j in range(projects):
        s0 = first + timedelta(days=7 * j)
        stages = [PF._stage(f"c{j}s{k}", f"Etapa {k + 1}", (s0 + timedelta(days=21 * k)).isoformat(),
                            (s0 + timedelta(days=21 * k + 18)).isoformat(), "done",
                            (s0 + timedelta(days=21 * k + 20)).isoformat()) for k in range(3)]
        projs.append(models.Project(id=f"p-c{j:02d}", name=f"Cerrado {j}", status="completed",
                                    stages=stages, start_date=s0.isoformat()))
        for k in range(per):
            tid = f"c{j:02d}t{k:03d}"
            born = s0 + timedelta(days=rnd.randrange(40))
            tasks.append(models.Task(id=tid, title=f"Tarea {j}.{k}", project_id=f"p-c{j:02d}",
                                     phase="Done", created=f"{born.isoformat()}T09:00:00",
                                     due_date=(born + timedelta(days=30)).isoformat()))
            recs.append({"task": tid, "from": None, "to": "Backlog",
                         "at": f"{born.isoformat()}T09:00:00"})
            d, ph = born, phases[0]
            for i in range(12):
                d += timedelta(days=rnd.randrange(1, 4))
                nxt = phases[(phases.index(ph) + 1) % len(phases)]
                recs.append({"task": tid, "from": ph, "to": nxt,
                             "at": f"{d.isoformat()}T10:{i:02d}:00"})
                ph = nxt
            dd = born + timedelta(days=30)
            for i in range(10):
                nd = dd + timedelta(days=rnd.randrange(-3, 8))
                recs.append({"kind": "date", "task": tid, "project": f"p-c{j:02d}",
                             "field": "due", "from": dd.isoformat(), "to": nd.isoformat(),
                             "at": f"{(born + timedelta(days=i)).isoformat()}T11:00:00"})
                dd = nd
            recs.append({"kind": "project", "task": tid, "project": f"p-c{j:02d}",
                         "from": "p-otro", "to": f"p-c{j:02d}",
                         "at": f"{(born + timedelta(days=1)).isoformat()}T12:00:00"})
            recs.append({"kind": "blocked", "task": tid, "project": f"p-c{j:02d}",
                         "from": False, "to": True,
                         "at": f"{(born + timedelta(days=2)).isoformat()}T12:00:00"})
    assert len(recs) == 50_000, len(recs)
    board = models.Board(projs, tasks, folder / "board.json",
                         settings={"calendar": {"countries": ["MX"]}}, phases=phases)
    assert history.append_records(board.path, recs) == len(recs)
    read, _skipped = history.read(board.path, every_kind=True)
    assert len(read) == 50_000
    return board


# --------------------------------------------------------------------------- #
# the app's home (TC-7460, R-E3-B9-22's call sites): R2's board in a registry
# --------------------------------------------------------------------------- #
APP_BOARD_DIR = "Año 2026 dev"          # a space and a non-ASCII letter: Windows paths


def app_home(board_dir: str = APP_BOARD_DIR) -> Path:
    """`~/.taskboard` (the suite's fake home) with R2's board «Desarrollo» registered under the
    examples' key and opened last; its history written by R1's writer. Returns the board file."""
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    home = Path.home() / ".taskboard"
    path = home / "boards" / board_dir / "board.json"
    bj = board_json()
    bj["settings"] = dict(bj["settings"], migrations={"links": LINKS_MIGRATION,
                                                      "milestones": MILESTONES_MIGRATION},
                          **{RENUMBER_NOTICE_KEY: True})
    fixture_board(path.parent, bj)
    (home / "boards.json").write_text(json.dumps({"version": 1, "last": KEY, "boards": [
        {"id": KEY, "name": BOARD_NAME, "color": "sky", "path": str(path),
         "last_opened": "2026-12-18T09:00", "archived": False}]}, indent=2), encoding="utf-8")
    return path


def open_app():
    from taskboard.__main__ import open_app as _open
    app = _open(None)
    app.team_sync_interval = 1e9
    return app


async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for k in keys:
        await pilot.press(k)
        await settle(pilot, 2)


async def enter_board(pilot) -> None:
    await settle(pilot)
    if type(pilot.app.screen).__name__ == "BoardsHome":
        await press(pilot, "escape")
    assert len(pilot.app.screen_stack) == 1, pilot.app.screen_stack


def reports(board_path: Path) -> list[str]:
    folder = Path(board_path).parent / "reports"
    return sorted(p.name for p in folder.iterdir()) if folder.exists() else []

