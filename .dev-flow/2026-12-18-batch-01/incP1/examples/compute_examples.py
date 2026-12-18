"""Compute the Plan engine examples quoted in incP1/01-requirements.md (US-5804..US-5807).

Mirrors the rules this increment requires (the shipped tree has no `taskboard/plan.py` and its
stage loader drops a stored `solo` key):

* `read_plan(text, today)`: the line grammar — stage lines with an optional size word (`3`,
  `3d`, `2w`), the leading marks `!` (solo) and `|` (alongside), `- task` lines, the `by <day>`
  deadline read through the shipped `dates.read_date_word`, blank lines; every refusal as a
  `(line_no, message)` problem, the stage notices taken from the shipped project form
  (`modals.STAGE_NO_NAME`, `modals.STAGE_NAME_TOO_LONG`, `modals.STAGES_TOO_MANY`) and the
  deadline refusal built by the shipped `dates.refusal_notice`;
* the words of a name and the sizing ladder (typed, similar, board, default) with the median
  rule, over the finished stages of the round's three boards (their real working days, start
  through the closed day, on each board's calendar);
* `busy_solo`, `schedule` (sequence, alongside, solo slots, the deadline laid back or planned
  from today with `short` and the day it should have started) and `plan_records`;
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
SCAN_BACK = 520                                # working days searched for "should have started"
WORD_MIN = 2
PLAN_STOP = ("al", "con", "lo", "sin", "unas", "unos")     # added to the shipped suggest.STOP
STOP_WORDS = tuple(sorted(set(suggest.STOP) | set(PLAN_STOP)))

NO_NAME = modals.STAGE_NO_NAME
NAME_LONG = modals.STAGE_NAME_TOO_LONG
STAGES_MANY = modals.STAGES_TOO_MANY
NOT_SIZE = "Not a size — use 3, 3d or 2w; a name that ends in a number needs a size after it."
SIZE_RANGE = f"A size takes 1 to {SIZE_MAX} working days."
BAR_FIRST = '"|" runs alongside the stage above, and there is none.'
TASK_FIRST = "A task needs a stage above it."
TASK_LONG = f"A task title takes at most {TASK_TITLE_MAX} characters."
TASKS_MANY = f"Too many tasks — a plan adds at most {TASKS_MAX}."
DEADLINE_TWICE = "The deadline is already set on line {line}."

SIZE_RE = re.compile(r"([0-9]{1,4})([dDwW]?)")
SIZE_LIKE_RE = re.compile(r"[+-]?[0-9]")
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
        i, solo, alongside = 0, False, False
        while i < len(body) and (body[i] in "!|" or body[i].isspace()):
            solo = solo or body[i] == "!"
            alongside = alongside or body[i] == "|"
            i += 1
        toks = body[i:].split()
        size = None
        problem = None
        if toks:
            m = SIZE_RE.fullmatch(toks[-1])
            if m:
                n = int(m[1]) * (WEEK_DAYS if m[2].lower() == "w" else 1)
                if not 1 <= n <= SIZE_MAX:
                    problem = SIZE_RANGE
                size, toks = n, toks[:-1]
            elif SIZE_LIKE_RE.match(toks[-1]):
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
    board: str
    days: int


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
    for board_name, board, cal in boards:
        for p in board.projects:
            for st in project_stages_solo(p):
                if st.state != "done":
                    continue
                s, c = models.parse_iso(st.start), models.parse_iso(st.closed)
                if s is None or c is None or c < s:
                    continue
                n = real_days(s, c, cal)
                if n > SIZE_MAX:
                    continue
                out.append(Finished(p.name, st.name, board_name, n))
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


def size_of(step, finished, board_name):
    if step.size is not None:
        return Size(step.size, False, "typed", ())
    ws = words(step.name)
    similar = tuple(f for f in finished if ws & words(f.stage)) if ws else ()
    if similar:
        return Size(median([f.days for f in similar]), True, "similar", similar)
    own = tuple(f for f in finished if f.board == board_name)
    if own:
        return Size(median([f.days for f in own]), True, "board", own)
    return Size(DEFAULT_DAYS, True, "default", ())


def size_json(z):
    return {"days": z.days, "estimated": z.estimated, "rung": z.rung,
            "basis": [[f.project, f.stage, f.board, f.days] for f in z.basis]}


def busy_solo(board, project_id, today):
    out = []
    for p in board.projects:
        if p.id == project_id or p.archived:
            continue
        for st in project_stages_solo(p):
            if not st.solo or st.state == "done":
                continue
            s, e = models.parse_iso(st.start), models.parse_iso(st.end)
            if s is None or e is None or e < today:
                continue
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


def schedule(steps, sizes, busy, cal, today, deadline, first_override=None):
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
    tries = 0
    if finish <= limit:
        s = l0
        while True:
            tries += 1
            laid = _layout(steps, sizes, blocks, cal, s)
            if max(r.end for r in laid) <= limit:
                return SimpleNamespace(rows=tuple(laid), fits=True, latest_start=s, short=0,
                                       limit=limit, earliest=earliest, tries=tries, l0=l0)
            s = dates.add_workdays(s, -1, cal)
    short = dates.workdays_between(limit, finish, cal)
    s = min(l0, dates.add_workdays(earliest, -1, cal))
    found = None
    for _ in range(SCAN_BACK):
        tries += 1
        laid = _layout(steps, sizes, blocks, cal, s)
        if max(r.end for r in laid) <= limit:
            found = s
            break
        s = dates.add_workdays(s, -1, cal)
    return SimpleNamespace(rows=tuple(rows), fits=False, latest_start=found, short=short,
                           limit=limit, earliest=earliest, tries=tries, l0=l0)


def sched_json(sc):
    return {"rows": [{"name": r.step.name, "line_no": r.step.line_no, "days": r.size.days,
                      "estimated": r.size.estimated, "solo": r.step.solo,
                      "alongside": r.step.alongside, "start": iso(r.start), "end": iso(r.end),
                      "wait": r.wait, "behind": r.behind} for r in sc.rows],
            "fits": sc.fits, "latest_start": iso(sc.latest_start), "short": sc.short,
            "limit": iso(sc.limit), "first_day": iso(sc.earliest),
            "finish": iso(max(r.end for r in sc.rows)) if sc.rows else None}


def plan_records(sc, project_id, phase):
    stages, tasks, used = [], [], set()
    for r in sc.rows:
        sid = models._new_id()
        while sid in used:
            sid = models._new_id()
        used.add(sid)
        stages.append(StageP1(sid, r.step.name, iso(r.start), iso(r.end), "planned", None,
                              r.step.solo))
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


ROUND = [(name, board_of(name), CAL) for name in BOARDS]
FINISHED = finished_stages(ROUND)

OWNER_TEXT = ("Descubrimiento\nDiseño\n  - Mockups\n  - Revisión con Globex\nDesarrollo 3w\n"
              "| Integración con SAP\n! QA\nCapacitación\nLanzamiento 2")


def run(text, board="Desarrollo", pid="p-globex", today=TODAY, busy=None, cal=CAL,
        first_override=None):
    p = read_plan(text, today)
    sizes = [size_of(s, FINISHED, board) for s in p.steps]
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
o["finished"] = {"round": [[f.project, f.stage, f.board, f.days] for f in FINISHED]}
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
         "closed": "2026-12-01"}]),
    project("e2", "Archivado", [
        {"id": "x1", "name": "Archivada", "start": "2026-11-02", "end": "2026-11-06",
         "state": "done", "closed": "2026-11-06"}], archived=True),
    project("e3", "Hostil", "no es una lista")])
o["finished"]["edge"] = [[f.project, f.stage, f.board, f.days]
                         for f in finished_stages([("Bordes", EDGE, CAL)])]
o["finished"]["edge_input"] = [[s["id"], s["name"], s.get("start"), s.get("closed"), s["state"]]
                               for s in EDGE.projects[0].stages]
o["finished"]["edge_closed_260"] = EDGE.projects[0].stages[6]["closed"]
o["finished"]["edge_closed_261"] = EDGE.projects[0].stages[7]["closed"]
US = board_cal(("MX", "US"))
o["finished"]["calendar_per_board"] = {
    "stage": ["2027-01-11", "2027-01-22"],
    "mx_days": real_days(date(2027, 1, 11), date(2027, 1, 22), CAL),
    "mx_us_days": real_days(date(2027, 1, 11), date(2027, 1, 22), US),
    "boards": [[f.board, f.days] for f in finished_stages([
        ("Solo MX", SimpleNamespace(projects=[project("m", "M", [
            {"id": "m1", "name": "Pruebas", "start": "2027-01-11", "state": "done",
             "closed": "2027-01-22"}])]), CAL),
        ("MX y US", SimpleNamespace(projects=[project("u", "U", [
            {"id": "u1", "name": "Pruebas", "start": "2027-01-11", "state": "done",
             "closed": "2027-01-22"}])]), US)])]}

lad = o["ladder"] = {}
owner_plan = read_plan(OWNER_TEXT, TODAY)
lad["owner"] = [{"name": s.name, **size_json(size_of(s, FINISHED, "Desarrollo"))}
                for s in owner_plan.steps]
for key, name, board in (("board_rung", "Pruebas con usuarios", "Desarrollo"),
                         ("default_rung", "Cotizar mudanza", "Operación"),
                         ("no_words", "De la", "Desarrollo"),
                         ("accent_case", "DISENO", "Comercial"),
                         ("other_board_similar", "Estrategia digital", "Operación")):
    st = Step(name, 1, None, False, False, (), ())
    lad[key] = {"name": name, "board": board, **size_json(size_of(st, FINISHED, board))}
lad["typed"] = {"name": "Desarrollo", **size_json(size_of(
    Step("Desarrollo", 1, 15, False, False, (), ()), FINISHED, "Desarrollo"))}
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
        stage("y7", "Solo hoy", "12-14", "12-18", "active", solo=True)]),
    project("b2", "Archivado", [stage("v1", "Solo archivado", "12-21", "12-23", "planned",
                                      solo=True)], archived=True)])
o["busy_solo"]["edge"] = [[iso(s), iso(e), lab] for s, e, lab in
                          busy_solo(BUSY_EDGE, "plan", TODAY)]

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

# --- plan_records ---------------------------------------------------------------------------
stages_r, tasks_r = plan_records(s_mar, "p-globex", "Backlog")
assert all(ID_RE.match(s.id) for s in stages_r) and len({s.id for s in stages_r}) == len(stages_r)
o["records"] = {
    "project_id": "p-globex", "phase": "Backlog", "id_pattern": ID_RE.pattern,
    "stages": [{k: v for k, v in dataclasses.asdict(s).items() if k != "id"} for s in stages_r],
    "tasks": [{"title": t.title, "project_id": t.project_id, "phase": t.phase,
               "start_date": t.start_date, "due_date": t.due_date,
               "stage_index": [s.id for s in stages_r].index(t.stage),
               "priority": t.priority, "milestone": t.milestone, "created": t.created}
              for t in tasks_r],
    "loader_unchanged": all(
        normalise_stage_entry_solo({k: v for k, v in dataclasses.asdict(s).items()
                                    if k != "solo" or v}) ==
        {k: v for k, v in dataclasses.asdict(s).items() if k != "solo" or v}
        for s in stages_r),
    "empty": [len(x) for x in plan_records(SimpleNamespace(rows=()), "p", "Backlog")]}
late_stages, late_tasks = plan_records(s_feb, "p-globex", "Backlog")
o["records"]["late"] = {
    "first_stage": {k: v for k, v in dataclasses.asdict(late_stages[0]).items() if k != "id"},
    "states": sorted({s.state for s in late_stages}), "today": TODAY.isoformat()}
uniq = set()
for _ in range(1000):
    st_r, _t = plan_records(s_mar, "p", "Backlog")
    uniq.add(len({s.id for s in st_r}) == len(st_r))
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

# --- performance case (parameters only; timings are printed, never stored) ----------------
perf_steps = "\n".join(("! " if k % 2 else "") + f"Etapa {k} 5" for k in range(32))
perf_busy = [(TODAY + timedelta(days=3 + 7 * k), TODAY + timedelta(days=5 + 7 * k),
              f"Proyecto {k} · QA") for k in range(200)]
o["performance"] = {
    "read_plan": {"lines": len(big_lines), "chars": len(big), "threshold_seconds": 1.0},
    "schedule": {"steps": 32, "solo_steps": 16, "size": 5, "busy_intervals": len(perf_busy),
                 "busy_first": [iso(perf_busy[0][0]), iso(perf_busy[0][1])],
                 "busy_last": [iso(perf_busy[-1][0]), iso(perf_busy[-1][1])],
                 "deadline_word": "by +52w", "threshold_seconds": 2.0},
    "finished": {"stages": 5000, "span": ["2006-12-18", "2026-12-18"], "threshold_seconds": 1.0}}
pp = read_plan(perf_steps + "\nby +52w", TODAY)
psz = [size_of(s, [], "x") for s in pp.steps]
t0 = time.perf_counter()
psc = schedule(pp.steps, psz, perf_busy, CAL, TODAY, pp.deadline)
sched_seconds = time.perf_counter() - t0
o["performance"]["schedule"]["result"] = {
    "fits": psc.fits, "short": psc.short, "latest_start": iso(psc.latest_start),
    "first_end": iso(psc.rows[0].end), "finish": iso(max(r.end for r in psc.rows))}
perf_fin = SimpleNamespace(projects=[project(f"f{k}", f"P{k}", [
    {"id": f"s{j}", "name": f"Etapa {j}", "start": "2006-12-18", "state": "done",
     "closed": "2026-12-18"} for j in range(32)]) for k in range(157)])
t0 = time.perf_counter()
pf = finished_stages([("Largo", perf_fin, CAL)])
fin_seconds = time.perf_counter() - t0
o["performance"]["finished"]["result_count"] = len(pf)

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False)[:2000])
print(f"\nreference timings (not stored): read_plan 100k lines {big_seconds:.3f} s; "
      f"schedule perf case {sched_seconds:.3f} s ({psc.tries} layouts); "
      f"finished 5,024 stages {fin_seconds:.3f} s")
print(f"wrote {out}")
