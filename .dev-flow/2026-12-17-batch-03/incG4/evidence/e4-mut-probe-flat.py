"""Probe for the LLR-5738.3 survivor: does a control/newline in a STAGE or PROJECT name
(not the entry text) reach a row when `_entry_flat` does not flatten?"""
import json, sys, tempfile
from datetime import date
from pathlib import Path
sys.path.insert(0, "/tmp/incG4-mut-slfM/tree")
from taskboard import views, models
d = Path(tempfile.mkdtemp())
entry = {"id": "n1", "stage": "s1", "kind": "note", "at": "2026-12-09", "text": "Fix bug now",
         "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None}
proj = {"id": "p1", "name": "Portal\tAcme\nDos", "color": "sky",
        "stages": [{"id": "s1", "name": "Integra\nción\x07"}], "entries": [entry]}
(d / "b.json").write_text(json.dumps({"projects": [proj], "tasks": []}), encoding="utf-8")
b = models.Board.load(d / "b.json")
p = b.projects[0]
print("stored project name:", repr(p.name), "| stages:", [repr(s.name) for s in models.project_stages(p)])
today = date(2026, 12, 17)
def show(tag):
    row = views.present_entry_row(p, views.project_entries(p)[0], today, 118, project_suffix=True)
    data = views.present_entries_data(b, ("p1",), today)["p1"][0]
    print(tag, "frame row has newline/control:", any(ord(c) < 0x20 for c in row), "| deck row:", repr(data))
show("pristine:")
views._entry_flat = lambda v: "" if v is None else str(v)       # the LLR-5738.3 mutant
show("mutant:  ")
