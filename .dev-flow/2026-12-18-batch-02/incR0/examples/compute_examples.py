"""Computed examples for incR0 (batch 2026-12-18-batch-02): the `ctrl+p` palette's rows, search
and refusals, the `?` legends' Global line, and the three 80x24 frames (a one-cell stage, the
deadline chip, the help's Legend column). Every value `01-requirements.md` cites is read from
`examples.json`, which this script writes; none is typed.

How:
- HOME is a throwaway folder, set BEFORE `taskboard` is imported; the clipboard is stubbed;
  TODAY is frozen at Friday 2026-12-18 (`tests/plan_view_fixture.freeze`).
- The shipped facts come from the shipped code (`keymap.KEYMAP`, `views`, `plan_view`, the real
  `TaskboardApp` through `run_test`).
- R0's rules are MIRRORED below (`r0_*`), each function the text of one requirement in code; the
  "after" frames are the real app with the mirror patched in (`views._stage_cells`,
  `plan_view.plan_widths`), so the expected rows are the product's own drawing under the new rule.
- Writes only `examples.json` beside this file (and board files under the throwaway HOME).

    /home/javierg/github/taskboard/.venv/bin/python compute_examples.py   (from any folder)
"""
from __future__ import annotations

import asyncio
import atexit
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import textwrap
from datetime import date, timedelta

HOME = tempfile.mkdtemp(prefix="tb-r0-examples-")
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
from taskboard import app as app_mod, keymap, modals, models, plan_view, views  # noqa: E402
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


# =============================================================================================
# The seat, shipped
# =============================================================================================
def row_of(k) -> dict:
    return {"keys": k.keys, "show": k.show, "action": k.action, "label": k.label,
            "universal": k.universal, "priority": k.priority,
            "views": list(k.views) if k.views else None, "primary": k.primary,
            "group": k.group, "bar": k.bar, "words": []}


SHIPPED = [row_of(k) for k in keymap.KEYMAP]
VIEW_ROWS = [r for r in SHIPPED if r["action"].startswith("view(")]
VIEW_OF = {r["action"][6:-2]: (r["show"], r["label"]) for r in VIEW_ROWS}     # mode -> (key, label)
VIEW_ORDER = [r["action"][6:-2] for r in VIEW_ROWS]                             # 1..9, 0
OUT["seat_shipped"] = {
    "rows": len(SHIPPED),
    "q_row": next(r for r in SHIPPED if r["show"] == "Q"),
    "p_row": next(r for r in SHIPPED if r["show"] == "p"),
    "y_row": next(r for r in SHIPPED if r["show"] == "y"),
    "has_ctrl_p": any(r["keys"] == "ctrl+p" for r in SHIPPED),
    "view_scoped": [r["show"] for r in SHIPPED if r["views"]],
    "views": {mode: {"key": VIEW_OF[mode][0], "label": VIEW_OF[mode][1]} for mode in VIEW_ORDER},
}

# =============================================================================================
# R0's rules, mirrored
# =============================================================================================
CTRL_P = {"keys": "ctrl+p", "show": "^p", "action": "command_palette", "label": "Palette",
          "universal": True, "priority": True, "views": None, "primary": False,
          "group": "system", "bar": False, "words": []}
Q_NAME = "New project"
Y_WORDS = ["tray", "avisos"]
PALETTE_TITLE = "Palette"
SCREEN_KEYS = ("quit", "agenda_all", "people_directory", "marks_manager", "added_list", "capture")


def r0_seat() -> list[dict]:
    """LLR-5905.1/.2, LLR-5902.3: the shipped rows, `Q` named `New project`, `y` with its
    words, and the `ctrl+p` row declared right after `B Boards` (the system group)."""
    rows = []
    for r in SHIPPED:
        r = dict(r)
        if r["show"] == "Q":
            r["label"] = Q_NAME
        if r["show"] == "y":
            r["words"] = list(Y_WORDS)
        rows.append(r)
        if r["show"] == "B":
            rows.append(dict(CTRL_P))
    return rows


SEAT = r0_seat()


def join_or(items: list[str]) -> str:
    """`A`, `A or B`, `A, B or C` (LLR-5903.7)."""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " or " + items[-1]


def where_views(row: dict) -> list[str]:
    """The row's views in the view keys' order (1, 2, … 9, 0)."""
    return [m for m in VIEW_ORDER if m in (row["views"] or ())]


def where_phrase(row: dict) -> str:
    return join_or([VIEW_OF[m][1] for m in where_views(row)])


def where_keys(row: dict) -> str:
    return join_or([VIEW_OF[m][0] for m in where_views(row)])


def help_of(row: dict) -> str:
    """LLR-5901.3: a view-scoped row's help line; every other row has none."""
    return f"works in {where_phrase(row)}" if row["views"] else ""


def refuse_view(row: dict) -> str:
    """LLR-5903.2."""
    return f"{row['label']} works in {where_phrase(row)} — press {where_keys(row)} first."


def refuse_screen(row: dict) -> str:
    """LLR-5903.3."""
    return f"{row['label']} works on the board — esc leaves this screen first."


def live(row: dict, view: str) -> bool:
    return row["views"] is None or view in row["views"]


def palette_rows(view: str) -> list[dict]:
    """LLR-5901.4: every seat row but the palette's own, the rows live in `view` first —
    universal first, then seat order — then the others in seat order."""
    rows = [r for r in SEAT if r["action"] != "command_palette"]
    return sorted(rows, key=lambda r: (not live(r, view), not (r["universal"] and live(r, view))))


def row_text(r: dict) -> str:
    """LLR-5901.2: `<show>  <name>`."""
    return f"{r['show']}  {r['label']}"


def clean(q: str) -> str:
    """LLR-5902.1: control characters removed (the shipped `models.strip_controls`), outer
    whitespace trimmed, inner runs of whitespace one space; case kept."""
    return " ".join(models.strip_controls(q).split())


def fold(q: str) -> str:
    """LLR-5902.1: the cleaned query, case folded."""
    return clean(q).casefold()


def tier(r: dict, q: str) -> int:
    """LLR-5902.2: 3 the cleaned query is the key (case kept) or the folded name; 2 the name, or
    one of its words or extra words, starts with it; 1 the key, name or an extra word holds it
    (case folded); 0 no match."""
    f = fold(q)
    name = r["label"].casefold()
    words = name.split() + [w.casefold() for w in r["words"]]
    if clean(q) == r["show"] or f == name:
        return 3
    if name.startswith(f) or any(w.startswith(f) for w in words):
        return 2
    if f in r["show"].casefold() or f in name or any(f in w for w in r["words"]):
        return 1
    return 0


def search(view: str, q: str) -> list[str]:
    """LLR-5902.1/.2: the matching rows, by tier, ties in discovery order; an empty folded
    query lists every row (LLR-5902.5)."""
    rows = palette_rows(view)
    if not fold(q):
        return [row_text(r) for r in rows]
    hits = [(-tier(r, q), i, r) for i, r in enumerate(rows) if tier(r, q)]
    return [row_text(r) for _t, _i, r in sorted(hits)]


# =============================================================================================
# Palette: rows, search, refusals
# =============================================================================================
OUT["seat_r0"] = {
    "ctrl_p_row": CTRL_P,
    "ctrl_p_index": next(i for i, r in enumerate(SEAT) if r["action"] == "command_palette"),
    "q_label": {"before": OUT["seat_shipped"]["q_row"]["label"], "after": Q_NAME},
    "y_words": Y_WORDS,
    "rows": len(SEAT),
    "palette_rows": len(SEAT) - 1,
}

pal = {}
for view in VIEW_ORDER:
    rows = palette_rows(view)
    pal[view] = {
        "live": sum(live(r, view) for r in rows),
        "rows": [row_text(r) for r in rows],
        "help": {row_text(r): help_of(r) for r in rows if help_of(r)},
        "first": row_text(rows[0]),
    }
OUT["palette"] = pal

OWNER_WORDS = ["plan", "new project", "notices", "tray", "avisos"]
OUT["owner_words"] = OWNER_WORDS
OUT["search"] = {view: {w: search(view, w) for w in OWNER_WORDS} for view in VIEW_ORDER}
# a few more queries the requirements cite
MORE = ["q", "Q", "proj", "sort", "  NEW   Project ", "^p", "palette", "[b]plan[/b]",
        "pl\x00an", "pl\x1b[31man", "x" * 10_000, "   ", "zzz", "AVISOS", "#", "esc", "focus"]
OUT["search_more"] = {repr(q)[:60]: search("kanban", q) for q in MORE}
OUT["search_more_keys"] = [repr(q)[:60] for q in MORE]

import time as _time
_best = min((lambda t0: (search("kanban", "x" * 10_000), _time.perf_counter() - t0)[1])
            (_time.perf_counter()) for _ in range(3))
OUT["search_timing_mirror_s"] = round(_best, 5)


def r0_global(view: str) -> list[str]:
    """LLR-5905.2: the `?` Global line's entries — the seat rows with `bar=False` live in the
    view, in seat order, `<show> <label>`."""
    return [f"{r['show']} {r['label']}" for r in SEAT if not r["bar"] and live(r, view)]


def shipped_global(view: str) -> list[str]:
    return [f"{k.show} {k.label}" for k in keymap.global_keys(view)]


OUT["global"] = {
    view: {"shipped": shipped_global(view), "r0": r0_global(view),
           "rows_r0": {str(w): modals.global_lines(r0_global(view), w) for w in (69, 103, 104)},
           "rows_shipped": {str(w): modals.global_lines(shipped_global(view), w)
                            for w in (69, 103, 104)}}
    for view in VIEW_ORDER
}

OUT["refuse_view"] = {r["show"]: refuse_view(r) for r in SEAT if r["views"]}
OUT["refuse_screen"] = {r["show"]: refuse_screen(r) for r in SEAT
                        if r["action"] != "command_palette"}
OUT["palette_title"] = PALETTE_TITLE
OUT["join_or"] = {"one": join_or(["Kanban"]), "two": join_or(["Gantt", "Kanban"]),
                  "six": join_or([VIEW_OF[m][1] for m in VIEW_ORDER[:6]])}

# the main screen's gate: run, or refuse (the view message), per view and seat row
OUT["gate_main"] = {
    view: {row_text(r): ("run" if live(r, view) else refuse_view(r))
           for r in palette_rows(view)}
    for view in VIEW_ORDER
}
OUT["gate_main_counts"] = {view: sum(v != "run" for v in g.values())
                           for view, g in OUT["gate_main"].items()}

# =============================================================================================
# The real app: check_action over the home, the capture pad, the Plan and a modal
# =============================================================================================
STORE = pathlib.Path(HOME) / ".taskboard"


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


async def gate_screens() -> dict:
    out = {}
    for ctx in ("home", "capture", "plan", "modal"):
        built = fresh()
        app = pf.make_app(built)
        async with app.run_test(size=(196, 62)) as pilot:
            await pf.boot(pilot, app)
            if ctx == "home":
                await pf.press(pilot, "B")
            elif ctx == "capture":
                await pf.press(pilot, "n")
            elif ctx == "plan":
                await pf.open_plan(pilot, app)
            elif ctx == "modal":
                await pf.press(pilot, "a")          # the add strip? fall back to `Q`'s form
                if len(app.screen_stack) == 1:
                    await pf.press(pilot, "escape")
                    await pf.press(pilot, "Q")
            top = type(app.screen).__name__
            shipped = {}
            expect = {}
            for r in SEAT:
                if r["action"] == "command_palette":
                    continue
                name = r["action"].split("(")[0]
                ok = app.check_action(name, ())
                shipped[row_text(r)] = bool(ok)
                runs = bool(ok) and (name in SCREEN_KEYS)
                expect[row_text(r)] = "run" if runs else refuse_screen(r)
            out[ctx] = {"screen": top, "stack": [type(s).__name__ for s in app.screen_stack],
                        "check_action_shipped": shipped, "gate": expect,
                        "runs": sorted(k for k, v in expect.items() if v == "run")}
    return out


# =============================================================================================
# 80x24: the one-cell stage and the deadline chip (the Plan)
# =============================================================================================
def r0_stage_cells(ax, stage, tone: str, today=None, state=None, fill: str = "━"):
    """LLR-5907.1–.5 mirrored: the shipped `views._stage_cells` with the two-cell form. A plan
    span whose start and end fall in one cell inside a field of at least 2 cells draws `┣` there
    and `┫` in the next cell (`┣` in the cell before when it is the last); an overrun runs from
    the form's `┫` (when the closed day's cell is not past it, the form's `┫` is in `soon`);
    the today rule and the edge clips read the stage's own cells as shipped."""
    from taskboard.models import parse_iso
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(stage.start), parse_iso(stage.end)
    if s is None or e is None:
        return cells
    a0 = a = ax.cell(s)
    b0 = b = ax.end_cell(e)
    form = a == b and 0 <= a < ax.w and ax.w >= 2
    if form:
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
        if form and z <= b:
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
SHIPPED_PLAN_WIDTHS = plan_view.plan_widths


def r0_plan_widths(width: int):
    """LLR-5908.1: the size chip is 8 cells under 100 columns (was 7); the gantt field gives the
    cell. 150+ and 100–149 unchanged."""
    w = SHIPPED_PLAN_WIDTHS(width)
    if width >= 100:
        return w
    return plan_view.PlanWidths(w.field, 8, w.end, max(plan_view.GANTT_MIN, w.gantt - 1))


def find_row(lines: list[str], needle: str) -> tuple[int, str]:
    for i, line in enumerate(lines):
        if needle in line:
            return i, line
    raise AssertionError(f"{needle!r} not on screen:\n" + "\n".join(lines))


async def plan_frame(text: str, size: tuple[int, int], patched: bool) -> list[str]:
    if patched:
        MP.setattr(views, "_stage_cells", r0_stage_cells)
        MP.setattr(plan_view, "plan_widths", r0_plan_widths)
    try:
        built = fresh()
        app = pf.make_app(built)
        async with app.run_test(size=size) as pilot:
            await pf.boot(pilot, app)
            await pf.open_plan(pilot, app, draft=text)
            await pf.idle(pilot)
            return screen_text(app)
    finally:
        MP.setattr(views, "_stage_cells", SHIPPED_STAGE_CELLS)
        MP.setattr(plan_view, "plan_widths", SHIPPED_PLAN_WIDTHS)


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
    # the cell before today's: the form's `┫` lands on the today column, which stays drawn
    axt = views.gantt_axis(20, TODAY, TODAY - timedelta(days=30), TODAY + timedelta(days=29),
                           TODAY - timedelta(days=30))
    s_t = axt.day(axt.tc - 1)
    st_t = models.Stage(id="x", name="", start=s_t.isoformat(),
                        end=(s_t + timedelta(days=1)).isoformat())
    cells_t = r0_stage_cells(axt, st_t, "violet", TODAY)
    out_t = {"tc": axt.tc, "a": axt.cell(s_t), "k": axt.k,
             "shipped": "".join(g if g != " " else "." for g, _t in
                                SHIPPED_STAGE_CELLS(axt, st_t, "violet", TODAY)),
             "r0": "".join(g if g != " " else "." for g, _t in cells_t)}
    out = {"axis": {"w": ax.w, "k": ax.k, "start": ax.start.isoformat(), "tc": ax.tc},
           "today_next_cell": out_t}
    for name, (s, e, closed) in cases.items():
        st = models.Stage(id="x", name="", start=s.isoformat(), end=e.isoformat(),
                          closed=closed.isoformat() if closed else None)
        ship = SHIPPED_STAGE_CELLS(ax, st, "violet", TODAY, None, "━")
        r0 = r0_stage_cells(ax, st, "violet", TODAY, None, "━")
        out[name] = {"start": s.isoformat(), "end": e.isoformat(),
                     "closed": closed.isoformat() if closed else None,
                     "a": ax.cell(s), "b": ax.end_cell(e),
                     "shipped": "".join(g if g != " " else "." for g, _t in ship),
                     "r0": "".join(g if g != " " else "." for g, _t in r0),
                     "r0_tones": [t for _g, t in r0 if _g != " "]}
    # the negative side: every span that is not one cell draws as shipped (seeded sweep)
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
            continue
        if SHIPPED_STAGE_CELLS(axr, st, "violet", TODAY) == r0_stage_cells(axr, st, "violet", TODAY):
            same += 1
        else:
            differ += 1
    out["sweep"] = {"cases": 4000, "one_cell_forms": forms, "same_as_shipped": same,
                    "differ": differ, "seed": 5907}
    assert differ == 0, differ
    one = views.gantt_axis(1, TODAY, TODAY, TODAY + timedelta(days=1), TODAY)
    st = models.Stage(id="x", name="", start=TODAY.isoformat(),
                      end=(TODAY + timedelta(days=1)).isoformat())
    out["one_cell_field"] = {"w": one.w,
                             "shipped": "".join(g for g, _t in SHIPPED_STAGE_CELLS(one, st, "violet")),
                             "r0": "".join(g for g, _t in r0_stage_cells(one, st, "violet"))}
    return out


# =============================================================================================
# 80x24: the help's Legend column
# =============================================================================================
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
                           "painted": str(w.render().plain) if hasattr(w.render(), "plain")
                           else str(w.render())})
        ex, meaning = views.help_example(app.view_mode)
        return {"view": app.view_mode, "size": list(size), "inner": inner,
                "left": left.size.width, "right": right.size.width,
                "widest_legend": max((x["cells"] for x in legend), default=0),
                "legend": legend,
                "legend_cut": [x["painted"] for x in legend if x["painted"] != x["full"]],
                "example": Text.from_markup(ex).plain if ex else "",
                "example_cells": cell_len(Text.from_markup(ex).plain) if ex else 0,
                "meaning": meaning, "meaning_cells": cell_len(meaning),
                "frame": screen_text(app)}


def r0_help(frame: dict) -> dict:
    """LLR-5909.1–.4 mirrored: stacked when the right column is narrower than the widest Legend
    line; stacked, every line takes the inner width — the Legend lines whole when they fit it,
    the Example's meaning wrapped at word boundaries."""
    stacked = frame["right"] < max(frame["widest_legend"], frame["example_cells"])
    width = frame["inner"] if stacked else frame["right"]
    lines = [x["full"] for x in frame["legend"]]
    wrapped = textwrap.wrap(frame["meaning"], width=width) if frame["meaning"] else []
    return {"stacked": stacked, "width": width,
            "legend_whole": all(cell_len(s) <= width for s in lines),
            "example_whole": frame["example_cells"] <= width,
            "legend": lines, "meaning_rows": wrapped,
            "order": (["Legend", "Example", "Usage", "Keys"] if stacked
                      else ["Usage | Legend, Example", "Keys"])}


async def main() -> None:
    OUT["gate_screens"] = await gate_screens()

    typed = pf.scn("typed")["text"]
    deadline = pf.scn("deadline")["text"]
    size = (80, 24)
    before_t = await plan_frame(typed, size, False)
    after_t = await plan_frame(typed, size, True)
    before_d = await plan_frame(deadline, size, False)
    after_d = await plan_frame(deadline, size, True)
    i_b, row_b = find_row(before_t, "Lanzamiento 2")
    i_a, row_a = find_row(after_t, "Lanzamiento 2")
    j_b, dl_b = find_row(before_d, "by mar 26")
    j_a, dl_a = find_row(after_d, "by mar 26")
    k_b, lz_b = find_row(before_d, "Lanzamiento 2")
    k_a, lz_a = find_row(after_d, "Lanzamiento 2")
    OUT["plan_80x24"] = {
        "widths_shipped": list(SHIPPED_PLAN_WIDTHS(80)),
        "widths_r0": list(r0_plan_widths(80)),
        "widths_tiers": {str(w): {"shipped": list(SHIPPED_PLAN_WIDTHS(w)),
                                  "r0": list(r0_plan_widths(w))}
                         for w in (60, 79, 80, 99, 100, 149, 150, 194, 196)},
        "typed": {"text": typed, "frame_before": before_t, "frame_after": after_t,
                  "lanzamiento_before": row_b, "lanzamiento_after": row_a},
        "deadline": {"text": deadline, "frame_before": before_d, "frame_after": after_d,
                     "deadline_row_before": dl_b, "deadline_row_after": dl_a,
                     "lanzamiento_before": lz_b, "lanzamiento_after": lz_a},
        "chip_before": views.fit(plan_view.DEADLINE_CHIP, SHIPPED_PLAN_WIDTHS(80).chip, "right"),
        "chip_after": views.fit(plan_view.DEADLINE_CHIP, r0_plan_widths(80).chip, "right"),
        "chip_words": {"task": plan_view.TASK_CHIP, "deadline": plan_view.DEADLINE_CHIP,
                       "widest_size": "~260d !"},
    }
    OUT["bar_units"] = bar_unit_cases()

    helps = {}
    for key, size in (("4", (80, 24)), ("3", (80, 24)), ("1", (80, 24)), ("6", (80, 24)),
                      ("4", (196, 62)), ("3", (196, 62)), ("4", (194, 29)), ("3", (118, 30))):
        f = await help_frame(key, size)
        f["r0"] = r0_help(f)
        helps[f"{f['view']}@{size[0]}x{size[1]}"] = f
    OUT["help"] = helps
    OUT["help_examples_all"] = {
        m: {"example_cells": cell_len(Text.from_markup(views.help_example(m)[0]).plain)
            if views.help_example(m)[0] else 0,
            "meaning_cells": cell_len(views.help_example(m)[1] or "")}
        for m in VIEW_ORDER}
    OUT["help_examples_widest"] = max(v["example_cells"] for v in OUT["help_examples_all"].values())

    (HERE / "examples.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False) + "\n",
                                        encoding="utf-8")
    print("examples.json:", len(json.dumps(OUT)), "bytes;", len(OUT), "top keys")


if __name__ == "__main__":
    asyncio.run(main())
    MP.undo()
