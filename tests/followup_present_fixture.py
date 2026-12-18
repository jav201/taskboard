"""Shared seams for incG4's tests (batch 2026-12-17-batch-03 · US-5704): the follow-up
notice at start, and the entries shown / hidden in the presentation `R` and its HTML deck.

Every expected value is read from `incG4/examples/examples.json` (`EX`), never retyped.
The fixture INPUTS (Fixture G's four projects and their stages and entries, Fixture P,
the hostile / control / wide / backslash projects, the 10-roadblock and long-notice rows,
the no-write probe's deep boards) are read from the committed examples script itself:
its top-level definitions are extracted with `ast` and only those literal definitions
run, so an input is never retyped either. The tasks are this file's own inputs (the
examples hold none): the presentation needs a few open tasks to draw its field.

Boards are raw JSON files under `tmp_path` (the suite's conftest fakes `Path.home`). The
new product seams (`app.followup_notice_lines`, `app.read_board_quiet`, `app.notice_lanes`,
`TaskboardApp._notify_followups`, `views.present_entries_block`, `views.present_entry_row`,
`views.present_entries_data`, `report_deck._entries`, the `entries=` keyword of
`render_present`/`render_present_all`, the `e`/`E` row) are reached lazily inside the
tests (`need`), so the suite collects on the base tree and each node fails RED alone.

`SHIPPED` (`present_entries_shipped.json`) holds frames and key pairs computed ONCE on
the base tree (`python tests/followup_present_fixture.py --write-shipped`, refused on a
tree whose `render_present` takes `entries`): the shipped oracle LLR-5736.1 compares the
hidden frame with, and the base key pairs LLR-5739.1 compares with.

No real clipboard is ever read or written (`no_clipboard`, autouse wherever imported).
"""
from __future__ import annotations

import ast
import copy
import hashlib
import importlib
import inspect
import json
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import NamedTuple

import pytest

_REPO = Path(__file__).resolve().parents[1]
INC = _REPO / ".dev-flow" / "2026-12-17-batch-03" / "incG4"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))
SCRIPT = INC / "examples" / "compute_examples.py"
SHIPPED_PATH = Path(__file__).with_name("present_entries_shipped.json")

TODAY = date.fromisoformat(EX["today"])
WIDTHS = tuple(EX["widths"])
NOTICE_TITLE_RE = re.compile(r"^\d+ roadblocks? without follow-up$")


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


def takes_entries(fn) -> None:
    """`render_present` / `render_present_all` must take the `entries` keyword."""
    assert "entries" in inspect.signature(fn).parameters, f"{fn.__name__} takes no `entries`"


# --------------------------------------------------------------------------- #
# the committed inputs, read from the examples script (never retyped)
# --------------------------------------------------------------------------- #
_TREE = ast.parse(SCRIPT.read_text(encoding="utf-8"))
_CLASSES = {"Stage", "Entry", "Roadblock", "ProjectFx", "BoardFx"}
_FUNCS = {"S", "E", "_nest"}
_INPUT_NAMES = {"PORTAL", "APP", "CAMPAIGN", "SUPPORT", "DEV", "COM", "OPS", "LANES",
                "SMALL_P1", "SMALL_P2", "SMALL_BOARD", "MANY_ROWS", "LONG", "HOSTILE_TEXT",
                "HOSTILE_PROJECT", "BS_TEXT", "_bs_stages", "_bs_project", "CONTROL_TEXT",
                "_control_project", "WIDE_TEXT", "_wide_project", "NEXTLESS", "NEXTBAD",
                "_good_project", "_deep1000", "_deep40"}


def _inputs() -> dict:
    keep = []
    for node in _TREE.body:
        if isinstance(node, ast.ClassDef) and node.name in _CLASSES:
            keep.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name in _FUNCS:
            keep.append(node)
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name) and node.targets[0].id in _INPUT_NAMES):
            keep.append(node)
    ns: dict = {"__name__": "incg4_example_inputs", "NamedTuple": NamedTuple,
                "dataclass": dataclass}
    sys.modules.setdefault("incg4_example_inputs", type(sys)("incg4_example_inputs"))
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(SCRIPT), "exec"), ns)
    missing = (_INPUT_NAMES | _CLASSES | _FUNCS) - set(ns)
    assert not missing, f"the examples script no longer defines {sorted(missing)}"
    return ns


FX = _inputs()
PORTAL, APP, CAMPAIGN, SUPPORT = FX["PORTAL"], FX["APP"], FX["CAMPAIGN"], FX["SUPPORT"]
SMALL_P1, SMALL_P2 = FX["SMALL_P1"], FX["SMALL_P2"]
LANES = FX["LANES"]                       # (id, name, colour, BoardFx | None, state)

# this file's own inputs: a few open tasks per project (the examples hold none)
TASKS = {
    "p-portal": [("t-pagos", "Pasarela de pagos", "Doing", "2026-12-07", "2026-12-21"),
                 ("t-sso", "Login con SSO", "Doing", "2026-12-16", "2026-12-22"),
                 ("t-carga", "Pruebas de carga", "Backlog", "2026-12-18", "2026-12-23")],
    "p-app": [("t-push", "Notificaciones push", "Doing", "2026-12-10", "2026-12-22")],
    "c-q4": [("t-cierre", "Informe de cierre", "Doing", "2026-12-14", "2026-12-19")],
    "o-acme": [("t-mesa", "Mesa de ayuda", "Doing", "2026-12-14", "2027-01-29")],
    "sp1": [("sp-pagos", "Pasarela de pagos", "Doing", "2026-12-07", "2026-12-21")],
    "sp2": [("sp-push", "Notificaciones push", "Doing", "2026-12-10", "2026-12-22")],
    "hp": [("t-hp", "Tarea", "Doing", "2026-12-14", "2026-12-18")],
    "p-bare": [("t-bare", "Tarea sin entradas", "Doing", "2026-12-14", "2026-12-18")],
}
CURSOR = "t-pagos"                          # Fixture G view 1's cursor (LLR-5736.2)
PHASES = ["Backlog", "Doing", "Review", "Done"]
COLOURS = {"p-portal": "sky", "p-app": "pink", "c-q4": "lime", "o-acme": "violet",
           "sp1": "sky", "sp2": "pink"}


# --------------------------------------------------------------------------- #
# frozen today, no clipboard
# --------------------------------------------------------------------------- #
class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


_DATED = ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
          "taskboard.dates", "taskboard.strip", "taskboard.entries", "taskboard.report_html",
          "taskboard.report_deck", "taskboard.report")


@pytest.fixture
def frozen(monkeypatch):
    """`date.today()` is the examples' Thursday in every module that reads it."""
    for name in _DATED:
        mod = importlib.import_module(name)
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", _Today)
    return TODAY


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """Rule 4: the operator's clipboard is never touched; every seam records its calls."""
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
# boards on disk
# --------------------------------------------------------------------------- #
def settings() -> dict:
    from taskboard.app import RENUMBER_NOTICE_KEY
    from taskboard.models import LINKS_MIGRATION, MILESTONES_MIGRATION
    return {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
            RENUMBER_NOTICE_KEY: True,
            "calendar": {"weekend": [5, 6], "countries": ["MX", "US"]}}


def entry_rec(e) -> dict:
    rec = dict(e._asdict())
    rec["stakeholders"] = list(rec["stakeholders"])
    return rec


def project_rec(p, *, entries="keep", show=True) -> dict:
    """A board-file project record from one of the examples' `ProjectFx`. `entries`:
    "keep" writes its stored entries, None writes no key, anything else verbatim."""
    rec = {"id": p.id, "name": p.name, "color": COLOURS.get(p.id, "sky"),
           "status": "on_track",
           "stages": [{"id": s.id, "name": s.name, "start": s.start, "end": s.end,
                       "state": s.state} for s in p.stages]}
    if entries == "keep":
        if p.entries:
            rec["entries"] = [entry_rec(e) for e in p.entries]
    elif entries is not None:
        rec["entries"] = copy.deepcopy(entries)
    if not show:
        rec["show_in_present"] = False
    return rec


def task_recs(pids) -> list[dict]:
    return [{"id": tid, "title": title, "project_id": pid, "phase": phase,
             "start_date": start, "due_date": due}
            for pid in pids for tid, title, phase, start, due in TASKS.get(pid, [])]


def write_board(path: Path, projects: list[dict]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pids = [p["id"] for p in projects]
    data = {"phases": PHASES, "projects": projects, "tasks": task_recs(pids),
            "settings": settings()}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def board_fx_path(root: Path, bid: str) -> Path:
    return Path(root) / "boards" / bid / "board.json"


def write_fx_board(root: Path, bid: str, board_fx, *, drop=(), extra_projects=()) -> Path:
    """One of the examples' `BoardFx` as a board file; `drop` leaves those entry ids out."""
    recs = []
    for p in board_fx.projects:
        rec = project_rec(p)
        if drop and "entries" in rec:
            rec["entries"] = [e for e in rec["entries"] if e["id"] not in drop]
        recs.append(rec)
    return write_board(board_fx_path(root, bid), recs + list(extra_projects))


SILENT_IDS = ("e4", "e4f1", "e4f2", "o-e2")      # Fixture G's two silent roadblocks


def write_registry(root: Path, entries: list[tuple], last: str) -> Path:
    """`<root>/boards.json` for `(id, name, colour, path)` entries, in that order."""
    data = {"version": 1, "last": last,
            "boards": [{"id": bid, "name": name, "color": colour, "path": str(path),
                        "last_opened": "2026-12-17T09:00", "archived": False}
                       for bid, name, colour, path in entries]}
    reg = Path(root) / "boards.json"
    reg.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return reg


def fixture_g(root: Path, *, silent: bool = True, lanes=None, unreadable_text="{ not json",
              extra=()) -> dict:
    """Fixture G on disk: the examples' LANES in registry order (Desarrollo, Comercial,
    Operación, the unreadable Calidad, the missing Legal), plus `extra` lanes
    `(id, name, colour, path)` appended. `silent=False` drops the two silent roadblocks."""
    from taskboard.boards import Registry
    root = Path(root)
    entries, paths = [], {}
    for bid, name, colour, board_fx, state in (LANES if lanes is None else lanes):
        path = board_fx_path(root, bid)
        if board_fx is not None:
            write_fx_board(root, bid, board_fx, drop=() if silent else SILENT_IDS)
        elif state == "file unreadable":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(unreadable_text, encoding="utf-8")
        entries.append((bid, name, colour, path))
        paths[bid] = path
    for bid, name, colour, path in extra:
        entries.append((bid, name, colour, path))
        paths[bid] = Path(path)
    open_id = entries[0][0]
    reg_path = write_registry(root, entries, open_id)
    registry = Registry.load(reg_path, paths[open_id])
    return {"root": root, "paths": paths, "reg_path": reg_path, "registry": registry,
            "open": paths[open_id]}


def fixture_g_app(root: Path, **kw):
    from taskboard.app import TaskboardApp
    built = fixture_g(root, **kw)
    app = TaskboardApp(board_path=str(built["open"]), registry=built["registry"],
                       team_sync_interval=1e9)
    return app, built


def single_app(path: Path, projects: list[dict]):
    """An app on ONE board (no registry): no home, its start runs at mount."""
    from taskboard.app import TaskboardApp
    write_board(path, projects)
    return TaskboardApp(board_path=str(path), team_sync_interval=1e9)


def dev_board(path: Path, *, portal_entries="keep", app_show=True) -> Path:
    """Fixture G's Desarrollo board: Portal Acme (its eleven entries) and App móvil."""
    return write_board(path, [project_rec(PORTAL, entries=portal_entries),
                              project_rec(APP, show=app_show)])


def small_board(path: Path, *, app_show=True) -> Path:
    """Fixture P: the small two-project board for view 3."""
    return write_board(path, [project_rec(SMALL_P1), project_rec(SMALL_P2, show=app_show)])


def load(path: Path):
    from taskboard.models import Board
    return Board.load(path)


def snapshot(root: Path) -> dict:
    """Every file under `root`: its bytes' digest and its mtime (ns)."""
    out = {}
    for p in sorted(Path(root).rglob("*")):
        if p.is_file():
            out[str(p.relative_to(root))] = (hashlib.sha256(p.read_bytes()).hexdigest(),
                                             p.stat().st_mtime_ns)
    return out


# --------------------------------------------------------------------------- #
# the app and the pilot
# --------------------------------------------------------------------------- #
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for k in keys:
        await pilot.press(k)
        await settle(pilot, 2)


def followup_toasts(app) -> list:
    return [n for n in app._notifications if NOTICE_TITLE_RE.match(str(n.title))]


def present_screen(app):
    return next(s for s in reversed(app.screen_stack) if type(s).__name__ == "PresentScreen")


def painted(app):
    """The `#present-frame` Text the PresentScreen paints."""
    return present_screen(app).query_one("#present-frame").content


def painted_lines(app) -> list[str]:
    return painted(app).plain.split("\n")


def painted_hint(app) -> str:
    return present_screen(app).query_one("#present-hint").content.plain


async def open_present(pilot, *, task: str | None = CURSOR) -> None:
    """Leave the home if it opened, select `task` and press `R`."""
    await settle(pilot)
    if type(pilot.app.screen).__name__ == "BoardsHome":
        await press(pilot, "escape")
    assert type(pilot.app.screen).__name__ != "BoardsHome"
    if task is not None:
        pilot.app.selected_task_id = task
    await press(pilot, "R")
    assert type(pilot.app.screen).__name__ == "PresentScreen"


LOG_HEAD = "── LOG"                         # the rule's first cells (entries.rule)
assert EX["entries"]["rule"].startswith(LOG_HEAD)


def log_block_at(lines: list[str]) -> int | None:
    """The index of the LOG rule in a frame, None when there is none."""
    return next((i for i, ln in enumerate(lines) if ln.startswith(LOG_HEAD)), None)


def paint(lines: list[str], width: int) -> list[str]:
    """Markup lines as painted (the one Text seam `views.to_text`)."""
    from taskboard import views
    return views.to_text(list(lines), len(lines), width).plain.split("\n")


def frame_record(text) -> dict:
    """A frame as the shipped oracle holds it: its plain rows and its spans."""
    return {"plain": text.plain.split("\n"),
            "spans": [[s.start, s.end, str(s.style)] for s in text.spans]}


# --------------------------------------------------------------------------- #
# the hint rows (LLR-5734.4), computed from the committed wordings
# --------------------------------------------------------------------------- #
HELP = "  ? keys"
N2, N1 = "1 gantt  2 split  3 all  ", "1 gantt 2 split 3 all "
_SHIPPED_ALL = {   # the shipped view-3 wordings (app.PresentScreen._keys_hint on base)
    "all-rail": {"long": N2 + "⇥ next · ↑↓ move · ←→ rail/timeline · ␣ hide · ⇧↑↓/K J reorder"
                              " · enter fold · a show all · x export · esc leave",
                 "middle": N2 + "⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all · x · esc",
                 "compact": N1 + "⇥ ↑↓ ←→ ␣ K J enter a x esc",
                 "esc": N1 + "esc"},
    "all": {"long": N2 + "⇥ next · ←→ ↑↓ move · ␣ hide · ⇧↑↓/K J reorder · enter fold"
                         " · a show all · x export · esc leave",
            "middle": N2 + "⇥ · ←→ ↑↓ · ␣ hide · K J order · enter fold · a all · x · esc",
            "compact": N1 + "⇥ ←→ ↑↓ ␣ K J enter a x esc",
            "esc": N1 + "esc"},
}


def _amend(s: str) -> str:
    """The amended canon rule (LLR-1803.2 … row): `· e entries` after `a show all` /
    `a all`, and `e` before `x` in the compact wording."""
    s = s.replace("a show all · ", "a show all · e entries · ")
    s = s.replace("a all · ", "a all · e entries · ")
    return s.replace("enter a x esc", "enter a e x esc").replace("␣ x esc", "␣ e x esc")


def hint_wordings(view: str) -> dict:
    """The amended wordings, tier → plain text without the tail and `? keys`:
    views 1/2 straight from `hints.narrow_rebaseline.wordings`; view 3 (`all`,
    `all-rail`) by the amended rule over the shipped literals, self-checked
    against the committed `hints.all.<w>.plain` rows."""
    if view in ("gantt", "split"):
        return ex("hints", "narrow_rebaseline", "wordings", view)
    out = {t: _amend(s) for t, s in _SHIPPED_ALL[view].items()}
    if view == "all-rail":
        assert out["long"] + HELP == EX["hints"]["all"]["196"]["plain"]
        assert out["middle"] + HELP == EX["hints"]["all"]["118"]["plain"]
    else:
        assert out["compact"] + HELP == EX["hints"]["all"]["80"]["plain"]
    return out


def expected_hint(view: str, w: int, hidden: int = 0) -> str:
    """The shipped first-fits rule over the amended wordings, in display cells: the
    first wording (longest first) whose text, tail and `? keys` fit `w - 2` cells,
    else the last cut with `…`; below 36 only `esc leave` and the count."""
    from taskboard import views
    room = w - 2
    if room <= 0:
        return ""
    if w < views.PRESENT_MIN_WIDTH:
        s = "esc leave" + (f" · {hidden} hidden" if hidden else "")
        return s if views.vis(s) <= room else views.clip(s, room)
    key = ("all-rail" if w >= views.PRESENT_RAIL_MIN else "all") if view == "all" else view
    tail = f" · u {hidden} hidden" if hidden else ""
    words = hint_wordings(key)
    order = [t for t in ("long", "middle", "short", "compact", "esc") if t in words]
    chosen = next((t for t in order if views.vis(words[t] + tail + HELP) <= room), order[-1])
    s = words[chosen] + tail
    cut = room - views.vis(HELP)
    return (s if views.vis(s) <= cut else views.clip(s, max(0, cut))) + HELP


# --------------------------------------------------------------------------- #
# the shipped oracle (computed once on base)
# --------------------------------------------------------------------------- #
SHIPPED = json.loads(SHIPPED_PATH.read_text(encoding="utf-8")) if SHIPPED_PATH.exists() else {}
FRAME_H = 29                    # the frame's rows at 118x30 (one row is the hint)


def _pairs(bindings) -> list[list[str]]:
    return sorted([k.strip(), b.action] for b in bindings for k in b.key.split(","))


def write_shipped(root: Path) -> dict:
    """The shipped frames (views gantt / split / all at 118x29 and 80x23 on Fixture G's
    Desarrollo and Fixture P) and the shipped app/presentation key pairs. Base only."""
    from taskboard import keymap, views
    from taskboard.app import PresentScreen, TaskboardApp
    assert "entries" not in inspect.signature(views.render_present).parameters, \
        "the shipped oracle is written on the BASE tree only"
    out = {"frames": {}, "app_pairs": _pairs(TaskboardApp.BINDINGS),
           "present_pairs": _pairs(PresentScreen.BINDINGS),
           "keymap": sorted([k.keys, k.action] for k in keymap.KEYMAP)}
    g = load(dev_board(root / "g.json"))
    p = load(small_board(root / "p.json"))
    for w, h in ((118, FRAME_H), (80, 23)):
        for view in ("gantt", "split"):
            out["frames"][f"G:{view}:{w}x{h}"] = frame_record(
                views.render_present(g, "p-portal", CURSOR, TODAY, w, h, view, 0))
        for name, board, cur in (("G", g, ("proj", "p-portal")), ("P", p, ("proj", "sp1"))):
            for rail in (False, True):
                out["frames"][f"{name}:all:{w}x{h}:rail={rail}"] = frame_record(
                    views.render_present_all(board, cur, TODAY, w, h, frozenset(), rail).frame)
    return out


if __name__ == "__main__" and "--write-shipped" in sys.argv:
    import tempfile
    for _name in _DATED:                       # the frames are drawn as of TODAY
        _mod = importlib.import_module(_name)
        if hasattr(_mod, "date"):
            _mod.date = _Today
    print("taskboard:", importlib.import_module("taskboard").__file__)
    with tempfile.TemporaryDirectory() as tmp:
        data = write_shipped(Path(tmp))
    SHIPPED_PATH.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                            encoding="utf-8")
    print(f"wrote {SHIPPED_PATH}")
