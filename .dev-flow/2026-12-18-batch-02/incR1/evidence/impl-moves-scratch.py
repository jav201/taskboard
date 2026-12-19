import json, sys
sys.path.insert(0, "/home/javierg/github/taskboard-wt/r1-impl/tests")
import test_boards_move as tm
from test_boards_move import home, _pair, DAY
from taskboard.boards import move_plan, move_project, peek_board, move_task, task_move_plan
from taskboard.models import Board

def test_project_move_lines(home):
    src_p, dst_p = _pair(home)
    ev = [{"task": "tr3", "from": None, "to": "Doing", "at": "2026-12-01T09:00:00"},
          {"kind": "date", "task": "t-gone", "project": "pmr", "field": "due", "from": None, "to": "2026-12-20", "at": "2026-12-02T09:00:00"},
          {"kind": "project_date", "project": "pmr", "field": "due", "from": None, "to": "2027-01-01", "at": "2026-12-02T09:10:00"},
          {"kind": "date", "task": "tw1", "project": None, "field": "due", "from": None, "to": "2026-12-20", "at": "2026-12-02T09:20:00"},
          {"task": "tw2", "from": None, "to": "Next", "at": "2026-12-03T09:00:00"}]
    (src_p.parent / "history.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev), encoding="utf-8")
    src, dst = Board.load(src_p), peek_board(dst_p)
    plan = move_plan(src, dst, "pmr", set(), set())
    new_src, steps = move_project(src, dst, "pmr", plan, DAY, ("Main", "Client · Retail RAG"))
    s = (src_p.parent / "history.jsonl").read_text().splitlines()
    d = (dst_p.parent / "history.jsonl").read_text().splitlines()
    print(steps)
    assert [json.loads(x).get("task") for x in s] == ["tw1", "tw2"]
    assert [json.loads(x).get("task", "-") for x in d[:3]] == ["tr3", "t-gone", "-"]
    last = json.loads(d[-1])
    assert last["kind"] == "board" and "task" not in last and last["project"] == "pmr" and last["to"] == "Client \u00b7 Retail RAG"
    assert d[-1].isascii()
    assert "moved the history lines" in steps and not any("board" in x for x in steps[-1:])

def test_task_move(home):
    src_p, dst_p = _pair(home)
    src, dst = Board.load(src_p), peek_board(dst_p)
    tid = next(t.id for t in src.tasks if t.project_id is None) if any(t.project_id is None for t in src.tasks) else src.tasks[0].id
    plan = task_move_plan(src, dst, tid, set(), set())
    new_src, steps = move_task(src, dst, tid, None, plan, DAY, ("Main", "Client"))
    d = (dst_p.parent / "history.jsonl").read_text().splitlines()
    print(d)
    last = json.loads(d[-1])
    assert last["kind"] == "board" and last["task"] == tid and last["project"] is None and last["from"] == "Main"
