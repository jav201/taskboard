"""incG4 (batch 2026-12-17-batch-03 · US-5704): the keys that show and hide the entries in
the presentation `R`, and the Windows-first, unchanged-shipped-keys rules.

HLR-5734 / LLR-5734.1-.5 · AT-5734 · TC-6432 … TC-6436 — `e` / `E` toggle the entries
(shown when `R` opens, kept across views, reset by a new `R`, never saved), the `?`
window row and the amended hint rows.
HLR-5739 / LLR-5739.1-.2 · AT-5739 · TC-6453, TC-6454, TC-6459 — every shipped
presentation key kept, no app key added, `e` / `E` delivered as printable letters by
Textual's parser (the Windows driver's path).

Expected rows and keys are `incG4/examples/examples.json`'s (`hints`, `keys`, `entries`);
the shipped key pairs are `present_entries_shipped.json` (computed on base). The row's
words are LLR-5734.5's own (`show / hide the entries`, `CURATE`).
"""
from __future__ import annotations

import json

import pytest

from followup_present_fixture import (APP, CURSOR, EX, FRAME_H, PORTAL, SHIPPED, TODAY,
                                      WIDTHS, dev_board, expected_hint, frozen, load,
                                      log_block_at, no_clipboard, open_present, painted,
                                      painted_hint, painted_lines, press, project_rec,
                                      settle, single_app, snapshot)

__all__ = ["frozen", "no_clipboard"]

# re-baselined for incR0b (R-OWN-9-2, R-E3-B9-3; LLR-5735.3 amended): a silent roadblock's
# LOG block and `x` deck token reads `NO FOLLOW-UP · <W>wd`, `<W>` its days without
# follow-up in working days on the fixture boards' own calendar
# (`r0b_fixture.rebase_tokens`); every other committed value as it is
from followup_present_fixture import settings as _fp_settings  # noqa: E402
from r0b_fixture import rebase_tokens, settings_calendar, wd_of  # noqa: E402,F401

_CAL = settings_calendar(_fp_settings())
EX = rebase_tokens(EX, TODAY, _CAL)

KEYS = EX["keys"]
NEW = KEYS["new"]                                   # ["e", "E"]
SHOW = " ".join(NEW)                                # the row's keys as `?` prints them
LABEL, GROUP, ACTION = "show / hide the entries", "CURATE", "entries"   # LLR-5734.5's words
# incG3's own main-screen keys (R-E1-2: `<` / `>`), theirs in the merged tree
INCG3_KEYS = {"<", ">", "less_than_sign", "greater_than_sign"}
# incP0's own main-screen key (batch 2026-12-18-batch-01, LLR-5808.4): `y` Notices; LLR-5739.1
# is scoped to its own increment's tree (E3-P0-6), as incG3's keys above
INCP0_KEYS = {"y"}
# incP2's `p` Plan (LLR-5840.6) and incP3's `Q` New project (LLR-5851.1/.2): the shipped
# `p` → `add_project` pair moved to `Q` (R-E3-B8-1); LLR-5739.1 is scoped to its own tree
# (E3-P0-6), so these are set apart as incP0's `y` is (E4-P23-7, the cause of R-E4-B8-22)
INCP23_PAIRS = {("p", "plan"), ("Q", "add_project")}
MOVED_PAIR = ("p", "add_project")
# incR0a's own seat row (batch 2026-12-18-batch-02, LLR-5905.1): `ctrl+p` → `command_palette`;
# LLR-5739.1 is scoped to its own tree (E3-P0-6), so it is set apart as incP0's `y` is
# (integrator ruling R-E4-B9-I2 under R-E4-B9-8)
INCR0A_KEYS = {"ctrl+p"}
# incR3a's own seat row (batch 2026-12-18-batch-02, LLR-5972.1): `r` → `postmortem`; set apart
# as incR0a's `ctrl+p` is (re-baselined by R-E1-B9-8 / R-E1-R3-6, 00-e1-rulings.md)
INCR3A_KEYS = {"r"}
# inc11B's own seat row (batch 2026-12-22-batch-01, LLR-6110.1): `D` → `project_info`; set apart
# as incR3a's `r` is (LLR-5972.1 amended in inc11B/01-requirements.md)
INCB11_KEYS = {"D"}


def _pairs(bindings) -> set[tuple[str, str]]:
    return {(k.strip(), b.action) for b in bindings for k in b.key.split(",")}


def _seat_pairs(rows) -> set[tuple[str, str]]:
    return {(k.strip(), a) for row in rows for keys, a in row["binds"] for k in keys.split(",")}


def _row_dict(row) -> dict:
    return {"show": row.show, "label": row.label, "group": row.group, "view": row.view,
            "binds": [list(b) for b in row.binds]}


def _entries_row():
    from taskboard import keymap
    rows = [r for r in keymap.PRESENT_KEYS if any(a == ACTION for _k, a in r.binds)]
    assert len(rows) == 1, f"{len(rows)} PRESENT_KEYS rows bind `{ACTION}`"
    return rows[0]


# =========================================================================== #
# HLR-5734 / HLR-5739 — the seat (layer 0)
# =========================================================================== #
def test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E(tmp_path):
    """TC-6436 (LLR-5734.5): `keys.new` are `keys.free` (not in `keys.bound_before`); one
    PRESENT_KEYS row binds `e` and `E` to `entries`, shown `e E`, labelled `show / hide the
    entries`, group CURATE, every view; `present_bindings()` and `PresentScreen.BINDINGS`
    are the seat's pairs plus `("e","entries")` and `("E","entries")`, all priority (2/2)."""
    from taskboard import keymap
    from taskboard.app import PresentScreen
    assert NEW == KEYS["free"] and not set(NEW) & set(KEYS["bound_before"])
    row = _entries_row()
    assert [list(b) for b in row.binds] == [[k, ACTION] for k in NEW]
    assert (row.show, row.label, row.group, row.view) == (SHOW, LABEL, GROUP, None)
    want = _seat_pairs(KEYS["present_key_rows_before"]) | {(k, ACTION) for k in NEW}
    assert _pairs(keymap.present_bindings()) == want
    assert _pairs(PresentScreen.BINDINGS) == want
    assert all(b.priority for b in PresentScreen.BINDINGS)
    assert {tuple(p) for p in SHIPPED["present_pairs"]} | {(k, ACTION) for k in NEW} == want


def test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added():
    """TC-6453 (LLR-5739.1): every row of `keys.present_key_rows_before` is still in
    PRESENT_KEYS, the bound key set is `keys.bound_before` plus `keys.new`; the app's
    bindings and KEYMAP are the base tree's (incG3's `<`/`>` aside) with no `entries`
    action and no `e`/`E` main-screen row added (2/2)."""
    from taskboard import keymap
    from taskboard.app import TaskboardApp
    now = [_row_dict(r) for r in keymap.PRESENT_KEYS]
    for row in KEYS["present_key_rows_before"]:
        assert row in now, row
    assert len(now) == len(KEYS["present_key_rows_before"]) + 1
    bound = {k.strip() for r in keymap.PRESENT_KEYS for keys, _a in r.binds
             for k in keys.split(",")}
    assert bound == set(KEYS["bound_before"]) | set(NEW)
    app_now = {p for p in _pairs(TaskboardApp.BINDINGS)
               if p[0] not in INCG3_KEYS | INCP0_KEYS | INCR0A_KEYS | INCR3A_KEYS | INCB11_KEYS
               and p not in INCP23_PAIRS}   # re-baselined (E3-P0-6; E4-P23-7; R-E4-B9-I2;
    #                                         R-E1-B9-8 / R-E1-R3-6: `r`; LLR-6110.1: `D`)
    assert MOVED_PAIR in {tuple(p) for p in SHIPPED["app_pairs"]}
    assert app_now == {tuple(p) for p in SHIPPED["app_pairs"]} - {MOVED_PAIR}
    assert {p for p in _pairs(TaskboardApp.BINDINGS) if p[0] in INCP0_KEYS} == {("y", "tray")}
    assert {p for p in _pairs(TaskboardApp.BINDINGS) if p[0] in INCR0A_KEYS} == \
        {("ctrl+p", "command_palette")}                                  # R-E4-B9-I2
    assert {p for p in _pairs(TaskboardApp.BINDINGS) if p[0] in INCR3A_KEYS} == \
        {("r", "postmortem")}                                  # R-E1-B9-8 / R-E1-R3-6
    assert {p for p in _pairs(TaskboardApp.BINDINGS) if p[0] in INCB11_KEYS} == \
        {("D", "project_info")}                                           # LLR-6110.1
    assert {p for p in _pairs(TaskboardApp.BINDINGS) if p[0] in {"p", "Q"}} == INCP23_PAIRS
    assert not any(a == ACTION for _k, a in _pairs(TaskboardApp.BINDINGS))
    # re-baselined (E3-P0-6; E4-P23-7; R-E4-B9-I2; R-E1-R3-6; LLR-6110.1)
    km = {(k.keys, k.action) for k in keymap.KEYMAP
          if not set(k.keys.split(",")) & (
              INCG3_KEYS | INCP0_KEYS | INCR0A_KEYS | INCR3A_KEYS | INCB11_KEYS
          )
          and (k.keys, k.action) not in INCP23_PAIRS}
    assert MOVED_PAIR in {tuple(p) for p in SHIPPED["keymap"]}
    assert km == {tuple(p) for p in SHIPPED["keymap"]} - {MOVED_PAIR}
    assert {(k.keys, k.action) for k in keymap.KEYMAP if k.keys in ("p", "Q")} == INCP23_PAIRS


@pytest.mark.parametrize("view", ["gantt", "split", "all"])
def test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view(view):
    """TC-6434 (LLR-5734.3): `PresentKeys(view).lines()` holds `  e E       show / hide
    the entries` once, in the key style in every view, and every pre-existing row of
    `keys.present_key_rows_before` (3/3)."""
    from taskboard import keymap, modals
    text = modals.PresentKeys(view).lines()
    line = f"  {SHOW:<10}{LABEL}"
    assert text.plain.count(line) == 1, text.plain
    at = text.plain.index(line) + 2
    style = next(str(s.style) for s in text.spans if s.start <= at < s.end)
    assert style == keymap.KEY_STYLE, style
    for row in KEYS["present_key_rows_before"]:
        assert text.plain.count(f"  {row['show']:<10}{row['label']}") == 1, row["show"]
    group_at = text.plain.rfind(f"\n{GROUP}", 0, at)
    other = [g for g in ("VIEWS", "MOVE", "OUT") if text.plain.rfind(f"\n{g}", 0, at) > group_at]
    assert group_at >= 0 and not other, (group_at, other)


@pytest.mark.parametrize("view", ["gantt", "split", "all"])
def test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key(tmp_path, view):
    """TC-6435 (LLR-5734.4): the hint at 196, 194, 118 and 80 columns equals
    `hints.<view>.<w>.plain` (`e entries` / `e`), ending `  ? keys`; below 36 it stays
    `esc leave` (12/12)."""
    from taskboard.app import PresentScreen
    from taskboard import views
    board = load(dev_board(tmp_path / "g.json"))
    scr = PresentScreen(board, "p-portal", PORTAL.name, CURSOR)
    scr._view = ("gantt", "split", "all").index(view)
    for w in WIDTHS:
        want = EX["hints"][view][str(w)]
        got = scr._hint(w)
        assert got.plain == want["plain"], (view, w, got.plain)
        assert got.plain.endswith("  ? keys") is want["ends_keys"]
        assert got.cell_len == want["cells"]
    assert scr._hint(30).plain == "esc leave"
    for w in range(views.PRESENT_MIN_WIDTH, 201):
        assert scr._hint(w).plain == expected_hint(view, w), (view, w)


# =========================================================================== #
# HLR-5734 — the toggle through the pilot
# =========================================================================== #
def _board(tmp_path, notes: str | None = None):
    path = tmp_path / "b" / "board.json"
    app = single_app(path, [project_rec(PORTAL), project_rec(APP)])
    if notes is not None:
        data = json.loads(path.read_text(encoding="utf-8"))
        for t in data["tasks"]:
            t["notes"] = notes
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        from taskboard.app import TaskboardApp
        app = TaskboardApp(board_path=str(path), team_sync_interval=1e9)
    return app, path


def _block(app) -> list[str] | None:
    lines = painted_lines(app)
    i = log_block_at(lines)
    return None if i is None else lines[i:i + len(EX["entries"]["views"]["118"]["block"])]


async def test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write(tmp_path, frozen):
    """TC-6432 (LLR-5734.1): at 118x30 on Fixture G `e` hides the LOG block, `e` shows
    `entries.views.118.block` again, `E` hides, `E` shows; the board file's bytes are
    unchanged; at 30 columns `e` leaves the narrow frame as it was (4/4, the scroll case
    below)."""
    app, _path = _board(tmp_path)
    want = EX["entries"]["views"]["118"]["block"]
    before = snapshot(tmp_path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        assert _block(app) == want
        for key, shown in (("e", False), ("e", True), ("E", False), ("E", True)):
            await press(pilot, key)
            assert (_block(app) == want) is shown and (_block(app) is None) is not shown, key
        await pilot.resize_terminal(30, 30)
        await settle(pilot)
        narrow = painted(app).plain
        assert log_block_at(narrow.split("\n")) is None
        await press(pilot, "e")
        assert painted(app).plain == narrow
        await pilot.resize_terminal(118, 30)
        await settle(pilot)
        assert _block(app) == want                    # `e` at 30 columns changed nothing
    assert snapshot(tmp_path) == before


async def test_TC_6432_LLR_5734_1_e_resets_the_split_scroll(tmp_path, frozen):
    """TC-6432 (LLR-5734.1): in view 2 with the notes scrolled down (`_scroll` > 0), `e`
    sets `_scroll` to 0 and the painted frame is view 2 from the notes' top, entries
    hidden (1/1)."""
    from taskboard import views
    notes = "\n".join(f"Nota {i}: revisar el avance con Acme" for i in range(1, 41))
    app, path = _board(tmp_path, notes)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        await press(pilot, "2", "pagedown")
        scr = app.screen
        assert scr._scroll > 0
        await press(pilot, "e")
        assert scr._scroll == 0
        want = views.render_present(app.board, "p-portal", CURSOR, TODAY, 118, FRAME_H,
                                    "split", 0, entries=False)
        assert painted(app).plain == want.plain


async def test_TC_6433_LLR_5734_2_the_state_lives_for_one_presentation(tmp_path, frozen):
    """TC-6433 (LLR-5734.2): `R` opens with the LOG block; after `e` no block in views 2,
    3 and 1; `esc` and `R` again show it; no board field is written (2/2)."""
    app, _path = _board(tmp_path)
    before = snapshot(tmp_path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        assert _block(app) is not None
        await press(pilot, "e")
        for key in ("2", "3", "1", "tab", "shift+tab"):
            await press(pilot, key)
            assert log_block_at(painted_lines(app)) is None, key
        await press(pilot, "escape")
        assert type(app.screen).__name__ != "PresentScreen"
        await press(pilot, "R")
        assert _block(app) == EX["entries"]["views"]["118"]["block"]
    assert snapshot(tmp_path) == before


async def test_AT_5734_the_keys_window_and_the_hints_through_the_pilot(tmp_path, frozen):
    """AT-5734: `?` lists `e E  show / hide the entries`; the hint rows at 118 equal
    `hints.<view>.118.plain` in views 1, 2 and 3, and at 80 `hints.<view>.80.plain`."""
    app, _path = _board(tmp_path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        for key, view in (("1", "gantt"), ("2", "split"), ("3", "all")):
            await press(pilot, key)
            assert painted_hint(app) == EX["hints"][view]["118"]["plain"], view
        await press(pilot, "question_mark")
        text = app.screen.query_one("#pk-text").content.plain
        assert text.count(f"  {SHOW:<10}{LABEL}") == 1
        await press(pilot, "escape")
        await pilot.resize_terminal(80, 24)
        await settle(pilot)
        for key, view in (("1", "gantt"), ("2", "split"), ("3", "all")):
            await press(pilot, key)
            assert painted_hint(app) == EX["hints"][view]["80"]["plain"], view


# =========================================================================== #
# HLR-5739 — Windows Terminal delivery
# =========================================================================== #
def test_TC_6454_LLR_5739_2_the_parser_keeps_e_and_E_as_printable_letters():
    """TC-6454 (LLR-5739.2): Textual's `XTermParser` — fed the `UnicodeChar` the Windows
    driver reads — yields `Key("e", "e")` and `Key("E", "E")`, and each matches a
    presentation binding to `entries` with no modifier (2/2)."""
    from textual import events
    from textual._xterm_parser import XTermParser
    from taskboard.app import PresentScreen
    pairs = _pairs(PresentScreen.BINDINGS)
    for ch in NEW:
        parser = XTermParser()
        keys = [e for e in list(parser.feed(ch)) + list(parser.feed(""))
                if isinstance(e, events.Key)]
        assert [(k.key, k.character) for k in keys] == [(ch, ch)]
        assert (keys[0].key, ACTION) in pairs


async def test_TC_6459_AT_5739_LLR_5739_2_parsed_letters_toggle_in_the_app(tmp_path, frozen):
    """TC-6459 (LLR-5739.2): the parser's `e` then `E`, sent to the running app as the
    driver sends them, hide then show the LOG block (2/2)."""
    from textual import events
    from textual._xterm_parser import XTermParser
    app, _path = _board(tmp_path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        assert _block(app) is not None
        for ch, shown in (("e", False), ("E", True)):
            parser = XTermParser()
            for ev in [e for e in list(parser.feed(ch)) + list(parser.feed(""))
                       if isinstance(e, events.Key)]:
                ev.set_sender(app)
                app._driver.send_message(ev)
            await settle(pilot)
            assert (_block(app) is not None) is shown, ch
