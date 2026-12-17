"""LLR-5710.6: the team push holds no email; LLR-5707 helpers at layer 0."""
import json, os, sys, tempfile
from pathlib import Path
os.environ["HOME"] = tempfile.mkdtemp(prefix="g1-l0b-")
ROOT = Path(sys.argv[1]); sys.path.insert(0, str(ROOT))
from taskboard import people
from taskboard.models import Board, Project, Task
from taskboard.team_sync import TeamState
EX = json.loads((ROOT / ".dev-flow/2026-12-17-batch-03/incG1/examples/examples.json").read_text())
tmp = Path(tempfile.mkdtemp(prefix="g1-team-"))
d = people.Directory(tmp / "people.json")
p = d.add("Ana Ruiz", "PM", "", EX["email"]["valid"]["raw"])
b = Board([Project("Shared", id="p1", stages=EX["stored_shape"]["with_stages"]["stages"])],
          [Task("Note @ana.ruiz", project_id="p1", id="t1", stage="s2", notes="ask @ana.ruiz")], tmp / "board.json")
b.save()
shared = tmp / "shared"; shared.mkdir()
ts = TeamState(shared_dir=shared, user_id="me", config={"projects": [{"id": "p1", "name": "Shared"}]})
ok = ts.push(b)
pushed = b"".join(f.read_bytes() for f in shared.iterdir())
email = EX["email"]["valid"]["clean"].encode()
print("push ok:", ok, "| files:", sorted(f.name for f in shared.iterdir()))
print("HELD" if email not in pushed else "FAIL", "LLR-5710.6 team push holds no email")
print("HELD" if email not in (tmp / "board.json").read_bytes() else "FAIL", "LLR-5710.6 board file holds no email")
print("HELD" if email in (tmp / "people.json").read_bytes() else "FAIL", "LLR-5710.6 people.json holds it")
