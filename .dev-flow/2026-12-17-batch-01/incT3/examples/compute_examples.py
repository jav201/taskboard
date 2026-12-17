"""Compute the lens examples quoted in incT3/01-requirements.md.

Mirrors the owner-approved variant A of `prototypes/tags/round.html`
(`prototypes/tags/common.py` + `v_lens.py`), the pinned interfaces I-T1-1 and
I-T3-1/I-T3-2, and the commission's rules:

* the tag picker rows: `* every board` first, then each tag of every active
  board by name, each row with its project count, open-task count and the
  boards it comes from (open board first, then registry order); unarchived
  projects only, open = not archived and not in the board's last phase;
* the initial cursor: the row of the tag the lens currently shows when the
  picker opens over a lens, else the first tag row when any tag exists, else
  `* every board`;
* the composed lens: open board first, then registry order, each board's own
  project order; unarchived matching projects only (all unarchived for
  `* every board`), every task whose project is in the lens, project-less
  tasks excluded; the open board's objects real, the other boards' copies
  whose ids are `<entry id>:<original id>` (project_id and depends_on
  remapped the same way);
* the lens label `Board.label` carries: `# <tag> · <B> boards · <P> projects`
  or `every board · <B> boards · <P> projects` (singular `board`/`project`
  when the count is 1), colour `"lens"`;
* the phase join: the open board's phases in order; a phase name of another
  board that the merged list lacks is inserted immediately before the
  merged list's last phase (the open board's last phase), boards in
  composition order, each board's phases in its own order;
* the refusal message: `<title> lives on <board>. ↵ opens it there.`;
* the edit keys that refuse on another board's row (from `keymap.KEYMAP`;
  `K`/`J` are incT2's, not on this base);
* the missing/unreadable board label: `<name>: file missing` /
  `<name>: file unreadable`;
* the palette fallback entries `# Tags` and `% Milestone classes`.

Nothing under `taskboard/` is edited. HOME is forced to a throwaway folder
before any `taskboard` import. Run from the repository root or anywhere with:

`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-01/incT3/examples/compute_examples.py`
"""
from __future__ import annotations

import copy
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="inct3-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from taskboard import models, views                          # noqa: E402
from taskboard import keymap as km                           # noqa: E402
from taskboard.models import Board, Project, Task           # noqa: E402

PHASES = ["Backlog", "Next", "Doing", "Review", "Done"]
TODAY_NOTE = "Fixture mirrors prototypes/tags/common.py (2026-12-17)."


def tags_of(p: Project) -> tuple[str, ...]:
    """The clean tags of a fixture project. I-T1-1 is total and reads a value
    that is not a list of strings as no tags; the fixture uses stored clean
    values, and the hostile examples use values I-T1-1 reads as `()`."""
    raw = p.extra.get("tags")
    if not isinstance(raw, list):
        return ()
    return tuple(dict.fromkeys(t for t in raw if isinstance(t, str) and t))


def plural(n: int, word: str) -> str:
    return word if n == 1 else word + "s"


def make_board(bid: str, projects: list[tuple],
               phases: list[str] | None = None) -> Board:
    """`projects` = (id, name, colour, tags, [(task id, title, phase), ...])."""
    projs, tasks = [], []
    for pid, name, colour, tags, ts in projects:
        p = Project(name, color=colour, id=pid)
        if tags:
            p.extra["tags"] = list(tags)
        projs.append(p)
        for tid, title, phase in ts:
            tasks.append(Task(title, project_id=pid, phase=phase, id=tid))
    path = Path(tempfile.mkdtemp(prefix="inct3-board-")) / f"{bid}.json"
    return Board(projs, tasks, path, phases=list(phases if phases is not None else PHASES))


DEV = make_board("dev", [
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
])
# a project-less task (Inbox): never in a lens, never counted in a row
DEV.tasks.append(Task("Nota suelta", project_id=None, phase="Backlog", id="t-inbox"))

COM = make_board("com", [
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
])

OPS = make_board("ops", [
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
])
# a foreign dependency (remapped to `com:t-renov` in the lens)
next(t for t in COM.tasks if t.id == "t-anexo").depends_on = ["t-renov"]

# registry order: dev, com, ops (prototypes/tags/common.py BOARDS)
BOARDS = [
    ("dev", "Desarrollo", "sky", DEV),
    ("com", "Comercial", "lime", COM),
    ("ops", "Operación", "violet", OPS),
]


def sources(open_id: str) -> list[tuple]:
    """Open board first, then registry order (I-T3-1's composition order)."""
    out = [e for e in BOARDS if e[0] == open_id]
    out += [e for e in BOARDS if e[0] != open_id]
    return out


def open_tasks(board: Board, project: Project) -> int:
    return sum(1 for t in board.tasks
               if t.project_id == project.id and not t.archived
               and not board.is_done(t))


def tag_rows(srcs: list[tuple]) -> list[dict]:
    """The picker rows: (tag or None, boards (name, colour) pairs, projects, open)."""
    rows: dict[str | None, dict] = {
        None: {"boards": [], "projects": 0, "open": 0}}
    for entry_id, name, colour, board in srcs:
        for p in board.projects:
            if p.archived:
                continue
            n_open = open_tasks(board, p)
            for tag in [None] + list(tags_of(p)):
                r = rows.setdefault(tag, {"boards": [], "projects": 0, "open": 0})
                if not any(b[0] == name for b in r["boards"]):
                    r["boards"].append([name, colour])
                r["projects"] += 1
                r["open"] += n_open
    order = [None] + sorted(k for k in rows if k is not None)
    return [{"tag": k, "boards": [tuple(b) for b in rows[k]["boards"]],
             "projects": rows[k]["projects"], "open": rows[k]["open"]}
            for k in order]


def word_of(tag: str | None) -> str:
    return "* every board" if tag is None else f"# {tag}"


def row_line(row: dict, cursor: bool, width: int = 194) -> str:
    """The picker row as TagPicker draws it: cursor marker, the word clipped
    to and padded to 16 cells, the right-aligned counts, then each board
    `▌<name>` in its colour; the whole line is clipped to `width` cells with
    an ellipsis when it does not fit and never wraps."""
    word = views.clip(word_of(row["tag"]), 16)
    out = ("▶ " if cursor else "  ") + f"{word:<16}"
    out += (f"{row['projects']:>2} {plural(row['projects'], 'project')}"
            f" · {row['open']:>2} open   ")
    out += "  ".join(f"▌{name}" for name, _colour in row["boards"])
    if views.cell_len(out) > width:
        out = views.clip(out, width)
    return out


def initial_cursor(rows: list[dict], current: str | None) -> int:
    """The picker's cursor when it opens: the current lens's row when a lens
    is on, else the first tag row when any tag exists, else `* every board`."""
    if current is not None:
        for i, r in enumerate(rows):
            if (r["tag"] or "*") == current:
                return i
    for i, r in enumerate(rows):
        if r["tag"] is not None:
            return i
    return 0


def compose(srcs: list[tuple], open_id: str | None, tag: str | None) -> dict:
    """Compose the lens (I-T3-1): the open board's objects real, the other
    boards' copies with `<entry id>:<id>` ids."""
    projects, tasks, origins = [], [], {}
    contributing: list[str] = []
    open_phases = next(b.phases for eid, _n, _c, b in srcs if eid == open_id)
    open_last = open_phases[-1] if open_phases else None
    other_phases = [b.phases for eid, _n, _c, b in srcs if eid != open_id]
    for entry_id, name, colour, board in srcs:
        own = entry_id == open_id
        remap: dict[str, str] = {}
        board_projects = []
        for p in board.projects:
            if p.archived or (tag is not None and tag not in tags_of(p)):
                continue
            q = p if own else copy.copy(p)
            if not own:
                q.id = f"{entry_id}:{p.id}"
            remap[p.id] = q.id
            board_projects.append(q)
            projects.append(q)
            origins[("project", q.id)] = {
                "board_id": entry_id, "board_name": name, "board_colour": colour,
                "own": own, "original_id": p.id}
        if board_projects:
            contributing.append(entry_id)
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
                if open_last is not None and board.phases and t.phase == board.phases[-1]:
                    u.phase = open_last
            tasks.append(u)
            origins[("task", u.id)] = {
                "board_id": entry_id, "board_name": name, "board_colour": colour,
                "own": own, "original_id": t.id}
    label_word = "every board" if tag is None else f"# {tag}"
    label = (f"{label_word} · {len(contributing)} "
             f"{plural(len(contributing), 'board')} · {len(projects)} "
             f"{plural(len(projects), 'project')}")
    merged = list(open_phases)
    for ph in other_phases:
        for name in ph[:-1]:
            if name not in merged:
                merged.insert(len(merged) - 1, name)
    return {
        "tag": tag,
        "label": label,
        "label_colour": "lens",
        "board_count": len(contributing),
        "boards": contributing,
        "project_count": len(projects),
        "task_count": len(tasks),
        "project_ids": [p.id for p in projects],
        "task_ids": [t.id for t in tasks],
        "phases": merged,
        "_projects": projects,
        "_tasks": tasks,
        "_origins": origins,
    }


def public(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def refusal(title: str, board_name: str) -> str:
    return f"{views.clip(title, 40)} lives on {board_name}. ↵ opens it there."


# ---- the picker rows, open board dev (first in registry) ---------------------
SRC_DEV = sources("dev")
ROWS_DEV = tag_rows(SRC_DEV)
ROWS_DEV_LINES = [
    {"tag": r["tag"], "line": row_line(r, i == initial_cursor(ROWS_DEV, None))}
    for i, r in enumerate(ROWS_DEV)
]
# open board ops: the boards column opens with Operación
SRC_OPS = sources("ops")
ROWS_OPS = tag_rows(SRC_OPS)
ROWS_OPS_LINES = [
    {"tag": r["tag"], "line": row_line(r, i == initial_cursor(ROWS_OPS, None))}
    for i, r in enumerate(ROWS_OPS)
]

# ---- the composed lenses -----------------------------------------------------
LENS_ACME = compose(SRC_DEV, "dev", "acme")
LENS_EVERY = compose(SRC_DEV, "dev", None)
LENS_LANZ = compose(SRC_DEV, "dev", "lanzamiento")
LENS_GLOBEX = compose(SRC_DEV, "dev", "globex")
LENS_OPS_ACME = compose(SRC_OPS, "ops", "acme")

# the remapped dependency of a copied task
T_ANEXO = next(t for t in LENS_ACME["_tasks"] if t.id == "com:t-anexo")

# recomposition after a saved edit in a lens: own t-sso moves to p-app, which
# does not carry `acme`, so the row leaves the acme lens and the selection
# moves to the nearest row in the same band (p-portal) or the first row
T_SSO = next(t for t in DEV.tasks if t.id == "t-sso")
LENS_ACME_BEFORE = list(LENS_ACME["task_ids"])


def nearest_selection(before_tasks: list, after_tasks: list, selected_id: str) -> str | None:
    """The nearest row in the same band as the removed row, else the first row."""
    before_ids = [t.id for t in before_tasks]
    idx = before_ids.index(selected_id)
    band = next(t.project_id for t in before_tasks if t.id == selected_id)
    same = [t for t in after_tasks if t.project_id == band]
    if same:
        after_same = [t.id for t in same]
        after_ids = [t.id for t in after_tasks]
        # nearest row in the same band by its position in the recomposed list
        return min(after_same, key=lambda tid: abs(after_ids.index(tid) - idx))
    return after_tasks[0].id if after_tasks else None


OLD_SSO_PROJECT = T_SSO.project_id
T_SSO.project_id = "p-app"
try:
    LENS_AFTER_EDIT = compose(SRC_DEV, "dev", "acme")
finally:
    T_SSO.project_id = OLD_SSO_PROJECT
LENS_ACME_AFTER = list(LENS_AFTER_EDIT["task_ids"])
REMOVED_AFTER_EDIT = [i for i in LENS_ACME_BEFORE if i not in LENS_ACME_AFTER]
AFTER_EDIT_SELECTION = nearest_selection(
    LENS_ACME["_tasks"], LENS_AFTER_EDIT["_tasks"], "t-sso")
RECOMPOSE = {
    "trigger": "edit t-sso to p-app on DEV while the acme lens is on",
    "before_task_ids": LENS_ACME_BEFORE,
    "after_task_ids": LENS_ACME_AFTER,
    "removed": REMOVED_AFTER_EDIT,
    "selection": AFTER_EDIT_SELECTION,
    "label": LENS_AFTER_EDIT["label"],
}

# undo in a lens: an own-row phase move on DEV, then `u` restores DEV only
SSO = next(t for t in DEV.tasks if t.id == "t-sso")
UNDO_BEFORE_PHASE = SSO.phase
UNDO_MOVED_PHASE = PHASES[PHASES.index(UNDO_BEFORE_PHASE) + 1]
SSO.phase = UNDO_MOVED_PHASE
try:
    LENS_MOVED = compose(SRC_DEV, "dev", "acme")
    UNDO_MOVED_LENS_PHASE = next(t for t in LENS_MOVED["_tasks"] if t.id == "t-sso").phase
finally:
    SSO.phase = UNDO_BEFORE_PHASE
UNDO_AFTER_LENS_PHASE = next(
    t for t in compose(SRC_DEV, "dev", "acme")["_tasks"] if t.id == "t-sso").phase
LENS_UNDO = {
    "task": "t-sso",
    "before": UNDO_BEFORE_PHASE,
    "after_move": UNDO_MOVED_LENS_PHASE,
    "after_undo": UNDO_AFTER_LENS_PHASE,
}

# freshness: the tag picker reads at `#`, the lens again at `↵`, and the
# open lens does not re-read another board on refresh
FRESH_BEFORE = [r for r in tag_rows(SRC_DEV) if r["tag"] == "acme"][0]
C_Q1 = COM.project_by_id("c-q1")
C_Q1.extra["tags"] = ["lanzamiento", "acme"]
FRESH_AFTER = [r for r in tag_rows(SRC_DEV) if r["tag"] == "acme"][0]
LENS_FRESH = compose(SRC_DEV, "dev", "acme")
O_GUARDIAS = OPS.project_by_id("o-guardias")
O_GUARDIAS.extra["tags"] = ["acme"]
FRESH_AFTER_2 = [r for r in tag_rows(SRC_DEV) if r["tag"] == "acme"][0]
LENS_FRESH_2 = compose(SRC_DEV, "dev", "acme")
O_GUARDIAS.extra.pop("tags", None)
C_Q1.extra["tags"] = ["lanzamiento"]

# a tiny archive variant: an archived tagged project is in no row and no lens
ARCH_BOARD = make_board("arch", [
    ("p1", "Live", "lime", ["acme"], [("t1", "One", "Doing")]),
    ("p2", "Old", "green", ["acme"], [("t2", "Two", "Doing")]),
])
ARCH_BOARD.projects[1].archived = True
ARCH_SRC = [("arch", "Archivo", "violet", ARCH_BOARD)]
ARCH_ROWS = tag_rows(ARCH_SRC)
ARCH_LENS = compose(ARCH_SRC, "arch", "acme")

# a one-project lens (singular label)
SOLO = make_board("solo", [
    ("p1", "Solo", "lime", ["acme"], [("t1", "One", "Doing")]),
])
SOLO_LENS = compose([("solo", "Solo board", "lime", SOLO)], "solo", "acme")

# no tags at all: only `* every board`
NO_TAG = make_board("nt", [
    ("p1", "Plain", "lime", [], [("t1", "One", "Doing")]),
])
NO_TAG_ROWS = tag_rows([("nt", "No tags", "lime", NO_TAG)])

# width cases: a 24-character tag and two 60-character board names at 194/118/80
LONG_TAG = "tag-" + "x" * 20
LONG_BOARD_NAME_1 = "B" * 58 + "01"
LONG_BOARD_NAME_2 = "C" * 58 + "02"
assert len(LONG_TAG) == 24
assert len(LONG_BOARD_NAME_1) == 60 and len(LONG_BOARD_NAME_2) == 60
LONG_BOARD_1 = make_board("long1", [
    ("p-long1", "Long project one", "violet", [LONG_TAG], [("t-long1", "Long task one", "Doing")]),
])
LONG_BOARD_2 = make_board("long2", [
    ("p-long2", "Long project two", "lime", [LONG_TAG], [("t-long2", "Long task two", "Doing")]),
])
LONG_SRC = [("long1", LONG_BOARD_NAME_1, "violet", LONG_BOARD_1),
            ("long2", LONG_BOARD_NAME_2, "lime", LONG_BOARD_2)]
LONG_ROWS = tag_rows(LONG_SRC)
WIDTH_CASES = {
    "tag": LONG_TAG,
    "boards": [LONG_BOARD_NAME_1, LONG_BOARD_NAME_2],
    "rows_194": [row_line(r, i == initial_cursor(LONG_ROWS, None), 194)
                 for i, r in enumerate(LONG_ROWS)],
    "rows_118": [row_line(r, i == initial_cursor(LONG_ROWS, None), 118)
                 for i, r in enumerate(LONG_ROWS)],
    "rows_80": [row_line(r, i == initial_cursor(LONG_ROWS, None), 80)
                for i, r in enumerate(LONG_ROWS)],
}
for _w in (194, 118, 80):
    assert all(views.cell_len(line) <= _w for line in WIDTH_CASES[f"rows_{_w}"])

# many tags: one board with twelve distinct tags (thirteen rows incl. `*`)
MANY_PROJECTS = [
    (f"p{i:02d}", f"Project {i:02d}", "sky", [f"t{i:02d}"], [(f"task{i:02d}", f"Task {i:02d}", "Doing")])
    for i in range(1, 13)
]
MANY_BOARD = make_board("many", MANY_PROJECTS)
MANY_ROWS = tag_rows([("many", "Many tags", "lime", MANY_BOARD)])
MANY_ROWS_COUNT = len(MANY_ROWS)
MANY_TAG_COUNT = MANY_ROWS_COUNT - 1

# ---- phase join: open board dev, another board with Shipped/Idea -----------
OPEN_PHASES = ["Backlog", "Next", "Doing", "Review", "Done"]
OTHER_A = ["Backlog", "Doing", "Shipped"]
OTHER_B = ["Idea", "Doing", "Done"]


def merge_phases(open_ph: list[str], others: list[list[str]]) -> list[str]:
    """Each other board's LAST phase maps to the open board's last phase; every
    other phase joins by exact name, unknown names inserted before the open
    board's last phase in composition order."""
    merged = list(open_ph)
    for ph in others:
        for name in ph[:-1]:
            if name not in merged:
                merged.insert(len(merged) - 1, name)
    return merged


MERGED_PHASES = merge_phases(OPEN_PHASES, [OTHER_A, OTHER_B])
assert MERGED_PHASES[-1] == OPEN_PHASES[-1]

# a board whose last phase is `Shipped`: its Shipped task is done in the lens
PHASE_OPEN = make_board("open", [
    ("p1", "Open", "sky", ["acme"], [("t-open", "Open task", "Done")]),
], phases=OPEN_PHASES)
PHASE_SHIPPED = make_board("ship", [
    ("p2", "Shipped thing", "lime", ["acme"], [
        ("t-shipped", "Shipped task", "Shipped"),
        ("t-doing", "Doing task", "Doing"),
    ]),
], phases=OTHER_A)
PHASE_LENS = compose([
    ("open", "Open board", "sky", PHASE_OPEN),
    ("ship", "Shipped board", "lime", PHASE_SHIPPED),
], "open", "acme")
PHASE_TASK = next(t for t in PHASE_LENS["_tasks"] if t.id == "ship:t-shipped")
PHASE_TASK_DOING = next(t for t in PHASE_LENS["_tasks"] if t.id == "ship:t-doing")

# ---- refusal messages --------------------------------------------------------
REFUSAL = refusal("Mesa de ayuda Acme", "Operación")
REFUSAL_BRACKETS = refusal("[x] Mesa", "[Ops]")
LONG_TITLE = "Mesa de ayuda Acme con un título que pasa de cuarenta celdas"
REFUSAL_LONG = refusal(LONG_TITLE, "Operación")

# ---- edit keys (keymap.py) ---------------------------------------------------
EDIT_KEYS = [
    {"keys": "e", "show": "e", "action": "edit", "base": True, "scope": "row"},
    {"keys": "d,delete", "show": "d", "action": "delete", "base": True, "scope": "row"},
    {"keys": "[", "show": "[", "action": "phase_move(-1)", "base": True, "scope": "row"},
    {"keys": "]", "show": "]", "action": "phase_move(1)", "base": True, "scope": "row"},
    {"keys": "!", "show": "!", "action": "prio_cycle", "base": True, "scope": "row"},
    {"keys": "b", "show": "b", "action": "toggle_blocked", "base": True, "scope": "row"},
    {"keys": "+,=", "show": "+", "action": "due_bump(1)", "base": True, "scope": "row"},
    {"keys": "-", "show": "-", "action": "due_bump(-1)", "base": True, "scope": "row"},
    {"keys": "x", "show": "x", "action": "archive", "base": True, "scope": "row"},
    {"keys": "t", "show": "t", "action": "pin_toggle", "base": True, "scope": "row"},
    {"keys": "T", "show": "T", "action": "project_pin_toggle", "base": True, "scope": "row"},
    {"keys": "M", "show": "M", "action": "milestone_toggle", "base": True, "scope": "row"},
    {"keys": "L", "show": "L", "action": "link", "base": True, "scope": "board_wide"},
    {"keys": "O", "show": "O", "action": "task_move_board", "base": True, "scope": "board_wide"},
    {"keys": "m", "show": "m", "action": "cascade_mode", "base": True, "scope": "row"},
    {"keys": "K,shift+up", "show": "K", "action": "project_move(-1)", "base": False, "scope": "board_wide"},
    {"keys": "J,shift+down", "show": "J", "action": "project_move(1)", "base": False, "scope": "board_wide"},
]
BASE_ACTIONS = {k.action for k in km.KEYMAP}
for row in EDIT_KEYS:
    if row["base"]:
        assert row["action"] in BASE_ACTIONS, row["action"]
ROW_EDIT_KEYS = [k for k in EDIT_KEYS if k["scope"] == "row"]

# ---- board-wide keys refused in a lens (R-E3-2) ----------------------------
def board_wide_message(verb: str) -> str:
    return f"{verb} works on one board — esc leaves the lens first."


BOARD_WIDE = [
    {"keys": "a", "show": "a", "action": "add_task", "verb": "Add task"},
    {"keys": "p", "show": "p", "action": "add_project", "verb": "New project"},
    {"keys": "P", "show": "P", "action": "manage_projects", "verb": "Projects"},
    {"keys": "f", "show": "f", "action": "manage_phases", "verb": "Phases"},
    {"keys": "X", "show": "X", "action": "purge_done", "verb": "Purge done"},
    {"keys": "O", "show": "O", "action": "task_move_board", "verb": "Move to board"},
    {"keys": "L", "show": "L", "action": "link", "verb": "Link"},
    {"keys": "I", "show": "I", "action": "templates", "verb": "Templates"},
    {"keys": "K,shift+up", "show": "K", "action": "project_move(-1)", "verb": "Project order"},
    {"keys": "J,shift+down", "show": "J", "action": "project_move(1)", "verb": "Project order"},
]
for row in BOARD_WIDE:
    row["message"] = board_wide_message(row["verb"])
BOARD_WIDE_ACTIONS = {k.action for k in km.KEYMAP}
for row in BOARD_WIDE:
    if row["keys"] in ("a", "p", "P", "f", "X", "O", "L", "I"):
        assert row["action"] in BOARD_WIDE_ACTIONS, row["action"]

# ---- missing / unreadable naming --------------------------------------------
MISSING_LINE = f"{'Operación'}: file missing"
UNREADABLE_LINE = f"{'Comercial'}: file unreadable"
# composition order dev (ok), com (unreadable), ops (missing)
NOTICE_LIST = [f"{'Comercial'}: file unreadable", f"{'Operación'}: file missing"]

# ---- hostile tags: values I-T1-1 reads as no tags ---------------------------
HOSTILE_TAGS = [
    {"stored": 7, "tags": []},
    {"stored": "acme", "tags": []},
    {"stored": None, "tags": []},
    {"stored": {}, "tags": []},
]
for h in HOSTILE_TAGS:
    b = make_board("h", [("p1", "P", "lime", [], [("t1", "T", "Doing")])])
    b.projects[0].extra["tags"] = h["stored"]
    assert tags_of(b.projects[0]) == ()
    h["row_count"] = len(tag_rows([("h", "H", "lime", b)]))

# ---- palette fallback --------------------------------------------------------
PALETTE = {
    "tag_lens": "# Tags",
    "marks_manager": "% Milestone classes",
    "tag_lens_views": ["kanban", "gantt"],
    "help_global": ["% Milestone classes"],
    "help_view_keys": {"kanban": ["# Tags"], "gantt": ["# Tags"]},
}

# ---- E4 addenda: an unlisted open board and a jump failure -------------------
UNLISTED_BOARD = make_board("unlisted", [
    ("p-u", "Solo unlisted", "lime", ["acme"], [("t-u", "Unlisted task", "Doing")]),
])
LISTED_BOARD_U = make_board("listed", [
    ("p-l", "Listed project", "sky", ["acme"], [("t-l", "Listed task", "Doing")]),
])
UNLISTED_SOURCE_ORDER = [(None, "unlisted", "pink", UNLISTED_BOARD),
                         ("listed", "Listed board", "sky", LISTED_BOARD_U)]
UNLISTED_LENS = compose(UNLISTED_SOURCE_ORDER, None, "acme")
UNLISTED_EXAMPLE = {
    "label": UNLISTED_LENS["label"],
    "label_colour": UNLISTED_LENS["label_colour"],
    "boards": UNLISTED_LENS["boards"],
    "project_ids": UNLISTED_LENS["project_ids"],
    "task_ids": UNLISTED_LENS["task_ids"],
    "origins": {
        "open": UNLISTED_LENS["_origins"][("project", "p-u")],
        "foreign": UNLISTED_LENS["_origins"][("project", "listed:p-l")],
    },
    "jump": {"board_id": "listed", "task_id": "t-l"},
}
# E3-T3-19: the target board of a foreign-row `↵` disappears or becomes
# unreadable between compose and the key.
JUMP_FAILURE = {
    "missing": f"{'Operación'}: file missing",
    "unreadable": f"{'Operación'}: file unreadable",
}

o = {
    "today_note": TODAY_NOTE,
    "phases": PHASES,
    "picker": {
        "title": "Filter by tag",
        "subtitle": "every board, one view",
        "head": "Filter by tag · every board, one view",
        "keys_line": ("↑↓ move · ↵ filter · esc cancel · tags are set in the "
                      "project form (P → e)"),
        "rows_open_dev": ROWS_DEV,
        "lines_open_dev": ROWS_DEV_LINES,
        "rows_open_ops": ROWS_OPS,
        "lines_open_ops": ROWS_OPS_LINES,
        "initial_cursor": {
            "no_lens": initial_cursor(ROWS_DEV, None),
            "current_acme": initial_cursor(ROWS_DEV, "acme"),
            "current_every": initial_cursor(ROWS_DEV, "*"),
            "current_globex": initial_cursor(ROWS_DEV, "globex"),
            "no_tags": initial_cursor(NO_TAG_ROWS, None),
        },
        "no_tag_rows": NO_TAG_ROWS,
        "no_tag_lines": [row_line(NO_TAG_ROWS[0], True)],
        "width_cases": WIDTH_CASES,
        "many_rows_count": MANY_ROWS_COUNT,
        "many_tag_count": MANY_TAG_COUNT,
    },
    "lenses": {
        "acme": public(LENS_ACME),
        "acme_open_ops": public(LENS_OPS_ACME),
        "every": public(LENS_EVERY),
        "lanzamiento": public(LENS_LANZ),
        "globex": public(LENS_GLOBEX),
        "solo": public(SOLO_LENS),
        "archived": public(ARCH_LENS),
    },
    "remapped_dep": {"task": T_ANEXO.id, "depends_on": list(T_ANEXO.depends_on)},
    "recompose": RECOMPOSE,
    "lens_undo": LENS_UNDO,
    "freshness": {
        "before": {"projects": FRESH_BEFORE["projects"], "open": FRESH_BEFORE["open"]},
        "after_tag_acme": {"projects": FRESH_AFTER["projects"],
                           "open": FRESH_AFTER["open"],
                           "lens_label": LENS_FRESH["label"],
                           "lens_projects": LENS_FRESH["project_ids"]},
        "after_second_change": {"projects": FRESH_AFTER_2["projects"],
                                "open": FRESH_AFTER_2["open"],
                                "lens_label": LENS_FRESH_2["label"],
                                "lens_projects": LENS_FRESH_2["project_ids"]},
    },
    "tag_rows_archived": ARCH_ROWS,
    "origins": {
        "open_project": LENS_ACME["_origins"][("project", "p-portal")],
        "foreign_project": LENS_ACME["_origins"][("project", "com:c-acme")],
        "foreign_task": LENS_ACME["_origins"][("task", "ops:t-mesa")],
        "open_task": LENS_ACME["_origins"][("task", "t-sso")],
        "outside": None,
    },
    "phase_merge": {
        "open": OPEN_PHASES,
        "others": [OTHER_A, OTHER_B],
        "merged": MERGED_PHASES,
        "task_phases": {
            "shipped": {"task": PHASE_TASK.id, "phase": PHASE_TASK.phase},
            "doing": {"task": PHASE_TASK_DOING.id, "phase": PHASE_TASK_DOING.phase},
        },
        "lens_phases": PHASE_LENS["phases"],
    },
    "refusal": {
        "title": "Mesa de ayuda Acme",
        "board": "Operación",
        "text": REFUSAL,
        "brackets_text": REFUSAL_BRACKETS,
        "long_title": LONG_TITLE,
        "clipped_text": REFUSAL_LONG,
    },
    "edit_keys": EDIT_KEYS,
    "edit_key_count": len(EDIT_KEYS),
    "row_edit_keys": [k["keys"] for k in ROW_EDIT_KEYS],
    "row_edit_key_count": len(ROW_EDIT_KEYS),
    "board_wide": BOARD_WIDE,
    "board_wide_count": len(BOARD_WIDE),
    "board_wide_refusal": {
        "title": "# acme",
        "every_title": "every board",
        "messages": {row["keys"]: row["message"] for row in BOARD_WIDE},
    },
    "missing": MISSING_LINE,
    "unreadable": UNREADABLE_LINE,
    "notice_list": NOTICE_LIST,
    "hostile_tags": HOSTILE_TAGS,
    "palette": PALETTE,
    "jump": {"board_id": "ops", "task_id": "t-mesa"},
    "unlisted": UNLISTED_EXAMPLE,
    "jump_failure": JUMP_FAILURE,
}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
