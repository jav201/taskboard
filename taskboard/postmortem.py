"""The postmortem engine: a closed or open project's plan against what happened (batch 9, R2).

Pure. `compile_postmortem(board, records, project_id, cal, today)` reads a board, the
every-kind records R1's reader returns (`history.read(path, every_kind=True)`), a calendar and
a given `today`, and returns a frozen `Postmortem` (or None for an unknown project). It reads no
file, no clock, no environment and no app; days are `datetime.date`, counts are `int` in
working days of the board's calendar. The rules are in `incR2/01-requirements.md`.
"""
from __future__ import annotations

import bisect
import dataclasses
from datetime import date, datetime, timedelta

from . import dates, entries, models, plan

ONE = timedelta(days=1)

CLOSED_STATUSES = ("completed", "cancelled")
REACH = dates.LIMIT_DAYS
PHASE, DATE, REASSIGN, PROJECT_DATE, STAGE_ADDED, STAGE, STATUS = (
    "phase", "date", "project", "project_date", "stage_added", "stage_changed", "status")
KINDS = (PHASE, DATE, REASSIGN, PROJECT_DATE, STAGE_ADDED, STAGE, STATUS)
KINDS_SET = frozenset(KINDS)
DUE, END, START = "due", "end", "start"
LOG = "log"
SCOPES = ("project", "stage", "task")
WHAT = {STAGE: "stage changes", DATE: "date changes", PHASE: "phase moves"}
NO_OWNER = "no owner"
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



# --- the working day (an index over the reach window, equal to dates.workdays_between) -------
class _Workdays:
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
        return self.cum[b.toordinal() - self.lo + 1] - self.cum[a.toordinal() - self.lo + 1]

    def through(self, a, b):
        """Working days from a through b, both included; 0 when b is before a."""
        if b < a:
            return 0
        return self.cum[b.toordinal() - self.lo + 1] - self.cum[a.toordinal() - self.lo]

    def signed(self, a, b):
        """Working days from a to b, negative when b is before a."""
        return self.between(a, b) if b >= a else -self.between(b, a)

    def size_end(self, a, n):
        """The earliest day d not before a with through(a, d) == n: the working day a size of
        n working days counted from a ends on (R-E3-B9-19); None past the window."""
        i = a.toordinal() - self.lo
        j = bisect.bisect_left(self.cum, self.cum[i] + n, i + 1)
        return date.fromordinal(self.lo + j - 1) if j < len(self.cum) else None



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
            if d is not None and not in_reach(d, self.today):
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
        if o < lo or o > hi:
            skipped += 1                       # a moment out of reach: never counted
            continue
        kind = r["kind"]
        if r1_era(r):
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
            continue                           # a kind R2 does not read: not used, not skipped
        if kind == REASSIGN:
            moves.setdefault(r["task"], []).append((m, i, r["from"], r["to"]))
            if r["to"] == pid:
                own[kind].append((m, i, kind, r))
            continue
        if kind in (PHASE, DATE):
            p = r["project"]
            if p is None:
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
    if not closed:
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
                            (r["from"], r["to"])))
    changes.sort(key=_order)
    for (_m, _i, stage_id, fld, values) in changes:
        sid = models.normalise_stage_id(stage_id)
        key = (sid, fld)
        if sid is None or key in first:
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
        count = wd.through
        pdays = max(1, count(ps, pe)) if ps is not None and pe is not None and pe >= ps \
            else None
        actual = plan.stage_days(s, cal)
        begun, closed = days(s.start), days(s.closed)
        shift = None
        if s.state != "planned" and ps is not None and begun is not None:
            shift = wd.signed(ps, begun)
        so_far = None
        upto = end
        if s.state == "active" and begun is not None and begun <= upto:
            so_far = wd.through(begun, upto)
        rows.append(StageRow(s.id, s.name, s.state, ps, pe, pdays, source, begun, closed, shift,
                             actual, so_far,
                             actual - pdays if actual is not None and pdays is not None else None,
                             "" if actual is not None else why_not(s),
                             wd.size_end(begun, pdays) if begun is not None and pdays is not None
                             else None))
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
            if due is not None and a < due < stop:
                n = wd.between(due, stop)
                if n > 0:
                    silent += n
                    spans.append(SilentSpan(due + ONE, stop, n))
        days_open = wd.between(opened, life)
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
                   for k, g in sorted(groups.items(), key=lambda kv: (-kv[1][0], -kv[1][2], kv[1][4])))
    return Roadblocks(tuple(rows), owners, ())


# --- entries by kind per ISO week (HLR-5936) ----------------------------------------------------
def entry_weeks(es, days):
    kinds = entries.ENTRY_KINDS
    counts = {}
    for e in es:
        d = days(e.at)
        if d is None:
            continue
        mon = d - timedelta(days=d.weekday())
        counts.setdefault(mon, [0] * len(kinds))[kinds.index(e.kind)] += 1
    weeks = []
    if counts:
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
        if added > start:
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
            if r.get("undo") is True:
                for c in reversed(changes):
                    if c[3] and c[0] == t and c[1] == f:
                        c[3] = False
                        break
                continue
            n = None
            if f is not None and t is not None and t > f:
                k = wd.between(min(f, t), max(f, t))
                if k > 0:
                    n = k
            changes.append([f, t, n, True])
        alive = [c for c in changes if c[3]]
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
        rows.append(((-d, -n)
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
    return xs[(9 * k + 9) // 10 - 1]


def phase_section(board, own, wd, since, start):
    seqs = {}
    for (m, _i, _k, r) in own[PHASE]:
        seq = seqs.setdefault(r["task"], [])
        if r.get("undo") is True:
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
                closed[ph].append(wd.between(d, nxt))
            else:
                open_n[ph] += 1
        began = None
        for d, ph in moves:
            if began is None and ph in middle:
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
def compile_postmortem(board, records, project_id, cal, today):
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
    wd = _Workdays(cal, today)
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

