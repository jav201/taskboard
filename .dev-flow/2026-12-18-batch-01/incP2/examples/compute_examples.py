"""incP2 (the Plan view) — every computed example of `01-requirements.md` (rebuilt at E3).

Run from anywhere with the project interpreter:

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-18-batch-01/incP2/examples/compute_examples.py

- A throwaway HOME is forced BEFORE `taskboard` is imported; nothing is written outside
  `examples.json` beside this script, and only when the script runs as `__main__` (incP3's
  script imports this one and writes its own file). No clipboard, no network.
- TODAY is frozen at Friday 2026-12-18 (passed to every function; the clock is never read).
- The worktree root is put first on `sys.path`, so the shipped `taskboard` imported is the
  worktree's (`provenance.taskboard_file`).
- THE ENGINE (E3-P2-6, the conductor's E3 order item 2). P1's `taskboard/plan.py` is used when
  it is importable. Until it lands, P1's own mirror stands in: the engine and the round's
  fixture of `incP1/examples/compute_examples.py` are executed up to the line where P1's
  examples start (`o = {"today": ...}`), so nothing of P1's is written and no rule of P1's is
  restated here. `provenance.engine` says which ran. The fixture (the three boards of the round,
  their stages, ids, registry keys and Mexico's holidays) is P1's; P2 adds only the hues and the
  cards. The start day, the sizes, the waits and the messages are therefore P1's (item (f) of
  `incP1/e3-corrections.md`: the plan starts Fri Dec 18, QA waits 3, Jan 1 is a holiday).
- The line helpers (I-P1-7, R-E3-B8-5) are P1's `with_size`/`with_solo`; the alt keys' rule
  below is only which helper each key calls.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import types
import unicodedata
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

_HOME = tempfile.mkdtemp(prefix="incP2-home-")
os.environ["HOME"] = _HOME
os.environ["USERPROFILE"] = _HOME
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))

# R-E4-B8-14 (E4 integration of P2+P3): the script runs on the integrated tree. The few values
# that describe the seat BEFORE this increment (the shipped `p` row, the help's shipped list, the
# hint sites in views.py) are read from the increment base with the read-only `git show` (the
# seam incP3's script uses for the README), never typed; the base is P0+P1 integrated, so the
# help's lists hold P0's `y` row.
BASE = "ecfb236"                   # P2's and P3's increment base (the testers' RED base)


def base_source(rel: str) -> str:
    """`rel` (a repository path) as the increment base holds it (read-only `git show`)."""
    return subprocess.run(["git", "-C", str(REPO), "show", f"{BASE}:{rel}"], check=True,
                          capture_output=True, text=True, encoding="utf-8").stdout


def base_names(folder: str) -> list[str]:
    """The file names under `folder` at the increment base (read-only `git ls-tree`)."""
    out = subprocess.run(["git", "-C", str(REPO), "ls-tree", "--name-only", f"{BASE}:{folder}"],
                         check=True, capture_output=True, text=True, encoding="utf-8").stdout
    return sorted(out.split())


def base_module(rel: str):
    """A `taskboard` module as the increment base holds it, executed beside the tree's package
    (its relative imports resolve to the tree's modules)."""
    mod = types.ModuleType(f"taskboard._base_{Path(rel).stem}")
    mod.__package__ = "taskboard"
    mod.__file__ = f"{BASE}:{rel}"
    exec(compile(base_source(rel), mod.__file__, "exec"), mod.__dict__)
    return mod

# Textual's raw ESC-digit table, read BEFORE anything imports `taskboard.modals` (whose import
# runs the shipped `_unshadow_alt_digits`, LLR-4203.16)
from textual._ansi_sequences import ANSI_SEQUENCES_KEYS  # noqa: E402

RAW_TEXTUAL = {f"\x1b{n}": ANSI_SEQUENCES_KEYS.get(f"\x1b{n}") for n in range(10)}

import taskboard  # noqa: E402
from rich.cells import cell_len  # noqa: E402
from taskboard import dates, entries, keymap, models, views  # noqa: E402
from taskboard.models import Board, Project, Task  # noqa: E402

TODAY = date(2026, 12, 18)
assert TODAY.weekday() == 4, "TODAY is a Friday"
ONE = timedelta(days=1)
OUT: dict = {}

# =============================================================================
# 0. P1's engine: taskboard.plan when it exists, else P1's mirror (executed, never copied)
# =============================================================================
P1_SCRIPT = HERE.parents[1] / "incP1" / "examples" / "compute_examples.py"
P1_CUT = '\no = {"today": TODAY.isoformat()'


def _load_p1_mirror():
    if "incP1_mirror" in sys.modules:                          # incP3's script imports this one
        return sys.modules["incP1_mirror"]
    src = P1_SCRIPT.read_text(encoding="utf-8")
    at = src.find(P1_CUT)
    assert at > 0, "incP1's mirror changed shape: its examples no longer start at `o = {...}`"
    mod = types.ModuleType("incP1_mirror")
    mod.__file__ = str(P1_SCRIPT)
    sys.modules["incP1_mirror"] = mod                          # its dataclasses look it up
    exec(compile(src[:at], str(P1_SCRIPT), "exec"), mod.__dict__)   # defines; writes nothing
    os.environ["HOME"] = _HOME                                 # P1's prefix sets its own
    os.environ["USERPROFILE"] = _HOME
    return mod


P1M = _load_p1_mirror()
try:  # P1's module, once it lands (the E3 order: "switch to taskboard.plan when it exists")
    from taskboard import plan as _plan  # type: ignore  # noqa: E402
    ENG = SimpleNamespace(read_plan=_plan.read_plan, finished_stages=_plan.finished_stages,
                          size_of=_plan.size_of, busy_solo=_plan.busy_solo,
                          schedule=_plan.schedule, plan_records=_plan.plan_records,
                          with_size=_plan.with_size, with_solo=_plan.with_solo)
    ENGINE = "taskboard.plan (P1)"
except ImportError:
    ENG = SimpleNamespace(read_plan=P1M.read_plan, finished_stages=P1M.finished_stages,
                          size_of=P1M.size_of, busy_solo=P1M.busy_solo,
                          schedule=P1M.schedule, plan_records=P1M.plan_records,
                          with_size=P1M.with_size, with_solo=P1M.with_solo)
    ENGINE = ("P1's mirror: incP1/examples/compute_examples.py executed up to its examples "
              "(taskboard/plan.py absent)")

CAL = P1M.CAL                     # weekend {5, 6} + Mexico's holidays, no clock read (P1's)
assert date(2027, 1, 1) in CAL.holidays, "Jan 1 is a holiday on P1's calendar"


def day(d: date) -> str:
    return entries.day_label(d)          # `Tue Jan 12`, locale-free


def md(d: date) -> str:
    return entries.mon_d(d)              # `Jan 12`, locale-free


def plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def wd_from(a: date, b: date) -> int:
    """Working days after a through b (`dates.workdays_between`)."""
    return dates.workdays_between(a, b, CAL)


# =============================================================================
# 1. constants of the view (the values the requirements pin)
# =============================================================================
SIZES = {"196x62": (196, 62), "194x29": (194, 29), "80x24": (80, 24)}
SMALL = {"60x16": (60, 16), "40x12": (40, 12)}       # under 80×24 (E3-P2-16)
TEXT_MAX = 20_000
FIELD_MIN_ROWS = 8
HEAD_ROWS = 5            # header, legend, month row, day row, project row
BOTTOM_ROWS = 3          # clock row, status row, key line
FOOT_MIN_ROWS = 2        # the read-back row and one more
GANTT_MIN = 10
IDLE_MS = 120            # R-E3-B8-6: the preview recomputes after 120 ms without a key


def widths(w: int) -> dict:
    """The Plan's columns: field | gutter | size chip | gutter | gantt field | gutter | end chip.
    Under 80 columns the 80 tier's columns stay and the gantt field keeps 10 cells; the
    terminal clips what passes the width (E3-P2-16)."""
    if w >= 150:
        fld, chip = 34, 10
    elif w >= 100:
        fld, chip = 30, 9
    else:
        fld, chip = 24, 7
    end = 7 if w >= 100 else 6
    gantt = max(GANTT_MIN, w - fld - chip - end - 3)
    return {"field": fld, "chip": chip, "end": end, "gantt": gantt,
            "label": fld + chip + 1, "sum": fld + 1 + chip + 1 + gantt + 1 + end}


def field_rows(lines: int, h: int) -> int:
    return max(FIELD_MIN_ROWS, min(lines + 1, h - HEAD_ROWS - BOTTOM_ROWS - FOOT_MIN_ROWS))


def foot_rows(lines: int, h: int) -> int:
    return max(0, h - HEAD_ROWS - BOTTOM_ROWS - field_rows(lines, h))


OUT["layout"] = {}
for name, (w, h) in SIZES.items():
    wd = widths(w)
    OUT["layout"][name] = {
        **wd,
        "field_rows_9_lines": field_rows(9, h),
        "field_rows_0_lines": field_rows(0, h),
        "field_rows_40_lines": field_rows(40, h),
        "field_rows_max": h - HEAD_ROWS - BOTTOM_ROWS - FOOT_MIN_ROWS,
        "foot_rows_9_lines": foot_rows(9, h),
    }
    assert wd["sum"] == w, (name, wd)
OUT["layout_small"] = {}
for name, (w, h) in SMALL.items():
    wd = widths(w)
    OUT["layout_small"][name] = {**wd, "field_rows_9_lines": field_rows(9, h),
                                 "foot_rows_9_lines": foot_rows(9, h),
                                 "rows_drawn": HEAD_ROWS + field_rows(9, h) + foot_rows(9, h)
                                 + BOTTOM_ROWS,
                                 "clipped_cells": max(0, wd["sum"] - w)}
OUT["constants"] = {"text_max": TEXT_MAX, "field_min_rows": FIELD_MIN_ROWS,
                    "head_rows": HEAD_ROWS, "bottom_rows": BOTTOM_ROWS,
                    "foot_min_rows": FOOT_MIN_ROWS, "gantt_min_cells": GANTT_MIN,
                    "stages_max": models.STAGES_MAX, "idle_ms": IDLE_MS,
                    "axis_margin_before_days": 1, "axis_margin_after_days": 2,
                    "empty_axis_days": 60, "busy_reach_days": 21}

# =============================================================================
# 2. the fixture: P1's round (three boards, MX holidays) + the view's hues and cards
# =============================================================================
HUES = {"p-portal": "violet", "p-app": "sky", "p-initech": "lime", "p-globex": "blue",
        "c-q4": "pink", "c-q1": "fuchsia", "o-acme": "indigo", "o-mudanza": "green"}
CARDS = {"p-globex": ["Accesos a SAP", "Kickoff con Globex", "Contrato firmado"],
         "p-portal": ["Pruebas de carga"], "p-app": ["Build 1.2"],
         "o-mudanza": ["Cotizar camión", "Inventario"]}
assert set(HUES.values()) <= set(models.PROJECT_COLORS), HUES
BOARD_CAL_SETTING = {"calendar": {"countries": ["MX"], "add": [], "drop": []}}
BOARD_HUES = {"Desarrollo": "violet", "Comercial": "pink", "Operación": "green"}
KEYS = dict(P1M.KEYS)              # board name -> registry id (P1's `board_key`)


def build_board(name: str) -> Board:
    ps = []
    for sp in P1M.BOARDS[name]:
        p = Project(name=sp.name, color=HUES[sp.id], id=sp.id)
        p.stages = [dict(s) for s in sp.stages]        # stored dicts, `solo` kept (I-P1-6)
        p.archived = sp.archived
        ps.append(p)
    ts = [Task(t, project_id=sp.id, id=f"{sp.id}-t{i}")
          for sp in P1M.BOARDS[name] for i, t in enumerate(CARDS.get(sp.id, []))]
    b = Board(ps, ts, Path(_HOME) / KEYS[name] / "board.json",
              json.loads(json.dumps(BOARD_CAL_SETTING)), None)
    b.label = (name, BOARD_HUES[name])
    return b


BOARDS = {n: build_board(n) for n in ("Desarrollo", "Comercial", "Operación")}
DEV, OPS = BOARDS["Desarrollo"], BOARDS["Operación"]
# the index of finished stages (R-E3-B8-6, item (a)): one quadruple per readable board, built
# once when the Plan opens; the open board as held, the others as read_board_quiet gives them
QUADS = [(KEYS[n], n, BOARDS[n], CAL) for n in BOARDS]
FINISHED = ENG.finished_stages(QUADS)
BUSY = ENG.busy_solo(DEV, "p-globex", TODAY)          # item (c): P1's one slot rule
OUT["fixture"] = {
    "today": TODAY.isoformat(), "today_label": day(TODAY), "today_weekday": "Friday",
    "open_board": "Desarrollo", "open_board_key": KEYS["Desarrollo"],
    "other_boards": ["Comercial", "Operación"],
    "project": "Portal Globex", "project_id": "p-globex", "project_tasks": 3,
    "staged_card": {"title": "Pruebas de carga", "project": "Portal Acme",
                    "stages": len(P1M.BOARDS["Desarrollo"][0].stages)},
    "registry_keys": KEYS,
    "projects": {n: [{"id": p.id, "name": p.name, "colour": p.color,
                      "stages": [dict(s) for s in p.stages],
                      "cards": CARDS.get(p.id, [])} for p in b.projects]
                 for n, b in BOARDS.items()},
    "calendar": BOARD_CAL_SETTING["calendar"],
    "holidays_2026_12_to_2027_03": sorted(d.isoformat() for d in CAL.holidays
                                          if date(2026, 12, 1) <= d <= date(2027, 3, 31)),
    "index": {"finished": len(FINISHED),
              "boards": sorted({f.board for f in FINISHED}),
              "keys": sorted({f.board_key for f in FINISHED})},
    "busy": [[a.isoformat(), z.isoformat(), label] for a, z, label in BUSY],
}

OUT["provenance"] = {"engine": ENGINE, "p1_script": "incP1/examples/compute_examples.py",
                     "taskboard_file": taskboard.__file__,
                     "base": BASE + " (read-only git show: the seat, the help and the hint "
                             "sites before this increment; R-E4-B8-14)",
                     "home": "a throwaway mkdtemp folder", "today": TODAY.isoformat()}

# =============================================================================
# 3. the plan scenarios (the round's text) and every derived string
# =============================================================================
TEXT = P1M.OWNER_TEXT


def run(text: str, board="Desarrollo", finished=None, busy=None):
    pt = ENG.read_plan(text, TODAY)
    fin = FINISHED if finished is None else finished
    sizes = [ENG.size_of(s, fin, KEYS[board]) for s in pt.steps]
    b = BUSY if busy is None else busy
    sch = ENG.schedule(pt.steps, sizes, b, CAL, TODAY, pt.deadline)
    return pt, sizes, sch


def chip(row) -> str:
    z = row.size
    s = f"~{z.days}d" if z.estimated else f"{z.days}d"
    return s + (" !" if row.step.solo else "")


def plan_span(sch):
    a = min(r.start for r in sch.rows)
    z = max(r.end for r in sch.rows)
    return a, z, dates.workdays_between(a - ONE, z, CAL)


def would_start(row) -> date:
    """Item (d)/IP-5: the would-be start is the row's start less its wait in working days."""
    return dates.add_workdays(row.start, -row.wait, CAL)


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


NO_CLEAR = "no start day clears the solo slots"


def verdict(pt, sch) -> list[str]:
    a, z, wd = plan_span(sch)
    if pt.deadline is None:
        return [f"start {day(a)} → plan finish {day(z)}",
                f"{wd} working days · no deadline (type «by feb 26»)"]
    if sch.fits:
        room = wd_from(TODAY, sch.latest_start)
        return [f"deadline {day(pt.deadline)} · fits",
                f"laid back from it: start by {day(sch.latest_start)} ({room} wd from today)"]
    first = (f"it needed to start {day(sch.latest_start)}" if sch.latest_start is not None
             else NO_CLEAR)                                     # item (e), E3-P2-8
    return [f"deadline {day(pt.deadline)} · ▲ {sch.short} wd short",
            f"{first} · from today it ends {day(z)}"]


def wait_line(row) -> str | None:
    if not row.wait:
        return None
    return (f"┄ {row.step.name} waits {row.wait} wd: {row.behind} is solo too "
            f"({md(row.start)} instead of {md(would_start(row))})")


def source(z, width: int = 999) -> str:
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
        head = f"board median: {len(z.basis)} finished stages on {z.basis[0].board}"   # item (j)
        tail = f" ({lo}–{hi} wd)"
        return head + tail if cell_len(head + tail) <= width else head
    return "default: no finished stage to learn from"


READBACK_NONE = ("a stage per line · - task · ! solo · | alongside · 3d / 2w size · "
                 "~ size from history · by <day> deadline")


def readback(pt, sizes, sch, line_no: int) -> str:
    for r in sch.rows:
        if r.step.line_no == line_no:
            z = r.size
            parts = [r.step.name, f"~{z.days}d" if z.estimated else f"{z.days}d typed"]
            if r.step.solo:
                parts.append("solo")
            parts.append(f"{day(r.start)} → {day(r.end)}")
            head = " · ".join(parts)
            if r.wait:
                return head + f" · waits {r.wait} wd: {r.behind} is solo too"
            if z.estimated:
                return head + " · " + source(z)
            if r.step.alongside:
                return head + " · runs alongside the stage above"
            return head
        if line_no in r.step.task_lines:
            return f"a task of {r.step.name} · due {day(r.end)} with the stage"
    if pt.deadline is not None and line_no == pt.deadline_line:
        return " · ".join(verdict(pt, sch))
    for no, msg in pt.problems:
        if no == line_no:
            return f"line {no} is not read: {msg}"
    return READBACK_NONE


def scenario(text: str, cursor_line: int, board="Desarrollo", project="Portal Globex",
             ntasks=3, finished=None, busy=None) -> dict:
    pt, sizes, sch = run(text, board, finished, busy)
    a, z, wd = plan_span(sch)
    rows = []
    for r in sch.rows:
        rows.append({"line": r.step.line_no, "name": r.step.name, "chip": chip(r),
                     "start": r.start.isoformat(), "end": r.end.isoformat(),
                     "end_chip": md(r.end), "estimated": r.size.estimated,
                     "rung": r.size.rung, "wait": r.wait, "behind": r.behind,
                     "would_start": would_start(r).isoformat() if r.wait else None,
                     "bar_fill": "╍" if r.size.estimated else "━",
                     "solo": r.step.solo,
                     "tasks": list(r.step.tasks), "task_lines": list(r.step.task_lines)})
    est = [r for r in sch.rows if r.size.estimated]
    where = [{"name": r.step.name, "size": f"~{r.size.days}d", "rung": r.size.rung,
              "source": source(r.size),
              "basis": [[f.project, f.stage, f.board, f.days, f.board_key]
                        for f in r.size.basis]} for r in est]
    waits = [x for x in (wait_line(r) for r in sch.rows) if x]
    return {
        "text": text, "lines": len(text.split("\n")), "cursor_line": cursor_line,
        "header_left": f"◆ PLAN · {project} · {plural(ntasks, 'task')}, no stages",
        "header_right": header_right(pt, sizes, sch),
        "project_row": {"chip": f"{wd}wd", "start": a.isoformat(), "finish": z.isoformat(),
                        "end_chip": md(z)},
        "rows": rows,
        "deadline": pt.deadline.isoformat() if pt.deadline else None,
        "deadline_line": pt.deadline_line,
        "deadline_chip": md(pt.deadline) if pt.deadline else None,
        "fits": sch.fits, "short": sch.short,
        "latest_start": sch.latest_start.isoformat() if sch.latest_start else None,
        "plan_rule": f"PLAN · {plural(len(sch.rows), 'stage')} · "
                     f"{plural(sum(len(r.step.tasks) for r in sch.rows), 'task')}",
        "verdict": verdict(pt, sch), "waits": waits, "where": where,
        "readback": readback(pt, sizes, sch, cursor_line),
        "problems": [list(p) for p in pt.problems],
    }


OUT["scenarios"] = {
    "typed": scenario(TEXT, 2),
    "deadline": scenario(TEXT + "\nby mar 26", 10),
    "late": scenario(TEXT + "\nby feb 26", 7),
    "sizekey": scenario(TEXT.replace("Capacitación", "Capacitación 5"), 8),
}
_typed = OUT["scenarios"]["typed"]
assert _typed["rows"][0]["start"] == "2026-12-18", "the plan starts on TODAY, as P1's (f)"
assert [r["wait"] for r in _typed["rows"] if r["name"] == "QA"] == [3], "QA waits 3, as P1's"
assert OUT["scenarios"]["deadline"]["latest_start"] == "2027-01-12", "by mar 26: start by Jan 12"
assert (OUT["scenarios"]["late"]["latest_start"], OUT["scenarios"]["late"]["short"]) \
    == ("2026-12-09", 7), "by feb 26: needed to start Dec 9, 7 short"
_typed["busy_rows"] = [
    {"label": f"! {label}", "start": a.isoformat(), "end": z.isoformat(), "end_chip": md(z)}
    for a, z, label in BUSY]
_typed["board_rows"] = [
    {"label": f"▾ {p.name}", "end_chip": md(max(models.parse_iso(s["end"]) for s in p.stages))}
    for p in DEV.projects
    if p.id != "p-globex" and not p.archived and p.stages
    and any(s["state"] != "done" for s in p.stages)]
_typed["rule_board"] = "THE BOARD IN THOSE WEEKS · Desarrollo's other projects"
_typed["rule_where"] = "WHERE EACH ~ COMES FROM · real working days of finished stages"

# the default rung: Operación's own board has no finished stage, and no finished stage of any
# readable board shares a word with these steps
OUT["scenarios"]["default"] = scenario(
    "Cotizar mudanza\nEmpacar archivo\n! Mudanza\nInstalar red y equipos", 1,
    "Operación", "Mudanza de oficina", 2, None, ENG.busy_solo(OPS, "o-mudanza", TODAY))
assert all(w["rung"] == "default" for w in OUT["scenarios"]["default"]["where"])

# a late plan no start day clears (P1's `deadline.no_clear`, item (e)): a solo stage of another
# project on the board holds 2024-01-01 → 2027-12-31
ETERNO = Board([Project(name="Eterno", color="pink", id="e-eterno"),
                Project(name="Portal Globex", color="blue", id="p-globex")], [],
               Path(_HOME) / "eterno" / "board.json", json.loads(json.dumps(BOARD_CAL_SETTING)))
ETERNO.projects[0].stages = [{"id": "e1", "name": "QA", "start": "2024-01-01",
                              "end": "2027-12-31", "state": "active", "closed": None,
                              "solo": True}]
OUT["scenarios"]["no_clear"] = scenario(
    "! QA 2\nby 2027-01-15", 1, busy=ENG.busy_solo(ETERNO, "p-globex", TODAY))
assert OUT["scenarios"]["no_clear"]["latest_start"] is None, "P1's no_clear: latest_start None"

# a problem line (P1's message, verbatim)
_pp = ENG.read_plan("Diseño\nby banana", TODAY)
OUT["scenarios"]["problem"] = {"text": "Diseño\nby banana", "line": _pp.problems[0][0],
                               "message": _pp.problems[0][1],
                               "row": f"? {_pp.problems[0][1]}"}

# the live keystrokes: line 10 typed key by key, each key followed by the idle; the keys pass
# through three rungs (no word yet → the board median; `QA` → similar; a size → typed)
LIVE_KEYS = "QA final 4"
live = []
base = TEXT + "\n"
for i in range(1, len(LIVE_KEYS) + 1):
    pt, sizes, sch = run(base + LIVE_KEYS[:i])
    last = sch.rows[-1]
    live.append({"typed": LIVE_KEYS[:i], "last_name": last.step.name,
                 "chip": chip(last), "rung": last.size.rung})
assert {x["rung"] for x in live} == {"board", "similar", "typed"}, live
OUT["scenarios"]["live"] = live
OUT["scenarios"]["burst"] = {"keys": LIVE_KEYS, "pause_ms": 0, "recomputes": 1,
                             "final_chip": live[-1]["chip"], "idle_ms": IDLE_MS}


# =============================================================================
# 4. the alt keys: which P1 helper each key calls (I-P1-7, R-E3-B8-5, items (h), (i))
# =============================================================================
def alt_key(line: str, key: str) -> str:
    """`alt+1…6` → `with_size(line, n)`; `alt+0` → `with_size(line, None)`; `alt+s` →
    `with_solo(line, True)`, or `with_solo(line, False)` when that leaves the line as it is.
    A line the helper leaves unchanged stays unchanged (task, deadline and blank lines)."""
    if key == "alt+s":
        on = ENG.with_solo(line, True)
        return on if on != line else ENG.with_solo(line, False)
    n = int(key.split("+")[1])
    return ENG.with_size(line, n if n else None)


def one_line(line: str) -> dict:
    p = ENG.read_plan(line, TODAY)
    st = p.steps[0] if p.steps else None
    return {"name": st.name if st else None, "size": st.size if st else None,
            "solo": st.solo if st else None, "alongside": st.alongside if st else None,
            "problem": p.problems[0][1] if p.problems else None}


KEY_CASES = {
    "alt5_on_capacitacion": ("Capacitación", "alt+5"),
    "alt3_replaces_3w": ("Desarrollo 3w", "alt+3"),
    "alt3_replaces_upper_W": ("QA 2W", "alt+3"),
    "alt5_on_tilde": ("Fase 2 ~", "alt+5"),
    "alt2_fixes_a_problem": ("QA 0", "alt+2"),
    "alt0_drops_size": ("Lanzamiento 2", "alt+0"),
    "alt0_no_size": ("Diseño", "alt+0"),
    "alt0_keeps_number_in_name": ("Fase 2 5d", "alt+0"),
    "alt0_on_tilde": ("Fase 2 ~", "alt+0"),
    "alts_adds_solo": ("Capacitación", "alt+s"),
    "alts_drops_solo": ("! QA", "alt+s"),
    "alts_drops_solo_unspaced": ("!QA", "alt+s"),
    "alts_drops_solo_run": ("!! QA", "alt+s"),
    "alts_drops_solo_keeps_bar": ("!| QA", "alt+s"),
    "alts_keeps_alongside": ("| Integración con SAP", "alt+s"),
    "alts_keeps_indent": ("  Diseño", "alt+s"),
    "alt5_on_task": ("  - Mockups", "alt+5"),
    "alt5_on_deadline": ("by mar 26", "alt+5"),
    "alt5_on_blank": ("", "alt+5"),
    "alts_on_task": ("  - Mockups", "alt+s"),
}
OUT["keys_on_line"] = {}
for k, (before, key) in KEY_CASES.items():
    after = alt_key(before, key)
    OUT["keys_on_line"][k] = {"before": before, "key": key, "after": after,
                              "unchanged": after == before, "reads_before": one_line(before),
                              "reads_after": one_line(after)}
assert OUT["keys_on_line"]["alt0_keeps_number_in_name"]["after"] == "Fase 2 ~"
assert OUT["keys_on_line"]["alt3_replaces_3w"]["after"] == "Desarrollo 3"
OUT["keys_on_line_rule"] = {"alt+1…6": "plan.with_size(line, n)", "alt+0":
                            "plan.with_size(line, None)",
                            "alt+s": "plan.with_solo(line, True), else plan.with_solo(line, "
                                     "False) when the first leaves the line as it is",
                            "cursor": "the end of the rewritten line"}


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
    lo, hi = min(days) - ONE, max(days) + 2 * ONE
    return views.gantt_axis(widths(w)["gantt"], TODAY, lo, hi, lo)


OUT["axis"] = {}
for name, (w, h) in SIZES.items():
    scn = OUT["scenarios"]["typed"]
    ax = axis_for(scn, w)
    stage_rows = {}
    for r in scn["rows"]:
        stub = models.Stage(id="x", name=r["name"], start=r["start"], end=r["end"])
        cells = views._stage_cells(ax, stub, "sky", TODAY)
        glyphs = "".join(g for g, _t in cells).replace(" ", "")
        drawn = [x for x, (g, _t) in enumerate(cells) if g != " "]
        stage_rows[r["name"]] = {"first_cell": drawn[0] if drawn else None,
                                 "last_cell": drawn[-1] if drawn else None,
                                 "glyphs_shipped": glyphs}
    OUT["axis"][name] = {"start": ax.start.isoformat(), "k": ax.k, "w": ax.w,
                         "today_cell": ax.tc, "rows": stage_rows}
OUT["ruler_label"] = f"today {day(TODAY)}"
for name, (w, h) in SIZES.items():
    ax = axis_for(OUT["scenarios"]["deadline"], w)
    OUT["axis"][name]["deadline"] = {"start": ax.start.isoformat(), "k": ax.k, "w": ax.w,
                                     "today_cell": ax.tc}
    ax = views.gantt_axis(widths(w)["gantt"], TODAY, TODAY - ONE,
                          TODAY + timedelta(days=62), TODAY - ONE)
    OUT["axis"][name]["empty"] = {"start": ax.start.isoformat(), "k": ax.k, "w": ax.w}

# =============================================================================
# 6. the copy (every fixed text, with placeholders) and the cues
# =============================================================================
OUT["copy"] = {
    "title": "◆ PLAN · <project> · <N> task(s), no stages",
    "legend_left": "STEPS · one per line",
    # E4-P23-5 (E4 integration): no second person (test_prism_laws), R-E4-B8-13's rule
    "legend_full": "┣━┫ typed size  ┣╍┫ ~ from finished stages  ┄ waits for a solo slot"
                   "  ▼ deadline",
    "legend_short": "┣━┫ typed  ┣╍┫ ~  ┄ waits  ▼",
    "hint": "← type the project's stages, one per line — no dates, no sizes needed",
    "task_chip": "task", "deadline_chip": "deadline",
    "problem_row": "? <message>",
    "readback_none": READBACK_NONE,
    "readback_task": "a task of <stage> · due <Ddd Mon D> with the stage",
    "readback_problem": "line <n> is not read: <message>",
    "no_clear": NO_CLEAR,
    "preview_failed": "plan preview failed: <reason>",
    "overflow": "… <N> more rows: a taller window shows every source; the cursor line's is above",
    "unreadable_one": "1 board could not be read: its finished stages are not counted",
    "unreadable_many": "<n> boards could not be read: their finished stages are not counted",
    "rule_plan": "PLAN · <S> stage(s) · <T> task(s)",
    "rule_where": "WHERE EACH ~ COMES FROM · real working days of finished stages",
    "rule_board": "THE BOARD IN THOSE WEEKS · <board>'s other projects",
    "rule_how": "HOW TO WRITE IT",
    "cues": [["Diseño", "a stage; with no size it takes one from finished stages (~)"],
             ["Desarrollo 3w", "a size: 3 or 3d working days, 2w weeks"],
             # R-E4-B8-13 (E4 integration): the cue is English, `Phase 2 ~` (was `Fase 2 ~`)
             ["Phase 2 ~", "a name that ends in a number: ~ takes the size from history"],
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
    "text_cap": "The Plan takes at most 20,000 characters — the edit was not made.",
    "notice_title": "Plan",
}
# each cue's typed form reads as its words say (R-OWN-8-1 for the `~` row)
OUT["cue_readings"] = {c[0]: one_line(c[0]) for c in OUT["copy"]["cues"]}
assert OUT["cue_readings"]["Phase 2 ~"] == {"name": "Phase 2", "size": None, "solo": False,
                                            "alongside": False, "problem": None}


class _Boom(Exception):
    pass


OUT["copy_examples"] = {
    "refuse_has_stages": "Portal Acme already has stages: the Plan opens on a project without "
                         "stages.",
    "text_cap": f"The Plan takes at most {TEXT_MAX:,} characters — the edit was not made.",
    "unreadable_two": "2 boards could not be read: their finished stages are not counted",
    "preview_failed_zero": f"plan preview failed: {ZeroDivisionError.__name__}: "
                           f"division by zero",
    "preview_failed_bare": f"plan preview failed: {_Boom.__name__}",
    "preview_failed_rule": "<reason> = the exception's class name, then `: ` and its text when "
                           "the text is not empty; painted literally, cut with … to the row",
}
# the empty-board hints of views.py that name the new-project key (E3-P2-4, views.py part)
_VSRC = base_source("taskboard/views.py")          # before P2 (R-E4-B8-14)
_HINT_BEFORE = "  (no projects — press 'p' to add one)"
OUT["views_hints"] = {"before": _HINT_BEFORE, "after": "  (no projects — press 'Q' to add one)",
                      "sites_before": _VSRC.count(_HINT_BEFORE),
                      "functions": ["views.render_swimlanes", "views._kanban_matrix"]}
assert OUT["views_hints"]["sites_before"] == 2, OUT["views_hints"]

# =============================================================================
# 7. the key line at each width (shipped keymap.key_line) and the seat's `p` row
# =============================================================================
PLAN_KEYS = [("ctrl+s", "Keep"), ("esc", "Close · the draft waits"), ("alt+1…6", "Size"),
             ("alt+0", "Size from history ~"), ("alt+s", "Solo"), ("↵", "New line")]
OUT["key_line"] = {"pairs": PLAN_KEYS,
                   "dropped": ["alt+7", "alt+8", "alt+9"],
                   "dropped_why": "on Windows Terminal (legacy ESC <digit>) Textual 8.2.8 reads "
                                  "them as ¶ • ª; the shipped unshadowing covers ESC 0..6 only"}
for name, (w, h) in {**SIZES, **SMALL}.items():
    OUT["key_line"][name] = keymap.key_line(PLAN_KEYS, max(1, w - 2)).plain
BASE_KEYMAP = base_module("taskboard/keymap.py")   # the seat before P2 (R-E4-B8-14)
OUT["seat"] = {
    "p": {"keys": "p", "show": "p", "action": "plan", "label": "Plan", "bar": False,
          "views": None},
    "shipped_p": next({"action": k.action, "label": k.label} for k in BASE_KEYMAP.KEYMAP
                      if k.keys == "p"),
}

# the `?` help's pinned global line (HLR-1603) with P2's row alone: `p Plan` for `p New proj`
from taskboard.modals import global_lines  # noqa: E402

_shipped = [f"{k.show} {k.label}" for k in BASE_KEYMAP.global_keys("kanban")]
_after = ["p Plan" if e == "p New proj" else e for e in _shipped]
assert "p New proj" in _shipped
OUT["help_global"] = {"shipped": _shipped, "after_p2": _after, "rows": {}}
for _w in (36, 40, 56, 60, 76, 96, 116, 156, 192):
    a, b = len(global_lines(_shipped, _w)), len(global_lines(_after, _w))
    OUT["help_global"]["rows"][str(_w)] = {"shipped": a, "after_p2": b}
OUT["help_global"]["after_p2_76"] = global_lines(_after, 76)

# =============================================================================
# 8. every glyph the view draws: one cell, narrow or ambiguous (capture honesty)
# =============================================================================
# R-E4-B8-15 (E4 integration): the key line's `↵` and the copy's `—` are the Plan's own too
GLYPHS = "◆┣━┫╍┄▼┊●─┤╶╴▾▸!~←→«»…┃╎┆·◂▲–│↵—"
OUT["glyphs"] = {g: {"codepoint": f"U+{ord(g):04X}", "cell_len": cell_len(g),
                     "east_asian_width": unicodedata.east_asian_width(g)} for g in GLYPHS}
assert all(v["cell_len"] == 1 and v["east_asian_width"] in ("N", "Na", "A")
           for v in OUT["glyphs"].values()), OUT["glyphs"]
OUT["glyphs_wide_probe"] = {g: cell_len(g) for g in ("日", "🚀", "é", "e\u0301")}
# a stored name with a newline and a tab (E3-P2-12): read through the shipped views._plain_line
_HOSTILE = "Acme\nX\tY"
OUT["plain_line"] = {"stored": _HOSTILE, "painted": views._plain_line(_HOSTILE),
                     "slot_label": views._plain_line(f"{_HOSTILE} · QA"),
                     "cells": cell_len(views._plain_line(_HOSTILE))}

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
from textual._xterm_parser import XTermParser  # noqa: E402

AFTER_UNSHADOW = {f"\x1b{n}": ANSI_SEQUENCES_KEYS.get(f"\x1b{n}") for n in range(10)}


def parse(seq: str) -> list[str]:
    p = XTermParser()
    out = [e.key for e in p.feed(seq) if hasattr(e, "key")]
    out += [e.key for e in p.feed("") if hasattr(e, "key")]
    return out


FORMS = {
    "p": ("p", "p"), "ctrl+s": ("\x13", "\x1b[115;5u"),
    "escape": ("\x1b", "\x1b[27u"),
    **{f"alt+{n}": (f"\x1b{n}", f"\x1b[{48 + n};3u") for n in range(10)},
    "alt+s": ("\x1bs", "\x1b[115;3u"), "enter": ("\r", "\r"),
    "tilde": ("~", "~"),          # item (n): `~` typed into the field (text on both forms)
}
OUT["key_delivery"] = {}
OUT["key_delivery_tables"] = {
    "textual_8_2_8_esc_digit_table": {k.encode("unicode_escape").decode(): v
                                      for k, v in RAW_TEXTUAL.items()},
    "after_shipped_unshadow": {k.encode("unicode_escape").decode(): v
                               for k, v in AFTER_UNSHADOW.items()},
    "windows_terminal_kitty_flags": "none (incC evidence wt-kitty-query.log, WT 1.24.12741): "
                                    "the legacy form is what Windows Terminal sends",
    "tilde_dead_key": "not checked: on some Spanish layouts `~` is an AltGr dead key; the "
                      "owner's Windows Terminal pass and E5's kitty capture confirm it",
}
for key, (legacy, kitty) in FORMS.items():
    OUT["key_delivery"][key] = {"legacy": [legacy.encode("unicode_escape").decode(),
                                           parse(legacy)],
                                "kitty": [kitty.encode("unicode_escape").decode(),
                                          parse(kitty)]}


# =============================================================================
# 11. the paste cleaning, the draft, the scroll case, the date change, the quiet calendar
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
OUT["draft_key"] = {"shape": "(str(app.board.path), project_id)",
                    "value": {"text": "<the field's text>", "project": "<the project's name>"},
                    "example": [str(DEV.path), "p-globex"]}
SCROLL = "\n".join(f"Etapa {n} 1" for n in range(1, 41))
_pt, _sz, _sch = run(SCROLL)
OUT["scroll"] = {"text": SCROLL, "lines": 40, "size": "194x29",
                 "field_rows": field_rows(40, 29),
                 "cursor_line": 40,
                 "end_chips": {str(r.step.line_no): md(r.end) for r in _sch.rows}}

# the date change while the Plan is open (E3-P2-13): the reading with TODAY + 1 (a Saturday:
# the plan's first day moves to Monday) — the index unchanged, the busy re-derived
_TOMORROW = TODAY + ONE
_pt2 = ENG.read_plan(TEXT, _TOMORROW)
_sz2 = [ENG.size_of(s, FINISHED, KEYS["Desarrollo"]) for s in _pt2.steps]
_sch2 = ENG.schedule(_pt2.steps, _sz2, ENG.busy_solo(DEV, "p-globex", _TOMORROW), CAL,
                     _TOMORROW, _pt2.deadline)
OUT["date_change"] = {"today": _TOMORROW.isoformat(),
                      "first_start": min(r.start for r in _sch2.rows).isoformat(),
                      "ruler_label": f"today {day(_TOMORROW)}",
                      "header_right": header_right(_pt2, _sz2, _sch2)}

# a board file read quietly keeps its stored settings (the per-board calendar, item (a))
_US = {"calendar": {"countries": ["US"], "add": [], "drop": []}}
_cal_default = models.board_calendar(Board([], [], Path(_HOME) / "q" / "board.json"))
_cal_kept = models.board_calendar(Board([], [], Path(_HOME) / "q" / "board.json", _US))
OUT["quiet_calendar"] = {"stored_settings": _US,
                         "probe": "2027-02-01",
                         "holiday_without_settings": date(2027, 2, 1) in _cal_default.holidays,
                         "holiday_with_settings": date(2027, 2, 1) in _cal_kept.holidays}
assert OUT["quiet_calendar"]["holiday_without_settings"] != \
    OUT["quiet_calendar"]["holiday_with_settings"], OUT["quiet_calendar"]

# =============================================================================
# 12. the performance fixture (the preview's cost, R-E3-B8-6, item (l)); no timing stored
# =============================================================================
OUT["perf"] = {"tasks": 500, "projects": 40, "staged_projects": 20, "stages_each": 4,
               "other_boards": 2, "other_board_tasks": 200,
               "index_finished": 5000,
               "index_shape": "P1's performance.keystroke history (incP1 examples)",
               "plan_text": "32 stage lines `<word> <k> ~`, every other one solo, then "
                            "`by +52w` (P1's performance.keystroke text)",
               "size": "196x62", "runs": 5, "rule": "the second fastest of 5 previews",
               "threshold_s": 0.10,
               "span": "from the idle timer's call to the end of the repaint (the reading and "
                       "every row's Text built and set); Textual's compositor is not counted",
               "platforms": ["Linux", "windows-latest (CI)"],
               "burst_keys": 20, "burst_recomputes": 1, "idle_ms": IDLE_MS}


def write() -> Path:
    path = HERE / "examples.json"
    path.write_text(json.dumps(OUT, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print("taskboard:", taskboard.__file__)
    print("engine:", ENGINE)
    print("wrote", write())
