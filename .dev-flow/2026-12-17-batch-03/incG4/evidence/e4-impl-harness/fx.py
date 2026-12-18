"""Fixture G / P as real Board objects, read from compute_examples.py's own fixture
block (exec of its source slice — nothing retyped, the script itself never runs)."""
import json, sys, re
from dataclasses import dataclass, asdict
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

WT = Path("/home/javierg/github/taskboard-wt/g4-impl")
sys.path.insert(0, str(WT))
EX = WT / ".dev-flow/2026-12-17-batch-03/incG4/examples"
X = json.loads((EX / "examples.json").read_text(encoding="utf-8"))
src = (EX / "compute_examples.py").read_text(encoding="utf-8")
a = src.index("class Stage(NamedTuple):")
b = src.index("# --------------------------------------------------------------------------- #\n# pure mirrors")
ns = {"NamedTuple": NamedTuple, "dataclass": dataclass, "date": date}
exec(src[a:b], ns)
c = src.index("SMALL_P1 = ProjectFx(")
d = src.index("def view3_rows")
exec(src[c:d], ns)
for name in ("HOSTILE_TEXT", "BS_TEXT", "CONTROL_TEXT", "WIDE_TEXT"):
    m = re.search(rf"^{name} = (.*)$", src, re.M)
    ns[name] = eval(m.group(1))
def _stmt(start, end):
    i = src.index(start); exec(src[i:src.index(end, i)], ns)
_stmt("HOSTILE_PROJECT = ProjectFx(", "_hostile_row =")
_stmt("_bs_stages = ", "_bs_row =")
_stmt("_control_project = ProjectFx(", "CONTROL = {")
_stmt("_wide_project = ProjectFx(", "WIDE = {}")
FX = ns
TODAY = date(2026, 12, 17)

from taskboard.models import Board, Project, Task   # noqa: E402
import taskboard                                       # noqa: E402


def project(fx, tasks=True):
    stages = [{"id": s.id, "name": s.name, "start": s.start, "end": s.end, "state": s.state,
               "closed": None} for s in fx.stages]
    ents = [{"id": e.id, "stage": e.stage, "kind": e.kind, "at": e.at, "text": e.text,
             "owner": e.owner, "next": e.next, "stakeholders": list(e.stakeholders),
             "parent": e.parent, "task_id": e.task_id} for e in fx.entries]
    p = Project(name=fx.name, color="sky", id=fx.id, stages=stages,
                extra={"entries": ents} if ents else {})
    return p


def board(bfx, path):
    projects = [project(p) for p in bfx.projects]
    tasks = []
    for p in projects:
        tasks.append(Task(title="Pasarela de pagos" if p.id == "p-portal" else f"Trabajo {p.name}",
                          project_id=p.id, phase="Doing",
                          start_date=(TODAY - timedelta(days=5)).isoformat(),
                          due_date=(TODAY + timedelta(days=6)).isoformat(), id=f"t-{p.id}"))
        tasks.append(Task(title=f"Segunda {p.name}", project_id=p.id, phase="Next",
                          start_date=(TODAY + timedelta(days=1)).isoformat(),
                          due_date=(TODAY + timedelta(days=12)).isoformat(), id=f"t2-{p.id}"))
    return Board(projects, tasks, Path(path))
