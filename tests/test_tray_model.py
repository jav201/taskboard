"""incP0 (batch 2026-12-18-batch-01 · US-5801..5803): the notice tray's pure layer.

Layer 0 of `02-test-cases-P0.md`: `tray.one_line`, `kept_text`, `source_of`, `Tray`,
`live_groups`, `toast_room`, `toast_row`, `start_toast_row`, `panel_lines`,
`ribbon.format_counter`, `ribbon.outcome_room`, the `notify` census, the glyph widths and
the FIFO read. Each pure formatter's painted twin is a full case in `test_tray_app.py`;
these rows are `partial (pure)` unless the table says full.

Every expected value is read from `incP0/examples/examples.json` (`EX`, via
`tray_fixture`); the inputs the examples script builds inside `main()` (the long notice,
the hostile roadblock) are read from that script with `ast`, never retyped. The product
seams are reached lazily inside each test (`need`), so this file collects on the base
tree and every node fails RED alone.
"""
from __future__ import annotations

import ast
import copy
import os
import threading
import unicodedata
from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from tray_fixture import (EX, FX, LAYOUT, PROJECTS, SCRIPT, SESSION, TODAY, WIDTHS,
                          field, need, write_board, write_fixture)
from tray_fixture import ex as _p0_ex


def ex(*path):
    """One committed incP0 expected value (`tray_fixture.ex`), re-baselined for incR0b
    (R-OWN-9-2, R-E3-B9-3; LLR-5810.3/.7 amended): a G1 roadblock row ends `<W>wd silent`,
    its days without follow-up in working days on the fixture boards' own calendar
    (`r0b_fixture.rebase_tray`); every other value as committed."""
    import tray_fixture
    from r0b_fixture import rebase_tray, settings_calendar
    return rebase_tray(_p0_ex(*path), tray_fixture.TODAY,
                       settings_calendar(tray_fixture.settings()))

TRAY = "taskboard.tray"
DEV = LAYOUT[0][0]                   # the open board's registry name (Desarrollo)
RIBBON = "taskboard.ribbon"


# --------------------------------------------------------------------------- #
# local helpers (this file's own; `_m_` prefix)
# --------------------------------------------------------------------------- #
def _m_plain(x) -> str:
    """A `Text` or a str, as plain text."""
    return x.plain if hasattr(x, "plain") else str(x)


def _m_cells(s: str) -> int:
    from rich.cells import cell_len
    return cell_len(s)


_MAIN = next(n for n in ast.parse(SCRIPT.read_text(encoding="utf-8")).body
             if isinstance(n, ast.FunctionDef) and n.name == "main")


def _m_main_value(name: str, ns: dict | None = None):
    """The value the examples script's `main()` assigns to `name`, evaluated from the
    committed AST (the script's own input literal, never retyped). `flat` is the identity
    here: the RAW input is wanted; the product flattens it."""
    node = next(n for n in ast.walk(_MAIN) if isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    env = {"flat": lambda v: v, "N": lambda *a, **k: (a, k)}
    env.update(ns or {})
    return eval(compile(ast.Expression(node.value), str(SCRIPT), "eval"), env)


def _m_main_call_args(func: str, first: str) -> tuple:
    """The literal arguments of the examples script's `main()` call `func("<first>", …)`
    (its own input, evaluated from the committed AST)."""
    node = next(n for n in ast.walk(_MAIN) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name) and n.func.id == func and n.args
                and isinstance(n.args[0], ast.Constant) and n.args[0].value == first)
    return tuple(eval(compile(ast.Expression(a), str(SCRIPT), "eval"), {}) for a in node.args)


def _m_lanes(built: dict) -> list[tuple]:
    """The fixture's lanes as `notice_lanes` builds them: `(name, colour, board | None,
    state)` in registry order, every board through incG4's no-write `read_board_quiet`."""
    from taskboard.app import read_board_quiet
    out = []
    for name, _fname, _projs, _text in LAYOUT:
        board, state = read_board_quiet(built["paths"][name])
        out.append((name, "sky", board, state))
    return out


def _m_at(hhmm: str, day: date = TODAY) -> datetime:
    hh, mm = (int(x) for x in hhmm.split(":"))
    return datetime(day.year, day.month, day.day, hh, mm)


def _m_notice(tray, n: dict, *, day: date = TODAY, board_path: str = "<boards>/desarrollo.json"):
    """One `examples.json` session notice as the product's `Notice` (I-P0-2, keywords)."""
    target = None
    if n["target"]:
        t = n["target"]
        tup = (board_path, t["project"], t["kind"], t["id"])
        cls = getattr(tray, "Target", None)
        target = cls(*tup) if cls is not None else tup
    return tray.Notice(at=_m_at(n["at"], day), severity=n["severity"], source=n["source"],
                       text=n["text"], board=n["board"], target=target, undo=n["undo"],
                       seen=n["seen"])


def _m_session(tray):
    """The session's notices newest first (as `Tray.record` keeps them) and the newest
    outcome, the one the status line shows with ` · u undo`."""
    newest = [_m_notice(tray, n) for n in reversed(SESSION)]
    undo = next(x for x in newest if x.severity == "outcome")
    return newest, undo


def _m_live(tmp_path, **kw):
    built = write_fixture(tmp_path, **kw)
    return need(TRAY, "live_groups")(_m_lanes(built), TODAY)


_LIVE_KEYS = {"board": ("board", "board_name"), "project_id": ("project_id",),
              "project": ("project", "project_name"), "entry_id": ("entry_id",),
              "text": ("text",), "owner": ("owner", "owner_text"),
              "stage": ("stage", "stage_name"), "last_note": ("last_note",),
              "next": ("next",), "silent_days": ("silent_days", "days"),
              "state": ("state",)}


def _m_row(row, keys) -> dict:
    """A live-group row's fields by the `examples.json` names. The row record's field
    names are not pinned by the interfaces (`LiveGroups` rows: "board, path, project id
    and name, entry id, text, owner text, stage name, last_note, next, silent_days"), so
    each is read under its examples name or its graph spelling; dates compare as ISO."""
    out = {}
    for k in keys:
        for cand in _LIVE_KEYS[k]:
            try:
                v = field(row, cand)
            except (AttributeError, KeyError, TypeError):
                continue
            out[k] = v.isoformat() if isinstance(v, date) else v
            break
        else:
            raise AssertionError(f"live row {row!r} has no field for {k!r}")
    return out


def _m_lines(result) -> tuple[list[str], list]:
    lines, row_of_line = result
    return [_m_plain(x) for x in lines], list(row_of_line)


# =========================================================================== #
# HLR-5801 — every notice is kept
# =========================================================================== #
def test_TC_6601_LLR_5801_1_call_sites_unchanged():
    """TC-6601 (LLR-5801.1/4): the app overrides `notify` (one door every call site
    reaches unchanged), and the shipped call sites keep their calls with none passing
    `target`: `notify_census` per file — `modals.py` 37 exactly (P0 does not touch it);
    `app.py` 154 less the one call R-E1-P0-1 deletes (incG4's `_notify_followups`, slice
    row 16), not counting the override's own `super().notify` (E3-P0-8) nor the new
    `Notices`-titled jump refusals (§ Definitions, exact texts); `passing_target` 0.
    NC: record by re-wording the 191 calls (a `target=` keyword) → passing_target > 0: RED;
    no override → `notify` not in `TaskboardApp.__dict__`: RED."""
    from taskboard.app import TaskboardApp
    census = ex("notify_census")
    assert "notify" in TaskboardApp.__dict__, "TaskboardApp does not override notify"
    root = Path(__file__).resolve().parents[1] / "taskboard"
    shipped, target_kw, postmortem, project_info = {}, 0, 0, 0
    for f in census["per_file"]:
        tree = ast.parse((root / f).read_text(encoding="utf-8"))
        n = 0
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "notify"):
                continue
            target_kw += any(k.arg == "target" for k in node.keywords)
            if (isinstance(node.func.value, ast.Call) and isinstance(node.func.value.func,
                                                                     ast.Name)
                    and node.func.value.func.id == "super"):
                continue                                  # the override's forward
            title = next((k.value for k in node.keywords if k.arg == "title"), None)
            if isinstance(title, ast.Constant) and title.value == ex("jump", "refusals",
                                                                     "title"):
                continue                                  # the tray's own refusals
            if isinstance(title, ast.Name) and title.id == "PLAN_TITLE":
                continue        # incP2/incP3's own `Plan` notices: new sites, not shipped ones
                                # (E4-P23-8, the P2/P3 integration; LLR-5801.1 counts shipped)
            if isinstance(title, ast.Name) and title.id == "PALETTE_TITLE":
                continue        # incR0a's own palette refusals (LLR-5903.2/.3): new sites, not
                                # shipped ones (integrator ruling R-E4-B9-I4, batch
                                # 2026-12-18-batch-02, as E4-P23-8 ruled for `Plan`)
            if isinstance(title, ast.Name) and title.id == "PM_TITLE":
                postmortem += 1     # incR3a's own `Postmortem` refusals (LLR-5970.2-.4, .7,
                continue            # LLR-5971.2): new sites, not shipped ones (R-BE-B9-3, the
                                    # batch-end pass, as R-E4-B9-I4 ruled for `Palette`; the
                                    # R3 integration's row 5 re-baselined only AT-5801)
            if isinstance(title, ast.Name) and title.id == "PINFO_TITLE":
                project_info += 1   # inc11B's own `Project info` refusal helper (LLR-6113.1)
                continue
            n += 1
        shipped[f] = n
    assert target_kw == census["passing_target"]
    assert shipped["modals.py"] == census["per_file"]["modals.py"]
    assert shipped["app.py"] == census["per_file"]["app.py"] - 1, shipped
    # set apart, never loosened (R-BE-B9-3): exactly the two `refuse` helpers in app.py,
    # `action_postmortem`'s and `open_postmortem`'s, as AT-5801's real count holds them
    assert postmortem == 2, postmortem
    assert project_info == 1, project_info
    assert sum(census["per_file"].values()) == census["total"]


def test_TC_6605_LLR_5801_5_cap_drops_the_oldest():
    """TC-6605 (LLR-5801.5/1): 1,001 notices `n0 … n1000` recorded in a `Tray` leave
    `constants.notices_max` (1,000), newest first `n1000`, oldest `n1`. NC: keep every
    notice → 1,001: RED."""
    tray = need(TRAY)
    cap = ex("constants", "notices_max")
    t = need(TRAY, "Tray")()
    for i in range(cap + 1):
        t.record(tray.Notice(at=_m_at("12:00"), severity="information", source="",
                             text=f"n{i}", board=DEV, target=None, undo=False,
                             seen=False))
    kept = list(t.notices() if callable(t.notices) else t.notices)
    assert len(kept) == cap
    assert kept[0].text == f"n{cap}" and kept[-1].text == "n1"
    assert t.unseen() == cap


# =========================================================================== #
# HLR-5802 — hostile notice text (pure)
# =========================================================================== #
def test_TC_6607_LLR_5802_1_markup_off_kept_literally():
    """TC-6607 (LLR-5802.1/1, partial pure): `kept_text(message, markup=False)` of
    `hostile.markup_off` is the message itself (`kept_text`, brackets, backslashes and
    colons literal, `kept_cells` cells); the hostile title `# [b]tag\\n\\x1b` gives source
    `hostile.title_hostile.source` and the row `title_hostile.toast_196`. NC: parse it as
    Textual markup → `[LINK=http://e]x` raises: RED."""
    kept_text, source_of = need(TRAY, "kept_text"), need(TRAY, "source_of")
    toast_row = need(TRAY, "toast_row")
    h = ex("hostile", "markup_off")
    got = kept_text(h["message"], False)
    assert got == h["kept_text"] == h["message"]
    assert _m_cells(got) == h["kept_cells"]
    th = ex("hostile", "title_hostile")
    src = source_of(th["title"])
    assert src == th["source"]
    text = th["toast_196"].split(f"{src}: ", 1)[1].rsplit("  · y ", 1)[0]
    row = toast_row("warning", src, text, ex("toast_room", 196), True)
    assert _m_plain(row) == th["toast_196"]


def test_TC_6608_LLR_5802_2_markup_on_literal():
    """TC-6608 (LLR-5802.2/2, partial pure): with markup on, the kept text is the plain
    text Textual's content markup reads: `toasts.markup_on_literal.kept_text` equals its
    message (nothing to parse), and `hostile.markup_on_ok` keeps `ok done`; a message
    that does not parse (`hostile.markup_on_bad`) is kept raw, no raise. NC: keep the raw
    message → `[b]ok[/b] done`: RED."""
    kept_text = need(TRAY, "kept_text")
    lit = ex("toasts", "markup_on_literal")
    assert kept_text(lit["message"], True) == lit["kept_text"] == lit["message"]
    ok = ex("hostile", "markup_on_ok")
    assert kept_text(ok["message"], True) == ok["kept_text"]
    bad = ex("hostile", "markup_on_bad")
    assert kept_text(bad["message"], True) == bad["kept_text"] == bad["message"]


@pytest.mark.parametrize("case", ["controls", "lines"])
def test_TC_6610_LLR_5802_4_one_line_form(case):
    """TC-6610 (LLR-5802.4/1-2, partial pure): the one-line form —
    [controls] `hostile.controls.kept_text` (`a[31mred b · cd`): C0/C1/DEL gone, the tab
    one space, the CRLF a ` · `; [lines] `hostile.crlf_lines.kept_text`, `one_line.crlf`
    and the three-line report `one_line.report`. No kept text holds a control byte or a
    newline. NC: keep the newlines → the report has three lines: RED."""
    one_line, kept_text = need(TRAY, "one_line"), need(TRAY, "kept_text")
    if case == "controls":
        h = ex("hostile", "controls")
        pairs = [(h["message"], h["kept_text"])]
    else:
        h = ex("hostile", "crlf_lines")
        rep = ex("toasts", "report_three_lines")
        pairs = [(h["message"], h["kept_text"]), (h["message"], ex("one_line", "crlf")),
                 (rep["message"], ex("one_line", "report")), (rep["message"], rep["kept_text"])]
    for message, want in pairs:
        assert one_line(message) == want
        got = kept_text(message, False)
        assert got == want
        assert "\n" not in got and "\r" not in got
        assert not any(ord(ch) < 0x20 or 0x7f <= ord(ch) < 0xa0 for ch in got), repr(got)


# --------------------------------------------------------------------------- #
# LLR-5802.6 — cut in cells, never splitting a wide glyph
# --------------------------------------------------------------------------- #
def test_TC_6612_LLR_5802_6_wide_glyph_never_split():
    """TC-6612 (LLR-5802.6/1, partial pure): the toast row of the wide text (the first
    word of `hostile.wide.message`) at rooms 11–16 is `hostile.wide_cut_by_room.<room>.row`,
    exactly `<room>` cells: where a 2-cell glyph does not fit, a space fills its cell.
    NC: cut with `len()` → a row wider than its room: RED."""
    toast_row = need(TRAY, "toast_row")
    wide = ex("hostile", "wide", "message").split()[0]
    for room, want in ex("hostile", "wide_cut_by_room").items():
        row = _m_plain(toast_row("warning", "", wide, int(room), True))
        assert row == want["row"], (room, row)
        assert _m_cells(row) == want["cells"] == int(room)


def _m_hostile_board(tmp_path):
    """The hostile roadblock of `panel_hostile_roadblock`, from the examples script's own
    `hostile_rb` literal: a roadblock with no owner and no stage, its text with markup,
    an escape and a tab; its project `[LINK=x]P`; its board named with a CRLF."""
    rb = _m_main_value("hostile_rb")
    E, P = FX["E"], FX["P"]
    ent = E("h-e1", None, "roadblock", rb["last_note"], rb["text"],
            None if rb["owner"] == "no owner" else rb["owner"], rb["next"])
    path = write_board(tmp_path / "hostile.json", [P("h-p", rb["project"], (), (ent,))])
    assert (TODAY - date.fromisoformat(rb["next"])).days == rb["silent_days"]
    from taskboard.app import read_board_quiet
    board, state = read_board_quiet(path)
    assert state == ""
    return [(rb["board"], "sky", board, "")]


def test_TC_6612_LLR_5802_6_hostile_roadblock_rows(tmp_path):
    """TC-6612 (LLR-5802.6/2, partial pure): the hostile roadblock's panel row at width 53
    with the cursor on it is `panel_hostile_roadblock` — every line exactly 53 cells, the
    text cut with `…`, `[b]`/`[LINK=x]` literal, the CRLF board name one line. NC: cut with
    `len()` or paint through markup → a line differs: RED."""
    live = need(TRAY, "live_groups")(_m_hostile_board(tmp_path), TODAY)
    lines, _ = _m_lines(need(TRAY, "panel_lines")(live, [], 0, 53, TODAY, None))
    want = ex("panel_hostile_roadblock")
    assert lines[2:2 + len(want)] == want
    assert all(_m_cells(ln) == 53 for ln in lines)


def test_TC_6612_LLR_5802_6_glyph_widths(tmp_path):
    """TC-6612 (LLR-5802.6/4, partial pure, E3-P0-13): every glyph the tray paints — the
    toast rows of the four severities, the start toast, the panel (title, rules, rows,
    the expanded report row with its `↵`) — is in `glyph_widths`, and each is 1 cell
    (`cell_len`) with East Asian Width `A`, `N` or `Na`. NC: paint `⚠️` → 2 cells: RED."""
    tray = need(TRAY)
    widths = ex("glyph_widths")
    painted = set()
    for sev in ex("constants", "glyphs"):
        painted |= set(_m_plain(tray.toast_row(sev, "Src", "text", 123, True)))
    painted |= set(_m_plain(tray.start_toast_row(3, 123, True)))
    built = write_fixture(tmp_path)
    live = tray.live_groups(_m_lanes(built), TODAY)
    newest, undo = _m_session(tray)
    report = ex("panel", "196x62", "report_row")
    for cursor in (0, report):
        lines, _ = _m_lines(tray.panel_lines(live, newest, cursor, 53, TODAY, undo))
        painted |= set("".join(lines))
    data = "".join(n["text"] + n["source"] + n["board"] for n in SESSION)
    data += "".join("".join(str(v) for v in row.values())
                    for row in ex("live", "silent") + ex("live", "due_today") + ex("live", "bad"))
    glyphs = {ch for ch in painted if not ch.isascii()} - set(data)
    assert glyphs, "no glyph painted"
    assert glyphs <= set(widths), sorted(glyphs - set(widths))
    for g, w in widths.items():
        assert _m_cells(g) == w["cells"] == 1, g
        assert unicodedata.east_asian_width(g) == w["east_asian_width"], g
        assert w["east_asian_width"] in ("A", "N", "Na"), g


# =========================================================================== #
# HLR-5803 — the toast row (pure)
# =========================================================================== #
def test_TC_6614_LLR_5803_2_toast_row_text():
    """TC-6614 (LLR-5803.2/1, partial pure): the five toast cases (with and without a
    source, markup on, three lines) at room `toast_room.<w>` read `toasts.<case>.rows.<w>`
    on the main screen and `rows_off_main.<w>` elsewhere (no `y` hint, E3-P0-11); the
    start toast reads `start_toast.<n>.rows[_off_main]` for n 1, 2, 12. NC: drop the
    `  · y ` hint on the main screen → every row differs: RED."""
    toast_row, start_toast_row = need(TRAY, "toast_row"), need(TRAY, "start_toast_row")
    for name, case in ex("toasts").items():
        for w in WIDTHS:
            room = ex("toast_room", w)
            got = _m_plain(toast_row(case["severity"], case["source"], case["kept_text"],
                                     room, True))
            assert got == case["rows"][str(w)], (name, w, got)
            off = _m_plain(toast_row(case["severity"], case["source"], case["kept_text"],
                                     room, False))
            assert off == case["rows_off_main"][str(w)], (name, w, off)
    for n, case in ex("start_toast").items():
        for w in WIDTHS:
            room = ex("toast_room", w)
            assert _m_plain(start_toast_row(int(n), room, True)) == case["rows"][str(w)]
            assert _m_plain(start_toast_row(int(n), room, False)) == \
                case["rows_off_main"][str(w)]


def test_TC_6615_LLR_5803_3_toast_room():
    """TC-6615 (LLR-5803.3/1, partial pure): `toast_room(W, clock cells)` is
    `toast_room.<W>` at the nine widths with the clock's `cells_with_padding` (72), and
    `toast_room_longest_cities.<W>` with `longest_cells_with_padding` (91); the toast's
    first column `toast_start_column.<W>` is `W − room`, never left of the local time
    (`clock.lead_cells`). NC: `min(60, W // 2)` → 60 at 196, not 123: RED."""
    toast_room = need(TRAY, "toast_room")
    clock = ex("clock")
    for w, want in ex("toast_room").items():
        assert toast_room(int(w), clock["cells_with_padding"]) == want, w
    for w, want in ex("toast_room_longest_cities").items():
        assert toast_room(int(w), clock["longest_cells_with_padding"]) == want, w
    for w, col in ex("toast_start_column").items():
        assert int(w) - toast_room(int(w), clock["cells_with_padding"]) == col
        assert col >= clock["lead_cells"], w


def test_TC_6616_LLR_5803_4_fixed_parts_whole():
    """TC-6616 (LLR-5803.4/2, partial pure): the start toast with N = 2 is whole at every
    width (`start_toast.2.rows.<w>`), and a body too long for its room is cut so the row
    is exactly the room, the fixed parts (`▌ ! ` and `  · y `) whole:
    `toasts.links_warning.rows.120` is 60 cells ending `…  · y `. NC: cut the whole row
    → the hint is lost at 120: RED."""
    toast_row, start_toast_row = need(TRAY, "toast_row"), need(TRAY, "start_toast_row")
    st = ex("start_toast", 2)
    for w in WIDTHS:
        row = _m_plain(start_toast_row(2, ex("toast_room", w), True))
        assert row == st["rows"][str(w)]
        assert row.endswith(st["suffix"]) and st["body"] in row
    lw = ex("toasts", "links_warning")
    room = ex("toast_room", 120)
    row = _m_plain(toast_row(lw["severity"], lw["source"], lw["kept_text"], room, True))
    assert row == lw["rows"]["120"]
    assert _m_cells(row) == room and row.endswith("…  · y ")


def test_TC_6616_LLR_5803_4_tiny_rooms():
    """TC-6616 (LLR-5803.4/3, partial pure): rooms 30 and 24 (`toast_room.30`/`.24`) with
    a 50-`x` Links warning give `toast_tiny.30` (the body cut, the fixed parts whole) and
    `toast_tiny.24`; each row is exactly its room. NC: a row wider than its room: RED."""
    toast_row = need(TRAY, "toast_row")
    source, text = _m_main_call_args("body_of", "Links")
    for w, want in ex("toast_tiny").items():
        room = ex("toast_room", w)
        row = _m_plain(toast_row("warning", source, text, room, True))
        assert row == want, (w, row)
        assert _m_cells(row) == room


# =========================================================================== #
# HLR-5804 — the counter (pure)
# =========================================================================== #
_COMBOS = {"n1_m7": (1, 7, True), "n2_m7": (2, 7, True), "n2_m0": (2, 0, True),
           "n0_m7": (0, 7, True), "n0_m0_rows": (0, 0, True), "n0_m0_empty": (0, 0, False),
           "n12_m105": (12, 105, True)}


def _m_combo(key: str) -> tuple[int, int, bool]:
    """A `counter.<w>.forms` key's counts: `n<N>_m<M>[_rows|_empty]` — `_empty` is the
    tray with no row (no `y` part), any other form has rows."""
    parts = key.split("_")
    return int(parts[0][1:]), int(parts[1][1:]), not key.endswith("_empty")


def test_TC_6623_LLR_5804_1_counter_forms():
    """TC-6623 (LLR-5804.1/1, partial pure): `format_counter(n, m, y_part, W')` at the
    five content widths (`counter.<w>.content_width`) reads `counter.<w>.forms.<case>` for
    the seven count cases — `▲ N without follow-up` from 150, `▲ N` from 100, `▲N`/`M`/`y`
    below. NC: one form at every width → `counter.80.forms.n1_m7` reads `▲ 1 without …`:
    RED."""
    format_counter = need(RIBBON, "format_counter")
    for w in WIDTHS:
        c = ex("counter", w)
        for key, want in c["forms"].items():
            n, m, rows = _m_combo(key)
            assert _COMBOS[key] == (n, m, rows)
            got = _m_plain(format_counter(n, m, rows, c["content_width"]))
            assert got == want, (w, key, got)


@pytest.mark.parametrize("key", ["n2_m0", "n0_m7"])
def test_TC_6624_LLR_5804_2_parts_dropped(key):
    """TC-6624 (LLR-5804.2/1, partial pure): a part whose count is 0 draws nothing —
    `counter.<w>.forms.n2_m0` has no `new` part, `n0_m7` no `▲` part — at the five widths;
    and with `y_part` false (no row, or off the main screen) there is no `y` part
    (`counter_fixture.<w>.off_main`). NC: draw `▲ 0 without follow-up` → `n0_m7`
    differs: RED."""
    format_counter = need(RIBBON, "format_counter")
    n, m, rows = _m_combo(key)
    for w in WIDTHS:
        c = ex("counter", w)
        got = _m_plain(format_counter(n, m, rows, c["content_width"]))
        assert got == c["forms"][key], (w, got)
        assert ("▲" in got) is (n > 0)
        fx = ex("counter_fixture", w)
        n_fx = ex("live", "silent_count")
        m_fx = ex("session", "new_count")
        assert _m_plain(format_counter(n_fx, m_fx, False, c["content_width"])) == \
            fx["off_main"]


def test_TC_6675_LLR_5804_6_ladder_room():
    """TC-6675 (LLR-5804.6/1, partial pure, E3-P0-5): `outcome_room(W', cells(counter))`
    is `status_line.<w>.outcome_room` beside the fixture counter (`status_line.<w>.counter`)
    and `W'` with none; less 9 it is the cascade ladder's room `ladder_room` (143, 83, 58
    at 196, 118, 80) and, with no counter, `no_counter_ladder_room` = the shipped `W − 11`
    (`shipped_ladder_room`). NC: keep `W − 11` → 107 at 118 beside the counter, not 83:
    RED."""
    outcome_room = need(RIBBON, "outcome_room")
    for w in WIDTHS:
        sl = ex("status_line", w)
        cw = ex("counter", w)["content_width"]
        room = outcome_room(cw, _m_cells(sl["counter"]))
        assert room == sl["outcome_room"], w
        assert room - 9 == sl["ladder_room"], w
        bare = outcome_room(cw, 0)
        assert bare == cw
        assert bare - 9 == sl["no_counter_ladder_room"] == sl["shipped_ladder_room"] == w - 11


# =========================================================================== #
# HLR-5806 — the live groups (pure)
# =========================================================================== #
def test_TC_6633_LLR_5806_1_g1_rows(tmp_path):
    """TC-6633 (LLR-5806.1/1, partial pure): `live_groups` over the fixture's lanes
    (registry order; each board read without a write) gives G1 `live.silent` (`e1` 3d
    Desarrollo, `o-e2` 4d Operación, `g-e1` 2d Operación) in the canon order, the bad
    rows `live.bad` (Calidad unreadable, Legal missing) and G2 `live.due_today` (`e3`).
    Field names are read tolerantly (`_m_row`): the row record is not pinned. NC: read
    only the open board → `o-e2`, `g-e1` absent: RED; sort by silence → `o-e2` first: RED."""
    live = _m_live(tmp_path)
    keys = list(ex("live", "silent")[0])
    assert [_m_row(r, keys) for r in live.silent] == ex("live", "silent")
    assert [_m_row(r, keys) for r in live.due_today] == ex("live", "due_today")
    assert [_m_row(r, ["board", "state"]) for r in live.bad] == ex("live", "bad")
    assert len(live.silent) == ex("live", "silent_count")


def test_TC_6635_LLR_5806_2_only_today_is_due(tmp_path):
    """TC-6635 (LLR-5806.2/3, pure; E4 mutfix, R-E4-B8-20): G2 is the follow-ups due TODAY
    and nothing else. Two open roadblocks of this test's own are added to Portal Acme: one
    whose follow-up is due tomorrow (2026-12-19), and one whose follow-up date has passed
    (2026-12-15) with a note written since (2026-12-17), so it is not silent either. Neither
    is due today and neither is silent: G2 stays `live.due_today` (`e3` alone) and G1
    `live.silent`. NC: list a roadblock due tomorrow (any follow-up date at all) → G2 gains
    both rows: RED."""
    tray = need(TRAY)
    portal = copy.deepcopy(PROJECTS["PORTAL"])
    due = ex("live", "due_today")[0]
    stage = next(e["stage"] for e in portal["entries"] if e["id"] == due["entry_id"])
    portal["entries"] += [
        FX["E"]("e-tomorrow", stage, "roadblock", "2026-12-17", "Firma del cliente",
                "luis", "2026-12-19"),
        FX["E"]("e-noted", stage, "roadblock", "2026-12-10", "Licencias pendientes",
                "maria", "2026-12-15"),
        FX["E"]("e-noted-f", stage, "followup", "2026-12-17", "Compras lo revisa",
                parent="e-noted")]
    dev_projects = next(p for n, _f, p, _t in LAYOUT if n == DEV)
    dev = [portal if p["id"] == portal["id"] else p for p in dev_projects]
    live = tray.live_groups(_m_lanes(write_fixture(tmp_path, projects={DEV: dev})), TODAY)
    keys = list(ex("live", "silent")[0])
    assert [_m_row(r, keys) for r in live.due_today] == ex("live", "due_today")
    assert [_m_row(r, keys) for r in live.silent] == ex("live", "silent")


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="this OS has no FIFOs")
def test_TC_6636_LLR_5806_3_fifo_never_opened(tmp_path, monkeypatch):
    """TC-6636 (LLR-5806.3/3): a registered board whose path is a FIFO, read for the live
    groups the product's way (`notice_lanes` → `live_groups`), is a bad row `<name>: file
    unreadable` within 2 s and is never opened; the other boards are still listed. NC:
    open the path before checking what it is → the read blocks (released after 2 s): RED."""
    from taskboard.app import notice_lanes
    from taskboard.boards import BoardEntry
    live_groups = need(TRAY, "live_groups")
    built = write_fixture(tmp_path, names=(DEV,))
    fifo = tmp_path / "boards" / "fifo.json"
    os.mkfifo(fifo)
    from taskboard.models import Board
    dev = Board.load(built["paths"][DEV])
    entries = [BoardEntry("b0", DEV, "sky", str(built["paths"][DEV])),
               BoardEntry("bf", "Tubería", "pink", str(fifo))]
    registry = SimpleNamespace(active=lambda: entries)
    stub = SimpleNamespace(registry=registry, board_id="b0", board=dev,
                           _real_board=lambda: dev)
    opened: list[str] = []
    real = Path.read_text

    def spy(self, *a, **k):
        opened.append(str(self))
        return real(self, *a, **k)

    monkeypatch.setattr(Path, "read_text", spy)
    got: dict = {}

    def run():
        try:
            got["live"] = live_groups(notice_lanes(stub), TODAY)
        except BaseException as exc:          # noqa: BLE001 — re-raised in the test body
            got["error"] = exc

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(2.0)
    hung = t.is_alive()
    if hung:
        os.close(os.open(fifo, os.O_WRONLY | os.O_NONBLOCK))
        t.join(2.0)
    assert not hung, "the live read opened the FIFO and blocked"
    if "error" in got:
        raise got["error"]
    live = got["live"]
    assert [_m_row(r, ["board", "state"]) for r in live.bad] == [
        {"board": "Tubería", "state": "file unreadable"}]
    assert str(fifo) not in opened
    assert [_m_row(r, ["entry_id"])["entry_id"] for r in live.silent] == [
        x["entry_id"] for x in ex("live", "silent") if x["board"] == DEV]


# =========================================================================== #
# HLR-5810 — the panel's content (pure)
# =========================================================================== #
@pytest.mark.parametrize("width", [53])
def test_TC_6653_LLR_5810_1_title_row(tmp_path, width):
    """TC-6653 (LLR-5810.1/1, partial pure): the panel's first line at content width 53 is
    `panel.196x62.lines_cursor_0[0]` (`NOTICES` … `↑↓ ↵ go · y esc close`), and at 77
    `panel.80x24.lines_cursor_0[0]`; the whole fixture panel with the cursor on row 0 is
    `panel.<size>.lines_cursor_0`; the empty panel is `panel_empty.53`. NC: omit `esc` →
    the row differs: RED."""
    tray = need(TRAY)
    live = tray.live_groups(_m_lanes(write_fixture(tmp_path)), TODAY)
    newest, undo = _m_session(tray)
    for size in ("196x62", "80x24"):
        cw = ex("panel", size, "content_width")
        lines, row_of_line = _m_lines(tray.panel_lines(live, newest, 0, cw, TODAY, undo))
        want = ex("panel", size, "lines_cursor_0")
        assert lines[0] == want[0], (size, lines[0])
        assert lines == want, size
        assert len(row_of_line) == len(lines) and row_of_line[0] is None
    assert ex("panel", "196x62", "content_width") == width
    empty = tray.live_groups([], TODAY)
    lines, _ = _m_lines(tray.panel_lines(empty, [], 0, width, TODAY, None))
    assert lines == ex("panel_empty", width)


def test_TC_6654_LLR_5810_2_empty_group_left_out(tmp_path):
    """TC-6654 (LLR-5810.2/2, partial pure): with `e3` resolved (a `resolved` entry under
    it, this test's own input), G2 has no row, so its rule and its row are left out: the
    panel is `panel.196x62.lines_cursor_0` without the `FOLLOW-UP DUE TODAY` block, G1 and
    G3 unchanged. NC: draw an empty group's rule → the G2 rule is still there: RED."""
    tray = need(TRAY)
    portal = copy.deepcopy(PROJECTS["PORTAL"])
    due = ex("live", "due_today")[0]
    stage = next(e["stage"] for e in portal["entries"] if e["id"] == due["entry_id"])
    portal["entries"].append(FX["E"]("e3-done", stage, "resolved", "2026-12-17",
                                     "QA de vuelta", parent=due["entry_id"]))
    dev_projects = next(p for n, _f, p, _t in LAYOUT if n == DEV)
    dev = [portal if p["id"] == portal["id"] else p for p in dev_projects]
    live = tray.live_groups(_m_lanes(write_fixture(tmp_path, projects={DEV: dev})),
                            TODAY)
    assert list(live.due_today) == []
    newest, undo = _m_session(tray)
    lines, _ = _m_lines(tray.panel_lines(live, newest, 0, 53, TODAY, undo))
    full = ex("panel", "196x62", "lines_cursor_0")
    first = next(i for i, ln in enumerate(full) if ln.startswith("◇ " + due["text"]))
    rule = full[first - 1]
    want = full[:first - 1] + full[first + 2:]           # the rule and the row's 2 lines
    assert rule not in lines
    assert lines == want


def test_TC_6655_LLR_5810_3_hostile_roadblock_row(tmp_path):
    """TC-6655 (LLR-5810.3/2, partial pure): a G1 roadblock row is `▲ <text>` with
    `<N>wd silent` at its right end (re-baselined for incR0b: R-OWN-9-2 / R-E3-B9-3,
    LLR-5810.3 amended — working days on the board's calendar), then
    `  <owner text> · <stage> · <project> · <board>` (`no owner`, `no stage` when unset), expanded under the cursor with `last note … ·
    follow-up was due …`: the hostile roadblock reads `panel_hostile_roadblock`. NC: print
    `@None` for no owner → the second line differs: RED."""
    live = need(TRAY, "live_groups")(_m_hostile_board(tmp_path), TODAY)
    lines, row_of_line = _m_lines(need(TRAY, "panel_lines")(live, [], 0, 53, TODAY, None))
    want = ex("panel_hostile_roadblock")
    assert lines[2:] == want
    assert "@None" not in "".join(lines)
    assert row_of_line[2:] == [0] * len(want)


def test_TC_6656_LLR_5810_4_earlier_day(tmp_path):
    """TC-6656 (LLR-5810.4/2, partial pure): a notice recorded on 2026-12-17 (the session's
    newest, moved a day back) reads `<Mon D> HH:MM` — `panel_other_day_row` — when it is
    not the cursor row. NC: always `HH:MM` → the row lacks `Dec 17`: RED."""
    tray = need(TRAY)
    live = tray.live_groups(_m_lanes(write_fixture(tmp_path)), TODAY)
    yday = date.fromordinal(TODAY.toordinal() - 1)
    n = _m_notice(tray, SESSION[-1], day=yday)
    lines, _ = _m_lines(tray.panel_lines(live, [n], 0, 53, TODAY, None))
    assert lines[-1:] == ex("panel_other_day_row")


def test_TC_6657_LLR_5810_5_four_lines_at_most():
    """TC-6657 (LLR-5810.5/3, partial pure): the cursor on a notice whose text wraps past
    four lines (the examples script's `long_n`, a 400-cell Links warning) draws its source
    and text in 4 lines at most, the fourth ending `…`, then its board's name:
    `panel_long_cursor_row`. NC: never expand → one line: RED; no 4-line cap → more: RED."""
    tray = need(TRAY)
    (at, sev, src, text), _kw = _m_main_value("long_n")
    n = tray.Notice(at=_m_at(at), severity=sev, source=src, text=text, board=DEV,
                    target=None, undo=False, seen=False)
    empty = tray.live_groups([], TODAY)
    lines, row_of_line = _m_lines(tray.panel_lines(empty, [n], 0, 53, TODAY, None))
    want = ex("panel_long_cursor_row")
    assert lines[2:] == want
    assert lines[0] == ex("panel_empty", 53)[0]
    assert row_of_line[2:] == [0] * len(want)


def test_TC_E5_B8_5_LLR_5810_8_panel_lines_at_any_width(tmp_path):
    """TC-E5-B8-5 (LLR-5810.8, E5-B8-5; partial pure): the panel at every content width 1 to
    40 — the fixture's live groups, the session's notices and one from the day before, the
    cursor on each row in turn (every row drawn expanded once) — raises nothing and draws
    every line exactly the content width. Why: below 120 columns the panel takes the whole
    width, and a terminal pane can be 18 columns or fewer (a `herdr` split); a raise there
    stops the app, and a line wider than the panel wraps onto the row of the next one.
    NC: the notice's wrap room taken unclamped (the E4 tree) → `ValueError` at content
    width 8 (a today notice) and 15 (yesterday's): RED."""
    tray = need(TRAY)
    live = tray.live_groups(_m_lanes(write_fixture(tmp_path)), TODAY)
    newest, undo = _m_session(tray)
    yday = date.fromordinal(TODAY.toordinal() - 1)
    notes = newest + [_m_notice(tray, SESSION[-1], day=yday)]
    rows = len(live.silent) + len(live.bad) + len(live.due_today) + len(notes)
    assert live.silent and live.bad and live.due_today and rows > 10
    raised, wide = [], []
    for width in range(1, 41):
        for cursor in range(rows):
            try:
                lines, row_of_line = _m_lines(tray.panel_lines(live, notes, cursor, width,
                                                               TODAY, undo))
            except Exception as exc:                      # the finding: any raise at all
                raised.append((width, cursor, type(exc).__name__))
                continue
            assert len(row_of_line) == len(lines)
            wide += [(width, cursor, ln) for ln in lines if _m_cells(ln) != width]
    assert raised == [], sorted({(w, e) for w, _c, e in raised})
    assert wide == [], wide[:5]


def _m_unread(module: str) -> dict[str, list[str]]:
    """The names nothing reads (E5-B8-6): `defined`, the top-level functions, classes and
    constants of `taskboard/<module>.py` that are neither loaded in it, nor imported from it,
    nor read as `<module>.<name>` in `taskboard/` or `tests/`, nor named by a test's string
    (the lazy `need(MOD, "name")`); `imported`, the names `app.py` imports from it and never
    loads."""
    from tray_fixture import _REPO
    src = _REPO / "taskboard" / f"{module}.py"
    tree = ast.parse(src.read_text(encoding="utf-8"))
    names = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
    names += [t.id for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
              for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
              if isinstance(t, ast.Name)]
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)
            and isinstance(n.ctx, ast.Load)}
    imported: list[str] = []
    for p in sorted((_REPO / "taskboard").glob("*.py")) + sorted((_REPO / "tests").glob("*.py")):
        if p == src:
            continue
        t = ast.parse(p.read_text(encoding="utf-8"))
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[-1] == module:
                used |= {a.name for a in n.names}
                if p.name == "app.py":
                    loads = {x.id for x in ast.walk(t) if isinstance(x, ast.Name)
                             and isinstance(x.ctx, ast.Load)}
                    imported += [a.asname or a.name for a in n.names
                                 if (a.asname or a.name) not in loads]
            elif (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                  and n.value.id == module):
                used.add(n.attr)
            elif p.parent.name == "tests" and isinstance(n, ast.Constant) \
                    and isinstance(n.value, str):
                used.add(n.value)
    return {"defined": [x for x in names if x not in used], "imported": imported}


def test_TC_E5_B8_6_no_unread_name_in_the_tray():
    """TC-E5-B8-6 (E5-B8-6, P0): `tray.py` defines no name that nothing reads, and `app.py`
    imports from it only names it reads. Why: a dead helper or import says the code does
    something it does not, and the next reader keeps it alive by guessing (engineering rule 2).
    NC: the E4 tree → `_pad` defined and unread, `PANEL_W` imported into `app.py` and unread:
    RED."""
    assert _m_unread("tray") == {"defined": [], "imported": []}
