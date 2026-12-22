"""incP0 (batch 2026-12-18-batch-01 · US-5801..5803): the notice tray in the running app.

HLR-5801 every notice kept (AT-5801, TC-6601..6606), HLR-5802 hostile text (AT-5802,
TC-6607..6612), HLR-5803 the toast row (AT-5803, TC-6613..6622), HLR-5804 the counter
(AT-5804, TC-6623..6628, TC-6675); HLR-5805 what "new" means (AT-5805, TC-6629..6632),
HLR-5806 the live groups (AT-5806, TC-6633..6638), HLR-5807 the start notice folded
(AT-5807, TC-6639..6642), HLR-5809 the panel's place (AT-5809, TC-6649..6652); HLR-5810 the
panel's content (AT-5810, TC-6653..6659), HLR-5811 moving in the panel (AT-5811,
TC-6660..6666, TC-6676), HLR-5812 `↵` goes there (AT-5812, TC-6667..6669), HLR-5813 the
refusals (AT-5813, TC-6670..6674). HLR-5808 (`y`) is `test_tray_keys.py`; the pure layer
is `test_tray_model.py`.

Every expected value is read from `incP0/examples/examples.json` (`EX`, `ex`); the fixture
boards are the examples script's own inputs (`tray_fixture`). Every notice goes through the
product's route (`app.notify`, a screen's `notify`, an outcome from a real key or through
`say_outcome`); painted rows are read off the compositor; a row's index is found by its
text in `panel.<size>.rows`, never counted. The toast's 6 s run on the product's
`_tray_clock` seam (`ToastClock`), never on a sleep. Product seams are reached lazily
inside each test, so the file collects on the base tree and each test fails RED alone.
"""
from __future__ import annotations

import ast
import collections
import copy
import importlib
import json
import os
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from tray_fixture import (ACCENT, BOARD_IDS, CARGA_ID, clock_row, counter_text, EX,
                          expected_clock_row, field, fixture_app, frozen, FX, LAYOUT,
                          make_app, need, no_clipboard, notices, NOW, painted, panel,
                          panel_open, panel_rows, PHASES, PORTAL_ID, press, PROJECTS,
                          region_cells, region_rows, replay_session, _REPO, rows, screen_name,
                          seen_rows, SESSION, set_today, settle, single_app, SIZE_IDS, SIZES,
                          snapshot, start, status_content, statusline_text, target_tuple,
                          Terminal, TOAST_SECONDS, toast_rows, ToastClock, toolkit_notes,
                          tray_of, write_board, write_fixture, write_registry)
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

_A1_H = dict(SIZES)
_A1_SRC = EX["toasts"]["links_warning"]["source"]          # the hostile cases' title
_A1_SUFFIX = importlib.import_module("taskboard.ribbon").SUFFIX   # " · u undo", shipped


def _a1_size(w: int) -> tuple[int, int]:
    return (w, _A1_H[w])


def _a1_vis(s: str) -> int:
    from taskboard import views
    return views.vis(s)


def _a1_hex(tone: str) -> str:
    from taskboard import views
    return views.HEX[tone].lower()


def _a1_say(where, case: str) -> None:
    """One of `toasts.*` through the product's `notify` (the app or a screen's)."""
    t = EX["toasts"][case]
    where.notify(t["message"], title=t["source"], severity=t["severity"], markup=t["markup"])


def _a1_hostile(where, key: str, title: str = _A1_SRC) -> None:
    h = EX["hostile"][key]
    where.notify(h["message"], title=title, severity="warning", markup=h["markup"])


async def _a1_boot(pilot, clock: ToastClock) -> None:
    """Past the home, and the start toast (if any) run out on the toast clock: the clock
    row then reads as with no notice."""
    await start(pilot)
    clock.advance(TOAST_SECONDS)
    await clock.tick(pilot)


async def _a1_push(app, pilot, where: str) -> None:
    """`p` → ProjectModal; `B` → the boards home; `e` on Pruebas de carga → TaskModal."""
    if where == "modal":
        await press(pilot, "Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        assert screen_name(app) == "ProjectModal", screen_name(app)
    elif where == "home":
        await press(pilot, "B")
        assert screen_name(app) == "BoardsHome", screen_name(app)
    else:
        app.selected_task_id = CARGA_ID
        app.refresh_view()
        await settle(pilot)
        await press(pilot, "e")
        assert screen_name(app) == "TaskModal", screen_name(app)
    await settle(pilot)


async def _a1_stage_move(app, pilot) -> None:
    """`>` on the gantt on Pruebas de carga (Diseño → Integración): a real outcome."""
    await press(pilot, "3")
    app.jump_to(CARGA_ID)
    await settle(pilot)
    await press(pilot, "greater_than_sign")


async def _a1_phase_to_last(app, pilot) -> None:
    """`]` on the gantt on Pruebas de carga until its last phase. Only the move INTO the
    last phase says an outcome (`<title> done · kept on the gantt`); the ones before it say
    nothing on the shipped tree."""
    await press(pilot, "3")
    app.jump_to(CARGA_ID)
    await settle(pilot)
    task = app.board.task_by_id(CARGA_ID)
    for _ in range(len(PHASES) - 1 - PHASES.index(task.phase)):
        await press(pilot, "right_square_bracket")


def _a1_field_cells(app) -> dict:
    """Every form field of the screen on top, its painted characters per row (styles left
    out: a text cursor's blink restyles a cell between two frames)."""
    from textual.geometry import Region
    grid = painted(app)
    screen = Region(0, 0, *app.size)
    out = {}
    for w in app.screen.query("Input, TextArea"):
        r = w.region.intersection(screen)          # a field scrolled out paints nothing
        out[w.id or repr(w)] = ["".join(c[0] for c in grid[y][r.x:r.x + r.width])
                                for y in range(r.y, r.y + r.height)]
    return out


def _a1_ends(row: str, want: str) -> bool:
    return row.rstrip("\n").endswith(want)


def _a1_toasts(app) -> list:
    return list(app.screen.query("Toast"))


def _a1_standin():
    """A stand-in for P2's Plan seat (I-P0-3 amended): a pushed `Screen` that yields a body,
    then the bottom statusbar `Ribbon` + P0's `StatusRow` + a key row (partial: P2's E5
    runs these cases on `PlanView`)."""
    from textual.containers import Vertical
    from textual.screen import Screen
    from textual.widgets import Static
    from taskboard.ribbon import Ribbon
    status_row = need("taskboard.ribbon", "StatusRow")

    class A1PlanStandIn(Screen):
        DEFAULT_CSS = """
        A1PlanStandIn #a1-body { height: 1fr; }
        A1PlanStandIn #a1-bar { dock: bottom; height: 3; }
        A1PlanStandIn #a1-keys { height: 1; }
        """

        def compose(self):
            yield Static("plan stand-in", id="a1-body")
            with Vertical(id="a1-bar"):
                yield Ribbon()
                yield status_row()
                yield Static("keys", id="a1-keys")

    return A1PlanStandIn()


def _a1_no_controls(s: str) -> bool:
    return not any(ord(ch) < 0x20 or 0x7f <= ord(ch) < 0xa0 for ch in s)


# =========================================================================== #
# HLR-5801 — every notice is kept for the session
# =========================================================================== #
@pytest.mark.parametrize("where", ["main", "modal", "home"])
async def test_TC_6601_LLR_5801_1_notify_is_recorded(tmp_path, frozen, where):
    """TC-6601 (LLR-5801.1): from the main screen, from `ProjectModal` (its own
    `self.notify`) and from the boards home, `notify("x", title="T", severity="error")`,
    a call with no title and no severity, and one with `severity="warning"` each record
    exactly one notice — `error`/`information`/`warning`, source `T`/empty, text `x`, board
    `Desarrollo`, no target, `at` the time of the call — and each still reaches the
    toolkit's list (3/3). NC: record only warnings → the `information` and `error`
    notices are absent: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        if where != "main":
            await _a1_push(app, pilot, "modal" if where == "modal" else "home")
        before, listed = len(notices(app)), len(toolkit_notes(app))
        frozen.set("10:41")
        app.screen.notify("x", title="T", severity="error")
        app.screen.notify("x")
        app.screen.notify("x", severity="warning")
        await settle(pilot)
        got = notices(app)
        assert len(got) == before + 3, [field(n, "text") for n in got]
        assert len(toolkit_notes(app)) == listed + 3
        newest_first = [("warning", ""), ("information", ""), ("error", "T")]
        for n, (sev, src) in zip(got[:3], newest_first):
            assert (field(n, "severity"), field(n, "source"), field(n, "text")) == (sev, src, "x")
            assert field(n, "board") == "Desarrollo"
            assert field(n, "target") is None
            assert field(n, "at").strftime("%H:%M") == "10:41"


@pytest.mark.parametrize("move", ["stage_move", "phase_move", "undo"])
async def test_TC_6602_LLR_5801_2_outcomes_recorded(tmp_path, frozen, move):
    """TC-6602 (LLR-5801.2): `>` on the gantt (a stage move) and `]` into the last phase (a
    phase move) each record one `outcome` notice — empty source, its text the status line's
    outcome text without ` · u undo`, `undo` true; `u` records the undo's outcome with
    `undo` false; none of them reaches the toolkit's list (3/3). NC: record outcomes
    through `notify` → the toolkit list grows: RED; or not at all → the tray lacks them:
    RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        listed = len(toolkit_notes(app))
        if move == "phase_move":
            await _a1_phase_to_last(app, pilot)
        else:
            await _a1_stage_move(app, pilot)
        if move == "undo":
            before = len(notices(app))
            listed = len(toolkit_notes(app))
            await press(pilot, "u")
            assert len(notices(app)) == before + 1
        text, undo = app.query_one("#statusline").outcome
        assert text, "the key said no outcome"
        n = notices(app)[0]
        assert field(n, "severity") == "outcome"
        assert field(n, "source") == ""
        assert field(n, "text") == text
        assert field(n, "undo") is (move != "undo") is undo
        assert len(toolkit_notes(app)) == listed, [str(m.message) for m in toolkit_notes(app)]
        if move == "stage_move":
            assert text + _A1_SUFFIX == ex("status_line", 196, "statusline_render")


@pytest.mark.parametrize("arm", ["task", "entry", "lens"])
async def test_TC_6603_LLR_5801_3_outcome_target(tmp_path, frozen, arm):
    """TC-6603 (LLR-5801.3): a phase move of `Pruebas de carga` records target
    `(<the open board's path>, None, task, t-carga)`; with a stage-gantt entry selected an
    outcome records `(path, <project id>, entry, <entry id>)`; the same phase move inside a
    `#` lens records no target (3/3). NC: take `selected_task_id` inside a lens → a target
    naming a lens row: RED."""
    from pathlib import Path
    app, built = fixture_app(tmp_path)
    dev = built["paths"]["Desarrollo"]
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        if arm == "task":
            await _a1_phase_to_last(app, pilot)
            t = target_tuple(field(notices(app)[0], "target"))
            assert t is not None and Path(t[0]) == dev, t
            assert t[1:] == (None, "task", CARGA_ID), t
        elif arm == "entry":
            await press(pilot, "3")
            silent = ex("live", "silent")[0]
            app.stage_sel = ("entry", silent["project_id"], silent["entry_id"])
            app.refresh_view()
            await settle(pilot)
            sel = app.stage_sel
            assert sel == ("entry", silent["project_id"], silent["entry_id"]), sel
            app.say_outcome("an entry outcome", True)
            await settle(pilot)
            t = target_tuple(field(notices(app)[0], "target"))
            assert t is not None and Path(t[0]) == dev, t
            assert t[1:] == (silent["project_id"], "entry", silent["entry_id"]), t
        else:
            await press(pilot, "3")
            app.enter_lens("*")
            await settle(pilot)
            assert app._lens_on()
            row = next(t for t in app.board.tasks
                       if t.title == app._real_board().task_by_id(CARGA_ID).title)
            app.stage_sel = ("task", row.id)      # the stage gantt's one selection
            app.refresh_view()
            await settle(pilot)
            assert app.selected_task_id == row.id
            before = len(notices(app))
            for _ in range(len(PHASES) - 1 - PHASES.index(row.phase)):
                await press(pilot, "right_square_bracket")
            got = notices(app)
            assert len(got) == before + 1 and field(got[0], "severity") == "outcome"
            assert field(got[0], "target") is None


async def test_TC_6604_LLR_5801_4_toolkit_list_unchanged(tmp_path, frozen):
    """TC-6604 (LLR-5801.4): after `notify("hello [b]world", title="T", severity="warning",
    timeout=6)` the toolkit list gained exactly one notification holding exactly those five
    values (markup on by default) — and the tray holds the notice (the override handed it
    on unchanged) (2/2). NC: stop calling the toolkit → the list does not grow: RED."""
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        listed = len(toolkit_notes(app))
        app.notify("hello [b]world", title="T", severity="warning", timeout=6)
        await settle(pilot)
        got = toolkit_notes(app)
        assert len(got) == listed + 1
        n = got[-1]
        assert (n.message, n.title, n.severity, n.timeout, n.markup) == \
            ("hello [b]world", "T", "warning", 6, True)
        kept = notices(app)[0]
        assert (field(kept, "source"), field(kept, "text")) == ("T", "hello world")


async def test_TC_6604_LLR_5801_4_toast_widget_still_renders(tmp_path, frozen):
    """TC-6604 (LLR-5801.4, `evidence/e1-toast-hidden-probe.txt`): with notifications on,
    the toolkit's `Toast` for the call is still mounted and its `render()` reads
    `T\\nhello world` — while the toast row shows the notice on the clock row (1/1). NC:
    unmount the toolkit's toasts → no Toast to render: RED."""
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        app.notify("hello [b]world", title="T", severity="warning", timeout=6)
        await settle(pilot)
        mine = [t for t in _a1_toasts(app) if t._notification.message == "hello [b]world"]
        assert len(mine) == 1
        assert str(mine[0].render()) == "T\nhello world"
        assert "▌ ! T: hello world" in clock_row(app)


async def test_TC_6605_cap_through_notify(tmp_path, frozen):
    """TC-6605 (LLR-5801.5, pilot arm): 1,001 `notify` calls `n0 … n1000` leave
    `constants.notices_max` (1,000) notices, newest `n1000`, oldest `n1` (1/1). Run with
    the toolkit's toasts off (`notifications=False`) only to keep 1,001 toast widgets out
    of the run; the tray is fed the same. NC: keep every notice → 1,001: RED."""
    cap = EX["constants"]["notices_max"]
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=False) as pilot:
        await start(pilot)
        base = len(notices(app))
        assert base == 0
        for i in range(cap + 1):
            app.notify(f"n{i}", title="Cap", markup=False)
        await settle(pilot)
        got = notices(app)
        assert len(got) == cap
        assert field(got[0], "text") == f"n{cap}"
        assert field(got[-1], "text") == "n1"


async def test_TC_6606_LLR_5801_6_no_file_written(tmp_path, frozen):
    """TC-6606 (LLR-5801.6): after 50 notices, `y`, `↓`, `y`, every file under HOME and
    the boards' folder is byte- and mtime-identical to before the first notice, and no file
    was added (1/1). NC: persist the tray (`~/.taskboard/tray.json`) → a new file: RED."""
    from pathlib import Path
    app, built = fixture_app(tmp_path)
    home = Path.home()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        before = (snapshot(home), snapshot(tmp_path))
        for i in range(50):
            app.notify(f"notice {i}", title="Probe", severity="warning", markup=False)
        await settle(pilot)
        assert len(notices(app)) == 50
        await press(pilot, "y", "down", "y")
        assert (snapshot(home), snapshot(tmp_path)) == before


async def test_TC_6606_LLR_5801_6_a_new_run_starts_empty(tmp_path, frozen):
    """TC-6606 (LLR-5801.6): a second app on the same HOME and boards starts with 0
    notices, and its counter has no `new` part — `counter_fixture.196.start_empty_tray`
    (1/1). NC: load a saved tray → the first run's notices come back: RED."""
    app, built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        for i in range(5):
            app.notify(f"first run {i}", title="Probe", markup=False)
        await settle(pilot)
        assert len(notices(app)) == 5
    again = make_app(built)
    async with again.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        assert notices(again) == []
        assert counter_text(again) == ex("counter_fixture", 196, "start_empty_tray")


async def test_AT_5801_every_notice_is_kept(tmp_path, frozen):
    """AT-5801 (HLR-5801): notices from the main screen, `ProjectModal` and the home, and the
    outcomes of `>`, `]` and `u`, are all in the tray with their fields; the census of
    `notify` calls is `notify_census` (191: 154 + 37, none passing `target`); 1,001
    notices keep 1,000; no file is written; a second app starts empty. NC: record only
    warnings → the information notice is missing: RED."""
    from pathlib import Path
    census = EX["notify_census"]
    total, per_file, target_kw = 0, {}, 0
    for f in census["per_file"]:
        tree = ast.parse((_REPO / "taskboard" / f).read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and n.func.attr == "notify"]
        per_file[f] = len(calls)
        total += len(calls)
        target_kw += sum(any(k.arg == "target" for k in c.keywords) for c in calls)
    # re-baselined (R-E4-B8-6, integrator): the real counts on the built tree — app.py 154
    # less the start-notice call R-E1-P0-1 deletes, plus the override's `super().notify`
    # forward and the one `Notices` refusal site: 155; modals.py 37; total 192 (the shipped
    # 153 + 37 call sites keep their calls, TC-6601); re-baselined again (E4-P23-8, R-E4-B8-6's
    # rule, the P2/P3 integration): incP2/incP3 add 3 `Plan`-titled warnings in app.py
    # (`action_plan`'s refusal, `keep_plan`'s two), each `markup=False`: 158; total 195
    # re-baselined again (integrator ruling R-E4-B9-I4, batch 2026-12-18-batch-02 incR0a, the
    # rule above): incR0a adds 3 `Palette`-titled refusals in app.py (LLR-5903.2/.3), each
    # `markup=False`: 161; total 198
    # re-baselined again (R-E4-B8-6's rule, the R3 integration, batch 2026-12-18-batch-02
    # incR3a, LLR-5970.2-.5, LLR-5972.3, LLR-5982.8): incR3a adds 3 refusal sites in app.py —
    # `action_postmortem`'s and `open_postmortem`'s `Postmortem`-titled warnings and
    # `palette_run`'s over the postmortem (`Palette`), each `markup=False`: 164; total 201
    # re-baselined again (batch 2026-12-22-batch-01 inc11B, LLR-6113.1): inc11B adds 1
    # `Project info`-titled refusal helper in app.py (`action_project_info`, `markup=False`):
    # 165; total 202
    real = {"app.py": census["per_file"]["app.py"] - 1 + 2 + 3 + 3 + 3 + 1,
            "modals.py": census["per_file"]["modals.py"]}
    assert (total, per_file, target_kw) == (sum(real.values()), real,
                                            census["passing_target"])
    app, built = fixture_app(tmp_path)
    home = Path.home()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        before = (snapshot(home), sorted(snapshot(built["root"] / ".taskboard")))
        app.notify("from the main screen", title="Main", markup=False)
        await _a1_push(app, pilot, "modal")
        app.screen.notify("from the modal", title="Modal", severity="warning", markup=False)
        await press(pilot, "escape")
        await _a1_push(app, pilot, "home")
        app.screen.notify("from the home", title="Home", severity="error", markup=False)
        await press(pilot, "escape")
        await settle(pilot)
        got = [(field(n, "severity"), field(n, "source"), field(n, "text")) for n in notices(app)]
        assert got[:3] == [("error", "Home", "from the home"),
                           ("warning", "Modal", "from the modal"),
                           ("information", "Main", "from the main screen")]
        await _a1_stage_move(app, pilot)
        await press(pilot, "u")
        app.jump_to(CARGA_ID)
        await settle(pilot)
        task = app.board.task_by_id(CARGA_ID)
        for _ in range(len(PHASES) - 1 - PHASES.index(task.phase)):
            await press(pilot, "right_square_bracket")
        outs = [n for n in notices(app) if field(n, "severity") == "outcome"]
        assert [field(n, "undo") for n in outs] == [True, False, True]
        assert all(field(n, "source") == "" for n in outs)
        # the keys' own board saves aside, the tray writes nothing: HOME is untouched and the
        # registry's folder gains no file. integrator (E4): compared before the app exits —
        # at exit the shipped presence marker `~/.taskboard/open/<hash>-<token>.json`
        # (batch 2026-10-20-batch-03, `boards.announce`) is removed, which is not the tray's
        assert (snapshot(home), sorted(snapshot(built["root"] / ".taskboard"))) == before
    capped = make_app(built)
    async with capped.run_test(size=(196, 62), notifications=False) as pilot:
        await start(pilot)
        assert notices(capped) == []
        for i in range(EX["constants"]["notices_max"] + 1):
            capped.notify(f"n{i}", markup=False)
        await settle(pilot)
        assert len(notices(capped)) == EX["constants"]["notices_max"]


# =========================================================================== #
# HLR-5802 — hostile notice text is kept and painted literally
# =========================================================================== #
@pytest.mark.parametrize("w", [196, 194, 120, 118, 80], ids=str)
async def test_TC_6607_LLR_5802_1_markup_off_painted(tmp_path, frozen, w):
    """TC-6607 (LLR-5802.1): `hostile.markup_off` through `notify` (markup off) is kept as
    `hostile.markup_off.kept_text` and its painted toast row ends the clock row as
    `hostile.markup_off.toast.<w>` — brackets, backslashes and colons literal, no
    `MarkupError` (1/1 per width). NC: parse the text with Textual's markup →
    `[LINK=http://e]x` raises: RED."""
    h = EX["hostile"]["markup_off"]
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=_a1_size(w), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_hostile(app, "markup_off")
        await settle(pilot)
        assert field(notices(app)[0], "text") == h["kept_text"]
        assert _a1_ends(clock_row(app), h["toast"][str(w)]), clock_row(app)


async def test_TC_6607_LLR_5802_1_hostile_title(tmp_path, frozen):
    """TC-6607 (LLR-5802.1): the title `hostile.title_hostile.title` (`# [b]tag\\n\\x1b`)
    gives the source `hostile.title_hostile.source` and the painted row
    `hostile.title_hostile.toast_196` (1/1). NC: parse the title as markup → `[b]` is
    eaten: RED."""
    h = EX["hostile"]["title_hostile"]
    row = h["toast_196"]
    message = row.split(f"{h['source']}: ", 1)[1].rsplit("  · y ", 1)[0]
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        app.notify(message, title=h["title"], severity="warning", markup=False)
        await settle(pilot)
        n = notices(app)[0]
        assert (field(n, "source"), field(n, "text")) == (h["source"], message)
        assert _a1_ends(clock_row(app), row), clock_row(app)


async def test_TC_6608_LLR_5802_2_markup_on_plain(tmp_path, frozen):
    """TC-6608 (LLR-5802.2): `hostile.markup_on_ok` (`[b]ok[/b] done`, markup on) is kept as
    `ok done` and paints `hostile.markup_on_ok.toast.196` (1/1). NC: keep the raw message →
    `[b]ok[/b] done`: RED."""
    h = EX["hostile"]["markup_on_ok"]
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_hostile(app, "markup_on_ok")
        await settle(pilot)
        assert field(notices(app)[0], "text") == h["kept_text"]
        assert _a1_ends(clock_row(app), h["toast"]["196"]), clock_row(app)


async def test_TC_6609_LLR_5802_3_bad_markup_kept_raw(tmp_path, frozen):
    """TC-6609 (LLR-5802.3): `hostile.markup_on_bad` (markup on, does not parse) is kept as
    its raw text, the app keeps running (no exception at the pilot's exit) and the row paints
    `hostile.markup_on_bad.toast.196` (1/1). NC: let `MarkupError` propagate → the notify
    call raises: RED."""
    h = EX["hostile"]["markup_on_bad"]
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    # R-E4-B8-7 (backlog B8-1): the toolkit's own toast render raises on markup that does
    # not parse, as on base; LLR-5802.3 is scoped to the tray's own rendering, so this
    # arm runs without the toolkit's toast rack (`notifications=False`)
    async with app.run_test(size=(196, 62), notifications=False) as pilot:
        await _a1_boot(pilot, clock)
        _a1_hostile(app, "markup_on_bad")
        await settle(pilot)
        assert field(notices(app)[0], "text") == h["kept_text"] == h["message"]
        assert _a1_ends(clock_row(app), h["toast"]["196"]), clock_row(app)
        await press(pilot, "4")
        assert app.is_running


async def test_TC_6610_LLR_5802_4_only_controls(tmp_path, frozen):
    """TC-6610 (LLR-5802.4): `hostile.only_controls` (`\\x1b\\x07\\r\\n\\t`) is kept as ``
    and its toast row at 80×24 is `hostile.only_controls.toast.80` (the source alone)
    (2/2). NC: keep the newline → the row breaks: RED."""
    h = EX["hostile"]["only_controls"]
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_hostile(app, "only_controls")
        await settle(pilot)
        assert field(notices(app)[0], "text") == h["kept_text"] == ""
        assert _a1_ends(clock_row(app), h["toast"]["80"]), clock_row(app)


async def test_TC_6610_LLR_5802_4_no_control_byte_kept(tmp_path, frozen):
    """TC-6610 (LLR-5802.4): every `hostile.*` message through `notify` is kept as its
    `kept_text`, and no kept text or source holds a C0/C1/DEL byte or a newline (9/9). NC:
    keep the newlines → the report toast has three lines: RED."""
    keys = [k for k, v in EX["hostile"].items() if "message" in v]
    app, _built = single_app(tmp_path)
    # R-E4-B8-7 (backlog B8-1): the toolkit's own toast render raises on markup that does
    # not parse, as on base; LLR-5802.3 is scoped to the tray's own rendering, so this
    # arm runs without the toolkit's toast rack (`notifications=False`)
    async with app.run_test(size=(196, 62), notifications=False) as pilot:
        await start(pilot)
        for k in keys:
            _a1_hostile(app, k, title="Links\r\n\x1b[2J")
        await settle(pilot)
        got = list(reversed(notices(app)[:len(keys)]))
        assert [field(n, "text") for n in got] == [EX["hostile"][k]["kept_text"] for k in keys]
        for n in got:
            assert _a1_no_controls(field(n, "text")) and _a1_no_controls(field(n, "source"))
            # integrator (E4): the one-line form (§ Definitions) drops `\r` and `\x1b` (C0)
            # and joins the lines split at `\n` with ` · ` — `one_line`'s own rule
            assert field(n, "source") == "Links · [2J"


async def test_TC_6611_LLR_5802_5_long_text_cut(tmp_path, frozen):
    """TC-6611 (LLR-5802.5): `hostile.long` (5,000 cells) is kept as
    `hostile.long.kept_cells` (1,000) cells ending `x…`, equal to `hostile.long.kept_text`
    (1/1). NC: keep 5,000 cells: RED."""
    h = EX["hostile"]["long"]
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        _a1_hostile(app, "long")
        await settle(pilot)
        text = field(notices(app)[0], "text")
        assert _a1_vis(text) == h["kept_cells"] == EX["constants"]["notice_text_max"]
        assert text == h["kept_text"] and text.endswith(h["message"][-1] + "…")


async def test_TC_6611_LLR_5802_5_long_title_cut(tmp_path, frozen):
    """TC-6611 (LLR-5802.5, E3-P0-17): a `hostile.long_title.title_cells` (5,000) cell
    title gives a source of `hostile.long_title.source_cells` (1,000) cells ending
    `hostile.long_title.source_tail` (`t…`) (1/1). NC: cut only the text → the source is
    5,000 cells: RED."""
    h = EX["hostile"]["long_title"]
    title = h["source_tail"][0] * h["title_cells"]
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        app.notify("long title", title=title, markup=False)
        await settle(pilot)
        src = field(notices(app)[0], "source")
        assert _a1_vis(src) == h["source_cells"]
        assert src.endswith(h["source_tail"])


@pytest.mark.parametrize("size", [(196, 62), (194, 29), (120, 30), (80, 24)],
                         ids=["196x62", "194x29", "120x30", "80x24"])
async def test_TC_6612_LLR_5802_6_panel_lines_fit(tmp_path, frozen, size):
    """TC-6612 (LLR-5802.6): on the fixture session the open panel's every painted line is
    exactly its content width (`panel.<size>.content_width`) — every `panel.<size>` line is
    that wide, and the painted rows equal `panel.<size>.visible_cursor_0` (1/1 per size).
    NC: cut with `len()` → a wide line overflows its width: RED."""
    w, h = size
    want = ex("panel", f"{w}x{h}")
    cw = want["content_width"]
    assert all(_a1_vis(ln) == cw for ln in want["lines_cursor_0"] + want["lines_cursor_report"])
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        await press(pilot, "y")
        tray = app.query_one("#tray")
        assert tray.content_region.width == cw
        got = region_rows(app, tray)
        assert all(_a1_vis(r) == cw for r in got)
        # integrator (E4): the panel is `H − 3` rows high (LLR-5809.1), so below the
        # visible lines its rows are blank — as `_a3_assert_painted` reads them
        visible = want["visible_cursor_0"]
        assert got[:len(visible)] == visible
        assert all(not r.strip() for r in got[len(visible):]), got[len(visible):]


@pytest.mark.parametrize("size", SIZES, ids=SIZE_IDS)
async def test_AT_5802_hostile_text_paints_literally(tmp_path, frozen, size):
    """AT-5802 (HLR-5802): every `hostile.*` message through `notify` (markup off and on)
    paints its toast row `hostile.<k>.toast.<w>` at the end of the clock row, literally;
    at 196×62 the open panel lists them with their brackets literal; no traceback. NC:
    paint the toast through Textual's markup → `[LINK=http://e]x` raises: RED."""
    w = size[0]
    keys = [k for k, v in EX["hostile"].items() if "toast" in v]
    app, _built = single_app(tmp_path)
    clock = ToastClock(app)
    # R-E4-B8-7 (backlog B8-1): the toolkit's own toast render raises on markup that does
    # not parse, as on base; LLR-5802.3 is scoped to the tray's own rendering, so this
    # arm runs without the toolkit's toast rack (`notifications=False`)
    async with app.run_test(size=size, notifications=False) as pilot:
        await _a1_boot(pilot, clock)
        for k in keys:
            _a1_hostile(app, k)
            await settle(pilot)
            assert _a1_ends(clock_row(app), EX["hostile"][k]["toast"][str(w)]), (k, clock_row(app))
        if w == 196:
            await press(pilot, "y")
            shown = "\n".join(region_rows(app, app.query_one("#tray")))
            assert "[b]bold[/b] [LINK=http://e]x" in shown
            assert EX["hostile"]["markup_on_ok"]["kept_text"] in shown
            assert EX["hostile"]["markup_on_bad"]["kept_text"] in shown


# =========================================================================== #
# HLR-5803 — the toast row
# =========================================================================== #
@pytest.mark.parametrize("size", SIZES, ids=SIZE_IDS)
async def test_TC_6613_LLR_5803_1_toast_on_the_clock_row(tmp_path, frozen, size):
    """TC-6613 (LLR-5803.1): on the main screen a `toasts.links_warning` notice paints the
    clock row (row `toast_seat.<size>.clock_row`) as `toasts.links_warning.painted_clock_row.
    <w>`, its last cell in the last column (1/1 per size). NC: row `H − 1` → the clock row
    stays plain: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_say(app, "links_warning")
        await settle(pilot)
        seat = ex("toast_seat", f"{w}x{h}", "clock_row")
        assert seat == h - 3
        assert rows(app)[seat] == ex("toasts", "links_warning", "painted_clock_row", w)


@pytest.mark.parametrize("w", [196, 80], ids=str)
async def test_TC_6613_LLR_5803_1_short_toast(tmp_path, frozen, w):
    """TC-6613 (LLR-5803.1): `toasts.short_info` paints `toasts.short_info.painted_clock_row.
    <w>` at 196 and 80 (1/1 each). NC: a fixed 60-cell box → the row differs: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=_a1_size(w), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_say(app, "short_info")
        await settle(pilot)
        assert clock_row(app) == ex("toasts", "short_info", "painted_clock_row", w)


@pytest.mark.parametrize("size", [(80, 24), (196, 62)], ids=["80x24", "196x62"])
@pytest.mark.parametrize("where", ["modal", "home", "task_form"])
async def test_TC_6613_LLR_5803_1_on_the_screen_on_top(tmp_path, frozen, where, size):
    """TC-6613 (LLR-5803.1, R-E3-B8-4, E3-P0-1): on `ProjectModal`, on the boards home and on
    the `e` task form, the toast row `toasts.links_warning.rows_off_main.<w>` ends row
    `toast_seat.<size>.last_row` (no `· y` hint), and row `H − 3` and every cell of every
    form field equal the same frame with no notice (6/6). NC: row `H − 3` on every screen
    → the toast covers `TextArea#f-urls` on `e`: RED."""
    w, h = size
    last = ex("toast_seat", f"{w}x{h}", "last_row")
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        await _a1_push(app, pilot, where)
        ref, ref_fields = seen_rows(app), _a1_field_cells(app)
        _a1_say(app, "links_warning")
        await settle(pilot)
        seen = seen_rows(app)
        want = ex("toasts", "links_warning", "rows_off_main", w)
        assert _a1_ends(seen[last], want), seen[last]
        assert seen[h - 3] == ref[h - 3]
        assert _a1_field_cells(app) == ref_fields


async def test_TC_6613_LLR_5803_1_six_seconds(tmp_path, frozen):
    """TC-6613 (LLR-5803.1, E3-P0-12): on the replaced toast clock, at 5.9 s one tick leaves
    the toast row painted, at 6.0 s one tick leaves the clock row as with no notice
    (`clock.plain`) (2/2). NC: keep it 5 s → gone at 5.9 s: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        t0 = clock.t
        _a1_say(app, "links_warning")
        await settle(pilot)
        clock.t = t0 + TOAST_SECONDS - 0.1
        await clock.tick(pilot)
        assert clock_row(app) == ex("toasts", "links_warning", "painted_clock_row", 196)
        clock.t = t0 + TOAST_SECONDS
        await clock.tick(pilot)
        assert clock_row(app) == expected_clock_row(196)


async def test_TC_6613_LLR_5803_1_outcome_no_toast(tmp_path, frozen):
    """TC-6613 (LLR-5803.1): an outcome (`]` into the last phase) is recorded in the tray
    and paints no toast row: the clock row stays `clock.plain` (1/1). The behaviour holds on
    the shipped tree (no toast row exists there); the case is RED on base only through the
    tray seam. NC: toast outcomes too → `▌ ✓ …` on the clock row: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        await _a1_phase_to_last(app, pilot)
        assert field(notices(app)[0], "severity") == "outcome"
        assert clock_row(app) == expected_clock_row(196)


async def test_TC_6613_LLR_5803_1_plan_seat_standin(tmp_path, frozen):
    """TC-6613 (LLR-5803.1, E3-P0-7) — PARTIAL (a stand-in until P2's E5 runs it on
    `PlanView`): on a pushed `Screen` yielding `Ribbon` + `StatusRow` at 196×62 the toast
    row `toasts.links_warning.rows_off_main.196` ends that screen's clock row
    `toast_seat.196x62.clock_row`, with no `· y` hint (1/1). NC: the last row on every
    pushed screen → the Plan's clock row stays plain: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        await app.push_screen(_a1_standin())
        await settle(pilot)
        _a1_say(app, "links_warning")
        await settle(pilot)
        row = rows(app)[ex("toast_seat", "196x62", "clock_row")]
        assert _a1_ends(row, ex("toasts", "links_warning", "rows_off_main", 196)), row
        assert "· y" not in row


async def test_TC_6613_LLR_5803_1_resize_ends_the_row(tmp_path, frozen):
    """TC-6613 (LLR-5803.1, E3-P0-9): a resize 196×62 → 80×24 while the toast row shows
    ends it: row `H − 3` at 80 equals the clock row with no notice, and the notice is still
    in the tray (1/1). NC: keep it across the resize → `▌` on the 80-column clock row:
    RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_say(app, "links_warning")
        await settle(pilot)
        assert "▌" in clock_row(app)
        await pilot.resize_terminal(80, 24)
        await settle(pilot)
        assert clock_row(app) == expected_clock_row(80)
        assert field(notices(app)[0], "text") == EX["toasts"]["links_warning"]["kept_text"]


@pytest.mark.parametrize("before, after", [((80, 24), (196, 62)), ((196, 62), (196, 40))],
                         ids=["wider", "shorter"])
async def test_TC_6613_LLR_5803_1_any_resize_ends_the_row(tmp_path, frozen, before, after):
    """TC-6613 (LLR-5803.1/7, E3-P0-9; E4 mutfix, R-E4-B8-20): any resize while the toast row
    shows ends it — wider (80×24 → 196×62, where a row kept from 80 columns would sit in
    the middle of the wider clock row) and shorter at the same width (196×62 → 196×40,
    where it would still end the row): the clock row after the resize equals the one with
    no notice, and the notice is still in the tray. The 196 → 80 case alone cannot tell:
    the row kept there is pushed off the 80 columns by its 196-column margin. NC: keep it
    across the resize → `▌` on the clock row: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=before, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_say(app, "links_warning")
        await settle(pilot)
        assert "▌" in clock_row(app)
        await pilot.resize_terminal(*after)
        await settle(pilot)
        assert clock_row(app) == expected_clock_row(after[0])
        assert field(notices(app)[0], "text") == EX["toasts"]["links_warning"]["kept_text"]


async def test_TC_6614_LLR_5803_2_empty_text_row(tmp_path, frozen):
    """TC-6614 (LLR-5803.2): an empty message titled `Links` paints `hostile.empty.toast.80`
    (`▌ ! Links  · y `, the source alone) at 80×24 (1/1). NC: `<source>: ` with an empty
    text → a dangling colon: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_hostile(app, "empty")
        await settle(pilot)
        assert _a1_ends(clock_row(app), EX["hostile"]["empty"]["toast"]["80"]), clock_row(app)


def _a1_offer_fixture(tmp_path):
    """The fixture with Desarrollo left unmarked for the one-time milestone offer and holding
    one due-only task (a candidate): its start opens the offer, a start-up modal."""
    built = write_fixture(tmp_path)
    dev = built["paths"]["Desarrollo"]
    data = json.loads(dev.read_text(encoding="utf-8"))
    data["settings"]["migrations"].pop("milestones", None)
    data["tasks"].append({"id": "t-a1-hito", "title": "Hito de entrega",
                          "project_id": data["projects"][0]["id"], "phase": PHASES[1],
                          "due_date": "2026-12-22"})
    dev.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return make_app(built), built


@pytest.mark.parametrize("where", ["modal", "home",
                                   pytest.param("start", marks=pytest.mark.milestone_offer)])
async def test_TC_6614_LLR_5803_2_no_y_hint_off_main(tmp_path, frozen, where):
    """TC-6614 (LLR-5803.2, E3-P0-11): on `ProjectModal` and on the boards home, at 196 and
    80, the toast row is `toasts.links_warning.rows_off_main.<w>` (suffix one space, no `y`
    hint) on the screen's last row; the start toast under a start-up modal (the milestone
    offer) is `start_toast_fixture.row_196_off_main` (2/2 + 2/2 + 1/1). NC: draw the hint on
    `ConfirmModal`, where `y` confirms → the row ends `· y `: RED."""
    if where == "start":
        app, _built = _a1_offer_fixture(tmp_path)
        async with app.run_test(size=(196, 62), notifications=True) as pilot:
            await start(pilot)
            assert screen_name(app) == "MilestoneOffer", screen_name(app)
            last = seen_rows(app)[ex("toast_seat", "196x62", "last_row")]
            assert _a1_ends(last, ex("start_toast_fixture", "row_196_off_main")), last
            assert tray_of(app) is not None and notices(app) == []
        return
    for w in (196, 80):
        app, _built = fixture_app(tmp_path / str(w))
        clock = ToastClock(app)
        async with app.run_test(size=_a1_size(w), notifications=True) as pilot:
            await _a1_boot(pilot, clock)
            await _a1_push(app, pilot, where)
            _a1_say(app, "links_warning")
            await settle(pilot)
            last = seen_rows(app)[ex("toast_seat", f"{w}x{_A1_H[w]}", "last_row")]
            assert _a1_ends(last, ex("toasts", "links_warning", "rows_off_main", w)), last
            assert not _a1_ends(last, "· y ")


async def test_TC_6615_LLR_5803_3_long_cities(tmp_path, frozen):
    """TC-6615 (LLR-5803.3): with the two longest city names (`clock.longest_cities`) set on
    the board's clocks, the toast takes at most `toast_room_longest_cities.<w>` cells at
    the five widths; the Ribbon's text left of it is painted as `clock.longest_plain`, and
    the row itself is `toasts.links_warning.rows.<w>` (whole where it fits, else the room
    is unchanged) (5/5). NC: measure the room from the default cities → the toast covers
    the second city: RED."""
    long_plain = " " + EX["clock"]["longest_plain"]
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        app.board.set_clocks(*EX["clock"]["longest_cities"])
        app._apply_clock_settings()
        await settle(pilot)
        for w, h in SIZES:
            await pilot.resize_terminal(w, h)
            await settle(pilot)
            room = ex("toast_room_longest_cities", w)
            want = ex("toasts", "links_warning", "rows", w)
            assert ex("toast_room", w) == room or _a1_vis(want) <= room   # oracle self-check
            _a1_say(app, "links_warning")
            await settle(pilot)
            row = clock_row(app)
            col = w - _a1_vis(want)
            assert w - col <= room
            assert row == long_plain.ljust(w)[:col] + want, (w, row)


async def test_TC_6615_LLR_5803_3_time_never_covered(tmp_path, frozen):
    """TC-6615 (LLR-5803.3): at the five widths the toast's first column is
    `toast_start_column.<w>` and the local time `12:34:56` stays painted left of it (5/5 +
    1/1). NC: let it reach column 0 at 80 → the time is covered: RED."""
    hhmmss = NOW.strftime("%H:%M:%S")
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        for w, h in SIZES:
            await pilot.resize_terminal(w, h)
            await settle(pilot)
            _a1_say(app, "links_warning")
            await settle(pilot)
            row = clock_row(app)
            col = ex("toast_start_column", w)
            # integrator (E4): `toast_start_column` is the toast room's first column; a row
            # narrower than the room (196, 194) starts right-aligned after it (LLR-5803.1,
            # `painted_clock_row.<w>`), a row that fills the room starts on it (120, 118, 80)
            assert row.index("▌") == w - _a1_vis(ex("toasts", "links_warning", "rows", w)), (w, row)
            assert row.index("▌") >= col, (w, row)
            assert hhmmss in row[:col], (w, row)


@pytest.mark.parametrize("w", [120], ids=str)
async def test_TC_6616_LLR_5803_4_body_cut(tmp_path, frozen, w):
    """TC-6616 (LLR-5803.4): at 120 columns the row is `toasts.links_warning.rows.120` —
    `toast_room.120` cells, the body cut with `…`, the fixed part `  · y ` whole at its
    end (1/1). NC: cut the whole row → the `· y` hint is lost: RED."""
    want = ex("toasts", "links_warning", "rows", w)
    assert _a1_vis(want) == ex("toast_room", w) and want.endswith("…  · y ")
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=_a1_size(w), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_say(app, "links_warning")
        await settle(pilot)
        assert _a1_ends(clock_row(app), want), clock_row(app)


@pytest.mark.parametrize("arm", ["4s", "restart"])
async def test_TC_6617_LLR_5803_5_replaced(tmp_path, frozen, arm):
    """TC-6617 (LLR-5803.5): notice A (`links_warning`) at 0 s and B (`short_info`) at 4 s
    → at 4 s the clock row is B's (`toasts.short_info.painted_clock_row.196`); B's 6 s start
    again: still B's at 9.9 s, the plain clock row at 10 s (3/3). NC: queue B after A → at
    4 s the row is still A's: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        t0 = clock.t
        _a1_say(app, "links_warning")
        await settle(pilot)
        clock.t = t0 + 4
        await clock.tick(pilot)
        _a1_say(app, "short_info")
        await settle(pilot)
        b = ex("toasts", "short_info", "painted_clock_row", 196)
        assert clock_row(app) == b
        if arm == "restart":
            clock.t = t0 + 4 + TOAST_SECONDS - 0.1
            await clock.tick(pilot)
            assert clock_row(app) == b
            clock.t = t0 + 4 + TOAST_SECONDS
            await clock.tick(pilot)
            assert clock_row(app) == expected_clock_row(196)


async def test_TC_6617_LLR_5803_5_one_row_across_the_stack(tmp_path, frozen):
    """TC-6617 (LLR-5803.5, E3-P0-2): a notice on the main screen, then `ProjectModal` and a
    notice raised on it → the composited frame holds exactly one more `▌` row than the
    same frame with no notice — the modal's last row, `toasts.links_warning.rows_off_main.
    196` — and the main clock row under the tint is as with no notice (1/1). NC: one row
    per screen → the main row stays painted under the modal (two `▌`): RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        await _a1_push(app, pilot, "modal")
        ref = seen_rows(app)
        await press(pilot, "escape")
        _a1_say(app, "short_info")
        await settle(pilot)
        assert "▌" in clock_row(app)
        await _a1_push(app, pilot, "modal")
        _a1_say(app.screen, "links_warning")
        await settle(pilot)
        seen = seen_rows(app)
        assert sum("▌" in r for r in seen) == sum("▌" in r for r in ref) + 1
        last = ex("toast_seat", "196x62", "last_row")
        assert _a1_ends(seen[last], ex("toasts", "links_warning", "rows_off_main", 196))
        assert seen[62 - 3] == ref[62 - 3]


@pytest.mark.parametrize("main_timer", ["on_time", "late"])
@pytest.mark.parametrize("size", SIZES, ids=SIZE_IDS)
async def test_TC_6617_LLR_5803_5_one_row_in_every_frame(tmp_path, frozen, size, main_timer,
                                                         monkeypatch):
    """TC-6617 (LLR-5803.5, E3-P0-2; CI windows-latest 2026-12-19, AT-5803 [194x29]): a
    notice on the main screen, `ProjectModal` pushed over it, a notice raised on the modal →
    no frame the app writes from then on holds two toast rows, and the last one holds the
    modal's row, on its last row, alone (5/5 sizes × 2). Where the modal's box leaves the main
    clock row in sight (194, 196) the main row shows under the tint before the notice. `late`:
    the main screen's own update timer does not run after the notice — on Windows a timer
    sleeps in a thread pool, and the toolkit's 5 s toast timers can hold every thread, so it
    can run late — so the main row must leave on the notice's own pass. NC: drop
    the row on the main screen's own timer → `late`: the main row stays beside the modal's;
    `on_time`: the modal's row is written before the main row's cells are: RED both."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    term = Terminal(app, size)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        _a1_say(app, "short_info")
        await settle(pilot)
        await _a1_push(app, pilot, "modal")
        before = toast_rows(term.frames[-1])
        assert before == toast_rows(seen_rows(app)), (before, seen_rows(app))
        if w > 120:
            assert before == [h - 3], before
        if main_timer == "late":
            monkeypatch.setattr(app.screen_stack[0]._update_timer, "resume", lambda: None)
        n = len(term.frames)
        _a1_say(app.screen, "links_warning")
        await settle(pilot)
        after = [toast_rows(frame) for frame in term.frames[n:]]
        assert after, "nothing was written after the modal's notice"
        assert all(len(r) <= 1 for r in after), after
        assert after[-1] == [h - 1], after
        assert _a1_ends(term.frames[-1][h - 1],
                        ex("toasts", "links_warning", "rows_off_main", w)), term.frames[-1][h - 1]
        assert toast_rows(seen_rows(app)) == [h - 1]


def _a1_toast_cells(app, w: int, h: int, row_text: str) -> list[tuple]:
    cells = painted(app)[h - 3]
    return cells[w - _a1_vis(row_text):]


@pytest.mark.parametrize("sev", ["warning", "error", "information", "start"])
async def test_TC_6618_LLR_5803_6_tones(tmp_path, frozen, sev):
    """TC-6618 (LLR-5803.6): the painted toast row's cells: `▌` and the glyph in the
    severity tone (`constants.glyphs.<sev>.hex`; the start toast's `▲`
    `constants.start_glyph.hex`), every cell on `constants.toast_bg`; for the warning the
    source `Links:` in `hd`, the text in `ink`, `·` in `dim`, `y` bold `bright` (4/4). NC:
    paint `y` in the accent → an accent span: RED."""
    await _a1_tones(tmp_path, frozen, sev)


async def _a1_tones(tmp_path, frozen, sev: str) -> None:
    w, h = 196, 62
    case = {"warning": "links_warning", "error": "error_no_title",
            "information": "short_info"}.get(sev)
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        if sev == "start":
            await start(pilot)
            row = ex("start_toast_fixture", "row_196")
            tone = EX["constants"]["start_glyph"]["hex"].lower()
            glyph = EX["constants"]["start_glyph"]["glyph"]
        else:
            await _a1_boot(pilot, clock)
            _a1_say(app, case)
            await settle(pilot)
            row = ex("toasts", case, "rows", w)
            tone = EX["constants"]["glyphs"][sev]["hex"].lower()
            glyph = EX["constants"]["glyphs"][sev]["glyph"]
        assert _a1_ends(clock_row(app), row), clock_row(app)
        cells = _a1_toast_cells(app, w, h, row)
        assert "".join(c[0] for c in cells) == row
        bg = EX["constants"]["toast_bg"].lower()
        assert all(c[2] == bg for c in cells), {c[2] for c in cells}
        assert cells[0][:2] == ("▌", tone)
        assert cells[row.index(glyph)][:2] == (glyph, tone)
        if sev == "warning":
            src = EX["toasts"][case]["source"] + ":"
            i = row.index(src)
            assert {c[1] for c in cells[i:i + len(src)]} == {_a1_hex("hd")}
            text = EX["toasts"][case]["kept_text"]
            j = row.index(text)
            assert {c[1] for c in cells[j:j + len(text)] if c[0] != " "} == {_a1_hex("ink")}
            dot = row.rindex("·")
            assert cells[dot][1] == _a1_hex("dim")
            y = row.rindex("y")
            assert cells[y][:2] == ("y", _a1_hex("bright")) and cells[y][3] is True


async def test_TC_6618_LLR_5803_6_no_accent(tmp_path, frozen):
    """TC-6618 (LLR-5803.6): with each of the five `toasts.*` cases and the start toast
    painted, no cell of the clock row carries the accent `#2dd4bf` (`constants.accent`) as
    its foreground or background (6/6). NC: the prototype's accent `y` → an accent cell:
    RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        assert _a1_ends(clock_row(app), ex("start_toast_fixture", "row_196")), clock_row(app)
        seen = [painted(app)[62 - 3]]
        for case in EX["toasts"]:
            _a1_say(app, case)
            await settle(pilot)
            assert clock_row(app) == ex("toasts", case, "painted_clock_row", 196), case
            seen.append(painted(app)[62 - 3])
        acc = ACCENT.lower()
        assert not any(c[1] == acc or c[2] == acc for row in seen for c in row)


@pytest.mark.parametrize("size", [(196, 62), (80, 24)], ids=["196x62", "80x24"])
async def test_TC_6619_LLR_5803_7_nothing_else_moves(tmp_path, frozen, size):
    """TC-6619 (LLR-5803.7): while the toast row shows, the board region (`H − 3` rows,
    `#viewport`'s height kept), the key bar row, the status row's outcome cells and the clock
    row's cells left of `toast_start_column.<w>` equal the same frame with no notice (2/2).
    The counter's own cells change by design (LLR-5804.5: it counts the notice), so the
    status row is compared left of `#counter`. NC: mount the toast as a docked row in the
    default layer → the board loses a row: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        ref = rows(app)
        _a1_say(app, "links_warning")
        await settle(pilot)
        got = rows(app)
        assert app.query_one("#viewport").region.height == h - 3
        assert got[:h - 3] == ref[:h - 3]
        assert got[h - 1] == ref[h - 1]
        col = ex("toast_start_column", w)
        assert got[h - 3][:col] == ref[h - 3][:col]
        assert got[h - 3] == ex("toasts", "links_warning", "painted_clock_row", w)
        cx = app.query_one("#counter").region.x
        assert got[h - 2][:cx] == ref[h - 2][:cx]


@pytest.mark.parametrize("size", [(80, 24), (196, 62)], ids=["80x24", "196x62"])
@pytest.mark.parametrize("where", ["modal", "home", "task_form"])
async def test_TC_6619_LLR_5803_7_nothing_else_moves_off_main(tmp_path, frozen, where, size):
    """TC-6619 (LLR-5803.7 on the other screens; E4 mutfix, R-E4-B8-20): on `ProjectModal`,
    on the boards home and on the `e` task form the toast row sits on the screen's last row
    (`toast_seat.<size>.last_row`), with no 3-row statusbar under it. While it shows, every
    other row of the screen on top, and that row left of the toast, equal the same frame with
    no notice: the screen's own layout keeps all its rows. As in the main-screen case, the
    main screen's `#counter` cells (seen behind `ProjectModal`) change by design (LLR-5804.5),
    so its row is compared left of `#counter`. NC: mount the toast docked in the default
    layer → the dock takes the last row from the screen's layout and the dialog moves: RED."""
    w, h = size
    last = ex("toast_seat", f"{w}x{h}", "last_row")
    want = ex("toasts", "links_warning", "rows_off_main", w)
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        await _a1_push(app, pilot, where)
        counter = app.screen_stack[0].query_one("#counter")
        ref, cx = rows(app), counter.region.x
        _a1_say(app, "links_warning")
        await settle(pilot)
        got, cx = rows(app), min(cx, counter.region.x)
        assert _a1_ends(got[last], want), got[last]
        others = [y for y in range(h) if y not in (last, h - 2)]
        assert [got[y] for y in others] == [ref[y] for y in others]
        assert got[h - 2][:cx] == ref[h - 2][:cx]
        assert got[last][:-len(want)] == ref[last][:len(got[last]) - len(want)]


async def test_TC_6620_LLR_5803_8_before_any_screen(tmp_path, frozen):
    """TC-6620 (LLR-5803.8): a notice recorded before the app runs (no screen) and the
    registry's load warning raised in `on_mount` (an unreadable `boards.json`) are both in
    the tray, and nothing raises (2/2). NC: query the screen unguarded →
    `ScreenStackError`: RED."""
    built = write_fixture(tmp_path, names=("Desarrollo",))
    built["reg"].write_text("{ not json", encoding="utf-8")
    app = make_app(built)
    app.notify("before any screen", title="Early", markup=False)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        texts = [field(n, "text") for n in notices(app)]
        assert "before any screen" in texts
        assert any(t.startswith("boards.json could not be read") for t in texts), texts
        assert app.is_running


@pytest.mark.parametrize("where", ["main"])
async def test_TC_6621_LLR_5803_9_no_toast_box(tmp_path, frozen, where):
    """TC-6621 (LLR-5803.9): with notifications on, after a notice on the main screen no
    painted row but the toast row holds its message, and every toolkit `Toast` widget
    reports `visible` false (2/2). NC: drop the rule that hides the toolkit's toast → the
    message paints in a box: RED."""
    await _a1_no_box(tmp_path, where)


@pytest.mark.parametrize("where", ["modal", "home"])
async def test_TC_6622_LLR_5803_9_no_toast_box(tmp_path, frozen, where):
    """TC-6622 (LLR-5803.9): the same on `ProjectModal` and on the boards home — the message
    only on the screen's last row (the toast seat), every `Toast` `visible` false (2/2).
    NC: let the toolkit paint its toast → a 60-cell box over the screen: RED."""
    await _a1_no_box(tmp_path, where)


async def _a1_no_box(tmp_path, where: str) -> None:
    w, h = 196, 62
    text = EX["toasts"]["short_info"]["kept_text"]
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        if where != "main":
            await _a1_push(app, pilot, where)
        _a1_say(app, "short_info")
        await settle(pilot)
        seat = h - 3 if where == "main" else ex("toast_seat", f"{w}x{h}", "last_row")
        seen = seen_rows(app)
        assert text in seen[seat]
        assert [i for i, r in enumerate(seen) if text in r] == [seat]
        toasts = _a1_toasts(app)
        assert toasts, "the toolkit's toast is not mounted"
        assert all(t.visible is False for t in toasts)


@pytest.mark.parametrize("size", SIZES, ids=SIZE_IDS)
async def test_AT_5803_one_line_on_the_clock_row(tmp_path, frozen, size):
    """AT-5803 (HLR-5803): a warning paints `toasts.links_warning.painted_clock_row.<w>` and
    nothing above the statusbar changes; it is gone at 6 s on the toast clock; a second
    notice replaces it; on `ProjectModal` the row ends row `H − 1` with no `· y` hint and
    the composited frame holds one more `▌` row than without it; no toolkit toast is
    visible. NC: let the toolkit paint its toast → a box over the board: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a1_boot(pilot, clock)
        ref = rows(app)
        t0 = clock.t
        _a1_say(app, "links_warning")
        await settle(pilot)
        got = rows(app)
        assert got[h - 3] == ex("toasts", "links_warning", "painted_clock_row", w)
        assert got[:h - 3] == ref[:h - 3]
        clock.t = t0 + TOAST_SECONDS
        await clock.tick(pilot)
        assert clock_row(app) == ref[h - 3]
        _a1_say(app, "links_warning")
        await settle(pilot)
        _a1_say(app, "short_info")
        await settle(pilot)
        assert clock_row(app) == ex("toasts", "short_info", "painted_clock_row", w)
        await _a1_push(app, pilot, "modal")
        modal_ref = seen_rows(app)
        _a1_say(app.screen, "links_warning")
        await settle(pilot)
        seen = seen_rows(app)
        assert _a1_ends(seen[h - 1], ex("toasts", "links_warning", "rows_off_main", w))
        # the main screen's row (under the tint in `modal_ref`) ended, the modal's shown.
        # integrator (E4, LLR-5803.5): count toast rows (`▌ <glyph> `), not every `▌` — the
        # modal's own `▐X▌` toggle holds one, and the main row under the tint is hidden
        # wherever the modal's box covers the clock row (118, 80): one toast row paints
        marks = [f"▌ {g['glyph']} " for g in EX["constants"]["glyphs"].values()]
        marks.append(f"▌ {EX['constants']['start_glyph']['glyph']} ")
        assert sum(any(m in r for m in marks) for r in seen) == 1, seen
        assert sum(any(m in r for m in marks) for r in modal_ref) <= 1, modal_ref
        assert all(t.visible is False for t in _a1_toasts(app))


# =========================================================================== #
# HLR-5804 — the counter on the status line
# =========================================================================== #
@pytest.mark.parametrize("size", SIZES, ids=[str(w) for w, _h in SIZES])
async def test_TC_6623_LLR_5804_1_painted_counter(tmp_path, frozen, size):
    """TC-6623 (LLR-5804.1): on the fixture session (N 3, M 7) the counter is drawn in the
    form of its width — `#counter` reads `counter_fixture.<w>.session` and the painted
    status row ends `status_line.<w>.counter` (1/1 per width). NC: one form at every width
    → at 80 it reads `▲ 3 without …`: RED."""
    w, _h = size
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        want = ex("status_line", w, "counter")
        assert want == ex("counter_fixture", w, "session")
        assert counter_text(app) == want
        assert status_content(app).endswith(want), status_content(app)


async def test_TC_6624_LLR_5804_2_empty_and_bare(tmp_path, frozen):
    """TC-6624 (LLR-5804.2): on Comercial alone (no roadblock without follow-up, no notice,
    no row) `#counter` is not displayed and reads `counter.196.forms.n0_m0_empty` (nothing);
    after one outcome (a tray row, seen) it reads `counter.196.forms.n0_m0_rows` (`y
    notices` alone), painted at the end of the status row (2/2). NC: draw `▲ 0 …` → the bare
    form differs: RED."""
    forms = ex("counter", 196, "forms")
    app, _built = single_app(tmp_path, "Comercial")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        ctr = app.query_one("#counter")
        assert not ctr.display
        assert counter_text(app) == forms["n0_m0_empty"] == ""
        assert status_content(app).strip() == ""
        await press(pilot, "4")
        app.selected_task_id = next(t.id for t in app.board.tasks)
        app.refresh_view()
        await settle(pilot)
        await press(pilot, "plus")
        assert field(notices(app)[0], "severity") == "outcome"
        assert counter_text(app) == forms["n0_m0_rows"]
        assert status_content(app).endswith(forms["n0_m0_rows"]), status_content(app)


async def test_TC_6624_LLR_5804_2_no_y_part_off_main(tmp_path, frozen):
    """TC-6624 (LLR-5804.2, E3-P0-11) — PARTIAL (a stand-in until P2's E5 runs it on
    `PlanView`): on a pushed `Screen` yielding `Ribbon` + `StatusRow`, the fixture session's
    counter reads `counter_fixture.196.off_main` — no `y` part (1/1). NC: draw `y notices`
    on the stand-in → it differs: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        scr = _a1_standin()
        await app.push_screen(scr)
        await settle(pilot)
        assert counter_text(app, screen=scr) == ex("counter_fixture", 196, "off_main")


@pytest.mark.parametrize("size", SIZES, ids=[str(w) for w, _h in SIZES])
async def test_TC_6625_LLR_5804_3_status_line(tmp_path, frozen, size):
    """TC-6625 (LLR-5804.3): on the fixture session (its last outcome `Pruebas de carga
    moved to Integración`, undo) the painted status row is `status_line.<w>.line`, and
    `#statusline`'s content width is `status_line.<w>.outcome_room` (1/1 per width). NC:
    give the outcome the whole row → the counter is overwritten: RED."""
    w, _h = size
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert status_content(app) == ex("status_line", w, "line")
        assert app.query_one("#statusline").content_size.width == ex("status_line", w,
                                                                       "outcome_room")
        assert counter_text(app) == ex("status_line", w, "counter")


@pytest.mark.parametrize("w", [120, 80], ids=str)
async def test_TC_6625_LLR_5804_3_long_outcome(tmp_path, frozen, w):
    """TC-6625 (LLR-5804.3): a long outcome beside the counter paints
    `status_line.<w>.line_long` — the outcome cut with `…` at the outcome room, ` · u undo`
    whole, the counter whole at the end (1/1 per width). The long outcome is
    `status_line.196.line_long`'s text (it is whole at 196). NC: cut the counter instead →
    the row differs: RED."""
    long_text = ex("status_line", 196, "line_long").split(_A1_SUFFIX)[0]
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_a1_size(w), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        app.selected_task_id = CARGA_ID
        app.say_outcome(long_text, True)
        await settle(pilot)
        assert status_content(app) == ex("status_line", w, "line_long")


async def test_TC_6625_LLR_5804_3_no_counter(tmp_path, frozen):
    """TC-6625 (LLR-5804.3): with nothing to count (Comercial alone, an empty tray) `#counter`
    is not displayed and an outcome on `#statusline` paints `status_line.<w>.no_counter_line`
    over the whole row at 196 and 80 (2/2). The outcome is put on the shipped `#statusline`
    directly: any outcome through `say_outcome` is itself a tray row, which shows the `y`
    part (see the report's finding). NC: keep the counter's span when it is empty → the
    outcome room shrinks: RED."""
    text = ex("status_line", 196, "statusline_render").split(_A1_SUFFIX)[0]
    app, _built = single_app(tmp_path, "Comercial")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        app.query_one("#statusline").show(text, True)
        await settle(pilot)
        for w in (196, 80):
            await pilot.resize_terminal(*_a1_size(w))
            await settle(pilot)
            assert not app.query_one("#counter").display
            assert status_content(app) == ex("status_line", w, "no_counter_line")
            assert app.query_one("#statusline").region.width == w


@pytest.mark.parametrize("size", [(196, 62), (80, 24)], ids=["196x62", "80x24"])
async def test_TC_6627_LLR_5804_3_no_new_row(tmp_path, frozen, size):
    """TC-6627 (LLR-5804.3): with the counter showing (`counter_fixture.<w>.session`) the
    statusbar is 3 rows and the board region `H − 3` rows; `#counter` sits on the status
    line's own row (`H − 2`) (1/1 per size). NC: give the counter its own row → the board
    loses a row: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert counter_text(app) == ex("counter_fixture", w, "session")
        assert app.query_one("#statusbar").region.height == 3
        assert app.query_one("#viewport").region.height == h - 3
        assert app.query_one("#counter").region.y == h - 2
        assert app.query_one("#statusline").region.y == h - 2


@pytest.mark.parametrize("size", [(196, 62), (80, 24)], ids=["196x62", "80x24"])
async def test_TC_6627_LLR_5804_3_each_row_its_own(tmp_path, frozen, size):
    """TC-6627 (LLR-5804.3/4; E4 mutfix, R-E4-B8-20): with the counter showing, the
    statusbar's three rows stay one each — the clock row `#ribbon` on `H − 3`, the status
    row `#statusrow` (outcome and counter) on `H − 2`, the key bar `#keybar` on `H − 1`, its
    keys painted there. The statusbar's fixed 3 rows absorb a taller status row, so the
    board keeps its rows either way; what is lost is the key bar. NC: give the counter its
    own row (a 2-row status row) → the key bar is pushed out of the statusbar: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert counter_text(app) == ex("counter_fixture", w, "session")
        for wid, y in (("#ribbon", h - 3), ("#statusrow", h - 2), ("#keybar", h - 1)):
            r = app.query_one(wid).region
            assert (r.x, r.y, r.width, r.height) == (0, y, w, 1), (wid, r)
        assert rows(app)[h - 1].strip(), "no key bar on the last row"


@pytest.mark.parametrize("size", SIZES, ids=[str(w) for w, _h in SIZES])
async def test_TC_6625_LLR_5804_3_statusline_keeps_its_text(tmp_path, frozen, size):
    """TC-6625 (LLR-5804.3, R-E3-B8-3): on the fixture session `#statusline.render().plain`
    is `status_line.<w>.statusline_render` (the outcome only), `#statusline` is
    `statusline_width` wide, `#counter`'s region is `counter_span` (x, width) on the same
    row, and `#statusline`'s content width is `outcome_room` (4/4 per width). NC: paint the
    counter inside `#statusline` → its render ends `y notices`: RED."""
    w, _h = size
    want = ex("status_line", w)
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        sl = app.query_one("#statusline")
        assert statusline_text(app) == want["statusline_render"]
        assert sl.region.width == want["statusline_width"]
        ctr = app.query_one("#counter")
        assert {"x": ctr.region.x, "width": ctr.region.width} == want["counter_span"]
        assert sl.content_size.width == want["outcome_room"]


async def test_TC_6626_LLR_5804_4_counter_tones(tmp_path, frozen):
    """TC-6626 (LLR-5804.4): the painted `status_line.196.counter`: `▲ <N>` bold `over`,
    ` without follow-up` `over`, `·` `frame`, `<M> new` bold `bright`, `y` bold `bright`,
    ` notices` `mut`; no cell in the accent or in `soon` (1/1). NC: the `new` part in the
    accent (the prototype's) → an accent cell: RED."""
    want = ex("status_line", 196, "counter")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        ctr = app.query_one("#counter")
        r = ctr.content_region
        cells = painted(app)[r.y][r.x:r.x + r.width]
        assert "".join(c[0] for c in cells) == want
        over, bright, mut, frame = (_a1_hex(t) for t in ("over", "bright", "mut", "frame"))

        def span(s: str, start_at: int = 0):
            i = want.index(s, start_at)
            return [c for c in cells[i:i + len(s)] if c[0] != " "], i

        n_part, _ = span(want.split(" without")[0])
        assert all(c[1] == over and c[3] for c in n_part)
        wo, _ = span(" without follow-up")
        assert all(c[1] == over for c in wo)
        dot, _ = span("·")
        assert all(c[1] == frame for c in dot)
        new_part = want.split(" · ")[1].split("  ")[0]
        m, _ = span(new_part)
        assert all(c[1] == bright and c[3] for c in m)
        y_at = want.rindex("  y") + 2
        assert cells[y_at][:2] == ("y", bright) and cells[y_at][3]
        nt, _ = span(" notices")
        assert all(c[1] == mut for c in nt)
        bad = {ACCENT.lower(), _a1_hex("soon")}
        assert not any(c[1] in bad or c[2] in bad for c in cells)


async def test_TC_6628_LLR_5804_5_repainted_under_a_modal(tmp_path, frozen):
    """TC-6628 (LLR-5804.5): on the fixture session, a notice recorded while `ProjectModal`
    is open → the main screen's status row, painted under the modal, ends
    `counter_fixture.196.under_modal_one_more` before the modal closes (1/1). NC: repaint
    only at the next outcome → it still reads `7 new`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        await _a1_push(app, pilot, "modal")
        app.screen.notify("a notice under the modal", title="Modal", markup=False)
        await settle(pilot)
        assert screen_name(app) == "ProjectModal"
        want = ex("counter_fixture", 196, "under_modal_one_more")
        assert counter_text(app) == want
        assert seen_rows(app)[62 - 2].rstrip().endswith(want)


@pytest.mark.parametrize("arm", ["mount", "notice"])
async def test_TC_6628_LLR_5804_5_plan_seat_standin(tmp_path, frozen, arm):
    """TC-6628 (LLR-5804.5, E3-P0-7) — PARTIAL (a stand-in until P2's E5 runs it on
    `PlanView`): a pushed `Screen` yielding `Ribbon` + `StatusRow` over the fixture session
    paints its counter `counter_fixture.196.off_main` at mount, and
    `counter_fixture.196.off_main_one_more` after a notice recorded while it is on top (2/2).
    NC: repaint only the main screen's counter → the stand-in still reads `7 new`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        scr = _a1_standin()
        await app.push_screen(scr)
        await settle(pilot)
        if arm == "mount":
            assert counter_text(app, screen=scr) == ex("counter_fixture", 196, "off_main")
        else:
            app.notify("a notice on the Plan", title="Plan", markup=False)
            await settle(pilot)
            assert counter_text(app, screen=scr) == ex("counter_fixture", 196,
                                                       "off_main_one_more")


def _a1_stripped_desarrollo() -> list[dict]:
    """Desarrollo's projects with no entry: a board with nothing to count."""
    projs = copy.deepcopy(next(p for n, _f, p, _t in LAYOUT if n == "Desarrollo"))
    for p in projs:
        p.pop("entries", None)
    return projs


async def _a1_bump(app, pilot, deps: bool) -> None:
    """`+` on Pruebas de carga in the kanban (a cascade outcome); with `deps`, two tasks wait
    on it so the ladder's first rung is long."""
    await press(pilot, "4")
    if deps:
        for t in app.board.tasks:
            if t.id != CARGA_ID and t.project_id == app.board.task_by_id(CARGA_ID).project_id:
                t.depends_on = [CARGA_ID]
    app.selected_task_id = CARGA_ID
    app.refresh_view()
    await settle(pilot)
    await press(pilot, "plus")


@pytest.mark.parametrize("w,deps", [(118, True), (80, False)], ids=["118", "80"])
async def test_TC_6675_LLR_5804_6_cascade_fits_beside_the_counter(tmp_path, frozen, w, deps):
    """TC-6675 (LLR-5804.6, E3-P0-5): with the fixture counter showing, a `+` cascade's
    `#statusline` text is the ladder's own rung at `status_line.<w>.ladder_room` followed
    by ` · u undo`, never cut again by `format_outcome`. The rung is the one the shipped
    ladder picks with no counter at a screen `ladder_room + 11` wide (LLR-5804.6's
    `no_counter_ladder_room`, `W − 11`), read from that run's kept outcome (2/2). NC: keep
    `screen width − 11` → at 118 the ladder sizes the text to 107 cells and the formatter
    cuts it with `…` at 83: RED."""
    want = ex("status_line", w)
    room = want["ladder_room"]
    assert room == want["outcome_room"] - len(_A1_SUFFIX)
    ref_w = room + 11
    assert ex("status_line", w, "no_counter_ladder_room") == w - 11      # the shipped rule
    ref_app, _ = single_app(tmp_path / "ref", projects={"Desarrollo": _a1_stripped_desarrollo()})
    async with ref_app.run_test(size=(ref_w, _A1_H[w]), notifications=True) as pilot:
        await start(pilot)
        assert notices(ref_app) == []
        await _a1_bump(ref_app, pilot, deps)
        rung = field(notices(ref_app)[0], "text")
    assert _a1_vis(rung) <= room
    app, _built = fixture_app(tmp_path / "app")
    async with app.run_test(size=_a1_size(w), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert counter_text(app) == want["counter"]
        await _a1_bump(app, pilot, deps)
        assert statusline_text(app) == rung + _A1_SUFFIX


@pytest.mark.parametrize("size", SIZES, ids=SIZE_IDS)
async def test_AT_5804_the_counter_on_the_status_line(tmp_path, frozen, size):
    """AT-5804 (HLR-5804): the fixture's notices (7 new, 3 roadblocks without follow-up),
    then `>` on Pruebas de carga in the gantt, paint `status_line.<w>.line`, with
    `#statusline` rendering only the outcome (`statusline_render`) and `#counter` in its own
    span (`counter_span`); a notice under `ProjectModal` updates the counter to
    `counter_fixture.<w>.under_modal_one_more`. NC: give the statusbar a fourth row → the
    board loses a row: RED."""
    w, h = size
    want = ex("status_line", w)
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen,
                             [n for n in SESSION if n["severity"] != "outcome"])
        await _a1_stage_move(app, pilot)
        assert status_content(app) == want["line"]
        assert statusline_text(app) == want["statusline_render"]
        ctr = app.query_one("#counter")
        assert {"x": ctr.region.x, "width": ctr.region.width} == want["counter_span"]
        assert app.query_one("#viewport").region.height == h - 3
        await _a1_push(app, pilot, "modal")
        app.screen.notify("one more", title="Modal", markup=False)
        await settle(pilot)
        assert counter_text(app) == ex("counter_fixture", w, "under_modal_one_more")


# =========================================================================== #
# PART 2 — HLR-5805, HLR-5806, HLR-5807, HLR-5809
# =========================================================================== #
# --------------------------------------------------------------------------- #
# part-2 helpers
# --------------------------------------------------------------------------- #
def _a2_ex_block(size: str, first: str, stop: str | None) -> list[str]:
    """The lines of `panel.<size>.lines_cursor_0` from the rule naming `first` up to
    (not including) the rule naming `stop` — a group as the oracle paints it."""
    lines = ex("panel", size, "lines_cursor_0")
    i = next(k for k, ln in enumerate(lines) if ln.startswith("──") and first in ln)
    j = next((k for k, ln in enumerate(lines)
              if k > i and stop is not None and ln.startswith("──") and stop in ln),
             len(lines))
    return lines[i:j]


def _a2_has_block(painted: list[str], block: list[str]) -> bool:
    """`block` appears as consecutive painted rows."""
    n = len(block)
    return any(painted[i:i + n] == block for i in range(len(painted) - n + 1))


def _a2_g1_block(size: str = "196x62") -> list[str]:
    return _a2_ex_block(size, "WITHOUT FOLLOW-UP", "FOLLOW-UP DUE TODAY")


def _a2_g2_block(size: str = "196x62") -> list[str]:
    return _a2_ex_block(size, "FOLLOW-UP DUE TODAY", "THIS SESSION")


def _a2_bad_rows() -> list[str]:
    return [f"{b['board']}: {b['state']}" for b in EX["live"]["bad"]]


def _a2_unreadable_state() -> str:
    return next(b["state"] for b in EX["live"]["bad"] if b["board"] == "Calidad")


def _a2_marks(app, glyph: str) -> list[str]:
    """The painted panel rows that are roadblock first lines (`▲ ` G1, `◇ ` G2)."""
    return [ln for ln in panel_rows(app) if ln.startswith(glyph + " ")]


def _a2_ex_marks(glyph: str, size: str = "196x62") -> list[str]:
    return [ln for ln in ex("panel", size, "lines_cursor_0") if ln.startswith(glyph + " ")]


def _a2_text_of(entry_id: str) -> str:
    rows_ = EX["live"]["silent"] + EX["live"]["due_today"]
    return next(r["text"] for r in rows_ if r["entry_id"] == entry_id)


def _a2_board_width(app) -> int:
    return app.query_one("#board").region.width


def _a2_statusbar_whole(app) -> None:
    w, h = app.size
    sb = app.query_one("#statusbar").region
    assert (sb.x, sb.y, sb.width, sb.height) == (0, h - 3, w, 3), sb


def _a2_geometry(app, key: str) -> None:
    """The open panel's place against `panel_geometry.<key>` (x, width, height above the
    statusbar, content width), the board view's width and the statusbar whole."""
    g = ex("panel_geometry", key)
    assert panel_open(app), "the panel is not open"
    p = panel(app)
    r = p.region
    assert (r.x, r.y, r.width, r.height) == (g["panel_x"], 0, g["panel_width"], g["height"]), \
        (key, r, g)
    assert p.content_region.width == g["content_width"], (key, p.content_region, g)
    assert _a2_board_width(app) == g["board_view_width"], (key, _a2_board_width(app), g)
    _a2_statusbar_whole(app)


def _a2_read_spy(monkeypatch) -> list[str]:
    """Every call of incG4's no-write read (`read_board_quiet`), by path, as the app and
    — once it exists — `taskboard.tray` reach it."""
    calls: list[str] = []
    app_mod = importlib.import_module("taskboard.app")
    real = app_mod.read_board_quiet

    def spy(path, *a, **k):
        calls.append(str(Path(path)))
        return real(path, *a, **k)

    monkeypatch.setattr(app_mod, "read_board_quiet", spy)
    try:
        tray = importlib.import_module("taskboard.tray")
    except ModuleNotFoundError:
        tray = None
    if tray is not None and hasattr(tray, "read_board_quiet"):
        monkeypatch.setattr(tray, "read_board_quiet", spy)
    return calls


def _a2_others(built: dict, open_name: str) -> list[str]:
    return [str(Path(p)) for name, p in built["paths"].items() if name != open_name]


async def _a2_followup_on_e1(pilot) -> None:
    """`E` on the gantt with Portal Acme's roadblock `e1` selected: a follow-up line with
    a next date (`next mon`, Mon Dec 21), logged with `enter` (incG2's strip grammar)."""
    app = pilot.app
    await press(pilot, "3")
    app.stage_sel = ("entry", PORTAL_ID, "e1")
    app.refresh_view()
    await settle(pilot)
    await press(pilot, "E")
    assert app._when_strip is not None, "the E strip did not open"
    await pilot.press(*list("Llame al proveedor next mon"))
    await settle(pilot)
    await press(pilot, "enter")
    await settle(pilot)


async def _a2_switch_to(pilot, built: dict, name: str) -> None:
    """`B`, then the home's cursor from Desarrollo onto `name` (registry order, the home
    starting on the open board), then `enter`."""
    app = pilot.app
    names = [n for _bid, n, _c, _p in built["entries"]]
    await press(pilot, "B")
    assert screen_name(app) == "BoardsHome"
    steps = names.index(name) - names.index("Desarrollo")
    await press(pilot, *(["right"] * steps), "enter")
    await settle(pilot)
    assert app.board_id == BOARD_IDS[name], (app.board_id, name)


# =========================================================================== #
# HLR-5805 — what "new" means
# =========================================================================== #
async def test_AT_5805_new_until_the_panel_opens(tmp_path, frozen):
    """AT-5805 (HLR-5805, LLR-5805.1–.4): the fixture session — 7 notify notices and 2
    outcomes — gives `counter_fixture.196.session` (7 new); `y` clears it to `after_y`;
    a notice raised while the panel is open is recorded seen, so closing leaves `after_y`.
    NC: never mark notices seen → `7 new` stays after `y`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert tray_of(app).unseen() == EX["session"]["new_count"]
        assert counter_text(app) == ex("counter_fixture", 196, "session")
        await press(pilot, "y")
        assert panel_open(app)
        assert counter_text(app) == ex("counter_fixture", 196, "after_y")
        app.notify("its notes were merged into the pad", title="Capture", severity="warning",
                   markup=False)
        await settle(pilot)
        await press(pilot, "y")
        assert not panel_open(app)
        assert tray_of(app).unseen() == 0
        assert counter_text(app) == ex("counter_fixture", 196, "after_y")


async def test_TC_6629_LLR_5805_1_new_count(tmp_path, frozen):
    """TC-6629 (LLR-5805.1): the fixture session (`session.recorded_oldest_first`, 9
    notices of which 2 outcomes) with the panel never opened → `unseen()` is
    `session.new_count` (7) and the counter reads `counter_fixture.196.session`.
    NC: count every notice → 9: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert len(notices(app)) == len(EX["session"]["recorded_oldest_first"])
        assert tray_of(app).unseen() == EX["session"]["new_count"]
        assert counter_text(app) == ex("counter_fixture", 196, "session")


async def test_TC_6629_LLR_5805_1_modal_notice_is_new(tmp_path, frozen):
    """TC-6629 (LLR-5805.1): a notice raised from `ProjectModal` (`p`, a modal's own
    `notify`) counts as new: `unseen()` is `session.new_count` + 1, and back on the main
    screen the counter reads `counter_fixture.196.under_modal_one_more`.
    NC: count only main-screen notices → 7 new: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        await press(pilot, "Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        assert screen_name(app) == "ProjectModal"
        app.screen.notify("A project needs a name.", title="Project", severity="warning",
                          markup=False)
        await settle(pilot)
        assert tray_of(app).unseen() == EX["session"]["new_count"] + 1
        await press(pilot, "escape")
        assert screen_name(app) != "ProjectModal"
        assert counter_text(app) == ex("counter_fixture", 196, "under_modal_one_more")


async def test_TC_6630_LLR_5805_2_outcomes_are_seen(tmp_path, frozen):
    """TC-6630 (LLR-5805.2): 20 moves of `Pruebas de carga` with the panel closed, each
    saying an outcome on the status line, are all kept as `outcome` notices recorded seen,
    and `M` stays `session.new_count`; the counter still reads `counter_fixture.196.session`.
    The moves are `>`/`<` stage moves on the gantt: `]` says an outcome only when a task
    reaches the last phase, a stage move says one every time (the same outcome seat).
    NC: record outcomes unseen → `M` grows by 20: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        outcomes_before = [n for n in notices(app) if field(n, "severity") == "outcome"]
        assert [field(n, "text") for n in reversed(outcomes_before)] == \
            EX["session"]["outcomes_seen_at_record"]
        await press(pilot, "3")
        app.stage_sel = ("task", CARGA_ID)
        app.refresh_view()
        await settle(pilot)
        for i in range(20):
            await press(pilot, "greater_than_sign" if i % 2 == 0 else "less_than_sign")
        outcomes = [n for n in notices(app) if field(n, "severity") == "outcome"]
        assert len(outcomes) == len(outcomes_before) + 20
        assert all(field(n, "seen") for n in outcomes)
        assert tray_of(app).unseen() == EX["session"]["new_count"]
        assert counter_text(app) == ex("counter_fixture", 196, "session")


@pytest.mark.parametrize("case", ["open", "closed", "80"])
async def test_TC_6631_LLR_5805_3_open_marks_seen(tmp_path, frozen, case):
    """TC-6631 (LLR-5805.3): `y` on the fixture session marks every kept notice seen — the
    counter reads `counter_fixture.<w>.after_y` while the panel is open [open], still
    after `y` closes it [closed], and at 80×24 `counter_fixture.80.after_y` both ways [80].
    NC: mark seen on close only → `7 new` while open: RED."""
    w, h = (80, 24) if case == "80" else (196, 62)
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert counter_text(app) == ex("counter_fixture", w, "session")
        await press(pilot, "y")
        assert panel_open(app)
        if case in ("open", "80"):
            assert counter_text(app) == ex("counter_fixture", w, "after_y")
        if case in ("closed", "80"):
            await press(pilot, "y")
            assert not panel_open(app)
            assert counter_text(app) == ex("counter_fixture", w, "after_y")
        assert tray_of(app).unseen() == 0


async def test_TC_6632_LLR_5805_4_seen_while_open(tmp_path, frozen):
    """TC-6632 (LLR-5805.4): a `notify` while the panel is open is the first row of G3
    (`<at> <glyph> <source>  <text>`, `at` the stamp clock's `now`) and is recorded seen:
    after closing, `M` is 0 and the counter reads `counter_fixture.196.after_y`.
    NC: record it unseen → `1 new` after closing: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        await press(pilot, "y")
        assert panel_open(app)
        src, text = "Capture", "its notes were merged into the pad"
        app.notify(text, title=src, severity="warning", markup=False)
        await settle(pilot)
        painted = panel_rows(app)
        rule = next(i for i, ln in enumerate(painted)
                    if ln.startswith("──") and "THIS SESSION" in ln)
        glyph = EX["constants"]["glyphs"]["warning"]["glyph"]
        assert painted[rule + 1].startswith(f"{NOW:%H:%M} {glyph} {src}  {text}"), \
            painted[rule + 1]
        assert field(notices(app)[0], "text") == text and field(notices(app)[0], "seen")
        await press(pilot, "y")
        assert not panel_open(app)
        assert tray_of(app).unseen() == 0
        assert counter_text(app) == ex("counter_fixture", 196, "after_y")


# =========================================================================== #
# HLR-5806 — the live groups across every board
# =========================================================================== #
async def test_AT_5806_live_groups_across_boards(tmp_path, frozen):
    """AT-5806 (HLR-5806, LLR-5806.1–.5): `y` on the fixture paints G1 as
    `panel.196x62.lines_cursor_0` holds it (`live.silent` across Desarrollo and Operación,
    then the bad rows `live.bad`) and G2 (`live.due_today`); after `E` writes a follow-up
    on `e1` the counter's first part is `after_followup_on_e1`'s (`▲ 3` → `▲ 2`), and no
    other board's file changed (`live.files_unchanged`).
    NC: read only the open board → `o-e2` and `g-e1` absent: RED."""
    app, built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        dev = built["paths"]["Desarrollo"].name
        # re-baselined (integrator ruling R-E4-B9-I3, batch 2026-12-18-batch-02 incR1;
        # LLR-5914.1, LLR-5918.1): the follow-up's write appends the open board's records to
        # the `history.jsonl` beside its file; the fixture boards share that folder, so the
        # log is set apart with the open board's own file
        dev_log = str((built["paths"]["Desarrollo"].parent / "history.jsonl").relative_to(
            tmp_path))                                  # `snapshot`'s own key form
        others = {k: v for k, v in snapshot(tmp_path).items()
                  if k.startswith("boards") and not k.endswith(dev) and k != dev_log}
        await replay_session(app, pilot, frozen)
        await press(pilot, "y")
        painted = panel_rows(app)
        assert _a2_has_block(painted, _a2_g1_block()), painted
        assert _a2_has_block(painted, _a2_g2_block()), painted
        assert [ln.rstrip() for ln in painted if ln.rstrip() in _a2_bad_rows()] == _a2_bad_rows()
        await press(pilot, "y")
        before = counter_text(app)
        assert before == ex("counter_fixture", 196, "after_y")
        await _a2_followup_on_e1(pilot)
        want_p1 = ex("counter_fixture", 196, "after_followup_on_e1").split(" · ")[0]
        assert counter_text(app).startswith(want_p1), counter_text(app)
        assert EX["live"]["after_followup_on_e1"]["silent_count"] == \
            EX["live"]["silent_count"] - 1
        after = {k: v for k, v in snapshot(tmp_path).items()
                 if k.startswith("boards") and not k.endswith(dev) and k != dev_log}
        assert EX["live"]["files_unchanged"] is True
        assert after == others


async def test_TC_6633_LLR_5806_1_lens_and_archived(tmp_path, frozen):
    """TC-6633 (LLR-5806.1): Comercial gains an ARCHIVED project holding a silent roadblock;
    behind a `#` lens of every board (`enter_lens("*")`, what the picker's `*` runs) `y`
    still lists exactly `panel.196x62`'s G1 roadblock rows — the real open board read,
    never the lens board (no duplicate rows), the archived project's roadblock left out.
    NC: read `app.board` inside the lens → rows doubled; list archived projects → one more
    `▲` row: RED."""
    E, P, S = FX["E"], FX["P"], FX["S"]
    archived = P("c-old", "Campaña vieja", (S("c9", "Cierre", "2026-11-02", "2026-11-27"),),
                 (E("c-e9", "c9", "roadblock", "2026-11-20", "Factura sin aprobar", "ana",
                    "2026-11-25"),))
    archived["archived"] = True
    app, _built = fixture_app(tmp_path, projects={
        "Comercial": [PROJECTS["CAMPAIGN"], archived]})
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "4")
        app.enter_lens("*")
        await settle(pilot)
        assert app.lens_tag == "*"
        await press(pilot, "y")
        assert panel_open(app)
        assert _a2_marks(app, "▲") == _a2_ex_marks("▲")
        assert not any("Factura sin aprobar" in ln for ln in panel_rows(app))
        assert _a2_marks(app, "◇") == _a2_ex_marks("◇")


async def test_TC_6634_LLR_5806_1_canon_order(tmp_path, frozen):
    """TC-6634 (LLR-5806.1): G1 is painted in the canon order — registry order, then
    project order, then stored entry order — so `e1` (3d, Desarrollo) precedes `o-e2`
    (4d, Operación) although it is less silent; the `▲` rows equal `panel.196x62`'s and
    their texts are `live.silent`'s in order.
    NC: sort G1 by silent days → `o-e2` first: RED."""
    days = [x["silent_days"] for x in EX["live"]["silent"]]
    assert days != sorted(days, reverse=True)        # the oracle is not sorted by silence
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        marks = _a2_marks(app, "▲")
        assert marks == _a2_ex_marks("▲")
        assert [m for m, x in zip(marks, EX["live"]["silent"])
                if m.startswith(f"▲ {x['text']}")] == marks


async def test_TC_6635_LLR_5806_2_g2_rows(tmp_path, frozen):
    """TC-6635 (LLR-5806.2): G2 lists `live.due_today` (`e3`, its follow-up date TODAY):
    the painted panel holds `panel.196x62`'s `FOLLOW-UP DUE TODAY` group, one `◇` row.
    NC: list a roadblock due tomorrow → G2 gains a row: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        painted = panel_rows(app)
        block = _a2_g2_block()
        assert _a2_has_block(painted, block), painted
        assert [ln for ln in painted if ln.startswith("◇ ")] == \
            [ln for ln in block if ln.startswith("◇ ")]
        assert len([ln for ln in block if ln.startswith("◇ ")]) == len(EX["live"]["due_today"])


async def test_TC_6635_LLR_5806_2_day_change(tmp_path, frozen, monkeypatch):
    """TC-6635 (LLR-5806.2, LLR-5806.4): the tick that crosses into 2026-12-19 re-reads
    the groups: `e3` moves to G1 (`live.day_change_2026_12_19`: silent `e1, e3, o-e2, g-e1`,
    G2 empty) and the counter reads `counter_fixture.196.day_change_2026_12_19`.
    NC: read only at start → `▲ 3` stays: RED."""
    day = EX["live"]["day_change_2026_12_19"]
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        set_today(monkeypatch, date(2026, 12, 19))
        app._tick()
        await settle(pilot)
        assert counter_text(app) == ex("counter_fixture", 196, "day_change_2026_12_19")
        await press(pilot, "y")
        marks = _a2_marks(app, "▲")
        assert len(marks) == len(day["silent"]), marks
        for mark, eid in zip(marks, day["silent"]):
            assert mark.startswith(f"▲ {_a2_text_of(eid)}"), (mark, eid)
        assert day["due_today"] == []
        assert _a2_marks(app, "◇") == []
        assert not any(ln.startswith("──") and "FOLLOW-UP DUE TODAY" in ln
                       for ln in panel_rows(app))


async def test_TC_6636_LLR_5806_3_bad_boards_named(tmp_path, frozen):
    """TC-6636 (LLR-5806.3): the unreadable Calidad and the missing Legal are G1 rows
    `live.bad` (`<name>: file unreadable`, `<name>: file missing`), painted after G1's
    roadblock rows and before G2's rule, the readable boards still listed.
    NC: skip bad boards silently → the two rows are absent: RED."""
    app, built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        painted = [ln.rstrip() for ln in panel_rows(app)]
        bad = _a2_bad_rows()
        at = [painted.index(b) for b in bad]
        last_rb = max(i for i, ln in enumerate(painted) if ln.startswith("▲ "))
        g2 = next(i for i, ln in enumerate(painted)
                  if ln.startswith("──") and "FOLLOW-UP DUE TODAY" in ln)
        assert at == sorted(at) and last_rb < at[0] and at[-1] < g2, (at, last_rb, g2)
        assert _a2_has_block(panel_rows(app), _a2_g1_block())
    assert not built["paths"]["Legal"].exists()


@pytest.mark.skipif(os.name != "posix" or (hasattr(os, "geteuid") and os.geteuid() == 0),
                    reason="a mode-000 folder denies reading only to a non-root POSIX user")
async def test_TC_6636_LLR_5806_3_locked_board(tmp_path, frozen):
    """TC-6636 (LLR-5806.3, LLR-2202.2): a registered board `Cerrado` in a mode-000 folder
    reads `Cerrado: file unreadable` (the state `live.bad` gives Calidad), never `file
    missing`, after the other bad rows; the app keeps running.
    NC: take an unreadable path for a missing one → `Cerrado: file missing`: RED."""
    built = write_fixture(tmp_path)
    locked = tmp_path / "locked" / "board.json"
    write_board(locked, [])
    built["entries"].append(("b-locked", "Cerrado", "pink", locked))
    write_registry(built["reg"], built["entries"], built["entries"][0][0])
    built["paths"]["Cerrado"] = locked
    app = make_app(built)
    state = _a2_unreadable_state()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        os.chmod(locked.parent, 0)
        try:
            await press(pilot, "y")
            painted = [ln.rstrip() for ln in panel_rows(app)]
        finally:
            os.chmod(locked.parent, 0o700)
        assert f"Cerrado: {state}" in painted, painted
        assert not any(ln.startswith("Cerrado: file missing") for ln in painted)
        assert painted.index(f"Cerrado: {state}") > max(painted.index(b) for b in _a2_bad_rows())


async def test_TC_6636_LLR_5806_3_locked_board_patched_stat(tmp_path, frozen, monkeypatch):
    """TC-6636 (LLR-5806.3, E3-P0-12; partial: `Path.stat` patched): a board whose
    `Path.stat` raises `PermissionError` — what a locked folder or a synced drive gives on
    every OS, windows-latest included — reads `Comercial: file unreadable` in G1, with no
    traceback. NC: let the `PermissionError` escape → the panel never paints: RED."""
    app, built = fixture_app(tmp_path)
    target = str(built["paths"]["Comercial"])
    real = Path.stat

    def stat(self, *a, **k):
        if str(self) == target:
            raise PermissionError(13, "Permission denied", target)
        return real(self, *a, **k)

    state = _a2_unreadable_state()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        monkeypatch.setattr(Path, "stat", stat)
        try:
            await press(pilot, "y")
            painted = [ln.rstrip() for ln in panel_rows(app)]
        finally:
            monkeypatch.setattr(Path, "stat", real)
        assert f"Comercial: {state}" in painted, painted
        assert _a2_marks(app, "▲") == _a2_ex_marks("▲")


async def _a2_event(pilot, built, event, monkeypatch) -> None:
    """Run one of LLR-5806.4's moments, and check it reached the live groups."""
    app = pilot.app
    if event == "start":
        await start(pilot)
        assert counter_text(app) == ex("counter_fixture", 196, "start_empty_tray")
    elif event == "y":
        await press(pilot, "y")
        assert panel_open(app)
    elif event == "switch":
        await _a2_switch_to(pilot, built, "Operación")
        assert counter_text(app) == ex("counter_fixture", 196, "start_empty_tray")
    elif event == "day":
        set_today(monkeypatch, date(2026, 12, 19))
        app._tick()
        await settle(pilot)
        want = ex("counter_fixture", 196, "day_change_2026_12_19").split(" · ")[0]
        assert counter_text(app).startswith(want), counter_text(app)


@pytest.mark.parametrize("event", ["start", "y", "switch", "day"])
async def test_TC_6637_LLR_5806_4_reads_write_nothing(tmp_path, frozen, monkeypatch, event):
    """TC-6637 (LLR-5806.4): at the start (through the home), at `y`, at a board switch
    (`B` → Operación) and at the date change, the live groups are read again and every
    board file, `boards.json` and the folder listing stay byte-, mtime- and
    name-identical (`live.files_unchanged`) — a switch's own shipped writes (the switched-to
    board, the registry's `last_opened`) excepted; no `legal.json`, no `.corrupt`.
    NC: read other boards through `Board.load` → the missing Legal is seeded: RED."""
    app, built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        if event != "start":
            await start(pilot)
        before = snapshot(tmp_path)
        await _a2_event(pilot, built, event, monkeypatch)
        after = snapshot(tmp_path)
    if event == "switch":
        mine = {f"boards/{built['paths']['Operación'].name}", ".taskboard/boards.json"}
        before = {k: v for k, v in before.items() if k.replace(os.sep, "/") not in mine}
        after = {k: v for k, v in after.items() if k.replace(os.sep, "/") not in mine}
    assert EX["live"]["files_unchanged"] is True
    assert after == before, sorted(set(after.items()) ^ set(before.items()))
    assert not built["paths"]["Legal"].exists()
    assert not list(tmp_path.rglob("*.corrupt"))


async def test_TC_6637_LLR_5806_4_second_y_rereads(tmp_path, frozen):
    """TC-6637 (LLR-5806.4): Comercial edited on disk between two `y` presses — a silent
    roadblock added to Campaña Q4 — is listed at the second `y` and not at the first.
    NC: read the other boards only at start → the edit is not reflected: RED."""
    E = FX["E"]
    app, built = fixture_app(tmp_path)
    added = "Falta la aprobación del cliente"
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        assert panel_open(app)
        assert not any(ln.startswith(f"▲ {added}") for ln in panel_rows(app))
        await press(pilot, "y")
        campaign = json.loads(json.dumps(PROJECTS["CAMPAIGN"]))
        campaign["entries"].append(E("c-e9", "c1", "roadblock", "2026-12-09", added, "ana",
                                     "2026-12-11"))
        write_board(built["paths"]["Comercial"], [campaign])
        await press(pilot, "y")
        assert any(ln.startswith(f"▲ {added}") for ln in panel_rows(app)), panel_rows(app)


async def test_TC_6637_LLR_5806_4_switch_rereads(tmp_path, frozen):
    """TC-6637 (LLR-5806.4/4; E4 mutfix, R-E4-B8-20): Comercial edited on disk after the
    start — a silent roadblock added to Campaña Q4 — then a board switch (`B` → Operación),
    and no `y`: the switch itself read every board again, so the counter already counts the
    added roadblock (`▲ 4`, where the start said `▲ 3`) and the live groups list it. The
    switch's open-board recount (LLR-5806.5) cannot do this: it re-reads only the open
    board. NC: read only at start (no read after a board switch) → `▲ 3` stays: RED."""
    E = FX["E"]
    app, built = fixture_app(tmp_path)
    added = "Falta la aprobación del cliente"
    n = len(EX["live"]["silent"])
    start_counter = ex("counter_fixture", 196, "start_empty_tray")
    assert start_counter.startswith(f"▲ {n} ")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        assert counter_text(app) == start_counter
        campaign = json.loads(json.dumps(PROJECTS["CAMPAIGN"]))
        campaign["entries"].append(E("c-e9", "c1", "roadblock", "2026-12-09", added, "ana",
                                     "2026-12-11"))
        write_board(built["paths"]["Comercial"], [campaign])
        await _a2_switch_to(pilot, built, "Operación")
        assert not panel_open(app)
        assert counter_text(app) == start_counter.replace(f"▲ {n} ", f"▲ {n + 1} ", 1)
        assert added in [field(r, "text") for r in app._tray_live.silent]


@pytest.mark.parametrize("event", ["start", "y", "switch", "day"])
async def test_TC_6637_LLR_5806_4_each_board_read_once(tmp_path, frozen, monkeypatch, event):
    """TC-6637 (LLR-5806.4, R-E3-B8-8): at each of the four moments every other active
    board is read through incG4's `read_board_quiet` at most once (a call spy), and the
    moment reached the live groups.
    NC: read each board once per group (G1 then G2) → two calls per path: RED."""
    app, built = fixture_app(tmp_path)
    calls = _a2_read_spy(monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        if event != "start":
            await start(pilot)
        calls.clear()
        await _a2_event(pilot, built, event, monkeypatch)
        open_name = "Operación" if event == "switch" else "Desarrollo"
        counts = collections.Counter(calls)
        others = _a2_others(built, open_name)
        assert {p: n for p, n in counts.items() if n > 1} == {}, counts
        assert set(counts) <= set(others), (counts, others)


async def test_TC_6638_LLR_5806_5_open_board_recount(tmp_path, frozen):
    """TC-6638 (LLR-5806.5): `E` writes a follow-up with a next date on `e1` → at that
    repaint the open board is recounted from memory and the counter reads
    `counter_fixture.196.after_followup_on_e1` (`live.after_followup_on_e1`: 2 silent).
    NC: recount only on `y` → `▲ 3` stays: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        assert counter_text(app) == ex("counter_fixture", 196, "session")
        await _a2_followup_on_e1(pilot)
        assert counter_text(app) == ex("counter_fixture", 196, "after_followup_on_e1")
        assert EX["live"]["after_followup_on_e1"]["portal_silent"] == []


async def test_TC_6638_LLR_5806_5_others_not_reread(tmp_path, frozen, monkeypatch):
    """TC-6638 (LLR-5806.5): the recount after `E` reads no other board again: the
    `read_board_quiet` spy counts 0 calls from the follow-up to its repaint, while the
    counter moves to `counter_fixture.196.after_followup_on_e1`.
    NC: a full re-read at every repaint → 4 calls: RED."""
    app, _built = fixture_app(tmp_path)
    calls = _a2_read_spy(monkeypatch)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        calls.clear()
        await _a2_followup_on_e1(pilot)
        assert counter_text(app) == ex("counter_fixture", 196, "after_followup_on_e1")
        assert calls == []


async def test_TC_E5_B8_1_LLR_5806_5_no_recount_without_a_change(tmp_path, frozen, monkeypatch):
    """TC-E5-B8-1 (LLR-5806.5, E5-B8-1): the open board's roadblocks are recounted only
    after the board changed. Why: the recount re-parses every entry of every project, so
    one per repaint made each cursor key cost what the journal weighs (the review's 59 ms
    a repaint on a 20 × 420 board), for a count that cannot have moved. A spy on the
    recount (`live_groups`, as `_tray_read` reaches it): 20 cursor keys, a view switch and a
    typed `E` line repaint 0 times through it; the `enter` that writes the follow-up
    recounts exactly once, and the counter then reads `after_followup_on_e1`.
    NC: recount at every repaint (the shipped E4 tree) → 20 recounts on the cursor keys."""
    app_mod = importlib.import_module("taskboard.app")
    app, _built = fixture_app(tmp_path)
    calls: list[int] = []
    repaints: list[int] = []
    real_groups = app_mod.live_groups
    real_refresh = app_mod.TaskboardApp.refresh_view

    def spy(lanes, today):
        calls.append(len(lanes))
        return real_groups(lanes, today)

    def counted(self):
        repaints.append(1)
        return real_refresh(self)

    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await replay_session(app, pilot, frozen)
        before = counter_text(app)
        assert before == ex("counter_fixture", 196, "session")
        monkeypatch.setattr(app_mod, "live_groups", spy)
        monkeypatch.setattr(app_mod.TaskboardApp, "refresh_view", counted)
        selected = []
        for key in ["down", "up"] * 10:                 # 20 moves on the swimlanes
            await press(pilot, key)
            selected.append(app.selected_task_id)
        assert len(repaints) >= 20, len(repaints)       # each key repainted the board
        assert len(set(selected)) > 1, "the cursor keys moved nothing"
        assert calls == [], f"{len(calls)} recounts across 20 cursor keys, none changed the board"
        assert counter_text(app) == before
        await press(pilot, "3")
        app.stage_sel = ("entry", PORTAL_ID, "e1")
        app.refresh_view()
        await settle(pilot)
        await press(pilot, "E")
        assert app._when_strip is not None, "the E strip did not open"
        await pilot.press(*list("Llame al proveedor next mon"))
        await settle(pilot)
        assert calls == [], "a view switch or a typed line recounted"
        repaints.clear()
        await press(pilot, "enter")
        await settle(pilot)
        assert repaints, "the write did not repaint"
        assert calls == [1], calls                  # one recount, of the open board alone
        assert counter_text(app) == ex("counter_fixture", 196, "after_followup_on_e1")


# =========================================================================== #
# HLR-5807 — the start notice folded
# =========================================================================== #
async def test_AT_5807_start_toast_through_the_home(tmp_path, frozen):
    """AT-5807 (HLR-5807, LLR-5807.1–.3): a registry start through the home — no start
    toast while the home is up; after `enter` the clock row ends
    `start_toast_fixture.row_196`, still at 5.9 s on the toast clock and gone at 6.0 s
    (the row as painted with no notice); none after `B`/`enter`; the tray holds 0 notices
    and the toolkit list no start notice.
    NC: show it at mount under the home → a start toast while the home is up: RED."""
    app, _built = fixture_app(tmp_path)
    clock = ToastClock(app)
    row = ex("start_toast_fixture", "row_196")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert screen_name(app) == "BoardsHome"
        assert not any("▌ ▲" in r for r in seen_rows(app))
        await press(pilot, "enter")
        assert screen_name(app) != "BoardsHome"
        assert clock_row(app).endswith(row), clock_row(app)
        clock.advance(TOAST_SECONDS - 0.1)
        await clock.tick(pilot)
        assert clock_row(app).endswith(row), clock_row(app)
        clock.advance(0.1)
        await clock.tick(pilot)
        assert clock_row(app) == expected_clock_row(196)
        await press(pilot, "B")
        assert screen_name(app) == "BoardsHome"
        await press(pilot, "enter")
        assert "▌" not in clock_row(app)
        assert notices(app) == []
        assert not any("without follow-up" in str(n.title) or n.timeout == 60
                       for n in toolkit_notes(app))



@pytest.mark.parametrize("case", ["fixture", "one", "80"])
async def test_TC_6639_LLR_5807_1_start_toast(tmp_path, frozen, case):
    """TC-6639 (LLR-5807.1): the start toast row at the start moment — the fixture at
    196×62 from the home with `enter` ends the clock row with
    `start_toast_fixture.row_196` [fixture]; Desarrollo alone (one silent roadblock, `e1`)
    at mount `start_toast.1.rows.196` [one]; Operación alone (two) at 80×24
    `start_toast.2.rows.80`, whole [80].
    NC: no start toast, or the plural for one → the clock row differs: RED."""
    if case == "fixture":
        app, _built = fixture_app(tmp_path)
        size, row = (196, 62), ex("start_toast_fixture", "row_196")
    elif case == "one":
        app, _built = single_app(tmp_path, "Desarrollo")
        size, row = (196, 62), ex("start_toast", 1, "rows", 196)
    else:
        app, _built = single_app(tmp_path, "Operación")
        size, row = (80, 24), ex("start_toast", 2, "rows", 80)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        assert clock_row(app).endswith(row), clock_row(app)
        assert tray_of(app) is not None


async def test_TC_6640_LLR_5807_2_start_records_nothing(tmp_path, frozen):
    """TC-6640 (LLR-5807.2): after the fixture's start the tray holds 0 notices and the
    counter reads `counter_fixture.196.start_empty_tray` (`▲ 3`, no `new` part).
    NC: record the start toast as a notice → `1 new`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        assert notices(app) == []
        assert tray_of(app).unseen() == 0
        assert counter_text(app) == ex("counter_fixture", 196, "start_empty_tray")


async def test_TC_6641_LLR_5807_2_no_start_box(tmp_path, frozen):
    """TC-6641 (LLR-5807.2): the start hands nothing to the toolkit's notification list
    — no notification titled `… without follow-up`, none with timeout 60.
    NC: keep incG4's `notify(..., timeout=60)` → `3 roadblocks without follow-up`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        notes = toolkit_notes(app)
        assert [n.title for n in notes if "without follow-up" in str(n.title)] == []
        assert [n.title for n in notes if n.timeout == 60] == []


@pytest.mark.parametrize("case", ["toast", "counter"])
async def test_TC_6642_LLR_5807_3_bad_boards_alone(tmp_path, frozen, case):
    """TC-6642 (LLR-5807.3): Comercial (no silent roadblock) beside the unreadable Calidad
    and the missing Legal — the start shows no start toast (the clock row as with no
    notice, on the product's toast clock) [toast], and the counter reads
    `counter_fixture.196.only_bad_boards` (the bad rows: only `y notices`) [counter].
    NC: toast for bad boards alone → a start toast exists: RED."""
    built = write_fixture(tmp_path, names=("Comercial", "Calidad", "Legal"))
    app = make_app(built)
    clock = ToastClock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        assert app.board_id == BOARD_IDS["Comercial"]
        if case == "toast":
            assert tray_of(app) is not None and notices(app) == []
            await clock.tick(pilot)
            assert clock_row(app) == expected_clock_row(196)
            assert "▌" not in clock_row(app)
        else:
            assert counter_text(app) == ex("counter_fixture", 196, "only_bad_boards")


# =========================================================================== #
# HLR-5809 — the panel's place
# =========================================================================== #
async def test_AT_5809_the_panel_places_itself(tmp_path, frozen):
    """AT-5809 (HLR-5809, LLR-5809.1–.3): `y` places the panel per `panel_geometry` at
    196×62, 194×29, 120×30 (the side, 56 wide) and 118×30, 80×24 (the whole width), the
    statusbar whole; across a resize 196×62 → 100×30 → 196×62 it moves to the whole width
    and back to the side.
    NC: decide side or full only at open → after the resize it stays 56 wide: RED."""
    for (w, h), key in zip(SIZES, SIZE_IDS):
        app, _built = fixture_app(tmp_path / key)
        async with app.run_test(size=(w, h), notifications=True) as pilot:
            await start(pilot)
            await press(pilot, "y")
            _a2_geometry(app, key)
            await press(pilot, "y")
            assert not panel_open(app) and _a2_board_width(app) == w
    app, _built = fixture_app(tmp_path / "resize")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        _a2_geometry(app, "196x62")
        await pilot.resize_terminal(100, 30)
        await settle(pilot)
        _a2_geometry(app, "100x30")
        await pilot.resize_terminal(196, 62)
        await settle(pilot)
        _a2_geometry(app, "196x62")


@pytest.mark.parametrize("size", [(196, 62), (194, 29), (120, 30)],
                         ids=["196x62", "194x29", "120x30"])
async def test_TC_6649_LLR_5809_1_side_panel(tmp_path, frozen, size):
    """TC-6649 (LLR-5809.1): from 120 columns the open panel sits on the right —
    `panel_geometry.<size>`: x `W − 56`, width 56, height `H − 3` from row 0, content 53 —
    the board view `board_view_width` (140, 138, 64) and the statusbar `W` wide, 3 rows.
    NC: dock it at full height → its region reaches row `H − 1`: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        _a2_geometry(app, f"{w}x{h}")


async def test_TC_6649_LLR_5809_1_board_live_and_narrow(tmp_path, frozen):
    """TC-6649 (LLR-5809.1): with the panel open at 196×62 the kanban is repainted at the
    board width `panel_geometry.196x62.board_view_width`: its painted frame equals the
    shipped frame of the same fixture on a terminal that wide (the panel closed), and the
    statusbar keeps its 196 columns and 3 rows.
    NC: leave the board drawn at 196 under the panel → its right part is cut: RED."""
    g = ex("panel_geometry", "196x62")
    ref_app, _b = fixture_app(tmp_path / "ref")
    async with ref_app.run_test(size=(g["board_view_width"], 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "4")
        want = region_rows(ref_app, ref_app.query_one("#board"))
    app, _built = fixture_app(tmp_path / "app")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "4")
        await press(pilot, "y")
        assert panel_open(app)
        board = app.query_one("#board").region
        assert board.width == g["board_view_width"], board
        assert region_rows(app, app.query_one("#board")) == want
        _a2_statusbar_whole(app)


@pytest.mark.parametrize("view", ["kanban", "gantt", "lanes"])
async def test_TC_6649_LLR_5809_1_legend_reads_the_board_width(tmp_path, frozen, view):
    """TC-6649 (LLR-5809.1, E3-P0-18): `?` with the panel open at 196×62 sizes the help
    legend for the board as drawn — `panel_geometry.196x62.board_view_width` (140) — on the
    kanban, the gantt and the lanes alike, as the gantt already did.
    NC: size it from the screen for every view but the gantt → 196 on the kanban: RED."""
    key = {"kanban": "4", "gantt": "3", "lanes": "1"}[view]
    g = ex("panel_geometry", "196x62")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, key)
        await press(pilot, "y")
        assert panel_open(app)
        await press(pilot, "question_mark")
        assert screen_name(app) == "HelpModal"
        assert app.screen._dims[0] == g["board_view_width"], app.screen._dims


async def test_TC_6650_LLR_5809_1_statusbar_free(tmp_path, frozen):
    """TC-6650 (LLR-5809.1): the open panel's region ends above the statusbar — it never
    reaches row `H − 3` (`toast_seat.196x62.clock_row`) — and the clock row, the status
    line and the key bar paint as with the panel closed.
    NC: dock the panel at full height → it lies over the right 56 cells of the three
    statusbar rows: RED."""
    w, h = 196, 62
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y", "y")             # seen once: the counter stays put
        closed = rows(app)[h - 3:]
        await press(pilot, "y")
        assert panel_open(app)
        r = panel(app).region
        assert r.y + r.height <= ex("toast_seat", "196x62", "clock_row"), r
        assert rows(app)[h - 3:] == closed


@pytest.mark.parametrize("size", [(119, 30), (118, 30), (80, 24)],
                         ids=["119x30", "118x30", "80x24"])
async def test_TC_6651_LLR_5809_2_full_width(tmp_path, frozen, size):
    """TC-6651 (LLR-5809.2): below 120 columns the open panel takes the whole board area —
    `panel_geometry.<size>`: x 0, width `W`, height `H − 3`, content 116, 115, 77 — the
    board view hidden (width 0) and the statusbar whole.
    NC: keep the 56-column panel at 80 → content 53: RED."""
    w, h = size
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        _a2_geometry(app, f"{w}x{h}")


async def test_TC_6651_LLR_5809_2_close_restores(tmp_path, frozen):
    """TC-6651 (LLR-5809.2): at 80×24 closing the full-width panel shows the board view
    again `W` wide, the statusbar whole.
    NC: leave the board hidden after closing → width 0: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        _a2_geometry(app, "80x24")
        await press(pilot, "y")
        assert not panel_open(app)
        assert _a2_board_width(app) == 80
        _a2_statusbar_whole(app)


@pytest.mark.parametrize("case", ["narrow", "wide"])
async def test_TC_6652_LLR_5809_3_resize_across_120(tmp_path, frozen, case):
    """TC-6652 (LLR-5809.3): with the panel open at 196×62, a resize to 100×30 moves it
    to the whole width (`panel_geometry.100x30`, content 97) [narrow]; back to 196×62 it
    returns to the side (`panel_geometry.196x62`, board 140) [wide].
    NC: decide side or full only at open → after 196→100 the panel stays 56 wide: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        await press(pilot, "y")
        await pilot.resize_terminal(100, 30)
        await settle(pilot)
        _a2_geometry(app, "100x30")
        if case == "wide":
            await pilot.resize_terminal(196, 62)
            await settle(pilot)
            _a2_geometry(app, "196x62")


# =========================================================================== #
# PART 3 — HLR-5810, HLR-5811, HLR-5812, HLR-5813
# =========================================================================== #
_A3_SIDE = (196, 62)
_A3_ROWS = ex("panel", "196x62", "rows")
_A3_LIVE = ex("live")
_A3_LIVE_LEN = len(_A3_LIVE["silent"]) + len(_A3_LIVE["bad"]) + len(_A3_LIVE["due_today"])
_A3_UNDO = " · u undo"                         # the status line's suffix (ribbon.SUFFIX)
_A3_REF = ex("jump", "refusals")
_A3_CURRENT = next(n for n in reversed(SESSION) if n["severity"] == "outcome")
_A3_OLDER = next(n for n in SESSION if n["severity"] == "outcome")
_A3_CAPTURE = next(n for n in SESSION if n["source"] == "Capture")
_A3_DEV = _A3_LIVE["silent"][0]["board"]                         # the open board
_A3_COM = next(n for n, _f, ps, _t in LAYOUT
               if ps and any(p["id"] == PROJECTS["CAMPAIGN"]["id"] for p in ps))
_A3_UNREADABLE = next(n for n, _f, ps, t in LAYOUT if ps is None and t is not None)
_A3_MISSING = next(n for n, _f, ps, t in LAYOUT if ps is None and t is None)
_A3_BAD = [t for k, t in _A3_ROWS if k == "bad"]
_A3_CALIDAD = next(t for t in _A3_BAD if t.startswith(_A3_UNREADABLE + ":"))


def _a3_silent(entry_id: str) -> dict:
    return next(x for x in _A3_LIVE["silent"] if x["entry_id"] == entry_id)


_A3_E1 = _a3_silent(ex("jump", "portal_e1", "stage_sel")[2])
_A3_OE2 = _a3_silent(ex("jump", "support_o_e2", "stage_sel")[2])
_A3_GLOBEX = next(x for x in _A3_LIVE["silent"]
                  if f"«{x['text']}»" in ex("jump", "globex_g_e1_not_drawn", "message"))


# --------------------------------------------------------------------------- #
# local helpers (part 3)
# --------------------------------------------------------------------------- #
def _a3_size_id(size) -> str:
    return f"{size[0]}x{size[1]}"


def _a3_row(text: str, kind: str | None = None, size: str = "196x62") -> int:
    """A panel row's index, by its text in `panel.<size>.rows`."""
    got = [i for i, (k, t) in enumerate(ex("panel", size, "rows"))
           if t == text and (kind is None or k == kind)]
    assert len(got) == 1, (text, got)
    return got[0]


def _a3_tray(app):
    """`TrayPanel#tray` on the main screen (`screen_stack[0]`)."""
    got = app.screen_stack[0].query("#tray")
    assert got, "no #tray panel on the main screen"
    return got.first()


def _a3_is_open(app) -> bool:
    t = _a3_tray(app)
    return bool(t.display) and t.region.width > 0


def _a3_cursor(app) -> int:
    assert hasattr(app, "_tray_cursor"), "TaskboardApp._tray_cursor does not exist"
    return app._tray_cursor


def _a3_painted(app) -> list[str]:
    return region_rows(app, _a3_tray(app))


def _a3_assert_painted(app, want: list[str]) -> None:
    got = _a3_painted(app)
    assert got[:len(want)] == want, (got[:len(want)], want)
    assert all(not r.strip() for r in got[len(want):]), got[len(want):]


def _a3_cursor_lines(app) -> list[str]:
    """The painted panel lines on the cursor background (`constants.cursor_bg`)."""
    bg = EX["constants"]["cursor_bg"]
    out = []
    for row in region_cells(app, _a3_tray(app)):
        if row and all(c[2] == bg for c in row):
            out.append("".join(c[0] for c in row))
    return out


def _a3_board_width(app) -> int:
    return app.screen_stack[0].query_one("#board").region.width


async def _a3_layout_settled(pilot) -> None:
    """Wait, bounded, until the layout has settled, and fail loudly if it never does
    (CI windows-latest 2026-12-18; the pattern of `when_strip_fixture.hold_no_selection`).

    Below 120 columns the panel covers the board, which renders at 0×0 behind it (24
    lines): when `↵` closes the panel, `#viewport` lays out once with its scrollbar
    (`#board` W-1 wide) before `BoardView.on_resize` re-renders it for its height and
    the next pass gives it back the column. `pilot.pause()` forces one layout pass; on
    Linux the screen's 60 fps timer usually adds another inside the pilot's 20 ms idle
    probe, on windows-latest's 15.6 ms clock it can miss it — a fixed count of pauses
    read the board one pass early (79 at 80x24). Settled: no `refresh_view` call and the same
    `#board` region over three pauses in a row."""
    app = pilot.app
    calls = []
    real = app.refresh_view

    def counted():
        calls.append(1)
        real()

    app.refresh_view = counted
    try:
        quiet, last = 0, None
        for _ in range(50):
            seen = len(calls)
            await pilot.pause()
            region = app.screen_stack[0].query_one("#board").region
            quiet = quiet + 1 if len(calls) == seen and region == last else 0
            last = region
            if quiet >= 3:
                return
        raise AssertionError(f"the layout never settled: #board {last}, "
                             f"{len(calls)} refreshes in 50 pauses")
    finally:
        del app.refresh_view


async def _a3_open(pilot) -> None:
    await press(pilot, "y")
    assert _a3_is_open(pilot.app), "y did not open the panel"


async def _a3_goto(pilot, k: int) -> None:
    for _ in range(k):
        await press(pilot, "down")
    assert _a3_cursor(pilot.app) == k


async def _a3_goto_row(pilot, k: int) -> None:
    """Move the cursor from wherever it is to row `k`."""
    cur = _a3_cursor(pilot.app)
    key = "down" if k > cur else "up"
    for _ in range(abs(k - cur)):
        await press(pilot, key)
    assert _a3_cursor(pilot.app) == k


async def _a3_ready(app, pilot, stamp) -> None:
    """Past the home, the examples' session recorded (the panel closed)."""
    await start(pilot)
    assert app._board_name() == _A3_DEV
    await replay_session(app, pilot, stamp)


async def _a3_type(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await settle(pilot)


def _a3_newest(app):
    notes = toolkit_notes(app)
    assert notes, "no notification"
    return notes[-1]


def _a3_assert_refusal(app, message: str, title: str) -> None:
    n = _a3_newest(app)
    assert (str(n.message), str(n.title), n.severity) == (message, title,
                                                          _A3_REF["severity"]), \
        (n.message, n.title, n.severity)


def _a3_at(app, jump: dict) -> None:
    """The app sits where `jump.<key>` says: board, view, focus, `stage_sel`."""
    assert app._board_name() == jump["board"]
    assert app.view_mode == jump["view"]
    assert app.focused_project_id == jump["focused_project_id"]
    assert tuple(app.stage_sel or ()) == tuple(jump["stage_sel"])


def _a3_notice_row(app, text: str) -> int:
    """The panel row of the newest kept notice with `text` (the live rows first)."""
    kept = notices(app)
    i = next(i for i, n in enumerate(kept) if field(n, "text") == text)
    return _A3_LIVE_LEN + i


def _a3_copy_support(tag: str) -> dict:
    """A copy of the examples' Soporte Acme with fresh ids and a tagged roadblock text:
    one silent roadblock of its own on another board (this file's input)."""
    p = copy.deepcopy(PROJECTS["SUPPORT"])
    p["id"] = f"{tag.lower()}-acme"
    for e in p.get("entries", []):
        e["id"] = f"{tag.lower()}-{e['id']}"
        e["text"] = f"{e['text']} ({tag})"
    return p


def _a3_missing_legal(tmp_path):
    """The fixture with Legal's file written (a silent roadblock of its own)."""
    legal = _a3_copy_support(_A3_MISSING)
    app, built = fixture_app(tmp_path, projects={_A3_MISSING: [legal]})
    return app, built, legal["entries"][0]["text"]


def _a3_live_rows(extra_silent: list[str], bad: list[str]) -> list[str]:
    """The panel rows' texts in canon order when other boards hold silent rows."""
    return ([x["text"] for x in _A3_LIVE["silent"]] + extra_silent + bad
            + [x["text"] for x in _A3_LIVE["due_today"]])


def _a3_frame(app) -> tuple:
    return (rows(app), [(field(n, "severity"), field(n, "text")) for n in notices(app)],
            len(toolkit_notes(app)), _a3_cursor(app), app._board_name(), app.view_mode,
            app.selected_task_id, app.stage_sel, _a3_is_open(app))


# =========================================================================== #
# HLR-5810 — the panel's content
# =========================================================================== #
async def test_AT_5810_painted_panel(tmp_path, frozen):
    """AT-5810 (HLR-5810, LLR-5810.1-.7): the painted panel at 196×62 and 80×24 equals
    `panel.<size>.visible_cursor_0`, then `visible_cursor_report` after `↓` to
    `report_row`. NC: list the notices oldest first → the first G3 row differs: RED."""
    for size in (_A3_SIDE, (80, 24)):
        sid = _a3_size_id(size)
        app, _built = fixture_app(tmp_path / sid)
        async with app.run_test(size=size, notifications=True) as pilot:
            await _a3_ready(app, pilot, frozen)
            await _a3_open(pilot)
            _a3_assert_painted(app, ex("panel", sid, "visible_cursor_0"))
            await _a3_goto(pilot, ex("panel", sid, "report_row"))
            _a3_assert_painted(app, ex("panel", sid, "visible_cursor_report"))


@pytest.mark.parametrize("size", [(80, 24)], ids=["80x24"])
async def test_TC_6653_LLR_5810_1_title_row_painted(tmp_path, frozen, size):
    """TC-6653 (LLR-5810.1): at 80×24 the panel's first painted row is
    `panel.80x24.lines_cursor_0[0]` (`NOTICES` … `↑↓ ↵ go · y esc close`). NC: omit
    `esc` → the row differs: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        assert _a3_painted(app)[0] == ex("panel", "80x24", "lines_cursor_0")[0]


async def test_TC_6654_LLR_5810_2_groups_in_order(tmp_path, frozen):
    """TC-6654 (LLR-5810.2): at 196×62 the painted panel is `panel.196x62.lines_cursor_0`:
    its rules sit where the examples' do (G1, G2, G3 in that order) and the rows follow
    `panel.196x62.rows`, the notices newest first. NC: oldest first → the first G3 row is
    `09:12 • Ready …`: RED."""
    want = ex("panel", "196x62", "lines_cursor_0")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        got = _a3_painted(app)[:len(want)]
        rules = [i for i, ln in enumerate(want) if ln.startswith("──")]
        assert [i for i, ln in enumerate(got) if ln.startswith("──")] == rules
        assert [got[i].split(" ─")[0] for i in rules] == [want[i].split(" ─")[0] for i in rules]
        assert got == want
        first_notice = got[rules[-1] + 1]
        assert first_notice.startswith(SESSION[-1]["at"]), first_notice      # newest first


async def test_TC_6654_LLR_5810_2_empty_panel(tmp_path, frozen):
    """TC-6654 (LLR-5810.2): a fresh app on Comercial alone (its roadblock resolved, no
    notice) paints `panel_empty.53` at 196×62 and nothing below it. NC: draw the empty
    rules → `WITHOUT FOLLOW-UP 0`: RED."""
    app, _built = single_app(tmp_path, "Comercial")
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await start(pilot)
        await _a3_open(pilot)
        _a3_assert_painted(app, ex("panel_empty", "53"))


async def test_TC_6655_LLR_5810_3_roadblock_rows(tmp_path, frozen):
    """TC-6655 (LLR-5810.3): the G1 rows (`▲ <text>` … `<N>wd silent` — re-baselined for
    incR0b, R-OWN-9-2 / R-E3-B9-3, LLR-5810.3 amended: working days — owner text, stage,
    project, board; the bad-board rows) and the G2 row (`◇ … follow-up today`) paint
    `panel.196x62.lines_cursor_0[2:11]` and `[12:14]`; no `@None`. NC: `@None` for no
    owner → the Soporte row differs: RED."""
    want = ex("panel", "196x62", "lines_cursor_0")
    rules = [i for i, ln in enumerate(want) if ln.startswith("──")]
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        got = _a3_painted(app)
        assert got[rules[0] + 1:rules[1]] == want[rules[0] + 1:rules[1]]
        assert got[rules[1] + 1:rules[2]] == want[rules[1] + 1:rules[2]]
        assert not any("@None" in ln for ln in got)


async def test_TC_6656_LLR_5810_4_notice_rows(tmp_path, frozen):
    """TC-6656 (LLR-5810.4): the G3 rows paint `panel.196x62.lines_cursor_0[15:]`:
    `<HH:MM> <glyph> <source>  <text>`, cut with `…`. NC: drop the two spaces after the
    source → every row differs: RED."""
    want = ex("panel", "196x62", "lines_cursor_0")
    g3 = [i for i, ln in enumerate(want) if ln.startswith("──")][-1] + 1
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        assert _a3_painted(app)[g3:len(want)] == want[g3:]


@pytest.mark.parametrize("case", ["roadblock", "report"])
async def test_TC_6657_LLR_5810_5_expanded(tmp_path, frozen, case):
    """TC-6657 (LLR-5810.5): the cursor row is drawn expanded — row 0 adds
    `  last note … · follow-up was due …` (`lines_cursor_0[2:5]`); on the report row the
    notice wraps and ends with its board (`lines_cursor_report`). NC: never expand → the
    report row stays one line: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        if case == "roadblock":
            want = ex("panel", "196x62", "lines_cursor_0")
            first = [i for i, ln in enumerate(want) if ln.startswith("──")][0] + 1
            stop = next(i for i in range(first + 1, len(want)) if not want[i].startswith("  "))
            assert stop - first == 3                     # two lines and the expansion
            assert _a3_painted(app)[first:stop] == want[first:stop]
        else:
            await _a3_goto(pilot, ex("panel", "196x62", "report_row"))
            _a3_assert_painted(app, ex("panel", "196x62", "lines_cursor_report"))


async def test_TC_6658_LLR_5810_6_undo_on_the_current_outcome(tmp_path, frozen):
    """TC-6658 (LLR-5810.6): with the status line showing the newest outcome and its undo,
    exactly one painted panel line ends ` · u undo` — that outcome's row, as
    `lines_cursor_0` paints it. NC: no mark → the line differs: RED."""
    want = ex("panel", "196x62", "lines_cursor_0")
    marked = [ln for ln in want if ln.endswith(_A3_UNDO)]
    assert len(marked) == 1 and marked[0].startswith(_A3_CURRENT["at"])
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        assert [ln for ln in _a3_painted(app) if ln.endswith(_A3_UNDO)] == marked


async def test_TC_6658_LLR_5810_6_older_outcome_plain(tmp_path, frozen):
    """TC-6658 (LLR-5810.6): the older outcome's row (`10:05`, recorded with its undo
    then) paints without ` · u undo`, as `lines_cursor_0` holds it. NC: the mark on every
    outcome → the `10:05` row carries it: RED."""
    want = [ln for ln in ex("panel", "196x62", "lines_cursor_0")
            if ln.startswith(_A3_OLDER["at"] + " ")]
    assert len(want) == 1 and not want[0].endswith(_A3_UNDO)
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        got = [ln for ln in _a3_painted(app) if ln.startswith(_A3_OLDER["at"] + " ")]
        assert got == want


async def test_TC_6658_LLR_5810_6_after_undo(tmp_path, frozen):
    """TC-6658 (LLR-5810.6): a real `>` stage move of Pruebas de carga marks its new row
    ` · u undo`; `u` with the panel open (196×62) leaves no painted row with the mark. NC:
    keep the mark after the undo → the row still ends ` · u undo`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await press(pilot, "3")
        app.jump_to(CARGA_ID)
        await settle(pilot)
        await press(pilot, "greater_than_sign")
        assert app.query_one("#statusline").outcome == (_A3_CURRENT["text"], True)
        await _a3_open(pilot)
        assert len([ln for ln in _a3_painted(app) if ln.endswith(_A3_UNDO)]) == 1
        await press(pilot, "u")
        assert _a3_is_open(app)
        assert [ln for ln in _a3_painted(app) if ln.endswith(_A3_UNDO)] == []


async def test_TC_6658_LLR_5810_6_after_board_switch(tmp_path, frozen):
    """TC-6658 (LLR-5810.6, E3-P0-10): the mark shows on Desarrollo; after a switch to
    Comercial clears the status line (`_clear_outcome`), the reopened panel still lists
    the `11:15` outcome but no row ends ` · u undo` — the mark is read at paint, never
    stored. NC: store the mark on the notice → it survives the switch: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        assert len([ln for ln in _a3_painted(app) if ln.endswith(_A3_UNDO)]) == 1
        await press(pilot, "y")
        assert not _a3_is_open(app)
        await press(pilot, "B")
        assert screen_name(app) == "BoardsHome"
        await press(pilot, "right", "enter")
        assert app._board_name() == _A3_COM
        assert app.query_one("#statusline").outcome == ("", False)
        await _a3_open(pilot)
        got = _a3_painted(app)
        assert any(ln.startswith(_A3_CURRENT["at"] + " ") for ln in got)
        assert [ln for ln in got if ln.endswith(_A3_UNDO)] == []


async def test_TC_6659_LLR_5810_7_panel_tones(tmp_path, frozen):
    """TC-6659 (LLR-5810.7): at 196×62 the cursor row's cells sit on `cursor_bg`, no other
    row's do; G1's rule, `▲` and `3wd silent` (re-baselined, R-OWN-9-2) are `over`; G2's rule, `◇` and
    `follow-up today` `amber`; the row text `ink`, its second line `mut`, the expansion
    `dim`; the title bold `bright`; no cell carries the accent; the empty panel's line is
    `dim`. NC: the cursor on the accent → an accent cell: RED."""
    from taskboard.views import HEX
    want = ex("panel", "196x62", "lines_cursor_0")
    rules = [i for i, ln in enumerate(want) if ln.startswith("──")]
    rb = _A3_E1
    due = _A3_LIVE["due_today"][0]
    bg = EX["constants"]["cursor_bg"]

    def fg(row, text):
        line = "".join(c[0] for c in row)
        i = line.index(text)
        return {c[1] for c in row[i:i + len(text)] if c[0].strip()}

    app, _built = fixture_app(tmp_path / "full")
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        cells = region_cells(app, _a3_tray(app))
        assert fg(cells[0], "NOTICES") == {HEX["bright"]}
        assert all(c[3] for c in cells[0][:len("NOTICES")])
        g1 = rules[0] + 1
        assert all(c[2] == bg for row in cells[g1:g1 + 3] for c in row)      # cursor row 0
        assert not any(c[2] == bg for row in cells[g1 + 3:len(want)] for c in row)
        assert fg(cells[rules[0]], "WITHOUT FOLLOW-UP") == {HEX["over"]}
        assert fg(cells[g1], "▲") == {HEX["over"]}
        # re-baselined for incR0b (R-OWN-9-2, R-E3-B9-3; LLR-5810.7 amended): the whole
        # `<W>wd silent` is `over`, `<W>` the working days on the board's calendar
        from r0b_fixture import settings_calendar, wd_of
        import tray_fixture
        wd = wd_of(rb["silent_days"], tray_fixture.TODAY,
                   settings_calendar(tray_fixture.settings()))
        assert fg(cells[g1], f"{wd}wd silent") == {HEX["over"]}
        assert fg(cells[g1], rb["text"]) == {HEX["ink"]}
        assert fg(cells[g1 + 1], rb["owner"]) == {HEX["mut"]}
        assert fg(cells[g1 + 2], "last note") == {HEX["dim"]}
        assert fg(cells[rules[1]], "FOLLOW-UP DUE TODAY") == {HEX["amber"]}
        assert fg(cells[rules[1] + 1], "◇") == {HEX["amber"]}
        assert fg(cells[rules[1] + 1], "follow-up today") == {HEX["amber"]}
        assert fg(cells[rules[1] + 1], due["text"]) == {HEX["ink"]}
        flat = [c for row in cells for c in row]
        assert not any(c[1] == EX["constants"]["accent"] or c[2] == EX["constants"]["accent"]
                       for c in flat)
    app, _built = single_app(tmp_path / "empty", "Comercial")
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await start(pilot)
        await _a3_open(pilot)
        cells = region_cells(app, _a3_tray(app))
        empty = ex("panel_empty", "53")[1].strip()
        assert fg(cells[1], empty) == {HEX["dim"]}


# =========================================================================== #
# HLR-5811 — moving in the panel
# =========================================================================== #
async def test_AT_5811_moving_in_the_panel(tmp_path, frozen):
    """AT-5811 (HLR-5811, LLR-5811.1-.7): at 196×62 `↓`/`j` walk to `last_row` and stop,
    `↑`/`k` back to 0 and stop; a new notice keeps the cursor on its row; `3` switches the
    view with the panel open; a click on row 1 jumps. At 80×24 the list scrolls to
    `visible_cursor_last`, `E` closes the panel and its strip spans the screen, and `↵`
    closes it after the jump. NC: swallow every key while open → `3` does nothing: RED."""
    last = ex("panel", "196x62", "last_row")
    app, _built = fixture_app(tmp_path / "side")
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        for _ in range(last + 3):
            await press(pilot, "j")
        assert _a3_cursor(app) == last
        for _ in range(last + 3):
            await press(pilot, "up")
        assert _a3_cursor(app) == 0
        capture = _a3_row(_A3_CAPTURE["text"], "notice")
        await _a3_goto(pilot, capture)
        app.notify("one more", title="T", markup=False)
        await settle(pilot)
        assert _a3_cursor(app) == capture + 1
        await press(pilot, "3")
        assert app.view_mode == ex("jump", "portal_e1", "view") and _a3_is_open(app)
    app, _built = fixture_app(tmp_path / "narrow")
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, ex("panel", "80x24", "last_row"))
        _a3_assert_painted(app, ex("panel", "80x24", "visible_cursor_last"))
        await press(pilot, "E")
        assert not _a3_is_open(app)
        assert app._when_strip is not None and app._when_strip.region.width == 80
        await press(pilot, "escape")
        assert app._when_strip is None
        await _a3_open(pilot)
        await press(pilot, "enter")
        assert not _a3_is_open(app)
        _a3_at(app, ex("jump", "portal_e1"))


@pytest.mark.parametrize("keys", ["down", "up", "jk"])
async def test_TC_6660_LLR_5811_1_cursor_clamped(tmp_path, frozen, keys):
    """TC-6660 (LLR-5811.1): from row 0, 20 × `↓` stops at `panel.196x62.last_row`; `↑`
    from 0 stays 0; `j`/`k` do the same as `↓`/`↑`. NC: wrap around → `↓` on the last row
    goes to 0: RED."""
    last = ex("panel", "196x62", "last_row")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        assert _a3_cursor(app) == 0
        if keys == "down":
            for _ in range(20):
                await press(pilot, "down")
            assert _a3_cursor(app) == last
        elif keys == "up":
            await press(pilot, "up")
            assert _a3_cursor(app) == 0
        else:
            await press(pilot, "j")
            assert _a3_cursor(app) == 1
            await press(pilot, "k", "k")
            assert _a3_cursor(app) == 0
            for _ in range(20):
                await press(pilot, "j")
            assert _a3_cursor(app) == last
        assert _a3_is_open(app)


async def test_TC_6662_LLR_5811_1_board_selection_kept(tmp_path, frozen):
    """TC-6662 (LLR-5811.1): in the gantt with Pasarela de pagos selected, `↓ ↓ ↓ ↑ j k`
    with the panel open move only the tray cursor (to 2): the selected task and
    `stage_sel` are unchanged. NC: the arrows also move the board → the task changes: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await press(pilot, "3")
        app.jump_to("t-pagos")
        await settle(pilot)
        before = (app.selected_task_id, app.stage_sel)
        assert before[0] == "t-pagos"
        await _a3_open(pilot)
        await press(pilot, "down", "down", "down", "up", "j", "k")
        assert _a3_cursor(app) == 2
        assert (app.selected_task_id, app.stage_sel) == before


async def test_TC_6661_LLR_5811_2_reopen_at_top(tmp_path, frozen):
    """TC-6661 (LLR-5811.2): open, `↓ ↓`, close, open → cursor 0 and the panel paints
    `panel.196x62.visible_cursor_0`. NC: keep the last cursor → row 2: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, 2)
        await press(pilot, "y")
        assert not _a3_is_open(app)
        await _a3_open(pilot)
        assert _a3_cursor(app) == 0
        _a3_assert_painted(app, ex("panel", "196x62", "visible_cursor_0"))


@pytest.mark.parametrize("size", [(80, 24), (194, 29)], ids=["80x24", "194x29"])
async def test_TC_6663_LLR_5811_3_scroll(tmp_path, frozen, size):
    """TC-6663 (LLR-5811.3): the list scrolls just enough to show every line of the
    cursor row, the title row kept first — 80×24 on the last row paints
    `visible_cursor_last`, 194×29 on the report row `visible_cursor_report`. NC: scroll
    the title away → the first row is not `NOTICES`: RED."""
    sid = _a3_size_id(size)
    key, row = (("visible_cursor_last", ex("panel", sid, "last_row")) if size[0] == 80
                else ("visible_cursor_report", ex("panel", sid, "report_row")))
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, row)
        _a3_assert_painted(app, ex("panel", sid, key))


@pytest.mark.parametrize("case", ["new_notice", "row_gone"])
async def test_TC_6664_LLR_5811_4_cursor_identity(tmp_path, frozen, case):
    """TC-6664 (LLR-5811.4): the cursor on the `Capture` notice stays on it when a new
    notice arrives (one row lower); the cursor on Portal's roadblock (row 0), resolved by a
    follow-up written through `E` with the panel open, takes the next row (`Falta acceso
    VPN …`, now row 0). NC: keep the index → the cursor moves to another notice: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        if case == "new_notice":
            capture = _a3_row(_A3_CAPTURE["text"], "notice")
            await _a3_goto(pilot, capture)
            app.notify("one more notice", title="Links", severity="warning", markup=False)
            await settle(pilot)
            assert _a3_cursor(app) == capture + 1
            lines = _a3_cursor_lines(app)
            assert lines and f" {_A3_CAPTURE['source']}  " in lines[0], lines
        else:
            await press(pilot, "enter")                  # row 0: the gantt, `e1` selected
            assert tuple(app.stage_sel or ()) == tuple(ex("jump", "portal_e1", "stage_sel"))
            await press(pilot, "E")
            assert app._when_strip is not None
            await _a3_type(pilot, "Llame al proveedor next mon")
            await press(pilot, "enter")
            await settle(pilot)
            assert _a3_is_open(app)
            assert _a3_cursor(app) == 0
            lines = _a3_cursor_lines(app)
            assert lines and _A3_OE2["text"] in lines[0], lines


async def test_TC_6665_LLR_5811_5_click_jumps(tmp_path, frozen):
    """TC-6665 (LLR-5811.5): a left click on the second line of the `Falta acceso VPN`
    row puts the cursor on row 1 and jumps there: `jump.support_o_e2`. NC: select without
    the jump → the board stays Desarrollo: RED."""
    want = ex("panel", "196x62", "visible_cursor_0")
    row = _a3_row(_A3_OE2["text"], "silent")
    first = next(i for i, ln in enumerate(want) if _A3_OE2["text"] in ln)
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        r = _a3_tray(app).content_region
        await pilot.click(offset=(r.x + 2, r.y + first + 1))
        await settle(pilot)
        assert _a3_cursor(app) == row
        _a3_at(app, ex("jump", "support_o_e2"))


async def test_TC_6665_LLR_5811_5_click_on_chrome(tmp_path, frozen):
    """TC-6665 (LLR-5811.5): a click on the title row and on G1's rule does nothing — the
    cursor, the board, the view and the notices are as before. NC: a click on a rule takes
    the next row → the cursor moves: RED."""
    want = ex("panel", "196x62", "visible_cursor_0")
    rule = next(i for i, ln in enumerate(want) if ln.startswith("──"))
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, 1)
        before = (_a3_cursor(app), app._board_name(), app.view_mode, len(toolkit_notes(app)))
        r = _a3_tray(app).content_region
        for y in (0, rule):
            await pilot.click(offset=(r.x + 2, r.y + y))
            await settle(pilot)
            assert (_a3_cursor(app), app._board_name(), app.view_mode,
                    len(toolkit_notes(app))) == before
            assert _a3_is_open(app)


@pytest.mark.parametrize("key", ["3", "4", "]", "F", "a", "e"])
async def test_TC_6666_LLR_5811_6_other_keys_act(tmp_path, frozen, key):
    """TC-6666 (LLR-5811.6): at 196×62 with the panel open, `3` shows the gantt, `4` the
    kanban, `]` moves the selected task one phase, `F` focuses a project, `a` and `e`
    open the task form — each as with the panel closed; the board repaints
    `board_view_width` wide and the panel stays open (after the form's `esc` too). NC:
    swallow every key while open → `3` does not switch the view: RED."""
    from tray_fixture import PHASES
    width = ex("panel_geometry", "196x62", "board_view_width")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        if key in ("]", "F", "a", "e"):
            await press(pilot, "4")
            app.selected_task_id = "t-pagos"
            app.refresh_view()
            await settle(pilot)
        await _a3_open(pilot)
        name = {"]": "right_square_bracket"}.get(key, key)
        await press(pilot, name)
        if key == "3":
            assert app.view_mode == ex("jump", "portal_e1", "view")
        elif key == "4":
            assert app.view_mode == "kanban"
        elif key == "]":
            assert app.board.task_by_id("t-pagos").phase == PHASES[PHASES.index("Doing") + 1]
        elif key == "F":
            assert app.focused_project_id is not None
        elif key == "a":
            # integrator (E4): `a` opens the docked add strip (canon LLR-5661.1, batch 6
            # incS2), not the task form — "as it runs with the panel closed" (LLR-5811.6)
            strip = app._when_strip
            assert strip is not None and strip.kind == "add"
            assert strip.region.width == width
            assert _a3_is_open(app)
            await press(pilot, "escape")
            assert app._when_strip is None
        else:
            assert screen_name(app) == "TaskModal"
            assert _a3_is_open(app)
            await press(pilot, "escape")
            assert screen_name(app) != "TaskModal"
        assert _a3_is_open(app)
        assert _a3_board_width(app) == width


async def test_TC_6666_LLR_5811_6_strip_beside_the_side_panel(tmp_path, frozen):
    """TC-6666 (LLR-5811.6): at 196×62 with the panel open, `E` mounts its strip under the
    board, `board_view_width` (140) wide, and the panel stays open. NC: close the panel
    for `E` at 196 → the panel is hidden: RED."""
    width = ex("panel_geometry", "196x62", "board_view_width")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await press(pilot, "E")
        strip = app._when_strip
        assert strip is not None
        assert strip.region.width == width
        assert _a3_is_open(app)


_A3_NARROW = [(80, 24), (118, 30)]
_A3_NARROW_IDS = ["80x24", "118x30"]


@pytest.mark.parametrize("size", _A3_NARROW, ids=_A3_NARROW_IDS)
@pytest.mark.parametrize("key", ["E", "a"])
async def test_TC_6676_LLR_5811_7_board_key_closes_first(tmp_path, frozen, key, size):
    """TC-6676 (LLR-5811.7, E3-P0-3): below 120 columns with the full-width panel open,
    `E` closes it first — the strip is `W` wide, focused, and the cell under its first
    column is the strip's (`get_widget_at`); `a` closes it under the task form. NC: run
    the action with the panel open → `get_widget_at` finds `#tray`: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await press(pilot, key)
        if key == "a":
            # integrator (E4): `a` opens the docked add strip (canon LLR-5661.1), so "under
            # the task form" reads "under the add strip": the panel closed first, the strip
            # `W` wide and focused, the cell under its first column the strip's
            strip = app._when_strip
            assert strip is not None and strip.kind == "add"
            assert not _a3_is_open(app)
            assert strip.region.width == size[0]
            under, _region = app.screen.get_widget_at(1, strip.region.y)
            assert under is app.focused and strip in under.ancestors_with_self
            return
        assert not _a3_is_open(app)
        strip = app._when_strip
        assert strip is not None and strip.region.width == size[0]
        under, _region = app.screen.get_widget_at(1, strip.region.y)
        assert under is strip or strip in under.ancestors_with_self, under
        focused = app.focused
        assert focused is not None and (focused is strip or strip in focused.ancestors), focused


@pytest.mark.parametrize("size", _A3_NARROW, ids=_A3_NARROW_IDS)
async def test_TC_6676_LLR_5811_7_enter_closes_after_the_jump(tmp_path, frozen, size):
    """TC-6676 (LLR-5811.7): below 120 columns `↵` on row 0 jumps (`jump.portal_e1`) and
    then closes the panel; the gantt shows `W` wide. NC: close before `details` → `↵`
    opens the task details instead of jumping: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await press(pilot, "enter")
        assert not _a3_is_open(app)
        _a3_at(app, ex("jump", "portal_e1"))
        await _a3_layout_settled(pilot)
        assert _a3_board_width(app) == size[0]


@pytest.mark.parametrize("size", _A3_NARROW, ids=_A3_NARROW_IDS)
async def test_TC_6676_LLR_5811_7_refusal_keeps_it_open(tmp_path, frozen, size):
    """TC-6676 (LLR-5811.7): below 120 columns `↵` on a row whose board's file went
    missing gives the shipped refusal (`jump.refusals.missing`) and the panel stays open.
    NC: close the panel on every `↵` → it is hidden after the refusal: RED."""
    app, built, legal_text = _a3_missing_legal(tmp_path)
    rows_ = _a3_live_rows([legal_text], [_A3_CALIDAD])
    path = built["paths"][_A3_MISSING]
    async with app.run_test(size=size, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, rows_.index(legal_text))
        path.unlink()
        await press(pilot, "enter")
        _a3_assert_refusal(app, _A3_REF["missing"].replace("<boards>/" + path.name,
                                                          str(path)), "Boards")
        assert _a3_is_open(app)
        assert app._board_name() == _A3_DEV


# =========================================================================== #
# HLR-5812 — `↵` goes there
# =========================================================================== #
async def test_AT_5812_enter_goes_there(tmp_path, frozen):
    """AT-5812 (HLR-5812, LLR-5812.1-.2): at 196×62 `↵` on row 0 reaches
    `jump.portal_e1`, on row 1 `jump.support_o_e2` (another board), on the `11:15`
    outcome Pruebas de carga back on Desarrollo — the panel open after each. NC: close the
    panel after a jump → it is hidden: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await press(pilot, "enter")
        _a3_at(app, ex("jump", "portal_e1"))
        assert _a3_is_open(app)
        await _a3_goto_row(pilot, _a3_row(_A3_OE2["text"], "silent"))
        await press(pilot, "enter")
        _a3_at(app, ex("jump", "support_o_e2"))
        assert _a3_is_open(app)
        target = _a3_row(_A3_CURRENT["text"], "notice")
        for _ in range(target - _a3_cursor(app)):
            await press(pilot, "down")
        assert _a3_cursor(app) == target
        await press(pilot, "enter")
        assert app._board_name() == _A3_DEV
        assert app.selected_task_id == _A3_CURRENT["target"]["id"]
        assert _a3_is_open(app)


@pytest.mark.parametrize("case", ["same_board", "other_board", "lens"])
async def test_TC_6667_LLR_5812_1_entry_jump(tmp_path, frozen, case):
    """TC-6667 (LLR-5812.1): `↵` on row 0 → `jump.portal_e1` (gantt, Portal focused, `e1`
    selected); on row 1 → `jump.support_o_e2`, the board switched to Operación; inside a
    `#` lens the lens is left first, then `jump.portal_e1`. NC: skip the switch → the
    board stays Desarrollo: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        if case == "lens":
            await press(pilot, "4")
            app.enter_lens("*")
            await settle(pilot)
            assert app._lens_on()
        await _a3_open(pilot)
        if case == "other_board":
            await _a3_goto(pilot, _a3_row(_A3_OE2["text"], "silent"))
        await press(pilot, "enter")
        if case == "lens":
            assert not app._lens_on() and app.lens_tag is None
        _a3_at(app, ex("jump", "support_o_e2" if case == "other_board" else "portal_e1"))


async def test_TC_6668_LLR_5812_1_panel_stays_open(tmp_path, frozen):
    """TC-6668 (LLR-5812.1): at 196×62 after `↵` on row 0 the panel is still open and the
    cursor still on row 0. NC: close the panel after the jump → hidden: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await press(pilot, "enter")
        _a3_at(app, ex("jump", "portal_e1"))
        assert _a3_is_open(app)
        assert _a3_cursor(app) == 0


async def test_TC_6669_LLR_5812_2_task_jump(tmp_path, frozen):
    """TC-6669 (LLR-5812.2): from Comercial (switched through the home), `↵` on the
    `11:15` outcome row opens Desarrollo and selects Pruebas de carga, as the details'
    link jump does; the panel stays open. NC: skip the switch → the selection stays on
    Comercial: RED."""
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await press(pilot, "B")
        await press(pilot, "right", "enter")
        assert app._board_name() == _A3_COM
        await press(pilot, "4")
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, _A3_CURRENT["text"]))
        await press(pilot, "enter")
        assert app._board_name() == _A3_DEV
        assert app.selected_task_id == _A3_CURRENT["target"]["id"]
        assert _a3_is_open(app)


async def test_TC_6669_LLR_5812_2_archived_task(tmp_path, frozen):
    """TC-6669 (LLR-5812.2): Pruebas de carga archived with `x`; `↵` on its `11:15`
    outcome row gives the shipped `<title> is archived — v shows it` and selects nothing
    else. NC: select the archived task anyway → no notice: RED."""
    from taskboard.views import clip
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await press(pilot, "4")
        app.selected_task_id = CARGA_ID
        app.refresh_view()
        await settle(pilot)
        await press(pilot, "x")
        task = app.board.task_by_id(CARGA_ID)
        assert task.archived
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, _A3_CURRENT["text"]))
        await press(pilot, "enter")
        n = _a3_newest(app)
        assert str(n.message) == f"{clip(task.title, 40)} is archived — v shows it"
        assert app.selected_task_id != CARGA_ID
        assert _a3_is_open(app)


# =========================================================================== #
# HLR-5813 — refusals
# =========================================================================== #
async def test_AT_5813_refusals_never_crash(tmp_path, frozen):
    """AT-5813 (HLR-5813, LLR-5813.1-.5): over the fixture plus Legal (its file written,
    then deleted) and Archivo (then unregistered): the stageless Globex roadblock says
    `jump.globex_g_e1_not_drawn`, the Calidad row does nothing, the deleted Legal gives
    `jump.refusals.missing`, the unregistered Archivo `jump.refusals.unregistered`; no
    file is created, the app keeps running. NC: open a board with `Board.load` → the
    missing Legal is seeded: RED."""
    archivo = _A3_REF["unregistered"].split(" is no longer")[0]
    legal = _a3_copy_support(_A3_MISSING)
    arch = _a3_copy_support(archivo)
    app, built = fixture_app(tmp_path, projects={_A3_MISSING: [legal]},
                             extra=[(archivo, [arch])])
    rows_ = _a3_live_rows([legal["entries"][0]["text"], arch["entries"][0]["text"]],
                          [_A3_CALIDAD])
    globex = _A3_GLOBEX["text"]
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, rows_.index(globex))
        await press(pilot, "enter")
        _a3_assert_refusal(app, ex("jump", "globex_g_e1_not_drawn", "message"),
                           _A3_REF["title"])
        await press(pilot, "down")                       # Legal's roadblock
        assert _a3_cursor(app) == rows_.index(legal["entries"][0]["text"])
        built["paths"][_A3_MISSING].unlink()
        names = sorted(p.name for p in built["folder"].iterdir())
        await press(pilot, "enter")
        _a3_assert_refusal(app, _A3_REF["missing"].replace(
            "<boards>/" + built["paths"][_A3_MISSING].name, str(built["paths"][_A3_MISSING])), "Boards")
        await press(pilot, "down")                       # Archivo's roadblock
        app.registry.entries[:] = [e for e in app.registry.entries if e.name != archivo]
        await press(pilot, "enter")
        _a3_assert_refusal(app, _A3_REF["unregistered"], _A3_REF["title"])
        await _a3_goto_row(pilot, rows_.index(_A3_CALIDAD))
        count = len(toolkit_notes(app))
        await press(pilot, "enter")
        assert len(toolkit_notes(app)) == count
        assert sorted(p.name for p in built["folder"].iterdir()) == names
        assert _a3_is_open(app)


@pytest.mark.parametrize("case", ["missing", "unreadable", "unreadable_patched"])
async def test_TC_6670_LLR_5813_1_board_refused(tmp_path, frozen, case):
    """TC-6670 (LLR-5813.1): a row on Legal whose file was deleted → `jump.refusals.
    missing` (its path resolved); a row on a board in a mode-000 folder (POSIX) and on a
    board whose existence check raises `PermissionError` (patched `Path.exists`, every OS,
    as LLR-2202.2's tests) → `jump.refusals.unreadable_template`; the open board, its view
    and the panel are kept. NC: open it through `Board.load` → `legal.json` created: RED."""
    if case == "unreadable" and (os.name != "posix"
                                 or (hasattr(os, "geteuid") and os.geteuid() == 0)):
        pytest.skip("a mode-000 folder denies reading only to a non-root POSIX user; "
                    "the `unreadable_patched` arm covers this OS")
    if case == "missing":
        app, built, text = _a3_missing_legal(tmp_path)
        path, name = built["paths"][_A3_MISSING], _A3_MISSING
        rows_ = _a3_live_rows([text], [_A3_CALIDAD])
    else:
        name = "Cerrado"                                  # this file's own board
        locked = _a3_copy_support(name)
        built = write_fixture(tmp_path)
        path = tmp_path / "locked" / "cerrado.json"
        write_board(path, [locked])
        write_registry(built["reg"], built["entries"] + [("bz", name, "pink", path)],
                       built["entries"][0][0])
        app = make_app(built)
        text = locked["entries"][0]["text"]
        rows_ = _a3_live_rows([text], _A3_BAD)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, rows_.index(text))
        view = app.view_mode
        if case == "missing":
            path.unlink()
            await press(pilot, "enter")
        elif case == "unreadable":
            from taskboard.boards import file_state
            os.chmod(path.parent, 0)
            try:
                # the SHIPPED switch refusal is the threshold (LLR-5813.1): `file_state`
                # reads a mode-000 folder as unreadable on Python < 3.14 (its
                # `Path.exists` raises) but as missing on 3.14 (it returns False), so
                # the expected wording follows what the shipped check says on this run
                locked_state = file_state(path)
                await press(pilot, "enter")
            finally:
                os.chmod(path.parent, 0o700)
        else:
            real = Path.exists

            def exists(self, *a, **k):
                if str(self) == str(path):
                    raise PermissionError(13, "Permission denied", str(self))
                return real(self, *a, **k)
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(Path, "exists", exists)
                await press(pilot, "enter")
        if case == "missing":
            want = _A3_REF["missing"].replace("<boards>/" + path.name, str(path))
        elif case == "unreadable" and locked_state == "file missing":
            want = (_A3_REF["missing"].replace(_A3_MISSING + ":", name + ":", 1)
                    .replace("<boards>/" + built["paths"][_A3_MISSING].name, str(path)))
        else:
            want = (_A3_REF["unreadable_template"].replace("<name>", name)
                    .replace("<path>", str(path)))
        _a3_assert_refusal(app, want, "Boards")
        assert app._board_name() == _A3_DEV and app.view_mode == view
        assert _a3_is_open(app)


async def test_TC_6670_LLR_5813_1_nothing_written(tmp_path, frozen):
    """TC-6670 (LLR-5813.1): the missing-Legal refusal writes nothing — every file under
    the fixture is byte- and mtime-identical and `legal.json` is not created; the open
    board, its view and the panel are kept. NC: `Board.load` → `legal.json` seeded: RED."""
    app, built, text = _a3_missing_legal(tmp_path)
    rows_ = _a3_live_rows([text], [_A3_CALIDAD])
    path = built["paths"][_A3_MISSING]
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, rows_.index(text))
        path.unlink()
        before = snapshot(tmp_path)
        view = app.view_mode
        await press(pilot, "enter")
        assert str(_a3_newest(app).message).startswith(_A3_REF["missing"].split("(")[0] + "(")
        assert snapshot(tmp_path) == before
        assert not path.exists()
        assert (app._board_name(), app.view_mode, _a3_is_open(app)) == (_A3_DEV, view,
                                                                        True)


async def test_TC_6671_LLR_5813_2_unregistered_board(tmp_path, frozen):
    """TC-6671 (LLR-5813.2): a row on Archivo, removed from the registry while the panel
    is open → `jump.refusals.unregistered`, title `Notices`; nothing else changes. NC:
    look the board up by name or path on disk → Archivo is opened: RED."""
    archivo = _A3_REF["unregistered"].split(" is no longer")[0]
    arch = _a3_copy_support(archivo)
    app, built = fixture_app(tmp_path, extra=[(archivo, [arch])])
    rows_ = _a3_live_rows([arch["entries"][0]["text"]],
                          [r[1] for r in ex("panel", "196x62", "rows") if r[0] == "bad"])
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, rows_.index(arch["entries"][0]["text"]))
        app.registry.entries[:] = [e for e in app.registry.entries if e.name != archivo]
        before = (app._board_name(), app.view_mode, snapshot(tmp_path))
        await press(pilot, "enter")
        _a3_assert_refusal(app, _A3_REF["unregistered"], _A3_REF["title"])
        assert (app._board_name(), app.view_mode, snapshot(tmp_path)) == before
        assert _a3_is_open(app)


async def test_TC_6671_LLR_5813_2_unlisted_open_board(tmp_path, frozen):
    """TC-6671 (LLR-5813.2, E3-P0-14): an outcome recorded on the board this run was opened
    on (`--open`, unlisted), then `B` + `enter` onto Desarrollo; `↵` on that outcome →
    `jump.refusals.unlisted_template` with the board's label. NC: say "no longer one of
    your boards" for it → untrue: RED."""
    from taskboard.boards import name_for
    built = write_fixture(tmp_path)
    unlisted = tmp_path / "unlisted" / "desarrollo.json"
    write_board(unlisted, LAYOUT[0][2])
    app = make_app(built, board_path=unlisted)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await settle(pilot)
        assert app.board_id is None
        label = app.board.label[0]
        await press(pilot, "3")
        app.jump_to(CARGA_ID)
        await settle(pilot)
        await press(pilot, "greater_than_sign")
        assert app.query_one("#statusline").outcome == (_A3_CURRENT["text"], True)
        await press(pilot, "B")
        assert screen_name(app) == "BoardsHome"
        await press(pilot, "enter")
        assert app._board_name() == _A3_DEV and app.board_id is not None
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, _A3_CURRENT["text"]))
        await press(pilot, "enter")
        names = {label, name_for(unlisted)}
        wants = {_A3_REF["unlisted_template"].replace("<name>", n) for n in names}
        n = _a3_newest(app)
        assert str(n.message) in wants, (n.message, wants)
        assert (str(n.title), n.severity) == (_A3_REF["title"], _A3_REF["severity"])
        assert app._board_name() == _A3_DEV


@pytest.mark.parametrize("case", ["renamed", "name_taken"])
async def test_TC_6671_LLR_5813_2_board_found_by_path_not_name(tmp_path, frozen, case):
    """TC-6671 (LLR-5813.2/4; E4 mutfix, R-E4-B8-20): the `11:15` outcome on Desarrollo is
    recorded, then from Comercial, the panel open on that outcome, the registry changes under
    it. `renamed`: Desarrollo's entry is renamed — the same file — so `↵` still finds it by
    its path and selects Pruebas de carga. `name_taken`: Desarrollo leaves the registry and
    Operación takes its name, so `↵` refuses with `jump.refusals.unregistered` and Comercial
    stays open. NC: look the board up by name → `renamed` refuses, `name_taken` opens
    Operación: RED."""
    app, built = fixture_app(tmp_path)
    other = next(n for n, _f, ps, _t in LAYOUT if ps and n not in (_A3_DEV, _A3_COM))
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await press(pilot, "B")
        await press(pilot, "right", "enter")
        assert app._board_name() == _A3_COM
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, _A3_CURRENT["text"]))
        entries = app.registry.entries          # changed while the panel is open
        i = next(i for i, e in enumerate(entries) if e.name == _A3_DEV)
        if case == "renamed":
            entries[i] = replace(entries[i], name=f"{_A3_DEV} 2027")
        else:
            del entries[i]
            j = next(j for j, e in enumerate(entries) if e.name == other)
            entries[j] = replace(entries[j], name=_A3_DEV)
        await press(pilot, "enter")
        if case == "renamed":
            assert Path(app.board.path) == Path(built["paths"][_A3_DEV])
            assert app.selected_task_id == _A3_CURRENT["target"]["id"]
        else:
            archivo = _A3_REF["unregistered"].split(" is no longer")[0]
            _a3_assert_refusal(app, _A3_REF["unregistered"].replace(archivo, _A3_DEV, 1),
                               _A3_REF["title"])
            assert app._board_name() == _A3_COM


@pytest.mark.skipif(os.name != "nt", reason="Windows paths compare without regard to case; "
                    "POSIX compares by case, as its file system does (runs on windows-latest)")
async def test_TC_6671_LLR_5813_2_windows_path_case(tmp_path, frozen):
    """TC-6671 (LLR-5813.2, E3-P0-14; partial: windows-latest): Desarrollo's registry path
    re-cased after the `11:15` outcome was recorded; from Comercial, `↵` on that outcome
    finds Desarrollo by `Path` equality and selects Pruebas de carga. NC: compare path
    strings → "no longer a listed board": RED."""
    app, built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await press(pilot, "B")
        await press(pilot, "right", "enter")
        assert app._board_name() == _A3_COM
        i = next(i for i, e in enumerate(app.registry.entries) if e.name == _A3_DEV)
        e = app.registry.entries[i]
        app.registry.entries[i] = replace(e, path=str(e.path).swapcase())
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, _A3_CURRENT["text"]))
        await press(pilot, "enter")
        assert app._board_name() == _A3_DEV
        assert app.selected_task_id == _A3_CURRENT["target"]["id"]


@pytest.mark.parametrize("spelling", ["relative", "case"])
async def test_TC_E5_B8_4_LLR_5813_2_jump_by_the_board_key(tmp_path, frozen, monkeypatch,
                                                           spelling):
    """TC-E5-B8-4 (LLR-5813.2, E5-B8-4): Desarrollo opened as `--open` passes a typed path —
    relative to the working folder, or (windows-latest) with its letters' case changed — so
    the session's outcomes carry that spelling as their target's board path. Then `B` onto
    Comercial, the panel, `↵` on the `11:15` outcome → Desarrollo opens and Pruebas de carga is
    selected; no refusal. Why: the board is listed — the registry knows it by `boards._key`,
    one spelling per file — and a jump refused as "no longer a listed board" is untrue.
    NC: compare the spellings (`Path(e.path) == Path(target)`, the E4 tree) → `Desarrollo is
    no longer a listed board. Nothing was opened.`: RED."""
    if spelling == "case" and os.name != "nt":
        pytest.skip("a case-changed path names another file on POSIX (runs on windows-latest)")
    built = write_fixture(tmp_path)
    dev = built["paths"][_A3_DEV]
    if spelling == "relative":
        monkeypatch.chdir(tmp_path)
        typed = os.path.relpath(dev, tmp_path)
    else:
        typed = str(dev).swapcase()
    app = make_app(built, board_path=typed)           # as `open_app` passes `--open PATH`
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        assert str(app.board.path) == str(Path(typed)) and app.board_id is not None
        target = next(n.target for n in notices(app) if field(n, "text") == _A3_CURRENT["text"])
        assert str(target.board_path) == str(Path(typed))
        await press(pilot, "B")
        await press(pilot, "right", "enter")
        assert app._board_name() == _A3_COM
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, _A3_CURRENT["text"]))
        before = len(notices(app))
        await press(pilot, "enter")
        said = [field(n, "text") for n in notices(app)[:len(notices(app)) - before]
                if field(n, "severity") != "outcome"]
        assert said == [], said
        assert app._board_name() == _A3_DEV
        assert app.selected_task_id == _A3_CURRENT["target"]["id"]


@pytest.mark.parametrize("case", ["roadblock", "task", "long_label"])
async def test_TC_6672_LLR_5813_3_gone(tmp_path, frozen, case):
    """TC-6672 (LLR-5813.3): Portal's roadblock removed from `desarrollo.json` while the
    panel is open on Comercial → `jump.refusals.gone_roadblock`; Pruebas de carga removed
    from the open board → its outcome row says `gone_notice`, a longer outcome
    `gone_notice_long` (the label cut at 40); the selection is left. NC: call the shipped
    task jump unguarded → it returns silently: RED."""
    from taskboard.views import clip
    if case == "roadblock":
        app, built = fixture_app(tmp_path, open_name=_A3_COM)
    else:
        app, built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await start(pilot)
        if case == "roadblock":
            assert app._board_name() == _A3_COM
            await _a3_open(pilot)
            assert _a3_cursor(app) == _a3_row(_A3_E1["text"], "silent")
            path = built["paths"][_A3_DEV]
            data = json.loads(path.read_text(encoding="utf-8"))
            gone = _A3_E1["entry_id"]
            for p in data["projects"]:
                p["entries"] = [e for e in p.get("entries", [])
                                if e["id"] != gone and e.get("parent") != gone]
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            await press(pilot, "enter")
            _a3_assert_refusal(app, _A3_REF["gone_roadblock"], _A3_REF["title"])
            assert gone not in tuple(app.stage_sel or ())
            return
        await replay_session(app, pilot, frozen)
        text, want = _A3_CURRENT["text"], _A3_REF["gone_notice"]
        if case == "long_label":
            text = ex("status_line", "196", "line_long").split(_A3_UNDO)[0].rstrip()
            want = _A3_REF["gone_notice_long"]
            assert "…" not in text and want.endswith(clip(text, 40))
            app.selected_task_id = CARGA_ID
            app.say_outcome(text, True)
            await settle(pilot)
        app.selected_task_id = "t-pagos"
        task = app.board.task_by_id(CARGA_ID)
        app.board.tasks.remove(task)
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_notice_row(app, text))
        await press(pilot, "enter")
        _a3_assert_refusal(app, want, _A3_REF["title"])
        assert app.selected_task_id == "t-pagos"


async def test_TC_6673_LLR_5813_4_not_drawn(tmp_path, frozen):
    """TC-6673 (LLR-5813.4): `↵` on Portal Globex's roadblock (a stageless project) opens
    Operación and says `jump.globex_g_e1_not_drawn` (title `Notices`), keeping the board's
    own selection off it. NC: say nothing → no notice: RED."""
    globex = _A3_GLOBEX
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await _a3_ready(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, _a3_row(globex["text"], "silent"))
        await press(pilot, "enter")
        _a3_assert_refusal(app, ex("jump", "globex_g_e1_not_drawn", "message"),
                           _A3_REF["title"])
        assert app._board_name() == ex("jump", "globex_g_e1_not_drawn", "board")
        assert globex["entry_id"] not in tuple(app.stage_sel or ())
        assert _a3_is_open(app)


@pytest.mark.parametrize("case", ["bad_row", "notice"])
async def test_TC_6674_LLR_5813_5_no_target(tmp_path, frozen, case):
    """TC-6674 (LLR-5813.5): `↵` on `Calidad: file unreadable` and on the `12:20 Capture`
    notice (no target) leaves the painted frame, the tray, the toolkit list, the cursor,
    the board, the view and the selection identical. NC: say `Nothing to go to` → a
    notice is recorded: RED."""
    text = _A3_CALIDAD if case == "bad_row" else _A3_CAPTURE["text"]
    row = _a3_row(text, "bad" if case == "bad_row" else "notice")
    app, _built = fixture_app(tmp_path)
    async with app.run_test(size=_A3_SIDE, notifications=True) as pilot:
        await start(pilot)
        ToastClock(app)                    # the toast row stays while the frame is compared
        await replay_session(app, pilot, frozen)
        await _a3_open(pilot)
        await _a3_goto(pilot, row)
        before = _a3_frame(app)
        await press(pilot, "enter")
        assert _a3_frame(app) == before
