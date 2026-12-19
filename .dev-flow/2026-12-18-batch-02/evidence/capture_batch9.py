"""Real-app captures for dev-flow, batch 2026-12-18-batch-02 (batch 9: the palette and the `?`
legends, the 80x24 fixes, working days on a silent roadblock, the action log, the postmortem
view and its H section).

Proves "the UI changed" for R0a (the `ctrl+p` palette searched in Spanish — «nuevo proyecto»,
«avisos», «postmortem» — and a palette row refused where its key does not act; the `?` legend's
Global line with `^p Palette` and `r Postmortem`), R0b (at 80x24: a one-cell stage drawn `┣┫`
and its task `╶╴`, the Plan's deadline chip `deadline`, the help's stacked columns; the tray and
the stage gantt counting a silent roadblock in working days, `<N>wd silent`), R1 (the
`Transition log` notice when the history refuses a write), R3a (the postmortem view on `r`: the
top, ROADBLOCKS, DATE SLIPS, PHASE LEAD TIMES, an open project «numbers to» today, the 50-row
cap, its `?` window) and R3b (`H` writes the project report and the all-boards report; their
pages are shot by `report_shots()` with a headless Firefox in a network-less namespace).

The REAL `TaskboardApp`, opened as `taskboard` opens it (`__main__.open_app`), driven by real
keys through `run_test` (toasts painted as in the real app), over Spanish fixtures written in a
temporary HOME — never the operator's home; the clipboard is stubbed and never read or written;
`o` (open a report) is never pressed. Today is frozen at Friday 2026-12-18; the clock starts
at 09:05 and moves a few minutes per step.

Two fixtures, each the committed one of the increment it shows:
- `plan` — batch 8's capture fixture (`capture_batch8.py`): P2's three boards
  (`tests/plan_view_fixture.py`: Desarrollo, Comercial, Operación; Portal Globex with no stages
  for the Plan; finished stages for the `~` sizes; Mexico's holidays) plus, on Portal Acme, two
  roadblocks (one silent since its follow-up day, Wed Dec 16; one due today), three tasks and
  two cards finished in November. Used by the 80x24 Plan fixes, the tray, the stage gantt and
  the history notice.
- `pm` — R3a's view fixture (`tests/postmortem_view_fixture.py`, `build`): R2's board
  (`incR2/examples` `fixture.board_json`, its history written by R1's own writer) as
  «Desarrollo», beside «Comercial». Portal Acme (completed, full history), App móvil
  (completed), Campaña Globex (cancelled), Sitio Initech (open). Two changes for a realistic
  board, both outside the projects the R3a frames show: R2's `Hostil` test project (markup and
  year-1 dates by design) and its three cards are left out, and a closed «Migración ERP» with 64
  roadblocks over six owners is added for the 50-row cap. Every `pm-*` scene of Portal Acme and
  Sitio Initech asserts its painted rows against R3a's committed frames
  (`incR3a/examples/examples.json` `frames`). Used by the palette, the legend, the postmortem
  and the reports.

Saved per scene and size: `.txt` (the screen as composited, one row per line), `.svg`
(Textual's export with `@font-face` stripped, `font-family` rewritten to `DejaVu Sans Mono`, and
every glyph placed at its own cell with a `<tspan x=…>`, as a terminal grid places it) and
`.png` (rsvg-convert of that SVG). The PNG step is batch 8's, unchanged (`alignment-check.md`
there: the export asks for Fira Code, rsvg falls back per glyph and ignores `textLength`, so an
unplaced run drifts). `glyph_coverage()` lists any frame glyph DejaVu Sans Mono lacks.

    HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 \
        python .dev-flow/2026-12-18-batch-02/evidence/capture_batch9.py [scene ...]
    python .../capture_batch9.py --write-home DIR plan|pm   # only a fixture (the kitty check)
    HOME=DIR python .../capture_batch9.py --run-app          # the app in this terminal, its day
                                                             # pinned to Fri Dec 18 (kitty check)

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

_REAL_HOME = os.path.expanduser("~")
WRITE_HOME = RUN_APP = None
if len(sys.argv) >= 4 and sys.argv[1] == "--write-home":
    WRITE_HOME, WRITE_FIXTURE = sys.argv[2], sys.argv[3]
    HOME = str(pathlib.Path(WRITE_HOME).resolve())
elif len(sys.argv) >= 2 and sys.argv[1] == "--run-app":
    RUN_APP = True
    HOME = str(pathlib.Path(os.environ["HOME"]).resolve())
else:
    HOME = tempfile.mkdtemp(prefix="tb-capture9-")    # never the operator's home
    atexit.register(shutil.rmtree, HOME, ignore_errors=True)
_SAFE_ROOTS = (tempfile.gettempdir(), os.path.join(_REAL_HOME, ".cache", "cap9"))
assert any(HOME.startswith(r + os.sep) for r in _SAFE_ROOTS), \
    f"HOME must be a temporary folder, not {HOME}"
os.environ["HOME"] = HOME
os.environ["USERPROFILE"] = HOME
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
ONLY = set(a for a in sys.argv[1:] if not (WRITE_HOME or RUN_APP))
TODAY = date(2026, 12, 18)
_REAL_DATETIME = datetime


class Clock:
    now = datetime(2026, 12, 18, 9, 5, 0)
    live = False                       # --run-app: the wall clock's time on TODAY
    shift = timedelta(0)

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
        if Clock.live:
            n = _REAL_DATETIME.now(tz) + Clock.shift
            return cls(n.year, n.month, n.day, n.hour, n.minute, n.second, n.microsecond,
                       tzinfo=n.tzinfo)
        n = Clock.now
        if tz is None:
            return cls(n.year, n.month, n.day, n.hour, n.minute, n.second)
        u = n + timedelta(hours=6)                     # Mexico City is UTC-6
        return cls(u.year, u.month, u.day, u.hour, u.minute, u.second, tzinfo=timezone.utc)

    @classmethod
    def today(cls):
        return cls.now()


import taskboard  # noqa: E402
assert pathlib.Path(taskboard.__file__).resolve().is_relative_to(ROOT.resolve()), \
    taskboard.__file__
import plan_view_fixture as pf  # noqa: E402  (P2's committed round; imports taskboard)
import postmortem_view_fixture as pvf  # noqa: E402  (R3a's committed seams; R2's board)


def freeze(live: bool = False) -> None:
    """`date.today()` and `datetime.now()` frozen in every loaded `taskboard` module; `live`
    keeps the wall clock's time of day on TODAY (the kitty runs)."""
    Clock.live = live
    if live:
        Clock.shift = timedelta(days=(TODAY - _REAL_DATETIME.now().date()).days)
    for name in ("taskboard.app", "taskboard.plan_view", "taskboard.tray", "taskboard.ribbon",
                 "taskboard.postmortem", "taskboard.postmortem_view", "taskboard.report_html",
                 "taskboard.report_workspace", "taskboard.history", "taskboard.__main__"):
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


# --- the fixtures ----------------------------------------------------------------
STORE = pathlib.Path(HOME) / ".taskboard"
PEOPLE = [("maria", "María Torres", "Líder de desarrollo", "maria.torres@estudio.mx"),
          ("luis", "Luis Pérez", "Infraestructura", "luis.perez@estudio.mx"),
          ("ana", "Ana Ruiz", "Diseño", "ana.ruiz@estudio.mx"),
          ("jorge", "Jorge López", "Legal", "jorge.lopez@estudio.mx"),
          ("sofia", "Sofía Méndez", "Datos", "sofia.mendez@estudio.mx"),
          ("diego", "Diego Herrera", "Finanzas", "diego.herrera@estudio.mx")]


def write_people() -> None:
    (STORE / "people.json").write_text(json.dumps({"version": 1, "people": [
        {"id": h, "name": n, "role": r, "note": "", "email": e} for h, n, r, e in PEOPLE]},
        indent=2, ensure_ascii=False), encoding="utf-8")


# `plan`: batch 8's capture fixture, verbatim
ACME_TASKS = [
    dict(title="Pasarela de pagos", project_id="p-portal", phase="Doing", id="t-pagos",
         start_date="2026-12-07", due_date="2026-12-21", stage="s3"),
    dict(title="Login con SSO", project_id="p-portal", phase="Doing", id="t-sso",
         start_date="2026-12-14", due_date="2026-12-23", stage="s3"),
    dict(title="Manual de usuario", project_id="p-portal", phase="Backlog", id="t-manual",
         start_date="2027-01-04", due_date="2027-01-08", stage="s4"),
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
    _entry("e3", "roadblock", "s3", "2026-12-09", "El proveedor no entrega la API de pagos",
           owner="maria", nxt="2026-12-16"),
    _entry("e4", "roadblock", "s3", "2026-12-14", "Ambiente de QA caído", owner="luis",
           nxt="2026-12-18"),
    _entry("e4-f1", "followup", "s3", "2026-12-15",
           "Luis reinició el servidor; sigue intermitente", parent="e4"),
]


def write_fixture_plan() -> dict:
    shutil.rmtree(STORE, ignore_errors=True)
    built = pf.build(STORE, extra={"Desarrollo": ACME_TASKS})
    dev = built["paths"]["Desarrollo"]
    raw = json.loads(dev.read_text(encoding="utf-8"))
    acme = next(p for p in raw["projects"] if p["id"] == "p-portal")
    acme["entries"] = ACME_ENTRIES
    dev.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
    write_people()
    return built


# `pm`: R3a's view fixture, Hostil left out, Migración ERP added
ERP_ID = "p-erp"
ERP_MODULES = ["Contabilidad", "Inventarios", "Compras", "Ventas", "Nómina", "Facturación",
               "Tesorería", "Activos fijos"]
ERP_BLOCKS = ["Falta acceso al servidor de {m}", "Datos duplicados en el catálogo de {m}",
              "El proveedor no responde sobre {m}", "Permisos pendientes en {m}",
              "Error de mapeo de cuentas en {m}", "Usuario clave de vacaciones ({m})",
              "Ambiente de pruebas caído ({m})", "Falta validación del cliente en {m}"]
ERP_OWNERS = ["maria", "luis", "ana", "jorge", "sofia", "diego"]
ERP_STAGES = [("r1", "Análisis", "2026-02-02", "2026-02-27", "2026-03-04"),
              ("r2", "Configuración", "2026-03-02", "2026-04-24", "2026-05-06"),
              ("r3", "Migración de datos", "2026-04-27", "2026-06-19", "2026-07-03"),
              ("r4", "Pruebas", "2026-06-22", "2026-07-17", "2026-07-31"),
              ("r5", "Salida en vivo", "2026-07-20", "2026-07-31", "2026-08-14")]
ERP_TASKS = ["Levantamiento de procesos", "Catálogo de cuentas", "Configurar Compras",
             "Configurar Ventas", "Limpieza de datos maestros", "Carga de saldos iniciales",
             "Pruebas integrales", "Capacitación a usuarios", "Arranque en producción"]


def erp_project() -> tuple[dict, list[dict]]:
    """«Migración ERP»: completed, five done stages Feb–Aug 2026, 64 roadblocks (8 modules × 8
    causes) held by six owners, each followed up once and resolved; nine cards, all Done."""
    from datetime import date as _d
    stages = [{"id": sid, "name": n, "start": a, "end": b, "state": "done", "closed": c}
              for sid, n, a, b, c in ERP_STAGES]
    first, entries = _d(2026, 2, 4), []
    for k in range(64):
        m, cause = ERP_MODULES[k % 8], ERP_BLOCKS[(k // 8 + k) % 8]
        opened = first + timedelta(days=(k * 191) // 64)
        while opened.weekday() >= 5:
            opened += timedelta(days=1)
        stage = next((sid for sid, _n, a, b, _c in ERP_STAGES
                      if _d.fromisoformat(a) <= opened <= _d.fromisoformat(b)), "r5")
        rid = f"rb{k:02d}"
        entries.append(_entry(rid, "roadblock", stage, opened.isoformat(),
                              cause.format(m=m), owner=ERP_OWNERS[k % 6],
                              nxt=(opened + timedelta(days=2)).isoformat()))
        entries.append(_entry(f"{rid}-f", "followup", stage,
                              (opened + timedelta(days=2 + k % 3)).isoformat(),
                              "Seguimiento con el responsable", parent=rid,
                              nxt=(opened + timedelta(days=5 + k % 3)).isoformat()))
        entries.append(_entry(f"{rid}-r", "resolved", stage,
                              (opened + timedelta(days=4 + k % 7)).isoformat(),
                              "Resuelto", parent=rid))
    proj = {"name": "Migración ERP", "color": "teal", "status": "completed", "archived": False,
            "pinned": False, "start_date": "2026-02-02", "due_date": "2026-07-31",
            "id": ERP_ID, "stages": stages, "entries": entries}
    tasks = []
    for i, title in enumerate(ERP_TASKS):
        sid = ERP_STAGES[min(4, i * 5 // len(ERP_TASKS))][0]
        due = next(b for s, _n, _a, b, _c in ERP_STAGES if s == sid)
        tasks.append({"title": title, "project_id": ERP_ID, "phase": "Done",
                      "priority": "normal", "start_date": None, "due_date": due, "notes": "",
                      "urls": [], "images": [], "archived": False, "pinned": False,
                      "blocked": False, "depends_on": [], "phase_changed": None,
                      "milestone": False, "created": "2026-01-26T09:00:00", "id": f"erp{i}"})
    return proj, tasks


def pm_board_json() -> dict:
    bj = pvf.board_json()
    bj["projects"] = [p for p in bj["projects"] if p["id"] != "p-hostil"]
    bj["tasks"] = [t for t in bj["tasks"] if t.get("project_id") != "p-hostil"]
    proj, tasks = erp_project()
    bj["projects"].append(proj)
    bj["tasks"].extend(tasks)
    return bj


def write_fixture_pm():
    shutil.rmtree(STORE, ignore_errors=True)
    built = pvf.build(STORE, bj=pm_board_json())
    shutil.rmtree(STORE / "probe", ignore_errors=True)   # build's reader probes, not boards
    write_people()
    return built


FIXTURES = {"plan": write_fixture_plan, "pm": write_fixture_pm}

# --- the plan texts (P2's committed scenarios; R0b's `task` = typed + a task under the last) ----
TYPED = pf.scn("typed")
DEADLINE = pf.scn("deadline")
ONE_CELL = TYPED["text"] + "\n  - Aviso"


# --- the pilot ------------------------------------------------------------------
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for k in keys:
        await pilot.press(k)
        await settle(pilot, 2)


async def type_text(pilot, text: str, idle: float = pf.IDLE_S) -> None:
    """Key by key, as the owner types: `\\n` is enter, a space is space."""
    for ch in text:
        await pilot.press({"\n": "enter", " ": "space"}.get(ch, ch))
    await pilot.pause(idle)
    await settle(pilot, 3)


def open_app():
    """The app as `taskboard` starts it, on the registry under `Path.home()`."""
    from taskboard.__main__ import open_app as _open
    return _open(None)


def screen_name(app) -> str:
    return type(app.screen).__name__


async def start(pilot) -> None:
    """The boards home closes with esc; the board starts; the kanban; then the start's toast
    rows (6 s each) end before the scene's first key, so every frame's clock row is the one
    kitty shows when the kitty check reads it (the start notices stay listed in `y`)."""
    await settle(pilot)
    if screen_name(pilot.app) == "BoardsHome":
        await press(pilot, "escape")
    assert screen_name(pilot.app) != "BoardsHome"
    await press(pilot, "4")
    assert pilot.app.view_mode == "kanban", pilot.app.view_mode
    for _ in range(120):
        if "▌" not in clock_row(pilot.app):
            break
        await pilot.pause(0.25)
    assert "▌" not in clock_row(pilot.app), clock_row(pilot.app)


async def focus(pilot, name: str) -> None:
    """`F` until the view focuses `name` (the visible projects' order, then off)."""
    app = pilot.app
    for _ in range(12):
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


def clock_row(app) -> str:
    return rows(app)[app.size[1] - 3]


# --- the SVG for the PNG (batch 8's, unchanged) ------------------------------------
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
REPORTS: dict[str, pathlib.Path] = {}


async def shoot(name: str, fixture: str, size: tuple[int, int], steps) -> None:
    if ONLY and name not in ONLY:
        return
    FIXTURES[fixture]()
    Clock.now = datetime(2026, 12, 18, 9, 5, 0)
    app = open_app()
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await steps(app, pilot, size)
        await settle(pilot)
        text, svg = render(app, f"batch-09 · {name} · {size[0]}x{size[1]}")
    GLYPHS.update(text)
    if DUMP:
        print(f"===== {name} {size[0]}x{size[1]}\n{text}")
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".txt").write_text(text + "\n", encoding="utf-8")
    stem.with_suffix(".svg").write_text(grid_svg(svg), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 12)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))], check=True)
    CAPTURED.append(stem.name)
    print("captured", stem.name, flush=True)


# --- R0a: the palette and the `?` legend ---------------------------------------------
async def palette(pilot, query: str) -> None:
    await press(pilot, "ctrl+p")
    assert screen_name(pilot.app) == "CommandPalette", screen_name(pilot.app)
    await type_text(pilot, query, idle=0.6)
    await pilot.pause(0.4)
    await settle(pilot, 4)


def first_hit(app) -> str:
    from textual.widgets import OptionList
    ol = app.screen.query(OptionList).first()
    assert ol.option_count > 0, "the palette found nothing"
    p = ol.get_option_at_index(0).prompt
    return getattr(p, "plain", str(p))


async def palette_nuevo(app, pilot, size):
    """Kanban, `ctrl+p`, «nuevo proyecto» (Spanish words the row carries, never painted): the
    first hit is `Q  New project`."""
    await palette(pilot, "nuevo proyecto")
    assert first_hit(app).startswith("Q  New project"), first_hit(app)


async def palette_avisos(app, pilot, size):
    """Kanban, `ctrl+p`, «avisos»: the first hit is `y  Notices`."""
    await palette(pilot, "avisos")
    assert first_hit(app).startswith("y  Notices"), first_hit(app)


async def palette_postmortem(app, pilot, size):
    """Kanban, `ctrl+p`, «postmortem»: the first hit is `r  Postmortem`, its help naming where
    it works."""
    await palette(pilot, "postmortem")
    assert first_hit(app).startswith("r  Postmortem"), first_hit(app)


async def palette_refusal(app, pilot, size):
    """The agenda (`2`), `ctrl+p`, «postmortem», enter: the row is refused with one notice on
    the clock row, and nothing opens."""
    await press(pilot, "2")
    assert app.view_mode == "agenda", app.view_mode
    await palette(pilot, "postmortem")
    await press(pilot, "enter")
    await settle(pilot, 4)
    assert screen_name(app) == "TaskboardScreen" or len(app.screen_stack) == 1, screen_name(app)
    row = clock_row(app)
    want = "Postmortem works in Gantt, Kanban or the P list"
    assert want[:min(len(want), size[0] - 20)] in row or want[:40] in row, row


async def help_legend(app, pilot, size):
    """`?` on the kanban: the Global line opens with `^p Palette` and lists `r Postmortem`,
    `Q New project` and `y Notices`; at 80x24 the help's columns are stacked."""
    await press(pilot, "question_mark")
    text = "\n".join(rows(app))
    for key, label in (("^p", "Palette"), ("r", "Postmortem"), ("Q", "New project"),
                       ("y", "Notices")):
        assert re.search(rf"(?<!\S){re.escape(key)}\s+{label}", text), (key, label)


# --- R0b: the 80x24 fixes, working days ---------------------------------------------------
def plan_row(app, label: str) -> str:
    hits = [r for r in rows(app) if r.startswith(" " + label)]
    assert hits, (label, "\n".join(rows(app)))
    return hits[0]


async def plan_one_cell(app, pilot, size):
    """P2's typed plan and a task under its last stage (R0b's `task` case): at 80x24 the 2-day
    `Lanzamiento 2` falls in one cell and is drawn `┣┫` (batch 8: a lone `┫`), its task
    `╶╴` (a lone `╴`)."""
    await open_plan(pilot)
    await type_text(pilot, ONE_CELL)
    if size[0] == 80:
        assert "┣┫" in plan_row(app, "Lanzamiento 2"), plan_row(app, "Lanzamiento 2")
        assert "╶╴" in plan_row(app, "  - Aviso"), plan_row(app, "  - Aviso")


async def plan_deadline_chip(app, pilot, size):
    """`by mar 26` (P2's `deadline` scenario): the deadline row's chip reads `deadline` whole
    (batch 8 at 80x24: `deadli…`)."""
    await open_plan(pilot)
    await type_text(pilot, DEADLINE["text"])
    r = plan_row(app, "by mar 26")
    assert "deadline" in r and "deadli…" not in r, r


async def tray_wd(app, pilot, size):
    """`y` on the kanban: WITHOUT FOLLOW-UP counts the silent roadblock in working days
    (`<N>wd silent`, R-OWN-9-2)."""
    await press(pilot, "y")
    text = "\n".join(rows(app))
    assert re.search(r"\dwd silent", text), text


async def stage_gantt_wd(app, pilot, size):
    """The gantt (`3`), `F` to Portal Acme: the stage gantt; its silent roadblock counts
    `NO FOLLOW-UP · <N>wd` (the OPEN ROADBLOCKS row; the LOG lane's chip from 120 columns)."""
    await press(pilot, "3")
    await focus(pilot, "Portal Acme")
    await settle(pilot, 3)
    text = "\n".join(rows(app))
    assert re.search(r"\dwd", text), text


# --- R1: the history refuses a write ---------------------------------------------------------
def fill_history() -> pathlib.Path:
    """Desarrollo's `history.jsonl` at the 32 MiB cap (a sparse file: no disk spent)."""
    from taskboard import history
    path = history.history_path(STORE / "boards" / "desarrollo" / "board.json")
    assert path.parent.is_dir(), path
    with open(path, "wb") as f:
        f.truncate(history.CAP_BYTES)
    return path


async def history_full(app, pilot, size):
    """Desarrollo's log at its 32 MiB cap; `F` to Portal Acme, `]` moves its selected card one
    phase on: the board is saved, the log refuses the line, and the next repaint says so once
    (`Transition log`, the cap's own text)."""
    await focus(pilot, "Portal Acme")
    assert app.selected_task_id is not None
    before = app.board.task_by_id(app.selected_task_id).phase
    Clock.advance(4)
    await press(pilot, "]")
    await settle(pilot, 4)
    assert app.board.task_by_id(app.selected_task_id).phase != before
    row = clock_row(app)
    assert "Transition log" in row and "history.jsonl is full" in row, row


async def history_full_tray(app, pilot, size):
    """…then `y`: the tray lists the notice under THIS SESSION, newest first (cut to the
    panel's width, as every notice row is)."""
    await history_full(app, pilot, size)
    await pilot.pause(7)                                # the toast row ends (6 s)
    await press(pilot, "y")
    on_screen(app, "! Transition log  history.jsonl is full")


# --- R3a: the postmortem view -------------------------------------------------------------
def sz(size) -> str:
    return f"{size[0]}x{size[1]}"


def pm_rows(app, size) -> dict:
    """The painted head, legend, ruler and body window, as `examples.json` `frames` hold them."""
    r = rows(app)
    bw = size[0] - pvf.C["scrollbar"]
    n = max(0, size[1] - pvf.PINNED - pvf.BOTTOM)
    pad = lambda s, w: (s + " " * w)[:w]               # noqa: E731
    return {"head": pad(r[0], size[0]), "legend": pad(r[1], size[0]),
            "ruler": [pad(r[2], size[0]), pad(r[3], size[0])],
            "window": [pad(x, size[0])[:bw] for x in r[pvf.PINNED:pvf.PINNED + n]]}


def check_frame(app, pid: str, size, offset: int = 0) -> None:
    """The painted rows equal R3a's committed frame of `pid` at this size (`frames`)."""
    fr = pvf.frame(pid, sz(size))
    got = pm_rows(app, size)
    assert got["head"].rstrip() == fr["head"].rstrip(), (got["head"], fr["head"])
    assert got["legend"].rstrip() == fr["legend"].rstrip(), (got["legend"], fr["legend"])
    assert [x.rstrip() for x in got["ruler"]] == [x.rstrip() for x in fr["ruler"]]
    want = [x.rstrip() for x in pvf.want_window(fr["body"], offset, sz(size))]
    assert [x.rstrip() for x in got["window"]] == want, "\n".join(
        f"{a!r}\n{b!r}" for a, b in zip(got["window"], want) if a.rstrip() != b)


async def open_pm(pilot, name: str) -> None:
    """`F` to `name` on the kanban, `r`: its postmortem on top."""
    await focus(pilot, name)
    await press(pilot, "r")
    await settle(pilot, 3)
    assert screen_name(pilot.app) == "PostmortemView", screen_name(pilot.app)


def pm_offset(app) -> int:
    return app.screen.query_one("#pm-scroll").scroll_offset.y


async def pm_top(app, pilot, size):
    """`F` to Portal Acme (completed), `r`: the head (`completed Fri Dec 11`, plan → actual),
    PLAN VS ACTUAL per stage, and as many sections as the window holds (all seven at
    196x62) — R3a's committed frame, row for row."""
    await open_pm(pilot, "Portal Acme")
    check_frame(app, "p-acme", size)


async def _pm_section(app, pilot, size, k: int, title: str):
    await open_pm(pilot, "Portal Acme")
    for _ in range(k):
        await press(pilot, "tab")
    await settle(pilot, 3)
    off = pm_offset(app)
    check_frame(app, "p-acme", size, off)
    body = pm_rows(app, size)["window"]
    assert any(r.startswith("── " + title) for r in body), (title, body)


async def pm_roadblocks(app, pilot, size):
    """…`⇥` once: ROADBLOCKS at the top of the body (each roadblock's open days, `▲ • ┄ ✓`,
    its owner and its silent working days), then BY OWNER."""
    await _pm_section(app, pilot, size, 1, "ROADBLOCKS")


async def pm_slips(app, pilot, size):
    """…`⇥` five times: DATE SLIPS (each moved date's walk `◇╌◆`, the project's due 2×)."""
    await _pm_section(app, pilot, size, 5, "DATE SLIPS")


async def pm_lead(app, pilot, size):
    """…`⇥` six times: PHASE LEAD TIMES (median `━`, p90 `╌┤`, lead time Doing → Done) and
    the foot naming the sources."""
    await _pm_section(app, pilot, size, 6, "PHASE LEAD TIMES")


async def pm_open(app, pilot, size):
    """`F` to Sitio Initech (on track), `r`: the head says `OPEN — numbers to Fri Dec 18` (at 80
    columns the head keeps `34 of 29 wd` only); the active stage runs to today — R3a's
    committed frame."""
    await open_pm(pilot, "Sitio Initech")
    if size[0] >= 194:
        on_screen(app, "OPEN — numbers to Fri Dec 18")
    check_frame(app, "p-initech", size)


async def pm_row_cap(app, pilot, size):
    """`F` to Migración ERP (64 roadblocks), `r`, `⇥` to ROADBLOCKS, `j` down to its end: the
    first 50 rows, then `… 14 more roadblocks — H writes them all`."""
    await open_pm(pilot, "Migración ERP")
    await press(pilot, "tab")
    more = "… 14 more roadblocks — H writes them all"
    for _ in range(60):
        if any(more in r for r in pm_rows(app, size)["window"]):
            break
        await press(pilot, "j")
    window = pm_rows(app, size)["window"]
    assert any(more[:size[0] - 6] in r for r in window), window
    # the cap counted: 50 roadblock rows painted above the "more" line
    body = app.screen.anchors
    assert body.get("owners", 0) - body.get("roadblocks", 0) == 1 + 50 + 1 + 1, body


async def pm_keys(app, pilot, size):
    """…`?` on the postmortem: POSTMORTEM KEYS, generated from the view's own bindings."""
    await open_pm(pilot, "Portal Acme")
    await press(pilot, "question_mark")
    assert screen_name(app) == "PostmortemKeys", screen_name(app)
    on_screen(app, "POSTMORTEM KEYS", "writes this project's report")


# --- R3b: H writes the reports ------------------------------------------------------------
def reports_folder() -> pathlib.Path:
    return STORE / "boards" / "desarrollo" / "reports"


REPORT_NAMES = {"project": "workspace-desarrollo-portal-acme-2026-12-18.html",
                "all": "workspace-2026-12-18.html"}


def keep_report(kind: str) -> None:
    src = reports_folder() / REPORT_NAMES[kind]
    assert src.is_file(), (src, list(reports_folder().glob("*")))
    REPORTS[kind] = src.read_bytes()


async def pm_report(app, pilot, size):
    """…`H` on Portal Acme's postmortem: the project's workspace report is written to the
    board's `reports/` folder (a temp folder here); the toast names it. `o` is never pressed."""
    await open_pm(pilot, "Portal Acme")
    await press(pilot, "H")
    await settle(pilot, 4)
    on_screen(app, "Report written: " + REPORT_NAMES["project"][:20])
    keep_report("project")


async def report_all(app, pilot, size):
    """The kanban, `H`: the export window (scope `all boards (2)`), `b`: the workspace report
    of every board — its postmortem part is the «Closed projects» table."""
    await press(pilot, "H")
    assert screen_name(app) == "ReportExport", screen_name(app)
    await press(pilot, "b")
    await settle(pilot, 4)
    on_screen(app, "Report written: " + REPORT_NAMES["all"][:20])
    keep_report("all")


SCENES = [
    # (name, fixture, sizes, steps)
    ("palette-nuevo-proyecto", "pm", None, palette_nuevo),
    ("palette-avisos", "pm", None, palette_avisos),
    ("palette-postmortem", "pm", None, palette_postmortem),
    ("palette-refusal", "pm", None, palette_refusal),
    ("help-legend", "pm", None, help_legend),
    ("plan-one-cell", "plan", None, plan_one_cell),
    ("plan-deadline-chip", "plan", None, plan_deadline_chip),
    ("tray-wd-silent", "plan", None, tray_wd),
    ("stage-gantt-wd", "plan", None, stage_gantt_wd),
    ("history-full", "plan", None, history_full),
    ("history-full-tray", "plan", None, history_full_tray),
    ("pm-top", "pm", None, pm_top),
    ("pm-roadblocks", "pm", "scrolls", pm_roadblocks),
    ("pm-slips", "pm", "scrolls", pm_slips),
    ("pm-lead-times", "pm", "scrolls", pm_lead),
    ("pm-open", "pm", None, pm_open),
    ("pm-row-cap", "pm", None, pm_row_cap),
    ("pm-keys", "pm", None, pm_keys),
    ("h-project-toast", "pm", None, pm_report),
    ("h-all-toast", "pm", None, report_all),
]
SIZES = [(196, 62), (194, 29), (80, 24)]
# at 196x62 Portal Acme's whole body (54 rows) fits the window (55): `⇥` scrolls nothing there,
# so the section scenes are shot where the body scrolls; `pm-top-196x62` shows every section
SCROLLS = [(194, 29), (80, 24)]


def setup_for(name: str):
    """The fixture hook a scene needs before the app starts."""
    return fill_history if name.startswith("history-full") else None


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


# --- the H pages in a headless Firefox (no network) ---------------------------------------
def firefox_shot(page: pathlib.Path, png: pathlib.Path, width: int, height: int,
                 fragment: str = "") -> None:
    """Headless Firefox in a fresh user + network namespace (`unshare -rn`: no network at all)
    with a fresh throwaway profile and HOME (the R3 round's `html_section.shoot`)."""
    prof = tempfile.mkdtemp(prefix="cap9-ff-")
    (pathlib.Path(prof) / "user.js").write_text(
        'user_pref("browser.shell.checkDefaultBrowser", false);\n'
        'user_pref("datareporting.policy.dataSubmissionEnabled", false);\n'
        'user_pref("toolkit.telemetry.enabled", false);\n'
        'user_pref("app.update.enabled", false);\n'
        'user_pref("network.proxy.type", 1);\n'
        'user_pref("network.proxy.http", "127.0.0.1");\n'
        'user_pref("network.proxy.http_port", 9);\n'
        'user_pref("ui.systemUsesDarkTheme", 1);\n'
        'user_pref("layout.css.prefers-color-scheme.content-override", 0);\n', encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
    env["HOME"] = prof
    env["MOZ_HEADLESS"] = "1"
    try:
        subprocess.run(["unshare", "-rn", "firefox", "--headless", "--no-remote", "--profile",
                        prof, "--window-size", f"{width},{height}", "--screenshot", str(png),
                        page.resolve().as_uri() + fragment],
                       env=env, check=True, timeout=180, capture_output=True)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    assert png.is_file(), png


def trim_bottom(png: pathlib.Path, margin: int = 32) -> tuple[int, int]:
    """Cut the page background below the last painted row (the shot is taller than the page):
    nothing above it is touched. Returns the new (width, height)."""
    from PIL import Image, ImageChops
    im = Image.open(png).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((im.width - 1, im.height - 1)))
    box = ImageChops.difference(im, bg).getbbox()
    assert box is not None, f"{png} is blank"
    bottom = min(im.height, box[3] + margin)
    assert bottom < im.height, f"{png}: the page is taller than the shot ({im.height} px)"
    im.crop((0, 0, im.width, bottom)).save(png)
    return im.width, bottom


def report_shots() -> list[str]:
    """The two H pages the scenes wrote (`h-project-toast`, `h-all-toast`), copied beside the
    captures as they were written and shot twice each in a 1400 px wide headless Firefox: the
    page as it opens, and the page's own sections filter (`#v=1&sec=postmortem`, its
    `postmortem` chip alone) showing only the postmortem part."""
    html_dir = OUT / "html"
    html_dir.mkdir(parents=True, exist_ok=True)
    work = pathlib.Path(tempfile.mkdtemp(prefix="cap9-pages-"))
    out = []
    try:
        for kind, data in sorted(REPORTS.items()):
            page = work / REPORT_NAMES[kind]
            page.write_bytes(data)
            (html_dir / REPORT_NAMES[kind]).write_bytes(data)
            part = "postmortem" if kind == "project" else "closed"
            for tag, frag, tall in (("page", "", 9000), (part, "#v=1&sec=postmortem", 5000)):
                png = OUT / f"h-{kind}-{tag}.png"
                firefox_shot(page, png, 1400, tall, frag)
                w, h = trim_bottom(png)
                out.append(png.name)
                print("shot", png.name, f"{w}x{h}", flush=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return out


async def main() -> None:
    freeze()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fixture, which, fn in SCENES:
        hook = setup_for(name)
        for size in (SCROLLS if which == "scrolls" else SIZES):
            if hook is None:
                await shoot(name, fixture, size, fn)
                continue
            orig = FIXTURES[fixture]
            FIXTURES[fixture] = lambda o=orig, h=hook: (o(), h())
            try:
                await shoot(name, fixture, size, fn)
            finally:
                FIXTURES[fixture] = orig
    shots = report_shots() if REPORTS else []
    cov = glyph_coverage(GLYPHS)
    lacking = [c for c in cov if c[3] != "DejaVu Sans Mono" or c[4] != "DejaVu Sans Mono"]
    if not ONLY:
        (OUT / "glyphs.txt").write_text(
            "char\tcode\tcells\tregular\tbold\n"
            + "\n".join("\t".join(map(str, c)) for c in cov) + "\n", encoding="utf-8")
    print(f"{len(CAPTURED)} captures, {len(shots)} report shots; {len(cov)} non-ASCII glyphs; "
          "lacking in DejaVu Sans Mono:", [c[:2] for c in lacking] or "none")


def run_app() -> None:
    """The app in this terminal, as `python -m taskboard` runs it with no argument
    (`__main__.main` → `open_app(None).run()`), its day pinned to Fri Dec 18 (the wall clock's
    time of day kept) and the clipboard stubbed: the kitty check's comparison needs the
    captures' day."""
    freeze(live=True)
    from taskboard.__main__ import open_app as _open
    _open(None).run()


if __name__ == "__main__":
    if WRITE_HOME:
        freeze()
        FIXTURES[WRITE_FIXTURE]()
        print("fixture", WRITE_FIXTURE, "written under", STORE)
    elif RUN_APP:
        run_app()
    else:
        asyncio.run(main())
