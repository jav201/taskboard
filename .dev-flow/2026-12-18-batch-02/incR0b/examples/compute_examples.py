"""Computed examples for incR0b (batch 2026-12-18-batch-02): the three 80x24 frames (a one-cell
stage and its task, the deadline chip, the help's Legend column) and a roadblock's days without
follow-up in working days (the notice tray, the stage gantt, the LOG blocks). Every value
`01-requirements.md` cites is read from `examples.json`, which this script writes; none is typed.

Derived from incR0's E1 script (`incR0/examples/compute_examples.py`) at E3, with the rulings
applied: the one-cell form only where one stage owns the row (R-E3-B9-4, E3-R0-7); the task's
`╶╴` (E3-R0-8); the help decides on its fixed Legend lines (E3-R0-17); TC-7043 masks the pinned
foot (R-E3-B9-1); the working days (R-OWN-9-2, R-E3-B9-3, E3-R0-2/3/4).

How:
- HOME is a throwaway folder, set BEFORE `taskboard` is imported; the clipboard is stubbed;
  TODAY is frozen at Friday 2026-12-18 (`tests/plan_view_fixture.freeze`).
- The shipped facts come from the shipped code (`views`, `plan_view`, `tray`, the real
  `TaskboardApp` through `run_test`). The boards: P2's `plan_view_fixture`, batch 8's
  `tray_fixture` (the tray's five boards) and batch 7's `stage_gantt_fixture` (the stage gantt).
- R0b's rules are MIRRORED below (`r0b_*`). The "after" frames are the product's own drawing
  with the mirror patched in: `views._stage_cells`/`stage_cells` and `plan_view.plan_widths`
  replaced, and `plan_view.line_row`, `plan_view.board_rows`, `tray._roadblock_lines` and five
  `views` functions recompiled from their shipped source with the one changed line each
  (`patched`, every replacement asserted to occur exactly once).
- Writes only `examples.json` beside this file (and board files under the throwaway HOME).

    /home/javierg/github/taskboard/.venv/bin/python compute_examples.py   (from any folder)
"""
from __future__ import annotations

import asyncio
import atexit
import dataclasses
import inspect
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import textwrap
import time
from datetime import date, timedelta

HOME = tempfile.mkdtemp(prefix="tb-r0b-examples-")
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]
sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
assert (ROOT / "taskboard").is_dir(), ROOT
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402

import taskboard  # noqa: E402
assert pathlib.Path(taskboard.__file__).resolve().is_relative_to(ROOT.resolve())
import plan_view_fixture as pf  # noqa: E402

MP = pytest.MonkeyPatch()
pf.freeze(MP)
from taskboard import app as app_mod, dates, models, modals, plan_view, tray, views  # noqa: E402
from rich.cells import cell_len  # noqa: E402
from rich.text import Text  # noqa: E402

for m in (models, app_mod, modals):
    for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                    ("grab_clipboard_image", None)):
        if hasattr(m, fn):
            MP.setattr(m, fn, lambda *a, _r=ret, **k: _r)

TODAY = pf.TODAY
OUT: dict = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A")}
assert OUT["today"] == "2026-12-18" and OUT["today_weekday"] == "Friday"
import importlib.metadata  # noqa: E402
OUT["textual"] = importlib.metadata.version("textual")

STORE = pathlib.Path(HOME) / ".taskboard"


def patched(module, name: str, reps: list[tuple[str, str]]):
    """`module.name` recompiled from its shipped source with each `(old, new)` replaced; each
    `old` must occur exactly once. Its globals are the module's own."""
    src = textwrap.dedent(inspect.getsource(getattr(module, name)))
    for old, new in reps:
        assert src.count(old) == 1, (module.__name__, name, old, src.count(old))
        src = src.replace(old, new)
    ns: dict = {}
    exec(compile(src, f"<r0b mirror of {module.__name__}.{name}>", "exec"), module.__dict__, ns)
    return ns[name]


def fresh():
    shutil.rmtree(STORE, ignore_errors=True)
    return pf.build(STORE)


def screen_text(app) -> list[str]:
    from rich.console import Console
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True,
                  color_system="truecolor", record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True,
                                                   screen_stack=app._background_screens))
    return [r.rstrip() for r in con.export_text(clear=False).split("\n")[:h]]


def glyphs(cells) -> str:
    return "".join(g if g != " " else "." for g, _t in cells)


# =============================================================================================
# 80x24: the one-cell stage, its task and the deadline chip (the Plan)
# =============================================================================================
def r0b_stage_cells(ax, stage, tone: str, today=None, state=None, fill: str = "━",
                    form: bool = True):
    """LLR-5907.1–.6 mirrored: the shipped `views._stage_cells` with the two-cell form. A plan
    span whose start and end fall in one cell inside a field of at least 2 cells draws `┣` there
    and `┫` in the next cell (`┣` in the cell before when it is the last), unless `form` is
    off (the Plan's BOARD rows, LLR-5907.6); an overrun runs from the form's `┫` (when the
    closed day's cell is not past it, the form's `┫` is in `soon`); the today rule and the edge
    clips read the stage's own cells as shipped."""
    from taskboard.models import parse_iso
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(stage.start), parse_iso(stage.end)
    if s is None or e is None:
        return cells
    a0 = a = ax.cell(s)
    b0 = b = ax.end_cell(e)
    one = form and a == b and 0 <= a < ax.w and ax.w >= 2
    if one:
        a, b = (a, a + 1) if a + 1 < ax.w else (a - 1, a)
    for x in range(max(0, a), min(ax.w, b + 1)):
        cells[x] = (fill, tone)
    if 0 <= a < ax.w:
        cells[a] = ("┣", tone)
    if 0 <= b < ax.w:
        cells[b] = ("┫", tone)
    reach = b0
    closed = parse_iso(stage.closed)
    if closed is not None and closed > e:
        z = ax.end_cell(closed)
        reach = z
        if one and z <= b:
            cells[b] = ("┫", "soon")
        else:
            for x in range(max(0, b + 1), min(ax.w, z + 1)):
                cells[x] = ("┅", "soon")
            if 0 <= z < ax.w:
                cells[z] = ("┫", "soon")
            b = z
    if a < 0:
        cells[0] = (views.OFF_LEFT, "mut")
    if b >= ax.w:
        cells[-1] = (views.OFF_RIGHT, "mut")
    if a0 < ax.tc <= reach and 0 <= ax.tc < ax.w:
        cells[ax.tc] = (" ", "dim")
    return cells


SHIPPED_STAGE_CELLS = views._stage_cells
SHIPPED_STAGE_CELLS_PUB = views.stage_cells
SHIPPED_PLAN_WIDTHS = plan_view.plan_widths
SHIPPED_LINE_ROW = plan_view.line_row
SHIPPED_BOARD_ROWS = plan_view.board_rows

# `views.stage_cells` gains `form` and hands it on (LLR-5907.6)
R0B_STAGE_CELLS_PUB = patched(views, "stage_cells", [
    ('fill: str = "━", closed: date | None = None)',
     'fill: str = "━", closed: date | None = None, form: bool = True)'),
    ("return _stage_cells(ax, stub, tone, today, None, fill)",
     "return _stage_cells(ax, stub, tone, today, None, fill, form)"),
])
# the Plan's BOARD rows draw every stage as shipped (LLR-5907.6)
R0B_BOARD_ROWS = patched(plan_view, "board_rows", [
    ('today, "━", closed)', 'today, "━", closed, form=False)'),
])
# a task whose span falls in one cell draws `╶╴` on its stage's two cells (LLR-5907.7)
R0B_LINE_ROW = patched(plan_view, "line_row", [
    ("""        a, b = ax.cell(row.start), ax.end_cell(row.end)
        for x in range(max(0, a), min(ax.w, b + 1)):
            cells[x] = ("─", "dim")""",
     """        a, b = ax.cell(row.start), ax.end_cell(row.end)
        if a == b and 0 <= a < ax.w and ax.w >= 2:
            a, b = (a, a + 1) if a + 1 < ax.w else (a - 1, a)
        for x in range(max(0, a), min(ax.w, b + 1)):
            cells[x] = ("─", "dim")"""),
])


def r0b_plan_widths(width: int):
    """LLR-5908.1: the size chip is 8 cells under 100 columns (was 7); the gantt field gives the
    cell. 150+ and 100–149 unchanged."""
    w = SHIPPED_PLAN_WIDTHS(width)
    if width >= 100:
        return w
    return plan_view.PlanWidths(w.field, 8, w.end, max(plan_view.GANTT_MIN, w.gantt - 1))


def r0b_task_cells(ax, start: date, end: date) -> list[tuple[str, str]]:
    """LLR-5907.7 mirrored at layer 0: the task branch of `line_row` with the form."""
    cells = [(" ", "dim")] * ax.w
    a, b = ax.cell(start), ax.end_cell(end)
    if a == b and 0 <= a < ax.w and ax.w >= 2:
        a, b = (a, a + 1) if a + 1 < ax.w else (a - 1, a)
    for x in range(max(0, a), min(ax.w, b + 1)):
        cells[x] = ("─", "dim")
    if 0 <= a < ax.w:
        cells[a] = ("╶", "dim")
    if 0 <= b < ax.w:
        cells[b] = ("╴", "dim")
    return cells


def shipped_task_cells(ax, start: date, end: date) -> list[tuple[str, str]]:
    """The shipped task branch of `line_row` (`plan_view.py` `elif kind == "task"`)."""
    cells = [(" ", "dim")] * ax.w
    a, b = ax.cell(start), ax.end_cell(end)
    for x in range(max(0, a), min(ax.w, b + 1)):
        cells[x] = ("─", "dim")
    if 0 <= a < ax.w:
        cells[a] = ("╶", "dim")
    if 0 <= b < ax.w:
        cells[b] = ("╴", "dim")
    return cells


def find_row(lines: list[str], needle: str, start: int = 0) -> tuple[int, str]:
    for i, line in enumerate(lines):
        if i >= start and needle in line:
            return i, line
    raise AssertionError(f"{needle!r} not on screen:\n" + "\n".join(lines))


def patch_r0b() -> None:
    MP.setattr(views, "_stage_cells", r0b_stage_cells)
    MP.setattr(views, "stage_cells", R0B_STAGE_CELLS_PUB)
    MP.setattr(plan_view, "plan_widths", r0b_plan_widths)
    MP.setattr(plan_view, "line_row", R0B_LINE_ROW)
    MP.setattr(plan_view, "board_rows", R0B_BOARD_ROWS)


def unpatch_r0b() -> None:
    MP.setattr(views, "_stage_cells", SHIPPED_STAGE_CELLS)
    MP.setattr(views, "stage_cells", SHIPPED_STAGE_CELLS_PUB)
    MP.setattr(plan_view, "plan_widths", SHIPPED_PLAN_WIDTHS)
    MP.setattr(plan_view, "line_row", SHIPPED_LINE_ROW)
    MP.setattr(plan_view, "board_rows", SHIPPED_BOARD_ROWS)


async def plan_frame(text: str, size: tuple[int, int], r0b: bool) -> list[str]:
    if r0b:
        patch_r0b()
    try:
        built = fresh()
        app = pf.make_app(built)
        async with app.run_test(size=size) as pilot:
            await pf.boot(pilot, app)
            await pf.open_plan(pilot, app, draft=text)
            await pf.idle(pilot)
            return screen_text(app)
    finally:
        unpatch_r0b()


def bar_unit_cases() -> dict:
    """LLR-5907.1–.5 on a synthetic 20-cell axis at 3 days per cell: the shipped cells and the
    mirror's, as strings of glyphs (a blank cell is `.`)."""
    ax = views.gantt_axis(20, TODAY, TODAY, TODAY + timedelta(days=59), TODAY)
    assert ax.k == 3, ax.k
    day = lambda x: ax.day(x)       # noqa: E731 — the first day of cell x
    cases = {
        "mid": (day(8), day(8) + timedelta(days=1), None),
        "last_cell": (day(19), day(19) + timedelta(days=1), None),
        "first_cell": (day(0), day(0) + timedelta(days=1), None),
        "two_cells": (day(8), day(9), None),
        "overrun_far": (day(8), day(8) + timedelta(days=1), day(12)),
        "overrun_next": (day(8), day(8) + timedelta(days=1), day(9)),
        "overrun_same": (day(8), day(8) + timedelta(days=1), day(8) + timedelta(days=2)),
        "today_in_cell": (TODAY, TODAY + timedelta(days=1), None),
    }
    axt = views.gantt_axis(20, TODAY, TODAY - timedelta(days=30), TODAY + timedelta(days=29),
                           TODAY - timedelta(days=30))
    s_t = axt.day(axt.tc - 1)
    st_t = models.Stage(id="x", name="", start=s_t.isoformat(),
                        end=(s_t + timedelta(days=1)).isoformat())
    out = {"axis": {"w": ax.w, "k": ax.k, "start": ax.start.isoformat(), "tc": ax.tc},
           "today_next_cell": {"tc": axt.tc, "a": axt.cell(s_t), "k": axt.k,
                               "shipped": glyphs(SHIPPED_STAGE_CELLS(axt, st_t, "violet", TODAY)),
                               "r0b": glyphs(r0b_stage_cells(axt, st_t, "violet", TODAY))}}
    for name, (s, e, closed) in cases.items():
        st = models.Stage(id="x", name="", start=s.isoformat(), end=e.isoformat(),
                          closed=closed.isoformat() if closed else None)
        ship = SHIPPED_STAGE_CELLS(ax, st, "violet", TODAY, None, "━")
        r0b = r0b_stage_cells(ax, st, "violet", TODAY, None, "━")
        out[name] = {"start": s.isoformat(), "end": e.isoformat(),
                     "closed": closed.isoformat() if closed else None,
                     "a": ax.cell(s), "b": ax.end_cell(e),
                     "shipped": glyphs(ship), "r0b": glyphs(r0b),
                     "r0b_form_off": glyphs(r0b_stage_cells(ax, st, "violet", TODAY, None, "━",
                                                            form=False)),
                     "r0b_tones": [t for _g, t in r0b if _g != " "]}
    import random
    rnd = random.Random(5907)
    same = differ = forms = 0
    for _ in range(4000):
        w = rnd.choice([2, 3, 10, 39, 40, 120])
        k_days = rnd.choice([10, 30, 60, 200, 700])
        axr = views.gantt_axis(w, TODAY, TODAY, TODAY + timedelta(days=k_days), TODAY)
        s0 = TODAY + timedelta(days=rnd.randint(-40, k_days + 40))
        e0 = s0 + timedelta(days=rnd.randint(0, 30))
        c0 = e0 + timedelta(days=rnd.randint(1, 30)) if rnd.random() < 0.3 else None
        st = models.Stage(id="x", name="", start=s0.isoformat(), end=e0.isoformat(),
                          closed=c0.isoformat() if c0 else None)
        if axr.cell(s0) == axr.end_cell(e0) and 0 <= axr.cell(s0) < axr.w and axr.w >= 2:
            forms += 1
            assert (SHIPPED_STAGE_CELLS(axr, st, "violet", TODAY)
                    == r0b_stage_cells(axr, st, "violet", TODAY, form=False))
            continue
        if SHIPPED_STAGE_CELLS(axr, st, "violet", TODAY) == r0b_stage_cells(axr, st, "violet", TODAY):
            same += 1
        else:
            differ += 1
    out["sweep"] = {"cases": 4000, "one_cell_forms": forms, "same_as_shipped": same,
                    "differ": differ, "seed": 5907, "form_off_equals_shipped": forms}
    assert differ == 0, differ
    one = views.gantt_axis(1, TODAY, TODAY, TODAY + timedelta(days=1), TODAY)
    st = models.Stage(id="x", name="", start=TODAY.isoformat(),
                      end=(TODAY + timedelta(days=1)).isoformat())
    out["one_cell_field"] = {"w": one.w,
                             "shipped": "".join(g for g, _t in SHIPPED_STAGE_CELLS(one, st, "violet")),
                             "r0b": "".join(g for g, _t in r0b_stage_cells(one, st, "violet"))}
    # LLR-5907.7: a task in one cell, at layer 0
    tasks = {}
    for name in ("mid", "last_cell", "first_cell", "two_cells"):
        s, e, _c = cases[name]
        tasks[name] = {"shipped": glyphs(shipped_task_cells(ax, s, e)),
                       "r0b": glyphs(r0b_task_cells(ax, s, e)),
                       "stage_r0b": glyphs(r0b_stage_cells(
                           ax, models.Stage(id="x", name="", start=s.isoformat(),
                                            end=e.isoformat()), "violet", TODAY))}
    out["task_units"] = tasks
    return out


def board_row_cases() -> dict:
    """LLR-5907.6: stages composed on one row as `plan_view.board_rows` composes them (a later
    stage overwrites any cell that is not blank) — the shipped drawing, the E1 rule (the form in
    every row) and R0b's (`form=False` in the BOARD rows)."""
    ax = views.gantt_axis(20, TODAY, TODAY, TODAY + timedelta(days=59), TODAY)
    d = lambda x, k=0: ax.day(x) + timedelta(days=k)    # noqa: E731

    def compose(spans, form) -> str:
        cells = [(" ", "dim")] * ax.w
        for s, e in spans:
            st = models.Stage(id="x", name="", start=s.isoformat(), end=e.isoformat())
            part = (SHIPPED_STAGE_CELLS(ax, st, "violet", TODAY) if form is None
                    else r0b_stage_cells(ax, st, "violet", TODAY, form=form))
            for x, cell in enumerate(part):
                if cell[0] != " ":
                    cells[x] = cell
        return glyphs(cells)
    cases = {
        "one_cell_then_next": [(d(3), d(6, 2)), (d(7), d(7, 1)), (d(8), d(11, 2))],
        "last_cell_after_stage": [(d(14), d(18, 2)), (d(19), d(19, 1))],
        "two_one_cell_stages": [(d(8), d(8, 1)), (d(9), d(9, 1))],
    }
    return {name: {"shipped": compose(sp, None), "e1_form_everywhere": compose(sp, True),
                   "r0b": compose(sp, False)} for name, sp in cases.items()}


# =============================================================================================
# 80x24: the help's Legend column
# =============================================================================================
CLASS_SUFFIX = " · a milestone class"     # the one Legend line with stored text (views.py)


async def help_frame(view_key: str, size: tuple[int, int]) -> dict:
    built = fresh()
    app = pf.make_app(built)
    async with app.run_test(size=size) as pilot:
        await pf.boot(pilot, app, view_key)
        await pf.press(pilot, "question_mark")
        await pf.settle(pilot, 3)
        scr = app.screen
        assert type(scr).__name__ == "HelpModal", type(scr).__name__
        box = scr.query_one("#help-modal-box")
        right = scr.query_one("#help-right")
        left = scr.query_one("#help-left")
        inner = box.scrollable_content_region.width
        lines = [w for w in scr.query("#help-right _HelpLine")] or \
            [w for w in right.query("Label") if w.__class__.__name__ == "_HelpLine"]
        legend = []
        for w in lines:
            prefix = w._prefix.plain
            full = prefix + w._tail
            legend.append({"full": full, "cells": cell_len(full),
                           "fixed": not full.endswith(CLASS_SUFFIX),
                           "painted": str(w.render().plain) if hasattr(w.render(), "plain")
                           else str(w.render())})
        ex, meaning = views.help_example(app.view_mode)
        frame = screen_text(app)
        hint = max(i for i, ln in enumerate(frame) if "m full map" in ln)
        glob = min(i for i, ln in enumerate(frame) if "Global" in ln)
        return {"view": app.view_mode, "size": list(size), "inner": inner,
                "left": left.size.width, "right": right.size.width,
                "widest_legend": max((x["cells"] for x in legend), default=0),
                "widest_fixed_legend": max((x["cells"] for x in legend if x["fixed"]),
                                           default=0),
                "legend": legend,
                "legend_cut": [x["painted"] for x in legend if x["painted"] != x["full"]],
                "example": Text.from_markup(ex).plain if ex else "",
                "example_cells": cell_len(Text.from_markup(ex).plain) if ex else 0,
                "meaning": meaning, "meaning_cells": cell_len(meaning),
                "pinned_foot_rows": list(range(glob, hint + 1)),
                "frame": frame}


def r0b_help(frame: dict) -> dict:
    """LLR-5909.1–.4 mirrored: stacked when the right column is narrower than the widest FIXED
    Legend line or the Example line (E3-R0-17); stacked, every line takes the inner width — the
    Legend lines whole when they fit it, the Example's meaning wrapped at word boundaries."""
    stacked = frame["right"] < max(frame["widest_fixed_legend"], frame["example_cells"])
    width = frame["inner"] if stacked else frame["right"]
    lines = [x["full"] for x in frame["legend"]]
    wrapped = textwrap.wrap(frame["meaning"], width=width) if frame["meaning"] else []
    return {"stacked": stacked, "width": width,
            "legend_whole": all(cell_len(s) <= width for s in lines),
            "example_whole": frame["example_cells"] <= width,
            "legend": lines, "meaning_rows": wrapped,
            "order": (["Legend", "Example", "Usage", "Keys"] if stacked
                      else ["Usage | Legend, Example", "Keys"])}


def help_class_case(frame: dict) -> dict:
    """E3-R0-17: the gantt at 118x30 (its right column, widest fixed Legend line and Example read
    from its frame) with one milestone class whose Legend line is 70 cells: the fixed rule keeps
    it side by side (the class line clips by LLR-1104.1); the every-line rule would stack it."""
    right, fixed, example = (frame["right"], frame["widest_fixed_legend"],
                             frame["example_cells"])
    cls = "◆  " + "x" * (70 - 3 - len(CLASS_SUFFIX)) + CLASS_SUFFIX
    return {"frame": f"{frame['view']}@{frame['size'][0]}x{frame['size'][1]}",
            "right": right, "widest_fixed_legend": fixed, "example_cells": example,
            "class_line": cls, "class_cells": cell_len(cls),
            "stacked_fixed_rule": right < max(fixed, example),
            "stacked_every_line_rule": right < max(fixed, cell_len(cls), example)}


# =============================================================================================
# Working days without follow-up (R-OWN-9-2, R-E3-B9-3)
# =============================================================================================
def r0b_silent_wd(next_iso: str, today: date, cal) -> int:
    """LLR-5960.1 mirrored: the working days strictly after `next` and not after TODAY on the
    calendar, counted by the arithmetic seat (`models._workdays_between`, no per-day walk)."""
    return models._workdays_between(models.parse_iso(next_iso), today, cal)


def wd_cases() -> dict:
    default = models.board_calendar(models.Board([], [], pathlib.Path(HOME) / "x.json", None))
    add_setting = {"weekend": [5, 6], "countries": [], "add": ["2026-12-16"]}
    cal_add = models.board_calendar(models.Board(
        [], [], pathlib.Path(HOME) / "y.json", {"calendar": add_setting}))
    none_cal = models.board_calendar(models.Board(
        [], [], pathlib.Path(HOME) / "z.json", {"calendar": {"weekend": [5, 6], "countries": []}}))
    bad_cal = models.board_calendar(models.Board([], [], pathlib.Path(HOME) / "w.json",
                                                 {"calendar": "garbage"}))
    cases = {
        "mon_to_fri": ("2026-12-07", TODAY, none_cal),
        "fri_to_sat": ("2026-12-11", date(2026, 12, 12), none_cal),
        "thu_to_fri": ("2026-12-17", TODAY, none_cal),
        "board_holiday": ("2026-12-07", TODAY, cal_add),
        "default_mx_us": ("2026-11-13", date(2026, 11, 20), default),
        "bad_setting": ("2026-11-13", date(2026, 11, 20), bad_cal),
    }
    out = {}
    for name, (nxt, today, cal) in cases.items():
        n = models.parse_iso(nxt)
        out[name] = {"next": nxt, "today": today.isoformat(),
                     "today_weekday": today.strftime("%A"),
                     "calendar_days": (today - n).days,
                     "r0b_wd": r0b_silent_wd(nxt, today, cal),
                     "per_day_reference": dates.workdays_between(n, today, cal)}
        assert out[name]["r0b_wd"] == out[name]["per_day_reference"], name
    # R-E4-B9-10 (00-e3-rulings.md, E4 integrator): the board's own holiday of `board_holiday`,
    # written out (the R0b tester read it from this source)
    out["board_holiday"]["holiday_added"] = add_setting["add"][0]
    out["bad_setting_equals_default"] = (out["bad_setting"]["r0b_wd"]
                                         == out["default_mx_us"]["r0b_wd"])
    # LLR-5960.5: a far-past `next` (`models.parse_iso` reads year 1)
    far = "0001-01-02"
    n = models.parse_iso(far)
    best = min((lambda t0: (r0b_silent_wd(far, TODAY, default), time.perf_counter() - t0)[1])
               (time.perf_counter()) for _ in range(3))
    t0 = time.perf_counter()
    ref = dates.workdays_between(n, TODAY, default)
    walk = time.perf_counter() - t0
    out["far_past"] = {"next": far, "r0b_wd": r0b_silent_wd(far, TODAY, default),
                       "per_day_reference": ref, "arithmetic_best_of_3_s": round(best, 6),
                       "per_day_walk_s": round(walk, 4),
                       "calendar_days": (TODAY - n).days}
    assert out["far_past"]["r0b_wd"] == ref
    return out


def panel_plain(result) -> list[str]:
    lines, _rows = result
    return [x.plain if hasattr(x, "plain") else str(x) for x in lines]


R0B_ROADBLOCK_LINES = patched(tray, "_roadblock_lines", [
    ('f"{x.silent_days}d silent"', 'f"{x.silent_days}wd silent"'),
])


def tray_cases() -> dict:
    """LLR-5960.1–.4/.6: batch 8's five tray boards (`tray_fixture`), the live groups as
    shipped, then the same rows painted by the panel with each count in working days on its
    own board's calendar."""
    import tray_fixture as tf
    from taskboard.app import read_board_quiet
    assert tf.TODAY == TODAY, (tf.TODAY, TODAY)
    root = pathlib.Path(HOME) / "tray"

    def lanes_of(built):
        out = []
        for name, _fname, _projs, _text in tf.LAYOUT:
            board, state = read_board_quiet(built["paths"][name])
            out.append((name, "sky", board, state))
        return out

    def r0b_live(live, lanes, cal_for=None):
        boards = {str(b.path): b for _n, _c, b, s in lanes if b is not None and not s}
        rows = []
        for r in live.silent:
            cal = models.board_calendar(cal_for or boards[r.path])
            rows.append(dataclasses.replace(r, silent_days=r0b_silent_wd(r.next, TODAY, cal)))
        return tray.LiveGroups(tuple(rows), live.due_today, live.bad)

    def paint(live, r0b: bool) -> list[str]:
        if r0b:
            MP.setattr(tray, "_roadblock_lines", R0B_ROADBLOCK_LINES)
        try:
            return panel_plain(tray.panel_lines(live, [], 0, 53, TODAY, None))
        finally:
            MP.setattr(tray, "_roadblock_lines", SHIPPED_ROADBLOCK_LINES)

    built = tf.write_fixture(root)
    lanes = lanes_of(built)
    live = tray.live_groups(lanes, TODAY)
    live_wd = r0b_live(live, lanes)
    out = {"rows": [{"board": r.board, "text": r.text, "next": r.next,
                     "calendar_days": r.silent_days} for r in live.silent],
           "r0b_wd": [r.silent_days for r in live_wd.silent],
           "panel_shipped": paint(live, False), "panel_r0b": paint(live_wd, True),
           "g1_count_shipped": len(live.silent), "g1_count_r0b": len(live_wd.silent),
           "g2_count": len(live.due_today), "bad": [list(b) for b in live.bad]}
    # LLR-5960.4: another board's calendar — a working day of Comercial's span made a holiday
    com = next(r for r in live.silent if r.board != lanes[0][0])
    com_name = next(n for n, _c, b, _s in lanes if b is not None and str(b.path) == com.path)
    day = models.parse_iso(com.next) + timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    path = built["paths"][com_name]
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["settings"]["calendar"]["add"] = [day.isoformat()]
    path.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
    lanes2 = lanes_of(built)
    live2 = tray.live_groups(lanes2, TODAY)
    open_board = lanes2[0][2]
    out["other_board"] = {
        "board": com_name, "holiday_added": day.isoformat(), "open_board": lanes2[0][0],
        "r0b_wd": {r.text: r.silent_days for r in r0b_live(live2, lanes2).silent},
        "on_open_board_calendar": {r.text: r.silent_days
                                   for r in r0b_live(live2, lanes2, open_board).silent},
        "before": {r.text: r.silent_days for r in live_wd.silent},
    }
    # LLR-5960.2/.6: a roadblock due Friday reads `0wd silent` on Saturday and stays in G1
    E, P = tf.FX["E"], tf.FX["P"]
    sat = date(2026, 12, 12)
    ent = E("s-e1", None, "roadblock", "2026-12-01", "Firma pendiente", "ana", "2026-12-11")
    spath = tf.write_board(root / "sat.json", [P("s-p", "Portal", (), (ent,))])
    sboard, sstate = read_board_quiet(spath)
    assert sstate == ""
    slanes = [("Sábado", "sky", sboard, "")]
    slive = tray.live_groups(slanes, sat)
    srows = [dataclasses.replace(r, silent_days=r0b_silent_wd(r.next, sat,
                                                              models.board_calendar(sboard)))
             for r in slive.silent]
    MP.setattr(tray, "_roadblock_lines", R0B_ROADBLOCK_LINES)
    try:
        sat_panel = panel_plain(tray.panel_lines(tray.LiveGroups(tuple(srows)), [], 0, 53, sat,
                                                 None))
    finally:
        MP.setattr(tray, "_roadblock_lines", SHIPPED_ROADBLOCK_LINES)
    out["saturday"] = {"today": sat.isoformat(), "next": "2026-12-11",
                       "in_g1": len(slive.silent) == 1,
                       "calendar_days": slive.silent[0].silent_days if slive.silent else None,
                       "r0b_wd": srows[0].silent_days if srows else None,
                       "row": next((ln for ln in sat_panel if "silent" in ln), None)}
    return out


SHIPPED_ROADBLOCK_LINES = tray._roadblock_lines


# ---- the stage gantt and the LOG blocks ------------------------------------------------------
R0B_CTX: dict = {}


def _r0b_wd(rb) -> int:
    return r0b_silent_wd(rb.next, R0B_CTX["today"], R0B_CTX["cal"])


VIEWS_PATCHES = {
    "_log_rows": [('chip = c(fit(f"{rb.silent_days}d", chip_w, "right"), "over", bold=True)',
                   'chip = c(fit(f"{_r0b_wd(rb)}wd", chip_w, "right"), "over", bold=True)')],
    "_roadblock_row": [('word = f" NO FOLLOW-UP · {rb.silent_days}d "',
                        'word = f" NO FOLLOW-UP · {_r0b_wd(rb)}wd "'),
                       ("fol_w = 19 if narrow else 31", "fol_w = 21 if narrow else 31")],
    "_thread_lines": [('f"{rb.silent_days} days", "over"))', 'f"{_r0b_wd(rb)}wd", "over"))')],
    "present_entry_tail": [('tail += f" · {PRESENT_NO_FOLLOW_UP} · {rb.silent_days}d"',
                            'tail += f" · {PRESENT_NO_FOLLOW_UP} · {_r0b_wd(rb)}wd"')],
    "present_entry_row": [('token = f"{PRESENT_NO_FOLLOW_UP} · {rb.silent_days}d"',
                           'token = f"{PRESENT_NO_FOLLOW_UP} · {_r0b_wd(rb)}wd"')],
}


STAGE_TODAY = date(2026, 12, 21)    # a Monday: the silence spans a weekend, so `d` and `wd` differ


def stage_cases() -> dict:
    """LLR-5961.1–.6: batch 7's stage gantt boards (`stage_gantt_fixture`), the open board
    `Desarrollo`, drawn by the shipped `views.stage_gantt` and LOG block row, then with the
    five seats patched to the working-day count (and the narrow follow-up cell, LLR-5961.3)."""
    import stage_gantt_fixture as sg
    ST = STAGE_TODAY
    root = pathlib.Path(HOME) / "sg"
    built = sg.build(root)
    board = models.Board.load(built["paths"]["dev"])
    cal = models.board_calendar(board)
    R0B_CTX.update(today=ST, cal=cal)
    scope = views._stage_scope(board, today=ST)
    assert scope is not None
    projs = [views._stage_proj(board, sc, ST) for sc in scope.active]
    silent = [(sp.project, rb) for sp in projs for rb in sp.opens if rb.silent_days is not None]
    assert silent, "the fixture holds no roadblock without follow-up"
    project, rb = silent[0]
    entry = rb.entry
    shipped_fns = {name: getattr(views, name) for name in VIEWS_PATCHES}
    r0b_fns = {name: patched(views, name, reps) for name, reps in VIEWS_PATCHES.items()}
    MP.setattr(views, "_r0b_wd", _r0b_wd, raising=False)

    def draw(r0b: bool) -> dict:
        for name in VIEWS_PATCHES:
            MP.setattr(views, name, (r0b_fns if r0b else shipped_fns)[name])
        try:
            frames = {}
            for w, h in ((80, 21), (120, 27), (196, 59)):
                sel = ("entry", project.id, entry.id)
                text, _rows = views.stage_gantt(board, scope, sel, ST, w, h)
                frames[f"{w}x{h}"] = text.plain.split("\n")
            log = {str(w): Text.from_markup(views.present_entry_row(project, entry, ST, w)).plain
                   for w in (80, 196)}
            deck = views.present_entries_data(board, [project.id], ST)[project.id]
            return {"frames": frames, "log_block_row": log,
                    "deck_row": next(r for r in deck if entry.text in r)}
        finally:
            for name in VIEWS_PATCHES:
                MP.setattr(views, name, shipped_fns[name])

    before, after = draw(False), draw(True)

    def pick(frames, needle):
        return {k: [ln.rstrip() for ln in v if needle in ln] for k, v in frames.items()}
    wd = r0b_silent_wd(rb.next, ST, cal)
    order_cal = [r.entry.id for _sp, r in views._roadblock_order(projs, ST)]
    silent_ids = [r.entry.id for _sp, r in views._roadblock_order(projs, ST)
                  if r.silent_days is not None]
    wds = [r0b_silent_wd(r.next, ST, cal) for _sp, r in views._roadblock_order(projs, ST)
           if r.silent_days is not None]
    narrow = {}
    for n in (5, 12, 99, 123):
        word = f" NO FOLLOW-UP · {n}wd "
        narrow[str(n)] = {"word": word, "cells": cell_len(word),
                          "shipped_cell_19": views.fit(f" NO FOLLOW-UP · {n}d ", 19),
                          "wd_in_19": views.fit(word, 19), "r0b_cell_21": views.fit(word, 21)}
    return {"today": ST.isoformat(), "today_weekday": ST.strftime("%A"), "board": "Desarrollo", "project": project.name, "roadblock": entry.text,
            "next": rb.next, "calendar_days": rb.silent_days, "r0b_wd": wd,
            "silent_rows_before": {k: pick(before["frames"], entry.text[:20])[k]
                                   for k in before["frames"]},
            "silent_rows_after": {k: pick(after["frames"], entry.text[:20])[k]
                                  for k in after["frames"]},
            "no_follow_up_before": pick(before["frames"], "NO FOLLOW-UP"),
            "no_follow_up_after": pick(after["frames"], "NO FOLLOW-UP"),
            "thread_before": pick(before["frames"], "nothing written since"),
            "thread_after": pick(after["frames"], "nothing written since"),
            "log_block_before": before["log_block_row"], "log_block_after": after["log_block_row"],
            "deck_before": before["deck_row"], "deck_after": after["deck_row"],
            "frames_before": before["frames"], "frames_after": after["frames"],
            "order": order_cal, "silent_order": silent_ids, "silent_wd_in_order": wds,
            "order_wd_non_increasing": all(a >= b for a, b in zip(wds, wds[1:])),
            "narrow_cell": narrow,
            "narrow_title_cells": {"owner_8": {"shipped": 80 - 5 - (8 + 2 + 22 + 2 + 19),
                                               "r0b": 80 - 5 - (8 + 2 + 22 + 2 + 21)},
                                   "owner_15": {"shipped": 80 - 5 - (15 + 2 + 22 + 2 + 19),
                                                "r0b": 80 - 5 - (15 + 2 + 22 + 2 + 21)}}}


async def main() -> None:
    typed = pf.scn("typed")["text"]
    deadline = pf.scn("deadline")["text"]
    task_text = typed + "\n  - Aviso"
    size = (80, 24)
    before_t = await plan_frame(typed, size, False)
    after_t = await plan_frame(typed, size, True)
    before_d = await plan_frame(deadline, size, False)
    after_d = await plan_frame(deadline, size, True)
    before_k = await plan_frame(task_text, size, False)
    after_k = await plan_frame(task_text, size, True)
    i_b, row_b = find_row(before_t, "Lanzamiento 2")
    i_a, row_a = find_row(after_t, "Lanzamiento 2")
    j_b, dl_b = find_row(before_d, "by mar 26")
    j_a, dl_a = find_row(after_d, "by mar 26")
    k_b, lz_b = find_row(before_d, "Lanzamiento 2")
    k_a, lz_a = find_row(after_d, "Lanzamiento 2")
    m_b, st_kb = find_row(before_k, "Lanzamiento 2")
    m_a, st_ka = find_row(after_k, "Lanzamiento 2")
    _n, tk_b = find_row(before_k, "- Aviso", m_b)
    _n, tk_a = find_row(after_k, "- Aviso", m_a)
    OUT["plan_80x24"] = {
        "widths_shipped": list(SHIPPED_PLAN_WIDTHS(80)),
        "widths_r0b": list(r0b_plan_widths(80)),
        "widths_tiers": {str(w): {"shipped": list(SHIPPED_PLAN_WIDTHS(w)),
                                  "r0b": list(r0b_plan_widths(w))}
                         for w in (60, 79, 80, 99, 100, 149, 150, 194, 196)},
        "typed": {"text": typed, "frame_before": before_t, "frame_after": after_t,
                  "lanzamiento_before": row_b, "lanzamiento_after": row_a},
        "deadline": {"text": deadline, "frame_before": before_d, "frame_after": after_d,
                     "deadline_row_before": dl_b, "deadline_row_after": dl_a,
                     "lanzamiento_before": lz_b, "lanzamiento_after": lz_a},
        "task": {"text": task_text, "frame_before": before_k, "frame_after": after_k,
                 "stage_before": st_kb, "stage_after": st_ka,
                 "task_before": tk_b, "task_after": tk_a},
        "chip_before": views.fit(plan_view.DEADLINE_CHIP, SHIPPED_PLAN_WIDTHS(80).chip, "right"),
        "chip_after": views.fit(plan_view.DEADLINE_CHIP, r0b_plan_widths(80).chip, "right"),
        "chip_words": {"task": plan_view.TASK_CHIP, "deadline": plan_view.DEADLINE_CHIP,
                       "widest_size": "~260d !"},
    }
    OUT["bar_units"] = bar_unit_cases()
    OUT["board_rows"] = board_row_cases()

    helps = {}
    for key, size in (("4", (80, 24)), ("3", (80, 24)), ("1", (80, 24)), ("6", (80, 24)),
                      ("4", (196, 62)), ("3", (196, 62)), ("4", (194, 29)), ("3", (118, 30))):
        f = await help_frame(key, size)
        f["r0b"] = r0b_help(f)
        helps[f"{f['view']}@{size[0]}x{size[1]}"] = f
    OUT["help"] = helps
    OUT["help_class_case"] = help_class_case(helps["gantt@118x30"])
    OUT["help_examples_all"] = {
        m: {"example_cells": cell_len(Text.from_markup(views.help_example(m)[0]).plain)
            if views.help_example(m)[0] else 0,
            "meaning_cells": cell_len(views.help_example(m)[1] or "")}
        for m in ("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap", "flow",
                  "standup", "people", "setup")}
    OUT["help_examples_widest"] = max(v["example_cells"] for v in OUT["help_examples_all"].values())

    OUT["wd"] = wd_cases()
    OUT["tray"] = tray_cases()
    OUT["stage"] = stage_cases()

    (HERE / "examples.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False) + "\n",
                                        encoding="utf-8")
    print("examples.json:", len(json.dumps(OUT)), "bytes;", len(OUT), "top keys")


if __name__ == "__main__":
    asyncio.run(main())
    MP.undo()
