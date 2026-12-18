"""Shared seams for incG3's tests (batch 2026-12-17-batch-03 · US-5703): the gantt with
stages and the log band, variant A.

Every EXPECTED value is read from `incG3/examples/examples.json` (`EX`, through `ex`),
or computed from it; none is retyped and no width, column or cut is counted by hand.

The fixture INPUT is the three-board fixture the examples were computed from
(`prototypes/stages/common.py`: Desarrollo / Comercial / Operación with Portal Acme,
App móvil, Campaña Q4 and Soporte Acme, their stages, tasks, entries and the seven people
with their emails), written here in the PRODUCT's stored shape: a project's stages under
its `stages` key (incG1, I-G1-1 + R-E1-3, the stored `state`/`closed`), a task's stage in
its `stage` field (R-E3-2), and the entries flat under the project's `entries` key
(incG2, I-G2-1: a roadblock, its `followup` and `resolved` children by `parent`). The
prototype file is a throwaway that is not in the repository, so its inputs are mirrored
here, not imported.

Boards are real files under the test's `tmp_path` (the suite's conftest fakes
`Path.home`), the registry and `people.json` beside them; the app is the real
`TaskboardApp` with that registry. No real clipboard is ever read or written
(`no_clipboard`, autouse wherever imported); today is frozen to Thursday 2026-12-17
(`frozen`, autouse wherever imported).

The new product seams (`TaskboardApp.stage_sel`, `TaskboardApp._stage_rows`,
`views.render_view(..., stage_sel=, stage_rows=)`, `views._stage_scope`, `views.stage_gantt`,
`TaskboardApp.action_stage_move`, the `<`/`>` seat rows) are reached lazily inside the test
bodies, so every file collects on the base tree and each node fails RED on its own.
"""
from __future__ import annotations

import copy
import importlib
import json
from datetime import date
from pathlib import Path

import pytest
from rich.style import Style
from rich.text import Text

_REPO = Path(__file__).resolve().parents[1]
INC = _REPO / ".dev-flow" / "2026-12-17-batch-03" / "incG3"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])
HEXES = EX["hex"]
SIZES = {name: (v["width"], v["screen_height"]) for name, v in EX["sizes"].items()}
FRAME_H = {name: v["height"] for name, v in EX["sizes"].items()}
SIZE_OF_W = {v["width"]: name for name, v in EX["sizes"].items()}
SCOPES = ("project", "board", "lens_acme", "all", "retro")


def ex(*path):
    """One committed expected value, by its path in `examples.json`."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def need(module: str, name: str):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def cols(width: int) -> tuple[int, int, int]:
    """(label, chip, field) widths at `width`, from `examples.json` `columns`."""
    c = EX["columns"][str(width)]
    return c["label_w"], c["chip_w"], c["field_w"]


# --------------------------------------------------------------------------- #
# frozen today, recorded clipboard
# --------------------------------------------------------------------------- #
class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


def _caches():
    models = importlib.import_module("taskboard.models")
    return [getattr(models, n) for n in ("_country_calendar", "_board_holidays")
            if hasattr(getattr(models, n, None), "cache_clear")]


@pytest.fixture(autouse=True)
def frozen(monkeypatch):
    """`date.today()` is the examples' Thursday in every module that reads it."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
                 "taskboard.dates", "taskboard.strip", "taskboard.entries", "taskboard.lens"):
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", _Today)
    for cache in _caches():
        cache.cache_clear()
    yield TODAY
    for cache in _caches():
        cache.cache_clear()


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """Rule 4: the operator's clipboard is never touched. Every seam records its calls."""
    calls: list = []

    def _rec(name, result):
        def fn(*args, **kwargs):
            calls.append((name, args))
            return result
        return fn

    for modname in ("taskboard.models", "taskboard.app", "taskboard.modals"):
        mod = importlib.import_module(modname)
        for name, result in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                             ("grab_clipboard_image", None)):
            if hasattr(mod, name):
                monkeypatch.setattr(mod, name, _rec(name, result))
    return calls


# --------------------------------------------------------------------------- #
# the fixture INPUT (mirrors prototypes/stages/common.py, in the product's shape)
# --------------------------------------------------------------------------- #
BOARDS = [("dev", "Desarrollo", "sky"), ("com", "Comercial", "lime"),
          ("ops", "Operación", "violet")]

# handle, name, role, note, email
PEOPLE = [
    ("maria", "María Torres", "Líder de desarrollo", "", "maria.torres@estudio.mx"),
    ("ana", "Ana Ruiz", "Diseño", "", "ana.ruiz@estudio.mx"),
    ("luis", "Luis Pérez", "Infraestructura", "", "luis.perez@estudio.mx"),
    ("carla", "Carla Núñez", "Marketing", "", "carla.nunez@estudio.mx"),
    ("jlopez", "Jorge López", "Proveedor · PagosYa", "Cuenta de la API de pagos",
     "jlopez@pagosya.mx"),
    ("laura", "Laura Méndez", "Product owner · Acme", "Aprueba entregables de Acme",
     "laura.mendez@acme.com"),
    ("rgomez", "Raúl Gómez", "Imprenta Gómez", "", "ventas@imprentagomez.mx"),
]
PHASES = ["Backlog", "Next", "Doing", "Review", "Done"]


def D(md: str) -> str:
    """`MM-DD` of the fixture → ISO; January belongs to 2027, every other month to 2026."""
    m, d = md.split("-")
    return f"{2027 if m == '01' else 2026}-{m}-{d}"


def T(tid, title, stage, phase, s, e, prio="normal", blocked=False, milestone=False,
      people=()):
    return dict(id=tid, title=title, stage=stage, phase=phase, s=s, e=e, prio=prio,
                blocked=blocked, milestone=milestone, people=list(people))


def entry(eid, kind, stage, at, text, *, owner=None, nxt=None, people=(), parent=None,
          task_id=None) -> dict:
    """One stored entry with incG2's ten keys (I-G2-1)."""
    return {"id": eid, "stage": stage, "kind": kind, "at": at, "text": text, "owner": owner,
            "next": nxt, "stakeholders": list(people), "parent": parent, "task_id": task_id}


def B(eid, stage, day, text, owner, follow=(), nxt=None, resolved=None, people=()):
    """A roadblock and its children: `followup`s and the `resolved` entry by `parent`."""
    out = [entry(eid, "roadblock", stage, D(day), text, owner=owner,
                 nxt=D(nxt) if nxt else None, people=people)]
    for i, (fd, ft) in enumerate(follow, start=1):
        out.append(entry(f"{eid}-f{i}", "followup", stage, D(fd), ft, parent=eid))
    if resolved:
        out.append(entry(f"{eid}-r", "resolved", stage, D(resolved[0]), resolved[1],
                         parent=eid))
    return out


def N(eid, stage, day, text, people=()):
    return [entry(eid, "note", stage, D(day), text, people=people)]


def K(eid, stage, day, text, task, people=()):
    return [entry(eid, "task", stage, D(day), text, people=people, task_id=task)]


def _flat(*groups) -> list[dict]:
    """The entries in the order the strip appends them: by date, stable."""
    rows = [e for g in groups for e in g]
    return sorted(rows, key=lambda e: e["at"])


# (id, name, start, end, stored state[, closed])
PROJECTS = {
    "dev": [
        dict(id="p-portal", name="Portal Acme", color="blue", tags=["acme"],
             start=D("11-16"), due=D("01-15"),
             stages=[("s1", "Descubrimiento", "11-16", "11-27", "done"),
                     ("s2", "Diseño", "11-30", "12-11", "done"),
                     ("s3", "Integración", "12-07", "12-23", "active"),
                     ("s4", "Lanzamiento", "12-28", "01-15", "planned")],
             tasks=[T("t-entrev", "Entrevistas con usuarios", "s1", "Done", "11-16", "11-20"),
                    T("t-procesos", "Mapa de procesos", "s1", "Done", "11-20", "11-27"),
                    T("t-mockups", "Mockups", "s2", "Done", "11-30", "12-07"),
                    T("t-revision", "Revisión con Acme", "s2", "Done", "12-08", "12-11",
                      people=["laura"]),
                    T("t-pagos", "Pasarela de pagos", "s3", "Doing", "12-07", "12-21", "high",
                      blocked=True, people=["jlopez"]),
                    T("t-sso", "Login con SSO", "s3", "Doing", "12-16", "12-22",
                      people=["laura"]),
                    T("t-carga", "Pruebas de carga", "s3", "Next", "12-18", "12-23"),
                    T("t-manual", "Manual de usuario", "s4", "Backlog", "12-28", "01-06"),
                    T("t-capac", "Capacitación a Acme", "s4", "Backlog", "01-04", "01-08",
                      people=["laura"]),
                    T("t-golive", "Go-live", "s4", "Backlog", "01-15", "01-15",
                      milestone=True)],
             entries=_flat(
                 N("e1", "s1", "11-16", "Kickoff con Acme; alcance firmado", ["laura"]),
                 N("e2", "s1", "11-24", "Acme pide incluir facturación en la fase 2",
                   ["laura"]),
                 B("e3", "s2", "12-02", "Acme no aprueba los mockups", "ana",
                   follow=[("12-04", "Llamada con Laura: cambios menores al menú")],
                   nxt="12-07", resolved=("12-08", "Aprobados con cambios"),
                   people=["laura"]),
                 B("e4", "s3", "12-09", "El proveedor no entrega la API de pagos", "maria",
                   follow=[("12-10", "María escribió al proveedor; promete el viernes"),
                           ("12-14", "Sin respuesta; escalado a Jorge López")],
                   nxt="12-15", people=["jlopez"]),
                 N("e5", "s2", "12-11", "Diseño entregado a desarrollo"),
                 B("e6", "s3", "12-15", "Ambiente de QA caído", "luis",
                   follow=[("12-16", "Luis reinstala el servidor de QA")], nxt="12-18"),
                 K("e7", "s3", "12-16", "Acme pide SSO: se agrega la tarea", "t-sso",
                   ["laura"]))),
        dict(id="p-app", name="App móvil", color="pink", tags=["movil"],
             start=D("12-01"), due=D("01-22"),
             stages=[("m1", "MVP", "12-01", "12-22", "active"),
                     ("m2", "Publicación", "01-04", "01-22", "planned")],
             tasks=[T("t-inicio", "Pantalla de inicio", "m1", "Done", "12-01", "12-09"),
                    T("t-push", "Notificaciones push", "m1", "Doing", "12-10", "12-22"),
                    T("t-tiendas", "Publicar en tiendas", "m2", "Backlog", "01-04", "01-15"),
                    T("t-beta", "Beta con 20 usuarios", "m2", "Backlog", "01-11", "01-22")],
             entries=_flat(
                 N("m-e1", "m1", "12-03", "Se eligió Flutter para las dos tiendas"),
                 B("m-e2", "m1", "12-04", "Cuenta de Apple sin aprobar", "ana",
                   follow=[("12-07", "Ticket abierto con Apple")], nxt="12-09",
                   resolved=("12-10", "Apple aprobó la cuenta")),
                 N("m-e3", "m1", "12-15", "Push probado en Android"))),
    ],
    "com": [
        dict(id="c-q4", name="Campaña Q4", color="lime", tags=["marketing"],
             start=D("10-05"), due=D("11-27"),
             stages=[("q1", "Estrategia", "10-05", "10-16", "done"),
                     ("q2", "Producción", "10-19", "11-06", "done", "11-10"),
                     ("q3", "Lanzamiento", "11-09", "11-27", "done")],
             tasks=[T("t-brief", "Brief creativo", "q1", "Done", "10-05", "10-09"),
                    T("t-medios", "Plan de medios", "q1", "Done", "10-09", "10-16"),
                    T("t-video", "Video de campaña", "q2", "Done", "10-19", "11-02"),
                    T("t-impresos", "Impresos", "q2", "Done", "10-22", "11-10",
                      people=["rgomez"]),
                    T("t-landing", "Landing de campaña", "q2", "Done", "10-26", "11-06"),
                    T("t-pauta", "Pauta digital", "q3", "Done", "11-09", "11-25"),
                    T("t-reporte", "Reporte final", "q3", "Done", "11-23", "11-27")],
             entries=_flat(
                 N("q-e1", "q1", "10-05", "Kickoff; presupuesto aprobado"),
                 B("q-e2", "q2", "10-22", "El estudio de video cambia de director", "carla",
                   follow=[("10-26", "Nuevo director confirmado")], nxt="10-26",
                   resolved=("10-27", "Rodaje reprogramado sin costo")),
                 B("q-e3", "q2", "10-28", "La imprenta se retrasa 5 días", "carla",
                   follow=[("10-30", "La imprenta confirma el 3 de noviembre")],
                   nxt="11-03", resolved=("11-04", "Llegaron los impresos"),
                   people=["rgomez"]),
                 N("q-e4", "q2", "11-10", "Producción cerró 4 días tarde por la imprenta"),
                 B("q-e5", "q3", "11-12", "Meta rechaza 2 anuncios", "carla",
                   nxt="11-13", resolved=("11-13", "Anuncios corregidos y aprobados")),
                 N("q-e6", "q3", "11-27",
                   "Lección: pedir prueba de color a la imprenta antes de aprobar"),
                 N("q-e7", "q3", "11-27", "Cierre: 18 % sobre la meta de leads"))),
    ],
    "ops": [
        dict(id="o-acme", name="Soporte Acme", color="violet", tags=["acme"],
             start=D("12-01"), due=D("01-29"),
             stages=[("o1", "Arranque", "12-01", "12-11", "done"),
                     ("o2", "Mesa de ayuda", "12-14", "01-29", "active")],
             tasks=[T("t-alta", "Alta de usuarios Acme", "o1", "Done", "12-01", "12-08"),
                    T("t-mesa", "Mesa de ayuda Acme", "o2", "Doing", "12-14", "01-29"),
                    T("t-msop", "Manual de soporte", "o2", "Next", "12-21", "01-08")],
             entries=_flat(
                 N("o-e1", "o1", "12-01", "Contrato de soporte firmado", ["laura"]),
                 B("o-e2", "o2", "12-11", "Falta acceso VPN a la red de Acme", "luis",
                   nxt="12-14", people=["laura"]),
                 N("o-e3", "o2", "12-16", "12 tickets la primera semana"))),
    ],
}


def fixture_projects() -> dict:
    """A fresh deep copy of the input, for a test to mutate before `build`."""
    return copy.deepcopy(PROJECTS)


def _settings() -> dict:
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True, "calendar": {"weekend": [5, 6], "countries": []}}


def stage_record(s: tuple) -> dict:
    sid, name, start, end, state = s[:5]
    return {"id": sid, "name": name, "start": D(start) if start else None,
            "end": D(end) if end else None, "state": state,
            "closed": D(s[5]) if len(s) > 5 else None}


def board_raw(projects: list[dict]) -> dict:
    raw = {"phases": list(PHASES), "projects": [], "tasks": [], "settings": _settings()}
    for p in projects:
        rec = {"id": p["id"], "name": p["name"], "color": p["color"], "tags": p["tags"],
               "start_date": p["start"], "due_date": p["due"]}
        if p.get("archived"):
            rec["archived"] = True
        if p["stages"]:
            rec["stages"] = [s if isinstance(s, dict) else stage_record(s)
                             for s in p["stages"]]
        if p["entries"]:
            rec["entries"] = copy.deepcopy(p["entries"])
        raw["projects"].append(rec)
        for t in p["tasks"]:
            trec = {"id": t["id"], "title": t["title"], "project_id": p["id"],
                    "phase": t["phase"], "priority": t["prio"],
                    "start_date": D(t["s"]) if t["s"] else None,
                    "due_date": D(t["e"]) if t["e"] else None,
                    "blocked": t["blocked"], "milestone": t["milestone"]}
            if t["stage"] is not None:
                trec["stage"] = t["stage"]
            if t["people"]:
                trec["people"] = t["people"]
            raw["tasks"].append(trec)
    return raw


def write_people(folder: Path, people=None) -> Path:
    path = Path(folder) / "people.json"
    rows = []
    for h, n, r, no, e in (PEOPLE if people is None else people):
        rec = {"id": h, "name": n, "role": r, "note": no}
        if e:
            rec["email"] = e
        rows.append(rec)
    path.write_text(json.dumps({"version": 1, "people": rows}, indent=2, ensure_ascii=False),
                    encoding="utf-8")
    return path


def build(root: Path, projects: dict | None = None, *, open_id: str = "dev",
          boards=None, people=None) -> dict:
    """The three boards, their registry and the people directory under `root`."""
    from taskboard.boards import Registry
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    projects = PROJECTS if projects is None else projects
    boards = BOARDS if boards is None else boards
    paths = {}
    for bid, _name, _colour in boards:
        path = root / bid / "board.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(board_raw(projects.get(bid, [])), indent=2,
                                   ensure_ascii=False), encoding="utf-8")
        paths[bid] = path
    reg = root / "boards.json"
    reg.write_text(json.dumps({"version": 1, "last": open_id, "boards": [
        {"id": bid, "name": name, "color": colour, "path": str(paths[bid]),
         "last_opened": "2026-12-17T09:00", "archived": False}
        for bid, name, colour in boards]}, indent=2, ensure_ascii=False), encoding="utf-8")
    write_people(root, people)
    registry = Registry.load(reg, paths[open_id])
    return {"paths": paths, "registry": registry, "reg": reg, "root": root}


def make_app(built: dict, open_id: str = "dev"):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(built["paths"][open_id]), registry=built["registry"],
                        team_sync_interval=1e9)


def no_stage_projects() -> dict:
    """The same boards with every stage, task stage and entry removed."""
    out = fixture_projects()
    for plist in out.values():
        for p in plist:
            p["stages"] = []
            p["entries"] = []
            for t in p["tasks"]:
                t["stage"] = None
    return out


# --------------------------------------------------------------------------- #
# the pilot
# --------------------------------------------------------------------------- #
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for key in keys:
        await pilot.press(key)
        await settle(pilot, 2)


async def boot(pilot) -> None:
    """Leave the boards home if it opened and clear any start-up toast."""
    await settle(pilot)
    if type(pilot.app.screen).__name__ == "BoardsHome":
        await pilot.press("escape")
        await settle(pilot)
    pilot.app.clear_notifications()


async def to_gantt(pilot) -> None:
    await boot(pilot)
    await press(pilot, "3")


async def pick_tag(pilot, tag: str | None) -> None:
    """`#`, then walk the picker's own cursor to `tag` (None = `* every board`), `↵`."""
    app = pilot.app
    await press(pilot, "number_sign")
    scr = app.screen
    rows = getattr(scr, "rows", None)
    if rows is None:
        return
    target = next((i for i, r in enumerate(rows) if r.tag == tag), None)
    if target is None:
        await press(pilot, "escape")
        return
    step = "down" if target > scr.cursor else "up"
    for _ in range(abs(target - scr.cursor)):
        await press(pilot, step)
    await press(pilot, "enter")


def _ends(pid, want: str) -> bool:
    return isinstance(pid, str) and (pid == want or pid.endswith(":" + want))


async def focus(pilot, pid: str, tries: int = 6) -> None:
    """`F` until the focused project is `pid` (a lens id `<board>:<id>` matches too)."""
    for _ in range(tries):
        if _ends(pilot.app.focused_project_id, pid):
            return
        await press(pilot, "F")


async def search(pilot, query: str) -> None:
    """`/`, the query typed key by key, `↵` (the shipped search prompt)."""
    await press(pilot, "slash")
    for ch in query:
        await pilot.press("space" if ch == " " else ch)
    await settle(pilot, 2)
    await press(pilot, "enter")


async def down(pilot, n: int) -> None:
    for _ in range(n):
        await press(pilot, "down")


async def walk_to(pilot, key, limit: int = 40) -> bool:
    """`↓` from where the selection is until `stage_sel` is `key` (at most `limit`)."""
    want = as_key(key)
    for _ in range(limit):
        if as_key(getattr(pilot.app, "stage_sel", None)) == want:
            return True
        before = getattr(pilot.app, "stage_sel", None)
        await press(pilot, "down")
        if getattr(pilot.app, "stage_sel", None) == before and before is not None:
            break
    return as_key(getattr(pilot.app, "stage_sel", None)) == want


async def open_scope(pilot, name: str, query: str | None = None) -> None:
    await to_gantt(pilot)
    await scope(pilot, name)
    if query:
        await search(pilot, query)


async def shot(root: Path, size: str, name: str, *, projects=None, query=None, keys=(),
               people=None, boards=None):
    """(frame Text, app state) of the stage gantt on scope `name` at `size`."""
    built = build(root, projects, people=people, boards=boards)
    app = make_app(built)
    async with app.run_test(size=SIZES[size]) as pilot:
        await open_scope(pilot, name, query)
        if keys:
            await press(pilot, *keys)
        return frame(app), state(app)


async def scope(pilot, name: str) -> None:
    """Put the stage gantt on one of the examples' five scopes, through the keys."""
    if name == "project":
        await focus(pilot, "p-portal")
    elif name == "board":
        pass
    elif name == "lens_acme":
        await pick_tag(pilot, "acme")
    elif name == "all":
        await pick_tag(pilot, None)
    elif name == "retro":
        await pick_tag(pilot, None)
        await focus(pilot, "c-q4")
    else:
        raise KeyError(name)


# --------------------------------------------------------------------------- #
# reading the frame
# --------------------------------------------------------------------------- #
def frame(app) -> Text:
    """The delivered `#board` frame (the Text `render_view` returned)."""
    rendered = app.query_one("#board").render()
    if isinstance(rendered, Text):
        return rendered
    content = getattr(app.query_one("#board"), "content", None)
    return content if isinstance(content, Text) else Text(str(rendered))


def lines(text: Text) -> list[str]:
    return text.plain.split("\n")


def stripped(text: Text) -> list[str]:
    return [ln.rstrip() for ln in lines(text)]


def frame_lines(text: Text) -> list[str]:
    """The frame's lines with the trailing empty rows (padding under the frame) dropped."""
    out = lines(text)
    while out and not out[-1].strip():
        out.pop()
    return out


def block_at(all_lines: list[str], rows: list[str]) -> int | None:
    """The index where `rows` (compared right-stripped) run contiguously, else None."""
    got = [ln.rstrip() for ln in all_lines]
    want = [r.rstrip() for r in rows]
    n = len(want)
    for i in range(len(got) - n + 1):
        if got[i:i + n] == want:
            return i
    return None


def line_of(all_lines: list[str], needle: str, start: int = 0) -> int | None:
    return next((i for i in range(start, len(all_lines)) if needle in all_lines[i]), None)


def offsets(text: Text) -> list[int]:
    out, at = [], 0
    for ln in lines(text):
        out.append(at)
        at += len(ln) + 1
    return out


def style_at(text: Text, row: int, col: int) -> Style:
    return text.get_style_at_offset(_Console(), offsets(text)[row] + col)


def fg(style: Style) -> str | None:
    c = style.color
    if c is None:
        return None
    t = c.get_truecolor()
    return f"#{t.red:02x}{t.green:02x}{t.blue:02x}"


def bg(style: Style) -> str | None:
    c = style.bgcolor
    if c is None:
        return None
    t = c.get_truecolor()
    return f"#{t.red:02x}{t.green:02x}{t.blue:02x}"


class _ConsoleCls:
    _one = None


def _Console():
    from rich.console import Console
    if _ConsoleCls._one is None:
        _ConsoleCls._one = Console(width=400, color_system="truecolor")
    return _ConsoleCls._one


def field_col(width: int, cell: int) -> int:
    """The frame column of field cell `cell` at `width`: label + one gutter cell."""
    label_w, _chip_w, _field_w = cols(width)
    return label_w + 1 + cell


def with_mark_either(row: str, width: int) -> set[str]:
    """`row` and, when it starts with the `▌` board mark, the same row without the mark
    (E3-G3-15 is open: the mark on a FOCUSED lens project is not ruled yet)."""
    label_w, _c, _f = cols(width)
    out = {row.rstrip()}
    if row.startswith("▌"):
        out.add((row[1:label_w] + " " + row[label_w:]).rstrip())
    return out


def rule_at(all_lines: list[str], title: str) -> int | None:
    """The index of the section rule `── <title>…`."""
    return next((i for i, ln in enumerate(all_lines) if ln.startswith("── " + title)), None)


def gantt_rows(all_lines: list[str], query: bool = False) -> list[str]:
    """The gantt body: the rows after the head and the two-row ruler (two more under a
    `/` bar) up to the first blank row or section rule; right-stripped."""
    start = 3 + (2 if query else 0)
    out = []
    for ln in all_lines[start:]:
        if not ln.strip() or ln.startswith("── "):
            break
        out.append(ln.rstrip())
    return out


def section(all_lines: list[str], title: str) -> list[str]:
    """The rows under the rule `── <title>` up to the next blank row or rule."""
    i = rule_at(all_lines, title)
    if i is None:
        return []
    out = []
    for ln in all_lines[i + 1:]:
        if not ln.strip() or ln.startswith("── "):
            break
        out.append(ln.rstrip())
    return out


def legend_index(text: Text, width: int) -> int | None:
    want = ex("legend", str(width)).rstrip()
    ls = stripped(text)
    return next((i for i in range(len(ls) - 1, -1, -1) if ls[i] == want), None)


def content_rows(text: Text, width: int) -> int:
    """The frame's rows before the pinned legend, the padding above it dropped."""
    ls = lines(text)
    li = legend_index(text, width)
    assert li is not None, "no legend row"
    body = ls[:li]
    while body and not body[-1].strip():
        body.pop()
    return len(body)


def project_names(rows: list[str], width: int) -> list[str]:
    """The project span rows' names (`▾ <name>` with or without the `▌` mark)."""
    label_w, _c, _f = cols(width)
    out = []
    for r in rows:
        lab = r[:label_w]
        if lab.startswith("▌"):
            lab = lab[1:]
        if lab.startswith("▾ "):
            name = lab[2:].strip()
            for cut in (" ▲", " ✓"):
                name = name.split(cut)[0]
            out.append(name.strip())
    return out


def state(app) -> dict:
    """The selection state the app holds after a paint (the R-E3-3 seam)."""
    return {"stage_sel": getattr(app, "stage_sel", "<absent>"),
            "stage_rows": copy.deepcopy(getattr(app, "_stage_rows", "<absent>")),
            "selected": app.selected_task_id, "focused": app.focused_project_id,
            "search": app.search_query}


def as_key(value):
    return tuple(value) if isinstance(value, (list, tuple)) else value


def rows_map(app) -> list[tuple[int, tuple]]:
    """The app's row map as `[(frame line, key)]` in line order."""
    rows = getattr(app, "_stage_rows", None)
    assert isinstance(rows, dict), f"TaskboardApp._stage_rows is {rows!r}"
    return sorted((int(i), as_key(k)) for i, k in rows.items())


def toasts(app) -> list[tuple[str, str, bool]]:
    return [(str(n.message), n.severity, n.markup) for n in app._notifications]


def status_plain(app) -> str:
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r))
