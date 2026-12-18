"""Compute the entry-log examples quoted in incG2/01-requirements.md.

Mirrors the intended contract of incG2 (I-G2-1, I-G2-2, the entry line on `E`)
over the shipped modules, without editing anything under `taskboard/`:

* the shared cleaning rule (`strip.clean_line`, `strip.STRIP_MAX_CHARS`) and the
  strip's cut (`strip._cut`);
* the entry grammar `[kind:] text [@owner] [+stakeholder ...] [next <day>] [<day>]`:
  kinds b/n/t/r and the Spanish words (first letter or any prefix, case and
  accents folded), default note, `@owner` unique name/handle prefix lookup,
  `+stakeholders`, `next <day>` through `dates.read_date_word` (two words then
  one), a task's trailing date word (two words then one, one word kept as
  title), first letter upper-cased;
* the default follow-up: two working days on the project's calendar
  (`dates.add_workdays` + `dates.Calendar`), 2026-12-17 -> 2026-12-21, and
  2026-12-22 when 2026-12-21 is a holiday;
* the pure reader of stored entries (total on hostile values), open roadblocks
  with `silent_days`, and `stage_blocked`;
* the echo (see `echo_entry` below), the commit outcomes and the undo
  confirmations, all read from this file by the requirements;
* the strip's placeholder, cue and key hint (`keymap.key_line`), and the cut
  echo at 194 columns;
* the stakeholder clause reads a person's email through `people.Person.email` as
  incG1 pins it, never sent (incG2 owns no people-directory email rule).

TODAY is Thursday 2026-12-17. Every computed date, day count, echo, message,
stored example, cut and hint below is computed, never typed in the requirements.
HOME is forced to a throwaway folder before any `taskboard` import. Run from the
repository root with the project interpreter:

    /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-17-batch-03/incG2/examples/compute_examples.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unicodedata
from datetime import date
from pathlib import Path
from types import SimpleNamespace

os.environ["HOME"] = tempfile.mkdtemp(prefix="incg2-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from taskboard import dates, models, people, strip, views      # noqa: E402
from taskboard.keymap import key_line                           # noqa: E402
TODAY = date(2026, 12, 17)
assert TODAY.weekday() == 3, "TODAY must be a Thursday"

# ---------------------------------------------------------------------------
# constants under test (examples.json carries every one)
# ---------------------------------------------------------------------------
STRIP_MAX_CHARS = strip.STRIP_MAX_CHARS             # 200
ENTRIES_MAX = 1000
ENTRY_FIELD_MAX = 200
STAKEHOLDERS_MAX = 20
DEFAULT_FOLLOW_WD = 2
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
ENTRY_KINDS = ("roadblock", "note", "task", "followup", "resolved")

# R-E5-4: the kind words are EXACT (folded): the single letter, the full Spanish
# word, the full English word; any other colon-ended word stays text
KIND_WORDS = (
    ("roadblock", ("b", "bloqueo", "roadblock")),
    ("note", ("n", "nota", "note")),
    ("task", ("t", "tarea", "task")),
    ("resolved", ("r", "resuelto", "resolved")),
)

MESSAGES = {
    "no_target": "select a stage, a task or a roadblock first",
    "resolve_needs_roadblock": "r resolves the SELECTED roadblock: select it first",
    "owner_unknown": "@{raw} is not in the people directory — add them in People (@).",
    "owner_ambiguous": "@{raw} matches more than one person — type more of the name.",
    "owner_many": "One owner per entry — keep one @name.",
    "stake_unknown": "+{raw} is not in the people directory — add them in People (@).",
    "stake_ambiguous": "+{raw} matches more than one person — type more of the name.",
    "stake_many": "Too many stakeholders — an entry takes at most 20.",
    "cue": "b roadblock · n note · t task · r resolve — then what happened; "
           "@owner +stakeholder next <day>",
    "placeholder": "b: el proveedor no entrega la API @maria next fri",
    "save_failure_prefix": "Could not save the board: ",
    "entries_full": f"This project's log is full — it keeps at most {ENTRIES_MAX} entries.",
}
UNDO_TEXTS = {
    "non_task": "Undone — the entry left {stage}.",
    "task": "Undone — the task and its entry left {stage}.",
    # E3-G2-8: the entry's stage names no stage of its project at undo time
    "non_task_gone": "Undone — the entry left the log.",
    "task_gone": "Undone — the task and its entry left the log.",
}


def fold(s: str) -> str:
    return people.fold(s)


def mon_d(d: date) -> str:
    return f"{views.GRID_MONTHS[d.month - 1]} {d.day}"


def day_label(d: date) -> str:
    """`<Weekday> <Mon D>` from fixed tables (never strftime)."""
    return f"{WEEKDAYS[d.weekday()]} {mon_d(d)}"


# ---------------------------------------------------------------------------
# fixture: one board, one project, stages (I-G1-1 shape), entries, people
# ---------------------------------------------------------------------------
def person(handle, name, role="", note="", email=""):
    return SimpleNamespace(id=handle, name=name, role=role, note=note, email=email)


PEOPLE = {
    "maria": person("maria", "María Torres", "Líder de desarrollo", "",
                    "maria.torres@estudio.mx"),
    "ana": person("ana", "Ana Ruiz", "Diseño", "", "ana.ruiz@estudio.mx"),
    "luis": person("luis", "Luis Pérez", "Infraestructura", "",
                   "luis.perez@estudio.mx"),
    "laura": person("laura", "Laura Méndez", "Product owner · Acme",
                    "Aprueba entregables de Acme", "laura.mendez@acme.com"),
    "jlopez": person("jlopez", "Jorge López", "Proveedor · PagosYa",
                     "Cuenta de la API de pagos", "jlopez@pagosya.mx"),
    "marta": person("marta", "Marta Gil", "Contabilidad", "", "marta@estudio.mx"),
    "pedro": person("pedro", "Pedro Ruiz", "Soporte", "", ""),
}

STAGES = [
    SimpleNamespace(id="s1", name="Descubrimiento", start="2026-11-16", end="2026-11-27",
                    state="done"),
    SimpleNamespace(id="s2", name="Diseño", start="2026-11-30", end="2026-12-11",
                    state="done"),
    SimpleNamespace(id="s3", name="Integración", start="2026-12-07", end="2026-12-23",
                    state="active"),
    SimpleNamespace(id="s4", name="Lanzamiento", start="2026-12-28", end="2027-01-15",
                    state="planned"),
]


def entry(eid, stage, kind, at, text, owner=None, nxt=None, stakeholders=(),
          parent=None, task_id=None):
    return {"id": eid, "stage": stage, "kind": kind, "at": at, "text": text,
            "owner": owner, "next": nxt, "stakeholders": list(stakeholders),
            "parent": parent, "task_id": task_id}


ENTRIES = [
    entry("e1", "s1", "note", "2026-11-16", "Kickoff con Acme; alcance firmado",
          stakeholders=["laura"]),
    entry("e2", "s1", "note", "2026-11-24", "Acme pide incluir facturación en la fase 2",
          stakeholders=["laura"]),
    entry("e3", "s2", "roadblock", "2026-12-02", "Acme no aprueba los mockups",
          owner="ana", nxt="2026-12-07", stakeholders=["laura"]),
    entry("f1", "s2", "followup", "2026-12-04",
          "Llamada con Laura: cambios menores al menú", parent="e3"),
    entry("r1", "s2", "resolved", "2026-12-08", "Aprobados con cambios", parent="e3"),
    entry("e4", "s3", "roadblock", "2026-12-09",
          "El proveedor no entrega la API de pagos", owner="maria", nxt="2026-12-15",
          stakeholders=["jlopez"]),
    entry("f2", "s3", "followup", "2026-12-10",
          "María escribió al proveedor; promete el viernes", parent="e4"),
    entry("f3", "s3", "followup", "2026-12-14",
          "Sin respuesta; escalado a Jorge López", parent="e4"),
    entry("e5", "s2", "note", "2026-12-11", "Diseño entregado a desarrollo"),
    entry("e6", "s3", "roadblock", "2026-12-15", "Ambiente de QA caído",
          owner="luis", nxt="2026-12-18"),
    entry("f4", "s3", "followup", "2026-12-16", "Luis reinstala el servidor de QA",
          parent="e6"),
    entry("e7", "s3", "task", "2026-12-16", "Acme pide SSO: se agrega la tarea",
          stakeholders=["laura"], task_id="t-sso"),
]

PROJECT = {"id": "p-portal", "name": "Portal Acme", "stages": STAGES,
           "entries": ENTRIES}
PROJECTS = [PROJECT, {"id": "p-app", "name": "App móvil", "stages": [], "entries": []}]
# R-E3-2: a task's stage is the `Task.stage` FIELD (incG1); `extra["stage"]` is
# read only as a legacy value when the attribute is absent.
TASKS = {"t-sso": SimpleNamespace(id="t-sso", project_id="p-portal", stage="s3", extra={}),
         "t-pagos": SimpleNamespace(id="t-pagos", project_id="p-portal", stage="s3",
                                    extra={}),
         "t-nostage": SimpleNamespace(id="t-nostage", project_id="p-portal", stage=None,
                                      extra={}),
         "t-ghost": SimpleNamespace(id="t-ghost", project_id="p-portal", stage="s9",
                                    extra={})}


def task_stage_of(project, task):
    """Mirror of incG1's `models.task_stage(project, task)` (R-E1-3, R-E3-2):
    project first; the `stage` field, else legacy `extra["stage"]` only when the
    attribute is absent; None when the id names no stage of `project`."""
    if task is None or isinstance(task, (str, int, float, bool, list, tuple, dict)):
        return None
    if hasattr(task, "stage"):
        raw = task.stage
    else:
        extra = getattr(task, "extra", None)
        raw = extra.get("stage") if isinstance(extra, dict) else None
    if not isinstance(raw, str):
        return None
    sid = models.strip_controls(raw).strip()
    if not sid or len(sid) > 64 or any(ch.isspace() for ch in sid):
        return None
    if project is not None and sid not in {st.id for st in (project.get("stages") or [])}:
        return None
    return sid


def project_entries(project) -> list[dict]:
    """Mirror of `entries.project_entries(project)`: total on stored values."""
    if not isinstance(project, dict):
        return []
    raw = project.get("entries")
    if not isinstance(raw, list) or len(raw) > ENTRIES_MAX:
        return []
    out, seen = [], set()
    for item in raw:
        if not isinstance(item, dict):
            continue
        ident = _field(item.get("id"))
        kind = item.get("kind")
        at = models.parse_iso(item.get("at")) if isinstance(item.get("at"), str) else None
        if not ident or ident in seen or kind not in ENTRY_KINDS or at is None:
            continue
        seen.add(ident)
        raw_st = item.get("stakeholders")
        stake = []
        if isinstance(raw_st, list):
            for h in raw_st:
                if isinstance(h, str):
                    h = _field(h)
                    if h and h not in stake and len(stake) < STAKEHOLDERS_MAX:
                        stake.append(h)
        out.append({"id": ident, "stage": _opt(item.get("stage")),
                    "kind": kind, "at": at.isoformat(), "text": _field(item.get("text")),
                    "owner": _opt(item.get("owner")),
                    "next": (_n.isoformat() if (_n := _read_date(item.get("next"))) else None),
                    "stakeholders": stake, "parent": _opt(item.get("parent")),
                    "task_id": _opt(item.get("task_id"))})
    return out


def _field(value) -> str:
    if not isinstance(value, str):
        return ""
    cleaned = " ".join(models.strip_controls(value).split())[:ENTRY_FIELD_MAX].strip()
    return cleaned


def _opt(value):
    if not isinstance(value, str):
        return None
    cleaned = _field(value)
    return cleaned or None


def _read_date(value) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def open_roadblocks(project, today: date) -> list[dict]:
    es = project_entries(project)
    resolved_parents = {e["parent"] for e in es
                        if e["kind"] == "resolved" and e["parent"]}
    out = []
    for e in es:
        if e["kind"] != "roadblock" or e["id"] in resolved_parents:
            continue
        children = [x for x in es if x["kind"] == "followup" and x["parent"] == e["id"]]
        notes = [date.fromisoformat(e["at"])] + [date.fromisoformat(x["at"]) for x in children]
        last_note = max(notes)
        nxt = date.fromisoformat(e["next"]) if e["next"] else None
        # E3-G2-10 (conductor ruling at E4): the latest follow-up carrying `next`
        # is the one with the latest `at`, ties broken by stored order (the later
        # stored wins) — not simply the last stored
        latest = None
        for child in children:
            if child["next"] and (latest is None or child["at"] >= latest["at"]):
                latest = child
        if latest is not None:
            nxt = date.fromisoformat(latest["next"])
        silent = ((today - nxt).days
                  if nxt is not None and nxt < today and last_note < nxt else None)
        out.append({"id": e["id"], "stage": e["stage"], "entry": e, "opened": e["at"],
                    "last_note": last_note.isoformat(),
                    "next": nxt.isoformat() if nxt else None,
                    "owner": e["owner"], "silent_days": silent})
    return out


def stage_blocked(project, stage_id, today: date) -> bool:
    # E3-G2-8/E3-G2-9: a stage id that names no stage of the project is never blocked
    if stage_id is None or stage_id not in {st.id for st in (project.get("stages") or [])}:
        return False
    return any(r["stage"] == stage_id for r in open_roadblocks(project, today))


def is_open_entry(project, entry_dict, today: date) -> bool:
    return (entry_dict is not None and entry_dict.get("kind") == "roadblock"
            and any(r["id"] == entry_dict.get("id") for r in open_roadblocks(project, today)))


# ---------------------------------------------------------------------------
# target resolution (selection)
# ---------------------------------------------------------------------------
def current_stage(project, today: date):
    sts = project.get("stages") or []
    if not sts:
        return None
    live = []
    for st in sts:
        s = models.parse_iso(st.start)
        e = models.parse_iso(st.end)
        if s is not None and s <= today and (e is None or today <= e):
            live.append(st)
    if live:
        return live[-1]
    ahead = [st for st in sts
             if (s := models.parse_iso(st.start)) is not None and s > today]
    if ahead:
        return ahead[0]
    return sts[-1]


def find_project(pid):
    return next((p for p in PROJECTS if p.get("id") == pid), None)


def stage_by_id(project, sid):
    return next((s for s in (project.get("stages") or []) if s.id == sid), None)


def resolve_target(selection, today: date):
    """(project, stage, entry|None) or None; mirrors `entries.entry_target`.

    E3-G2-8: a selected entry whose stage names no stage of its project (a stage
    deleted in incG1's editor) still targets its project with stage None, so a
    follow-up or resolution on it stays possible; every other line is refused."""
    proj = stage = ent = None
    if isinstance(selection, tuple) and selection:
        if selection[0] == "entry" and len(selection) == 3:
            proj = find_project(selection[1])
            if proj is not None:
                ent = next((e for e in project_entries(proj) if e["id"] == selection[2]),
                           None)
                if ent is None:
                    return None
                stage = stage_by_id(proj, ent["stage"])
                return proj, stage, ent
        elif selection[0] == "stage" and len(selection) == 3:
            proj = find_project(selection[1])
            if proj is not None:
                stage = stage_by_id(proj, selection[2])
                if stage is None:
                    return None
        elif selection[0] == "task" and len(selection) == 2:
            task = TASKS.get(selection[1])
            if task is not None:
                proj = find_project(task.project_id)
                if proj is not None:
                    sid = task_stage_of(proj, task)       # two arguments, project first
                    stage = stage_by_id(proj, sid) if sid else None
                    if stage is None:
                        return None
        elif selection[0] == "project" and len(selection) == 2:
            proj = find_project(selection[1])
            if proj is not None:
                stage = current_stage(proj, today)
                if stage is None:
                    return None
    elif selection is None:
        active = list(PROJECTS)
        if len(active) == 1:
            proj = active[0]
            stage = current_stage(proj, today)
            if stage is None:
                return None
    if proj is None or stage is None:
        return None
    return proj, stage, ent


def names_on_board(selection) -> bool:
    """Whether a `stage_sel` value names an entry, stage or task on the open board."""
    if not isinstance(selection, tuple) or not selection:
        return False
    if selection[0] == "task" and len(selection) == 2:
        return selection[1] in TASKS
    if selection[0] in ("entry", "stage") and len(selection) == 3:
        proj = find_project(selection[1])
        if proj is None:
            return False
        if selection[0] == "stage":
            return stage_by_id(proj, selection[2]) is not None
        return any(e["id"] == selection[2] for e in project_entries(proj))
    return False


def app_selection(stage_sel, selected_task_id=None, focused_project_id=None):
    """Mirror of `TaskboardApp._entry_selection` (R-E3-3): incG3's `stage_sel` when
    it names something on the open board, else the selected task, else the focused
    project, else None. incG2 defines no selection attribute of its own."""
    if names_on_board(stage_sel):
        return stage_sel
    if selected_task_id in TASKS:
        return ("task", selected_task_id)
    if find_project(focused_project_id) is not None:
        return ("project", focused_project_id)
    return None


# ---------------------------------------------------------------------------
# parser and echo
# ---------------------------------------------------------------------------
def kind_of(head: str):
    h = fold(head)
    if not h:
        return None
    for kind, words in KIND_WORDS:
        if h in words:
            return kind
    return None


def find_hits(q: str):
    q = fold(q)
    if q in PEOPLE:
        return [PEOPLE[q]]
    return [p for h, p in PEOPLE.items()
            if h.startswith(q) or fold(p.name).startswith(q)
            or any(w.startswith(q) for w in fold(p.name).split())]


def parse_line(raw: str, today: date) -> dict:
    cleaned = strip.clean_line(raw)
    words = cleaned.split()
    out = {"cleaned": cleaned, "kind": "note", "explicit": False, "text": "",
           "owner": None, "owner_raw": None, "stakeholders": [], "next": None,
           "due": None, "errors": []}
    if words and ":" in words[0]:
        head, _, rest = words[0].partition(":")
        kind = kind_of(head)
        if kind:
            out["kind"], out["explicit"] = kind, True
            words = ([rest] if rest else []) + words[1:]
    owner_tokens, stake_tokens, keep = [], [], []
    next_date = None
    i = 0
    while i < len(words):
        w = words[i]
        if w.lower() == "next" and i + 1 < len(words):
            found = False
            for n in (2, 1):
                cand_words = words[i + 1:i + 1 + n]
                if len(cand_words) < n:
                    continue
                try:
                    d = dates.read_date_word(" ".join(cand_words), today)
                except dates.DateWordError:
                    continue
                if d is not None:
                    next_date, i, found = d, i + 1 + n, True
                    break
            if found:
                continue
            keep.append(w)
            i += 1
            continue
        if w.startswith("@") and len(w) > 1:
            owner_tokens.append(w)
            i += 1
            continue
        if w.startswith("+") and len(w) > 1 and w[1].isalpha():
            stake_tokens.append(w)
            i += 1
            continue
        keep.append(w)
        i += 1

    if len(owner_tokens) > 1:
        out["errors"].append(MESSAGES["owner_many"])
    elif owner_tokens:
        raw_o = owner_tokens[0][1:]
        hits = find_hits(raw_o)
        out["owner_raw"] = raw_o
        if not hits:
            out["errors"].append(MESSAGES["owner_unknown"].format(raw=raw_o))
        elif len(hits) > 1:
            out["errors"].append(MESSAGES["owner_ambiguous"].format(raw=raw_o))
        else:
            out["owner"] = hits[0].id

    seen = []
    for tok in stake_tokens:
        raw_s = tok[1:]
        hits = find_hits(raw_s)
        if not hits:
            out["errors"].append(MESSAGES["stake_unknown"].format(raw=raw_s))
        elif len(hits) > 1:
            out["errors"].append(MESSAGES["stake_ambiguous"].format(raw=raw_s))
        elif hits[0].id not in seen:
            seen.append(hits[0].id)
    if len(seen) > STAKEHOLDERS_MAX:
        out["errors"].append(MESSAGES["stake_many"])
    out["stakeholders"] = seen

    if out["kind"] == "task":
        for tail_len in (2, 1):
            if len(keep) <= tail_len:
                continue
            try:
                d = dates.read_date_word(" ".join(keep[-tail_len:]), today)
            except dates.DateWordError:
                continue
            if d is not None:
                out["due"] = d
                keep = keep[:-tail_len]
                break
    out["next"] = next_date
    text = " ".join(keep)
    out["text"] = (text[:1].upper() + text[1:]) if text else ""
    return out


def person_words(person_obj, mail=False):
    if mail and person_obj.email:
        return f"{person_obj.name} <{person_obj.email}>"
    return person_obj.name


def stake_clause(stake_ids):
    if not stake_ids:
        return ""
    return " · stakeholder " + ", ".join(
        person_words(PEOPLE[h], mail=True) for h in stake_ids)


def default_follow(today: date, holiday: date | None = None) -> date:
    hol = frozenset({holiday}) if holiday else frozenset()
    return dates.add_workdays(today, DEFAULT_FOLLOW_WD, dates.Calendar(holidays=hol))


def log_full(project) -> bool:
    """E3-G2-5, R-E5-3: a stored list at or over `entries_max` items takes no more
    (one more would make the whole value unreadable to the one reader, and an
    over-cap list is never replaced)."""
    raw = project.get("entries")
    return isinstance(raw, list) and len(raw) >= ENTRIES_MAX


def commit_entries(stored, new_entry):
    """E3-G2-5, R-E5-3: the stored `entries` value after one commit. A non-list is
    replaced by a list holding only the new entry (`u` puts the old value back); a
    list gains the entry at its end, its unreadable items kept (the reader skips
    them). A list at or over the cap never gets here: the echo refuses it."""
    if not isinstance(stored, list):
        return [new_entry]
    assert len(stored) < ENTRIES_MAX, "the echo refuses a full or over-cap log"
    return list(stored) + [new_entry]


def echo_entry(raw: str, selection, today: date) -> dict:
    """Refusal precedence (E3-G2-6), pinned: target -> cue -> parse error ->
    kind refusal -> full log -> ok."""
    target = resolve_target(selection, today)
    if target is None:
        return {"ok": False, "text": MESSAGES["no_target"], "plan": None}
    proj, stage, sel_entry = target
    r = parse_line(raw, today)
    if not r["text"] and r["kind"] != "resolved":
        return {"ok": False, "text": MESSAGES["cue"], "plan": None}
    if r["errors"]:
        return {"ok": False, "text": r["errors"][0], "plan": None}
    sel_block = sel_entry if is_open_entry(proj, sel_entry, today) else None
    stake = stake_clause(r["stakeholders"])

    if r["kind"] == "resolved":
        if sel_block is None:
            return {"ok": False, "text": MESSAGES["resolve_needs_roadblock"], "plan": None}
        if log_full(proj):
            return {"ok": False, "text": MESSAGES["entries_full"], "plan": None}
        others = [rb for rb in open_roadblocks(proj, today)
                  if rb["stage"] == sel_block["stage"] and rb["id"] != sel_block["id"]]
        days = (today - date.fromisoformat(sel_block["at"])).days
        body = f"resolves «{sel_block['text']}» · open {days} days"
        if r["text"]:
            body += f" · «{r['text']}»"
        if stage is not None:              # a deleted stage: no stage clause
            if others:
                body += f" · {stage.name} stays blocked ({len(others)} more)"
            else:
                body += f" · {stage.name} back on track"
        body += stake
        return {"ok": True, "text": body,
                "plan": {"kind": "resolved", "project_id": proj["id"],
                         "stage": sel_block["stage"],
                         "at": today.isoformat(), "text": r["text"],
                         "owner": None, "next": None, "stakeholders": r["stakeholders"],
                         "parent": sel_block["id"], "task_id": None}}

    if r["kind"] == "note" and sel_block is not None:
        if log_full(proj):
            return {"ok": False, "text": MESSAGES["entries_full"], "plan": None}
        nxt = r["next"]
        body = (f"follow-up on «{sel_block['text']}» · «{r['text']}» · "
                + (f"next follow-up {day_label(nxt)}" if nxt else
                   "no new date (add next <day>)"))
        silent = next((rb["silent_days"] for rb in open_roadblocks(proj, today)
                       if rb["id"] == sel_block["id"]), None)
        if silent is not None:
            body += " · clears «no follow-up»"
        body += stake
        return {"ok": True, "text": body,
                "plan": {"kind": "followup", "project_id": proj["id"],
                         "stage": sel_block["stage"],
                         "at": today.isoformat(), "text": r["text"], "owner": r["owner"],
                         "next": nxt.isoformat() if nxt else None,
                         "stakeholders": r["stakeholders"], "parent": sel_block["id"],
                         "task_id": None}}

    if stage is None:
        # a selected entry on a deleted stage: only a follow-up or resolution lands
        return {"ok": False, "text": MESSAGES["no_target"], "plan": None}
    if log_full(proj):
        return {"ok": False, "text": MESSAGES["entries_full"], "plan": None}
    where = f"{stage.name} ({proj['name']})"

    if r["kind"] == "roadblock":
        nxt = r["next"] or default_follow(today)
        default_clause = "" if r["next"] else " (2 wd, default)"
        owner_clause = (f"owner {PEOPLE[r['owner']].name}" if r["owner"]
                        else "sin responsable")
        body = (f"roadblock «{r['text']}» · in {where} · {owner_clause} · "
                f"follow-up {day_label(nxt)}{default_clause}{stake} · "
                f"the stage turns blocked")
        return {"ok": True, "text": body,
                "plan": {"kind": "roadblock", "project_id": proj["id"], "stage": stage.id,
                         "at": today.isoformat(), "text": r["text"], "owner": r["owner"],
                         "next": nxt.isoformat(), "stakeholders": r["stakeholders"],
                         "parent": None, "task_id": None}}

    if r["kind"] == "task":
        due = r["due"]
        due_clause = f"due {day_label(due)}" if due else "no due"
        body = f"new task «{r['text']}» · in {where} · {due_clause}{stake}"
        return {"ok": True, "text": body,
                "plan": {"kind": "task", "project_id": proj["id"], "stage": stage.id,
                         "at": today.isoformat(), "text": r["text"], "owner": r["owner"],
                         "next": None, "due": due.isoformat() if due else None,
                         "stakeholders": r["stakeholders"], "parent": None,
                         "task_id": None}}

    body = f"note «{r['text']}» · in {where} · {day_label(today)}{stake}"
    return {"ok": True, "text": body,
            "plan": {"kind": "note", "project_id": proj["id"], "stage": stage.id,
                     "at": today.isoformat(), "text": r["text"], "owner": r["owner"],
                     "next": r["next"].isoformat() if r["next"] else None,
                     "stakeholders": r["stakeholders"], "parent": None, "task_id": None}}


def outcome_for(plan, extra=None) -> str:
    stage = stage_by_id(find_project(plan["project_id"]), plan["stage"])
    kind = plan["kind"]
    if kind == "roadblock":
        text = f"Logged roadblock «{plan['text']}» · {stage.name} is blocked"
        if plan["owner"] is None:
            text += " · sin responsable"
        return text
    if kind == "note":
        return f"Noted «{plan['text']}» · {stage.name}"
    if kind == "followup":
        text = f"Follow-up on «{extra['roadblock_text']}»"
        if plan["next"]:
            text += f" · next {day_label(date.fromisoformat(plan['next']))}"
        return text
    if kind == "resolved":
        return f"Resolved «{extra['roadblock_text']}»"
    if kind == "task":
        return f"Added task «{plan['text']}» · {stage.name}"
    raise AssertionError(kind)


# ===========================================================================
# compute
# ===========================================================================
o: dict = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "today_label": day_label(TODAY),
    "constants": {
        "strip_max_chars": STRIP_MAX_CHARS,
        "entries_max": ENTRIES_MAX,
        "entry_field_max": ENTRY_FIELD_MAX,
        "stakeholders_max": STAKEHOLDERS_MAX,
        "default_follow_wd": DEFAULT_FOLLOW_WD,
        "entry_keys": ["id", "stage", "kind", "at", "text", "owner", "next",
                       "stakeholders", "parent", "task_id"],
        "entry_kinds": list(ENTRY_KINDS),
    },
    "messages": MESSAGES,
    "undo_texts": UNDO_TEXTS,
    "placeholder": MESSAGES["placeholder"],
    "cue": MESSAGES["cue"],
}

# --- dates, labels ---------------------------------------------------------
o["labels"] = {d: {"mon_d": mon_d(date.fromisoformat(d)),
                   "day_label": day_label(date.fromisoformat(d))}
               for d in ("2026-12-09", "2026-12-15", "2026-12-17", "2026-12-18",
                         "2026-12-21", "2026-12-22")}
o["day_label"] = {d: day_label(date.fromisoformat(d))
                  for d in ("2026-12-09", "2026-12-15", "2026-12-17", "2026-12-18",
                            "2026-12-21", "2026-12-22")}
o["default_follow"] = {
    "from_today": default_follow(TODAY).isoformat(),
    "from_today_label": day_label(default_follow(TODAY)),
    "from_friday": default_follow(date(2026, 12, 18)).isoformat(),
    "from_saturday": default_follow(date(2026, 12, 19)).isoformat(),
    "from_sunday": default_follow(date(2026, 12, 20)).isoformat(),
    "with_holiday_monday": default_follow(TODAY, date(2026, 12, 21)).isoformat(),
    "with_holiday_label": day_label(default_follow(TODAY, date(2026, 12, 21))),
}
board = SimpleNamespace(settings={})
o["default_follow"]["board_calendar_from_today"] = dates.add_workdays(
    TODAY, DEFAULT_FOLLOW_WD, models.board_calendar(board)).isoformat()

# --- people (names and their Person.email as incG1 pins it) -----------------
o["people"] = {h: {"name": p.name, "email": p.email,
                   "shown_mail": person_words(p, mail=True),
                   "shown_plain": person_words(p, mail=False)}
               for h, p in PEOPLE.items()}

# --- stored entries reader -------------------------------------------------
o["stored"] = {
    "roadblock": entry("e-new-rb", "s3", "roadblock", "2026-12-17",
                       "El proveedor no entrega los certificados", owner="maria",
                       nxt="2026-12-21", stakeholders=["jlopez"]),
    "with_no_owner": entry("e-new-rb2", "s3", "roadblock", "2026-12-17",
                           "Ambiente de QA caído", owner=None, nxt="2026-12-21"),
    "note": entry("e-new-n", "s3", "note", "2026-12-17", "Acme pide facturación",
                  stakeholders=["laura"]),
    "task": entry("e-new-t", "s3", "task", "2026-12-17", "Probar pagos en sandbox",
                  stakeholders=["jlopez"], task_id="t-new"),
    "followup": entry("e-new-f", "s3", "followup", "2026-12-17",
                      "Llamada al proveedor", parent="e4", nxt="2026-12-18"),
    "resolved": entry("e-new-r", "s3", "resolved", "2026-12-17", "", parent="e6"),
}

hostile_cases = {
    "not_a_list": 7,
    "non_dicts": [7, "x", None],
    "bad_kind": [entry("a", "s3", "bogus", "2026-12-17", "x")],
    "bad_at": [entry("a", "s3", "note", "nope", "x")],
    "no_id": [{"kind": "note", "at": "2026-12-17", "text": "x"}],
    "duplicate_id": [entry("a", "s3", "note", "2026-12-17", "one"),
                     entry("a", "s3", "note", "2026-12-17", "two")],
}
o["hostile_read"] = {name: [e["id"] + "|" + e["text"] for e in
                            project_entries({"entries": value})]
                     for name, value in hostile_cases.items()}
hostile_entry = {"id": " e1\x07 ", "stage": "s3 ", "kind": "note",
                 "at": " 2026-12-17 ", "text": "hola\x07 mundo" + "x" * 300,
                 "owner": 7, "next": "bad", "stakeholders": ["laura", 7, "laura", "jlo\x07"],
                 "parent": [], "task_id": None}
o["hostile_read"]["hostile_fields"] = project_entries({"entries": [hostile_entry]})
o["hostile_read"]["hostile_fields_text_len"] = len(
    project_entries({"entries": [hostile_entry]})[0]["text"])
many = [entry(f"e{i}", "s3", "note", "2026-12-17", "x") for i in range(ENTRIES_MAX + 1)]
exact = many[:ENTRIES_MAX]
o["hostile_read"]["over_max_len"] = len(project_entries({"entries": many}))
o["hostile_read"]["at_max_len"] = len(project_entries({"entries": exact}))
o["hostile_read"]["none_project_len"] = len(project_entries(None))
o["hostile_read"]["non_project_len"] = len(project_entries(7))     # E3-G2-19

# --- E3-G2-5: committing onto a hostile or full stored value ---------------
_new = entry("e-new", "s3", "note", "2026-12-17", "Nueva")
_valid = entry("e1", "s3", "note", "2026-12-16", "Previa")
o["commit_hostile"] = {
    "not_a_list": [e["id"] for e in project_entries(
        {"entries": commit_entries(7, _new)})],
    "non_dict_items": [e["id"] for e in project_entries(
        {"entries": commit_entries([7, "x", _valid], _new)})],
    "non_dict_items_stored_len": len(commit_entries([7, "x", _valid], _new)),
    "at_max_echo": None,       # filled below, through the echo
    "over_max_echo": None,     # R-E5-3: filled below, through the echo
}

# --- open roadblocks / silent days / stage_blocked -------------------------
o["open_roadblocks"] = {
    rb["id"]: {k: v for k, v in rb.items() if k != "id"}
    for rb in open_roadblocks(PROJECT, TODAY)
}
o["silent_by_today"] = {
    "e4": {d: next(rb["silent_days"] for rb in
                   open_roadblocks(PROJECT, date.fromisoformat(d)) if rb["id"] == "e4")
           for d in ("2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17")},
    "e6": {d: next(rb["silent_days"] for rb in
                   open_roadblocks(PROJECT, date.fromisoformat(d)) if rb["id"] == "e6")
           for d in ("2026-12-17", "2026-12-18", "2026-12-19")},
}
followed_after_due = {"id": "p-portal", "name": "Portal Acme", "stages": STAGES,
                      "entries": ENTRIES + [entry("f-late", "s3", "followup",
                                                  "2026-12-16", "Escrito tras la fecha",
                                                  parent="e4")]}
o["silent_after_due_followed"] = next(
    rb["silent_days"] for rb in open_roadblocks(followed_after_due, TODAY)
    if rb["id"] == "e4")
# E3-G2-10: two follow-ups on `e4` stored out of date order (the later-written
# one stored first), and two written the same day (stored order breaks the tie)
followups_out_of_order = {
    "id": "p-portal", "name": "Portal Acme", "stages": STAGES,
    "entries": [e for e in ENTRIES if e["id"] == "e4"] + [
        entry("f-late", "s3", "followup", "2026-12-16", "Escrito después",
              nxt="2026-12-21", parent="e4"),
        entry("f-early", "s3", "followup", "2026-12-12", "Escrito antes",
              nxt="2026-12-18", parent="e4")]}
followups_same_day = {
    "id": "p-portal", "name": "Portal Acme", "stages": STAGES,
    "entries": [e for e in ENTRIES if e["id"] == "e4"] + [
        entry("f-first", "s3", "followup", "2026-12-16", "Primero del día",
              nxt="2026-12-18", parent="e4"),
        entry("f-second", "s3", "followup", "2026-12-16", "Segundo del día",
              nxt="2026-12-21", parent="e4")]}
o["latest_followup"] = {
    name: {k: rb[k] for k in ("last_note", "next", "silent_days")}
    for name, proj in (("out_of_order", followups_out_of_order),
                       ("same_day", followups_same_day))
    for rb in open_roadblocks(proj, TODAY) if rb["id"] == "e4"
}
o["stage_blocked"] = {sid: stage_blocked(PROJECT, sid, TODAY)
                      for sid in ("s1", "s2", "s3", "s4", "sx", None)}
# E3-G2-7: the Roadblock dates are ISO strings (`next` str or None)
o["open_roadblocks_types"] = {
    rb["id"]: {k: type(rb[k]).__name__ for k in ("opened", "last_note", "next")}
    for rb in open_roadblocks(PROJECT, TODAY)
}

# --- current stage and target selection -----------------------------------
o["current_stage"] = {d: (current_stage(PROJECT, date.fromisoformat(d)).id
                           if current_stage(PROJECT, date.fromisoformat(d)) else None)
                      for d in ("2026-11-01", "2026-11-20", "2026-12-05", "2026-12-17",
                                "2026-12-31", "2027-02-01")}
o["targets"] = {}
for name, sel in (("project", ("project", "p-portal")),
                  ("stage_s2", ("stage", "p-portal", "s2")),
                  ("entry_e5", ("entry", "p-portal", "e5")),
                  ("entry_e4", ("entry", "p-portal", "e4")),
                  ("task_t_sso", ("task", "t-sso")),
                  ("none", None),
                  ("unknown_stage", ("stage", "p-portal", "nope")),
                  ("task_no_stage", ("task", "t-nostage")),
                  ("task_ghost_stage", ("task", "t-ghost")),
                  ("foreign_entry", ("entry", "p-other", "e9"))):
    t = resolve_target(sel, TODAY)
    o["targets"][name] = (None if t is None else
                          {"project": t[0]["id"], "stage": t[1].id,
                           "entry": t[2]["id"] if t[2] else None})

# --- R-E3-3: the app's selection from `stage_sel` (E3-G2-2) ----------------
_sel_cases = {
    "stage_sel_entry_e5": (("entry", "p-portal", "e5"), "t-sso", "p-portal"),
    "stage_sel_stage_s2": (("stage", "p-portal", "s2"), None, None),
    "stage_sel_task_t_sso": (("task", "t-sso"), None, None),
    "foreign_entry_then_task": (("entry", "p-other", "e9"), "t-sso", None),
    "stale_stage_then_project": (("stage", "p-portal", "nope"), None, "p-portal"),
    "nothing": (None, None, None),
}
o["selection"] = {}
for name, (sel, tid, pid) in _sel_cases.items():
    got = app_selection(sel, tid, pid)
    t = resolve_target(got, TODAY)
    o["selection"][name] = {
        "selection": list(got) if got else None,
        "target_stage": (t[1].id if t and t[1] else None),
    }

# --- parsing examples ------------------------------------------------------
parse_lines = [
    "el proveedor no entrega la API",
    "b: api caída @maria next fri +jlo",
    "bloqueo: api caída @maria",
    "nota: acme pide facturación",
    "tarea: revisar contrato",
    "resuelto: servidor de QA reinstalado",
    "resolve: servidor de QA reinstalado",
    "x: no es tipo",
    "t: probar pagos en sandbox fri +jlopez",
    "t: revisar contrato",
    "t: mañana",
    "t: llamar jan 11",
    "t: llamar 9999-12-31",
    "b: con next no fecha @maria",
    "b: con next fri",
    "b: next 2026-12-20 y listo",
    "r:",
    "  b:  api   caída  ",
    "B: mayúscula",
    "n: ácido",
    "n: texto next",
    # R-E5-4: the full English words, and ordinary colon-ended words that stay text
    "roadblock: api caída @maria",
    "note: acme pide facturación",
    "task: revisar contrato",
    "resolved: servidor de QA reinstalado",
    "Re: llamada con el proveedor",
    "No: hay acuerdo",
    "Ta: pendiente",
    "block: api caída",
    "bloq: api caída",
    "res: servidor de QA reinstalado",
]
o["parse"] = {}
for line in parse_lines:
    r = parse_line(line, TODAY)
    o["parse"][line] = {
        "cleaned": r["cleaned"], "kind": r["kind"], "text": r["text"],
        "owner": r["owner"], "stakeholders": r["stakeholders"],
        "next": r["next"].isoformat() if r["next"] else None,
        "due": r["due"].isoformat() if r["due"] else None,
        "errors": r["errors"],
    }

o["clean"] = {
    "crlf": strip.clean_line("b: api\r\ncaída @maria"),
    "control": strip.clean_line("n: hola\x07 mundo"),
    "tabs": strip.clean_line("n:\tuno\tdos"),
    "unicode": strip.clean_line("t: mañana ñ"),
    "long_len": len(strip.clean_line("b: " + "x" * 250)),
    "long_tail": strip.clean_line("b: " + "x" * 250)[-4:],
}

# --- echo scenarios --------------------------------------------------------
o["echo"] = {
    "roadblock_owner_mail": echo_entry("b: el proveedor no entrega los certificados "
                                       "@maria next mon +jlo", ("stage", "p-portal", "s3"),
                                       TODAY)["text"],
    "roadblock_no_owner_default": echo_entry("b: ambiente de QA caído",
                                             ("stage", "p-portal", "s3"), TODAY)["text"],
    "roadblock_default_with_holiday": "",
    "note": echo_entry("nota: acme pide facturación +laura", ("stage", "p-portal", "s3"),
                       TODAY)["text"],
    "note_no_email_stakeholder": echo_entry("nota: avisar al soporte +pedro",
                                            ("stage", "p-portal", "s3"), TODAY)["text"],
    "task_with_due": echo_entry("t: probar pagos en sandbox fri +jlopez",
                                ("stage", "p-portal", "s3"), TODAY)["text"],
    "task_no_due": echo_entry("t: revisar contrato", ("stage", "p-portal", "s3"),
                              TODAY)["text"],
    "followup_next": echo_entry("n: llamada al proveedor next fri",
                                ("entry", "p-portal", "e4"), TODAY)["text"],
    "followup_no_next": echo_entry("n: sin fecha",
                                   ("entry", "p-portal", "e4"), TODAY)["text"],
    "followup_followed": echo_entry("n: revisado con luis next mon",
                                    ("entry", "p-portal", "e6"), TODAY)["text"],
    "resolve_stays_blocked": echo_entry("r: servidor de QA reinstalado",
                                        ("entry", "p-portal", "e6"), TODAY)["text"],
    "resolve_blank_stays_blocked": echo_entry("r:", ("entry", "p-portal", "e6"),
                                              TODAY)["text"],
    "resolve_no_roadblock": echo_entry("r: listo", ("stage", "p-portal", "s3"),
                                       TODAY)["text"],
    "no_target": echo_entry("n: algo", None, TODAY)["text"],
    "state_only_cue": echo_entry("", ("stage", "p-portal", "s3"), TODAY)["text"],
    "partial_cue": echo_entry("b: @maria next fri", ("stage", "p-portal", "s3"),
                              TODAY)["text"],
    "unknown_owner": echo_entry("b: algo @nadie", ("stage", "p-portal", "s3"),
                                TODAY)["text"],
    "ambiguous_owner": echo_entry("b: algo @ma", ("stage", "p-portal", "s3"),
                                  TODAY)["text"],
    "many_owners": echo_entry("b: algo @maria @luis", ("stage", "p-portal", "s3"),
                              TODAY)["text"],
    "unknown_stake": echo_entry("n: algo +nadie", ("stage", "p-portal", "s3"),
                                TODAY)["text"],
    "ambiguous_stake": echo_entry("n: algo +ma", ("stage", "p-portal", "s3"),
                                  TODAY)["text"],
    "resolve_with_stake": echo_entry("r: listo +laura", ("entry", "p-portal", "e6"),
                                     TODAY)["text"],
    # E3-G2-6: the pinned precedence (target -> cue -> parse error -> kind refusal)
    "empty_no_target": echo_entry("", None, TODAY)["text"],
    "resolve_none_multi": echo_entry("r: listo", None, TODAY)["text"],
    "resolve_no_roadblock_e3": echo_entry("r: listo", ("entry", "p-portal", "e3"),
                                          TODAY)["text"],
    "resolve_no_roadblock_e5": echo_entry("r: listo", ("entry", "p-portal", "e5"),
                                          TODAY)["text"],
}
_single = [PROJECT]
_PROJECTS_SAVE = PROJECTS
PROJECTS = _single
o["echo"]["resolve_no_roadblock_none_single"] = echo_entry("r: listo", None, TODAY)["text"]
o["echo"]["empty_single_cue"] = echo_entry("", None, TODAY)["text"]
PROJECTS = _PROJECTS_SAVE

# R-E5-4: `Re:` on a selected open roadblock is a follow-up, never a resolution
o["echo"]["re_on_roadblock"] = echo_entry("Re: llamada con el proveedor",
                                          ("entry", "p-portal", "e4"), TODAY)["text"]
o["echo"]["no_on_stage"] = echo_entry("No: hay acuerdo", ("stage", "p-portal", "s3"),
                                      TODAY)["text"]

# E3-G2-5: a stored list already at `entries_max` refuses the commit
_full = {"id": "p-portal", "name": "Portal Acme", "stages": STAGES, "entries": exact}
PROJECTS = [_full]
_full_echo = echo_entry("n: algo", ("stage", "p-portal", "s3"), TODAY)
o["commit_hostile"]["at_max_echo"] = {"text": _full_echo["text"], "ok": _full_echo["ok"]}
# R-E5-3: a stored list OVER the cap (1,001 items) refuses the commit the same way;
# nothing is replaced, so its entries stay on disk
PROJECTS = [{**_full, "entries": many}]
_over_echo = echo_entry("n: algo", ("stage", "p-portal", "s3"), TODAY)
o["commit_hostile"]["over_max_echo"] = {"text": _over_echo["text"], "ok": _over_echo["ok"]}
PROJECTS = _PROJECTS_SAVE

# E3-G2-8: stage s3 deleted in incG1's editor; e4/e6 stay open on the ghost id
_ghost = {"id": "p-portal", "name": "Portal Acme",
          "stages": [st for st in STAGES if st.id != "s3"], "entries": ENTRIES}
PROJECTS = [_ghost, PROJECTS[1]]
_gt = resolve_target(("entry", "p-portal", "e6"), TODAY)
_g_follow = echo_entry("n: revisado con luis next mon", ("entry", "p-portal", "e6"), TODAY)
_g_resolve = echo_entry("r: listo", ("entry", "p-portal", "e6"), TODAY)
o["ghost"] = {
    "deleted_stage": "s3",
    "target_e6": {"project": _gt[0]["id"], "stage": _gt[1].id if _gt[1] else None,
                  "entry": _gt[2]["id"]},
    "open_roadblocks": [rb["id"] for rb in open_roadblocks(_ghost, TODAY)],
    "stage_blocked_s3": stage_blocked(_ghost, "s3", TODAY),
    "followup_echo": _g_follow["text"],
    "followup_plan_stage": _g_follow["plan"]["stage"],
    "followup_plan_parent": _g_follow["plan"]["parent"],
    "resolve_echo": _g_resolve["text"],
    "resolve_plan_stage": _g_resolve["plan"]["stage"],
    "resolve_plan_parent": _g_resolve["plan"]["parent"],
    "roadblock_refused": echo_entry("b: otro bloqueo", ("entry", "p-portal", "e6"),
                                    TODAY)["text"],
    "note_on_task_entry_refused": echo_entry("n: algo", ("entry", "p-portal", "e7"),
                                             TODAY)["text"],
    "undo_text": UNDO_TEXTS["non_task_gone"],
    "undo_task_text": UNDO_TEXTS["task_gone"],
}
PROJECTS = _PROJECTS_SAVE
# a lone roadblock in the stage: back on track
alone = {"id": "p-portal", "name": "Portal Acme", "stages": STAGES,
         "entries": [e for e in ENTRIES if e["id"] in ("e6", "f4")]}
_PROJECTS, _PROJECTS_SAVE = PROJECTS, PROJECTS
PROJECTS = [alone]
o["echo"]["resolve_back_on_track"] = echo_entry("r:", ("entry", "p-portal", "e6"),
                                                TODAY)["text"]
o["echo"]["resolve_back_on_track_no_stage"] = resolve_target(
    ("entry", "p-portal", "e6"), TODAY)[1].name
PROJECTS = _PROJECTS_SAVE

# default follow-up echo with a holiday calendar (mirror only the date)
holiday_follow = default_follow(TODAY, date(2026, 12, 21))
o["echo"]["roadblock_default_with_holiday"] = (
    f"roadblock «Ambiente de QA caído» · in Integración (Portal Acme) · "
    f"sin responsable · follow-up {day_label(holiday_follow)} (2 wd, default) · "
    f"the stage turns blocked")

# echo cut at the 194-column screen (strip content width 194)
long_echo = echo_entry(
    "b: el proveedor no entrega los certificados de la API de pagos ni la "
    "documentación técnica del servicio @maria next mon +jlopez",
    ("stage", "p-portal", "s3"), TODAY)["text"]
o["echo_cut"] = {"full_len": len(long_echo),
                 "cut_194": strip._cut(long_echo, 194),
                 "cut_194_len": views.vis(strip._cut(long_echo, 194)),
                 "cut_80": strip._cut(long_echo, 80),           # E3-G2-18
                 "cut_80_len": views.vis(strip._cut(long_echo, 80))}

# --- plans / stored landing ------------------------------------------------
def plan_of(raw, selection):
    return echo_entry(raw, selection, TODAY)["plan"]


plan_follow = plan_of("n: llamada al proveedor next fri", ("entry", "p-portal", "e4"))
plan_follow_no_next = plan_of("n: sin fecha", ("entry", "p-portal", "e4"))
plan_resolve = plan_of("r: servidor de QA reinstalado", ("entry", "p-portal", "e6"))
plan_resolve_blank = plan_of("r:", ("entry", "p-portal", "e6"))
plan_task = plan_of("t: probar pagos en sandbox fri +jlopez",
                    ("stage", "p-portal", "s3"))
plan_note_s2 = plan_of("n: diseño entregado a desarrollo",
                       ("entry", "p-portal", "e5"))
plan_rb = plan_of("b: el proveedor no entrega los certificados @maria next mon +jlo",
                  ("stage", "p-portal", "s3"))
plan_rb_no_owner = plan_of("b: ambiente de QA caído", ("stage", "p-portal", "s3"))

o["plans"] = {
    "roadblock_owner": plan_rb,
    "roadblock_no_owner": plan_rb_no_owner,
    "note_s2": plan_note_s2,
    "followup": plan_follow,
    "followup_no_next": plan_follow_no_next,
    "resolved": plan_resolve,
    "resolved_blank": plan_resolve_blank,
    "task": plan_task,
    # E3-G2-1 / R-E3-2: the stage is the task's `stage` FIELD (keyword `stage=`),
    # never `extra["stage"]`; `extra` carries `people` only when there are any
    "task_fields": {
        "title": plan_task["text"], "project_id": plan_task["project_id"],
        "phase": "Backlog", "start_date": TODAY.isoformat(),
        "due_date": plan_task["due"], "stage": plan_task["stage"],
        "extra": ({"people": plan_task["stakeholders"]}
                  if plan_task["stakeholders"] else {}),
    },
}
_built = SimpleNamespace(**o["plans"]["task_fields"])
_stored = {"stage": _built.stage}                  # `Board._to_dict` writes the field
_reloaded = SimpleNamespace(stage=_stored.get("stage"), extra={})
o["plans"]["task_stage"] = {
    "before_save": task_stage_of(PROJECT, _built),
    "after_reload": task_stage_of(PROJECT, _reloaded),
    "plan_stage": plan_task["stage"],
}
assert o["plans"]["task_stage"]["before_save"] == plan_task["stage"]
assert o["plans"]["task_stage"]["after_reload"] == plan_task["stage"]

# --- outcomes and undo confirmations --------------------------------------
e4_text = next(e["text"] for e in ENTRIES if e["id"] == "e4")
e6_text = next(e["text"] for e in ENTRIES if e["id"] == "e6")
o["outcomes"] = {
    "roadblock_owner": outcome_for(plan_rb),
    "roadblock_no_owner": outcome_for(plan_rb_no_owner),
    "note": outcome_for(plan_note_s2),
    "followup_next": outcome_for(plan_follow, {"roadblock_text": e4_text}),
    "followup_no_next": outcome_for(plan_follow_no_next, {"roadblock_text": e4_text}),
    "resolved": outcome_for(plan_resolve, {"roadblock_text": e6_text}),
    "task": outcome_for(plan_task),
}
o["outcomes"]["status_line"] = {
    "roadblock_owner": o["outcomes"]["roadblock_owner"] + " · u undo",
    "task": o["outcomes"]["task"] + " · u undo",
}
o["undo"] = {
    "roadblock": UNDO_TEXTS["non_task"].format(stage="Integración"),
    "task": UNDO_TEXTS["task"].format(stage="Integración"),
    "resolved": UNDO_TEXTS["non_task"].format(stage="Integración"),
    "stage_gone": UNDO_TEXTS["non_task_gone"],
    "task_stage_gone": UNDO_TEXTS["task_gone"],
}

# --- hints -----------------------------------------------------------------
hint_pairs = [("b:", "roadblock"), ("n:", "note"), ("t:", "task"),
              ("r:", "resolve"), ("@", "owner"), ("+", "stakeholder"),
              ("next", "<day>"), ("↵", "log it"), ("esc", "close")]
o["hint"] = {
    "pairs": hint_pairs,
    "plain_194": key_line(hint_pairs, 194).plain,
    "plain_118": key_line(hint_pairs, 118).plain,
    "plain_80": key_line(hint_pairs, 80).plain,               # E3-G2-18
    "plain_80_len": views.vis(key_line(hint_pairs, 80).plain),
}
o["key_row"] = {"keys": "E", "show": "E", "action": "entry_strip", "label": "Entry",
                "universal": False, "priority": False, "views": None, "primary": True,
                "group": "task", "bar": True}
o["key_token"] = f"{o['key_row']['show']} {o['key_row']['label']}"

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
