"""Compute the action-log examples quoted in incR1/01-requirements.md (US-5902, US-5903).

Mirrors the rules this increment requires (the shipped tree records phase moves and births
only, the birth BEFORE the board write, and its reader raises on a non-UTF-8 byte):

* the tracked state of a board (`snapshot`): per task with a recordable id (its first holder)
  the project, phase, start and due days, blocked flag and stage; per project the stages its
  shipped reader `models.project_stages` returns and the entries `entries.project_entries`
  returns;
* the records one board write carries (`changes`): the explicit records the caller passes
  (a birth, a deletion) and then the differences between the baseline and the state now, in
  the order the requirements fix; the undo flag; the legacy shape for a phase change no undo
  made;
* the writer (`line_of`, `append`): one open and one write per board write, the newline guard,
  the three `str.splitlines` breakers escaped, text cut to 200 characters, the 32 MiB cap;
* the reader (`read`): the legacy view (today's records, kind lines passed over) and the
  every-kind view (validated, normalised), damaged lines skipped and counted, bounded;
* the board move's history step with the board record and the project lines that follow it.

Each example mutates a real `models.Board` the way the app's handler does (the handler is
named), then records with the mirrored rules. TODAY is the frozen Friday 2026-12-18 and the
log's clock reads 2026-12-18T10:30:00 (NOW). Run from the worktree root:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-18-batch-02/incR1/examples/compute_examples.py`
HOME is forced to a throwaway folder before any `taskboard` import; the clipboard is never
touched; nothing under `taskboard/` or `tests/` is edited; the files written are
`examples.json` beside this script and throwaway files under a temp folder.
"""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
import time
import types
from datetime import date, datetime, timedelta
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="incr1-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import entries, history, models, views  # noqa: E402
from taskboard.models import Board, Project, Task  # noqa: E402

assert Path(models.__file__).resolve().is_relative_to(ROOT), models.__file__

TODAY = date(2026, 12, 18)                                # a Friday
assert TODAY.weekday() == 4
NOW = datetime(2026, 12, 18, 10, 30, 0)
AT = NOW.isoformat(timespec="seconds")
CREATED = "2026-12-18T10:29:59"           # a birth keeps its task's created (models' clock)
TMP = Path(tempfile.mkdtemp(prefix="incr1-files-"))

# --- the constants this increment proposes ------------------------------------
ID_MAX = 64
TEXT_MAX = 200
CAP_BYTES = 32 * 1024 * 1024
READ_MAX = 64 * 1024 * 1024
LINE_MAX = 65_536
BREAKERS = ("\x85", "\u2028", "\u2029")       # what str.splitlines breaks on and JSON leaves raw
FULL = ("history.jsonl is full (32 MiB): this change was not logged — rename the file to "
        "start a new log. The board is saved.")
NOTICE_TITLE = "Transition log"               # the shipped title (`_warn_history_error`)
KIND_PREFIX = '{"kind":'
STAGE_FIELDS = ("name", "start", "end", "state", "solo")
TASK_FIELDS = ("phase", "start", "due", "blocked", "project", "stage")
KIND_KEYS = {
    "phase": ("kind", "task", "project", "from", "to"),
    "date": ("kind", "task", "project", "field", "from", "to"),
    "blocked": ("kind", "task", "project", "from", "to"),
    "project": ("kind", "task", "project", "from", "to"),
    "stage": ("kind", "task", "project", "from", "to"),
    "deleted": ("kind", "task", "project", "from", "to"),
    "board": ("kind", "task", "project", "from", "to"),
    "stage_added": ("kind", "project", "stage", "from", "to"),
    "stage_removed": ("kind", "project", "stage", "from", "to"),
    "stage_changed": ("kind", "project", "stage", "field", "from", "to"),
    "entry_added": ("kind", "project", "stage", "entry", "parent", "from", "to"),
    "entry_removed": ("kind", "project", "stage", "entry", "parent", "from", "to"),
}
LEGACY_KEYS = ("task", "from", "to", "at")


# ============================================================================
# the mirrored rules
# ============================================================================
_BAD_ID = re.compile("[\x00-\x1f\x7f-\x9f]")


def recordable(v):
    """An id a record may name: a str of 1..64 characters, none of them a C0 control (tab and
    newline included), DEL or a C1 control."""
    return isinstance(v, str) and 1 <= len(v) <= ID_MAX and not _BAD_ID.search(v)


def id_or_none(v):
    return v if recordable(v) else None


def day(v):
    d = models.parse_iso(v) if isinstance(v, str) else None
    return d.isoformat() if d is not None else None


def text(v):
    return models.strip_controls(v)[:TEXT_MAX] if isinstance(v, str) else None


def _stage_key(raw):
    if not isinstance(raw, list):
        return type(raw).__name__
    return tuple((s.get("id"), s.get("name"), s.get("start"), s.get("end"), s.get("state"),
                  s.get("closed"), s.get("solo")) if isinstance(s, dict) else None
                 for s in raw)


def _entry_key(raw):
    if not isinstance(raw, list):
        return type(raw).__name__
    return tuple((item.get("id"), item.get("kind"), item.get("at"), item.get("stage"),
                  item.get("parent")) if isinstance(item, dict) else None for item in raw)


def snapshot(board):
    """The tracked state as raw keys, read at the board's load or build and at each write:
    per task with a recordable id (its first holder) its project, phase, start, due, blocked
    and stage values as stored; per project with a recordable id (its first holder) the stored
    values its stage reader and its entry reader read. Nothing is normalised here."""
    tasks, projects = {}, {}
    for t in board.tasks:
        tid = t.id
        if recordable(tid) and tid not in tasks:
            tasks[tid] = (t.project_id, t.phase, t.start_date, t.due_date, bool(t.blocked),
                          t.stage)
    for p in board.projects:
        if recordable(p.id) and p.id not in projects:
            extra = p.extra if isinstance(p.extra, dict) else {}
            projects[p.id] = (_stage_key(getattr(p, "stages", None)),
                              _entry_key(extra.get("entries")))
    return {"tasks": tasks, "projects": projects}


def _task_values(raw):
    project, phase, start, due, blocked, stage = raw
    return {"phase": phase if isinstance(phase, str) else None, "start": day(start),
            "due": day(due), "blocked": blocked, "project": id_or_none(project),
            "stage": models.normalise_stage_id(stage)}


def _stages_of(key):
    if not isinstance(key, tuple):
        return {}
    raw = [dict(zip(("id", "name", "start", "end", "state", "closed", "solo"), k))
           for k in key if k is not None]
    out = {}
    for st in models.normalise_stages(raw):
        out[st["id"]] = {"name": text(st["name"]), "start": st["start"], "end": st["end"],
                         "state": st["state"], "solo": st.get("solo") is True}
    return out


def _entries_of(key):
    if not isinstance(key, tuple):
        return {}
    raw = [dict(zip(("id", "kind", "at", "stage", "parent"), k)) if k is not None else 0
           for k in key]
    holder = types.SimpleNamespace(extra={"entries": raw})
    out = {}
    for e in entries.project_entries(holder):
        if recordable(e.id):
            out[e.id] = {"kind": e.kind, "stage": id_or_none(e.stage),
                         "parent": id_or_none(e.parent)}
    return out


def changes(before, after):
    """The differences, in the fixed order: tasks in board order (after) and per task the
    fields phase, start, due, blocked, project, stage; then projects in board order (after),
    per project removed stages (baseline order), added stages, changed stages (fields name,
    start, end, state, solo), added entries (stored order), removed entries (baseline order).
    Only objects held both before and after are compared; values are read (canonical days,
    the stage and entry readers) only where the raw keys differ."""
    out = []
    for tid, raw in after["tasks"].items():
        old = before["tasks"].get(tid)
        if old is None or old == raw:
            continue
        was, now = _task_values(old), _task_values(raw)
        pid = now["project"]
        if was["phase"] != now["phase"] and isinstance(now["phase"], str):
            out.append({"kind": "phase", "task": tid, "project": pid,
                        "from": was["phase"], "to": now["phase"]})
        for f in ("start", "due"):
            if was[f] != now[f]:
                out.append({"kind": "date", "task": tid, "project": pid, "field": f,
                            "from": was[f], "to": now[f]})
        if was["blocked"] != now["blocked"]:
            out.append({"kind": "blocked", "task": tid, "project": pid,
                        "from": was["blocked"], "to": now["blocked"]})
        if was["project"] != now["project"]:
            out.append({"kind": "project", "task": tid, "project": pid,
                        "from": was["project"], "to": now["project"]})
        if was["stage"] != now["stage"]:
            out.append({"kind": "stage", "task": tid, "project": pid,
                        "from": was["stage"], "to": now["stage"]})
    for pid, (skey, ekey) in after["projects"].items():
        old = before["projects"].get(pid)
        if old is None:
            continue
        if old[0] != skey:
            was_s, now_s = _stages_of(old[0]), _stages_of(skey)
            for sid, st in was_s.items():
                if sid not in now_s:
                    out.append({"kind": "stage_removed", "project": pid, "stage": sid,
                                "from": dict(st), "to": None})
            for sid, st in now_s.items():
                if sid not in was_s:
                    out.append({"kind": "stage_added", "project": pid, "stage": sid,
                                "from": None, "to": dict(st)})
            for sid, st in now_s.items():
                o = was_s.get(sid)
                if o is None:
                    continue
                for f in STAGE_FIELDS:
                    if o[f] != st[f]:
                        out.append({"kind": "stage_changed", "project": pid, "stage": sid,
                                    "field": f, "from": o[f], "to": st[f]})
        if old[1] != ekey:
            was_e, now_e = _entries_of(old[1]), _entries_of(ekey)
            for eid, e in now_e.items():
                if eid not in was_e:
                    out.append({"kind": "entry_added", "project": pid, "stage": e["stage"],
                                "entry": eid, "parent": e["parent"], "from": None,
                                "to": e["kind"]})
            for eid, e in was_e.items():
                if eid not in now_e:
                    out.append({"kind": "entry_removed", "project": pid, "stage": e["stage"],
                                "entry": eid, "parent": e["parent"], "from": e["kind"],
                                "to": None})
    return out


def birth(task, at):
    return {"task": task.id, "from": None, "to": task.phase, "at": at}


def deleted(task, back=False):
    rec = {"kind": "deleted", "task": task.id, "project": id_or_none(task.project_id),
           "from": task.phase, "to": None}
    if back:
        rec["from"], rec["to"] = None, task.phase
    return rec


def finish(records, undo, at=AT):
    """Each record as written: a phase change no undo made in the legacy shape, every other
    one as a kind line; `undo` before `at`; `at` last (a record's own `at` kept)."""
    out = []
    for r in records:
        own = r.get("at")
        if "kind" not in r:                       # an explicit legacy line (a birth)
            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": own or at})
            continue
        if r["kind"] == "phase" and not undo:
            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": at})
            continue
        rec = {k: r[k] for k in KIND_KEYS[r["kind"]] if k in r}
        if undo:
            rec["undo"] = True
        rec["at"] = own or at
        out.append(rec)
    return out


def line_of(rec):
    s = json.dumps(rec, ensure_ascii=False)
    for ch in BREAKERS:
        s = s.replace(ch, "\\u%04x" % ord(ch))
    return s


class Recorder:
    """The board's baseline and the hook its write runs (mirrors the proposed
    `Board.save`/`save_atomic`)."""

    def __init__(self):
        self.base = {}

    def track(self, board):
        self.base[id(board)] = snapshot(board)

    def write(self, board, explicit=(), undo=False, fail=False):
        if fail:                       # the board write raised: nothing, baseline kept
            return []
        now = snapshot(board)
        recs = finish(list(explicit) + changes(self.base[id(board)], now), undo)
        self.base[id(board)] = now
        return recs


REC = Recorder()


def lines(recs):
    return [line_of(r) for r in recs]


# ============================================================================
# the fixture board (the example of every route)
# ============================================================================
def fixture():
    acme = Project("Portal Acme", "sky", id="p-acme", start_date="2026-12-01",
                   due_date="2027-01-29")
    acme.stages = [
        {"id": "s-dis", "name": "Diseño", "start": "2026-12-01", "end": "2026-12-11",
         "state": "done", "closed": "2026-12-14"},
        {"id": "s-dev", "name": "Desarrollo", "start": "2026-12-14", "end": "2027-01-15",
         "state": "active", "closed": None},
        {"id": "s-qa", "name": "QA", "start": "2027-01-18", "end": "2027-01-22",
         "state": "planned", "closed": None, "solo": True},
    ]
    acme.extra["entries"] = [
        {"id": "e-rb1", "stage": "s-dev", "kind": "roadblock", "at": "2026-12-15",
         "text": "API de pagos sin credenciales", "owner": "maria", "next": "2026-12-17",
         "stakeholders": [], "parent": None, "task_id": None},
    ]
    init = Project("Sitio Initech", "violet", id="p-init")
    tasks = [
        Task("Maquetas", "p-acme", "Done", start_date="2026-12-01", due_date="2026-12-11",
             id="t-maq", stage="s-dis", created="2026-11-30T09:00:00"),
        Task("API pagos", "p-acme", "Doing", start_date="2026-12-14", due_date="2026-12-22",
             id="t-api", stage="s-dev", created="2026-12-01T09:00:00"),
        Task("Checkout", "p-acme", "Backlog", start_date="2026-12-23", due_date="2026-12-30",
             id="t-chk", stage="s-dev", depends_on=["t-api"], created="2026-12-01T09:00:00"),
        Task("Pruebas", "p-acme", "Backlog", start_date="2027-01-18", due_date="2027-01-22",
             id="t-qa", stage="s-qa", created="2026-12-01T09:00:00"),
        Task("Llamar a Globex", None, "Backlog", id="t-inbox",
             created="2026-12-17T16:00:00"),
    ]
    path = TMP / "main" / "board.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    b = Board([acme, init], tasks, path)
    b.save()
    b = Board.load(path)
    REC.track(b)
    return b


EX = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A"), "now": AT,
      "created": CREATED,
      "constants": {"id_max": ID_MAX, "text_max": TEXT_MAX, "cap_bytes": CAP_BYTES,
                    "read_max": READ_MAX, "line_max": LINE_MAX,
                    "breakers": [f"U+{ord(c):04X}" for c in BREAKERS],
                    "full_message": FULL, "notice_title": NOTICE_TITLE,
                    "kind_prefix": KIND_PREFIX,
                    "kinds": {k: list(v) + ["at"] for k, v in KIND_KEYS.items()},
                    "legacy_keys": list(LEGACY_KEYS),
                    "task_fields": list(TASK_FIELDS), "stage_fields": list(STAGE_FIELDS),
                    "stage_states": list(models.STAGE_STATES),
                    "entry_kinds": list(entries.ENTRY_KINDS)}}

# ============================================================================
# 1. the routes (US-5902): one board write each, the lines it appends
# ============================================================================
R = {}


def route(name, handler, what, recs):
    R[name] = {"handler": handler, "action": what, "lines": lines(recs)}


# phase move `]` (action_phase_move → set_task_phase → save)
b = fixture()
t = b.task_by_id("t-api")
t.phase = "Done"                       # set_task_phase's effect (its stamp is not tracked)
route("phase_move", "action_phase_move", "`]` on API pagos (Doing → Done)", REC.write(b))

# the when strip `d` + `dec 25`
b = fixture()
t = b.task_by_id("t-api")
t.due_date = "2026-12-25"
route("when_strip", "_commit_when", "`d` on API pagos, `dec 25`", REC.write(b))

# due bump `+` routed through the cascade (push): API pagos +1 working day, Checkout waits
b = fixture()
b.task_by_id("t-api").due_date = "2026-12-23"
b.task_by_id("t-chk").start_date = "2026-12-24"
b.task_by_id("t-chk").due_date = "2026-12-31"
route("due_bump_cascade", "action_due_bump → _apply_cascade",
      "`+` on API pagos (due Dec 22 → Dec 23); its dependent Checkout pushed one day",
      REC.write(b))

# the week shift `w`: the selected task and its chain 7 days later
b = fixture()
for tid in ("t-api", "t-chk"):
    tt = b.task_by_id(tid)
    tt.start_date = (models.parse_iso(tt.start_date) + timedelta(days=7)).isoformat()
    tt.due_date = (models.parse_iso(tt.due_date) + timedelta(days=7)).isoformat()
route("week_shift", "action_week_later → _week_shift → _apply_cascade",
      "`w` on API pagos with its chain (together)", REC.write(b))

# milestone toggle `M`: the start follows the due
b = fixture()
t = b.task_by_id("t-qa")
models.set_milestone(t, True)
route("milestone", "action_milestone_toggle", "`M` on Pruebas (start → its due)",
      REC.write(b))

# blocked `b` on, then off
b = fixture()
b.task_by_id("t-api").blocked = True
on = REC.write(b)
b.task_by_id("t-api").blocked = False
off = REC.write(b)
route("blocked_on", "action_toggle_blocked", "`b` on API pagos", on)
route("blocked_off", "action_toggle_blocked", "`b` again", off)

# the editor: project and phase and due at once (one save)
b = fixture()
t = b.task_by_id("t-inbox")
t.project_id = "p-init"
t.phase = "Doing"
t.due_date = "2027-01-08"
route("editor_three_fields", "_on_task_edited",
      "`e` on Llamar a Globex: project Sitio Initech, phase Doing, due Jan 8", REC.write(b))

# stage move `>` (action_stage_move)
b = fixture()
b.task_by_id("t-chk").stage = "s-qa"
route("stage_move", "action_stage_move", "`>` on Checkout (Desarrollo → QA)", REC.write(b))

# inbox filing: a waiting note appended to a task of the open board (`_append_open`)
b = fixture()
b.task_by_id("t-chk").notes = "wait for Globex"
b.task_by_id("t-chk").blocked = True
route("capture_waiting_append", "CaptureView._append → inbox.append_note",
      "a waiting note filed into Checkout: notes (not tracked) and blocked on", REC.write(b))

# inbox filing: a note dumped into a project of the open board (`_dump_open` → add_task)
b = fixture()
nt = Task("Cotizar hosting", "p-acme", b.phases[0], id="t-new", created=AT)
b.tasks.append(nt)
route("capture_dump", "CaptureView._dump → inbox.dump_note → Board.add_task",
      "a note dumped into Portal Acme", REC.write(b, [birth(nt, AT)]))

# project deleted: its tasks go to the Inbox (ProjectPicker._on_delete → delete_project)
b2 = fixture()
b2.task_by_id("t-inbox").project_id = "p-init"
REC.write(b2)
b2.projects = [p for p in b2.projects if p.id != "p-init"]
b2.task_by_id("t-inbox").project_id = None
route("project_deleted", "ProjectPicker._on_delete → Board.delete_project",
      "Sitio Initech deleted while Llamar a Globex was in it", REC.write(b2))

# the project form: end slip, rename, state done, a stage added, a stage removed (its task cleared)
b = fixture()
acme = b.project_by_id("p-acme")
form = [dict(s) for s in acme.stages]
form[1]["end"] = "2027-01-22"                          # Desarrollo slips a week
form[1]["name"] = "Desarrollo web"
form[0]["state"] = "done"
form = [form[0], form[1], {"id": "s-uat", "name": "UAT", "start": "2027-01-25",
                           "end": "2027-01-29", "state": "planned", "closed": None}]
models.apply_project_stages(b, acme, form)            # s-qa removed: Pruebas loses its stage
route("project_form", "ProjectPicker._on_edited → apply_project_stages",
      "`P` → `e` on Portal Acme: Desarrollo renamed and slipped, QA removed, UAT added",
      REC.write(b))

# state done through the form: closed is set by the form, only `state` is recorded
b = fixture()
acme = b.project_by_id("p-acme")
form = [dict(s) for s in acme.stages]
form[1]["state"] = "done"
form[1]["closed"] = TODAY.isoformat()
models.apply_project_stages(b, acme, form)
route("stage_done", "ProjectPicker._on_edited", "Desarrollo set done", REC.write(b))

# the plan keep (`ctrl+s`): stages added, tasks with created, no birth
b = fixture()
init = b.project_by_id("p-init")
plan_stages = [
    {"id": "k1", "name": "Descubrimiento", "start": "2026-12-18", "end": "2026-12-24",
     "state": "planned", "closed": None},
    {"id": "k2", "name": "QA", "start": "2026-12-28", "end": "2026-12-30",
     "state": "planned", "closed": None, "solo": True},
]
init.stages.extend(plan_stages)
kt = Task("Entrevistas", "p-init", b.phases[0], start_date="2026-12-18",
          due_date="2026-12-24", stage="k1", id="t-k1", created=AT)
b.tasks.append(kt)
keep = REC.write(b)
route("plan_keep", "TaskboardApp.keep_plan",
      "`ctrl+s` on Sitio Initech: two stages and one task kept", keep)

# undo of the keep: the stages and the task leave, flagged undo
init.stages[:] = []
b.tasks = [x for x in b.tasks if x.id != "t-k1"]
route("plan_keep_undo", "action_undo (plan)", "`u` after the keep",
      REC.write(b, [deleted(kt)], undo=True))

# entries: a follow-up, a resolve, a `t:` task (birth + entry in one write)
b = fixture()
acme = b.project_by_id("p-acme")
fu = {"id": "e-fu1", "stage": "s-dev", "kind": "followup", "at": "2026-12-18",
      "text": "Escribí a soporte", "owner": None, "next": "2026-12-21", "stakeholders": [],
      "parent": "e-rb1", "task_id": None}
acme.extra["entries"] = acme.extra["entries"] + [fu]
route("entry_followup", "_commit_entry", "`E` on the roadblock: `n: Escribí a soporte "
      "next mon`", REC.write(b))
rs = {"id": "e-rs1", "stage": "s-dev", "kind": "resolved", "at": "2026-12-18",
      "text": "Llegaron las credenciales", "owner": None, "next": None, "stakeholders": [],
      "parent": "e-rb1", "task_id": None}
acme.extra["entries"] = acme.extra["entries"] + [rs]
route("entry_resolve", "_commit_entry", "`E` `r: Llegaron las credenciales`", REC.write(b))
tt = Task("Configurar sandbox", "p-acme", b.phases[0], start_date="2026-12-18", stage="s-dev",
          id="t-sbx", created=CREATED)
te = {"id": "e-t1", "stage": "s-dev", "kind": "task", "at": "2026-12-18",
      "text": "Configurar sandbox", "owner": None, "next": None, "stakeholders": [],
      "parent": None, "task_id": "t-sbx"}
acme.extra["entries"] = acme.extra["entries"] + [te]
b.tasks.append(tt)
route("entry_task", "_commit_entry → Board.add_task",
      "`E` `t: Configurar sandbox` (the task and its entry, one write)",
      REC.write(b, [birth(tt, CREATED)]))
# undo of the `t:` entry: the entry and its task leave in one write (delete_task's save)
acme.extra["entries"] = acme.extra["entries"][:-1]
b.tasks = [x for x in b.tasks if x.id != "t-sbx"]
route("entry_task_undo", "action_undo (entry) → Board.delete_task(undo)",
      "`u` after the `t:` entry", REC.write(b, [deleted(tt)], undo=True))

# a roadblock opened (`b:`) — the first entry of Sitio Initech creates the key
b = fixture()
init = b.project_by_id("p-init")
init.stages = [{"id": "s-i1", "name": "Contenido", "start": "2026-12-14", "end": "2027-01-08",
                "state": "active", "closed": None}]
REC.write(b)
init.extra["entries"] = [{"id": "e-rb9", "stage": "s-i1", "kind": "roadblock",
                          "at": "2026-12-18", "text": "Faltan textos legales", "owner": "ana",
                          "next": "2026-12-22", "stakeholders": ["luis"], "parent": None,
                          "task_id": None}]
route("entry_roadblock", "_commit_entry", "`E` on Contenido: `b: Faltan textos legales "
      "@ana +luis next tue`", REC.write(b))

# delete `del` then undo (the same object back)
b = fixture()
gone = b.task_by_id("t-qa")
b.tasks = [x for x in b.tasks if x.id != "t-qa"]
route("delete", "_on_delete → Board.delete_task", "`del` on Pruebas", REC.write(b, [deleted(gone)]))
b.tasks.insert(3, gone)
route("delete_undo", "action_undo (plain, deleted)", "`u` after the delete",
      REC.write(b, [deleted(gone, back=True)], undo=True))

# undo of a phase move and of a due change (plain entry / cascade)
b = fixture()
t = b.task_by_id("t-api")
t.phase = "Done"
REC.write(b)
t.phase = "Doing"
route("phase_undo", "action_undo (plain)", "`u` after `]` on API pagos", REC.write(b, undo=True))
t.due_date = "2026-12-25"
REC.write(b)
t.due_date = "2026-12-22"
route("due_undo", "action_undo (cascade)",
      "`u` after a due move made through the cascade (`+`, or `d` with a moving date)",
      REC.write(b, undo=True))

# the add strip and its undo (created → delete_task(undo))
b = fixture()
na = Task("Revisar contrato", None, b.phases[0], due_date="2026-12-21", id="t-add",
          created=CREATED)
b.tasks.append(na)
route("add_strip", "_commit_add_strip → Board.add_task", "`a` `Revisar contrato mon`",
      REC.write(b, [birth(na, CREATED)]))
b.tasks = [x for x in b.tasks if x.id != "t-add"]
route("add_strip_undo", "action_undo (created) → Board.delete_task(undo)", "`u` after the add",
      REC.write(b, [deleted(na)], undo=True))

# template insert: births are not written (as today, LLR-4301.3's insert writes no line)
b = fixture()
for i, title in enumerate(("Plan", "Build", "Ship")):
    b.tasks.append(Task(title, "p-init", b.phases[0], id=f"t-tp{i}", created=AT))
route("template_insert", "_on_template_picked", "`I` Simple chain into Sitio Initech",
      REC.write(b))
inserted = [x for x in b.tasks if x.id.startswith("t-tp")]
b.tasks = [x for x in b.tasks if not x.id.startswith("t-tp")]
route("template_insert_undo", "action_undo (templates)", "`u` after the insert",
      REC.write(b, [deleted(x) for x in inserted], undo=True))

# a write that changes nothing tracked: no line (the file is not opened)
b = fixture()
b.task_by_id("t-api").priority = "high"
b.task_by_id("t-api").title = "API de pagos"
b.task_by_id("t-api").archived = True
b.task_by_id("t-api").pinned = True
route("untracked_fields", "action_prio_cycle, _on_task_edited, action_archive, action_pin_toggle",
      "priority, title, archive and pin changed", REC.write(b))

# phase rename and delete (PhaseEditor): the baseline follows, nothing recorded
b = fixture()
b.rename_phase("Doing", "En curso")
REC.base[id(b)] = snapshot(b)                  # the rule: the baseline follows the rename
route("phase_rename", "PhaseEditor → Board.rename_phase", "Doing renamed En curso",
      REC.write(b))
b.delete_phase("En curso")
REC.base[id(b)] = snapshot(b)
route("phase_delete", "PhaseEditor → Board.delete_phase",
      "En curso deleted (API pagos to Backlog)", REC.write(b))
# the negative control: without the rule the rename writes a phase move
b = fixture()
b.rename_phase("Doing", "En curso")
R["phase_rename"]["nc_without_rule"] = lines(REC.write(b))

# a failed write: nothing, then the next write carries the change
b = fixture()
b.task_by_id("t-api").due_date = "2026-12-29"
R["failed_write"] = {"handler": "any save raising OSError",
                     "action": "`d` on API pagos with the board file read-only",
                     "lines": lines(REC.write(b, fail=True))}
b.task_by_id("t-api").due_date = "2026-12-22"          # the app's rollback
R["failed_write"]["after_rollback_next_write"] = lines(REC.write(b))
b.task_by_id("t-api").due_date = "2026-12-29"
REC.write(b, fail=True)                                 # no rollback (a crash-free raise)
R["failed_write"]["no_rollback_next_write"] = lines(REC.write(b))

# two taskboards on one board file: each records only what its own writes changed
b = fixture()
a_board, b_board = Board.load(b.path), Board.load(b.path)
REC.track(a_board)
REC.track(b_board)
a_board.task_by_id("t-api").due_date = "2026-12-29"
first = REC.write(a_board)
b_board.task_by_id("t-chk").blocked = True
second = REC.write(b_board)
R["two_writers"] = {"handler": "two processes, each its own baseline",
                    "action": "process A: `d` on API pagos; process B: `b` on Checkout",
                    "lines": lines(first) + lines(second),
                    "process_a": lines(first), "process_b": lines(second)}

EX["routes"] = R

# the shipped order today: the birth line is written before the save (LLR-5719.4)
src_add = Path(models.__file__).read_text(encoding="utf-8")
i_add = src_add.index("    def add_task(")
body = src_add[i_add:src_add.index("    def add_project(")]
EX["shipped"] = {
    "add_task_appends_before_save": body.index("history.append(") < body.index("self.save()"),
    "set_task_phase_appends_before_caller_save": "history.append(self.path" in src_add[
        src_add.index("    def set_task_phase("):src_add.index("    def add_task(")],
}

# ============================================================================
# 2. the board move (boards.py, I-R1-1): the record and the lines that follow
# ============================================================================
src_hist = [
    {"task": "t-api", "from": "Backlog", "to": "Doing", "at": "2026-12-14T09:00:00"},
    {"kind": "stage_changed", "project": "p-acme", "stage": "s-dev", "field": "end",
     "from": "2027-01-08", "to": "2027-01-15", "at": "2026-12-15T11:00:00"},
    {"kind": "entry_added", "project": "p-acme", "stage": "s-dev", "entry": "e-rb1",
     "parent": None, "from": None, "to": "roadblock", "at": "2026-12-15T11:05:00"},
    {"kind": "date", "task": "t-inbox", "project": None, "field": "due", "from": None,
     "to": "2026-12-19", "at": "2026-12-17T16:10:00"},
    {"kind": "stage_added", "project": "p-init", "stage": "s-i1", "from": None,
     "to": {"name": "Contenido", "start": "2026-12-14", "end": "2027-01-08",
            "state": "active", "solo": False}, "at": "2026-12-16T10:00:00"},
]
ids = {"t-maq", "t-api", "t-chk", "t-qa"}


def moves(rec, project_id, task_ids, with_rule):
    task = rec.get("task")
    if isinstance(task, str) and task in task_ids:
        return True
    return with_rule and task is None and rec.get("project") == project_id


src_lines = [line_of(r) for r in src_hist]
moved = [ln for ln, r in zip(src_lines, src_hist) if moves(r, "p-acme", ids, True)]
kept = [ln for ln, r in zip(src_lines, src_hist) if not moves(r, "p-acme", ids, True)]
board_rec = finish([{"kind": "board", "project": "p-acme", "from": "Main",
                     "to": "Client · Retail RAG"}], False)
task_board_rec = finish([{"kind": "board", "task": "t-inbox", "project": None,
                          "from": "Main", "to": "Client · Retail RAG"}], False)
EX["moves"] = {
    "source_history": src_lines,
    "project_move": {"project": "p-acme", "names": ["Main", "Client · Retail RAG"],
                     "source_after": kept,
                     "target_after": moved + lines(board_rec),
                     "nc_task_only_target": [ln for ln, r in zip(src_lines, src_hist)
                                             if moves(r, "p-acme", ids, False)]
                     + lines(board_rec)},
    "task_move": {"task": "t-inbox", "target_project": None,
                  "record_line": lines(task_board_rec)[0]},
}

# ============================================================================
# 3. the writer: hostile values, the guard, the cap
# ============================================================================
W = {}
b = fixture()
acme = b.project_by_id("p-acme")
form = [dict(s) for s in acme.stages]
form[2]["name"] = "[bold]QA[/bold]\x07 final\u2028v2"
models.apply_project_stages(b, acme, form)
W["stage_name_markup_controls"] = {
    "typed": "[bold]QA[/bold]\\x07 final\\u2028v2",
    "stored_name": acme.stages[2]["name"],
    "line": lines(REC.write(b))[0]}
W["stage_name_markup_controls"]["note"] = (
    "the stage-name rule turns U+2028 into a space and drops BEL before the log sees it")
# a phase name holding U+2028 (PhaseEditor does not clean it): one line, the same value back
b = fixture()
b.phases[1] = "En\u2028curso"
for x in b.tasks:
    if x.phase == "Doing":
        x.phase = "En\u2028curso"
REC.base[id(b)] = snapshot(b)
b.task_by_id("t-api").phase = "Done"
ln = lines(REC.write(b))[0]
W["phase_breaker"] = {"line": ln, "splitlines": len(ln.splitlines()),
                      "loads_from": json.loads(ln)["from"] == "En\u2028curso",
                      "unescaped_splitlines": len(json.dumps(
                          {"task": "t-api", "from": "En\u2028curso", "to": "Done", "at": AT},
                          ensure_ascii=False).splitlines())}
# a long board name (move record): cut to 200
long_name = "Cliente " + "x" * 10_000
rec = finish([{"kind": "board", "project": "p-acme", "from": "Main",
               "to": text(long_name)}], False)[0]
W["board_name_cut"] = {"typed_len": len(long_name), "to_len": len(rec["to"]),
                       "line_bytes": len(line_of(rec).encode("utf-8"))}
# hostile ids and dates
b = fixture()
b.tasks.append(Task("Hostil", "p-acme", "Backlog", id="h" * 65))
b.tasks.append(Task("Lista", "p-acme", "Backlog", id="t-list"))
REC.track(b)
b.task_by_id("h" * 65).due_date = "2026-12-24"
lt = b.task_by_id("t-list")
lt.project_id = ["p-acme"]                       # a list project id (a hand-edited file)
lt.due_date = "mañana"                           # not a day
W["hostile_ids_dates"] = {
    "long_id_task_due_change": "no line (id of 65 characters)",
    "list_project_and_word_due": lines(REC.write(b))}
b.task_by_id("t-list").due_date = "pasado mañana"
W["hostile_ids_dates"]["word_to_word_due"] = lines(REC.write(b))
# stages and entries as their readers read them
b = fixture()
b.project_by_id("p-acme").stages = "no es una lista"
HS = {"stages_not_a_list": lines(REC.write(b))}
b = fixture()
b.project_by_id("p-acme").stages.append({"id": "  ", "name": "Sin id", "start": "2027-02-01",
                                         "end": "2027-02-05", "state": "planned"})
HS["stage_without_usable_id"] = lines(REC.write(b))
b = fixture()
acme = b.project_by_id("p-acme")
acme.extra["entries"] = acme.extra["entries"] + [
    {"id": "e-x1", "stage": "s-dev", "kind": "chisme", "at": "2026-12-18", "text": "x",
     "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None}]
HS["entry_unknown_kind"] = lines(REC.write(b))
b = fixture()
acme = b.project_by_id("p-acme")
acme.extra["entries"] = acme.extra["entries"] + [
    {"id": f"e-n{i:04d}", "stage": "s-dev", "kind": "note", "at": "2026-12-18", "text": "n",
     "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None}
    for i in range(entries.ENTRIES_MAX)]
HS["entries_over_max"] = {"stored": len(acme.extra["entries"]),
                          "lines": lines(REC.write(b))}
W["readers_decide"] = HS

# duplicate ids: the first holder only
b = fixture()
twin = Task("Gemela", "p-init", "Backlog", id="t-api")
b.tasks.append(twin)
REC.track(b)
twin.due_date = "2027-02-01"
W["duplicate_id_second_holder"] = lines(REC.write(b))
b.tasks[1].due_date = "2027-02-02"
W["duplicate_id_first_holder"] = lines(REC.write(b))

# the newline guard and the cap, on real files
def append(path, recs, cap=CAP_BYTES):
    data = "".join(line_of(r) + "\n" for r in recs).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        lead = b""
        if size:
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                lead = b"\n"
        if size + len(lead) + len(data) > cap:
            return FULL
        f.write(lead + data)
    return None


g = TMP / "guard" / "history.jsonl"
g.parent.mkdir(parents=True, exist_ok=True)
g.write_bytes(b'{"task": "t-api", "from": "Backlog", "to": "Doi')       # a torn last line
append(g, finish([{"kind": "blocked", "task": "t-api", "project": "p-acme",
                   "from": False, "to": True}], False))
W["newline_guard"] = {"before": '{"task": "t-api", "from": "Backlog", "to": "Doi',
                      "after_lines": g.read_text(encoding="utf-8").splitlines()}
g2 = TMP / "guard2" / "history.jsonl"
g2.parent.mkdir(parents=True, exist_ok=True)
g2.write_bytes(b'{"task": "t-api", "from": "Backlog", "to": "Doi')
with open(g2, "a", encoding="utf-8") as f:                     # the guard left out (NC)
    f.write(line_of(finish([{"kind": "blocked", "task": "t-api", "project": "p-acme",
                             "from": False, "to": True}], False)[0]) + "\n")
W["newline_guard"]["nc_without_guard_lines"] = g2.read_text(encoding="utf-8").splitlines()

one = finish([{"kind": "date", "task": "t-api", "project": "p-acme", "field": "due",
               "from": "2026-12-22", "to": "2026-12-25"}], False)
one_bytes = len((line_of(one[0]) + "\n").encode("utf-8"))
c = TMP / "cap" / "history.jsonl"
c.parent.mkdir(parents=True, exist_ok=True)
with open(c, "wb") as f:                     # a full file of lines: its last byte a newline
    f.truncate(CAP_BYTES - one_bytes - 1)
    f.seek(CAP_BYTES - one_bytes - 1)
    f.write(b"\n")
W["cap"] = {"one_record_bytes": one_bytes,
            "fits_at": CAP_BYTES - one_bytes, "fits": append(c, one) is None,
            "size_after_fit": c.stat().st_size}
W["cap"]["one_more"] = append(c, one)
W["cap"]["size_after_refusal"] = c.stat().st_size
EX["writer"] = W

# the rate and the years the cap holds (the routes' lines are the sample)
sample = [ln for r in R.values() for ln in r["lines"]]
avg = sum(len((ln + "\n").encode("utf-8")) for ln in sample) / len(sample)
per_day = 100                              # a busy owner: cascades and week shifts count
EX["bound"] = {"sample_lines": len(sample), "avg_line_bytes": round(avg, 1),
               "records_per_working_day": per_day, "working_days_per_year": 250,
               "bytes_per_year": int(avg * per_day * 250),
               "years_to_cap": round(CAP_BYTES / (avg * per_day * 250), 1)}

# ============================================================================
# 4. the reader: the legacy view, the every-kind view, hostile lines
# ============================================================================
def norm_kind(obj):
    """every-kind validation; returns the normalised record or None (skipped)."""
    at = obj.get("at")
    try:
        when = datetime.fromisoformat(at) if isinstance(at, str) else None
    except ValueError:
        when = None
    if when is None or when.tzinfo is not None:
        return None
    if "kind" not in obj:
        if not (isinstance(obj.get("task"), str) and isinstance(obj.get("to"), str)
                and (obj.get("from") is None or isinstance(obj.get("from"), str))):
            return None
        return {"kind": "phase", "task": obj["task"], "project": None, "from": obj.get("from"),
                "to": obj["to"], "at": at}
    kind = obj.get("kind")
    if kind not in KIND_KEYS:
        return None
    undo = obj.get("undo", None)
    if undo not in (None, True):
        return None

    def ident(k, opt=False):
        v = obj.get(k)
        return (v is None and opt and k in obj) or recordable(v)

    def dayv(v):
        return v is None or (isinstance(v, str) and day(v) == v)

    def txt(v):
        return isinstance(v, str) and len(v) <= TEXT_MAX

    def stage_dict(v):
        return (isinstance(v, dict) and txt(v.get("name")) and dayv(v.get("start"))
                and dayv(v.get("end")) and v.get("state") in models.STAGE_STATES
                and isinstance(v.get("solo"), bool))
    f, t_ = obj.get("from"), obj.get("to")
    if kind in ("phase", "date", "blocked", "project", "stage", "deleted"):
        ok = ident("task") and ident("project", opt=True)
        if kind == "phase":
            ok = ok and (f is None or isinstance(f, str)) and isinstance(t_, str)
        elif kind == "date":
            ok = ok and obj.get("field") in ("start", "due") and dayv(f) and dayv(t_)
        elif kind == "blocked":
            ok = ok and isinstance(f, bool) and isinstance(t_, bool)
        elif kind in ("project", "stage"):
            ok = ok and (f is None or recordable(f)) and (t_ is None or recordable(t_))
        else:
            ok = ok and (f is None or isinstance(f, str)) and (t_ is None or isinstance(t_, str)) \
                and (f is None) != (t_ is None)
    elif kind == "board":
        ok = (("task" not in obj) or ident("task")) and ident("project", opt=True) \
            and txt(f) and txt(t_)
    elif kind in ("stage_added", "stage_removed"):
        ok = ident("project") and ident("stage") and (
            (f is None and stage_dict(t_)) if kind == "stage_added"
            else (stage_dict(f) and t_ is None))
    elif kind == "stage_changed":
        fld = obj.get("field")
        check = {"name": txt, "start": dayv, "end": dayv,
                 "state": lambda v: v in models.STAGE_STATES,
                 "solo": lambda v: isinstance(v, bool)}.get(fld)
        ok = ident("project") and ident("stage") and check is not None and check(f) and check(t_)
    else:
        ok = ident("project") and ident("stage", opt=True) and ident("entry") \
            and ident("parent", opt=True) and (
                (f is None and t_ in entries.ENTRY_KINDS) if kind == "entry_added"
                else (f in entries.ENTRY_KINDS and t_ is None))
    if not ok:
        return None
    out = {k: obj.get(k) for k in KIND_KEYS[kind]}
    if undo:
        out["undo"] = True
    out["at"] = at
    return out


def legacy_ok(obj):
    return (isinstance(obj.get("task"), str)
            and (obj.get("from") is None or isinstance(obj.get("from"), str))
            and isinstance(obj.get("to"), str) and isinstance(obj.get("at"), str))


def read(board_path, every_kind=False):
    path = history.history_path(board_path)
    if not path.exists():
        return [], 0
    out, skipped = [], 0
    try:
        with open(path, "rb") as f:
            data = f.read(READ_MAX + 1)
    except OSError:
        return [], 1
    rest = len(data) > READ_MAX
    if rest:                                  # whole lines only; the rest is one skipped line
        data = data[:data.rfind(b"\n", 0, READ_MAX) + 1]
    for raw in data.split(b"\n"):
        raw = raw.strip()
        if not raw:
            continue
        if len(raw) > LINE_MAX:
            skipped += 1
            continue
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            skipped += 1
            continue
        if not every_kind and s.startswith(KIND_PREFIX):
            continue
        try:
            obj = json.loads(s)
        except (ValueError, RecursionError):
            skipped += 1
            continue
        if not isinstance(obj, dict):
            skipped += 1
            continue
        if every_kind:
            n = norm_kind(obj)
            if n is None:
                skipped += 1
            else:
                out.append(n)
        elif legacy_ok(obj):
            out.append(obj)
        else:
            skipped += 1
    if rest:
        skipped += 1
    return out, skipped


def shipped(path):
    try:
        recs, sk = history.read(path)
        return {"records": len(recs), "skipped": sk, "raises": None}
    except Exception as exc:                     # the finding: today's reader can raise
        return {"records": None, "skipped": None, "raises": type(exc).__name__}


mixed_lines = (lines(finish([{"task": "t-api", "from": None, "to": "Backlog",
                              "at": "2026-12-01T09:00:00"}], False))
               + R["phase_move"]["lines"] + R["due_bump_cascade"]["lines"]
               + R["blocked_on"]["lines"] + R["project_form"]["lines"]
               + R["entry_followup"]["lines"] + R["phase_undo"]["lines"]
               + R["delete"]["lines"] + EX["moves"]["project_move"]["target_after"][-1:])
mp = TMP / "mixed" / "board.json"
mp.parent.mkdir(parents=True, exist_ok=True)
history.history_path(mp).write_text("\n".join(mixed_lines) + "\n", encoding="utf-8")
leg, leg_sk = read(mp)
allk, all_sk = read(mp, every_kind=True)
ship = history.read(mp)
EX["reader_mixed"] = {
    "lines": mixed_lines,
    "legacy": {"records": leg, "skipped": leg_sk},
    "every_kind": {"kinds": [r["kind"] for r in allk], "skipped": all_sk,
                   "first": allk[0], "undo_phase": next(r for r in allk if r.get("undo"))},
    "shipped": {"records": len(ship[0]), "skipped": ship[1],
                "non_phase_returned": [r.get("kind") for r in ship[0] if r.get("kind")]},
}

H = TMP / "hostile" / "board.json"
H.parent.mkdir(parents=True, exist_ok=True)
good = '{"task": "t-api", "from": "Backlog", "to": "Doing", "at": "2026-12-14T09:00:00"}'
cases = {
    "valid_legacy": good.encode(),
    "blank": b"   ",
    "not_json": b"this is not json",
    "not_object": b'["t-api", "Doing"]',
    "wrong_shape_legacy": b'{"task": 7, "to": "Doing", "at": "2026-12-14T09:00:00"}',
    "non_utf8": b'{"task": "t-api", "from": null, "to": "Do\xffing", "at": "2026-12-14T09:00:00"}',
    "deep": b"[" * 100_000 + b"]" * 100_000,
    "long_line": ('{"task": "t-api", "from": null, "to": "' + "D" * 70_000
                  + '", "at": "2026-12-14T09:00:00"}').encode(),
    "unknown_kind": b'{"kind": "comment", "project": "p-acme", "at": "2026-12-18T10:30:00"}',
    "kind_bad_type": b'{"kind": "blocked", "task": "t-api", "project": "p-acme", "from": "no", '
                     b'"to": true, "at": "2026-12-18T10:30:00"}',
    "kind_aware_at": b'{"kind": "blocked", "task": "t-api", "project": "p-acme", "from": false, '
                     b'"to": true, "at": "2026-12-18T10:30:00+00:00"}',
    "kind_long_id": ('{"kind": "blocked", "task": "' + "t" * 65 + '", "project": "p-acme", '
                     '"from": false, "to": true, "at": "2026-12-18T10:30:00"}').encode(),
    "kind_markup_stage": ('{"kind": "stage_changed", "project": "p-acme", "stage": "s-qa", '
                          '"field": "name", "from": "QA", "to": "[red]QA[/red]", '
                          '"at": "2026-12-18T10:30:00"}').encode(),
    "kind_undo_false": b'{"kind": "blocked", "task": "t-api", "project": "p-acme", '
                       b'"from": false, "to": true, "undo": false, "at": "2026-12-18T10:30:00"}',
    "kind_torn": b'{"kind": "blocked", "task": "t-api", "proj',
    "crlf_legacy": good.encode() + b"\r",
}
order = list(cases)
H_hist = history.history_path(H)
H_hist.write_bytes(b"\n".join(cases[k] for k in order) + b"\n")
leg, leg_sk = read(H)
allk, all_sk = read(H, every_kind=True)
per = {}
for k in order:
    p1 = TMP / f"one-{k}" / "board.json"
    p1.parent.mkdir(parents=True, exist_ok=True)
    history.history_path(p1).write_bytes(cases[k] + b"\n")
    l1, s1 = read(p1)
    a1, sa = read(p1, every_kind=True)
    per[k] = {"legacy": [len(l1), s1], "every_kind": [len(a1), sa], "shipped": shipped(p1)}
EX["reader_hostile"] = {"order": order, "per_line": per,
                        "all": {"legacy": [len(leg), leg_sk], "every_kind": [len(allk), all_sk],
                                "shipped": shipped(H)},
                        "markup_kept": next(r["to"] for r in allk if r["kind"] == "stage_changed")}
# an unreadable file (a directory at the path) and a missing one
d = TMP / "dir" / "board.json"
history.history_path(d).mkdir(parents=True)
EX["reader_hostile"]["directory_at_path"] = {"proposed": list(read(d)), "shipped": shipped(d)}
EX["reader_hostile"]["missing"] = {"proposed": list(read(TMP / "none" / "board.json"))}

# a file over 64 MiB: the first 64 MiB read, the rest one skipped line
big = TMP / "big" / "board.json"
big.parent.mkdir(parents=True, exist_ok=True)
unit = (good + "\n").encode()
n_units = READ_MAX // len(unit) + 10
with open(history.history_path(big), "wb") as f:
    f.write(unit * n_units)
br, bs = read(big)
EX["reader_hostile"]["over_read_max"] = {"file_bytes": len(unit) * n_units,
                                          "line_bytes": len(unit), "lines_in_file": n_units,
                                          "records": len(br), "skipped": bs,
                                          "whole_lines_in_read_max": READ_MAX // len(unit)}
shutil.rmtree(big.parent)

# ============================================================================
# 5. the existing readers keep seeing today's records
# ============================================================================
vb = fixture()
vp = vb.path
legacy_only = [ln for ln in mixed_lines if not ln.startswith(KIND_PREFIX)]
history.history_path(vp).write_text("\n".join(mixed_lines) + "\n", encoding="utf-8")


real_read = history.read
history.read = lambda p: read(p)                           # the proposed legacy view
flow_mixed = views.render_flow(vb, False, None, today=TODAY, width=68).plain
history.history_path(vp).write_text("\n".join(legacy_only) + "\n", encoding="utf-8")
flow_legacy = views.render_flow(vb, False, None, today=TODAY, width=68).plain
history.read = real_read
history.history_path(vp).write_text("\n".join(mixed_lines) + "\n", encoding="utf-8")
flow_shipped_mixed = views.render_flow(vb, False, None, today=TODAY, width=68).plain
EX["existing_readers"] = {
    "legacy_only_lines": len(legacy_only),
    "flow_identical": flow_mixed == flow_legacy,
    "flow_shipped_reader_on_mixed_differs": flow_shipped_mixed != flow_legacy,
    "flow_legacy_text": flow_legacy.splitlines()[:6],
}

# ============================================================================
# 6. privacy: no title, note, URL, image, entry text, owner or stakeholder in any line
# ============================================================================
secrets = ["Maquetas", "API pagos", "Checkout", "Pruebas", "Llamar a Globex",
           "API de pagos sin credenciales", "maria", "Escribí a soporte",
           "Llegaron las credenciales", "Faltan textos legales", "ana", "luis",
           "Configurar sandbox", "wait for Globex", "Revisar contrato"]
all_lines = [ln for r in R.values() for ln in r["lines"]]
EX["privacy"] = {"planted": secrets,
                 "found": sorted({s for s in secrets for ln in all_lines
                                  if f'"{s}"' in ln})}

# ============================================================================
# 7. performance (thresholds; timings printed, not stored)
# ============================================================================
def big_board():
    projects, tasks = [], []
    for p in range(50):
        pr = Project(f"Proyecto {p}", "sky", id=f"p{p:03d}")
        pr.stages = [{"id": f"p{p:03d}s{s:02d}", "name": f"Etapa {s}",
                      "start": "2026-01-05", "end": "2026-02-27", "state": "active",
                      "closed": None} for s in range(32)]
        pr.extra["entries"] = [{"id": f"p{p:03d}e{e:03d}", "stage": f"p{p:03d}s00",
                                "kind": "note", "at": "2026-12-01", "text": "texto " * 10,
                                "owner": None, "next": None, "stakeholders": [],
                                "parent": None, "task_id": None} for e in range(200)]
        projects.append(pr)
    for i in range(2000):
        tasks.append(Task(f"Tarea {i}", f"p{i % 50:03d}", "Doing", start_date="2026-12-01",
                          due_date="2026-12-31", id=f"t{i:05d}",
                          stage=f"p{i % 50:03d}s{i % 32:02d}"))
    return Board(projects, tasks, TMP / "perf" / "board.json")


bb = big_board()
EX["performance"] = {"board": {"tasks": 2000, "projects": 50, "stages_per_project": 32,
                               "entries_per_project": 200},
                     "threshold_record_ms": 25, "threshold_baseline_ms": 25,
                     "year_file": {"records": 25_000, "phase_share": 0.10},
                     "threshold_legacy_read_ms": 100, "threshold_every_kind_read_ms": 800}


def best(fn, n=3):
    out = []
    for _ in range(n):
        t0 = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t0)
    return min(out)


base = snapshot(bb)
bb.tasks[0].due_date = "2027-01-04"
t_rec = best(lambda: changes(base, snapshot(bb)))
t_full = best(lambda: snapshot(bb))
base2 = snapshot(bb)
pr0 = bb.projects[0]
pr0.extra["entries"] = pr0.extra["entries"] + [dict(pr0.extra["entries"][0], id="p000e999")]
t_ent = best(lambda: changes(base2, snapshot(bb)))
t_save = best(lambda: bb._serialized())
yf = TMP / "year" / "board.json"
yf.parent.mkdir(parents=True, exist_ok=True)
year_lines = []
for i in range(25_000):
    if i % 10 == 0:
        year_lines.append(line_of({"task": f"t{i % 2000:05d}", "from": "Backlog", "to": "Doing",
                                   "at": "2026-06-01T09:00:00"}))
    else:
        year_lines.append(line_of(finish([{"kind": "date", "task": f"t{i % 2000:05d}",
                                           "project": f"p{i % 50:03d}", "field": "due",
                                           "from": "2026-06-01", "to": "2026-06-02"}],
                                         False)[0]))
history.history_path(yf).write_text("\n".join(year_lines) + "\n", encoding="utf-8")
EX["performance"]["year_file"]["bytes"] = history.history_path(yf).stat().st_size
t_leg = best(lambda: read(yf))
t_all = best(lambda: read(yf, every_kind=True))
t_ship = best(lambda: history.read(yf))
print(f"reference timings (not stored): record (snapshot+changes) {t_rec * 1000:.1f} ms "
      f"(a snapshot with no baseline, as at load: {t_full * 1000:.1f} ms; an entry added to a "
      f"project of 200: {t_ent * 1000:.1f} ms) "
      f"vs the board's serialisation {t_save * 1000:.1f} ms; legacy read {t_leg * 1000:.1f} ms;"
      f" every-kind read {t_all * 1000:.1f} ms; shipped read of the same file "
      f"{t_ship * 1000:.1f} ms")

shutil.rmtree(TMP, ignore_errors=True)          # the throwaway files go
shutil.rmtree(os.environ["HOME"], ignore_errors=True)
out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(EX, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {out}")
