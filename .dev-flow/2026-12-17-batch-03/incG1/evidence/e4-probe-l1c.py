"""LLR-5709.1: the presentation frame with and without stages."""
import json, os, sys, tempfile
from datetime import date
from pathlib import Path
os.environ["HOME"] = tempfile.mkdtemp(prefix="g1-l1c-")
ROOT = Path(sys.argv[1]); sys.path.insert(0, str(ROOT))
from taskboard.models import Board, Project, Task
from taskboard.views import PRESENT_VIEWS, render_present
EX = json.loads((ROOT / ".dev-flow/2026-12-17-batch-03/incG1/examples/examples.json").read_text())
TODAY = date(2026, 12, 17); tmp = Path(tempfile.mkdtemp())
def mk(on):
    return Board([Project("Portal", id="p1", stages=EX["stored_shape"]["with_stages"]["stages"] if on else [], start_date="2026-11-16", due_date="2026-12-31")],
                 [Task("Diseñar", project_id="p1", id="t1", stage="s2" if on else None, start_date="2026-12-01", due_date="2026-12-11"),
                  Task("Probar", project_id="p1", id="t2", stage="s3" if on else None, phase="Doing", due_date="2026-12-20")], tmp / "b.json")
for view in PRESENT_VIEWS:
    a = render_present(mk(True), "p1", None, TODAY, 118, 30, view=view)
    b = render_present(mk(False), "p1", None, TODAY, 118, 30, view=view)
    print("HELD" if (a.plain, a.spans) == (b.plain, b.spans) else "FAIL", f"LLR-5709.1 presentation ({view}) frame identical with/without stages")
