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
  every line ASCII-only JSON (E3-R1-2, R-E3-B9-7), text cut to 200 characters, the 32 MiB cap
  and the stop after a refusal, every refusal and failure counted (E3-R1-3, R-E3-B9-8);
* the reader (`read`): the legacy view (today's records, kind lines passed over, an unchanged
  file reused by its size and modification time, E3-R1-5) and the every-kind view (validated,
  normalised: the exact shapes R2 reads, R-E3-B9-9), damaged lines skipped and counted, bounded;
* the board move's history step with the board record and the project lines that follow it
  (every kind line of the project, with or without a task, E3-R1-7);
* the project's own status and start/due changes (`status`, `project_date`, E3-R1-1,
  R-E3-B9-6).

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
import subprocess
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
BREAKERS = ("\x85", "\u2028", "\u2029")       # what str.splitlines breaks on (escaped as ASCII)
FULL = ("history.jsonl is full (32 MiB): this change was not logged — rename the file to "
        "start a new log. The board is saved.")
NOTICE_TITLE = "Transition log"               # the shipped title (`_warn_history_error`)
KIND_PREFIX = '{"kind":'
STAGE_FIELDS = ("name", "start", "end", "state", "solo")
TASK_FIELDS = ("phase", "start", "due", "blocked", "project", "stage")
PROJECT_FIELDS = ("start", "due", "status")           # E3-R1-1: in this order, before stages
STATUSES = tuple(models.PROJECT_STATUSES)
KIND_KEYS = {
    "phase": ("kind", "task", "project", "from", "to"),
    "date": ("kind", "task", "project", "field", "from", "to"),
    "blocked": ("kind", "task", "project", "from", "to"),
    "project": ("kind", "task", "project", "from", "to"),
    "stage": ("kind", "task", "project", "from", "to"),
    "deleted": ("kind", "task", "project", "from", "to"),
    "board": ("kind", "task", "project", "from", "to"),
    "project_date": ("kind", "project", "field", "from", "to"),
    "status": ("kind", "project", "from", "to"),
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
    values its stage reader and its entry reader read, and its own start, due and status as
    stored (E3-R1-1). Nothing is normalised here."""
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
                              _entry_key(extra.get("entries")),
                              (p.start_date, p.due_date, p.status))
    return {"tasks": tasks, "projects": projects}


def _project_values(raw):
    start, due, status = raw
    return {"start": day(start), "due": day(due),
            "status": status if status in STATUSES else None}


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
    per project its own start, due (`project_date`) and status (`status`), removed stages
    (baseline order), added stages, changed stages (fields name, start, end, state, solo),
    added entries (stored order), removed entries (baseline order).
    Only objects held both before and after are compared; values are read (canonical days,
    the statuses, the stage and entry readers) only where the raw keys differ."""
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
    for pid, (skey, ekey, fkey) in after["projects"].items():
        old = before["projects"].get(pid)
        if old is None:
            continue
        if old[2] != fkey:
            was_p, now_p = _project_values(old[2]), _project_values(fkey)
            for f in ("start", "due"):
                if was_p[f] != now_p[f]:
                    out.append({"kind": "project_date", "project": pid, "field": f,
                                "from": was_p[f], "to": now_p[f]})
            if (was_p["status"] != now_p["status"] and was_p["status"] is not None
                    and now_p["status"] is not None):
                out.append({"kind": "status", "project": pid, "from": was_p["status"],
                            "to": now_p["status"]})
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
    """ASCII-only JSON (E3-R1-2): every non-ASCII character escaped, so a lone surrogate
    encodes, U+0085/U+2028/U+2029 need no special case and the bytes are the same on every
    platform."""
    return json.dumps(rec, ensure_ascii=True)


# the failure state (`history.HISTORY_ERROR`, `LAST_FAILURE`, `FAILURES`) and the logs stopped
# at the cap in this process (`history` keeps, per history path, the size at the refusal)
FAIL = {"error": None, "last": None, "count": 0}
STOPPED = {}


def note_failure(text_):
    """The one seat every refusal and failure passes through (R-E3-B9-8)."""
    FAIL["error"] = text_
    FAIL["last"] = text_
    FAIL["count"] += 1


class Recorder:
    """The board's baseline and the hook its write runs (mirrors the proposed
    `Board.save`/`save_atomic`)."""

    def __init__(self):
        self.base = {}

    def track(self, board, take=None):
        try:
            self.base[id(board)] = (take or snapshot)(board)
        except Exception as exc:                      # E3-R1-6: the baseline never raises
            note_failure(f"{type(exc).__name__}: {exc}")
            self.base[id(board)] = {"tasks": {}, "projects": {}}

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
                    "project_fields": list(PROJECT_FIELDS),
                    "project_statuses": list(STATUSES),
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

# the when strip `d` + `dec 25` — R-E4-B9-1 (00-e3-rulings.md, E4 integrator): the shipped `d`
# plans through the shipped strip (`strip.echo_due`) and, on its default `cascade` plan, moves
# through the shipped cascade (`plan_move` under `resolve_mode`, `apply_plan`), whose default rule
# pushes Checkout too: the real route writes 3 records (was: API pagos alone, 1 record).


def when_dec25(b):
    """`_commit_when` of `d` `dec 25` on API pagos, through the shipped strip and cascade; the
    cascade's snapshot (for its undo) or None."""
    from taskboard import strip
    t = b.task_by_id("t-api")
    wp = strip.echo_due(b, t, "dec 25", TODAY).plan
    assert isinstance(wp, strip.WhenPlan), wp
    if wp.kind == "cascade":
        plan = models.plan_move(b, t.id, wp.sd, wp.dd, models.resolve_mode(b, t.id), TODAY)
        snap = models.snapshot(b, plan)
        models.apply_plan(b, plan)
        return snap
    assert wp.kind == "set" and wp.field == "due", wp
    t.due_date = wp.target_iso
    return None


b = fixture()
when_dec25(b)
route("when_strip", "_commit_when → _apply_cascade",
      "`d` on API pagos, `dec 25`; the default rule pushes its dependent Checkout",
      REC.write(b))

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
snap = when_dec25(b)                       # R-E4-B9-1: the cascade `d`, then its one undo
assert snap is not None
REC.write(b)
models.restore(b, snap)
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

# --- E3 corrections -----------------------------------------------------------
# the project form `P` → `e`: the project's due slips and its status changes (E3-R1-1)
b = fixture()
acme = b.project_by_id("p-acme")
for k, v in {"status": "completed", "due_date": "2027-02-12"}.items():
    setattr(acme, k, v)                                # ProjectPicker._on_edited's setattr
models.apply_project_stages(b, acme, [dict(s) for s in acme.stages])
route("project_form_status_due", "ProjectPicker._on_edited",
      "`P` → `e` on Portal Acme: due Jan 29 → Feb 12, status on track → completed",
      REC.write(b))

# the Plan's keep with a deadline on a project with no due (`keep_plan`'s set_due), then `u`
b = fixture()
init = b.project_by_id("p-init")
init.stages.extend(dict(s) for s in plan_stages)
kt2 = Task("Entrevistas", "p-init", b.phases[0], start_date="2026-12-18",
           due_date="2026-12-24", stage="k1", id="t-k1", created=AT)
b.tasks.append(kt2)
init.due_date = "2026-12-30"                           # the deadline, the due was empty
route("plan_keep_deadline", "TaskboardApp.keep_plan",
      "`ctrl+s` on Sitio Initech with the deadline Dec 30: two stages, one task, the empty due set",
      REC.write(b))
init.stages[:] = []
b.tasks = [x for x in b.tasks if x.id != "t-k1"]
init.due_date = None                                   # action_undo (plan): the due given back
route("plan_keep_deadline_undo", "action_undo (plan)", "`u` after that keep: the due given back",
      REC.write(b, [deleted(kt2)], undo=True))

# a teammate's team.json sets a shared project's status in memory (`apply_config_to_board`,
# no write); two sync ticks with the same file; the owner's next write carries the change,
# stamped with that write's time (E3-R1-4, accepted as stated)
b = fixture()
for _tick in range(2):
    b.project_by_id("p-acme").status = "paused"
b.task_by_id("t-api").blocked = True
route("team_config_next_write", "_run_team_sync ×2 → apply_config_to_board; action_toggle_blocked",
      "two sync ticks set Portal Acme paused in memory; then `b` on API pagos", REC.write(b))
# the same when that next write is an undo: the team's change carries the undo mark (accepted)
b = fixture()
b.task_by_id("t-api").phase = "Done"
REC.write(b)
b.project_by_id("p-acme").status = "paused"
b.task_by_id("t-api").phase = "Doing"
route("team_config_next_write_is_undo", "_run_team_sync → apply_config_to_board; action_undo",
      "`]` on API pagos, a sync tick sets Portal Acme paused, then `u`", REC.write(b, undo=True))

# a project's own values that do not read: a status outside the statuses (only in memory:
# `Project.from_dict` coerces on load) writes nothing; a due that is not a day reads null
b = fixture()
acme = b.project_by_id("p-acme")
acme.status = "terminado"
acme.due_date = "mañana"
route("project_hostile", "any write",
      "Portal Acme's status set to `terminado` and its due to `mañana` in memory", REC.write(b))

# `u` over a stack of only stale entries writes nothing and marks nothing; the next `]` is a
# plain phase move (E3-R1-11)
b = fixture()
b.task_by_id("t-api").phase = "Done"
route("undo_stale_then_phase_move", "action_undo (only stale entries: no write), then "
      "action_phase_move", "`u` with nothing left to undo, then `]` on API pagos", REC.write(b))

# the project form's failed save and its rollback, then a write (E3-R1-12)
b = fixture()
acme = b.project_by_id("p-acme")
before_vars = {k: (list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v)
               for k, v in vars(acme).items()}        # the form's own copy (modals.py)
staged = [(x, x.stage) for x in b.tasks if x.project_id == acme.id]
acme.due_date = "2027-02-12"
form = [dict(s) for s in acme.stages][:2]
form[1]["name"] = "Desarrollo web"
models.apply_project_stages(b, acme, form)             # QA removed: Pruebas loses its stage
failed = REC.write(b, fail=True)                       # `Board.save` raising PermissionError
for k, v in before_vars.items():
    setattr(acme, k, v)
for x, sid in staged:
    x.stage = sid
R["form_failed_save_rollback"] = {
    "handler": "ProjectPicker._on_edited (save raising PermissionError, then its rollback)",
    "action": "`P` → `e` on Portal Acme: due, a rename and QA removed; the save fails",
    "lines": lines(failed), "next_write": lines(REC.write(b))}

# taking the baseline raises (E3-R1-6): the board still loads, the failure is counted, the
# baseline is empty, so the next write records nothing and the one after records again
b = fixture()
count_before = FAIL["count"]


def _boom(_board):
    raise ValueError("snapshot failed")


REC.track(b, take=_boom)
b.task_by_id("t-api").due_date = "2026-12-25"
first = REC.write(b)
b.task_by_id("t-api").due_date = "2026-12-29"
R["baseline_failed"] = {"handler": "Board.load with `history.snapshot` raising",
                        "action": "the board loads; `d` on API pagos twice",
                        "counted": FAIL["count"] - count_before, "failure_text": FAIL["last"],
                        "lines": lines(first), "write_after": lines(REC.write(b))}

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
    # a task of Portal Acme deleted before the move: its due slip and its deletion (E3-R1-7)
    {"kind": "date", "task": "t-old", "project": "p-acme", "field": "due",
     "from": "2026-12-10", "to": "2026-12-16", "at": "2026-12-09T15:00:00"},
    {"kind": "deleted", "task": "t-old", "project": "p-acme", "from": "Backlog", "to": None,
     "at": "2026-12-16T17:00:00"},
    {"kind": "project_date", "project": "p-acme", "field": "due", "from": "2027-01-22",
     "to": "2027-01-29", "at": "2026-12-16T17:05:00"},
]
ids = {"t-maq", "t-api", "t-chk", "t-qa"}


def moves(rec, project_id, task_ids, rule):
    """`rule`: "r1" — a moved task's line, or any kind line whose `project` is the moved
    project (E3-R1-7); "taskless" — E1's draft (a kind line with no task); "shipped" — a moved
    task's line only."""
    task = rec.get("task")
    if isinstance(task, str) and task in task_ids:
        return True
    if rule == "r1":
        return isinstance(rec.get("kind"), str) and rec.get("project") == project_id
    if rule == "taskless":
        return task is None and rec.get("project") == project_id
    return False


src_lines = [line_of(r) for r in src_hist]
moved = [ln for ln, r in zip(src_lines, src_hist) if moves(r, "p-acme", ids, "r1")]
kept = [ln for ln, r in zip(src_lines, src_hist) if not moves(r, "p-acme", ids, "r1")]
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
                                             if moves(r, "p-acme", ids, "shipped")]
                     + lines(board_rec),
                     "nc_taskless_only_target": [ln for ln, r in zip(src_lines, src_hist)
                                                 if moves(r, "p-acme", ids, "taskless")]
                     + lines(board_rec),
                     "deleted_task_lines_follow": [ln for ln, r in zip(src_lines, src_hist)
                                                   if r.get("task") == "t-old"]},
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
# ASCII-only lines (E3-R1-2): a lone surrogate in a task id or a stage name (a hand-edited board
# file or a teammate's team.json loads it intact) and a phase name holding U+2028 (PhaseEditor
# does not clean it): each one line that encodes, one line under `splitlines`, the value back
def _ascii_case(recs, value, pick):
    ln = lines(recs)[0]
    try:
        json.dumps(json.loads(ln), ensure_ascii=False).encode("utf-8")
        nc = "no error"
    except UnicodeEncodeError as exc:
        nc = type(exc).__name__
    return {"line": ln, "ascii": ln.isascii(),
            "splitlines": len(ln.splitlines()), "reads_back_equal": pick(json.loads(ln)) == value,
            "nc_ensure_ascii_false": nc,
            "nc_ensure_ascii_false_splitlines": len(json.dumps(
                json.loads(ln), ensure_ascii=False).splitlines())}


AS = {}
b = fixture()
sur = Task("Sustituto", "p-acme", "Backlog", due_date="2027-01-04", id="t\ud800")
b.tasks.append(sur)
REC.track(b)
sur.due_date = "2027-01-05"
AS["task_id_surrogate"] = _ascii_case(REC.write(b), "t\ud800", lambda r: r["task"])
b = fixture()
acme = b.project_by_id("p-acme")
form = [dict(s) for s in acme.stages]
form[2]["name"] = "QA\ud800"
models.apply_project_stages(b, acme, form)
AS["stage_name_surrogate"] = _ascii_case(REC.write(b), "QA\ud800", lambda r: r["to"])
b = fixture()
b.phases[1] = "En\u2028curso"
for x in b.tasks:
    if x.phase == "Doing":
        x.phase = "En\u2028curso"
REC.base[id(b)] = snapshot(b)
b.task_by_id("t-api").phase = "Done"
AS["phase_breaker"] = _ascii_case(REC.write(b), "En\u2028curso", lambda r: r["from"])
W["ascii_only"] = AS
# the kept `history.append` (inbox._dump_other's birth, the fixtures): the shipped one raises
# out of its caller on a lone surrogate; the wrapper writes the same ASCII line as the writer
sp = TMP / "shipped-append" / "board.json"
sp.parent.mkdir(parents=True, exist_ok=True)
try:
    history.append(sp, {"task": "t\ud800", "from": None, "to": "Backlog"}, at=NOW)
    shipped_raise = None
except Exception as exc:                               # the finding: only OSError is caught
    shipped_raise = type(exc).__name__
W["append_wrapper"] = {
    "record": {"task": "t\\ud800", "from": None, "to": "Backlog"},
    "line": lines(finish([{"task": "t\ud800", "from": None, "to": "Backlog"}], False, AT))[0],
    "shipped_raises": shipped_raise}
# a long board name (move record): cut to 200
long_name = "Cliente " + "x" * 10_000
rec = finish([{"kind": "board", "project": "p-acme", "from": "Main",
               "to": text(long_name)}], False)[0]
W["board_name_cut"] = {"typed_len": len(long_name), "to_len": len(rec["to"]),
                       "line_bytes": len(line_of(rec).encode("ascii"))}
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

# the newline guard, the cap and the stop after a refusal, on real files; every refusal and
# failure goes through `note_failure` (counted, the last text kept); a success clears only the
# shipped `HISTORY_ERROR` (E3-R1-3, R-E3-B9-8)
def append(path, recs, cap=CAP_BYTES):
    try:
        data = "".join(line_of(r) + "\n" for r in recs).encode("ascii")
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a+b") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            lead = b""
            if size:
                f.seek(-1, os.SEEK_END)
                if f.read(1) != b"\n":
                    lead = b"\n"
            key = str(path)
            if size + len(lead) + len(data) > cap or (key in STOPPED and size >= STOPPED[key]):
                STOPPED[key] = min(size, STOPPED.get(key, size))
                note_failure(FULL)
                return FULL
            f.write(lead + data)
    except Exception as exc:
        note_failure(f"{type(exc).__name__}: {exc}")
        return FAIL["last"]
    STOPPED.pop(str(path), None)
    FAIL["error"] = None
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
one_bytes = len((line_of(one[0]) + "\n").encode("ascii"))


def edge_file(path, size):
    """A sparse file of `size` bytes whose last byte is a newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.truncate(size - 1)
        f.seek(size - 1)
        f.write(b"\n")


c = TMP / "cap" / "history.jsonl"
edge_file(c, CAP_BYTES - one_bytes)
W["cap"] = {"one_record_bytes": one_bytes,
            "fits_at": CAP_BYTES - one_bytes, "fits": append(c, one) is None,
            "size_after_fit": c.stat().st_size}
n0 = FAIL["count"]
W["cap"]["one_more"] = append(c, one)
W["cap"]["size_after_refusal"] = c.stat().st_size
W["cap"]["refusal_counted"] = FAIL["count"] - n0
W["cap"]["error_after_refusal"] = FAIL["error"]
os.remove(c)
# the log stops (R-E1-B9-4): after a batch is refused, a smaller one that would fit is refused
# too, every refusal counted; renaming the file starts a new log
two = finish([{"kind": "date", "task": "t-api", "project": "p-acme", "field": "due",
               "from": "2026-12-22", "to": "2026-12-25"},
              {"kind": "date", "task": "t-chk", "project": "p-acme", "field": "due",
               "from": "2026-12-30", "to": "2027-01-04"}], False)
two_bytes = len("".join(line_of(r) + "\n" for r in two).encode("ascii"))
s = TMP / "stop" / "history.jsonl"
edge_file(s, CAP_BYTES - one_bytes - 1)                # room for one record, not for two
n0 = FAIL["count"]
ST = {"size_before": s.stat().st_size, "batch_bytes": two_bytes,
      "batch": append(s, two), "smaller_bytes": one_bytes,
      "smaller_fits_by_size": s.stat().st_size + one_bytes <= CAP_BYTES,
      "smaller": append(s, one)}
for _ in range(10):
    append(s, one)
ST["size_after"] = s.stat().st_size
ST["refusals_counted"] = FAIL["count"] - n0
ST["last_failure"] = FAIL["last"]
s.rename(s.with_name("history-old.jsonl"))             # the owner renames the full log
ST["after_rename"] = append(s, one)
ST["after_rename_lines"] = len(s.read_bytes().splitlines())
ST["error_after_success"] = FAIL["error"]
ST["last_failure_after_success"] = FAIL["last"]
W["cap"]["stop"] = ST
shutil.rmtree(s.parent)

# two processes appending to one file, 500 one-record writes each (E3-R1-9): run here on Linux;
# the test runs the same on windows-latest
pp = TMP / "procs" / "history.jsonl"
pp.parent.mkdir(parents=True, exist_ok=True)
child = r'''
import json, os, sys
path, who = sys.argv[1], sys.argv[2]
for i in range(500):
    rec = {"kind": "blocked", "task": f"t-{who}{i:03d}", "project": "p-acme",
           "from": False, "to": True, "at": "2026-12-18T10:30:00"}
    data = (json.dumps(rec, ensure_ascii=True) + "\n").encode("ascii")
    with open(path, "a+b") as f:
        f.seek(0, os.SEEK_END)
        lead = b""
        if f.tell():
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                lead = b"\n"
        f.write(lead + data)
'''
procs = [subprocess.Popen([sys.executable, "-I", "-c", child, str(pp), who])
         for who in ("a", "b")]
codes = [p_.wait() for p_ in procs]
W["two_processes"] = {"processes": 2, "appends_each": 500, "exit_codes": codes}
# (the count of blank lines is not stored: when one process reads the other's half-written last
# line, its newline guard adds a blank line, which the reader passes over; §4 counts the records)
EX["writer"] = W

# the rate and the years the cap holds (the routes' lines are the sample)
sample = [ln for r in R.values() for ln in r["lines"]]
avg = sum(len((ln + "\n").encode("ascii")) for ln in sample) / len(sample)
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
        if kind == "phase":                    # only an undo writes a `phase` kind line
            ok = ok and (f is None or isinstance(f, str)) and isinstance(t_, str) \
                and undo is True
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
    elif kind == "project_date":
        ok = ident("project") and obj.get("field") in ("start", "due") and dayv(f) and dayv(t_)
    elif kind == "status":
        ok = ident("project") and f in STATUSES and t_ in STATUSES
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
    for k in ("from", "to"):                   # a stage value: a fresh dict of its five keys
        if isinstance(out[k], dict):
            out[k] = {sk: out[k][sk] for sk in STAGE_FIELDS}
    if undo:
        out["undo"] = True
    out["at"] = at
    return out


def legacy_ok(obj):
    return (isinstance(obj.get("task"), str)
            and (obj.get("from") is None or isinstance(obj.get("from"), str))
            and isinstance(obj.get("to"), str) and isinstance(obj.get("at"), str))


MEMO = {}          # history path → (size, mtime_ns, records, skipped): the legacy view only
OPENS = {"n": 0}   # how many times the reader opened a history file (the flow view's cost)


def read(board_path, every_kind=False):
    """Both views; with no option an unchanged file (the size and modification time taken
    before the read equal the last read's) is not opened again (E3-R1-5); a new list each
    call."""
    path = history.history_path(board_path)
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return [], 0
    except OSError:
        return [], 1
    key = str(path)
    hit = MEMO.get(key) if not every_kind else None
    if hit is not None and hit[:2] == (st.st_size, st.st_mtime_ns):
        return list(hit[2]), hit[3]
    out, skipped, ok = _read_file(path, every_kind)
    if ok and not every_kind:
        MEMO[key] = (st.st_size, st.st_mtime_ns, out, skipped)
    return list(out), skipped


def _read_file(path, every_kind):
    out, skipped = [], 0
    try:
        OPENS["n"] += 1
        with open(path, "rb") as f:
            data = f.read(READ_MAX + 1)
    except OSError:
        return [], 1, False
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
    return out, skipped, True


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
               + R["project_form_status_due"]["lines"]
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


# the every-kind view's exact output for each shape R1 writes (R-E3-B9-9: R2's fixtures are
# built from these records and from no other shape)
def pick(route_lines, kind, **match):
    for ln in route_lines:
        r = json.loads(ln)
        if r.get("kind") == kind and all(r.get(k) == v for k, v in match.items()):
            return ln
    raise KeyError((kind, match))


MV = EX["moves"]
shape_src = {
    "legacy_phase_move": pick(R["phase_move"]["lines"], None),
    "legacy_birth": pick(R["add_strip"]["lines"], None),
    "phase_undo": pick(R["phase_undo"]["lines"], "phase"),
    "date": pick(R["when_strip"]["lines"], "date"),
    "date_undo": pick(R["due_undo"]["lines"], "date"),
    "blocked": pick(R["blocked_on"]["lines"], "blocked"),
    "project": pick(R["editor_three_fields"]["lines"], "project"),
    "project_to_inbox": pick(R["project_deleted"]["lines"], "project"),
    "stage": pick(R["stage_move"]["lines"], "stage"),
    "stage_cleared": pick(R["project_form"]["lines"], "stage"),
    "deleted": pick(R["delete"]["lines"], "deleted"),
    "deleted_put_back": pick(R["delete_undo"]["lines"], "deleted"),
    "board_project_move": MV["project_move"]["target_after"][-1],
    "board_task_move": MV["task_move"]["record_line"],
    "project_date": pick(R["project_form_status_due"]["lines"], "project_date"),
    "project_date_set": pick(R["plan_keep_deadline"]["lines"], "project_date"),
    "project_date_given_back": pick(R["plan_keep_deadline_undo"]["lines"], "project_date"),
    "status": pick(R["project_form_status_due"]["lines"], "status"),
    "stage_added": pick(R["plan_keep"]["lines"], "stage_added", stage="k2"),
    "stage_removed": pick(R["project_form"]["lines"], "stage_removed"),
    "stage_changed": pick(R["project_form"]["lines"], "stage_changed", field="end"),
    "entry_added": pick(R["entry_followup"]["lines"], "entry_added"),
    "entry_removed": pick(R["entry_task_undo"]["lines"], "entry_removed"),
}
sh = TMP / "shapes" / "board.json"
sh.parent.mkdir(parents=True, exist_ok=True)
history.history_path(sh).write_text("".join(ln + "\n" for ln in shape_src.values()),
                                    encoding="ascii")
sh_all, sh_sk = read(sh, every_kind=True)
sh_leg, sh_leg_sk = read(sh)
assert len(sh_all) == len(shape_src) and sh_sk == 0, (len(sh_all), sh_sk)
EX["reader_shapes"] = {
    "order": list(shape_src),
    "by_name": {name: {"line": ln, "every_kind": rec}
                for (name, ln), rec in zip(shape_src.items(), sh_all)},
    "kinds_seen": sorted({r["kind"] for r in sh_all}),
    "every_kind_skipped": sh_sk,
    "legacy_view": {"records": sh_leg, "skipped": sh_leg_sk},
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
    "kind_phase_without_undo": b'{"kind": "phase", "task": "t-api", "project": "p-acme", '
                               b'"from": "Done", "to": "Doing", "at": "2026-12-18T10:30:00"}',
    "kind_status_unknown": b'{"kind": "status", "project": "p-acme", "from": "on_track", '
                           b'"to": "terminado", "at": "2026-12-18T10:30:00"}',
    "kind_project_date_word": b'{"kind": "project_date", "project": "p-acme", "field": "due", '
                              b'"from": "2027-01-29", "to": "ma\\u00f1ana", '
                              b'"at": "2026-12-18T10:30:00"}',
    "kind_stage_extra_key": b'{"kind": "stage_added", "project": "p-acme", "stage": "s-x", '
                            b'"from": null, "to": {"name": "X", "start": null, "end": null, '
                            b'"state": "planned", "solo": false, "owner": "ana"}, '
                            b'"at": "2026-12-18T10:30:00"}',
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
                        "markup_kept": next(r["to"] for r in allk if r["kind"] == "stage_changed"),
                        "stage_extra_key_returned_keys": list(next(
                            r["to"] for r in allk if r["kind"] == "stage_added"))}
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

# the two-process file (§3) through the every-kind view
tp_recs, tp_sk = read(TMP / "procs" / "board.json", every_kind=True)
EX["writer"]["two_processes"].update({"records": len(tp_recs), "skipped": tp_sk})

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


# one paint of the flow view and its legend opens the history once; a repaint over an unchanged
# file opens it 0 times; an append between paints opens it once more (E3-R1-5)
def paint():
    n = OPENS["n"]
    views.render_flow(vb, False, None, today=TODAY, width=68)
    views.legend_entries("flow", vb, TODAY)
    return OPENS["n"] - n


history.read = lambda p, every_kind=False: read(p, every_kind)
MEMO.clear()
OP = {"first_paint": paint(), "unchanged_repaint": paint()}
append(history.history_path(vp), finish([{"kind": "blocked", "task": "t-chk",
                                          "project": "p-acme", "from": False, "to": True}],
                                        False))
OP["after_an_append"] = paint()
fresh = _read_file(history.history_path(vp), False)
OP["records_equal_a_fresh_read"] = read(vp) == (fresh[0], fresh[1])
calls = {"n": 0}


def _counting(p):
    calls["n"] += 1
    return real_read(p)


history.read = _counting
views.render_flow(vb, False, None, today=TODAY, width=68)
views.legend_entries("flow", vb, TODAY)
history.read = real_read
OP["shipped_reads_per_paint"] = calls["n"]
EX["existing_readers"]["opens_per_paint"] = OP

# ============================================================================
# 5b. the failure notice (mirrors `_warn_history_error` at the repaint, R-E3-B9-8)
# ============================================================================
class AppMirror:
    """`seen` is the failure count when the app started; a repaint shows `LAST_FAILURE` when the
    count rose and the text differs from the last one shown. With `shipped_gate` it shows the
    shipped `HISTORY_ERROR` instead (the NC: a later success clears it)."""

    def __init__(self, shipped_gate=False):
        self.seen, self.shown, self.notices, self.gate = FAIL["count"], None, [], shipped_gate

    def repaint(self):
        if FAIL["count"] == self.seen:
            return
        self.seen = FAIL["count"]
        txt = FAIL["error"] if self.gate else FAIL["last"]
        if txt and txt != self.shown:
            self.notices.append(txt)
            self.shown = txt


NT = {}
na_hist = TMP / "na" / "history.jsonl"
na_hist.mkdir(parents=True)                            # board A's history: a directory
nb_hist = TMP / "nb" / "history.jsonl"
app, app_nc = AppMirror(), AppMirror(shipped_gate=True)
append(na_hist, one)                                   # the capture view files into A: fails
append(nb_hist, one)                                   # then into B: succeeds
app.repaint()
app_nc.repaint()
NT["failure_then_success"] = {
    "notices": len(app.notices), "text_type": app.notices[0].split(":")[0],
    "names_board_a": "/na/" in app.notices[0].replace("\\", "/"),
    "error_after_b": FAIL["error"], "nc_shipped_gate_notices": len(app_nc.notices)}
cap_hist = TMP / "ncap" / "history.jsonl"
edge_file(cap_hist, CAP_BYTES - one_bytes + 1)         # one record no longer fits
app = AppMirror()
for _ in range(11):                                    # one refusal, then ten more
    append(cap_hist, one)
    app.repaint()
NT["eleven_refusals_one_session"] = {"notices": len(app.notices),
                                     "text": app.notices[0] if app.notices else None}
FAIL.update(error=None, last=None, count=0)            # a new launch: a new process
STOPPED.clear()
app = AppMirror()
append(cap_hist, one)
app.repaint()
NT["next_session"] = {"notices": len(app.notices),
                      "text": app.notices[0] if app.notices else None}
note_failure("OSError: before the app started")        # a failure counted before the app
app = AppMirror()
app.repaint()
app.repaint()                                          # a board switch (`B`) repaints again
NT["before_the_app"] = {"notices": len(app.notices)}
EX["notice"] = NT
shutil.rmtree(cap_hist.parent)

# ============================================================================
# 6. privacy: no title, note, URL, image, entry text, owner or stakeholder in any line
# ============================================================================
secrets = ["Maquetas", "API pagos", "Checkout", "Pruebas", "Llamar a Globex",
           "API de pagos sin credenciales", "maria", "Escribí a soporte",
           "Llegaron las credenciales", "Faltan textos legales", "ana", "luis",
           "Configurar sandbox", "wait for Globex", "Revisar contrato"]
all_lines = [ln for r in R.values() for ln in r["lines"]]


def strings(v):
    """Every text of a decoded record, keys and nested values included."""
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from strings(x)


def found_in(line_list):
    """Each line decoded (`json.loads`) before the search (R-E3-B9-7): a raw search misses a
    planted text the ASCII writer escaped."""
    return sorted({s for s in secrets for ln in line_list for v in strings(json.loads(ln))
                   if s in v})


nc_line = line_of(dict(json.loads(R["entry_followup"]["lines"][0]), text="Escribí a soporte"))
EX["privacy"] = {"planted": secrets, "lines_searched": len(all_lines),
                 "found": found_in(all_lines),
                 "nc_entry_text": {"line": nc_line,
                                   "raw_search_finds": '"Escribí a soporte"' in nc_line,
                                   "decoded_search_finds": found_in([nc_line])}}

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
t_leg = best(lambda: (MEMO.clear(), read(yf)))         # a cold read (the memo emptied)
read(yf)
t_hit = best(lambda: read(yf))                         # an unchanged file again
t_all = best(lambda: read(yf, every_kind=True))
t_ship = best(lambda: history.read(yf))
print(f"reference timings (not stored): record (snapshot+changes) {t_rec * 1000:.1f} ms "
      f"(a snapshot with no baseline, as at load: {t_full * 1000:.1f} ms; an entry added to a "
      f"project of 200: {t_ent * 1000:.1f} ms) "
      f"vs the board's serialisation {t_save * 1000:.1f} ms; legacy read {t_leg * 1000:.1f} ms;"
      f" again unchanged {t_hit * 1000:.2f} ms; every-kind read {t_all * 1000:.1f} ms; shipped read of the same file "
      f"{t_ship * 1000:.1f} ms")

shutil.rmtree(TMP, ignore_errors=True)          # the throwaway files go
shutil.rmtree(os.environ["HOME"], ignore_errors=True)
out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(EX, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {out}")
