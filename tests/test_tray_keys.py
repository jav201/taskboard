"""incP0 (batch 2026-12-18-batch-01 · US-5802): the key `y` (HLR-5808).

AT-5808 · TC-6643 (LLR-5808.1) · TC-6644 (LLR-5808.2) · TC-6645, TC-6647 (LLR-5808.3) ·
TC-6646 (LLR-5808.4) · TC-6648 (LLR-5808.5) — `y` opens and closes the panel on the main
screen only; every pushed screen, form input and one-line strip keeps its own `y`; one
KEYMAP row, palette-only, listed by `?` and the README, never on the key bar; the key
arrives as `y` from Windows Terminal and from kitty's keyboard protocol.

Every expected value is read from `incP0/examples/examples.json` (`tray_fixture.EX`).
The panel (`#tray`), the `tray` action and its binding are reached lazily inside each
test, so the file collects on the base tree and each node fails RED alone. A test whose
subject is a behaviour that already exists on base (a modal's own `y`) first walks it
on base and ends with the tray's half (`y` then opens the panel), which is what is new.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from tray_fixture import (EX, LAYOUT, PROJECTS, fixture_app, frozen, no_clipboard,
                          panel_open, panel_rows, press, replay_session, rows, screen_name,
                          settle, single_app, start, write_board, write_registry)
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

__all__ = ["frozen", "no_clipboard"]          # the fixtures this module uses

NEW_ROW = EX["keys"]["new_row"]
PAGOS = "t-pagos"                             # a task of tray_fixture's own TASKS


# --------------------------------------------------------------------------- #
# local helpers (`_k_` prefix)
# --------------------------------------------------------------------------- #
def _k_tray_bindings(app_cls) -> list:
    """The app's bindings whose action is the tray's (`tray`)."""
    return [b for b in app_cls.BINDINGS if b.action == NEW_ROW["action"]]


def _k_assert_y_opens_the_panel_now(app) -> None:
    assert panel_open(app), "y did not open the tray panel"


def _k_viewport_width(app) -> int:
    return app.query_one("#viewport").region.width


async def _k_select(pilot, task_id: str) -> None:
    pilot.app.selected_task_id = task_id
    pilot.app.refresh_view()
    await settle(pilot)


def _k_two_folder_app(root: Path):
    """Desarrollo and Comercial in two folders (a move between boards that share a folder
    is refused, so `MoveConfirm` needs two): the registry of the two, the home first."""
    from taskboard.app import TaskboardApp
    from taskboard.boards import Registry
    dev_name, _f, dev_projects, _t = LAYOUT[0]
    com_name, _f2, com_projects, _t2 = LAYOUT[1]
    dev = write_board(root / "a" / "desarrollo.json", dev_projects)
    com = write_board(root / "b" / "comercial.json", com_projects)
    reg = write_registry(root / ".taskboard" / "boards.json",
                         [("b0", dev_name, "sky", dev), ("b1", com_name, "lime", com)], "b0")
    return TaskboardApp(board_path=str(dev), registry=Registry.load(reg, dev),
                        team_sync_interval=1e9)


async def _k_to_move_confirm(pilot) -> None:
    """`O` on the selected task → the board picker → the target's project picker (its
    first real project) → `MoveConfirm`, as the owner walks it (hotfix HF-2)."""
    await _k_select(pilot, PAGOS)
    await press(pilot, "O")
    assert screen_name(pilot.app) == "MoveTarget"
    await press(pilot, "enter")
    assert screen_name(pilot.app) == "MoveProjectTarget"
    await press(pilot, "down")
    await press(pilot, "enter")
    assert screen_name(pilot.app) == "MoveConfirm", screen_name(pilot.app)


# =========================================================================== #
# AT-5808 — y opens and closes; pushed screens and strips keep their y
# =========================================================================== #
async def test_AT_5808_y_opens_and_closes(tmp_path, frozen):
    """AT-5808 (HLR-5808): through keys at 196×62 — `y` under the boards home leaves the
    home as it is; after `enter`, `y` opens the panel, `y` closes it, `y` then `esc`
    closes it; `y` in `MoveConfirm` moves the task and opens nothing; `y` typed in the
    `d` strip is text; `?` lists `y Notices`; the palette lists it; the key bar does not.
    NC: leave `y` unbound → nothing opens: RED."""
    from taskboard import keymap
    from rich.text import Text
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert screen_name(app) == "BoardsHome"
        await press(pilot, "y")
        assert screen_name(app) == "BoardsHome" and not panel_open(app)
        await start(pilot)
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)
        await press(pilot, "y")
        assert not panel_open(app)
        await press(pilot, "y", "escape")
        assert not panel_open(app)
        await _k_select(pilot, PAGOS)
        await press(pilot, "d")
        strip = app.query_one("WhenStripInput")
        before = strip.value
        await press(pilot, "y")
        assert strip.value.count("y") == before.count("y") + 1 and not panel_open(app)
        await press(pilot, "escape")
        await press(pilot, "question_mark")
        assert screen_name(app) == "HelpModal"
        assert f"{NEW_ROW['show']} {NEW_ROW['label']}" in "\n".join(rows(app))
        await press(pilot, "escape")
        bar = Text.from_markup(keymap.render_key_bar(196, app.view_mode, "more")).plain
        assert NEW_ROW["label"] not in bar
        # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
        # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
        assert (NEW_ROW["show"], NEW_ROW["label"], NEW_ROW["action"]) in \
            [(r.show, r.label, r.action) for r in keymap.palette_rows(app.view_mode)]
    app = _k_two_folder_app(tmp_path / "move")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await _k_to_move_confirm(pilot)
        await press(pilot, "y")
        assert screen_name(app) == "Screen" and app.board.task_by_id(PAGOS) is None
        assert not panel_open(app)


# =========================================================================== #
# LLR-5808.1 — y opens the panel, the cursor on its first row
# =========================================================================== #
@pytest.mark.parametrize("size", [(196, 62), (80, 24)], ids=["196x62", "80x24"])
async def test_TC_6643_LLR_5808_1_y_opens(tmp_path, frozen, size):
    """TC-6643 (LLR-5808.1/1-2): on the main screen with nothing pushed, no strip and the
    panel closed, `y` opens the panel with the cursor on its first row: over the fixture
    and its session the painted panel is `panel.<size>.visible_cursor_0` (row 0, the `e1`
    roadblock, expanded). NC: leave `y` unbound → nothing opens: RED."""
    app, _built = fixture_app(tmp_path)
    key = f"{size[0]}x{size[1]}"
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)
        want = ex("panel", key, "visible_cursor_0")
        got = panel_rows(app)
        assert got[:len(want)] == want, (key, got[:len(want)])
        assert all(not r.strip() for r in got[len(want):])


# =========================================================================== #
# LLR-5808.2 — y or esc closes it and gives the board its width back
# =========================================================================== #
@pytest.mark.parametrize("close", ["y", "esc"])
async def test_TC_6644_LLR_5808_2_closes(tmp_path, frozen, close):
    """TC-6644 (LLR-5808.2/1-2): `y` then `y`, and `y` then `esc`, each leave the panel
    hidden and the board area (`#viewport`) `W` wide again — in the view the app opens
    on, with no view key pressed. NC: `esc` left to the board → the panel stays: RED."""
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)
        await press(pilot, "y" if close == "y" else "escape")
        assert not panel_open(app)
        assert _k_viewport_width(app) == app.size[0]


async def test_TC_6644_LLR_5808_2_esc_keeps_focus(tmp_path, frozen):
    """TC-6644 (LLR-5808.2/3): in the kanban with `p-portal` focused (`F`), `y` opens the
    panel and `esc` closes it — the panel takes that `esc`, so the project focus is kept;
    a second `esc` then clears the focus as shipped. NC: `esc` reaches the board first →
    the focus is cleared and the panel stays: RED."""
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "4", "F")
        focused = app.focused_project_id
        assert focused is not None
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)
        await press(pilot, "escape")
        assert not panel_open(app)
        assert app.focused_project_id == focused
        await press(pilot, "escape")
        assert app.focused_project_id is None


# =========================================================================== #
# LLR-5808.3 — a pushed screen or a strip keeps its own y
# =========================================================================== #
async def test_TC_6647_LLR_5808_3_move_confirm_keeps_y(tmp_path, frozen):
    """TC-6647 (LLR-5808.3/1, `keys.modal_y_bindings`): `y` in `MoveConfirm` (reached by
    `O` → board → project) confirms — the task leaves the board — and opens no panel; back
    on the main screen `y` opens the panel. NC: bind `y` with priority → `MoveConfirm`'s
    `y` opens the tray instead of confirming: RED."""
    app = _k_two_folder_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await _k_to_move_confirm(pilot)
        await press(pilot, "y")
        assert screen_name(app) == "Screen"
        assert app.board.task_by_id(PAGOS) is None
        assert not panel_open(app)
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)


async def test_TC_6647_LLR_5808_3_confirm_modal_keeps_y(tmp_path, frozen):
    """TC-6647 (LLR-5808.3/4, E3-P0-11): `y` in `ConfirmModal` (Delete task) confirms —
    the task is deleted — and the panel stays closed; then `y` on the main screen opens
    it. NC: the tray's `y` with priority → the panel opens over the confirm: RED."""
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await _k_select(pilot, PAGOS)
        await press(pilot, "delete")
        assert screen_name(app) == "ConfirmModal"
        await press(pilot, "y")
        assert screen_name(app) == "Screen"
        assert app.board.task_by_id(PAGOS) is None
        assert not panel_open(app)
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)


@pytest.mark.parametrize("where", ["form", "strip"])
async def test_TC_6645_LLR_5808_3_typed_y(tmp_path, frozen, where):
    """TC-6645 (LLR-5808.3/2): `y` typed in a form's input (`e`, the task's title) and in
    the `d` strip is text — one more `y` in the field — and the panel neither opens nor
    closes; back on the main screen `y` opens it. NC: a priority `y` → the field gains
    nothing and the panel opens: RED."""
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await _k_select(pilot, PAGOS)
        if where == "form":
            await press(pilot, "e")
            assert screen_name(app) == "TaskModal"
            field = app.screen.query_one("#f-title")
            assert app.focused is field
        else:
            await press(pilot, "d")
            field = app.query_one("WhenStripInput")
            assert app.focused is field
        before = field.value
        await press(pilot, "y")
        assert "y" in field.value and field.value != before, (before, field.value)
        assert not panel_open(app)
        await press(pilot, "escape")
        assert screen_name(app) == "Screen" and app._when_strip is None
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)


async def test_TC_6645_LLR_5808_3_pushed_screens_keep_y(tmp_path, frozen):
    """TC-6645 (LLR-5808.3/3): `y` under the boards home, the agenda of every board `A`,
    the added list `N`, the people directory `@`, the milestone classes `%`, the capture
    view `n` and the presentation `R` leaves that screen on top and the panel as it was
    (closed); after `esc` back to the main screen `y` opens it. NC: `tray` allowed with a
    screen pushed → the panel opens behind the home: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert screen_name(app) == "BoardsHome"
        await press(pilot, "y")
        assert screen_name(app) == "BoardsHome" and not panel_open(app)
        await start(pilot)
        await _k_select(pilot, PAGOS)
        for key in ("A", "N", "at", "percent_sign", "n", "R"):
            await press(pilot, key)
            on_top = screen_name(app)
            assert on_top != "Screen", key
            await press(pilot, "y")
            assert screen_name(app) == on_top, (key, screen_name(app))
            assert not panel_open(app), key
            await press(pilot, "escape")
            assert screen_name(app) == "Screen", (key, screen_name(app))
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)


# =========================================================================== #
# LLR-5808.4 — one KEYMAP row, palette and `?`, never the key bar, the README
# =========================================================================== #
def test_TC_6646_LLR_5808_4_keymap_row():
    """TC-6646 (LLR-5808.4/1): KEYMAP holds exactly one row equal to `keys.new_row` (`y`,
    `y`, `tray`, `Notices`, group `misc`, `bar=False`), after `S`; KEYMAP has
    `keymap_len_after` (74) rows, the app's generated BINDINGS as many, one of them `y` →
    `tray` without priority; `global_keys` and the palette list it in every view. NC: no
    row → 73: RED; `priority=True` → a modal's `y` loses: RED."""
    from taskboard import keymap
    from taskboard.app import TaskboardApp
    rows_ = [k for k in keymap.KEYMAP if k.action == NEW_ROW["action"]]
    assert len(rows_) == 1, rows_
    k = rows_[0]
    assert {f: getattr(k, f) for f in NEW_ROW} == NEW_ROW
    assert k.priority is False and k.views is None
    order = [x.keys for x in keymap.KEYMAP]
    assert order.index(NEW_ROW["keys"]) == order.index("S") + 1
    # re-baselined (R-E4-B8-22, batch 2026-12-18-batch-01): incP3's `Q` New project row
    # (LLR-5851.2) lands after P0: 74 → 75; `p` stays one row (the Plan, incP2 LLR-5840.6)
    # re-baselined (R-E4-B9-7/8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a): the
    # `^p Palette` seat row (LLR-5905.1) lands after `B`: 75 → 76
    # re-baselined (R-E1-B9-8 / R-E1-R3-6, 00-e1-rulings.md, batch 2026-12-18-batch-02 incR3a):
    # the `r Postmortem` seat row (LLR-5972.1) lands after `p`: 76 → 77
    # re-baselined (batch 2026-12-22-batch-01 inc11B, LLR-6110.1): the `D Project info`
    # seat row lands after `r`: 77 → 78
    assert len(keymap.KEYMAP) == EX["keys"]["keymap_len_after"] + 4
    assert [x.keys for x in keymap.KEYMAP].count("Q") == 1
    assert len(TaskboardApp.BINDINGS) == len(keymap.KEYMAP)
    binds = _k_tray_bindings(TaskboardApp)
    assert [(b.key, b.priority) for b in binds] == [(NEW_ROW["keys"], False)]
    views = [x.action[6:-2] for x in keymap.KEYMAP if x.action.startswith("view(")]
    for view in views:
        assert k in keymap.global_keys(view), view
        # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
        # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
        assert (k.show, k.label, k.action) in \
            [(r.show, r.label, r.action) for r in keymap.palette_rows(view)], view


def test_TC_6646_LLR_5808_4_key_bar_unchanged(monkeypatch):
    """TC-6646 (LLR-5808.4/2): the key bar's plain text in both layers, every view, at
    196, 118 and 80 cells, is the same with the `y` row as with it taken out of KEYMAP —
    the row is palette-only. NC: `bar=True` → the bar text changes: RED."""
    from rich.text import Text
    from taskboard import keymap
    assert any(k.action == NEW_ROW["action"] for k in keymap.KEYMAP), "no y row in KEYMAP"
    views = [x.action[6:-2] for x in keymap.KEYMAP if x.action.startswith("view(")]
    full = tuple(keymap.KEYMAP)

    def bars():
        return {(w, v, layer): Text.from_markup(keymap.render_key_bar(w, v, layer)).plain
                for w in (196, 118, 80) for v in views for layer in ("primary", "more")}

    with_y = bars()
    monkeypatch.setattr(keymap, "KEYMAP", tuple(k for k in full
                                                if k.action != NEW_ROW["action"]))
    without_y = bars()
    assert with_y == without_y
    assert not any(NEW_ROW["label"] in text for text in with_y.values())


@pytest.mark.parametrize("size", [(80, 24), (196, 62)], ids=["80x24", "196x62"])
async def test_TC_6646_LLR_5808_4_help_lists_y(tmp_path, frozen, size):
    """TC-6646 (LLR-5808.4/3, LLR-1603.2): `?` on the main screen pins `y Notices` among
    the global keys, painted without any scroll, at 80×24 and 196×62. NC: the row missing
    or `bar=True` (then it is no global key) → `y Notices` not painted: RED."""
    app, _built = single_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "question_mark")
        assert screen_name(app) == "HelpModal"
        await settle(pilot)
        painted = "\n".join(rows(app))
        assert f"{NEW_ROW['show']} {NEW_ROW['label']}" in painted
        glob = app.screen.query_one("#help-global")
        rendered = glob.render()
        assert f"{NEW_ROW['show']} {NEW_ROW['label']}" in str(getattr(rendered, "plain",
                                                                      rendered))


def test_TC_6646_LLR_5808_4_readme_row():
    """TC-6646 (LLR-5808.4/4, R-E3-B8-2): the README's `## Keys` table (the one PR #12
    restores on `main`, merged into batch 8 after it lands) holds `keys.readme_row`, and
    its `H` row reads `keys.readme_h_row_fix.to` where it read `.from`; the shipped guard
    `test_the_readme_keybinding_table_matches_the_seat` passes unchanged. Expected RED
    until the integrator adds the row after PR #12 (the README is not P0's file at E4).
    NC: no row → the guard's documented set lacks `y`: RED."""
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    keys_at = readme.index("## Keys")
    table = readme[keys_at:]
    assert EX["keys"]["readme_row"] in table.splitlines()
    fix = EX["keys"]["readme_h_row_fix"]
    assert fix["to"] in table and fix["from"] not in table


# =========================================================================== #
# LLR-5808.5 — the key arrives as `y` (Windows Terminal, kitty + latam)
# =========================================================================== #
def test_TC_6648_LLR_5808_5_y_delivery():
    """TC-6648 (LLR-5808.5/1, partial: the parser, not a real terminal —
    `evidence/e1-key-y-probe.txt`): Textual's `XTermParser` gives key `y` for the plain
    byte (Windows Terminal's `uChar`, a legacy xterm) and for kitty's `CSI 121 u`,
    `CSI 121;;121 u` and `CSI 121;1;121 u`; that key is bound to the tray's action. NC:
    bind `Y` → the parser's `y` reaches no binding: RED."""
    from textual import events
    from textual._xterm_parser import XTermParser
    from taskboard.app import TaskboardApp
    for seq in ("y", "\x1b[121u", "\x1b[121;;121u", "\x1b[121;1;121u"):
        p = XTermParser()
        keys = [e.key for e in list(p.feed(seq)) + list(p.feed("")) if isinstance(e, events.Key)]
        assert keys == ["y"], (seq, keys)
    bound = {k.strip() for b in _k_tray_bindings(TaskboardApp) for k in b.key.split(",")}
    assert bound == {"y"}, bound


async def test_TC_6648_LLR_5808_5_shift_y_not_bound(tmp_path, frozen):
    """TC-6648 (LLR-5808.5/2): shift gives `Y` (kitty `CSI 121;2;89 u` and the plain `Y`),
    which is not the tray's key: `Y` on the main screen opens nothing, while `y` does. NC:
    bind `Y` too → `Y` opens the panel: RED."""
    from textual import events
    from textual._xterm_parser import XTermParser
    from taskboard.app import TaskboardApp
    for seq in ("Y", "\x1b[121;2;89u"):
        p = XTermParser()
        keys = [e.key for e in list(p.feed(seq)) + list(p.feed("")) if isinstance(e, events.Key)]
        assert keys == ["Y"], (seq, keys)
    assert not any("Y" in [k.strip() for k in b.key.split(",")]
                   for b in _k_tray_bindings(TaskboardApp))
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "Y")
        assert not panel_open(app)
        await press(pilot, "y")
        _k_assert_y_opens_the_panel_now(app)
