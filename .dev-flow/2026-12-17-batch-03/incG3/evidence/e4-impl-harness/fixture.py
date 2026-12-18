"""Throwaway harness (outside the repo): the stages prototype fixture in the
product's storage (Project.stages, Task.stage, I-G2-1 entries, people email).
Run ONLY with a throwaway HOME. Imports the worktree's taskboard."""
from __future__ import annotations

import ast
import json
import os
import sys
from datetime import date, datetime
from pathlib import Path

WT = Path("/home/javierg/github/taskboard-wt/g3-impl")
sys.path.insert(0, str(WT))
assert os.environ["HOME"].startswith("/tmp"), os.environ["HOME"]
Path.home = classmethod(lambda cls: Path(os.environ["HOME"]))  # type: ignore

COMMON = Path("/home/javierg/github/taskboard/prototypes/stages/common.py")
EXJ = WT / ".dev-flow/2026-12-17-batch-03/incG3/examples/examples.json"
EX = json.loads(EXJ.read_text(encoding="utf-8"))
TODAY = date(2026, 12, 17)

_tree = ast.parse(COMMON.read_text(encoding="utf-8"))
_keep = []
for n in _tree.body:
    if isinstance(n, ast.FunctionDef) and n.name in ("D", "T", "B", "N", "K"):
        _keep.append(n)
    elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
            and n.targets[0].id in ("BOARDS", "PEOPLE", "PROJECTS", "PHASES"):
        _keep.append(n)
NS: dict = {}
exec(compile(ast.Module(body=_keep, type_ignores=[]), str(COMMON), "exec"), NS)
BOARDS, PEOPLE, PROJECTS, PHASES = NS["BOARDS"], NS["PEOPLE"], NS["PROJECTS"], NS["PHASES"]
D = NS["D"]

from taskboard import models  # noqa: E402

LINKS = models.LINKS_MIGRATION
MILES = models.MILESTONES_MIGRATION


def entries_for(p):
    out = []
    for e in p["entries"]:
        kind = {"block": "roadblock", "note": "note", "task": "task"}[e["kind"]]
        out.append({"id": e["id"], "stage": e["stage"], "kind": kind, "at": e["date"],
                    "text": e["text"], "owner": e.get("owner") if kind == "roadblock" else None,
                    "next": e.get("next") if kind == "roadblock" else None,
                    "stakeholders": list(e.get("people", [])), "parent": None,
                    "task_id": e.get("task") if kind == "task" else None})
        if kind == "roadblock":
            for i, f in enumerate(e.get("follow", [])):
                out.append({"id": f"{e['id']}-f{i + 1}", "stage": e["stage"], "kind": "followup",
                            "at": f["date"], "text": f["text"], "owner": None, "next": None,
                            "stakeholders": [], "parent": e["id"], "task_id": None})
            if e.get("resolved"):
                r = e["resolved"]
                out.append({"id": f"{e['id']}-r", "stage": e["stage"], "kind": "resolved",
                            "at": r["date"], "text": r["text"], "owner": None, "next": None,
                            "stakeholders": [], "parent": e["id"], "task_id": None})
    return out


def stage_state(p, s):
    ts = [t for t in p["tasks"] if t["stage"] == s[0]]
    start = D(s[2])
    if ts and all(t["phase"] == "Done" for t in ts) and date.fromisoformat(start) <= TODAY:
        return "done"
    return "active" if date.fromisoformat(start) <= TODAY else "planned"


def board_raw(bid, mutate=None):
    raw = {"phases": PHASES, "projects": [], "tasks": [],
           "settings": {"migrations": {"links": LINKS, "milestones": MILES},
                        "seen_view_renumber_2026_07": True,
                        "calendar": {"weekend": [5, 6], "countries": []}}}
    for p in PROJECTS[bid]:
        stages = []
        for s in p["stages"]:
            st = stage_state(p, s)
            rec = {"id": s[0], "name": s[1], "start": D(s[2]), "end": D(s[3]), "state": st}
            if st == "done":
                rec["closed"] = D(s[4]) if len(s) > 4 else D(s[3])
            stages.append(rec)
        raw["projects"].append({"id": p["id"], "name": p["name"], "color": p["color"],
                                "tags": p["tags"], "start_date": p["start"], "due_date": p["due"],
                                "stages": stages, "entries": entries_for(p)})
        for t in p["tasks"]:
            raw["tasks"].append({"id": t["id"], "title": t["title"], "project_id": p["id"],
                                 "phase": t["phase"], "priority": t["prio"],
                                 "start_date": D(t["s"]), "due_date": D(t["e"]),
                                 "blocked": t["blocked"], "milestone": t["milestone"],
                                 "stage": t["stage"]})
    if mutate:
        mutate(raw)
    return raw


def build(root: Path, mutate=None) -> Path:
    base = Path(root) / ".taskboard"
    base.mkdir(parents=True, exist_ok=True)
    rels = {}
    for bid, name, colour, rel in BOARDS:
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(board_raw(bid, (mutate or {}).get(bid)), indent=2,
                                   ensure_ascii=False), encoding="utf-8")
        rels[bid] = path
    now = datetime.now().isoformat(timespec="minutes")
    reg = {"version": 1, "last": "dev",
           "boards": [{"id": bid, "name": name, "color": colour,
                       "path": str(rels[bid].resolve()), "last_opened": now, "archived": False}
                      for bid, name, colour, _rel in BOARDS]}
    (base / "boards.json").write_text(json.dumps(reg, indent=2, ensure_ascii=False),
                                      encoding="utf-8")
    (base / "people.json").write_text(json.dumps(
        {"version": 1, "people": [{"id": h, "name": n, "role": r, "note": no, "email": em}
                                  for h, n, r, no, em in PEOPLE]}, ensure_ascii=False),
        encoding="utf-8")
    (base / "marks.json").write_text(json.dumps({"version": 1, "marks": []}), encoding="utf-8")
    return base / "boards.json"


def freeze():
    """Freeze today to 2026-12-17 in the modules that read it."""
    from taskboard import app as app_mod, models as m, views as v, strip as s, entries as en
    class _Today(date):
        @classmethod
        def today(cls):
            return TODAY
    for mod in (app_mod, m, v, s):
        mod.date = _Today
    app_mod.grab_clipboard_text = lambda: None
    app_mod.stash_clipboard_text = lambda text=None: text is not None
    app_mod.grab_clipboard_image = lambda: None
    return _Today
