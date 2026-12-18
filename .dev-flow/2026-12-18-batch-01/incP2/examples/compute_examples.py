"""incP2 (the Plan view) — every computed example of `01-requirements.md`.

Run from anywhere with the project interpreter:

    /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-18-batch-01/incP2/examples/compute_examples.py

- A throwaway HOME is forced BEFORE `taskboard` is imported; nothing is written outside
  `examples.json` beside this script (the fixture boards are built in memory only). No
  clipboard, no network.
- TODAY is frozen at Friday 2026-12-18 (passed to every function; the clock is never read).
- The worktree root is put first on `sys.path`, so the shipped `taskboard` imported is the
  worktree's (its `__file__` is recorded in `examples.json` `provenance.taskboard_file`).
- Shipped code imported: `views.gantt_axis`, `views._stage_cells`, `views.fit`, `views.vis`,
  `views.HEX`, `entries.day_label`, `entries.mon_d`, `dates.read_date_word`,
  `dates.add_workdays`, `dates.workdays_between`, `dates.Calendar`, `models.board_calendar`,
  `models.clean_stage_name`, `models.STAGES_MAX`, `keymap.key_line`, `keymap.KEYMAP`, Textual's
  `XTermParser`.
- THE ENGINE. P1's `taskboard/plan.py` is used when it is importable with the shapes pinned in
  `interfaces.md` §P1→P2 (`read_plan`, `finished_stages`, `size_of`, `schedule`). Until P1
  lands, the MIRROR below stands in for it: the mirror's reading of interfaces.md and of
  COMMISSION US-P1-1..4 (grammar, ladder, solo slot, deadline back/forward). `provenance.engine`
  says which ran. E3 re-runs this script once P1's module exists: every date, size and source
  below is then P1's own, and any difference is a P1/P2 seam to rule on — never a value to
  retype. The view's tests compute their expected texts from P1's real output (tester card
  rule 2); the dated values here illustrate the formats.
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import tempfile
import unicodedata
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

_HOME = tempfile.mkdtemp(prefix="incP2-home-")
os.environ["HOME"] = _HOME
os.environ["USERPROFILE"] = _HOME
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))

import taskboard  # noqa: E402
from rich.cells import cell_len  # noqa: E402
from taskboard import dates, entries, keymap, models, views  # noqa: E402
from taskboard.models import Board, Project, Task  # noqa: E402

TODAY = date(2026, 12, 18)
assert TODAY.weekday() == 4, "TODAY is a Friday"
OUT: dict = {}


def day(d: date) -> str:
    return entries.day_label(d)          # `Tue Jan 12`, locale-free


def md(d: date) -> str:
    return entries.mon_d(d)              # `Jan 12`, locale-free


def plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


# =============================================================================
# 1. constants of the view (the values the requirements pin)
# =============================================================================
SIZES = {"196x62": (196, 62), "194x29": (194, 29), "80x24": (80, 24)}
TEXT_MAX = 20_000
FIELD_MIN_ROWS = 8
HEAD_ROWS = 5            # header, legend, month row, day row, project row
BOTTOM_ROWS = 3          # clock row, status line, key line
FOOT_MIN_ROWS = 2        # the read-back row and one more


def widths(w: int) -> dict:
    """The Plan's columns: field | gutter | size chip | gutter | gantt field | gutter | end chip."""
    if w >= 150:
        fld, chip = 34, 10
    elif w >= 100:
        fld, chip = 30, 9
    else:
        fld, chip = 24, 7
    end = 7 if w >= 100 else 6
    gantt = max(10, w - fld - chip - end - 3)
    return {"field": fld, "chip": chip, "end": end, "gantt": gantt,
            "label": fld + chip + 1, "sum": fld + 1 + chip + 1 + gantt + 1 + end}


def field_rows(lines: int, h: int) -> int:
    return max(FIELD_MIN_ROWS, min(lines + 1, h - HEAD_ROWS - BOTTOM_ROWS - FOOT_MIN_ROWS))


OUT["layout"] = {}
for name, (w, h) in SIZES.items():
    wd = widths(w)
    OUT["layout"][name] = {
        **wd,
        "field_rows_9_lines": field_rows(9, h),
        "field_rows_0_lines": field_rows(0, h),
        "field_rows_40_lines": field_rows(40, h),
        "field_rows_max": h - HEAD_ROWS - BOTTOM_ROWS - FOOT_MIN_ROWS,
        "foot_rows_9_lines": h - HEAD_ROWS - BOTTOM_ROWS - field_rows(9, h),
    }
    assert wd["sum"] == w, (name, wd)
OUT["constants"] = {"text_max": TEXT_MAX, "field_min_rows": FIELD_MIN_ROWS,
                    "head_rows": HEAD_ROWS, "bottom_rows": BOTTOM_ROWS,
                    "foot_min_rows": FOOT_MIN_ROWS, "stages_max": models.STAGES_MAX,
                    "axis_margin_before_days": 1, "axis_margin_after_days": 2,
                    "empty_axis_days": 60, "busy_reach_days": 21}

# =============================================================================
# 2. the fixture: board Desarrollo (open) and board Operación, as in the round
# =============================================================================
NO_HOLIDAYS = {"calendar": {"countries": [], "add": [], "drop": []}}


def st(sid, name, start, end, state="planned", closed=None, solo=False):
    return {"id": sid, "name": name, "start": start, "end": end, "state": state,
            "closed": closed, "solo": solo}


DEV_PROJECTS = [
    ("p-globex", "Portal Globex", "cyan", []),
    ("p-acme", "Portal Acme", "violet", [
        st("a1", "Descubrimiento", "2026-10-01", "2026-10-13", "done", "2026-10-13"),
        st("a2", "Diseño", "2026-10-14", "2026-10-28", "done", "2026-10-28"),
        st("a3", "Desarrollo", "2026-11-02", "2026-12-04", "done", "2026-12-04"),
        st("a4", "Pruebas", "2026-12-07", "2027-01-15", "active")]),
    ("p-app", "App móvil", "sky", [
        st("m0", "Descubrimiento", "2026-08-17", "2026-08-28", "done", "2026-08-28"),
        st("m1", "Diseño", "2026-09-01", "2026-09-14", "done", "2026-09-14"),
        st("m2", "Desarrollo", "2026-09-15", "2027-02-05", "active"),
        st("m3", "QA", "2027-02-08", "2027-02-12", "planned", solo=True),
        st("m4", "Lanzamiento", "2027-02-15", "2027-02-26", "planned")]),
    ("p-initech", "Sitio Initech", "amber", [
        st("i1", "Descubrimiento", "2026-06-01", "2026-06-10", "done", "2026-06-10"),
        st("i2", "Diseño", "2026-06-11", "2026-06-29", "done", "2026-06-29"),
        st("i3", "Integración con ERP", "2026-06-30", "2026-07-16", "done", "2026-07-16"),
        st("i4", "QA", "2026-07-17", "2026-07-23", "done", "2026-07-23"),
        st("i5", "Documentación", "2026-07-24", "2026-07-27", "done", "2026-07-27"),
        st("i6", "Soporte", "2026-07-28", "2026-08-21", "done", "2026-08-21")]),
]
OPS_PROJECTS = [
    ("o-mudanza", "Mudanza de oficina", "green", []),
    ("o-acme", "Soporte Acme", "rose", [
        st("s1", "Atención", "2026-12-01", "2027-01-29", "active")]),
]
STAGE_KEYS = ("id", "name", "start", "end", "state", "closed")


def build_board(projects, tasks_for: dict, path: str, label) -> Board:
    ps = []
    for pid, name, colour, stages in projects:
        p = Project(name=name, color=colour, id=pid)
        p.stages = [{k: s[k] for k in STAGE_KEYS} for s in stages]
        ps.append(p)
    ts = []
    for pid, titles in tasks_for.items():
        for i, t in enumerate(titles):
            ts.append(Task(t, project_id=pid, id=f"{pid}-t{i}"))
    b = Board(ps, ts, Path(_HOME) / path, dict(NO_HOLIDAYS), None)
    b.label = label
    return b


DEV = build_board(DEV_PROJECTS, {"p-globex": ["Accesos a SAP", "Kickoff con Globex",
                                             "Contrato firmado"],
                                 "p-acme": ["Pruebas de carga"], "p-app": ["Build 1.2"]},
                  "dev/board.json", ("Desarrollo", "violet"))
OPS = build_board(OPS_PROJECTS, {"o-mudanza": ["Cotizar camión", "Inventario"]},
                  "ops/board.json", ("Operación", "green"))
SOLO = {(pid, s["id"]) for pid, _n, _c, sts in DEV_PROJECTS + OPS_PROJECTS
        for s in sts if s["solo"]}
CAL = models.board_calendar(DEV)
assert CAL.holidays == frozenset(), "the fixture board has no holidays"
OUT["fixture"] = {
    "today": TODAY.isoformat(), "today_label": day(TODAY), "today_weekday": "Friday",
    "open_board": "Desarrollo", "other_board": "Operación",
    "project": "Portal Globex", "project_id": "p-globex", "project_tasks": 3,
    "projects": {b: [{"id": pid, "name": n, "colour": c,
                      "stages": sts} for pid, n, c, sts in ps]
                 for b, ps in (("Desarrollo", DEV_PROJECTS), ("Operación", OPS_PROJECTS))},
    "calendar": NO_HOLIDAYS["calendar"],
}

# =============================================================================
# 3. the engine: P1's plan.py when it exists, else the mirror
# =============================================================================
STOP = {"de", "del", "la", "el", "los", "las", "y", "en", "con", "para", "por", "al",
        "the", "of", "and", "with", "to"}


def words(text: str) -> set[str]:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return {w for w in re.findall(r"[a-z0-9]+", plain) if len(w) >= 2 and w not in STOP}


@dataclass(frozen=True)
class MStep:
    name: str
    line_no: int
    size: int | None
    solo: bool
    alongside: bool
    tasks: tuple = ()
    task_lines: tuple = ()


@dataclass(frozen=True)
class MPlanText:
    steps: tuple
    deadline: date | None
    problems: tuple
    deadline_line: int | None = None


@dataclass(frozen=True)
class MFinished:
    project: str
    stage: str
    board: str
    days: int


@dataclass(frozen=True)
class MSize:
    days: int
    estimated: bool
    rung: str
    basis: tuple = ()


@dataclass(frozen=True)
class MRow:
    step: MStep
    size: MSize
    start: date
    end: date
    wait: int = 0


@dataclass(frozen=True)
class MSchedule:
    rows: tuple
    fits: bool | None
    latest_start: date | None
    short: int


_SIZE = re.compile(r"(\d{1,3})([dw]?)", re.ASCII)


def m_read_plan(text: str, today: date) -> MPlanText:
    steps: list[MStep] = []
    problems, deadline, dline = [], None, None
    for no, raw in enumerate(text.split("\n"), start=1):
        line = models.strip_controls(raw).strip()
        if not line:
            continue
        if line.startswith("-"):
            title = " ".join(line[1:].split())
            if not steps:
                problems.append((no, "a task needs a stage above it"))
            elif title:
                s = steps[-1]
                steps[-1] = MStep(s.name, s.line_no, s.size, s.solo, s.alongside,
                                  s.tasks + (title,), s.task_lines + (no,))
            continue
        if line.lower().startswith("by "):
            word = line[3:].strip()
            try:
                deadline = dates.read_date_word(word, today)
                dline = no
            except dates.DateWordError:
                problems.append((no, f"not a date: «{word}»"))
            continue
        alongside = line.startswith("|")
        body = line[1:].strip() if alongside else line
        solo = body.startswith("!")
        body = body[1:].strip() if solo else body
        toks = body.split()
        size = None
        if len(toks) > 1 and (m := _SIZE.fullmatch(toks[-1])):
            size = int(m[1]) * (5 if m[2] == "w" else 1)
            toks = toks[:-1]
        name = models.clean_stage_name(" ".join(toks))
        if not name:
            problems.append((no, "a stage needs a name"))
            continue
        steps.append(MStep(name, no, size, solo, alongside))
    return MPlanText(tuple(steps), deadline, tuple(problems), dline)


def m_finished_stages(boards, cal) -> list[MFinished]:
    out = []
    for bname, board in boards:
        for p in board.projects:
            for s in models.project_stages(p):
                a, z = models.parse_iso(s.start), models.parse_iso(s.closed or s.end)
                if s.state != "done" or a is None or z is None:
                    continue
                n = dates.workdays_between(a - timedelta(days=1), z, cal)
                out.append(MFinished(p.name, s.name, bname, max(1, n)))
    return out


def _median(xs) -> int:
    return int(statistics.median(xs) + 0.5)


def m_size_of(step: MStep, finished, board_name: str) -> MSize:
    if step.size is not None:
        return MSize(step.size, False, "typed")
    ws = words(step.name)
    similar = tuple(f for f in finished if ws & words(f.stage))
    if similar:
        return MSize(_median([f.days for f in similar]), True, "similar", similar)
    own = tuple(f for f in finished if f.board == board_name)
    if own:
        return MSize(_median([f.days for f in own]), True, "board", own)
    return MSize(3, True, "default")


def _forward(steps, sizes, busy, cal, start0) -> list[MRow]:
    rows: list[MRow] = []
    cursor = start0
    taken = list(busy)
    for s, z in zip(steps, sizes):
        start = rows[-1].start if (s.alongside and rows) else cursor
        start = start if cal.is_workday(start) else dates.add_workdays(start, 1, cal)
        first = start
        end = dates.add_workdays(start, z.days - 1, cal)
        if s.solo:
            moved = True
            while moved:
                moved = False
                for a, b in taken:
                    if start <= b and a <= end:
                        start = dates.add_workdays(b, 1, cal)
                        end = dates.add_workdays(start, z.days - 1, cal)
                        moved = True
            taken.append((start, end))
        wait = dates.workdays_between(first, start, cal)
        rows.append(MRow(s, z, start, end, wait))
        cursor = dates.add_workdays(max(r.end for r in rows), 1, cal)
    return rows


def m_schedule(steps, sizes, busy, cal, today, deadline) -> MSchedule:
    start0 = dates.add_workdays(today, 1, cal)
    fwd = _forward(steps, sizes, busy, cal, start0)
    if deadline is None or not fwd:
        return MSchedule(tuple(fwd), None, None, 0)
    finish = max(r.end for r in fwd)
    if finish <= deadline:
        s, best = start0, fwd
        for _ in range(2000):
            nxt = dates.add_workdays(s, 1, cal)
            rows = _forward(steps, sizes, busy, cal, nxt)
            if max(r.end for r in rows) > deadline:
                break
            s, best = nxt, rows
        return MSchedule(tuple(best), True, min(r.start for r in best), 0)
    short = dates.workdays_between(deadline, finish, cal)
    s = start0
    for _ in range(2000):
        s = dates.add_workdays(s, -1, cal)
        rows = _forward(steps, sizes, busy, cal, s)
        if max(r.end for r in rows) <= deadline:
            break
    return MSchedule(tuple(fwd), False, s, short)


try:  # P1's module, once it lands (E3 re-run)
    from taskboard import plan as P1  # type: ignore  # noqa: E402
    read_plan, finished_stages = P1.read_plan, P1.finished_stages
    size_of, schedule = P1.size_of, P1.schedule
    ENGINE = "taskboard.plan (P1)"
except ImportError:
    read_plan, finished_stages = m_read_plan, m_finished_stages
    size_of, schedule = m_size_of, m_schedule
    ENGINE = "mirror (P1's plan.py absent; interfaces.md §P1→P2 + COMMISSION US-P1-1..4)"

OUT["provenance"] = {"engine": ENGINE, "taskboard_file": taskboard.__file__,
                     "home": "a throwaway mkdtemp folder", "today": TODAY.isoformat()}


# =============================================================================
# 4. the plan scenarios (the round's text) and every derived string
# =============================================================================
TEXT = ("Descubrimiento\nDiseño\n  - Mockups\n  - Revisión con Globex\nDesarrollo 3w\n"
        "| Integración con SAP\n! QA\nCapacitación\nLanzamiento 2")
FINISHED = finished_stages([("Desarrollo", DEV), ("Operación", OPS)], CAL)


def busy_of(board: Board, project_id: str, solo: set) -> list[tuple]:
    out = []
    for p in board.projects:
        if p.id == project_id or p.archived:
            continue
        for s in models.project_stages(p):
            a, z = models.parse_iso(s.start), models.parse_iso(s.end)
            if (p.id, s.id) in solo and s.state != "done" and a and z and z >= TODAY:
                out.append((a, z, f"{p.name} · {s.name}"))
    return out


BUSY = busy_of(DEV, "p-globex", SOLO)


def run(text: str, board_name="Desarrollo", finished=FINISHED, busy=BUSY):
    pt = read_plan(text, TODAY)
    sizes = [size_of(s, finished, board_name) for s in pt.steps]
    sch = schedule(pt.steps, sizes, [(a, z) for a, z, _l in busy], CAL, TODAY, pt.deadline)
    return pt, sizes, sch


def chip(row) -> str:
    z = row.size
    s = f"~{z.days}d" if z.estimated else f"{z.days}d"
    return s + (" !" if row.step.solo else "")


def plan_span(sch):
    a = min(r.start for r in sch.rows)
    z = max(r.end for r in sch.rows)
    return a, z, dates.workdays_between(a - timedelta(days=1), z, CAL)


def header_right(pt, sizes, sch) -> str:
    if not sch.rows:
        return ""
    est = sum(1 for z in sizes if z.estimated)
    a, z, wd = plan_span(sch)
    if pt.deadline is None:
        right = f"plan finish {day(z)} · {wd} wd"
    elif sch.fits:
        right = f"start by {day(sch.latest_start)} · deadline {md(pt.deadline)}"
    else:
        right = f"▲ {sch.short} wd past the deadline"
    return right + (f" · {est} of {len(sizes)} sizes ~" if est else "")


def verdict(pt, sch) -> list[str]:
    a, z, wd = plan_span(sch)
    if pt.deadline is None:
        return [f"start {day(a)} → plan finish {day(z)}",
                f"{wd} working days · no deadline (type «by feb 26»)"]
    if sch.fits:
        room = dates.workdays_between(TODAY, sch.latest_start, CAL)
        return [f"deadline {day(pt.deadline)} · fits",
                f"laid back from it: start by {day(sch.latest_start)} ({room} wd from today)"]
    return [f"deadline {day(pt.deadline)} · ▲ {sch.short} wd short",
            f"it needed to start {day(sch.latest_start)} · from today it ends {day(z)}"]


def blocker(row, sch, busy) -> tuple[str, date] | None:
    if not row.wait:
        return None
    would = dates.add_workdays(row.start, -row.wait, CAL)
    end = dates.add_workdays(row.start, -1, CAL)
    for a, z, label in busy:
        if a <= end and would <= z:
            return label, would
    for r in sch.rows:
        if r is not row and r.step.solo and r.start <= end and would <= r.end:
            return r.step.name, would
    return "?", would


def wait_line(row, sch, busy) -> str | None:
    b = blocker(row, sch, busy)
    if b is None:
        return None
    label, would = b
    return (f"┄ {row.step.name} waits {row.wait} wd: {label} is solo too "
            f"({md(row.start)} instead of {md(would)})")


def source(z, board_name: str, width: int = 999) -> str:
    if z.rung == "similar":
        names = []
        for f in z.basis:
            if f.stage not in names:
                names.append(f.stage)
        n = len(z.basis)
        head = (f"median of {n} finished {'stage' if n == 1 else 'stages'} like "
                + ", ".join(f"«{x}»" for x in names[:2]) + ("…" if len(names) > 2 else ""))
        detail = "".join(f" · {f.project} {f.days}" for f in z.basis)
        return head + detail if cell_len(head + detail) <= width else head
    if z.rung == "board":
        lo, hi = min(f.days for f in z.basis), max(f.days for f in z.basis)
        head = f"board median: {len(z.basis)} finished stages on {board_name}"
        tail = f" ({lo}–{hi} wd)"
        return head + tail if cell_len(head + tail) <= width else head
    return "default: no finished stage to learn from"


def readback(pt, sizes, sch, line_no: int, busy, board_name="Desarrollo") -> str:
    for r in sch.rows:
        if r.step.line_no == line_no:
            z = r.size
            parts = [r.step.name, f"~{z.days}d" if z.estimated else f"{z.days}d typed"]
            if r.step.solo:
                parts.append("solo")
            parts.append(f"{day(r.start)} → {day(r.end)}")
            head = " · ".join(parts)
            if r.wait:
                b = blocker(r, sch, busy)
                return head + f" · waits {r.wait} wd: {b[0]} is solo too"
            if z.estimated:
                return head + " · " + source(z, board_name)
            if r.step.alongside:
                return head + " · runs alongside the stage above"
            return head
        if line_no in getattr(r.step, "task_lines", ()):
            return f"a task of {r.step.name} · due {day(r.end)} with the stage"
    if pt.deadline is not None and line_no == getattr(pt, "deadline_line", None):
        return " · ".join(verdict(pt, sch))
    for no, msg in pt.problems:
        if no == line_no:
            return f"line {no} is not read: {msg}"
    return "a stage per line · - task · ! solo · | alongside · 3d / 2w size · by <day> deadline"


def scenario(text: str, cursor_line: int, board_name="Desarrollo", project="Portal Globex",
             ntasks=3, finished=FINISHED, busy=BUSY) -> dict:
    pt, sizes, sch = run(text, board_name, finished, busy)
    a, z, wd = plan_span(sch)
    rows = []
    for r in sch.rows:
        rows.append({"line": r.step.line_no, "name": r.step.name, "chip": chip(r),
                     "start": r.start.isoformat(), "end": r.end.isoformat(),
                     "end_chip": md(r.end), "estimated": r.size.estimated,
                     "rung": r.size.rung, "wait": r.wait,
                     "bar_fill": "╍" if r.size.estimated else "━",
                     "tasks": list(r.step.tasks),
                     "task_lines": list(getattr(r.step, "task_lines", ()))})
    est = [r for r in sch.rows if r.size.estimated]
    where = [{"name": r.step.name, "size": f"~{r.size.days}d",
              "source": source(r.size, board_name)} for r in est]
    waits = [x for x in (wait_line(r, sch, busy) for r in sch.rows) if x]
    return {
        "text": text, "lines": len(text.split("\n")), "cursor_line": cursor_line,
        "header_left": f"◆ PLAN · {project} · {plural(ntasks, 'task')}, no stages",
        "header_right": header_right(pt, sizes, sch),
        "project_row": {"chip": f"{wd}wd", "start": a.isoformat(), "finish": z.isoformat(),
                        "end_chip": md(z)},
        "rows": rows,
        "deadline": pt.deadline.isoformat() if pt.deadline else None,
        "deadline_chip": md(pt.deadline) if pt.deadline else None,
        "fits": sch.fits, "short": sch.short,
        "latest_start": sch.latest_start.isoformat() if sch.latest_start else None,
        "plan_rule": f"PLAN · {plural(len(sch.rows), 'stage')} · "
                     f"{plural(sum(len(r.step.tasks) for r in sch.rows), 'task')}",
        "verdict": verdict(pt, sch), "waits": waits, "where": where,
        "readback": readback(pt, sizes, sch, cursor_line, busy, board_name),
        "problems": [list(p) for p in pt.problems],
        "outcome": (f"{project}: {plural(len(sch.rows), 'stage')} and "
                    f"{plural(sum(len(r.step.tasks) for r in sch.rows), 'task')} planned · "
                    f"plan finish {day(z)}"),
        "undo": (f"Plan undone — {plural(len(sch.rows), 'stage')} and "
                 f"{plural(sum(len(r.step.tasks) for r in sch.rows), 'task')} removed from "
                 f"{project}"),
    }


OUT["scenarios"] = {
    "typed": scenario(TEXT, 2),
    "deadline": scenario(TEXT + "\nby mar 26", 10),
    "late": scenario(TEXT + "\nby feb 26", 7),
    "sizekey": scenario(TEXT.replace("Capacitación", "Capacitación 5"), 8),
}
OUT["scenarios"]["typed"]["busy_rows"] = [
    {"label": f"! {label}", "start": a.isoformat(), "end": z.isoformat(), "end_chip": md(z)}
    for a, z, label in BUSY]
OUT["scenarios"]["typed"]["board_rows"] = [
    {"label": f"▾ {p.name}", "end_chip": md(max(models.parse_iso(s.end)
                                                for s in models.project_stages(p)))}
    for p in DEV.projects
    if p.id != "p-globex" and models.project_stages(p)
    and any(s.state != "done" for s in models.project_stages(p))]
OUT["scenarios"]["typed"]["rule_board"] = "THE BOARD IN THOSE WEEKS · Desarrollo's other projects"
OUT["scenarios"]["typed"]["rule_where"] = (
    "WHERE EACH ~ COMES FROM · real working days of finished stages")

# the default rung: Operación has no finished stage and no other board answers by word
OPS_FIN = finished_stages([("Operación", OPS)], models.board_calendar(OPS))
OUT["scenarios"]["default"] = scenario(
    "Cotizar mudanza\nEmpacar archivo\n! Mudanza\nInstalar red y equipos", 1,
    "Operación", "Mudanza de oficina", 2, OPS_FIN, busy_of(OPS, "o-mudanza", SOLO))

# the live keystrokes: the last line typed letter by letter
live = []
base = TEXT + "\n"
for i in range(1, len("Soporte inicial") + 1):
    pt, sizes, sch = run(base + "Soporte inicial"[:i])
    last = sch.rows[-1]
    live.append({"typed": "Soporte inicial"[:i], "last_name": last.step.name,
                 "chip": chip(last), "rung": last.size.rung})
OUT["scenarios"]["live"] = live

# the keys on the cursor line (alt+1…9, alt+0, alt+s): the text before and after
KEYS = {
    "alt5_on_capacitacion": ("Capacitación", "Capacitación 5"),
    "alt3_replaces_3w": ("Desarrollo 3w", "Desarrollo 3"),
    "alt0_drops_size": ("Lanzamiento 2", "Lanzamiento"),
    "alt0_no_size": ("Diseño", "Diseño"),
    "alts_adds_solo": ("Capacitación", "! Capacitación"),
    "alts_drops_solo": ("! QA", "QA"),
    "alts_keeps_alongside": ("| Integración con SAP", "| ! Integración con SAP"),
    "alts_keeps_indent": ("  Diseño", "  ! Diseño"),
    "alt5_on_task": ("  - Mockups", "  - Mockups"),
    "alt5_on_deadline": ("by mar 26", "by mar 26"),
    "alt5_on_blank": ("", ""),
}
OUT["keys_on_line"] = {k: {"before": a, "after": b} for k, (a, b) in KEYS.items()}

# =============================================================================
# 5. the axis, the bars (shared drawing) and the ruler label
# =============================================================================
def axis_for(scn: dict, w: int):
    days = [TODAY] + [date.fromisoformat(r["start"]) for r in scn["rows"]] \
        + [date.fromisoformat(r["end"]) for r in scn["rows"]]
    if scn["deadline"]:
        days.append(date.fromisoformat(scn["deadline"]))
    finish = date.fromisoformat(scn["project_row"]["finish"])
    for a, z, _l in BUSY:
        if a <= finish + timedelta(days=21):
            days += [a, z]
    lo, hi = min(days) - timedelta(days=1), max(days) + timedelta(days=2)
    return views.gantt_axis(widths(w)["gantt"], TODAY, lo, hi, lo)


OUT["axis"] = {}
for name, (w, h) in SIZES.items():
    scn = OUT["scenarios"]["typed"]
    ax = axis_for(scn, w)
    stage_rows = {}
    for r in scn["rows"]:
        stub = models.Stage(id="x", name=r["name"], start=r["start"], end=r["end"])
        cells = views._stage_cells(ax, stub, "cyan", TODAY)
        glyphs = "".join(g for g, _t in cells).replace(" ", "")
        drawn = [x for x, (g, _t) in enumerate(cells) if g != " "]
        stage_rows[r["name"]] = {"first_cell": drawn[0] if drawn else None,
                                 "last_cell": drawn[-1] if drawn else None,
                                 "glyphs_shipped": glyphs}
    OUT["axis"][name] = {"start": ax.start.isoformat(), "k": ax.k, "w": ax.w, "today_cell": ax.tc,
                         "rows": stage_rows}
OUT["ruler_label"] = f"today {day(TODAY)}"

# the deadline plan's axis (it starts after TODAY: TODAY must still be on it)
for name, (w, h) in SIZES.items():
    ax = axis_for(OUT["scenarios"]["deadline"], w)
    OUT["axis"][name]["deadline"] = {"start": ax.start.isoformat(), "k": ax.k, "w": ax.w,
                                     "today_cell": ax.tc}

# the empty plan's axis: TODAY to TODAY + 60 days
for name, (w, h) in SIZES.items():
    ax = views.gantt_axis(widths(w)["gantt"], TODAY, TODAY - timedelta(days=1),
                          TODAY + timedelta(days=62), TODAY - timedelta(days=1))
    OUT["axis"][name]["empty"] = {"start": ax.start.isoformat(), "k": ax.k, "w": ax.w}

# =============================================================================
# 6. the copy (every fixed text, with placeholders) and the cues
# =============================================================================
OUT["copy"] = {
    "title": "◆ PLAN · <project> · <N> task(s), no stages",
    "legend_left": "STEPS · one per line",
    "legend_full": "┣━┫ typed size  ┣╍┫ ~ from your finished stages  ┄ waits for a solo slot"
                   "  ▼ deadline",
    "legend_short": "┣━┫ typed  ┣╍┫ ~  ┄ waits  ▼",
    "hint": "← type the project's stages, one per line — no dates, no sizes needed",
    "task_chip": "task", "deadline_chip": "deadline",
    "problem_row": "? <message>",
    "readback_none": "a stage per line · - task · ! solo · | alongside · 3d / 2w size · "
                     "by <day> deadline",
    "readback_task": "a task of <stage> · due <Ddd Mon D> with the stage",
    "readback_problem": "line <n> is not read: <message>",
    "overflow": "… <N> more rows: a taller window shows every source; the cursor line's is above",
    "unreadable_one": "1 board could not be read: its finished stages are not counted",
    "unreadable_many": "<n> boards could not be read: their finished stages are not counted",
    "rule_plan": "PLAN · <S> stage(s) · <T> task(s)",
    "rule_where": "WHERE EACH ~ COMES FROM · real working days of finished stages",
    "rule_board": "THE BOARD IN THOSE WEEKS · <board>'s other projects",
    "rule_how": "HOW TO WRITE IT",
    "cues": [["Diseño", "a stage; with no size it takes one from your finished stages (~)"],
             ["Desarrollo 3w", "a size: 3 or 3d working days, 2w weeks"],
             ["  - Mockups", "a task inside the stage above"],
             ["! QA", "solo: never overlaps another solo stage, here or in another project"],
             ["| Integración", "runs alongside the stage above"],
             ["by mar 26", "a deadline: the plan is laid back from it"]],
    "refuse_not_kanban": "The Plan opens from the kanban: press 4, select a card of the "
                         "project, then p.",
    "refuse_no_project": "Select a card of a project, or focus a project with F, then p.",
    "refuse_has_stages": "<project> already has stages: the Plan opens on a project "
                         "without stages.",
    "refuse_lens_plan": "Plan works on one board — esc leaves the lens first.",
    "refuse_lens_new": "New project works on one board — esc leaves the lens first.",
    "keep_problem": "Nothing kept — line <n>: <message>",
    "keep_problem_more": "Nothing kept — line <n>: <message> (and <k> more lines not read)",
    "keep_empty": "Nothing kept — the plan has no stages yet.",
    "keep_too_many": "Nothing kept — a project takes at most 32 stages; the plan has <n>.",
    "save_failed": "Could not save the board: <reason>",
    "text_cap": "The Plan takes at most 20,000 characters — the edit was not made.",
    "outcome": "<project>: <S> stage(s) and <T> task(s) planned · plan finish <Ddd Mon D>",
    "undo": "Plan undone — <S> stage(s) and <T> task(s) removed from <project>",
    "notice_title": "Plan",
}
OUT["copy_examples"] = {
    "refuse_has_stages": "Portal Acme already has stages: the Plan opens on a project without "
                         "stages.",
    "save_failed": f"Could not save the board: {PermissionError(13, 'Permission denied')}",
    "text_cap": f"The Plan takes at most {TEXT_MAX:,} characters — the edit was not made.",
    "keep_too_many_33": "Nothing kept — a project takes at most 32 stages; the plan has 33.",
    "unreadable_two": "2 boards could not be read: their finished stages are not counted",
}
_bad = m_read_plan("Diseño\nby banana", TODAY)
OUT["copy_examples"]["keep_problem"] = f"Nothing kept — line {_bad.problems[0][0]}: " \
                                       f"{_bad.problems[0][1]}"
OUT["copy_examples"]["keep_problem_note"] = (
    "the message after `line <n>: ` is P1's `PlanText.problems` text, verbatim; this one is the "
    "mirror's")

# =============================================================================
# 7. the key line at each width (shipped keymap.key_line) and the seat rows
# =============================================================================
PLAN_KEYS = [("ctrl+s", "Keep"), ("esc", "Close · the draft waits"), ("alt+1…6", "Size"),
             ("alt+0", "Size from history ~"), ("alt+s", "Solo"), ("↵", "New line")]
OUT["key_line"] = {"pairs": PLAN_KEYS,
                   "dropped": ["alt+7", "alt+8", "alt+9"],
                   "dropped_why": "on Windows Terminal (legacy ESC <digit>) Textual 8.2.8 reads "
                                  "them as ¶ • ª; the shipped unshadowing covers ESC 0..6 only"}
for name, (w, h) in SIZES.items():
    OUT["key_line"][name] = keymap.key_line(PLAN_KEYS, w - 2).plain
OUT["seat"] = {
    "p": {"keys": "p", "show": "p", "action": "plan", "label": "Plan", "bar": False,
          "views": None},
    "Q": {"keys": "Q", "show": "Q", "action": "add_project", "label": "New proj",
          "bar": False, "views": None},
    "shipped_p": next({"action": k.action, "label": k.label} for k in keymap.KEYMAP
                      if k.keys == "p"),
    "Q_free_before": all(k.keys != "Q" for k in keymap.KEYMAP),
    "readme_rows": ["| `p` | Plan | On a project without stages, in the kanban: type its "
                    "stages one per line; each line's bar is drawn beside it, `ctrl+s` keeps "
                    "them (one `u` undoes), `esc` closes and the draft waits for the session |",
                    "| `Q` / `P` | Projects | Add a project / manage projects |"],
    "readme_row_replaced": "| `p` / `P` | Projects | Add a project / manage projects |",
}

# the `?` help's pinned global line (HLR-1603): `p Plan` and `Q New proj` in seat order
from taskboard.modals import global_lines  # noqa: E402

_shipped = [f"{k.show} {k.label}" for k in keymap.global_keys("kanban")]
_after = []
for e in _shipped:
    if e == "p New proj":
        _after += ["p Plan", "Q New proj"]
    else:
        _after.append(e)
OUT["help_global"] = {"shipped": _shipped, "after": _after, "rows": {}}
for _w in (36, 40, 56, 60, 76, 96, 116, 156, 192):
    a, b = len(global_lines(_shipped, _w)), len(global_lines(_after, _w))
    OUT["help_global"]["rows"][str(_w)] = {"shipped": a, "after": b}
OUT["help_global"]["after_76"] = global_lines(_after, 76)

# =============================================================================
# 8. every glyph the view draws: one cell, narrow or ambiguous (capture honesty)
# =============================================================================
GLYPHS = "◆┣━┫╍┄▼┊●─┤╶╴▾▸!~←→«»…┃╎┆·◂▲–│"
OUT["glyphs"] = {g: {"codepoint": f"U+{ord(g):04X}", "cell_len": cell_len(g),
                     "east_asian_width": unicodedata.east_asian_width(g)} for g in GLYPHS}
assert all(v["cell_len"] == 1 and v["east_asian_width"] in ("N", "Na", "A")
           for v in OUT["glyphs"].values()), OUT["glyphs"]
OUT["glyphs_wide_probe"] = {g: cell_len(g) for g in ("日", "🚀", "é", "e\u0301")}

# =============================================================================
# 9. the tones (the colour budget) — palette keys and their hexes
# =============================================================================
TONES = {"title": ("bright", True), "typed_bar": ("<project hue>", False),
         "estimated_bar": ("<project hue>", False), "wait_run": ("soon", False),
         "solo_mark": ("hd", True), "task_run": ("dim", False),
         "deadline_fits": ("bright", True), "deadline_short": ("over", True),
         "problem_row": ("over", False), "chip_typed": ("bright", True),
         "chip_tilde": ("mut", False), "chip_estimated_days": ("hd", False),
         "end_chip": ("mut", False), "project_end_chip": ("bright", False),
         "hint": ("mut", False), "readback_marker": ("accent", False),
         "ruler_today_label": ("accent", False), "verdict_fits": ("done", False),
         "verdict_short": ("over", False), "verdict_plain": ("bright", False),
         "source": ("mut", False), "header_short": ("over", True)}
OUT["tones"] = {k: {"key": t, "hex": views.HEX.get(t), "bold": b} for k, (t, b) in TONES.items()}
OUT["accent_roles"] = ["the ruler's today label and today marks (shipped ruler)",
                       "the field's today rule (shipped ground)",
                       "the read-back row's ▸ (the cursor line's echo)",
                       "the focused field's cursor (Textual TextArea)"]
OUT["cursor_line_bg"] = "#161b22"

# =============================================================================
# 10. key delivery: Textual 8.2.8's parser on the legacy (Windows Terminal) and kitty forms
# =============================================================================
from textual._ansi_sequences import ANSI_SEQUENCES_KEYS  # noqa: E402
from textual._xterm_parser import XTermParser  # noqa: E402

RAW_TEXTUAL = {f"\x1b{n}": ANSI_SEQUENCES_KEYS.get(f"\x1b{n}") for n in range(10)}
from taskboard import modals  # noqa: E402,F401  (the shipped `_unshadow_alt_digits`, LLR-4203.16)
AFTER_UNSHADOW = {f"\x1b{n}": ANSI_SEQUENCES_KEYS.get(f"\x1b{n}") for n in range(10)}


def parse(seq: str) -> list[str]:
    p = XTermParser()
    out = [e.key for e in p.feed(seq) if hasattr(e, "key")]
    out += [e.key for e in p.feed("") if hasattr(e, "key")]
    return out


FORMS = {
    "p": ("p", "p"), "Q": ("Q", "Q"), "ctrl+s": ("\x13", "\x1b[115;5u"),
    "escape": ("\x1b", "\x1b[27u"),
    **{f"alt+{n}": (f"\x1b{n}", f"\x1b[{48 + n};3u") for n in range(10)},
    "alt+s": ("\x1bs", "\x1b[115;3u"), "enter": ("\r", "\r"),
}
OUT["key_delivery"] = {}
OUT["key_delivery_tables"] = {
    "textual_8_2_8_esc_digit_table": {k.encode("unicode_escape").decode(): v
                                      for k, v in RAW_TEXTUAL.items()},
    "after_shipped_unshadow": {k.encode("unicode_escape").decode(): v
                               for k, v in AFTER_UNSHADOW.items()},
    "windows_terminal_kitty_flags": "none (incC evidence wt-kitty-query.log, WT 1.24.12741): "
                                    "the legacy form is what Windows Terminal sends",
}
for key, (legacy, kitty) in FORMS.items():
    OUT["key_delivery"][key] = {"legacy": [legacy.encode("unicode_escape").decode(),
                                           parse(legacy)],
                                "kitty": [kitty.encode("unicode_escape").decode(),
                                          parse(kitty)]}

# =============================================================================
# 11. the paste cleaning, the draft's cursor, the scroll case
# =============================================================================
def clean_paste(text: str) -> str:
    return models.strip_controls(text.replace("\r\n", "\n").replace("\r", "\n"))


OUT["paste"] = {name: {"raw": raw, "clean": clean_paste(raw)} for name, raw in {
    "mixed": "Dise\x07ño\r\nQA\x1b[31m 3\rFin",
    "only_controls": "\x00\x01",
    "tab_kept": "\tDiseño 3",
}.items()}
_lines = TEXT.split("\n")
OUT["draft_cursor"] = {"text": "scenarios.typed.text", "row": len(_lines) - 1,
                       "column": len(_lines[-1])}
SCROLL = "\n".join(f"Etapa {n} 1" for n in range(1, 41))
_pt, _sz, _sch = run(SCROLL)
OUT["scroll"] = {"text": SCROLL, "lines": 40, "size": "194x29",
                 "field_rows": field_rows(40, 29),
                 "cursor_line": 40,
                 "end_chips": {str(r.step.line_no): md(r.end) for r in _sch.rows}}

# =============================================================================
# 12. the performance fixture (LLR on the live cost)
# =============================================================================
OUT["perf"] = {"tasks": 500, "projects": 40, "staged_projects": 20, "stages_each": 4,
               "done_stages": 40, "other_boards": 2, "other_board_tasks": 200,
               "plan_lines": 9, "keystrokes": 3, "threshold_s": 0.25,
               "rule": "the second fastest of 3 keystrokes (the capture pad's LLR-5536 rule)"}

(HERE / "examples.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1) + "\n",
                                    encoding="utf-8")
print("taskboard:", taskboard.__file__)
print("engine:", ENGINE)
print("wrote", HERE / "examples.json")
