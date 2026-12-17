"""Synthetic board sets for incT1 (tags on projects).

The project sets mirror the fixtures `incT1/examples/compute_examples.py`
computes `in_use.label`, `in_use.open_only` and `in_use.twelve` over; the
expected values themselves are read from `incT1/examples/examples.json`, never
retyped here.  Every file is written under the caller's temporary home/folder.
"""
from __future__ import annotations

import json
from pathlib import Path

# (board id, display name, colour, [(project name, tags, archived), ...])
BOARDS_DATA = [
    ("desarrollo", "Desarrollo", "lime", [
        ("Portal Acme", ["acme"], False),
        ("App móvil", ["lanzamiento"], False),
        ("Ingest de datos", [], False),
        ("Infra", [], False),
        ("Viejo", ["acme", "viejo"], True),
    ]),
    ("comercial", "Comercial", "sky", [
        ("Contrato Acme", ["acme"], False),
        ("Campaña Q1", ["lanzamiento"], False),
        ("Propuesta Globex", ["globex"], False),
    ]),
    ("operacion", "Operación", "violet", [
        ("Soporte Acme", ["acme"], False),
        ("Onboarding Globex", ["globex"], False),
        ("Guardias", [], False),
    ]),
]

TWELVE_BOARDS_DATA = [
    ("desarrollo", "Desarrollo", "lime", [
        ("Portal Acme", ["acme"], False),
        ("App móvil", ["lanzamiento", "diseño"], False),
        ("Infra", ["infra"], False),
        ("Datos", ["datos"], False),
        ("Soporte", ["soporte"], False),
        ("Viejo", ["viejo"], True),
    ]),
    ("comercial", "Comercial", "sky", [
        ("Contrato Acme", ["acme", "globex"], False),
        ("Campaña Q1", ["q1"], False),
        ("Propuesta Globex", ["globex", "propuesta"], False),
    ]),
    ("operacion", "Operación", "violet", [
        ("Onboarding", ["onboarding"], False),
        ("Guardias", ["guardias"], False),
        ("Informe", ["informe"], False),
    ]),
]


def board_projects(spec):
    """The raw project dicts for one board spec."""
    out = []
    for i, (name, tags, archived) in enumerate(spec):
        p = {"id": f"p{i + 1}", "name": name, "color": "sky", "status": "on_track"}
        if tags:
            p["tags"] = list(tags)
        if archived:
            p["archived"] = True
        out.append(p)
    return out


def write_board(path, projects, *, phases=("Backlog", "Doing", "Done"), settings=None):
    """Write one raw board file (no task data) and return its path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "phases": list(phases),
        "projects": projects,
        "tasks": [],
        "settings": settings if settings is not None else {
            "migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True,
        },
    }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def build_registry(root: Path, board_data, *, last: str | None = None,
                   extra_entries=None):
    """Write `<root>/boards.json` and each board under `<root>/boards/<id>/`.

    Returns `(registry_path, {board_id: board_path})`.
    """
    root = Path(root)
    last = last or board_data[0][0]
    entries, paths = [], {}
    for bid, name, color, spec in board_data:
        path = write_board(root / "boards" / bid / "board.json", board_projects(spec))
        paths[bid] = path
        entries.append({
            "id": bid, "name": name, "color": color, "path": str(path),
            "last_opened": "2026-12-17T09:00", "archived": False,
        })
    if extra_entries:
        entries.extend(extra_entries)
    reg_path = root / "boards.json"
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    reg_path.write_text(json.dumps({"version": 1, "last": last, "boards": entries},
                                   indent=2), encoding="utf-8")
    return reg_path, paths
