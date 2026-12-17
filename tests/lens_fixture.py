"""Committed fixtures for incT3 (the lens across boards, US-5603).

Every expected picker row, count, lens label, phase list, origin, refusal,
message, freshness value and width line the tests assert is read from
`.dev-flow/2026-12-17-batch-01/incT3/examples/examples.json`.  The builders
here mirror the three-board fixture of `examples/compute_examples.py`
(Desarrollo / Comercial / Operación) and write real board files under the
test's own `tmp_path`; no real home, registry or clipboard is touched.
"""
from __future__ import annotations

import json
from pathlib import Path

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.boards import BoardEntry, Registry
from taskboard.models import Board, Project, Task

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_PATH = (ROOT / ".dev-flow" / "2026-12-17-batch-01" / "incT3"
                 / "examples" / "examples.json")
EXAMPLES = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))

PHASES = list(EXAMPLES["phases"])
SETTINGS = {"migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True,
            RENUMBER_NOTICE_KEY: True}

# The three-board fixture of compute_examples.py: (id, name, colour, tags,
# [(task id, title, phase), ...]).
DEV_SPEC = [
    ("p-portal", "Portal Acme", "blue", ["acme"], [
        ("t-sso", "Login con SSO", "Doing"),
        ("t-carga", "Pruebas de carga", "Review"),
        ("t-metricas", "Panel de métricas", "Next"),
        ("t-pdf", "Exportar a PDF", "Backlog"),
        ("t-mockups", "Mockups", "Done"),
    ]),
    ("p-app", "App móvil", "pink", ["lanzamiento"], [
        ("t-inicio", "Pantalla de inicio", "Doing"),
        ("t-push", "Notificaciones push", "Next"),
        ("t-tiendas", "Publicar en tiendas", "Backlog"),
    ]),
    ("p-ingest", "Ingest de datos", "indigo", [], [
        ("t-nocturno", "Pipeline nocturno", "Doing"),
        ("t-reindex", "Reindexado", "Backlog"),
    ]),
    ("p-infra", "Infra", "green", [], [
        ("t-k8s", "Migrar a k8s", "Next"),
    ]),
]
DEV_EXTRA_TASKS = [("t-inbox", "Nota suelta", None, "Backlog")]

COM_SPEC = [
    ("c-acme", "Contrato Acme", "fuchsia", ["acme"], [
        ("t-renov", "Renovación anual", "Doing"),
        ("t-anexo", "Anexo de soporte", "Next"),
        ("t-firma", "Firma del contrato", "Backlog"),
    ]),
    ("c-q1", "Campaña Q1", "lime", ["lanzamiento"], [
        ("t-landing", "Landing de lanzamiento", "Doing"),
        ("t-emails", "Secuencia de emails", "Next"),
    ]),
    ("c-globex", "Propuesta Globex", "sky", ["globex"], [
        ("t-cotiz", "Cotización", "Doing"),
        ("t-demo", "Demo en vivo", "Next"),
    ]),
]

OPS_SPEC = [
    ("o-acme", "Soporte Acme", "violet", ["acme"], [
        ("t-mesa", "Mesa de ayuda Acme", "Doing"),
        ("t-manual", "Manual de usuario", "Next"),
        ("t-capac", "Capacitación al equipo Acme", "Backlog"),
    ]),
    ("o-globex", "Onboarding Globex", "green", ["globex"], [
        ("t-kickoff", "Kickoff con Globex", "Next"),
    ]),
    ("o-guardias", "Guardias", "indigo", [], [
        ("t-rol", "Rol de guardias", "Doing"),
    ]),
]
COM_DEPS = {"t-anexo": ["t-renov"]}


def make_board(path: Path, spec, *, phases=None, extra_tasks=(),
               archived_projects=(), archived_tasks=(), deps=None,
               tags_field=True) -> Board:
    """Build a Board from a tuple spec and save it at `path`.

    `spec` rows are `(id, name, colour, tags, [(task id, title, phase), ...])`.
    `extra_tasks` rows are `(id, title, project_id | None, phase)`.
    """
    projects, tasks = [], []
    archived_projects = set(archived_projects)
    archived_tasks = set(archived_tasks)
    deps = deps or {}
    for pid, name, color, tags, one_tasks in spec:
        if tags_field:
            p = Project(name, color=color, archived=pid in archived_projects,
                        tags=list(tags), id=pid)
        else:
            p = Project(name, color=color, archived=pid in archived_projects, id=pid)
            if tags:
                p.extra["tags"] = list(tags)
        projects.append(p)
        for row in one_tasks:
            tid, title, phase = row[0], row[1], row[2]
            due = row[3] if len(row) > 3 else None
            t = Task(title, project_id=pid, phase=phase, id=tid,
                     due_date=due, archived=tid in archived_tasks)
            if tid in deps:
                t.depends_on = list(deps[tid])
            tasks.append(t)
    for tid, title, pid, phase in extra_tasks:
        tasks.append(Task(title, project_id=pid, phase=phase, id=tid,
                          archived=tid in archived_tasks))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    board = Board(projects, tasks, path, dict(SETTINGS),
                  phases=list(phases if phases is not None else PHASES))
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
            {"id": bid, "name": name, "color": color, "path": str(path),
             "last_opened": "2026-12-17T09:00", "archived": False}
            for bid, name, color, path in entries
        ],
    }
    reg_path = root / "boards.json"
    reg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    return reg_path


def build_three(root: Path, *, open_id: str = "dev"):
    """Write the three boards and their registry under `root`.

    Returns a SimpleNamespace-like dict with paths, registry, app factory.
    """
    root = Path(root)
    paths = {
        "dev": root / "boards" / "dev" / "dev.json",
        "com": root / "boards" / "com" / "com.json",
        "ops": root / "boards" / "ops" / "ops.json",
    }
    make_board(paths["dev"], DEV_SPEC, extra_tasks=DEV_EXTRA_TASKS)
    make_board(paths["com"], COM_SPEC, deps=COM_DEPS)
    make_board(paths["ops"], OPS_SPEC)
    entries = [
        ("dev", "Desarrollo", "sky", paths["dev"]),
        ("com", "Comercial", "lime", paths["com"]),
        ("ops", "Operación", "violet", paths["ops"]),
    ]
    reg_path = write_registry(root, entries, open_id)
    registry = Registry.load(reg_path, paths[open_id])
    return {"paths": paths, "folders": {k: p.parent for k, p in paths.items()},
            "registry": registry, "reg_path": reg_path}


def app_three(root: Path, *, open_id: str = "dev",
              team_sync_interval: float = 1e9):
    built = build_three(root, open_id=open_id)
    app = TaskboardApp(board_path=str(built["paths"][open_id]),
                       registry=built["registry"],
                       team_sync_interval=team_sync_interval)
    return app, built


def app_custom(root: Path, specs: list[tuple], *, open_id: str,
               team_sync_interval: float = 1e9):
    """specs = [(id, name, colour, spec_tuple, phases | None, kwargs), ...]."""
    root = Path(root)
    paths, entries = {}, []
    for bid, name, color, spec, phases, kwargs in specs:
        path = root / "boards" / bid / f"{bid}.json"
        make_board(path, spec, phases=phases, **(kwargs or {}))
        paths[bid] = path
        entries.append((bid, name, color, path))
    reg_path = write_registry(root, entries, open_id)
    registry = Registry.load(reg_path, paths[open_id])
    app = TaskboardApp(board_path=str(paths[open_id]), registry=registry,
                       team_sync_interval=team_sync_interval)
    return app, {"paths": paths,
                 "folders": {k: p.parent for k, p in paths.items()},
                 "registry": registry, "reg_path": reg_path}


def app_single(root: Path, spec, *, name: str = "board.json", phases=None,
               extra_tasks=(), archived_projects=(), archived_tasks=(),
               deps=None, team_sync_interval: float = 1e9):
    root = Path(root)
    path = root / name
    make_board(path, spec, phases=phases, extra_tasks=extra_tasks,
               archived_projects=archived_projects,
               archived_tasks=archived_tasks, deps=deps)
    app = TaskboardApp(board_path=str(path),
                       team_sync_interval=team_sync_interval)
    return app, path


def app_unlisted(root: Path, *, listed_spec=None):
    """An `--open` unlisted board plus one listed active foreign board."""
    root = Path(root)
    unlisted_path = root / "unlisted" / "unlisted.json"
    listed_path = root / "boards" / "listed" / "listed.json"
    unlisted_spec = [
        ("p-u", "Solo unlisted", "lime", ["acme"], [
            ("t-u", "Unlisted task", "Doing"),
        ]),
    ]
    listed_spec = listed_spec or [
        ("p-l", "Listed project", "sky", ["acme"], [
            ("t-l", "Listed task", "Doing"),
        ]),
    ]
    make_board(unlisted_path, unlisted_spec)
    make_board(listed_path, listed_spec)
    reg_path = write_registry(root, [("listed", "Listed board", "sky",
                                      listed_path)], "listed")
    registry = Registry.load(reg_path, listed_path)
    app = TaskboardApp(board_path=str(unlisted_path), registry=registry,
                       team_sync_interval=1e9)
    return app, {"unlisted": unlisted_path, "listed": listed_path,
                 "folders": {"unlisted": unlisted_path.parent,
                             "listed": listed_path.parent},
                 "registry": registry, "reg_path": reg_path}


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


def board_ids(board) -> tuple[list[str], list[str]]:
    return ([p.id for p in board.projects], [t.id for t in board.tasks])


def row_shape(row) -> tuple:
    boards = tuple((name, color) for name, color in row.boards)
    return (row.tag, boards, row.projects, row.open)


def example_row_shape(row: dict) -> tuple:
    return (row["tag"], tuple((name, color) for name, color in row["boards"]),
            row["projects"], row["open"])


def origin_dict(origin) -> dict:
    return {"board_id": origin.board_id, "board_name": origin.board_name,
            "board_colour": origin.board_colour, "own": origin.own,
            "original_id": origin.original_id}
