"""Committed fixtures for incT2 (kanban project order, US-5602).

Every expected order, notice, refusal, propagation value, key row and selection value the
tests assert is read from `.dev-flow/2026-12-17-batch-01/incT2/examples/examples.json`
(written by `examples/compute_examples.py`).  This module only builds the boards the
examples describe; it never retypes an expected value.
"""
from __future__ import annotations

import json
from pathlib import Path

from taskboard.app import RENUMBER_NOTICE_KEY
from taskboard.models import Board, Project, Task

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_PATH = (ROOT / ".dev-flow" / "2026-12-17-batch-01" / "incT2"
                 / "examples" / "examples.json")
EXAMPLES = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))

COLORS = {"p-portal": "blue", "p-app": "pink", "p-old": "dim",
          "p-ingest": "indigo", "p-infra": "green"}


def make_projects(*, ranks: bool = False, names: dict[str, str] | None = None) -> list[Project]:
    order = EXAMPLES["fixture"]["order"]
    archived = set(EXAMPLES["fixture"]["archived"])
    base_names = dict(EXAMPLES["fixture"]["names"])
    if names:
        base_names.update(names)
    ranks_map = EXAMPLES["present"]["ranks_before"] if ranks else {}
    return [
        Project(name=base_names[pid], color=COLORS.get(pid, "blue"),
                archived=pid in archived, present_rank=ranks_map.get(pid), id=pid)
        for pid in order
    ]


def fixture_tasks() -> list[Task]:
    return [
        Task("Login con SSO", project_id="p-portal", phase="Doing",
             priority="high", id="t-portal-high"),
        Task("Portal backlog", project_id="p-portal", phase="Backlog",
             id="t-portal-1"),
        Task("Pantalla de inicio", project_id="p-app", phase="Doing",
             id="t-app-1"),
        Task("Publicar en tiendas", project_id="p-app", phase="Done",
             id="t-app-done"),
        Task("Tarea archivada", project_id="p-app", phase="Doing",
             archived=True, id="t-app-archived"),
        Task("Viejo trabajo", project_id="p-old", phase="Doing",
             archived=True, id="t-old-1"),
        Task("Pipeline nocturno", project_id="p-ingest", phase="Doing",
             id="t-ingest-1"),
        Task("Migrar a k8s", project_id="p-infra", phase="Doing",
             id="t-infra-1"),
        Task("Nota suelta", project_id=None, phase="Backlog", id="t-inbox"),
        Task("Proyecto fantasma", project_id="p-ghost", phase="Backlog",
             id="t-ghost"),
    ]


def make_board(tmp_path: Path, *, name: str = "board.json", ranks: bool = False,
               names: dict[str, str] | None = None, tasks: list[Task] | None = None,
               save: bool = True) -> Board:
    projects = make_projects(ranks=ranks, names=names)
    body = fixture_tasks() if tasks is None else tasks
    board = Board(projects, body, tmp_path / name,
                  {RENUMBER_NOTICE_KEY: True},
                  phases=["Backlog", "Doing", "Done"])
    if save:
        board.save()
    return board


def make_archived_pair(tmp_path: Path, *, name: str = "pair.json") -> Board:
    ex = EXAMPLES["archived_pair"]
    by_id = {pid: Project(name=f"Project {pid}", id=pid) for pid in ex["before"]}
    for pid in ex["archived_before"]:
        by_id[pid].archived = True
    projects = [by_id[pid] for pid in ex["before"]]
    task = Task("Three task", project_id="p-3", phase="Doing", id="t-p3")
    board = Board(projects, [task], tmp_path / name,
                  {RENUMBER_NOTICE_KEY: True},
                  phases=["Backlog", "Doing", "Done"])
    board.save()
    return board


def make_duplicate_board(tmp_path: Path, *, name: str = "duplicate.json") -> Board:
    ex = EXAMPLES["undo"]["duplicate_ids"]
    recorded = ex["recorded"]
    names = {"p-dup": ["Dup A", "Dup B"], "p-2": ["Two"], "p-3": ["Three"]}
    seen: dict[str, int] = {}
    projects: list[Project] = []
    for pid in recorded:
        i = seen.get(pid, 0)
        seen[pid] = i + 1
        projects.append(Project(name=names[pid][i], id=pid))
    task = Task("Dup task", project_id="p-dup", phase="Doing", id="t-dup-1")
    board = Board(projects, [task], tmp_path / name,
                  {RENUMBER_NOTICE_KEY: True},
                  phases=["Backlog", "Doing", "Done"])
    board.save()
    return board


def make_tall_matrix_board(tmp_path: Path, *, name: str = "tall.json") -> Board:
    tall = EXAMPLES["selection"]["tall_80"]
    n = tall["project_count"]
    projects = [Project(name=f"Project {i:02d}", color="blue", id=f"p-{i}")
                for i in range(1, n + 1)]
    tasks = [Task(f"Task {i:02d}", project_id=f"p-{i}", phase="Doing",
                  id=f"t-{i}") for i in range(1, n + 1)]
    board = Board(projects, tasks, tmp_path / name,
                  {RENUMBER_NOTICE_KEY: True},
                  phases=["Backlog", "Doing", "Done"])
    board.save()
    return board


def ids(board: Board) -> list[str]:
    return [p.id for p in board.projects]


def archived_positions(board: Board) -> dict[str, int]:
    return {p.id: i for i, p in enumerate(board.projects) if p.archived}


def names(board: Board) -> list[str]:
    return [p.name for p in board.projects]
