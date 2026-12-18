"""Compute the examples quoted in incG4/01-requirements.md.

Mirrors the incG4 rules for (a) the start notice that lists the roadblocks
without follow-up across every active board and (b) the entries block of the
presentation (`R`) and its HTML deck:

* the notice's toast geometry is read from Textual 8.2.2's own `Toast`
  stylesheet (`taskboard`'s installed `textual.widgets._toast`), not typed:
  width 60, max-width 50%, padding 1 1; its content width at terminal width W is
  the PAINTED one (R-BE-2, F-CAP-2), measured on a bare Textual app:
  `min(60, (W - rack_bar) * 50 // 100) - 2 - border_left` (57 at 196 and 194, 55 at
  118, 36 at 80);
* the notice lines, elision, unreadable-board lines and footer follow the
  prototype (`prototypes/stages/common.py` `start_notice`) and the pinned
  batch-5 wording for a missing/unreadable board (`lens.tag_notices`):
  `<name>: file missing` / `<name>: file unreadable`;
* a roadblock without follow-up is open (no `resolved` entry has `parent` equal
  to its id), its `next` date is before TODAY and its last write (its own `at`
  or the latest follow-up's `at`) is before `next`; `<N>d` is `(TODAY - next)`;
* the presentation's LOG block rows use the pinned `Entry`/`Stage` shapes
  (I-G1-1, I-G2-1), `views.GRID_MONTHS`, `views.vis` and `views.clip`;
* every string is cleaned by the load rule (`models.strip_controls`) and every
  whitespace run flattened to one space before a line is composed;
* the HTML deck escapes every board-derived field with `report._e`
  (`html.escape(..., quote=True)`);
* E3 (2026-12-17): `Roadblock.opened`/`last_note` are ISO date strings and
  `next` an ISO string or None (I-G2-1 as amended under R-E3-1 for E3-G2-7);
  the tail reads `next` through the shipped total `models.parse_iso` and
  formats it through `views.GRID_MONTHS` (an unparsable one draws no date); every frame line (LOG rule, entry
  row, elision) is painted as `_pad(_literal(clipped plain), width)` through
  `views.to_text`, so it is exactly the frame/timeline width (`_present_finish`
  asserts it); the notice reads other boards through a no-write reader (one
  `read_text`, `clean_strings(json.loads(...))`, never `Board.load`/
  `peek_board`), probed on throwaway files beside the shipped `peek_board`;
* the narrow-hint re-baseline (`tests/test_present_narrow.py`) is measured from
  the shipped `PresentScreen._keys_hint` (self-checked against the test's own
  THRESHOLDS literal) and from the incG4 mirror;
* the amended hint rows mirror `app.PresentScreen._keys_hint` with the new
  `e entries` token inserted after the `a show all`/`a all` group and `e`
  added to the compact wording, fitted in display cells (`views.vis`) by the
  shipped first-fits rule and Rich `Text.truncate(..., overflow="ellipsis")`.

TODAY is Thursday 2026-12-17, the round's date. Nothing under `taskboard/` or
`tests/` is edited. Run from the snapshot root with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-03/incG4/examples/compute_examples.py`
(HOME is forced to a throwaway folder before any `taskboard` import).
"""
from __future__ import annotations

import ast
import json
import os
import re
import shutil
import sys
import types
sys.dont_write_bytecode = True
import tempfile
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import NamedTuple

os.environ["HOME"] = tempfile.mkdtemp(prefix="incg4-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from rich.text import Text                                    # noqa: E402
import textual.widgets._toast as _toast_mod                   # noqa: E402

from taskboard import boards, keymap, models, report, views  # noqa: E402
from taskboard.models import strip_controls                  # noqa: E402

TODAY = date(2026, 12, 17)                 # a Thursday (the round's date)
assert TODAY.weekday() == 3, "TODAY must be a Thursday"
WIDTHS = (196, 194, 118, 80)
START_NOTICE_MAX = 8
PRESENT_ENTRY_MAX = 5


# --------------------------------------------------------------------------- #
# the fixture shapes (I-G1-1, I-G2-1) and the stored fixture data
# --------------------------------------------------------------------------- #
class Stage(NamedTuple):
    id: str
    name: str
    start: str | None
    end: str | None
    state: str


class Entry(NamedTuple):
    id: str
    stage: str | None
    kind: str
    at: str
    text: str
    owner: str | None = None
    next: str | None = None
    stakeholders: tuple[str, ...] = ()
    parent: str | None = None
    task_id: str | None = None


class Roadblock(NamedTuple):
    """I-G2-1 as amended by R-E1-3: the entry plus the five derived fields."""
    entry: Entry
    opened: str                      # ISO date (I-G2-1 amended, R-E3-1 / E3-G2-7)
    last_note: str                   # ISO date
    next: str | None                 # ISO date or None, as stored
    owner: str | None
    silent_days: int | None


@dataclass
class ProjectFx:
    id: str
    name: str
    stages: tuple[Stage, ...]
    entries: tuple[Entry, ...]


@dataclass
class BoardFx:
    name: str
    projects: tuple[ProjectFx, ...]


def S(sid, name, start, end, state):
    return Stage(sid, name, start, end, state)


def E(eid, stage, kind, at, text, owner=None, nxt=None, parent=None, task_id=None):
    return Entry(eid, stage, kind, at, text, owner, nxt, (), parent, task_id)


PORTAL = ProjectFx("p-portal", "Portal Acme", (
    S("s1", "Descubrimiento", "2026-11-16", "2026-11-27", "done"),
    S("s2", "Diseño", "2026-11-30", "2026-12-11", "done"),
    S("s3", "Integración", "2026-12-07", "2026-12-23", "active"),
    S("s4", "Lanzamiento", "2026-12-28", "2027-01-15", "planned"),
), (
    E("e1", "s1", "note", "2026-11-16", "Kickoff con Acme; alcance firmado"),
    E("e3", "s2", "roadblock", "2026-12-02", "Acme no aprueba los mockups", "ana", "2026-12-07"),
    E("e3f1", "s2", "followup", "2026-12-04", "Llamada con Laura: cambios menores al menú",
      parent="e3"),
    E("e3r", "s2", "resolved", "2026-12-08", "Aprobados con cambios", parent="e3"),
    E("e4", "s3", "roadblock", "2026-12-09", "El proveedor no entrega la API de pagos",
      "maria", "2026-12-15"),
    E("e4f1", "s3", "followup", "2026-12-10",
      "María escribió al proveedor; promete el viernes", parent="e4"),
    E("e5", "s2", "note", "2026-12-11", "Diseño entregado a desarrollo"),
    E("e4f2", "s3", "followup", "2026-12-14",
      "Sin respuesta; escalado a Jorge López", parent="e4"),
    E("e6", "s3", "roadblock", "2026-12-15", "Ambiente de QA caído", "luis", "2026-12-18"),
    E("e6f1", "s3", "followup", "2026-12-16", "Luis reinstala el servidor de QA", parent="e6"),
    E("e7", "s3", "task", "2026-12-16", "Acme pide SSO: se agrega la tarea", task_id="t-sso"),
))

APP = ProjectFx("p-app", "App móvil", (
    S("m1", "MVP", "2026-12-01", "2026-12-22", "active"),
    S("m2", "Publicación", "2027-01-04", "2027-01-22", "planned"),
), (
    E("m-e1", "m1", "note", "2026-12-03", "Se eligió Flutter para las dos tiendas"),
    E("m-e2", "m1", "roadblock", "2026-12-04", "Cuenta de Apple sin aprobar", "ana", "2026-12-09"),
    E("m-e2f", "m1", "followup", "2026-12-07", "Ticket abierto con Apple", parent="m-e2"),
    E("m-e2r", "m1", "resolved", "2026-12-10", "Apple aprobó la cuenta", parent="m-e2"),
    E("m-e3", "m1", "note", "2026-12-15", "Push probado en Android"),
))

CAMPAIGN = ProjectFx("c-q4", "Campaña Q4", (
    S("q1", "Estrategia", "2026-10-05", "2026-10-16", "done"),
    S("q2", "Producción", "2026-10-19", "2026-11-06", "done"),
    S("q3", "Lanzamiento", "2026-11-09", "2026-11-27", "done"),
), (
    E("q-e1", "q1", "note", "2026-10-05", "Kickoff; presupuesto aprobado"),
    E("q-e2", "q2", "roadblock", "2026-10-22", "El estudio de video cambia de director",
      "carla", "2026-10-26"),
    E("q-e2r", "q2", "resolved", "2026-10-27", "Rodaje reprogramado sin costo", parent="q-e2"),
    E("q-e3", "q2", "roadblock", "2026-10-28", "La imprenta se retrasa 5 días",
      "carla", "2026-11-03"),
    E("q-e3r", "q2", "resolved", "2026-11-04", "Llegaron los impresos", parent="q-e3"),
    E("q-e4", "q2", "note", "2026-11-10", "Producción cerró 4 días tarde por la imprenta"),
    E("q-e5", "q3", "roadblock", "2026-11-12", "Meta rechaza 2 anuncios", "carla", "2026-11-13"),
    E("q-e5r", "q3", "resolved", "2026-11-13", "Anuncios corregidos y aprobados", parent="q-e5"),
    E("q-e6", "q3", "note", "2026-11-27",
      "Lección: pedir prueba de color a la imprenta antes de aprobar"),
    E("q-e7", "q3", "note", "2026-11-27", "Cierre: 18 % sobre la meta de leads"),
))

SUPPORT = ProjectFx("o-acme", "Soporte Acme", (
    S("o1", "Arranque", "2026-12-01", "2026-12-11", "done"),
    S("o2", "Mesa de ayuda", "2026-12-14", "2027-01-29", "active"),
), (
    E("o-e1", "o1", "note", "2026-12-01", "Contrato de soporte firmado"),
    E("o-e2", "o2", "roadblock", "2026-12-11", "Falta acceso VPN a la red de Acme",
      None, "2026-12-14"),
    E("o-e3", "o2", "note", "2026-12-16", "12 tickets la primera semana"),
))

DEV = BoardFx("Desarrollo", (PORTAL, APP))
COM = BoardFx("Comercial", (CAMPAIGN,))
OPS = BoardFx("Operación", (SUPPORT,))

# registry order, then the unreadable/missing active boards
LANES = (
    ("dev", "Desarrollo", "sky", DEV, ""),
    ("com", "Comercial", "lime", COM, ""),
    ("ops", "Operación", "violet", OPS, ""),
    ("qa", "Calidad", "orange", None, "file unreadable"),
    ("legal", "Legal", "pink", None, "file missing"),
)


# --------------------------------------------------------------------------- #
# pure mirrors of the rules
# --------------------------------------------------------------------------- #
def flatten(value: object) -> str:
    """strip_controls, then every whitespace run to one space and strip."""
    s = strip_controls("" if value is None else str(value))
    return re.sub(r"\s+", " ", s).strip()


def pd(iso: str | None) -> date | None:
    """The shipped total parse: a blank or unreadable value is None."""
    return models.parse_iso(iso)


def mon_d_date(d: date) -> str:
    return f"{views.GRID_MONTHS[d.month - 1]} {d.day}"


def mon_d(iso: str) -> str:
    return mon_d_date(date.fromisoformat(iso))


def stage_name(project: ProjectFx, sid: str | None) -> str:
    stage = next((s for s in project.stages if s.id == sid), None)
    return flatten(stage.name) if stage is not None else "no stage"


def _entries_by_parent(project: ProjectFx, rid: str, kind: str) -> list[Entry]:
    return [e for e in project.entries if e.kind == kind and e.parent == rid]


def roadblock_info(project: ProjectFx, e: Entry, today: date) -> dict:
    """Open/resolved and silent_days of a roadblock entry (I-G2-1's rule)."""
    resolved = _entries_by_parent(project, e.id, "resolved")
    followups = _entries_by_parent(project, e.id, "followup")
    if resolved:
        return {"open": False, "silent_days": None, "next": e.next, "owner": e.owner,
                "resolved_at": resolved[-1].at}
    last = max([pd(e.at)] + [pd(f.at) for f in followups])
    nxt = pd(e.next)
    silent = nxt is not None and nxt < today and last < nxt
    return {"open": True, "silent_days": (today - nxt).days if silent else None,
            "next": e.next, "owner": e.owner, "resolved_at": None}


def open_roadblocks(project: ProjectFx, today: date) -> list[Roadblock]:
    """I-G2-1 as amended by R-E1-3: every open roadblock as its entry plus
    opened, last_note, next, owner and silent_days."""
    out = []
    for e in project.entries:
        if e.kind != "roadblock":
            continue
        info = roadblock_info(project, e, today)
        if not info["open"]:
            continue
        followups = _entries_by_parent(project, e.id, "followup")
        last = max([pd(e.at)] + [pd(f.at) for f in followups])
        out.append(Roadblock(e, e.at, last.isoformat(), e.next, e.owner, info["silent_days"]))
    return out


def silent_roadblocks(board: BoardFx, today: date) -> list[tuple[ProjectFx, Roadblock]]:
    return [(p, rb) for p in board.projects
            for rb in open_roadblocks(p, today) if rb.silent_days is not None]


# ---- the start notice ------------------------------------------------------- #
# read Textual's own Toast stylesheet (not typed): width, max-width %, padding
_TOAST_CSS = Path(_toast_mod.__file__).read_text(encoding="utf-8")
_m = re.search(r"Toast\s*\{(.*?)\}", _TOAST_CSS, re.S)
assert _m, "Toast CSS block missing"
_css = _m.group(1)
TOAST_WIDTH = int(re.search(r"\bwidth:\s*(\d+)\s*;", _css).group(1))
TOAST_MAX_PCT = int(re.search(r"max-width:\s*(\d+)%\s*;", _css).group(1))
_pad = re.search(r"padding:\s*(\d+)\s+(\d+)\s*;", _css)
TOAST_PAD_H = int(_pad.group(2))
assert (TOAST_WIDTH, TOAST_MAX_PCT, TOAST_PAD_H) == (60, 50, 1)


def _painted_toast(w: int) -> tuple[int, int, int]:
    """(content width, the rack's vertical scrollbar, the toast's left border) of a
    warning Toast as Textual PAINTS it at terminal width `w`, measured on a bare
    Textual app (no taskboard code): `Toast.content_size.width`, `ToastRack`'s
    `scrollbar_size_vertical` and the toast's left gutter less its padding."""
    import asyncio
    from textual.app import App

    async def run():
        app = App()
        async with app.run_test(size=(w, 30), notifications=True) as pilot:
            app.notify("x", title="t", severity="warning", markup=False)
            for _ in range(3):
                await pilot.pause()
            toast = app.screen.query_one(_toast_mod.Toast)
            rack = app.screen.query_one(_toast_mod.ToastRack)
            return (toast.content_size.width, rack.scrollbar_size_vertical,
                    toast.styles.gutter.left - toast.styles.padding.left)
    return asyncio.run(run())


# R-BE-2 (batch end, F-CAP-2): the notice is cut to the PAINTED content width. The
# CSS-only rule `min(60, W // 2) - 2` missed two cells the paint takes: the rack's
# `overflow-y: scroll` keeps a vertical scrollbar (so max-width 50 % is of W less it)
# and the warning toast's `border-left: outer` takes one cell. The formula below is
# checked against the paint at every width.
_PAINT = {w: _painted_toast(w) for w in WIDTHS}
TOAST_RACK_BAR, = {bar for _cw, bar, _bl in _PAINT.values()}
TOAST_BORDER_LEFT, = {bl for _cw, _bar, bl in _PAINT.values()}


def toast_content_width(w: int) -> int:
    """The painted Toast's content width at terminal width `w`:
    min(60, (W - rack_bar) * 50 // 100) - 2 * 1 - border_left (57 at 196)."""
    outer = min(TOAST_WIDTH, (w - TOAST_RACK_BAR) * TOAST_MAX_PCT // 100)
    cw = max(1, outer - 2 * TOAST_PAD_H - TOAST_BORDER_LEFT)
    assert cw == _PAINT[w][0], (w, cw, _PAINT[w])
    return cw


NOTICE_FOOTER = "3 opens the gantt · # every board shows them all"


def notice_title(n: int) -> str:
    return f"{n} roadblock{'' if n == 1 else 's'} without follow-up"


def notice_source(lanes, today: date) -> dict:
    """(silent rows, unreadable lines) in lane/project/entry order."""
    rows, bad = [], []
    for _bid, bname, _colour, board, state in lanes:
        if state == "file unreadable":
            bad.append(f"{flatten(bname)}: file unreadable")
            continue
        if state == "file missing":
            bad.append(f"{flatten(bname)}: file missing")
            continue
        if board is None:
            continue
        for p, rb in silent_roadblocks(board, today):
            e = rb.entry
            owner = f"@{flatten(rb.owner)}" if rb.owner else "sin responsable"
            rows.append(f"«{flatten(e.text)}» · {owner} · {rb.silent_days}d · "
                        f"{flatten(p.name)}")
    return {"rows": rows, "bad": bad}


def notice_message(rows: list[str], bad: list[str], width: int) -> tuple[str, str, list[str]]:
    n = len(rows)
    shown = rows[:START_NOTICE_MAX]
    if n > START_NOTICE_MAX:
        shown = shown + [f"… +{n - START_NOTICE_MAX} more"]
    lines = shown + list(bad) + [NOTICE_FOOTER]
    lines = [views.clip(line, width) for line in lines]
    return notice_title(n), "\n".join(lines), lines


src = notice_source(LANES, TODAY)
NOTICE = {}
for w in WIDTHS:
    cw = toast_content_width(w)
    title, message, lines = notice_message(src["rows"], src["bad"], cw)
    NOTICE[str(w)] = {
        "content_width": cw,
        "title": title,
        "message": message,
        "lines": lines,
    }

# one roadblock: singular title
ONE = {"rows": src["rows"][:1], "bad": []}
_title, _message, _lines = notice_message(ONE["rows"], ONE["bad"], toast_content_width(196))
ONE_NOTICE = {"title": _title, "message": _message, "lines": _lines}

# more than START_NOTICE_MAX: eight rows and the elision line
MANY_ROWS = [f"«Bloqueo {i}» · @maria · {i}d · Portal Acme" for i in range(1, 11)]
_title, _message, _lines = notice_message(MANY_ROWS, [], toast_content_width(196))
MANY_NOTICE = {"title": _title, "message": _message, "lines": _lines,
               "elision": _lines[START_NOTICE_MAX]}

# a long text and a long unreadable board name: cut at width
LONG = {
    "rows": [
        "«El proveedor de pagos no entrega los certificados de la API antes del "
        "cierre de mes» · @maria · 2d · Portal Acme",
    ],
    "bad": ["Dirección de Calidad y Procesos Internos: file unreadable"],
}
LONG_NOTICE = {}
for w in WIDTHS:
    _t, _m, _ls = notice_message(LONG["rows"], LONG["bad"], toast_content_width(w))
    LONG_NOTICE[str(w)] = {"content_width": toast_content_width(w), "lines": _ls}


# ---- the entries of the presentation --------------------------------------- #
def entry_glyph(project: ProjectFx, e: Entry, today: date) -> str:
    if e.kind == "roadblock":
        return "▲" if roadblock_info(project, e, today)["open"] else "✓"
    return {"note": "●", "task": "+", "followup": "•", "resolved": "✓"}.get(e.kind, "●")


def entry_tail(project: ProjectFx, e: Entry, today: date) -> str:
    """The tail reads the I-G2-1 `Roadblock` of an open roadblock (its `next` an
    ISO string, parsed with the total `parse_iso`); a resolved roadblock, and an
    open one whose `next` is None or unreadable, has only its owner."""
    if e.kind != "roadblock":
        return ""
    rb = next((r for r in open_roadblocks(project, today) if r.entry.id == e.id), None)
    handle = rb.owner if rb is not None else e.owner
    owner = f"@{flatten(handle)}" if handle else "sin responsable"
    tail = f" · {owner}"
    if rb is not None:
        if rb.silent_days is not None:
            tail += f" · NO FOLLOW-UP · {rb.silent_days}d"
        elif (nxt := models.parse_iso(rb.next)) is not None:
            tail += f" · next {mon_d_date(nxt)}"
    return tail


def entry_plain(project: ProjectFx, e: Entry, today: date, *, project_suffix: bool = False,
                frame_row: bool = True) -> str:
    glyph = entry_glyph(project, e, today)
    stage = stage_name(project, e.stage)
    proj = f" · {flatten(project.name)}" if project_suffix else ""
    tail = entry_tail(project, e, today)
    if frame_row:
        return (f"  {mon_d(e.at)}  {glyph} {flatten(e.text)} · {stage}"
                f"{proj}{tail}")
    return f"{mon_d(e.at)} · {glyph} {flatten(e.text)} · {stage}{tail}"


def sorted_entries(project: ProjectFx) -> list[Entry]:
    return [e for _, e in sorted(enumerate(project.entries),
                                 key=lambda pair: (pd(pair[1].at), pair[0]))]


def log_rule(width: int) -> str:
    head = "── LOG · the entries on the same days "
    if views.vis(head) >= width:
        return views.clip(head, width)
    return head + "─" * (width - views.vis(head))


def paint(line: str, width: int) -> str:
    """A frame line as painted: the plain (already clipped) text made literal
    markup with `views._literal`, padded with `views._pad` to `width`, read back
    through the one Text seam `views.to_text`."""
    return views.to_text([views._pad(views._literal(line), width)], 1, width).plain


def log_block(rows: list[str], width: int) -> list[str]:
    if not rows:
        return []
    shown = rows[:PRESENT_ENTRY_MAX]
    out = [log_rule(width)] + shown
    if len(rows) > PRESENT_ENTRY_MAX:
        out.append(views.clip(f"  … +{len(rows) - PRESENT_ENTRY_MAX} more entries", width))
    return out


# view 1/2: the presented project's entries
PROJECT_ROWS = [entry_plain(PORTAL, e, TODAY) for e in sorted_entries(PORTAL)]
ENTRY_VIEWS = {}
for w in WIDTHS:
    clipped = [views.clip(r, w) for r in PROJECT_ROWS]
    block = [paint(line, w) for line in log_block(clipped, w)]
    ENTRY_VIEWS[str(w)] = {
        "rows": clipped,
        "block": block,
        "block_cells": [views.vis(line) for line in block],
        "every_line_is_width": all(views.vis(line) == w for line in block),
        "rule": log_rule(w),
        "elision": block[-1] if len(clipped) > PRESENT_ENTRY_MAX else None,
    }

# a small two-project board for view 3
SMALL_P1 = ProjectFx("sp1", "Portal Acme", PORTAL.stages, (
    E("sp1-e1", "s1", "note", "2026-11-16", "Kickoff con Acme; alcance firmado"),
    E("sp1-e2", "s3", "roadblock", "2026-12-09", "El proveedor no entrega la API de pagos",
      "maria", "2026-12-15"),
))
SMALL_P2 = ProjectFx("sp2", "App móvil", APP.stages, (
    E("sp2-e1", "m1", "note", "2026-12-03", "Se eligió Flutter para las dos tiendas"),
    E("sp2-e2", "m1", "resolved", "2026-12-10", "Apple aprobó la cuenta", parent="m-e2"),
))
SMALL_BOARD = BoardFx("Desarrollo", (SMALL_P1, SMALL_P2))


def view3_rows(board: BoardFx, width: int) -> list[str]:
    out = []
    for p in board.projects:
        for e in sorted_entries(p):
            out.append(views.clip(entry_plain(p, e, TODAY, project_suffix=True), width))
    return out


VIEW3 = {}
for w in WIDTHS:
    tw = w - views.PRESENT_RAIL_W - 1 if w >= views.PRESENT_RAIL_MIN else w
    rows = view3_rows(SMALL_BOARD, tw)
    block = [paint(line, tw) for line in log_block(rows, tw)]
    VIEW3[str(w)] = {
        "timeline_width": tw,
        "rows": rows,
        "block": block,
        "block_cells": [views.vis(line) for line in block],
        "every_line_is_width": all(views.vis(line) == tw for line in block),
        "rule": log_rule(tw),
    }

# the deck: all entries of a project slide, in order, no cap, escaped with report._e
DECK_ROWS = [entry_plain(PORTAL, e, TODAY, frame_row=False) for e in sorted_entries(PORTAL)]


def deck_section(rows: list[str]) -> str:
    if not rows:
        return ""
    return ('<h3>Entries</h3><ul>'
            + "".join(f'<li class="entry">{report._e(r)}</li>' for r in rows)
            + "</ul>")


DECK = {
    "heading": "<h3>Entries</h3>",
    "rows": DECK_ROWS,
    "items": [f'<li class="entry">{report._e(r)}</li>' for r in DECK_ROWS],
    "section": deck_section(DECK_ROWS),
    "empty_section": deck_section([]),
    "small_rows": [entry_plain(SMALL_P1, e, TODAY, frame_row=False)
                   for e in sorted_entries(SMALL_P1)],
}

# ---- markup, control and wide-glyph examples -------------------------------- #
HOSTILE_TEXT = '[b]Fix[/b] [@click=app.quit]now[/] <script>alert("x")</script> & "q"'
HOSTILE_PROJECT = ProjectFx("hp", "Portal <b>Acme</b> & \"Co\"", PORTAL.stages, (
    E("hp-e1", "s3", "roadblock", "2026-12-09", HOSTILE_TEXT, "ma<script>ria", "2026-12-15"),
))
_hostile_row = entry_plain(HOSTILE_PROJECT, HOSTILE_PROJECT.entries[0], TODAY)
_hostile_deck = entry_plain(HOSTILE_PROJECT, HOSTILE_PROJECT.entries[0], TODAY, frame_row=False)
MARKUP = {
    "text": HOSTILE_TEXT,
    "flattened": flatten(HOSTILE_TEXT),
    "row_plain": _hostile_row,
    "row_clipped_118": views.clip(_hostile_row, 118),
    "deck_row_plain": _hostile_deck,
    "deck_row_escaped": report._e(_hostile_deck),
    "deck_item": f'<li class="entry">{report._e(_hostile_deck)}</li>',
    "rich_escaped": __import__("rich.markup", fromlist=["escape"]).escape(flatten(HOSTILE_TEXT)),
    "raw_script_in_escaped": "<script>" in report._e(_hostile_deck),
    "raw_bracket_in_escaped": "<b>" in report._e(_hostile_deck),
    "row_painted_118": paint(views.clip(_hostile_row, 118), 118),
    "row_painted_118_equals_padded_clip": paint(views.clip(_hostile_row, 118), 118)
    == views.clip(_hostile_row, 118) + " " * (118 - views.vis(views.clip(_hostile_row, 118))),
}

# backslashes: `\[`, `\\` and a trailing `\` (a stage name ending in one), painted
# through `_literal` (the house rule) against bare `rich.markup.escape` (E3-G4-6)
from rich.markup import escape as _rich_escape                # noqa: E402
BS_TEXT = "C:\\[tmp] x\\\\y fin\\"
_bs_stages = tuple(s if s.id != "s3" else s._replace(name="QA\\") for s in PORTAL.stages)
_bs_project = ProjectFx("bp", "Portal Acme", _bs_stages, (
    E("bp-e1", "s3", "note", "2026-12-09", BS_TEXT),
))
_bs_row = entry_plain(_bs_project, _bs_project.entries[0], TODAY)


def _painted_with(builder, line: str, width: int) -> str:
    return views.to_text([views._pad(builder(line), width)], 1, width).plain


_BS_WIDTHS = range(12, views.vis(_bs_row) + 6)
_lit_ok, _esc_bad = [], []
for _w in _BS_WIDTHS:
    _cl = views.clip(_bs_row, _w)
    _want = _cl + " " * (_w - views.vis(_cl))
    if _painted_with(views._literal, _cl, _w) == _want:
        _lit_ok.append(_w)
    if _painted_with(_rich_escape, _cl, _w) != _want:
        _esc_bad.append(_w)
MARKUP["backslash"] = {
    "text": BS_TEXT,
    "stage": "QA\\",
    "row_plain": _bs_row,
    "row_cells": views.vis(_bs_row),
    "widths": [min(_BS_WIDTHS), max(_BS_WIDTHS)],
    "widths_count": len(_BS_WIDTHS),
    "literal_exact_count": len(_lit_ok),
    "escape_misprinted_widths": _esc_bad,
    "painted_at_row_cells": _painted_with(views._literal, _bs_row, views.vis(_bs_row)),
    "escape_painted_at_row_cells": _painted_with(_rich_escape, _bs_row, views.vis(_bs_row)),
}

CONTROL_TEXT = "Fix\r\nbug\x07\tnow"
_control_project = ProjectFx("cp", "Portal Acme", PORTAL.stages, (
    E("cp-e1", "s3", "note", "2026-12-09", CONTROL_TEXT),
))
CONTROL = {
    "text": repr(CONTROL_TEXT),
    "cleaned": strip_controls(CONTROL_TEXT),
    "flattened": flatten(CONTROL_TEXT),
    "row_plain": entry_plain(_control_project, _control_project.entries[0], TODAY),
    "has_control_after": any(
        ord(ch) < 0x20 and ch not in "\n\t" for ch in flatten(CONTROL_TEXT)),
}

WIDE_TEXT = "修正支付网关的错误并通知供应商，确认每一笔退款到账后再关闭该事件"
_wide_project = ProjectFx("wp", "Portal Acme", PORTAL.stages, (
    E("wp-e1", "s3", "note", "2026-12-09", WIDE_TEXT),
))
WIDE = {}
for w in WIDTHS:
    row = views.clip(entry_plain(_wide_project, _wide_project.entries[0], TODAY), w)
    WIDE[str(w)] = {
        "row": row,
        "cells": views.vis(row),
        "codepoints": len(row),
        "ends_ellipsis": row.endswith("…"),
    }

# ---- the amended hint rows -------------------------------------------------- #
PRESENT_MIN_WIDTH = views.PRESENT_MIN_WIDTH
PRESENT_RAIL_MIN = views.PRESENT_RAIL_MIN
PRESENT_SCREEN_VIEWS = views.PRESENT_SCREEN_VIEWS


def keys_hint(view: str, w: int, hidden: int = 0, room: int | None = None) -> Text:
    """Mirror of `app.PresentScreen._keys_hint` with the incG4 e token."""
    if room is None:
        room = w - 2
    if w < PRESENT_MIN_WIDTH:
        hint = Text("esc leave" + (f" · {hidden} hidden" if hidden else ""), style="#8b98a5")
        hint.truncate(room, overflow="ellipsis")
        return hint
    tail = f" · u {hidden} hidden" if hidden else ""
    if view == "all" and w >= PRESENT_RAIL_MIN:
        wordings = (
            ("  ", "⇥ next · ↑↓ move · ←→ rail/timeline · ␣ hide · ⇧↑↓/K J reorder"
                   " · enter fold · a show all · e entries · x export · esc leave"),
            ("  ", "⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all"
                   " · e entries · x · esc"),
            (" ", "⇥ ↑↓ ←→ ␣ K J enter a e x esc"),
            (" ", "esc"),
        )
    elif view == "all":
        wordings = (
            ("  ", "⇥ next · ←→ ↑↓ move · ␣ hide · ⇧↑↓/K J reorder · enter fold"
                   " · a show all · e entries · x export · esc leave"),
            ("  ", "⇥ · ←→ ↑↓ · ␣ hide · K J order · enter fold · a all"
                   " · e entries · x · esc"),
            (" ", "⇥ ←→ ↑↓ ␣ K J enter a e x esc"),
            (" ", "esc"),
        )
    else:
        split = view == "split"
        wordings = (
            ("  ", ("pgdn notes · " if split else "")
             + "⇥ next · ←→ ↑↓ move · ␣ hide · a show all · e entries · x export · esc leave"),
            ("  ", ("pgdn · " if split else "")
             + "⇥ next · ←→ ↑↓ · ␣ hide · a show all · e entries · x export · esc"),
            (" ", ("pgdn · " if split else "")
             + "⇥ · ←→ · ␣ hide · a all · e entries · x export · esc"),
            (" ", ("pgdn " if split else "") + "⇥ ←→ ␣ e x esc"),
            (" ", "esc"),
        )
    help_ = "  ? keys"
    gap = keys = ""
    for gap, keys in wordings:
        names = sum(views.vis(f"{i + 1} {n}{gap}")
                    for i, n in enumerate(PRESENT_SCREEN_VIEWS))
        if names + views.vis(keys + tail + help_) <= room:
            break
    hint = Text()
    current = ("gantt", "split", "all").index(view)
    for i, name in enumerate(PRESENT_SCREEN_VIEWS):
        hint.append(f"{i + 1} {name}", style="bold #e6edf7" if i == current else "#5b6675")
        hint.append(gap)
    hint.append(keys + tail, style="#8b98a5")
    hint.truncate(max(0, room - views.vis(help_)), overflow="ellipsis")
    hint.append("  ")
    hint.append("?", style="bold #e6edf7")
    hint.append(" keys", style="#8b98a5")
    return hint


HINTS = {}
for view in ("gantt", "split", "all"):
    for w in WIDTHS:
        text = keys_hint(view, w)
        HINTS.setdefault(view, {})[str(w)] = {
            "plain": text.plain,
            "cells": text.cell_len,
            "ends_keys": text.plain.endswith("  ? keys"),
        }

# the narrow-hint re-baseline (tests/test_present_narrow.py, E3-G4-4): the first
# width each wording is CHOSEN at, per view and hidden count, measured over
# widths 1-140 like TC-1904; the test's own convention is max(36, first - 8)
# (`  ? keys` takes 8 cells off the room), `esc` dropped when another wording
# also starts at 36. Self-check: the same measure over the SHIPPED
# `PresentScreen._keys_hint` reproduces the test's THRESHOLDS literal.
from taskboard.app import PresentScreen                                    # noqa: E402

_HELP_CELLS = views.vis("  ? keys")


def _first_chosen(hint_fn, view: str, hidden: int, wordings: dict) -> dict:
    first = {}
    for w in range(PRESENT_MIN_WIDTH, 141):
        tail = f" · u {hidden} hidden" if hidden else ""
        plain = hint_fn(view, w, hidden).plain
        chosen = None
        for tier in ("long", "middle", "short", "compact"):
            if plain == wordings[tier] + tail + "  ? keys":
                chosen = tier
                break
        if chosen is None:
            chosen = "esc"
        first.setdefault(chosen, w)
    table = {t: max(PRESENT_MIN_WIDTH, f - _HELP_CELLS) if t != "esc" else f
             for t, f in first.items()}
    if "esc" in table and any(v == table["esc"] for t, v in table.items() if t != "esc"):
        del table["esc"]
    return dict(sorted(table.items(), key=lambda kv: kv[1]))


_N2, _N1 = "1 gantt  2 split  3 all  ", "1 gantt 2 split 3 all "


def _wordings_from(rows) -> dict:
    tiers = ("long", "middle", "short", "compact", "esc")
    return {t: (_N2 if gap == "  " else _N1) + keys for t, (gap, keys) in zip(tiers, rows)}


def _shipped_hint(view: str, w: int, hidden: int) -> Text:
    fake = types.SimpleNamespace(_view=("gantt", "split", "all").index(view),
                                 _all=lambda: view == "all")
    return PresentScreen._keys_hint(fake, w, hidden, w - 2)


def _incg4_rows(view: str):
    split = view == "split"
    return (("  ", ("pgdn notes · " if split else "")
             + "⇥ next · ←→ ↑↓ move · ␣ hide · a show all · e entries · x export · esc leave"),
            ("  ", ("pgdn · " if split else "")
             + "⇥ next · ←→ ↑↓ · ␣ hide · a show all · e entries · x export · esc"),
            (" ", ("pgdn · " if split else "") + "⇥ · ←→ · ␣ hide · a all · e entries · x export · esc"),
            (" ", ("pgdn " if split else "") + "⇥ ←→ ␣ e x esc"),
            (" ", "esc"))


def _shipped_rows(view: str):
    split = view == "split"
    return (("  ", ("pgdn notes · " if split else "")
             + "⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave"),
            ("  ", ("pgdn · " if split else "")
             + "⇥ next · ←→ ↑↓ · ␣ hide · a show all · x export · esc"),
            (" ", ("pgdn · " if split else "") + "⇥ · ←→ · ␣ hide · a all · x export · esc"),
            (" ", ("pgdn " if split else "") + "⇥ ←→ ␣ x esc"),
            (" ", "esc"))


_narrow_src = (ROOT / "tests" / "test_present_narrow.py").read_text(encoding="utf-8")
_THRESH_LIT = next(ast.literal_eval(n.value) for n in ast.parse(_narrow_src).body
                   if isinstance(n, ast.Assign)
                   and any(getattr(t, "id", None) == "THRESHOLDS" for t in n.targets))
_shipped_table = {(v, h): _first_chosen(_shipped_hint, v, h, _wordings_from(_shipped_rows(v)))
                  for v in ("gantt", "split") for h in (0, 1, 3, 10)}
assert _shipped_table == _THRESH_LIT, ("shipped measure != test literal", _shipped_table)
_incg4_table = {(v, h): _first_chosen(lambda vv, ww, hh: keys_hint(vv, ww, hh), v, h,
                                      _wordings_from(_incg4_rows(v)))
                for v in ("gantt", "split") for h in (0, 1, 3, 10)}
HINTS["narrow_rebaseline"] = {
    "self_check_shipped_equals_test_literal": _shipped_table == _THRESH_LIT,
    "wordings": {v: _wordings_from(_incg4_rows(v)) for v in ("gantt", "split")},
    "thresholds": {f"{v},{h}": t for (v, h), t in _incg4_table.items()},
}

# ---- the key seat ----------------------------------------------------------- #
BOUND = set()
for _row in keymap.PRESENT_KEYS:
    for keys, _action in _row.binds:
        BOUND |= {k.strip() for k in keys.split(",")}
KEYS = {
    "new": ["e", "E"],
    "free": [k for k in ("e", "E") if k not in sorted(BOUND)],
    "bound_before": sorted(BOUND),
    "present_key_rows_before": [
        {"show": row.show, "label": row.label, "group": row.group, "view": row.view,
         "binds": [list(b) for b in row.binds]}
        for row in keymap.PRESENT_KEYS
    ],
}

# ---- the no-write read of another board (E3-G4-1, E3-G4-10, E3-G4-14) ------- #
def read_board_quiet(path) -> tuple:
    """The notice's reader: one `read_text`, the load door's `clean_strings`
    over `json.loads`, projects through `Project.from_dict`; never `Board.load`
    or `peek_board`, so nothing is ever written. FileNotFoundError is `file
    missing`; any other OSError, a decode/type/recursion error or a non-object
    is `file unreadable`."""
    p = Path(path)
    try:
        raw = models.clean_strings(json.loads(p.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return None, "file missing"
    except (OSError, ValueError, TypeError, RecursionError):
        return None, "file unreadable"
    if not isinstance(raw, dict):
        return None, "file unreadable"
    stored = raw.get("projects")
    projects = []
    for d in stored if isinstance(stored, list) else []:
        if isinstance(d, dict):
            try:
                projects.append(models.Project.from_dict(d))
            except Exception:           # an unreadable project holds no readable entry
                pass
    return models.Board(projects, [], p), ""


def _nest(depth: int, leaf, kind: str):
    v = leaf
    for _ in range(depth):
        v = {"x": v} if kind == "dict" else [v]
    return v


def _files(folder: Path) -> list[str]:
    return sorted(q.name for q in folder.iterdir())


_probe = Path(tempfile.mkdtemp(prefix="incg4-readonly-"))
_quiet, _shipped = _probe / "quiet", _probe / "shipped"
_quiet.mkdir()
_shipped.mkdir()
_good_project = {"id": "p-portal", "name": "Portal Acme",
                 "entries": [{"id": "e4", "kind": "roadblock", "at": "2026-12-09",
                              "text": "El proveedor no entrega la API de pagos"}]}
_deep1000 = {"projects": [], "tasks": [], "extra_deep": _nest(1000, "x", "dict")}
_deep40 = {"projects": [dict(_good_project, deep=_nest(40, "x", "list"))], "tasks": []}
for folder in (_quiet, _shipped):
    (folder / "deep1000.json").write_text(json.dumps(_deep1000), encoding="utf-8")
    (folder / "deep40.json").write_text(json.dumps(_deep40), encoding="utf-8")
    (folder / "calidad.json").write_text("{ not json", encoding="utf-8")
    (folder / "array.json").write_text("[1, 2]", encoding="utf-8")
_locked = _quiet / "locked"
_locked.mkdir()
(_locked / "board.json").write_text(json.dumps({"projects": [], "tasks": []}), encoding="utf-8")
_before = _files(_quiet)
_states = {}
for name in ("deep1000.json", "deep40.json", "calidad.json", "array.json", "legal.json"):
    board, state = read_board_quiet(_quiet / name)
    _states[name] = state
_deep40_board, _ = read_board_quiet(_quiet / "deep40.json")
os.chmod(_locked, 0)
try:
    _locked_state = read_board_quiet(_locked / "board.json")[1]
    _locked_exists = (_locked / "board.json").exists()
finally:
    os.chmod(_locked, 0o700)
_after = _files(_quiet)
_shipped_before = _files(_shipped)
_peeked = boards.peek_board(_shipped / "deep1000.json")
_shipped_after = _files(_shipped)
READONLY = {
    "states": _states,
    "deep40_projects": [pr.name for pr in _deep40_board.projects],
    "deep40_entries_kept": len(_deep40_board.projects[0].extra.get("entries", [])),
    "locked_state": _locked_state,
    "locked_path_exists_says": _locked_exists,
    "files_before": _before,
    "files_after": _after,
    "new_files": sorted(set(_after) - set(_before)),
    "shipped_peek_board": {
        "file_unreadable": bool(_peeked.load_report.get("file_unreadable")),
        "files_before": _shipped_before,
        "files_after": _shipped_after,
        "new_files": sorted(set(_shipped_after) - set(_shipped_before)),
    },
}
shutil.rmtree(_probe, ignore_errors=True)

# ---- the notice with only bad boards (E3-G4-11) ------------------------------ #
_only_bad = notice_source(tuple(lane for lane in LANES if lane[3] is None), TODAY)
ONLY_BAD = {"rows": _only_bad["rows"], "bad": _only_bad["bad"],
            "count": len(_only_bad["rows"]), "shows": len(_only_bad["rows"]) > 0}

# ---- the tail's next date (E3-G4-7) ------------------------------------------ #
NEXTLESS = ProjectFx("nx", "Portal Acme", PORTAL.stages, (
    E("nx-e1", "s3", "roadblock", "2026-12-16", "Falta el certificado SSL", "luis", None),
))
_e6 = next(e for e in PORTAL.entries if e.id == "e6")
_rb6 = next(r for r in open_roadblocks(PORTAL, TODAY) if r.entry.id == "e6")
NEXTBAD = ProjectFx("nb", "Portal Acme", PORTAL.stages, (
    E("nb-e1", "s3", "roadblock", "2026-12-16", "Falta el certificado SSL", "luis", "2026-13-45"),
))
try:
    _bad_tail, _bad_raised = entry_tail(NEXTBAD, NEXTBAD.entries[0], TODAY), None
except Exception as exc:                       # the threshold says it never raises
    _bad_tail, _bad_raised = None, type(exc).__name__
try:                                           # the NC: treat the ISO text as a date
    mon_d_date(_rb6.next)
    _as_date_raises = None
except Exception as exc:
    _as_date_raises = type(exc).__name__
TAILS = {
    "roadblock_next_type": type(_rb6.next).__name__,
    "roadblock_opened_type": type(_rb6.opened).__name__,
    "roadblock_last_note_type": type(_rb6.last_note).__name__,
    "next_date": {"entry": "e6", "next": _rb6.next,
                  "tail": entry_tail(PORTAL, _e6, TODAY)},
    "next_none": {"entry": "nx-e1",
                  "next": open_roadblocks(NEXTLESS, TODAY)[0].next,
                  "tail": entry_tail(NEXTLESS, NEXTLESS.entries[0], TODAY)},
    "next_bad": {"entry": "nb-e1",
                 "next": open_roadblocks(NEXTBAD, TODAY)[0].next,
                 "tail": _bad_tail,
                 "raised": _bad_raised},
    "nc_as_date_raises": _as_date_raises,
}

# ---- timestamps and widths used in the text --------------------------------- #
NOTICE_SOURCES = {
    "silent": [{"project": p.name, "id": rb.entry.id, "text": rb.entry.text,
                "owner": rb.owner, "days": rb.silent_days} for p, rb in
               (x for lane in LANES if lane[3] is not None for x in silent_roadblocks(lane[3], TODAY))],
    "bad": src["bad"],
    "footer": NOTICE_FOOTER,
    "max_rows": START_NOTICE_MAX,
}

OUT = {
    "today": TODAY.isoformat(),
    "widths": list(WIDTHS),
    "toast": {"width": TOAST_WIDTH, "max_pct": TOAST_MAX_PCT, "pad_h": TOAST_PAD_H,
              "rack_bar": TOAST_RACK_BAR, "border_left": TOAST_BORDER_LEFT,
              "content_width": {str(w): toast_content_width(w) for w in WIDTHS}},
    "notice": {
        **NOTICE,
        "sources": NOTICE_SOURCES,
        "one": ONE_NOTICE,
        "many": MANY_NOTICE,
        "long": LONG_NOTICE,
        "max_rows": START_NOTICE_MAX,
        "footer": NOTICE_FOOTER,
        "title_two": notice_title(2),
        "title_one": notice_title(1),
        "unreadable": {"unreadable": "Calidad: file unreadable",
                       "missing": "Legal: file missing"},
        "only_bad": ONLY_BAD,
        "readonly": READONLY,
    },
    "entries": {
        "max_rows": PRESENT_ENTRY_MAX,
        "rule": log_rule(118),
        "portal_rows": PROJECT_ROWS,
        "views": ENTRY_VIEWS,
        "view3": VIEW3,
        "portal_entries_count": len(PORTAL.entries),
        "elision": f"  … +{len(PORTAL.entries) - PRESENT_ENTRY_MAX} more entries",
        "glyphs": {"roadblock_open": "▲", "resolved": "✓", "note": "●", "task": "+",
                   "followup": "•"},
        "owner_none": "sin responsable",
        "no_follow_up": "NO FOLLOW-UP",
        "tails": TAILS,
        "sample_rows": {
            "note": PROJECT_ROWS[0],
            "roadblock_resolved": PROJECT_ROWS[1],
            "followup": PROJECT_ROWS[2],
            "resolved": PROJECT_ROWS[3],
            "roadblock_silent": PROJECT_ROWS[4],
        },
    },
    "deck": DECK,
    "markup": MARKUP,
    "control": CONTROL,
    "wide": WIDE,
    "hints": HINTS,
    "keys": KEYS,
}

out_path = Path(__file__).with_name("examples.json")
out_path.write_text(json.dumps(OUT, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")
print(f"wrote {out_path}")
