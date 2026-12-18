"""Probe: does the `x` deck scope carry the `task` entry of a task hidden from the
presentation (the amended HLR-4502 row: "no entry of a hidden project/task")?"""
import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, "/tmp/incG4-mut-slfM/tree")
from taskboard import views, report_html, report_deck
from taskboard.models import Board, Project, Task
today = date(2026, 12, 17)
p = Project("Alpha", "sky", id="pA")
p.extra["entries"] = [{"id": "t1", "stage": None, "kind": "task", "at": "2026-12-10",
                       "text": "HIDDEN-TASK-TITLE", "owner": None, "next": None,
                       "stakeholders": [], "parent": None, "task_id": "h1"}]
tasks = [Task(id="a1", title="shown-task", project_id="pA", phase="Doing",
              start_date="2026-12-10", due_date="2026-12-20"),
         Task(id="h1", title="HIDDEN-TASK-TITLE", project_id="pA", phase="Doing",
              start_date="2026-12-10", due_date="2026-12-20", show_in_present=False)]
b = Board([p], tasks, Path("/nonexistent/board.json"), {}, ["Backlog", "Doing", "Done"])
lanes = views.present_deck_boards(("main", "Main", "sky", b), "pA")
proxy = lanes[0][3]
print("proxy tasks:", [t.id for t in proxy.tasks])
rows = views.present_entries_data(proxy, tuple(q.id for q in proxy.projects), today)
print("deck entry rows:", rows)
d = report_html.extract(lanes, {}, {}, today, project="main:pA")
page_hidden = report_deck.render(d)
d["entries"] = {f"main:{k}": v for k, v in rows.items() if v}
page_shown = report_deck.render(d)
print("hidden title in deck, entries hidden:", "HIDDEN-TASK-TITLE" in page_hidden)
print("hidden title in deck, entries shown: ", "HIDDEN-TASK-TITLE" in page_shown)
