"""incD5 — the typed-date echo in the dialogs' key line: the black-box acceptance tests
(AT-5541..AT-5544).

Batch 2026-12-11-batch-02 · US-5505 · HLR-5541..5546. Every AT runs the real `TaskboardApp`
over a board file under `tmp_path` (`app.run_test`) and presses the shipped keys — `a` for the
task dialog, `e` on the selected task, `p` for the project dialog, `alt+s` to save, `ctrl+v`
to paste (with `taskboard.modals.grab_clipboard_text` stubbed, never the real clipboard). The
suite-wide `tests/conftest.py` points `Path.home()` at a temporary folder, and `date.today()`
is frozen to the examples' Friday through the module-date seam every date test uses.

The echo is read off the PAINTED screen (`app.screen._compositor.render_strips`), on the
dialog's own key-line row (`#task-keys` / `.modal-keys`), never off the widget's attribute, so
a line that is set but not painted fails. Expected lines, ISO dates, tones, placeholders and
notices all come from `incD5/examples/examples.json`; none is retyped. The landing notice's
toast is cleared after mount (its overlay would cover the right end of a long key line).

On the base tree the echo does not exist, so AT-5541..AT-5544 run RED on their first painted
assertion; the save steps they also pin (the incB2 refusal and the resolved ISO dates) pass on
base by design.
"""
from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

import pytest
from rich.cells import cell_len
from textual.widgets import Input, Select

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD5"
                  / "examples" / "examples.json")

EXAMPLES = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EXAMPLES["today"])
OVER = EXAMPLES["over_tone"]

_SEQ = {"n": 0}


def _ex(*keys):
    node = EXAMPLES
    for key in keys:
        node = node[key]
    return node


def _line(field: str, word: str, ctx: str = "board") -> str:
    return _ex("line", field, word, ctx)


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture
def frozen(monkeypatch):
    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)
    models = importlib.import_module("taskboard.models")
    caches = [getattr(models, n) for n in ("_country_calendar", "_board_holidays")
              if hasattr(getattr(models, n, None), "cache_clear")]
    for cache in caches:
        cache.cache_clear()
    yield
    for cache in caches:
        cache.cache_clear()


def _board(tmp_path: Path, *, calendar=None, projects=None, tasks=None,
           hint: str = "board") -> Board:
    _SEQ["n"] += 1
    projects = projects if projects is not None else [Project("Plat", "sky", id="plat")]
    b = Board(projects, tasks or [], tmp_path / f"{hint}-{_SEQ['n']}.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not None:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


# --------------------------------------------------------------------------- #
# keys and flights
# --------------------------------------------------------------------------- #
async def _boot(pilot) -> None:
    await pilot.pause()
    pilot.app.clear_notifications()      # the landing notice's toast covers a long key line


async def _type(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


async def _open_task(pilot, app) -> None:
    await _boot(pilot)
    await pilot.press("a")
    await pilot.pause()
    await pilot.press("tab")
    await pilot.pause()
    assert type(app.screen).__name__ == "TaskModal", "`a`, `⇥` did not open the task dialog"


async def _open_task_edit(pilot, app, task_id: str) -> None:
    await _boot(pilot)
    app.selected_task_id = task_id
    app.refresh_view()
    await pilot.pause()
    await pilot.press("e")
    await pilot.pause()
    assert type(app.screen).__name__ == "TaskModal", "`e` did not open the task dialog"


async def _open_project(pilot, app) -> None:
    await _boot(pilot)
    await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
    await pilot.pause()
    assert type(app.screen).__name__ == "ProjectModal", "`p` did not open the project dialog"


async def _close(pilot) -> None:
    await pilot.press("escape")
    await pilot.pause()


async def _focus(pilot, app, field_id: str) -> None:
    app.screen.query_one(f"#{field_id}", Input).focus()
    # Two pauses (R-CI-B9-5, CI run 50834369625 on windows-latest): the first delivers
    # DescendantFocus -> show_echo() -> Static.update(); the second paints under Windows'
    # 15.6 ms clock tick so render_strips reads the painted echo instead of the prior key line.
    await pilot.pause()
    await pilot.pause()


async def _fill(pilot, app, field_id: str, text: str) -> None:
    inp = app.screen.query_one(f"#{field_id}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = ""
    await pilot.pause()
    await _type(pilot, text)


async def _paste(pilot, app, field_id: str, text: str, clip: dict) -> None:
    clip["text"] = text
    inp = app.screen.query_one(f"#{field_id}", Input)
    inp.focus()
    await pilot.pause()
    await pilot.press("ctrl+v")
    await pilot.pause()


# --------------------------------------------------------------------------- #
# the painted screen
# --------------------------------------------------------------------------- #
def _strips(app):
    return app.screen._compositor.render_strips(app.screen.size)


def _rows(app) -> list[str]:
    return [s.text for s in _strips(app)]


def _cells(strip) -> list[tuple[str, str | None]]:
    out = []
    for seg in strip:
        st = seg.style
        fg = st.color.triplet.hex.lower() if st and st.color and st.color.triplet else None
        for ch in seg.text:
            out.append((ch, fg))
            out += [("", fg)] * (cell_len(ch) - 1)
    return out


def _key_node(app):
    for sel in ("#task-keys", ".modal-keys"):
        found = list(app.screen.query(sel))
        if found:
            return found[-1]
    pytest.fail("the dialog paints no key line (#task-keys / .modal-keys)")


def _key_y(app) -> int:
    return _key_node(app).region.y


def _key_row(app) -> str:
    return _rows(app)[_key_y(app)]


def _assert_echo(app, expected: str, arm: str) -> None:
    y = _key_y(app)
    rows = _rows(app)
    holding = [i for i, r in enumerate(rows) if expected in r]
    assert y in holding, f"{arm}: the key line (row {y}) does not hold {expected!r}: {rows[y]!r}"
    assert holding == [y], \
        f"{arm}: {expected!r} is painted on rows {holding}, not only the key line's row {y}"
    if " · off" not in expected:   # E5-D5-1: a wrong calendar must not slip in a ` · off`
        assert " · off" not in rows[y], f"{arm}: the key line adds ` · off`: {rows[y]!r}"


def _assert_keys(app, arm: str) -> None:
    row = _key_row(app)
    assert "alt+s save" in row and "alt+t start" in row, \
        f"{arm}: the keys are not back on the key line: {row!r}"
    assert "start →" not in row and "due →" not in row, \
        f"{arm}: an echo is still on the key line: {row!r}"


def _fg(app, needle: str, arm: str) -> str:
    y = _key_y(app)
    cells = _cells(_strips(app)[y])
    text = "".join(ch for ch, _ in cells)
    i = text.find(needle)
    assert i >= 0, f"{arm}: {needle!r} is not painted on the key line: {text!r}"
    fg = cells[i][1]
    assert fg, f"{arm}: {needle!r} is painted with no foreground colour"
    return fg.lstrip("#").lower()


def _tone(value: str) -> str:
    return value.lstrip("#").lower()


# =========================================================================== #
# AT-5541 — the echo while typing, in one task dialog and one project dialog
# =========================================================================== #
async def test_AT_5541_the_echo_while_typing(frozen, tmp_path):
    """AT-5541 (HLR-5541, HLR-5543, HLR-5544): `a` on the default board — `fri` in
    `#f-start` paints `start → Fri Dec 18` and the field holds `fri`; `#f-due` `sat` paints
    `due → Sat Dec 12 · off`; `#f-title` brings the keys back. `p` — `fri` → the start
    echo; `sat` in due → the due echo and no start echo; clearing `#f-start` paints the
    examples line; `banana` paints `start → not a date` in `#f43f5e`. RED on base: every
    echo arm's key line still holds the shipped keys."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"), "task dialog, start=fri")
        assert app.screen.query_one("#f-start", Input).value == "fri"
        await _fill(pilot, app, "f-due", "sat")
        _assert_echo(app, _line("due", "sat"), "task dialog, due=sat")
        await _focus(pilot, app, "f-title")
        _assert_keys(app, "task dialog, #f-title focused")
        await _close(pilot)
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"), "project dialog, start=fri")
        await _fill(pilot, app, "f-due", "sat")
        _assert_echo(app, _line("due", "sat"), "project dialog, due=sat")
        assert "start →" not in _key_row(app), \
            f"the unfocused field's echo is on the line: {_key_row(app)!r}"
        await _focus(pilot, app, "f-start")
        app.screen.query_one("#f-start", Input).value = ""
        await pilot.pause()
        _assert_echo(app, _line("start", ""), "project dialog, start cleared")
        await _type(pilot, "banana")
        _assert_echo(app, _line("start", "banana"), "project dialog, start=banana")
        assert _fg(app, "not a date", "project dialog, start=banana") == _tone(OVER), \
            "`not a date` is not painted in the over tone"


# =========================================================================== #
# AT-5542 — the calendar is the dialog's current choices
# =========================================================================== #
async def test_AT_5542_the_calendar_is_the_dialogs(frozen, tmp_path):
    """AT-5542 (HLR-5542), four runs of `jan 18` then `jan 26`:
    1. the default board (MX + US), project dialog without a country →
       `start → Mon Jan 18 · off`, `start → Tue Jan 26`;
    2. a board with MX only on → `start → Mon Jan 18`, `start → Tue Jan 26`;
    3. the default board, a task in a project whose country is IN, `#f-team` on `Default` →
       `start → Mon Jan 18`, `start → Tue Jan 26 · off`;
    4. the same task with `#f-team` set to Mexico and `#f-start` focused again — no
       keystroke → `start → Tue Jan 26`, then `start → Mon Jan 18`, `start → Tue Jan 26`.
    RED on base: no echo on any key line."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for word in ("jan 18", "jan 26"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _line("start", word, "board"), f"AT-5542 run 1, {word}")
    app2 = _app(_board(tmp_path, calendar={"countries": ["MX"]}, hint="mx"))
    async with app2.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app2)
        for word in ("jan 18", "jan 26"):
            await _fill(pilot, app2, "f-start", word)
            _assert_echo(app2, _line("start", word, "mx"), f"AT-5542 run 2, {word}")
    pin = Project("IN work", "sky", id="pin")
    pin.extra["country"] = "IN"
    app3 = _app(_board(tmp_path, projects=[pin],
                       tasks=[Task("A task", "pin", "Doing", id="t1")], hint="in"))
    async with app3.run_test(size=(140, 40)) as pilot:
        await _open_task_edit(pilot, app3, "t1")
        for word in ("jan 18", "jan 26"):
            await _fill(pilot, app3, "f-start", word)
            _assert_echo(app3, _ex("task_chain", "team_board_project_in", word),
                         f"AT-5542 run 3, {word}")
    app4 = _app(_board(tmp_path, projects=[pin],
                       tasks=[Task("A task", "pin", "Doing", id="t1")], hint="in2"))
    async with app4.run_test(size=(140, 40)) as pilot:
        await _open_task_edit(pilot, app4, "t1")
        await _fill(pilot, app4, "f-start", "jan 26")
        _assert_echo(app4, _ex("task_chain", "team_board_project_in", "jan 26"),
                     "AT-5542 run 4, Default")
        team = app4.screen.query_one("#f-team", Select)
        team.focus()
        await pilot.pause()
        team.value = "MX"
        await pilot.pause()
        await _focus(pilot, app4, "f-start")
        _assert_echo(app4, _ex("task_chain", "team_mx", "jan 26"),
                     "AT-5542 run 4, Team MX, no keystroke")
        for word in ("jan 18", "jan 26"):
            await _fill(pilot, app4, "f-start", word)
            _assert_echo(app4, _ex("task_chain", "team_mx", word),
                         f"AT-5542 run 4, Team MX, {word}")


# =========================================================================== #
# AT-5543 — the examples, and the save untouched
# =========================================================================== #
async def test_AT_5543_the_examples_and_the_save_untouched(frozen, tmp_path):
    """AT-5543 (HLR-5545, HLR-5546): `p` — the empty `#f-start` and `#f-due` paint the two
    example lines and the two placeholders are `start`/`due`; `banana` + `alt+s` → the
    shipped refusal (plain text), the dialog stays, the board file is byte-identical and the
    line still reads `start → not a date`; `fri` + `alt+s` → the dialog closes and the saved
    project's `start_date` is the oracle's `echo.fri.board.iso`; `a` — the task dialog's two
    empty, focused fields paint the same two example lines. RED on base: no example line,
    and the project dialog's placeholders say `optional`."""
    board = _board(tmp_path)
    app = _app(board)
    notice = _ex("notices", "start", "banana")
    async with app.run_test(size=(140, 40), notifications=True) as pilot:
        await _open_project(pilot, app)
        for field in ("f-start", "f-due"):
            await _focus(pilot, app, field)
            _assert_echo(app, _line(field[2:], ""), f"AT-5543, empty {field}")
        for field, name in (("f-start", "start"), ("f-due", "due")):
            got = app.screen.query_one(f"#{field}", Input).placeholder
            assert got == _ex("placeholders", name), \
                f"the project dialog's {field} placeholder is {got!r}"
        await _fill(pilot, app, "f-start", "banana")
        before = board.path.read_bytes()
        await pilot.press("alt+s")
        await pilot.pause()
        assert type(app.screen).__name__ == "ProjectModal", "a refused save dismissed the dialog"
        notes = [n for n in app._notifications if str(n.message) == notice]
        assert notes, [str(n.message) for n in app._notifications]
        assert notes[-1].markup is False, "the refusal notice was sent as markup"
        assert board.path.read_bytes() == before, "a refused save wrote the board file"
        _assert_echo(app, _line("start", "banana"), "AT-5543, refused save")
        await _fill(pilot, app, "f-start", "fri")
        await pilot.press("alt+s")
        await pilot.pause()
        assert type(app.screen).__name__ != "ProjectModal", "a valid save did not dismiss"
        assert app.board.projects[-1].start_date == _ex("echo", "fri", "board", "iso")
        await _open_task(pilot, app)
        for field in ("f-start", "f-due"):
            await _focus(pilot, app, field)
            _assert_echo(app, _line(field[2:], ""), f"AT-5543, empty task {field}")


# =========================================================================== #
# AT-5544 — hostile pastes into a date field
# =========================================================================== #
async def test_AT_5544_a_hostile_paste_into_a_date_field(frozen, tmp_path, monkeypatch):
    """AT-5544 (HLR-5543, HLR-5546): `ctrl+v` into `#f-start` with the clipboard stubbed — a
    text holding a control character, a 4,000-character text and `[LINK=http://e]x` each paint
    `start → not a date`, the app stays alive, the dialog stays, no part of the typed text
    reaches the key line, and the board file's bytes are unchanged throughout. RED on base:
    the key line keeps the shipped keys."""
    from taskboard import modals
    clip = {"text": ""}
    monkeypatch.setattr(modals, "grab_clipboard_text", lambda: clip["text"])
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        before = board.path.read_bytes()
        for text in (_ex("hostile", "control"), _ex("hostile", "long"),
                     _ex("hostile", "markup")):
            await _fill(pilot, app, "f-start", "")
            await _paste(pilot, app, "f-start", text, clip)
            assert app.is_running, f"the app died on a hostile paste ({text[:12]!r})"
            assert type(app.screen).__name__ == "TaskModal", \
                f"a hostile paste ({text[:12]!r}) dismissed the dialog"
            _assert_echo(app, _line("start", text), f"AT-5544, {text[:12]!r}")
            assert "[LINK" not in _key_row(app), \
                f"the typed markup reached the key line: {_key_row(app)!r}"
            assert board.path.read_bytes() == before, "a hostile paste wrote the board file"
