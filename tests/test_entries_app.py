"""incG2 — the entry log on `E`, through the running app (batch 2026-12-17-batch-03 · US-5702).

AT-5711..AT-5717, AT-5719 · HLR-5711..HLR-5717, HLR-5719 · LLR-5711.1, LLR-5713.1-.6,
LLR-5715.1, LLR-5716.1-.4, LLR-5717.1-.4, LLR-5717.6-.8, LLR-5719.1-.5 · TC-6341, TC-6348..
TC-6353, TC-6358, TC-6361..TC-6367, TC-6372..TC-6380 (their pilot parts).

Why it matters: the owner logs what happens to a stage on ONE line while he looks at his
board — the line must open where he is (never a modal), say exactly what Enter will write,
write it once to the stage he selected and to the file, leave every other key of the board
alone while he types, and be undone by one `u`. A save that fails must leave memory, file
and undo stack as they were, and say so — never a traceback, never a half-written log.

Every AT runs `TaskboardApp` with `app.run_test` over boards in `tmp_path`, pressing the
real keys (`E`, `esc`, `enter`, `ctrl+m`, `u`, the terminal key names); selections are set
through incG3's one seam `app.stage_sel` (set directly until incG3 lands, R-E3-3). Every
expected value is read from `incG2/examples/examples.json`, every typed line and selection
from the committed examples script (`entries_fixture`).
"""
from __future__ import annotations

import copy
import json
from datetime import date

import pytest
from textual import events
from textual.screen import ModalScreen

from entries_fixture import (CLEAN_IN, COMMIT_IN, ECHO_IN, EX, FX, GHOST_IN, KEYS, MSG,  # noqa: F401
                             NAMED, OUTCOME_IN, PLAN_IN, SEL_CASES, STAGE_NAMES, TODAY,
                             SaveSpy, alone_board, boot, canonical, entries_mod, entry_dict, ex,
                             frozen, full_board, ghost_board, main_board, make_app, need,
                             no_clipboard, nothing_sent, open_entry, painted, painted_echo,
                             plan_get, project_of, project_rec, put_line, read_entries, record,
                             select, sel, settle, single_board, status, stored_entries, strips,
                             TARGETS_IN, the_strip, toasts_with, type_keys, write_board)

S3 = ("stage", "p-portal", "s3")
WIDE = (196, 40)


def _ids(app, pid="p-portal") -> list:
    return [e["id"] for e in read_entries(project_of(app, pid))]


def _new(app, before: list, pid="p-portal") -> list[dict]:
    return [e for e in read_entries(project_of(app, pid)) if e["id"] not in before]


def _file_entries(path, pid="p-portal"):
    return record(path, pid).get("entries", "<absent>")


def _open_ids(app, today=TODAY) -> list:
    fn = need("taskboard.entries", "open_roadblocks")
    return [rb.entry.id for rb in fn(project_of(app), today)]


def _rb(app, rid):
    fn = need("taskboard.entries", "open_roadblocks")
    return next(rb for rb in fn(project_of(app), TODAY) if rb.entry.id == rid)


def _without(d: dict, *keys) -> dict:
    return {k: v for k, v in d.items() if k not in keys}


def _strip_open_and_focused(app) -> None:
    _st, inp, _e, _h = the_strip(app)
    assert app.focused is inp, f"focus is on {app.focused!r}, not the strip input"


def _warnings(app, prefix: str) -> list:
    hits = [n for n in app._notifications if str(n.message).startswith(prefix)]
    for n in hits:
        assert n.severity == "warning", n.severity
        assert n.markup is False, "the warning was sent as markup"
    return hits


async def _commit(pilot, line: str, key: str = "enter") -> None:
    await put_line(pilot, line)
    await pilot.press(key)
    await settle(pilot)


async def _back_to_main(pilot) -> None:
    for _ in range(4):
        if len(pilot.app.screen_stack) == 1:
            return
        await pilot.press("escape")
        await settle(pilot)
    assert len(pilot.app.screen_stack) == 1, type(pilot.app.screen).__name__


async def _log(pilot, line: str, selection, key: str = "enter") -> None:
    """Select, `E`, the line, Enter."""
    select(pilot.app, stage_sel=selection)
    await open_entry(pilot)
    await _commit(pilot, line, key)


def _rows(app) -> list:
    """The stage gantt's drawn, selectable rows in order (incG3's row map, LLR-5729.1)."""
    return [app._stage_rows[i] for i in sorted(app._stage_rows)]


async def _on_row(pilot, row) -> None:
    """Select `row` of the stage gantt with the owner's keys: `3` shows the gantt, then
    `down`/`up` walk its drawn rows (LLR-5729.1) until `row` is the selection."""
    app = pilot.app
    if app.view_mode != "gantt":
        await pilot.press("3")
        await settle(pilot)
    assert row in _rows(app), f"{row} is not a row the stage gantt draws: {_rows(app)}"
    for _ in range(len(_rows(app))):
        if app.stage_sel == row:
            break
        rows = _rows(app)
        here = rows.index(app.stage_sel) if app.stage_sel in rows else -1
        await pilot.press("down" if rows.index(row) > here else "up")
        await settle(pilot)
    assert app.stage_sel == row, (app.stage_sel, row)


async def _on_twin_row(pilot, selection) -> tuple:
    """The pilot half of a selected entry the stage gantt never draws (conductor ruling at
    the incG3+G4 integration). incG3 draws a row only for a stage, a task and an OPEN
    roadblock, and heals any other `stage_sel` before `E` reads it (LLR-5729.1), so a
    selected note or resolved roadblock is a layer-0 premise (`tests/test_entries.py`
    calls the target/echo functions with it). Here the owner's keys select the row he
    sees that entry under — its stage's row, the same target project and stage
    (LLR-5717.1) — which is returned."""
    app = pilot.app
    if app.view_mode != "gantt":
        await pilot.press("3")
        await settle(pilot)
    kind, pid, eid = selection
    assert kind == "entry" and sel(selection) not in _rows(app), (selection, _rows(app))
    (entry,) = [e for e in read_entries(project_of(app, pid)) if e["id"] == eid]
    row = ("stage", pid, entry["stage"])
    target = need("taskboard.entries", "entry_target")
    same = [(t[0].id, t[1].id) for t in (target(app.board, sel(selection), TODAY),
                                         target(app.board, row, TODAY))]
    assert same[0] == same[1], same
    await _on_row(pilot, row)
    return row


# =========================================================================== #
# AT-5711 / HLR-5711 — the stored entry and the one reader
# =========================================================================== #
async def test_tc_6341_a_roadblock_commit_writes_one_ten_key_object(frozen, tmp_path):
    """TC-6341 (LLR-5711.1, AT-5711): `E`, `b: el proveedor no entrega los certificados
    @maria next mon +jlo`, `enter` on `s3` → the project's board-file list gains one object
    with the ten `entry_keys` in order, equal to `stored.roadblock` but its generated id;
    `p-app`, which has no entries, gains no `entries` key — 2/2.
    NC: `"entries": []` written on every project."""
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        before = _file_entries(path)
        line, selection = PLAN_IN["roadblock_owner"]
        await _log(pilot, line, selection)
        after = _file_entries(path)
        assert after[:len(before)] == before
        (obj,) = after[len(before):]
        assert list(obj) == KEYS
        assert obj["id"] and obj["id"] not in [e["id"] for e in before]
        assert _without(obj, "id") == _without(ex("stored", "roadblock"), "id")
        assert "entries" not in record(path, "p-app")


async def test_at_5711_hostile_board_files_open_and_read_safely(frozen, tmp_path):
    """AT-5711 (LLR-5711.3, LLR-5711.4): board files whose `entries` is 7, a list of
    non-objects, a bad kind, a bad `at`, a missing id, a repeated id, 1,001 items or a
    hostile row → the app opens with no traceback and the one reader returns the
    `hostile_read` rows."""
    cases = {**FX["hostile_cases"], "hostile_fields": [FX["hostile_entry"]],
             "over_max_len": FX["many"]}
    for name, value in cases.items():
        path = main_board(tmp_path / name / "board.json", portal_entries=value)
        app = make_app(path)
        async with app.run_test(size=(118, 30)) as pilot:
            await boot(pilot)
            got = read_entries(project_of(app))
            if name == "hostile_fields":
                assert got == ex("hostile_read", name)
            elif name == "over_max_len":
                assert len(got) == ex("hostile_read", name)
            else:
                assert [f"{e['id']}|{e['text']}" for e in got] == ex("hostile_read", name), name
            assert type(app.screen).__name__ != "BoardsHome"


# =========================================================================== #
# AT-5712 / HLR-5712 — open roadblocks on the opened board, then `r:`
# =========================================================================== #
async def test_at_5712_open_roadblocks_and_a_resolution_through_E(frozen, tmp_path):
    """AT-5712 (LLR-5712.1-.3, LLR-5716.2): the opened board's open roadblocks are `e4`
    then `e6`; `stage_blocked` follows `stage_blocked`; `E`, `r:` on `e6` → `e6` leaves
    the open list and `s3` stays blocked by `e4`."""
    path = main_board(tmp_path / "board.json")
    app = make_app(path)
    blocked = need("taskboard.entries", "stage_blocked")
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        assert _open_ids(app) == list(ex("open_roadblocks"))
        for sid, want in ex("stage_blocked").items():
            assert blocked(project_of(app), None if sid == "null" else sid, TODAY) is want
        line, selection = PLAN_IN["resolved_blank"]
        await _log(pilot, line, selection)
        assert _open_ids(app) == [i for i in ex("open_roadblocks") if i != selection[2]]
        assert blocked(project_of(app), "s3", TODAY) is True


# =========================================================================== #
# AT-5713 / HLR-5713 — the entry strip on `E`
# =========================================================================== #
async def test_tc_6348_the_key_bar_shows_E_Entry(frozen, tmp_path):
    """TC-6348 (LLR-5713.1, pilot half): the painted primary key bar shows `E Entry`."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE) as pilot:
        await boot(pilot)
        bar = app.query_one("#keybar")
        assert ex("key_token") in painted(app, bar)


async def test_tc_6349_E_opens_one_docked_entry_strip(frozen, tmp_path):
    """TC-6349 (LLR-5713.2): `E` on the gantt and on the kanban opens ONE `WhenStrip` of
    kind `entry`, empty, focused, with the placeholder, docked above the status bar, no
    modal; `E` again, and `E` while the due or add strip is open, leave one strip — 3/3.
    NC: a `ModalScreen`, or a second strip."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        for view_key in ("3", "4"):
            await pilot.press(view_key)
            await settle(pilot)
            select(app, stage_sel=S3)
            st, inp, _e, _h = await open_entry(pilot)
            assert inp.value == ""
            assert app.focused is inp
            assert inp.placeholder == ex("placeholder") == MSG["placeholder"]
            assert len(app.screen_stack) == 1
            assert not any(isinstance(s, ModalScreen) for s in app.screen_stack)
            assert st.region.bottom <= app.query_one("#statusbar").region.y
            await pilot.press("E")
            await settle(pilot)
            assert len(strips(app)) == 1
            await pilot.press("escape")
            await settle(pilot)
            assert strips(app) == []
        app.selected_task_id = "t-sso"
        for opener in ("d", "a"):
            await pilot.press(opener)
            await settle(pilot)
            assert len(strips(app)) == 1
            kind = strips(app)[0].kind
            await pilot.press("E")
            await settle(pilot)
            assert len(strips(app)) == 1 and strips(app)[0].kind == kind, opener
            await pilot.press("escape")
            await settle(pilot)
            assert strips(app) == []


async def test_tc_6349_E_opens_no_strip_over_another_screen(frozen, tmp_path):
    """TC-6349 (LLR-5713.2): `E` on the boards home, over a modal, in the capture view and
    in the Added list opens no strip."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        for opener, name in (("B", "BoardsHome"), ("question_mark", None),
                             ("n", "CaptureView"), ("N", "AddedList")):
            await pilot.press(opener)
            await settle(pilot)
            if name is None:
                assert isinstance(app.screen, ModalScreen), type(app.screen).__name__
            else:
                assert type(app.screen).__name__ == name, type(app.screen).__name__
            await pilot.press("E")
            await settle(pilot)
            assert strips(app) == [], opener
            await _back_to_main(pilot)
            assert strips(app) == []


async def test_tc_6349_a_second_entry_strip_action_mounts_no_second_strip(frozen, tmp_path):
    """TC-6349 (LLR-5713.2, HLR-5713's NC «a second strip»; conductor ruling R-E4-1 F-1):
    `action_entry_strip()` called twice leaves exactly ONE entry strip mounted. No key can
    test this guard — the open strip's input takes `E` as text and `check_action` refuses
    `entry_strip` while a strip is open — but a caller with no key check still reaches the
    action (the ruling names the command palette). NC: the one-strip guard dropped."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        app.action_entry_strip()
        await settle(pilot)
        assert len(strips(app)) == 1
        app.action_entry_strip()
        await settle(pilot)
        assert len(strips(app)) == 1
        assert strips(app)[0].kind == "entry"


async def test_tc_6350_echo_and_hint_rows_at_196(frozen, tmp_path):
    """TC-6350 (LLR-5713.3): at 196 columns with `s3` selected the empty line and
    `b: @maria next fri` paint the cue (no plan), the hint row paints `hint.plain_194`,
    and the echo is markup-inert. NC: the cue only on a fully empty line."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        st, _inp, echo_w, hint_w = await open_entry(pilot)
        assert painted(app, echo_w) == ex("echo", "state_only_cue") == MSG["cue"]
        assert painted(app, hint_w) == ex("hint", "plain_194")
        line, _s = ECHO_IN["partial_cue"]
        await put_line(pilot, line)
        got, want = painted_echo(app, ex("echo", "partial_cue"))
        assert got == want
        assert st.echo.ok is False and st.echo.plan is None
        await put_line(pilot, "n: [bold]x[/bold]")
        assert "[bold]x[/bold]" in painted(app, echo_w)


@pytest.mark.parametrize("size, hint_key", [((118, 30), "plain_118"), ((80, 24), "plain_80")])
async def test_tc_6350_hint_and_no_target_at_118_and_80(frozen, tmp_path, size, hint_key):
    """TC-6350 (LLR-5713.3): the hint row at 118 and 80 columns paints `hint.plain_118` /
    `hint.plain_80` (labels dropped from the right); with no selection on the two-project
    board the empty line paints `echo.empty_no_target` before the cue.
    NC: the cue shown before the no-target refusal. (A board with no task: the app's
    `_select_first` selects a visible task whenever one exists.)"""
    app = make_app(main_board(tmp_path / "board.json", tasks=[]))
    async with app.run_test(size=size, notifications=True) as pilot:
        await boot(pilot)
        select(app)
        st, _inp, _echo_w, hint_w = await open_entry(pilot)
        assert painted(app, hint_w) == ex("hint", hint_key)
        got, want = painted_echo(app, ex("echo", "empty_no_target"))
        assert got == want
        assert st.echo.text == MSG["no_target"] and st.echo.ok is False


async def test_tc_6350_one_project_board_shows_the_cue(frozen, tmp_path):
    """TC-6350 (LLR-5713.3): with no selection on the one-project board the empty line
    paints `echo.empty_single_cue` (no task on it, so nothing is selected)."""
    app = make_app(single_board(tmp_path / "board.json", tasks=[]))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app)
        _st, _inp, echo_w, _h = await open_entry(pilot)
        assert painted(app, echo_w) == ex("echo", "empty_single_cue")


@pytest.mark.parametrize("width, key", [(194, "cut_194"), (80, "cut_80")])
async def test_tc_6350_a_long_echo_is_cut_with_an_ellipsis(frozen, tmp_path, width, key):
    """TC-6350 (LLR-5713.3): the long roadblock echo paints `echo_cut.cut_194` at 194
    columns and `echo_cut.cut_80` at 80 (`…` the last cell). NC: drawn without its cut."""
    from taskboard import views
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=(width, 30), notifications=True) as pilot:
        await boot(pilot)
        line, selection = NAMED["long_echo"]
        select(app, stage_sel=selection)
        _st, _inp, echo_w, _h = await open_entry(pilot)
        await put_line(pilot, line)
        shown = painted(app, echo_w)
        assert shown == ex("echo_cut", key)
        assert views.vis(shown) == ex("echo_cut", f"{key}_len")
        assert shown.endswith("…")


async def test_tc_6351_esc_closes_enter_and_ctrl_m_commit_tab_stays(frozen, tmp_path):
    """TC-6351 (LLR-5713.4): in the kanban with `p-portal` focused and `t-sso` selected —
    `E`, `n: algo`, `esc` closes with no write and the focus/selection unchanged (no
    `focus_exit`); `E`, `n: algo`, `enter` and the same with `ctrl+m` each commit one
    entry and open no `TaskDetails`; `tab`/`shift+tab` keep focus on the input — 3/3."""
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        await pilot.press("4")
        await settle(pilot)
        select(app, task="t-sso", project="p-portal")
        before_bytes = path.read_bytes()
        _st, inp, _e, _h = await open_entry(pilot)
        await type_keys(pilot, "n: algo")
        assert inp.value == "n: algo"
        await pilot.press("escape")
        await settle(pilot)
        assert strips(app) == []
        assert path.read_bytes() == before_bytes
        assert (app.selected_task_id, app.focused_project_id) == ("t-sso", "p-portal")
        assert getattr(app.focused, "id", None) in ("board", "viewport")
        for key in ("enter", "ctrl+m"):
            before = _ids(app)
            select(app, task="t-sso", project="p-portal")
            await open_entry(pilot)
            await type_keys(pilot, "n: algo")
            await pilot.press(key)
            await settle(pilot)
            assert len(_new(app, before)) == 1, key
            assert len(app.screen_stack) == 1, f"{key} opened {type(app.screen).__name__}"
            assert strips(app) == []
        _st, inp, _e, _h = await open_entry(pilot)
        for key in ("tab", "shift+tab"):
            await pilot.press(key)
            await settle(pilot)
            assert app.focused is inp, key


async def test_tc_6352_pasted_and_long_lines_are_cleaned(frozen, tmp_path):
    """TC-6352 (LLR-5713.5, pilot half): pasting the `clean.*` inputs into the strip
    leaves exactly `clean.crlf`, `.control`, `.tabs`, `.unicode`, and a 250-character
    paste `long_len` characters ending `long_tail`."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        _st, inp, _e, _h = await open_entry(pilot)
        for key in ("crlf", "control", "tabs", "unicode", "long_len"):
            inp.value = ""
            await settle(pilot, 2)
            inp.post_message(events.Paste(CLEAN_IN[key]))
            await settle(pilot, 2)
            if key == "long_len":
                assert len(inp.value) == ex("clean", "long_len")
                assert inp.value.endswith(ex("clean", "long_tail"))
            else:
                assert inp.value == ex("clean", key), key


_TERMINAL = {":": "colon", "@": "at", "+": "plus", " ": "space"}


async def test_tc_6353_terminal_key_names_type_text_and_run_no_seat_action(frozen, tmp_path,
                                                                           monkeypatch):
    """TC-6353 (LLR-5713.6): with the strip focused, the terminal key names (`colon`,
    `at`, `plus`, letters, `space`, a non-ASCII letter) type `b: api caída @maria next fri
    +jlo` literally, and `enter` commits one roadblock equal to its `parse` row without
    running any seat action (`edit`, `add_task`, `focus_cycle`, …) — 3/3."""
    app = make_app(main_board(tmp_path / "board.json"))
    ran: list = []
    for name in ("edit", "add_task", "focus_cycle", "due", "capture", "archive",
                 "pin_toggle", "toggle_blocked", "details", "cascade_mode", "people_directory"):
        if hasattr(app, f"action_{name}"):
            monkeypatch.setattr(app, f"action_{name}",
                                lambda *a, _n=name, **k: ran.append(_n))
    line = "b: api caída @maria next fri +jlo"
    want = ex("parse", line)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        _st, inp, _e, _h = await open_entry(pilot)
        for ch in line:
            await pilot.press(_TERMINAL.get(ch, ch))
        await settle(pilot)
        assert inp.value == want["cleaned"]
        assert app.focused is inp
        before = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, before)
        assert {k: new[k] for k in ("kind", "text", "owner", "stakeholders", "next")} == \
            {k: want[k] for k in ("kind", "text", "owner", "stakeholders", "next")}
    assert ran == []


# =========================================================================== #
# AT-5714 / HLR-5714 — the grammar through the strip
# =========================================================================== #
async def test_at_5714_the_grammar_through_the_strip(frozen, tmp_path):
    """AT-5714 (LLR-5714.1-.4): every `parse` row typed into the strip on `s3` (a
    resolution on `e6`) gives an echo whose plan carries the row's kind, text, owner,
    stakeholders, next/due; `b:` alone and `b: @maria next fri` show the cue and Enter
    writes nothing; `r:` on `e6` shows `echo.resolve_blank_stays_blocked` and commits an
    empty text."""
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        st, _inp, _e, _h = await open_entry(pilot)
        for line, want in ex("parse").items():
            app.stage_sel = ("entry", "p-portal", "e6") if want["kind"] == "resolved" else S3
            await put_line(pilot, line)
            assert st.echo.ok, (line, st.echo.text)
            plan = st.echo.plan
            for f in ("kind", "text", "owner", "stakeholders"):
                assert plan_get(plan, f) == want[f], (line, f)
            if want["kind"] == "task":
                assert plan_get(plan, "due") == want["due"], line
            elif not (want["kind"] == "roadblock" and want["next"] is None):
                assert plan_get(plan, "next") == want["next"], line
        app.stage_sel = S3
        before = path.read_bytes()
        for line in ("b:", ECHO_IN["partial_cue"][0]):
            await put_line(pilot, line)
            assert st.echo.text == MSG["cue"] and not st.echo.ok
            await pilot.press("enter")
            await settle(pilot)
            assert path.read_bytes() == before
            _strip_open_and_focused(app)
        line, selection = PLAN_IN["resolved_blank"]
        app.stage_sel = sel(selection)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "resolve_blank_stays_blocked")
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        assert _without(new, "id") == _without(ex("stored", "resolved"), "id")


# =========================================================================== #
# AT-5715 / HLR-5715 — owner, stakeholders, «no owner», default follow-up
# =========================================================================== #
async def test_at_5715_owner_stakeholders_and_the_default_follow_up(frozen, tmp_path,
                                                                    nothing_sent):
    """AT-5715 (LLR-5715.1-.3): on `s3` the owner+stakeholder roadblock echoes
    `echo.roadblock_owner_mail`; `b: ambiente de QA caído` echoes
    `echo.roadblock_no_owner_default`, commits `owner` null (`stored.with_no_owner`) with
    the outcome `outcomes.roadblock_no_owner`; `@nadie`, `@ma`, `@maria @luis`, `+nadie`,
    `+ma` show the exact refusals and commit nothing; `+laura +laura` stores one; no
    connection is opened and no email reaches the board file."""
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        st, _inp, _e, _h = await open_entry(pilot)
        line, _s = PLAN_IN["roadblock_owner"]
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "roadblock_owner_mail")
        before = path.read_bytes()
        for key in ("unknown_owner", "ambiguous_owner", "many_owners", "unknown_stake",
                    "ambiguous_stake"):
            line, _s = ECHO_IN[key]
            await put_line(pilot, line)
            got, want = painted_echo(app, ex("echo", key))
            assert got == want, key
            await pilot.press("enter")
            await settle(pilot)
            assert path.read_bytes() == before, key
            _strip_open_and_focused(app)
        line, _s = PLAN_IN["roadblock_no_owner"]
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "roadblock_no_owner_default")
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        assert _without(new, "id") == _without(ex("stored", "with_no_owner"), "id")
        assert status(app)[1] == (ex("outcomes", "roadblock_no_owner"), True)
        ids = _ids(app)
        await _log(pilot, "n: algo +laura +laura", S3)
        (new,) = _new(app, ids)
        assert new["stakeholders"] == ["laura"]
    for person in ex("people").values():
        if person["email"]:
            assert person["email"] not in path.read_text(encoding="utf-8")
    assert nothing_sent == []


async def test_at_5715_too_many_stakeholders_are_refused(frozen, tmp_path):
    """AT-5715 (LLR-5715.2): `stakeholders_max + 1` distinct `+names` → `messages.stake_many`
    and nothing written."""
    from types import SimpleNamespace
    cap = ex("constants", "stakeholders_max")
    extra = [SimpleNamespace(id=f"s{i:02d}", name=f"Stake {i:02d}", role="", note="", email="")
             for i in range(1, cap + 2)]
    path = canonical(write_board(tmp_path / "board.json",
                                 [project_rec(FX["PROJECT"])],
                                 people=list(FX["PEOPLE"].values()) + extra))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, "n: algo " + " ".join(f"+{p.id}" for p in extra))
        assert st.echo.text == MSG["stake_many"] and not st.echo.ok
        before = path.read_bytes()
        await pilot.press("enter")
        await settle(pilot)
        assert path.read_bytes() == before


async def test_at_5715_a_holiday_moves_the_default_follow_up(frozen, tmp_path):
    """AT-5715 (LLR-5715.3): with the default follow-up Monday a board holiday, the echo is
    `echo.roadblock_default_with_holiday` and the committed `next` is
    `default_follow.with_holiday_monday`."""
    holiday = ex("default_follow", "from_today")
    app = make_app(main_board(tmp_path / "board.json", calendar_add=[holiday]))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = PLAN_IN["roadblock_no_owner"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "roadblock_default_with_holiday")
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        assert new["next"] == ex("default_follow", "with_holiday_monday")


# =========================================================================== #
# AT-5716 / HLR-5716 — follow-up and resolve on a selected roadblock
# =========================================================================== #
@pytest.mark.parametrize("plan_key, echo_key, next_key",
                         [("followup", "followup_next", "plan"),
                          ("followup_no_next", "followup_no_next", "kept")])
async def test_tc_6361_a_follow_up_commit_on_e4(frozen, tmp_path, plan_key, echo_key,
                                                next_key):
    """TC-6361 (LLR-5716.1, pilot half): on `e4` the note line echoes `echo.<key>` and
    commits a `followup` equal to `plans.<key>` (generated id); then `open_roadblocks`
    gives `e4` the new next (`2026-12-18`) or keeps `2026-12-15`, `silent_days` null.
    NC: `parent` null, or the roadblock's next overwritten with null."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = PLAN_IN[plan_key]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", echo_key)
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        plan = ex("plans", plan_key)
        assert _without(new, "id") == {k: plan[k] for k in KEYS if k != "id"}
        rb = _rb(app, selection[2])
        want_next = plan["next"] if next_key == "plan" else ex("open_roadblocks", "e4", "next")
        assert (rb.next, rb.silent_days) == (want_next, None)


async def test_tc_6361_a_followed_roadblock_shows_no_clears_clause(frozen, tmp_path):
    """TC-6361 (LLR-5716.1): on `e6` (followed) `n: revisado con luis next mon` echoes
    `echo.followup_followed`."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = ECHO_IN["followup_followed"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "followup_followed")


async def test_tc_6362_resolving_e6_leaves_s3_blocked_by_e4(frozen, tmp_path):
    """TC-6362 (LLR-5716.2, pilot half): `r: servidor de QA reinstalado` on `e6` echoes
    `echo.resolve_stays_blocked`, commits `plans.resolved`; then `open_roadblocks` holds
    only `e4` and `s3` is still blocked. NC: the roadblock left open."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = PLAN_IN["resolved"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "resolve_stays_blocked")
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        plan = ex("plans", "resolved")
        assert _without(new, "id") == {k: plan[k] for k in KEYS if k != "id"}
        assert _open_ids(app) == ["e4"]
        assert need("taskboard.entries", "stage_blocked")(project_of(app), "s3", TODAY) is True


async def test_tc_6362_a_lone_roadblock_goes_back_on_track(frozen, tmp_path):
    """TC-6362 (LLR-5716.2): on the lone-roadblock board `r:` on `e6` echoes
    `echo.resolve_back_on_track`."""
    app = make_app(alone_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = ECHO_IN["resolve_back_on_track"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "resolve_back_on_track")


@pytest.mark.parametrize("key, board", [("resolve_no_roadblock", "main"),
                                        ("resolve_no_roadblock_e3", "main"),
                                        ("resolve_no_roadblock_e5", "main"),
                                        ("resolve_no_roadblock_none_single", "single"),
                                        ("resolve_none_multi", "main")])
async def test_tc_6363_r_without_a_selected_open_roadblock_writes_nothing(frozen, tmp_path,
                                                                          key, board):
    """TC-6363 (LLR-5716.3, pilot half): `r: listo` on `s3`, `e3`, `e5`, none (one-project
    board) → `messages.resolve_needs_roadblock`; none on the two-project board →
    `messages.no_target`; Enter writes nothing and the strip stays open. A `None`
    selection runs on a board with no task (nothing gets auto-selected there).
    The stage gantt never draws resolved `e3` or note `e5`: that premise is layer 0
    (`test_entries.py::test_tc_6363_...`); here `r: listo` runs on the row they sit
    under, the `s2` stage row, selected with the keys (`_on_twin_row`)."""
    maker = main_board if board == "main" else single_board
    tasks = [] if ECHO_IN[key][1] is None else None
    path = canonical(maker(tmp_path / "board.json", tasks=tasks))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = ECHO_IN[key]
        if selection and selection[0] == "entry":
            await _on_twin_row(pilot, selection)
        else:
            select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", key) and not st.echo.ok
        before, undo = path.read_bytes(), list(app._undo_stack)
        await pilot.press("enter")
        await settle(pilot)
        assert path.read_bytes() == before
        assert app._undo_stack == undo
        _strip_open_and_focused(app)


async def test_tc_6379_a_stage_deleted_in_the_form_keeps_its_roadblocks_workable(frozen,
                                                                                 tmp_path):
    """TC-6379 (LLR-5716.4, AT-5716): `s3` deleted in incG1's project form; `e6` selected:
    `n: revisado con luis next mon` echoes `ghost.followup_echo` and commits a follow-up
    on stage `s3`, parent `e6`; `b: otro bloqueo` echoes `ghost.roadblock_refused`;
    `r: listo` echoes `ghost.resolve_echo` and, committed, takes `e6` off the open list.
    NC: no target for the deleted-stage entry."""
    from stages_fixture import highlight, open_edit, post_key, save
    path = main_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p-portal")
        stage_ids = [s.id for s in need("taskboard.models", "project_stages")(project_of(app))]
        await highlight(pilot, screen, stage_ids.index(ex("ghost", "deleted_stage")))
        await post_key(pilot, "alt+x", "x")
        await save(pilot)
        await _back_to_main(pilot)
        assert ex("ghost", "deleted_stage") not in \
            [s["id"] for s in record(path, "p-portal")["stages"]]
        assert _open_ids(app) == ex("ghost", "open_roadblocks")
        line, selection = GHOST_IN["followup_echo"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, GHOST_IN["roadblock_refused"][0])
        assert st.echo.text == ex("ghost", "roadblock_refused")
        await put_line(pilot, line)
        assert st.echo.text == ex("ghost", "followup_echo")
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        assert (new["kind"], new["stage"], new["parent"]) == \
            ("followup", ex("ghost", "followup_plan_stage"), ex("ghost", "followup_plan_parent"))
        line, selection = GHOST_IN["resolve_echo"]
        await open_entry(pilot)
        await put_line(pilot, line)
        st = the_strip(app)[0]
        assert st.echo.text == ex("ghost", "resolve_echo")
        ids = _ids(app)
        await pilot.press("enter")
        await settle(pilot)
        (new,) = _new(app, ids)
        assert (new["kind"], new["stage"], new["parent"]) == \
            ("resolved", ex("ghost", "resolve_plan_stage"), ex("ghost", "resolve_plan_parent"))
        assert selection[2] not in _open_ids(app)


# =========================================================================== #
# AT-5717 / HLR-5717 — landing, the task entry, hostile and full logs
# =========================================================================== #
async def test_tc_6380_the_selection_comes_from_stage_sel_then_task_then_project(frozen,
                                                                                tmp_path):
    """TC-6380 (LLR-5717.8): each `selection.*` case (`stage_sel`, the selected task, the
    focused project) builds the recorded selection and target stage; a `stage_sel` naming
    another board's project or a stale stage falls through; `TaskboardApp` defines no
    `selected_entry_id`/`selected_stage_id` — 7/7.
    NC: a `stage_sel` naming another board's project wins."""
    app = make_app(main_board(tmp_path / "board.json"))
    target = need("taskboard.entries", "entry_target")
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        build = getattr(app, "_entry_selection", None)
        assert callable(build), "TaskboardApp._entry_selection does not exist"
        for name, (stage_sel, tid, pid) in SEL_CASES.items():
            select(app, stage_sel=stage_sel, task=tid, project=pid)
            got = build()
            want = ex("selection", name)
            assert (list(got) if got else None) == want["selection"], name
            t = target(app.board, got, TODAY)
            assert (t[1].id if t and t[1] else None) == want["target_stage"], name
        assert not hasattr(app, "selected_entry_id")
        assert not hasattr(app, "selected_stage_id")


async def test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage(frozen, tmp_path):
    """TC-6364 / TC-6366 (LLR-5717.1, LLR-5717.3, AT-5717): on the row of note `e5` — its
    stage row `s2`, selected with the keys — with `p-portal` focused (whose current stage
    is another one), `n: diseño entregado a desarrollo` lands as `plans.note_s2` (stage
    `s2`, at TODAY, ten keys); a second commit gets a distinct non-empty id — 3/3.
    NC: the project's first/current stage regardless of selection.
    The stage gantt never draws note `e5`, so the premise «`stage_sel` on `e5` with
    `t-sso` selected» is layer 0 (`test_entries.py::test_tc_6364_...`,
    `::test_tc_6366_...`) and TC-6380's direct `_entry_selection` call; in the gantt the
    selected task only mirrors a task row (LLR-5729.1), so it cannot compete here."""
    path = main_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        stage_sel, _tid, pid = SEL_CASES["stage_sel_entry_e5"]
        line, selection = PLAN_IN["note_s2"]
        assert sel(stage_sel) == sel(selection)
        row = await _on_twin_row(pilot, selection)
        app.focused_project_id = pid
        current = need("taskboard.entries", "current_stage")(project_of(app, pid), TODAY)
        assert current is not None and current.id != row[2], (current, row)
        ids = _ids(app)
        await open_entry(pilot)
        await _commit(pilot, line)
        (first,) = _new(app, ids)
        plan = ex("plans", "note_s2")
        assert _without(first, "id") == {k: plan[k] for k in KEYS if k != "id"}
        assert list(_file_entries(path)[-1]) == KEYS
        ids = _ids(app)
        await _on_row(pilot, row)
        await open_entry(pilot)
        await _commit(pilot, line)
        (second,) = _new(app, ids)
        assert first["id"] and second["id"] and first["id"] != second["id"]


@pytest.mark.parametrize("name", ["none", "unknown_stage", "task_no_stage", "task_ghost_stage",
                                  "foreign_entry"])
async def test_tc_6365_no_target_writes_nothing(frozen, tmp_path, name):
    """TC-6365 (LLR-5717.2, pilot half): with no selection on the two-project board, an
    unknown stage id, a task with no stage or a ghost stage, or another board's entry,
    `E`, `n: algo`, `enter` → `echo.no_target`, nothing written, the strip open. The
    cases that fall through to "no selection" run on a board with no task (the app's
    `_select_first` would otherwise select one).
    The stage gantt never draws the unknown stage `nope` (LLR-5729.1 heals it to a drawn
    stage before `E` reads it): that premise is layer 0 (`test_entries.py::
    test_tc_6364_...`, `::test_tc_6365_...`). Its pilot half is the drawn row that
    carries an unknown stage id: the `t-ghost` task row (stage `s9`, no stage of
    `p-portal`), selected with the keys — no target either."""
    selection = sel(TARGETS_IN[name])
    drawn_twin = name == "unknown_stage"
    tasks = None if (selection and selection[0] == "task") or drawn_twin else []
    path = canonical(main_board(tmp_path / "board.json", tasks=tasks))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        if drawn_twin:
            row = sel(TARGETS_IN["task_ghost_stage"])
            await _on_row(pilot, row)
            assert selection not in _rows(app)
            stage_ids = {s.id for s in
                         need("taskboard.models", "project_stages")(project_of(app))}
            assert selection[2] not in stage_ids
            assert app.board.task_by_id(row[1]).stage not in stage_ids | {None}
            target = need("taskboard.entries", "entry_target")
            assert target(app.board, selection, TODAY) is None
            assert target(app.board, row, TODAY) is None
        elif selection and selection[0] == "task":
            select(app, task=selection[1])
        else:
            select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, ECHO_IN["no_target"][0])
        assert st.echo.text == ex("echo", "no_target") and not st.echo.ok
        before = path.read_bytes()
        await pilot.press("enter")
        await settle(pilot)
        assert path.read_bytes() == before
        _strip_open_and_focused(app)


async def test_tc_6367_a_task_line_creates_one_task_in_the_stage(frozen, tmp_path,
                                                                 monkeypatch):
    """TC-6367 (LLR-5717.4, AT-5717): `t: probar pagos en sandbox fri +jlopez` on `s3`
    echoes `echo.task_with_due` and creates ONE task equal to `plans.task_fields` (its
    `stage` FIELD `s3`, no `extra["stage"]`, a `created` stamp) through `Board.add_task`,
    plus its `task` entry (`stored.task` but its ids, `task_id == task.id`); the task's
    stage reads `plans.task_stage.before_save` at `add_task` and `.after_reload` from the
    file — 4/4. NC: the stage written into `extra["stage"]`, the due dropped, no task_id."""
    from taskboard.models import Board, task_stage
    path = main_board(tmp_path / "board.json")
    app = make_app(path)
    spy = SaveSpy(monkeypatch)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = PLAN_IN["task"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert st.echo.text == ex("echo", "task_with_due")
        tasks_before = {t.id for t in app.board.tasks}
        ids = _ids(app)
        spy.reset()
        await pilot.press("enter")
        await settle(pilot)
        (task,) = [t for t in app.board.tasks if t.id not in tasks_before]
        want = ex("plans", "task_fields")
        got = {"title": task.title, "project_id": task.project_id, "phase": task.phase,
               "start_date": task.start_date, "due_date": task.due_date,
               "stage": task.stage, "extra": task.extra}
        assert got == want
        assert "stage" not in task.extra
        assert task.created
        assert spy.counts["add_task"] == 1
        assert spy.stage_at_add == [ex("plans", "task_stage", "before_save")]
        (entry,) = _new(app, ids)
        assert _without(entry, "id", "task_id") == _without(ex("stored", "task"), "id", "task_id")
        assert entry["task_id"] == task.id
        saved = record(path, task.id, "tasks")
        assert saved["stage"] == ex("plans", "task_stage", "plan_stage") and saved.get("created")
        assert _file_entries(path)[-1]["task_id"] == task.id
    reloaded = Board.load(path)
    rt = reloaded.task_by_id(task.id)
    assert task_stage(reloaded.project_by_id("p-portal"), rt) == \
        ex("plans", "task_stage", "after_reload")


async def test_tc_6368_task_without_a_date_word(frozen, tmp_path):
    """TC-6368 (LLR-5717.5, pilot): `t: revisar contrato` echoes `echo.task_no_due`; the
    note echo `echo.note` names the stakeholder with his email."""
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        select(app, stage_sel=S3)
        st, _inp, _e, _h = await open_entry(pilot)
        for key in ("task_no_due", "note"):
            line, selection = ECHO_IN[key]
            app.stage_sel = sel(selection)
            await put_line(pilot, line)
            assert st.echo.text == ex("echo", key), key


@pytest.mark.parametrize("key", ["not_a_list", "non_dict_items"])
async def test_tc_6377_committing_onto_a_hostile_stored_value(frozen, tmp_path, key):
    """TC-6377 (LLR-5717.6 as amended by R-E5-3): committing onto stored `7` reads
    `commit_hostile.not_a_list`; onto `[7, "x", e1]` the list keeps its items
    (`non_dict_items_stored_len`) and reads `commit_hostile.non_dict_items`; none raises
    — 2/2. (The 1,001-item case is no longer replaced: it is refused, TC-6378's
    over-cap tests.) NC: appending to the stored value as it is."""
    stored = COMMIT_IN[key]
    path = main_board(tmp_path / "board.json", portal_entries=stored)
    app = make_app(path)
    new = FX["_new"]
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        ids = _ids(app)
        await _log(pilot, "n: " + new["text"], (S3[0], S3[1], new["stage"]))
        assert strips(app) == []
        got = _ids(app)
        (made,) = [i for i in got if i not in ids]
        want = [made if i == new["id"] else i for i in ex("commit_hostile", key)]
        assert got == want
        if key == "non_dict_items":
            assert len(_file_entries(path)) == ex("commit_hostile", "non_dict_items_stored_len")
        from taskboard.models import Board
        assert [e["id"] for e in read_entries(Board.load(path).project_by_id("p-portal"))] \
            == want


async def test_tc_6378_a_full_log_refuses_and_writes_nothing(frozen, tmp_path):
    """TC-6378 (LLR-5717.7, pilot half): a 1,000-item stored list and `n: algo` on `s3` →
    `commit_hostile.at_max_echo`; the board bytes, entries and undo stack unchanged."""
    path = canonical(full_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = NAMED["_full_echo"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert {"text": st.echo.text, "ok": st.echo.ok} == ex("commit_hostile", "at_max_echo")
        before, mem, undo = path.read_bytes(), stored_entries(app), list(app._undo_stack)
        await pilot.press("enter")
        await settle(pilot)
        assert path.read_bytes() == before
        assert stored_entries(app) == mem
        assert app._undo_stack == undo
        _strip_open_and_focused(app)


async def test_tc_6378_an_over_cap_log_refuses_and_keeps_every_item(frozen, tmp_path):
    """TC-6378 (LLR-5717.7 as amended by R-E5-3, pilot half): a stored list OVER the cap
    (`many`, 1,001 items — a hand edit, a merge or a later version) and `n: algo` on `s3`
    → `commit_hostile.over_max_echo`; Enter leaves the board bytes, the 1,001 stored items
    and the undo stack unchanged and the strip open. Why: one `E` + Enter replaced the
    whole stored log with the new entry and `u` deleted the key, so the 1,001 entries
    were gone from disk (E5-G2-1). NC: replace the over-cap list → the file holds one
    entry: RED."""
    many = FX["many"]
    path = canonical(write_board(tmp_path / "board.json",
                                 [project_rec({**FX["_full"], "entries": many})]))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = NAMED["_full_echo"]
        select(app, stage_sel=selection)
        st, _inp, _e, _h = await open_entry(pilot)
        await put_line(pilot, line)
        assert {"text": st.echo.text, "ok": st.echo.ok} == ex("commit_hostile", "over_max_echo")
        before, undo = path.read_bytes(), list(app._undo_stack)
        await pilot.press("enter")
        await settle(pilot)
        assert path.read_bytes() == before
        assert stored_entries(app) == many
        assert app._undo_stack == undo
        _strip_open_and_focused(app)


@pytest.mark.parametrize("key", ["empty_list", "not_a_list"])
async def test_tc_6374_undo_restores_the_exact_stored_value(frozen, tmp_path, key):
    """TC-6374 (LLR-5719.3 as amended by R-E5-3): `u` after a commit restores the
    project's stored `entries` value exactly as it was — a stored `[]` stays `[]`, and a
    stored `7` the commit replaced comes back as `7` — and the board bytes equal those
    before the commit. Why: an undo that changes what was stored is a silent edit of the
    log (E5-G2-1). NC: delete the key when the list empties, or keep the replacement
    after `u` → the stored value and the bytes differ: RED."""
    value = {"empty_list": [], "not_a_list": COMMIT_IN["not_a_list"]}[key]
    path = canonical(main_board(tmp_path / "board.json", portal_entries=value))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        app.board.save()
        before = path.read_bytes()
        assert _file_entries(path) == value
        await _log(pilot, ECHO_IN["note"][0], S3)
        assert _file_entries(path) != value
        await pilot.press("u")
        await settle(pilot)
        assert stored_entries(app) == value
        assert _file_entries(path) == value
        assert path.read_bytes() == before


# =========================================================================== #
# AT-5719 / HLR-5719 — commit, outcomes, undo, a failed save
# =========================================================================== #
async def test_tc_6372_one_commit_one_save_one_undo_record(frozen, tmp_path, monkeypatch):
    """TC-6372 (LLR-5719.1): `E`, the note line with `+laura`, `enter` → one `note` entry in
    the board file on `s3` at TODAY (`stored.note`), strip closed, view refreshed, undo
    stack +1, `Board.save` once; a `t:` line → `Board.save` once (inside `add_task`) and
    the saved entry's `task_id` the saved task's id; a refused line changes nothing and
    keeps the strip open — 5/5. NC: a second save, `task_id` null, two undo records."""
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    spy = SaveSpy(monkeypatch)
    refreshed: list = []
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        real_refresh = app.refresh_view

        def refresh(*a, **k):
            refreshed.append(1)
            return real_refresh(*a, **k)

        monkeypatch.setattr(app, "refresh_view", refresh)
        for key in ("note", "task"):
            line, selection = ECHO_IN["note"] if key == "note" else PLAN_IN["task"]
            select(app, stage_sel=selection)
            await open_entry(pilot)
            await put_line(pilot, line)
            undo, ids = len(app._undo_stack), _ids(app)
            spy.reset()
            refreshed.clear()
            await pilot.press("enter")
            await settle(pilot)
            (new,) = _new(app, ids)
            assert _without(new, "id", "task_id") == _without(ex("stored", key), "id", "task_id")
            assert _file_entries(path)[-1] == new
            assert strips(app) == []
            assert refreshed, "the view was not refreshed"
            assert len(app._undo_stack) == undo + 1
            assert (spy.counts["save"], spy.counts["save_atomic"]) == (1, 0), spy.counts
            if key == "task":
                assert spy.counts["add_task"] == 1
                saved_ids = [t["id"] for t in json.loads(path.read_text("utf-8"))["tasks"]]
                assert new["task_id"] in saved_ids
        line, selection = ECHO_IN["unknown_owner"]
        select(app, stage_sel=selection)
        await open_entry(pilot)
        await put_line(pilot, line)
        before, undo = path.read_bytes(), list(app._undo_stack)
        spy.reset()
        await pilot.press("enter")
        await settle(pilot)
        assert path.read_bytes() == before and app._undo_stack == undo and spy.saves == 0
        _strip_open_and_focused(app)


def _undo_text(kind: str, stage: str, gone=False) -> str:
    texts = ex("undo_texts")
    key = ("task" if kind == "task" else "non_task") + ("_gone" if gone else "")
    return texts[key].format(stage=STAGE_NAMES.get(stage, stage))


async def test_tc_6373_tc_6374_every_kind_outcome_then_its_undo(frozen, tmp_path, monkeypatch):
    """TC-6373 (LLR-5719.2) and TC-6374 (LLR-5719.3): each of the seven `outcomes.*` commits
    (roadblock with and without owner, note, follow-up with and without next, resolution,
    task) puts its exact outcome on the status line with ` · u undo` (the rendered
    `outcomes.status_line.*`) and no toast; each `u` removes exactly that entry (and its
    task), puts the exact undo confirmation with no suffix, saves once, and restores the
    roadblock state (a resolved `e6` open again, `e4`'s next/silence back).
    The stage gantt never draws note `e5`, the note case's selection: that premise is
    layer 0 (`test_entries.py::test_tc_6373_...`); here the note is committed from `e5`'s
    row, the `s2` stage row, selected with the keys (`_on_twin_row`)."""
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    spy = SaveSpy(monkeypatch)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        base_entries, base_tasks = stored_entries(app), [t.id for t in app.board.tasks]
        rb_before = {r: (_rb(app, r).next, _rb(app, r).silent_days) for r in ("e4", "e6")}
        for key, (line, selection) in OUTCOME_IN.items():
            ids = _ids(app)
            if key == "note":
                await _on_twin_row(pilot, selection)
                await open_entry(pilot)
                await _commit(pilot, line)
            else:
                await _log(pilot, line, selection)
            (new,) = _new(app, ids)
            outcome = ex("outcomes", key)
            shown, seat = status(app)
            assert seat == (outcome, True), key
            if key in ex("outcomes", "status_line"):
                assert shown == ex("outcomes", "status_line", key)
            assert toasts_with(app, outcome) == [], key
            spy.reset()
            await pilot.press("u")
            await settle(pilot)
            want = _undo_text(new["kind"], new["stage"])
            assert status(app)[1] == (want, False), key
            assert status(app)[0] == want
            assert stored_entries(app) == base_entries, key
            assert [t.id for t in app.board.tasks] == base_tasks, key
            assert spy.saves == 1, (key, spy.counts)
            assert {r: (_rb(app, r).next, _rb(app, r).silent_days)
                    for r in ("e4", "e6")} == rb_before, key
            if new["kind"] == "task":
                assert app.selected_task_id != new["task_id"]
        assert ex("undo", "roadblock") == _undo_text("roadblock", "s3")
        assert ex("undo", "task") == _undo_text("task", "s3")
        assert ex("undo", "resolved") == _undo_text("resolved", "s3")


async def test_tc_6374_commit_and_undo_restore_the_bytes(frozen, tmp_path):
    """TC-6374 (LLR-5719.3): a commit and its undo on a project with no entries leave the
    board bytes as before the commit (no `"entries": []`)."""
    path = canonical(main_board(tmp_path / "board.json", portal_entries=None))
    app = make_app(path)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        app.board.save()
        before = path.read_bytes()
        await _log(pilot, ECHO_IN["note"][0], S3)
        assert path.read_bytes() != before
        await pilot.press("u")
        await settle(pilot)
        assert path.read_bytes() == before
        assert "entries" not in project_of(app).extra


@pytest.mark.parametrize("kind", ["note", "task"])
async def test_tc_6374_undo_after_the_stage_was_deleted(frozen, tmp_path, kind):
    """TC-6374 (LLR-5719.3): with the entry's stage deleted after the commit the undo
    confirmation is `undo.stage_gone` (`undo.task_stage_gone` for a task)."""
    from taskboard.models import apply_project_stages
    app = make_app(main_board(tmp_path / "board.json"))
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = ECHO_IN["note"] if kind == "note" else PLAN_IN["task"]
        ids = _ids(app)
        await _log(pilot, line, selection)
        (new,) = _new(app, ids)
        project = project_of(app)
        apply_project_stages(app.board, project,
                             [s for s in project.stages if s["id"] != new["stage"]])
        await pilot.press("u")
        await settle(pilot)
        key = "stage_gone" if kind == "note" else "task_stage_gone"
        assert status(app)[1] == (ex("undo", key), False)
        assert new["id"] not in _ids(app)


async def test_tc_6374_stale_records_are_skipped_without_a_write(frozen, tmp_path,
                                                                 monkeypatch):
    """TC-6374 (LLR-5719.3): a record whose entry was removed by hand is skipped with no
    write and the next record down is undone; a record whose stored value became `7` is
    skipped with no write and no raise."""
    path = main_board(tmp_path / "board.json")
    app = make_app(path)
    spy = SaveSpy(monkeypatch)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        ids = _ids(app)
        await _log(pilot, ECHO_IN["note"][0], S3)
        (first,) = _new(app, ids)
        ids = _ids(app)
        await _log(pilot, PLAN_IN["roadblock_no_owner"][0], S3)
        (second,) = _new(app, ids)
        stored = project_of(app).extra["entries"]
        stored[:] = [e for e in stored if not (isinstance(e, dict) and e.get("id") == second["id"])]
        spy.reset()
        await pilot.press("u")
        await settle(pilot)
        assert first["id"] not in _ids(app)
        assert spy.saves == 1
        await _log(pilot, ECHO_IN["note"][0], S3)
        project_of(app).extra["entries"] = 7
        spy.reset()
        before = path.read_bytes()
        await pilot.press("u")
        await settle(pilot)
        assert spy.saves == 0
        assert path.read_bytes() == before
        assert project_of(app).extra["entries"] == 7
        # the NC "remove the last entry regardless": an entry written after the commit
        # (by hand, no undo record) stays; `u` removes exactly the recorded one
        project_of(app).extra["entries"] = []
        ids = _ids(app)
        await _log(pilot, ECHO_IN["note"][0], S3)
        (mine,) = _new(app, ids)
        hand = {**FX["_valid"], "id": "by-hand"}
        project_of(app).extra["entries"].append(hand)
        await pilot.press("u")
        await settle(pilot)
        assert _ids(app) == [hand["id"]]


@pytest.mark.parametrize("kind", ["note", "task"])
async def test_tc_6375_a_failed_save_on_commit_rolls_back(frozen, tmp_path, monkeypatch, kind):
    """TC-6375 (LLR-5719.4): with `Board.save`/`save_atomic` raising `PermissionError`, a
    note commit and a `t:` commit leave the in-memory entries/tasks and the undo stack as
    before Enter, the strip open and focused, one warning `Could not save the board: …`,
    the file unchanged, and no raise; after the failed `t:` the history file holds no birth
    line for the task (re-baselined by incR1 F-1 / LLR-5912.2: the birth is written only after
    the board write succeeds) — 3/3. NC: the entry/task left in memory, or the undo record
    pushed before the save."""
    from taskboard import history
    path = canonical(main_board(tmp_path / "board.json"))
    app = make_app(path)
    spy = SaveSpy(monkeypatch)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        line, selection = ECHO_IN["note"] if kind == "note" else PLAN_IN["task"]
        select(app, stage_sel=selection)
        await open_entry(pilot)
        await put_line(pilot, line)
        mem, tasks = stored_entries(app), [t.id for t in app.board.tasks]
        undo, before = [id(r) for r in app._undo_stack], path.read_bytes()
        spy.fail = True
        await pilot.press("enter")
        await settle(pilot)
        assert stored_entries(app) == mem
        assert [t.id for t in app.board.tasks] == tasks
        assert [id(r) for r in app._undo_stack] == undo
        assert path.read_bytes() == before
        _strip_open_and_focused(app)
        assert len(_warnings(app, MSG["save_failure_prefix"])) == 1
        if kind == "task":
            lines, _bad = history.read(path)
            births = [r for r in lines if r.get("from") is None and r.get("task") not in tasks]
            # Re-baselined by incR1 (batch 2026-12-18-batch-02) F-1 / LLR-5912.2, ruling
            # R-E1-R1-1/R-E1-R1-3 (accepted by 00-e1-rulings.md): the birth is queued and written
            # after the board write, so a failed save leaves no birth line (was: exactly one).
            assert births == []


@pytest.mark.parametrize("kind", ["note", "task"])
async def test_tc_6376_a_failed_save_on_undo_restores_and_repushes(frozen, tmp_path,
                                                                   monkeypatch, kind):
    """TC-6376 (LLR-5719.5): `u` after a note commit and after a `t:` commit with the save
    raising `PermissionError` leaves the entry (and task) in memory at its place, the record
    still on the stack, one warning; a second `u` once the save works removes it — 2/2.
    NC: the record popped without a re-push, or the task left removed."""
    path = main_board(tmp_path / "board.json")
    app = make_app(path)
    spy = SaveSpy(monkeypatch)
    async with app.run_test(size=WIDE, notifications=True) as pilot:
        await boot(pilot)
        base = stored_entries(app)
        line, selection = ECHO_IN["note"] if kind == "note" else PLAN_IN["task"]
        await _log(pilot, line, selection)
        mem, tasks = stored_entries(app), [t.id for t in app.board.tasks]
        undo = [id(r) for r in app._undo_stack]
        app.clear_notifications()
        spy.fail = True
        await pilot.press("u")
        await settle(pilot)
        assert stored_entries(app) == mem
        assert [t.id for t in app.board.tasks] == tasks
        assert [id(r) for r in app._undo_stack] == undo
        assert len(_warnings(app, MSG["save_failure_prefix"])) == 1
        spy.fail = False
        await pilot.press("u")
        await settle(pilot)
        assert stored_entries(app) == base
        assert len(app.board.tasks) == len(tasks) - (1 if kind == "task" else 0)
