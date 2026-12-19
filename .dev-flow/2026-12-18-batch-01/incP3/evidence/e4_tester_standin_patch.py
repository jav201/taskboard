"""Throwaway stand-in for P2+P3 (NOT the implementation): used only to dry-run P3's tests.
Run on a fresh copy of the worktree at /tmp/p3standin (taskboard, tests, .dev-flow, docs, README)."""
from pathlib import Path
R = Path("/tmp/p3standin")

def sub(rel, old, new, count=1):
    p = R / rel; s = p.read_text(encoding="utf-8")
    assert s.count(old) >= 1, (rel, old[:60])
    s = s.replace(old, new, count); p.write_text(s, encoding="utf-8")

# keymap: p -> plan, Q -> add_project
sub("taskboard/keymap.py", 'Key("p", "p", "add_project", "New proj", group="misc", bar=False),',
    'Key("p", "p", "plan", "Plan", group="misc", bar=False),\n    Key("Q", "Q", "add_project", "New proj", group="misc", bar=False),')
# strings
sub("taskboard/modals.py", "No projects yet — press esc, then p to add one.", "No projects yet — press esc, then Q to add one.")
for f in ("taskboard/views.py",):
    s = (R/f).read_text(encoding="utf-8")
    import re
    s = re.sub(r"press '?p'? to add", "press 'Q' to add", s)
    (R/f).write_text(s, encoding="utf-8")
sub("taskboard/modals.py", "class ConfirmModal(ButtonKeysMixin, ModalScreen[bool]):", '''def quit_question(names):
    from .views import _plain_line
    if len(names) == 1:
        return f"A plan draft waits for {_plain_line(names[0])} — quit anyway?"
    shown = [_plain_line(n) for n in names[:3]]
    more = ", …" if len(names) > 3 else ""
    return f"{len(names)} plan drafts wait ({', '.join(shown)}{more}) — quit anyway?"


class ConfirmModal(ButtonKeysMixin, ModalScreen[bool]):''')

# README rows
import json
EX = json.loads((R/".dev-flow/2026-12-18-batch-01/incP3/examples/examples.json").read_text(encoding="utf-8"))
rd = EX["readme"]
sub("README.md", rd["row_replaced"], "\n".join(rd["rows"]))
sub("README.md", rd["key_reference_cell"]["before"], rd["key_reference_cell"]["after"])
sub("README.md", rd["projects_prose"]["before"], rd["projects_prose"]["after"])
ex0 = json.loads((R/".dev-flow/2026-12-18-batch-01/incP0/examples/examples.json").read_text(encoding="utf-8"))
sub("README.md", rd["rows"][1], rd["rows"][1] + "\n" + ex0["keys"]["readme_row"])   # P0's `y` row (the integrator's)

# plan_view.py
(R/"taskboard/plan_view.py").write_text('''from __future__ import annotations
from datetime import date
from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import Static, TextArea
from . import models, plan
from .ribbon import Ribbon, StatusRow


class PlanView(Screen[None]):
    BINDINGS = [Binding("ctrl+s", "keep", "Keep", priority=True),
                Binding("escape", "close", "Close", priority=True)]

    def __init__(self, project_id, board_path, draft):
        super().__init__()
        self.project_id, self.board_path, self.draft = project_id, board_path, draft

    def compose(self) -> ComposeResult:
        yield Static("plan", id="plan-head")
        yield TextArea(self.draft or "", soft_wrap=False, id="plan-field")
        yield Ribbon(id="ribbon")
        yield StatusRow(id="statusrow")

    def on_mount(self):
        a = self.query_one(TextArea); a.focus(); a.move_cursor(a.document.end)

    def on_text_area_changed(self, event):
        app = self.app
        key = (self.board_path, self.project_id)
        entry = app.plan_drafts.get(key, {})
        p = app._real_board().project_by_id(self.project_id)
        entry.update({"text": self.query_one(TextArea).text,
                      "project": entry.get("project") or (p.name if p else "")})
        app.plan_drafts[key] = entry

    def action_close(self):
        self.app.pop_screen()

    def action_keep(self):
        app = self.app
        text = self.query_one(TextArea).text
        today = date.today()
        pt = plan.read_plan(text, today)
        if pt.problems:
            n, m = pt.problems[0]
            msg = f"Nothing kept — line {n}: {m}"
            if len(pt.problems) > 1:
                msg += f" (and {len(pt.problems) - 1} more lines not read)"
            app.notify(msg, title="Plan", severity="warning", markup=False); return
        if not pt.steps:
            app.notify("Nothing kept — the plan has no stages yet.", title="Plan", severity="warning", markup=False); return
        board = app._real_board()
        quads = [(app.board_id or str(board.path), "open", board, models.board_calendar(board))]
        for e in app.registry.active():
            if e.path == str(board.path):
                continue
            b, _ = __import__("taskboard.app", fromlist=["read_board_quiet"]).read_board_quiet(e.path)
            if b is not None:
                quads.append((e.id, e.name, b, models.board_calendar(b)))
        fin = plan.finished_stages(quads)
        sizes = [plan.size_of(s, fin, app.board_id or str(board.path)) for s in pt.steps]
        busy = plan.busy_solo(board, self.project_id, today)
        sch = plan.schedule(pt.steps, sizes, busy, models.board_calendar(board), today, pt.deadline)
        stages, tasks = plan.plan_records(sch, self.project_id, board.phases[0])
        app.keep_plan(self.project_id, stages, tasks, text, pt.deadline, sch)
''', encoding="utf-8")

# app.py
A = "taskboard/app.py"
sub(A, "        self._undo_stack: list[dict] = []", "        self.plan_drafts: dict = {}\n        self._undo_stack: list[dict] = []")
sub(A, "                                                          AddedList, CaptureView))",
       "                                                          AddedList, CaptureView, __import__('taskboard.plan_view', fromlist=['PlanView']).PlanView))")
sub(A, "    def action_add_project(self) -> None:", '''    def action_plan(self) -> None:
        from .plan_view import PlanView
        if self._board_wide_refusal("Plan"):
            return
        if self.view_mode != "kanban":
            self.notify("The Plan opens from the kanban: press 4, select a card of the project, then p.", title="Plan", severity="warning", markup=False); return
        pid = self.focused_project_id
        if pid is None:
            t = self.selected_task
            pid = t.project_id if t is not None else None
        p = self.board.project_by_id(pid) if pid else None
        if p is None:
            self.notify("Select a card of a project, or focus a project with F, then p.", title="Plan", severity="warning", markup=False); return
        if models.project_stages(p):
            self.notify(f"{p.name} already has stages: the Plan opens on a project without stages.", title="Plan", severity="warning", markup=False); return
        key = (str(self.board.path), p.id)
        d = self.plan_drafts.get(key)
        self.push_screen(PlanView(p.id, str(self.board.path), d["text"] if d else ""))

    def waiting_drafts(self):
        from .plan_view import PlanView
        from textual.widgets import TextArea
        live = {}
        for sc in self.screen_stack:
            if isinstance(sc, PlanView):
                live[(sc.board_path, sc.project_id)] = sc.query_one(TextArea).text
        out = []
        for key, e in self.plan_drafts.items():
            t = live.get(key, e.get("text", "")).strip()
            if t and t != (e.get("kept") or "").strip():
                out.append(e.get("project", ""))
        for key, t in live.items():
            if key not in self.plan_drafts and t.strip():
                pr = self._real_board().project_by_id(key[1])
                out.append(pr.name if pr else "")
        return out

    def keep_plan(self, project_id, stages, tasks, text, deadline, sch=None):
        from .plan_view import PlanView
        from .entries import day_label, mon_d
        board = self._real_board()
        p = board.project_by_id(project_id)
        name = (self.plan_drafts.get((str(board.path), project_id)) or {}).get("project", "")
        if p is None or p.archived or models.project_stages(p):
            self.notify(f"Nothing kept — {name} is gone, archived or has stages now.", title="Plan", severity="warning", markup=False); return False
        due_before = p.due_date
        due_set = deadline is not None and (p.due_date is None or not str(p.due_date).strip())
        n_st, n_tk = len(p.stages), len(board.tasks)
        p.stages.extend(stages)
        s = models.stamp()
        for t in tasks:
            if t.created is None:
                t.created = s
        board.tasks.extend(tasks)
        if due_set:
            p.due_date = deadline.isoformat()
        try:
            board.save_atomic()
        except OSError as exc:
            del p.stages[n_st:]; del board.tasks[n_tk:]; p.due_date = due_before
            self.notify(f"Could not save the board: {exc}", title="Plan", severity="warning", markup=False); return False
        self._undo_stack.append({"plan": {"project_id": project_id, "stage_ids": [x["id"] for x in stages],
                                          "task_ids": [t.id for t in tasks], "due_set": due_set,
                                          "due_before": due_before, "due_written": p.due_date if due_set else None}})
        e = self.plan_drafts.setdefault((str(board.path), project_id), {"project": p.name})
        e["text"] = text; e["kept"] = text
        while isinstance(self.screen, PlanView):
            self.pop_screen()
        self.action_view("gantt")
        self.focused_project_id = project_id
        self.stage_sel = None
        self.refresh_view()
        fin = max(date.fromisoformat(x["end"]) for x in stages)
        nt = len(tasks)
        msg = (f"{p.name}: {len(stages)} stage{'s' if len(stages) != 1 else ''} and {nt} task{'s' if nt != 1 else ''} planned · plan finish {day_label(fin)}")
        if deadline is not None:
            if due_set:
                msg += f" · due set to {mon_d(deadline)}"
            else:
                d = parse_iso(due_before)
                shown = mon_d(d) if d else views_fit(due_before)
                msg += f" · its due date {shown} kept"
        self._outcome(msg, undo=True, title="Plan")
        return True

    def action_add_project(self) -> None:''')
sub(A, '''        while self._undo_stack:
            entry = self._undo_stack.pop()
            if "created" in entry:''', '''        while self._undo_stack:
            entry = self._undo_stack.pop()
            if "plan" in entry:
                info = entry["plan"]
                project = board.project_by_id(info["project_id"])
                if project is None:
                    continue
                sids, tids = set(info["stage_ids"]), set(info["task_ids"])
                rs = [x for x in project.stages if x.get("id") in sids]
                rt = [t for t in board.tasks if t.id in tids]
                give = info["due_set"] and project.due_date == info["due_written"]
                if not rs and not rt and not give:
                    continue
                project.stages[:] = [x for x in project.stages if x.get("id") not in sids]
                board.tasks[:] = [t for t in board.tasks if t.id not in tids]
                if give:
                    project.due_date = info["due_before"]
                d = self.plan_drafts.get((str(board.path), info["project_id"]))
                if d is not None:
                    d.pop("kept", None)
                board.save()
                done()
                n, m = len(rs), len(rt)
                self._outcome(f"Plan undone — {n} stage{'s' if n != 1 else ''} and {m} task{'s' if m != 1 else ''} removed from {project.name}", undo=False, title="Undo")
                return
            if "created" in entry:''')
sub(A, '''        self._retry_pending_once()
        self.exit()

    def _mount_board''', '''        from .modals import quit_question
        if any(isinstance(sc, ConfirmModal) and sc.confirm == "Quit" for sc in self.screen_stack):
            return
        names = self.waiting_drafts()
        if names:
            def answer(ok):
                if ok:
                    self._retry_pending_once()
                    self.exit()
            self.push_screen(ConfirmModal(quit_question(names), confirm="Quit"), answer)
            return
        self._retry_pending_once()
        self.exit()

    def _mount_board''')
sub(A, "from .views import (", "from .views import fit as _vfit, _plain_line as _vpl\nfrom .views import (")
s = (R/A).read_text(encoding="utf-8")
s = s.replace("views_fit(due_before)", "_vfit(_vpl(due_before), 12).rstrip()")
(R/A).write_text(s, encoding="utf-8")
print("patched")
