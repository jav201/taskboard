import sys, time, json, os
sys.path.insert(0, "/tmp/g3impl")
import fixture as fx
from pathlib import Path
root = Path(os.environ["HOME"]); fx.build(root); fx.freeze()
from taskboard import views
from taskboard.models import Board
from taskboard.people import Directory
base = root / ".taskboard"; people = Directory.load(base / "people.json").people
def load(bid, mutate=None):
    p = base / f"y-{bid}.json"; p.write_text(json.dumps(fx.board_raw(bid, mutate)), encoding="utf-8")
    b = Board.load(p); b.people = people; b.marks = {}; return b
def many_open(raw):
    p = raw["projects"][0]
    p["entries"] = [{"id": f"o{i}", "stage": "s3", "kind": "roadblock", "at": "2026-12-01", "text": f"b{i}", "owner": "ana", "next": "2026-12-10", "stakeholders": [], "parent": None, "task_id": None} for i in range(500)] + [{"id": f"f{i}", "stage": "s3", "kind": "followup", "at": "2026-12-02", "text": "x", "owner": None, "next": None, "stakeholders": [], "parent": f"o{i}", "task_id": None} for i in range(500)]
for name, b in (("fixture", load("dev")), ("500 open roadblocks", load("dev", many_open))):
    t0 = time.perf_counter()
    for _ in range(3):
        views.render_view("gantt", b, False, None, fx.TODAY, width=196, height=59, gantt_focus="p-portal", stage_rows={})
    print(name, f"{(time.perf_counter() - t0) / 3 * 1000:.0f} ms/frame")
