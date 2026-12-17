"""Compute every width, label, chip, cut and export example quoted in incT4's
requirements (`01-requirements.md`).

Mirrors the owner-approved prototype `prototypes/tags/common.py`:

* the kanban band of a lens: the board's chip is a first fact of `_band_facts`
  — ` <name fitted to 14 cells and right-stripped> ` in bold `#0d1117 on
  board_hex(colour)`, then one space in `mut` — before the shipped `▐ …` facts;
  `_band_rule` then lays the facts across the panel width and clips the rule;
* the gantt project label: a `▌` in the board's colour before the shipped
  `_gantt_group_label`, which runs in `label_w - 1` cells;
* the presentation view 3 project label: the same `▌` before `_all_label`, which
  runs with `g.label_w - 1`;
* the lens head chip (main-screen head rows and the presentation key line): the
  lens label `<word> · <B> boards · <P> projects` (word `# <tag>` or
  `every board`) drawn as ` <word> ` bold `#0d1117 on accent` followed by
  ` <B> boards · <P> projects ` in `mut`;
* the presentation `R` opens on the lens in its three views (views 1/2 the
  selected task's project, view 3 every project of the lens);
* the `x` HTML deck: one lane per origin board (read through the lens origin
  only), so every project slide names its board and the overview/cover group by
  board; every board string escapes through `report._e`;
* the shipped golden sets for the no-lens byte-identity threshold.

The fixture is the prototype's three-board fixture (`prototypes/tags/common.py`,
`BOARDS` / `PROJECTS`), rebuilt in memory with TODAY = 2026-12-17. Every value
in examples.json is computed by the shipped taskboard functions plus the
prototype's own wrapper rules (applied in this process only); nothing under
`taskboard/` or `tests/` is edited. Run from the snapshot root:

    /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-17-batch-01/incT4/examples/compute_examples.py
"""
from __future__ import annotations

import copy
import hashlib
import html
import json
import os
import re
import sys
import tempfile
from collections import namedtuple
from datetime import date, timedelta
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="inct4-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]

ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from rich.text import Text                                    # noqa: E402

from taskboard import app as app_module, boards as boards_module, keymap, marks as marks_module, models, report_deck  # noqa: E402
from taskboard import report_html, views                              # noqa: E402
from taskboard.models import Board, Project, Task                     # noqa: E402

_FLAT_WS = re.compile(r"[ \t\r\n]+")


def flat_name(name: str) -> str:
    """A board name flattened to one line: whitespace runs become one space."""
    return _FLAT_WS.sub(" ", str(name)).strip()

TODAY = date(2026, 12, 17)
PHASES = ["Backlog", "Next", "Doing", "Review", "Done"]
BOARDS = [
    ("dev", "Desarrollo", "sky"),
    ("com", "Comercial", "lime"),
    ("ops", "Operación", "violet"),
]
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


def _d(off) -> str | None:
    return None if off is None else (TODAY + timedelta(days=off)).isoformat()


def build_board(bid: str, base: Path) -> Board:
    projects, tasks = [], []
    for pid, name, colour, tags, rows in PROJECTS[bid]:
        p = Project(id=pid, name=name, color=colour)
        if tags:
            p.extra["tags"] = list(tags)
        projects.append(p)
        for tid, title, phase, s, due, prio in rows:
            tasks.append(Task(id=tid, title=title, project_id=pid, phase=phase,
                              priority=prio, start_date=_d(s), due_date=_d(due)))
    return Board(projects, tasks, base / bid / "board.json",
                 {"calendar": {"weekend": [5, 6], "countries": ["MX", "US"]}},
                 PHASES)


BASE = Path(tempfile.mkdtemp(prefix="inct4-fixture-"))
BOARDS_BY_ID = {bid: build_board(bid, BASE) for bid, _n, _c in BOARDS}
BOARD_NAME = {bid: name for bid, name, _c in BOARDS}
BOARD_COLOUR = {bid: colour for bid, _n, colour in BOARDS}

# ---------------------------------------------------------------------------
# the lens composed in memory (mirrors lens.compose / lens.origin, I-T3-1)
# ---------------------------------------------------------------------------
Origin = namedtuple("Origin", "board_id board_name board_colour own original_id")
ORIGIN: dict[int, Origin] = {}


def compose_lens(tag: str | None) -> Board:
    projects, tasks, board_ids = [], [], []
    for bid, _name, _colour in BOARDS:
        b = BOARDS_BY_ID[bid]
        own = bid == "dev"
        pids = set()
        pmap = {}
        for p in b.projects:
            tags = p.extra.get("tags") or []
            if p.archived or (tag is not None and tag not in tags):
                continue
            if own:
                p2 = p
            else:
                # I-T3-1: another board's objects are copies with
                # `<entry id>:<original id>` ids; dependencies remapped.
                p2 = copy.copy(p)
                p2.extra = dict(p.extra)
                p2.id = f"{bid}:{p.id}"
            projects.append(p2)
            ORIGIN[id(p2)] = Origin(bid, BOARD_NAME[bid], BOARD_COLOUR[bid], own, p.id)
            pids.add(p.id)
            pmap[p.id] = p2.id
            if bid not in board_ids:
                board_ids.append(bid)
        for t in b.tasks:
            if t.project_id not in pids:
                continue
            if own:
                t2 = t
            else:
                t2 = copy.copy(t)
                t2.extra = dict(t.extra)
                t2.id = f"{bid}:{t.id}"
                t2.project_id = pmap[t.project_id]
                t2.depends_on = [f"{bid}:{d}" if d in pids else d
                                 for d in t.depends_on]
            tasks.append(t2)
            ORIGIN[id(t2)] = Origin(bid, BOARD_NAME[bid], BOARD_COLOUR[bid], own, t.id)
    # R-E1-8 / R-E1-11: LensBoard.path is the open board's own path, never a
    # synthetic file beside the open board's folder.
    lb = Board(projects, tasks, BOARDS_BY_ID["dev"].path,
               BOARDS_BY_ID["dev"].settings, PHASES)
    word = "every board" if tag is None else f"# {tag}"
    lb.label = (f"{word} · {len(board_ids)} boards · {len(projects)} projects", "lens")
    return lb


def sim_origin(item) -> Origin | None:
    """`lens.origin(lens, item)` as incT4 may read it: None outside a lens."""
    return ORIGIN.get(id(item)) if item is not None else None


# ---------------------------------------------------------------------------
# the prototype's drawing wrappers, mirrored in this process only
# ---------------------------------------------------------------------------
views.HEX.setdefault("lens-chip", f"#0d1117 on {views.HEX['accent']}")
for _c in models.PROJECT_COLORS:
    views.HEX.setdefault(f"chip-{_c}", f"#0d1117 on {views.board_hex(_c)}")
views.HEX.setdefault("chip-violet", f"#0d1117 on {views.HEX['violet']}")

_orig_board_chip = views.board_chip
_orig_board_chip_text = views.board_chip_text


def _lens_parts(label):
    word, _, rest = label[0].partition(" · ")
    return word, rest


def board_chip(label):
    if label and len(label) == 2 and label[1] == "lens":
        word, rest = _lens_parts(label)
        return (f"[b {views.HEX['lens-chip']}] {views.escape(word)} [/]"
                f"[{views.HEX['mut']}] {views.escape(rest)} [/] ")
    if label:
        name, colour = label
        return _orig_board_chip((flat_name(name), colour))
    return _orig_board_chip(label)


def board_chip_text(label):
    if label and len(label) == 2 and label[1] == "lens":
        word, rest = _lens_parts(label)
        out = Text(f" {word} ", style=f"bold {views.HEX['lens-chip']}")
        out.append(f" {rest} ", style=views.HEX["mut"])
        return out
    if label:
        name, colour = label
        return _orig_board_chip_text((flat_name(name), colour))
    return _orig_board_chip_text(label)


views.board_chip = board_chip
views.board_chip_text = board_chip_text
app_module.board_chip_text = board_chip_text

_orig_band_facts = views._band_facts


def _band_facts(band, today, board, finish=""):
    facts = _orig_band_facts(band, today, board, finish)
    o = sim_origin(band.project) if band.project is not None else None
    if o is not None:
        tone = (f"chip-{o.board_colour}"
                if o.board_colour in models.PROJECT_COLORS else "chip-violet")
        facts = [(f" {views.fit(flat_name(o.board_name), 14).rstrip()} ",
                  tone, True), (" ", "mut")] + facts
    return facts


views._band_facts = _band_facts

# per-card board marks in priority/horizon grouping (grouped and lanes)
_CARD_MARK = False
_orig_kanban_card = views.kanban_card
_orig_card_cell = views.card_cell


def _task_origin_mark(board, task):
    p = board.project_by_id(task.project_id)
    o = sim_origin(p) if p is not None else None
    if o is None:
        return ""
    return f"[{views.board_hex(o.board_colour)}]▌[/]"


def kanban_card(task, board, wc, selected, *, today, marks=None, tag=None):
    if _CARD_MARK:
        mark = _task_origin_mark(board, task)
        if mark and wc > 1:
            r1, r2 = _orig_kanban_card(task, board, wc - 1, selected,
                                       today=today, marks=marks, tag=tag)
            return mark + r1, " " + r2
    return _orig_kanban_card(task, board, wc, selected, today=today,
                             marks=marks, tag=tag)


def card_cell(task, board, wc, selected, **kwargs):
    if _CARD_MARK:
        mark = _task_origin_mark(board, task)
        if mark and wc > 1:
            return mark + _orig_card_cell(task, board, wc - 1, selected, **kwargs)
    return _orig_card_cell(task, board, wc, selected, **kwargs)


views.kanban_card = kanban_card
views.card_cell = card_cell


def _board_mark(colour: str) -> str:
    return f"[{views.board_hex(colour)}]▌[/]"


_orig_gantt_group_label = views._gantt_group_label


def _gantt_group_label(g, label_w, paged=False):
    o = sim_origin(g.project) if g.project is not None else None
    if o is None:
        return _orig_gantt_group_label(g, label_w, paged)
    return _board_mark(o.board_colour) + _orig_gantt_group_label(g, label_w - 1, paged)


views._gantt_group_label = _gantt_group_label

_orig_all_label = views._all_label


def _all_label(p, ts, g, on, caret):
    o = sim_origin(p)
    if o is None:
        return _orig_all_label(p, ts, g, on, caret)
    return _board_mark(o.board_colour) + _orig_all_label(
        p, ts, g._replace(label_w=g.label_w - 1), on, caret)


views._all_label = _all_label

# ---------------------------------------------------------------------------
# the examples
# ---------------------------------------------------------------------------
o: dict = {
    "today": TODAY.isoformat(),
    "widths": [196, 194, 118, 80],
    "board_chip_cells": 14,
    "board_colours": {name: views.board_hex(colour) for bid, name, colour in BOARDS},
    "accent": views.HEX["accent"],
    "mut": views.HEX["mut"],
    "ink": views.HEX["ink"],
    "tag_chip_colour": views.HEX["lens-chip"],
}

ACME = compose_lens("acme")
EVERY = compose_lens(None)
assert [p.name for p in ACME.projects] == ["Portal Acme", "Contrato Acme", "Soporte Acme"]
assert [p.name for p in EVERY.projects][:4] == ["Portal Acme", "App móvil", "Ingest de datos", "Infra"]
o["lens_counts"] = {
    "acme": {"boards": len({sim_origin(p).board_id for p in ACME.projects}),
             "projects": len(ACME.projects), "tasks": len(ACME.tasks)},
    "every": {"boards": len({sim_origin(p).board_id for p in EVERY.projects}),
              "projects": len(EVERY.projects), "tasks": len(EVERY.tasks)},
}
o["lens_labels"] = {"acme": ACME.label[0], "every": EVERY.label[0]}
assert ACME.label[0] == "# acme · 3 boards · 3 projects"
assert EVERY.label[0] == "every board · 3 boards · 10 projects"
o["lens_label_tuple"] = {
    "acme": list(ACME.label),
    "every": list(EVERY.label),
    "marker_is_board_colour": "lens" in models.PROJECT_COLORS,
}
assert ACME.label[1] == "lens" and EVERY.label[1] == "lens"
assert not o["lens_label_tuple"]["marker_is_board_colour"]

# --- kanban: the board chip on each project band, at 196/194/118/80 ---------
o["board_chip_cut"] = []
for name in ("Desarrollo", "Plataforma de operaciones del equipo", "開発チーム東京本社", "A😀B"):
    fitted = views.fit(name, 14).rstrip()
    fact = f" {fitted} "
    o["board_chip_cut"].append({
        "name": name, "vis": views.vis(name), "fitted": fitted,
        "fitted_vis": views.vis(fitted), "fact": fact, "fact_cells": views.vis(fact),
    })

o["kanban"] = {}
for w in (196, 194, 118, 80):
    lines = views.render_kanban(ACME, False, None, TODAY, width=w, height=60).plain.split("\n")
    bands = [ln for ln in lines if " ▐ " in ln and ln.lstrip().startswith(tuple(
        views.fit(n, 14).rstrip() for _b, n, _c in BOARDS))]
    assert len(bands) == 3, (w, bands)
    assert all(views.vis(ln) == w for ln in bands), [views.vis(ln) for ln in bands]
    high = next(ln for ln in lines if ln.startswith("── high"))
    o["kanban"][str(w)] = {
        "head": lines[0].rstrip(),
        "high_band": high.rstrip(),
        "bands": [ln.rstrip() for ln in bands],
        "band_plain_lengths": [views.vis(ln) for ln in bands],
    }
o["band_chip_styles"] = {
    name: f"bold #0d1117 on {views.board_hex(colour)}"
    for _bid, name, colour in BOARDS
}
o["board_hex_unknown"] = views.board_hex("not-a-colour")
o["board_hex_unknown_fallback"] = views.HEX["violet"]


def _one_project_lens(bid: str, board_name: str, board_colour: str,
                      *, project_name: str = "Proyecto raro",
                      label: str = "# rare · 1 board · 1 project") -> Board:
    p = Project(id=f"{bid}-p", name=project_name, color="sky")
    t = Task(id=f"{bid}-t", title="Tarea", project_id=p.id, phase="Doing",
             start_date=_d(-1), due_date=_d(5))
    ORIGIN[id(p)] = Origin("dev", board_name, board_colour, True, p.id)
    lb = Board([p], [t], BASE / bid / "board.json",
               BOARDS_BY_ID["dev"].settings, PHASES)
    lb.label = (label, "lens")
    return lb


# E3-T4-2: an unknown or hostile board colour draws the chip in violet, never
# a KeyError in the static HEX lookup
o["unknown_colour_band"] = {}
for key, colour in (("not_a_colour", "not-a-colour"),
                    ("hostile_colour", "not-a-colour] [bold red")):
    lb = _one_project_lens(f"uc-{key}", "Tablero raro", colour)
    lines = views.render_kanban(lb, False, None, TODAY, width=118, height=30).plain.split("\n")
    band = next(ln for ln in lines if " ▐ " in ln)
    o["unknown_colour_band"][key] = {
        "colour": colour,
        "board_hex": views.board_hex(colour),
        "tone": "chip-violet",
        "chip_style": f"bold {views.HEX['chip-violet']}",
        "band": band.rstrip(),
    }
    assert o["unknown_colour_band"][key]["board_hex"] == views.HEX["violet"]
    assert "▐ " in band

# E3-T4-3: the board mark on every kanban presentation and grouping mode
o["kanban_modes"] = {"matrix": {}, "lanes": {}, "priority": {}, "horizon": {}}
_MATRIX_LABEL_W = lambda w: max(6, min(14, views._clamp_width(w) // 5))
for w in (196, 194, 118, 80):
    lw = _MATRIX_LABEL_W(w)
    text = views.render_kanban(ACME, False, None, TODAY, width=w, height=60,
                               presentation="matrix")
    lines = text.plain.split("\n")
    projs = ACME.visible_projects(False)
    rows = [ln for ln in lines if ln[:2] == "▐ "]
    assert len(rows) == len(projs) == 3, (w, rows)
    marked = []
    for ln, p in zip(rows, projs):
        o_ = sim_origin(p)
        assert o_ is not None
        marked.append(("▌▐ " + views.fit(p.name, lw - 3)) + ln[lw:])
    o["kanban_modes"]["matrix"][str(w)] = {
        "label_w": lw,
        "rows": [ln.rstrip() for ln in marked],
        "marker_hex": [views.board_hex(sim_origin(p).board_colour) for p in projs],
    }
    # lanes, group=project: the lane label starts with the board mark
    lw_lanes = 18
    text = views.render_kanban(ACME, False, None, TODAY, width=w, height=60,
                               presentation="lanes", group="project")
    lines = text.plain.split("\n")
    rows = [ln for ln in lines if ln[:2] == "▐ "]
    assert len(rows) == len(projs) == 3, (w, rows)
    marked = []
    for ln, p in zip(rows, projs):
        o_ = sim_origin(p)
        assert o_ is not None
        marked.append(("▌▐ " + views.fit(p.name.upper(), lw_lanes - 3)) + ln[lw_lanes:])
    o["kanban_modes"]["lanes"][str(w)] = {
        "label_w": lw_lanes,
        "rows": [ln.rstrip() for ln in marked],
        "marker_hex": [views.board_hex(sim_origin(p).board_colour) for p in projs],
    }
    # priority and horizon grouping: every card row starts with its board mark
    for mode in ("priority", "horizon"):
        _CARD_MARK = True
        try:
            text = views.render_kanban(ACME, False, None, TODAY, width=w,
                                       height=60, presentation="grouped",
                                       group=mode)
        finally:
            _CARD_MARK = False
        lines = text.plain.split("\n")
        hits = [ln for ln in lines if "▌" in ln]
        n_marks = sum(ln.count("▌") for ln in lines)
        assert hits and n_marks, (w, mode)
        o["kanban_modes"][mode][str(w)] = {
            "marked_cards": n_marks,
            "sample": hits[0].rstrip(),
            "all_marked": all("▌" in ln for ln in hits),
        }
        # lanes with the same grouping also mark every card
        _CARD_MARK = True
        try:
            text = views.render_kanban(ACME, False, None, TODAY, width=w,
                                       height=60, presentation="lanes",
                                       group=mode)
        finally:
            _CARD_MARK = False
        lines_l = text.plain.split("\n")
        hits_l = [ln for ln in lines_l if "▌" in ln]
        n_marks_l = sum(ln.count("▌") for ln in lines_l)
        assert hits_l and n_marks_l, (w, mode, "lanes")
        o["kanban_modes"][mode][f"{w}-lanes"] = {
            "marked_cards": n_marks_l,
            "sample": hits_l[0].rstrip(),
            "all_marked": all("▌" in ln for ln in hits_l),
        }

# E3-T4-4: newline/tab in a board name is flattened to one line before any chip
o["whitespace_board_name"] = {}
for key, raw in (("short", "A\nB\tC"), ("long", "Desarrollo\ncomercial")):
    lb = _one_project_lens(f"ws-{key}", raw, "sky", project_name="Proyecto ws")
    lines = views.render_kanban(lb, False, None, TODAY, width=118, height=30).plain.split("\n")
    band = next(ln for ln in lines if " ▐ " in ln)
    head = lines[0]
    flat = flat_name(raw)
    chip_label = (raw, "sky")
    chip_markup = views.board_chip(chip_label)
    chip_text = views.board_chip_text(chip_label)
    non_lens_head = views._strip(views.header("KANBAN · grouped", "1 tasks",
                                              118, chip=chip_label))
    o["whitespace_board_name"][key] = {
        "raw": raw,
        "flat": flat,
        "fitted": views.fit(flat, 14).rstrip(),
        "band": band.rstrip(),
        "band_one_line": not any(ch in band for ch in "\n\t\r"),
        "head": head.rstrip(),
        "head_one_line": not any(ch in head for ch in "\n\t\r"),
        "non_lens_head": non_lens_head.rstrip(),
        "non_lens_head_one_line": not any(ch in non_lens_head for ch in "\n\t\r"),
        "chip_markup": chip_markup,
        "chip_plain": views._strip(chip_markup),
        "chip_text_plain": chip_text.plain,
        "chip_one_line": not any(ch in chip_text.plain for ch in "\n\t\r"),
    }
    assert o["whitespace_board_name"][key]["band_one_line"]
    assert o["whitespace_board_name"][key]["head_one_line"]
    assert o["whitespace_board_name"][key]["non_lens_head_one_line"]
    assert o["whitespace_board_name"][key]["chip_one_line"]
    assert flat in o["whitespace_board_name"][key]["chip_plain"]

# a long board and project name at 80: the chip is 14 cells and the band rule
# clips the remaining facts at the panel width
LONG_BOARD = "Plataforma de operaciones del equipo"
LONG_PROJECT = ("Portal Acme — migración completa de la plataforma")
long_proj = Project(id="lp", name=LONG_PROJECT, color="sky")
long_task = Task(id="lt", title="Una tarea cualquiera", project_id="lp", phase="Doing",
                 start_date=_d(-2), due_date=_d(10), priority="normal")
ORIGIN[id(long_proj)] = Origin("dev", LONG_BOARD, "sky", True, "lp")
LONG = Board([long_proj], [long_task], BASE / "long" / "board.json",
             BOARDS_BY_ID["dev"].settings, PHASES)
LONG.label = ("# acme · 1 board · 1 project", "lens")
o["kanban_long"] = {}
for w in (196, 194, 118, 80):
    lines = views.render_kanban(LONG, False, None, TODAY, width=w, height=30).plain.split("\n")
    band = next(ln for ln in lines if " ▐ " in ln)
    assert views.vis(band) == w
    o["kanban_long"][str(w)] = band.rstrip()

# --- gantt labels: ▌ before the project label, label_w - 1 -------------------
o["gantt"] = {}
for w in (196, 118, 80):
    label_w, _chip_w, _field_w = views.gantt_columns(w)
    lines = views.render_gantt(ACME, False, None, TODAY, width=w, height=40).plain.split("\n")
    labels = [ln[:label_w].rstrip() for ln in lines if ln.startswith("▌")]
    assert len(labels) == 3, (w, labels)
    o["gantt"][str(w)] = {"label_w": label_w, "labels": labels,
                          "marker_hex": [views.board_hex(sim_origin(p).board_colour)
                                         for p in ACME.projects]}

long_board_v = Board([long_proj], [long_task], BASE / "long2" / "board.json",
                     BOARDS_BY_ID["dev"].settings, PHASES)
long_board_v.label = LONG.label
o["gantt_long"] = {}
for w in (196, 118, 80):
    label_w, _cw, _fw = views.gantt_columns(w)
    lines = views.render_gantt(long_board_v, False, None, TODAY, width=w, height=30).plain.split("\n")
    lab = next(ln[:label_w].rstrip() for ln in lines if ln.startswith("▌"))
    o["gantt_long"][str(w)] = {"label_w": label_w, "label": lab,
                               "name_cells": views.vis(views.fit(LONG_PROJECT, 14))}

# --- presentation view 3 project labels: ▌ before _all_label -----------------
o["present_labels"] = {}
for w, h in ((196, 62), (194, 29), (118, 30), (80, 24)):
    pa = views.render_present_all(ACME, ("proj", ACME.projects[0].id), TODAY, w, h)
    tw = pa.timeline_w
    label_w, _chip_w, _fw = views._present_cols(tw, tw >= 100)
    lines = pa.timeline.plain.split("\n")
    labels = [ln[:label_w].rstrip() for ln in lines if "■ " in ln[:label_w]]
    assert len(labels) == 3, (w, labels)
    o["present_labels"][str(w)] = {
        "timeline_w": tw, "label_w": label_w, "labels": labels,
        "header": lines[0].rstrip(),
    }

long_present = Board([long_proj], [long_task], BASE / "long3" / "board.json",
                     BOARDS_BY_ID["dev"].settings, PHASES)
long_present.label = LONG.label
for spec in ((118, 30), (80, 24)):
    w, h = spec
    pa = views.render_present_all(long_present, ("proj", long_proj.id), TODAY, w, h)
    tw = pa.timeline_w
    lw, _cw, _fw = views._present_cols(tw, tw >= 100)
    line = next(ln for ln in pa.timeline.plain.split("\n") if "■ " in ln[:lw])
    o["present_labels"][f"long-{w}"] = {"timeline_w": tw, "label_w": lw,
                                        "label": line[:lw].rstrip()}

# the presentation label's shed order when the marker spends one cell: a
# project with an 8-cell name keeps `1 open ▲1 in 10d` at label_w 30 without the
# marker, and loses the due (priority 0, shed first) at 29 with the marker
SHED_PROJ = Project(id="sp", name="Acme Web", color="sky")
SHED_TASK = Task(id="st", title="Tarea", project_id="sp", phase="Doing",
                 start_date=_d(-2), due_date=_d(-1))
ORIGIN[id(SHED_PROJ)] = Origin("dev", "Desarrollo", "sky", True, "sp")
SHED = Board([SHED_PROJ], [SHED_TASK], BASE / "shed" / "board.json",
             BOARDS_BY_ID["dev"].settings, PHASES)
SHED.label = ACME.label
_sched_plan = views._all_plan(SHED)
_sched_tw = 171
_sched_lw, _sched_cw, _sched_fw = views._present_cols(_sched_tw, True)
_sched_ax = views._all_axis(_sched_plan, _sched_fw, TODAY)
_sched_g = views._PresentGeo(_sched_tw, _sched_lw, _sched_cw, _sched_fw, _sched_ax,
                             set(), TODAY, True, "dim", SHED)
_sched_ts = _sched_plan[0][1]
o["present_label_shed"] = {
    "label_w": _sched_lw,
    "no_marker": views._strip(_orig_all_label(SHED_PROJ, _sched_ts, _sched_g, True, "▾")).rstrip(),
    "with_marker": views._strip(views._all_label(
        SHED_PROJ, _sched_ts, _sched_g, True, "▾")).rstrip(),
}

# --- the lens chip in every head row (and the presentation key line) ---------
o["head"] = {}
for key, lens in (("acme", ACME), ("every", EVERY)):
    o["head"][key] = {
        "label": lens.label[0],
        "board_chip_markup": views.board_chip(lens.label),
        "board_chip_plain": views._strip(views.board_chip(lens.label)),
        "chip_text_plain": views.board_chip_text(lens.label).plain,
        "chip_text_cells": views.board_chip_text(lens.label).cell_len,
    }
    for w in (196, 118, 80):
        lines = views.render_kanban(lens, False, None, TODAY, width=w, height=30).plain.split("\n")
        o["head"][key][f"kanban_head_{w}"] = lines[0].rstrip()
        glines = views.render_gantt(lens, False, None, TODAY, width=w, height=30).plain.split("\n")
        o["head"][key][f"gantt_head_{w}"] = glines[0].rstrip()
# the too-narrow fallback: the whole title (chip included) is cut in bright literal
o["head"]["fallback"] = {
    "width": 20,
    "plain": views._strip(views.header("KANBAN · grouped", "11 tasks", 20,
                                       chip=ACME.label)).rstrip(),
    "is_literal": True,
}

# origin probing (LLR-5637.1): the lens rows have an origin, a board row does not
_non_lens = Project(id="np", name="Not in a lens", color="sky")
o["origin_probe"] = {
    "lens_projects": sum(1 for p in ACME.projects if sim_origin(p) is not None),
    "lens_tasks": sum(1 for t in ACME.tasks
                      if sim_origin(ACME.project_by_id(t.project_id)) is not None),
    "non_lens_project_origin": sim_origin(_non_lens) is not None,
    "boards": [bid for bid, _n, _c in BOARDS
               if any(sim_origin(p).board_id == bid for p in ACME.projects)],
    "names": {p.name: sim_origin(p).board_name for p in ACME.projects},
}
assert o["origin_probe"]["non_lens_project_origin"] is False

# presentation key line (`_hint`) on the lens at 196/118/80
hint = {}
for key, lens in (("acme", ACME), ("every", EVERY)):
    scr = app_module.PresentScreen(lens, lens.projects[0].id, lens.projects[0].name, None)
    for w in (196, 118, 80):
        hint.setdefault(key, {})[str(w)] = scr._hint(w).plain.rstrip()
    chip = views.board_chip_text(lens.label)
    hint[key]["chip_cells"] = chip.cell_len
    cut = chip.copy()
    cut.truncate(max(0, 36 - 2 - 9), overflow="ellipsis")
    hint[key]["chip_cut_36"] = cut.plain
o["present_hint"] = hint

# --- R presents the lens in all three views ----------------------------------
gantt_hdr = views.render_present(ACME, "p-portal", "t-sso", TODAY, 118, 30, "gantt")
split_hdr = views.render_present(ACME, "p-portal", "t-sso", TODAY, 118, 30, "split")
pa_all = views.render_present_all(ACME, ("proj", ACME.projects[0].id), TODAY, 118, 30)
o["present_headers"] = {
    "gantt": gantt_hdr.plain.split("\n")[0].rstrip(),
    "split": split_hdr.plain.split("\n")[0].rstrip(),
    "all": pa_all.timeline.plain.split("\n")[0].rstrip(),
    "foreign_gantt": views.render_present(
        ACME, "com:c-acme", "com:t-renov", TODAY, 118, 30, "gantt").plain.split("\n")[0].rstrip(),
    "projects_in_all": len(pa_all.rail_stops) or len(ACME.projects),
    "present_project_id": views.present_project_id(ACME, "t-sso", None),
    "present_project_id_foreign": views.present_project_id(ACME, "com:t-renov", None),
    "file_view12": views.present_name("Portal Acme", TODAY),
    "file_view3": views.present_name(None, TODAY),
}
assert o["present_headers"]["present_project_id"] == "p-portal"
assert o["present_headers"]["present_project_id_foreign"] == "com:c-acme"
assert o["present_headers"]["projects_in_all"] == 3

o["present_frame_no_chip"] = {}
for key, lens in (("acme", ACME), ("every", EVERY)):
    frame = views.render_present_all(lens, None, TODAY, 118, 30).frame.plain
    o["present_frame_no_chip"][key] = {
        "has_tag": ("# acme" in frame) if key == "acme" else ("every board" in frame)}

assert not any(v["has_tag"] for v in o["present_frame_no_chip"].values())

EMPTY = Board([], [], BOARDS_BY_ID["dev"].path,
              BOARDS_BY_ID["dev"].settings, PHASES)
EMPTY.label = ("# acme · 0 boards · 0 projects", "lens")
o["empty_present"] = {
    "present_project_id": views.present_project_id(EMPTY, None, None),
}
assert o["empty_present"]["present_project_id"] is None

# --- the x HTML deck: one lane per origin board, each project names its board -
def lane_for_scope(lens: Board, project_id: str | None):
    """The deck's boards for a lens: one lane per origin board of the projects
    in scope (views.present_deck_boards' planned lens path, via lens.origin)."""
    if project_id is None:
        scope = list(lens.projects)
    else:
        p = lens.project_by_id(project_id)
        scope = [p] if p is not None else []
    order = []
    by = {}
    for p in scope:
        o_ = sim_origin(p)
        assert o_ is not None, p
        if o_.board_id not in by:
            by[o_.board_id] = {"name": o_.board_name, "colour": o_.board_colour,
                               "projects": [], "tasks": []}
            order.append(o_.board_id)
        by[o_.board_id]["projects"].append(p)
    for t in lens.tasks:
        p = lens.project_by_id(t.project_id)
        if p in scope:
            by[sim_origin(p).board_id]["tasks"].append(t)
    lanes = []
    for bid in order:
        info = by[bid]
        proxy = Board(info["projects"], info["tasks"], lens.path,
                      lens.settings, lens.phases)
        lanes.append((bid, info["name"], info["colour"], proxy))
    return lanes


def deck_page(lens: Board, project_id: str | None) -> tuple[str, list]:
    lanes = lane_for_scope(lens, project_id)
    d = report_html.extract(lanes, {}, {}, TODAY, project=None)
    return report_deck.render(d), lanes


page3, lanes3 = deck_page(ACME, None)
slides = re.findall(r'<section class="slide" data-project=.*?</section>', page3, re.S)
slide_boards = []
for s in slides:
    name = html.unescape(re.search(r'<span class="pname">(.*?)</span>', s, re.S).group(1))
    sub = html.unescape(re.search(r'<p class="sub">(.*?)</p>', s, re.S).group(1))
    slide_boards.append({"project": name, "sub": sub, "board": sub.split(" · ")[0]})
overview = page3.split('<h2>All projects — the overview</h2>', 1)[1].split(
    '<section class="slide" data-project=', 1)[0]
overview_boards = list(dict.fromkeys(html.unescape(x) for x in re.findall(
    r'<text[^>]*class="bd"[^>]*>(.*?)</text>', overview)))
cover = page3.split('<section class="slide cover">', 1)[1].split("</section>", 1)[0]
cover_rows = [html.unescape(x) for x in re.findall(r"<tr><td>(.*?)</td>", cover)]
assert [x["board"] for x in slide_boards] == ["Desarrollo", "Comercial", "Operación"]
assert overview_boards == ["Desarrollo", "Comercial", "Operación"], overview_boards
assert cover_rows == ["Desarrollo", "Comercial", "Operación"]
folder = Path(ACME.path).parent / "reports"
open_folder = BOARDS_BY_ID["dev"].path.parent
other_folders = {b.path.parent for bid, b in BOARDS_BY_ID.items() if bid != "dev"}
assert ACME.path == BOARDS_BY_ID["dev"].path
o["deck"] = {
    "lanes": [{"id": b[0], "name": b[1], "colour": b[2]} for b in lanes3],
    "slides": slide_boards,
    "overview_boards": overview_boards,
    "cover_rows": cover_rows,
    "sha256_view3": hashlib.sha256(page3.encode("utf-8")).hexdigest(),
    "excluded_projects_absent": all(name not in page3 for name in
                                    ("App móvil", "Propuesta Globex", "Guardias")),
    "reports_folder_relative": "/".join(folder.relative_to(BASE).parts),
    "reports_folder_is_open_board": folder == open_folder / "reports",
    "reports_folder_beside_synthetic": Path(ACME.path).name == "lens-never-written.json",
    "reports_folder_in_other_board": folder.parent in other_folders,
}
assert o["deck"]["reports_folder_relative"] == "dev/reports"
assert o["deck"]["reports_folder_is_open_board"]
assert not o["deck"]["reports_folder_beside_synthetic"]
assert not o["deck"]["reports_folder_in_other_board"]
assert o["deck"]["excluded_projects_absent"]
page1, lanes1 = deck_page(ACME, "p-portal")
o["deck"]["view1_lanes"] = [{"id": b[0], "name": b[1]} for b in lanes1]
o["deck"]["view1_slide_boards"] = [
    html.unescape(re.search(r'<p class="sub">(.*?)</p>',
                            s, re.S).group(1)).split(" · ")[0]
    for s in re.findall(r'<section class="slide" data-project=.*?</section>', page1, re.S)]
assert o["deck"]["view1_slide_boards"] == ["Desarrollo"]

# --- S1: hostile board/project/tag text stays literal / escaped --------------
HOSTILE_BOARD = '<script>&"x"'
HOSTILE_PROJECT = "Portal [bold]Acme[/bold]\\"
HOSTILE_TAG = "[red]acme[/red]"
hostile_proj = Project(id="hp", name=HOSTILE_PROJECT, color="sky")
hostile_task = Task(id="ht", title="Hostile task", project_id="hp", phase="Doing",
                    start_date=_d(0), due_date=_d(5))
ORIGIN[id(hostile_proj)] = Origin("dev", HOSTILE_BOARD, "sky", True, "hp")
HL = Board([hostile_proj], [hostile_task], BASE / "hostile" / "board.json",
           BOARDS_BY_ID["dev"].settings, PHASES)
HL.label = (f"{HOSTILE_TAG} · 1 board · 1 project", "lens")

# markup seat: band chip, gantt label, present label and head chip print literally
h_lines = views.render_kanban(HL, False, None, TODAY, width=118, height=30).plain.split("\n")
h_band = next(ln for ln in h_lines if " ▐ " in ln)
h_gantt = next(ln for ln in views.render_gantt(
    HL, False, None, TODAY, width=118, height=30).plain.split("\n") if " ▐ " in ln or ln.startswith("▌"))
h_label = h_gantt[:views.gantt_columns(118)[0]].rstrip()
h_head = h_lines[0].rstrip()
p_host, _ = deck_page(HL, None)
o["hostile"] = {
    "board": HOSTILE_BOARD,
    "project": HOSTILE_PROJECT,
    "tag": HOSTILE_TAG,
    "band": h_band.rstrip(),
    "band_chip_literal": views.fit(HOSTILE_BOARD, 14).rstrip() in h_band,
    "gantt_label": h_label,
    "gantt_project_literal": h_label.startswith("▌") and "Portal [bold]Acme[/bold]\\" in views.render_gantt(
        HL, False, None, TODAY, width=196, height=30).plain,
    "head": h_head,
    "head_tag_literal": "[red]acme[/red]" in h_head,
    "deck_raw_script": "<script>&" in p_host,
    "deck_escaped_board": "&lt;script&gt;&amp;&quot;x&quot;" in p_host,
    "deck_escaped_project": "Portal [bold]Acme[/bold]\\" in html.unescape(p_host),
    "chip_plain": views._strip(views.board_chip(HL.label)),
}
assert o["hostile"]["band_chip_literal"] and o["hostile"]["head_tag_literal"]
assert not o["hostile"]["deck_raw_script"] and o["hostile"]["deck_escaped_board"]

# a control byte in a board file is stripped by the load rule before it can
# reach any chip, label or export
ctrl_path = BASE / "ctrl" / "board.json"
ctrl_path.parent.mkdir(parents=True, exist_ok=True)
ctrl_path.write_text(json.dumps({
    "phases": PHASES,
    "projects": [{"id": "cp", "name": "\x07Portal", "color": "sky"}],
    "tasks": [],
}), encoding="utf-8")
_loaded = Board.load(ctrl_path)
o["control_example"] = {
    "raw": "\x07Portal",
    "loaded": _loaded.projects[0].name,
    "stripped_by_load": _loaded.projects[0].name == "Portal",
    "registry_raw": "\x07Board",
    "registry_cleaned": boards_module.clean_name("\x07Board"),
}
assert o["control_example"]["stripped_by_load"]
assert o["control_example"]["registry_cleaned"] == "Board"

# --- the keys used and their delivery evidence -------------------------------
o["keys"] = {
    "present": next(k.keys for k in keymap.KEYMAP if k.action == "present"),
    "present_views": next(k.show for k in keymap.PRESENT_KEYS
                          if any(a.startswith("view(") for _k, a in k.binds)),
    "export": next(k.show for k in keymap.PRESENT_KEYS
                   if any(a == "export" for _k, a in k.binds)),
    "present_bindings": [b for row in keymap.PRESENT_KEYS for b, _a in row.binds],
}

# R-E3-3: the milestone-class manager's head names `%` (moved from incT3,
# E3-T3-6; amends the head text of canon LLR-2606.3)
_empty_marks = marks_module.Directory(BASE / "marks.json")
o["marks_head"] = {}
for w in (196, 118, 80):
    orig = views.render_marks(_empty_marks, 0, w, 8).plain.split("\n")[0].rstrip()
    assert orig.startswith("# Milestone classes"), orig
    new = orig.replace("# Milestone classes", "% Milestone classes", 1)
    o["marks_head"][str(w)] = new
    assert new.startswith("% Milestone classes")
    assert "# Milestone classes" not in new

# --- the shipped golden sets for the no-lens byte-identity threshold ---------
def _counts(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    out = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    if "rows" in d:                 # milestone_row_present_base.json
        out["rows"] = sum(len(v) for v in d["rows"].values())
        out["row_frames"] = len(d["rows"])
        out["hints"] = len(d["hint"])
        out["deck_hashes"] = len(d["deck_l0"]) + len(d["deck_app"])
    else:                           # band_shed_*_frames.json
        out["lines"] = sum(len(m) for vs in d.values() for m in vs.values())
    return out


o["goldens"] = {
    "band_base": {"path": "tests/band_shed_base_frames.json",
                  **_counts(ROOT / "tests/band_shed_base_frames.json")},
    "band_app": {"path": "tests/band_shed_app_frames.json",
                 **_counts(ROOT / "tests/band_shed_app_frames.json")},
    "present": {"path": "tests/milestone_row_present_base.json",
                **_counts(ROOT / "tests/milestone_row_present_base.json")},
}
assert o["goldens"]["band_base"]["lines"] == 17
assert o["goldens"]["band_app"]["lines"] == 17
assert o["goldens"]["present"]["rows"] == 22
assert o["goldens"]["present"]["hints"] == 6
assert o["goldens"]["present"]["deck_hashes"] == 6

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
