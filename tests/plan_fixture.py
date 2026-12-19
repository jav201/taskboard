"""Shared seams for incP1's tests (batch 2026-12-18-batch-01 · US-5804..US-5807): the Plan
engine `taskboard.plan` and `Stage.solo`.

Every expected value is read from `incP1/examples/examples.json` (`EX`), never retyped. The
inputs the examples do not store (the round's three boards, the edge boards, the generated long
texts and the timed cases' inputs) are rebuilt here as `incP1/examples/compute_examples.py`
built them; each input the examples measure (a line or character count, the first and last busy
interval) is checked against them before it is used.

`taskboard.plan` does not exist on the base tree. It is reached lazily (`plan(name)` inside each
test body, never at import or in a pytest fixture), so every file collects on base and each node
fails RED there on its own.

TODAY is Friday 2026-12-18 (`EX["today"]`). The engine reads no clock, so TODAY is passed in. The
calendar is weekend {5, 6} plus Mexico's national holidays (`EX["calendar"]`), built with the
shipped `models._board_holidays` the way `models.board_calendar` builds it, minus its clock read.

Boards are in memory: `models.Board` over `models.Project` values whose `stages` hold the RAW
stored dicts (what a board file holds), so the engine can only read them through the stage loader
(`models.project_stages`), as LLR-5822.5 requires; a hostile stored value reaches it as stored.
"""
from __future__ import annotations

import copy
import gc
import importlib
import json
import platform
import time
from datetime import date, timedelta
from pathlib import Path

from taskboard import dates, models

_REPO = Path(__file__).resolve().parents[1]
EX_PATH = (_REPO / ".dev-flow" / "2026-12-18-batch-01" / "incP1" / "examples"
           / "examples.json")
EX = json.loads(EX_PATH.read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])
assert TODAY.strftime("%A") == EX["today_weekday"], "TODAY must be the examples' Friday"
ONE = timedelta(days=1)
PLAN_PROJECT = EX["records"]["project_id"]          # the round's stageless Portal Globex
PHASE = EX["records"]["phase"]


def ex(*path):
    """One committed expected value, by its path in `examples.json` (a deep copy)."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def plan(name: str):
    """`taskboard.plan.<name>`, reached inside the test body."""
    return need("taskboard.plan", name)


def day(text):
    return None if text is None else date.fromisoformat(text)


def iso(d):
    return None if d is None else d.isoformat()


# --------------------------------------------------------------------------- #
# the calendars (weekend {5, 6} + national holidays, as models.board_calendar)
# --------------------------------------------------------------------------- #
def calendar(codes=("MX",)) -> dates.Calendar:
    return dates.Calendar(holidays=models._board_holidays(tuple(codes), (), (), TODAY.year))


CAL = calendar(("MX",))
CAL_MX_US = calendar(("MX", "US"))
# the calendar is an input the examples state: a different holiday set would move every date
assert sorted(d.isoformat() for d in CAL.holidays
              if date(2026, 8, 1) <= d <= date(2027, 4, 30)) == \
    EX["calendar"]["holidays_2026_08_to_2027_04"], "the MX calendar differs from the examples'"


# --------------------------------------------------------------------------- #
# boards in memory (raw stored stages, read by the engine through the loader)
# --------------------------------------------------------------------------- #
def _rd(md):
    """The round's month-day shorthand: January to March are 2027, the rest 2026."""
    if md is None:
        return None
    m, d = md.split("-")
    return f"{2027 if m in ('01', '02', '03') else 2026}-{m}-{d}"


def stage(sid, name, start, end, state, closed=None, solo=False) -> dict:
    """One stored stage of the round, dates in the round's shorthand."""
    rec = {"id": sid, "name": name, "start": _rd(start), "end": _rd(end), "state": state,
           "closed": _rd(closed)}
    if solo:
        rec["solo"] = True
    return rec


def project(pid, name, stages, archived=False) -> dict:
    return {"id": pid, "name": name, "archived": archived, "stages": stages}


def board(projects) -> models.Board:
    """A board in memory: each project a `models.Project` holding its stored stages raw."""
    return models.Board(
        [models.Project(name=p["name"], id=p["id"], archived=p["archived"],
                        stages=copy.deepcopy(p["stages"])) for p in projects],
        [], Path("in-memory-board.json"))


# the round's three boards (`prototypes/plan/common.py`, as the examples' generator holds them)
ROUND = {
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
        project(PLAN_PROJECT, "Portal Globex", []),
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
# the registry ids the caller passes (I-P1-3 as amended by E3-P1-6); `ladder.*.board_key`
KEYS = {"Desarrollo": "desarrollo", "Comercial": "comercial", "Operación": "operacion"}
DEV_KEY = KEYS["Desarrollo"]


def round_boards():
    """`(board key, board name, Board, Calendar)` per board, as P2 passes them."""
    return [(KEYS[name], name, board(projects), CAL) for name, projects in ROUND.items()]


def dev_board() -> models.Board:
    return board(ROUND["Desarrollo"])


# the stored ends of `finished.edge_input`'s first rows (the examples keep only their start and
# closed day; `w4` `Sin cierre` needs its end so that reading the end for a missing closed day
# would list it, LLR-5822.3's NC); `w7`..`w9` store no end, `w10`..`w14` are in `edge_dates_input`
_EDGE_ENDS = {"w1": "2026-12-06", "w2": "2026-12-11", "w3": "2026-12-11", "w4": "2026-12-11",
              "w5": "2026-12-11", "w6": "2026-12-01"}


def edge_board() -> models.Board:
    """`finished.edge_input` (+ the ends above and the edge-day ends of `edge_dates_input`), an
    archived project and a project whose stored `stages` is not a list."""
    ends = dict(_EDGE_ENDS)
    ends.update({row[0]: row[3] for row in EX["finished"]["edge_dates_input"]})
    rows = [{"id": sid, "name": name, "start": start, "end": ends.get(sid), "state": state,
             "closed": closed}
            for sid, name, start, closed, state in EX["finished"]["edge_input"]]
    return board([
        project("e1", "Bordes", rows),
        project("e2", "Archivado", [{"id": "x1", "name": "Archivada", "start": "2026-11-02",
                                     "end": "2026-11-06", "state": "done",
                                     "closed": "2026-11-06"}], archived=True),
        project("e3", "Hostil", "no es una lista")])


EDGE_KEY, EDGE_NAME = "bordes", "Bordes"


def busy_edge_projects() -> list[dict]:
    """The busy_solo edge board: the plan's own project, one open project with every kind
    of solo stage (in reach, done, overdue active, endless, not solo, `"true"`, today,
    planned past its dates, out of reach, at the reach limit, the edge days) and an
    archived project."""
    latest = day(EX["busy_solo"]["reach"]["latest"])
    return [
        project("plan", "El plan", [stage("z0", "Propio", "12-21", "12-22", "planned",
                                          solo=True)]),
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
             "end": iso(latest + ONE), "solo": True},
            {"id": "y10", "name": "Solo al límite", "start": "2026-12-21", "state": "planned",
             "end": iso(latest), "solo": True},
            {"id": "y11", "name": "Solo borde fin", "start": "2026-12-21", "state": "planned",
             "end": iso(date.max), "solo": True},
            {"id": "y12", "name": "Solo borde inicio", "start": iso(date.min), "state": "active",
             "end": "2026-12-23", "solo": True}]),
        project("b2", "Archivado", [stage("v1", "Solo archivado", "12-21", "12-23", "planned",
                                          solo=True)], archived=True)]


BUSY_EDGE_PLAN = "plan"


# --------------------------------------------------------------------------- #
# the grammar, read through the product
# --------------------------------------------------------------------------- #
def read(text: str, today: date = TODAY):
    return plan("read_plan")(text, today)


def step_json(s) -> dict:
    return {"name": s.name, "line_no": s.line_no, "size": s.size, "solo": s.solo,
            "alongside": s.alongside, "tasks": list(s.tasks), "task_lines": list(s.task_lines)}


def plan_json(p) -> dict:
    """A `PlanText` in the examples' shape."""
    return {"steps": [step_json(s) for s in p.steps], "deadline": iso(p.deadline),
            "deadline_line": p.deadline_line, "problems": [list(x) for x in p.problems]}


def one(line: str, prefix: str = "") -> dict:
    """What `read_plan` makes of `line` read after `prefix` (the examples' row shape): the
    step read at its line, or the problem recorded there."""
    p = read(prefix + line)
    n = prefix.count("\n") + 1
    st = [s for s in p.steps if s.line_no == n]
    pr = [m for ln, m in p.problems if ln == n]
    return {"line": line, "name": st[0].name if st else None,
            "size": st[0].size if st else None, "solo": st[0].solo if st else None,
            "alongside": st[0].alongside if st else None, "problem": pr[0] if pr else None}


# --------------------------------------------------------------------------- #
# finished stages, sizes, schedules, in the examples' shapes
# --------------------------------------------------------------------------- #
def fin_json(f) -> list:
    return [f.project, f.stage, f.board, f.days, f.board_key]


def size_json(z) -> dict:
    return {"days": z.days, "estimated": z.estimated, "rung": z.rung,
            "basis": [fin_json(f) for f in z.basis]}


def ladder_want(row: dict) -> dict:
    return {k: row[k] for k in ("days", "estimated", "rung", "basis")}


def step(name, size=None, solo=False, alongside=False, line_no=1):
    """A `Step` built by its pinned fields (I-P1-1), for the ladder's layer-0 calls."""
    return plan("Step")(name=name, line_no=line_no, size=size, solo=solo, alongside=alongside,
                        tasks=(), task_lines=())


def busy(rows) -> list:
    """Busy intervals `(start, end, label)` from the examples' `[iso, iso, label]` rows."""
    return [(day(a), day(b), label) for a, b, label in rows]


def busy_json(intervals) -> list:
    return [[iso(a), iso(b), label] for a, b, label in intervals]


SCHED_KEYS = ("rows", "fits", "latest_start", "short", "finish")


def sched_json(sc) -> dict:
    """A `Schedule` in the examples' shape (the keys the engine returns; `finish` is the
    latest row end)."""
    return {"rows": [{"name": r.step.name, "line_no": r.step.line_no, "days": r.size.days,
                      "estimated": r.size.estimated, "solo": r.step.solo,
                      "alongside": r.step.alongside, "start": iso(r.start), "end": iso(r.end),
                      "wait": r.wait, "behind": r.behind} for r in sc.rows],
            "fits": sc.fits, "latest_start": iso(sc.latest_start), "short": sc.short,
            "finish": iso(max(r.end for r in sc.rows)) if sc.rows else None}


def sched_want(example: dict) -> dict:
    return {k: example[k] for k in SCHED_KEYS}


def lay(text: str, busy_rows=(), today: date = TODAY, cal=CAL):
    """The examples' `sched_case` route: read the text, size each step with no history
    (typed, else the default), lay it against `busy_rows`."""
    p = read(text, today)
    sizes = [plan("size_of")(s, [], "x") for s in p.steps]
    return plan("schedule")(p.steps, sizes, busy(busy_rows), cal, today, p.deadline)


def lay_case(example: dict):
    return lay(example["text"], example["busy"], day(example["today"]))


def owner_sizes(steps):
    """The owner's sizes as `ladder.owner` gives them (`Size` by its pinned fields), so a
    schedule case does not lean on the ladder."""
    rows = EX["ladder"]["owner"]
    assert [s.name for s in steps] == [r["name"] for r in rows]
    Size = plan("Size")
    return [Size(days=r["days"], estimated=r["estimated"], rung=r["rung"], basis=())
            for r in rows]


def owner_schedule(text: str | None = None):
    """The owner's text laid with `ladder.owner`'s sizes against `busy_solo.round`."""
    p = read(EX["grammar"]["owner"]["text"] if text is None else text)
    return plan("schedule")(p.steps, owner_sizes(p.steps), busy(EX["busy_solo"]["round"]),
                            CAL, TODAY, p.deadline)


def owner_route(text: str):
    """The whole engine as P2 calls it: read, the index of finished stages over the round's
    boards, the ladder on the board keyed `desarrollo`, its busy solo stages, the layout."""
    p = read(text)
    fin = plan("finished_stages")(round_boards())
    sizes = [plan("size_of")(s, fin, DEV_KEY) for s in p.steps]
    held = plan("busy_solo")(dev_board(), PLAN_PROJECT, TODAY)
    return p, fin, sizes, held, plan("schedule")(p.steps, sizes, held, CAL, TODAY, p.deadline)


def records_json(stages, tasks) -> dict:
    """`plan_records`' result with each stage's fresh id masked and each task's stage taken
    as its stage's index (E3-P1-8)."""
    ids = [s["id"] for s in stages]
    return {"stages": [{k: v for k, v in s.items() if k != "id"} for s in stages],
            "stage_keys": [list(s) for s in stages],
            "tasks": [{"title": t.title, "project_id": t.project_id, "phase": t.phase,
                       "start_date": t.start_date, "due_date": t.due_date,
                       "stage_index": ids.index(t.stage) if t.stage in ids else None,
                       "priority": t.priority, "milestone": t.milestone, "created": t.created}
                      for t in tasks]}


# --------------------------------------------------------------------------- #
# the timed cases' inputs (R-E3-B8-6), rebuilt as the examples' generator built them
# --------------------------------------------------------------------------- #
def big_text() -> str:
    """`hostile.big_100k_lines`: 100,000 lines cycling stage, task, bare `-`, blank and
    unreadable-deadline lines."""
    pattern = ("Etapa k{k}", "- tarea {k}", "  - otra {k}", "- más {k}", "-", "- y {k}",
               "- z {k}", "- w {k}", "- v {k}", "", "by fri {k}")
    lines = [pattern[k % len(pattern)].format(k=k)
             for k in range(EX["hostile"]["big_100k_lines"]["lines"])]
    text = "\n".join(lines)
    assert len(text) == EX["hostile"]["big_100k_lines"]["chars"]
    return text


def perf_busy() -> list:
    """200 busy intervals, one a week (`performance.schedule.busy_first`/`busy_last`)."""
    n = EX["performance"]["schedule"]["busy_intervals"]
    out = [(TODAY + timedelta(days=3 + 7 * k), TODAY + timedelta(days=5 + 7 * k),
            f"Proyecto {k} · QA") for k in range(n)]
    assert [iso(out[0][0]), iso(out[0][1])] == EX["performance"]["schedule"]["busy_first"]
    assert [iso(out[-1][0]), iso(out[-1][1])] == EX["performance"]["schedule"]["busy_last"]
    return out


def perf_schedule_text() -> str:
    """32 steps of 5 days, every other one solo, by `performance.schedule.deadline_word`."""
    perf = EX["performance"]["schedule"]
    return "\n".join(("! " if k % 2 else "") + f"Etapa {k} {perf['size']}"
                     for k in range(perf["steps"])) + "\n" + perf["deadline_word"]


def fit_text() -> str:
    """`performance.schedule_fit`: 15 stages of 52 weeks, a solo QA, by +1040w."""
    return "\n".join(f"Etapa {k} 52w" for k in range(15)) + "\n! QA 1\nby +1040w"


def late_text() -> str:
    """`performance.schedule_late`: 31 stages of 52 weeks, a solo QA of 52 weeks, by +52w."""
    return "\n".join(f"Etapa {k} 52w" for k in range(31)) + "\n! QA 52w\nby +52w"


VOCAB = ("Descubrimiento", "Diseño", "Desarrollo", "Integración", "QA", "Capacitación",
         "Lanzamiento", "Estrategia")
HIST_KEY = "historico"


def hist_board() -> models.Board:
    """157 finished projects of 32 short stages each (the keystroke case's history)."""
    return board([project(f"h{k}", f"Histórico {k}", [
        {"id": f"s{j}", "name": f"{VOCAB[(k + j) % len(VOCAB)]} fase {j}",
         "start": (date(2025, 1, 6) + timedelta(days=7 * ((k * 32 + j) % 90))).isoformat(),
         "state": "done",
         "closed": (date(2025, 1, 6) + timedelta(days=7 * ((k * 32 + j) % 90) + 2
                                                 + (k + j) % 12)).isoformat()}
        for j in range(32)]) for k in range(157)])


def keystroke_text() -> str:
    """32 steps named from the vocabulary, every other one solo, each ending in `~`."""
    perf = EX["performance"]["keystroke"]
    return "\n".join(("! " if k % 2 else "") + f"{VOCAB[k % len(VOCAB)]} {k} ~"
                     for k in range(perf["steps"])) + "\n" + perf["deadline_word"]


def long_stages_board() -> models.Board:
    """`performance.finished`: 5,000 done stages, each spanning 20 years (`span`), in
    projects of at most 32 stages."""
    perf = EX["performance"]["finished"]
    start, closed = perf["span"]
    per = models.STAGES_MAX
    projects = []
    for k in range(0, perf["stages"], per):
        count = min(per, perf["stages"] - k)
        projects.append(project(f"f{k}", f"P{k}", [
            {"id": f"s{j}", "name": f"Etapa {j}", "start": start, "state": "done",
             "closed": closed} for j in range(count)]))
    assert sum(len(p["stages"]) for p in projects) == perf["stages"]
    return board(projects)


# --------------------------------------------------------------------------- #
# timing (R-E3-B8-6, measured on windows-latest and Linux)
# --------------------------------------------------------------------------- #
RUNS = 5


def timed(fn, runs: int = RUNS):
    """One untimed warm-up call (first-touch allocation, lazy caches), then `runs` timed
    calls with the garbage collector paused. The best run is the engine's own cost; the
    others carry the shared CI runner's noise. Returns (best, every time, last result)."""
    result = fn()
    times = []
    enabled = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        for _ in range(runs):
            t0 = time.perf_counter()
            result = fn()
            times.append(time.perf_counter() - t0)
    finally:
        if enabled:
            gc.enable()
    return min(times), times, result


def assert_within(case: str, threshold: float, best: float, times) -> None:
    where = f"{platform.system()} {platform.machine()}, Python {platform.python_version()}"
    runs = ", ".join(f"{t * 1000:.1f}" for t in times)
    line = (f"{case}: best of {len(times)} runs (after 1 warm-up) {best * 1000:.1f} ms, "
            f"bound {threshold * 1000:.0f} ms; runs [{runs}] ms; {where}")
    print("TIMING " + line)                 # shown with -rA / -s: the record A4 asks for
    assert best <= threshold, "over the bound (R-E3-B8-6, LLR-5829.2/.3, LLR-5821.15): " + line
