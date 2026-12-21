"""Compute the postmortem examples quoted in incR2/01-requirements.md (US-5904, US-5905).

Rebuilt at E3 (R-E3-B9-11..15 of `00-e3-rulings.md`). The tree now holds R1's action log
(`taskboard/history.py`), so every record this script compiles is a record R1's real reader
returns: the fixture's lines are written by R1's real writer (`history.append_records`, one call
per board write, its own `at` kept, `undo=True` for an undo's write), a few damaged lines are
added to the file as raw text, and the file is read back with `history.read(board_path,
every_kind=True)` (R-E3-B9-9: no other record shape is an input). The records R2 reads, in the
shapes of `incR1/01-requirements.md` §1 "Every-kind record":

* `phase`   — a legacy line (`project` always null, never `undo`) or an undo's phase change
  (`undo: true`, `project` the task's project or null);
* `date`    — a task's `start`/`due` change (`project` the task's project after the change);
* `project` — a task moved between projects (`from` the earlier one, `to` = `project` the new one);
* `project_date` — the project's own `start`/`due` change;
* `stage_added` (`to` the five-key stage), `stage_changed` (`field` name/start/end/state/solo);
* `status`  — the project's status change.
Any other kind R1 writes (`blocked`, `stage`, `deleted`, `board`, `entry_*`, `stage_removed`) is
read by nobody here.

The rules (the reference engine below, function by function as `graph-R2.cw.md` names them): the
records read and the ones skipped (a moment out of reach); which belong to the project (a task's
project on the day, from its `project` records, R-E3-B9-10); the closed project, its end day and
its start; per stage the plan as first set against the actual, the actual from the shipped
`plan.finished_stages` (US-5905; `plan.stage_days` is mirrored and checked against it), the start
shift, an active stage's days so far and its size end (R-E3-B9-19: R3's `dates.add_workdays`
rule, an oracle independent of the index); the project's plan against actual; the roadblocks with
their days open, their silences (the tray's rule in working days, R-OWN-9-2) and follow-up days,
by owner; the entries by kind per ISO week; the unforeseen tasks; the slips of a task's due, a
stage's end and the project's due (an undo withdraws the change it reverses); the phase stays
(an undone move cancelled), their median and p90, and the lead time; the gap notes; the summary
row; hostile input; the timed bound.

TODAY is the frozen Friday 2026-12-18. Run from the worktree root with the project interpreter:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-18-batch-02/incR2/examples/compute_examples.py`
HOME is forced to a throwaway folder before any `taskboard` import; the clipboard and the network
are never touched; nothing under `taskboard/` or `tests/` is edited; the board files and history
files it writes live under that throwaway HOME; the only file written elsewhere is
`examples.json` beside this script.
"""
import bisect
import dataclasses
import gc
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

from taskboard import dates, entries, history, models, plan  # noqa: E402

assert Path(models.__file__).resolve().is_relative_to(ROOT), models.__file__
HOME = Path(os.environ["HOME"])

TODAY = date(2026, 12, 18)                               # a Friday
assert TODAY.weekday() == 4, "TODAY must be a Friday"
ONE = timedelta(days=1)

# --- the constants this increment proposes ----------------------------------------------------
CLOSED_STATUSES = ("completed", "cancelled")             # of models.PROJECT_STATUSES
REACH = dates.LIMIT_DAYS                                 # 7,320 days, P1's "within reach"
PHASE, DATE, REASSIGN, PROJECT_DATE, STAGE_ADDED, STAGE, STATUS = (
    "phase", "date", "project", "project_date", "stage_added", "stage_changed", "status")
KINDS = (PHASE, DATE, REASSIGN, PROJECT_DATE, STAGE_ADDED, STAGE, STATUS)   # R1's names
KINDS_SET = frozenset(KINDS)
DUE, END, START = "due", "end", "start"
LOG = "log"                                              # the action log's first day (`since`)
SCOPES = ("project", "stage", "task")                    # a slip's item, in row order
WHAT = {STAGE: "stage changes", DATE: "date changes", PHASE: "phase moves"}
NO_OWNER = "no owner"                                    # = views.STAGE_OWNERLESS
GAP_BEFORE = "no data before {day}"
NO_RECORDS = "no data — the history holds no {what} yet"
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
    """Cumulative working days over TODAY ± REACH (clipped to the date range), built once per
    compile, so every count is two lookups."""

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

    def signed(self, a, b):
        """Working days from a to b, negative when b is before a."""
        return self.between(a, b) if b >= a else -self.between(b, a)


# --- readers ----------------------------------------------------------------------------------
def in_reach(d, today):
    return abs(d.toordinal() - today.toordinal()) <= REACH


class Days:
    """A stored day (ISO text read by the shipped `models.parse_iso`, within reach), else None.
    The memo lives in this object, made once per compile (E3-R2-13): no module state."""

    def __init__(self, today):
        self.today = today
        self.memo = {}

    def __call__(self, value):
        if not isinstance(value, str):
            return None
        d = self.memo.get(value, self)
        if d is self:
            d = models.parse_iso(value)
            if d is not None and not in_reach(d, self.today) and not M.get("no_reach"):
                d = None
            self.memo[value] = d
        return d


def moment(at):
    """A record's `at` as a naive datetime; the reader guarantees one (R1's LLR-5922.x)."""
    if not isinstance(at, str):
        return None
    try:
        m = datetime.fromisoformat(at)
    except ValueError:
        return None
    return m if m.tzinfo is None else None


def r1_era(r):
    """A record of R1's era (R-E3-B9-11): a kind other than `phase`, or an undo's phase change.
    A legacy line (a `phase` record without `undo`) is not."""
    return r["kind"] != PHASE or r.get("undo") is True


def read_records(records, pid, task_project, today):
    """One pass over the reader's records, in file order: (own, births, skipped, since).
    `own` maps each kind to the project's records as (moment, file index, kind, record), sorted
    by moment then file index; `births` the day of the first birth (a `phase` record with `from`
    null) in file order of each of the project's tasks (LLR-4304.2); `since` the first day on the
    whole board of an R1-era record (`log`) and of a phase move (`phase`). A task record with
    `project` null belongs to the project its task was in at that moment (R-E3-B9-10)."""
    lo = max(1, today.toordinal() - REACH)
    hi = min(date.max.toordinal(), today.toordinal() + REACH)
    fromiso = datetime.fromisoformat
    own, births, skipped, first = {k: [] for k in KINDS}, {}, 0, {}
    moves, pending = {}, []
    for i, r in enumerate(records):
        m = fromiso(r["at"])
        o = m.toordinal()
        if (o < lo or o > hi) and not M.get("moment_no_reach"):
            skipped += 1                       # a moment out of reach: never counted
            continue
        kind = r["kind"]
        if r1_era(r) or M.get("since_any_kind"):
            f = first.get(LOG)
            if f is None or m < f:
                first[LOG] = m
        if kind == PHASE:
            f = first.get(PHASE)
            if f is None or m < f:
                first[PHASE] = m
            t = r["task"]
            if r["from"] is None and t not in births and task_project.get(t) == pid:
                births[t] = m.date()           # the first in file order (LLR-4304.2)
        if kind not in KINDS_SET:
            if M.get("unknown_kind_skipped"):
                skipped += 1
            continue                           # a kind R2 does not read: not used, not skipped
        if kind == REASSIGN:
            moves.setdefault(r["task"], []).append((m, i, r["from"], r["to"]))
            if (r["from"] if M.get("reassign_by_from") else r["to"]) == pid:
                own[kind].append((m, i, kind, r))
            continue
        if kind in (PHASE, DATE):
            p = r["project"]
            if p is None and M.get("by_current_project"):
                here = task_project.get(r["task"]) == pid
            elif p is None:
                pending.append((m, i, kind, r))
                continue
            else:
                here = p == pid
        else:
            here = r["project"] == pid
        if here:
            own[kind].append((m, i, kind, r))
    if pending:
        timeline = {}
        for t, mv in moves.items():
            mv.sort(key=lambda x: (x[0], x[1]))
            timeline[t] = ([x[0] for x in mv], mv)
        for (m, i, kind, r) in pending:
            if project_on(r["task"], m, timeline, task_project) == pid:
                own[kind].append((m, i, kind, r))
    for rows in own.values():
        if not M.get("file_order"):
            rows.sort(key=_order)
    return own, births, skipped, {k: v.date() for k, v in first.items()}


def project_on(task, m, timeline, task_project):
    """The project `task` was in at moment `m`: after its latest `project` record not later than
    `m`, that record's `to`; before its first one, that record's `from`; with none, its current
    project."""
    got = timeline.get(task)
    if got is None:
        return task_project.get(task)
    stamps, mv = got
    k = bisect.bisect_right(stamps, m)
    return mv[k - 1][3] if k else mv[0][2]


def _order(x):
    return x[0], x[1]


# --- the result's shape (I-R2-3 as amended by R-E3-B9-15) ----------------------------------------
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
    start_shift: int | None
    actual_days: int | None
    so_far: int | None
    delta: int | None
    why: str
    size_end: date | None


@dataclasses.dataclass(frozen=True)
class Stages:
    rows: tuple
    since: date | None
    notes: tuple


@dataclasses.dataclass(frozen=True)
class SilentSpan:
    start: date
    end: date
    days: int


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
    followups: tuple
    silent: tuple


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
    scope: str
    ref_id: str
    title: str | None
    slips: int
    days: int
    values: tuple
    current: date | None


@dataclasses.dataclass(frozen=True)
class Slips:
    rows: tuple
    slips: int
    days: int
    since: date | None
    notes: tuple


@dataclasses.dataclass(frozen=True)
class PhaseRow:
    phase: str
    count: int
    median: int | None
    p90: int | None
    max: int | None
    open: int


@dataclasses.dataclass(frozen=True)
class LeadRow:
    count: int
    median: int | None
    p90: int | None
    max: int | None


@dataclasses.dataclass(frozen=True)
class Phases:
    rows: tuple
    lead: LeadRow
    left_out: int
    since: date | None
    notes: tuple


@dataclasses.dataclass(frozen=True)
class Summary:
    planned_start: date | None
    planned_end: date | None
    planned_days: int | None
    actual_days: int | None
    delta: int | None
    roadblocks: int
    days_open: int
    days_silent: int
    slips: int
    slip_days: int
    unforeseen: int
    tasks: int
    lead_median: int | None


@dataclasses.dataclass(frozen=True)
class Postmortem:
    project_id: str
    name: str
    status: str
    closed: bool
    end: date
    end_basis: str
    start: date | None
    summary: Summary
    stages: Stages
    roadblocks: Roadblocks
    entries: EntryWeeks
    unforeseen: Unforeseen
    slips: Slips
    phases: Phases
    skipped_records: int
    skipped_entries: int


# --- the end day and the start ----------------------------------------------------------------
def end_day(project, own, stages, es, days, today):
    """(closed, end, basis)."""
    closed = getattr(project, "status", None) in CLOSED_STATUSES
    if not closed or M.get("end_today"):
        return closed, today, "today"
    marks = [m.date() for (m, _i, _k, r) in own[STATUS] if r["to"] in CLOSED_STATUSES]
    if marks:
        return True, min(marks[-1], today), "closed"
    acts = [d for s in stages if (d := days(s.closed))]
    acts += [d for e in es if (d := days(e.at))]
    acts += [rows[-1][0].date() for rows in own.values() if rows]
    if acts:
        return True, min(max(acts), today), "last activity"
    return True, today, "today"


def project_start(project, stages, end, days):
    if M.get("start_date_first"):
        d = days(getattr(project, "start_date", None))
        if d is not None and d <= end:
            return d
    found = [d for s in stages if (d := days(s.start)) and d <= end]
    if found:
        return min(found)
    d = days(getattr(project, "start_date", None))
    return d if d is not None and d <= end else None


def notes_for(kind, since, start):
    """The gap notes of a section fed by the history: the stage and date sections read the
    action log's first day, the phase section the first phase move's."""
    s = since.get(LOG if kind != PHASE else PHASE)
    if s is None:
        return (NO_RECORDS.format(what=WHAT[kind]),)
    if start is not None and start < s:
        return (GAP_BEFORE.format(day=s.isoformat()),)
    return ()


# --- stages: planned against actual (HLR-5932, HLR-5933) ---------------------------------------
def stage_days_ref(st, cal):
    """The mirror of the public `plan.stage_days(stage, cal)` R2 adds (R-E3-B9-12): the count
    `finished_stages` keeps for one stage, None for a stage it leaves out."""
    if st.state != "done":
        return None
    start, closed = models.parse_iso(st.start), models.parse_iso(st.closed)
    if start is None or closed is None or closed < start:
        return None
    if {start, closed, models.parse_iso(st.end)} & set(plan.EDGE_DAYS):
        return None
    n = plan._real_days(start, closed, cal)
    return None if n > plan.SIZE_MAX else n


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


def size_end_ref(start, size, cal, today):
    """R-E3-B9-19 (E3-R3-2): the working day a stage's planned size ends, counted from its
    start on the board's calendar — R3's own rule (`incR3/examples/compute_examples.py:366`,
    `dates.add_workdays`), so the product's index is checked against an independent count.
    None with no start or no planned size, or when that day is out of reach (LLR-5941.2)."""
    if start is None or size is None:
        return None
    if M.get("size_end_elapsed") or not cal.is_workday(start):
        d = dates.add_workdays(start, size, cal)
    else:
        d = dates.add_workdays(start, size - 1, cal)
    return d if in_reach(d, today) else None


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


def stage_section(project, stages, own, cal, wd, days, end, today, since, start):
    first = {}
    changes = []
    for (m, i, k, r) in own[STAGE_ADDED]:
        for fld in (START, END):                  # a new stage: its days are the `to` values
            changes.append((m, i, r["stage"], fld, (r["to"].get(fld),)))
    for (m, i, k, r) in own[STAGE]:
        if r["field"] in (START, END):
            changes.append((m, i, r["stage"], r["field"],
                            (r["from"], r["to"]) if not M.get("last_set") else (r["to"],)))
    if not M.get("file_order"):
        changes.sort(key=_order)
    for (_m, _i, stage_id, fld, values) in changes:
        sid = models.normalise_stage_id(stage_id)
        key = (sid, fld)
        if sid is None or (key in first and not M.get("last_set")):
            continue
        for v in values:
            d = days(v)
            if d is not None:
                first[key] = d
                break
    rows = []
    for s in stages:
        ps, pe = first.get((s.id, START)), first.get((s.id, END))
        source = "history" if (ps is not None or pe is not None) else "stored"
        ps = ps if ps is not None else days(s.start)
        pe = pe if pe is not None else days(s.end)
        count = wd.between if M.get("planned_exclusive") else wd.through
        pdays = max(1, count(ps, pe)) if ps is not None and pe is not None and pe >= ps \
            else None
        actual = ladder_days(project, s, cal)
        begun, closed = days(s.start), days(s.closed)
        shift = None
        if s.state != "planned" and ps is not None and begun is not None:
            shift = wd.through(ps, begun) if M.get("shift_through") and begun >= ps \
                else wd.signed(ps, begun)
        so_far = None
        upto = today if M.get("so_far_today") else end
        if s.state == "active" and begun is not None and begun <= upto:
            so_far = wd.through(begun, upto)
        rows.append(StageRow(s.id, s.name, s.state, ps, pe, pdays, source, begun, closed, shift,
                             actual, so_far,
                             actual - pdays if actual is not None and pdays is not None else None,
                             "" if actual is not None else why_not(s),
                             size_end_ref(begun, pdays, cal, today)))
    return Stages(tuple(rows), since.get(LOG), notes_for(STAGE, since, start))


# --- roadblocks (HLR-5934, HLR-5935) ------------------------------------------------------------
def roadblock_section(es, end, wd, days):
    order = {e.id: n for n, e in enumerate(es)}
    resolved, fups = {}, {}
    for e in es:
        d = days(e.at)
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
        opened = days(e.at)
        if opened is None:
            continue
        res = resolved.get(e.id)
        life = res if res is not None else end
        if M.get("resolved_ignored_when_early") and res is not None and res < opened:
            life = end
        notes = [(opened, days(e.next))]
        for d, _n, x in sorted(fups.get(e.id, ()), key=lambda t: (t[0], t[1])):
            d = max(d, opened)
            if d <= life:
                notes.append((d, days(x.next)))
        silent, due, spans = 0, notes[0][1], []
        for k, (a, nxt) in enumerate(notes):
            if k > 0 and nxt is not None:
                due = nxt
            stop = min(notes[k + 1][0] if k + 1 < len(notes) else life, life)
            if M.get("silent_last_only") and k + 1 < len(notes):
                continue
            if M.get("silent_day_before"):
                stop = stop - ONE
            if due is not None and a < due < stop:
                n = wd.between(due, stop)
                if n > 0:
                    silent += n
                    spans.append(SilentSpan(due + ONE, stop, n))
        days_open = wd.through(opened, life) if M.get("open_inclusive") else wd.between(opened, life)
        rows.append(RoadblockRow(e.id, e.stage, e.text, e.owner, opened, res, days_open, silent,
                                 tuple(a for a, _n in notes[1:]), tuple(spans)))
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
def entry_weeks(es, days):
    kinds = entries.ENTRY_KINDS
    counts = {}
    for e in es:
        d = days(e.at)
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
def unforeseen_section(board, pid, births, own, start, today):
    moved = {}
    for (m, _i, _k, r) in own[REASSIGN]:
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
    if start is None:
        notes.append(NO_START)
    if unknown:
        notes.append(UNKNOWN_ONE if unknown == 1 else UNKNOWN_MANY.format(n=unknown))
    return Unforeseen(start, total, foreseen, tuple(r for _a, _p, r in rows), unknown, tuple(notes))


# --- date slips (HLR-5938) ----------------------------------------------------------------------
def slip_section(project, stages, board, own, wd, days, since, start):
    """Per item — a task's due (`date`), a stage's end (`stage_changed`), the project's due
    (`project_date`) — its changes in order; an undo withdraws the item's latest change it
    reverses, with its slip; a slip is a change, not an undo, from a stored day to a stored day
    at least one working day later. Start changes are never slips (R-E3-B9-14)."""
    items = {}
    fields = {DATE: DUE, STAGE: END, PROJECT_DATE: DUE}
    if M.get("start_slips"):
        fields = {DATE: DUE, STAGE: END, PROJECT_DATE: None}
    seen = []
    for kind, scope in ((PROJECT_DATE, "project"), (STAGE, "stage"), (DATE, "task")):
        for (m, i, _k, r) in own[kind]:
            if fields[kind] is not None and r["field"] != fields[kind]:
                continue
            ref = (project.id if scope == "project" else
                   models.normalise_stage_id(r["stage"]) if scope == "stage" else r["task"])
            if ref is None:
                continue
            key = (scope, ref)
            if key not in items:
                items[key] = []
                seen.append((m, i, key))
            items[key].append((m, i, r))
    out = []
    for key, rs in items.items():
        changes = []                              # [from, to, slip days or None, alive]
        for (_m, _i, r) in rs:                    # `own` is in the order of the moments
            f, t = days(r["from"]), days(r["to"])
            if r.get("undo") is True and not M.get("undo_ignored"):
                for c in reversed(changes):
                    if c[3] and c[0] == t and c[1] == f:
                        c[3] = False
                        break
                continue
            n = None
            if f is not None and t is not None and (t != f if M.get("any_move") else t > f):
                k = wd.between(min(f, t), max(f, t))
                if k > 0 or M.get("zero_slips"):
                    n = k
            changes.append([f, t, n, True])
        alive = [c for c in changes if c[3] or M.get("chain_keeps_undone")]
        slips = [c[2] for c in changes if c[3] and c[2] is not None]
        if not slips:
            continue
        values = ([alive[0][0]] if alive and alive[0][0] is not None else []) \
            + [c[1] for c in alive if c[1] is not None]
        out.append((key, len(slips), sum(slips), tuple(values)))
    tasks = [t for t in (getattr(board, "tasks", None) or ()) if isinstance(t.id, str)]
    by_task = {t.id: (n, t) for n, t in enumerate(tasks)}
    by_stage = {s.id: (n, s) for n, s in enumerate(stages)}
    first = {key: n for n, (_m, _i, key) in enumerate(sorted(seen, key=lambda x: (x[0], x[1])))}
    rows = []
    for (scope, ref), n, d, values in out:
        if scope == "project":
            pos, title, current = 0, project.name, days(getattr(project, "due_date", None))
        elif scope == "stage":
            pos, s = by_stage.get(ref, (len(by_stage), None))
            title, current = (s.name, days(s.end)) if s is not None else (None, None)
        else:
            pos, t = by_task.get(ref, (len(by_task), None))
            title, current = (t.title, days(t.due_date)) if t is not None else (None, None)
        rows.append((((-n, -d) if M.get("slips_first") else (-d, -n))
                     + (SCOPES.index(scope), pos, first[(scope, ref)]),
                     SlipRow(scope, ref, title, n, d, values, current)))
    rows.sort(key=lambda x: x[0])
    rows = tuple(r for _k, r in rows)
    return Slips(rows, sum(r.slips for r in rows), sum(r.days for r in rows), since.get(LOG),
                 notes_for(DATE, since, start))


# --- phase lead times (HLR-5939) ----------------------------------------------------------------
def p90(xs):
    """The nearest-rank 90th percentile: the smallest value at least 90 % of the values do not
    exceed (`xs` sorted, index ceil(0.9 k) - 1, integers only)."""
    k = len(xs)
    if M.get("p90_floor_index"):
        return xs[min(k - 1, int(0.9 * k))]
    return xs[(9 * k + 9) // 10 - 1]


def phase_section(board, own, wd, since, start):
    seqs = {}
    for (m, _i, _k, r) in own[PHASE]:
        seq = seqs.setdefault(r["task"], [])
        if r.get("undo") is True and not M.get("phase_undo_ignored"):
            for mv in reversed(seq):              # the move it reverses is cancelled (E3-R2-5)
                if mv[3] and mv[1] == r["to"] and mv[2] == r["from"]:
                    mv[3] = False
                    break
            continue
        seq.append([m.date(), r["from"], r["to"], True])
    phases = list(dict.fromkeys(p for p in (getattr(board, "phases", None) or ())
                                if isinstance(p, str)))
    closed = {p: [] for p in phases}
    open_n = {p: 0 for p in phases}
    middle = set(phases[1:-1])
    last = phases[-1] if phases else None
    left_out, leads = 0, []
    for seq in seqs.values():
        moves = [(d, to) for d, _f, to, alive in seq if alive]
        for j, (d, ph) in enumerate(moves):
            if ph not in closed:
                left_out += 1
                continue
            if j + 1 < len(moves):
                nxt = moves[j + 1][0]
                closed[ph].append(wd.through(d, nxt) if M.get("lead_inclusive")
                                  else wd.between(d, nxt))
            else:
                open_n[ph] += 1
        began = None
        for d, ph in moves:
            if began is None and (ph in middle or (M.get("lead_from_birth") and ph in closed)):
                began = d
            elif began is not None and ph == last:
                leads.append(wd.between(began, d))
                break
    rows = []
    for p in phases:
        c = sorted(closed[p])
        if not c and not open_n[p]:
            continue
        med = None
        if c:
            if M.get("float_median"):
                k = len(c)
                med = c[k // 2] if k % 2 else (c[k // 2 - 1] + c[k // 2]) / 2
            else:
                med = plan._median(c)
        rows.append(PhaseRow(p, len(c), med, p90(c) if c else None, max(c) if c else None,
                             open_n[p]))
    leads.sort()
    lead = LeadRow(len(leads), plan._median(leads) if leads else None,
                   p90(leads) if leads else None, max(leads) if leads else None)
    return Phases(tuple(rows), lead, left_out, since.get(PHASE), notes_for(PHASE, since, start))


# --- the project's plan against actual and the summary row (R-E3-B9-15) -------------------------
def summary(stages_, start, end, wd, rb, unf, sl, ph):
    ps = [r.planned_start for r in stages_.rows if r.planned_start is not None]
    pe = [r.planned_end for r in stages_.rows if r.planned_end is not None]
    a, z = (min(ps) if ps else None), (max(pe) if pe else None)
    planned = max(1, wd.through(a, z)) if a is not None and z is not None and z >= a else None
    actual = wd.through(start, end) if start is not None else None
    return Summary(a, z, planned, actual,
                   actual - planned if actual is not None and planned is not None else None,
                   len(rb.rows), sum(r.days_open for r in rb.rows),
                   sum(r.days_silent for r in rb.rows), sl.slips, sl.days, len(unf.rows),
                   unf.total, ph.lead.median)


# --- the compilation (HLR-5930) -----------------------------------------------------------------
def compile_postmortem_ref(board, records, project_id, cal, today):
    if not isinstance(project_id, str):
        return None
    project = next((p for p in (getattr(board, "projects", None) or ())
                    if getattr(p, "id", None) == project_id), None)
    if project is None:
        return None
    days = Days(today)                       # each compile reads its days afresh (E3-R2-13)
    task_project = {t.id: t.project_id for t in (getattr(board, "tasks", None) or ())
                    if isinstance(getattr(t, "id", None), str)}
    own, births, skipped, since = read_records(records, project_id, task_project, today)
    wd = Workdays(cal, today)
    stages = models.project_stages(project)
    es = entries.project_entries(project)
    closed, end, basis = end_day(project, own, stages, es, days, today)
    start = project_start(project, stages, end, days)
    st = stage_section(project, stages, own, cal, wd, days, end, today, since, start)
    rb = roadblock_section(es, end, wd, days)
    unf = unforeseen_section(board, project_id, births, own, start, today)
    sl = slip_section(project, stages, board, own, wd, days, since, start)
    ph = phase_section(board, own, wd, since, start)
    return Postmortem(
        project_id, project.name, project.status, closed, end, basis, start,
        summary(st, start, end, wd, rb, unf, sl, ph), st, rb, entry_weeks(es, days), unf, sl, ph,
        skipped, sum(1 for e in es if days(e.at) is None))


import taskboard.postmortem as _product  # noqa: E402


def compile_postmortem(board, records, project_id, cal, today):
    """E4 oracle run: the product compiles every shipped-rule case; the reference engine is
    kept only for the mutants (a flag in M)."""
    if M:
        return compile_postmortem_ref(board, records, project_id, cal, today)
    return _product.compile_postmortem(board, records, project_id, cal, today)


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
# Its history is written by R1's writer and read back by R1's every-kind reader.
# =================================================================================================
def board_cal(codes=("MX",)):
    """`models.board_calendar` without its clock read: the same cached holiday rule."""
    return dates.Calendar(holidays=models._board_holidays(tuple(codes), (), (), TODAY.year))


CAL = board_cal()
PHASES = ["Backlog", "Doing", "Revisión", "Done"]
WRITES: list = []           # (at, records, undo): one R1 board write each, in the order written
DAMAGED: list = []          # raw lines a damaged file holds (never written by R1)


def at(day, hm="10:00"):
    return f"{day}T{hm}:00"


def write(day, hm, *records, undo=False):
    stamp = at(day, hm)
    WRITES.append((stamp, [dict(r, at=stamp) for r in records], undo))


def legacy(task, frm, to, day, hm="09:00"):
    """A phase change no undo made, or a birth (`from` null): R1 writes today's legacy line."""
    write(day, hm, {"task": task, "from": frm, "to": to})


def phase_undo(project, task, frm, to, day, hm):
    write(day, hm, {"kind": PHASE, "task": task, "project": project, "from": frm, "to": to},
          undo=True)


def due(project, task, frm, to, day, hm="11:00", undo=False):
    write(day, hm, {"kind": DATE, "task": task, "project": project, "field": DUE, "from": frm,
                    "to": to}, undo=undo)


def project_date(project, field, frm, to, day, hm="10:00"):
    write(day, hm, {"kind": PROJECT_DATE, "project": project, "field": field, "from": frm,
                    "to": to})


def stage_added(project, stage, name, start, end, solo=False):
    return {"kind": STAGE_ADDED, "project": project, "stage": stage, "from": None,
            "to": {"name": name, "start": start, "end": end, "state": "planned", "solo": solo}}


def stage_changed(project, stage, field, frm, to):
    return {"kind": STAGE, "project": project, "stage": stage, "field": field, "from": frm,
            "to": to}


def status(project, frm, to, day, hm):
    write(day, hm, {"kind": STATUS, "project": project, "from": frm, "to": to})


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
                      due_date="2026-11-30", stages=[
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
    # a11's birth predates R1: a legacy line, as every birth is
    legacy("a11", None, "Backlog", "2026-08-28", "15:00")
    # the board's first R1-era record: the plan kept on Tue 2026-09-01 (Plan view, ctrl+s): its
    # five stages and the deadline it sets on the empty project due
    planned = (("s1", "Descubrimiento", "2026-09-07", "2026-09-18", False),
               ("s2", "Diseño", "2026-09-21", "2026-10-02", False),
               ("s3", "Desarrollo", "2026-10-05", "2026-11-06", False),
               ("s4", "QA", "2026-11-09", "2026-11-13", True),
               ("s5", "Lanzamiento", "2026-11-16", "2026-11-18", False))
    write("2026-09-01", "10:00", *(stage_added("p-acme", *p) for p in planned),
          {"kind": PROJECT_DATE, "project": "p-acme", "field": DUE, "from": None,
           "to": "2026-11-18"})
    # births (R1 stamps a birth with the task's `created`)
    births = {"a01": "2026-09-02T09:15", "a02": "2026-09-02T09:40", "a03": "2026-09-03T12:00",
              "a04": "2026-09-04T10:20", "a05": "2026-09-04T10:25", "a10": "2026-09-07T08:30",
              "a06": "2026-10-20T16:40", "a07": "2026-11-03T11:05", "a08": "2026-11-24T10:00"}
    for t, stamp_ in births.items():
        d, hm = stamp_.split("T")
        legacy(t, None, "Backlog", d, hm)
    # a09 was born in Sitio Initech and moved to Portal Acme on Wed 2026-10-14
    legacy("a09", None, "Backlog", "2026-09-10", "13:00")
    write("2026-10-14", "12:30", {"kind": REASSIGN, "task": "a09", "project": "p-acme",
                                  "from": "p-initech", "to": "p-acme"})
    # the project's own start moved later by the form (a shift, never a slip)
    project_date("p-acme", START, "2026-09-03", "2026-09-07", "2026-09-04", "09:00")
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
        legacy(t, f, to, d)
    # a mistaken `]` on a07, undone a minute later: the stay in Doing is never split (E3-R2-5)
    legacy("a07", "Doing", "Revisión", "2026-11-10", "15:00")
    phase_undo("p-acme", "a07", "Revisión", "Doing", "2026-11-10", "15:01")
    # stage dates as the board's writes moved them (starts shift; later ends are slips)
    write("2026-09-18", "17:00", stage_changed("p-acme", "s1", END, "2026-09-18", "2026-09-21"))
    write("2026-09-22", "09:00", stage_changed("p-acme", "s2", START, "2026-09-21", "2026-09-23"),
          stage_changed("p-acme", "s2", END, "2026-10-02", "2026-10-09"))
    write("2026-10-09", "16:00", stage_changed("p-acme", "s3", START, "2026-10-05", "2026-10-12"),
          stage_changed("p-acme", "s3", END, "2026-11-06", "2026-11-13"),
          {"kind": PROJECT_DATE, "project": "p-acme", "field": DUE, "from": "2026-11-18",
           "to": "2026-11-25"})
    write("2026-11-12", "12:00", stage_changed("p-acme", "s3", END, "2026-11-13", "2026-11-20"))
    write("2026-11-20", "18:00", stage_changed("p-acme", "s4", START, "2026-11-09", "2026-11-23"),
          stage_changed("p-acme", "s4", END, "2026-11-13", "2026-12-04"),
          stage_changed("p-acme", "s5", START, "2026-11-16", "2026-12-07"),
          stage_changed("p-acme", "s5", END, "2026-11-18", "2026-12-09"),
          {"kind": PROJECT_DATE, "project": "p-acme", "field": DUE, "from": "2026-11-25",
           "to": "2026-11-30"})
    # due dates: set, slipped, pulled in, moved over a weekend, cleared
    due("p-acme", "a03", None, "2026-10-02", "2026-09-03", "12:05")
    due("p-acme", "a03", "2026-10-02", "2026-10-09", "2026-10-01")
    due("p-acme", "a03", "2026-10-09", "2026-10-16", "2026-10-08")
    due("p-acme", "a04", None, "2026-11-06", "2026-09-04", "10:30")
    due("p-acme", "a04", "2026-11-06", "2026-11-20", "2026-11-05")
    due("p-acme", "a05", None, "2026-11-13", "2026-09-04", "10:31")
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
    write("2026-12-01", "09:00", {"kind": "deleted", "task": "a13", "project": "p-acme",
                                  "from": "Doing", "to": None})
    # an R1 kind R2 does not read (blocked on): read by the reader, not used, not skipped
    write("2026-10-13", "09:10", {"kind": "blocked", "task": "a04", "project": "p-acme",
                                  "from": False, "to": True})
    status("p-acme", "on_track", "completed", "2026-12-11", "17:30")


# --- App móvil: completed before the action log began; only its legacy lines are there --------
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
        legacy(t, None, "Backlog", d)
    for t, f, to, d in (("b01", "Backlog", "Doing", "2026-06-15"),
                        ("b01", "Doing", "Done", "2026-07-03"),
                        ("b02", "Backlog", "Doing", "2026-06-29"),
                        ("b02", "Doing", "Revisión", "2026-08-07"),
                        ("b02", "Revisión", "Done", "2026-08-14"),
                        ("b03", "Backlog", "Doing", "2026-07-21"),
                        ("b03", "Doing", "Done", "2026-08-12"),
                        ("b04", "Backlog", "Doing", "2026-08-31")):
        legacy(t, f, to, d)
    legacy("b04", "Doing", "Done", "2026-09-07", "12:00")    # after the action log began


# --- Campaña Globex: cancelled on Fri 2026-11-27 ----------------------------------------------
GLOBEX = models.Project(id="p-globex", name="Campaña Globex", status="cancelled", stages=[
    stage("g1", "Estrategia", "2026-11-02", "2026-11-20", "active")])


def globex_history():
    write("2026-10-30", "10:00",
          stage_added("p-globex", "g1", "Estrategia", "2026-11-02", "2026-11-13"))
    write("2026-11-02", "09:00", stage_changed("p-globex", "g1", "state", "planned", "active"))
    write("2026-11-12", "10:00", stage_changed("p-globex", "g1", END, "2026-11-13", "2026-11-20"))
    status("p-globex", "paused", "cancelled", "2026-11-27", "16:00")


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
    write("2026-10-29", "10:00",
          stage_added("p-initech", "i1", "Descubrimiento", "2026-11-02", "2026-11-13"),
          stage_added("p-initech", "i2", "Diseño", "2026-11-16", "2026-12-11"))
    write("2026-11-16", "10:00", stage_changed("p-initech", "i2", START, "2026-11-16",
                                               "2026-11-17"))
    write("2026-12-09", "10:00", stage_changed("p-initech", "i2", END, "2026-12-11",
                                               "2026-12-23"))
    legacy("c01", None, "Backlog", "2026-11-03", "09:00")
    legacy("c01", "Backlog", "Doing", "2026-11-17")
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
    # a stored start that did not read is recorded by R1 as null (LLR-5911.6); a far day is kept
    write("2026-11-30", "10:00", stage_changed("p-hostil", "h6", START, None, "2026-12-01"),
          stage_changed("p-hostil", "h6", END, None, "9999-12-31"))
    write("2026-12-02", "10:00", stage_changed("p-hostil", "h6", END, "9999-12-31", "2026-12-03"))
    due("p-hostil", "h-t1", None, "2026-12-18", "2026-12-14", "09:05")
    due("p-hostil", "h-t1", "2026-12-18", "9999-12-31", "2026-12-15")             # out of reach
    due("p-hostil", "h-t1", "9999-12-31", "2026-12-16", "2026-12-16", "10:00")    # from far
    due("p-hostil", "h-t1", "2026-12-16", "2026-12-18", "2026-12-16", "11:00")    # a slip of 2
    legacy("h-t1", None, "Backlog", "2026-12-14", "09:00")
    legacy("h-t1", "Backlog", "Fase borrada", "2026-12-15")                      # not on board
    legacy("h-t1", "Fase borrada", "Backlog", "2026-12-16")
    # a phase move made and undone: R1 writes the undo as a `phase` kind line with `undo`
    legacy("h-t1", "Backlog", "Doing", "2026-12-17", "10:00")
    phase_undo("p-hostil", "h-t1", "Doing", "Backlog", "2026-12-17", "10:01")
    # damaged lines (no R1 write makes them): the reader skips and counts all but the two whose
    # moment is out of reach, which R2 skips and counts
    stamp = "2026-12-15T10:00:00"
    DAMAGED.extend([json.dumps(x, ensure_ascii=True) for x in [
        ["not", "an", "object"], "texto", None, 7,
        {"task": "h-t1", "from": None, "to": "Backlog"},                                 # no at
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "ayer"},
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "2026-12-15T10:00:00Z"},
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "0001-01-01T00:00:00"},    # R2
        {"task": "h-t1", "from": None, "to": "Backlog", "at": "9999-12-31T23:59:59"},    # R2
        {"task": "h-t1", "from": None, "to": 12, "at": stamp},
        {"kind": STAGE, "project": "p-hostil", "stage": 7, "field": START, "from": None,
         "to": "2026-12-01", "at": stamp},
        {"kind": STAGE, "project": "p-hostil", "stage": "h6", "field": START, "from": "mañana",
         "to": "2026-12-01", "at": stamp},
        {"kind": DATE, "task": "h-t1", "project": ["p-hostil"], "field": DUE, "from": None,
         "to": "2026-12-01", "at": stamp},
        {"kind": ["phase"], "task": "h-t1", "project": None, "from": None, "to": "Backlog",
         "at": stamp},
        {"kind": PHASE, "task": "h-t1", "project": "p-hostil", "from": "Backlog", "to": "Doing",
         "at": stamp},                                                       # no undo: refused
        {"kind": "comment", "task": "h-t1", "at": stamp},
    ]] + ['{"task": "h-t1", "from"'])


acme_history()
app_history()
globex_history()
initech_history()
hostil_history()

BOARD_MEM = models.Board([ACME, APP, GLOBEX, INITECH, HOSTIL],
                         ACME_TASKS + APP_TASKS + INITECH_TASKS + HOSTIL_TASKS,
                         HOME / "desarrollo" / "board.json",
                         settings={"calendar": {"countries": ["MX"]}}, phases=PHASES)
# the board every example compiles is the one a user's file gives: written, then loaded by the
# shipped loader (which removes control characters from titles; markup stays)
BOARD_MEM.path.parent.mkdir(parents=True, exist_ok=True)
BOARD_MEM.path.write_text(BOARD_MEM._serialized(), encoding="utf-8")
BOARD = models.Board.load(BOARD_MEM.path)


def write_history(board_path, writes, damaged=()):
    """R1's writer appends each board write in time order; the damaged lines follow."""
    path = history.history_path(board_path)
    if path.exists():
        path.unlink()
    for _stamp, recs, undo in sorted(writes, key=lambda w: w[0]):
        assert history.append_records(board_path, recs, undo=undo) == len(recs), recs
    if damaged:
        with open(path, "a", encoding="ascii", newline="\n") as f:
            f.write("".join(line + "\n" for line in damaged))
    return path


def lines_to_records(lines, folder=None):
    """A test's route: the lines written to a fresh `history.jsonl`, read by R1's reader."""
    folder = Path(folder or tempfile.mkdtemp(prefix="incr2-read-", dir=HOME))
    (folder / "history.jsonl").write_text("".join(x + "\n" for x in lines), encoding="ascii")
    return history.read(folder / "board.json", every_kind=True)


HISTORY_PATH = write_history(BOARD.path, WRITES, DAMAGED)
LINES = HISTORY_PATH.read_text(encoding="ascii").splitlines()
RECORDS, READER_SKIPPED = history.read(BOARD.path, every_kind=True)


def compile_(pid, records=None, today=TODAY, board=None, cal=CAL):
    return compile_postmortem(board if board is not None else BOARD,
                              RECORDS if records is None else records, pid, cal, today)


def timed(fn, runs=5):
    """`tests/plan_fixture.timed`'s convention (R-E4-B8-12): a warm-up, then the best of 5
    with the garbage collector paused."""
    result = fn()
    times = []
    gc.collect()
    gc.disable()
    try:
        for _ in range(runs):
            t0 = time.perf_counter()
            result = fn()
            times.append(time.perf_counter() - t0)
    finally:
        gc.enable()
    return min(times), result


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
                        "kinds": list(KINDS), "scopes": list(SCOPES), "basis": list(BASIS),
                        "sources": list(SOURCES), "planned_from": list(PLANNED_FROM),
                        "entry_kinds": list(entries.ENTRY_KINDS), "size_max": plan.SIZE_MAX,
                        "threshold_seconds": THRESHOLD_S,
                        "project_statuses": list(models.PROJECT_STATUSES),
                        "r1_kinds": list(history.KIND_KEYS)}
    out["messages"] = {"no_owner": NO_OWNER, "gap_before": GAP_BEFORE, "no_records": NO_RECORDS,
                       "what": WHAT, "no_start": NO_START,
                       "unknown_one": UNKNOWN_ONE, "unknown_many": UNKNOWN_MANY,
                       "why": {"not_done": WHY_NOT_DONE, "no_start": WHY_NO_START,
                               "no_closed": WHY_NO_CLOSED, "before": WHY_BEFORE,
                               "edge": WHY_EDGE, "long": WHY_LONG}}
    by_kind = {}
    for r in RECORDS:
        k = r["kind"] if r1_era(r) or r["kind"] != PHASE else "phase (legacy line)"
        by_kind[k] = by_kind.get(k, 0) + 1
    out["fixture"] = {
        "board": "Desarrollo", "board_key": "desarrollo", "phases": PHASES,
        "projects": [{"id": p.id, "name": p.name, "status": p.status,
                      "start_date": p.start_date, "due_date": p.due_date,
                      "stages": len(p.stages), "entries": len(p.extra.get("entries", []))}
                     for p in BOARD.projects],
        "settings": BOARD.settings,
        "board_json": json.loads(BOARD._serialized()),
        "tasks": len(BOARD.tasks),
        "history_jsonl": LINES,
        "lines": len(LINES), "written_by_r1": len(LINES) - len(DAMAGED), "damaged": len(DAMAGED),
        "reader": {"records": len(RECORDS), "skipped": READER_SKIPPED,
                   "records_by_kind": dict(sorted(by_kind.items()))},
        "entries": {p.id: p.extra.get("entries", []) for p in BOARD.projects},
        "stages": {p.id: p.stages for p in BOARD.projects},
        "tasks_list": [{"id": t.id, "title": t.title, "project": t.project_id, "phase": t.phase,
                        "created": t.created, "due_date": t.due_date} for t in BOARD.tasks],
    }
    # the fixture as a test rebuilds it: board_json written and loaded, history_jsonl written and
    # read by R1's reader, compiled the same
    folder = Path(tempfile.mkdtemp(prefix="incr2-board-", dir=HOME))
    (folder / "board.json").write_text(json.dumps(out["fixture"]["board_json"]), encoding="utf-8")
    loaded = models.Board.load(folder / "board.json")
    records, skipped = lines_to_records(LINES, folder)
    out["fixture"]["round_trip_equal"] = skipped == READER_SKIPPED and all(
        plain(compile_postmortem(loaded, records, p.id, CAL, TODAY)) == plain(compile_(p.id))
        for p in BOARD.projects)
    assert out["fixture"]["round_trip_equal"]
    # the route (R-E3-B9-11): lines R1 wrote -> history.read(every_kind=True) -> compile
    out["route"] = {"app_stages_notes": list(compile_postmortem(loaded, records, "p-app", CAL,
                                                                TODAY).stages.notes),
                    "app_slips_notes": list(compile_postmortem(loaded, records, "p-app", CAL,
                                                               TODAY).slips.notes),
                    "legacy_line_as_read": next(r for r in records if r["kind"] == PHASE
                                                and r["task"] == "b04" and r["from"] == "Doing"),
                    "phase_undo_as_read": next(r for r in records if r["kind"] == PHASE
                                               and r.get("undo")),
                    "project_date_as_read": next(r for r in records
                                                 if r["kind"] == PROJECT_DATE),
                    "status_as_read": next(r for r in records if r["kind"] == STATUS)}
    # a title held in memory with a control character comes back as held (the loader would
    # have removed it)
    mem = compile_postmortem(BOARD_MEM, RECORDS, "p-hostil", CAL, TODAY)
    out["texts"] = {"in_memory_title": mem.unforeseen.rows[0].title,
                    "loaded_title": compile_("p-hostil").unforeseen.rows[0].title}
    # the compilations
    for key, pid in (("acme", "p-acme"), ("app", "p-app"), ("globex", "p-globex"),
                     ("initech", "p-initech"), ("hostil", "p-hostil")):
        out[key] = plain(compile_(pid))
    out["empty_history"] = plain(compile_postmortem(BOARD, [], "p-acme", CAL, TODAY))
    out["unknown_project"] = {
        "p-nada": compile_("p-nada"), "list_id": compile_(["p-acme"]),
        "none_id": compile_(None), "board_none": compile_postmortem(None, RECORDS, "p-acme", CAL,
                                                                    TODAY),
        "board_no_projects": compile_postmortem(SimpleNamespace(), RECORDS, "p-acme", CAL,
                                                TODAY)}
    # the end day: Portal Acme had it recorded; if it had not (status record removed), its last
    # activity; an open project, today
    no_status = [r for r in RECORDS if not (r["kind"] == STATUS and r["project"] == "p-acme")]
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
                                       [plain(r) for r in pr.roadblocks.rows if r.resolved is None],
                                       pr.summary.actual_days]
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
                "unforeseen": plain(pm.unforeseen), "summary": plain(pm.summary)}
    late = stage("g9", "Tarde", "2026-12-01", "2026-12-04", "planned")   # R-E4-B9-13
    out["project_start"] = {
        "initech": start_of(INITECH, INITECH_TASKS, RECORDS),
        "initech_start_date": INITECH.start_date,
        "initech_no_stages": start_of(variant(INITECH, stages=[]), INITECH_TASKS, RECORDS),
        "no_start": start_of(variant(INITECH, stages=[], start_date=None), INITECH_TASKS, RECORDS),
        "after_end": start_of(variant(GLOBEX, stages=[late]), (), RECORDS),
        "after_end_stage": late,
    }

    # order: the compilation reads the records by their moment, not by their place in the file
    rev_lines = list(reversed(LINES))
    rev, _sk = lines_to_records(rev_lines)
    out["order"] = {"reversed_equal": plain(compile_("p-acme", records=rev)) == out["acme"]}
    M["file_order"] = True
    fo = plain(compile_("p-acme", records=rev))
    M.clear()
    out["order"]["file_order_mutant"] = {
        "phases": [[r["phase"], r["count"], r["median"], r["max"], r["open"]]
                   for r in fo["phases"]["rows"]],
        "slip_rows": [[r["scope"], r["ref_id"], r["slips"], r["days"]]
                      for r in fo["slips"]["rows"]]}

    # skipped: each damaged line, an out-of-reach moment and a kind R2 does not read, alone,
    # written to a file and read by R1's reader
    cases = []
    ignored = [line for line in LINES[:len(LINES) - len(DAMAGED)]
               if json.loads(line).get("kind") in ("blocked", "deleted")]
    for line in ignored + DAMAGED:
        recs, rs = lines_to_records([line])
        pm = compile_postmortem(BOARD, recs, "p-hostil", CAL, TODAY)
        cases.append({"line": line, "reader_skipped": rs, "records_read": len(recs),
                      "skipped": pm.skipped_records})
    out["skipped"] = {"cases": cases, "total": out["hostil"]["skipped_records"],
                      "reader_total": READER_SKIPPED}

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
    # R-E3-B9-12: the public `plan.stage_days` (mirrored here) equals the shipped
    # `finished_stages` on every fixture stage
    sd_rows, sd_bad = [], 0
    for p in BOARD.projects:
        for st in models.project_stages(p):
            a, b = plan.stage_days(st, CAL), ladder_days(p, st, CAL)
            sd_bad += a != b
            sd_rows.append({"project": p.name, "stage": st.name, "stage_days": a,
                            "finished_stages": b})
    out["stage_days"] = {"rows": sd_rows, "stages": len(sd_rows), "mismatches": sd_bad}
    assert sd_bad == 0, sd_rows

    # the working-day index equals the shipped count on every pair tried
    rnd = random.Random(5930)
    days0 = Days(TODAY)
    days_ = sorted({d for p in BOARD.projects for s in p.stages for k in ("start", "end", "closed")
                    if (d := days0(s.get(k)))})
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
           or wd.through(a, b) != dates.workdays_between(a - ONE, b, CAL)
           or wd.signed(b, a) != -dates.workdays_between(a, b, CAL)]
    out["workdays_check"] = {"pairs": len(pairs), "mismatches": len(bad), "first_bad": bad[:3],
                             "window": [lo.isoformat(), hi.isoformat()],
                             "examples": {"between_2026-10-13_2026-10-26":
                                          wd.between(date(2026, 10, 13), date(2026, 10, 26)),
                                          "through_2026-09-07_2026-09-18":
                                          wd.through(date(2026, 9, 7), date(2026, 9, 18)),
                                          "between_2026-12-11_2026-12-14":
                                          wd.between(date(2026, 12, 11), date(2026, 12, 14)),
                                          "signed_2026-11-09_2026-11-23":
                                          wd.signed(date(2026, 11, 9), date(2026, 11, 23)),
                                          "signed_2026-11-23_2026-11-09":
                                          wd.signed(date(2026, 11, 23), date(2026, 11, 9))}}
    assert not bad, bad[:3]

    # R-OWN-9-2 (E3-R2-9): the tray's working-day count (R0b's `views.silent_wd`, the seat the
    # tray uses) equals the compilation's last silence for the open roadblock of an open project
    from taskboard import views
    initech = BOARD.project_by_id("p-initech")
    tray = []
    for rb_ in entries.open_roadblocks(initech, TODAY):
        row = next(r for r in out["initech"]["roadblocks"]["rows"]
                   if r["entry_id"] == rb_.entry.id)
        tray.append({"entry": rb_.entry.id, "next": rb_.next,
                     "tray_wd": views.silent_wd(rb_.next, TODAY, CAL),
                     "last_span_days": row["silent"][-1]["days"] if row["silent"] else 0,
                     "days_silent": row["days_silent"]})
    out["tray_check"] = {"initech": tray,
                         "equal": all(t["tray_wd"] == t["last_span_days"] for t in tray)}
    assert out["tray_check"]["equal"], tray

    # R-E3-B9-19 (E3-R3-2): each stage's size end; for a stage over its size, the working days
    # after its size end through its closed day are its delta (R3's `┅` boundary and R2's chip
    # agree); the window's last working day is a size end, the day after it is not
    over = []
    for key in ("acme", "app", "globex", "initech", "hostil"):
        for r in out[key]["stages"]["rows"]:
            if r["delta"] is not None and r["delta"] > 0:
                over.append([key, r["stage_id"], r["size_end"], r["closed"],
                             dates.workdays_between(date.fromisoformat(r["size_end"]),
                                                    date.fromisoformat(r["closed"]), CAL),
                             r["delta"]])
    assert over and all(o[4] == o[5] for o in over), over
    last = dates.last_workday_on_or_before(TODAY + timedelta(days=REACH), CAL)
    out["size_end"] = {
        "rows": {key: [[r["stage_id"], r["start"], r["planned_days"], r["size_end"]]
                       for r in out[key]["stages"]["rows"]]
                 for key in ("acme", "app", "globex", "initech", "hostil")},
        "over_size": over,
        "window_last_workday": [last.isoformat(), 1,
                                plain(size_end_ref(last, 1, CAL, TODAY))],
        "past_window": [last.isoformat(), 2, plain(size_end_ref(last, 2, CAL, TODAY))]}
    assert out["size_end"]["window_last_workday"][2] == last.isoformat()
    assert out["size_end"]["past_window"][2] is None
    out["shipped"] = {"acme_open_at_close": {
        "tray_wd_today": [views.silent_wd(r.next, TODAY, CAL) for r in
                          entries.open_roadblocks(BOARD.project_by_id("p-acme"), TODAY)
                          if r.silent_days is not None],
        "compilation_to_end_day": [r["days_silent"] for r in out["acme"]["roadblocks"]["rows"]
                                   if r["resolved"] is None]}}

    # purity: the inputs are left as they were
    before = (json.dumps(RECORDS, ensure_ascii=False, default=str), BOARD._serialized())
    compile_("p-acme")
    after = (json.dumps(RECORDS, ensure_ascii=False, default=str), BOARD._serialized())
    out["purity"] = {"inputs_unchanged": before == after}

    # mutants: each negative control's observable result
    mut = {}
    for flag in ("actual_to_end", "last_set", "calendar_days", "silent_last_only",
                 "silent_day_before", "open_inclusive", "sunday_weeks", "on_start_day",
                 "any_move", "zero_slips", "lead_inclusive", "float_median", "end_today",
                 "by_current_project", "unknown_kind_skipped", "planned_exclusive",
                 "owner_alpha", "sparse_weeks", "undo_ignored", "phase_undo_ignored",
                 "start_slips", "chain_keeps_undone", "p90_floor_index", "lead_from_birth",
                 "shift_through", "reassign_by_from", "slips_first", "size_end_elapsed"):
        M.clear()
        M[flag] = True
        mut[flag] = plain(compile_("p-acme"))
    for flag, pid in (("why_long_first", "p-hostil"), ("resolved_ignored_when_early",
                                                     "p-hostil"), ("start_date_first",
                                                                   "p-initech"),
                      ("no_reach", "p-hostil"), ("so_far_today", "p-globex"),
                      ("since_any_kind", "p-app"), ("moment_no_reach", "p-hostil")):
        M.clear()
        M[flag] = True
        try:
            mut[f"{flag}@{pid}"] = plain(compile_(pid))
        except Exception as exc:                          # the mutant raises: its NC
            mut[f"{flag}@{pid}"] = {"raises": type(exc).__name__}
    M.clear()
    acme = out["acme"]

    def diff(flag, path, base=acme):
        x, y = base, mut[flag]
        for k in path:
            x, y = x[k], y[k]
        return {"shipped_rule": x, "mutant": y}

    def phase_rows(pm):
        return [[r["phase"], r["count"], r["median"], r["p90"], r["max"], r["open"]]
                for r in pm["phases"]["rows"]]

    def slip_rows(pm):
        return [[r["scope"], r["ref_id"], r["slips"], r["days"]] for r in pm["slips"]["rows"]]
    out["mutants"] = {
        "actual_to_end": diff("actual_to_end", ["stages", "rows", 0, "actual_days"]),
        "last_set": diff("last_set", ["stages", "rows", 2, "planned_end"]),
        "last_set_summary": diff("last_set", ["summary", "planned_end"]),
        "calendar_days": diff("calendar_days", ["roadblocks", "rows", 0, "days_open"]),
        "silent_last_only": diff("silent_last_only", ["roadblocks", "rows", 0, "days_silent"]),
        "silent_day_before": {"shipped_rule": [r["days_silent"] for r in
                                               acme["roadblocks"]["rows"]],
                              "mutant": [r["days_silent"] for r in
                                         mut["silent_day_before"]["roadblocks"]["rows"]]},
        "open_inclusive": diff("open_inclusive", ["roadblocks", "rows", 0, "days_open"]),
        "sunday_weeks": diff("sunday_weeks", ["entries", "weeks"]),
        "on_start_day": diff("on_start_day", ["unforeseen", "rows"]),
        "any_move": {"shipped_rule": slip_rows(acme), "mutant": slip_rows(mut["any_move"])},
        "zero_slips": {"shipped_rule": slip_rows(acme), "mutant": slip_rows(mut["zero_slips"])},
        "lead_inclusive": {"shipped_rule": phase_rows(acme),
                           "mutant": phase_rows(mut["lead_inclusive"])},
        "float_median": {"shipped_rule": phase_rows(acme),
                         "mutant": phase_rows(mut["float_median"])},
        "end_today": diff("end_today", ["roadblocks", "rows", 3, "days_open"]),
        "end_today_summary": diff("end_today", ["summary", "actual_days"]),
        "by_current_project": {"shipped_rule": phase_rows(acme)[0],
                               "mutant": phase_rows(mut["by_current_project"])[0]},
        "unknown_kind_skipped": diff("unknown_kind_skipped", ["skipped_records"]),
        "planned_exclusive": diff("planned_exclusive", ["stages", "rows", 0, "planned_days"]),
        "owner_alpha": {"shipped_rule": [o["label"] for o in acme["roadblocks"]["owners"]],
                        "mutant": [o["label"] for o in
                                   mut["owner_alpha"]["roadblocks"]["owners"]]},
        "undo_ignored": {"shipped_rule": slip_rows(acme), "mutant": slip_rows(mut["undo_ignored"])},
        "phase_undo_ignored": {"shipped_rule": phase_rows(acme),
                               "mutant": phase_rows(mut["phase_undo_ignored"])},
        "start_slips": {"shipped_rule": slip_rows(acme), "mutant": slip_rows(mut["start_slips"])},
        "chain_keeps_undone": {
            "shipped_rule": next(r["values"] for r in acme["slips"]["rows"]
                                 if r["ref_id"] == "a07"),
            "mutant": next(r["values"] for r in mut["chain_keeps_undone"]["slips"]["rows"]
                           if r["ref_id"] == "a07")},
        "p90_floor_index": {"shipped_rule": phase_rows(acme),
                            "mutant": phase_rows(mut["p90_floor_index"])},
        "lead_from_birth": diff("lead_from_birth", ["phases", "lead"]),
        "shift_through": {"shipped_rule": [r["start_shift"] for r in acme["stages"]["rows"]],
                          "mutant": [r["start_shift"] for r in
                                     mut["shift_through"]["stages"]["rows"]]},
        "sparse_weeks": {"shipped_rule": len(acme["entries"]["weeks"]),
                         "mutant": len(mut["sparse_weeks"]["entries"]["weeks"])},
        "since_any_kind": {"shipped_rule": [out["app"]["stages"]["since"],
                                            out["app"]["stages"]["notes"]],
                           "mutant": [mut["since_any_kind@p-app"]["stages"]["since"],
                                      mut["since_any_kind@p-app"]["stages"]["notes"]]},
        "why_long_first": {"shipped_rule": out["hostil"]["stages"]["rows"][1]["why"],
                           "mutant": mut["why_long_first@p-hostil"]["stages"]["rows"][1]["why"]},
        "resolved_ignored_when_early": {
            "shipped_rule": out["hostil"]["roadblocks"]["rows"][0]["days_open"],
            "mutant": mut["resolved_ignored_when_early@p-hostil"]["roadblocks"]["rows"][0]
            ["days_open"]},
        "start_date_first": {"shipped_rule": out["initech"]["start"],
                             "mutant": mut["start_date_first@p-initech"]["start"]},
        "so_far_today": {"shipped_rule": out["globex"]["stages"]["rows"][0]["so_far"],
                         "mutant": mut["so_far_today@p-globex"]["stages"]["rows"][0]["so_far"]},
        "no_reach": {"shipped_rule": "no exception", "mutant": mut["no_reach@p-hostil"]},
        "moment_no_reach": {"shipped_rule": out["hostil"]["skipped_records"],
                            "mutant": mut["moment_no_reach@p-hostil"]},
        "reassign_by_from": {"shipped_rule": acme["unforeseen"]["rows"][0],
                             "mutant": mut["reassign_by_from"]["unforeseen"]["rows"][0]},
        "slips_first": {"shipped_rule": slip_rows(acme)[:3],
                        "mutant": slip_rows(mut["slips_first"])[:3]},
        "size_end_elapsed": {"shipped_rule": [r["size_end"] for r in acme["stages"]["rows"]],
                             "mutant": [r["size_end"] for r in
                                        mut["size_end_elapsed"]["stages"]["rows"]]},
    }
    # every negative control differs from the rule it breaks
    for k, v in out["mutants"].items():
        if k not in ("no_reach", "moment_no_reach"):
            assert v["shipped_rule"] != v["mutant"], (k, v)

    # performance: 2,000 tasks and 50,000 records in one project, 32 stages, 1,000 entries
    out["performance"] = performance()
    return out


def performance():
    rnd = random.Random(5942)
    tasks, writes = [], []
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
    records = []
    for k in range(2000):
        tid = f"t{k:04d}"
        born = first + timedelta(days=rnd.randrange(span - 60))
        tasks.append(models.Task(id=tid, title=f"Tarea {k}", project_id="p-perf",
                                 phase="Done", created=f"{born.isoformat()}T09:00:00",
                                 due_date=(born + timedelta(days=30)).isoformat()))
        d = born
        records.append({"task": tid, "from": None, "to": "Backlog",
                        "at": f"{d.isoformat()}T09:00:00"})
        ph = "Backlog"
        for j in range(12):
            d += timedelta(days=rnd.randrange(1, 4))
            nxt = PHASES[(PHASES.index(ph) + 1) % len(PHASES)]
            records.append({"task": tid, "from": ph, "to": nxt,
                            "at": f"{d.isoformat()}T10:{j:02d}:00"})
            ph = nxt
        dd = born + timedelta(days=30)
        for j in range(10):
            nd = dd + timedelta(days=rnd.randrange(-3, 8))
            records.append({"kind": DATE, "task": tid, "project": "p-perf", "field": DUE,
                            "from": dd.isoformat(), "to": nd.isoformat(),
                            "at": f"{(born + timedelta(days=j)).isoformat()}T11:00:00"})
            dd = nd
        records.append({"kind": REASSIGN, "task": tid, "project": "p-perf", "from": "p-otro",
                        "to": "p-perf",
                        "at": f"{(born + timedelta(days=1)).isoformat()}T12:00:00"})
        records.append({"kind": "blocked", "task": tid, "project": "p-perf", "from": False,
                        "to": True, "at": f"{(born + timedelta(days=2)).isoformat()}T12:00:00"})
    assert len(records) == 50_000, len(records)
    board = models.Board([proj], tasks, HOME / "carga" / "board.json",
                         settings={"calendar": {"countries": ["MX"]}}, phases=PHASES)
    board.path.parent.mkdir(parents=True, exist_ok=True)
    path = history.history_path(board.path)
    assert history.append_records(board.path, records) == len(records)
    size = path.stat().st_size
    recs, sk = history.read(board.path, every_kind=True)
    assert sk == 0 and len(recs) == len(records), (sk, len(recs))
    best, pm = timed(lambda: compile_postmortem(board, recs, "p-perf", CAL, TODAY))
    # the wide case: 1,000 entries at both ends of the reach window (2,000+ ISO weeks)
    wide = models.Project(id="p-wide", name="Ancho", status="completed")
    lo = TODAY - timedelta(days=REACH)
    wide.extra["entries"] = [entry(f"w{k:04d}", None, "note",
                                   (lo + timedelta(days=k * 14)).isoformat(), f"N {k}")
                             for k in range(1000)]
    wboard = models.Board([wide], [], board.path, phases=PHASES)
    wbest, wpm = timed(lambda: compile_postmortem(wboard, recs, "p-wide", CAL, TODAY))
    # E3-R2-11: the cost is linear in the records; at the load's 109 bytes a line R1's 32 MiB
    # cap holds about 300,000; 200,000 records of another project added in the reader's shape
    other = []
    for n in range(4):
        for r in recs:
            x = dict(r)
            if "task" in x and x["task"] is not None:
                x["task"] = f"o{n}{x['task']}"
            if x["kind"] not in (PHASE,) and x.get("project") is not None:
                x["project"] = "p-otra"
            if x["kind"] == REASSIGN:
                x["to"] = "p-otra"
            other.append(x)
    big = recs + other
    bbest, _bpm = timed(lambda: compile_postmortem(board, big, "p-perf", CAL, TODAY), runs=3)
    print(f"reference timings (not stored; warm-up + best of 5, GC paused): load {best:.3f} s; "
          f"wide {wbest:.3f} s; {len(big):,} records {bbest:.3f} s (best of 3); "
          f"load file {size:,} bytes")
    return {
        "load": {"tasks": len(tasks), "records": len(records), "stages": len(stages_),
                 "entries": len(es), "threshold_seconds": THRESHOLD_S, "file_bytes": size,
                 "reader_skipped": sk,
                 "records_by_kind": {k: sum(1 for r in recs if r["kind"] == k)
                                     for k in (*KINDS, "blocked")}},
        "load_result": {"stage_rows": len(pm.stages.rows),
                        "roadblocks": len(pm.roadblocks.rows),
                        "owners": [o.label for o in pm.roadblocks.owners],
                        "weeks": len(pm.entries.weeks), "entries_total": sum(pm.entries.totals),
                        "unforeseen": len(pm.unforeseen.rows),
                        "slip_rows": len(pm.slips.rows), "slips": pm.slips.slips,
                        "slip_days": pm.slips.days,
                        "phases": [plain(r) for r in pm.phases.rows],
                        "lead": plain(pm.phases.lead),
                        "skipped_records": pm.skipped_records, "end": pm.end.isoformat(),
                        "end_basis": pm.end_basis},
        "recipe": "random.Random(5942); 2,000 tasks born 2025-01-06 + randrange(span - 60) days, "
                  "each: 1 birth and 12 phase moves 1-3 days apart cycling the board's phases "
                  "(legacy lines), 10 due changes (randrange(-3, 8) days each), 1 `project` "
                  "record moving it from p-otro the day after its birth, 1 `blocked` record "
                  "(2,000 x 25 = 50,000 records); 32 done stages 21 days apart; 1,000 entries (roadblock, note, task, followup, resolved in turn; owners ana, "
                  "jorge, maria, none in turn); written by `history.append_records`, read by "
                  "`history.read(every_kind=True)`; compute_examples.py `performance()` is the "
                  "reference",
        "wide": {"entries": 1000, "first": lo.isoformat(),
                 "last": (lo + timedelta(days=999 * 14)).isoformat(),
                 "threshold_seconds": THRESHOLD_S},
        "wide_result": {"weeks": len(wpm.entries.weeks), "totals": list(wpm.entries.totals),
                        "first_week": wpm.entries.weeks[0].week,
                        "last_week": wpm.entries.weeks[-1].week},
        "cap_size": {"records": len(big)},
    }


if __name__ == "__main__":
    result = main()
    path = Path(__file__).with_name("examples.json")
    path.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=plain) + "\n",
                    encoding="utf-8")
    print(f"wrote {path}")
