"""incR1 (batch 2026-12-18-batch-02) — moves between boards in the action log (I-R1-1, accepted
by R-E1-B9-2): `boards.move_project` / `boards.move_task` under `tmp_path`.

HLR-5915 · LLR-5915.1..5915.3, LLR-5910.2 · AT-5915 · TC-7101, TC-7124..7126.

Why these matter: a project that changes board must take its whole history with it — its
tasks' lines and every kind line of the project, a deleted task's slip included (E3-R1-7) —
and the target must say where it came from with one `board` record, or R2's postmortem on
the target loses the project's past.

The source is the examples' fixture board (`Main`), its history `moves.source_history`; the
target is an empty board in its own folder (`Client · Retail RAG`, `moves.project_move.
names`). Every expected line is read from `examples.json` `moves`. On base the move writes no
`board` record and moves only task lines, so each node fails RED on its own (a lazy seam
first, then the lines).
"""
from __future__ import annotations

import json

import history_fixture as fx
from history_fixture import frozen, no_clipboard, r1_history_state  # noqa: F401

MV = fx.EX["moves"]
PM = MV["project_move"]
TM = MV["task_move"]


def _boards(tmp_path):
    """Main (the fixture, its history `moves.source_history`) and an empty target board in
    another folder, both on disk."""
    from taskboard.models import Board
    src_p = fx.build_fixture(tmp_path / "main" / "board.json")
    fx.hist_path(src_p).write_bytes(b"".join(ln.encode("ascii") + b"\n"
                                             for ln in MV["source_history"]))
    dst_p = tmp_path / "boards" / "client-retail-rag" / "board.json"
    dst_p.parent.mkdir(parents=True)
    Board([], [], dst_p, fx.board_settings()).save()
    return src_p, dst_p


def _move_project(tmp_path):
    from taskboard.boards import move_plan, move_project, peek_board
    from taskboard.models import Board
    src_p, dst_p = _boards(tmp_path)
    src, dst = Board.load(src_p), peek_board(dst_p)
    plan = move_plan(src, dst, PM["project"], set(), set())
    assert plan.refusal is None, plan.refusal
    new_src, steps = move_project(src, dst, PM["project"], plan, fx.TODAY.isoformat(),
                                  tuple(PM["names"]))
    return src_p, dst_p, new_src, steps


def _move_task(tmp_path):
    from taskboard.boards import move_task, peek_board, task_move_plan
    from taskboard.models import Board
    src_p, dst_p = _boards(tmp_path)
    src, dst = Board.load(src_p), peek_board(dst_p)
    plan = task_move_plan(src, dst, TM["task"], set(), set())
    assert plan.refusal is None, plan.refusal
    new_src, steps = move_task(src, dst, TM["task"], TM["target_project"], plan,
                               fx.TODAY.isoformat(), tuple(PM["names"]))
    return src_p, dst_p, new_src, steps


def seam():
    return fx.need("taskboard.history", "append_records")


def test_at_5915_a_project_and_its_history_change_board(tmp_path, frozen):
    """AT-5915 (HLR-5915): Portal Acme moves from Main to Client · Retail RAG: the source keeps
    `moves.project_move.source_after` (an Inbox task's line, another project's line), the
    target holds `target_after` — the project's moved lines (its tasks' legacy line, its kind
    lines with and without a task, a deleted task's slip and deletion) and one `board` record
    last; the steps of HLR-2206 still run (the history lines moved, the move logs written)."""
    seam()
    src_p, dst_p, new_src, steps = _move_project(tmp_path)
    assert PM["project"] not in {p.id for p in new_src.projects}
    assert fx.hist_lines(src_p) == PM["source_after"]
    assert fx.hist_lines(dst_p) == PM["target_after"]
    assert "moved the history lines" in steps and steps[-1] == "wrote the move logs"


def test_tc_7101_board_record_has_task_only_for_a_task_move(tmp_path, frozen):
    """TC-7101 (LLR-5910.2): the `board` record of a project move has no `task` key (its keys
    `constants.kinds.board` without `task`); a task move's has `task` (all the table's keys).
    NC `task: null` written on the project move's record: the keys differ: RED."""
    seam()
    keys = fx.C["kinds"]["board"]
    _s, dst_p, _n, _st = _move_project(tmp_path / "project")
    last = json.loads(fx.hist_lines(dst_p)[-1])
    assert list(last) == [k for k in keys if k != "task"]
    _s, dst_t, _n, _st = _move_task(tmp_path / "task")
    last = json.loads(fx.hist_lines(dst_t)[-1])
    assert list(last) == keys and last["task"] == TM["task"]


def test_tc_7124_project_move_board_record_last(tmp_path, frozen):
    """TC-7124 (LLR-5915.1): after a project move the target's last history line is the
    `board` record `moves.project_move.target_after[-1]` (`project`, `from` the source's name,
    `to` the target's, ASCII), and the source's file holds no `board` record. NC the record in
    the source's file: RED."""
    seam()
    src_p, dst_p, _n, _st = _move_project(tmp_path)
    assert fx.hist_lines(dst_p)[-1] == PM["target_after"][-1]
    assert fx.hist_bytes(dst_p).isascii()
    assert not any(json.loads(ln).get("kind") == "board" for ln in fx.hist_lines(src_p))


def test_tc_7125_task_move_board_record(tmp_path, frozen):
    """TC-7125 (LLR-5915.2): `O` on Llamar a Globex to the target's Inbox (`target_project`
    null): the target's last history line is `moves.task_move.record_line`, after the task's
    own moved line. NC `project` = the source project: RED."""
    seam()
    src_p, dst_p, _n, _st = _move_task(tmp_path)
    lines = fx.hist_lines(dst_p)
    assert lines[-1] == TM["record_line"]
    moved = [ln for ln in MV["source_history"] if json.loads(ln).get("task") == TM["task"]]
    assert lines == moved + [TM["record_line"]]
    assert all(ln not in fx.hist_lines(src_p) for ln in moved)


def test_tc_7125_task_move_between_two_projects(tmp_path, frozen):
    """TC-7125 (LLR-5915.2, the mutfix arm; R-E4-B9-11): a task of a real project — Pruebas,
    of Portal Acme — moves into ANOTHER real project on the target (Sitio Initech, the
    fixture's own project copied onto the target board). The target's last history line is
    `moves.task_move.record_line` with this move's `task` and `project` = the TARGET project
    (`{task, project: <the target project>, from, to}`), never the source's. The Inbox arm
    above cannot show the NC: there the source and target projects are both null.
    NC `project` = the source project: `p-acme`: RED."""
    seam()
    import copy
    from taskboard.boards import move_task, peek_board, task_move_plan
    from taskboard.models import Board
    src_p, dst_p = _boards(tmp_path)
    src = Board.load(src_p)
    task = next(t for t in src.tasks if t.title == "Pruebas")
    target = copy.deepcopy(next(p for p in src.projects if p.name == "Sitio Initech"))
    assert task.project_id is not None and task.project_id != target.id
    Board([target], [], dst_p, fx.board_settings()).save()
    dst = peek_board(dst_p)
    plan = task_move_plan(src, dst, task.id, set(), set())
    assert plan.refusal is None, plan.refusal
    move_task(src, dst, task.id, target.id, plan, fx.TODAY.isoformat(), tuple(PM["names"]))
    want = json.loads(TM["record_line"])
    want.update(task=task.id, project=target.id)
    assert fx.hist_lines(dst_p)[-1] == json.dumps(want)


def test_tc_7126_the_source_keeps_other_lines(tmp_path, frozen):
    """TC-7126 (LLR-5915.3): after the project move the source's history holds exactly
    `moves.project_move.source_after` (2 lines: the Inbox task's kind line and Sitio
    Initech's). NC move every kind line: RED."""
    seam()
    src_p, _d, _n, _st = _move_project(tmp_path)
    assert fx.hist_lines(src_p) == PM["source_after"]


def test_tc_7126_the_projects_lines_follow_it(tmp_path, frozen):
    """TC-7126 (LLR-5915.3): the target holds `moves.project_move.target_after` (7 lines: 6
    moved and the `board` record), not the shipped matcher's `nc_task_only_target`. NC the
    shipped task-only matcher: 2 lines: RED."""
    seam()
    _s, dst_p, _n, _st = _move_project(tmp_path)
    lines = fx.hist_lines(dst_p)
    assert lines == PM["target_after"]
    assert lines != PM["nc_task_only_target"]


def test_tc_7126_a_deleted_tasks_slip_follows_the_project(tmp_path, frozen):
    """TC-7126 (LLR-5915.3, E3-R1-7): the deleted task's due slip and its deletion
    (`moves.project_move.deleted_task_lines_follow`, a task no longer on the board) are in the
    target and gone from the source; the target is not E1's task-less rule's
    `nc_taskless_only_target`. NC E1's rule: the deleted task's lines stay behind: RED."""
    seam()
    src_p, dst_p, _n, _st = _move_project(tmp_path)
    target, source = fx.hist_lines(dst_p), fx.hist_lines(src_p)
    for ln in PM["deleted_task_lines_follow"]:
        assert ln in target and ln not in source
    assert target != PM["nc_taskless_only_target"]
