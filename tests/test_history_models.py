"""incR1 (batch 2026-12-18-batch-02) — the action log at the model layer: the recording hook in
`Board.save`/`save_atomic`, `Board.log_next`, `add_task`, `delete_task`, failed writes, hostile
values, and two board objects on one file.

HLR-5910..5914, HLR-5917, HLR-5918 · AT-5917 · TC-7102, TC-7103, TC-7110..7112, TC-7121,
TC-7123 (partial, mutfix b9), TC-7131..7135, TC-7141, TC-7142, TC-7166, TC-7167.

Why these matter: the board write is the one recording seat (R-E1-R1-1). The records must come
after the board file is written and never for a write that raised; a recording failure must
never fail the board; a hand-edited board (an id that is not an id, a date that is not a date,
a status outside the statuses, stages and entries their readers reject) must never put a
value R2 cannot read into the log; and two taskboards on one file must each log only what
their own writes changed.

Every expected value is read from `incR1/examples/examples.json` (`fx.EX`). The rows marked
partial in the case table drive a route at the model layer whose key the pilot also drives
(`tests/test_history_app.py`). R1's names are reached lazily (`fx.need`) inside each body; the
base-visible cases (TC-7131: the shipped `set_task_phase` and `add_task` write the history
before the board) fail on base on the shipped order itself.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import history_fixture as fx
from history_fixture import frozen, io_spy, no_clipboard, r1_history_state  # noqa: F401

EX = fx.EX
C = fx.C
ROUTES = fx.ROUTES
W = EX["writer"]


def seam():
    return fx.need("taskboard.history", "append_records")


def rec0(lines) -> dict:
    return json.loads(lines[0])


def failures() -> int:
    return fx.need("taskboard.history", "FAILURES")


class FailingWrite:
    """`Path.write_text` and `write_atomic` raising `PermissionError` for one board file while
    `on` (the board file read-only, as `routes.failed_write`)."""

    def __init__(self, monkeypatch, path: Path):
        import importlib
        self.on = False
        target = Path(path).resolve()
        real_text = Path.write_text
        models = importlib.import_module("taskboard.models")
        real_atomic = models.write_atomic
        me = self

        def write_text(self_, *a, **k):
            if me.on and Path(self_).resolve() == target:
                raise PermissionError(13, "Permission denied", str(self_))
            return real_text(self_, *a, **k)

        def write_atomic(p, text):
            if me.on and Path(p).resolve() == target:
                raise PermissionError(13, "Permission denied", str(p))
            return real_atomic(p, text)

        monkeypatch.setattr(Path, "write_text", write_text)
        monkeypatch.setattr(models, "write_atomic", write_atomic)


# =========================================================================== #
# HLR-5917 — after the board write, never against it
# =========================================================================== #
def test_at_5917_the_board_always_wins(tmp_path, frozen, monkeypatch):
    """AT-5917 (HLR-5917): a board write that raises (`PermissionError`) writes no record
    (`routes.failed_write.lines`) and keeps the baseline, so the next write carries the change
    (`no_rollback_next_write`); a recording error (`ValueError` building the records) never
    leaves `Board.save`: the board file holds the change and the failure is counted; the
    shipped order (`shipped.add_task_appends_before_save`) is gone: a failed `add_task` leaves
    no birth."""
    seam()
    from taskboard import history
    from taskboard.models import Board, Task
    board = fx.load_fixture(tmp_path)
    fail = FailingWrite(monkeypatch, board.path)
    want = rec0(ROUTES["failed_write"]["no_rollback_next_write"])
    board.task_by_id(want["task"]).due_date = want["to"]
    fail.on = True
    with pytest.raises(PermissionError):
        board.save()
    assert fx.hist_lines(board.path) == ROUTES["failed_write"]["lines"]
    fail.on = False
    board.save()
    assert fx.hist_lines(board.path) == ROUTES["failed_write"]["no_rollback_next_write"]
    n0 = failures()
    real_changes = fx.need("taskboard.history", "changes")
    broken = {"on": True}

    def changes(*a, **k):
        if broken["on"]:
            raise ValueError("records failed")
        return real_changes(*a, **k)

    monkeypatch.setattr(history, "changes", changes)
    board.task_by_id(want["task"]).blocked = True
    board.save()
    broken["on"] = False
    assert Board.load(board.path).task_by_id(want["task"]).blocked is True
    assert history.FAILURES - n0 == 1
    assert EX["shipped"]["add_task_appends_before_save"] is True
    other = fx.load_fixture(tmp_path, "add")
    fail2 = FailingWrite(monkeypatch, other.path)
    fail2.on = True
    birth = rec0(ROUTES["add_strip"]["lines"])
    with pytest.raises(PermissionError):
        other.add_task(Task("Revisar contrato", None, birth["to"], id=birth["task"]))
    assert fx.hist_lines(other.path) == []


def test_tc_7131_board_before_history_when(tmp_path, frozen, io_spy):
    """TC-7131 (LLR-5917.1, partial): a spy on the file writes sees the board file written
    before the history file is opened — for a phase move (`set_task_phase` then the caller's
    save) and for `routes.when_strip` (`d` `dec 25` at the model layer), whose `date` lines
    are written (3 since R-E4-B9-1: the cascade's). Base-visible: the shipped `set_task_phase` appends before its caller saves
    (`shipped.set_task_phase_appends_before_caller_save`): RED."""
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    io_spy.watch(hp)
    io_spy.watch_board(board.path)
    board.set_task_phase(board.task_by_id("t-api"), "Done")
    board.save()
    b_at, h_at = io_spy.first("board_written", board.path), io_spy.first("open", hp)
    assert b_at is not None and h_at is not None and b_at < h_at, io_spy.events
    assert fx.hist_lines(board.path) == ROUTES["phase_move"]["lines"]
    board = fx.load_fixture(tmp_path, "when")
    hp = fx.hist_path(board.path)
    io_spy.reset()
    io_spy.watch(hp)
    io_spy.watch_board(board.path)
    # re-baselined (R-E4-B9-1, 00-e3-rulings.md, E4 integrator): `routes.when_strip` is the
    # cascade's write (3 records: API pagos' due, Checkout's start and due), so every record's
    # change is made at the model layer before the one save
    for line in ROUTES["when_strip"]["lines"]:
        want = json.loads(line)
        setattr(board.task_by_id(want["task"]), f'{want["field"]}_date', want["to"])
    board.save()
    b_at, h_at = io_spy.first("board_written", board.path), io_spy.first("open", hp)
    assert b_at is not None and h_at is not None and b_at < h_at, io_spy.events
    assert fx.hist_lines(board.path) == ROUTES["when_strip"]["lines"]


def test_tc_7131_board_before_history_add(tmp_path, frozen, io_spy):
    """TC-7131 (LLR-5917.1, partial): `Board.add_task` of the add strip's task: the board file
    is written before the history file is opened, and the birth is `routes.add_strip.lines`.
    Base-visible: the shipped `add_task` appends the birth before its save
    (`shipped.add_task_appends_before_save`): RED."""
    from taskboard.models import Task
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    io_spy.watch(hp)
    io_spy.watch_board(board.path)
    birth = rec0(ROUTES["add_strip"]["lines"])
    board.add_task(Task("Revisar contrato", None, birth["to"], id=birth["task"]))
    b_at, h_at = io_spy.first("board_written", board.path), io_spy.first("open", hp)
    assert b_at is not None and h_at is not None and b_at < h_at, io_spy.events
    assert fx.hist_lines(board.path) == ROUTES["add_strip"]["lines"]


def test_tc_7132_a_failed_write_writes_nothing(tmp_path, frozen, monkeypatch):
    """TC-7132 (LLR-5917.2): `d` on API pagos with the board file read-only: `Board.save`
    raises `PermissionError` as today, and the history holds `routes.failed_write.lines`
    (none). NC record before the write: one line: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    fail = FailingWrite(monkeypatch, board.path)
    want = rec0(ROUTES["failed_write"]["no_rollback_next_write"])
    board.task_by_id(want["task"]).due_date = want["to"]
    fail.on = True
    with pytest.raises(PermissionError):
        board.save()
    with pytest.raises(PermissionError):
        board.save_atomic()
    assert fx.hist_lines(board.path) == ROUTES["failed_write"]["lines"]
    assert not fx.hist_path(board.path).exists()


def test_tc_7132_after_the_rollback_nothing(tmp_path, frozen, monkeypatch):
    """TC-7132 (LLR-5917.2, partial): after the failed write the app rolls the due back, then
    a write succeeds: `routes.failed_write.after_rollback_next_write` (nothing). NC take the
    baseline on the failed write: the rollback is logged as a change back: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    fail = FailingWrite(monkeypatch, board.path)
    want = rec0(ROUTES["failed_write"]["no_rollback_next_write"])
    t = board.task_by_id(want["task"])
    t.due_date = want["to"]
    fail.on = True
    with pytest.raises(PermissionError):
        board.save()
    t.due_date = want["from"]
    fail.on = False
    board.save()
    assert fx.hist_lines(board.path) == ROUTES["failed_write"]["after_rollback_next_write"]


def test_tc_7132_the_next_write_carries_the_change(tmp_path, frozen, monkeypatch):
    """TC-7132 (LLR-5917.2): the failed write's change, left in memory, is carried by the
    next successful write: `routes.failed_write.no_rollback_next_write` (one line). NC take
    the baseline on the failed write: `[]`: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    fail = FailingWrite(monkeypatch, board.path)
    want = rec0(ROUTES["failed_write"]["no_rollback_next_write"])
    board.task_by_id(want["task"]).due_date = want["to"]
    fail.on = True
    with pytest.raises(PermissionError):
        board.save_atomic()
    fail.on = False
    board.save()
    assert fx.hist_lines(board.path) == ROUTES["failed_write"]["no_rollback_next_write"]


def test_tc_7133_a_directory_at_the_path_never_raises(tmp_path, frozen):
    """TC-7133 (LLR-5917.3): a directory at the history path (AT-A3's setup): `Board.save`
    returns, the board file holds the change, the failure count rose by 1 and the failure text
    is `<exception type>: <message>`. NC let the append's error propagate: RED."""
    from taskboard import history
    from taskboard.models import Board
    board = fx.load_fixture(tmp_path)
    fx.hist_path(board.path).mkdir()
    want = rec0(ROUTES["when_strip"]["lines"])
    board.task_by_id(want["task"]).due_date = want["to"]
    n0 = failures()
    board.save()
    assert Board.load(board.path).task_by_id(want["task"]).due_date == want["to"]
    assert history.FAILURES - n0 == 1
    head, _sep, _msg = history.LAST_FAILURE.partition(": ")
    assert head.isidentifier() and head.endswith("Error"), history.LAST_FAILURE


def test_tc_7133_a_value_error_in_building_never_raises(tmp_path, frozen, monkeypatch):
    """TC-7133 (LLR-5917.3): a `ValueError` injected in building the records
    (`history.changes`): `Board.save` returns, the board file holds the change, the failure
    count rose by 1, the text `ValueError: <message>`. NC catch `OSError` only: the
    `ValueError` propagates out of `Board.save`: RED."""
    from taskboard import history
    from taskboard.models import Board
    fx.need("taskboard.history", "changes")
    board = fx.load_fixture(tmp_path)

    def boom(*a, **k):
        raise ValueError("records failed")

    monkeypatch.setattr(history, "changes", boom)
    want = rec0(ROUTES["when_strip"]["lines"])
    board.task_by_id(want["task"]).due_date = want["to"]
    n0 = failures()
    board.save()
    assert Board.load(board.path).task_by_id(want["task"]).due_date == want["to"]
    assert history.FAILURES - n0 == 1
    assert history.LAST_FAILURE == "ValueError: records failed"


def test_tc_7133_a_failed_baseline_never_stops_the_load(tmp_path, frozen, monkeypatch):
    """TC-7133 (LLR-5917.3, E3-R1-6): `history.snapshot` raising while `Board.load` takes the
    baseline (`routes.baseline_failed`): the board loads, the failure count rose by `counted`
    (1), `LAST_FAILURE` is `failure_text`; the empty baseline makes the next write (`d` on API
    pagos) write `lines` (nothing) and the one after write `write_after`. NC the baseline
    unguarded: `Board.load` raises and the board does not open: RED."""
    from taskboard import history
    from taskboard.models import Board
    real = fx.need("taskboard.history", "snapshot")
    bf = ROUTES["baseline_failed"]
    path = fx.build_fixture(tmp_path / "main" / "board.json")
    kind, _sep, message = bf["failure_text"].partition(": ")
    assert kind == "ValueError"

    def boom(board):
        raise ValueError(message)

    monkeypatch.setattr(history, "snapshot", boom)
    n0 = failures()
    board = Board.load(path)
    monkeypatch.setattr(history, "snapshot", real)
    assert [t.id for t in board.tasks][:5] == ["t-maq", "t-api", "t-chk", "t-qa", "t-inbox"]
    assert history.FAILURES - n0 == bf["counted"]
    assert history.LAST_FAILURE == bf["failure_text"]
    after = rec0(bf["write_after"])
    t = board.task_by_id(after["task"])
    t.due_date = after["from"]
    board.save()
    assert fx.hist_lines(path) == bf["lines"]
    t.due_date = after["to"]
    board.save()
    assert fx.hist_lines(path) == bf["lines"] + bf["write_after"]


def test_tc_7134_a_failed_append_is_not_retried(tmp_path, frozen):
    """TC-7134 (LLR-5917.4): the append fails (a directory at the path), the board write
    succeeds and the baseline still moves: once the directory is gone, the next write with no
    change appends nothing. NC keep the old baseline after a failed append: the next write
    repeats the record, misdated: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    hp.mkdir()
    want = rec0(ROUTES["when_strip"]["lines"])
    board.task_by_id(want["task"]).due_date = want["to"]
    board.save()
    hp.rmdir()
    board.save()
    assert fx.hist_lines(board.path) == []
    assert not hp.exists()


def test_tc_7135_no_record_no_file(tmp_path, frozen):
    """TC-7135 (LLR-5917.5): a write that changes only untracked fields (priority, title,
    archive, pin — `routes.untracked_fields`) neither creates nor opens the history file
    (`lines` none). NC open in append mode always: the file is created empty: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    t = board.task_by_id("t-api")
    t.priority = "high"
    t.title = "API de pagos"
    t.archived = True
    t.pinned = True
    board.save()
    board.save_atomic()
    assert fx.hist_lines(board.path) == ROUTES["untracked_fields"]["lines"]
    assert not fx.hist_path(board.path).exists()


def test_tc_7135_no_record_bytes_and_mtime_kept(tmp_path, frozen, io_spy):
    """TC-7135 (LLR-5917.5): a template insert (three tasks added with no birth,
    `routes.template_insert.lines` none) over an existing history file: the file keeps its
    bytes and `st_mtime_ns`, and is never opened. NC open it always: RED."""
    seam()
    from taskboard.models import Task
    board = fx.load_fixture(tmp_path)
    hp = fx.hist_path(board.path)
    hp.write_bytes(b"".join(ln.encode("ascii") + b"\n" for ln in EX["reader_mixed"]["lines"]))
    before = (hp.read_bytes(), hp.stat().st_mtime_ns)
    io_spy.watch(hp)
    for i, title in enumerate(("Plan", "Build", "Ship")):
        board.tasks.append(Task(title, "p-init", board.phases[0], id=f"t-tp{i}",
                                created=EX["now"]))
    board.save()
    assert io_spy.opens(hp) == 0, io_spy.events
    io_spy.watched.clear()
    assert (hp.read_bytes(), hp.stat().st_mtime_ns) == before
    assert ROUTES["template_insert"]["lines"] == []


# =========================================================================== #
# HLR-5910 / HLR-5912 — births at the model layer
# =========================================================================== #
def _entry_task_write(board):
    """`E` `t: Configurar sandbox` at the model layer: the `task` entry appended to the
    project's entries, then `Board.add_task` (one write) — `routes.entry_task`."""
    from taskboard.models import Task
    birth, entry = (json.loads(ln) for ln in ROUTES["entry_task"]["lines"])
    acme = board.project_by_id(entry["project"])
    acme.extra["entries"] = acme.extra["entries"] + [
        {"id": entry["entry"], "stage": entry["stage"], "kind": entry["to"],
         "at": EX["today"], "text": "Configurar sandbox", "owner": None, "next": None,
         "stakeholders": [], "parent": entry["parent"], "task_id": birth["task"]}]
    board.add_task(Task("Configurar sandbox", entry["project"], birth["to"],
                        start_date=EX["today"], stage=entry["stage"], id=birth["task"]))


def test_tc_7102_a_birth_is_a_legacy_line(tmp_path, frozen):
    """TC-7102 (LLR-5910.3): a birth through `Board.add_task` is a legacy line with exactly
    `task`, `from` (null), `to`, `at` — the add strip's (`routes.add_strip.lines`), the capture
    dump's (`routes.capture_dump.lines`, its task carrying `created` = `now`) and a `t:`
    entry's (`routes.entry_task.lines[0]`). NC add `project` to the legacy line: RED."""
    seam()
    from taskboard.models import Task
    board = fx.load_fixture(tmp_path, "add")
    birth = rec0(ROUTES["add_strip"]["lines"])
    board.add_task(Task("Revisar contrato", None, birth["to"], id=birth["task"]))
    assert fx.hist_lines(board.path) == ROUTES["add_strip"]["lines"]
    board = fx.load_fixture(tmp_path, "dump")
    dump = rec0(ROUTES["capture_dump"]["lines"])
    board.add_task(Task("Cotizar hosting", "p-acme", dump["to"], id=dump["task"],
                        created=dump["at"]))
    assert fx.hist_lines(board.path) == ROUTES["capture_dump"]["lines"]
    board = fx.load_fixture(tmp_path, "entry")
    _entry_task_write(board)
    first = fx.hist_lines(board.path)[0]
    assert first == ROUTES["entry_task"]["lines"][0]
    for ln in (first, *ROUTES["add_strip"]["lines"], *ROUTES["capture_dump"]["lines"]):
        assert list(json.loads(ln)) == C["legacy_keys"]


def test_tc_7141_a_birth_keeps_created(tmp_path, frozen):
    """TC-7141 (LLR-5918.6): the `t:` entry's one write (`routes.entry_task`): the birth keeps
    its task's `created` (the created clock, `created`), the entry the log's clock (`now`) —
    the route's two lines. NC stamp the birth with the log's clock: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    _entry_task_write(board)
    lines = fx.hist_lines(board.path)
    assert lines == ROUTES["entry_task"]["lines"]
    assert json.loads(lines[0])["at"] == EX["created"] == board.task_by_id("t-sbx").created
    assert json.loads(lines[1])["at"] == EX["now"]


def test_tc_7142_two_board_objects_log_their_own(tmp_path, frozen):
    """TC-7142 (LLR-5918.7): two board objects loaded from one file (two taskboards): A's
    write records only A's change (`routes.two_writers.process_a`), B's only B's
    (`process_b`); the file holds `routes.two_writers.lines`. NC diff against the file on
    disk: B also records A's due change reversed: RED."""
    seam()
    from taskboard.models import Board
    path = fx.build_fixture(tmp_path / "main" / "board.json")
    a, b = Board.load(path), Board.load(path)
    ra, rb = rec0(ROUTES["two_writers"]["process_a"]), rec0(ROUTES["two_writers"]["process_b"])
    a.task_by_id(ra["task"]).due_date = ra["to"]
    a.save()
    assert fx.hist_lines(path) == ROUTES["two_writers"]["process_a"]
    b.task_by_id(rb["task"]).blocked = rb["to"]
    b.save()
    assert fx.hist_lines(path)[1:] == ROUTES["two_writers"]["process_b"]
    assert fx.hist_lines(path) == ROUTES["two_writers"]["lines"]


def test_tc_7103_order_task_records_then_project_records(tmp_path, frozen):
    """TC-7103 (LLR-5910.4, partial): two team sync ticks set Portal Acme's status in memory
    (`apply_config_to_board`, no write), then `b` on API pagos: the write carries the task's
    `blocked` first, then the project's `status` — `routes.team_config_next_write.lines`.
    NC projects before tasks: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    blocked, status = (json.loads(ln) for ln in ROUTES["team_config_next_write"]["lines"])
    for _tick in range(2):
        board.project_by_id(status["project"]).status = status["to"]
    board.task_by_id(blocked["task"]).blocked = blocked["to"]
    board.save()
    assert fx.hist_lines(board.path) == ROUTES["team_config_next_write"]["lines"]


# =========================================================================== #
# HLR-5911 — hostile task values
# =========================================================================== #
LONG_ID = "h" * (C["id_max"] + 1)


def _hostile_board(tmp_path):
    """The fixture with two more tasks of Portal Acme: one whose id is `constants.id_max` + 1
    characters, and `t-list` (the task of `writer.hostile_ids_dates.list_project_and_word_due`)."""
    from taskboard.models import Task
    lst = rec0(W["hostile_ids_dates"]["list_project_and_word_due"])

    def add(projects, tasks):
        tasks.append(Task("Hostil", lst["from"], "Backlog", id=LONG_ID))
        tasks.append(Task("Lista", lst["from"], "Backlog", id=lst["task"]))

    board = fx.load_fixture(tmp_path, mutate=add)
    assert board.task_by_id(LONG_ID) is not None
    return board, lst


def _hostile_write(board, lst):
    board.task_by_id(LONG_ID).due_date = "2026-12-24"
    t = board.task_by_id(lst["task"])
    t.project_id = [lst["from"]]                  # a list project id (a hand-edited file)
    t.due_date = "mañana"                          # not a day
    board.save()


def test_tc_7110_a_word_due_from_none_writes_no_date(tmp_path, frozen):
    """TC-7110 (LLR-5911.6, partial): a task whose due goes from none to `mañana` (not a day)
    writes no `date` record: the write is `writer.hostile_ids_dates.list_project_and_word_due`
    (its `project` line only). NC compare raw strings: a `date` line to `mañana`: RED."""
    seam()
    board, lst = _hostile_board(tmp_path)
    _hostile_write(board, lst)
    lines = fx.hist_lines(board.path)
    assert lines == W["hostile_ids_dates"]["list_project_and_word_due"]
    assert not any(json.loads(ln).get("kind") == "date" for ln in lines)


def test_tc_7110_word_to_word_writes_nothing(tmp_path, frozen):
    """TC-7110 (LLR-5911.6, partial): the due then goes `mañana` → `pasado mañana` (both null
    as days): `writer.hostile_ids_dates.word_to_word_due` (nothing). NC compare raw strings:
    a line: RED."""
    seam()
    board, lst = _hostile_board(tmp_path)
    _hostile_write(board, lst)
    n = len(fx.hist_lines(board.path))
    board.task_by_id(lst["task"]).due_date = "pasado mañana"
    board.save()
    assert fx.hist_lines(board.path)[n:] == W["hostile_ids_dates"]["word_to_word_due"]


def test_tc_7111_a_65_char_id_is_not_logged(tmp_path, frozen):
    """TC-7111 (LLR-5911.7, partial): a task whose id is `constants.id_max` + 1 characters
    changes its due: no record of it (`writer.hostile_ids_dates.long_id_task_due_change`).
    NC log any id: a line with the long id: RED."""
    seam()
    board, lst = _hostile_board(tmp_path)
    _hostile_write(board, lst)
    assert all(LONG_ID not in ln for ln in fx.hist_lines(board.path))
    assert W["hostile_ids_dates"]["long_id_task_due_change"].startswith("no line")


def _twin_board(tmp_path):
    from taskboard.models import Task

    def add(projects, tasks):
        tasks.append(Task("Gemela", "p-init", "Backlog", id="t-api"))

    board = fx.load_fixture(tmp_path, mutate=add)
    holders = [t for t in board.tasks if t.id == "t-api"]
    assert len(holders) == 2
    return board, holders


def test_tc_7111_a_second_holder_is_not_logged(tmp_path, frozen):
    """TC-7111 (LLR-5911.7, partial): a second task holding the id `t-api` changes its due:
    `writer.duplicate_id_second_holder` (nothing). NC key by id, last holder wins: the twin's
    change recorded under `t-api`: RED."""
    seam()
    board, (_first, twin) = _twin_board(tmp_path)
    twin.due_date = "2027-02-01"
    board.save()
    assert fx.hist_lines(board.path) == W["duplicate_id_second_holder"]


def test_tc_7111_the_first_holder_is_logged(tmp_path, frozen):
    """TC-7111 (LLR-5911.7, partial): the first holder of `t-api` changes its due:
    `writer.duplicate_id_first_holder` (one line). NC skip every repeated id: nothing: RED."""
    seam()
    board, (first, twin) = _twin_board(tmp_path)
    twin.due_date = "2027-02-01"
    board.save()
    first.due_date = rec0(W["duplicate_id_first_holder"])["to"]
    board.save()
    assert fx.hist_lines(board.path) == W["duplicate_id_first_holder"]


def test_tc_7112_a_list_project_reads_null(tmp_path, frozen):
    """TC-7112 (LLR-5911.8, partial): a task whose project becomes a list (`["p-acme"]`, a
    hand-edited file): its `project` record reads the project as null —
    `writer.hostile_ids_dates.list_project_and_word_due`; nothing raises. NC write the stored
    list: the line holds `["p-acme"]`: RED."""
    seam()
    board, lst = _hostile_board(tmp_path)
    _hostile_write(board, lst)
    (line,) = fx.hist_lines(board.path)
    assert line == W["hostile_ids_dates"]["list_project_and_word_due"][0]
    rec = json.loads(line)
    assert rec["kind"] == "project" and rec["project"] is None and rec["to"] is None


# =========================================================================== #
# HLR-5913 — the readers decide; the project's own values
# =========================================================================== #
def test_tc_7121_stages_not_a_list(tmp_path, frozen):
    """TC-7121 (LLR-5913.4): Portal Acme's stages become a string: the stage reader reads no
    stage, so the write records its three stages removed —
    `writer.readers_decide.stages_not_a_list`. NC compare raw lists: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    board.project_by_id("p-acme").stages = "no es una lista"
    board.save()
    assert fx.hist_lines(board.path) == W["readers_decide"]["stages_not_a_list"]


def test_tc_7121_a_stage_without_id(tmp_path, frozen):
    """TC-7121 (LLR-5913.4): a stage whose id is blank is added: the reader rejects it, so
    nothing is recorded — `writer.readers_decide.stage_without_usable_id`. NC compare raw
    dicts: a `stage_added`: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    board.project_by_id("p-acme").stages.append(
        {"id": "  ", "name": "Sin id", "start": "2027-02-01", "end": "2027-02-05",
         "state": "planned"})
    board.save()
    assert fx.hist_lines(board.path) == W["readers_decide"]["stage_without_usable_id"]


def test_tc_7121_an_entry_of_unknown_kind(tmp_path, frozen):
    """TC-7121 (LLR-5913.4): an entry of kind `chisme` (not an entry kind) is added: the entry
    reader rejects it — `writer.readers_decide.entry_unknown_kind` (nothing). NC compare raw
    entries: an `entry_added`: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    acme = board.project_by_id("p-acme")
    assert "chisme" not in C["entry_kinds"]
    acme.extra["entries"] = acme.extra["entries"] + [
        {"id": "e-x1", "stage": "s-dev", "kind": "chisme", "at": EX["today"], "text": "x",
         "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None}]
    board.save()
    assert fx.hist_lines(board.path) == W["readers_decide"]["entry_unknown_kind"]


def test_tc_7121_entries_over_1000(tmp_path, frozen):
    """TC-7121 (LLR-5913.4): Portal Acme's entries grow to
    `writer.readers_decide.entries_over_max.stored` (1,001, over `entries.ENTRIES_MAX`): the
    reader reads none, so the one entry `e-rb1` is recorded removed — `entries_over_max.lines`.
    NC compare raw lists: 1,000 `entry_added`: RED."""
    seam()
    from taskboard import entries
    board = fx.load_fixture(tmp_path)
    acme = board.project_by_id("p-acme")
    acme.extra["entries"] = acme.extra["entries"] + [
        {"id": f"e-n{i:04d}", "stage": "s-dev", "kind": "note", "at": EX["today"], "text": "n",
         "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None}
        for i in range(entries.ENTRIES_MAX)]
    assert len(acme.extra["entries"]) == W["readers_decide"]["entries_over_max"]["stored"]
    board.save()
    assert fx.hist_lines(board.path) == W["readers_decide"]["entries_over_max"]["lines"]


# =========================================================================== #
# HLR-5914 — one entry leaves and another arrives in the same write
# =========================================================================== #
def test_tc_7123_one_entry_leaves_one_arrives(tmp_path, frozen):
    """TC-7123 (LLR-5914.2, partial; R-E4-B9-11): in ONE write Portal Acme's one entry `e-rb1`
    leaves and the `t:` entry `e-t1` (`_entry_task_write`'s dict) takes its place — the list
    keeps its length. The write records the arrival, then the departure: `routes.entry_task.
    lines[1]` (`entry_added` e-t1), then `writer.readers_decide.entries_over_max.lines[0]`
    (`entry_removed` e-rb1), in `changes`' order (added, then removed). Entries are compared by
    id: a swap is two changes, not none.
    NC entries compared by count, not id: nothing written: RED."""
    seam()
    board = fx.load_fixture(tmp_path)
    acme = board.project_by_id("p-acme")
    added = json.loads(ROUTES["entry_task"]["lines"][1])
    removed = json.loads(W["readers_decide"]["entries_over_max"]["lines"][0])
    assert [e["id"] for e in acme.extra["entries"]] == [removed["entry"]]
    acme.extra["entries"] = [
        {"id": added["entry"], "stage": added["stage"], "kind": added["to"],
         "at": EX["today"], "text": "Configurar sandbox", "owner": None, "next": None,
         "stakeholders": [], "parent": added["parent"], "task_id": None}]
    board.save()
    assert fx.hist_lines(board.path) == [ROUTES["entry_task"]["lines"][1],
                                         W["readers_decide"]["entries_over_max"]["lines"][0]]


def _project_hostile(tmp_path):
    board = fx.load_fixture(tmp_path)
    acme = board.project_by_id("p-acme")
    acme.status = "terminado"
    acme.due_date = "mañana"
    assert "terminado" not in C["project_statuses"]
    board.save()
    return board


def test_tc_7166_a_status_outside_the_statuses_writes_nothing(tmp_path, frozen):
    """TC-7166 (LLR-5913.5, partial): Portal Acme's status set to `terminado` (outside
    `models.PROJECT_STATUSES`) in memory, then a write: no `status` record — the write is
    `routes.project_hostile.lines`. NC record any status change: a `status` to `terminado`:
    RED."""
    seam()
    board = _project_hostile(tmp_path)
    lines = fx.hist_lines(board.path)
    assert lines == ROUTES["project_hostile"]["lines"]
    assert not any(json.loads(ln)["kind"] == "status" for ln in lines)


def test_tc_7167_a_due_that_does_not_read_is_null(tmp_path, frozen):
    """TC-7167 (LLR-5913.6, partial): Portal Acme's due set to `mañana` (not a day): one
    `project_date` record to null — `routes.project_hostile.lines[0]`. NC write the raw
    value: `to` `mañana`: RED."""
    seam()
    board = _project_hostile(tmp_path)
    lines = fx.hist_lines(board.path)
    assert lines[0] == ROUTES["project_hostile"]["lines"][0]
    rec = json.loads(lines[0])
    assert rec["kind"] == "project_date" and rec["field"] == "due" and rec["to"] is None


# =========================================================================== #
# E5-B9-1 (batch 2026-12-18-batch-02 E5 fix pass, `00-e5-rulings.md`): LLR-5911.7 and
# LLR-5911.8 hold for every record, not only the diffed ones. An id that is not a recordable
# id (a hand-edited board, a teammate's file) never empties the board's log for the other
# tasks, and the explicit records (the birth, the deletion, a move's `board` record) skip it
# as the diffed ones do — so no 70 KB line, no dict of text, nothing R2's reader must skip.
# =========================================================================== #
def test_tc_e5_b9_1_an_unhashable_id_never_empties_the_log(tmp_path, frozen):
    """TC-E5-B9-1 (LLR-5911.7/4): a task whose id is a list (`["x"]`, a hand-edited board)
    beside `t-api`; `t-api`'s due changes: the write is exactly what the same change writes on
    the board without the odd task, and no failure is noted. NC test membership before the
    id rule (`tid not in tasks` first): the snapshot raises `TypeError`, the board logs
    nothing: RED."""
    from taskboard.models import Task
    seam()
    plain = fx.load_fixture(tmp_path, name="plain")
    plain.task_by_id("t-api").due_date = "2027-01-15"
    plain.save()
    want = fx.hist_lines(plain.path)
    assert len(want) == 1 and json.loads(want[0])["task"] == "t-api"

    def add(projects, tasks):
        tasks.append(Task("Rara", "p-acme", "Backlog", id=["x"]))

    f0 = failures()
    board = fx.load_fixture(tmp_path, name="odd", mutate=add)
    assert any(t.id == ["x"] for t in board.tasks)
    board.task_by_id("t-api").due_date = "2027-01-15"
    board.save()
    assert fx.hist_lines(board.path) == want
    assert failures() == f0


def test_tc_e5_b9_1_no_birth_or_deletion_of_an_unrecordable_id(tmp_path, frozen):
    """TC-E5-B9-1 (LLR-5911.7/5): a task added with a `constants.id_max` + 1 character id
    (`Board.add_task`) and the 65-character task of the hostile board deleted
    (`Board.delete_task`): no line at all, so the every-kind reader skips nothing. NC write
    the explicit records verbatim: a birth and a `deleted` line holding the long ids, each
    skipped by the every-kind view as damaged: RED."""
    from taskboard.models import Task
    seam()
    board, _lst = _hostile_board(tmp_path)
    born = "b" * (C["id_max"] + 1)
    board.add_task(Task("Nacida", "p-acme", "Backlog", id=born))
    board.delete_task(LONG_ID)
    assert board.task_by_id(LONG_ID) is None and board.task_by_id(born) is not None
    assert fx.hist_lines(board.path) == []
    read = fx.need("taskboard.history", "read")
    assert read(board.path, every_kind=True) == ([], 0)
