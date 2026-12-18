"""incP3 (batch 2026-12-18-batch-01) — `q` and `ctrl+q` ask while a Plan draft waits
(R-OWN-8-3), through the pilot.

HLR-5860 · LLR-5860.1–.6, .8 · AT-5860 · TC-6904..6909, TC-6911.

Why these matter: a Plan draft lives for the session only, and under Caps Lock the owner's
`shift+q` (New project) sends `q` (Quit). Quitting with typing that no keep holds must ask
first, naming the drafts, and quit only on `y`; with nothing waiting it must quit exactly as
it did — the capture view's own guard first.

Every expected value comes from `incP3/examples/examples.json` through `plan_keep_fixture`;
`App.exit` is recorded, never run. The Plan (P2) and `waiting_drafts` (P3) are reached lazily,
so each node fails RED on the base tree on its own.
"""
from __future__ import annotations

import pytest

import plan_keep_fixture as fx
from plan_keep_fixture import (DEADLINE_TEXT, DEFAULT_TEXT, PID, PROJECT, SIZE, TYPED_TEXT, ex,
                               frozen, no_clipboard, notices)  # noqa: F401


async def _start(tmp_path, **kwargs):
    return fx.make_app(tmp_path / "boards", **kwargs)


async def _draft_waits(pilot, text: str = TYPED_TEXT, pid: str = PID) -> None:
    """The Plan on `pid`, `text` typed, `esc`: the draft waits in the kanban."""
    PlanView = fx.plan_view_cls()
    await fx.plan_with(pilot, text, pid)
    await fx.press(pilot, "escape")
    assert not isinstance(pilot.app.screen, PlanView), "esc did not close the Plan"
    assert fx.draft(pilot.app, pid)["text"] == text


def _asked(app, exits, message: str) -> None:
    """Exactly one quit question, on top, worded `message`; nothing quit."""
    qs = fx.quit_questions(app)
    assert len(qs) == 1 and app.screen is qs[0], [type(s).__name__ for s in app.screen_stack]
    assert qs[0].message == message
    assert exits == []


def _not_asked(app, exits) -> None:
    assert fx.quit_questions(app) == []
    assert len(exits) == 1, exits


# =========================================================================== #
# LLR-5860.1 — which drafts wait, through the keys
# =========================================================================== #
async def _typed_kept_edited_undone_cleared(tmp_path):
    """TC-6904 (LLR-5860.1, `waiting` through the pilot): typed and closed → `q` asks; kept
    unchanged → `q` quits; undone (`u`) → asks; kept, the stages deleted through the form,
    the Plan reopened and edited → `ctrl+q` asks; the field then cleared (kept text, empty
    field) → `ctrl+q` quits.
    NC count every draft entry: a quit right after the keep asks: RED."""
    fx.plan_view_cls()
    names = [s["name"] for s in ex("keep", "deadline", "stages")]
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        one = ex("quit", "one")
        await _draft_waits(pilot, DEADLINE_TEXT)                    # typed_unkept
        await fx.press(pilot, "q")
        _asked(app, exits, one)
        await fx.press(pilot, "n")
        await fx.open_plan(pilot)
        await fx.keep(pilot)                                         # kept_unchanged
        await fx.press(pilot, "q")
        _not_asked(app, exits)
        exits.clear()
        await fx.press(pilot, "u")                                   # kept_then_undone
        await fx.press(pilot, "q")
        _asked(app, exits, one)
        await fx.press(pilot, "n")
        await fx.open_plan(pilot)
        await fx.keep(pilot)
        await fx.form_delete_stages(pilot, PID, names)
        assert fx.project(app).stages == []
        await fx.open_plan(pilot)                                    # the kept text is back
        assert fx.field(app).text == DEADLINE_TEXT
        area = fx.field(app)
        area.move_cursor(area.document.end)
        await fx.type_plan(pilot, "\nQA final")                      # kept_then_edited
        await fx.press(pilot, "ctrl+q")
        _asked(app, exits, one)
        await fx.press(pilot, "n")
        await fx.set_text(pilot, "")                                 # kept_then_cleared
        await fx.press(pilot, "ctrl+q")
        _not_asked(app, exits)


async def _the_open_plan_counts(tmp_path):
    """TC-6904 (LLR-5860.1): a key typed into the open (empty) Plan and the quit run at once,
    before the Plan's `TextArea.Changed` is handled (the draft entry still empty) → the
    field's text counts: `waiting_drafts()` names the project and the quit asks.
    NC read the draft entry only: the entry is still empty and the app quits: RED."""
    fx.plan_view_cls()
    waiting_drafts = fx.need_app("waiting_drafts")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        await fx.open_plan(pilot)
        area = fx.field(app)
        area.insert("x")                     # the key is in the field; Changed is queued
        from taskboard.boards import _key           # the drafts' board key (E5-B8-4)
        entry = getattr(app, "plan_drafts").get((_key(app.board.path), PID), {})
        assert "x" not in entry.get("text", ""), "the Changed was handled already"
        assert waiting_drafts(app) == [PROJECT]
        await app.action_quit()              # `ctrl+q`'s action, before the queue runs
        await fx.settle(pilot, 4)
        _asked(app, exits, ex("quit", "one"))


@pytest.mark.parametrize("arm", ["typed-kept-edited-undone-cleared", "the-open-plan-counts"])
async def test_tc_6904_which_drafts_wait(tmp_path, frozen, arm):
    """TC-6904 (LLR-5860.1): the arms above, through the keys."""
    if arm == "typed-kept-edited-undone-cleared":
        await _typed_kept_edited_undone_cleared(tmp_path)
    else:
        await _the_open_plan_counts(tmp_path)


# =========================================================================== #
# LLR-5860.2 — `q` and `ctrl+q` ask
# =========================================================================== #
@pytest.mark.parametrize("arm", ["q-from-the-kanban", "ctrl-q-from-the-plan"])
async def test_tc_6905_q_asks(tmp_path, frozen, arm):
    """TC-6905 (LLR-5860.2): a waiting draft of Portal Globex, the kanban, `q` → the quit
    question (`quit.one`, confirm `copy.quit_confirm`, key line `quit.keys`) on top, `exit`
    not called; the Plan open with typed text, `ctrl+q` → the same.
    NC ask only on `q`: `ctrl+q` from the Plan quits and loses the text: RED."""
    from textual.widgets import Label
    from taskboard.keymap import key_line
    fx.plan_view_cls()
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        if arm == "q-from-the-kanban":
            await _draft_waits(pilot)
            await fx.kanban_on(pilot)
            await fx.press(pilot, "q")
        else:
            await fx.plan_with(pilot, TYPED_TEXT)
            await fx.press(pilot, "ctrl+q")
        _asked(app, exits, ex("quit", "one"))
        keys = app.screen.query_one("#confirm-keys", Label).render()
        assert (keys.plain if hasattr(keys, "plain") else str(keys)) == \
            key_line([tuple(k) for k in ex("quit", "keys")]).plain


# =========================================================================== #
# LLR-5860.3 — the question names the drafts
# =========================================================================== #
@pytest.mark.parametrize("arm", ["hostile-name", "other-board"])
async def test_tc_6906_the_question_names_the_drafts(tmp_path, frozen, arm):
    """TC-6906 (LLR-5860.3): a waiting draft of a project named `Acme\\nX\\tY` →
    `quit.hostile_name`; drafts on two boards (Portal Globex on Desarrollo, then Mudanza de
    oficina on Operación) → `quit.two`, the other board's draft named from its entry.
    NC name only the open board's projects: the other board's draft is missing: RED."""
    fx.plan_view_cls()
    kwargs = ({"extra_projects": [("p-hostile", "Acme\nX\tY", ["Carta"])]}
              if arm == "hostile-name" else {})
    app, _built = await _start(tmp_path, **kwargs)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        if arm == "hostile-name":
            await _draft_waits(pilot, TYPED_TEXT, "p-hostile")
            want = ex("quit", "hostile_name")
        else:
            await _draft_waits(pilot, TYPED_TEXT, PID)
            app.switch_board(fx.KEYS["Operación"])
            await fx.settle(pilot)
            await fx.boot(pilot)
            await _draft_waits(pilot, DEFAULT_TEXT, "o-mudanza")
            want = ex("quit", "two")
        await fx.press(pilot, "q")
        _asked(app, exits, want)


# =========================================================================== #
# LLR-5860.4 / .5 — the answer; no second question
# =========================================================================== #
@pytest.mark.parametrize("arm", ["y-quits", "n-back-to-the-plan", "esc-back-to-the-plan"])
async def test_tc_6907_the_answer(tmp_path, frozen, arm):
    """TC-6907 (LLR-5860.4): the question from the open Plan: `y` → `exit` once; `n` → the
    Plan on top with its text and cursor unchanged; `esc` → the same.
    NC quit on `esc`: the Plan's text is lost: RED."""
    PlanView = fx.plan_view_cls()
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        await fx.plan_with(pilot, TYPED_TEXT)
        cursor = fx.field(app).cursor_location
        await fx.press(pilot, "ctrl+q")
        _asked(app, exits, ex("quit", "one"))
        await fx.press(pilot, {"y-quits": "y", "n-back-to-the-plan": "n",
                               "esc-back-to-the-plan": "escape"}[arm])
        if arm == "y-quits":
            assert len(exits) == 1, exits
        else:
            assert exits == [] and fx.quit_questions(app) == []
            assert isinstance(app.screen, PlanView)
            assert fx.field(app).text == TYPED_TEXT
            assert fx.field(app).cursor_location == cursor


async def test_tc_6908_no_second_question(tmp_path, frozen):
    """TC-6908 (LLR-5860.5): the question up, `q`, `ctrl+q`, `Q` → one question on the stack,
    still on top, `exit` not called, no form opened, the board file unchanged.
    NC let `q` re-enter `action_quit`: a second question is pushed: RED."""
    fx.plan_view_cls()
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        await _draft_waits(pilot)
        await fx.press(pilot, "q")
        _asked(app, exits, ex("quit", "one"))
        before = built["open"].read_bytes()
        await fx.press(pilot, "q", "ctrl+q", "Q")
        _asked(app, exits, ex("quit", "one"))
        assert built["open"].read_bytes() == before


# =========================================================================== #
# LLR-5860.6 — no waiting draft: quit as today
# =========================================================================== #
@pytest.mark.parametrize("arm", ["none", "kept", "capture-guard-first", "capture-armed"])
async def test_tc_6909_no_waiting_draft_quits_as_today(tmp_path, frozen, monkeypatch, arm):
    """TC-6909 (LLR-5860.6): no draft (`waiting_drafts()` empty) → `q` exits; only a kept,
    unchanged draft → `q` exits; the capture view holding an unsaved pad while a draft waits
    → the capture view's write runs first, before any question (LLR-4407.46/47).
    NC run the draft question before the capture view's guard: the write is skipped: RED.
    R-E4-B8-21 (the P3 tester's finding, E4 integration): the capture pad does not lose a
    draft — after the pad is written the quit question asks while the draft waits, `exit` not
    called until `y`; `capture-armed`: the pad's write fails, the first `ctrl+q` warns and arms
    (as shipped, nothing asked), the second asks before it quits without the pad.
    NC exit right after the pad's write (or on the armed quit): `exit` called, no question: RED."""
    waiting_drafts = fx.need_app("waiting_drafts")
    from taskboard.app import CaptureView
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        if arm == "none":
            assert waiting_drafts(app) == []
            await fx.press(pilot, "q")
            _not_asked(app, exits)
        elif arm == "kept":
            await fx.keep_text(pilot, DEADLINE_TEXT)
            assert waiting_drafts(app) == []
            await fx.press(pilot, "q")
            _not_asked(app, exits)
        else:
            await _draft_waits(pilot)
            assert waiting_drafts(app) == [PROJECT]
            await fx.press(pilot, "n")
            assert isinstance(app.screen, CaptureView), type(app.screen).__name__
            await fx.press(pilot, "x")
            assert app.screen._unsaved()
            events: list = []
            real_flush = CaptureView._flush

            def flush(self):
                ok = real_flush(self)
                events.append(("flush", ok))
                return ok

            real_push = app.push_screen

            def push(screen, *a, **k):
                events.append(("push", type(screen).__name__))
                return real_push(screen, *a, **k)

            if arm == "capture-armed":
                def flush(self):                      # the pad's write fails (shipped guard)
                    events.append(("flush", False))
                    return False
            monkeypatch.setattr(CaptureView, "_flush", flush)
            app.push_screen = push
            await fx.press(pilot, "ctrl+q")
            if arm == "capture-armed":
                assert events == [("flush", False)], events
                assert fx.quit_questions(app) == [] and exits == []
                assert app.screen._quit_armed
                await fx.press(pilot, "ctrl+q")      # armed: quits without the pad's write
                assert events == [("flush", False), ("push", "ConfirmModal")], events
            else:
                assert events and events[0] == ("flush", True), events
                assert "x" in app.inbox.pad_now(), app.inbox.pad_now()
                assert events == [("flush", True), ("push", "ConfirmModal")], events
            # R-E4-B8-21: then the quit question asks while the draft waits; `y` quits
            _asked(app, exits, ex("quit", "one"))
            await fx.press(pilot, "y")
            assert len(exits) == 1, exits


# =========================================================================== #
# LLR-5860.8 — `u` makes the kept text wait again
# =========================================================================== #
@pytest.mark.parametrize("arm", ["entry", "q-asks"])
async def test_tc_6911_the_undo_makes_the_text_wait(tmp_path, frozen, arm):
    """TC-6911 (LLR-5860.8, `waiting.kept_then_undone`): keep, `u` → the draft entry has no
    `kept` and it waits; `q` → the quit question.
    NC leave `kept` after the undo: the undone plan's text does not wait and `q` quits: RED."""
    waiting_drafts = fx.need_app("waiting_drafts")
    assert ex("waiting", "kept_then_undone", "waits") is True
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        assert fx.draft(app).get("kept") == DEADLINE_TEXT
        await fx.press(pilot, "u")
        if arm == "entry":
            assert "kept" not in fx.draft(app)
            assert waiting_drafts(app) == [PROJECT]
        else:
            await fx.press(pilot, "q")
            _asked(app, exits, ex("quit", "one"))


# =========================================================================== #
# AT-5860 — black box, through keys
# =========================================================================== #
async def test_at_5860_quit_asks_while_a_draft_waits(tmp_path, frozen):
    """AT-5860 (HLR-5860, LLR-5860.1–.8): type in the Plan, `ctrl+q` → asked, `n` → back with
    the text; `esc` the Plan, `q` from the kanban → asked, `y` → quits; keep, `q` → quits;
    keep, `u`, `q` → asked; drafts on two boards → both named; `q` again under the question
    → nothing."""
    PlanView = fx.plan_view_cls()
    one, two = ex("quit", "one"), ex("quit", "two")
    app, _built = await _start(tmp_path / "a")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        await fx.plan_with(pilot, TYPED_TEXT)
        await fx.press(pilot, "ctrl+q")
        _asked(app, exits, one)
        await fx.press(pilot, "n")
        assert isinstance(app.screen, PlanView) and fx.field(app).text == TYPED_TEXT
        await fx.press(pilot, "escape")
        await fx.kanban_on(pilot)
        await fx.press(pilot, "q")
        _asked(app, exits, one)
        await fx.press(pilot, "y")
        assert len(exits) == 1
    app, _built = await _start(tmp_path / "b")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        exits = fx.spy_exit(app)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        await fx.press(pilot, "q")
        _not_asked(app, exits)
        exits.clear()
        await fx.press(pilot, "u", "q")
        _asked(app, exits, one)
        await fx.press(pilot, "n")
        app.switch_board(fx.KEYS["Operación"])
        await fx.settle(pilot)
        await fx.boot(pilot)
        await _draft_waits(pilot, DEFAULT_TEXT, "o-mudanza")
        await fx.press(pilot, "q")
        _asked(app, exits, two)
        await fx.press(pilot, "q", "ctrl+q")
        _asked(app, exits, two)
