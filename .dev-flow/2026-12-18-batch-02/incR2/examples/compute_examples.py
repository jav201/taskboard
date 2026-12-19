"""Compute the postmortem examples quoted in incR2/01-requirements.md (US-5904, US-5905).

Mirrors the rules this increment requires. The shipped tree has no `taskboard/postmortem.py`, and
its `history.jsonl` holds phase moves only (`{"task", "from", "to", "at"}`); R1 adds the other
record kinds in parallel. This script reads them in the shapes of R1's draft
(`incR1/examples/compute_examples.py` `KIND_KEYS`, read 2026-12-18 19:51; I-R2-1 in
`e1-notes.md`), all through one table (`KINDS`), so a renamed kind or field changes one line:

* phase move — today's shape `{"task", "from", "to", "at"}` (`from` null at a task's birth),
  which R1 keeps for a phase change no undo made; `{"kind": "phase", "task", "project", "from",
  "to", "undo": true, "at"}` for one an undo made. I-R2-1 asks R1 to add `project` to the
  kind-less line too (the legacy readers ignore an extra key): with it, a task moved between
  projects keeps its stays in the project they happened in;
* `date`   — `{"kind": "date", "task", "project", "field": "start" | "due", "from", "to", "at"}`;
* `project` — `{"kind": "project", "task", "project": <to>, "from", "to", "at"}`, a task moved to
  another project;
* `stage_added` — `{"kind": "stage_added", "project", "stage", "from": null, "to": <the stage>}`;
* `stage_changed` — `{"kind": "stage_changed", "project", "stage", "field": "name" | "start" |
  "end" | "state" | "solo", "from", "to", "at"}`;
* `status` — `{"kind": "status", "project", "from", "to", "at"}`, a project's status changed
  (I-R2-2: not in R1's draft; proposed);
* any record may carry `"undo": true` (R1: written by an undo).

The rules (the reference engine below, function by function as the graph `graph-R2.cw.md` names
them): the records read and the ones skipped; which belong to the project; the closed project and
its end day; the project start; per stage the plan as first set against the actual, the actual
read from the shipped `plan.finished_stages` (US-5905: one count, the ladder's); the roadblocks of
the entry log with their days open and days without follow-up (batch 7's rule over the
roadblock's life, in working days) and by owner; the entries by kind per ISO week; the unforeseen
tasks; the due-date slips; the phase lead times; the gap notes; hostile input; the timed bound.

TODAY is the frozen Friday 2026-12-18. Run from the worktree root with the project interpreter:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-18-batch-02/incR2/examples/compute_examples.py`
HOME is forced to a throwaway folder before any `taskboard` import; the clipboard and the network
are never touched; nothing under `taskboard/` or `tests/` is edited; no file is opened but
`examples.json` beside this script, which is the only file written.
"""
import dataclasses
import json
import os
import random
import sys
import tempfile
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

os.environ["HOME"] = tempfile.mkdtemp(prefix="incr2-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import dates, entries, models, plan  # noqa: E402

assert Path(models.__file__).resolve().is_relative_to(ROOT), models.__file__

TODAY = date(2026, 12, 18)                               # a Friday
assert TODAY.weekday() == 4, "TODAY must be a Friday"
ONE = timedelta(days=1)

# --- the constants this increment proposes ----------------------------------------------------
CLOSED_STATUSES = ("completed", "cancelled")             # of models.PROJECT_STATUSES
REACH = dates.LIMIT_DAYS                                 # 7,320 days, P1's "within reach"
KIND_PHASE, KIND_DATE, KIND_REASSIGN, KIND_STAGE_ADDED, KIND_STAGE, KIND_STATUS = (
    "phase", "date", "project", "stage_added", "stage_changed", "status")
KINDS = (KIND_PHASE, KIND_DATE, KIND_REASSIGN, KIND_STAGE_ADDED, KIND_STAGE, KIND_STATUS)
KINDS_SET = frozenset(KINDS)
DUE = "due"                                              # R1's `field` for a task's due date
LOG = "log"                                              # the action log's first day (`since`)
WHAT = {KIND_STAGE: "stage changes", KIND_DATE: "date changes", KIND_PHASE: "phase moves"}
NO_OWNER = "no owner"                                    # = views.STAGE_OWNERLESS
GAP_BEFORE = "no data before {day}"
NO_RECORDS = "no data — the history holds no {what} yet"
UNREADABLE = "no data — the history could not be read"
NO_START = "no start day — no stage of this project has started"
UNKNOWN_ONE = "1 task has no known added day"
UNKNOWN_MANY = "{n} tasks have no known added day"
WHY_NOT_DONE = "not done"
WHY_NO_START = "no start day"
WHY_NO_CLOSED = "no closed day"
WHY_BEFORE = "closed before it started"
WHY_EDGE = "a day at the calendar's edge"
WHY_LONG = f"over {plan.SIZE_MAX} working days"
BASIS = ("closed", "last activity", "today")
SOURCES = ("moved", "created", "history")
PLANNED_FROM = ("history", "stored")
THRESHOLD_S = 0.2                                        # the brief's 200 ms

# mutants: each flag turns one rule into its negative control (the `mutants` key)
M: dict = {}


# --- the working day (an index over the reach window, equal to dates.workdays_between) -------
class Workdays:
    """Cumulative working days over TODAY ± REACH (clipped to the date range), so every count
    is two lookups."""

    def __init__(self, cal, today):
        lo = max(date.min.toordinal(), today.toordinal() - REACH)
        hi = min(date.max.toordinal(), today.toordinal() + REACH)
        self.lo = lo
        cum, c = [0], 0
        for o in range(lo, hi + 1):
            if cal.is_workday(date.fromordinal(o)):
                c += 1
            cum.append(c)
        self.cum = cum

    def between(self, a, b):
        """Working days strictly after a and not after b; 0 when b is not after a."""
        if b <= a:
            return 0
        if M.get("calendar_days"):
            return (b - a).days
        return self.cum[b.toordinal() - self.lo + 1] - self.cum[a.toordinal() - self.lo + 1]

    def through(self, a, b):
        """Working days from a through b, both included; 0 when b is before a."""
        if b < a:
            return 0
        return self.cum[b.toordinal() - self.lo + 1] - self.cum[a.toordinal() - self.lo]


# --- readers ----------------------------------------------------------------------------------
def in_reach(d, today):
    return abs(d.toordinal() - today.toordinal()) <= REACH


def moment(at):
    """A record's `at` as a naive datetime (the app's stamp), else None."""
    if not isinstance(at, str):
        return None
    try:
        m = datetime.fromisoformat(at)
    except ValueError:
        return None
    return m if m.tzinfo is None else None


_DAYS: dict = {}


def stored_day(value, today):
    """A stored day (ISO text) read by the shipped `models.parse_iso`, within reach, else None.
    Each distinct (text, today) is read once."""
    if not isinstance(value, str):
        return None
    key = (value, today)
    if key not in _DAYS:
        d = models.parse_iso(value)
        _DAYS[key] = d if d is not None and (in_reach(d, today) or M.get("no_reach")) else None
    return _DAYS[key]


def kind_of(r):
    """The kind R2 reads a record as: no `kind` key is today's phase move; a known kind is
    itself; any other value None (the fixture's summary only: the reader inlines this)."""
    k = r.get("kind", KIND_PHASE)
    return k if isinstance(k, str) and k in KINDS else None


def _opt_str(r, key):
    return r.get(key) is None or isinstance(r.get(key), str)


def fields_read(kind, r):
    """The field types R2 needs (I-R2-1); a task record's `project` absent, null or text."""
    if kind in (KIND_PHASE, KIND_DATE, KIND_REASSIGN):
        if not _opt_str(r, "project"):
            return False
    if kind == KIND_PHASE:
        return isinstance(r.get("task"), str) and isinstance(r.get("to"), str) \
            and _opt_str(r, "from")
    if kind == KIND_DATE:
        return isinstance(r.get("task"), str) and isinstance(r.get("field"), str) \
            and _opt_str(r, "from") and _opt_str(r, "to")
    if kind == KIND_REASSIGN:
        return isinstance(r.get("task"), str) and _opt_str(r, "to")
    if kind == KIND_STAGE_ADDED:
        return isinstance(r.get("project"), str) and isinstance(r.get("stage"), str) \
            and isinstance(r.get("to"), dict)
    if kind == KIND_STAGE:
        return isinstance(r.get("project"), str) and isinstance(r.get("stage"), str) \
            and isinstance(r.get("field"), str)
    return isinstance(r.get("project"), str) and isinstance(r.get("to"), str)    # status


def read_records(records, pid, task_project, today):
    """One pass over the records, in file order: (own, births, skipped, since), or None when the
    history could not be read (not a list). `own` maps each kind to the project's readable
    records of it as (moment, file index, kind, record), sorted by moment then file index; `births` the day of
    the first birth record in file order of each of the project's tasks (LLR-4304.2); `since`
    the first day on the whole board of the action log (`log`: any record carrying a text
    `kind`) and of the phase moves (`phase`, today's shape included)."""
    if not isinstance(records, (list, tuple)):
        return None
    lo = datetime.combine(date.fromordinal(max(1, today.toordinal() - REACH)), datetime.min.time())
    hi = datetime.combine(date.fromordinal(min(date.max.toordinal(), today.toordinal() + REACH)),
                          datetime.max.time())
    fromiso, kinds, phase_kind = datetime.fromisoformat, KINDS_SET, KIND_PHASE
    own, births, skipped, first = {k: [] for k in KINDS}, {}, 0, {}
    for i, r in enumerate(records):
        try:
            m = fromiso(r["at"])             # not a dict, no `at`, not text, not ISO: skipped
        except (TypeError, KeyError, ValueError, IndexError):
            skipped += 1
            continue
        if m.tzinfo is not None or m < lo or m > hi:
            skipped += 1
            continue
        kind = r.get("kind", phase_kind)     # no `kind` key: today's phase move
        if kind.__class__ is not str:
            skipped += 1                      # a `kind` that is not text: damaged
            continue
        if "kind" in r:                       # a record of the action log (R1's kinds)
            f = first.get(LOG)
            if f is None or m < f:
                first[LOG] = m
        if kind == phase_kind:
            t, to, fr = r.get("task"), r.get("to"), r.get("from")
            if t.__class__ is not str or to.__class__ is not str \
                    or (fr is not None and fr.__class__ is not str):
                skipped += 1
                continue
            pr = r.get("project")
            if pr is None or M.get("by_current_project"):
                here = task_project.get(t) == pid   # absent or null: the task's current project
            elif pr.__class__ is str:
                here = pr == pid
            else:
                skipped += 1
                continue
            if fr is None and t not in births and task_project.get(t) == pid:
                births[t] = m.date()          # the first in file order (LLR-4304.2)
        elif kind in kinds:
            if not fields_read(kind, r):
                skipped += 1
                continue
            here = belongs(kind, r, pid, task_project)
        else:
            if M.get("unknown_kind_skipped"):
                skipped += 1
            continue                          # a kind R2 does not read: not used, not skipped
        if kind == phase_kind:
            f = first.get(phase_kind)
            if f is None or m < f:
                first[phase_kind] = m
        if here:
            own[kind].append((m, i, kind, r))
    for rows in own.values():
        if not M.get("file_order"):
            rows.sort(key=_order)
    return own, births, skipped, {k: m.date() for k, m in first.items()}


def _order(x):
    return x[0], x[1]


def belongs(kind, r, pid, task_project):
    if kind in (KIND_STAGE_ADDED, KIND_STAGE, KIND_STATUS):
        return r["project"] == pid
    if kind == KIND_REASSIGN:
        return r.get("to") == pid
    if r.get("project") is not None:
        return r["project"] == pid
    return task_project.get(r["task"]) == pid


# --- the result's shape (I-R2-3) ----------------------------------------------------------------
@dataclasses.dataclass(frozen=True)
class StageRow:
    stage_id: str
    name: str
    state: str
    planned_start: date | None
    planned_end: date | None
    planned_days: int | None
    planned_from: str
    start: date | None
    closed: date | None
    actual_days: int | None
    delta: int | None
    why: str


@dataclasses.dataclass(frozen=True)
class Stages:
    rows: tuple
    since: date | None
    notes: tuple


@dataclasses.dataclass(frozen=True)
class RoadblockRow:
    entry_id: str
    stage_id: str | None
    text: str
    owner: str | None
    opened: date
    resolved: date | None
    days_open: int
    days_silent: int


@dataclasses.dataclass(frozen=True)
class OwnerRow:
    owner: str | None
    label: str
    count: int
    open: int
    days_open: int
    days_silent: int


@dataclasses.dataclass(frozen=True)
class Roadblocks:
    rows: tuple
    owners: tuple
    notes: tuple


@dataclasses.dataclass(frozen=True)
class WeekRow:
    week: str
    monday: date
    counts: tuple


@dataclasses.dataclass(frozen=True)
class EntryWeeks:
    kinds: tuple
    weeks: tuple
    totals: tuple
    notes: tuple


@dataclasses.dataclass(frozen=True)
class AddedRow:
    task_id: str
    title: str
    added: date
    source: str


@dataclasses.dataclass(frozen=True)
class Unforeseen:
    start: date | None
    total: int
    foreseen: int
    rows: tuple
    unknown: int
    notes: tuple


@dataclasses.dataclass(frozen=True)
class SlipRow:
    task_id: str
    title: str | None
    slips: int
    days: int
    first_due: date | None
    due: date | None


@dataclasses.dataclass(frozen=True)
class Slips:
    rows: tuple
    tasks: int
    slips: int
    days: int
    since: date | None
    notes: tuple


@dataclasses.dataclass(frozen=True)
class PhaseRow:
    phase: str
    count: int
    median: int | None
    max: int | None
    open: int


@dataclasses.dataclass(frozen=True)
class Phases:
    rows: tuple
    left_out: int
    since: date | None
    notes: tuple


@dataclasses.dataclass(frozen=True)
class Postmortem:
    project_id: str
    name: str
    status: str
    closed: bool
    end: date
    end_basis: str
    start: date | None
    stages: Stages
    roadblocks: Roadblocks
    entries: EntryWeeks
    unforeseen: Unforeseen
    slips: Slips
    phases: Phases
    skipped_records: int
    skipped_entries: int


# --- the end day and the start ----------------------------------------------------------------
def end_day(project, own, stages, es, today):
    """(closed, end, basis)."""
    closed = getattr(project, "status", None) in CLOSED_STATUSES
    if not closed or M.get("end_today"):
        return closed, today, "today"
    marks = [m.date() for (m, _i, _k, r) in own[KIND_STATUS] if r["to"] in CLOSED_STATUSES]
    if marks:
        return True, min(marks[-1], today), "closed"
    acts = [d for s in stages if (d := stored_day(s.closed, today))]
    acts += [d for e in es if (d := stored_day(e.at, today))]
    acts += [rows[-1][0].date() for rows in own.values() if rows]
    if acts:
        return True, min(max(acts), today), "last activity"
    return True, today, "today"


def project_start(project, stages, end, today):
    if M.get("start_date_first"):
        d = stored_day(getattr(project, "start_date", None), today)
        if d is not None and d <= end:
            return d
    days = [d for s in stages if (d := stored_day(s.start, today)) and d <= end]
    if days:
        return min(days)
    d = stored_day(getattr(project, "start_date", None), today)
    return d if d is not None and d <= end else None


def notes_for(kind, read_ok, since, start):
    """The gap notes of a section fed by the history: the stage and date sections read the
    action log's first day, the phase section the first phase move's."""
    if not read_ok:
        return (UNREADABLE,)
    s = since.get(LOG if kind != KIND_PHASE else KIND_PHASE)
    if s is None:
        return (NO_RECORDS.format(what=WHAT[kind]),)
    if start is not None and start < s:
        return (GAP_BEFORE.format(day=s.isoformat()),)
    return ()


# --- stages: planned against actual (HLR-5932, HLR-5933) ---------------------------------------
def ladder_days(project, stage, cal):
    """The stage's real working days as the Plan's ladder counts them: the shipped
    `plan.finished_stages` over a one-stage view; None when the ladder leaves it out."""
    if M.get("actual_to_end"):
        s, e = models.parse_iso(stage.start), models.parse_iso(stage.end)
        if stage.state != "done" or s is None or e is None or e < s:
            return None
        return max(1, dates.workdays_between(s - ONE, e, cal))
    view = SimpleNamespace(projects=[SimpleNamespace(name=getattr(project, "name", ""),
                                                     stages=[dataclasses.asdict(stage)])])
    got = plan.finished_stages([("", "", view, cal)])
    return got[0].days if got else None


def why_not(stage):
    if stage.state != "done":
        return WHY_NOT_DONE
    s, c = models.parse_iso(stage.start), models.parse_iso(stage.closed)
    if s is None:
        return WHY_NO_START
    if c is None:
        return WHY_NO_CLOSED
    if c < s:
        return WHY_BEFORE
    if M.get("why_long_first"):
        return WHY_LONG
    if {s, c, models.parse_iso(stage.end)} & set(plan.EDGE_DAYS):
        return WHY_EDGE
    return WHY_LONG


def stage_section(project, stages, own, cal, wd, today, read_ok, since, start):
    first = {}
    changes = []
    for (m, i, k, r) in own[KIND_STAGE_ADDED]:
        for fld in ("start", "end"):              # a new stage: its days are the `to` values
            changes.append((m, i, r["stage"], fld, (r["to"].get(fld),)))
    for (m, i, k, r) in own[KIND_STAGE]:
        if r["field"] in ("start", "end"):
            changes.append((m, i, r["stage"], r["field"],
                            (r.get("from"), r.get("to")) if not M.get("last_set")
                            else (r.get("to"),)))
    if not M.get("file_order"):
        changes.sort(key=_order)
    for (_m, _i, stage_id, fld, values) in changes:
        sid = models.normalise_stage_id(stage_id)
        key = (sid, fld)
        if sid is None or (key in first and not M.get("last_set")):
            continue
        for v in values:
            d = stored_day(v, today)
            if d is not None:
                first[key] = d
                break
    rows = []
    for s in stages:
        ps, pe = first.get((s.id, "start")), first.get((s.id, "end"))
        source = "history" if (ps is not None or pe is not None) else "stored"
        ps = ps if ps is not None else stored_day(s.start, today)
        pe = pe if pe is not None else stored_day(s.end, today)
        count = wd.between if M.get("planned_exclusive") else wd.through
        pdays = max(1, count(ps, pe)) if ps is not None and pe is not None and pe >= ps \
            else None
        actual = ladder_days(project, s, cal)
        rows.append(StageRow(s.id, s.name, s.state, ps, pe, pdays, source,
                             models.parse_iso(s.start), models.parse_iso(s.closed), actual,
                             actual - pdays if actual is not None and pdays is not None else None,
                             "" if actual is not None else why_not(s)))
    return Stages(tuple(rows), since.get(LOG) if read_ok else None,
                  notes_for(KIND_STAGE, read_ok, since, start))


# --- roadblocks (HLR-5934, HLR-5935) ------------------------------------------------------------
def roadblock_section(es, end, wd, today):
    order = {e.id: n for n, e in enumerate(es)}
    resolved, fups = {}, {}
    for e in es:
        d = stored_day(e.at, today)
        if d is None or not e.parent:
            continue
        if e.kind == "resolved":
            resolved[e.parent] = min(resolved.get(e.parent, d), d)
        elif e.kind == "followup":
            fups.setdefault(e.parent, []).append((d, order[e.id], e))
    rows = []
    for e in es:
        if e.kind != "roadblock":
            continue
        opened = stored_day(e.at, today)
        if opened is None:
            continue
        res = resolved.get(e.id)
        life = res if res is not None else end
        if M.get("resolved_ignored_when_early") and res is not None and res < opened:
            life = end
        notes = [(opened, stored_day(e.next, today))]
        for d, _n, x in sorted(fups.get(e.id, ()), key=lambda t: (t[0], t[1])):
            d = max(d, opened)
            if d <= life:
                notes.append((d, stored_day(x.next, today)))
        silent, due = 0, notes[0][1]
        for k, (a, nxt) in enumerate(notes):
            if k > 0 and nxt is not None:
                due = nxt
            stop = min(notes[k + 1][0] if k + 1 < len(notes) else life, life)
            if M.get("silent_last_only") and k + 1 < len(notes):
                continue
            if due is not None and a < due < stop:
                silent += wd.between(due, stop)
        days_open = wd.through(opened, life) if M.get("open_inclusive") else wd.between(opened, life)
        rows.append(RoadblockRow(e.id, e.stage, e.text, e.owner, opened, res, days_open, silent))
    groups = {}
    for n, r in enumerate(rows):
        g = groups.setdefault(r.owner, [0, 0, 0, 0, n])
        g[0] += 1
        g[1] += r.resolved is None
        g[2] += r.days_open
        g[3] += r.days_silent
    owners = tuple(OwnerRow(k, f"@{k}" if k else NO_OWNER, g[0], g[1], g[2], g[3])
                   for k, g in sorted(groups.items(), key=(
                       (lambda kv: (kv[0] is None, kv[0] or "")) if M.get("owner_alpha") else
                       (lambda kv: (-kv[1][0], -kv[1][2], kv[1][4])))))
    return Roadblocks(tuple(rows), owners, ())


# --- entries by kind per ISO week (HLR-5936) ----------------------------------------------------
def entry_weeks(es, today):
    kinds = entries.ENTRY_KINDS
    counts = {}
    for e in es:
        d = stored_day(e.at, today)
        if d is None:
            continue
        mon = d - timedelta(days=(d.weekday() + 1) % 7 if M.get("sunday_weeks") else d.weekday())
        counts.setdefault(mon, [0] * len(kinds))[kinds.index(e.kind)] += 1
    weeks = []
    if counts and M.get("sparse_weeks"):
        for mon in sorted(counts):
            y, w, _ = mon.isocalendar()
            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(counts[mon])))
    elif counts:
        mon, last = min(counts), max(counts)
        while mon <= last:
            y, w, _ = mon.isocalendar()
            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(counts.get(mon, [0] * len(kinds)))))
            mon += timedelta(days=7)
    totals = tuple(sum(c[k] for c in counts.values()) for k in range(len(kinds)))
    return EntryWeeks(kinds, tuple(weeks), totals, ())


# --- unforeseen tasks (HLR-5937) ----------------------------------------------------------------
def unforeseen_section(board, pid, births, own, start, today, read_ok):
    moved = {}
    for (m, _i, _k, r) in own[KIND_REASSIGN]:
        if r.get("undo") is not True:
            moved[r["task"]] = m.date()               # the latest wins: `own` is in order
    rows, unknown, total, foreseen = [], 0, 0, 0
    for pos, t in enumerate(getattr(board, "tasks", None) or ()):
        if getattr(t, "project_id", None) != pid or not isinstance(t.id, str):
            continue
        total += 1
        cm = moment(getattr(t, "created", None))
        if t.id in moved:
            added, src = moved[t.id], "moved"
        elif cm is not None and in_reach(cm.date(), today):
            added, src = cm.date(), "created"
        elif t.id in births:
            added, src = births[t.id], "history"
        else:
            unknown += 1
            continue
        if start is None:
            continue
        if added >= start if M.get("on_start_day") else added > start:
            rows.append((added, pos, AddedRow(t.id, t.title, added, src)))
        else:
            foreseen += 1
    rows.sort(key=lambda x: (x[0], x[1]))
    notes = []
    if not read_ok:
        notes.append(UNREADABLE)
    if start is None:
        notes.append(NO_START)
    if unknown:
        notes.append(UNKNOWN_ONE if unknown == 1 else UNKNOWN_MANY.format(n=unknown))
    return Unforeseen(start, total, foreseen, tuple(r for _a, _p, r in rows), unknown, tuple(notes))


# --- date slips (HLR-5938) ----------------------------------------------------------------------
def slip_section(board, own, wd, today, read_ok, since, start):
    per, counted = {}, {}
    for (_m, _i, _k, r) in own[KIND_DATE]:
        if r["field"] != DUE:
            continue
        p = per.setdefault(r["task"], [0, 0, None, len(per)])
        f, t = stored_day(r.get("from"), today), stored_day(r.get("to"), today)
        if p[2] is None:
            p[2] = f if f is not None else t
        if r.get("undo") is True and not M.get("undo_ignored"):
            # an undo is never a slip, and it withdraws the latest counted slip it reverses
            mine = counted.get(r["task"], [])
            for j in range(len(mine) - 1, -1, -1):
                if mine[j][0] == t and mine[j][1] == f:
                    p[0] -= 1
                    p[1] -= mine[j][2]
                    del mine[j]
                    break
            continue
        if f is not None and t is not None and (t != f if M.get("any_move") else t > f):
            n = wd.between(min(f, t), max(f, t))
            if n > 0 or M.get("zero_slips"):
                p[0] += 1
                p[1] += n
                counted.setdefault(r["task"], []).append((f, t, n))
    tasks = [t for t in (getattr(board, "tasks", None) or ()) if isinstance(t.id, str)]
    by_id = {t.id: t for t in tasks}
    pos = {t.id: n for n, t in enumerate(tasks)}
    rows = []
    # most working days first, then most slips, then the board's order; a task no longer on the
    # board after those that are, in the order of its first record
    for tid, p in sorted(per.items(), key=lambda kv: (-kv[1][1], -kv[1][0],
                                                      pos.get(kv[0], len(pos)), kv[1][3])):
        if p[0] == 0:
            continue
        t = by_id.get(tid)
        rows.append(SlipRow(tid, t.title if t is not None else None, p[0], p[1], p[2],
                            stored_day(t.due_date, today) if t is not None else None))
    return Slips(tuple(rows), len(rows), sum(r.slips for r in rows), sum(r.days for r in rows),
                 since.get(LOG) if read_ok else None, notes_for(KIND_DATE, read_ok, since,
                                                                     start))


# --- phase lead times (HLR-5939) ----------------------------------------------------------------
def phase_section(board, own, wd, read_ok, since, start):
    seqs = {}
    for (m, _i, _k, r) in own[KIND_PHASE]:
        seqs.setdefault(r["task"], []).append((m.date(), r["to"]))
    phases = list(dict.fromkeys(p for p in (getattr(board, "phases", None) or ())
                                if isinstance(p, str)))
    closed = {p: [] for p in phases}
    open_n = {p: 0 for p in phases}
    left_out = 0
    for seq in seqs.values():
        for j, (d, ph) in enumerate(seq):
            if ph not in closed:
                left_out += 1
                continue
            if j + 1 < len(seq):
                nxt = seq[j + 1][0]
                closed[ph].append(wd.through(d, nxt) if M.get("lead_inclusive")
                                  else wd.between(d, nxt))
            else:
                open_n[ph] += 1
    rows = []
    for p in phases:
        c = closed[p]
        if not c and not open_n[p]:
            continue
        med = None
        if c:
            if M.get("float_median"):
                xs = sorted(c)
                k = len(xs)
                med = xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2
            else:
                med = plan._median(c)
        rows.append(PhaseRow(p, len(c), med, max(c) if c else None, open_n[p]))
    return Phases(tuple(rows), left_out, since.get(KIND_PHASE) if read_ok else None,
                  notes_for(KIND_PHASE, read_ok, since, start))


# --- the compilation (HLR-5930) -----------------------------------------------------------------
def compile_postmortem(board, records, project_id, cal, today):
    if not isinstance(project_id, str):
        return None
    project = next((p for p in (getattr(board, "projects", None) or ())
                    if getattr(p, "id", None) == project_id), None)
    if project is None:
        return None
    if M.get("none_as_empty") and records is None:
        records = []
    _DAYS.clear()                            # each compile reads its days afresh
    task_project = {t.id: t.project_id for t in (getattr(board, "tasks", None) or ())
                    if isinstance(getattr(t, "id", None), str)}
    read = read_records(records, project_id, task_project, today)
    read_ok = read is not None
    own, births, skipped, since = read if read_ok else ({k: [] for k in KINDS}, {}, 0, {})
    wd = Workdays(cal, today)
    stages = models.project_stages(project)
    es = entries.project_entries(project)
    closed, end, basis = end_day(project, own, stages, es, today)
    start = project_start(project, stages, end, today)
    return Postmortem(
        project_id, project.name, project.status, closed, end, basis, start,
        stage_section(project, stages, own, cal, wd, today, read_ok, since, start),
        roadblock_section(es, end, wd, today),
        entry_weeks(es, today),
        unforeseen_section(board, project_id, births, own, start, today, read_ok),
        slip_section(board, own, wd, today, read_ok, since, start),
        phase_section(board, own, wd, read_ok, since, start),
        skipped, sum(1 for e in es if stored_day(e.at, today) is None))


# --- JSON ---------------------------------------------------------------------------------------
def plain(x):
    if dataclasses.is_dataclass(x):
        return {f.name: plain(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (date, datetime)):
        return x.isoformat()
    return x


# =================================================================================================
# The fixture: the board "Desarrollo" of a small Mexican studio, in Spanish, TODAY 2026-12-18.
# =================================================================================================
def board_cal(codes=("MX",)):
    """`models.board_calendar` without its clock read: the same cached holiday rule."""
    return dates.Calendar(holidays=models._board_holidays(tuple(codes), (), (), TODAY.year))


CAL = board_cal()
PHASES = ["Backlog", "Doing", "Revisión", "Done"]
RECORDS: list = []
HOSTILE: list = []


def at(day, hm="10:00"):
    return f"{day}T{hm}:00"


def rec(day, hm="10:00", **fields):
    r = dict(fields)
    r["at"] = at(day, hm)
    RECORDS.append(r)
    return r


def legacy_phase(task, frm, to, day, hm="09:00"):
    """Today's shape: no kind, no project."""
    rec(day, hm, task=task, **{"from": frm, "to": to})


def phase(project, task, frm, to, day, hm="09:30"):
    """R1's phase move (no kind: a phase change no undo made) with the `project` I-R2-1 asks
    R1 to add; the legacy readers ignore the extra key."""
    rec(day, hm, task=task, **{"from": frm, "to": to}, project=project)


def due(project, task, frm, to, day, hm="11:00", undo=False):
    extra = {"undo": True} if undo else {}
    rec(day, hm, kind=KIND_DATE, task=task, project=project, field=DUE,
        **{"from": frm, "to": to}, **extra)


def stage_add(project, stage, name, start, end, day, hm="10:00"):
    rec(day, hm, kind=KIND_STAGE_ADDED, project=project, stage=stage,
        **{"from": None, "to": {"name": name, "start": start, "end": end, "state": "planned",
                                "solo": False}})


def stage_rec(project, stage, field, frm, to, day, hm="10:00"):
    rec(day, hm, kind=KIND_STAGE, project=project, stage=stage, field=field,
        **{"from": frm, "to": to})


def entry(eid, stage, kind, day, text, owner=None, nxt=None, parent=None, task_id=None):
    return {"id": eid, "stage": stage, "kind": kind, "at": day, "text": text, "owner": owner,
            "next": nxt, "stakeholders": [], "parent": parent, "task_id": task_id}


def stage(sid, name, start, end, state, closed=None, solo=False):
    d = {"id": sid, "name": name, "start": start, "end": end, "state": state, "closed": closed}
    if solo:
        d["solo"] = True
    return d


def task(tid, title, project, phase_, created=None, due_date=None, start=None):
    return models.Task(id=tid, title=title, project_id=project, phase=phase_, created=created,
                       due_date=due_date, start_date=start)


# --- Portal Acme: closed (completed) on Fri 2026-12-11, its whole life recorded ----------------
ACME = models.Project(id="p-acme", name="Portal Acme", status="completed", start_date="2026-09-07",
                      due_date="2026-11-20", stages=[
                          stage("s1", "Descubrimiento", "2026-09-07", "2026-09-21", "done",
                                "2026-09-22"),
                          stage("s2", "Diseño", "2026-09-23", "2026-10-09", "done", "2026-10-09"),
                          stage("s3", "Desarrollo", "2026-10-12", "2026-11-20", "done",
                                "2026-11-25"),
                          stage("s4", "QA", "2026-11-23", "2026-12-04", "done", "2026-12-04",
                                solo=True),
                          stage("s5", "Lanzamiento", "2026-12-07", "2026-12-09", "done",
                                "2026-12-10"),
                      ])
ACME.extra["entries"] = [
    entry("e01", "s1", "note", "2026-09-08", "Arranque con el equipo de Acme"),
    entry("e02", "s1", "task", "2026-09-09", "Inventario de contenidos", task_id="a01"),
    entry("e03", "s3", "roadblock", "2026-10-13", "El proveedor no entrega la API",
          owner="maria", nxt="2026-10-15"),
    entry("e04", "s3", "followup", "2026-10-20", "Escalado con su gerente", nxt="2026-10-22",
          parent="e03"),
    entry("e05", "s3", "resolved", "2026-10-26", "Entregaron la API", parent="e03"),
    entry("e06", "s3", "note", "2026-10-28", "Demo interna aprobada"),
    entry("e07", "s4", "roadblock", "2026-11-24", "Falta aprobación legal", owner="jorge",
          nxt="2026-11-26"),
    entry("e14", "s4", "task", "2026-11-24", "Corregir textos legales", task_id="a08"),
    entry("e08", "s4", "followup", "2026-11-26", "Legal pide otra revisión", nxt="2026-12-01",
          parent="e07"),
    entry("e15", "s4", "note", "2026-11-29", "Revisión de fin de semana"),
    entry("e09", "s4", "roadblock", "2026-11-30", "Servidor de pruebas caído", nxt="2026-12-01"),
    entry("e10", "s4", "resolved", "2026-12-03", "Legal aprobó", parent="e07"),
    entry("e12", "s5", "roadblock", "2026-12-07", "Licencia de fuentes pendiente", owner="maria",
          nxt="2026-12-09"),
    entry("e11", "s4", "resolved", "2026-12-08", "Servidor restaurado", parent="e09"),
    entry("e13", "s5", "note", "2026-12-10", "Lanzamiento en producción"),
]
ACME_TASKS = [
    task("a01", "Inventario de contenidos", "p-acme", "Done", "2026-09-02T09:15:00", "2026-09-17"),
    task("a02", "Mapa del sitio", "p-acme", "Done", "2026-09-02T09:40:00", "2026-09-22"),
    task("a03", "Maquetar home", "p-acme", "Done", "2026-09-03T12:00:00", "2026-10-16"),
    task("a04", "API de pagos", "p-acme", "Done", "2026-09-04T10:20:00", "2026-11-20"),
    task("a05", "Pruebas de carga", "p-acme", "Done", "2026-09-04T10:25:00", "2026-11-25"),
    task("a10", "Checklist de lanzamiento", "p-acme", "Done", "2026-09-07T08:30:00", "2026-12-09"),
    task("a06", "Ajustar contraste del botón", "p-acme", "Done", "2026-10-20T16:40:00",
         "2026-10-23"),
    task("a07", "Migrar cuentas heredadas", "p-acme", "Done", "2026-11-03T11:05:00", "2026-11-20"),
    task("a08", "Corregir textos legales", "p-acme", "Done", "2026-11-24T10:00:00", None),
    task("a09", "Integrar pasarela de pagos", "p-acme", "Done", "2026-09-10T13:00:00",
         "2026-10-30"),
    task("a11", "Bitácora heredada", "p-acme", "Done", None, None),
    task("a12", "Nota sin fecha", "p-acme", "Backlog", None, None),
]


def acme_history():
    # the board's first R1 record: the plan kept on Tue 2026-09-01 (Plan view, ctrl+s)
    planned = {"s1": ("2026-09-07", "2026-09-18"), "s2": ("2026-09-21", "2026-10-02"),
               "s3": ("2026-10-05", "2026-11-06"), "s4": ("2026-11-09", "2026-11-13"),
               "s5": ("2026-11-16", "2026-11-18")}
    names = {"s1": "Descubrimiento", "s2": "Diseño", "s3": "Desarrollo", "s4": "QA",
             "s5": "Lanzamiento"}
    for sid, (s, e) in planned.items():
        stage_add("p-acme", sid, names[sid], s, e, "2026-09-01", "10:00")
    stage_rec("p-acme", "s1", "end", "2026-09-18", "2026-09-21", "2026-09-18", "17:00")
    stage_rec("p-acme", "s2", "start", "2026-09-21", "2026-09-23", "2026-09-22", "09:00")
    stage_rec("p-acme", "s2", "end", "2026-10-02", "2026-10-09", "2026-09-22", "09:00")
    stage_rec("p-acme", "s3", "start", "2026-10-05", "2026-10-12", "2026-10-09", "16:00")
    stage_rec("p-acme", "s3", "end", "2026-11-06", "2026-11-13", "2026-10-09", "16:00")
    stage_rec("p-acme", "s3", "end", "2026-11-13", "2026-11-20", "2026-11-12", "12:00")
    stage_rec("p-acme", "s4", "start", "2026-11-09", "2026-11-23", "2026-11-20", "18:00")
    stage_rec("p-acme", "s4", "end", "2026-11-13", "2026-12-04", "2026-11-20", "18:00")
    stage_rec("p-acme", "s5", "start", "2026-11-16", "2026-12-07", "2026-11-20", "18:00")
    stage_rec("p-acme", "s5", "end", "2026-11-18", "2026-12-09", "2026-11-20", "18:00")
    # a11's birth predates the kinds: today's shape
    legacy_phase("a11", None, "Backlog", "2026-08-28", "15:00")
    # births and phase moves
    births = {"a01": "2026-09-02T09:15", "a02": "2026-09-02T09:40", "a03": "2026-09-03T12:00",
              "a04": "2026-09-04T10:20", "a05": "2026-09-04T10:25", "a10": "2026-09-07T08:30",
              "a06": "2026-10-20T16:40", "a07": "2026-11-03T11:05", "a08": "2026-11-24T10:00"}
    for t, stamp_ in births.items():
        d, hm = stamp_.split("T")
        phase("p-acme", t, None, "Backlog", d, hm)
    moves = [
        ("a01", "Backlog", "Doing", "2026-09-08"), ("a01", "Doing", "Revisión", "2026-09-15"),
        ("a01", "Revisión", "Done", "2026-09-17"),
        ("a02", "Backlog", "Doing", "2026-09-09"), ("a02", "Doing", "Revisión", "2026-09-18"),
        ("a02", "Revisión", "Done", "2026-09-22"),
        ("a03", "Backlog", "Doing", "2026-09-23"), ("a03", "Doing", "Revisión", "2026-10-07"),
        ("a03", "Revisión", "Done", "2026-10-14"),
        ("a04", "Backlog", "Doing", "2026-10-12"), ("a04", "Doing", "Revisión", "2026-11-11"),
        ("a04", "Revisión", "Done", "2026-11-19"),
        ("a05", "Backlog", "Doing", "2026-11-23"), ("a05", "Doing", "Done", "2026-12-02"),
        ("a06", "Backlog", "Doing", "2026-10-21"), ("a06", "Doing", "Done", "2026-10-23"),
        ("a07", "Backlog", "Doing", "2026-11-04"), ("a07", "Doing", "Revisión", "2026-11-18"),
        ("a07", "Revisión", "Done", "2026-11-24"),
        ("a08", "Backlog", "Doing", "2026-11-25"), ("a08", "Doing", "Done", "2026-12-03"),
        ("a09", "Backlog", "Doing", "2026-10-15"), ("a09", "Doing", "Done", "2026-10-30"),
        ("a10", "Backlog", "Doing", "2026-12-07"), ("a10", "Doing", "Done", "2026-12-09"),
        ("a11", "Backlog", "Done", "2026-09-30"),
    ]
    for t, f, to, d in moves:
        phase("p-acme", t, f, to, d)
    # a09 was born in Sitio Initech and moved to Portal Acme on Wed 2026-10-14
    phase("p-initech", "a09", None, "Backlog", "2026-09-10", "13:00")
    rec("2026-10-14", "12:30", kind=KIND_REASSIGN, task="a09", project="p-acme",
        **{"from": "p-initech", "to": "p-acme"})
    # due dates: set, slipped, pulled in, moved over a weekend, cleared
    due("p-acme", "a03", None, "2026-10-02", "2026-09-03", "12:05")
    due("p-acme", "a03", "2026-10-02", "2026-10-09", "2026-10-01")
    due("p-acme", "a03", "2026-10-09", "2026-10-16", "2026-10-08")
    due("p-acme", "a04", None, "2026-11-06", "2026-09-04", "10:30")
    due("p-acme", "a04", "2026-11-06", "2026-11-20", "2026-11-05")
    due("p-acme", "a05", None, "2026-11-13", "2026-09-04", "10:30")
    due("p-acme", "a05", "2026-11-13", "2026-11-27", "2026-11-12")
    due("p-acme", "a05", "2026-11-27", "2026-11-25", "2026-11-20")       # pulled in: not a slip
    due("p-acme", "a06", None, "2026-10-23", "2026-10-20", "16:45")
    due("p-acme", "a07", None, "2026-11-13", "2026-11-03", "11:10")
    due("p-acme", "a07", "2026-11-13", "2026-11-14", "2026-11-12")       # Fri to Sat: 0 wd
    due("p-acme", "a07", "2026-11-14", "2026-11-20", "2026-11-13")
    # a slip by mistake, undone at once: no slip (R1 writes the undo with `"undo": true`)
    due("p-acme", "a07", "2026-11-20", "2026-11-27", "2026-11-16", "10:00")
    due("p-acme", "a07", "2026-11-27", "2026-11-20", "2026-11-16", "10:01", undo=True)
    due("p-acme", "a08", None, "2026-11-27", "2026-11-24", "10:05")
    due("p-acme", "a08", "2026-11-27", None, "2026-11-26")               # cleared: not a slip
    due("p-acme", "a10", None, "2026-12-09", "2026-11-20", "18:05")
    # a13 «Banner navideño» slipped, then was deleted from the board: its row has no title
    due("p-acme", "a13", None, "2026-11-27", "2026-11-02", "09:00")
    due("p-acme", "a13", "2026-11-27", "2026-12-04", "2026-11-26")
    # the project closes
    rec("2026-12-11", "17:30", kind=KIND_STATUS, project="p-acme",
        **{"from": "on_track", "to": "completed"})
    # an R1 kind R2 does not read (blocked on and off): read, not used, not skipped
    rec("2026-10-13", "09:10", kind="blocked", project="p-acme", task="a04",
        **{"from": False, "to": True})


# --- App móvil: completed before the kinds began; its phase moves are today's shape -----------
APP = models.Project(id="p-app", name="App móvil", status="completed", start_date="2026-06-01",
                     stages=[
                         stage("m1", "Descubrimiento", "2026-06-01", "2026-06-12", "done",
                               "2026-06-12"),
                         stage("m2", "Diseño", "2026-06-15", "2026-06-26", "done", "2026-06-29"),
                         stage("m3", "Desarrollo", "2026-06-29", "2026-08-14", "done",
                               "2026-08-21"),
                         stage("m4", "QA", "2026-08-24", "2026-09-04", "done", "2026-09-04",
                               solo=True),
                     ])
APP.extra["entries"] = [
    entry("m01", "m1", "note", "2026-06-02", "Arranque"),
    entry("m02", "m3", "roadblock", "2026-07-06", "Certificado de la tienda vencido", owner="ana",
          nxt="2026-07-08"),
    entry("m03", "m3", "resolved", "2026-07-15", "Certificado renovado", parent="m02"),
]
APP_TASKS = [
    task("b01", "Flujo de registro", "p-app", "Done", "2026-05-25T10:00:00"),
    task("b02", "Pantalla de pagos", "p-app", "Done", "2026-05-26T10:00:00"),
    task("b03", "Notificaciones push", "p-app", "Done", "2026-07-20T09:00:00"),
    task("b04", "Publicar en tiendas", "p-app", "Done", "2026-05-27T10:00:00"),
]


def app_history():
    for t, d in (("b01", "2026-05-25"), ("b02", "2026-05-26"), ("b04", "2026-05-27"),
                 ("b03", "2026-07-20")):
        legacy_phase(t, None, "Backlog", d)
    for t, f, to, d in (("b01", "Backlog", "Doing", "2026-06-15"),
                        ("b01", "Doing", "Done", "2026-07-03"),
                        ("b02", "Backlog", "Doing", "2026-06-29"),
                        ("b02", "Doing", "Revisión", "2026-08-07"),
                        ("b02", "Revisión", "Done", "2026-08-14"),
                        ("b03", "Backlog", "Doing", "2026-07-21"),
                        ("b03", "Doing", "Done", "2026-08-12"),
                        ("b04", "Backlog", "Doing", "2026-08-31")):
        legacy_phase(t, f, to, d)
    phase("p-app", "b04", "Doing", "Done", "2026-09-07", "12:00")    # after the kinds began


# --- Campaña Globex: cancelled on Fri 2026-11-27 ----------------------------------------------
GLOBEX = models.Project(id="p-globex", name="Campaña Globex", status="cancelled", stages=[
    stage("g1", "Estrategia", "2026-11-02", "2026-11-20", "active")])


def globex_history():
    stage_add("p-globex", "g1", "Estrategia", "2026-11-02", "2026-11-13", "2026-10-30")
    stage_rec("p-globex", "g1", "end", "2026-11-13", "2026-11-20", "2026-11-12")
    rec("2026-11-27", "16:00", kind=KIND_STATUS, project="p-globex",
        **{"from": "paused", "to": "cancelled"})


# --- Sitio Initech: open (on track) --------------------------------------------------------------
INITECH = models.Project(id="p-initech", name="Sitio Initech", status="on_track",
                         start_date="2026-10-26", stages=[
    stage("i1", "Descubrimiento", "2026-11-02", "2026-11-13", "done", "2026-11-13"),
    stage("i2", "Diseño", "2026-11-17", "2026-12-23", "active")])
INITECH.extra["entries"] = [
    entry("i01", "i2", "roadblock", "2026-12-10", "Esperando el logo final", nxt="2026-12-14"),
]
INITECH_TASKS = [task("c01", "Wireframes", "p-initech", "Doing", "2026-11-03T09:00:00",
                      "2026-12-11")]


def initech_history():
    stage_add("p-initech", "i1", "Descubrimiento", "2026-11-02", "2026-11-13", "2026-10-29")
    stage_add("p-initech", "i2", "Diseño", "2026-11-16", "2026-12-11", "2026-10-29")
    stage_rec("p-initech", "i2", "start", "2026-11-16", "2026-11-17", "2026-11-16")
    stage_rec("p-initech", "i2", "end", "2026-12-11", "2026-12-23", "2026-12-09")
    phase("p-initech", "c01", None, "Backlog", "2026-11-03", "09:00")
    phase("p-initech", "c01", "Backlog", "Doing", "2026-11-17")
    due("p-initech", "c01", None, "2026-11-27", "2026-11-03", "09:05")
    due("p-initech", "c01", "2026-11-27", "2026-12-11", "2026-11-26")


# --- Hostil: hostile stored values (open, on track) -------------------------------------------
HOSTIL = models.Project(id="p-hostil", name="Hostil", status="on_track", stages=[
    stage("h1", "Larguísima", "2020-01-06", "2026-11-30", "done", "2026-11-30"),
    stage("h2", "Borde", "0001-01-01", "2026-01-05", "done", "2026-01-05"),
    stage("h3", "Sin inicio", None, "2026-12-04", "done", "2026-12-04"),
    stage("h4", "Sin cierre", "2026-12-01", "2026-12-04", "done", None),
    stage("h5", "Al revés", "2026-12-10", None, "done", "2026-12-01"),
    stage("h6", "[bold]Diseño[/bold]", "2026-12-01", "2026-12-04", "done", "2026-12-04"),
    stage("h7", "Borde fin", "2026-12-01", "9999-12-31", "done", "2026-12-04"),
])
HOSTIL.extra["entries"] = [
    entry("x01", None, "roadblock", "0001-01-01", "Muy viejo"),               # out of reach
    entry("x02", None, "roadblock", "2026-12-14", "[red]Rojo[/red]", owner="ana",
          nxt="2026-12-15"),
    entry("x03", None, "resolved", "2026-12-01", "Resuelto antes de abrir", parent="x02"),
    entry("x04", None, "followup", "2026-12-15", "Sin padre", parent="x99"),
    entry("x05", None, "note", "9999-12-31", "Futuro lejano"),               # out of reach
]
HOSTIL_TASKS = [
    task("h-t1", "[red]Alerta[/red]\x1b[2J", "p-hostil", "Backlog", "2026-12-14T09:00:00"),
    task("h-t2", "Con zona", "p-hostil", "Backlog", "2026-12-15T09:00:00+02:00"),
    task("h-t3", "Del año 9999", "p-hostil", "Backlog", "9999-12-31T00:00:00"),
]


def hostil_history():
    stage_rec("p-hostil", "h6", "start", "mañana", "2026-12-01", "2026-11-30")   # from unread
    stage_rec("p-hostil", "h6", "end", None, "9999-12-31", "2026-11-30")         # out of reach
    stage_rec("p-hostil", "h6", "end", "9999-12-31", "2026-12-03", "2026-12-02")
    due("p-hostil", "h-t1", "mañana", "2026-12-18", "2026-12-14", "09:05")        # read, no slip
    due("p-hostil", "h-t1", "2026-12-18", "9999-12-31", "2026-12-15")             # out of reach
    due("p-hostil", "h-t1", "2026-12-16", "2026-12-18", "2026-12-16")             # a slip of 2
    phase("p-hostil", "h-t1", None, "Backlog", "2026-12-14", "09:00")
    phase("p-hostil", "h-t1", "Backlog", "Fase borrada", "2026-12-15")            # not on board
    phase("p-hostil", "h-t1", "Fase borrada", "Backlog", "2026-12-16")
    # a phase move made and undone: R1 writes the undo as a `phase` kind line
    phase("p-hostil", "h-t1", "Backlog", "Doing", "2026-12-17", "10:00")
    rec("2026-12-17", "10:01", kind=KIND_PHASE, task="h-t1", project="p-hostil",
        **{"from": "Doing", "to": "Backlog"}, undo=True)
    # unreadable records: each skipped and counted (the last one is a kind R2 does not read)
    HOSTILE.extend([
        ["not", "an", "object"], "texto", None, 7,
        {"task": "h-t1", "from": None, "to": "Backlog"},                          # no at
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "ayer"},
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "2026-12-15T10:00:00Z"},
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "0001-01-01T00:00:00"},
        {"task": "h-t1", "from": None, "to": 12, "at": "2026-12-15T10:00:00"},     # bad to
        {"kind": "stage_changed", "project": "p-hostil", "stage": 7, "field": "start",
         "from": None, "to": "2026-12-01", "at": "2026-12-15T10:00:00"},           # bad stage
        {"kind": "date", "project": ["p-hostil"], "task": "h-t1", "field": "due",
         "from": None, "to": "2026-12-01", "at": "2026-12-15T10:00:00"},           # bad project
        {"kind": ["phase"], "task": "h-t1", "from": None, "to": "Backlog",
         "at": "2026-12-15T10:00:00"},                                             # bad kind
        {"kind": "comment", "task": "h-t1", "at": "2026-12-15T10:00:00"},           # unknown kind
    ])
    RECORDS.extend(HOSTILE)


acme_history()
app_history()
globex_history()
initech_history()
hostil_history()

BOARD_MEM = models.Board([ACME, APP, GLOBEX, INITECH, HOSTIL],
                         ACME_TASKS + APP_TASKS + INITECH_TASKS + HOSTIL_TASKS,
                         Path(os.environ["HOME"]) / "desarrollo" / "board.json",
                         settings={"calendar": {"countries": ["MX"]}}, phases=PHASES)
# the board every example compiles is the one a user's file gives: written, then loaded by the
# shipped loader (which removes control characters from titles; markup stays)
BOARD_MEM.path.parent.mkdir(parents=True, exist_ok=True)
BOARD_MEM.path.write_text(BOARD_MEM._serialized(), encoding="utf-8")
BOARD = models.Board.load(BOARD_MEM.path)


def compile_(pid, records=None, today=TODAY, board=None, cal=CAL):
    return compile_postmortem(board if board is not None else BOARD,
                              RECORDS if records is None else records, pid, cal, today)


# =================================================================================================
# The examples.
# =================================================================================================
def main():
    out: dict = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A")}
    hol = sorted(d for d in CAL.holidays if date(2025, 1, 1) <= d <= date(2027, 1, 31))
    out["calendar"] = {"codes": ["MX"], "weekend": [5, 6],
                       "holidays_2025_to_2027_01": [d.isoformat() for d in hol],
                       "window_years": [TODAY.year - 1, TODAY.year + 8]}
    out["constants"] = {"closed_statuses": list(CLOSED_STATUSES), "reach_days": REACH,
                        "kinds": list(KINDS), "basis": list(BASIS), "sources": list(SOURCES),
                        "planned_from": list(PLANNED_FROM), "entry_kinds": list(entries.ENTRY_KINDS),
                        "size_max": plan.SIZE_MAX, "threshold_seconds": THRESHOLD_S,
                        "project_statuses": list(models.PROJECT_STATUSES)}
    out["messages"] = {"no_owner": NO_OWNER, "gap_before": GAP_BEFORE, "no_records": NO_RECORDS,
                       "what": WHAT, "unreadable": UNREADABLE, "no_start": NO_START,
                       "unknown_one": UNKNOWN_ONE, "unknown_many": UNKNOWN_MANY,
                       "why": {"not_done": WHY_NOT_DONE, "no_start": WHY_NO_START,
                               "no_closed": WHY_NO_CLOSED, "before": WHY_BEFORE,
                               "edge": WHY_EDGE, "long": WHY_LONG}}
    out["fixture"] = {
        "board": "Desarrollo", "board_key": "desarrollo", "phases": PHASES,
        "projects": [{"id": p.id, "name": p.name, "status": p.status,
                      "start_date": p.start_date, "due_date": p.due_date,
                      "stages": len(p.stages), "entries": len(p.extra.get("entries", []))}
                     for p in BOARD.projects],
        "settings": BOARD.settings,
        "board_json": json.loads(BOARD._serialized()),
        "tasks": len(BOARD.tasks), "records": len(RECORDS),
        "records_by_kind": {k: sum(1 for r in RECORDS if isinstance(r, dict)
                                   and kind_of(r) == k) for k in KINDS},
        "history_jsonl": [json.dumps(r, ensure_ascii=False) for r in RECORDS],
        "entries": {p.id: p.extra.get("entries", []) for p in BOARD.projects},
        "stages": {p.id: p.stages for p in BOARD.projects},
        "tasks_list": [{"id": t.id, "title": t.title, "project": t.project_id, "phase": t.phase,
                        "created": t.created, "due_date": t.due_date} for t in BOARD.tasks],
    }
    # the fixture as a test rebuilds it: board_json written, loaded, compiled the same
    folder = Path(tempfile.mkdtemp(prefix="incr2-board-"))
    (folder / "board.json").write_text(json.dumps(out["fixture"]["board_json"]), encoding="utf-8")
    loaded = models.Board.load(folder / "board.json")
    records = [json.loads(line) for line in out["fixture"]["history_jsonl"]]
    out["fixture"]["round_trip_equal"] = all(
        plain(compile_postmortem(loaded, records, p.id, CAL, TODAY)) == plain(compile_(p.id))
        for p in BOARD.projects)
    assert out["fixture"]["round_trip_equal"]
    # a title held in memory with a control character comes back as held (the loader would
    # have removed it)
    mem = compile_postmortem(BOARD_MEM, RECORDS, "p-hostil", CAL, TODAY)
    out["texts"] = {"in_memory_title": mem.unforeseen.rows[0].title,
                    "loaded_title": compile_("p-hostil").unforeseen.rows[0].title}
    # the compilations
    for key, pid in (("acme", "p-acme"), ("app", "p-app"), ("globex", "p-globex"),
                     ("initech", "p-initech"), ("hostil", "p-hostil")):
        out[key] = plain(compile_(pid))
    out["unreadable"] = plain(compile_postmortem(BOARD, None, "p-acme", CAL, TODAY))
    out["unreadable_int"] = plain(compile_postmortem(BOARD, 7, "p-acme", CAL, TODAY))
    out["empty_history"] = plain(compile_postmortem(BOARD, [], "p-acme", CAL, TODAY))
    out["unknown_project"] = {
        "p-nada": compile_("p-nada"), "list_id": compile_(["p-acme"]),
        "none_id": compile_(None), "board_none": compile_postmortem(None, RECORDS, "p-acme", CAL,
                                                                    TODAY),
        "board_no_projects": compile_postmortem(SimpleNamespace(), RECORDS, "p-acme", CAL,
                                                TODAY)}
    # the end day: Portal Acme had it recorded; if it had not (status record removed), its last
    # activity; an open project, today
    no_status = [r for r in RECORDS if not (isinstance(r, dict) and r.get("kind") == KIND_STATUS
                                            and r.get("project") == "p-acme")]
    pm = compile_("p-acme", records=no_status)
    out["end_day"] = {"acme": [out["acme"]["end"], out["acme"]["end_basis"]],
                      "acme_without_status_record": [pm.end.isoformat(), pm.end_basis],
                      "app": [out["app"]["end"], out["app"]["end_basis"]],
                      "globex": [out["globex"]["end"], out["globex"]["end_basis"]],
                      "initech": [out["initech"]["end"], out["initech"]["end_basis"]],
                      "acme_reopened": None}
    reopened = models.Project(**{**{f.name: getattr(ACME, f.name)
                                    for f in dataclasses.fields(ACME)}, "status": "on_track"})
    rb = models.Board([reopened], ACME_TASKS, BOARD.path, settings=BOARD.settings, phases=PHASES)
    pr = compile_postmortem(rb, RECORDS, "p-acme", CAL, TODAY)
    out["end_day"]["acme_reopened"] = [pr.end.isoformat(), pr.end_basis, pr.closed,
                                       [plain(r) for r in pr.roadblocks.rows if r.resolved is None]]
    archived = models.Project(**{**{f.name: getattr(INITECH, f.name)
                                    for f in dataclasses.fields(INITECH)}, "archived": True})
    ab = models.Board([archived], INITECH_TASKS, BOARD.path, settings=BOARD.settings,
                      phases=PHASES)
    pa = compile_postmortem(ab, RECORDS, "p-initech", CAL, TODAY)
    out["end_day"]["initech_archived"] = [pa.end.isoformat(), pa.end_basis, pa.closed]

    out["end_day"]["globex_no_activity"] = [
        (g := compile_postmortem(BOARD, [], "p-globex", CAL, TODAY)).end.isoformat(),
        g.end_basis, g.closed]

    # the project start: the earliest stage start (not the project's start date); else the
    # project's start date; neither after the end day
    def variant(project, **changes):
        return models.Project(**{**{f.name: getattr(project, f.name)
                                    for f in dataclasses.fields(project)}, **changes})

    def start_of(project, tasks=(), records=()):
        b = models.Board([project], list(tasks), BOARD.path, settings=BOARD.settings,
                         phases=PHASES)
        pm = compile_postmortem(b, list(records), project.id, CAL, TODAY)
        return {"start": pm.start.isoformat() if pm.start else None, "end": pm.end.isoformat(),
                "unforeseen": plain(pm.unforeseen)}
    out["project_start"] = {
        "initech": start_of(INITECH, INITECH_TASKS, RECORDS),
        "initech_start_date": INITECH.start_date,
        "initech_no_stages": start_of(variant(INITECH, stages=[]), INITECH_TASKS, RECORDS),
        "no_start": start_of(variant(INITECH, stages=[], start_date=None), INITECH_TASKS, RECORDS),
        "after_end": start_of(variant(GLOBEX, stages=[stage("g9", "Tarde", "2026-12-01",
                                                            "2026-12-04", "planned")]),
                              (), RECORDS),
    }

    # order: the compilation reads the records by their moment, not by their place in the file
    rev = list(reversed(RECORDS))
    out["order"] = {"reversed_equal": plain(compile_("p-acme", records=rev)) == out["acme"]}
    M["file_order"] = True
    fo = plain(compile_("p-acme", records=rev))
    M.clear()
    out["order"]["file_order_mutant"] = {
        "phases": [[r["phase"], r["count"], r["median"], r["max"], r["open"]]
                   for r in fo["phases"]["rows"]],
        "slips_first_due_a03": fo["slips"]["rows"][0]["first_due"] if fo["slips"]["rows"] else None,
        "rows_a03": [[r["task_id"], r["slips"], r["days"]] for r in fo["slips"]["rows"]]}

    # skipped: each hostile record on its own
    cases = []
    blocked = [r for r in RECORDS if isinstance(r, dict) and r.get("kind") == "blocked"]
    for r in blocked + HOSTILE:
        pm = compile_postmortem(BOARD, [r], "p-hostil", CAL, TODAY)
        cases.append({"record": json.dumps(r, ensure_ascii=False),
                      "skipped": pm.skipped_records})
    out["skipped"] = {"cases": cases, "total": out["hostil"]["skipped_records"]}

    # US-5905: the compilation and the Plan's ladder agree on every stage's days
    ladder = plan.finished_stages([("desarrollo", "Desarrollo", BOARD, CAL)])
    rows, mism, li = [], 0, 0
    for p in BOARD.projects:
        pm = compile_(p.id)
        for r in pm.stages.rows:
            listed = None
            if r.actual_days is not None or r.state == "done":
                # the ladder lists the project's finished stages in stored order
                if li < len(ladder) and ladder[li].project == p.name and ladder[li].stage == r.name \
                        and r.actual_days is not None:
                    listed = ladder[li].days
                    li += 1
            if listed != r.actual_days:
                mism += 1
            rows.append({"project": p.name, "stage": r.name, "ladder": listed,
                         "compilation": r.actual_days, "why": r.why})
    out["agreement"] = {"rows": rows, "ladder_records": len(ladder), "matched": li,
                        "mismatches": mism}
    assert mism == 0 and li == len(ladder), out["agreement"]

    # the working-day index equals the shipped count on every pair tried
    rnd = random.Random(5930)
    days_ = sorted({d for p in BOARD.projects for s in p.stages for k in ("start", "end", "closed")
                    if (d := stored_day(s.get(k), TODAY))})
    pairs = [(a, b) for a in days_ for b in days_ if a <= b]
    lo, hi = TODAY - timedelta(days=REACH), TODAY + timedelta(days=REACH)
    for _ in range(400):
        a = lo + timedelta(days=rnd.randrange(0, 2 * REACH + 1))
        b = a + timedelta(days=rnd.randrange(0, 900))
        if b <= hi:
            pairs.append((a, b))
    pairs += [(lo, hi), (lo, lo), (hi, hi), (TODAY, TODAY)]
    wd = Workdays(CAL, TODAY)
    bad = [(a.isoformat(), b.isoformat()) for a, b in pairs
           if wd.between(a, b) != dates.workdays_between(a, b, CAL)
           or wd.through(a, b) != dates.workdays_between(a - ONE, b, CAL)]
    out["workdays_check"] = {"pairs": len(pairs), "mismatches": len(bad), "first_bad": bad[:3],
                             "window": [lo.isoformat(), hi.isoformat()],
                             "examples": {"between_2026-10-13_2026-10-26":
                                          wd.between(date(2026, 10, 13), date(2026, 10, 26)),
                                          "through_2026-09-07_2026-09-18":
                                          wd.through(date(2026, 9, 7), date(2026, 9, 18)),
                                          "between_2026-12-11_2026-12-14":
                                          wd.between(date(2026, 12, 11), date(2026, 12, 14))}}
    assert not bad, bad[:3]

    # batch 7's tray counts calendar days; the compilation counts working days (R-E1-R2-4)
    rbs = entries.open_roadblocks(INITECH, TODAY)
    out["shipped"] = {"initech_open_roadblock": {"silent_days_calendar": rbs[0].silent_days,
                                                 "next": rbs[0].next,
                                                 "compilation_days_silent":
                                                     out["initech"]["roadblocks"]["rows"][0]
                                                     ["days_silent"]},
                      "acme_open_at_close": {
                          "tray_silent_today": [r.silent_days for r in
                                                entries.open_roadblocks(ACME, TODAY)],
                          "compilation": [r["days_silent"] for r in
                                          out["acme"]["roadblocks"]["rows"]
                                          if r["resolved"] is None]}}

    # purity: the inputs are left as they were
    before = (json.dumps(RECORDS, ensure_ascii=False, default=str), BOARD._serialized())
    compile_("p-acme")
    after = (json.dumps(RECORDS, ensure_ascii=False, default=str), BOARD._serialized())
    out["purity"] = {"inputs_unchanged": before == after}

    # mutants: each negative control's observable result
    mut = {}
    for flag in ("actual_to_end", "last_set", "calendar_days", "silent_last_only",
                 "open_inclusive", "sunday_weeks", "on_start_day", "any_move", "zero_slips",
                 "lead_inclusive", "float_median", "end_today", "none_as_empty",
                 "by_current_project", "unknown_kind_skipped", "planned_exclusive",
                 "owner_alpha", "sparse_weeks", "undo_ignored"):
        M.clear()
        M[flag] = True
        a = plain(compile_("p-acme")) if flag != "none_as_empty" else \
            plain(compile_postmortem(BOARD, None, "p-acme", CAL, TODAY))
        mut[flag] = a
    for flag, pid in (("why_long_first", "p-hostil"), ("resolved_ignored_when_early",
                                                     "p-hostil"), ("start_date_first",
                                                                   "p-initech"),
                      ("no_reach", "p-hostil")):
        M.clear()
        M[flag] = True
        try:
            mut[flag] = plain(compile_(pid))
        except Exception as exc:                          # the mutant raises: its NC
            mut[flag] = {"raises": type(exc).__name__}
    M.clear()
    acme = out["acme"]

    def diff(flag, path):
        x, y = acme, mut[flag]
        for k in path:
            x, y = x[k], y[k]
        return {"shipped_rule": x, "mutant": y}
    out["mutants"] = {
        "actual_to_end": diff("actual_to_end", ["stages", "rows", 0, "actual_days"]),
        "last_set": diff("last_set", ["stages", "rows", 2, "planned_end"]),
        "calendar_days": diff("calendar_days", ["roadblocks", "rows", 0, "days_open"]),
        "silent_last_only": diff("silent_last_only", ["roadblocks", "rows", 0, "days_silent"]),
        "open_inclusive": diff("open_inclusive", ["roadblocks", "rows", 0, "days_open"]),
        "sunday_weeks": diff("sunday_weeks", ["entries", "weeks"]),
        "on_start_day": diff("on_start_day", ["unforeseen", "rows"]),
        "any_move": diff("any_move", ["slips", "rows"]),
        "zero_slips": diff("zero_slips", ["slips", "rows"]),
        "lead_inclusive": diff("lead_inclusive", ["phases", "rows"]),
        "float_median": diff("float_median", ["phases", "rows"]),
        "end_today": diff("end_today", ["roadblocks", "rows", 3, "days_open"]),
        "none_as_empty": {"shipped_rule": out["unreadable"]["slips"]["notes"],
                          "mutant": mut["none_as_empty"]["slips"]["notes"]},
        "by_current_project": diff("by_current_project", ["phases", "rows", 0]),
        "unknown_kind_skipped": diff("unknown_kind_skipped", ["skipped_records"]),
        "planned_exclusive": diff("planned_exclusive", ["stages", "rows", 0, "planned_days"]),
        "owner_alpha": {"shipped_rule": [o["label"] for o in acme["roadblocks"]["owners"]],
                        "mutant": [o["label"] for o in
                                   mut["owner_alpha"]["roadblocks"]["owners"]]},
        "undo_ignored": {"shipped_rule": [(r["task_id"], r["slips"], r["days"])
                                          for r in acme["slips"]["rows"]],
                         "mutant": [(r["task_id"], r["slips"], r["days"])
                                    for r in mut["undo_ignored"]["slips"]["rows"]]},
        "sparse_weeks": {"shipped_rule": len(acme["entries"]["weeks"]),
                         "mutant": len(mut["sparse_weeks"]["entries"]["weeks"])},
        "why_long_first": {"shipped_rule": out["hostil"]["stages"]["rows"][1]["why"],
                           "mutant": mut["why_long_first"]["stages"]["rows"][1]["why"]},
        "resolved_ignored_when_early": {
            "shipped_rule": out["hostil"]["roadblocks"]["rows"][0]["days_open"],
            "mutant": mut["resolved_ignored_when_early"]["roadblocks"]["rows"][0]["days_open"]},
        "start_date_first": {"shipped_rule": out["initech"]["start"],
                             "mutant": mut["start_date_first"]["start"]},
        "no_reach": {"shipped_rule": "no exception", "mutant": mut["no_reach"]},
    }

    # performance: 2,000 tasks and 50,000 records in one project, 32 stages, 1,000 entries
    out["performance"] = performance()
    return out


def performance():
    rnd = random.Random(5942)
    tasks, records = [], []
    first = date(2025, 1, 6)
    span = (date(2026, 12, 11) - first).days
    stages_ = []
    for k in range(32):
        s = first + timedelta(days=k * 21)
        stages_.append(stage(f"st{k:02d}", f"Etapa {k + 1}", s.isoformat(),
                             (s + timedelta(days=18)).isoformat(), "done",
                             (s + timedelta(days=20)).isoformat()))
    es = []
    for k in range(1000):
        d = first + timedelta(days=rnd.randrange(span))
        kind = ("roadblock", "note", "task", "followup", "resolved")[k % 5]
        parent = f"pe{k - k % 5:04d}" if kind in ("followup", "resolved") else None
        es.append(entry(f"pe{k:04d}", None, kind, d.isoformat(), f"Entrada {k}",
                        owner=("ana", "jorge", "maria", None)[k % 4],
                        nxt=(d + timedelta(days=3)).isoformat(), parent=parent))
    proj = models.Project(id="p-perf", name="Carga", status="completed", stages=stages_)
    proj.extra["entries"] = es
    for k in range(2000):
        tid = f"t{k:04d}"
        born = first + timedelta(days=rnd.randrange(span - 60))
        tasks.append(models.Task(id=tid, title=f"Tarea {k}", project_id="p-perf",
                                 phase="Done", created=f"{born.isoformat()}T09:00:00",
                                 due_date=(born + timedelta(days=30)).isoformat()))
        d = born
        records.append({"task": tid, "from": None, "to": "Backlog", "project": "p-perf",
                        "at": f"{d.isoformat()}T09:00:00"})
        ph = "Backlog"
        for j in range(12):
            d += timedelta(days=rnd.randrange(1, 4))
            nxt = PHASES[(PHASES.index(ph) + 1) % len(PHASES)]
            records.append({"task": tid, "from": ph, "to": nxt, "project": "p-perf",
                            "at": f"{d.isoformat()}T10:{j:02d}:00"})
            ph = nxt
        dd = born + timedelta(days=30)
        for j in range(10):
            nd = dd + timedelta(days=rnd.randrange(-3, 8))
            records.append({"kind": "date", "task": tid, "project": "p-perf",
                            "field": DUE, "from": dd.isoformat(), "to": nd.isoformat(),
                            "at": f"{(born + timedelta(days=j)).isoformat()}T11:00:00"})
            dd = nd
        records.append({"kind": "project", "task": tid, "project": "p-perf",
                        "from": "p-otro", "to": "p-perf",
                        "at": f"{(born + timedelta(days=1)).isoformat()}T12:00:00"})
        records.append({"kind": "blocked", "project": "p-perf", "task": tid, "from": False,
                        "to": True, "at": f"{(born + timedelta(days=2)).isoformat()}T12:00:00"})
    while len(records) < 50_000:
        k = len(records)
        s = stages_[k % 32]
        records.append({"kind": "stage_changed", "project": "p-perf", "stage": s["id"],
                        "field": ("start", "end")[k % 2], "from": s["start"], "to": s["end"],
                        "at": f"{s['start']}T08:00:00"})
    board = models.Board([proj], tasks, Path(os.environ["HOME"]) / "carga" / "board.json",
                         settings={"calendar": {"countries": ["MX"]}}, phases=PHASES)
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        pm = compile_postmortem(board, records, "p-perf", CAL, TODAY)
        times.append(time.perf_counter() - t0)
    # the wide case: 1,000 entries at both ends of the reach window (2,000+ ISO weeks)
    wide = models.Project(id="p-wide", name="Ancho", status="completed")
    lo = TODAY - timedelta(days=REACH)
    wide.extra["entries"] = [entry(f"w{k:04d}", None, "note",
                                   (lo + timedelta(days=k * 14)).isoformat(), f"N {k}")
                             for k in range(1000)]
    wboard = models.Board([wide], [], board.path, phases=PHASES)
    wtimes = []
    for _ in range(3):
        t0 = time.perf_counter()
        wpm = compile_postmortem(wboard, records, "p-wide", CAL, TODAY)
        wtimes.append(time.perf_counter() - t0)
    print(f"reference timings (not stored): perf {min(times):.3f} s; wide {min(wtimes):.3f} s")
    return {
        "load": {"tasks": len(tasks), "records": len(records), "stages": len(stages_),
                 "entries": len(es), "threshold_seconds": THRESHOLD_S,
                 "records_by_kind": {k: sum(1 for r in records if r.get("kind", "phase") == k)
                                     for k in (*KINDS, "blocked")}},
        "load_result": {"stage_rows": len(pm.stages.rows),
                        "roadblocks": len(pm.roadblocks.rows),
                        "owners": [o.label for o in pm.roadblocks.owners],
                        "weeks": len(pm.entries.weeks), "entries_total": sum(pm.entries.totals),
                        "unforeseen": len(pm.unforeseen.rows), "slip_tasks": pm.slips.tasks,
                        "slips": pm.slips.slips, "slip_days": pm.slips.days,
                        "phases": [plain(r) for r in pm.phases.rows],
                        "skipped_records": pm.skipped_records, "end": pm.end.isoformat(),
                        "end_basis": pm.end_basis},
        "recipe": "random.Random(5942); 2,000 tasks born 2025-01-06 + randrange(span - 60) days, "
                  "each: 1 birth, 12 phase moves 1-3 days apart cycling the board's phases, 10 due "
                  "changes (randrange(-3, 8) days each), 1 reassign into the project, 1 `blocked` "
                  "record; 32 done stages 21 days apart; 1,000 entries (roadblock, note, task, "
                  "followup, resolved in turn; owners ana, jorge, maria, none in turn); "
                  "compute_examples.py `performance()` is the reference",
        "wide": {"entries": 1000, "first": lo.isoformat(),
                 "last": (lo + timedelta(days=999 * 14)).isoformat(),
                 "threshold_seconds": THRESHOLD_S},
        "wide_result": {"weeks": len(wpm.entries.weeks), "totals": list(wpm.entries.totals),
                        "first_week": wpm.entries.weeks[0].week,
                        "last_week": wpm.entries.weeks[-1].week},
    }


if __name__ == "__main__":
    result = main()
    path = Path(__file__).with_name("examples.json")
    path.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=plain) + "\n",
                    encoding="utf-8")
    print(f"wrote {path}")
