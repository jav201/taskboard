"""Compute the examples quoted in incP0/01-requirements.md (batch 2026-12-18-batch-01).

incP0 is the notice tray: every `notify` and every status-line outcome is kept in a
session tray; a notice says itself once as a ONE-LINE toast on the clock row; a counter
sits at the right end of the status line; `y` opens the tray as a panel on the right;
batch 7's start notice (incG4) becomes the start toast, the counter and the tray's
first group. This script MIRRORS the rules written in 01-requirements.md (the product
code does not exist yet) on top of the shipped helpers it imports:

* `models.strip_controls` (the one control-byte rule), `views.vis` / `views.clip`
  (cells, `…` cut), `views.HEX`, `views.c`, `views._frame_rule` (the section rule),
  `entries.open_roadblocks` / `entries.day_label` / `entries.mon_d`,
  `models.project_stages`, `ribbon.Ribbon.update_clock` (the clock row, with
  `ribbon.datetime` frozen) and `ribbon.format_outcome` (the status line's outcome
  rule), `app.read_board_quiet` (the no-write read of incG4), `keymap.KEYMAP`;
* Textual 8.2.8's `Content.from_markup` for a notice raised with markup on;
* Rich's `Text.wrap` for the cursor row's wrapped text.

TODAY is Friday 2026-12-18 and the clock reads 12:34:56 local (18:34:56 UTC), frozen.
HOME is forced to a throwaway folder before any `taskboard` import; nothing under
`taskboard/` or `tests/` is read for writing; the fixture boards live in a throwaway
folder. Run from the worktree root:

    /home/javierg/github/taskboard/.venv/bin/python -I \
        .dev-flow/2026-12-18-batch-01/incP0/examples/compute_examples.py

It writes only `examples.json` beside itself.
"""
from __future__ import annotations

import ast
import json
import os
import sys
import tempfile
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["HOME"] = tempfile.mkdtemp(prefix="incp0-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from rich.cells import cell_len                        # noqa: E402
from rich.console import Console                       # noqa: E402
from rich.text import Text                             # noqa: E402
from textual.content import Content                    # noqa: E402

from taskboard import entries, keymap, models, ribbon, views   # noqa: E402
from taskboard import app as app_mod                    # noqa: E402
from taskboard.models import strip_controls             # noqa: E402

assert Path(models.__file__).resolve().is_relative_to(ROOT), models.__file__

TODAY = date(2026, 12, 18)                 # a Friday
NOW = datetime(2026, 12, 18, 12, 34, 56)   # local
NOW_UTC = datetime(2026, 12, 18, 18, 34, 56, tzinfo=timezone.utc)
assert TODAY.weekday() == 4

# ---- the constants the requirements fix ------------------------------------------
NOTICES_MAX = 1000          # notices kept; the oldest goes first
NOTICE_TEXT_MAX = 1000      # cells kept of a notice's one-line text
TOAST_SECONDS = 6           # how long a toast row shows
TOAST_MIN = 60              # the toast's least room before it may cover the date, week and cities
PANEL_W = 56                # the side panel's width, its border and padding included
PANEL_SIDE_MIN = 120        # from this terminal width the panel sits on the right
PANEL_GUTTER = 3            # left border (1) + padding (1 + 1)
WRAP_LINES = 4              # the cursor notice row's wrapped text lines at most
WIDTHS = (196, 194, 120, 118, 80)
SIZES = ((196, 62), (194, 29), (120, 30), (118, 30), (80, 24))

GLYPH = {"information": ("•", "mut"), "warning": ("!", "amber"),
         "error": ("✗", "over"), "outcome": ("✓", "done")}
START_GLYPH = ("▲", "over")
TOAST_BG = "#1b2431"        # the command palette's highlighted option (modals.CommandPalette)
CURSOR_BG = "#1b2431"


# ---- the clock row ------------------------------------------------------------------
class _FrozenDT(datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW_UTC if tz is not None else NOW


ribbon.datetime = _FrozenDT


class _Probe(ribbon.Ribbon):
    def update(self, *a, **k):
        return None


def clock_plain(c1=models.DEFAULT_CLOCK1, c2=models.DEFAULT_CLOCK2) -> str:
    r = _Probe()
    r.clock1_key, r.clock2_key = c1, c2
    return Text.from_markup(r.update_clock()).plain


CLOCK = clock_plain()
CLOCK_CELLS = 1 + views.vis(CLOCK)                     # the Ribbon's left padding + text
_date_word = NOW.strftime("%a %d %b %Y")
LEAD_CELLS = 1 + CLOCK.index(NOW.strftime("%H:%M:%S")) + 8   # the local time is never covered
_names = sorted(models.CITY_TO_ZONE, key=lambda n: (-views.vis(n), n))
LONG_CLOCK = clock_plain(_names[0], _names[1])
LONG_CLOCK_CELLS = 1 + views.vis(LONG_CLOCK)


def toast_room(w: int, clock_cells: int = CLOCK_CELLS) -> int:
    return max(1, max(w - clock_cells - 1, min(TOAST_MIN, w - LEAD_CELLS - 1)))


# ---- one-line form ------------------------------------------------------------------
def plain_of(message: str, markup: bool) -> tuple[str, bool]:
    """(text, parsed): markup on → the plain text Textual's content markup reads;
    a parse error → the raw text."""
    if not markup:
        return message, False
    try:
        return Content.from_markup(message).plain, True
    except Exception:
        return message, False


def one_line(value: str) -> str:
    lines = strip_controls(value).split("\n")
    return " · ".join(" ".join(ln.split()) for ln in lines if ln.split())


def kept(message: str, markup: bool = False) -> str:
    return views.clip(one_line(plain_of(message, markup)[0]), NOTICE_TEXT_MAX)


def source_of(title: str) -> str:
    """The notice's source: the title's one-line form, cut to 1,000 cells as the
    text is (E3-P0-17)."""
    return views.clip(one_line(title), NOTICE_TEXT_MAX)


# ---- the toast row ------------------------------------------------------------------
TOAST_SUFFIX = "  · y "
OFF_MAIN_SUFFIX = " "       # no `y` hint on a screen other than the main screen (E3-P0-11)


def toast_row(glyph: str, body: str, room: int, suffix: str = TOAST_SUFFIX) -> str:
    prefix = f"▌ {glyph} "
    full = prefix + body + suffix
    if views.vis(full) <= room:
        return full
    fixed = views.vis(prefix) + views.vis(suffix)
    if room >= fixed + 1:
        return prefix + views.clip(body, room - fixed) + suffix
    return views.clip(full, room)


def body_of(source: str, text: str) -> str:
    if source and text:
        return f"{source}: {text}"
    return source or text


def start_suffix(n: int) -> str:
    return "  · y lists it " if n == 1 else "  · y lists them "


def start_body(n: int) -> str:
    return f"{n} roadblock{'' if n == 1 else 's'} without follow-up"


def painted_clock_row(w: int, row: str) -> str:
    base = (" " + CLOCK).ljust(w)[:w]
    return base[: w - views.vis(row)] + row if views.vis(row) <= w else row


# ---- the counter --------------------------------------------------------------------
def counter(n: int, m: int, rows: bool, cw: int) -> str:
    if cw >= 150:
        p1, p2, p3 = f"▲ {n} without follow-up", f"{m} new", "y notices"
    elif cw >= 100:
        p1, p2, p3 = f"▲ {n}", f"{m} new", "y notices"
    else:
        p1, p2, p3 = f"▲{n}", f"{m}", "y"
    left = " · ".join(p for p, k in ((p1, n), (p2, m)) if k > 0)
    if not rows:
        return left
    return left + ("  " if left else "") + p3


def outcome_room(cw: int, counter_cells: int) -> int:
    """`ribbon.outcome_room` (E3-P0-5, R-E3-B8-3): the `#statusline`'s content width
    beside the counter span `#counter` (the counter's cells plus one padding cell each
    side); the whole status row's content width with no counter."""
    return cw - counter_cells - 2 if counter_cells else cw


def status_line(outcome: str, undo: bool, ctr: str, cw: int) -> tuple[int, str]:
    room = outcome_room(cw, views.vis(ctr))
    left = ribbon.format_outcome(outcome, undo, room).plain if room > 0 else ""
    gap = cw - views.vis(left) - views.vis(ctr)
    return room, left + " " * max(0, gap) + ctr


def status_row(outcome: str, undo: bool, ctr: str, w: int) -> dict:
    """The status line's row split in two cell spans (R-E3-B8-3): `#statusline`
    (`1fr`, padding 1 each side) renders only the outcome; `#counter` (`auto`,
    padding 1 each side, not displayed when empty) holds the counter."""
    cw = w - 2
    room, line = status_line(outcome, undo, ctr, cw)
    span = views.vis(ctr) + 2 if ctr else 0
    return {"outcome_room": room, "line": line,
            "statusline_render": ribbon.format_outcome(outcome, undo, room).plain,
            "statusline_width": w - span,
            "counter_span": {"x": w - span, "width": span} if ctr else None,
            "ladder_room": room - 9, "shipped_ladder_room": w - 11}


# ---- the fixture boards -------------------------------------------------------------
BOARDS_DIR = Path(tempfile.mkdtemp(prefix="incp0-boards-"))


def S(sid, name, start, end, state="active"):
    return {"id": sid, "name": name, "start": start, "end": end, "state": state}


def E(eid, stage, kind, at, text, owner=None, nxt=None, parent=None):
    return {"id": eid, "stage": stage, "kind": kind, "at": at, "text": text,
            "owner": owner, "next": nxt, "stakeholders": [], "parent": parent,
            "task_id": None}


def P(pid, name, stages=(), ents=()):
    d = {"id": pid, "name": name, "color": "violet"}
    if stages:
        d["stages"] = list(stages)
    if ents:
        d["entries"] = list(ents)
    return d


PORTAL = P("p-portal", "Portal Acme",
           (S("s1", "Diseño", "2026-11-23", "2026-12-04", "done"),
            S("s2", "Integración", "2026-12-07", "2026-12-23")),
           (E("e1", "s2", "roadblock", "2026-12-10", "El proveedor no entrega la API de pagos",
              "maria", "2026-12-15"),
            E("e2", "s2", "followup", "2026-12-14", "Sin respuesta del proveedor",
              parent="e1"),
            E("e3", "s2", "roadblock", "2026-12-16", "Ambiente de QA caído", "luis",
              "2026-12-18"),
            E("e4", "s2", "note", "2026-12-17", "Kickoff con Acme")))
APP_MOVIL = P("p-app", "App móvil", (S("a1", "QA", "2027-02-08", "2027-02-12"),))
CAMPAIGN = P("c-q4", "Campaña Q4", (S("c1", "Lanzamiento", "2026-12-01", "2026-12-20"),),
             (E("c-e1", "c1", "roadblock", "2026-12-02", "Falta el arte final", "ana",
                "2026-12-04"),
              E("c-e2", "c1", "resolved", "2026-12-05", "Arte entregado", parent="c-e1")))
SUPPORT = P("o-acme", "Soporte Acme", (S("o1", "Atención", "2026-12-01", "2027-01-15"),),
            (E("o-e2", "o1", "roadblock", "2026-12-08", "Falta acceso VPN a la red de Acme",
               None, "2026-12-14"),))
GLOBEX = P("p-globex", "Portal Globex")          # no stages: its roadblock is not drawn
GLOBEX["entries"] = [E("g-e1", None, "roadblock", "2026-12-11", "Contrato sin firmar",
                       "maria", "2026-12-16")]


def write_board(name: str, projects: list[dict]) -> Path:
    path = BOARDS_DIR / f"{name}.json"
    path.write_text(json.dumps({"projects": projects, "tasks": [], "settings": {}},
                               ensure_ascii=False), encoding="utf-8")
    return path


DEV_PATH = write_board("desarrollo", [PORTAL, APP_MOVIL])
COM_PATH = write_board("comercial", [CAMPAIGN])
OPS_PATH = write_board("operacion", [SUPPORT, GLOBEX])
CAL_PATH = BOARDS_DIR / "calidad.json"
CAL_PATH.write_text("{ not json", encoding="utf-8")
LEG_PATH = BOARDS_DIR / "legal.json"                     # never created: missing
REGISTRY = (("Desarrollo", DEV_PATH), ("Comercial", COM_PATH), ("Operación", OPS_PATH),
            ("Calidad", CAL_PATH), ("Legal", LEG_PATH))
_before = {p.name: p.read_bytes() for p in BOARDS_DIR.iterdir()}


def lanes():
    out = []
    for name, path in REGISTRY:
        board, state = app_mod.read_board_quiet(path)
        out.append((name, str(path), board, state))
    return out


def flat(value) -> str:
    return " ".join(str(strip_controls(value or "")).split())


def live_groups(ls, today: date):
    silent, due, bad = [], [], []
    for name, path, board, state in ls:
        if state:
            bad.append({"board": flat(name), "state": state})
            continue
        for p in board.projects:
            if p.archived:
                continue
            stage_names = {s.id: s.name for s in models.project_stages(p)}
            for rb in entries.open_roadblocks(p, today):
                row = {"board": flat(name), "path": path, "project_id": p.id,
                       "project": flat(p.name), "entry_id": rb.entry.id,
                       "text": flat(rb.entry.text),
                       "owner": f"@{flat(rb.owner)}" if flat(rb.owner) else "no owner",
                       "stage": flat(stage_names.get(rb.entry.stage, "no stage")),
                       "last_note": rb.last_note, "next": rb.next,
                       "silent_days": rb.silent_days}
                if rb.silent_days is not None:
                    silent.append(row)
                elif rb.next == today.isoformat():
                    due.append(row)
    return {"silent": silent, "due_today": due, "bad": bad}


LANES = lanes()
LIVE = live_groups(LANES, TODAY)
assert {p.name: p.read_bytes() for p in BOARDS_DIR.iterdir()} == _before   # no write


# ---- the session notices ------------------------------------------------------------
def N(at, severity, source, message, board="Desarrollo", target=None, undo=False,
      markup=False):
    text, _ = plain_of(message, markup)
    return {"at": at, "severity": severity, "source": source_of(source),
            "text": views.clip(one_line(text), NOTICE_TEXT_MAX), "board": board,
            "target": target, "undo": undo, "seen": severity == "outcome"}


SESSION = [   # recording order, oldest first
    N("09:12", "information", "Ready",
      "Pruebas de carga can start: nothing it waits on is open"),
    N("09:40", "warning", "Links",
      "Login con SSO starts Dec 16, before Pasarela de pagos ends Dec 21 — it waits on it"),
    N("10:05", "outcome", "", "Manual de usuario due Wed Jan 6",
      target={"board": "<boards>/desarrollo.json", "project": None, "kind": "task", "id": "t-manual"},
      undo=True),
    N("10:22", "warning", "Boards",
      "Comercial is already open in another window since 09:58. Both save the same file."),
    N("10:48", "information", "Report",
      "Report written: desarrollo-2026-12-18.html\n/home/<you>/boards/reports\no opens it (10 s)"),
    N("11:15", "outcome", "", "Pruebas de carga moved to Integración",
      target={"board": "<boards>/desarrollo.json", "project": None, "kind": "task", "id": "t-carga"},
      undo=True),
    N("12:02", "information", "Archive", "4 finished task(s) archived. Press 'v' to see them."),
    N("12:20", "warning", "Capture",
      "inbox.json changed in another window: its notes were merged into the pad."),
    N("12:31", "error", "Boards",
      "Legal: its file is missing (/home/<you>/boards/legal.json). Nothing was opened."),
]
NEWEST_FIRST = list(reversed(SESSION))
UNDO_ROW = next(i for i, n in enumerate(NEWEST_FIRST) if n["severity"] == "outcome")
NEW_COUNT = sum(1 for n in SESSION if not n["seen"])


# ---- the panel ----------------------------------------------------------------------
def pad(s: str, w: int) -> str:
    return s + " " * max(0, w - views.vis(s))


def plain(markup: str) -> str:
    return Text.from_markup(markup).plain


def title_row(w: int) -> str:
    left, right = "NOTICES", "↑↓ ↵ go · y esc close"
    if views.vis(left) + 1 + views.vis(right) <= w:
        return left + " " * (w - views.vis(left) - views.vis(right)) + right
    return pad(views.clip(left, w), w)


def rule(title_markup: str, w: int) -> str:
    return plain(views._frame_rule(title_markup, w))


def rb_lines(x: dict, kind: str, w: int, on: bool) -> list[str]:
    head, right = ("▲ ", f"{x['silent_days']}d silent") if kind == "silent" else \
        ("◇ ", "follow-up today")
    room = w - views.vis(head) - views.vis(right) - 1
    l1 = head + views.clip(x["text"], max(1, room))
    l1 = l1 + " " * max(1, w - views.vis(l1) - views.vis(right)) + right
    l2 = pad("  " + views.clip(f"{x['owner']} · {x['stage']} · {x['project']} · {x['board']}",
                               w - 2), w)
    out = [l1, l2]
    if on:
        last = entries.day_label(date.fromisoformat(x["last_note"]))
        bits = f"last note {last}"
        if kind == "silent":
            bits += f" · follow-up was due {entries.day_label(date.fromisoformat(x['next']))}"
        out.append(pad("  " + views.clip(bits, w - 2), w))
    return out


def at_label(n: dict, day: date = TODAY) -> str:
    return n["at"] if day == TODAY else f"{entries.mon_d(day)} {n['at']}"


UNDO_SUFFIX = " · u undo"


def notice_body(n: dict) -> str:
    src = f"{n['source']}  " if n["source"] else ""
    return src + n["text"]


def notice_lines(n: dict, w: int, on: bool, undo_shown: bool, day: date = TODAY) -> list[str]:
    g = GLYPH[n["severity"]][0]
    lead = f"{at_label(n, day)} {g} "
    body = notice_body(n)
    suffix = UNDO_SUFFIX if undo_shown else ""
    room = w - views.vis(lead)
    if not on:     # the undo suffix stays whole, as on the status line (format_outcome)
        return [pad(lead + views.clip(body, room - views.vis(suffix)) + suffix, w)]
    wrapped = [ln.plain.rstrip() for ln in
               Text(body + suffix).wrap(Console(width=room, legacy_windows=False), room)]
    if len(wrapped) > WRAP_LINES:
        wrapped = wrapped[:WRAP_LINES]
        wrapped[-1] = views.clip(wrapped[-1] + "…", room)
    indent = " " * views.vis(lead)
    out = [pad(lead + wrapped[0], w)] + [pad(indent + x, w) for x in wrapped[1:]]
    where = n["board"] + (" · ↵ goes there" if n["target"] else "")
    out.append(pad(indent + views.clip(where, room), w))
    return out


def panel(w: int, cursor: int, live=LIVE, notices=NEWEST_FIRST) -> dict:
    rows, lines, row_of_line = [], [title_row(w)], [None]
    k = 0

    def add(ls):
        nonlocal k
        lines.extend(ls)
        row_of_line.extend([k] * len(ls))
        k += 1

    silent, due, bad = live["silent"], live["due_today"], live["bad"]
    if silent or bad:
        lines.append(rule(views.c(f"WITHOUT FOLLOW-UP {len(silent)}", "over", bold=True), w))
        row_of_line.append(None)
        for x in silent:
            rows.append(("silent", x["text"]))
            add(rb_lines(x, "silent", w, cursor == k))
        for b in bad:
            rows.append(("bad", f"{b['board']}: {b['state']}"))
            add([pad(views.clip(f"{b['board']}: {b['state']}", w), w)])
    if due:
        lines.append(rule(views.c(f"FOLLOW-UP DUE TODAY {len(due)}", "amber", bold=True), w))
        row_of_line.append(None)
        for x in due:
            rows.append(("due", x["text"]))
            add(rb_lines(x, "due", w, cursor == k))
    if notices:
        lines.append(rule(views.c(f"THIS SESSION {len(notices)}", "bright", bold=True)
                          + views.c(" · newest first", "mut"), w))
        row_of_line.append(None)
        for i, n in enumerate(notices):
            rows.append(("notice", n["text"]))
            add(notice_lines(n, w, cursor == k, i == UNDO_ROW))
    if not rows:
        lines.append(pad("  no notices this session", w))
        row_of_line.append(None)
    assert all(views.vis(ln) == w for ln in lines), [(views.vis(ln), ln) for ln in lines]
    return {"rows": rows, "lines": lines, "row_of_line": row_of_line}


def visible(p: dict, h: int, cursor: int) -> list[str]:
    """The panel's h rows: the title pinned, the list scrolled just enough to show
    every line of the cursor row (from the top when it fits)."""
    body = p["lines"][1:]
    owner = p["row_of_line"][1:]
    room = h - 1
    idx = [i for i, r in enumerate(owner) if r == cursor]
    top = 0
    if idx and idx[-1] >= room:
        top = idx[-1] - room + 1
    if idx and idx[0] < top:
        top = idx[0]
    return [p["lines"][0]] + body[top:top + room]


def panel_geometry(w: int, h: int) -> dict:
    side = w >= PANEL_SIDE_MIN
    pw = PANEL_W if side else w
    return {"side": side, "panel_width": pw, "panel_x": w - pw,
            "content_width": pw - PANEL_GUTTER, "height": h - 3,
            "board_view_width": w - PANEL_W if side else 0}


# ---- the census of notify calls (191 sites keep their calls) -------------------------
def notify_census() -> dict:
    tot, target_kw, per_file = 0, 0, {}
    for f in ("app.py", "modals.py"):
        tree = ast.parse((ROOT / "taskboard" / f).read_text(encoding="utf-8"))
        n = 0
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "notify"):
                n += 1
                target_kw += any(k.arg == "target" for k in node.keywords)
        per_file[f] = n
        tot += n
    return {"total": tot, "per_file": per_file, "passing_target": target_kw}


# ---- assemble ---------------------------------------------------------------------
def main() -> None:
    ex: dict = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A"),
                "now": NOW.isoformat(), "constants": {
                    "notices_max": NOTICES_MAX, "notice_text_max": NOTICE_TEXT_MAX,
                    "toast_seconds": TOAST_SECONDS, "toast_min": TOAST_MIN,
                    "panel_width": PANEL_W, "panel_side_min": PANEL_SIDE_MIN,
                    "panel_gutter": PANEL_GUTTER, "wrap_lines": WRAP_LINES,
                    "toast_bg": TOAST_BG, "cursor_bg": CURSOR_BG,
                    "glyphs": {k: {"glyph": g, "tone": t, "hex": views.HEX[t]}
                               for k, (g, t) in GLYPH.items()},
                    "start_glyph": {"glyph": START_GLYPH[0], "tone": START_GLYPH[1],
                                    "hex": views.HEX[START_GLYPH[1]]},
                    "accent": views.HEX["accent"]}}

    # clock row and toast room
    ex["clock"] = {"plain": CLOCK, "cells_with_padding": CLOCK_CELLS,
                   "lead_cells": LEAD_CELLS, "date_word": _date_word,
                   "longest_cities": [_names[0], _names[1]],
                   "longest_plain": LONG_CLOCK, "longest_cells_with_padding": LONG_CLOCK_CELLS}
    ex["toast_room"] = {str(w): toast_room(w) for w in WIDTHS + (60, 40, 30, 24)}
    ex["toast_room_longest_cities"] = {str(w): toast_room(w, LONG_CLOCK_CELLS) for w in WIDTHS}
    ex["toast_start_column"] = {str(w): w - toast_room(w) for w in WIDTHS}
    # the toast seat (R-E3-B8-4, E3-P0-1): the clock row on a screen that holds a
    # `Ribbon` (the main screen, P2's Plan), else the screen's last row
    ex["toast_seat"] = {f"{w}x{h}": {"clock_row": h - 3, "last_row": h - 1} for w, h in SIZES}

    # toast rows
    cases = {
        "links_warning": ("warning", "Links",
                          "Pasarela de pagos is due Mon Dec 21 and still blocked: Login con "
                          "SSO waits on it", False),
        "report_three_lines": ("information", "Report",
                               "Report written: desarrollo-2026-12-18.html\n"
                               "/home/<you>/boards/reports\no opens it (10 s)", False),
        "error_no_title": ("error", "", "Could not save the board: [Errno 13] Permission "
                           "denied: '/home/<you>/boards/desarrollo.json'", False),
        "short_info": ("information", "Week", "A week shift needs a task with dates.", False),
        "markup_on_literal": ("warning", "", "Focus a text field to paste into.", True),
    }
    toasts = {}
    for key, (sev, src, msg, mk) in cases.items():
        text = kept(msg, mk)
        body = body_of(source_of(src), text)
        toasts[key] = {"severity": sev, "source": src, "message": msg, "markup": mk,
                       "kept_text": text, "body": body,
                       "rows": {str(w): toast_row(GLYPH[sev][0], body, toast_room(w))
                                for w in WIDTHS},
                       "rows_off_main": {str(w): toast_row(GLYPH[sev][0], body, toast_room(w),
                                                           OFF_MAIN_SUFFIX) for w in WIDTHS},
                       "painted_clock_row": {str(w): painted_clock_row(
                           w, toast_row(GLYPH[sev][0], body, toast_room(w))) for w in WIDTHS}}
        for w in WIDTHS:
            assert views.vis(toasts[key]["rows"][str(w)]) <= toast_room(w)
    ex["toasts"] = toasts
    ex["toast_tiny"] = {str(w): toast_row("!", body_of("Links", "x" * 50), toast_room(w))
                        for w in (30, 24)}
    ex["start_toast"] = {str(n): {"body": start_body(n), "suffix": start_suffix(n),
                                  "rows": {str(w): toast_row(START_GLYPH[0], start_body(n),
                                                             toast_room(w), start_suffix(n))
                                           for w in WIDTHS},
                                  "rows_off_main": {str(w): toast_row(
                                      START_GLYPH[0], start_body(n), toast_room(w),
                                      OFF_MAIN_SUFFIX) for w in WIDTHS}}
                         for n in (1, 2, 12)}
    ex["start_toast_fixture"] = {"silent_count": len(LIVE["silent"]),
                                 "row_196": toast_row(START_GLYPH[0],
                                                      start_body(len(LIVE["silent"])),
                                                      toast_room(196),
                                                      start_suffix(len(LIVE["silent"]))),
                                 "row_196_off_main": toast_row(START_GLYPH[0],
                                                               start_body(len(LIVE["silent"])),
                                                               toast_room(196), OFF_MAIN_SUFFIX)}

    # hostile text
    hostile_in = {
        "markup_off": ("[b]bold[/b] [LINK=http://e]x [@click=app.quit]q[/] :smile: "
                       "back\\slash \\", False),
        "controls": ("a\x1b[31mred\x07\tb\r\nc\x00d\x7f\x9b", False),
        "crlf_lines": ("first line\r\n\r\n  second\tline  \nthird", False),
        "wide": ("日本語のタスク 🚀 emoji ✓ done", False),
        "long": ("x" * 5000, False),
        "markup_on_ok": ("[b]ok[/b] done", True),
        "markup_on_bad": ("a [/] b [LINK=http://e]x", True),
        "empty": ("", False),
        "only_controls": ("\x1b\x07\r\n\t", False),
    }
    hostile = {}
    for key, (msg, mk) in hostile_in.items():
        text = kept(msg, mk)
        hostile[key] = {"message": msg, "markup": mk, "kept_text": text,
                        "kept_cells": views.vis(text),
                        "toast": {str(w): toast_row("!", body_of("Links", text),
                                                    toast_room(w)) for w in WIDTHS},
                        "parsed": plain_of(msg, mk)[1]}
    hostile["title_hostile"] = {"title": "# [b]tag\n\x1b", "source": source_of("# [b]tag\n\x1b"),
                                "toast_196": toast_row("!", body_of(source_of("# [b]tag\n\x1b"),
                                                                     "Lens notice"),
                                                       toast_room(196))}
    long_title = source_of("t" * 5000)                       # E3-P0-17: the source is cut too
    hostile["long_title"] = {"title_cells": 5000, "source_cells": views.vis(long_title),
                             "source_tail": long_title[-2:]}
    wide_cut = {}
    for room in (11, 12, 13, 14, 15, 16):
        row = toast_row("!", "日本語のタスク", room)
        wide_cut[str(room)] = {"row": row, "cells": views.vis(row)}
    hostile["wide_cut_by_room"] = wide_cut
    ex["hostile"] = hostile
    ex["one_line"] = {"report": one_line(cases["report_three_lines"][2]),
                      "crlf": one_line(hostile_in["crlf_lines"][0])}
    # every glyph P0 paints is one cell wide on every terminal (E3-P0-13)
    ex["glyph_widths"] = {g: {"cells": cell_len(g), "east_asian_width": unicodedata.east_asian_width(g)}
                          for g in "▌•!✗✓▲◇↑↓↵…·─"}
    assert all(v["cells"] == 1 and v["east_asian_width"] in ("A", "N", "Na")
               for v in ex["glyph_widths"].values()), ex["glyph_widths"]

    # counter and status line
    ctr = {}
    combos = {"n1_m7": (1, 7, True), "n2_m7": (2, 7, True), "n2_m0": (2, 0, True),
              "n0_m7": (0, 7, True), "n0_m0_rows": (0, 0, True), "n0_m0_empty": (0, 0, False),
              "n12_m105": (12, 105, True)}
    for w in WIDTHS:
        cw = w - 2
        ctr[str(w)] = {"content_width": cw,
                       "forms": {k: counter(*v, cw) for k, v in combos.items()}}
    ex["counter"] = ctr
    n_fx = len(LIVE["silent"])
    ex["counter_fixture"] = {str(w): {
        "session": counter(n_fx, NEW_COUNT, True, w - 2),             # 9 notices, 7 new
        "after_y": counter(n_fx, 0, True, w - 2),                     # the panel opened
        "under_modal_one_more": counter(n_fx, NEW_COUNT + 1, True, w - 2),
        "after_followup_on_e1": counter(n_fx - 1, NEW_COUNT, True, w - 2),
        "start_empty_tray": counter(n_fx, 0, True, w - 2),           # just after the start
        "only_bad_boards": counter(0, 0, True, w - 2),
        # on a screen other than the main screen (P2's Plan): no `y` part (E3-P0-11)
        "off_main": counter(n_fx, NEW_COUNT, False, w - 2),
        "off_main_one_more": counter(n_fx, NEW_COUNT + 1, False, w - 2),
        "day_change_2026_12_19": counter(len(live_groups(LANES, date(2026, 12, 19))["silent"]),
                                         NEW_COUNT, True, w - 2)} for w in WIDTHS}
    sl = {}
    for w in WIDTHS:
        cw = w - 2
        c2 = counter(len(LIVE["silent"]), NEW_COUNT, True, cw)
        row = status_row("Pruebas de carga moved to Integración", True, c2, w)
        room, line = row["outcome_room"], row["line"]
        room_long, line_long = status_line(
            "Pruebas de carga moved to Integración · ends Mon Jan 11 → Wed Jan 13 · "
            "Manual de usuario follows", True, c2, cw)
        bare = status_row("Pruebas de carga moved to Integración", True, "", w)
        sl[str(w)] = {"counter": c2, "outcome_room": room, "line": line,
                      "statusline_render": row["statusline_render"],
                      "statusline_width": row["statusline_width"],
                      "counter_span": row["counter_span"],
                      "ladder_room": row["ladder_room"],
                      "shipped_ladder_room": row["shipped_ladder_room"],
                      "outcome_room_long": room_long, "line_long": line_long,
                      "no_counter_line": bare["line"],
                      "no_counter_ladder_room": bare["ladder_room"]}
        assert views.vis(line) == cw and views.vis(line_long) == cw
        assert row["statusline_width"] - 2 == room                  # `#statusline` content
        assert bare["ladder_room"] == w - 11                        # shipped with no counter
    ex["status_line"] = sl

    # live groups
    ex["live"] = {"lanes": [{"name": n, "state": s} for n, _p, _b, s in LANES],
                  "silent": [{k: v for k, v in x.items() if k != "path"} for x in LIVE["silent"]],
                  "due_today": [{k: v for k, v in x.items() if k != "path"}
                                for x in LIVE["due_today"]],
                  "bad": LIVE["bad"], "silent_count": len(LIVE["silent"]),
                  "files_unchanged": True}
    after_followup = json.loads(json.dumps(PORTAL))
    after_followup["entries"].append(E("e9", "s2", "followup", "2026-12-18",
                                       "Llamé al proveedor", parent="e1", nxt="2026-12-21"))
    p2 = models.Project.from_dict(after_followup)
    ex["live"]["after_followup_on_e1"] = {
        "portal_silent": [rb.entry.id for rb in entries.open_roadblocks(p2, TODAY)
                          if rb.silent_days is not None],
        "silent_count": len(LIVE["silent"]) - 1}
    tomorrow = date(2026, 12, 19)
    ex["live"]["day_change_2026_12_19"] = {
        "silent": [x["entry_id"] for x in live_groups(LANES, tomorrow)["silent"]],
        "due_today": [x["entry_id"] for x in live_groups(LANES, tomorrow)["due_today"]]}

    # the session
    ex["session"] = {"recorded_oldest_first": SESSION, "new_count": NEW_COUNT,
                     "outcomes_seen_at_record": [n["text"] for n in SESSION
                                                 if n["severity"] == "outcome"],
                     "undo_row_index_newest_first": UNDO_ROW}

    # panel geometry and content
    ex["panel_geometry"] = {f"{w}x{h}": panel_geometry(w, h) for w, h in SIZES}
    ex["panel_geometry"]["119x30"] = panel_geometry(119, 30)
    ex["panel_geometry"]["100x30"] = panel_geometry(100, 30)          # the resize of LLR-5809.3
    pnl = {}
    for w, h in ((196, 62), (194, 29), (120, 30), (80, 24)):
        g = panel_geometry(w, h)
        cw = g["content_width"]
        p0 = panel(cw, 0)
        n_rows = len(p0["rows"])
        notice0 = next(i for i, r in enumerate(p0["rows"]) if r[0] == "notice")
        report_row = notice0 + next(i for i, n in enumerate(NEWEST_FIRST)
                                    if n["source"] == "Report")
        p_report = panel(cw, report_row)
        p_last = panel(cw, n_rows - 1)
        pnl[f"{w}x{h}"] = {"content_width": cw, "rows": p0["rows"],
                           "lines_cursor_0": p0["lines"],
                           "visible_cursor_0": visible(p0, g["height"], 0),
                           "report_row": report_row,
                           "lines_cursor_report": p_report["lines"],
                           "visible_cursor_report": visible(p_report, g["height"], report_row),
                           "last_row": n_rows - 1,
                           "visible_cursor_last": visible(p_last, g["height"], n_rows - 1)}
    ex["panel"] = pnl
    ex["panel_empty"] = {"53": panel(53, 0, {"silent": [], "due_today": [], "bad": []},
                                     [])["lines"]}
    yday = dict(NEWEST_FIRST[0])
    ex["panel_other_day_row"] = notice_lines(yday, 53, False, False, date(2026, 12, 17))
    long_n = N("12:40", "warning", "Links", "x" * 400)
    ex["panel_long_cursor_row"] = notice_lines(long_n, 53, True, False)
    hostile_rb = {"text": flat("[b]API\x1b[31m\tcaída\n" + "z" * 300)[:200],
                  "owner": "no owner", "stage": "no stage", "project": flat("[LINK=x]P"),
                  "board": flat("Ops\r\nB"), "silent_days": 12, "last_note": "2026-12-01",
                  "next": "2026-12-06"}
    ex["panel_hostile_roadblock"] = rb_lines(hostile_rb, "silent", 53, True)

    # jumps and refusals (texts)
    ex["jump"] = {
        "portal_e1": {"board": "Desarrollo", "view": "gantt", "focused_project_id": "p-portal",
                      "stage_sel": ["entry", "p-portal", "e1"]},
        "support_o_e2": {"board": "Operación", "view": "gantt",
                         "focused_project_id": "o-acme",
                         "stage_sel": ["entry", "o-acme", "o-e2"]},
        "globex_g_e1_not_drawn": {"board": "Operación",
                                  "message": "«Contrato sin firmar» is not drawn in the gantt"},
        "refusals": {
            "missing": "Legal: its file is missing (<boards>/legal.json). Nothing was opened.",
            "unreadable_template": "<name>: its file cannot be read (<path>). Nothing was opened.",
            "unregistered": "Archivo is no longer one of your boards. Nothing was opened.",
            # E3-P0-14: the unlisted board this run was opened on (`--open`), once left
            "unlisted_template": "<name> is not open and not one of your boards. Nothing was opened.",
            "gone_roadblock": "No longer on Desarrollo: «El proveedor no entrega la API de pagos»",
            "gone_notice": "No longer on Desarrollo: "
                           + views.clip("Pruebas de carga moved to Integración", 40),
            "gone_notice_long": "No longer on Desarrollo: " + views.clip(
                "Pruebas de carga moved to Integración · ends Mon Jan 11 → Wed Jan 13", 40),
            "title": "Notices", "severity": "warning"},
    }

    # keys
    shown = {k.show for k in keymap.KEYMAP}
    actions = {k.action for k in keymap.KEYMAP}
    ex["keys"] = {"y_free_in_keymap": "y" not in shown and "tray" not in actions,
                  "keymap_len_before": len(keymap.KEYMAP),
                  "keymap_len_after": len(keymap.KEYMAP) + 1,
                  "new_row": {"keys": "y", "show": "y", "action": "tray", "label": "Notices",
                              "group": "misc", "bar": False},
                  # E3-P0-11: the census corrected (ConfirmModal, not TeamIdentityPicker)
                  "modal_y_bindings": ["modals.ConfirmModal: y → press_button('yes')",
                                       "modals.MoveConfirm: y → yes"],
                  "delivery_probe": "evidence/e1-key-y-probe.txt",
                  # R-E3-B8-2: the row goes in the README's `## Keys` table that PR #12
                  # restores on main (3 columns: Key, Name, One line)
                  "readme_row": "| `y` | Notices | The notice panel: roadblocks without "
                                "follow-up and follow-ups due today on every board, then this "
                                "session's notices, newest first; `↑` `↓` move, `Enter` goes "
                                "there, `y` or `esc` closes. Below 120 columns it covers the "
                                "board and closes for any other key |",
                  "readme_h_row_fix": {"from": "and `o` opens it while the toast is up (10 s)",
                                       "to": "and `o` opens it for 10 s"}}

    ex["notify_census"] = notify_census()

    out = HERE / "examples.json"
    out.write_text(json.dumps(ex, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}: {len(json.dumps(ex))} bytes")


if __name__ == "__main__":
    main()
