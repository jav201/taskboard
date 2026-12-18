"""Compute the Plan engine examples quoted in incP1/01-requirements.md (US-5804..US-5807).

Mirrors the rules this increment requires (the shipped tree has no `taskboard/plan.py` and its
stage loader drops a stored `solo` key):

* `read_plan(text, today)`: the line grammar — stage lines with an optional size word (`3`,
  `3d`, `2w`) or the estimate mark `~` (R-OWN-8-1), the leading marks `!` (solo) and `|`
  (alongside), `- task` lines, the `by <day>` deadline read through the shipped
  `dates.read_date_word`, blank lines; every refusal as a `(line_no, message)` problem, the
  stage notices taken from the shipped project form (`modals.STAGE_NO_NAME`,
  `modals.STAGE_NAME_TOO_LONG`, `modals.STAGES_TOO_MANY`) and the deadline refusal built by the
  shipped `dates.refusal_notice`;
* the line helpers `with_size(line, days | None)` and `with_solo(line, on)` (I-P1-7,
  R-E3-B8-5), over the same anatomy of a stage line `read_plan` uses;
* the words of a name and the sizing ladder (typed, similar, board, default) with the median
  rule, over the finished stages of the round's three boards (their real working days, start
  through the closed day, on each board's calendar; each record keyed by its board and carrying
  its words, computed once: the index R-E3-B8-6 builds when the Plan opens);
* `busy_solo`, `schedule` (sequence, alongside, solo slots, the deadline laid back or planned
  from today with `short` and the day it should have started, both searches a bisection over at
  most 520 working days, R-E3-B8-6) and `plan_records` (stored stage dicts, I-P1-6);
* hostile stored dates (R-E3-B8-7): a stage with a day at the edge of the date range is not
  learned from, and a solo stage with a day more than 20 years from TODAY holds no slot;
* `Stage.solo`: the stored shape, the hostile values, the project form's save keeping it.

TODAY is the frozen Friday 2026-12-18. Run from the worktree root with the project interpreter:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-18-batch-01/incP1/examples/compute_examples.py`
HOME is forced to a throwaway folder before any `taskboard` import; the clipboard is never
touched; nothing under `taskboard/` or `tests/` is edited; the only file written is
`examples.json` beside this script.
"""
import dataclasses
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

os.environ["HOME"] = tempfile.mkdtemp(prefix="incp1-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import dates, modals, models, suggest  # noqa: E402

assert Path(models.__file__).resolve().is_relative_to(ROOT), models.__file__

TODAY = date(2026, 12, 18)                               # a Friday
assert TODAY.weekday() == 4, "TODAY must be a Friday"
ONE = timedelta(days=1)

# --- the constants this increment proposes ------------------------------------
STAGES_MAX = models.STAGES_MAX                 # 32, shipped
STAGE_NAME_MAX = models.STAGE_NAME_MAX         # 80, shipped
SIZE_MAX = 260                                 # working days: 52 weeks of 5
WEEK_DAYS = 5                                  # `2w` = 10
DEFAULT_DAYS = 3
TASKS_MAX = 200
TASK_TITLE_MAX = 200
SCAN_BACK = 520                                # working days each search covers (R-E3-B8-6)
WORD_MIN = 2
ESTIMATE = "~"                                 # the trailing estimate mark (R-OWN-8-1)
LIMIT_DAYS = dates.LIMIT_DAYS                  # 7,320 days: a solo slot's reach (R-E3-B8-7)
EDGE_DAYS = (date.min, date.max)               # the edge of the date range (LLR-5729.4)
PLAN_STOP = ("al", "con", "lo", "sin", "unas", "unos")     # added to the shipped suggest.STOP
STOP_WORDS = tuple(sorted(set(suggest.STOP) | set(PLAN_STOP)))

NO_NAME = modals.STAGE_NO_NAME
NAME_LONG = modals.STAGE_NAME_TOO_LONG
STAGES_MANY = modals.STAGES_TOO_MANY
KEEP_NUMBER = "to keep a number in the name, end the line with ~ or a size."
NOT_SIZE = f"Not a size — use 3, 3d or 2w; {KEEP_NUMBER}"
SIZE_RANGE = f"A size takes 1 to {SIZE_MAX} working days; {KEEP_NUMBER}"
BAR_FIRST = '"|" runs alongside the stage above, and there is none.'
TASK_FIRST = "A task needs a stage above it."
TASK_LONG = f"A task title takes at most {TASK_TITLE_MAX} characters."
TASKS_MANY = f"Too many tasks — a plan adds at most {TASKS_MAX}."
DEADLINE_TWICE = "The deadline is already set on line {line}."

SIZE_RE = re.compile(r"([0-9]{1,4})([dDwW]?)")
SIZE_LIKE_RE = re.compile(r"[+\-~]?[0-9]")     # a size attempt: `~5` too (E3-P1-1)
ID_RE = re.compile(r"^[0-9a-f]{8}$")


def iso(d):
    return d.isoformat() if d is not None else None


# --- the calendar (the round's boards: weekend {5, 6}, Mexico's national holidays) ----
def board_cal(codes=("MX",)):
    """`models.board_calendar` without its clock read: the same cached holiday rule."""
    return dates.Calendar(holidays=models._board_holidays(tuple(codes), (), (), TODAY.year))


CAL = board_cal()


def on_or_after(d, cal):
    return dates.first_workday_after(d - ONE, cal)


def wd_inclusive(a, b, cal):
    """Working days from a through b, both included (0 when b < a)."""
    return dates.workdays_between(a - ONE, b, cal) if b >= a else 0


# --- Stage.solo (models.py, mirrored) ------------------------------------------
def normalise_stage_entry_solo(entry):
    """The shipped entry rule, plus `solo: true` appended after `closed` only when the stored
    value is the JSON `true`."""
    rec = models.normalise_stage_entry(entry)
    if rec is None:
        return None
    if entry.get("solo") is True:
        rec["solo"] = True
    return rec


def normalise_stages_solo(value):
    if not isinstance(value, list):
        return ()
    out, seen = [], set()
    for entry in value:
        rec = normalise_stage_entry_solo(entry)
        if rec is None or rec["id"] in seen:
            continue
        seen.add(rec["id"])
        out.append(rec)
        if len(out) >= STAGES_MAX:
            break
    return tuple(out)


@dataclasses.dataclass(frozen=True)
class StageP1:
    id: str
    name: str
    start: str | None = None
    end: str | None = None
    state: str = "planned"
    closed: str | None = None
    solo: bool = False


def project_stages_solo(project):
    return tuple(StageP1(**s) for s in normalise_stages_solo(getattr(project, "stages", None)))


def apply_project_stages_solo(stored, payload):
    """The form's save: a payload stage without a `solo` key keeps the stored stage's solo by
    id (False for a new id); a payload `solo` key is read by the solo rule."""
    kept = {s["id"]: s.get("solo") is True for s in normalise_stages_solo(stored)}
    merged = []
    for d in payload:
        d = dict(d)
        if "solo" not in d:
            d["solo"] = kept.get(models.normalise_stage_id(d.get("id")), False)
        merged.append(d)
    return list(normalise_stages_solo(merged))


# --- plan.py (mirrored) ---------------------------------------------------------
@dataclasses.dataclass(frozen=True)
class Step:
    name: str
    line_no: int
    size: int | None
    solo: bool
    alongside: bool
    tasks: tuple
    task_lines: tuple


def _kind(body):
    """A cleaned, trimmed line's kind: blank, task, deadline or stage."""
    if not body:
        return "blank"
    if body.startswith("-"):
        return "task"
    if body.split()[0].casefold() == "by":
        return "deadline"
    return "stage"


def _stage_parts(c):
    """The one anatomy of a cleaned stage line (read_plan and the line helpers share it): its
    indentation, the end of its marks (the leading run of `!`, `|` and whitespace), solo,
    alongside, every word after the marks (`tokens`), and the size slot — the last word when it
    is a size word or exactly `~` — with `words` the tokens less the slot."""
    n, i = len(c), 0
    while i < n and c[i].isspace():
        i += 1
    j, solo, alongside = i, False, False
    while j < n and (c[j] in "!|" or c[j].isspace()):
        solo = solo or c[j] == "!"
        alongside = alongside or c[j] == "|"
        j += 1
    tokens = c[j:].split()
    slot = None
    if tokens and (tokens[-1] == ESTIMATE or SIZE_RE.fullmatch(tokens[-1])):
        slot = tokens[-1]
    return SimpleNamespace(indent=c[:i], marks_end=j, solo=solo, alongside=alongside,
                           tokens=tokens, slot=slot,
                           words=tokens[:-1] if slot is not None else tokens)


def with_size(line, days):
    """I-P1-7: the line with its size slot replaced by `days` (1..SIZE_MAX), or, for None,
    removed — writing ` ~` when the line would otherwise end in a number, a size attempt or `~`
    (R-OWN-8-1). A line that is not a stage line comes back unchanged."""
    assert days is None or (isinstance(days, int) and 1 <= days <= SIZE_MAX)
    c = models.strip_controls(line)
    if _kind(c.strip()) != "stage":
        return line
    t = c.rstrip()
    slot = _stage_parts(t).slot
    if slot is not None:
        t = t[:len(t) - len(slot)].rstrip()
    if days is None:
        left = _stage_parts(t).tokens
        if left and (left[-1] == ESTIMATE or SIZE_LIKE_RE.match(left[-1])):
            return f"{t} {ESTIMATE}"
        return t
    return f"{t} {days}" if t else str(days)


def with_solo(line, on):
    """I-P1-7: the line with its solo mark set to `on`: unchanged when it already is, else its
    indentation, `| ` when its marks hold `|`, `! ` when `on`, then the line after its marks.
    A line that is not a stage line comes back unchanged, and so does one the rewrite would
    read as another kind (E5-B8-3: `! by mar 26` off would be the deadline `by mar 26`; a name
    starting `by` or `-` has no spelling without its mark)."""
    c = models.strip_controls(line)
    if _kind(c.strip()) != "stage":
        return line
    p = _stage_parts(c)
    if p.solo == bool(on):
        return line
    out = p.indent + ("| " if p.alongside else "") + ("! " if on else "") + c[p.marks_end:]
    return out if _kind(out.strip()) == "stage" else line


def read_plan(text, today):
    steps, problems = [], []
    deadline = deadline_line = None
    above = None                  # None | "unread" | index of the read step
    ntasks = 0
    for line_no, raw in enumerate(text.splitlines(), 1):
        body = models.strip_controls(raw).strip()
        if not body:
            continue
        if body.startswith("-"):
            title = " ".join(body[1:].split())
            if not title:
                continue
            if above is None:
                problems.append((line_no, TASK_FIRST))
                continue
            if above == "unread":
                continue
            if len(title) > TASK_TITLE_MAX:
                problems.append((line_no, TASK_LONG))
                continue
            if ntasks >= TASKS_MAX:
                problems.append((line_no, TASKS_MANY))
                continue
            steps[above]["tasks"].append(title)
            steps[above]["task_lines"].append(line_no)
            ntasks += 1
            continue
        first = body.split()[0]
        if first.casefold() == "by":
            rest = body[len(first):].strip()
            if deadline is not None:
                problems.append((line_no, DEADLINE_TWICE.format(line=deadline_line)))
                continue
            try:
                found = dates.read_date_word(rest, today)
            except dates.DateWordError:
                found = None
            if found is None:
                problems.append((line_no, dates.refusal_notice("deadline", rest)))
                continue
            deadline, deadline_line = found, line_no
            continue
        parts = _stage_parts(body)
        solo, alongside, toks = parts.solo, parts.alongside, parts.words
        size = None
        problem = None
        if parts.slot is not None and parts.slot != ESTIMATE:
            m = SIZE_RE.fullmatch(parts.slot)
            n = int(m[1]) * (WEEK_DAYS if m[2].lower() == "w" else 1)
            if not 1 <= n <= SIZE_MAX:
                problem = SIZE_RANGE
            size = n
        elif parts.slot is None and toks and SIZE_LIKE_RE.match(toks[-1]):
            problem = NOT_SIZE
        name = " ".join(toks)
        if problem is None and not name:
            problem = NO_NAME
        if problem is None and len(name) > STAGE_NAME_MAX:
            problem = NAME_LONG
        if problem is None and alongside and not steps:
            problem = BAR_FIRST
        if problem is None and len(steps) >= STAGES_MAX:
            problem = STAGES_MANY
        if problem is not None:
            problems.append((line_no, problem))
            above = "unread"
            continue
        steps.append({"name": name, "line_no": line_no, "size": size, "solo": solo,
                      "alongside": alongside, "tasks": [], "task_lines": []})
        above = len(steps) - 1
    out = tuple(Step(s["name"], s["line_no"], s["size"], s["solo"], s["alongside"],
                     tuple(s["tasks"]), tuple(s["task_lines"])) for s in steps)
    return SimpleNamespace(steps=out, deadline=deadline, deadline_line=deadline_line,
                           problems=tuple(problems))


def plan_json(p):
    return {"steps": [{"name": s.name, "line_no": s.line_no, "size": s.size, "solo": s.solo,
                       "alongside": s.alongside, "tasks": list(s.tasks),
                       "task_lines": list(s.task_lines)} for s in p.steps],
            "deadline": iso(p.deadline), "deadline_line": p.deadline_line,
            "problems": [list(x) for x in p.problems]}


WORD_RUN = re.compile(r"[a-z0-9]+")


def words(name):
    """The shipped fold (`suggest.fold`: NFKD, combining marks dropped, lower case), then the
    runs of `[a-z0-9]`, keeping those of 2 or more characters that are not all digits and not
    stop words (the shipped `suggest.STOP` plus PLAN_STOP)."""
    return {w for w in WORD_RUN.findall(suggest.fold(name))
            if len(w) >= WORD_MIN and not w.isdigit() and w not in STOP_WORDS}


@dataclasses.dataclass(frozen=True)
class Finished:
    project: str
    stage: str
    board: str                 # the board's name, painted
    days: int
    board_key: str             # the registry id (or the path of an unlisted board), matched (E3-P1-6)
    words: frozenset           # the stage name's words, computed once (R-E3-B8-6)


def real_days(start, closed, cal):
    """Working days start..closed, both included, counting stops past SIZE_MAX; 0 days → 1."""
    n, d = 0, start
    while d <= closed:
        if cal.is_workday(d):
            n += 1
            if n > SIZE_MAX:
                return n
        d += ONE
    return max(1, n)


def finished_stages(boards):
    out = []
    for board_key, board_name, board, cal in boards:
        for p in board.projects:
            for st in project_stages_solo(p):
                if st.state != "done":
                    continue
                s, c = models.parse_iso(st.start), models.parse_iso(st.closed)
                if s is None or c is None or c < s:
                    continue
                if {s, c, models.parse_iso(st.end)} & set(EDGE_DAYS):
                    continue                     # R-E3-B8-7: not learned from
                n = real_days(s, c, cal)
                if n > SIZE_MAX:
                    continue
                out.append(Finished(p.name, st.name, board_name, n, board_key,
                                    frozenset(words(st.name))))
    return out


def median(xs):
    xs = sorted(xs)
    k = len(xs)
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2] + 1) // 2


@dataclasses.dataclass(frozen=True)
class Size:
    days: int
    estimated: bool
    rung: str
    basis: tuple


def size_of(step, finished, board_key):
    if step.size is not None:
        return Size(step.size, False, "typed", ())
    ws = words(step.name)
    similar = tuple(f for f in finished if ws & f.words) if ws else ()
    if similar:
        return Size(median([f.days for f in similar]), True, "similar", similar)
    own = tuple(f for f in finished if f.board_key == board_key)
    if own:
        return Size(median([f.days for f in own]), True, "board", own)
    return Size(DEFAULT_DAYS, True, "default", ())


def fin_json(f):
    return [f.project, f.stage, f.board, f.days, f.board_key]


def size_json(z):
    return {"days": z.days, "estimated": z.estimated, "rung": z.rung,
            "basis": [fin_json(f) for f in z.basis]}


def in_reach(d, today):
    return abs((d - today).days) <= LIMIT_DAYS


def busy_solo(board, project_id, today):
    out = []
    for p in board.projects:
        if p.id == project_id or p.archived:
            continue
        for st in project_stages_solo(p):
            if not st.solo or st.state == "done":
                continue
            s, e = models.parse_iso(st.start), models.parse_iso(st.end)
            if s is None or e is None:
                continue
            if not (in_reach(s, today) and in_reach(e, today)):
                continue                         # R-E3-B8-7: holds no slot
            if e < today:
                if st.state != "active":
                    continue
                e = today                        # E3-P1-11: an overdue active stage holds today
            out.append((s, e, f"{p.name} · {st.name}"))
    return out


@dataclasses.dataclass(frozen=True)
class Row:
    step: Step
    size: Size
    start: date
    end: date
    wait: int
    behind: str


def _blocks(busy, cal):
    out = []
    for item in busy:
        s, e, label = item
        if e < s:
            continue
        a, b = on_or_after(s, cal), dates.last_workday_on_or_before(e, cal)
        if a <= b:
            out.append((a, b, label))
    return out


def _layout(steps, sizes, blocks, cal, first, solo_rule=True):
    rows, placed = [], []
    gstart, gend = first, None
    for i, (st, sz) in enumerate(zip(steps, sizes)):
        if i > 0 and not st.alongside:
            gstart, gend = dates.first_workday_after(gend, cal), None
        start, behind = gstart, ""
        end = dates.add_workdays(start, sz.days - 1, cal)
        if st.solo and solo_rule:
            while True:
                hits = [b for b in blocks + placed if b[0] <= end and start <= b[1]]
                if not hits:
                    break
                b = max(hits, key=lambda blk: blk[1])
                start = dates.first_workday_after(b[1], cal)
                end = dates.add_workdays(start, sz.days - 1, cal)
                behind = b[2]
            placed.append((start, end, st.name))
        wait = dates.workdays_between(gstart, start, cal)
        gend = end if gend is None else max(gend, end)
        rows.append(Row(st, sz, start, end, wait, behind if wait else ""))
    return rows


def _window(hi, floor, cal):
    """The search window (R-E3-B8-6): at most SCAN_BACK working days from `hi` down, none
    before `floor` (None: no floor), in ascending order. `hi` is a working day."""
    out, d = [], hi
    while len(out) < SCAN_BACK and (floor is None or d >= floor):
        if cal.is_workday(d):
            out.append(d)
        d -= ONE
    return out[::-1]


def _scan(fits, cand):
    """The reference the bisection is checked against (not the engine): the latest candidate
    that fits, scanning down the whole window, or None."""
    return next((c for c in reversed(cand) if fits(c)), None)


def _latest_fit(fits, cand):
    """The latest candidate whose layout ends on or before the limit, given that the first
    candidate's does and the last's does not: a bisection (R-E3-B8-6)."""
    a, b = 0, len(cand) - 1
    while b - a > 1:
        m = (a + b) // 2
        if fits(cand[m]):
            a = m
        else:
            b = m
    return cand[a]


def schedule(steps, sizes, busy, cal, today, deadline, first_override=None, linear=False):
    none = SimpleNamespace(rows=(), fits=None, latest_start=None, short=0, limit=None,
                           earliest=None, tries=0)
    if not steps:
        return none
    blocks = _blocks(busy, cal)
    earliest = first_override or on_or_after(today, cal)
    rows = _layout(steps, sizes, blocks, cal, earliest)
    if deadline is None:
        return SimpleNamespace(rows=tuple(rows), fits=None, latest_start=None, short=0,
                               limit=None, earliest=earliest, tries=0)
    limit = dates.last_workday_on_or_before(deadline, cal)
    bare = _layout(steps, sizes, [], cal, earliest, solo_rule=False)
    total = wd_inclusive(earliest, max(r.end for r in bare), cal)
    l0 = dates.add_workdays(limit, -(total - 1), cal)
    finish = max(r.end for r in rows)
    tries = [0]

    def fits(s):
        tries[0] += 1
        return max(r.end for r in _layout(steps, sizes, blocks, cal, s)) <= limit

    if finish <= limit:
        # fits: the latest start in the window from l0 down (never below the first day);
        # when none in the window fits, the first day (which does)
        cand = _window(l0, earliest, cal)
        if linear:
            s = _scan(fits, cand) or earliest
        elif fits(cand[-1]):
            s = cand[-1]
        elif cand[0] != earliest and not fits(cand[0]):
            s = earliest
        else:
            s = _latest_fit(fits, cand)
        laid = _layout(steps, sizes, blocks, cal, s)
        return SimpleNamespace(rows=tuple(laid), fits=True, latest_start=s, short=0,
                               limit=limit, earliest=earliest, tries=tries[0], l0=l0,
                               window=(cand[0], cand[-1], len(cand)))
    short = dates.workdays_between(limit, finish, cal)
    cand = _window(min(l0, dates.add_workdays(earliest, -1, cal)), None, cal)
    if linear:
        found = _scan(fits, cand)
    elif fits(cand[-1]):
        found = cand[-1]
    elif not fits(cand[0]):
        found = None
    else:
        found = _latest_fit(fits, cand)
    return SimpleNamespace(rows=tuple(rows), fits=False, latest_start=found, short=short,
                           limit=limit, earliest=earliest, tries=tries[0], l0=l0,
                           window=(cand[0], cand[-1], len(cand)))


def sched_json(sc):
    return {"rows": [{"name": r.step.name, "line_no": r.step.line_no, "days": r.size.days,
                      "estimated": r.size.estimated, "solo": r.step.solo,
                      "alongside": r.step.alongside, "start": iso(r.start), "end": iso(r.end),
                      "wait": r.wait, "behind": r.behind} for r in sc.rows],
            "fits": sc.fits, "latest_start": iso(sc.latest_start), "short": sc.short,
            "limit": iso(sc.limit), "first_day": iso(sc.earliest),
            "finish": iso(max(r.end for r in sc.rows)) if sc.rows else None}


def plan_records(sc, project_id, phase):
    """I-P1-6: each stage as the stored dict the amended loader returns (keys `id`, `name`,
    `start`, `end`, `state`, `closed`, then `"solo": true` only for a solo stage)."""
    stages, tasks, used = [], [], set()
    for r in sc.rows:
        sid = models._new_id()
        while sid in used:
            sid = models._new_id()
        used.add(sid)
        stages.append(normalise_stage_entry_solo(
            {"id": sid, "name": r.step.name, "start": iso(r.start), "end": iso(r.end),
             "state": "planned", "closed": None, "solo": r.step.solo}))
        for title in r.step.tasks:
            tasks.append(models.Task(title=title, project_id=project_id, phase=phase,
                                     start_date=iso(r.start), due_date=iso(r.end), stage=sid))
    return stages, tasks


# --- the round's fixture: three boards, the dev board's Portal Globex is stageless ----
def D(md):
    if md is None:
        return None
    m, d = md.split("-")
    return f"{2027 if m in ('01', '02', '03') else 2026}-{m}-{d}"


def stage(sid, name, start, end, state, closed=None, solo=False):
    rec = {"id": sid, "name": name, "start": D(start), "end": D(end), "state": state,
           "closed": D(closed)}
    if solo:
        rec["solo"] = True
    return rec


def project(pid, name, stages, archived=False):
    return SimpleNamespace(id=pid, name=name, archived=archived, stages=stages)


BOARDS = {
    "Desarrollo": [
        project("p-portal", "Portal Acme", [
            stage("s1", "Descubrimiento", "11-16", "11-27", "done", "11-27"),
            stage("s2", "Diseño", "11-30", "12-11", "done", "12-14"),
            stage("s3", "Integración", "12-07", "12-23", "active"),
            stage("s4", "Lanzamiento", "12-28", "01-15", "planned")]),
        project("p-app", "App móvil", [
            stage("a1", "Diseño", "11-02", "11-13", "done", "11-13"),
            stage("a2", "MVP", "11-16", "02-05", "active"),
            stage("a3", "QA", "02-08", "02-12", "planned", solo=True),
            stage("a4", "Publicación", "02-15", "02-26", "planned")]),
        project("p-initech", "Sitio Initech", [
            stage("i1", "Descubrimiento", "08-03", "08-12", "done", "08-12"),
            stage("i2", "Diseño", "08-13", "08-28", "done", "08-31"),
            stage("i3", "Desarrollo", "08-31", "09-25", "done", "09-25"),
            stage("i4", "Integración con ERP", "09-21", "10-02", "done", "10-07"),
            stage("i5", "QA", "10-08", "10-14", "done", "10-14", solo=True),
            stage("i6", "Lanzamiento", "10-15", "10-16", "done", "10-16")]),
        project("p-globex", "Portal Globex", []),
    ],
    "Comercial": [
        project("c-q4", "Campaña Q4", [
            stage("q1", "Estrategia", "10-05", "10-16", "done", "10-16"),
            stage("q2", "Producción", "10-19", "11-06", "done", "11-10"),
            stage("q3", "Lanzamiento", "11-09", "11-27", "done", "11-27")]),
        project("c-q1", "Campaña Q1", [
            stage("k1", "Estrategia", "12-14", "12-23", "active"),
            stage("k2", "Producción", "01-04", "01-29", "planned"),
            stage("k3", "Lanzamiento", "02-01", "02-19", "planned")]),
    ],
    "Operación": [
        project("o-acme", "Soporte Acme", [
            stage("o2", "Mesa de ayuda", "12-14", "01-29", "active")]),
        project("o-mudanza", "Mudanza de oficina", []),
    ],
}


def board_of(name):
    return SimpleNamespace(projects=BOARDS[name])


KEYS = {"Desarrollo": "desarrollo", "Comercial": "comercial", "Operación": "operacion"}
ROUND = [(KEYS[name], name, board_of(name), CAL) for name in BOARDS]
FINISHED = finished_stages(ROUND)

OWNER_TEXT = ("Descubrimiento\nDiseño\n  - Mockups\n  - Revisión con Globex\nDesarrollo 3w\n"
              "| Integración con SAP\n! QA\nCapacitación\nLanzamiento 2")


def run(text, board="Desarrollo", pid="p-globex", today=TODAY, busy=None, cal=CAL,
        first_override=None):
    p = read_plan(text, today)
    sizes = [size_of(s, FINISHED, KEYS[board]) for s in p.steps]
    if busy is None:
        busy = busy_solo(board_of(board), pid, today)
    sc = schedule(p.steps, sizes, busy, cal, today, p.deadline, first_override)
    return p, sizes, sc


o = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A"),
     "calendar": {"rule": "weekend {5, 6}; Mexico's national holidays (the round's boards)",
                  "holidays_2026_08_to_2027_04": sorted(
                      d.isoformat() for d in CAL.holidays
                      if date(2026, 8, 1) <= d <= date(2027, 4, 30))},
     "constants": {"stages_max": STAGES_MAX, "stage_name_max": STAGE_NAME_MAX,
                   "size_max": SIZE_MAX, "week_days": WEEK_DAYS, "default_days": DEFAULT_DAYS,
                   "tasks_max": TASKS_MAX, "task_title_max": TASK_TITLE_MAX,
                   "scan_back": SCAN_BACK, "word_min": WORD_MIN,
                   "stop_words_added": list(PLAN_STOP),
                   "stop_words": list(STOP_WORDS),
                   "shipped_stop_has": {w: w in suggest.STOP for w in
                                        ("de", "la", "con", "sin", "al", "lo", "qa", "by")}},
     "messages": {"no_name": NO_NAME, "name_long": NAME_LONG, "stages_many": STAGES_MANY,
                  "not_size": NOT_SIZE, "size_range": SIZE_RANGE, "bar_first": BAR_FIRST,
                  "task_first": TASK_FIRST, "task_long": TASK_LONG, "tasks_many": TASKS_MANY,
                  "deadline_twice": DEADLINE_TWICE.replace("{line}", "<line>"),
                  "deadline_refusal": dates.refusal_notice("deadline", "<text>").replace(
                      '"<text>"', '"<text>"')}}

# --- grammar ---------------------------------------------------------------------
g = o["grammar"] = {}
g["owner"] = {"text": OWNER_TEXT, "plan": plan_json(read_plan(OWNER_TEXT, TODAY))}
for key, extra in (("owner_by_mar26", "\nby mar 26"), ("owner_by_feb26", "\nby feb 26")):
    g[key] = {"text": OWNER_TEXT + extra, "plan": plan_json(read_plan(OWNER_TEXT + extra, TODAY))}
lines_text = "Diseño\r\nQA 2\rLanzamiento\u2028Cierre 1\x0bExtra\n\nFinal"
g["lines"] = {"text": lines_text, "split": lines_text.splitlines(),
              "plan": plan_json(read_plan(lines_text, TODAY))}


def one(line, prefix=""):
    p = read_plan(prefix + line, TODAY)
    n = prefix.count("\n")
    st = [s for s in p.steps if s.line_no == n + 1]
    pr = [m for ln, m in p.problems if ln == n + 1]
    return {"line": line, "name": st[0].name if st else None,
            "size": st[0].size if st else None, "solo": st[0].solo if st else None,
            "alongside": st[0].alongside if st else None, "problem": pr[0] if pr else None}


g["sizes"] = [one(x) for x in (
    "QA 3", "QA 3d", "QA 3D", "QA 2w", "QA 2W", "Desarrollo 3w", "QA 52w", "QA 260",
    "Lanzamiento 2", "Sprint 1 5", "Fase 2", "Diseño", "Release v2", "Fase dos", "QA ３",
    "QA 3 d", "QA 0", "QA 0d", "QA 0w", "QA 261", "QA 53w", "QA 9999w", "QA 12345",
    "QA 99999999999999999999", "QA -3", "QA +3", "QA 3.5", "QA 3x", "Fase 2b")]
# R-OWN-8-1, the trailing estimate mark `~` (E3-P1-1)
g["estimate"] = [one(x) for x in (
    "Fase 2 ~", "Fase 2 5d", "Lanzamiento 2027 ~", "! Fase 2 ~", "QA ~", "Sprint 1 ~",
    "~", "! ~", "QA ~5", "Fase 2~", "Lanzamiento 2027")]
g["marks"] = [one(x, "Diseño\n") for x in (
    "! QA", "!QA", "| ! QA", "!| QA", "!! QA", "QA !", "  !   QA  3 ", "| Integración con SAP",
    "|QA", "||  QA")]
tasks_text = ("Diseño\n  - Mockups\n-Revisión\n- Mockups 3\n  -   \n- ! no mark\nQA\n - x")
g["tasks"] = {"text": tasks_text, "plan": plan_json(read_plan(tasks_text, TODAY))}
g["deadline"] = [{"line": w, "deadline": iso(read_plan("QA\n" + w, TODAY).deadline),
                  "deadline_line": read_plan("QA\n" + w, TODAY).deadline_line}
                 for w in ("by mar 26", "BY fri", "By +2w", "by 2027-02-26", "by today",
                           "by eom", "by 26 feb", "  by   feb   26  ")]
blank_text = "Diseño\n\n  - Mockups\n\n   \n| QA"
g["blank"] = {"text": blank_text, "plan": plan_json(read_plan(blank_text, TODAY))}
dup_text = "QA\nQA\n- x\n- x"
g["duplicates"] = {"text": dup_text, "plan": plan_json(read_plan(dup_text, TODAY))}
markup_text = "[bold]Diseño[/bold] Ñandú\n- [link=https://x.test]Sitio[/link] çà\n! ÁRBOL de pruebas 2"
g["markup_accents"] = {"text": markup_text, "plan": plan_json(read_plan(markup_text, TODAY))}

# --- the line helpers (I-P1-7, R-E3-B8-5) ----------------------------------------------
def reads(line):
    """What read_plan makes of the line below a stage line `Diseño` (so `|` has a stage
    above): its kind and, for a stage line, the step or the problem."""
    kind = _kind(models.strip_controls(line).strip())
    return {"kind": kind, **({k: v for k, v in one(line, "Diseño\n").items() if k != "line"}
                             if kind == "stage" else {})}


lh = o["line_helpers"] = {}
lh["with_size"] = [{"line": a, "days": n, "result": with_size(a, n),
                    "unchanged": with_size(a, n) == a, "reads": reads(with_size(a, n))}
                   for a, n in (
    ("Capacitación", 5), ("Desarrollo 3w", 3), ("QA 2W", 3), ("Fase 2 ~", 5),
    ("Fase 2 5d", 4), ("  | QA  ", 4), ("QA 0", 2),
    ("Lanzamiento 2", None), ("Fase 2 5d", None), ("Fase 2 ~", None), ("Fase 2", None),
    ("! Fase 2 5d", None), ("Sprint 1 5", None), ("Fase 2b", None), ("Capacitación", None),
    ("Lanzamiento 2027", None),
    ("  - Mockups", 5), ("by mar 26", 5), ("", 5), ("   ", None))]
lh["with_solo"] = [{"line": a, "on": on, "result": with_solo(a, on),
                    "unchanged": with_solo(a, on) == a, "reads": reads(with_solo(a, on))}
                   for a, on in (
    ("QA", True), ("| Integración con SAP", True), ("  Diseño 3", True), ("QA !", True),
    ("! QA", False), ("!! QA", False), ("!| QA", False), ("|! QA", False),
    ("  !   QA  3 ", False), ("! QA", True), ("QA", False),
    ("  - Mockups", True), ("by fri", True), ("", True),
    # E5-B8-3: a solo stage whose name starts `by` or `-` keeps its kind (and its mark)
    ("! by hand 2", False), ("! by mar 26", False), ("! - Mockups 3", False),
    ("!By the river", False), ("|! by mar 26", False))]
lh["solo_kind_kept"] = ["! by hand 2", "! by mar 26", "! - Mockups 3", "!By the river"]
# one grammar: over every stage line of the grammar examples that reads a step, the helpers
# keep its name and marks and change only what they are asked to (counts, not hand-typed)
pool = [r["line"] for r in g["sizes"] + g["estimate"] + g["marks"]
        if one(r["line"], "Diseño\n")["name"] is not None]
rt = {"lines": len(pool), "size_none_same_name": 0, "size_5_same_name": 0,
      "solo_flip_same_rest": 0, "solo_same_unchanged": 0}
for a in pool:
    r0 = one(a, "Diseño\n")
    rn, r5 = one(with_size(a, None), "Diseño\n"), one(with_size(a, 5), "Diseño\n")
    rt["size_none_same_name"] += (rn["name"], rn["size"], rn["solo"], rn["alongside"]) == (
        r0["name"], None, r0["solo"], r0["alongside"])
    rt["size_5_same_name"] += (r5["name"], r5["size"], r5["solo"], r5["alongside"]) == (
        r0["name"], 5, r0["solo"], r0["alongside"])
    rf = one(with_solo(a, not r0["solo"]), "Diseño\n")
    rt["solo_flip_same_rest"] += (rf["name"], rf["size"], rf["solo"], rf["alongside"]) == (
        r0["name"], r0["size"], not r0["solo"], r0["alongside"])
    rt["solo_same_unchanged"] += with_solo(a, r0["solo"]) == a
lh["round_trip"] = rt

# --- problems ----------------------------------------------------------------------
pb = o["problems"] = {}
for key, text in (
        ("only_size", "3"), ("only_marks_size", "! 3"), ("only_bar", "|"), ("only_bang", "!"),
        ("bar_first", "| QA\nDiseño"), ("task_first", "- Mockups\nDiseño\n- Mockups"),
        ("unread_stage_tasks", "Descubrimiento\nDiseño 0\n- Mockups\n- Revisión"),
        ("deadline_empty", "QA\nby"), ("deadline_spanish", "QA\nby mañana"),
        ("deadline_feb30", "QA\nby feb 30"), ("deadline_far", "QA\nby 2050-01-01"),
        ("deadline_long", "QA\nby " + "next month after the review " * 2),
        ("deadline_twice", "by fri\nQA\nby mon"),
        ("deadline_after_bad", "by banana\nQA\nby fri"),
        ("one_per_line", "| 0\n! 3\n|  \nDiseño\n- " + "t" * 201)):
    pb[key] = {"text": text, "plan": plan_json(read_plan(text, TODAY))}
name80, name81 = "a" * 80, "a" * 81
pb["name_80"] = plan_json(read_plan(name80, TODAY))["problems"]
pb["name_81"] = plan_json(read_plan(name81, TODAY))["problems"]
pb["name_81_spaces"] = plan_json(read_plan("   " + "b " * 40 + "c   3", TODAY))
title200, title201 = "t" * 200, "t" * 201
pb["title_200"] = plan_json(read_plan("QA\n- " + title200, TODAY))["problems"]
pb["title_201"] = plan_json(read_plan("QA\n- " + title201, TODAY))["problems"]
text33 = "\n".join(f"Etapa k{k}\n- tarea {k}" for k in range(1, 34))
p33 = read_plan(text33, TODAY)
pb["stages_33"] = {"steps": len(p33.steps), "last_step": p33.steps[-1].name,
                   "problems": [list(x) for x in p33.problems],
                   "tasks": sum(len(s.tasks) for s in p33.steps)}
text201 = "QA\n" + "\n".join(f"- t{k}" for k in range(1, 202))
p201 = read_plan(text201, TODAY)
pb["tasks_201"] = {"tasks": len(p201.steps[0].tasks), "last_task": p201.steps[0].tasks[-1],
                   "problems": [list(x) for x in p201.problems]}

# --- hostile -------------------------------------------------------------------------
h = o["hostile"] = {}
for key, text in (("bell_nul", "Dise\x07ño\x00 3"), ("escape_bang", "\x1b! QA"),
                  ("c1_task", "QA\n- Mock\x9bups"), ("nul_by", "QA\nb\x00y fri"),
                  ("tab_size", "Diseño\t3"), ("nbsp_size", "Diseño\xa03"),
                  ("del_char", "Dis\x7feño 2w"),
                  ("csi_title", "\x1b[31mRojo\x1b[0m 2")):
    h[key] = {"text": text, "plan": plan_json(read_plan(text, TODAY))}
big_lines = []
for k in range(100_000):
    big_lines.append(("Etapa k{k}", "- tarea {k}", "  - otra {k}", "- más {k}", "-", "- y {k}",
                      "- z {k}", "- w {k}", "- v {k}", "", "by fri {k}")[k % 11].format(k=k))
big = "\n".join(big_lines)
t0 = time.perf_counter()
pbig = read_plan(big, TODAY)
big_seconds = time.perf_counter() - t0
h["big_100k_lines"] = {"lines": len(big_lines), "chars": len(big), "steps": len(pbig.steps),
                       "tasks": sum(len(s.tasks) for s in pbig.steps),
                       "problems": len(pbig.problems), "deadline": iso(pbig.deadline)}
one_line = "x" * 1_000_000
p1m = read_plan(one_line, TODAY)
h["one_line_1m"] = {"chars": len(one_line), "steps": len(p1m.steps),
                    "problems": [list(x) for x in p1m.problems]}

# --- words, finished, ladder ----------------------------------------------------------
o["words"] = [{"name": n, "words": sorted(words(n))} for n in (
    "Diseño de la API", "Integración con SAP", "Integración con ERP", "QA 2", "Fase 2026",
    "DISEÑO", "Diseno", "Сборка модуля", "De la", "A y B", "Pruebas sin usuarios", "e-mail",
    "Pruebas con usuarios", "Diseño", "Capacitación", "Mudanza_de_oficina")]
o["finished"] = {"round": [fin_json(f) for f in FINISHED],
                 "round_words": [sorted(f.words) for f in FINISHED]}
EDGE = SimpleNamespace(projects=[
    project("e1", "Bordes", [
        {"id": "w1", "name": "Fin de semana", "start": "2026-12-05", "end": "2026-12-06",
         "state": "done", "closed": "2026-12-06"},
        {"id": "w2", "name": "Cerrada antes", "start": "2026-12-10", "end": "2026-12-11",
         "state": "done", "closed": "2026-12-09"},
        {"id": "w3", "name": "Sin inicio", "start": None, "end": "2026-12-11",
         "state": "done", "closed": "2026-12-11"},
        {"id": "w4", "name": "Sin cierre", "start": "2026-12-01", "end": "2026-12-11",
         "state": "done", "closed": None},
        {"id": "w5", "name": "Activa", "start": "2026-12-01", "end": "2026-12-11",
         "state": "active", "closed": "2026-12-11"},
        {"id": "w6", "name": "Larguísima", "start": "2025-01-06", "end": "2026-12-01",
         "state": "done", "closed": "2026-12-01"},
        {"id": "w7", "name": "Un año", "start": "2026-01-05", "state": "done",
         "closed": dates.add_workdays(date(2026, 1, 5), SIZE_MAX - 1, CAL).isoformat()},
        {"id": "w8", "name": "Un año y un día", "start": "2026-01-05", "state": "done",
         "closed": dates.add_workdays(date(2026, 1, 5), SIZE_MAX, CAL).isoformat()},
        {"id": "w9", "name": "Fecha mala", "start": "2026-1-5", "state": "done",
         "closed": "2026-12-01"},
        # R-E3-B8-7 / LLR-5729.4: a day at the edge of the date range
        {"id": "w10", "name": "Borde inicio", "start": "0001-01-01", "end": "0001-01-05",
         "state": "done", "closed": "0001-01-05"},
        {"id": "w11", "name": "Borde fin", "start": "9999-12-20", "end": "9999-12-31",
         "state": "done", "closed": "9999-12-31"},
        {"id": "w12", "name": "Fin al borde", "start": "2026-12-01", "end": "9999-12-31",
         "state": "done", "closed": "2026-12-04"},
        {"id": "w13", "name": "Casi borde inicio", "start": "0001-01-02", "end": "0001-01-05",
         "state": "done", "closed": "0001-01-05"},
        {"id": "w14", "name": "Casi borde fin", "start": "9999-12-27", "end": "9999-12-30",
         "state": "done", "closed": "9999-12-30"}]),
    project("e2", "Archivado", [
        {"id": "x1", "name": "Archivada", "start": "2026-11-02", "end": "2026-11-06",
         "state": "done", "closed": "2026-11-06"}], archived=True),
    project("e3", "Hostil", "no es una lista")])
o["finished"]["edge"] = [fin_json(f) for f in finished_stages([("bordes", "Bordes", EDGE, CAL)])]
o["finished"]["edge_input"] = [[s["id"], s["name"], s.get("start"), s.get("closed"), s["state"]]
                               for s in EDGE.projects[0].stages]
o["finished"]["edge_dates_input"] = [[s["id"], s["name"], s.get("start"), s.get("end"),
                                     s.get("closed")] for s in EDGE.projects[0].stages[9:]]
o["finished"]["edge_closed_260"] = EDGE.projects[0].stages[6]["closed"]
o["finished"]["edge_closed_261"] = EDGE.projects[0].stages[7]["closed"]
US = board_cal(("MX", "US"))
o["finished"]["calendar_per_board"] = {
    "stage": ["2027-01-11", "2027-01-22"],
    "mx_days": real_days(date(2027, 1, 11), date(2027, 1, 22), CAL),
    "mx_us_days": real_days(date(2027, 1, 11), date(2027, 1, 22), US),
    "boards": [[f.board, f.days] for f in finished_stages([
        ("solo-mx", "Solo MX", SimpleNamespace(projects=[project("m", "M", [
            {"id": "m1", "name": "Pruebas", "start": "2027-01-11", "state": "done",
             "closed": "2027-01-22"}])]), CAL),
        ("mx-y-us", "MX y US", SimpleNamespace(projects=[project("u", "U", [
            {"id": "u1", "name": "Pruebas", "start": "2027-01-11", "state": "done",
             "closed": "2027-01-22"}])]), US)])]}

lad = o["ladder"] = {}
owner_plan = read_plan(OWNER_TEXT, TODAY)
lad["owner"] = [{"name": s.name, **size_json(size_of(s, FINISHED, "desarrollo"))}
                for s in owner_plan.steps]
for key, name, board in (("board_rung", "Pruebas con usuarios", "Desarrollo"),
                         ("default_rung", "Cotizar mudanza", "Operación"),
                         ("no_words", "De la", "Desarrollo"),
                         ("accent_case", "DISENO", "Comercial"),
                         ("other_board_similar", "Estrategia digital", "Operación")):
    st = Step(name, 1, None, False, False, (), ())
    lad[key] = {"name": name, "board": board, "board_key": KEYS[board],
                **size_json(size_of(st, FINISHED, KEYS[board]))}
lad["typed"] = {"name": "Desarrollo", **size_json(size_of(
    Step("Desarrollo", 1, 15, False, False, (), ()), FINISHED, "desarrollo"))}
DEV2 = SimpleNamespace(projects=[project("d2", "Intranet", [
    {"id": "n1", "name": "Arranque", "start": "2026-11-03", "end": "2026-11-06", "state": "done",
     "closed": "2026-11-06"},
    {"id": "n2", "name": "Cierre", "start": "2026-11-09", "end": "2026-11-13", "state": "done",
     "closed": "2026-11-13"}])])
FIN2 = FINISHED + finished_stages([("desarrollo-2", "Desarrollo", DEV2, CAL)])
st = Step("Pruebas con usuarios", 1, None, False, False, (), ())
lad["same_name_boards"] = {
    "name": st.name, "boards": [["desarrollo", "Desarrollo"], ["desarrollo-2", "Desarrollo"]],
    "board_key": "desarrollo-2", **size_json(size_of(st, FIN2, "desarrollo-2")),
    "by_name_median": median([f.days for f in FIN2 if f.board == "Desarrollo"])}
o["median"] = [{"days": xs, "median": median(xs)} for xs in (
    [1], [10, 11], [10, 11, 13], [2, 3], [3, 2, 10, 1], [4, 4], [11, 10, 13])]

# --- busy_solo --------------------------------------------------------------------------
o["busy_solo"] = {"round": [[iso(s), iso(e), lab] for s, e, lab in
                            busy_solo(board_of("Desarrollo"), "p-globex", TODAY)]}
BUSY_EDGE = SimpleNamespace(projects=[
    project("plan", "El plan", [stage("z0", "Propio", "12-21", "12-22", "planned", solo=True)]),
    project("b1", "Abierto", [
        stage("y1", "Solo vigente", "12-21", "12-23", "planned", solo=True),
        stage("y2", "Solo hecho", "12-21", "12-23", "done", "12-23", solo=True),
        stage("y3", "Solo vencido", "12-14", "12-17", "active", solo=True),
        stage("y4", "Solo sin fin", "12-21", None, "planned", solo=True),
        stage("y5", "No solo", "12-21", "12-23", "planned"),
        dict(stage("y6", "Solo texto", "12-21", "12-23", "planned"), solo="true"),
        stage("y7", "Solo hoy", "12-14", "12-18", "active", solo=True),
        stage("y8", "Solo atrasado", "12-07", "12-11", "planned", solo=True),
        {"id": "y9", "name": "Solo lejano", "start": "2026-12-21", "state": "planned",
         "end": (TODAY + timedelta(days=LIMIT_DAYS + 1)).isoformat(), "solo": True},
        {"id": "y10", "name": "Solo al límite", "start": "2026-12-21", "state": "planned",
         "end": (TODAY + timedelta(days=LIMIT_DAYS)).isoformat(), "solo": True},
        {"id": "y11", "name": "Solo borde fin", "start": "2026-12-21", "state": "planned",
         "end": "9999-12-31", "solo": True},
        {"id": "y12", "name": "Solo borde inicio", "start": "0001-01-01", "state": "active",
         "end": "2026-12-23", "solo": True}]),
    project("b2", "Archivado", [stage("v1", "Solo archivado", "12-21", "12-23", "planned",
                                      solo=True)], archived=True)])
o["busy_solo"]["edge"] = [[iso(s), iso(e), lab] for s, e, lab in
                          busy_solo(BUSY_EDGE, "plan", TODAY)]
o["busy_solo"]["reach"] = {"limit_days": LIMIT_DAYS,
                           "earliest": iso(TODAY - timedelta(days=LIMIT_DAYS)),
                           "latest": iso(TODAY + timedelta(days=LIMIT_DAYS))}
# a board holding only the edge-date solo stages: no slot, and the plan lays from today
EDGE_ONLY = SimpleNamespace(projects=[project("b1", "Abierto", [
    s for s in BUSY_EDGE.projects[1].stages if s["id"] in ("y11", "y12")])])
_busy_edge_only = busy_solo(EDGE_ONLY, "plan", TODAY)
_p = read_plan("! QA 2", TODAY)
o["busy_solo"]["edge_only"] = {
    "busy": [[iso(s), iso(e), lab] for s, e, lab in _busy_edge_only],
    **sched_json(schedule(_p.steps, [size_of(x, [], "x") for x in _p.steps],
                          _busy_edge_only, CAL, TODAY, None))}
# E3-P1-11: an active solo stage past its end holds the slot through TODAY
OVERDUE = SimpleNamespace(projects=[project("b1", "Abierto", [
    stage("y3", "Solo vencido", "12-14", "12-16", "active", solo=True)])])
_busy_overdue = busy_solo(OVERDUE, "plan", TODAY)
o["busy_solo"]["overdue_active"] = {
    "busy": [[iso(s), iso(e), lab] for s, e, lab in _busy_overdue],
    **sched_json(schedule(_p.steps, [size_of(x, [], "x") for x in _p.steps],
                          _busy_overdue, CAL, TODAY, None))}

# --- schedule ---------------------------------------------------------------------------
sc = o["schedule"] = {}
sc["first_day"] = [{"today": t.isoformat(), "weekday": t.strftime("%A"),
                    "first_day": on_or_after(t, CAL).isoformat()}
                   for t in (TODAY, date(2026, 12, 19), date(2026, 12, 25), date(2026, 12, 31))]
_, _, s_owner = run(OWNER_TEXT)
sc["owner"] = sched_json(s_owner)
_, _, s_proto = run(OWNER_TEXT, first_override=date(2026, 12, 21))
sc["owner_prototype_start"] = sched_json(s_proto)


def sched_case(text, busy=(), today=TODAY):
    p = read_plan(text, today)
    sizes = [size_of(s, [], "x") for s in p.steps]
    return {"text": text, "today": today.isoformat(),
            "busy": [[iso(a), iso(b), lab] for a, b, lab in busy],
            **sched_json(schedule(p.steps, sizes, list(busy), CAL, today, p.deadline))}


sc["span_holiday"] = sched_case("QA 3", today=date(2026, 12, 23))
sc["alongside"] = sched_case("A 5\n| B 2\n| C 7\nD 1")
sc["solo_plan"] = sched_case("! A 3\n| ! B 2\n! C 1\nD 1")
sc["solo_busy"] = sched_case("! QA 2", busy=[(date(2026, 12, 21), date(2026, 12, 23),
                                               "Portal Acme · QA")])
sc["not_solo_ignores_busy"] = sched_case("QA 2", busy=[(date(2026, 12, 21),
                                                        date(2026, 12, 23), "Portal Acme · QA")])
sc["busy_weekend"] = sched_case("! QA 2", busy=[(date(2026, 12, 19), date(2026, 12, 20),
                                                  "Fin · QA")])
sc["busy_reversed"] = sched_case("! QA 2", busy=[(date(2026, 12, 22), date(2026, 12, 21),
                                                   "Al revés · QA")])
sc["busy_chain"] = sched_case("! QA 2", busy=[
    (date(2026, 12, 21), date(2026, 12, 22), "Uno · QA"),
    (date(2026, 12, 23), date(2026, 12, 29), "Dos · QA")])
sc["no_steps"] = sched_case("by fri")
sc["no_steps_empty"] = sched_case("")
sc["default_sizes"] = sched_case("Cotizar\nEmpacar\n! Mudanza")

# --- the deadline ---------------------------------------------------------------------------
dl = o["deadline"] = {}
_, _, s_mar = run(OWNER_TEXT + "\nby mar 26")
dl["owner_mar26"] = sched_json(s_mar)
_, _, s_feb = run(OWNER_TEXT + "\nby feb 26")
dl["owner_feb26"] = sched_json(s_feb)
_, _, s_mar_p = run(OWNER_TEXT + "\nby mar 26", first_override=date(2026, 12, 21))
_, _, s_feb_p = run(OWNER_TEXT + "\nby feb 26", first_override=date(2026, 12, 21))
dl["prototype_start_mar26"] = sched_json(s_mar_p)
dl["prototype_start_feb26"] = sched_json(s_feb_p)
dl["owner_mar26_room"] = dates.workdays_between(TODAY, s_mar.latest_start, CAL)
dl["non_working"] = sched_case("QA 3\nby sat")
dl["non_working_one"] = sched_case("QA 1\nby sat")
dl["holiday"] = sched_case("QA 2\nby 2027-01-01")
dl["past"] = sched_case("QA 2\nby 2026-12-01")
dl["today_exact"] = sched_case("QA 1\nby today")
dl["today_short"] = sched_case("QA 2\nby today")
dl["solo_gap"] = sched_case("! QA 5\nby 2027-01-13", busy=[
    (date(2027, 1, 11), date(2027, 1, 15), "Otro · QA")])
dl["no_clear"] = sched_case("! QA 2\nby 2027-01-15", busy=[
    (date(2024, 1, 1), date(2027, 12, 31), "Eterno · QA")])
dl["fits_wait"] = sched_case("A 2\n! QA 2\nby 2027-01-08", busy=[
    (date(2027, 1, 4), date(2027, 1, 5), "Otro · QA")])

# --- plan_records (I-P1-6: stored stage dicts, E3-P1-2) -------------------------------------
stages_r, tasks_r = plan_records(s_mar, "p-globex", "Backlog")
ids_r = [s["id"] for s in stages_r]
assert all(ID_RE.match(i) for i in ids_r) and len(set(ids_r)) == len(ids_r)
o["records"] = {
    "project_id": "p-globex", "phase": "Backlog", "id_pattern": ID_RE.pattern,
    "stages": [{k: v for k, v in s.items() if k != "id"} for s in stages_r],
    "stage_keys": [list(s) for s in stages_r],
    "tasks": [{"title": t.title, "project_id": t.project_id, "phase": t.phase,
               "start_date": t.start_date, "due_date": t.due_date,
               "stage_index": ids_r.index(t.stage),
               "priority": t.priority, "milestone": t.milestone, "created": t.created}
              for t in tasks_r],
    # read back by the stage loader as amended by LLR-5828.2: each record is its own result
    "loader_unchanged": all(normalise_stage_entry_solo(s) == s for s in stages_r),
    # the same records under the shipped loader (the baseline): the solo QA loses its key
    "shipped_loader_unchanged": all(models.normalise_stage_entry(s) == s for s in stages_r),
    "all_dicts": all(type(s) is dict for s in stages_r),
    "empty": [len(x) for x in plan_records(SimpleNamespace(rows=()), "p", "Backlog")]}
late_stages, late_tasks = plan_records(s_feb, "p-globex", "Backlog")
o["records"]["late"] = {
    "first_stage": {k: v for k, v in late_stages[0].items() if k != "id"},
    "states": sorted({s["state"] for s in late_stages}), "today": TODAY.isoformat()}
uniq = set()
for _ in range(1000):
    st_r, _t = plan_records(s_mar, "p", "Backlog")
    uniq.add(len({s["id"] for s in st_r}) == len(st_r))
o["records"]["ids_unique_1000_runs"] = uniq == {True}

# --- Stage.solo in the model --------------------------------------------------------------
sm = o["solo_model"] = {}
raw_solo = {"id": "s1", "name": "QA", "start": "2027-02-08", "end": "2027-02-12",
            "state": "planned", "closed": None, "solo": True}
sm["stored_with_solo"] = normalise_stage_entry_solo(raw_solo)
sm["stored_with_solo_keys"] = list(normalise_stage_entry_solo(raw_solo))
sm["stored_without_solo_keys"] = list(normalise_stage_entry_solo(
    {k: v for k, v in raw_solo.items() if k != "solo"}))
sm["shipped_drops_solo_keys"] = list(models.normalise_stage_entry(raw_solo))
sm["hostile"] = [{"value": v, "solo": bool(normalise_stage_entry_solo(
    dict(raw_solo, solo=v)).get("solo"))} for v in
    (True, "true", 1, 1.0, "yes", None, [], {}, False, [True])]
sm["stage_fields"] = [f.name for f in dataclasses.fields(StageP1)]
sm["stage_fields_shipped"] = [f.name for f in dataclasses.fields(models.Stage)]
sm["positional"] = dataclasses.asdict(StageP1("s1", "A", "2026-12-01", "2026-12-02", "done",
                                              "2026-12-02"))
sm["form_keep"] = {
    "stored": [dict(raw_solo), {"id": "s2", "name": "Docs", "start": None, "end": None,
                                "state": "planned", "closed": None}],
    "payload": [{"id": "s1", "name": "QA final", "start": "2027-02-08", "end": "2027-02-12",
                 "state": "planned", "closed": None},
                {"id": "a1b2c3d4", "name": "Nueva", "start": None, "end": None,
                 "state": "planned", "closed": None}]}
sm["form_keep"]["result"] = apply_project_stages_solo(sm["form_keep"]["stored"],
                                                      sm["form_keep"]["payload"])
sm["form_keep"]["explicit_false"] = apply_project_stages_solo(
    sm["form_keep"]["stored"], [dict(sm["form_keep"]["payload"][0], solo=False)])
# the shipped board round trip drops the key (baseline evidence for TC RED on base)
tmp = Path(tempfile.mkdtemp(prefix="incp1-board-")) / "board.json"
raw_board = {"phases": ["Backlog", "Doing", "Done"],
             "projects": [{"id": "p1", "name": "App", "stages": [raw_solo]}], "tasks": []}
tmp.write_text(json.dumps(raw_board, indent=2, ensure_ascii=False), encoding="utf-8")
shipped = models.Board.load(tmp)
shipped.save()
saved = json.loads(tmp.read_text(encoding="utf-8"))
sm["shipped_round_trip_stage"] = saved["projects"][0]["stages"][0]
sm["proposed_round_trip_stage"] = normalise_stages_solo(raw_board["projects"][0]["stages"])[0]
plain_board = {"phases": ["Backlog", "Doing", "Done"],
               "projects": [{"id": "p1", "name": "App", "stages": [
                   {k: v for k, v in raw_solo.items() if k != "solo"}]}], "tasks": []}
tmp.write_text(json.dumps(plain_board, indent=2, ensure_ascii=False), encoding="utf-8")
models.Board.load(tmp).save()            # the app's own bytes first
before = tmp.read_bytes()
models.Board.load(tmp).save()
sm["no_solo_bytes_kept_shipped"] = tmp.read_bytes() == before
sm["no_solo_saved_stage_keys"] = list(json.loads(before)["projects"][0]["stages"][0])

# --- performance cases (R-E3-B8-6; parameters and results only, timings printed, never stored) --
def best_of_3(fn):
    best, res = None, None
    for _ in range(3):
        t0 = time.perf_counter()
        res = fn()
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return best, res


perf_steps = "\n".join(("! " if k % 2 else "") + f"Etapa {k} 5" for k in range(32))
perf_busy = [(TODAY + timedelta(days=3 + 7 * k), TODAY + timedelta(days=5 + 7 * k),
              f"Proyecto {k} · QA") for k in range(200)]
o["performance"] = {
    "read_plan": {"lines": len(big_lines), "chars": len(big), "threshold_seconds": 1.0},
    "schedule": {"steps": 32, "solo_steps": 16, "size": 5, "busy_intervals": len(perf_busy),
                 "busy_first": [iso(perf_busy[0][0]), iso(perf_busy[0][1])],
                 "busy_last": [iso(perf_busy[-1][0]), iso(perf_busy[-1][1])],
                 "deadline_word": "by +52w", "threshold_seconds": 0.2},
    "finished": {"stages": 5000, "span": ["2006-12-18", "2026-12-18"], "threshold_seconds": 1.0}}
pp = read_plan(perf_steps + "\nby +52w", TODAY)
psz = [size_of(s, [], "x") for s in pp.steps]
sched_seconds, psc = best_of_3(lambda: schedule(pp.steps, psz, perf_busy, CAL, TODAY, pp.deadline))
o["performance"]["schedule"]["result"] = {
    "fits": psc.fits, "short": psc.short, "latest_start": iso(psc.latest_start),
    "first_end": iso(psc.rows[0].end), "finish": iso(max(r.end for r in psc.rows))}

# the bound cases of the fit and the late search (E3-P1-4's two runs)
fit_text = "\n".join(f"Etapa {k} 52w" for k in range(15)) + "\n! QA 1\nby +1040w"
fit_busy = [(date(2042, 6, 1), date(2051, 12, 31), "Otro · QA")]
pfit = read_plan(fit_text, TODAY)
fit_seconds, fsc = best_of_3(lambda: schedule(
    pfit.steps, [size_of(s, [], "x") for s in pfit.steps], fit_busy, CAL, TODAY, pfit.deadline))
late_text = "\n".join(f"Etapa {k} 52w" for k in range(31)) + "\n! QA 52w\nby +52w"
late_busy = [(date(1990, 1, 1), date(2059, 12, 31), "Eterno · QA")]
plate = read_plan(late_text, TODAY)
late_seconds, lsc = best_of_3(lambda: schedule(
    plate.steps, [size_of(s, [], "x") for s in plate.steps], late_busy, CAL, TODAY,
    plate.deadline))
for key, text, busy, res, p_ in (("schedule_fit", fit_text, fit_busy, fsc, pfit),
                                 ("schedule_late", late_text, late_busy, lsc, plate)):
    o["performance"][key] = {
        "text_lines": text.count("\n") + 1, "steps": len(p_.steps),
        "deadline": iso(p_.deadline), "busy": [[iso(a), iso(b), lab] for a, b, lab in busy],
        "threshold_seconds": 0.2,
        "result": {"fits": res.fits, "short": res.short, "latest_start": iso(res.latest_start),
                   "first_day": iso(res.earliest), "finish": iso(max(r.end for r in res.rows)),
                   "window": [iso(res.window[0]), iso(res.window[1]), res.window[2]]}}

# one keystroke's engine cost: 32 steps sized against 5,000 finished stages (the index built
# once beforehand, untimed) and laid with 200 busy intervals and a deadline (R-E3-B8-6)
VOCAB = ("Descubrimiento", "Diseño", "Desarrollo", "Integración", "QA", "Capacitación",
         "Lanzamiento", "Estrategia")
hist = SimpleNamespace(projects=[project(f"h{k}", f"Histórico {k}", [
    {"id": f"s{j}", "name": f"{VOCAB[(k + j) % len(VOCAB)]} fase {j}",
     "start": (date(2025, 1, 6) + timedelta(days=7 * ((k * 32 + j) % 90))).isoformat(),
     "state": "done",
     "closed": (date(2025, 1, 6) + timedelta(days=7 * ((k * 32 + j) % 90) + 2 + (k + j) % 12)
                ).isoformat()} for j in range(32)]) for k in range(157)])
hist_index = finished_stages([("historico", "Histórico", hist, CAL)])[:5000]
key_text = "\n".join(("! " if k % 2 else "") + f"{VOCAB[k % len(VOCAB)]} {k} ~"
                      for k in range(32)) + "\nby +52w"
pkey = read_plan(key_text, TODAY)


def keystroke():
    sizes = [size_of(s, hist_index, "historico") for s in pkey.steps]
    return sizes, schedule(pkey.steps, sizes, perf_busy, CAL, TODAY, pkey.deadline)


key_seconds, (ksz, ksc) = best_of_3(keystroke)
o["performance"]["keystroke"] = {
    "steps": len(pkey.steps), "solo_steps": sum(s.solo for s in pkey.steps),
    "finished": len(hist_index), "busy_intervals": len(perf_busy), "deadline_word": "by +52w",
    "threshold_seconds": 0.05,
    "result": {"rungs": sorted({z.rung for z in ksz}), "days": [z.days for z in ksz],
               "fits": ksc.fits, "short": ksc.short, "latest_start": iso(ksc.latest_start),
               "finish": iso(max(r.end for r in ksc.rows))}}

perf_fin = SimpleNamespace(projects=[project(f"f{k}", f"P{k}", [
    {"id": f"s{j}", "name": f"Etapa {j}", "start": "2006-12-18", "state": "done",
     "closed": "2026-12-18"} for j in range(32)]) for k in range(157)])
fin_seconds, pf = best_of_3(lambda: finished_stages([("largo", "Largo", perf_fin, CAL)]))
o["performance"]["finished"]["result_count"] = len(pf)

# the bisection against a scan of the whole window, over every schedule example above and
# random plans (fixed seed): equal results are the evidence that a later start never ends
# earlier on these inputs (R-E3-B8-6); a difference is printed and counted
import random  # noqa: E402
rng = random.Random(5826)
checked = diff = 0
first_diff = None


def check(steps, sizes, busy, today, deadline):
    global checked, diff, first_diff
    a = schedule(steps, sizes, busy, CAL, today, deadline)
    b = schedule(steps, sizes, busy, CAL, today, deadline, linear=True)
    checked += 1
    ka = (a.fits, a.latest_start, [(r.start, r.end) for r in a.rows])
    kb = (b.fits, b.latest_start, [(r.start, r.end) for r in b.rows])
    if ka != kb:
        diff += 1
        first_diff = first_diff or {"steps": [(s.name, s.solo, s.alongside) for s in steps],
                                    "sizes": [z.days for z in sizes], "deadline": iso(deadline),
                                    "bisection": iso(a.latest_start), "scan": iso(b.latest_start)}


for txt in (OWNER_TEXT + "\nby mar 26", OWNER_TEXT + "\nby feb 26"):
    p_ = read_plan(txt, TODAY)
    check(p_.steps, [size_of(s, FINISHED, "desarrollo") for s in p_.steps],
          busy_solo(board_of("Desarrollo"), "p-globex", TODAY), TODAY, p_.deadline)
for _ in range(400):
    lines = []
    for k in range(rng.randint(1, 8)):
        marks = ("! " if rng.random() < 0.5 else "") + ("| " if k and rng.random() < 0.3 else "")
        lines.append(f"{marks}S{k} {rng.randint(1, 12)}")
    p_ = read_plan("\n".join(lines), TODAY)
    busy = []
    for _b in range(rng.randint(0, 6)):
        a0 = TODAY + timedelta(days=rng.randint(-20, 120))
        busy.append((a0, a0 + timedelta(days=rng.randint(0, 15)), f"B{_b} · QA"))
    check(p_.steps, [size_of(s, [], "x") for s in p_.steps], busy, TODAY,
          TODAY + timedelta(days=rng.randint(-30, 160)))
o["schedule"]["bisection_check"] = {"cases": checked, "differ": diff, "first_diff": first_diff}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False)[:2000])
print(f"\nreference timings (not stored, best of 3): read_plan 100k lines {big_seconds:.3f} s; "
      f"schedule perf case {sched_seconds:.3f} s ({psc.tries} layouts); "
      f"schedule_fit {fit_seconds:.3f} s ({fsc.tries} layouts); "
      f"schedule_late {late_seconds:.3f} s ({lsc.tries} layouts); "
      f"keystroke (size_of x32 + schedule) {key_seconds:.3f} s ({ksc.tries} layouts); "
      f"finished 5,024 stages {fin_seconds:.3f} s; bisection check {checked} cases, {diff} differ")
print(f"wrote {out}")
