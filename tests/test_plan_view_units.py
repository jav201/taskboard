"""incP2 — the Plan view at layer 0 (batch 2026-12-18-batch-01 · US-5808, US-5810).

LLR-5840.6, LLR-5840.7, LLR-5841.2, LLR-5841.7, LLR-5842.9, LLR-5844.8, LLR-5845.7 ·
LLR-5722.2 (amended) · TC-6806 (partial), TC-6811 (partial), TC-6820, TC-6839, TC-6867,
TC-6868, TC-6871.

Why it matters: the owner works on Windows Terminal and on kitty (latam layout, the kitty
keyboard protocol on); a key the Plan binds that one of them mangles (`alt+7` arrives as `¶`)
would type a stray character instead of sizing a line. The seat's `p` is now Plan, so the `?`
help and the empty board must stop teaching `p` for a new project. Another board's calendar
must be its own, or its finished stages are counted on the wrong working days. And the shared
bar drawing gained a fill: the stage gantt and the shipped gantt must not change by one byte.

Every expected value is read from `incP2/examples/examples.json`; the base frames of TC-6820 are
`tests/plan_view_base_frames.json`, captured on the base tree (ecfb236) through the same pilot
route this file runs. `taskboard.plan_view` is reached lazily (`pv`), so each node fails on its
own on the base tree (TC-6820 excepted: a no-change guard, GREEN on base by design; its mutant
control is `test_tc_6820_the_guard_sees_a_fill_change`).
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import unicodedata
from datetime import date
from pathlib import Path

import pytest
from rich.cells import cell_len

from plan_view_fixture import (OPEN, SIZES, SMALL, boot, build, ex, freeze, make_app,
                               press, pv, round_projects, settle, write_board)
from taskboard import keymap, models, views

FRAMES_PATH = Path(__file__).with_name("plan_view_base_frames.json")


# =========================================================================== #
# LLR-5841.2 / .8 — the width tiers (TC-6806, partial; the pilot rows are the full arms)
# =========================================================================== #
def _w(widths, key: str) -> int:
    return getattr(widths, key) if hasattr(widths, key) else widths[key]


@pytest.mark.parametrize("size", list(SIZES) + list(SMALL))
def test_tc_6806_plan_widths_tiers(size):
    """TC-6806 (LLR-5841.2, LLR-5841.8; partial): `plan_view.plan_widths(w)` gives the field,
    the size chip, the gantt field and the end chip of `layout.<size>` / `layout_small.<size>`
    — the tiers 34/30/24, 10/9/7, 7/7/6, the gantt the rest after three gutters and at least
    `constants.gantt_min_cells`. NC: one tier for every width."""
    plan_widths = pv("plan_widths")
    lay = ex("layout", size) if size in SIZES else ex("layout_small", size)
    w = int(size.split("x")[0])
    got = plan_widths(w)
    want = [lay["field"], lay["chip"], lay["gantt"], lay["end"]]
    if w < 100:
        # re-baselined for incR0b (batch 2026-12-18-batch-02, R-E1-B9-1 → R0b's
        # `plan_widths`): LLR-5908.1 amends LLR-5841.2 — under 100 columns the size chip is
        # 8 cells (`deadline` whole) and the gantt field gives the cell, never under
        # `gantt_min_cells`; the chip read from R0b's examples (`plan_80x24.widths_r0b`)
        from r0b_fixture import ex as r0b_ex
        chip = r0b_ex("plan_80x24", "widths_r0b")[1]
        want = [lay["field"], chip,
                max(ex("constants", "gantt_min_cells"), lay["gantt"] - (chip - lay["chip"])),
                lay["end"]]
        tier = r0b_ex("plan_80x24", "widths_tiers").get(str(w))
        if tier is not None:
            assert list(got) == tier["r0b"]
    assert [_w(got, k) for k in ("field", "chip", "gantt", "end")] == want
    assert _w(got, "gantt") >= ex("constants", "gantt_min_cells")


# =========================================================================== #
# LLR-5841.7 — the glyph table (TC-6811, partial: the product's own literals)
# =========================================================================== #
def _plan_view_source() -> str:
    pv("PlanView")
    spec = importlib.util.find_spec("taskboard.plan_view")
    return Path(spec.origin).read_text(encoding="utf-8")


def test_tc_6811_the_glyph_table():
    """TC-6811 (LLR-5841.7, COMMISSION "Capture honesty"; partial): every entry of `glyphs`
    measures one cell (`rich.cell_len`, computed here, not read) with East Asian Width N, Na or
    A; and every symbol in a string literal of `taskboard/plan_view.py` (not a letter or a
    digit) is in `glyphs` or the Plan's copy, and measures one cell. NC: the solo mark as `🚩`."""
    glyphs = ex("glyphs")
    for ch, row in glyphs.items():
        assert cell_len(ch) == 1 == row["cell_len"], ch
        assert unicodedata.east_asian_width(ch) == row["east_asian_width"], ch
        assert row["east_asian_width"] in ("N", "Na", "A"), ch
    copy_chars = set("".join(v for v in ex("copy").values() if isinstance(v, str)))
    copy_chars |= set("".join(k + w for k, w in ex("key_line", "pairs")))
    tree = ast.parse(_plan_view_source())
    docs = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and body and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)):
            docs.add(id(body[0].value))
    found = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and id(node) not in docs):
            found |= {c for c in node.value if ord(c) > 127
                      and not unicodedata.category(c).startswith(("L", "N", "Z"))}
    drawn = found
    for c in drawn:
        assert cell_len(c) == 1 and unicodedata.east_asian_width(c) in ("N", "Na", "A"), \
            (c, hex(ord(c)))
    assert drawn <= set(glyphs) | copy_chars, sorted(drawn - set(glyphs) - copy_chars)


# =========================================================================== #
# LLR-5842.9 / LLR-5722.2 — the shared bar drawing keeps the gantts (TC-6820)
# =========================================================================== #
def _no_stage_projects() -> list[dict]:
    """The round's open board with every stage removed and dated cards (a board the shipped
    gantt draws, not the stage gantt)."""
    out = []
    for p in round_projects(OPEN):
        q = dict(p, stages=[])
        out.append(q)
    return out


async def gantt_frame(tmp_path, monkeypatch, kind: str, size: str) -> list[list[list[str]]]:
    """The painted `#board` rows of the gantt (view 3) at `size`: the stage gantt of the fixture
    board focused on Portal Acme (`kind == "stage"`), or the shipped gantt of a board with no
    stage (`kind == "shipped"`) — each row as `[text, style]` segments."""
    freeze(monkeypatch)
    boards = None
    extra = None
    if kind == "shipped":
        boards = {OPEN: _no_stage_projects()}
        extra = {OPEN: [{"title": f"Entrega {k}", "project_id": "p-portal", "id": f"d{k}",
                         "start_date": f"2026-12-{10 + 2 * k:02d}",
                         "due_date": f"2026-12-{12 + 3 * k:02d}"} for k in range(5)]}
    built = build(tmp_path / f"{kind}-{size}", boards=boards, extra=extra)
    app = make_app(built)
    w, h = (int(x) for x in size.split("x"))
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await boot(pilot, app, "3")
        if kind == "stage":
            for _ in range(len(app.board.projects) + 2):
                if app.focused_project_id == "p-portal":
                    break
                await press(pilot, "F")
            assert app.focused_project_id == "p-portal"
        await settle(pilot, 3)
        board = app.screen.query_one("#board")
        r = board.region
        strips = app.screen._compositor.render_strips(app.screen.size)
        out = []
        for y in range(r.y, r.y + r.height):
            row = strips[y].crop(r.x, r.x + r.width)
            out.append([[seg.text, str(seg.style)] for seg in row])
        return out


_FRAME_ARMS = ["stage-196x62", "stage-80x24", "shipped-196x62", "shipped-80x24"]


@pytest.mark.parametrize("arm", _FRAME_ARMS)
async def test_tc_6820_shared_drawing_keeps_the_gantts(tmp_path, monkeypatch, arm):
    """TC-6820 (LLR-5842.9, LLR-5722.2 amended): the stage gantt of the fixture board focused on
    Portal Acme and the shipped gantt of a board with no stage, each at 196×62 and 80×24, equal
    the base frames byte for byte (text and style of every painted segment). A no-change guard:
    GREEN on base by design. NC: `╍` made the default fill — the stage gantt's bars change."""
    kind, size = arm.split("-")
    want = json.loads(FRAMES_PATH.read_text(encoding="utf-8"))["frames"][arm]
    got = await gantt_frame(tmp_path, monkeypatch, kind, size)
    assert got == want


async def test_tc_6820_the_guard_sees_a_fill_change(tmp_path, monkeypatch):
    """TC-6820's negative control, kept as a test: the shipped `_stage_cells` with its `━` fill
    drawn as `╍` (the NC's mutant) → the stage gantt's frame differs from the base frame. Proves
    the guard above can fail."""
    real = views._stage_cells

    def mutant(*a, **kw):
        return [("╍" if g == "━" else g, t) for g, t in real(*a, **kw)]
    monkeypatch.setattr(views, "_stage_cells", mutant)
    want = json.loads(FRAMES_PATH.read_text(encoding="utf-8"))["frames"]["stage-196x62"]
    got = await gantt_frame(tmp_path, monkeypatch, "stage", "196x62")
    assert got != want


# =========================================================================== #
# LLR-5845.7 — each key reaches the app on both terminals (TC-6839)
# =========================================================================== #
_DELIVERY = ex("key_delivery")
_BOUND = ["p", "tilde", "ctrl+s", "escape"] + [f"alt+{n}" for n in range(7)] + ["alt+s",
                                                                                 "enter"]
_ARMS = [(k, f) for k in _BOUND for f in ("legacy", "kitty")]


def _parse(seq: str) -> list[str]:
    import taskboard.modals  # noqa: F401  (the shipped `_unshadow_alt_digits`, LLR-4203.16)
    from textual._xterm_parser import XTermParser
    parser = XTermParser()
    raw = seq.encode("ascii").decode("unicode_escape")
    got = [e.key for e in parser.feed(raw) if hasattr(e, "key")]
    return got + [e.key for e in parser.feed("") if hasattr(e, "key")]


def _plan_keys() -> set[str]:
    PlanView = pv("PlanView")
    keys = set()
    for b in PlanView.BINDINGS:
        k = b.key if hasattr(b, "key") else b[0]
        keys |= {x.strip() for x in k.split(",")}
    return keys


@pytest.mark.parametrize("key,form", _ARMS + [("no-alt7-9", None)],
                         ids=[f"{k}-{f}" for k, f in _ARMS] + ["no-alt7-9"])
def test_tc_6839_each_key_reaches_the_app(key, form):
    """TC-6839 (LLR-5845.7, COMMISSION "Windows first"): Textual 8.2.8's `XTermParser` (with the
    shipped unshadowing) reads each key the Plan relies on as its bound name from the legacy
    form Windows Terminal sends and from the kitty keyboard protocol form (`key_delivery`): `p`
    (the seat's Plan row), `ctrl+s`, `escape`, `alt+0`…`alt+6`, `alt+s` (the Plan's bindings),
    `enter` and `tilde` (the field's own: the Plan binds neither); the Plan binds none of
    `alt+7`, `alt+8`, `alt+9`, whose legacy forms read `pilcrow_sign`, `bullet`, `ª`. NC:
    `alt+7` bound."""
    if key == "no-alt7-9":
        bound = _plan_keys()
        for n in (7, 8, 9):
            k = f"alt+{n}"
            assert k not in bound, k
            seq, want = _DELIVERY[k]["legacy"]
            assert _parse(seq) == want and want != [k], (k, want)
        return
    seq, want = _DELIVERY[key][form]
    assert _parse(seq) == want == [key], (key, form, _parse(seq))
    if key == "p":
        rows = [k for k in keymap.KEYMAP if k.keys == "p"]
        assert [(k.action, k.label) for k in rows] == [(ex("seat", "p", "action"),
                                                        ex("seat", "p", "label"))]
    elif key in ("enter", "tilde"):
        assert key not in _plan_keys(), "the field takes it"
    else:
        assert key in _plan_keys(), key


# =========================================================================== #
# LLR-5840.6 — the seat's `p` row and the `?` help (TC-6867)
# =========================================================================== #
def _help_entries() -> tuple[list[str], list[str]]:
    """The `?` help's pinned entries on the tree's seat, and the ones a later increment added
    (rows absent from the examples' shipped list that are not P2's `p Plan`: P3's `Q New proj`
    on the integrated tree. R-E4-B8-14: the examples are re-run there and read the seat before
    P2 from P2's base, which holds P0's `y Notices`, so `y` is no longer among them)."""
    # re-baselined (incR0a, A-R0a-5; LLR-5905.2): R0a's `^p Palette` (first on the line) and
    # `Q New project` are absent from P2's shipped list, so they fall among `added` as P3's
    # row did: the arm's code holds unchanged
    entries = [f"{k.show} {k.label}" for k in keymap.global_keys("kanban")]
    shipped = ex("help_global", "shipped")
    added = [e for e in entries if e not in shipped and e != "p Plan"]
    return entries, added


@pytest.mark.parametrize("arm", ["seat", "help-76", "rows-per-width"])
def test_tc_6867_the_seat_p_row_and_the_help(arm):
    """TC-6867 (LLR-5840.6): `keymap.KEYMAP` holds `seat.p` (palette-only, action `plan`) and no
    other row on `p`, and no row binds `add_project` to `p`; the help's pinned line at width 76
    equals `help_global.after_p2_76` and its row count at each width of `help_global.rows`
    equals `after_p2` — both read on the tree's seat less the rows a later increment added (P3's
    `Q New proj`; see `_help_entries`). NC: `p` kept on `add_project` beside the Plan."""
    from taskboard.modals import global_lines
    if arm == "seat":
        rows = [k for k in keymap.KEYMAP if "p" in k.keys.split(",")]
        want = ex("seat", "p")
        assert [(k.keys, k.show, k.action, k.label, k.bar, k.views) for k in rows] == \
            [(want["keys"], want["show"], want["action"], want["label"], want["bar"],
              want["views"])]
        assert not [k for k in keymap.KEYMAP
                    if k.action == ex("seat", "shipped_p", "action")
                    and "p" in k.keys.split(",")]
        return
    entries, added = _help_entries()
    assert "p Plan" in entries and "p New proj" not in entries
    mine = [e for e in entries if e not in added]
    assert mine == ex("help_global", "after_p2")
    if arm == "help-76":
        assert global_lines(mine, 76) == ex("help_global", "after_p2_76")
    else:
        for width, n in ex("help_global", "rows").items():
            assert len(global_lines(mine, int(width))) == n["after_p2"], width


# =========================================================================== #
# LLR-5840.7 — no hint names `p` (TC-6868, the source half)
# =========================================================================== #
def test_tc_6868_no_hint_names_p():
    """TC-6868 (LLR-5840.7): `views.py` holds `views_hints.before` 0 times (it held it
    `views_hints.sites_before` times) and `views_hints.after` in each of its two drawing
    functions (`views_hints.functions`). NC: one site changed only."""
    hints = ex("views_hints")
    src = Path(views.__file__).read_text(encoding="utf-8")
    assert src.count(hints["before"]) == 0
    tree = ast.parse(src)
    for qual in hints["functions"]:
        name = qual.split(".")[-1]
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
        assert hints["after"] in ast.get_source_segment(src, fn), name


# =========================================================================== #
# LLR-5844.8 — `read_board_quiet` keeps the stored settings (TC-6871, layer 0)
# =========================================================================== #
def test_tc_6871_read_board_quiet_keeps_the_settings(tmp_path):
    """TC-6871 (LLR-5844.8, I-P1-3): a board file whose settings hold
    `quiet_calendar.stored_settings`, read through `app.read_board_quiet` → its `settings` keep
    the stored calendar and `models.board_calendar(board)` has `quiet_calendar.probe` as a
    working day (`holiday_with_settings` false; `holiday_without_settings` true); still one read,
    no write, and a non-regular path stays `file unreadable`. NC: every board given the open
    board's calendar."""
    from taskboard.app import read_board_quiet
    qc = ex("quiet_calendar")
    path = tmp_path / "us" / "board.json"
    write_board(path, [{"id": "u1", "name": "Proyecto US", "colour": "sky", "stages": [],
                        "cards": []}], settings=json.loads(json.dumps(qc["stored_settings"])))
    before = path.read_bytes()
    board, state = read_board_quiet(path)
    assert state == "" and board is not None
    assert board.settings.get("calendar") == qc["stored_settings"]["calendar"]
    probe = date.fromisoformat(qc["probe"])
    cal = models.board_calendar(board)
    assert (probe in cal.holidays) is qc["holiday_with_settings"]
    bare = models.board_calendar(models.Board([], [], path))
    assert (probe in bare.holidays) is qc["holiday_without_settings"]
    assert path.read_bytes() == before
    if hasattr(os, "mkfifo"):
        fifo = tmp_path / "fifo.json"
        os.mkfifo(fifo)
        assert read_board_quiet(fifo) == (None, "file unreadable")


def test_tc_e5_b8_6_no_unread_name_in_the_plan_view():
    """TC-E5-B8-6 (E5-B8-6, P2): `plan_view.py` defines no name that nothing reads, and `app.py`
    imports from it only names it reads; the legend's copy is written once, in `legend_text`.
    Why: the legend written twice — unread constants beside the drawn pieces — lets one copy
    change while the other lies (engineering rule 2). NC: the E4 tree → `LEGEND_LEFT`,
    `LEGEND_FULL` and `LEGEND_SHORT` defined and unread: RED."""
    from test_tray_model import _m_unread
    assert _m_unread("plan_view") == {"defined": [], "imported": []}
