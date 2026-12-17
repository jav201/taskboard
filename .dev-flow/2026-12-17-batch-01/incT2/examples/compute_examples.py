"""Compute the kanban project-order examples quoted in incT2/01-requirements.md.

Mirrors the increment's pinned interface I-T2-1 (`Board.move_project`) and the
E1 rulings recorded in 01-requirements.md:

* a move swaps the selected project's place in `board.projects` with the
  nearest preceding / following NON-ARCHIVED project; archived projects keep
  their places (and their order relative to each other);
* an unknown, non-str or archived `project_id`, an end, an Inbox card (no
  project) or a missing selection moves nothing and returns False;
* the presentation order (`models.present_order`) and every `present_rank`
  stay untouched;
* each successful move pushes one undo entry carrying the pre-move project
  order; `u` restores it;
* the exact outcome / refusal / undo / save-failure notices, built from the
  pinned templates and the fixture's project names.

Nothing under `taskboard/` is edited: the script imports the shipped `models`
(and `keymap` for the presentation's own K/J seat) and keeps the proposed
move algorithm locally, because `Board.move_project` is this increment's new
symbol. The fixture board lives in a temporary folder; HOME is forced to a
throwaway directory before any `taskboard` import.

Run from the repository root with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-01/incT2/examples/compute_examples.py`
(the paths are resolved from this file).
"""
import json
import os
import sys
import tempfile
from pathlib import Path

_HOME = tempfile.mkdtemp(prefix="inct2-examples-")
os.environ["HOME"] = _HOME
os.environ["USERPROFILE"] = _HOME
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from taskboard import keymap as keymap_module        # noqa: E402
from taskboard import models                          # noqa: E402
from taskboard import views                           # noqa: E402
from taskboard.models import Board, Project, Task     # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="inct2-fixture-"))
TODAY = "2026-12-17"                                  # the batch's date


# --------------------------------------------------------------------------- #
# the fixture board (in memory; never written outside TMP)
# --------------------------------------------------------------------------- #
def projects(*, ranks: bool = False) -> list[Project]:
    vals = {
        "p-portal": ("Portal Acme", "blue", False, None),
        "p-app": ("App móvil", "pink", False, 1 if ranks else None),
        "p-old": ("Legacy", "dim", True, None),
        "p-ingest": ("Ingest de datos", "indigo", False, 3 if ranks else None),
        "p-infra": ("Infra", "green", False, 0 if ranks else None),
    }
    if ranks:
        vals["p-portal"] = ("Portal Acme", "blue", False, 2)
    return [Project(name=n, color=c, archived=a, present_rank=r, id=pid)
            for pid, (n, c, a, r) in vals.items()]


def make_board(*, ranks: bool = False, save: bool = True) -> Board:
    ps = projects(ranks=ranks)
    ts = [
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
    b = Board(ps, ts, TMP / ("board-ranks.json" if ranks else "board.json"),
              phases=["Backlog", "Doing", "Done"])
    if save:
        b.save_atomic()
    return b


def ids(board: Board) -> list[str]:
    return [p.id for p in board.projects]


# --------------------------------------------------------------------------- #
# the ruled move (I-T2-1), mirrored locally until Board.move_project ships
# --------------------------------------------------------------------------- #
def move_project(board: Board, project_id, delta: int) -> bool:
    project = next((p for p in board.projects if p.id == project_id), None)
    if project is None or project.archived:
        return False
    shown = [p for p in board.projects if not p.archived]
    i = next(k for k, p in enumerate(shown) if p is project)
    j = i + delta
    if j < 0 or j >= len(shown):
        return False
    other = shown[j]
    a = next(k for k, p in enumerate(board.projects) if p is project)
    b = next(k for k, p in enumerate(board.projects) if p is other)
    board.projects[a], board.projects[b] = board.projects[b], board.projects[a]
    return True


def archived_positions(board: Board) -> dict:
    return {p.id: i for i, p in enumerate(board.projects) if p.archived}


def name_of(board: Board, pid: str) -> str:
    p = board.project_by_id(pid)
    return p.name if p is not None else "Inbox"


# --------------------------------------------------------------------------- #
# the pinned notice templates (the requirements quote these definitions)
# --------------------------------------------------------------------------- #
def outcome(project: str, direction: str) -> str:
    return (f"{project} moved {direction} — the kanban, the gantt and the lanes "
            f"keep this order; the presentation keeps its own (K J there) · u undo")


MSG_TOP = "{project} is already first."
MSG_BOTTOM = "{project} is already last."
MSG_INBOX = "Inbox tasks have no project to move."
MSG_NONE = "No card selected."
MSG_ARCHIVED = "{project} is archived — an archived project keeps its place."
MSG_GROUP = "Project order moves in the project grouping — press g."
MSG_UNDO = "Project order undone — the projects are back as they were."
MSG_SAVE = "The project order could not be saved: {reason}."


b = make_board()
INITIAL = ids(b)
NAMES = {p.id: p.name for p in b.projects}

o = {
    "fixture": {
        "order": INITIAL,
        "names": NAMES,
        "non_archived": [p.id for p in b.projects if not p.archived],
        "archived": [p.id for p in b.projects if p.archived],
        "selected_task": "t-app-1",
        "selected_project": "p-app",
    },
}

# --- successful moves ------------------------------------------------------ #
b = make_board()
assert move_project(b, "p-app", -1)
o["orders"] = {"initial": INITIAL, "app_up": ids(b)}
assert ids(b) == ["p-app", "p-portal", "p-old", "p-ingest", "p-infra"]
assert archived_positions(b) == {"p-old": 2}

b = make_board()
assert move_project(b, "p-app", 1)
o["orders"]["app_down"] = ids(b)
assert ids(b) == ["p-portal", "p-ingest", "p-old", "p-app", "p-infra"]

b = make_board()
assert move_project(b, "p-ingest", -1)          # crosses the archived project
o["orders"]["ingest_up_crosses_archived"] = ids(b)
assert ids(b) == ["p-portal", "p-ingest", "p-old", "p-app", "p-infra"]
assert archived_positions(b) == {"p-old": 2}

b = make_board()
assert move_project(b, "p-portal", 1)           # the high-band card's project
o["orders"]["portal_down"] = ids(b)
assert ids(b) == ["p-app", "p-portal", "p-old", "p-ingest", "p-infra"]

b = make_board()
assert move_project(b, "p-portal", 1)
assert move_project(b, "p-portal", 1)
o["orders"]["portal_down_twice"] = ids(b)
assert ids(b) == ["p-app", "p-ingest", "p-old", "p-portal", "p-infra"]

# two moves then two undos, one undo entry per move
b = make_board()
stack = []
def move_and_push(board, pid, delta):
    before = ids(board)
    ok = move_project(board, pid, delta)
    if ok:
        stack.append(before)
    return ok

assert move_and_push(b, "p-app", -1)
st1 = ids(b)
assert move_and_push(b, "p-portal", 1)
st2 = ids(b)
restored = []
for _ in range(2):
    want = stack.pop()
    by_id = {p.id: p for p in b.projects}
    ordered = [by_id[i] for i in want if i in by_id]
    ordered += [p for p in b.projects if p.id not in want]
    b.projects = ordered
    restored.append(ids(b))
o["undo"] = {
    "after_first": st1,
    "after_second": st2,
    "one_undo": restored[0],
    "two_undos": restored[1],
    "initial": INITIAL,
}
assert restored[0] == st1 and restored[1] == INITIAL

# undo when the board's members changed since the move
b = make_board()
(stack := []).append(ids(b))
assert move_project(b, "p-app", -1)
b.projects = [p for p in b.projects if p.id != "p-ingest"]
b.projects.append(Project(name="Nueva", id="p-new"))
current_before_undo = ids(b)
want = stack.pop()
by_id = {p.id: p for p in b.projects}
ordered = [by_id[i] for i in want if i in by_id]
ordered += [p for p in b.projects if p.id not in want]
b.projects = ordered
o["undo"]["stale"] = {
    "recorded": want,
    "after_change": current_before_undo,
    "restored": ids(b),
}
assert o["undo"]["stale"]["after_change"] == ["p-app", "p-portal", "p-old", "p-infra", "p-new"]
assert o["undo"]["stale"]["restored"] == ["p-portal", "p-app", "p-old", "p-infra", "p-new"]

# --- archived project place ------------------------------------------------ #
b = make_board()
assert move_project(b, "p-app", -1)
o["archived_places"] = {
    "before": {p.id: i for i, p in enumerate(make_board().projects) if p.archived},
    "after_app_up": archived_positions(b),
}
assert o["archived_places"]["before"] == o["archived_places"]["after_app_up"] == {"p-old": 2}

# two archived projects keep their positions and their order relative to each other
pair = [Project(name="Arch One", id="a-1"), Project(name="Arch Two", id="a-2"),
        Project(name="One", id="p-1"), Project(name="Two", id="p-2"),
        Project(name="Three", id="p-3")]
pair = [pair[2], pair[0], pair[3], pair[1], pair[4]]
pair[0].archived = False
pair[1].archived = True
pair[2].archived = False
pair[3].archived = True
pair[4].archived = False
bp = Board(pair, [], TMP / "pair.json")
pair_before = ids(bp)
archived_before = archived_positions(bp)
assert move_project(bp, "p-3", -1)              # crosses Arch Two and Two
o["archived_pair"] = {
    "before": pair_before,
    "after": ids(bp),
    "archived_before": archived_before,
    "archived_after": archived_positions(bp),
}
assert o["archived_pair"]["after"] == ["p-1", "a-1", "p-3", "a-2", "p-2"]
assert o["archived_pair"]["archived_before"] == o["archived_pair"]["archived_after"] \
    == {"a-1": 1, "a-2": 3}

# --- presentation keeps its own order -------------------------------------- #
b = make_board(ranks=True)
ranks_before = {p.id: p.present_rank for p in b.projects}
present_before = [p.id for p in models.present_order(b)]
assert move_project(b, "p-app", -1)
ranks_after = {p.id: p.present_rank for p in b.projects}
present_after = [p.id for p in models.present_order(b)]
o["present"] = {
    "ranks_before": ranks_before,
    "ranks_after": ranks_after,
    "order_before": present_before,
    "order_after": present_after,
    "board_order_after": ids(b),
}
assert ranks_before == ranks_after
assert present_before == present_after == ["p-infra", "p-app", "p-portal", "p-ingest"]
assert o["present"]["board_order_after"] == ["p-app", "p-portal", "p-old", "p-ingest", "p-infra"]

# --- notices --------------------------------------------------------------- #
o["messages"] = {
    "outcome_up": outcome(NAMES["p-app"], "up"),
    "outcome_down": outcome(NAMES["p-app"], "down"),
    "top": MSG_TOP.format(project=NAMES["p-portal"]),
    "bottom": MSG_BOTTOM.format(project=NAMES["p-infra"]),
    "inbox": MSG_INBOX,
    "none": MSG_NONE,
    "archived": MSG_ARCHIVED.format(project=NAMES["p-old"]),
    "group": MSG_GROUP,
    "undo": MSG_UNDO,
    "save_failed": MSG_SAVE.format(reason="denied"),
}

# --- refusals and the hostile ids ------------------------------------------ #
def refusal(pid, delta):
    bb = make_board()
    before = ids(bb)
    ok = move_project(bb, pid, delta)
    return {"project_id": pid, "delta": delta, "ok": ok,
            "order": ids(bb), "unchanged": ids(bb) == before}

o["refusals"] = {
    "top": refusal("p-portal", -1),
    "bottom": refusal("p-infra", 1),
    "inbox": refusal(None, -1),
    "missing": refusal("p-ghost", -1),
    "archived": refusal("p-old", -1),
    "archived_down": refusal("p-old", 1),
}
o["hostile_ids"] = [refusal(x, -1) for x in (None, 7, ["x"], {"x": 1}, "missing", "p-old")]
assert all(not r["ok"] and r["unchanged"] for r in o["hostile_ids"])
assert not o["refusals"]["top"]["ok"] and o["refusals"]["top"]["unchanged"]
assert not o["refusals"]["bottom"]["ok"] and o["refusals"]["bottom"]["unchanged"]
assert not o["refusals"]["inbox"]["ok"] and not o["refusals"]["missing"]["ok"]
assert not o["refusals"]["archived"]["ok"] and not o["refusals"]["archived_down"]["ok"]

# --- cards: what "the selected card's project" resolves to ----------------- #
b = make_board()
cards = {
    "open_card": "t-app-1",
    "done_rail_title": "t-app-done",
    "high_band_card": "t-portal-high",
    "archived_task_in_active_project": "t-app-archived",
    "matrix_row": "t-app-1",
    "lanes_card": "t-app-1",
    "inbox_task": "t-inbox",
    "ghost_project_task": "t-ghost",
    "archived_project_task": "t-old-1",
}
resolved = {}
for kind, tid in cards.items():
    t = b.task_by_id(tid)
    p = b.project_by_id(t.project_id) if t is not None else None
    resolved[kind] = {"task": tid, "project": p.id if p else None,
                      "project_name": p.name if p else None,
                      "refusal": None if p else MSG_INBOX}
resolved["archived_project_task"]["refusal"] = MSG_ARCHIVED.format(project="Legacy")
o["cards"] = resolved

# high-band card belongs to its project: moving Portal down from the high band
b = make_board()
assert b.project_by_id(b.task_by_id("t-portal-high").project_id).id == "p-portal"
assert move_project(b, "p-portal", 1)
o["high_band"] = {"selected_task": "t-portal-high", "project": "p-portal",
                  "order_after": ids(b), "message": outcome(NAMES["p-portal"], "down")}
assert o["high_band"]["order_after"] == ["p-app", "p-portal", "p-old", "p-ingest", "p-infra"]

# a done-rail title keeps the selection on the same task after the move
b = make_board()
assert move_project(b, "p-app", -1)
o["selection"] = {"selected_task": "t-app-done", "after": "t-app-done",
                  "project_after": "p-app", "order_after": ids(b)}

# --- focus, group mode, search filter, archived shown (v) ------------------ #
b = make_board()
assert move_project(b, "p-app", -1)             # focus does not narrow the universe
o["focus"] = {"focused_project": "p-app", "selected_task": "t-app-1",
              "order_after_up": ids(b), "message": outcome(NAMES["p-app"], "up")}

b = make_board()
assert move_project(b, "p-app", 1)              # v shown; App skips the archived p-old on the way down
o["archived_shown"] = {"show_archived": True, "selected_task": "t-app-1",
                       "selected_project": "p-app",
                       "order_after_down": ids(b),
                       "archived_positions": archived_positions(b),
                       "archived_refusal": MSG_ARCHIVED.format(project=NAMES["p-old"])}
assert o["archived_shown"]["order_after_down"] == [
    "p-portal", "p-ingest", "p-old", "p-app", "p-infra"]
assert o["archived_shown"]["archived_positions"] == {"p-old": 2}

o["group_modes"] = {
    "grouped_priority": {"presentation": "grouped", "group": "priority",
                         "allowed": False, "message": MSG_GROUP},
    "grouped_horizon": {"presentation": "grouped", "group": "horizon",
                        "allowed": False, "message": MSG_GROUP},
    "lanes_priority": {"presentation": "lanes", "group": "priority",
                       "allowed": False, "message": MSG_GROUP},
    "lanes_horizon": {"presentation": "lanes", "group": "horizon",
                      "allowed": False, "message": MSG_GROUP},
    "grouped_project": {"presentation": "grouped", "group": "project", "allowed": True},
    "matrix_priority": {"presentation": "matrix", "group": "priority", "allowed": True},
}

b = make_board()
o["search"] = {
    "query": "inicio",
    "filtered_projects_before": [p.id for p in views.filtered_board(b, "inicio", False).projects],
    "real_order_before": ids(b),
    "allowed": True,
}
assert move_project(b, "p-app", -1)             # uses the real board's non-archived order
o["search"]["real_order_after"] = ids(b)
o["search"]["filtered_projects_after"] = [p.id for p in views.filtered_board(b, "inicio", False).projects]
assert o["search"]["real_order_after"] == ["p-app", "p-portal", "p-old", "p-ingest", "p-infra"]

# --- persisted order (atomic save + load) ---------------------------------- #
b = make_board()
assert move_project(b, "p-app", -1)
b.save_atomic()
reloaded = Board.load(b.path)
o["saved"] = {"order": ids(b), "reloaded_order": [p.id for p in reloaded.projects]}
assert o["saved"]["reloaded_order"] == o["saved"]["order"]

# --- order propagation into the views that read board.projects ------------ #
from datetime import date as _date                           # noqa: E402
DAY = _date(2026, 12, 17)

def propagation(board) -> dict:
    bands = [name for name, _colour, _items in
             views.kanban_order(board, board.visible_tasks(False), False,
                                group="project", sort="project")]
    lanes = [name for name, _colour, _items in
             views.kanban_order(board, board.visible_tasks(False), False,
                                group="project", sort="project")]
    groups = views.gantt_plan(board, False, None, DAY, 0)
    gantt = [("Inbox" if g.project is None else g.project.name) for g in groups]
    matrix = [p.name for p in board.visible_projects(False)]
    return {"kanban_bands": bands, "kanban_lanes": lanes,
            "gantt_groups": gantt, "matrix_rows": matrix}

b = make_board()
o["propagation"] = {"before": propagation(b)}
assert move_project(b, "p-app", -1)
o["propagation"]["after"] = propagation(b)
assert o["propagation"]["after"] == {
    "kanban_bands": ["App móvil", "Portal Acme", "Ingest de datos", "Infra", "Inbox"],
    "kanban_lanes": ["App móvil", "Portal Acme", "Ingest de datos", "Infra", "Inbox"],
    "gantt_groups": ["App móvil", "Portal Acme", "Ingest de datos", "Infra", "Inbox"],
    "matrix_rows": ["App móvil", "Portal Acme", "Ingest de datos", "Infra"],
}, o["propagation"]["after"]

# --- literal project names in notices -------------------------------------- #
LITERAL_APP = "[b]App[/b]"
LITERAL_OLD = "[b]Legacy[/b]"
o["literal"] = {
    "outcome": outcome(LITERAL_APP, "up"),
    "refusal": MSG_ARCHIVED.format(project=LITERAL_OLD),
    "inbox": MSG_INBOX,
    "none": MSG_NONE,
}

# --- the key seat rows and the presentation's own K/J ---------------------- #
UP = {"keys": "K,shift+up", "show": "K", "action": "project_move(-1)",
      "label": "Proj\u2191", "views": ["kanban"], "group": "kanban", "bar": True}
DOWN = {"keys": "J,shift+down", "show": "J", "action": "project_move(1)",
        "label": "Proj\u2193", "views": ["kanban"], "group": "kanban", "bar": True}
present_k = next((keys, action) for row in keymap_module.PRESENT_KEYS
                 for keys, action in row.binds if keys == "shift+up,K")
present_j = next((keys, action) for row in keymap_module.PRESENT_KEYS
                 for keys, action in row.binds if keys == "shift+down,J")
o["keys"] = {
    "up": UP,
    "down": DOWN,
    "keys_existing": [k.keys for k in keymap_module.KEYMAP],
    "presentation": {
        "up": dict(zip(("keys", "action"), present_k)),
        "down": dict(zip(("keys", "action"), present_j)),
    },
}
assert UP["keys"] not in o["keys"]["keys_existing"]
assert DOWN["keys"] not in o["keys"]["keys_existing"]
assert o["keys"]["presentation"] == {
    "up": {"keys": "shift+up,K", "action": "reorder(-1)"},
    "down": {"keys": "shift+down,J", "action": "reorder(1)"},
}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
