"""incS3 — one status line under the ribbon clock (US-5653, HLR-5671..5679).

Covers AT-5671..AT-5679 and TC-6181..TC-6219: the seat and its rows, the
`say_outcome` seat, lifetime and clearing, what stays a notice, widths, cuts and
resize, markup safety and hostile text, every moved main-screen outcome, what
`u` shows, and the Windows-ready render / unchanged key seat.

Every expected width, content width, row count, line, outcome label, clean
line, clock string, key bar and binding snapshot is loaded from
`incS3/examples/examples.json`; the new `ribbon.format_outcome` and
`ribbon.StatusLine` names are reached lazily inside each test body so the suite
collects on the base tree and every node fails RED individually.
"""
from __future__ import annotations

import importlib
import inspect
import json
from datetime import date
from types import SimpleNamespace

import pytest

from taskboard import keymap, models, views
from taskboard.models import Board, Project, Task

import status_line_fixture as fx
from status_line_fixture import ex


@pytest.fixture
def frozen(monkeypatch):
    fx.freeze_today(monkeypatch)
    yield
    fx.clear_caches()


def _ribbon_module():
    return importlib.import_module("taskboard.ribbon")


def _format_outcome(text: str, undo: bool, width: int):
    fn = getattr(_ribbon_module(), "format_outcome", None)
    assert callable(fn), "ribbon.format_outcome is missing (not built yet)"
    return fn(text, undo, width)


def _status_line_class():
    cls = getattr(_ribbon_module(), "StatusLine", None)
    assert isinstance(cls, type), "ribbon.StatusLine is missing (not built yet)"
    return cls


def _say_outcome(app, text: str, undo: bool | None = None):
    say = getattr(app, "say_outcome", None)
    assert callable(say), "TaskboardApp.say_outcome is missing (not built yet)"
    if undo is None:
        return say(text)
    return say(text, undo=undo)


def _plain(line) -> str:
    plain = getattr(line, "plain", None)
    return plain if plain is not None else str(line)


async def _boot(pilot, app):
    await pilot.pause()


async def _settle(pilot, n: int = 3):
    for _ in range(n):
        await pilot.pause()


async def _select(pilot, app, tid: str):
    app.selected_task_id = tid
    app.refresh_view()
    await pilot.pause()


def _empty_board(tmp_path, name: str = "board.json") -> Board:
    return fx.make_board(tmp_path / name, [], [])


# re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): once an outcome is shown it is a notice in the
# session tray (incP0 LLR-5801.2), so the tray holds a row and the main screen's counter
# shows its `y` part in its own span `#counter` at the row's right end (LLR-5804.2, .3;
# `LLR-5671.2`/`.3` amended). `#statusline` keeps the outcome room beside it:
# `ribbon.outcome_room(W − 2, cells(counter))`. The counter on these boards (no roadblock,
# no notice) is incP0's committed `counter.<w>.forms.n0_m0_rows`.
_P0 = json.loads(
    (fx._REPO / ".dev-flow" / "2026-12-18-batch-01" / "incP0" / "examples"
     / "examples.json").read_text(encoding="utf-8"))
_P2, _P3 = (json.loads((fx._REPO / ".dev-flow" / "2026-12-18-batch-01" / inc / "examples"
                        / "examples.json").read_text(encoding="utf-8"))
            for inc in ("incP2", "incP3"))
_R0A, _R3A = (json.loads((fx._REPO / ".dev-flow" / "2026-12-18-batch-02" / inc / "examples"
                          / "examples.json").read_text(encoding="utf-8"))
              for inc in ("incR0a", "incR3a"))


def _p0_room(key: str) -> int:
    """incP0's outcome room at width `key` beside the counter `y notices` / `y`."""
    room_of = getattr(_ribbon_module(), "outcome_room", None)
    assert callable(room_of), "ribbon.outcome_room is missing (incP0 not built yet)"
    counter = _P0["counter"][key]["forms"]["n0_m0_rows"]
    assert _P0["counter"][key]["content_width"] == ex("widths", key, "content")
    return room_of(ex("widths", key, "content"), views.vis(counter))


def _p0_line(text: str, undo: bool, key: str) -> str:
    """The outcome as `#statusline` paints it at incP0's outcome room (the shipped rule)."""
    return _plain(_format_outcome(text, undo, _p0_room(key)))


# =========================================================================== #
# HLR-5671 — the seat, rows, widths, styles and untouched neighbours
# =========================================================================== #
@pytest.mark.parametrize("size", [(196, 30), (194, 29), (118, 30), (80, 24)])
async def test_TC_6181_LLR_5671_1_status_line_own_row_under_clock(frozen, tmp_path, size):
    """TC-6181 (LLR-5671.1): the status line sits in its own row directly under
    the ribbon clock and above the key bar; the statusbar is 3 rows high."""
    board = _empty_board(tmp_path, f"b{size[0]}.json")
    app = fx.outcome_app(board)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _boot(pilot, app)
        statusbar = app.query_one("#statusbar")
        ribbon = app.query_one("#ribbon")
        statusline = fx.status_widget(app)
        keybar = app.query_one("#keybar")
        assert statusbar.region.height == ex("statusbar", "height_after")
        assert ribbon.region.y < statusline.region.y == ribbon.region.y + 1
        assert keybar.region.y == statusline.region.y + 1
        assert statusline.region.height == 1


@pytest.mark.parametrize("size_key", ["196", "194", "118", "80"])
async def test_TC_6182_LLR_5671_2_content_width_and_height_one(frozen, tmp_path, size_key):
    """TC-6182 (LLR-5671.2): height 1 and one cell of padding each side make the
    content width screen width - 2 (194/192/116/78 from examples.json)."""
    w = ex("widths", size_key, "screen")
    h = 24 if w == 80 else 30
    board = _empty_board(tmp_path, f"w{w}.json")
    app = fx.outcome_app(board)
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await _boot(pilot, app)
        statusline = fx.status_widget(app)
        assert statusline.content_size.width == ex("widths", size_key, "content")
        assert statusline.content_size.height == 1
        assert statusline.region.height == 1


async def test_TC_6183_LLR_5671_3_blank_reserved_row_on_launch(frozen, tmp_path):
    """TC-6183 (LLR-5671.3): on launch at 194x29 the status line is blank, its
    content height is 1, and the viewport holds the examples' 26 rows."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(194, 29), notifications=True) as pilot:
        await _boot(pilot, app)
        statusline = fx.status_widget(app)
        assert fx.status_text(app) == ""
        assert statusline.content_size.height == 1
        assert statusline.region.height == 1
        viewport = app.query_one("#viewport")
        assert viewport.region.height == ex("statusbar", "viewport_rows_after")


async def test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue(frozen, tmp_path):
    """TC-6184 (LLR-5671.4): the outcome is ink #e6edf3, the suffix mut #8b98a5,
    and no span of the status line wears accent/over/soon."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"), undo=True)
        await pilot.pause()
        expected = ex("short", "lines", "118")
        assert fx.status_text(app) == expected
        cells = fx.status_row_cells(app)
        row = "".join(ch for ch, _hx in cells)
        start = row.index(expected)
        colors = ex("colors")
        outcome_len = views.vis(ex("short", "text"))
        suffix = ex("suffix")
        for i, ch in enumerate(expected):
            hx = cells[start + i][1]
            if i < outcome_len:
                assert hx == colors["outcome"], (i, ch, hx)
            else:
                assert hx == colors["suffix"], (i, ch, hx)
        reserved = {colors["accent"], colors["over"], colors["soon"]}
        assert not any(hx in reserved for _ch, hx in cells), cells


async def test_TC_6185_LLR_5671_5_clock_and_keybar_unchanged_at_118(frozen, tmp_path,
                                                                    monkeypatch):
    """TC-6185 (LLR-5671.5): the clock (frozen instant) and the key bar in both
    layers equal examples.json clock/keybar on the post-incS1 tree."""
    fx.freeze_clock(monkeypatch)
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        # the status line is shown: its presence is part of the requirement
        assert fx.status_widget(app).region.height == 1
        ribbon = app.query_one("#ribbon")
        clock_plain = fx._render_plain(ribbon)
        assert clock_plain == ex("clock", "plain")
        assert views.vis(clock_plain) == ex("clock", "width_cells")
        keybar = app.query_one("#keybar")
        content = ex("widths", "118", "content")
        assert fx._render_plain(keybar) == ex("keybar", "primary")
        assert keymap.key_bar_plain(content, "swimlanes", "primary") == ex("keybar", "primary")
        assert keymap.key_bar_plain(content, "swimlanes", "more") == ex("keybar", "more")
        await pilot.press("semicolon")
        await pilot.pause()
        assert fx._render_plain(keybar) == ex("keybar", "more")


# =========================================================================== #
# HLR-5672 — say_outcome
# =========================================================================== #
async def test_TC_6186_LLR_5672_1_say_outcome_appends_suffix(frozen, tmp_path):
    """TC-6186 (LLR-5672.1): say_outcome(text) draws text then ` · u undo`."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        assert fx.status_text(app) == ex("short", "lines", "118")
        assert fx.status_text(app).count(ex("suffix")) == 1
        _say_outcome(app, ex("short", "text"), undo=True)
        await pilot.pause()
        assert fx.status_text(app) == ex("short", "lines", "118")


async def test_TC_6187_LLR_5672_2_say_outcome_no_undo_has_no_suffix(frozen, tmp_path):
    """TC-6187 (LLR-5672.2): say_outcome(text, undo=False) shows text alone."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("outcomes", "undo_single"), undo=False)
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "undo_single")
        assert ex("suffix") not in fx.status_text(app)


async def test_TC_6188_LLR_5672_3_say_outcome_replaces_previous(frozen, tmp_path):
    """TC-6188 (LLR-5672.3): a second outcome replaces the first completely."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        first = ex("outcomes", "phase_kept")
        second = ex("outcomes", "phase_counted")
        _say_outcome(app, first)
        await pilot.pause()
        _say_outcome(app, second)
        await pilot.pause()
        assert fx.status_text(app) == second + ex("suffix")
        assert first not in fx.status_text(app)
        assert fx.status_text(app).count(ex("suffix")) == 1


async def test_TC_6189_LLR_5672_4_say_outcome_never_posts_toast(frozen, tmp_path):
    """TC-6189 (LLR-5672.4): say_outcome creates no Textual toast."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        await pilot.pause()
        before = fx.toast_texts(app)
        text = ex("short", "text")
        _say_outcome(app, text)
        await pilot.pause()
        assert fx.status_text(app) == ex("short", "lines", "118")
        assert fx.toast_texts(app) == before
        assert not any(text in t for t in fx.toast_texts(app))


async def test_TC_6216_LLR_5672_5_incS1_outcome_seat_one_suffix_no_toast(frozen, tmp_path):
    """TC-6216 (LLR-5672.5): incS1's `_outcome(text, undo)` seat now draws the
    message on the status line with exactly one ` · u undo` and no Toast."""
    incs1_path = (fx._REPO / ".dev-flow" / "2026-12-17-batch-02" / "incS1"
                  / "examples" / "examples.json")
    import json
    incs1 = json.loads(incs1_path.read_text(encoding="utf-8"))
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    messages = [
        incs1["toasts"]["clear_due"],
        incs1["toasts"]["direct_due_today"],
        incs1["week"]["week_later"]["toast_118"],
    ]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        outcome = getattr(app, "_outcome", None)
        assert callable(outcome), "TaskboardApp._outcome seat is missing"
        for final in messages:
            message = final.removesuffix(ex("suffix"))
            app.clear_notifications()
            await pilot.pause()
            outcome(message, True)
            await pilot.pause()
            # re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): beside the counter's `y notices`
            # span the outcome room is 105 at 118, not 107, so the 106-cell week line is
            # cut by the shipped rule; the two short ones read as before
            assert fx.status_text(app) == _p0_line(message, True, "118")
            assert fx.status_text(app).count(ex("suffix")) == 1
            assert not any(final in t for t in fx.toast_texts(app))
            assert not any(str(n.message) == final for n in app._notifications)


# =========================================================================== #
# HLR-5673 — lifetime and clearing
# =========================================================================== #
async def test_TC_6190_LLR_5673_1_outcome_persists_across_keys_and_ticks(frozen, tmp_path):
    """TC-6190 (LLR-5673.1): cursor moves, a view change and more than 10 s of
    ticks leave the outcome unchanged."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        line = ex("short", "lines", "118")
        assert fx.status_text(app) == line
        await pilot.press("right")
        await pilot.pause()
        assert fx.status_text(app) == line
        await pilot.press("down")
        await pilot.pause()
        assert fx.status_text(app) == line
        await pilot.press("4")
        await pilot.pause()
        assert fx.status_text(app) == line
        await pilot.pause(10.5)
        assert fx.status_text(app) == line


async def test_TC_6191_LLR_5673_2_board_switch_clears_outcome(frozen, tmp_path):
    """TC-6191 (LLR-5673.2): a successful board switch clears the outcome and
    switching back leaves the line blank."""
    pa, _pb, reg = fx.two_board_registry(tmp_path)
    app = fx.outcome_app_registry(pa, reg)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        if type(app.screen).__name__ == "BoardsHome":
            await pilot.press("escape")
            await pilot.pause()
        assert app.board_id == "a"
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        assert fx.status_text(app) == ex("short", "lines", "118")
        app.switch_board("b")
        await pilot.pause()
        assert app.board_id == "b"
        assert fx.status_text(app) == ""
        app.switch_board("a")
        await pilot.pause()
        assert app.board_id == "a"
        assert fx.status_text(app) == ""


async def test_TC_6217_LLR_5673_2_failed_switch_restores_outcome(frozen, tmp_path,
                                                                  monkeypatch):
    """TC-6217 (LLR-5673.2): a switch whose link migration fails restores the
    previous board with its status line outcome unchanged."""
    pa, _pb, reg = fx.two_board_registry(tmp_path)
    app_module = importlib.import_module("taskboard.app")
    app = fx.outcome_app_registry(pa, reg)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        if type(app.screen).__name__ == "BoardsHome":
            await pilot.press("escape")
            await pilot.pause()
        assert app.board_id == "a"
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        expected = ex("short", "lines", "118")
        assert fx.status_text(app) == expected
        monkeypatch.setattr(app_module, "run_link_migration",
                            lambda board: SimpleNamespace(error="disk full"))
        app.switch_board("b")
        await pilot.pause()
        assert app.board_id == "a"
        assert fx.status_text(app) == expected


async def test_TC_6192_LLR_5673_3_u_replaces_or_clears_outcome(frozen, tmp_path):
    """TC-6192 (LLR-5673.3): `u` replaces the outcome with the undo confirmation
    over a single-task entry, clears it over a cascade, and clears it with a
    notice on an empty stack."""
    # (a) single-task entry -> the undo confirmation, no suffix
    b1 = fx.make_board(tmp_path / "single.json", [Project("Plat", "sky", id="p1")],
                       [Task("Write the migration guide", "p1", "Doing", id="t1")])
    app = fx.outcome_app(b1)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        await pilot.press("t")
        await pilot.pause()
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "undo_single")
        assert ex("suffix") not in fx.status_text(app)
    # (b) cascade entry -> the line is blank
    b2 = fx.cascade_board(tmp_path / "cascade.json")
    app = fx.outcome_app(b2)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        await pilot.press("+")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "cascade", "line")
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ""
    # (c) empty stack -> blank line, `Nothing to undo.` a notice
    b3 = _empty_board(tmp_path, "empty.json")
    app = fx.outcome_app(b3)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ""
        assert any("Nothing to undo." in t for t in fx.notification_texts(app))


# =========================================================================== #
# HLR-5674 — what stays a notice
# =========================================================================== #
async def test_TC_6193_LLR_5674_1_warning_and_error_stay_notices(frozen, tmp_path):
    """TC-6193 (LLR-5674.1): a warning refusal and a failed-write error are
    Toasts with their shipped texts, and the status line is unchanged."""
    proj = Project("Web", "sky", id="pw")
    lead = Task("Lead", proj.id, "Doing", id="lead")
    waiter = Task("Waiter", proj.id, "Doing", depends_on=["lead"], id="waiter")
    board = fx.make_board(tmp_path / "board.json", [proj], [lead, waiter])
    refusal = models.archive_refusal(board, lead, "archive")
    assert refusal
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        expected_line = ex("short", "lines", "118")
        await _select(pilot, app, "lead")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("x")
        await pilot.pause()
        assert fx.status_text(app) == expected_line
        notes = [n for n in app._notifications if str(n.message) == refusal]
        assert notes and str(notes[-1].title) == "Links"
        assert notes[-1].severity == "warning" and notes[-1].markup is False
        assert any(refusal in t for t in fx.toast_texts(app))
        # a failed-write error notification
        app.clear_notifications()
        await pilot.pause()
        app._write_report(lambda: (_ for _ in ()).throw(OSError("disk full")),
                          tmp_path)
        await pilot.pause()
        assert fx.status_text(app) == expected_line
        errs = [n for n in app._notifications if n.severity == "error"]
        assert errs and str(errs[-1].title) == "Report"
        assert "Report not (fully) written: disk full" == str(errs[-1].message)
        assert any("Report not (fully) written: disk full" in t
                   for t in fx.toast_texts(app))


async def test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices(
        frozen, tmp_path):
    """TC-6194 (LLR-5674.2): the two information refusals and the Links warning
    refusal stay notices and never land on the status line."""
    # Nothing to undo. (empty stack)
    b1 = _empty_board(tmp_path, "empty.json")
    app = fx.outcome_app(b1)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ""
        notes = [n for n in app._notifications if str(n.message) == "Nothing to undo."]
        assert notes and str(notes[-1].title) == "Undo"
        assert notes[-1].severity == "information" and notes[-1].markup is False
        assert "Nothing to undo." not in fx.status_text(app)
    # m re-applies the last date move — nothing to re-apply
    app = fx.outcome_app(b1)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("m")
        await pilot.pause()
        assert fx.status_text(app) == ""
        notes = [n for n in app._notifications
                 if str(n.message) == "m re-applies the last date move — nothing to re-apply"]
        assert notes and notes[-1].severity == "information"
        assert "m re-applies" not in fx.status_text(app)
    # the Links warning refusal on the chain map
    b3 = fx.link_board(tmp_path / "links.json")
    app = fx.outcome_app(b3)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("6")
        await pilot.pause()
        await _select(pilot, app, "l1")
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        expected_line = ex("short", "lines", "118")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("x")
        await pilot.pause()
        assert fx.status_text(app) == expected_line
        notes = [n for n in app._notifications
                 if str(n.message) == "nothing to remove — the selection waits on no task"]
        assert notes and str(notes[-1].title) == "Links"
        assert notes[-1].severity == "warning"
        assert "nothing to remove" not in fx.status_text(app)


async def test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices(frozen, tmp_path):
    """TC-6195 (LLR-5674.3): the capture view's dump, append and undo outcomes
    stay notices under the Capture title; the main status line is unchanged."""
    proj = Project("Web", "sky", id="pw")
    task = Task("Volume lab fails on WSL", proj.id, "Doing", id="t1")
    board = fx.make_board(tmp_path / "board.json", [proj], [task])
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        main_line = ex("short", "lines", "118")
        assert fx.status_text(app) == main_line
        await pilot.press("n")
        await pilot.pause()
        assert type(app.screen).__name__ == "CaptureView"
        cap = app.screen
        pad = cap.query_one("#cap-pad")
        # dump: a note whose chosen option is the project (no task title match)
        note_dump = "Web rollout plan\nsecond line " + "w" * 40
        pad.text = note_dump
        pad.move_cursor(pad.document.end)
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("alt+d")
        await pilot.pause(0.2)
        assert fx.status_text(app) == main_line
        dump_notice = "Dumped → Web · Main   ·   alt+u undo"
        assert any(str(n.message) == dump_notice for n in app._notifications), \
            [str(n.message) for n in app._notifications]
        assert dump_notice not in fx.status_text(app)
        # append: the note's first line matches the task title
        note_append = "Volume lab fails on WSL\nextra context"
        pad.text = note_append
        pad.move_cursor(pad.document.end)
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("alt+d")
        await pilot.pause(0.2)
        assert fx.status_text(app) == main_line
        lines = len(note_append.split("\n"))
        append_notice = (f"Added to Volume lab fails on WSL · Web — {lines} lines, "
                         "0 links · alt+u undo")
        assert any(str(n.message) == append_notice for n in app._notifications), \
            [str(n.message) for n in app._notifications]
        # undo: alt+u restores the appended note as a notice
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("alt+u")
        await pilot.pause(0.3)
        assert fx.status_text(app) == main_line
        undone = [str(n.message) for n in app._notifications
                  if str(n.message).startswith("Undone: ")]
        assert undone, [str(n.message) for n in app._notifications]
        assert any(n.title == "Capture" for n in app._notifications
                   if str(n.message) == undone[0])


async def test_TC_6196_LLR_5674_4_notices_leave_outcome_unchanged(frozen, tmp_path):
    """TC-6196 (LLR-5674.4): a Ready notice and a warning refusal raised while
    an outcome is shown are Toasts and leave the status line byte-identical."""
    proj = Project("Web", "sky", id="pw")
    blocker = Task("Build component library", proj.id, "Doing", id="b1")
    waiter = Task("Optimize image assets", proj.id, "Backlog",
                  depends_on=["b1"], id="w1")
    board = fx.make_board(tmp_path / "board.json", [proj], [blocker, waiter])
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        before = fx.status_text(app)
        assert before == ex("short", "lines", "118")
        app.clear_notifications()
        await pilot.pause()
        # a Ready notice through the product's own seat (a waiter released)
        waiting = models.waiting_ids(app.board)
        live_blocker = app.board.task_by_id("b1")
        app.board.set_task_phase(live_blocker, app.board.phases[-1])
        app._say_ready(waiting, live_blocker)
        await pilot.pause()
        ready = [n for n in app._notifications if str(n.title) == "Ready"]
        assert ready
        assert fx.status_text(app) == before
        # a warning refusal
        app.clear_notifications()
        await pilot.pause()
        proj2 = app.board.project_by_id("pw")
        lead = Task("Lead", proj2.id, "Doing", id="lead")
        open_waiter = Task("Open waiter", proj2.id, "Doing", depends_on=["lead"],
                           id="ow")
        app.board.tasks += [lead, open_waiter]
        app.selected_task_id = "lead"
        app.refresh_view()
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("x")
        await pilot.pause()
        warnings = [n for n in app._notifications if n.severity == "warning"]
        assert warnings
        assert fx.status_text(app) == before


# =========================================================================== #
# HLR-5675 — width, cut and resize
# =========================================================================== #
async def test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width(frozen, tmp_path):
    """TC-6197 (LLR-5675.1): the short outcome fits whole with no ellipsis at
    196, 194, 118 and 80 columns, on one row."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(196, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for key, (w, h) in zip(["196", "194", "118", "80"],
                               [(196, 30), (194, 30), (118, 30), (80, 24)]):
            if (w, h) != tuple(app.size):
                await pilot.resize_terminal(w, h)
                await pilot.pause()
            expected = ex("short", "lines", key)
            _say_outcome(app, ex("short", "text"))
            await pilot.pause()
            assert fx.status_text(app) == expected
            assert "…" not in fx.status_text(app)
            assert fx.status_widget(app).content_size.height == 1


async def test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width(
        frozen, tmp_path):
    """TC-6198 (LLR-5675.2): an over-long undoable outcome is cut to the outcome
    room with `…`, the suffix ` · u undo` stays whole, at all four widths."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    suffix = ex("suffix")
    async with app.run_test(size=(196, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for key, (w, h) in zip(["196", "194", "118", "80"],
                               [(196, 30), (194, 30), (118, 30), (80, 24)]):
            if (w, h) != tuple(app.size):
                await pilot.resize_terminal(w, h)
                await pilot.pause()
            _say_outcome(app, ex("long", "text"), undo=True)
            await pilot.pause()
            line = fx.status_text(app)
            # re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): cut to the outcome room beside the
            # counter span (incP0 LLR-5804.3; `LLR-5675.2`'s room), not the content width
            assert line == _p0_line(ex("long", "text"), True, key)
            assert views.vis(line) == _p0_room(key)
            assert line.endswith(suffix)
            assert line[:-len(suffix)].endswith("…")
            assert fx.status_widget(app).content_size.height == 1


async def test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width(frozen, tmp_path):
    """TC-6199 (LLR-5675.3): a too-long no-undo outcome is cut to the full
    content width with `…` and adds no suffix."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(196, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for key, (w, h) in zip(["196", "194", "118", "80"],
                               [(196, 30), (194, 30), (118, 30), (80, 24)]):
            if (w, h) != tuple(app.size):
                await pilot.resize_terminal(w, h)
                await pilot.pause()
            _say_outcome(app, ex("long_no_undo", "text"), undo=False)
            await pilot.pause()
            line = fx.status_text(app)
            # re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): an outcome with no undo is kept in
            # the tray too, so the counter's `y` part narrows the room (`LLR-5675.3` amended)
            assert line == _p0_line(ex("long_no_undo", "text"), False, key)
            assert views.vis(line) == _p0_room(key)
            assert line.endswith("…")
            assert ex("suffix") not in line


async def test_TC_6200_LLR_5675_4_resize_redraws_cut(frozen, tmp_path):
    """TC-6200 (LLR-5675.4): an outcome shown at 196 is re-cut at the new width
    on resize to 80 and then 118 without a new outcome."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(196, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("long", "text"), undo=True)
        await pilot.pause()
        # re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): at each width the outcome room beside
        # the counter span (`y notices`, then `y` at 80), not the whole content width
        long_text = ex("long", "text")
        assert fx.status_text(app) == _p0_line(long_text, True, "196")
        await pilot.resize_terminal(80, 24)
        await pilot.pause()
        assert fx.status_text(app) == _p0_line(long_text, True, "80")
        assert views.vis(fx.status_text(app)) == _p0_room("80")
        await pilot.resize_terminal(118, 30)
        await pilot.pause()
        assert fx.status_text(app) == _p0_line(long_text, True, "118")
        assert views.vis(fx.status_text(app)) == _p0_room("118")


async def test_TC_6201_LLR_5675_5_wide_glyph_cells_one_row(frozen, tmp_path):
    """TC-6201 (LLR-5675.5): the CJK outcome is measured in cells at 80 and 118
    columns, never split mid-glyph, on one row."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("wide", "text"), undo=True)
        await pilot.pause()
        line = fx.status_text(app)
        # re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): at 80 the counter's `y` span leaves
        # `LLR-5675.5` incP0 LLR-5804.3's outcome room; still cut in cells, on a glyph
        assert line == _p0_line(ex("wide", "text"), True, "80")
        assert views.vis(line) == _p0_room("80")
        assert fx.status_widget(app).content_size.height == 1
        await pilot.resize_terminal(118, 30)
        await pilot.pause()
        line = fx.status_text(app)
        assert line == ex("wide", "line_118")
        assert views.vis(line) == ex("wide", "cell_width_118")
        assert fx.status_widget(app).content_size.height == 1


@pytest.mark.parametrize("main_timer", ["on_time", "late"])
@pytest.mark.parametrize("change", ["first_outcome", "seven_notices"])
async def test_TC_6201_LLR_5675_5_cut_to_the_room_in_every_frame(frozen, tmp_path, monkeypatch,
                                                                 change, main_timer):
    """TC-6201 (LLR-5675.5, LLR-5804.3; CI windows-latest 2026-12-19, run 50499447644): at 80
    columns the counter span changes width with the outcome (`first_outcome`: the CJK outcome is
    the tray's first row, so `y` appears) or under it (`seven_notices`: seven notices raised
    under the shown outcome, so `7  y`). Every frame the app writes from then on shows the
    status row either as before or as the final one: the outcome cut in cells to the room the
    new counter leaves, ` · u undo` whole, the counter at the end; and `#statusline` reads that
    cut after one pause. `late`: the main screen's update timer does not run (on Windows a
    timer sleeps in a thread pool and can run late), the pilot's own pass is the only layout.
    NC: cut the outcome to `#statusline`'s current width and re-cut it on its `Resize` → the
    first frame holds the old cut in the new room (` · u    y`), and `late` reads the old cut
    (CI: `…工作 don… · u undo`): RED."""
    from tray_fixture import Terminal
    text = ex("wide", "text")
    w, h = 80, 24
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    term = Terminal(app, (w, h))
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await _boot(pilot, app)
        if change == "seven_notices":
            _say_outcome(app, text, undo=True)
            await _settle(pilot)
        if main_timer == "late":
            monkeypatch.setattr(app.screen._update_timer, "resume", lambda: None)
        before = term.frames[-1][h - 2]
        n = len(term.frames)
        if change == "first_outcome":
            _say_outcome(app, text, undo=True)
            counter = _P0["counter"]["80"]["forms"]["n0_m0_rows"]
        else:
            for k in range(7):
                app.notify(f"notice {k}")
            counter = _P0["counter"]["80"]["forms"]["n0_m7"]
        await pilot.pause()
        room = _ribbon_module().outcome_room(ex("widths", "80", "content"), views.vis(counter))
        want = _plain(_format_outcome(text, True, room))
        assert fx.status_text(app) == want
        await _settle(pilot)
        final = " " + want + " " * (room - views.vis(want)) + "  " + counter + " "
        assert views.vis(final) == w
        status_rows = [frame[h - 2] for frame in term.frames[n:]]
        assert status_rows and status_rows[-1] == final, status_rows
        assert all(r in (before, final) for r in status_rows), status_rows


# =========================================================================== #
# HLR-5676 — markup safety and hostile text
# =========================================================================== #
def _span_styles(line):
    styles = []
    for span in getattr(line, "spans", ()):
        styles.append(str(span.style).lower())
    return styles


async def test_TC_6202_LLR_5676_1_markup_literal_no_action(frozen, tmp_path):
    """TC-6202 (LLR-5676.1): bracket/tag-like outcome text is drawn literally,
    with only ink/mut spans, no clickable action and no MarkupError."""
    text = ex("markup", "text")
    line = _format_outcome(text, True, ex("widths", "118", "content"))
    assert _plain(line) == ex("markup", "line")
    colors = ex("colors")
    allowed = {colors["outcome"], colors["suffix"]}
    for span in getattr(line, "spans", ()):
        style = span.style
        s = str(style).lower()
        assert "link" not in s and "click" not in s and "action" not in s, s
        found = [hx for hx in allowed if hx in s]
        assert found, f"span style is not ink/mut: {s!r}"
        link = getattr(style, "link", None)
        meta = getattr(style, "meta", None) or {}
        assert link is None and "click" not in str(meta).lower()
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, text, undo=True)
        await pilot.pause()
        assert fx.status_text(app) == ex("markup", "line")
        assert app.is_running


def test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink():
    """TC-6203 (LLR-5676.2): the package markup census holds with the new
    status-line sink safe and no StatusLine EXEMPT row; the StatusLine
    constructor takes no markup string."""
    import test_markup_census as mc
    cls = _status_line_class()
    params = list(inspect.signature(cls.__init__).parameters)
    assert "text" not in params and "content" not in params, params
    sites = mc._package_census()
    unsafe = [s for s in sites
              if s["kind"] == "sink" and not s["safe"] and mc._key(s) not in mc.EXEMPT]
    assert not unsafe, "Textual sinks fed a markup str:\n" + mc._report(unsafe)
    status_sites = [s for s in sites
                    if s["module"] == "ribbon.py" and "StatusLine" in s["qual"]
                    and s["kind"] == "sink"]
    assert status_sites, "the census sees no StatusLine sink site"
    assert all(s["safe"] for s in status_sites), status_sites
    assert not any(k[0] == "ribbon.py" and "StatusLine" in k[1] for k in mc.EXEMPT)


async def test_TC_6204_LLR_5676_3_controls_and_line_breaks_cleaned(frozen, tmp_path):
    """TC-6204 (LLR-5676.3): controls/C0/C1/DEL are removed, tab/newline become
    one space, and the result stays on one row."""
    raw = ex("control", "raw")
    line = _format_outcome(raw, ex("control", "undo"), ex("widths", "118", "content"))
    assert _plain(line) == ex("control", "cleaned")
    assert _plain(line) == ex("control", "line")
    assert not any(ord(ch) < 32 or ord(ch) == 127 for ch in _plain(line))
    assert _plain(_format_outcome("a\tb", False, 116)) == "a b"
    assert _plain(_format_outcome("a\nb", False, 116)) == "a b"
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, raw, undo=ex("control", "undo"))
        await pilot.pause()
        assert fx.status_text(app) == ex("control", "line")
        assert not any(ord(ch) < 32 or ord(ch) == 127 for ch in fx.status_text(app))
        assert fx.status_widget(app).content_size.height == 1


# =========================================================================== #
# HLR-5677 — every shipped main-screen outcome moved
# =========================================================================== #
async def test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line(frozen, tmp_path):
    """TC-6205 (LLR-5677.1): the solo `+` cascade puts the ladder text without
    `u undo` through say_outcome, appending the suffix after the `m` key."""
    board = fx.cascade_board(tmp_path / "board.json")
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        app.clear_notifications()
        await pilot.pause()
        today = date.fromisoformat(ex("today"))
        plan = models.plan_move(app.board, "t1", 0, 1, "push_delta", today)
        toast = app._cascade_toast(app.board.task_by_id("t1"), plan, 0)
        assert toast == ex("outcomes", "cascade", "text")
        assert "u undo" not in toast
        await pilot.press("+")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "cascade", "line")
        assert fx.status_text(app).endswith(" · m change for this move" + ex("suffix"))
        assert not any("Move" in t for t in fx.toast_texts(app))


async def test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80(frozen, tmp_path):
    """TC-6218 (LLR-5677.1, LLR-701.3 amended): the two-cell-band cascade takes
    the shorter rung (measured against the outcome room) at 118 and 80 columns,
    keeping the full `m change · u undo` tail."""
    for w, h in ((118, 30), (80, 24)):
        key = str(w)
        board = fx.cascade_band_board(tmp_path / f"board-{w}.json")
        app = fx.outcome_app(board)
        async with app.run_test(size=(w, h), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, "bt1")
            app.clear_notifications()
            await pilot.pause()
            await pilot.press("+")
            await pilot.pause()
            band = ex("outcomes", "cascade_band", key)
            assert fx.status_text(app) == band["line"]
            assert views.vis(fx.status_text(app)) == band["line_cells"]
            assert not any("Move" in t for t in fx.toast_texts(app))


async def test_TC_6206_LLR_5677_2_phase_done_outcomes(frozen, tmp_path):
    """TC-6206 (LLR-5677.2): `]` in the gantt says kept/reached on the status
    line and `]` in the grouped kanban says counted in the ✓ rail; no toast."""
    # gantt kept
    b = fx.kept_board(tmp_path / "kept.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("3")
        await pilot.pause()
        await _select(pilot, app, "t1")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("]")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "phase_kept") + ex("suffix")
        assert not any(ex("outcomes", "phase_kept") in t for t in fx.toast_texts(app))
    # gantt reached milestone
    b = fx.reached_board(tmp_path / "reached.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("3")
        await pilot.pause()
        await _select(pilot, app, "m1")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("]")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "phase_reached") + ex("suffix")
        assert not any("reached" in t for t in fx.toast_texts(app))
    # grouped kanban at 80: the done card leaves the nav -> counted in the ✓ rail
    b = fx.counted_board(tmp_path / "counted.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("4")
        await pilot.pause()
        await _select(pilot, app, "t1")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("]")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "phase_counted") + ex("suffix")
        assert not any("counted in the" in t for t in fx.toast_texts(app))


async def test_TC_6207_LLR_5677_3_milestone_toggle_outcomes(frozen, tmp_path):
    """TC-6207 (LLR-5677.3): `M` set, clear, moved-start and late-chip outcomes
    are the exact examples' status-line texts, with no Milestone toast."""
    arms = [
        ("milestone_clear", "2026-12-11", "2026-12-11", True),
        ("milestone_set", "2026-12-11", "2026-12-11", False),
        ("milestone_set_moved", "2026-12-09", "2026-12-11", False),
        ("milestone_set_late", "2026-12-01", "2026-12-03", False),
    ]
    for i, (key, start, due, ms) in enumerate(arms):
        board = fx.milestone_board(tmp_path / f"ms-{i}.json", start=start, due=due,
                                   milestone=ms)
        app = fx.outcome_app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, "m1")
            app.clear_notifications()
            await pilot.pause()
            await pilot.press("M")
            await pilot.pause()
            expected = ex("outcomes", key) + ex("suffix")
            assert fx.status_text(app) == expected
            assert not any("is a milestone" in t or "is a task again" in t
                           for t in fx.toast_texts(app))


async def test_TC_6208_LLR_5677_4_link_add_remove_outcomes(frozen, tmp_path):
    """TC-6208 (LLR-5677.4): link add and remove put the clip40 texts on the
    status line with no Links toast."""
    board = fx.link_board(tmp_path / "links.json")
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        waiter = app.board.task_by_id("l1")
        pred = app.board.task_by_id("c1")
        assert app.link_tasks(waiter, pred) is True
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "link_added") + ex("suffix")
        assert not any("waits on" in t for t in fx.toast_texts(app))
        app.unlink_tasks(waiter, pred)
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "link_removed") + ex("suffix")
        assert not any("no longer waits" in t for t in fx.toast_texts(app))


@pytest.mark.milestone_offer
async def test_TC_6209_LLR_5677_5_migration_and_offer_outcomes(frozen, tmp_path):
    """TC-6209 (LLR-5677.5): link migration (6 and 1 tasks) and the milestone
    offer conversion put their shipped texts on the status line; no toast."""
    links_migrated = ex("outcomes", "links_migrated")
    links_migrated_one = ex("outcomes", "links_migrated_one")
    milestones_converted = ex("outcomes", "milestones_converted")
    # 6-task migration at start-up
    b = fx.legacy_board(tmp_path / "six" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        assert fx.status_text(app) == links_migrated + ex("suffix")
        assert not any("Links migrated" in t for t in fx.toast_texts(app))
    # 1-task migration at start-up
    b = fx.legacy_one_board(tmp_path / "one" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        assert fx.status_text(app) == links_migrated_one + ex("suffix")
        assert not any("Links migrated" in t for t in fx.toast_texts(app))
    # milestone offer conversion
    b = fx.offer_board(tmp_path / "offer" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 40), notifications=True) as pilot:
        await _boot(pilot, app)
        assert type(app.screen).__name__ == "MilestoneOffer"
        app.board.task_by_id("tm5").phase = app.board.phases[-1]
        await pilot.press("enter")
        await pilot.pause()
        assert fx.status_text(app) == milestones_converted + ex("suffix")
        assert not any("Milestones:" in t for t in fx.toast_texts(app))


async def test_TC_6210_LLR_5677_6_no_toast_for_moved_outcomes(frozen, tmp_path):
    """TC-6210 (LLR-5677.6): driving each moved action at 118x30 adds no Toast
    carrying that outcome's text (other notices are allowed)."""
    checks = []
    # cascade
    b = fx.cascade_board(tmp_path / "c.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("+")
        await pilot.pause()
        checks.append(("cascade", ex("outcomes", "cascade", "line"),
                       fx.toast_texts(app)))
    # phase kept
    b = fx.kept_board(tmp_path / "k.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("3")
        await pilot.pause()
        await _select(pilot, app, "t1")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("]")
        await pilot.pause()
        checks.append(("kept", ex("outcomes", "phase_kept") + ex("suffix"),
                       fx.toast_texts(app)))
    # milestone set and clear
    b = fx.milestone_board(tmp_path / "m.json", start="2026-12-11", due="2026-12-11")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "m1")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("M")
        await pilot.pause()
        checks.append(("milestone-set", ex("outcomes", "milestone_set") + ex("suffix"),
                       fx.toast_texts(app)))
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("M")
        await pilot.pause()
        checks.append(("milestone-clear", ex("outcomes", "milestone_clear") + ex("suffix"),
                       fx.toast_texts(app)))
    # link add / remove
    b = fx.link_board(tmp_path / "l.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        waiter, pred = app.board.task_by_id("l1"), app.board.task_by_id("c1")
        app.link_tasks(waiter, pred)
        await pilot.pause()
        checks.append(("link-add", ex("outcomes", "link_added") + ex("suffix"),
                       fx.toast_texts(app)))
        app.clear_notifications()
        await pilot.pause()
        app.unlink_tasks(waiter, pred)
        await pilot.pause()
        checks.append(("link-remove", ex("outcomes", "link_removed") + ex("suffix"),
                       fx.toast_texts(app)))
    # migration at start
    b = fx.legacy_board(tmp_path / "g" / "board.json")
    app = fx.outcome_app(b)
    links_migrated = ex("outcomes", "links_migrated")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        checks.append(("migration", links_migrated + ex("suffix"),
                       fx.toast_texts(app)))
    for name, outcome, toasts in checks:
        assert not any(outcome in t for t in toasts), (name, outcome, toasts)


# =========================================================================== #
# HLR-5678 — what `u` shows after an undo
# =========================================================================== #
@pytest.mark.milestone_offer
async def test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line(frozen, tmp_path):
    """TC-6211 (LLR-5678.1): the single-task, milestone-conversion,
    link-migration and template-insert confirmations land on the status line
    with no suffix and no Undo-titled Toast; E3-S3-7's created-task message
    through the same `_outcome` seat does too."""
    # single-task entry
    b = fx.make_board(tmp_path / "single.json", [Project("Plat", "sky", id="p1")],
                      [Task("Write the migration guide", "p1", "Doing", id="t1")])
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        await pilot.press("t")
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "undo_single")
        assert ex("suffix") not in fx.status_text(app)
        assert not any("Undo" in t for t in fx.toast_texts(app))
        # E3-S3-7: the incS2 quick-add confirmation arrives at the same seat
        outcome = getattr(app, "_outcome", None)
        assert callable(outcome)
        await pilot.press("t")
        await pilot.pause()
        outcome("Undone — Call the bank left the board.", undo=False)
        await pilot.pause()
        assert fx.status_text(app) == "Undone — Call the bank left the board."
        assert ex("suffix") not in fx.status_text(app)
    # milestone conversion entry
    b = fx.offer_board(tmp_path / "offer" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 40), notifications=True) as pilot:
        await _boot(pilot, app)
        assert type(app.screen).__name__ == "MilestoneOffer"
        await pilot.press("enter")
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "undo_milestones")
        assert not any("Undo" in t for t in fx.toast_texts(app))
    # link migration entry
    b = fx.legacy_board(tmp_path / "mig" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "undo_migration")
        assert not any("Undo" in t for t in fx.toast_texts(app))
    # template insert entry (a two-task user template)
    b = fx.template_board(tmp_path / "tpl.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "e1")
        await pilot.press("I")
        await pilot.pause()
        await pilot.press("down", "enter")
        await pilot.pause()
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "undo_template")
        assert ex("suffix") not in fx.status_text(app)
        assert not any("Undo" in t for t in fx.toast_texts(app))


def _outcome_state(app):
    """TC-6220's status line before the failed undo: painted text, stored outcome, room."""
    w = fx.status_widget(app)
    return fx.status_text(app), w.outcome, w.content_size.width


def _same_outcome(app, before) -> None:
    """TC-6220's "status line unchanged", re-baselined (E3-P0-5 / R-E4-B8-8, incP0): the
    failed save's warning is a notice, so the counter gains `1 new` and the outcome room
    beside it narrows; the stored outcome is unchanged and is re-cut by the shipped rule at
    the room it now has, and while the room is the same the painted text is the same."""
    text_before, outcome_before, room_before = before
    w = fx.status_widget(app)
    assert w.outcome == outcome_before
    painted = fx.status_text(app)
    assert painted == _plain(_format_outcome(*outcome_before, w.content_size.width))
    if w.content_size.width == room_before:
        assert painted == text_before


@pytest.mark.milestone_offer
async def test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back(frozen, tmp_path):
    """TC-6220 (LLR-5678.4): a failed save on any other undo branch restores
    the board in memory, re-pushes the entry, leaves selection and status line
    unchanged and warns plain."""
    from contextlib import contextmanager

    def boom(*_args, **_kwargs):
        raise PermissionError(13, "Permission denied")

    @contextmanager
    def fail_saves():
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(Board, "save", boom)
            mp.setattr(Board, "save_atomic", boom)
            mp.setattr(models, "write_atomic", boom)
            yield

    def assert_warning(app):
        notes = [n for n in app._notifications if n.markup is False]
        assert any(n.severity == "warning"
                   and "Could not save the board" in str(n.message)
                   and "Permission denied" in str(n.message)
                   for n in notes), [(str(n.title), str(n.message), n.severity)
                                     for n in app._notifications]

    # single-task entry (pin toggle)
    b = fx.make_board(tmp_path / "single.json", [Project("Plat", "sky", id="p1")],
                      [Task("Write the migration guide", "p1", "Doing", id="t1")])
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        await pilot.press("t")
        await pilot.pause()
        task = app.board.task_by_id("t1")
        assert task.pinned is True
        before = [(t.id, t.pinned, t.phase, t.due_date) for t in app.board.tasks]
        undo_before = list(app._undo_stack)
        status_before = _outcome_state(app)
        selected_before = app.selected_task_id
        app.clear_notifications()
        with fail_saves():
            await pilot.press("u")
            await pilot.pause()
        assert [(t.id, t.pinned, t.phase, t.due_date) for t in app.board.tasks] == before, \
            "the failed single-task undo left the mutation in memory"
        assert len(app._undo_stack) == len(undo_before), \
            "the failed single-task undo consumed its entry"
        assert app.selected_task_id == selected_before
        _same_outcome(app, status_before)
        assert_warning(app)

    # cascade entry
    b = fx.cascade_board(tmp_path / "cascade.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        await pilot.press("+")
        await pilot.pause()
        before = [(t.id, t.start_date, t.due_date) for t in app.board.tasks]
        undo_before = list(app._undo_stack)
        status_before = _outcome_state(app)
        selected_before = app.selected_task_id
        app.clear_notifications()
        with fail_saves():
            await pilot.press("u")
            await pilot.pause()
        assert [(t.id, t.start_date, t.due_date) for t in app.board.tasks] == before, \
            "the failed cascade undo left the restored dates in memory"
        assert len(app._undo_stack) == len(undo_before)
        assert app.selected_task_id == selected_before
        _same_outcome(app, status_before)
        assert_warning(app)

    # milestone-conversion entry
    b = fx.offer_board(tmp_path / "offer" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 40), notifications=True) as pilot:
        await _boot(pilot, app)
        await _settle(pilot)
        assert type(app.screen).__name__ == "MilestoneOffer"
        await pilot.press("enter")
        await pilot.pause()
        await _settle(pilot)
        before = [(t.id, t.milestone, t.start_date, t.due_date) for t in app.board.tasks]
        undo_before = list(app._undo_stack)
        status_before = _outcome_state(app)
        selected_before = app.selected_task_id
        app.clear_notifications()
        with fail_saves():
            await pilot.press("u")
            await pilot.pause()
        assert [(t.id, t.milestone, t.start_date, t.due_date)
                for t in app.board.tasks] == before, \
            "the failed milestone-conversion undo left the restore in memory"
        assert len(app._undo_stack) == len(undo_before)
        assert app.selected_task_id == selected_before
        _same_outcome(app, status_before)
        assert_warning(app)

    # link-migration entry
    b = fx.legacy_board(tmp_path / "mig" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = [(t.id, list(t.depends_on), t.blocked) for t in app.board.tasks]
        undo_before = list(app._undo_stack)
        status_before = _outcome_state(app)
        selected_before = app.selected_task_id
        app.clear_notifications()
        with fail_saves():
            await pilot.press("u")
            await pilot.pause()
        assert [(t.id, list(t.depends_on), t.blocked)
                for t in app.board.tasks] == before, \
            "the failed link-migration undo left the restore in memory"
        assert len(app._undo_stack) == len(undo_before)
        assert app.selected_task_id == selected_before
        _same_outcome(app, status_before)
        assert_warning(app)

    # template-insert entry
    b = fx.template_board(tmp_path / "tpl.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "e1")
        await pilot.press("I")
        await pilot.pause()
        await pilot.press("down", "enter")
        await pilot.pause()
        before = [(t.id, t.title, t.phase) for t in app.board.tasks]
        undo_before = list(app._undo_stack)
        status_before = _outcome_state(app)
        selected_before = app.selected_task_id
        app.clear_notifications()
        with fail_saves():
            await pilot.press("u")
            await pilot.pause()
        assert [(t.id, t.title, t.phase) for t in app.board.tasks] == before, \
            "the failed template-insert undo removed the tasks in memory"
        assert len(app._undo_stack) == len(undo_before)
        assert app.selected_task_id == selected_before
        _same_outcome(app, status_before)
        assert_warning(app)


async def test_TC_6212_LLR_5678_2_cascade_undo_clears_silently(frozen, tmp_path):
    """TC-6212 (LLR-5678.2): pressing `u` after a `+` cascade restores the dates,
    blanks the status line and posts no new toast."""
    board = fx.cascade_board(tmp_path / "board.json")
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t1")
        before = app.board.task_by_id("t1").due_date
        await pilot.press("+")
        await pilot.pause()
        assert fx.status_text(app) == ex("outcomes", "cascade", "line")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id("t1").due_date == before
        assert fx.status_text(app) == ""
        assert fx.notification_texts(app) == []
        assert fx.toast_texts(app) == []


async def test_TC_6213_LLR_5678_3_nothing_to_undo_refusal_stays_notice(frozen, tmp_path):
    """TC-6213 (LLR-5678.3): `u` on an empty stack clears the status line and
    shows `Nothing to undo.` as a notice, not an outcome."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("short", "text"))
        await pilot.pause()
        assert fx.status_text(app) == ex("short", "lines", "118")
        app.clear_notifications()
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert fx.status_text(app) == ""
        notes = [n for n in app._notifications if str(n.message) == "Nothing to undo."]
        assert notes and notes[-1].severity == "information"
        assert notes[-1].markup is False
        assert any("Nothing to undo." in t for t in fx.toast_texts(app))


# =========================================================================== #
# HLR-5679 — Windows Terminal rendering and no key changes
# =========================================================================== #
async def test_TC_6214_LLR_5679_1_no_key_changes_and_bindings(frozen, tmp_path):
    """TC-6214 (LLR-5679.1): app_bindings() equals the post-incS1 snapshot, the
    key bar at 116 equals examples keybar, and the status line has no bindings."""
    content = ex("keybar", "width")
    assert keymap.key_bar_plain(content, "swimlanes", "primary") == ex("keybar", "primary")
    assert keymap.key_bar_plain(content, "swimlanes", "more") == ex("keybar", "more")
    got = [{"keys": b.key, "action": b.action, "label": b.description,
            "priority": b.priority} for b in keymap.app_bindings()]
    # re-baselined (R-E4-B8-8, incP0 LLR-5808.4): the seat gains exactly incP0's `y`
    # Notices row (`keys.new_row`, 73 → 74 rows), right after `S` Standup; the post-incS1
    # snapshot is otherwise unchanged (LLR-5679.1 is scoped to incS3's tree, E3-P0-6)
    new = _P0["keys"]["new_row"]
    y_row = {"keys": new["keys"], "action": new["action"], "label": new["label"],
             "priority": False}
    want = list(ex("bindings"))
    want.insert(next(i for i, b in enumerate(want) if b["action"] == "standup") + 1, y_row)
    # re-baselined (E4-P23-6, the cause of R-E4-B8-22): incP2's `p` row is the Plan
    # (`seat.p`, LLR-5840.6) and incP3's `Q` New project row (`seat.Q`, LLR-5851.2) follows it;
    # the snapshot is otherwise unchanged (LLR-5679.1 is scoped to incS3's tree, E3-P0-6)
    seat = [{"keys": r["keys"], "action": r["action"], "label": r["label"], "priority": False}
            for r in (_P2["seat"]["p"], _P3["seat"]["Q"])]
    at = next(i for i, b in enumerate(want) if b["keys"] == "p")
    assert want[at]["action"] == _P2["seat"]["shipped_p"]["action"]
    want[at:at + 1] = seat
    # re-baselined (integrator ruling R-E4-B9-I2 under R-E4-B9-8, batch 2026-12-18-batch-02
    # incR0a): the seat gains exactly incR0a's `^p Palette` row (`seat_r0a.ctrl_p_row`,
    # LLR-5905.1, a priority binding) right after `B` Boards, and `Q` reads `New project`
    # (`seat_r0a.q_label`, HLR-5851 amended); the snapshot is otherwise unchanged
    # (LLR-5679.1 is scoped to incS3's tree, E3-P0-6)
    cp = _R0A["seat_r0a"]["ctrl_p_row"]
    want.insert(next(i for i, b in enumerate(want) if b["action"] == "boards") + 1,
                {"keys": cp["keys"], "action": cp["action"], "label": cp["label"],
                 "priority": cp["priority"]})
    q = next(b for b in want if b["keys"] == "Q")
    assert q["label"] == _R0A["seat_r0a"]["q_label"]["before"]
    q["label"] = _R0A["seat_r0a"]["q_label"]["after"]
    # re-baselined (R-E5-B9-2, the batch-end corrective pass R-BE-B9-2, under R-E1-B9-8 /
    # R-E1-R3-6, batch 2026-12-18-batch-02 incR3a, LLR-5972.1): the seat gains exactly R3a's
    # palette-only `r Postmortem` row (`seat.row`, not a priority binding) right after
    # `seat.after` (`p` Plan), so `Q` follows it; the snapshot is otherwise unchanged
    # (LLR-5679.1 is scoped to incS3's tree, E3-P0-6)
    r = _R3A["seat"]["row"]
    want.insert(next(i for i, b in enumerate(want) if b["action"] == _R3A["seat"]["after"]) + 1,
                {"keys": r["keys"], "action": r["action"], "label": r["label"], "priority": False})
    # re-baselined (batch 2026-12-22-batch-01 inc11B, LLR-6110.1): `D Project info` sits
    # immediately after `r Postmortem` (`priority=False`), so `Q` follows it.
    want.insert(next(i for i, b in enumerate(want) if b["action"] == "postmortem") + 1,
                {"keys": "D", "action": "project_info", "label": "Project info", "priority": False})
    assert got == want
    assert len(got) == len(ex("bindings")) + 5      # y, Q, ^p, r, and D
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        statusline = fx.status_widget(app)
        cls = type(statusline)
        assert not getattr(cls, "BINDINGS", ()), getattr(cls, "BINDINGS", None)
        assert not list(getattr(statusline, "_bindings", ())), \
            getattr(statusline, "_bindings", None)
        assert fx._render_plain(app.query_one("#keybar")) == ex("keybar", "primary")


async def test_TC_6215_LLR_5679_2_windows_wide_glyph_and_control_one_row(frozen, tmp_path):
    """TC-6215 (LLR-5679.2): at 80 columns the CJK line is 78 cells with `…` as
    its last outcome cell; the control line is `Fix bug now`, no control byte,
    one row."""
    board = _empty_board(tmp_path)
    app = fx.outcome_app(board)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _boot(pilot, app)
        _say_outcome(app, ex("wide", "text"), undo=True)
        await pilot.pause()
        line = fx.status_text(app)
        # re-baselined (R-E3-B8-3, E3-P0-5 / R-E4-B8-8, incP0): the CJK line fills the outcome room
        # beside the counter's `y` span, not the whole 78-cell content width
        assert line == _p0_line(ex("wide", "text"), True, "80")
        assert views.vis(line) == _p0_room("80")
        before_suffix = line[:-len(ex("suffix"))]
        assert before_suffix[-1] == "…"
        assert fx.status_widget(app).content_size.height == 1
        _say_outcome(app, ex("control", "raw"), undo=ex("control", "undo"))
        await pilot.pause()
        assert fx.status_text(app) == ex("control", "line")
        assert not any(ord(ch) < 32 or ord(ch) == 127 for ch in fx.status_text(app))
        assert fx.status_widget(app).content_size.height == 1


async def test_TC_6219_E3_S3_9_width_zero_blank_and_startup_outcome_painted(
        frozen, tmp_path):
    """TC-6219 (E3-S3-9 / LLR-5675, LLR-5671): format_outcome at width <= 0 is a
    blank Text; a start-up `Links migrated` outcome is painted at the real width
    after mount/resize, not left blank or bare-suffix."""
    for width in (0, -1):
        line = _format_outcome("anything", True, width)
        assert _plain(line) == ""
    links_migrated = ex("outcomes", "links_migrated")
    b = fx.legacy_board(tmp_path / "startup" / "board.json")
    app = fx.outcome_app(b)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _boot(pilot, app)
        assert fx.status_text(app) == links_migrated + ex("suffix")
        assert views.vis(fx.status_text(app)) <= ex("widths", "80", "content")
        await pilot.resize_terminal(118, 30)
        await pilot.pause()
        assert fx.status_text(app) == links_migrated + ex("suffix")
