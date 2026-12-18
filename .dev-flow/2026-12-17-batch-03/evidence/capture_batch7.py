"""Real-app captures for dev-flow, batch 2026-12-17-batch-03 (batch 7: project stages and
the entry log).

Proves "the UI changed" for incG1 (the project form's stage editor, and its empty-list
hint), incG2 (the entry line on `E`: its cues on an empty line, a typed roadblock's echo,
the logged roadblock), incG3 (the stage gantt of one project: stage rows with their tasks,
the blocked stage in rose, the LOG band on the same axis, OPEN ROADBLOCKS with
`NO FOLLOW-UP`, AHEAD and the THREAD of the selected roadblock; the `no stage` group and
`>` moving its task into the first stage; the lens `#` over the stages of two boards) and
incG4 (the "no follow-up" notice at start, across every board; `R` with its LOG block, and
after `e` without it).

The REAL `TaskboardApp`, opened as `taskboard` opens it (`__main__.open_app`), driven by
real keys through `run_test`, over the stages round's three-board fixture (Desarrollo /
Comercial / Operación with Portal Acme, App móvil, Campaña Q4 and Soporte Acme, the
prototype's data in the product's stored shape) written in a temporary HOME — never the
operator's home; the clipboard is stubbed and never read or written. The fixture data is
the one the tests use (`tests/stage_gantt_fixture.py`, which mirrors
`prototypes/stages/common.py`); the `no stage` scenes and the notice change a copy of it
(`projects_no_stage`, `projects_ownerless`). Toasts are painted as in the real app. Today
is frozen at Thursday 2026-12-17. Saved with `export_screenshot` (SVG, `@font-face`
stripped, `xml:space="preserve"` so rsvg keeps the spaces) plus rsvg-convert (PNG).

Each scene asserts what its docstring (the caption) claims. Two defects the captures
found are printed as `FINDING …` lines, not asserted (see `stage_editor` and
`start_notice`), so the script keeps running once they are fixed.

    HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 \
        python .dev-flow/2026-12-17-batch-03/evidence/capture_batch7.py [scene ...]

`CAPTURE_OUT=<dir>` writes elsewhere; `CAPTURE_DUMP=1` prints each scene's screen text.
"""
from __future__ import annotations

import asyncio
import importlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone

HOME = tempfile.mkdtemp(prefix="tb-capture7-")        # never the operator's home
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]
sys.dont_write_bytecode = True

ROOT = pathlib.Path(__file__).resolve().parents[3]
if not (ROOT / "taskboard").is_dir():                  # run from a scratch copy
    ROOT = pathlib.Path(os.environ["TASKBOARD_ROOT"])
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
OUT = pathlib.Path(os.environ.get("CAPTURE_OUT",
                                  pathlib.Path(__file__).resolve().parent / "captures"))
DUMP = bool(os.environ.get("CAPTURE_DUMP"))            # print each scene's screen text
ONLY = set(sys.argv[1:])                               # scene names to run (default: all)
TODAY = date(2026, 12, 17)


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


class _FixedDateTime(datetime):
    """Deterministic ribbon clock: local 2026-12-17 12:34:56 (UTC 18:34:56)."""

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls(2026, 12, 17, 12, 34, 56)
        return cls(2026, 12, 17, 18, 34, 56, tzinfo=timezone.utc)


for _name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
              "taskboard.dates", "taskboard.strip", "taskboard.entries", "taskboard.lens",
              "taskboard.ribbon"):
    _m = importlib.import_module(_name)
    if hasattr(_m, "date"):
        _m.date = _Today
from taskboard import app as app_mod, modals, models, ribbon, strip, views  # noqa: E402

assert pathlib.Path(app_mod.__file__).resolve().is_relative_to(ROOT.resolve()), app_mod.__file__
if hasattr(ribbon, "datetime"):
    ribbon.datetime = _FixedDateTime
for _m in (models, app_mod, modals):                   # the clipboard is never touched
    for _fn, _ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                      ("grab_clipboard_image", None)):
        if hasattr(_m, _fn):
            setattr(_m, _fn, lambda *a, _r=_ret, **k: _r)
for _cache in ("_country_calendar", "_board_holidays"):
    if hasattr(getattr(models, _cache, None), "cache_clear"):
        getattr(models, _cache).cache_clear()

import stage_gantt_fixture as sg  # noqa: E402

STORE = pathlib.Path(HOME) / ".taskboard"
HEX = sg.EX["hex"]                                     # the examples' tones


# --- fixtures --------------------------------------------------------------
def projects_no_stage() -> dict:
    """The fixture with `Pruebas de carga` in no stage (stage_move.from_none's task)."""
    out = sg.fixture_projects()
    for t in out["dev"][0]["tasks"]:
        if t["id"] == "t-carga":
            t["stage"] = None
    return out


def projects_ownerless() -> dict:
    """The fixture plus one roadblock with no owner on App móvil, its follow-up date
    (Dec 15) passed with nothing written since: the notice says «sin responsable»."""
    out = sg.fixture_projects()
    app_movil = out["dev"][1]
    assert app_movil["id"] == "p-app"
    app_movil["entries"] = sg._flat(app_movil["entries"],
                                    sg.B("m-e4", "m1", "12-11", "Falta el ícono de la app",
                                         None, nxt="12-15"))
    return out


def setup_home(projects=None) -> None:
    shutil.rmtree(STORE, ignore_errors=True)
    sg.build(STORE, projects)


def open_app():
    """The app as `taskboard` starts it, on the registry under `Path.home()`."""
    from taskboard.__main__ import open_app as _open
    return _open(None)


async def shoot(name: str, size: tuple[int, int], steps, projects=None,
                keep_notice: bool = False) -> None:
    if ONLY and name not in ONLY:
        return
    setup_home(projects)
    app = open_app()
    # toasts are painted as in the real app (`run_test` turns them off by default)
    async with app.run_test(size=size, notifications=True) as pilot:
        await sg.settle(pilot)
        if type(app.screen).__name__ == "BoardsHome":
            await pilot.press("escape")                # the home closes, the board starts
            await sg.settle(pilot)
        assert type(app.screen).__name__ != "BoardsHome"
        if not keep_notice:
            app.clear_notifications()
        await steps(app, pilot, size)
        await sg.settle(pilot)
        if DUMP:
            print(f"===== {name} {size[0]}x{size[1]}\n{screen_text(app)}")
        svg = app.export_screenshot(title=f"batch-07 · {name}")
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg).replace("<svg ", '<svg xml:space="preserve" ', 1)
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".svg").write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 10)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))], check=True)
    print("captured", stem.with_suffix(".png"))


# --- reading the screen ----------------------------------------------------
def screen_text(app) -> str:
    strips = app.screen._compositor.render_strips(app.screen.size)
    return "\n".join(s.text.rstrip() for s in strips)


def painted(app, widget) -> str:
    strips = app.screen._compositor.render_strips(app.screen.size)
    r = widget.region
    rows = [strips[y].crop(r.x, r.x + r.width).text
            for y in range(r.y, r.y + r.height)]
    return "\n".join(rows).rstrip()


def board_file(bid: str = "dev") -> bytes:
    return (STORE / bid / "board.json").read_bytes()


def frame_lines(app) -> list[str]:
    return sg.stripped(sg.frame(app))


def row_of(ls: list[str], label: str, start: int = 0) -> int:
    i = next((i for i in range(start, len(ls)) if ls[i].startswith(label)), None)
    assert i is not None, f"no row starts with {label!r}:\n" + "\n".join(ls[:40])
    return i


def on_screen(app, text: str) -> None:
    assert text in screen_text(app), f"{text!r} is not on the screen"


def one_strip(app):
    strips = list(app.query(strip.WhenStrip))
    assert len(strips) == 1, f"expected one strip, found {len(strips)}"
    s = strips[0]
    assert getattr(s, "kind", None) == "entry", s.kind
    return s, s.query_one("#when-input"), s.query_one("#when-echo"), s.query_one("#when-hint")


async def type_text(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await sg.settle(pilot, 2)


async def gantt_on(pilot, pid: str = "p-portal") -> None:
    await sg.press(pilot, "3")
    await sg.focus(pilot, pid)
    assert pilot.app.focused_project_id == pid, pilot.app.focused_project_id


async def select(pilot, key) -> None:
    """Walk `↓` from the top of the stage gantt until `stage_sel` is `key`."""
    ok = await sg.walk_to(pilot, key)
    assert ok, f"stage_sel {pilot.app.stage_sel!r}, wanted {key!r}"


# --- incG1: the stage editor -----------------------------------------------
STAGE_LABEL = "Stages  · alt+n add · alt+x delete (n / x in the list)"
PORTAL_STAGES = ["Descubrimiento", "Diseño", "Integración", "Lanzamiento"]


async def stage_editor(app, pilot, size):
    """`P`, Portal Acme highlighted, `e`: the project form holds the stage list (the
    four stages of the plan) and the selected stage's name, dates and state.

    FINDING (printed, not asserted): the shipped Team and Linked dates rows are plain
    `Horizontal`s (`height: 1fr`); with the editor's rows the form overflows and both
    rows shrink to 1 cell, so their selects show only a top border — at 196×62 too,
    where the base tree (5f49908) gives them 8 rows; at 194×29 the base squashes them
    already."""
    from textual.widgets import Input, Label, OptionList, Select
    await sg.press(pilot, "P")
    assert type(app.screen).__name__ == "ProjectPicker"
    app.screen.query_one("#proj-list", OptionList).highlighted = \
        [p.id for p in app.board.projects].index("p-portal")
    await sg.press(pilot, "e")
    scr = app.screen
    assert type(scr).__name__ == "ProjectModal", type(scr).__name__
    ol = scr.query_one("#f-stages", OptionList)
    rows = [getattr(p, "plain", str(p)) for p in
            (ol.get_option_at_index(i).prompt for i in range(ol.option_count))]
    assert rows == PORTAL_STAGES, rows
    ol.focus()
    ol.highlighted = 2
    await sg.settle(pilot, 3)
    got = {w: scr.query_one(f"#f-stage-{w}", Input).value for w in ("name", "start", "end")}
    assert got == {"name": "Integración", "start": "2026-12-07", "end": "2026-12-23"}, got
    assert scr.query_one("#f-stage-state", Select).value == "active"
    label = scr.query_one("#f-stages-label", Label)
    assert str(label.content) == STAGE_LABEL, str(label.content)
    on_screen(app, "Integración")
    on_screen(app, "alt+n add")
    on_screen(app, "2026-12-23")
    for wid in ("f-team", "f-date-links"):
        h = scr.query_one(f"#{wid}", Select).parent.region.height
        if h < 3:
            print(f"FINDING stage-editor {size[0]}x{size[1]}: #{wid}'s row is {h} cell(s) "
                  "high, its select shows only its top border")


async def stage_editor_empty(app, pilot, size):
    """`p` (a new project): the stage list is empty, the four stage fields are
    disabled and the name field says `alt+n adds a stage` (R-E5-2, LLR-5708.5)."""
    from textual.widgets import Input, OptionList, Select
    await sg.press(pilot, "p")
    scr = app.screen
    assert type(scr).__name__ == "ProjectModal", type(scr).__name__
    ol = scr.query_one("#f-stages", OptionList)
    assert ol.option_count == 0
    name = scr.query_one("#f-stage-name", Input)
    assert name.placeholder == "alt+n adds a stage", name.placeholder
    for wid in ("f-stage-name", "f-stage-start", "f-stage-end"):
        assert scr.query_one(f"#{wid}", Input).disabled, wid
    assert scr.query_one("#f-stage-state", Select).disabled
    name.scroll_visible(animate=False)
    await sg.settle(pilot, 3)
    on_screen(app, "alt+n adds a stage")


# --- incG3: the stage gantt ------------------------------------------------
HEAD = "◆ GANTT · STAGES (focused: Portal Acme)"
SUMMARY = "▲1 blocked stage · 2 open roadblocks · 1 without follow-up"
LOG_RULE = "── LOG · the entries on the same days"
RB_RULE = "── OPEN ROADBLOCKS 2 · 1 without follow-up"
THREAD_RULE = "── THREAD · «El proveedor no entrega la API de pagos» · Integración · Portal Acme"


def assert_blocked_rose(app, ls: list[str], width: int) -> None:
    """The Integración stage row: its `▲` chip and every cell of its bar (`┣━┫`; the
    today rule `╎` crossing it keeps the accent) in the `over` rose."""
    text = sg.frame(app)
    i = row_of(ls, "  ▲ Integración")
    cells = sg.ex("stage_cells", "project", str(width), "s3")
    bar = 0
    for cell in range(cells["start_cell"], cells["end_cell"] + 1):
        col = sg.field_col(width, cell)
        if ls[i][col] == "╎":
            continue
        assert ls[i][col] in "┣━┫", (cell, ls[i][col])
        fg = sg.fg(sg.style_at(text, i, col))
        assert fg == HEX["over"], (cell, ls[i][col], fg)
        bar += 1
    assert bar >= 6, bar
    assert sg.fg(sg.style_at(text, i, 2)) == HEX["over"], "the ▲ chip is not rose"
    j = row_of(ls, "  ○ Lanzamiento")                      # an upcoming stage: not rose
    c4 = sg.ex("stage_cells", "project", str(width), "s4")["start_cell"]
    assert sg.fg(sg.style_at(text, j, sg.field_col(width, c4))) != HEX["over"]


async def stage_gantt(app, pilot, size):
    """One project's stage gantt: stages with their tasks, Integración (an open
    roadblock) in rose, the LOG band on the same axis, OPEN ROADBLOCKS with the
    reverse-rose `NO FOLLOW-UP · 2d`, AHEAD, and — on a frame ≥ 45 rows — the THREAD
    of the selected roadblock."""
    width, height = size
    await gantt_on(pilot)
    await select(pilot, ("entry", "p-portal", "e4"))
    ls = frame_lines(app)
    assert HEAD in ls[0], ls[0]
    if width >= 194:
        assert ls[0].endswith(SUMMARY), ls[0]
    at = [row_of(ls, f"  {g} {n[:11]}") for g, n in zip("✓✓▲○", PORTAL_STAGES)]
    assert at == sorted(at), at                        # the plan's order
    s3 = row_of(ls, "  ▲ Integración")
    if width >= 194:                                   # the open stage shows its tasks
        assert ls[s3 + 1].startswith("    ▲Pasarela de pagos"), ls[s3 + 1]
        assert ls[s3 + 2].startswith("     Login con SSO"), ls[s3 + 2]
    assert_blocked_rose(app, ls, width)
    lg = row_of(ls, LOG_RULE)
    assert lg > s3
    assert ls[lg + 1].startswith("  Descubrimiento") and "●" in ls[lg + 1]
    assert any(r.startswith("    ▲ El proveedor") for r in ls[lg:lg + 7])
    rb = row_of(ls, RB_RULE)
    row = ls[rb + 1]
    assert row.startswith(" ▲ El proveedor no entre") and "NO FOLLOW-UP · 2d" in row, row
    text = sg.frame(app)
    col = row.index("NO FOLLOW-UP")
    st = sg.style_at(text, rb + 1, col)
    assert st.reverse and HEX["over"] in (sg.fg(st), sg.bg(st)), st
    assert ls[rb + 2].startswith(" ▲ Ambiente de QA caído") and "next Fri Dec 18" in ls[rb + 2]
    assert ls[rb + 3].startswith(" AHEAD   Fri Dec 18 ◇ follow-up «Ambiente de QA caído» @luis")
    if height >= 45:
        th = row_of(ls, THREAD_RULE)
        assert "▲ opened · owner María Torres <maria.torres@estudio.mx>" in ls[th + 1]
        assert "follow-up was due · nothing written since · 2 days" in "\n".join(ls[th:th + 6])
    else:
        assert not any(ln.startswith("── THREAD") for ln in ls), "THREAD drawn under 45 rows"
    assert app.stage_sel == ("entry", "p-portal", "e4")


# --- incG3: the `no stage` group and `>` -----------------------------------
async def no_stage_group(app, pilot, size):
    """A staged project's task in no stage is drawn in a `no stage` group after the
    project's stages (R-E3-5), and can be selected."""
    await gantt_on(pilot)
    await select(pilot, ("task", "t-carga"))
    ls = frame_lines(app)
    g = row_of(ls, "  · no stage")
    s4 = row_of(ls, "  ○ Lanzamiento")
    assert g > s4, (g, s4)
    assert ls[g + 1].startswith("     Pruebas de carga"), ls[g + 1]
    s3 = row_of(ls, "  ▲ Integración")
    assert not any("Pruebas de carga" in r for r in ls[s3:s4])


async def stage_move_forward(app, pilot, size):
    """`>` on the `no stage` task puts it in the project's first stage, saves, and
    says so on the status line with `u undo`; the `no stage` group is gone. Where the
    frame folds done stages (194×29, fold 1) the task is counted in Descubrimiento's
    `3▸` and the selection heals to that stage row (LLR-5729.1)."""
    before = board_file()
    await no_stage_group(app, pilot, size)
    await sg.press(pilot, "greater_than_sign")
    t = app.board.task_by_id("t-carga")
    assert t.stage == "s1", t.stage
    assert board_file() != before, "the move was not saved"
    line = sg.status_plain(app)
    assert "Pruebas de carga moved to Descubrimiento" in line and line.endswith("u undo"), line
    ls = frame_lines(app)
    assert not any(r.startswith("  · no stage") for r in ls), "the no-stage group stayed"
    s1 = row_of(ls, "  ✓ Descubrimiento")
    s2 = row_of(ls, "  ✓ Diseño")
    if "▸" in ls[s1][:30]:                             # done stages folded
        assert ls[s1].startswith("  ✓ Descubrimiento 3▸"), ls[s1]
        assert app.stage_sel == ("stage", "p-portal", "s1"), app.stage_sel
    else:
        assert ls[s1 + 3].startswith("     Pruebas de carga"), ls[s1:s2]
        assert app.stage_sel == ("task", "t-carga"), app.stage_sel


# --- incG3: the lens over stages -------------------------------------------
async def lens_stages(app, pilot, size):
    """`#` → `acme`: the stage gantt spans two boards — Portal Acme (Desarrollo) and
    Soporte Acme (Operación) — with their stages, and OPEN ROADBLOCKS lists both
    boards' roadblocks, the VPN one `NO FOLLOW-UP · 3d`."""
    await sg.press(pilot, "3")
    await sg.pick_tag(pilot, "acme")
    ls = frame_lines(app)
    assert ls[0].startswith(" # acme  2 boards · 2 projects  ◆ GANTT · STAGES"), ls[0]
    if size[0] >= 194:
        assert ls[0].endswith("▲2 blocked stages · 3 open roadblocks · 2 without follow-up")
    assert row_of(ls, "▌▾ Portal Acme") < row_of(ls, "▌▾ Soporte Acme")
    body = "\n".join(ls)
    assert "Portal Acme" in body and "Soporte Acme" in body
    assert "App móvil" not in body and "Campaña Q4" not in body
    for name in ("Integración", "Lanzamiento", "Arranque", "Mesa de ayuda"):
        assert any(r[2:].lstrip("✓▲●○ ").startswith(name) for r in ls), name
    rb = next(i for i, r in enumerate(ls) if r.startswith("── OPEN ROADBLOCKS 3"))
    rows = ls[rb + 1:rb + 4]
    vpn = next(r for r in rows if "Falta acceso VPN" in r)
    assert "NO FOLLOW-UP · 3d" in vpn, vpn
    assert sum("NO FOLLOW-UP" in r for r in rows) == 2, rows


# --- incG2: the entry line on `E` -------------------------------------------
CUE_ECHO = ("b roadblock · n note · t task · r resolve — then what happened; "
            "@owner +stakeholder next <day>")
CUE_PLACEHOLDER = "b: el proveedor no entrega la API @maria next fri"
HINT = ("b: roadblock   n: note   t: task   r: resolve   @ owner   + stakeholder   "
        "next <day>   ↵ log it   esc close")
TYPED = "b: Acme no firma el contrato de SSO @ana +laura next fri"
TYPED_ECHO = ("roadblock «Acme no firma el contrato de SSO» · in Integración (Portal Acme) · "
              "owner Ana Ruiz · follow-up Fri Dec 18 · stakeholder Laura Méndez "
              "<laura.mendez@acme.com> · the stage turns blocked")


async def _entry_on_s3(app, pilot):
    await gantt_on(pilot)
    await select(pilot, ("stage", "p-portal", "s3"))
    await sg.press(pilot, "E")
    return one_strip(app)


async def entry_cues(app, pilot, size):
    """`E` on the Integración stage: one line, empty; its placeholder and echo say what
    each field takes, the key line lists them; any field may stay blank."""
    width = size[0]
    before = board_file()
    s, inp, echo, hint = await _entry_on_s3(app, pilot)
    assert inp.value == "" and inp.placeholder == CUE_PLACEHOLDER, inp.placeholder
    assert s.echo is not None and s.echo.ok is False and s.echo.plan is None
    assert s.echo.text == CUE_ECHO, s.echo.text
    p = painted(app, echo)
    if width >= 194:
        assert p == CUE_ECHO, p
        assert painted(app, hint) == HINT, painted(app, hint)
    else:
        assert p.startswith(CUE_ECHO[:30]), p
    assert board_file() == before, "an empty line wrote the board"


async def entry_roadblock(app, pilot, size):
    """A typed roadblock: the echo names the kind, the text, the stage, the owner, the
    follow-up date and the stakeholder with the e-mail; nothing is written yet."""
    width = size[0]
    before = board_file()
    s, inp, echo, hint = await _entry_on_s3(app, pilot)
    await type_text(pilot, TYPED)
    assert inp.value == TYPED, inp.value
    assert s.echo.ok is True and s.echo.text == TYPED_ECHO, s.echo.text
    plan = s.echo.plan
    assert (plan.kind, plan.stage, plan.owner, plan.next, plan.stakeholders) == \
        ("roadblock", "s3", "ana", "2026-12-18", ["laura"]), plan
    p = painted(app, echo)
    if width >= 194:
        assert p == TYPED_ECHO, p
    else:
        assert p.startswith("roadblock «Acme no firma el contrato de SSO»"), p
        assert p.endswith("…"), p
    assert board_file() == before, "the echo wrote the board"


async def entry_logged(app, pilot, size):
    """`↵`: the roadblock is logged on Integración (one save), the strip closes, the
    status line says it with `u undo`, and OPEN ROADBLOCKS now holds three."""
    s, inp, echo, hint = await _entry_on_s3(app, pilot)
    await type_text(pilot, TYPED)
    await sg.press(pilot, "enter")
    assert list(app.query(strip.WhenStrip)) == []
    import json
    raw = json.loads(board_file())
    proj = next(p for p in raw["projects"] if p["id"] == "p-portal")
    new = [e for e in proj["entries"] if e["text"] == "Acme no firma el contrato de SSO"]
    assert len(new) == 1 and new[0]["kind"] == "roadblock" and new[0]["owner"] == "ana", new
    assert new[0]["stage"] == "s3" and new[0]["at"] == "2026-12-17", new
    line = sg.status_plain(app)
    assert "Acme no firma el contrato de SSO" in line and line.endswith("u undo"), line
    ls = frame_lines(app)
    rb = next(i for i, r in enumerate(ls) if r.startswith("── OPEN ROADBLOCKS 3"))
    assert any("Acme no firma el contrato" in r for r in ls[rb + 1:rb + 4])


# --- incG4: the start notice -------------------------------------------------
NOTICE_TITLE = "3 roadblocks without follow-up"
NOTICE_STARTS = ("«El proveedor no entrega la API de pagos» · @maria · 2d",
                 "«Falta el ícono de la app» · sin responsable · 2d",
                 "«Falta acceso VPN a la red de Acme» · @luis · 3d")


async def start_notice(app, pilot, size):
    """At start, one warning toast lists the roadblocks without follow-up across every
    board — the open board's two (one «sin responsable») and Operación's VPN one —
    then the footer; plain text, no markup, painted over the board.

    FINDING (printed, not asserted): the lines are cut to LLR-5733.5's content width
    (`min(60, w // 2) - 2`: 58 at 196/194, 38 at 80), but the painted warning toast
    holds fewer cells (its `border-left` and the rack's 50 % take 1-2 more: 57 at
    196/194, 36 at 80), so Textual wraps each cut line and its `…` lands alone on a
    second row."""
    from textual.widgets._toast import Toast
    notes = list(app._notifications)
    assert len(notes) == 1, [(n.title, str(n.message)) for n in notes]
    n = notes[0]
    assert (n.title, n.severity, n.markup) == (NOTICE_TITLE, "warning", False), \
        (n.title, n.severity, n.markup)
    lines = str(n.message).split("\n")
    assert len(lines) == 4, lines
    for got, want in zip(lines, NOTICE_STARTS):
        cut = want if len(want) <= len(got.rstrip("…")) else want[:len(got.rstrip("…"))]
        assert got.startswith(cut), (got, want)
    foot = app_mod.NOTICE_FOOTER
    assert lines[3] == foot or (lines[3].endswith("…") and foot.startswith(lines[3][:-1])), \
        lines[3]
    toasts = list(app.screen.query(Toast))
    assert len(toasts) == 1, "the notice is not painted"
    painted_toast = painted(app, toasts[0])
    assert NOTICE_TITLE in painted_toast, painted_toast
    for want in ("«El proveedor no", "«Falta el ícono", "«Falta acceso VPN"):
        assert want in painted_toast, (want, painted_toast)
    if size[0] >= 194:
        assert "sin responsable" in painted_toast and "@luis · 3d" in painted_toast
    cw = toasts[0].content_size.width
    widest = max(views.vis(ln) for ln in lines)
    if widest > cw:
        print(f"FINDING start-notice {size[0]}x{size[1]}: lines up to {widest} cells, "
              f"painted toast content {cw} cells -> each cut line wraps")


# --- incG4: the presentation `R` -------------------------------------------
PRESENT_LOG = ["  Nov 16  ● Kickoff con Acme; alcance firmado · Descubrimiento",
               "  Nov 24  ● Acme pide incluir facturación en la fase 2 · Descubrimiento",
               "  Dec 2  ✓ Acme no aprueba los mockups · Diseño · @ana"]


def present_lines(app) -> list[str]:
    return screen_text(app).split("\n")


async def present_shown(app, pilot, size):
    """`R`: view 1 of Portal Acme draws the LOG block under its separator — five entry
    rows in date order, then `… +7 more entries`; the key line offers `e entries`."""
    await sg.press(pilot, "R")
    assert type(app.screen).__name__ == "PresentScreen"
    assert app.screen._entries is True
    ls = present_lines(app)
    lg = row_of(ls, "── LOG · the entries on the same days")
    assert ls[lg - 1].startswith("─"), ls[lg - 1]
    for k, want in enumerate(PRESENT_LOG, start=1):
        assert ls[lg + k] == want, (ls[lg + k], want)
    assert ls[lg + 6] == "  … +7 more entries", ls[lg + 6]
    on_screen(app, "e entries")


async def present_hidden(app, pilot, size):
    """`R` then `e`: no LOG rule, no entry row and no reserved row — the briefs follow
    the separator; the board file is untouched (presentation state only)."""
    before = board_file()
    await sg.press(pilot, "R")
    shown = present_lines(app)
    sep = next(i for i, r in enumerate(shown) if r.startswith("── LOG")) - 1
    await sg.press(pilot, "e")
    assert app.screen._entries is False
    ls = present_lines(app)
    assert not any(r.startswith("── LOG") for r in ls)
    assert not any("Kickoff con Acme" in r or "more entries" in r for r in ls)
    assert ls[:sep + 1] == shown[:sep + 1], "the frame above the block changed"
    assert ls[sep + 1].lstrip().startswith("⟦Go-live⟧"), ls[sep + 1]
    assert board_file() == before, "`e` wrote the board"


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    big, short, small = (196, 62), (194, 29), (80, 24)
    for size in (big, short):
        await shoot("stage-editor", size, stage_editor)
        await shoot("stage-editor-empty", size, stage_editor_empty)
    for size in (big, short, small):
        await shoot("stage-gantt", size, stage_gantt)
    for size in (big, short):
        await shoot("no-stage-group", size, no_stage_group, projects_no_stage())
        await shoot("stage-move-forward", size, stage_move_forward, projects_no_stage())
        await shoot("lens-stages", size, lens_stages)
    for size in (big, short, small):
        await shoot("entry-cues", size, entry_cues)
        await shoot("entry-roadblock", size, entry_roadblock)
    for size in (big, short):
        await shoot("entry-logged", size, entry_logged)
    for size in (big, short, small):
        await shoot("start-notice", size, start_notice, projects_ownerless(),
                    keep_notice=True)
    for size in (big, short):
        await shoot("present-entries-shown", size, present_shown)
        await shoot("present-entries-hidden", size, present_hidden)


if __name__ == "__main__":
    asyncio.run(main())
