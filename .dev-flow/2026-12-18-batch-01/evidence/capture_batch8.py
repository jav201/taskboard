"""Real-app captures for dev-flow, batch 2026-12-18-batch-01 (batch 8: the notice tray, the
Plan engine and view, keep / undo / quit / `Q`).

Proves "the UI changed" for P0 (the one-line toast on the clock row and on a modal's last row,
the status-line counter, the `y` panel), P1/P2 (the Plan: empty with its cues; typed with `~`
sizes, a solo stage waiting for its slot, "where each ~ comes from" and the board in those
weeks; a deadline that fits; a late plan short N working days; a problem line) and P3 (`ctrl+s`
keep on the gantt, `u` undo, the quit question while a draft waits, `?` listing `p Plan`,
`Q New proj`, `y Notices`).

The REAL `TaskboardApp`, opened as `taskboard` opens it (`__main__.open_app`), driven by real
keys through `run_test` (toasts painted as in the real app), over a Spanish fixture written in
a temporary HOME — never the operator's home; the clipboard is stubbed and never read or written.
The boards are P2's committed round (`incP2/examples/examples.json` `fixture`, written by
`tests/plan_view_fixture.py`: Desarrollo, Comercial, Operación; finished stages on two boards so
the `~` sources show; App móvil's solo QA holding the slot; Mexico's holidays), plus, on Portal
Acme: three tasks, a roadblock whose follow-up day passed with nothing written since (the
`▲ without follow-up` counter and the tray's first group), a roadblock due for follow-up today
(the tray's second group), and two cards finished in November (the start sweep archives them:
a real notice). Today is frozen at Friday 2026-12-18; the clock advances a few minutes per
step so the tray's times read like a session.

The notices accumulate through real keys (`accumulate`): the start sweep, `p` on a project that
has stages (refused), a Plan kept with `ctrl+s` and undone with `u` (two outcomes), `p` on the
gantt (refused). ONE scene injects a notice: `toast-modal-row` calls the product's own
`app.notify` (the route every call site uses) while `?` is open, because no key raises a notice
from inside a modal; its caption says so.

Saved per scene and size: `.txt` (the screen as composited, one row per line), `.svg`
(Textual's export with `@font-face` stripped, `font-family` rewritten to `DejaVu Sans Mono`, and
every glyph placed at its own cell with a `<tspan x=…>`, as a terminal grid places it) and
`.png` (rsvg-convert of that SVG). Why: the export asks for Fira Code, which is not installed;
rsvg falls back per glyph and ignores `textLength`, so a run's glyphs used the fallback font's
advance and drifted against the axis (the owner's note). Per-cell placement removes the drift
whatever font draws the glyph; `glyph_coverage()` lists any frame glyph DejaVu Sans Mono lacks.

    HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 \
        python .dev-flow/2026-12-18-batch-01/evidence/capture_batch8.py [scene ...]
    python .../capture_batch8.py --write-home DIR     # only the fixture, for the kitty check

`CAPTURE_OUT=<dir>` writes elsewhere; `CAPTURE_DUMP=1` prints each scene's screen text.
"""
from __future__ import annotations

import asyncio
import atexit
import html
import importlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone

WRITE_HOME = None
if len(sys.argv) >= 3 and sys.argv[1] == "--write-home":
    WRITE_HOME = sys.argv[2]
    HOME = str(pathlib.Path(WRITE_HOME).resolve())
else:
    HOME = tempfile.mkdtemp(prefix="tb-capture8-")    # never the operator's home
    atexit.register(shutil.rmtree, HOME, ignore_errors=True)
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
DUMP = bool(os.environ.get("CAPTURE_DUMP"))
ONLY = set(a for a in sys.argv[1:] if not WRITE_HOME)
TODAY = date(2026, 12, 18)


class Clock:
    now = datetime(2026, 12, 18, 9, 5, 0)

    @classmethod
    def advance(cls, minutes: int) -> None:
        cls.now += timedelta(minutes=minutes)


class _Today(date):
    @classmethod
    def today(cls):
        return _Today(TODAY.year, TODAY.month, TODAY.day)


class _Now(datetime):
    @classmethod
    def now(cls, tz=None):
        n = Clock.now
        if tz is None:
            return cls(n.year, n.month, n.day, n.hour, n.minute, n.second)
        return cls(n.year, n.month, n.day, n.hour + 6, n.minute, n.second, tzinfo=timezone.utc)

    @classmethod
    def today(cls):
        return cls.now()


import taskboard  # noqa: E402
assert pathlib.Path(taskboard.__file__).resolve().is_relative_to(ROOT.resolve()), \
    taskboard.__file__
import plan_view_fixture as pf  # noqa: E402  (P2's committed round; imports taskboard)


def freeze() -> None:
    """`date.today()` and `datetime.now()` frozen in every loaded `taskboard` module."""
    for name in ("taskboard.app", "taskboard.plan_view", "taskboard.tray", "taskboard.ribbon"):
        importlib.import_module(name)
    for name, mod in list(sys.modules.items()):
        if not (name == "taskboard" or name.startswith("taskboard.")) or mod is None:
            continue
        if getattr(mod, "date", None) is date:
            mod.date = _Today
        if getattr(mod, "datetime", None) is datetime:
            mod.datetime = _Now
    from taskboard import app as app_mod, models, modals
    for m in (models, app_mod, modals):               # the clipboard is never touched
        for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                        ("grab_clipboard_image", None)):
            if hasattr(m, fn):
                setattr(m, fn, lambda *a, _r=ret, **k: _r)
    for cache in ("_country_calendar", "_board_holidays"):
        fn = getattr(models, cache, None)
        if fn is not None and hasattr(fn, "cache_clear"):
            fn.cache_clear()


# --- the fixture -------------------------------------------------------------
STORE = pathlib.Path(HOME) / ".taskboard"
PEOPLE = [("maria", "María Torres", "Líder de desarrollo", "maria.torres@estudio.mx"),
          ("luis", "Luis Pérez", "Infraestructura", "luis.perez@estudio.mx"),
          ("ana", "Ana Ruiz", "Diseño", "ana.ruiz@estudio.mx")]
ACME_TASKS = [
    dict(title="Pasarela de pagos", project_id="p-portal", phase="Doing", id="t-pagos",
         start_date="2026-12-07", due_date="2026-12-21", stage="s3"),
    dict(title="Login con SSO", project_id="p-portal", phase="Doing", id="t-sso",
         start_date="2026-12-14", due_date="2026-12-23", stage="s3"),
    dict(title="Manual de usuario", project_id="p-portal", phase="Backlog", id="t-manual",
         start_date="2027-01-04", due_date="2027-01-08", stage="s4"),
    # finished in November: the start sweep archives them and says so (a real notice)
    dict(title="Kickoff interno", project_id="p-portal", phase="Done", id="t-kick",
         phase_changed="2026-11-10", stage="s1"),
    dict(title="Mapa de procesos", project_id="p-portal", phase="Done", id="t-mapa",
         phase_changed="2026-11-20", stage="s1"),
]


def _entry(eid, kind, stage, at, text, *, owner=None, nxt=None, parent=None) -> dict:
    return {"id": eid, "stage": stage, "kind": kind, "at": at, "text": text, "owner": owner,
            "next": nxt, "stakeholders": [], "parent": parent, "task_id": None}


ACME_ENTRIES = [
    _entry("e1", "note", "s1", "2026-11-16", "Kickoff con Acme; alcance firmado"),
    _entry("e2", "note", "s2", "2026-12-02", "Acme aprueba los mockups con cambios menores"),
    # its follow-up day (Dec 16) passed with nothing written since: «without follow-up»
    _entry("e3", "roadblock", "s3", "2026-12-09", "El proveedor no entrega la API de pagos",
           owner="maria", nxt="2026-12-16"),
    # followed up on Dec 15, next follow-up today: «follow-up due today»
    _entry("e4", "roadblock", "s3", "2026-12-14", "Ambiente de QA caído", owner="luis",
           nxt="2026-12-18"),
    _entry("e4-f1", "followup", "s3", "2026-12-15",
           "Luis reinició el servidor; sigue intermitente", parent="e4"),
]


def write_fixture() -> dict:
    """P2's three boards and registry under `<HOME>/.taskboard`, Portal Acme's extra tasks and
    entries, and the people directory. Returns `plan_view_fixture.build`'s dict."""
    shutil.rmtree(STORE, ignore_errors=True)
    built = pf.build(STORE, extra={"Desarrollo": ACME_TASKS})
    dev = built["paths"]["Desarrollo"]
    raw = json.loads(dev.read_text(encoding="utf-8"))
    acme = next(p for p in raw["projects"] if p["id"] == "p-portal")
    acme["entries"] = ACME_ENTRIES
    dev.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
    (STORE / "people.json").write_text(json.dumps({"version": 1, "people": [
        {"id": h, "name": n, "role": r, "note": "", "email": e} for h, n, r, e in PEOPLE]},
        indent=2, ensure_ascii=False), encoding="utf-8")
    return built


# --- the plan texts (P2's committed scenarios) ---------------------------------
TYPED = pf.scn("typed")
DEADLINE = pf.scn("deadline")
LATE = pf.scn("late")
PROBLEM = pf.scn("problem")


# --- the pilot ------------------------------------------------------------------
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for k in keys:
        await pilot.press(k)
        await settle(pilot, 2)


async def type_text(pilot, text: str) -> None:
    """Key by key, as the owner types: `\\n` is enter, a space is space."""
    for ch in text:
        await pilot.press({"\n": "enter", " ": "space"}.get(ch, ch))
    await pilot.pause(pf.IDLE_S)                    # past the Plan's 120 ms idle
    await settle(pilot, 3)


def open_app():
    """The app as `taskboard` starts it, on the registry under `Path.home()`."""
    from taskboard.__main__ import open_app as _open
    return _open(None)


def screen_name(app) -> str:
    return type(app.screen).__name__


async def start(pilot) -> None:
    """The boards home (three boards) closes with esc; the board starts; the kanban."""
    await settle(pilot)
    if screen_name(pilot.app) == "BoardsHome":
        await press(pilot, "escape")
    assert screen_name(pilot.app) != "BoardsHome"
    await press(pilot, "4")
    assert pilot.app.view_mode == "kanban", pilot.app.view_mode


async def focus(pilot, name: str) -> None:
    """`F` until the kanban focuses `name` (the visible projects' order, then off)."""
    app = pilot.app
    for _ in range(8):
        p = app.board.project_by_id(app.focused_project_id)
        if p is not None and p.name == name:
            return
        await press(pilot, "F")
    raise AssertionError(f"F never focused {name}")


async def open_plan(pilot) -> None:
    await focus(pilot, "Portal Globex")
    await press(pilot, "p")
    await pilot.pause(pf.IDLE_S)
    await settle(pilot)
    assert screen_name(pilot.app) == "PlanView", screen_name(pilot.app)


# --- reading the screen ---------------------------------------------------------
def render(app, title: str) -> tuple[str, str]:
    """The screen as `export_screenshot` composites it: (text rows, svg)."""
    from rich.console import Console
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True,
                  color_system="truecolor", record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True,
                                                   screen_stack=app._background_screens))
    text = "\n".join(r.rstrip() for r in con.export_text(clear=False).split("\n")[:h])
    return text, con.export_svg(title=title)


def rows(app) -> list[str]:
    return render(app, "")[0].split("\n")


def on_screen(app, *needles: str) -> None:
    text = "\n".join(rows(app))
    for n in needles:
        assert n in text, f"{n!r} is not on the screen:\n{text}"


def off_screen(app, *needles: str) -> None:
    text = "\n".join(rows(app))
    for n in needles:
        assert n not in text, f"{n!r} is on the screen"


def clock_row(app) -> str:
    return rows(app)[app.size[1] - 3]


def status_row(app) -> str:
    return rows(app)[app.size[1] - 2]


# --- the SVG for the PNG ------------------------------------------------------
CELL_W = 12.2
_RUN = re.compile(r'<text class="([^"]+)" x="([0-9.]+)" y="([0-9.]+)" textLength="[0-9.]+" '
                  r'clip-path="([^"]+)">(.*?)</text>', re.S)


def grid_svg(svg: str) -> str:
    """Textual's SVG with no `@font-face`, the matrix font `DejaVu Sans Mono`, and every glyph
    of every text run at its own cell (`x = run x + cells before it * cell width`): rsvg
    ignores `textLength` and per-run `x` lists, so a run otherwise takes the font's advance."""
    from rich.cells import cell_len
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg)
    svg = re.sub(r"font-family:\s*Fira Code,\s*monospace;",
                 "font-family: DejaVu Sans Mono, monospace;", svg)
    assert "DejaVu Sans Mono" in svg, "the matrix font was not rewritten"
    if "xml:space=" not in svg.split(">", 1)[0]:
        svg = svg.replace("<svg ", '<svg xml:space="preserve" ', 1)
    cw = CELL_W                                        # Rich: 20 px font x 0.61
    assert re.search(rf'textLength="{CELL_W:g}"', svg), "the export's cell width is not 12.2"

    def one(m: re.Match) -> str:
        cls, x, y, clip, body = m.groups()
        x0, out, at = float(x), [], 0
        for ch in html.unescape(body):
            if ch not in (" ", "\u00a0"):
                out.append(f'<tspan x="{x0 + at * cw:.2f}">{html.escape(ch)}</tspan>')
            at += cell_len(ch)
        if not out:
            return ""
        return f'<text class="{cls}" y="{y}" clip-path="{clip}">{"".join(out)}</text>'

    svg, n = _RUN.subn(one, svg)
    assert n > 0, "no text run found in the SVG"
    return svg


# --- one capture --------------------------------------------------------------
CAPTURED: list[str] = []
GLYPHS: set[str] = set()


async def shoot(name: str, size: tuple[int, int], steps) -> None:
    if ONLY and name not in ONLY:
        return
    write_fixture()
    Clock.now = datetime(2026, 12, 18, 9, 5, 0)
    app = open_app()
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await steps(app, pilot, size)
        await settle(pilot)
        text, svg = render(app, f"batch-08 · {name} · {size[0]}x{size[1]}")
    GLYPHS.update(text)
    if DUMP:
        print(f"===== {name} {size[0]}x{size[1]}\n{text}")
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".txt").write_text(text + "\n", encoding="utf-8")
    stem.with_suffix(".svg").write_text(grid_svg(svg), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 12)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))], check=True)
    CAPTURED.append(stem.name)
    print("captured", stem.name)


# --- P1/P2: the Plan ----------------------------------------------------------
async def plan_empty(app, pilot, size):
    """`F` to Portal Globex (three cards, no stages), `p`: the Plan opens with an empty field;
    the title names the project, the hint says what to type, HOW TO WRITE IT lists the cues
    (when the window has the rows)."""
    await open_plan(pilot)
    assert pf.field(app).text == ""
    on_screen(app, "◆ PLAN · Portal Globex")
    if size[0] >= 194:
        on_screen(app, pf.ex("copy", "hint"), pf.ex("copy", "rule_how"))


async def plan_typed(app, pilot, size):
    """P2's `typed` scenario typed key by key: each line's chip and bar on its row (`~` sizes
    from finished stages, the solo QA waiting 3 working days for App móvil's QA), then WHERE EACH
    ~ COMES FROM and THE BOARD IN THOSE WEEKS below (as many rows as the window holds)."""
    await open_plan(pilot)
    await type_text(pilot, TYPED["text"])
    assert pf.field(app).text == TYPED["text"]
    text = "\n".join(rows(app))
    for r in TYPED["rows"]:
        assert r["chip"] in text, (r["chip"], r["name"])
    if size[1] >= 62:
        on_screen(app, pf.ex("copy", "rule_where").split(" · ")[0], "THE BOARD IN THOSE WEEKS")


async def plan_deadline(app, pilot, size):
    """`by mar 26` (P2's `deadline` scenario): the plan is laid back from the deadline and the
    status says it fits, with the latest start."""
    await open_plan(pilot)
    await type_text(pilot, DEADLINE["text"])
    on_screen(app, DEADLINE["deadline_chip"])
    if size[0] >= 194:
        on_screen(app, DEADLINE["verdict"][0])


async def plan_late(app, pilot, size):
    """`by feb 26` (P2's `late` scenario): the plan does not fit, is planned from today, and
    says how many working days are missing and when it should have started."""
    await open_plan(pilot)
    await type_text(pilot, LATE["text"])
    on_screen(app, LATE["deadline_chip"])
    if size[0] >= 194:
        on_screen(app, LATE["verdict"][0])


async def plan_problem(app, pilot, size):
    """`Diseño` / `by banana` (P2's `problem` scenario): the unread line gets a `?` problem row
    on its own row, the rest is planned."""
    await open_plan(pilot)
    await type_text(pilot, PROBLEM["text"])
    on_screen(app, "? ")


# --- P3: keep, undo, quit ------------------------------------------------------
async def keep_outcome(app, pilot, size):
    """The typed plan, `ctrl+s`: the stages and tasks are created with one undo, the Plan closes
    on the gantt focused on Portal Globex, and the status line says what was planned with
    `u undo`."""
    await open_plan(pilot)
    await type_text(pilot, TYPED["text"])
    await press(pilot, "ctrl+s")
    assert screen_name(app) != "PlanView"
    assert app.view_mode == "gantt", app.view_mode
    st = status_row(app)
    assert "Portal Globex:" in st and "planned" in st, st


async def undo_outcome(app, pilot, size):
    """…then `u`: the plan's stages and tasks are removed in one step and the status line says
    `Plan undone — … removed from Portal Globex`."""
    await keep_outcome(app, pilot, size)
    await press(pilot, "u")
    st = status_row(app)
    assert "Plan undone" in st, st
    p = app.board.project_by_id("p-globex")
    assert not p.stages, p.stages


async def quit_question(app, pilot, size):
    """The typed plan, `esc` (the draft waits for the session), `q`: the quit question names
    the waiting draft; `y` quits, `n`/`esc` cancel."""
    await open_plan(pilot)
    await type_text(pilot, TYPED["text"])
    await press(pilot, "escape")
    assert screen_name(app) != "PlanView"
    await press(pilot, "q")
    assert screen_name(app) == "ConfirmModal", screen_name(app)
    on_screen(app, "A plan draft waits for Portal Globex")


# --- P0: notices --------------------------------------------------------------
async def accumulate(app, pilot) -> None:
    """A session's notices, by real keys, the clock moving between them: the start (the
    sweep's archive notice; one roadblock without follow-up), `F` to Portal Acme and `p`
    (refused: it has stages), the Plan on Portal Globex kept with `ctrl+s` and undone with `u`
    (two outcomes, seen), `p` on the gantt (refused), back to the kanban, focus off."""
    Clock.advance(37)
    await focus(pilot, "Portal Acme")
    await press(pilot, "p")
    Clock.advance(22)
    await open_plan(pilot)
    await type_text(pilot, TYPED["text"])
    await press(pilot, "ctrl+s")
    Clock.advance(9)
    await press(pilot, "u")
    Clock.advance(14)
    await press(pilot, "p")
    Clock.advance(3)
    await press(pilot, "4")
    while app.focused_project_id is not None:
        await press(pilot, "escape")


async def status_counter(app, pilot, size):
    """After the session above, the kanban: the status line ends with the counter
    `▲ 1 without follow-up · 3 new  y notices` (`▲1 · 3  y` below 100 columns) and takes no row
    of its own; the last outcome (`Plan undone — …`) keeps the rest of the line."""
    await accumulate(app, pilot)
    await pilot.pause(7)                                # the last toast row ends (6 s)
    await settle(pilot)
    st = status_row(app)
    want = {196: "▲ 1 without follow-up · 3 new  y notices",
            194: "▲ 1 without follow-up · 3 new  y notices", 80: "▲1 · 3  y"}[size[0]]
    assert st.rstrip().endswith(want), st


async def toast_clock_row(app, pilot, size):
    """`F` to Portal Acme, `p`: the refusal is one line on the clock row (the Ribbon's row), for
    a few seconds, never a box over the board."""
    await focus(pilot, "Portal Acme")
    await press(pilot, "p")
    row = clock_row(app)
    assert "Portal Acme already has" in row or "Portal Acme" in row, row
    assert sum("already has stages" in r for r in rows(app)) == 1


async def toast_modal_row(app, pilot, size):
    """`?` (a modal with no clock row) and then a notice: the toast takes the modal screen's
    last row. INJECTED: the notice comes through the product's own `app.notify` (P0's session
    text «inbox.json changed in another window…»), since no key raises one inside a modal."""
    await press(pilot, "question_mark")
    assert screen_name(app) != "TaskboardScreen"
    modal = screen_name(app)
    app.notify("inbox.json changed in another window: its notes were merged into the pad.",
               title="Capture", severity="warning", markup=False)
    await settle(pilot, 4)
    assert screen_name(app) == modal
    last = rows(app)[size[1] - 1]
    assert "inbox.json changed" in last, last


async def tray_panel(app, pilot, size):
    """After the session, `y`: the panel lists the roadblock without follow-up first, then the
    follow-up due today, then the session's notices newest first (on the right from 120 columns,
    the whole width below); the counter's `new` part goes (seen)."""
    await accumulate(app, pilot)
    await pilot.pause(7)                                # the last toast row ends (6 s)
    await press(pilot, "y")
    text = "\n".join(rows(app))
    assert "El proveedor no entrega" in text, text
    a, b = text.index("El proveedor no entrega"), text.index("Ambiente de QA")
    assert a < b


async def help_keys(app, pilot, size):
    """`?` on the kanban: the help lists `p Plan`, `Q New proj` and `y Notices`."""
    await press(pilot, "question_mark")
    text = "\n".join(rows(app))
    for key, label in (("p", "Plan"), ("Q", "New proj"), ("y", "Notices")):
        assert re.search(rf"\b{key}\s+{label}", text), (key, label)


SCENES = [("plan-empty", plan_empty), ("plan-typed", plan_typed),
          ("plan-deadline", plan_deadline), ("plan-late", plan_late),
          ("plan-problem", plan_problem), ("keep-outcome", keep_outcome),
          ("undo-outcome", undo_outcome), ("quit-question", quit_question),
          ("status-counter", status_counter), ("toast-clock-row", toast_clock_row),
          ("toast-modal-row", toast_modal_row), ("tray-panel", tray_panel),
          ("help-keys", help_keys)]
SIZES = [(196, 62), (194, 29), (80, 24)]


# --- glyph coverage -----------------------------------------------------------
def glyph_coverage(chars) -> list[tuple[str, str, int, str, str]]:
    """Per non-ASCII glyph of the frames: (char, U+XXXX, cells, the font fontconfig picks for
    DejaVu Sans Mono regular / bold with that charset)."""
    from rich.cells import cell_len
    out = []
    for ch in sorted(c for c in chars if ord(c) > 0x7E):
        cp = f"{ord(ch):04x}"
        fams = []
        for style in ("", ":bold"):
            r = subprocess.run(["fc-match", "-f", "%{family[0]}",
                                f"DejaVu Sans Mono{style}:charset={cp}"],
                               capture_output=True, text=True, check=True)
            fams.append(r.stdout.strip())
        out.append((ch, f"U+{cp.upper()}", cell_len(ch), fams[0], fams[1]))
    return out


async def main() -> None:
    freeze()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES:
        for size in SIZES:
            await shoot(name, size, fn)
    cov = glyph_coverage(GLYPHS)
    lacking = [c for c in cov if c[3] != "DejaVu Sans Mono" or c[4] != "DejaVu Sans Mono"]
    (OUT / "glyphs.txt").write_text(
        "char\tcode\tcells\tregular\tbold\n"
        + "\n".join("\t".join(map(str, c)) for c in cov) + "\n", encoding="utf-8")
    print(f"{len(CAPTURED)} captures; {len(cov)} non-ASCII glyphs; lacking in DejaVu Sans Mono:",
          [c[:2] for c in lacking] or "none")


if __name__ == "__main__":
    if WRITE_HOME:
        freeze()
        write_fixture()
        print("fixture written under", STORE)
    else:
        asyncio.run(main())
