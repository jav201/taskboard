"""The lens across boards (I-T3-1): picker rows, safe board reads and the
composed `LensBoard` whose open-board rows are the real objects while every
other board's rows are copies with `<entry id>:<id>` ids.

Nothing in this module writes or creates a file beside another board: the
foreign-board reader is read-only (`read_text` + `json.loads` + the model's
parsers), never `Board.load`/`peek_board` (no seed, no quarantine sidecar).
"""
from __future__ import annotations

import copy
import json
import stat
from pathlib import Path
from typing import NamedTuple

from .boards import name_for
from .models import (Board, DEFAULT_PHASES, Project, Task, board_calendar,
                     clean_strings, project_tags)


class TagRow(NamedTuple):
    """One tag-picker row; `tag=None` is `* every board`."""

    tag: str | None
    boards: tuple[tuple[str, str], ...]
    projects: int
    open: int


class Origin(NamedTuple):
    """Where a lens project or task came from."""

    board_id: str | None
    board_name: str
    board_colour: str
    own: bool
    original_id: str


def _unpack(src) -> tuple:
    """Accept the I-T3-1 5-tuple (and the 4-tuple shape older callers use)."""
    eid = src[0]
    name = src[1]
    colour = src[2]
    board = src[3] if len(src) > 3 else None
    state = src[4] if len(src) > 4 else ""
    return eid, name, colour, board, state


def _board_from_raw(raw, path) -> Board:
    """Parse an already-decoded board object without any file write."""
    if not isinstance(raw, dict):
        raise ValueError("board file is not a JSON object")
    raw = clean_strings(raw)
    projects = []
    for p in raw.get("projects", []) or []:
        try:
            projects.append(Project.from_dict(p))
        except Exception:
            continue
    tasks = []
    for t in raw.get("tasks", []) or []:
        try:
            tasks.append(Task.from_dict(t))
        except Exception:
            continue
    settings = raw.get("settings")
    settings = settings if isinstance(settings, dict) else {}
    phases = raw.get("phases")
    if not (isinstance(phases, list) and phases
            and all(isinstance(p, str) and p for p in phases)):
        phases = None
    board = Board(projects, tasks, Path(path), settings, phases, _baseline=False)
    for t in board.tasks:
        try:
            t.phase = board.canonical_phase(t.phase)
        except Exception:
            pass
    board._load_report = {"file_unreadable": False, "backup": None,
                          "projects_rescued": 0, "tasks_rescued": 0}
    return board


def _read_board_path(path):
    """The named read-only seam for another active board's file.

    The path is used VERBATIM (never resolved or rewritten), so a registry
    entry such as `G:\\boards\\ops\\board.json` reaches the reader unchanged.
    Raises `FileNotFoundError` for a missing non-symlink file and `OSError` /
    `ValueError` / `RecursionError` for non-regular or unreadable targets.
    """
    p = Path(path)
    try:
        st = p.stat()
    except FileNotFoundError:
        if p.is_symlink():
            raise OSError("dangling symlink")
        raise
    if not stat.S_ISREG(st.st_mode):
        raise OSError("not a regular file")
    text = p.read_text(encoding="utf-8")
    raw = json.loads(text)
    return _board_from_raw(raw, path)


def _app_open_board(app) -> Board:
    """The real open board behind the app, never the lens it may hold."""
    if (getattr(app, "lens_tag", None) is not None
            and getattr(app, "_lens_home_board", None) is not None):
        return app._lens_home_board
    return app.board


def sources(app) -> list[tuple]:
    """Every active board in composition order: the open board first (its real
    object), then the other active boards in registry order (read now, safely).

    Returns `(entry_id, name, colour, board | None, state)` per board where
    `state` is `""`, `"missing"` or `"unreadable"`. An unlisted (`--open`)
    open board is first with entry id None and `boards.name_for(path)`.
    """
    open_board = _app_open_board(app)
    bid = getattr(app, "board_id", None)
    active = list(app.registry.active())
    open_entry = next((e for e in active if e.id == bid), None) if bid is not None else None
    out: list[tuple] = []
    if open_entry is not None:
        out.append((open_entry.id, open_entry.name, open_entry.color,
                    open_board, ""))
        rest = [e for e in active if e.id != open_entry.id]
    else:
        label = getattr(open_board, "label", None)
        colour = label[1] if isinstance(label, tuple) and len(label) == 2 else "pink"
        out.append((None, name_for(open_board.path), colour, open_board, ""))
        rest = [e for e in active if e.id != bid]
    for e in rest:
        board, state = None, ""
        try:
            loaded = _read_board_path(e.path)
            if isinstance(loaded, Board):
                board = loaded
            elif isinstance(loaded, dict):
                board = _board_from_raw(loaded, e.path)
            else:
                state = "unreadable"
        except FileNotFoundError:
            state = "missing"
        except (OSError, ValueError, TypeError, RecursionError):
            state = "unreadable"
        out.append((e.id, e.name, e.color, board, state))
    return out


def _open_task_count(board: Board, project: Project) -> int:
    n = 0
    for t in board.tasks:
        if t.project_id != project.id or t.archived:
            continue
        try:
            if board.is_done(t):
                continue
        except Exception:
            pass
        n += 1
    return n


def tag_rows(app_or_sources) -> list[TagRow]:
    """`* every board` first, then one row per tag by ascending code point."""
    if isinstance(app_or_sources, (list, tuple)):
        srcs = app_or_sources
    else:
        srcs = sources(app_or_sources)
    rows: dict[str | None, dict] = {
        None: {"boards": [], "projects": 0, "open": 0}}
    for src in srcs:
        _eid, name, colour, board, state = _unpack(src)
        if board is None or state in ("missing", "unreadable"):
            continue
        try:
            projects = list(board.projects)
        except Exception:
            continue
        contributed = False
        for p in projects:
            if getattr(p, "archived", False) is True:
                continue
            tags = project_tags(p)
            n_open = _open_task_count(board, p)
            for tag in [None] + list(tags):
                r = rows.setdefault(tag, {"boards": [], "projects": 0, "open": 0})
                if not any(b[0] == name for b in r["boards"]):
                    r["boards"].append((name, colour))
                r["projects"] += 1
                r["open"] += n_open
            contributed = True
        if contributed:
            pass
    order: list[str | None] = [None] + sorted(k for k in rows if k is not None)
    return [TagRow(k, tuple(rows[k]["boards"]), rows[k]["projects"],
                   rows[k]["open"]) for k in order]


def tag_notices(srcs) -> list[str]:
    """The missing/unreadable notice lines, in composition order."""
    out: list[str] = []
    for src in srcs:
        _eid, name, _colour, _board, state = _unpack(src)
        if state == "missing":
            out.append(f"{name}: file missing")
        elif state == "unreadable":
            out.append(f"{name}: file unreadable")
    return out


def lens_label(tag: str | None, boards: int, projects: int) -> tuple[str, str]:
    """`(<word> · <B> board(s) · <P> project(s), "lens")`."""
    word = "every board" if tag is None else f"# {tag}"
    bword = "board" if boards == 1 else "boards"
    pword = "project" if projects == 1 else "projects"
    return (f"{word} · {boards} {bword} · {projects} {pword}", "lens")


def _merge_phases(open_phases: list[str], other_phases: list[list[str]]) -> list[str]:
    merged = list(open_phases)
    if not merged:
        merged = list(DEFAULT_PHASES)
    for ph in other_phases:
        for name in ph[:-1]:
            if name not in merged:
                merged.insert(max(0, len(merged) - 1), name)
    return merged


class LensBoard(Board):
    """The composed lens: a `Board` whose `path`, `save`, `save_atomic` and
    `_serialized` delegate to the real open board. The open board's rows are
    the real objects; another board's are copies."""

    def __init__(self, projects, tasks, open_board: Board, phases,
                 *, label: tuple[str, str] | None = None,
                 tag: str | None = None, origins: dict | None = None,
                 board_calendars: dict | None = None):
        super().__init__(projects, tasks, open_board.path,
                         settings=open_board.settings, phases=phases,
                         _baseline=False)
        self.open_board = open_board
        self.origins = origins or {}
        self.board_calendars = dict(board_calendars) if board_calendars else {}
        self.tag = tag
        self.label = label
        self.people = getattr(open_board, "people", {})
        self.marks = getattr(open_board, "marks", {})

    def calendar_for(self, project_id: str | None):
        """The origin board's working-day calendar for `project_id` in this
        lens, or the live open board's calendar for own/unknown ids (I-10-2, B9-3)."""
        if project_id is not None:
            rec = self.origins.get(("project", project_id))
            if rec is not None and not rec.own:
                cal = self.board_calendars.get(rec.board_id)
                if cal is not None:
                    return cal
        return board_calendar(self.open_board)

    def log_next(self, records=(), undo: bool = False) -> None:
        """Delegate queued history records and undo mark to the real open
        board so `save`/`save_atomic` writes them (E5-B9-2, B9-5)."""
        self.open_board.log_next(records, undo=undo)

    def _serialized(self) -> str:
        return self.open_board._serialized()

    def save(self) -> None:
        return self.open_board.save()

    def save_atomic(self) -> None:
        return self.open_board.save_atomic()

    def add_task(self, task: Task) -> None:
        self.open_board.add_task(task)
        if task not in self.tasks:
            self.tasks.append(task)

    def delete_task(self, tid: str, *, atomic: bool = False) -> None:
        if any(t.id == tid for t in self.open_board.tasks):
            self.open_board.delete_task(tid, atomic=atomic)
        self.tasks = [t for t in self.tasks if t.id != tid]

    def delete_project(self, pid: str) -> None:
        if any(p.id == pid for p in self.open_board.projects):
            self.open_board.delete_project(pid)
        self.projects = [p for p in self.projects if p.id != pid]

    def set_task_phase(self, task: Task, phase: str, today=None) -> bool:
        return self.open_board.set_task_phase(task, phase, today)


def compose(srcs, open_board_id, tag: str | None) -> LensBoard:
    """Compose the lens from readable sources in composition order."""
    src_list = list(srcs)
    open_index = None
    for i, src in enumerate(src_list):
        _eid, _n, _c, board, state = _unpack(src)
        if board is None or state in ("missing", "unreadable"):
            continue
        if open_board_id is None:
            if _eid is None:
                open_index = i
                break
        elif _eid == open_board_id:
            open_index = i
            break
    if open_index is None:
        open_index = next((i for i, src in enumerate(src_list)
                           if _unpack(src)[3] is not None
                           and _unpack(src)[4] not in ("missing", "unreadable")),
                          None)
    open_board = _unpack(src_list[open_index])[3] if open_index is not None else None
    if open_board is None:
        # Degenerate: no readable source at all. Keep a valid lens board.
        open_board = Board([], [], Path("board.json"), _baseline=False)
    open_phases = list(open_board.phases) if open_board.phases else list(DEFAULT_PHASES)
    open_last = open_phases[-1] if open_phases else None
    other_phases: list[list[str]] = []
    for i, src in enumerate(src_list):
        if i == open_index:
            continue
        _eid, _n, _c, board, state = _unpack(src)
        if board is None or state in ("missing", "unreadable"):
            continue
        other_phases.append(list(board.phases))
    merged = _merge_phases(open_phases, other_phases)

    projects: list[Project] = []
    tasks: list[Task] = []
    origins: dict[tuple[str, str], Origin] = {}
    board_calendars: dict = {}
    contributing = 0
    for i, src in enumerate(src_list):
        entry_id, name, colour, board, state = _unpack(src)
        if board is None or state in ("missing", "unreadable"):
            continue
        board_calendars[entry_id] = board_calendar(board)
        own = (i == open_index) or (board is open_board
                                    and open_board_id is not None
                                    and entry_id == open_board_id)
        remap: dict[str, str] = {}
        board_projects = []
        for p in board.projects:
            if getattr(p, "archived", False) is True:
                continue
            if tag is not None and tag not in project_tags(p):
                continue
            q = p if own else copy.copy(p)
            if not own:
                q.id = f"{entry_id}:{p.id}"
            remap[p.id] = q.id
            board_projects.append(q)
            origins[("project", q.id)] = Origin(entry_id, name, colour, own, p.id)
        if board_projects:
            contributing += 1
            projects.extend(board_projects)
        for t in board.tasks:
            if t.project_id not in remap:
                continue
            if own:
                u = t
            else:
                u = copy.copy(t)
                u.id = f"{entry_id}:{t.id}"
                u.project_id = remap[t.project_id]
                u.depends_on = [f"{entry_id}:{x}" for x in t.depends_on]
                try:
                    if (open_last is not None and board.phases
                            and t.phase == board.phases[-1]):
                        u.phase = open_last
                except Exception:
                    pass
            tasks.append(u)
            origins[("task", u.id)] = Origin(entry_id, name, colour, own, t.id)
    label = lens_label(tag, contributing, len(projects))
    return LensBoard(projects, tasks, open_board, merged,
                     label=label, tag=tag, origins=origins,
                     board_calendars=board_calendars)


def origin(lens, item) -> Origin | None:
    """The `Origin` of a lens project/task, or None outside a lens / not in it."""
    if not isinstance(lens, LensBoard) or item is None:
        return None
    iid = getattr(item, "id", None)
    if iid is None:
        return None
    kinds = ("task", "project") if isinstance(item, Task) else \
        ("project", "task") if isinstance(item, Project) else ("task", "project")
    for kind in kinds:
        rec = lens.origins.get((kind, iid))
        if rec is not None:
            return rec
    return None
