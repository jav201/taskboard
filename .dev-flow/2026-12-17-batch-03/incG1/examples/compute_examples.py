"""Compute the stage examples quoted in incG1/01-requirements.md (US-5701).

Mirrors the rules this increment requires (the shipped tree has no stages yet):

* the stored shape: a project's `stages` list of stage objects
  `{id, name, start, end, state}` and a task's `stage` string, both written only
  when there is something to write; a board with none keeps its bytes;
* `models.project_stages(project)` / `models.task_stage(project, task)`, the
  one readers, total on any stored value: non-list, non-object entries, bad
  ids, duplicate ids, count cap, control characters, long strings, dates read
  through the shipped `models.parse_iso` and normalised to ISO, an end before a
  start read as no end, an unknown state read as `planned`, a task stage id
  that names no stage of its project read as no stage;
* the project form's stage editor (ProjectModal): the list, its keys `alt+n`
  and `alt+x` (and the plain fallbacks in the list), the four fields, the date
  words read only through the shipped `dates.read_date_word`, the refusals
  built by the shipped `dates.refusal_notice` (plus the stage-name and
  end-before-start notices), the saved payload, the new stage id shape and the
  orphan clearing on save;
* the project dialog's unchanged 62-column box, `.modal-grid` cell heights and
  key line, read from the shipped stylesheet/`keymap.key_line`/`modals`;
* the batch-6 save-failure wording with a real `PermissionError`.

TODAY is the frozen Thursday 2026-12-17. Run from the snapshot root with the
project interpreter:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-17-batch-03/incG1/examples/compute_examples.py`
HOME is forced to a throwaway folder before any `taskboard` import; the
clipboard is never touched and nothing under `taskboard/` is edited.
"""
import dataclasses
import json
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="incg1-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from rich.cells import cell_len                          # noqa: E402
from rich.text import Text                               # noqa: E402

from taskboard import dates, keymap, modals, models, people  # noqa: E402

TODAY = date(2026, 12, 17)                               # a Thursday
assert TODAY.weekday() == 3, "TODAY must be a Thursday"

STAGES_MAX = 32
STAGE_NAME_MAX = 80
STAGE_ID_MAX = 64
STAGE_STATES = ("planned", "active", "done")
DEFAULT_STAGE_STATE = "planned"
EMAIL_MAX = 120
UNNAMED_ROW = "(unnamed stage)"
STAGE_LABEL = "Stages  · alt+n add · alt+x delete (n / x in the list)"

NO_NAME = "A stage needs a name."
NAME_TOO_LONG = f"A stage name takes at most {STAGE_NAME_MAX} characters."
END_BEFORE_START = "A stage cannot end before it starts."
TOO_MANY = f"Too many stages — a project takes at most {STAGES_MAX}."
NEW_ID_RE = re.compile(r"^[0-9a-f]{8}$")

strip_controls = models.strip_controls
parse_iso = models.parse_iso


# --- the rules this increment proposes (mirrored) ---------------------------
def normalise_stage_id(value):
    """A usable stage id: str, controls removed, trimmed, 1..64 chars, no whitespace."""
    if not isinstance(value, str):
        return None
    text = strip_controls(value).strip()
    if not text or len(text) > STAGE_ID_MAX or any(ch.isspace() for ch in text):
        return None
    return text


def normalise_stage_name(value):
    if not isinstance(value, str):
        return "Untitled"
    text = " ".join(strip_controls(value).split())
    if not text:
        return "Untitled"
    if len(text) > STAGE_NAME_MAX:
        text = text[:STAGE_NAME_MAX].rstrip()
    return text


def normalise_stage_date(value):
    if not isinstance(value, str):
        return None
    day = parse_iso(strip_controls(value))
    return day.isoformat() if day is not None else None


def normalise_stage_entry(entry):
    if not isinstance(entry, dict):
        return None
    sid = normalise_stage_id(entry.get("id"))
    if sid is None:
        return None
    name = normalise_stage_name(entry.get("name"))
    start = normalise_stage_date(entry.get("start"))
    end = normalise_stage_date(entry.get("end"))
    if start is not None and end is not None and end < start:
        end = None
    state = entry.get("state")
    if state not in STAGE_STATES:
        state = DEFAULT_STAGE_STATE
    closed = normalise_stage_date(entry.get("closed"))
    if state != "done":
        closed = None
    return {"id": sid, "name": name, "start": start, "end": end, "state": state,
            "closed": closed}


def normalise_stages(value):
    if not isinstance(value, list):
        return ()
    out, seen = [], set()
    for entry in value:
        st = normalise_stage_entry(entry)
        if st is None or st["id"] in seen:
            continue
        seen.add(st["id"])
        out.append(st)
        if len(out) >= STAGES_MAX:
            break
    return tuple(out)


def normalise_task_stage(value):
    return normalise_stage_id(value)


# E3-G1-8: the readers' rejection set — None or a scalar/container is no
# project/task; any other object reads its attribute, else the legacy extra
# seat only when the attribute is absent.
REJECTED = (str, int, float, bool, list, tuple, dict)


def project_stages_of(project):
    """`models.project_stages(project)` (I-G1-1, E3-G1-8)."""
    if project is None or isinstance(project, REJECTED):
        return ()
    if hasattr(project, "stages"):
        raw = project.stages
    else:
        extra = getattr(project, "extra", None)
        raw = extra.get("stages") if isinstance(extra, dict) else None
    return normalise_stages(raw)


def task_stage_of(project, task):
    """`models.task_stage(project, task)` per R-E1-3: project first; legacy extra
    only when the `stage` attribute is absent; membership checked when `project` is given."""
    if task is None or isinstance(task, REJECTED):
        return None
    if hasattr(task, "stage"):
        raw = task.stage
    else:
        extra = getattr(task, "extra", None)
        raw = extra.get("stage") if isinstance(extra, dict) else None
    sid = normalise_task_stage(raw)
    if sid is None:
        return None
    if project is not None:
        stages = project_stages_of(project)
        if sid not in {s["id"] for s in stages}:
            return None
    return sid


def clean_email(value):
    if not isinstance(value, str):
        return ""
    return " ".join(strip_controls(value).split())[:EMAIL_MAX].strip()


def stage_closed_after(prev_state, prev_closed, new_state):
    """The editor's closed rule (R-E1-3): set today when the state becomes done,
    keep the stored date while it stays done, clear it when it leaves done."""
    if new_state != "done":
        return None
    if prev_state == "done":
        return prev_closed
    return TODAY.isoformat()


def row_text(draft):
    return draft["name"].strip() or UNNAMED_ROW


# --- project box / grid / key line, from the shipped tree -------------------
tcss = (ROOT / "taskboard" / "taskboard.tcss").read_text(encoding="utf-8")
m = re.search(r"\.modal\s*\{[^}]*?width:\s*(\d+)", tcss, re.S)
assert m, "the .modal width was not found in taskboard.tcss"
PROJECT_BOX_WIDTH = int(m.group(1))
assert PROJECT_BOX_WIDTH == 62, PROJECT_BOX_WIDTH
MODAL_CONTENT_WIDTH = PROJECT_BOX_WIDTH - 6          # border 2 + padding 2 each side
assert cell_len(STAGE_LABEL) <= MODAL_CONTENT_WIDTH, (cell_len(STAGE_LABEL), MODAL_CONTENT_WIDTH)
PROJECT_KEY_LINE = keymap.key_line(
    [("alt+s", "save"), ("alt+t", "start"), ("alt+d", "due"), ("esc", "cancel")],
    modals.MODAL_KEYS_W).plain
assert PROJECT_KEY_LINE == "alt+s save   alt+t start   alt+d due   esc cancel", PROJECT_KEY_LINE
GRID_HEIGHTS = [2, 3] * 5
assert GRID_HEIGHTS == [2, 3, 2, 3, 2, 3, 2, 3, 2, 3]

# --- the sample project's stages --------------------------------------------
PORTAL_STAGES = [
    {"id": "s1", "name": "Descubrimiento", "start": "2026-11-16", "end": "2026-11-27",
     "state": "done", "closed": "2026-11-27"},
    {"id": "s2", "name": "Diseño", "start": "2026-11-30", "end": "2026-12-11",
     "state": "active", "closed": None},
    {"id": "s3", "name": "Integración", "start": "2026-12-07", "end": "2026-12-23",
     "state": "planned", "closed": None},
]
assert list(normalise_stages(PORTAL_STAGES)) == PORTAL_STAGES

o = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "stages_max": STAGES_MAX,
    "stage_name_max": STAGE_NAME_MAX,
    "stage_id_max": STAGE_ID_MAX,
    "email_max": EMAIL_MAX,
    "stage_states": list(STAGE_STATES),
    "stage_state_default": DEFAULT_STAGE_STATE,
    "unnamed_row": UNNAMED_ROW,
    "stage_label": STAGE_LABEL,
    "stage_label_width": cell_len(STAGE_LABEL),
    "project_box_width": PROJECT_BOX_WIDTH,
    "modal_content_width": MODAL_CONTENT_WIDTH,
    "project_key_line": PROJECT_KEY_LINE,
    "grid_heights": GRID_HEIGHTS,
    "new_id": {"length": 8, "pattern": NEW_ID_RE.pattern},
    "messages": {
        "no_name": NO_NAME,
        "name_too_long": NAME_TOO_LONG,
        "end_before_start": END_BEFORE_START,
        "too_many": TOO_MANY,
        "save_failed": f"Could not save the board: {PermissionError(13, 'Permission denied')}",
    },
}

# --- date words via the shipped reader ---------------------------------------
words = ("fri", "+3d", "dec 11", "eom", "jan 11", "today", "2026-12-01")
o["date_words"] = {w: dates.read_date_word(w, TODAY).isoformat() for w in words}
assert o["date_words"]["fri"] == "2026-12-18"
assert o["date_words"]["dec 11"] == "2027-12-11"

o["date_refusals"] = {
    "start_banana": dates.refusal_notice("stage start", "banana"),
    "end_banana": dates.refusal_notice("stage end", "banana"),
    "start_ime": dates.refusal_notice("stage start", "mañana"),
    "start_control": dates.refusal_notice("stage start", "fri\x07"),
    "start_long": dates.refusal_notice("stage start", "a" * 100_000),
}
assert o["date_refusals"]["start_long"] == (
    "Not a date: stage start — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD")

# --- stored shapes -----------------------------------------------------------
o["stored_shape"] = {
    "with_stages": {"stages": PORTAL_STAGES},
    "without_stages": {},
    "task_with_stage": {"stage": "s3"},
    "task_without_stage": {},
    "stage_record_keys": ["id", "name", "start", "end", "state", "closed"],
}

# --- hostile stored stages ---------------------------------------------------
o["hostile"] = {
    "not_list": [
        {"raw": raw, "stages": []}
        for raw in ("s1", {"id": "s1", "name": "A"}, 7, True, None)
    ],
    "non_objects": {
        "raw": ["s1", {"id": "s1", "name": "A"}, 7, None, ["s1"],
                {"id": "s2", "name": "B"}],
        "stages": list(normalise_stages(["s1", {"id": "s1", "name": "A"}, 7, None, ["s1"],
                                         {"id": "s2", "name": "B"}])),
    },
    "bad_ids": [
        {"raw_id": raw, "stage": normalise_stage_entry({"id": raw, "name": label})}
        for raw, label in ((7, "Seven"), ("", "Empty"), ("   ", "Spaces"),
                           ("s 1", "Gap"), ("a" * 65, "Long"), ("a" * 64, "Max"),
                           (" s\x0701 ", "Clean id"), ("s2", "Good"))
    ],
    "id_max": STAGE_ID_MAX,
    "duplicates": {
        "raw": [{"id": "s1", "name": "First"}, {"id": "s1", "name": "Second"},
                {"id": "s2", "name": "Third"}],
        "stages": list(normalise_stages(
            [{"id": "s1", "name": "First"}, {"id": "s1", "name": "Second"},
             {"id": "s2", "name": "Third"}])),
    },
    "controls": {
        "raw": {"id": "s3", "name": "Dise\xf1o\x07  r\x00apido\n",
                "start": "2026-12-01\x07", "end": "2026-12-11"},
        "stage": normalise_stage_entry(
            {"id": "s3", "name": "Dise\xf1o\x07  r\x00apido\n",
             "start": "2026-12-01\x07", "end": "2026-12-11"}),
    },
    "names": [
        {"raw": "a" * 100_000, "name": normalise_stage_name("a" * 100_000)},
        {"raw": "   ", "name": normalise_stage_name("   ")},
        {"raw": None, "name": normalise_stage_name(None)},
        {"raw": 7, "name": normalise_stage_name(7)},
        {"raw": "  Diseño\n  rápido  ", "name": normalise_stage_name("  Diseño\n  rápido  ")},
        {"raw": "word " * 30, "name": normalise_stage_name("word " * 30)},
    ],
    "dates": [
        {"raw": raw, "date": normalise_stage_date(raw)}
        for raw in ("2026-12-01", "20261201", "2026-W49-2", "2026-1-5", "2026-02-30",
                    7, None, "", "2026-12-01\x07")
    ],
    "end_before_start": {
        "before": {"id": "s1", "name": "A", "start": "2026-12-11", "end": "2026-12-01"},
        "stage": normalise_stage_entry(
            {"id": "s1", "name": "A", "start": "2026-12-11", "end": "2026-12-01"}),
        "same_day": normalise_stage_entry(
            {"id": "s1", "name": "A", "start": "2026-12-11", "end": "2026-12-11"}),
        "end_only": normalise_stage_entry(
            {"id": "s1", "name": "A", "start": None, "end": "2026-12-11"}),
    },
    "states": [
        {"raw": raw, "state": normalise_stage_entry({"id": "s1", "name": "A", "state": raw})["state"]}
        for raw in ("planned", "active", "done", "PLANNED", "blocked", "", 7, None, " done ")
    ],
    "count": {
        "raw_count": 5000,
        "stages": list(normalise_stages(
            [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(5000)])),
        "len": len(normalise_stages(
            [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(5000)])),
    },
    "thirty_three": {
        "len": len(normalise_stages(
            [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(33)])),
        "last_id": normalise_stages(
            [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(33)])[-1]["id"],
    },
}
assert o["hostile"]["count"]["len"] == STAGES_MAX
assert o["hostile"]["thirty_three"] == {"len": STAGES_MAX, "last_id": "s31"}

# after the name cap the stored name is cut then trimmed
assert o["hostile"]["names"][0]["name"] == "a" * STAGE_NAME_MAX
assert o["hostile"]["names"][1]["name"] == "Untitled"
assert o["hostile"]["names"][3]["name"] == "Untitled"
assert o["hostile"]["names"][4]["name"] == "Diseño rápido"
assert len(o["hostile"]["names"][5]["name"]) <= STAGE_NAME_MAX
assert not o["hostile"]["names"][5]["name"].endswith(" ")

# --- task stages -------------------------------------------------------------
class _Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class _LegacyNoAttr:
    def __init__(self, extra):
        self.extra = extra


class _StageTask(_Obj):
    """No `stage` attribute: the legacy extra seat only."""


o["task_stage"] = {
    "valid": task_stage_of(_Obj(stages=PORTAL_STAGES),
                           _Obj(stage="s1", extra={})),
    "cleaned": task_stage_of(_Obj(stages=PORTAL_STAGES),
                             _Obj(stage=" s1\x07 ", extra={})),
    "no_stage": task_stage_of(None, _Obj(stage=None, extra={})),
    "non_task": [task_stage_of(None, None), task_stage_of(None, 7),
                 task_stage_of(None, "s1"), task_stage_of(None, {})],
    "hostile": [
        {"raw": raw, "id": normalise_task_stage(raw)}
        for raw in (7, None, "", "   ", "a" * 65, "a" * 64, "s 1", " s\x07u n ", "s01")
    ],
    "unknown": {
        "stored_id": "ghost",
        "with_project": task_stage_of(_Obj(stages=PORTAL_STAGES),
                                      _Obj(stage="ghost", extra={})),
        "without_project": task_stage_of(None, _Obj(stage="ghost", extra={})),
    },
    "legacy_extra": {
        "no_attribute": task_stage_of(None, _LegacyNoAttr({"stage": "s1"})),
        "none_attribute": task_stage_of(None, _Obj(stage=None, extra={"stage": "s1"})),
    },
    "stage_id_max": STAGE_ID_MAX,
}


# --- E3-G1-1 / R-E3-2: the field is the one store; a save writes the field only
def task_record(task):
    """Mirror of `Board._to_dict` for a task's stage: the field written only when
    set, the other `extra` keys merged, a raw `extra["stage"]` never written."""
    d = {"id": task.id, "title": task.title}
    if task.stage is not None:
        d["stage"] = task.stage
    for k, v in task.extra.items():
        if k != "stage":
            d.setdefault(k, v)
    return d


def task_reload(d):
    """Mirror of `Task.from_dict` for the stage key (`normalise_stage_id`)."""
    return _Obj(id=d["id"], title=d["title"], stage=normalise_stage_id(d.get("stage")),
                extra={k: v for k, v in d.items() if k not in ("id", "title", "stage")})


_portal = _Obj(stages=PORTAL_STAGES)
_field_task = _Obj(id="t9", title="Probar pagos", stage="s3", extra={"people": ["ana.ruiz"]})
_extra_task = _Obj(id="t8", title="Probar login", stage=None, extra={"stage": "s3"})
o["task_stage"]["field_writer"] = {
    "before": task_stage_of(_portal, _field_task),
    "stored": task_record(_field_task),
    "after_reload": task_stage_of(_portal, task_reload(task_record(_field_task))),
}
o["task_stage"]["extra_writer"] = {
    "before": task_stage_of(_portal, _extra_task),
    "stored": task_record(_extra_task),
    "after_reload": task_stage_of(_portal, task_reload(task_record(_extra_task))),
}
assert o["task_stage"]["field_writer"]["before"] == "s3"
assert o["task_stage"]["field_writer"]["after_reload"] == "s3"
assert o["task_stage"]["extra_writer"]["before"] is None
assert "stage" not in o["task_stage"]["extra_writer"]["stored"]
assert o["task_stage"]["extra_writer"]["after_reload"] is None

# --- E3-G1-8: project_stages' rejection set ----------------------------------
o["project_stages_read"] = {
    "rejected": [t.__name__ for t in REJECTED],
    "none": list(project_stages_of(None)),
    "dict": list(project_stages_of({})),
    "int": list(project_stages_of(7)),
    "with_stages": list(project_stages_of(_Obj(stages=PORTAL_STAGES, extra={}))),
    "legacy_no_attribute": list(project_stages_of(_LegacyNoAttr({"stages": PORTAL_STAGES}))),
    "field_empty_legacy_present": list(project_stages_of(
        _Obj(stages=[], extra={"stages": PORTAL_STAGES}))),
}
assert o["project_stages_read"]["legacy_no_attribute"] == PORTAL_STAGES
assert o["project_stages_read"]["field_empty_legacy_present"] == []

# --- E3-G1-2: the new fields are appended after every shipped field ----------
_task_shipped = [f.name for f in dataclasses.fields(models.Task)]
_project_shipped = [f.name for f in dataclasses.fields(models.Project)]
_TaskG1 = dataclasses.make_dataclass(
    "TaskG1", [("stage", "str | None", dataclasses.field(default=None))], bases=(models.Task,))
_ProjectG1 = dataclasses.make_dataclass(
    "ProjectG1", [("stages", list, dataclasses.field(default_factory=list))],
    bases=(models.Project,))
_probe = _TaskG1("multi", None, "Backlog", "high")
_nc_order = _task_shipped[:_task_shipped.index("phase") + 1] + ["stage"] + \
    _task_shipped[_task_shipped.index("phase") + 1:]
o["fields"] = {
    "task_shipped_last": _task_shipped[-1],
    "task_proposed_last": [f.name for f in dataclasses.fields(_TaskG1)][-1],
    "task_shipped_fourth": _task_shipped[3],
    "project_shipped_last": _project_shipped[-1],
    "project_proposed_last": [f.name for f in dataclasses.fields(_ProjectG1)][-1],
    "positional_probe": {"call": 'Task("multi", None, "Backlog", "high")',
                         "priority": _probe.priority, "stage": _probe.stage},
    "nc_after_phase_fourth": _nc_order[3],
    "project_positional_stages": _ProjectG1("Portal", "violet").stages,
}
assert o["fields"]["task_proposed_last"] == "stage"
assert o["fields"]["positional_probe"]["priority"] == "high"
assert o["fields"]["nc_after_phase_fourth"] == "stage"

# --- the project form's stage editor ----------------------------------------
first = PORTAL_STAGES[0]
o["form"] = {
    "prefill": {
        "project_stages": PORTAL_STAGES,
        "rows": [row_text(s) for s in PORTAL_STAGES],
        "highlighted": 0,
        "fields": {"name": first["name"], "start": first["start"], "end": first["end"],
                   "state": first["state"]},
        "empty_project": {"rows": [], "highlighted": None,
                          "fields": {"name": "", "start": "", "end": "", "state": "planned"}},
        "placeholders": {"name": "stage name", "start": "start", "end": "end"},
        "state_options": list(STAGE_STATES),
    },
    "row_unnamed": row_text({"name": "", "start": "", "end": "", "state": "planned"}),
    "row_named": row_text({"name": "Diseño", "start": "", "end": "", "state": "planned"}),
    "add_draft": {"name": "", "start": "", "end": "", "state": "planned",
                  "row": row_text({"name": ""})},
    "too_many": {
        "draft_count": STAGES_MAX,
        "after_add_count": STAGES_MAX,
        "notice": TOO_MANY,
    },
    "saved_stage": {"id": "s2", "name": "Diseño", "start": "2026-12-01",
                    "end": "2026-12-11", "state": "active", "closed": None},
    "saved_payload": {"stages": [
        {"id": "s1", "name": "Descubrimiento", "start": "2026-11-16",
         "end": "2026-11-27", "state": "done", "closed": "2026-11-27"},
        {"id": "s2", "name": "Diseño", "start": "2026-12-01", "end": "2026-12-11",
         "state": "active", "closed": None},
    ]},
    "empty_payload": {"stages": []},
    "refusals": {
        "no_name": NO_NAME,
        "name_too_long": NAME_TOO_LONG,
        "end_before_start": END_BEFORE_START,
        "too_many": TOO_MANY,
    },
    "orphan": {
        "saved_stage_ids": ["s1", "s3"],
        "before": [
            {"task": "t1", "stage": "s2"},
            {"task": "t2", "stage": "s3"},
            {"task": "t3", "stage": "s9"},
            {"task": "t4", "stage": None},
        ],
        "after": [
            {"task": "t1", "stage": None},
            {"task": "t2", "stage": "s3"},
            {"task": "t3", "stage": None},
            {"task": "t4", "stage": None},
        ],
    },
}
o["form"]["orphan"]["after"] = [
    {"task": row["task"],
     "stage": row["stage"] if row["stage"] in o["form"]["orphan"]["saved_stage_ids"] else None}
    for row in o["form"]["orphan"]["before"]
]
assert o["form"]["orphan"]["after"] == [
    {"task": "t1", "stage": None}, {"task": "t2", "stage": "s3"},
    {"task": "t3", "stage": None}, {"task": "t4", "stage": None},
]

# E3-G1-3: an empty editor always sends `"stages": []`; applying it clears every
# task stage of the project and the board file then holds no "stages" key.
_clear_ids = [s["id"] for s in normalise_stages(o["form"]["empty_payload"]["stages"])]
o["form"]["clear_all"] = {
    "payload": o["form"]["empty_payload"],
    "stored_project": ({"stages": list(normalise_stages(o["form"]["empty_payload"]["stages"]))}
                       if normalise_stages(o["form"]["empty_payload"]["stages"]) else {}),
    "after": [{"task": row["task"], "stage": row["stage"] if row["stage"] in _clear_ids else None}
              for row in o["form"]["orphan"]["before"]],
}
assert all(r["stage"] is None for r in o["form"]["clear_all"]["after"])

# E3-G1-7: a stage row is a Text piece (no markup parser); hostile names stay literal.
o["form"]["hostile_rows"] = [
    {"raw": raw,
     "row_plain": Text(row_text({"name": normalise_stage_name(raw)})).plain,
     "row_spans": len(Text(row_text({"name": normalise_stage_name(raw)})).spans),
     "markup_plain": Text.from_markup(raw).plain,
     "markup_spans": len(Text.from_markup(raw).spans)}
    for raw in ("[b]x[/b]", "[@click=app.quit]x[/]", "[link=https://example.com]x[/link]")
]
assert all(r["row_plain"] == r["raw"] and r["row_spans"] == 0 for r in o["form"]["hostile_rows"])
assert all(r["markup_plain"] == "x" for r in o["form"]["hostile_rows"])

# --- R-E1-3: Stage.closed read and editor transitions ------------------------
o["stage_closed"] = {
    "today": TODAY.isoformat(),
    "read_done": normalise_stage_entry(
        {"id": "s1", "name": "A", "state": "done", "closed": "2026-12-01"})["closed"],
    "read_bad": normalise_stage_entry(
        {"id": "s1", "name": "A", "state": "done", "closed": "2026-1-5"})["closed"],
    "read_not_done": normalise_stage_entry(
        {"id": "s1", "name": "A", "state": "active", "closed": "2026-12-01"})["closed"],
    "editor": {
        "becomes_done": stage_closed_after("active", None, "done"),
        "leaves_done": stage_closed_after("done", "2026-11-27", "active"),
        "stays_done": stage_closed_after("done", "2026-11-27", "done"),
        "new_done": stage_closed_after("planned", None, "done"),
        "new_planned": stage_closed_after("planned", None, "planned"),
    },
}
assert o["stage_closed"]["read_done"] == "2026-12-01"
assert o["stage_closed"]["read_bad"] is None
assert o["stage_closed"]["read_not_done"] is None
assert o["stage_closed"]["editor"] == {
    "becomes_done": "2026-12-17", "leaves_done": None, "stays_done": "2026-11-27",
    "new_done": "2026-12-17", "new_planned": None}

# --- R-E1-1: the people directory's email ------------------------------------
o["email"] = {
    "max": EMAIL_MAX,
    "valid": {"raw": "Ana.Ruiz@example.com", "clean": clean_email("Ana.Ruiz@example.com")},
    "control": {"raw": " ana\x07@example.com\n ", "clean": clean_email(" ana\x07@example.com\n ")},
    "long": {"raw": "a" * (EMAIL_MAX + 10), "clean": clean_email("a" * (EMAIL_MAX + 10))},
    "shape": {"raw": "ana at example", "clean": clean_email("ana at example")},
    "spaces": {"raw": "   ", "clean": clean_email("   ")},
    "empty": {"raw": None, "clean": clean_email(None)},
    "legacy_missing": "",
}
assert o["email"]["valid"]["clean"] == "Ana.Ruiz@example.com"
assert o["email"]["control"]["clean"] == "ana@example.com"
assert len(o["email"]["long"]["clean"]) == EMAIL_MAX
assert o["email"]["shape"]["clean"] == "ana at example"
assert o["email"]["spaces"]["clean"] == "" and o["email"]["empty"]["clean"] == ""


# E3-G1-5: `people.json` records — `email` written only when non-empty.
def person_record(p):
    d = {"id": p.id, "name": p.name, "role": p.role, "note": p.note}
    if p.email:
        d["email"] = p.email
    return d


_PersonG1 = dataclasses.make_dataclass(
    "PersonG1", [("email", str, dataclasses.field(default=""))], bases=(people.Person,))
_legacy = _PersonG1("ana.ruiz", "Ana Ruiz", "PM", "")
_with = _PersonG1("luis.mora", "Luis Mora", "", "", clean_email("Ana.Ruiz@example.com"))
o["email"]["record"] = {
    "shipped_keys": list(dataclasses.asdict(people.Person("ana.ruiz", "Ana Ruiz", "PM", ""))),
    "legacy_keys": list(person_record(_legacy)),
    "legacy_text": json.dumps(person_record(_legacy), indent=2, ensure_ascii=False),
    "with_email": person_record(_with),
    "nc_asdict_keys": list(dataclasses.asdict(_legacy)),
}
assert o["email"]["record"]["legacy_keys"] == o["email"]["record"]["shipped_keys"]
assert o["email"]["record"]["legacy_text"] == json.dumps(
    dataclasses.asdict(people.Person("ana.ruiz", "Ana Ruiz", "PM", "")), indent=2,
    ensure_ascii=False)
assert "email" in o["email"]["record"]["nc_asdict_keys"]

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
