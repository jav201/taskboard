"""Shared seams for incR2's tests (batch 2026-12-18-batch-02 · US-5904, US-5905): the metrics
engine `taskboard.postmortem` and the public `plan.stage_days`.

HLR-5930..5942 · LLR-5930.1..LLR-5942.5 · AT-5930..5942 · TC-7200..7270 (TC-7270: R-E3-B9-19).

Every expected value is read from `incR2/examples/examples.json` (`EX`, through `ex()`), never
retyped. The inputs the examples do not store (the board variants, the performance load) are
rebuilt here as `incR2/examples/compute_examples.py` built them, and each rebuild is checked
against a number the examples state before it is used.

The route (R-E3-B9-11: no record is built by hand):
- the board is `fixture.board_json` written to `tmp_path/board.json` and read back by the
  shipped `models.Board.load`, so it is the board a user's file gives;
- the records are lines written to `tmp_path/history.jsonl` by R1's real writer
  (`history.append_records`, `undo=True` for a line an undo wrote) and read back by R1's
  every-kind reader, `history.read(board_path, every_kind=True)`. `write_lines` sends every line
  R1 wrote through the writer and appends the fixture's damaged lines as raw text (no R1 write
  makes them), then checks the file holds exactly the lines given, byte for byte.

`taskboard.postmortem` does not exist on the base tree, and `plan.stage_days` is not public
there. Both are reached lazily (`need()` inside each test body, never at import or in a pytest
fixture), so every file collects on base and each node fails RED there on its own.

TODAY is Friday 2026-12-18 (`EX["today"]`) and is passed in: the engine reads no clock. The
calendar is weekend {5, 6} plus Mexico's national holidays (`EX["calendar"]`), built with the
shipped `models._board_holidays` the way `models.board_calendar` builds it, minus its clock
read. `Path.home()` is faked by `tests/conftest.py`; every file lives under `tmp_path`.
"""
from __future__ import annotations

import builtins
import copy
import dataclasses
import importlib
import io
import json
import os
import pathlib
import random
import types
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from taskboard import dates, history, models

REPO = Path(__file__).resolve().parents[1]
_INC = REPO / ".dev-flow" / "2026-12-18-batch-02" / "incR2"
EX = json.loads((_INC / "examples" / "examples.json").read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])
assert TODAY.strftime("%A") == EX["today_weekday"], "TODAY must be the examples' Friday"
ONE = timedelta(days=1)
C = EX["constants"]
MSG = EX["messages"]
FX = EX["fixture"]
REACH = C["reach_days"]
assert REACH == dates.LIMIT_DAYS, "within reach is P1's bound (LLR-5112.8)"
PROJECTS = ("acme", "app", "globex", "initech", "hostil")      # the examples' keys
PID = {key: EX[key]["project_id"] for key in PROJECTS}

# the fixture's history: the lines R1's writer wrote, then the damaged ones (raw text)
LINES = list(FX["history_jsonl"])
assert len(LINES) == FX["lines"] == FX["written_by_r1"] + FX["damaged"]
R1_LINES = LINES[:FX["written_by_r1"]]
DAMAGED = LINES[FX["written_by_r1"]:]
_R1_SET = frozenset(R1_LINES)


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


def compile_postmortem():
    """`taskboard.postmortem.compile_postmortem`, reached inside the test body."""
    return need("taskboard.postmortem", "compile_postmortem")


def day(text):
    return None if text is None else date.fromisoformat(text)


# --------------------------------------------------------------------------- #
# the calendar (weekend {5, 6} + Mexico's holidays, as models.board_calendar)
# --------------------------------------------------------------------------- #
def calendar(codes=("MX",)) -> dates.Calendar:
    return dates.Calendar(holidays=models._board_holidays(tuple(codes), (), (), TODAY.year))


CAL = calendar(tuple(EX["calendar"]["codes"]))
# the calendar is an input the examples state: a different holiday set would move every count
assert sorted(d.isoformat() for d in CAL.holidays
              if date(2025, 1, 1) <= d <= date(2027, 1, 31)) == \
    EX["calendar"]["holidays_2025_to_2027_01"], "the MX calendar differs from the examples'"
assert sorted(CAL.weekend) == EX["calendar"]["weekend"]


# --------------------------------------------------------------------------- #
# the result as the examples hold it (dates as ISO text, tuples as lists)
# --------------------------------------------------------------------------- #
def plain(x):
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {f.name: plain(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, tuple) and hasattr(x, "_asdict"):
        return {k: plain(v) for k, v in x._asdict().items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (date, datetime)):
        return x.isoformat()
    return x


def key_order(x) -> list:
    """Every dict's keys in order, depth first: the field order of the result's shape."""
    out = []
    if isinstance(x, dict):
        out.append(list(x))
        for v in x.values():
            out += key_order(v)
    elif isinstance(x, list):
        for v in x:
            out += key_order(v)
    return out


# --------------------------------------------------------------------------- #
# the records: lines through R1's writer and R1's every-kind reader
# --------------------------------------------------------------------------- #
def write_lines(board_path: Path, lines) -> Path:
    """`lines` written to `history.jsonl` beside `board_path`: every line R1's writer wrote goes
    through `history.append_records` (an undo's line with `undo=True`), every damaged line is
    appended as raw text. The file is then checked to hold exactly `lines`."""
    path = history.history_path(board_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    for line in lines:
        if line in _R1_SET:
            rec = json.loads(line)
            undo = rec.pop("undo", False) is True
            assert history.append_records(board_path, [rec], undo=undo) == 1, line
        else:
            with open(path, "ab") as f:
                f.write(line.encode("ascii") + b"\n")
    assert path.read_text(encoding="ascii") == "".join(x + "\n" for x in lines), \
        "R1's writer no longer writes the fixture's lines as the examples hold them"
    return path


def records(folder: Path, lines) -> tuple[list, int]:
    """The every-kind records R1's reader returns for `lines` written in `folder`, with the
    count it skipped."""
    folder.mkdir(parents=True, exist_ok=True)
    board_path = folder / "board.json"
    write_lines(board_path, lines)
    return history.read(board_path, every_kind=True)


def no_history(folder: Path) -> tuple[list, int]:
    """What R1's reader gives for a board with no `history.jsonl` (missing or never written)."""
    folder.mkdir(parents=True, exist_ok=True)
    assert not history.history_path(folder / "board.json").exists()
    return history.read(folder / "board.json", every_kind=True)


# --------------------------------------------------------------------------- #
# the fixture board, loaded from its file
# --------------------------------------------------------------------------- #
def load_board(folder: Path, board_json=None) -> models.Board:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "board.json"
    path.write_text(json.dumps(FX["board_json"] if board_json is None else board_json),
                    encoding="utf-8")
    return models.Board.load(path)


def only(board: models.Board, pid: str, **changes) -> models.Board:
    """A board holding one project of `board` (with `changes` made to it) and its tasks, as the
    examples' variants are built (`compute_examples.py` main(): `acme_reopened`,
    `initech_archived`, `project_start`)."""
    proj = dataclasses.replace(board.project_by_id(pid), **changes)
    tasks = [t for t in board.tasks if t.project_id == pid]
    return models.Board([proj], tasks, board.path, settings=board.settings,
                        phases=list(board.phases))


@dataclasses.dataclass
class Fixture:
    folder: Path
    board: models.Board
    records: list
    reader_skipped: int

    def compile(self, pid, records=None, board=None, cal=None, today=None):
        """`compile_postmortem(board, records, pid, cal, today)` over the fixture by default."""
        return compile_postmortem()(self.board if board is None else board,
                                    self.records if records is None else records, pid,
                                    CAL if cal is None else cal,
                                    TODAY if today is None else today)

    def plain(self, pid, **kw):
        return plain(self.compile(pid, **kw))

    def lines_records(self, name: str, lines) -> list:
        """Records read by R1's reader from `lines` written in a folder of their own."""
        recs, _skipped = records(self.folder / name, lines)
        return recs


@pytest.fixture
def fx(tmp_path) -> Fixture:
    """The fixture board loaded from its file and its 135 lines through R1's writer and reader:
    120 records, 15 skipped (`fixture.reader`)."""
    board = load_board(tmp_path / "desarrollo")
    recs, skipped = records(tmp_path / "desarrollo", LINES)
    assert (len(recs), skipped) == (FX["reader"]["records"], FX["reader"]["skipped"])
    assert len(board.tasks) == FX["tasks"]
    assert [p.id for p in board.projects] == [p["id"] for p in FX["projects"]]
    return Fixture(tmp_path, board, recs, skipped)


def by_id(rows, key, value):
    return next(r for r in rows if r[key] == value)


# --------------------------------------------------------------------------- #
# purity seams (LLR-5942.1): no file, no clock while the engine compiles
# --------------------------------------------------------------------------- #
_REAL_DATE, _REAL_DATETIME = date, datetime


def _clock_read(*_a, **_k):
    raise AssertionError("the engine read the clock (LLR-5942.1)")


def _file_read(*_a, **_k):
    raise AssertionError("the engine opened a file (LLR-5942.1)")


class _DateMeta(type):
    def __instancecheck__(cls, obj):
        return isinstance(obj, _REAL_DATE)


class _DatetimeMeta(type):
    def __instancecheck__(cls, obj):
        return isinstance(obj, _REAL_DATETIME)


class NoClockDate(_REAL_DATE, metaclass=_DateMeta):
    """`date` with no clock: `today()` raises; every other use is the real class's."""
    today = classmethod(_clock_read)


class NoClockDatetime(_REAL_DATETIME, metaclass=_DatetimeMeta):
    """`datetime` with no clock: `now()`, `today()`, `utcnow()` raise."""
    now = classmethod(_clock_read)
    today = classmethod(_clock_read)
    utcnow = classmethod(_clock_read)


def _no_clock_module():
    import datetime as real
    proxy = types.ModuleType("datetime")
    proxy.__dict__.update(real.__dict__)
    proxy.date, proxy.datetime = NoClockDate, NoClockDatetime
    return proxy


CLOCK_MODULES = ("taskboard.postmortem", "taskboard.models", "taskboard.entries",
                 "taskboard.plan", "taskboard.dates")


def seal(monkeypatch) -> list[str]:
    """Make every file and clock seam raise (LLR-5942.1's threshold): `builtins.open`, `io.open`,
    `os.open`, `pathlib.Path.open`/`read_text`/`read_bytes`, R1's `history.read` (R3 reads the
    file, never the engine: e3-corrections addendum 6), and the `date.today`/`datetime.now`
    seams of the five modules. Returns the module seams patched."""
    import datetime as real
    patched = []
    for name in CLOCK_MODULES:
        mod = importlib.import_module(name)
        for attr, value in list(vars(mod).items()):
            if value is _REAL_DATE:
                monkeypatch.setattr(mod, attr, NoClockDate)
            elif value is _REAL_DATETIME:
                monkeypatch.setattr(mod, attr, NoClockDatetime)
            elif value is real:
                monkeypatch.setattr(mod, attr, _no_clock_module())
            else:
                continue
            patched.append(f"{name}.{attr}")
    monkeypatch.setattr(builtins, "open", _file_read)
    monkeypatch.setattr(io, "open", _file_read)
    monkeypatch.setattr(os, "open", _file_read)
    monkeypatch.setattr(pathlib.Path, "open", _file_read)
    monkeypatch.setattr(pathlib.Path, "read_text", _file_read)
    monkeypatch.setattr(pathlib.Path, "read_bytes", _file_read)
    monkeypatch.setattr(history, "read", _file_read)
    return patched


# --------------------------------------------------------------------------- #
# the performance load (LLR-5942.4/.5): `performance.recipe`, as compute_examples.py
# performance() builds it, written by R1's writer and read by R1's reader
# --------------------------------------------------------------------------- #
def _stage(sid, name, start, end, state, closed=None):
    return {"id": sid, "name": name, "start": start, "end": end, "state": state, "closed": closed}


def _entry(eid, stage, kind, day_, text, owner=None, nxt=None, parent=None):
    return {"id": eid, "stage": stage, "kind": kind, "at": day_, "text": text, "owner": owner,
            "next": nxt, "stakeholders": [], "parent": parent, "task_id": None}


@dataclasses.dataclass
class Load:
    board: models.Board
    records: list
    reader_skipped: int
    file_bytes: int
    wide: models.Board


def build_load(folder: Path) -> Load:
    """2,000 tasks, 32 stages, 1,000 entries and 50,000 records in one project (`p-perf`), and
    the wide project (`p-wide`, 1,000 entries over the reach window): `performance.recipe`."""
    load = EX["performance"]["load"]
    phases = list(FX["phases"])
    rnd = random.Random(5942)
    first = date(2025, 1, 6)
    span = (date(2026, 12, 11) - first).days
    stages = []
    for k in range(load["stages"]):
        s = first + timedelta(days=k * 21)
        stages.append(_stage(f"st{k:02d}", f"Etapa {k + 1}", s.isoformat(),
                             (s + timedelta(days=18)).isoformat(), "done",
                             (s + timedelta(days=20)).isoformat()))
    kinds = tuple(C["entry_kinds"])
    es = []
    for k in range(load["entries"]):
        d = first + timedelta(days=rnd.randrange(span))
        kind = kinds[k % 5]
        parent = f"pe{k - k % 5:04d}" if kind in ("followup", "resolved") else None
        es.append(_entry(f"pe{k:04d}", None, kind, d.isoformat(), f"Entrada {k}",
                         owner=("ana", "jorge", "maria", None)[k % 4],
                         nxt=(d + timedelta(days=3)).isoformat(), parent=parent))
    proj = models.Project(id="p-perf", name="Carga", status="completed", stages=stages)
    proj.extra["entries"] = es
    tasks, recs = [], []
    for k in range(load["tasks"]):
        tid = f"t{k:04d}"
        born = first + timedelta(days=rnd.randrange(span - 60))
        tasks.append(models.Task(id=tid, title=f"Tarea {k}", project_id="p-perf", phase="Done",
                                 created=f"{born.isoformat()}T09:00:00",
                                 due_date=(born + timedelta(days=30)).isoformat()))
        d = born
        recs.append({"task": tid, "from": None, "to": "Backlog",
                     "at": f"{d.isoformat()}T09:00:00"})
        ph = phases[0]
        for j in range(12):
            d += timedelta(days=rnd.randrange(1, 4))
            nxt = phases[(phases.index(ph) + 1) % len(phases)]
            recs.append({"task": tid, "from": ph, "to": nxt,
                         "at": f"{d.isoformat()}T10:{j:02d}:00"})
            ph = nxt
        dd = born + timedelta(days=30)
        for j in range(10):
            nd = dd + timedelta(days=rnd.randrange(-3, 8))
            recs.append({"kind": "date", "task": tid, "project": "p-perf", "field": "due",
                         "from": dd.isoformat(), "to": nd.isoformat(),
                         "at": f"{(born + timedelta(days=j)).isoformat()}T11:00:00"})
            dd = nd
        recs.append({"kind": "project", "task": tid, "project": "p-perf", "from": "p-otro",
                     "to": "p-perf", "at": f"{(born + timedelta(days=1)).isoformat()}T12:00:00"})
        recs.append({"kind": "blocked", "task": tid, "project": "p-perf", "from": False,
                     "to": True, "at": f"{(born + timedelta(days=2)).isoformat()}T12:00:00"})
    assert len(recs) == load["records"], len(recs)
    folder.mkdir(parents=True, exist_ok=True)
    board = models.Board([proj], tasks, folder / "board.json",
                         settings=copy.deepcopy(FX["settings"]), phases=phases)
    assert history.append_records(board.path, recs) == len(recs)
    size = history.history_path(board.path).stat().st_size
    read, skipped = history.read(board.path, every_kind=True)
    # the rebuild is the examples' load: the same bytes, the same records by kind
    assert (size, skipped, len(read)) == (load["file_bytes"], load["reader_skipped"],
                                          load["records"])
    assert {k: sum(1 for r in read if r["kind"] == k) for k in load["records_by_kind"]} == \
        load["records_by_kind"]
    wide_ex = EX["performance"]["wide"]
    lo = date.fromisoformat(wide_ex["first"])
    assert lo == TODAY - timedelta(days=REACH)
    wide = models.Project(id="p-wide", name="Ancho", status="completed")
    wide.extra["entries"] = [_entry(f"w{k:04d}", None, "note",
                                    (lo + timedelta(days=k * 14)).isoformat(), f"N {k}")
                             for k in range(wide_ex["entries"])]
    assert wide.extra["entries"][-1]["at"] == wide_ex["last"]
    wboard = models.Board([wide], [], board.path, phases=phases)
    return Load(board, read, skipped, size, wboard)
