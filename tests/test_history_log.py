"""incR1 (batch 2026-12-18-batch-02) — the action log at layer 0: the writer, the bound, the
reader's two views, the clock seam and the cost.

HLR-5918..5922, HLR-5925 (and the writer rows of HLR-5910, HLR-5916, HLR-5924) ·
AT-5918, AT-5919, AT-5920, AT-5922, AT-5925 · TC-7100, TC-7101, TC-7103, TC-7128, TC-7136..7158,
TC-7161, TC-7163..7165, TC-7168.

Why these matter: the log is what R2's postmortem reads. Each record must be one whole ASCII
line in the shape R2 dispatches on, written after the board in one append that never reads the
file; the file must stop at 32 MiB and say so instead of silently losing records; and a damaged
or huge file must still read to its end, today's readers seeing exactly today's records and R2
exactly the pinned shapes.

Every expected value is read from `incR1/examples/examples.json` (`fx.EX`). The hostile input
lines are the ones `compute_examples.py` built (its `cases`), written here as inputs; the
counts they give are the examples'. R1's names are reached lazily (`fx.need`) inside each body,
so each node fails RED on the base tree on its own; the base-visible cases fail there on the
shipped behaviour (the reader raising or returning kind lines, `history.append` raising).
"""
from __future__ import annotations

import ast
import inspect
import json
import os
import subprocess
import sys
import time
from datetime import timedelta
from pathlib import Path

import pytest

import history_fixture as fx
from history_fixture import (frozen, io_spy, no_clipboard, r1_history_state)  # noqa: F401

EX = fx.EX
C = fx.C
ROUTES = fx.ROUTES
HOSTILE = EX["reader_hostile"]
PER = HOSTILE["per_line"]
CAP = EX["writer"]["cap"]
PERF = EX["performance"]


# --------------------------------------------------------------------------- #
# lazy seams
# --------------------------------------------------------------------------- #
def append_records():
    return fx.need("taskboard.history", "append_records")


def reader():
    """`history.read` with its two views (I-R1-2): absent on base."""
    read = fx.need("taskboard.history", "read")
    assert "every_kind" in inspect.signature(read).parameters, \
        "history.read has no every_kind view"
    return read


def board_of(tmp_path, name: str = "h") -> Path:
    """A board path whose folder holds only what the test writes."""
    p = Path(tmp_path) / name / "board.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def put(board_path: Path, data: bytes) -> Path:
    hp = fx.hist_path(board_path)
    hp.parent.mkdir(parents=True, exist_ok=True)
    hp.write_bytes(data)
    return hp


def lines_bytes(lines) -> bytes:
    return b"".join(ln.encode("ascii") + b"\n" for ln in lines)


def record_of(line: str) -> tuple[dict, bool]:
    """A written line back as the record a write carries (its own `at` kept) and its undo
    mark — the input `append_records` finishes (graph-R1 `append_records`)."""
    rec = json.loads(line)
    undo = rec.pop("undo", False) is True
    return rec, undo


def replay(board_path, lines) -> int:
    """`lines` (one write's) given back to the product writer as records."""
    recs = [record_of(ln) for ln in lines]
    undo = any(u for _r, u in recs)
    assert all(u == undo for _r, u in recs), "one write, one undo mark"
    return append_records()(board_path, [r for r, _u in recs], undo=undo)


def writes_of_the_examples() -> list[list[str]]:
    """Every write of `routes.*.lines` (one route, one write) and the board move's lines."""
    out = [r["lines"] for r in ROUTES.values() if r["lines"]]
    mv = EX["moves"]
    out.append(mv["source_history"])
    out.append(mv["project_move"]["target_after"][-1:])
    out.append([mv["task_move"]["record_line"]])
    return out


def mixed_board(tmp_path) -> Path:
    p = board_of(tmp_path, "mixed")
    put(p, lines_bytes(EX["reader_mixed"]["lines"]))
    return p


# the hostile inputs of compute_examples.py (`cases`), in its order; the counts are EX's
GOOD = EX["moves"]["source_history"][0]
assert len(GOOD) + 1 == HOSTILE["over_read_max"]["line_bytes"]
CASES = {
    "valid_legacy": GOOD.encode(),
    "blank": b"   ",
    "not_json": b"this is not json",
    "not_object": b'["t-api", "Doing"]',
    "wrong_shape_legacy": b'{"task": 7, "to": "Doing", "at": "2026-12-14T09:00:00"}',
    "non_utf8": b'{"task": "t-api", "from": null, "to": "Do\xffing", "at": "2026-12-14T09:00:00"}',
    "deep": b"[" * 100_000 + b"]" * 100_000,
    "long_line": ('{"task": "t-api", "from": null, "to": "' + "D" * 70_000
                  + '", "at": "2026-12-14T09:00:00"}').encode(),
    "unknown_kind": b'{"kind": "comment", "project": "p-acme", "at": "2026-12-18T10:30:00"}',
    "kind_bad_type": b'{"kind": "blocked", "task": "t-api", "project": "p-acme", "from": "no", '
                     b'"to": true, "at": "2026-12-18T10:30:00"}',
    "kind_aware_at": b'{"kind": "blocked", "task": "t-api", "project": "p-acme", "from": false, '
                     b'"to": true, "at": "2026-12-18T10:30:00+00:00"}',
    "kind_long_id": ('{"kind": "blocked", "task": "' + "t" * (C["id_max"] + 1)
                     + '", "project": "p-acme", "from": false, "to": true, '
                     '"at": "2026-12-18T10:30:00"}').encode(),
    "kind_markup_stage": ('{"kind": "stage_changed", "project": "p-acme", "stage": "s-qa", '
                          '"field": "name", "from": "QA", "to": "' + HOSTILE["markup_kept"]
                          + '", "at": "2026-12-18T10:30:00"}').encode(),
    "kind_undo_false": b'{"kind": "blocked", "task": "t-api", "project": "p-acme", '
                       b'"from": false, "to": true, "undo": false, "at": "2026-12-18T10:30:00"}',
    "kind_torn": b'{"kind": "blocked", "task": "t-api", "proj',
    "crlf_legacy": GOOD.encode() + b"\r",
    "kind_phase_without_undo": b'{"kind": "phase", "task": "t-api", "project": "p-acme", '
                               b'"from": "Done", "to": "Doing", "at": "2026-12-18T10:30:00"}',
    "kind_status_unknown": b'{"kind": "status", "project": "p-acme", "from": "on_track", '
                           b'"to": "terminado", "at": "2026-12-18T10:30:00"}',
    "kind_project_date_word": b'{"kind": "project_date", "project": "p-acme", "field": "due", '
                              b'"from": "2027-01-29", "to": "ma\\u00f1ana", '
                              b'"at": "2026-12-18T10:30:00"}',
    "kind_stage_extra_key": b'{"kind": "stage_added", "project": "p-acme", "stage": "s-x", '
                            b'"from": null, "to": {"name": "X", "start": null, "end": null, '
                            b'"state": "planned", "solo": false, "owner": "ana"}, '
                            b'"at": "2026-12-18T10:30:00"}',
}
assert list(CASES) == HOSTILE["order"]


def one_case(tmp_path, name: str) -> Path:
    p = board_of(tmp_path, f"one-{name}")
    put(p, CASES[name] + b"\n")
    return p


def counts(read, path, every_kind=False) -> list[int]:
    recs, skipped = read(path, every_kind=True) if every_kind else read(path)
    return [len(recs), skipped]


def best(fn, n: int = 3) -> float:
    """Best of `n` runs, in ms (`time.perf_counter`, as tests/test_added_list.py:633)."""
    out = []
    for _ in range(n):
        t0 = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t0)
    return min(out) * 1000


def week_shift(board) -> None:
    """`w` on API pagos with its chain (`routes.week_shift`'s mutation: both tasks 7 days)."""
    from taskboard.models import parse_iso
    for tid in ("t-api", "t-chk"):
        t = board.task_by_id(tid)
        t.start_date = (parse_iso(t.start_date) + timedelta(days=7)).isoformat()
        t.due_date = (parse_iso(t.due_date) + timedelta(days=7)).isoformat()


def keep_and_undo(board):
    """The keep of `routes.plan_keep` (its two stages, one task, no birth) written with
    `save_atomic`; returns the kept task and the undo's mutation as a callable."""
    from taskboard.models import Task
    init = board.project_by_id("p-init")
    added = [json.loads(ln) for ln in ROUTES["plan_keep"]["lines"]]
    assert [r["kind"] for r in added] == ["stage_added", "stage_added"]
    for r in added:
        init.stages.append({"id": r["stage"], **r["to"], "closed": None})
    gone = json.loads(ROUTES["plan_keep_undo"]["lines"][0])
    first = added[0]["to"]
    kt = Task("Entrevistas", gone["project"], gone["from"], start_date=first["start"],
              due_date=first["end"], stage=added[0]["stage"], id=gone["task"],
              created=EX["now"])
    board.tasks.append(kt)
    return kt


# =========================================================================== #
# HLR-5910 — the record format (the writer's half)
# =========================================================================== #
def test_tc_7100_kind_lines_start_with_kind_and_end_with_at(tmp_path, frozen):
    """TC-7100 (LLR-5910.1): every kind line of `routes.*.lines` and `moves.*`, given to the
    writer as its write's records, is written starting with `constants.kind_prefix`, parsing
    to one dict whose last key is `at`, followed by one newline — the file is exactly the
    lines, LF-terminated. A record handed over with its keys reversed (`at` first) is written
    the same. NC `at` first (`{"at": …, **record}`): RED."""
    write = append_records()
    p = board_of(tmp_path)
    expected = []
    for lines in writes_of_the_examples():
        replay(p, lines)
        expected += lines
    assert fx.hist_bytes(p) == lines_bytes(expected)
    kind = [ln for ln in expected if not ln.startswith('{"task"')]
    assert kind and all(ln.startswith(C["kind_prefix"]) for ln in kind)
    for ln in kind:
        rec = json.loads(ln)
        assert list(rec)[-1] == "at" and list(rec)[0] == "kind"
    q = board_of(tmp_path, "reversed")
    line = ROUTES["entry_followup"]["lines"][0]
    rec, _u = record_of(line)
    write(q, [dict(reversed(list(rec.items())))])
    assert fx.hist_bytes(q) == lines_bytes([line])


def test_tc_7101_each_kind_has_exactly_its_keys(tmp_path, frozen):
    """TC-7101 (LLR-5910.2): the keys of every kind line written from `routes` and `moves`
    equal `constants.kinds[kind]` in order (`undo` before `at` on an undo's record; `task` on
    a `board` record only for a task move); the kinds written are the 14 of
    `reader_shapes.kinds_seen`. NC `undo: false` on ordinary records: the keys differ: RED."""
    append_records()
    p = board_of(tmp_path)
    for lines in writes_of_the_examples():
        replay(p, lines)
    seen = set()
    for ln in fx.hist_lines(p):
        rec = json.loads(ln)
        if "kind" not in rec:
            assert list(rec) == C["legacy_keys"], ln
            continue
        kind = rec["kind"]
        seen.add(kind)
        want = list(_keys_of(kind, rec))
        assert list(rec) == want, ln
    assert sorted(seen) == EX["reader_shapes"]["kinds_seen"]
    assert len(seen) == len(C["kinds"]) == 14


def _keys_of(kind: str, rec: dict) -> list[str]:
    keys = list(C["kinds"][kind])
    if kind == "board" and "task" not in rec:
        keys.remove("task")
    if rec.get("undo") is True:
        keys.insert(len(keys) - 1, "undo")
    return keys


def test_tc_7101_undo_sits_before_at_only_on_an_undo(tmp_path, frozen):
    """TC-7101 (LLR-5910.2): `routes.due_undo`'s record written with the undo mark is its
    line (`undo: true` just before `at`); the same record without the mark carries no `undo`
    key at all. NC `undo: false` written on ordinary records: RED."""
    write = append_records()
    line = ROUTES["due_undo"]["lines"][0]
    rec, undo = record_of(line)
    assert undo is True
    p = board_of(tmp_path, "undo")
    write(p, [dict(rec)], undo=True)
    assert fx.hist_lines(p) == [line]
    q = board_of(tmp_path, "plain")
    write(q, [dict(rec)])
    (out,) = fx.hist_lines(q)
    assert "undo" not in json.loads(out)
    assert list(json.loads(out)) == C["kinds"]["date"]


def test_tc_7103_order_tasks_then_fields(tmp_path, frozen):
    """TC-7103 (LLR-5910.4): `w` on API pagos with its chain, as `history.changes` between
    the board's states: the records of `routes.week_shift` in its order — per task in board
    order, start then due — keys and their order included. NC fields before tasks (both
    starts, then both dues): RED."""
    snapshot = fx.need("taskboard.history", "snapshot")
    changes = fx.need("taskboard.history", "changes")
    board = fx.load_fixture(tmp_path)
    before = snapshot(board)
    week_shift(board)
    recs = changes(before, snapshot(board))
    want = [record_of(ln)[0] for ln in ROUTES["week_shift"]["lines"]]
    for r in want:
        r.pop("at")
    assert recs == want
    assert [list(r) for r in recs] == [list(r) for r in want]


def test_tc_7128_the_legacy_view_skips_the_undo(tmp_path):
    """TC-7128 (LLR-5916.2): over `reader_mixed.lines` (which holds `routes.phase_undo`'s
    `phase` kind line), `history.read(board_path)` returns `reader_mixed.legacy.records` —
    the birth and the `]` line only, 0 skipped. Base-visible: the shipped reader returns the
    undo's line as a phase move (`reader_mixed.shipped`): RED."""
    p = mixed_board(tmp_path)
    from taskboard import history
    recs, skipped = history.read(p)
    assert (recs, skipped) == (EX["reader_mixed"]["legacy"]["records"],
                               EX["reader_mixed"]["legacy"]["skipped"])
    assert not any(r.get("kind") == "phase" for r in recs)


# =========================================================================== #
# HLR-5918 — the writer
# =========================================================================== #
def test_at_5918_one_append_one_line_per_record(tmp_path, frozen, io_spy):
    """AT-5918 (HLR-5918): `w` on API pagos with its chain, written by `Board.save`, appends
    `routes.week_shift.lines` with one open and one write of the history file, every line
    ASCII and LF-terminated; a torn last line gets the newline guard
    (`writer.newline_guard.after_lines`); the `writer.ascii_only` values are one ASCII line
    each; two board objects on one file each log only their own change
    (`routes.two_writers`)."""
    append_records()
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    io_spy.watch(hp)
    week_shift(board)
    board.save()
    assert io_spy.opens(hp) == 1 and io_spy.writes(hp) == 1, io_spy.events
    assert fx.hist_bytes(board.path) == lines_bytes(ROUTES["week_shift"]["lines"])
    g = EX["writer"]["newline_guard"]
    q = board_of(tmp_path, "guard")
    put(q, g["before"].encode("ascii"))
    replay(q, g["after_lines"][1:])
    assert fx.hist_bytes(q).decode("ascii").splitlines() == g["after_lines"]
    for name, case in EX["writer"]["ascii_only"].items():
        r = board_of(tmp_path, f"ascii-{name}")
        replay(r, [case["line"]])
        data = fx.hist_bytes(r)
        assert data == case["line"].encode("ascii") + b"\n" and data.isascii()
        assert len(data.decode("ascii").splitlines()) == case["splitlines"]
    from taskboard.models import Board
    two = fx.build_fixture(tmp_path / "two" / "board.json")
    a, b = Board.load(two), Board.load(two)
    a.task_by_id("t-api").due_date = json.loads(ROUTES["two_writers"]["process_a"][0])["to"]
    a.save()
    b.task_by_id("t-chk").blocked = True
    b.save()
    assert fx.hist_lines(two) == ROUTES["two_writers"]["lines"]


def test_tc_7136_one_open_one_write_week_shift(tmp_path, frozen, io_spy):
    """TC-7136 (LLR-5918.1): `routes.week_shift`'s 4 records through `Board.save`: 1 open and
    1 write call on the history file, the 4 lines. NC one `history.append` per record: 4
    opens: RED."""
    append_records()
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    io_spy.watch(hp)
    week_shift(board)
    board.save()
    assert io_spy.opens(hp) == 1, io_spy.events
    assert io_spy.writes(hp) == 1, io_spy.events
    assert fx.hist_lines(board.path) == ROUTES["week_shift"]["lines"]


def test_tc_7136_one_open_one_write_keep_undo(tmp_path, frozen, io_spy):
    """TC-7136 (LLR-5918.1): the keep's undo (`routes.plan_keep_undo`: the queued deletion and
    the two stages removed, 3 records, `log_next(…, undo=True)` then the write): 1 open and 1
    write. NC one open per record: 3 opens: RED."""
    from taskboard import history
    deleted = fx.need("taskboard.history", "deleted")
    board = fx.load_fixture(tmp_path)
    assert hasattr(board, "log_next"), "Board.log_next does not exist"
    kt = keep_and_undo(board)
    board.save_atomic()
    assert fx.hist_lines(board.path) == ROUTES["plan_keep"]["lines"]
    hp = fx.hist_path(board.path)
    io_spy.watch(hp)
    board.project_by_id("p-init").stages[:] = []
    board.tasks.remove(kt)
    board.log_next([deleted(kt)], undo=True)
    board.save()
    assert io_spy.opens(hp) == 1 and io_spy.writes(hp) == 1, io_spy.events
    assert fx.hist_lines(board.path)[2:] == ROUTES["plan_keep_undo"]["lines"]
    assert history.HISTORY_ERROR is None


_CHILD = r'''
import sys
root, path, who, at, n = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
sys.path.insert(0, root)
import taskboard
from pathlib import Path
assert Path(taskboard.__file__).resolve().is_relative_to(Path(root).resolve()), taskboard.__file__
from taskboard import history
for i in range(n):
    rec = {"kind": "blocked", "task": f"t-{who}{i:03d}", "project": "p-acme",
           "from": False, "to": True, "at": at}
    history.append_records(path, [rec])
'''


def test_tc_7136_two_processes_append_to_one_file(tmp_path):
    """TC-7136 (LLR-5918.1, E3-R1-9): two processes of this interpreter (`sys.executable -I`,
    the tree under test first on `sys.path`) each append `writer.two_processes.appends_each`
    one-record writes through the product writer to one board's history; both exit 0
    (`exit_codes`); the every-kind view then reads `records` records, `skipped` skipped, every
    task once. Runs on windows-latest and Linux (e3-corrections addendum 2: not loosened).
    NC a write per line split in two (`write(lead)` then `write(data)`): lines merge, skipped
    > 0: RED."""
    append_records()
    read = reader()
    tp = EX["writer"]["two_processes"]
    p = board_of(tmp_path, "procs")
    root = str(Path(__file__).resolve().parents[1])
    procs = [subprocess.Popen([sys.executable, "-I", "-c", _CHILD, root, str(p), who, EX["now"],
                               str(tp["appends_each"])],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
             for who in ("a", "b")][:tp["processes"]]
    codes, errs = [], []
    for proc in procs:
        out, err = proc.communicate(timeout=300)
        codes.append(proc.returncode)
        errs.append(err.decode(errors="replace")[-2000:])
    assert codes == tp["exit_codes"], errs
    recs, skipped = read(p, every_kind=True)
    assert (len(recs), skipped) == (tp["records"], tp["skipped"])
    tasks = sorted(r["task"] for r in recs)
    assert len(set(tasks)) == tp["records"]


def test_tc_7136_windows_lock_protocol_retries_flushes_and_unlocks(tmp_path, monkeypatch):
    """TC-7136 (LLR-5918.1, R-CI-B9-1, CI run 50834369625): on Windows, `append_records`
    serializes concurrent appends by locking 1 byte at `_LOCK_OFFSET` on the already-open
    handle (`LK_NBLCK` with bounded retry), flushing to disk before unlocking, and always
    releasing (`LK_UNLCK`) in `finally` (including cap refusals); lock exhaustion fails loud
    via `note_failure` and returns 0 without raising. Runs on Linux and Windows through
    `history._LOCKER`."""
    from taskboard import history
    events: list[tuple] = []
    size_at_unlock: list[int] = []
    fail_first = [2]

    class _FakeMsvcrt:
        LK_NBLCK = 2
        LK_UNLCK = 0

        @staticmethod
        def locking(fd, mode, nbytes):
            pos = os.lseek(fd, 0, os.SEEK_CUR)
            events.append((mode, pos, nbytes))
            if mode == _FakeMsvcrt.LK_UNLCK:
                size_at_unlock.append(os.fstat(fd).st_size)
            if mode == _FakeMsvcrt.LK_NBLCK and fail_first[0] > 0:
                fail_first[0] -= 1
                raise PermissionError("busy")

    p = board_of(tmp_path, "winlock")
    monkeypatch.setattr(history, "_LOCKER", _FakeMsvcrt)
    monkeypatch.setattr(history.time, "sleep", lambda _s: None)
    rec = {"kind": "blocked", "task": "t-w1", "project": "p-acme",
           "from": False, "to": True, "at": EX["now"]}
    assert history.append_records(p, [rec]) == 1
    assert history.HISTORY_ERROR is None
    off = history._LOCK_OFFSET
    # Two retries + one acquire + one unlock, all at _LOCK_OFFSET (1 byte)
    assert events == [(2, off, 1), (2, off, 1), (2, off, 1), (0, off, 1)]
    # Bytes were flushed before unlock, and seeking to _LOCK_OFFSET never extended the file
    raw = fx.hist_bytes(p)
    assert size_at_unlock == [len(raw)] and fx.hist_path(p).stat().st_size == len(raw)
    recs, skipped = reader()(p, every_kind=True)
    assert (len(recs), skipped) == (1, 0) and recs[0]["task"] == "t-w1"

    # Cap refusal still releases the lock in finally
    events.clear()
    history.STOPPED[str(fx.hist_path(p))] = 0
    assert history.append_records(p, [rec]) == 0
    assert events == [(2, off, 1), (0, off, 1)]
    history.STOPPED.clear()

    # Exhausted lock timeout: notes failure, returns 0, never raises, writes nothing
    class _AlwaysBusy:
        LK_NBLCK = 2
        LK_UNLCK = 0

        @staticmethod
        def locking(fd, mode, nbytes):
            raise PermissionError("locked forever")

    t_calls = [0.0]

    def _tick():
        t_calls[0] += 3.0
        return t_calls[0]

    monkeypatch.setattr(history, "_LOCKER", _AlwaysBusy)
    monkeypatch.setattr(history.time, "monotonic", _tick)
    before = fx.hist_bytes(p)
    assert history.append_records(p, [rec]) == 0
    assert history.HISTORY_ERROR and "PermissionError" in history.HISTORY_ERROR
    assert fx.hist_bytes(p) == before


def test_tc_7137_at_most_one_byte_read(tmp_path, frozen, io_spy):
    """TC-7137 (LLR-5918.2): during the three writes of TC-7136 (the week shift, the keep, the
    keep's undo) on a history file already holding `reader_mixed.lines`, the writer reads at
    most 1 byte of it per write. NC read the file to check its last line: bytes read = the
    file's size: RED."""
    deleted = fx.need("taskboard.history", "deleted")
    board = fx.load_fixture(tmp_path)
    hp = put(board.path, lines_bytes(EX["reader_mixed"]["lines"]))
    io_spy.watch(hp)
    week_shift(board)
    board.save()
    assert io_spy.bytes_read(hp) <= 1, io_spy.events
    io_spy.reset()
    kt = keep_and_undo(board)
    board.save_atomic()
    assert io_spy.bytes_read(hp) <= 1, io_spy.events
    io_spy.reset()
    board.project_by_id("p-init").stages[:] = []
    board.tasks.remove(kt)
    board.log_next([deleted(kt)], undo=True)
    board.save()
    assert io_spy.bytes_read(hp) <= 1, io_spy.events
    assert len(fx.hist_lines(board.path)) == (len(EX["reader_mixed"]["lines"])
                                              + len(ROUTES["week_shift"]["lines"])
                                              + len(ROUTES["plan_keep"]["lines"])
                                              + len(ROUTES["plan_keep_undo"]["lines"]))


def test_tc_7137_read_never_called_while_writing(tmp_path, frozen, monkeypatch):
    """TC-7137 (LLR-5918.2): `history.read` is never called by the writes of the week shift
    and the keep. NC check the last line through the reader: 1 call per write: RED."""
    from taskboard import history
    append_records()
    calls = []
    real = history.read

    def counting(*a, **k):
        calls.append(a)
        return real(*a, **k)

    monkeypatch.setattr(history, "read", counting)
    board = fx.load_fixture(tmp_path)
    put(board.path, lines_bytes(EX["reader_mixed"]["lines"]))
    week_shift(board)
    board.save()
    keep_and_undo(board)
    board.save_atomic()
    assert calls == []
    assert fx.hist_lines(board.path)[-2:] == ROUTES["plan_keep"]["lines"]


def test_tc_7138_the_newline_guard(tmp_path, frozen):
    """TC-7138 (LLR-5918.3): after the torn line `writer.newline_guard.before` (no newline),
    one record appended: the file reads `newline_guard.after_lines` — the torn line kept, the
    record whole on its own line. NC no guard: `nc_without_guard_lines`: RED."""
    append_records()
    g = EX["writer"]["newline_guard"]
    p = board_of(tmp_path)
    put(p, g["before"].encode("ascii"))
    replay(p, g["after_lines"][1:])
    assert fx.hist_bytes(p).decode("ascii").splitlines() == g["after_lines"]
    assert fx.hist_bytes(p).decode("ascii").splitlines() != g["nc_without_guard_lines"]


def _ascii_case(tmp_path, name: str, pick):
    case = EX["writer"]["ascii_only"][name]
    p = board_of(tmp_path, name)
    replay(p, [case["line"]])
    data = fx.hist_bytes(p)
    assert data == case["line"].encode("ascii") + b"\n"
    assert data.isascii() is case["ascii"]
    assert len(data.decode("ascii").splitlines()) == case["splitlines"]
    return pick(json.loads(data.decode("ascii")))


def test_tc_7139_a_surrogate_id_is_one_ascii_line(tmp_path, frozen):
    """TC-7139 (LLR-5918.4): a `date` record of the task id `t\\ud800` (a lone surrogate) is
    written as `writer.ascii_only.task_id_surrogate.line`: ASCII, one line under
    `str.splitlines`, the id read back equal. NC `ensure_ascii=False`: `UnicodeEncodeError`,
    the write's records lost: RED."""
    append_records()
    case = EX["writer"]["ascii_only"]["task_id_surrogate"]
    got = _ascii_case(tmp_path, "task_id_surrogate", lambda r: r["task"])
    assert (got == json.loads(case["line"])["task"]) is case["reads_back_equal"]
    assert got == "t\ud800"


def test_tc_7139_a_line_separator_in_a_phase_is_one_line(tmp_path, frozen):
    """TC-7139 (LLR-5918.4): a phase move from the phase `En\\u2028curso` (a legacy line) is
    written as `writer.ascii_only.phase_breaker.line`: ASCII, one line under
    `str.splitlines`, the phase back. NC `ensure_ascii=False`: the line splits in two
    (`nc_ensure_ascii_false_splitlines` 2): RED."""
    append_records()
    case = EX["writer"]["ascii_only"]["phase_breaker"]
    got = _ascii_case(tmp_path, "phase_breaker", lambda r: r["from"])
    assert (got == json.loads(case["line"])["from"]) is case["reads_back_equal"]
    assert case["nc_ensure_ascii_false_splitlines"] > 1


def test_tc_7139_history_append_writes_ascii_and_never_raises(tmp_path):
    """TC-7139 (LLR-5918.4): the kept `history.append(board_path, record, at)` with a lone
    surrogate in the task id writes `writer.append_wrapper.line` (ASCII, LF) and returns its
    record. Base-visible: the shipped one raises `writer.append_wrapper.shipped_raises`
    (`UnicodeEncodeError`) out of its caller: RED."""
    from taskboard import history
    w = EX["writer"]["append_wrapper"]
    line = w["line"]
    rec = json.loads(line)
    at = rec.pop("at")
    p = board_of(tmp_path)
    out = history.append(p, dict(rec), at=fx.NOW)
    assert out == json.loads(line)
    assert fx.hist_bytes(p) == line.encode("ascii") + b"\n"
    assert at == fx.EX["now"]


def test_tc_7139_every_line_is_ascii(tmp_path, frozen):
    """TC-7139 (LLR-5918.4): every line of `routes` and `moves` written by the product writer
    is ASCII and ends in one LF byte (no CR). NC `ensure_ascii=False`: the `·` of a board name
    written raw: RED."""
    append_records()
    p = board_of(tmp_path)
    expected = []
    for lines in writes_of_the_examples():
        replay(p, lines)
        expected += lines
    data = fx.hist_bytes(p)
    assert data.isascii() and b"\r" not in data
    assert data.split(b"\n")[:-1] == [ln.encode("ascii") for ln in expected]
    assert data.endswith(b"\n")


def test_tc_7140_a_board_name_cut_to_200(tmp_path, frozen):
    """TC-7140 (LLR-5918.5): a `board` record whose target name is
    `writer.board_name_cut.typed_len` characters is written with a `to` of `to_len` (200,
    `constants.text_max`) characters, a line of `line_bytes` bytes. NC no cut: a 10 KB line:
    RED."""
    write = append_records()
    cut = EX["writer"]["board_name_cut"]
    mv = EX["moves"]["project_move"]
    p = board_of(tmp_path)
    name = "x" * cut["typed_len"]
    write(p, [{"kind": "board", "project": mv["project"], "from": mv["names"][0], "to": name}])
    (line,) = fx.hist_lines(p)
    rec = json.loads(line)
    assert len(rec["to"]) == cut["to_len"] == C["text_max"]
    assert rec["to"] == name[:C["text_max"]]
    assert len(line.encode("ascii")) == cut["line_bytes"]


def test_tc_7141_one_clock_read_per_write(tmp_path, frozen):
    """TC-7141 (LLR-5918.6): under a log clock that moves one second per read, the 4 records
    of `routes.week_shift` written by one `Board.save` share one `at` (`now`): the lines are
    the route's. NC one clock read per record: 4 distinct `at`: RED."""
    append_records()
    board = fx.load_fixture(tmp_path)
    frozen.tick = True
    week_shift(board)
    board.save()
    lines = fx.hist_lines(board.path)
    assert len({json.loads(ln)["at"] for ln in lines}) == 1
    assert lines == ROUTES["week_shift"]["lines"]


# =========================================================================== #
# HLR-5919 — the file's bound
# =========================================================================== #
def _edge_file(path: Path, size: int) -> None:
    """A sparse file of `size` bytes whose last byte is a newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.truncate(size - 1)
        f.seek(size - 1)
        f.write(b"\n")


def _one() -> tuple[str, dict]:
    """The one record of the cap's cases (`routes.when_strip`'s line, `one_record_bytes`)."""
    line = ROUTES["when_strip"]["lines"][0]
    assert len(line) + 1 == CAP["one_record_bytes"]
    return line, record_of(line)[0]


def _failures() -> tuple:
    from taskboard import history
    return (fx.need("taskboard.history", "FAILURES"), history.HISTORY_ERROR,
            fx.need("taskboard.history", "LAST_FAILURE"))


_FULL_MSG = json.loads(
    (Path(__file__).resolve().parents[1] / ".dev-flow" / "2026-12-21-batch-01"
     / "inc10A" / "examples" / "examples.json").read_text(encoding="utf-8")
)["full_message"]["new"]


def test_at_5919_the_32_mib_bound(tmp_path, frozen):
    """AT-5919 (HLR-5919): a record that fits at `writer.cap.fits_at` brings the file to
    exactly `constants.cap_bytes`; one more is refused with `constants.full_message`, the
    size kept, counted; the log stays stopped for a smaller batch; a renamed log starts
    again; the bound (`bound.years_to_cap` at `records_per_working_day`) holds on the
    product's own bytes for the routes' lines (`bound.avg_line_bytes`)."""
    write = append_records()
    from taskboard import history
    p = board_of(tmp_path, "cap")
    hp = fx.hist_path(p)
    line, rec = _one()
    _edge_file(hp, CAP["fits_at"])
    assert write(p, [dict(rec)]) == 1
    assert hp.stat().st_size == CAP["size_after_fit"] == C["cap_bytes"]
    n0 = _failures()[0]
    assert write(p, [dict(rec)]) == 0
    assert hp.stat().st_size == CAP["size_after_refusal"]
    assert history.FAILURES - n0 == CAP["refusal_counted"]
    assert history.LAST_FAILURE == _FULL_MSG
    hp.unlink()
    st = CAP["stop"]
    _edge_file(hp, st["size_before"])
    assert write(p, [dict(rec), dict(rec)]) == 0
    assert write(p, [dict(rec)]) == 0
    assert hp.stat().st_size == st["size_after"]
    hp.rename(hp.with_name("history-old.jsonl"))
    assert write(p, [dict(rec)]) == 1
    assert len(hp.read_bytes().splitlines()) == st["after_rename_lines"]
    hp.with_name("history-old.jsonl").unlink()
    b = EX["bound"]
    q = board_of(tmp_path, "bound")
    for lines in [r["lines"] for r in ROUTES.values() if r["lines"]]:
        replay(q, lines)
    data = fx.hist_bytes(q)
    n = data.count(b"\n")
    assert n == b["sample_lines"]
    assert round(len(data) / n, 1) == b["avg_line_bytes"]
    per_year = b["avg_line_bytes"] * b["records_per_working_day"] * b["working_days_per_year"]
    assert round(C["cap_bytes"] / per_year, 1) == b["years_to_cap"]


def test_tc_7143_the_last_record_that_fits(tmp_path, frozen):
    """TC-7143 (LLR-5919.1): a 142-byte record (`one_record_bytes`) appended to a file of
    `writer.cap.fits_at` bytes is written (`fits`), the file reaching `size_after_fit`
    (33,554,432). NC `>=` for `>`: the fitting append refused: RED."""
    write = append_records()
    p = board_of(tmp_path)
    hp = fx.hist_path(p)
    line, rec = _one()
    _edge_file(hp, CAP["fits_at"])
    assert (write(p, [dict(rec)]) == 1) is CAP["fits"]
    assert hp.stat().st_size == CAP["size_after_fit"]
    assert hp.read_bytes()[-len(line) - 1:] == line.encode("ascii") + b"\n"


def test_tc_7143_the_full_message_counted(tmp_path, frozen):
    """TC-7143 (LLR-5919.1): at the cap, one more record is refused: nothing written (the size
    stays `size_after_refusal`), the failure count up by `refusal_counted`, both failure texts
    `writer.cap.one_more` (= `constants.full_message`, `error_after_refusal`). NC the refusal
    not counted: no notice ever says the log stopped: RED."""
    write = append_records()
    from taskboard import history
    p = board_of(tmp_path)
    hp = fx.hist_path(p)
    _line, rec = _one()
    _edge_file(hp, CAP["size_after_fit"])
    n0 = _failures()[0]
    assert write(p, [dict(rec)]) == 0
    assert hp.stat().st_size == CAP["size_after_refusal"]
    assert history.FAILURES - n0 == CAP["refusal_counted"]
    assert history.HISTORY_ERROR == _FULL_MSG
    assert history.LAST_FAILURE == _FULL_MSG


def test_tc_7143_the_log_stops_after_a_refusal(tmp_path, frozen):
    """TC-7143 (LLR-5919.1): at `writer.cap.stop.size_before`, a 2-record batch
    (`batch_bytes`) is refused; then a 1-record batch that fits by size
    (`smaller_fits_by_size`) is refused too, and ten more: `refusals_counted` (12) counted,
    the size `size_after` (= `size_before`), `last_failure` the full message. NC no stop:
    the smaller batch lands after a refused one, a silent gap: RED."""
    write = append_records()
    from taskboard import history
    st = CAP["stop"]
    p = board_of(tmp_path)
    hp = fx.hist_path(p)
    line, rec = _one()
    _edge_file(hp, st["size_before"])
    assert len(lines_bytes([line, line])) == st["batch_bytes"]
    assert (st["size_before"] + st["smaller_bytes"] <= C["cap_bytes"]) is \
        st["smaller_fits_by_size"]
    n0 = _failures()[0]
    assert write(p, [dict(rec), dict(rec)]) == 0
    assert history.LAST_FAILURE == _FULL_MSG
    assert write(p, [dict(rec)]) == 0
    assert history.LAST_FAILURE == _FULL_MSG
    for _ in range(10):
        assert write(p, [dict(rec)]) == 0
    assert history.FAILURES - n0 == st["refusals_counted"]
    assert hp.stat().st_size == st["size_after"] == st["size_before"]
    assert history.LAST_FAILURE == _FULL_MSG


def test_tc_7143_a_renamed_log_starts_again(tmp_path, frozen):
    """TC-7143 (LLR-5919.1): after the stop, the owner renames the file (the full message's
    advice): the next append writes `writer.cap.stop.after_rename_lines` (1) line,
    `HISTORY_ERROR` reads `error_after_success` (null) and `LAST_FAILURE` keeps
    `last_failure_after_success` (the full message). NC a success clears the last failure:
    RED."""
    write = append_records()
    from taskboard import history
    st = CAP["stop"]
    p = board_of(tmp_path)
    hp = fx.hist_path(p)
    line, rec = _one()
    _edge_file(hp, st["size_before"])
    assert write(p, [dict(rec), dict(rec)]) == 0
    assert write(p, [dict(rec)]) == 0
    old = hp.with_name("history-old.jsonl")
    hp.rename(old)
    try:
        assert write(p, [dict(rec)]) == 1
        assert len(hp.read_bytes().splitlines()) == st["after_rename_lines"]
        assert fx.hist_lines(p) == [line]
        assert history.HISTORY_ERROR == st["error_after_success"]
        assert history.LAST_FAILURE == _FULL_MSG
    finally:
        old.unlink()


def test_tc_7144_never_rotated_or_cut(tmp_path, frozen):
    """TC-7144 (LLR-5919.2): a board whose history is at the cap; a refused write and 10 more
    board writes (each a change): every board write succeeds, the history file keeps its size
    and its first and last 4,096 bytes, and the folder holds no new file. NC rotate at the cap
    to `history-<date>.jsonl`: a second file: RED."""
    append_records()
    from taskboard.models import Board
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    _edge_file(hp, C["cap_bytes"])
    with open(hp, "r+b") as f:
        f.write(b'{"task": "t-api", "from": "Backlog", "to": "Doing", "at": "2026-12-14T09:00:00"}\n')
    size = hp.stat().st_size
    with open(hp, "rb") as f:
        head = f.read(4096)
        f.seek(-4096, 2)
        tail = f.read(4096)
    folder = sorted(x.name for x in board.path.parent.iterdir())
    for _ in range(11):
        t = board.task_by_id("t-api")
        t.blocked = not t.blocked
        board.save()
        assert Board.load(board.path).task_by_id("t-api").blocked is t.blocked
    assert hp.stat().st_size == size
    with open(hp, "rb") as f:
        assert f.read(4096) == head
        f.seek(-4096, 2)
        assert f.read(4096) == tail
    assert sorted(x.name for x in board.path.parent.iterdir()) == folder
    from taskboard import history
    assert history.LAST_FAILURE == _FULL_MSG
    hp.unlink()


# =========================================================================== #
# HLR-5920 — the reader never fails
# =========================================================================== #
def test_at_5920_a_damaged_history_reads_to_the_end(tmp_path):
    """AT-5920 (HLR-5920): the file holding every hostile line of `reader_hostile.order`
    reads to its end in both views: `reader_hostile.all.legacy` and `.every_kind`
    ([records, skipped]). Base-visible: the shipped reader raises
    `reader_hostile.all.shipped.raises` (`UnicodeDecodeError`): RED."""
    from taskboard import history
    p = board_of(tmp_path, "all")
    put(p, b"\n".join(CASES[k] for k in HOSTILE["order"]) + b"\n")
    assert counts(history.read, p) == HOSTILE["all"]["legacy"]
    read = reader()
    assert counts(read, p, every_kind=True) == HOSTILE["all"]["every_kind"]


def test_tc_7145_missing_legacy_view(tmp_path):
    """TC-7145 (LLR-5920.1): a missing history file, no option: `reader_hostile.missing.
    proposed` (no record, 0 skipped). NC count a missing file as one skipped: RED."""
    read = reader()
    assert list(read(board_of(tmp_path))) == HOSTILE["missing"]["proposed"]


def test_tc_7145_missing_every_kind(tmp_path):
    """TC-7145 (LLR-5920.1): a missing history file, `every_kind=True`:
    `reader_hostile.missing.proposed`. NC count it as skipped: RED."""
    read = reader()
    assert list(read(board_of(tmp_path), every_kind=True)) == HOSTILE["missing"]["proposed"]


def test_tc_7146_a_directory_at_the_path(tmp_path):
    """TC-7146 (LLR-5920.2): a directory at the history path: both views return
    `reader_hostile.directory_at_path.proposed` (no record, 1 skipped). Base-visible: the
    shipped reader raises `directory_at_path.shipped.raises`: RED."""
    from taskboard import history
    p = board_of(tmp_path)
    fx.hist_path(p).mkdir(parents=True)
    assert list(history.read(p)) == HOSTILE["directory_at_path"]["proposed"]
    read = reader()
    assert list(read(p, every_kind=True)) == HOSTILE["directory_at_path"]["proposed"]


def test_tc_7147_a_non_utf8_line(tmp_path):
    """TC-7147 (LLR-5920.3): a line holding a non-UTF-8 byte: `reader_hostile.per_line.
    non_utf8` in both views ([0, 1]). Base-visible: the shipped text-mode read raises
    `UnicodeDecodeError` (`…shipped.raises`): RED."""
    from taskboard import history
    p = one_case(tmp_path, "non_utf8")
    assert counts(history.read, p) == PER["non_utf8"]["legacy"]
    read = reader()
    assert counts(read, p, every_kind=True) == PER["non_utf8"]["every_kind"]


def test_tc_7147_the_lines_after_it_are_read(tmp_path):
    """TC-7147 (LLR-5920.3): in the all-lines file (`reader_hostile.all`) the non-UTF-8 line
    is skipped and the valid lines after it are read: the legacy view returns the valid
    legacy line and the CRLF one, the every-kind view adds the markup stage and the stage
    with an extra key (`all.legacy`, `all.every_kind`). NC stop at the bad byte: RED."""
    read = reader()
    p = board_of(tmp_path, "all")
    put(p, b"\n".join(CASES[k] for k in HOSTILE["order"]) + b"\n")
    recs, skipped = read(p)
    assert [len(recs), skipped] == HOSTILE["all"]["legacy"]
    assert HOSTILE["order"].index("crlf_legacy") > HOSTILE["order"].index("non_utf8")
    recs_all, skipped_all = read(p, every_kind=True)
    assert [len(recs_all), skipped_all] == HOSTILE["all"]["every_kind"]
    kinds = [r["kind"] for r in recs_all]
    assert "stage_added" in kinds and "stage_changed" in kinds


def test_tc_7148_a_line_over_64_kib(tmp_path):
    """TC-7148 (LLR-5920.4): a line longer than `constants.line_max` (70,000 characters):
    skipped and counted, `reader_hostile.per_line.long_line` ([0, 1]). Base-visible: the
    shipped reader returns it (`…shipped.records` 1): RED."""
    from taskboard import history
    assert len(CASES["long_line"]) > C["line_max"]
    p = one_case(tmp_path, "long_line")
    assert counts(history.read, p) == PER["long_line"]["legacy"]
    read = reader()
    assert counts(read, p, every_kind=True) == PER["long_line"]["every_kind"]


def test_tc_7149_not_json(tmp_path):
    """TC-7149 (LLR-5920.5): a line that is not JSON: `reader_hostile.per_line.not_json`
    ([0, 1]) in both views. NC parse errors raised: RED."""
    read = reader()
    p = one_case(tmp_path, "not_json")
    assert counts(read, p) == PER["not_json"]["legacy"]
    assert counts(read, p, every_kind=True) == PER["not_json"]["every_kind"]


def test_tc_7149_too_deep(tmp_path):
    """TC-7149 (LLR-5920.5): a line nesting 100,000 arrays: skipped and counted,
    `reader_hostile.per_line.deep` ([0, 1]) in both views. Base-visible: the shipped reader
    raises `RecursionError` (`…shipped.raises`): RED."""
    from taskboard import history
    p = one_case(tmp_path, "deep")
    assert counts(history.read, p) == PER["deep"]["legacy"]
    read = reader()
    assert counts(read, p, every_kind=True) == PER["deep"]["every_kind"]


def _on_a_fixed_stack(fn, *args, **kw):
    """`fn(*args, **kw)` in a thread with a 4 MiB stack, its exception re-raised here. How deep
    the parser goes depends on the stack (3.14 counts stack bytes: the 8 MiB main thread lets
    ~65,000 levels through; 3.12 stops at a fixed C depth), so the line below is "deeper than
    the parser allows" on every interpreter only on a stack the test fixes."""
    import threading
    out: dict = {}

    def run():
        try:
            out["value"] = fn(*args, **kw)
        except BaseException as exc:        # handed back to the test's own thread
            out["error"] = exc
    old = threading.stack_size(4 << 20)
    try:
        t = threading.Thread(target=run)
        t.start()
    finally:
        threading.stack_size(old)
    t.join()
    if "error" in out:
        raise out["error"]
    return out["value"]


def test_tc_7149_too_deep_under_the_line_bound(tmp_path):
    """TC-7149 (LLR-5920.5; R-E4-B9-11): the `deep` fixture is over `constants.line_max`, so
    the line bound skips it before the parser runs; this line is `line_max` bytes of `[` —
    the deepest the bound lets through — and the parser raises `RecursionError` on it (checked
    first). Between two valid legacy lines, each view reads the valid lines and skips the deep
    one: the per-line counts summed (`per_line.valid_legacy` twice, `per_line.deep`).
    NC RecursionError not caught on the line: the reader's own guard returns `[0, 1]` for the
    whole file: RED; neither guard: `RecursionError` raised: RED."""
    read = reader()
    deep = b"[" * C["line_max"]
    assert len(deep) <= C["line_max"]            # through the line bound to `json.loads`
    with pytest.raises(RecursionError):
        _on_a_fixed_stack(json.loads, deep.decode("ascii"))
    p = board_of(tmp_path, "deep-under-the-bound")
    put(p, b"\n".join((CASES["valid_legacy"], deep, CASES["valid_legacy"])) + b"\n")
    for view, kw in (("legacy", {}), ("every_kind", {"every_kind": True})):
        want = [a + b + c for a, b, c in zip(PER["valid_legacy"][view], PER["deep"][view],
                                              PER["valid_legacy"][view])]
        assert _on_a_fixed_stack(counts, read, p, **kw) == want, view


def test_tc_7149_not_an_object(tmp_path):
    """TC-7149 (LLR-5920.5): a JSON array line: `reader_hostile.per_line.not_object` ([0, 1])
    in both views. NC return it: RED."""
    read = reader()
    p = one_case(tmp_path, "not_object")
    assert counts(read, p) == PER["not_object"]["legacy"]
    assert counts(read, p, every_kind=True) == PER["not_object"]["every_kind"]


def test_tc_7150_over_64_mib(tmp_path):
    """TC-7150 (LLR-5920.6): a file of `reader_hostile.over_read_max.lines_in_file` valid
    lines of `line_bytes` (`file_bytes`, past `constants.read_max`): the whole lines within the
    first 64 MiB are read — `records` (= `whole_lines_in_read_max`) — and the rest is one
    skipped line (`skipped` 1). NC read the file whole: every line, 0 skipped: RED."""
    read = reader()
    big = HOSTILE["over_read_max"]
    p = board_of(tmp_path, "big")
    unit = (GOOD + "\n").encode("ascii")
    assert len(unit) == big["line_bytes"]
    hp = fx.hist_path(p)
    with open(hp, "wb") as f:
        f.write(unit * big["lines_in_file"])
    try:
        assert hp.stat().st_size == big["file_bytes"] > C["read_max"]
        recs, skipped = read(p, every_kind=True)
        assert (len(recs), skipped) == (big["records"], big["skipped"])
        del recs
        recs, skipped = read(p)
        assert (len(recs), skipped) == (big["records"], big["skipped"])
        assert big["records"] == big["whole_lines_in_read_max"]
    finally:
        hp.unlink()


def test_tc_7151_blank_not_counted(tmp_path):
    """TC-7151 (LLR-5920.7): a blank line: `reader_hostile.per_line.blank` ([0, 0]) in both
    views. NC count blank lines: [0, 1]: RED."""
    read = reader()
    p = one_case(tmp_path, "blank")
    assert counts(read, p) == PER["blank"]["legacy"]
    assert counts(read, p, every_kind=True) == PER["blank"]["every_kind"]


def test_tc_7151_crlf_read(tmp_path):
    """TC-7151 (LLR-5920.7): a legacy line ending in CRLF reads: `reader_hostile.per_line.
    crlf_legacy` ([1, 0]) in both views. NC the CR kept in the parsed text: RED."""
    read = reader()
    p = one_case(tmp_path, "crlf_legacy")
    assert counts(read, p) == PER["crlf_legacy"]["legacy"]
    assert counts(read, p, every_kind=True) == PER["crlf_legacy"]["every_kind"]


# =========================================================================== #
# HLR-5921 — the existing readers keep seeing today's records
# =========================================================================== #
def test_tc_7152_the_legacy_view_of_the_mixed_file(tmp_path):
    """TC-7152 (LLR-5921.1): `history.read(board_path)` over the 17 lines of
    `reader_mixed.lines` returns `reader_mixed.legacy.records` as parsed, in file order (2
    records, `legacy.skipped` 0). Base-visible: the shipped reader returns 4 kind lines as
    phase moves (`reader_mixed.shipped`): RED."""
    from taskboard import history
    p = mixed_board(tmp_path)
    recs, skipped = history.read(p)
    assert recs == EX["reader_mixed"]["legacy"]["records"]
    assert [list(r) for r in recs] == [list(r) for r in EX["reader_mixed"]["legacy"]["records"]]
    assert skipped == EX["reader_mixed"]["legacy"]["skipped"]
    assert len(EX["reader_mixed"]["lines"]) == 17


def _legacy_passes_over(tmp_path, name):
    from taskboard import history
    p = one_case(tmp_path, name)
    assert CASES[name].startswith(C["kind_prefix"].encode())
    assert counts(history.read, p) == PER[name]["legacy"]


def test_tc_7153_unknown_kind_passed_over(tmp_path):
    """TC-7153 (LLR-5921.2): a line beginning `{"kind":` of an unknown kind is passed over,
    uncounted, with no option: `reader_hostile.per_line.unknown_kind.legacy` ([0, 0]).
    Base-visible: the shipped reader counts it skipped (`…shipped.skipped` 1): RED."""
    _legacy_passes_over(tmp_path, "unknown_kind")


def test_tc_7153_bad_type_passed_over(tmp_path):
    """TC-7153 (LLR-5921.2): a kind line with a bad value type, no option:
    `reader_hostile.per_line.kind_bad_type.legacy` ([0, 0]). Base-visible: counted skipped by
    the shipped reader: RED."""
    _legacy_passes_over(tmp_path, "kind_bad_type")


def test_tc_7153_torn_kind_line_passed_over(tmp_path):
    """TC-7153 (LLR-5921.2): a torn kind line, no option: `reader_hostile.per_line.kind_torn.
    legacy` ([0, 0]) — passed over unparsed. Base-visible: counted skipped by the shipped
    reader: RED."""
    _legacy_passes_over(tmp_path, "kind_torn")


# =========================================================================== #
# HLR-5922 — every kind, validated (for R2)
# =========================================================================== #
def shapes_board(tmp_path) -> Path:
    sh = EX["reader_shapes"]
    p = board_of(tmp_path, "shapes")
    put(p, lines_bytes([sh["by_name"][n]["line"] for n in sh["order"]]))
    return p


def test_at_5922_every_kind_validated_for_r2(tmp_path):
    """AT-5922 (HLR-5922): every shape R1 writes reads, with `every_kind=True`, as its pinned
    every-kind record (`reader_shapes.by_name.*.every_kind`, 23 records, the 14 kinds of
    `kinds_seen`, `every_kind_skipped` 0); the mixed file gives `reader_mixed.every_kind`;
    the records that break the table are skipped and counted (`reader_hostile.per_line.
    kind_*`)."""
    read = reader()
    sh = EX["reader_shapes"]
    recs, skipped = read(shapes_board(tmp_path), every_kind=True)
    assert recs == [sh["by_name"][n]["every_kind"] for n in sh["order"]]
    assert skipped == sh["every_kind_skipped"]
    assert sorted({r["kind"] for r in recs}) == sh["kinds_seen"]
    mixed, mixed_sk = read(mixed_board(tmp_path), every_kind=True)
    assert [r["kind"] for r in mixed] == EX["reader_mixed"]["every_kind"]["kinds"]
    assert mixed_sk == EX["reader_mixed"]["every_kind"]["skipped"]
    for name in ("kind_bad_type", "kind_long_id", "kind_undo_false", "kind_aware_at",
                 "kind_phase_without_undo", "kind_status_unknown", "unknown_kind"):
        assert counts(read, one_case(tmp_path, name), every_kind=True) == \
            PER[name]["every_kind"], name


def test_tc_7155_every_kind_of_the_mixed_file(tmp_path):
    """TC-7155 (LLR-5922.1): `reader_mixed.lines`, `every_kind=True`: the 17 records' kinds
    are `reader_mixed.every_kind.kinds` in order, `every_kind.skipped` 0. NC return legacy
    lines without `kind`: R2 cannot dispatch: RED."""
    read = reader()
    recs, skipped = read(mixed_board(tmp_path), every_kind=True)
    assert [r["kind"] for r in recs] == EX["reader_mixed"]["every_kind"]["kinds"]
    assert skipped == EX["reader_mixed"]["every_kind"]["skipped"]


def test_tc_7155_a_legacy_line_as_phase(tmp_path):
    """TC-7155 (LLR-5922.1): the mixed file's first line (a legacy birth) reads as
    `reader_mixed.every_kind.first` — `{"kind": "phase", "task", "project": null, "from",
    "to", "at"}`, keys in that order, no `undo`. NC the legacy dict returned as stored: RED."""
    read = reader()
    recs, _sk = read(mixed_board(tmp_path), every_kind=True)
    first = EX["reader_mixed"]["every_kind"]["first"]
    assert recs[0] == first and list(recs[0]) == list(first)


def test_tc_7155_an_undo_phase_record(tmp_path):
    """TC-7155 (LLR-5922.1): the undo's `phase` kind line reads as
    `reader_mixed.every_kind.undo_phase`, `undo: true` before `at`. NC `undo` dropped: RED."""
    read = reader()
    recs, _sk = read(mixed_board(tmp_path), every_kind=True)
    undo = [r for r in recs if r.get("undo")]
    want = EX["reader_mixed"]["every_kind"]["undo_phase"]
    assert undo[0] == want and list(undo[0]) == list(want)


def test_tc_7155_markup_returned_as_stored(tmp_path):
    """TC-7155 (LLR-5922.1): a stage renamed to markup reads back with `to` exactly
    `reader_hostile.markup_kept` (`[red]QA[/red]`), as stored (R3 paints with markup off).
    NC escape the markup: RED."""
    read = reader()
    recs, skipped = read(one_case(tmp_path, "kind_markup_stage"), every_kind=True)
    assert [len(recs), skipped] == PER["kind_markup_stage"]["every_kind"]
    assert recs[0]["to"] == HOSTILE["markup_kept"]


def test_tc_7155_each_shape_r2_reads(tmp_path):
    """TC-7155 (LLR-5922.1, R-E3-B9-9): the 23 lines of `reader_shapes.by_name` (in
    `reader_shapes.order`) read with `every_kind=True` as their `every_kind` records — equal,
    keys and their order included, every one a fresh dict — 0 skipped
    (`every_kind_skipped`), the 14 kinds of `kinds_seen`; with no option the file gives
    `reader_shapes.legacy_view`. NC the stored stage dict returned: RED."""
    read = reader()
    sh = EX["reader_shapes"]
    p = shapes_board(tmp_path)
    recs, skipped = read(p, every_kind=True)
    assert skipped == sh["every_kind_skipped"]
    assert len(recs) == len(sh["order"]) == 23
    for name, rec in zip(sh["order"], recs):
        want = sh["by_name"][name]["every_kind"]
        assert rec == want, name
        assert list(rec) == list(want), name
        for k in ("from", "to"):
            if isinstance(want.get(k), dict):
                assert list(rec[k]) == list(want[k]), name
    assert sorted({r["kind"] for r in recs}) == sh["kinds_seen"]
    again, _sk = read(p, every_kind=True)
    assert all(a is not b for a, b in zip(recs, again))
    legacy, legacy_sk = read(p)
    assert (legacy, legacy_sk) == (sh["legacy_view"]["records"], sh["legacy_view"]["skipped"])


def test_tc_7155_a_stage_value_has_its_five_keys(tmp_path):
    """TC-7155 (LLR-5922.1): a `stage_added` whose stage dict holds an extra `owner` key reads
    with `to` holding exactly `reader_hostile.stage_extra_key_returned_keys`, in order. NC the
    stored dict returned: `owner` reaches R2: RED."""
    read = reader()
    recs, skipped = read(one_case(tmp_path, "kind_stage_extra_key"), every_kind=True)
    assert [len(recs), skipped] == PER["kind_stage_extra_key"]["every_kind"]
    assert list(recs[0]["to"]) == HOSTILE["stage_extra_key_returned_keys"] == C["stage_fields"]


def test_tc_7156_unknown_kind_skipped(tmp_path):
    """TC-7156 (LLR-5922.2): a record of an unknown kind is skipped and counted in the
    every-kind view: `reader_hostile.per_line.unknown_kind.every_kind` ([0, 1]). NC return
    unknown kinds: [1, 0]: RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "unknown_kind"), every_kind=True) == \
        PER["unknown_kind"]["every_kind"]


def test_tc_7156_unknown_kind_whose_fields_pass(tmp_path):
    """TC-7156 (LLR-5922.2; R-E4-B9-11): an `entry_removed` record of the examples
    (`writer.readers_decide.entries_over_max.lines[0]`, which reads as one record) with its
    `kind` swapped for the `unknown_kind` case's — every field passes the entry checks, only
    the kind is unknown. Between two valid legacy lines, the every-kind view reads the two and
    skips it (the per-line counts summed); the legacy view as the per-line counts say.
    NC return unknown kinds: the line reaches `KIND_KEYS[kind]`, the read fails, `[0, 1]` for
    the whole file: RED."""
    read = reader()
    real = EX["writer"]["readers_decide"]["entries_over_max"]["lines"][0]
    p = board_of(tmp_path, "real")
    put(p, real.encode("ascii") + b"\n")
    recs, skipped = read(p, every_kind=True)
    assert (len(recs), skipped) == (1, 0)                # its fields pass the checks
    line = json.loads(real)
    line["kind"] = json.loads(CASES["unknown_kind"])["kind"]
    p = board_of(tmp_path, "unknown")
    put(p, b"\n".join((CASES["valid_legacy"], json.dumps(line).encode("ascii"),
                       CASES["valid_legacy"])) + b"\n")
    for view, kw in (("legacy", {}), ("every_kind", {"every_kind": True})):
        want = [a + b + c for a, b, c in zip(PER["valid_legacy"][view],
                                              PER["unknown_kind"][view],
                                              PER["valid_legacy"][view])]
        assert counts(read, p, **kw) == want, view


def test_tc_7157_bad_type(tmp_path):
    """TC-7157 (LLR-5922.3): `blocked` with `from` a string: skipped and counted in the
    every-kind view, `reader_hostile.per_line.kind_bad_type.every_kind` ([0, 1]). NC check
    keys only: RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "kind_bad_type"), every_kind=True) == \
        PER["kind_bad_type"]["every_kind"]


def test_tc_7157_long_id(tmp_path):
    """TC-7157 (LLR-5922.3): a task id of `constants.id_max` + 1 characters: skipped and
    counted, `reader_hostile.per_line.kind_long_id.every_kind` ([0, 1]). NC check types only:
    the record returned: RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "kind_long_id"), every_kind=True) == \
        PER["kind_long_id"]["every_kind"]


def test_tc_7157_undo_false(tmp_path):
    """TC-7157 (LLR-5922.3): `undo: false`: skipped and counted,
    `reader_hostile.per_line.kind_undo_false.every_kind` ([0, 1]). NC accept any boolean:
    RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "kind_undo_false"), every_kind=True) == \
        PER["kind_undo_false"]["every_kind"]


def test_tc_7157_torn(tmp_path):
    """TC-7157 (LLR-5922.3): a torn kind line: skipped and counted in the every-kind view,
    `reader_hostile.per_line.kind_torn.every_kind` ([0, 1]). NC pass it over uncounted: RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "kind_torn"), every_kind=True) == \
        PER["kind_torn"]["every_kind"]


def test_tc_7157_status_outside_the_statuses(tmp_path):
    """TC-7157 (LLR-5922.3): a `status` record whose `to` is outside `models.
    PROJECT_STATUSES`: skipped and counted, `reader_hostile.per_line.kind_status_unknown.
    every_kind` ([0, 1]). NC accept any text: RED."""
    read = reader()
    from taskboard.models import PROJECT_STATUSES
    assert list(PROJECT_STATUSES) == C["project_statuses"]
    assert counts(read, one_case(tmp_path, "kind_status_unknown"), every_kind=True) == \
        PER["kind_status_unknown"]["every_kind"]


def test_tc_7157_project_date_not_a_day(tmp_path):
    """TC-7157 (LLR-5922.3): a `project_date` whose `to` is not a canonical day (`mañana`):
    skipped and counted, `reader_hostile.per_line.kind_project_date_word.every_kind`
    ([0, 1]). NC accept any text: RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "kind_project_date_word"), every_kind=True) == \
        PER["kind_project_date_word"]["every_kind"]


def test_tc_7157_phase_kind_without_undo(tmp_path):
    """TC-7157 (LLR-5922.3, the era rule): a `phase` kind line without `undo: true`: skipped
    and counted, `reader_hostile.per_line.kind_phase_without_undo.every_kind` ([0, 1]). NC
    return it: R2 cannot tell a legacy line from an undo's: RED."""
    read = reader()
    assert counts(read, one_case(tmp_path, "kind_phase_without_undo"), every_kind=True) == \
        PER["kind_phase_without_undo"]["every_kind"]


def test_tc_7158_a_zone_aware_time(tmp_path):
    """TC-7158 (LLR-5922.4): a record whose `at` carries a zone: skipped and counted in the
    every-kind view (`reader_hostile.per_line.kind_aware_at.every_kind` [0, 1]) and passed
    over with no option (`.legacy` [0, 0]). NC accept a zone: R2's naive/aware comparison
    raises `TypeError`: RED."""
    read = reader()
    p = one_case(tmp_path, "kind_aware_at")
    assert counts(read, p, every_kind=True) == PER["kind_aware_at"]["every_kind"]
    assert counts(read, p) == PER["kind_aware_at"]["legacy"]


# =========================================================================== #
# HLR-5924 — nothing leaves the machine (the module's imports)
# =========================================================================== #
ALLOWED = {"json", "os", "re", "datetime", "pathlib", "__future__", "msvcrt", "time",
           "taskboard.models", "taskboard.entries"}


def test_tc_7161_history_imports_no_network_module():
    """TC-7161 (LLR-5924.1, amended R-CI-B9-1 for Windows cross-process append locking): the
    import table of `taskboard/history.py` (AST, every `import`/`from … import`, relative ones
    resolved in `taskboard`) is a subset of {`json`, `os`, `re`, `datetime`, `pathlib`,
    `__future__`, `msvcrt`, `time`, `taskboard.models`, `taskboard.entries`}. NC `import
    urllib.request`: RED."""
    append_records()
    src = Path(__file__).resolve().parents[1] / "taskboard" / "history.py"
    tree = ast.parse(src.read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                found.add(a.name.split(".")[0] if not a.name.startswith("taskboard")
                          else a.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if node.module:
                    found.add("taskboard." + node.module.split(".")[0])
                else:
                    found.update("taskboard." + a.name for a in node.names)
            else:
                mod = node.module or ""
                found.add(mod if mod.startswith("taskboard") else mod.split(".")[0])
    assert found <= ALLOWED, found - ALLOWED


# =========================================================================== #
# HLR-5925 — the log costs little
# =========================================================================== #
def big_board(tmp_path):
    """`performance.board`: 2,000 tasks, 50 projects of 32 stages and 200 entries each (the
    script's `big_board()`)."""
    from taskboard.models import Board, Project, Task
    pb = PERF["board"]
    projects, tasks = [], []
    for p in range(pb["projects"]):
        pr = Project(f"Proyecto {p}", "sky", id=f"p{p:03d}")
        pr.stages = [{"id": f"p{p:03d}s{s:02d}", "name": f"Etapa {s}",
                      "start": "2026-01-05", "end": "2026-02-27", "state": "active",
                      "closed": None} for s in range(pb["stages_per_project"])]
        pr.extra["entries"] = [{"id": f"p{p:03d}e{e:03d}", "stage": f"p{p:03d}s00",
                                "kind": "note", "at": "2026-12-01", "text": "texto " * 10,
                                "owner": None, "next": None, "stakeholders": [],
                                "parent": None, "task_id": None}
                               for e in range(pb["entries_per_project"])]
        projects.append(pr)
    for i in range(pb["tasks"]):
        tasks.append(Task(f"Tarea {i}", f"p{i % pb['projects']:03d}", "Doing",
                          start_date="2026-12-01", due_date="2026-12-31", id=f"t{i:05d}",
                          stage=f"p{i % pb['projects']:03d}s{i % pb['stages_per_project']:02d}"))
    return Board(projects, tasks, Path(tmp_path) / "perf" / "board.json")


def year_board(tmp_path) -> Path:
    """`performance.year_file`: 25,000 records, one in ten a legacy line (the script's)."""
    yf = PERF["year_file"]
    every = round(1 / yf["phase_share"])
    lines = []
    for i in range(yf["records"]):
        if i % every == 0:
            lines.append(json.dumps({"task": f"t{i % 2000:05d}", "from": "Backlog",
                                     "to": "Doing", "at": "2026-06-01T09:00:00"}))
        else:
            lines.append(json.dumps({"kind": "date", "task": f"t{i % 2000:05d}",
                                     "project": f"p{i % 50:03d}", "field": "due",
                                     "from": "2026-06-01", "to": "2026-06-02",
                                     "at": EX["now"]}))
    p = board_of(tmp_path, "year")
    put(p, ("\n".join(lines) + "\n").encode("ascii"))
    assert fx.hist_path(p).stat().st_size == yf["bytes"]
    return p


def test_at_5925_the_log_costs_little(tmp_path):
    """AT-5925 (HLR-5925): on the large board a write's records (one due change) build within
    `performance.threshold_record_ms` and the baseline within `threshold_baseline_ms`; the
    one-year file reads within `threshold_legacy_read_ms` with no option and
    `threshold_every_kind_read_ms` with `every_kind=True` (best of 3); an unchanged file is
    read again without opening it (`existing_readers.opens_per_paint.unchanged_repaint`)."""
    snapshot = fx.need("taskboard.history", "snapshot")
    changes = fx.need("taskboard.history", "changes")
    memo = fx.need("taskboard.history", "MEMO")
    read = reader()
    bb = big_board(tmp_path)
    base = snapshot(bb)
    bb.tasks[0].due_date = "2027-01-04"
    assert len(changes(base, snapshot(bb))) == 1
    assert best(lambda: changes(base, snapshot(bb))) <= PERF["threshold_record_ms"]
    assert best(lambda: snapshot(bb)) <= PERF["threshold_baseline_ms"]
    yp = year_board(tmp_path)
    assert best(lambda: (memo.clear(), read(yp))) <= PERF["threshold_legacy_read_ms"]
    assert best(lambda: read(yp, every_kind=True)) <= PERF["threshold_every_kind_read_ms"]
    assert len(read(yp, every_kind=True)[0]) == PERF["year_file"]["records"]


def test_tc_7163_a_due_change_on_the_large_board(tmp_path):
    """TC-7163 (LLR-5925.1): the records of one write of the large board (`performance.
    board`) after one due change — `changes(baseline, snapshot(board))` — build within
    `performance.threshold_record_ms` (best of 3), giving the one `date` record. NC re-read
    every project through its readers at each write: over 100 ms: RED."""
    snapshot = fx.need("taskboard.history", "snapshot")
    changes = fx.need("taskboard.history", "changes")
    bb = big_board(tmp_path)
    base = snapshot(bb)
    bb.tasks[0].due_date = "2027-01-04"
    recs = changes(base, snapshot(bb))
    assert [r["kind"] for r in recs] == ["date"]
    assert best(lambda: changes(base, snapshot(bb))) <= PERF["threshold_record_ms"]


def test_tc_7163_an_entry_added_on_the_large_board(tmp_path):
    """TC-7163 (LLR-5925.1): one entry added to a project of `entries_per_project` entries on
    the large board: its records build within `performance.threshold_record_ms` (best of 3),
    giving the one `entry_added`. NC rebuild every project's entries: RED."""
    snapshot = fx.need("taskboard.history", "snapshot")
    changes = fx.need("taskboard.history", "changes")
    bb = big_board(tmp_path)
    base = snapshot(bb)
    pr0 = bb.projects[0]
    pr0.extra["entries"] = pr0.extra["entries"] + [dict(pr0.extra["entries"][0], id="p000e999")]
    recs = changes(base, snapshot(bb))
    assert [r["kind"] for r in recs] == ["entry_added"]
    assert best(lambda: changes(base, snapshot(bb))) <= PERF["threshold_record_ms"]


def test_tc_7164_the_large_boards_baseline(tmp_path):
    """TC-7164 (LLR-5925.2): `history.snapshot` of the large board within
    `performance.threshold_baseline_ms` (best of 3). NC normalise every stage and entry in
    the baseline: over 100 ms: RED."""
    snapshot = fx.need("taskboard.history", "snapshot")
    bb = big_board(tmp_path)
    assert best(lambda: snapshot(bb)) <= PERF["threshold_baseline_ms"]


def test_tc_7165_the_one_year_file_legacy(tmp_path):
    """TC-7165 (LLR-5925.3): the one-year file (`performance.year_file`, `bytes`) read with no
    option, the memo emptied before each run (a cold read), within
    `performance.threshold_legacy_read_ms` (best of 3); its legacy records are the one in ten.
    NC open the file again per line: RED."""
    memo = fx.need("taskboard.history", "MEMO")
    read = reader()
    yp = year_board(tmp_path)
    assert best(lambda: (memo.clear(), read(yp))) <= PERF["threshold_legacy_read_ms"]
    recs, skipped = read(yp)
    yf = PERF["year_file"]
    assert (len(recs), skipped) == (round(yf["records"] * yf["phase_share"]), 0)


def test_tc_7165_the_one_year_file_every_kind(tmp_path):
    """TC-7165 (LLR-5925.3): the one-year file read with `every_kind=True` within
    `performance.threshold_every_kind_read_ms` (best of 3), every record returned. NC
    quadratic I/O: RED."""
    read = reader()
    yp = year_board(tmp_path)
    assert best(lambda: read(yp, every_kind=True)) <= PERF["threshold_every_kind_read_ms"]
    recs, skipped = read(yp, every_kind=True)
    assert (len(recs), skipped) == (PERF["year_file"]["records"], 0)


def test_tc_7168_an_append_is_read_again(tmp_path, frozen, io_spy):
    """TC-7168 (LLR-5925.4): a read with no option, then the same read over the unchanged
    file opens it `existing_readers.opens_per_paint.unchanged_repaint` (0) times; after an
    append it is opened `after_an_append` (1) time and its records equal a fresh read
    (`records_equal_a_fresh_read`); each call returns a new list. NC no reuse: 1 open on the
    unchanged read: RED; a memo keyed by the path alone: the append unseen: RED."""
    memo = fx.need("taskboard.history", "MEMO")
    read = reader()
    op = EX["existing_readers"]["opens_per_paint"]
    p = mixed_board(tmp_path)
    hp = fx.hist_path(p)
    io_spy.watch(hp)
    first = read(p)
    io_spy.reset()
    again = read(p)
    assert io_spy.opens(hp) == op["unchanged_repaint"]
    assert again == first and again[0] is not first[0]
    append_records()(p, [record_of(ROUTES["phase_move"]["lines"][0])[0]])
    io_spy.reset()
    after = read(p)
    assert io_spy.opens(hp) == op["after_an_append"]
    memo.clear()
    fresh = read(p)
    assert (after == fresh) is op["records_equal_a_fresh_read"]
    assert len(after[0]) == len(first[0]) + 1


# =========================================================================== #
# E5-B9-1 (batch 2026-12-18-batch-02 E5 fix pass, `00-e5-rulings.md`): the writer applies the
# id rules to every record it is handed — the board move's `board` record and any explicit
# record — not only to the records `changes` builds (LLR-5911.7, LLR-5911.8, HLR-5918's
# bounded values, HLR-5924's no free text).
# =========================================================================== #
def test_tc_e5_b9_1_the_writer_skips_an_unrecordable_task_and_nulls_its_project(tmp_path,
                                                                                frozen):
    """TC-E5-B9-1 (LLR-5911.7/6, LLR-5911.8/2): `append_records` handed a task move's `board`
    record whose task id is 70,000 characters writes nothing and returns 0; one whose
    project is a dict holding text writes the record with `project` null, and the text is
    in no line. NC write them verbatim: a 70 KB line, and `Secret plan for client X` in the
    file: RED."""
    write = append_records()
    p = board_of(tmp_path)
    huge = {"kind": "board", "task": "z" * 70_000, "project": "p-acme",
            "from": "Uno", "to": "Dos"}
    assert write(p, [huge]) == 0
    assert fx.hist_lines(p) == []
    secret = {"kind": "board", "task": "t-api", "project": {"name": "Secret plan for client X"},
              "from": "Uno", "to": "Dos"}
    assert write(p, [secret]) == 1
    (line,) = fx.hist_lines(p)
    rec = json.loads(line)
    assert (rec["kind"], rec["task"], rec["project"]) == ("board", "t-api", None)
    assert "Secret" not in line
    assert reader()(p, every_kind=True)[1] == 0
