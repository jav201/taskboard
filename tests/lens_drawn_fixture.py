"""Committed fixture for incT4 (the lens drawn and presented, US-5604).

Every expected value the tests assert is loaded from
`.dev-flow/2026-12-17-batch-01/incT4/examples/examples.json`.  The builders
here mirror the three-board fixture of `examples/compute_examples.py`
(Desarrollo / Comercial / Operación, TODAY 2026-12-17) and write real board
files under the test's own `tmp_path`; no real home, registry or clipboard is
touched.

The lens itself is composed by the product (`taskboard.lens.compose`), never
by a mock, so every origin and every copied foreign id is the shipped one.
"""
from __future__ import annotations

import hashlib
import importlib
import json
from datetime import date, timedelta
from pathlib import Path

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.boards import Registry
from taskboard.models import Board, Project, Task

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_PATH = (ROOT / ".dev-flow" / "2026-12-17-batch-01" / "incT4"
                 / "examples" / "examples.json")
EXAMPLES = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))


def golden_sha256(path: Path) -> str:
    """The SHA-256 of a shipped golden file as git stores it (LF line ends).

    A Windows checkout (`core.autocrlf`, the runner's default) writes every LF of
    these text files as CRLF, so the raw bytes on disk hash differently while the
    committed content is the same. The recorded `goldens.*.sha256` were taken
    from the LF bytes; folding CRLF back to LF compares the content, every other
    byte still counts, and on an LF checkout the bytes are hashed unchanged."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


TODAY = date.fromisoformat(EXAMPLES["today"])
PHASES = ["Backlog", "Next", "Doing", "Review", "Done"]
SETTINGS = {"calendar": {"weekend": [5, 6], "countries": ["MX", "US"]},
            "migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True,
            RENUMBER_NOTICE_KEY: True}

BOARDS = (
    ("dev", "Desarrollo", "sky"),
    ("com", "Comercial", "lime"),
    ("ops", "Operación", "violet"),
)

# (id, name, colour, tags, [(task id, title, phase, start_off, due_off, priority)])
PROJECTS = {
    "dev": [
        ("p-portal", "Portal Acme", "blue", ["acme"], [
            ("t-sso", "Login con SSO", "Doing", -6, 3, "high"),
            ("t-carga", "Pruebas de carga", "Review", -4, 1, "normal"),
            ("t-metricas", "Panel de métricas", "Next", 2, 12, "normal"),
            ("t-pdf", "Exportar a PDF", "Backlog", None, 20, "low"),
            ("t-mockups", "Mockups", "Done", -20, -9, "normal"),
        ]),
        ("p-app", "App móvil", "pink", ["lanzamiento"], [
            ("t-inicio", "Pantalla de inicio", "Doing", -3, 6, "normal"),
            ("t-push", "Notificaciones push", "Next", 5, 15, "normal"),
            ("t-tiendas", "Publicar en tiendas", "Backlog", 20, 28, "normal"),
        ]),
        ("p-ingest", "Ingest de datos", "indigo", [], [
            ("t-nocturno", "Pipeline nocturno", "Doing", -10, 2, "normal"),
            ("t-reindex", "Reindexado", "Backlog", None, None, "low"),
        ]),
        ("p-infra", "Infra", "green", [], [
            ("t-k8s", "Migrar a k8s", "Next", 1, 18, "normal"),
        ]),
    ],
    "com": [
        ("c-acme", "Contrato Acme", "fuchsia", ["acme"], [
            ("t-renov", "Renovación anual", "Doing", -2, 8, "high"),
            ("t-anexo", "Anexo de soporte", "Next", 4, 10, "normal"),
            ("t-firma", "Firma del contrato", "Backlog", 12, 14, "normal"),
        ]),
        ("c-q1", "Campaña Q1", "lime", ["lanzamiento"], [
            ("t-landing", "Landing de lanzamiento", "Doing", -5, 5, "normal"),
            ("t-emails", "Secuencia de emails", "Next", 3, 13, "normal"),
        ]),
        ("c-globex", "Propuesta Globex", "sky", ["globex"], [
            ("t-cotiz", "Cotización", "Doing", -1, 2, "high"),
            ("t-demo", "Demo en vivo", "Next", 1, 4, "normal"),
        ]),
    ],
    "ops": [
        ("o-acme", "Soporte Acme", "violet", ["acme"], [
            ("t-mesa", "Mesa de ayuda Acme", "Doing", -8, 4, "normal"),
            ("t-manual", "Manual de usuario", "Next", 2, 9, "normal"),
            ("t-capac", "Capacitación al equipo Acme", "Backlog", 10, 16, "normal"),
        ]),
        ("o-globex", "Onboarding Globex", "green", ["globex"], [
            ("t-kickoff", "Kickoff con Globex", "Next", 6, 7, "normal"),
        ]),
        ("o-guardias", "Guardias", "indigo", [], [
            ("t-rol", "Rol de guardias", "Doing", -2, 12, "normal"),
        ]),
    ],
}

LONG_BOARD = "Plataforma de operaciones del equipo"
LONG_PROJECT = "Portal Acme — migración completa de la plataforma"


def _d(off):
    return None if off is None else (TODAY + timedelta(days=off)).isoformat()


def make_board(path: Path, spec, *, phases=None, settings=None,
               extra_tasks=(), tags_field=True) -> Board:
    """Write a board from a compute_examples-style spec and return it loaded."""
    path = Path(path)
    projects, tasks = [], []
    for pid, name, colour, tags, rows in spec:
        if tags_field:
            p = Project(id=pid, name=name, color=colour, tags=list(tags))
        else:
            p = Project(id=pid, name=name, color=colour)
            if tags:
                p.extra["tags"] = list(tags)
        projects.append(p)
        for tid, title, phase, start_off, due_off, priority in rows:
            tasks.append(Task(id=tid, title=title, project_id=pid, phase=phase,
                              priority=priority, start_date=_d(start_off),
                              due_date=_d(due_off)))
    for tid, title, priority, phase, start_off, due_off in extra_tasks:
        tasks.append(Task(id=tid, title=title, project_id=None, phase=phase,
                          priority=priority, start_date=_d(start_off),
                          due_date=_d(due_off)))
    path.parent.mkdir(parents=True, exist_ok=True)
    board = Board(projects, tasks, path, dict(settings or SETTINGS),
                  list(phases if phases is not None else PHASES))
    board.save()
    return Board.load(path)


def write_registry(root: Path, entries: list[tuple], last: str) -> Path:
    """Write `<root>/boards.json` for `(id, name, colour, path)` entries."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    data = {
        "version": 1,
        "last": last,
        "boards": [
            {"id": bid, "name": name, "color": colour, "path": str(path),
             "last_opened": "2026-12-17T09:00", "archived": False}
            for bid, name, colour, path in entries
        ],
    }
    reg_path = root / "boards.json"
    reg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    return reg_path


def build_three(root: Path, *, open_id: str = "dev"):
    root = Path(root)
    paths = {bid: root / bid / "board.json" for bid, _n, _c in BOARDS}
    boards = {bid: make_board(paths[bid], PROJECTS[bid]) for bid, _n, _c in BOARDS}
    entries = [(bid, name, colour, paths[bid]) for bid, name, colour in BOARDS]
    reg_path = write_registry(root, entries, open_id)
    registry = Registry.load(reg_path, paths[open_id])
    return {"paths": paths,
            "folders": {k: p.parent for k, p in paths.items()},
            "boards": boards, "registry": registry, "reg_path": reg_path}


def _lens_module():
    return importlib.import_module("taskboard.lens")


def compose_three(built, tag: str | None, open_id: str = "dev"):
    order = [open_id] + [bid for bid, _n, _c in BOARDS if bid != open_id]
    meta = {bid: (name, colour) for bid, name, colour in BOARDS}
    sources = [(bid, meta[bid][0], meta[bid][1], built["boards"][bid], "")
               for bid in order]
    return _lens_module().compose(sources, open_id, tag)


def three_lens(root: Path, tag: str | None = "acme", *, open_id: str = "dev"):
    built = build_three(root, open_id=open_id)
    lens = compose_three(built, tag, open_id=open_id)
    return lens, built


def app_three(root: Path, *, open_id: str = "dev",
              team_sync_interval: float = 1e9):
    built = build_three(root, open_id=open_id)
    app = TaskboardApp(board_path=str(built["paths"][open_id]),
                       registry=built["registry"],
                       team_sync_interval=team_sync_interval)
    return app, built


def app_custom(root: Path, specs: list[tuple], *, open_id: str,
               team_sync_interval: float = 1e9):
    """specs = [(id, name, colour, spec_tuple, phases | None, settings | None), ...]."""
    root = Path(root)
    paths, entries = {}, []
    for bid, name, colour, spec, phases, settings in specs:
        path = root / bid / "board.json"
        make_board(path, spec, phases=phases, settings=settings)
        paths[bid] = path
        entries.append((bid, name, colour, path))
    reg_path = write_registry(root, entries, open_id)
    registry = Registry.load(reg_path, paths[open_id])
    app = TaskboardApp(board_path=str(paths[open_id]), registry=registry,
                       team_sync_interval=team_sync_interval)
    return app, {"paths": paths,
                 "folders": {k: p.parent for k, p in paths.items()},
                 "registry": registry, "reg_path": reg_path}


def single_board(root: Path, *, board_name: str, board_colour: str,
                 spec, bid: str = "dev", phase: str = "Doing",
                 tag: str = "acme", label: tuple[str, str] | None = None):
    """Build one board under `<root>/<bid>/board.json` and compose a one-board lens."""
    root = Path(root)
    path = root / bid / "board.json"
    board = make_board(path, spec)
    lens = _lens_module().compose(
        [(bid, board_name, board_colour, board, "")], bid, tag)
    if label is not None:
        lens.label = label
    return board, lens, {"paths": {bid: path}, "folders": {bid: path.parent}}


def one_project_spec(*, project_id="p1", project_name="Proyecto",
                     project_colour="sky", tags=("acme",),
                     task_id="t1", title="Tarea", task_phase="Doing",
                     start=-1, due=5, priority="normal"):
    return [(project_id, project_name, project_colour, list(tags),
             [(task_id, title, task_phase, start, due, priority)])]


def folder_snapshot(folder: Path):
    folder = Path(folder)
    out = []
    for item in sorted(folder.rglob("*")):
        rel = str(item.relative_to(folder))
        if item.is_dir():
            out.append((rel, "dir"))
        else:
            out.append((rel, "file", item.read_bytes(), item.stat().st_mtime_ns))
    return out
