"""incD5 — the typed-date echo in the dialogs' key line: the case tests (TC-5861..TC-5884).

Batch 2026-12-11-batch-02 · US-5505 · HLR-5541..5546 · LLR-5541.1–5546.3. The cases are
`.dev-flow/2026-12-11-batch-02/incD5/02-test-cases-D5.md`; every expected line, date, tone,
notice and placeholder is read from `incD5/examples/examples.json` — none is retyped by hand.
TODAY is the examples' Friday (`examples.json` `today`), frozen through the same module-date
seam `tests/test_date_words_dialogs.py` and `tests/test_holidays_app.py` use; the boards live
under `tmp_path` only and the suite-wide `tests/conftest.py` already points `Path.home()` at a
temporary folder, so neither the operator's home nor their boards are touched.

Every arm is driven through Textual's pilot and read off the PAINTED screen
(`app.screen._compositor.render_strips`), on the dialog's own key-line row (`#task-keys` in the
task dialog, `.modal-keys` in the project dialog) — never off a widget attribute, so a line
that is set but not painted fails. Seams are reached lazily (no `date_echo`/`echo_line` import):
the base tree collects this file and every echo arm fails RED on its own there, because the
shipped dialogs never write an echo into their key lines and the project dialog's date fields
still say `optional`. The save arms (TC-5876, TC-5878, and TC-5877's refusal) are regression
PINS of the incB2 path: they pass on base by design, and go RED only if the echo is wired into
the save. No clipboard read or write is real: the hostile-paste arms stub
`taskboard.modals.grab_clipboard_text`.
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
TODAY = date.fromisoformat(EXAMPLES["today"])          # the fixed Friday, from the oracle
MUT = EXAMPLES["mut_tone"]
SOON = EXAMPLES["soon_tone"]
OVER = EXAMPLES["over_tone"]

_ABSENT = object()
_SEQ = {"n": 0}


def _ex(*keys):
    """One committed expected value, by path in `examples.json` (never retyped)."""
    node = EXAMPLES
    for key in keys:
        node = node[key]
    return node


def _line(field: str, word: str, ctx: str = "board") -> str:
    """The expected key line for `field` holding `word` under the `ctx` calendar."""
    return _ex("line", field, word, ctx)


# --------------------------------------------------------------------------- #
# the frozen today and the tmp boards
# --------------------------------------------------------------------------- #
class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture
def frozen(monkeypatch):
    """Pin `date.today()` for the app, the models, the views and the dialogs — the echo reads
    `modals.date`, the calendars read `models.date` — and drop the calendar caches around the
    test (the examples' holiday sets are the oracle's, not a previous test's)."""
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


def _board(tmp_path: Path, *, calendar=_ABSENT, projects=None, tasks=None,
           hint: str = "board") -> Board:
    """A board saved under tmp_path, marked so no migration/renumber save fires on open, with
    or without a `settings["calendar"]` (`_ABSENT` keeps the default MX + US)."""
    _SEQ["n"] += 1
    projects = projects if projects is not None else [Project("Plat", "sky", id="plat")]
    b = Board(projects, tasks or [], tmp_path / f"{hint}-{_SEQ['n']}.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not _ABSENT:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


# --------------------------------------------------------------------------- #
# the pilot helpers
# --------------------------------------------------------------------------- #
async def _type(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


async def _boot(pilot) -> None:
    """Let the app finish mounting and clear the landing notice's toast: on a board whose
    settings carry no `calendar` (the default board) the incB4 notice toasts at start, and
    its overlay would cover the right end of a long key line (the 44-cell examples line)."""
    await pilot.pause()
    pilot.app.clear_notifications()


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


async def _close(pilot, app) -> None:
    await pilot.press("escape")
    await pilot.pause()


async def _focus(pilot, app, field_id: str) -> None:
    app.screen.query_one(f"#{field_id}", Input).focus()
    await pilot.pause()


async def _fill(pilot, app, field_id: str, text: str) -> None:
    """Focus a date field, clear it (a whole-text change) and type `text` key by key."""
    inp = app.screen.query_one(f"#{field_id}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = ""
    await pilot.pause()
    await _type(pilot, text)


async def _clear(pilot, app, field_id: str) -> None:
    inp = app.screen.query_one(f"#{field_id}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = ""
    await pilot.pause()


async def _paste(pilot, app, field_id: str, text: str, clip: dict) -> None:
    """`ctrl+v` into a date field with the OS clipboard stubbed (never the real one)."""
    clip["text"] = text
    inp = app.screen.query_one(f"#{field_id}", Input)
    inp.focus()
    await pilot.pause()
    await pilot.press("ctrl+v")
    await pilot.pause()


# --------------------------------------------------------------------------- #
# reading the painted screen
# --------------------------------------------------------------------------- #
def _strips(app):
    return app.screen._compositor.render_strips(app.screen.size)


def _rows(app) -> list[str]:
    return [s.text for s in _strips(app)]


def _cells(strip) -> list[tuple[str, str | None]]:
    """One (char, fg hex) per terminal cell; a wide glyph's second cell is ("", fg)."""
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


def _assert_echo(app, expected: str) -> None:
    """`expected` is painted on the dialog's key-line row AND on no other row."""
    y = _key_y(app)
    rows = _rows(app)
    holding = [i for i, r in enumerate(rows) if expected in r]
    assert y in holding, (f"the key line (row {y}) does not hold {expected!r}: "
                          f"{rows[y]!r}")
    assert holding == [y], (f"{expected!r} is painted on rows {holding}, not only the key "
                            f"line's row {y}")
    if " · off" not in expected:   # E5-D5-1: a wrong calendar must not slip in a ` · off`
        assert " · off" not in rows[y], f"the key line adds ` · off`: {rows[y]!r}"


def _assert_absent(app, needle: str, why: str = "") -> None:
    hits = [i for i, r in enumerate(_rows(app)) if needle in r]
    assert not hits, f"{needle!r} is painted on rows {hits}{(' — ' + why) if why else ''}"


def _assert_key_absent(app, needle: str, why: str = "") -> None:
    """`needle` is not on the key-line row (the field's own text is legitimately painted
    elsewhere — in the field itself)."""
    row = _key_row(app)
    assert needle not in row, \
        f"the key line holds {needle!r}{(' — ' + why) if why else ''}: {row!r}"


def _assert_keys(app, which: str) -> None:
    """The dialog's own keys are back on the key line (and no date echo is there)."""
    row = _key_row(app)
    assert "alt+s save" in row, f"{which}: the key line holds no `alt+s save`: {row!r}"
    assert "alt+t start" in row, f"{which}: the key line holds no `alt+t start`: {row!r}"
    assert "start →" not in row and "due →" not in row, \
        f"{which}: the key line still holds an echo: {row!r}"


def _fg(app, needle: str) -> str | None:
    """The painted foreground hex of the first cell of `needle` on the key-line row."""
    y = _key_y(app)
    cells = _cells(_strips(app)[y])
    text = "".join(ch for ch, _ in cells)
    i = text.find(needle)
    assert i >= 0, f"{needle!r} is not painted on the key line (row {y}): {text!r}"
    fg = cells[i][1]
    return fg.lstrip("#").lower() if fg else None


def _tone(value: str) -> str:
    return value.lstrip("#").lower()


# =========================================================================== #
# LLR-5541.1 — the echo is the key line, and only while a date field has focus
# =========================================================================== #
async def test_TC_5861_the_echo_is_the_key_line(frozen, tmp_path):
    """LLR-5541.1 (4/4): the task dialog's `#f-start` holding `fri` paints
    `start → Fri Dec 18` on `#task-keys` and on no other row; `#f-title` focused puts the
    keys back, with no `start →`; the same two arms in the project dialog's `.modal-keys`
    row (`#f-name` for the non-date field). RED on base: neither key line moves."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        await _focus(pilot, app, "f-title")
        _assert_keys(app, "the task dialog with #f-title focused")
        await _close(pilot, app)
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        await _focus(pilot, app, "f-name")
        _assert_keys(app, "the project dialog with #f-name focused")


# =========================================================================== #
# LLR-5541.2 — every keystroke rewrites the echo from the whole text
# =========================================================================== #
async def test_TC_5862_the_echo_follows_every_keystroke(frozen, tmp_path):
    """LLR-5541.2 (5/5): typed one key at a time, `f` → `start → not a date`, `fr` →
    `start → not a date`, `fri` → `start → Fri Dec 18`, `frix` → `start → not a date`,
    then one backspace → `start → Fri Dec 18`. RED on base: no echo appears."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "")
        for key, word in (("f", "f"), ("r", "fr"), ("i", "fri"), ("x", "frix")):
            await pilot.press(key)
            await pilot.pause()
            _assert_echo(app, _line("start", word))
        await pilot.press("backspace")
        await pilot.pause()
        _assert_echo(app, _line("start", "fri"))


# =========================================================================== #
# LLR-5541.3 — a date word echoes the day it resolves to
# =========================================================================== #
async def test_TC_5863_a_date_word_echoes_day_mon_d(frozen, tmp_path):
    """LLR-5541.3 (6/6): in the project dialog, `fri`, `+3d`, `jan 11`, `eom`, `today` and
    `2026-12-28` each paint the day they resolve to on the key line (the oracle's
    `line.start.<word>.board`). RED on base: the key line keeps the shipped keys."""
    app = _app(_board(tmp_path))
    words = ["fri", "+3d", "jan 11", "eom", "today", "2026-12-28"]
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for word in words:
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _line("start", word))


# =========================================================================== #
# LLR-5541.4 — the line names the focused date field, never the other one
# =========================================================================== #
async def test_TC_5864_the_line_names_the_focused_field(frozen, tmp_path):
    """LLR-5541.4 (4/4): `#f-start` `fri` → `start → Fri Dec 18`; `#f-due` `banana` →
    `due → not a date` (no `Fri Dec 18` on the line); back to `#f-start` → its own echo
    again; the project dialog with `#f-due` holding `fri` and a keystroke in `#f-name` →
    no date echo on the non-date field's line, and `due → Fri Dec 18` back when `#f-due`
    takes the focus again. RED on base: neither dialog writes an echo.

    Arm 4 is stated as LLR-5541.6 states the blur (the keys come back while `#f-name` has
    the focus); LLR-5541.4's own wording ("the row still reads `due → Fri Dec 18`" with
    `#f-name` focused) cannot hold beside LLR-5541.6 and AT-5541's blur arm — flagged in
    the hand-back."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        await _fill(pilot, app, "f-due", "banana")
        _assert_echo(app, _line("due", "banana"))
        _assert_absent(app, _line("start", "fri"), "the unfocused field's echo is on the line")
        await _focus(pilot, app, "f-start")
        _assert_echo(app, _line("start", "fri"))
        await _close(pilot, app)
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-due", "fri")
        _assert_echo(app, _line("due", "fri"))
        await _focus(pilot, app, "f-name")
        await _type(pilot, "x")
        _assert_keys(app, "the project dialog with #f-name holding a keystroke")
        await _focus(pilot, app, "f-due")
        _assert_echo(app, _line("due", "fri"))


# =========================================================================== #
# LLR-5541.5 — the echo is painted in the `mut` tone
# =========================================================================== #
async def test_TC_5879_the_echo_is_in_the_mut_tone(frozen, tmp_path):
    """LLR-5541.5 (3/3): the painted segment holding `Fri Dec 18` is `#8b98a5`, and so is
    the `start → ` prefix; a `not a date` row's segment is `#f43f5e`, not `#8b98a5`.
    RED on base: no such segment is painted."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        assert _fg(app, "Fri Dec 18") == _tone(MUT), "the day's segment is not the mut tone"
        assert _fg(app, "start →") == _tone(MUT), "the field prefix is not the mut tone"
        await _fill(pilot, app, "f-start", "banana")
        _assert_echo(app, _line("start", "banana"))
        assert _fg(app, "not a date") == _tone(OVER), "`not a date` is not the over tone"
        assert _fg(app, "not a date") != _tone(MUT), "`not a date` is painted as the echo"


# =========================================================================== #
# LLR-5541.6 — the keys come back when no date field has the focus
# =========================================================================== #
async def test_TC_5880_the_keys_come_back_on_blur(frozen, tmp_path):
    """LLR-5541.6 (4/4): task dialog, `#f-start` `fri` → `start → Fri Dec 18`, `#f-title`
    focused → `alt+s save` and `alt+t start` and no `start →`; project dialog,
    `#f-due` `sat` → `due → Sat Dec 12 · off`, `#f-name` focused → the keys, no echo.
    RED on base: the keys never left, so the echo arms are absent."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        await _focus(pilot, app, "f-title")
        _assert_keys(app, "the task dialog after the blur")
        await _close(pilot, app)
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-due", "sat")
        _assert_echo(app, _line("due", "sat"))
        await _focus(pilot, app, "f-name")
        _assert_keys(app, "the project dialog after the blur")


# =========================================================================== #
# LLR-5542.1 — ` · off` on a day the dialog's calendar does not work
# =========================================================================== #
async def test_TC_5865_a_non_working_day_appends_off(frozen, tmp_path):
    """LLR-5542.1 (4/4): the project dialog on the default board — `+2w` →
    `start → Fri Dec 25 · off`, `jan 18` → `start → Mon Jan 18 · off`, `2026-12-25` →
    `start → Fri Dec 25 · off`; on a board with no country on, `sat` →
    `start → Sat Dec 12 · off`. RED on base: no echo, no suffix."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for word in ("+2w", "jan 18", "2026-12-25"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _line("start", word, "board"))
    app2 = _app(_board(tmp_path, calendar={"countries": []}, hint="none"))
    async with app2.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app2)
        await _fill(pilot, app2, "f-start", "sat")
        _assert_echo(app2, _line("start", "sat", "none"))


# =========================================================================== #
# LLR-5542.2 — a working day appends nothing
# =========================================================================== #
async def test_TC_5866_a_working_day_appends_nothing(frozen, tmp_path):
    """LLR-5542.2 (3/3): `+3d` → `start → Mon Dec 14`, `eom` → `start → Thu Dec 31`,
    `2026-12-28` → `start → Mon Dec 28`, each with no ` · off` on the line.
    RED on base: no echo."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for word in ("+3d", "eom", "2026-12-28"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _line("start", word, "board"))
            _assert_absent(app, " · off", f"a working day must not carry the suffix ({word})")


# =========================================================================== #
# LLR-5542.3 — the calendar follows the board's saved countries
# =========================================================================== #
async def test_TC_5867_the_suffix_follows_the_boards_countries(frozen, tmp_path):
    """LLR-5542.3 (4/4): `jan 18` → `start → Mon Jan 18 · off` on the default board (MX +
    US) and `start → Mon Jan 18` on a board with MX only on; `+2w` → `start → Fri Dec 25
    · off` on the default board and `start → Fri Dec 25` on a board with no country on.
    RED on base: no echo."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-start", "jan 18")
        _assert_echo(app, _line("start", "jan 18", "board"))
        await _fill(pilot, app, "f-start", "+2w")
        _assert_echo(app, _line("start", "+2w", "board"))
    app2 = _app(_board(tmp_path, calendar={"countries": ["MX"]}, hint="mx"))
    async with app2.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app2)
        await _fill(pilot, app2, "f-start", "jan 18")
        _assert_echo(app2, _line("start", "jan 18", "mx"))
    app3 = _app(_board(tmp_path, calendar={"countries": []}, hint="none"))
    async with app3.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app3)
        await _fill(pilot, app3, "f-start", "+2w")
        _assert_echo(app3, _line("start", "+2w", "none"))


# =========================================================================== #
# LLR-5542.4 — the task dialog's calendar follows its project select
# =========================================================================== #
async def test_TC_5868_the_suffix_follows_the_projects_country(frozen, tmp_path):
    """LLR-5542.4 (4/4): with `#f-team` on `Default`, a task in a project whose country is
    IN — `jan 26` → `start → Tue Jan 26 · off` (Republic Day), `jan 18` →
    `start → Mon Jan 18`; the same task in a project with no country — `jan 26` →
    `start → Tue Jan 26`, `jan 18` → `start → Mon Jan 18 · off`. RED on base: no echo."""
    pin = Project("IN work", "sky", id="pin")
    pin.extra["country"] = "IN"
    pnone = Project("No country", "lime", id="pnone")
    app = _app(_board(tmp_path, projects=[pin, pnone],
                      tasks=[Task("A task", "pin", "Doing", id="t1")], hint="in"))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task_edit(pilot, app, "t1")
        for word in ("jan 26", "jan 18"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _ex("task_chain", "team_board_project_in", word))
    app2 = _app(_board(tmp_path, projects=[pin, pnone],
                       tasks=[Task("A task", "pnone", "Doing", id="t1")], hint="noproj"))
    async with app2.run_test(size=(140, 40)) as pilot:
        await _open_task_edit(pilot, app2, "t1")
        for word in ("jan 26", "jan 18"):
            await _fill(pilot, app2, "f-start", word)
            _assert_echo(app2, _ex("task_chain", "team_board_no_project", word))


# =========================================================================== #
# LLR-5542.5 — a chosen `#f-team` country decides, in both dialogs
# =========================================================================== #
async def test_TC_5881_the_team_country_decides(frozen, tmp_path):
    """LLR-5542.5 (4/4): the default board with `#f-team` on MX — task dialog: `jan 18` →
    `start → Mon Jan 18`, `jan 1` → `start → Fri Jan 1 · off`; the project dialog: the
    same two (`mxcountry`). RED on base: no echo."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        team = app.screen.query_one("#f-team", Select)
        team.focus()
        await pilot.pause()
        team.value = "MX"
        await pilot.pause()
        for word in ("jan 18", "jan 1"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _ex("task_chain", "team_mx", word))
        await _close(pilot, app)
        await _open_project(pilot, app)
        team = app.screen.query_one("#f-team", Select)
        team.focus()
        await pilot.pause()
        team.value = "MX"
        await pilot.pause()
        for word in ("jan 18", "jan 1"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _line("start", word, "mxcountry"))


# =========================================================================== #
# LLR-5542.6 — the echo reads the selects again when a date field gains focus
# =========================================================================== #
async def test_TC_5882_a_select_change_moves_the_suffix(frozen, tmp_path):
    """LLR-5542.6 (3/3): a task in the IN project — `jan 26` typed with `#f-team` on
    `Default` → `start → Tue Jan 26 · off`; `#f-team` set to MX and `#f-start` focused
    again, with no keystroke → `start → Tue Jan 26`; `#f-team` back to `Default` and
    `#f-start` focused again → `start → Tue Jan 26 · off`. RED on base: no echo."""
    pin = Project("IN work", "sky", id="pin")
    pin.extra["country"] = "IN"
    board = _board(tmp_path, projects=[pin], tasks=[Task("A task", "pin", "Doing", id="t1")])
    app = _app(board)
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task_edit(pilot, app, "t1")
        await _fill(pilot, app, "f-start", "jan 26")
        _assert_echo(app, _ex("task_chain", "team_board_project_in", "jan 26"))
        team = app.screen.query_one("#f-team", Select)
        team.focus()
        await pilot.pause()
        team.value = "MX"
        await pilot.pause()
        await _focus(pilot, app, "f-start")
        _assert_echo(app, _ex("task_chain", "team_mx", "jan 26"))
        team.focus()
        await pilot.pause()
        team.value = "__none__"
        await pilot.pause()
        await _focus(pilot, app, "f-start")
        _assert_echo(app, _ex("task_chain", "team_board_project_in", "jan 26"))


# =========================================================================== #
# LLR-5542.7 — the suffix is painted in the `soon` tone
# =========================================================================== #
async def test_TC_5883_the_suffix_is_in_the_soon_tone(frozen, tmp_path):
    """LLR-5542.7 (2/2): the painted segment holding ` · off` is `#fbbf24`, and the day's
    segment beside it `#8b98a5`. RED on base: no such segment is painted."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "sat")
        _assert_echo(app, _line("start", "sat"))
        assert _fg(app, " · off") == _tone(SOON), "the suffix is not the soon tone"
        assert _fg(app, "Sat Dec 12") == _tone(MUT), "the day is not the mut tone"


# =========================================================================== #
# LLR-5543.1 — an unreadable text says `not a date`
# =========================================================================== #
async def test_TC_5869_an_unreadable_text_says_not_a_date(frozen, tmp_path):
    """LLR-5543.1 (4/4): `banana`, `f`, `fr` and `frix` each paint `start → not a date`.
    RED on base: no echo."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for word in ("banana", "f", "fr", "frix"):
            await _fill(pilot, app, "f-start", word)
            _assert_echo(app, _line("start", word, "board"))


# =========================================================================== #
# LLR-5543.2 — `not a date` is painted in the `over` tone
# =========================================================================== #
async def test_TC_5870_not_a_date_is_in_the_over_tone(frozen, tmp_path):
    """LLR-5543.2 (2/2): the painted segment holding `not a date` is `#f43f5e`; a valid
    echo's segment (`Fri Dec 18`) is not. RED on base: no such segment is painted."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "banana")
        _assert_echo(app, _line("start", "banana"))
        assert _fg(app, "not a date") == _tone(OVER), "`not a date` is not the over tone"
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        assert _fg(app, "Fri Dec 18") != _tone(OVER), "a valid echo is painted in the over tone"


# =========================================================================== #
# LLR-5543.3 — a hostile text says `not a date`
# =========================================================================== #
async def test_TC_5871_a_hostile_text_says_not_a_date(frozen, tmp_path, monkeypatch):
    """LLR-5543.3 (3/3): a text holding a control character (`"\\x07banana"`), one outside
    printable ASCII (`dreißig`) and one of 4,000 characters each paint
    `start → not a date` (pasted: `ctrl+v`, the clipboard stubbed). RED on base: no echo."""
    from taskboard import modals
    clip = {"text": ""}
    monkeypatch.setattr(modals, "grab_clipboard_text", lambda: clip["text"])
    app = _app(_board(tmp_path))
    texts = [EXAMPLES["hostile"]["control"], EXAMPLES["hostile"]["non_ascii"],
             EXAMPLES["hostile"]["long"]]
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        for text in texts:
            await _clear(pilot, app, "f-start")
            await _paste(pilot, app, "f-start", text, clip)
            _assert_echo(app, _line("start", text))


# =========================================================================== #
# LLR-5543.4 — only the three fixed forms, never a part of the typed text
# =========================================================================== #
async def test_TC_5872_the_echo_never_repeats_the_typed_text(frozen, tmp_path, monkeypatch):
    """LLR-5543.4 (3/3): `[LINK=http://e]x` and `[red]x[/red]` (pasted) each paint
    `start → not a date`, the dialog stays open and no markup is parsed; `"\\x07banana"`
    paints the same. RED on base: no echo."""
    from taskboard import modals
    clip = {"text": ""}
    monkeypatch.setattr(modals, "grab_clipboard_text", lambda: clip["text"])
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        for text in (EXAMPLES["hostile"]["markup"], "[red]x[/red]",
                     EXAMPLES["hostile"]["control"]):
            await _clear(pilot, app, "f-start")
            await _paste(pilot, app, "f-start", text, clip)
            assert type(app.screen).__name__ == "TaskModal", \
                f"a hostile paste ({text[:12]!r}) dismissed the dialog"
            _assert_echo(app, _line("start", text))
            _assert_key_absent(app, text.split("\x07")[-1][:8],
                               "the typed text reached the key line")


# =========================================================================== #
# LLR-5544.1 — an empty focused field has no date echo
# =========================================================================== #
async def test_TC_5873_an_empty_field_has_no_date_echo(frozen, tmp_path):
    """LLR-5544.1 (3/3): `fri` → `start → Fri Dec 18`; the text cleared → the line holds
    neither `start →` nor `Fri Dec 18`; three spaces → the same. RED on base: the first
    arm's echo is absent (the cleared arms are vacuous there)."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        await _clear(pilot, app, "f-start")
        _assert_absent(app, "start →", "the cleared field kept its echo")
        _assert_absent(app, _ex("echo", "fri", "board", "text"), "the cleared field kept the day")
        inp = app.screen.query_one("#f-start", Input)
        inp.value = "   "
        await pilot.pause()
        _assert_absent(app, "start →", "the spaces-only field kept its echo")
        _assert_absent(app, _ex("echo", "fri", "board", "text"),
                       "the spaces-only field kept the day")


# =========================================================================== #
# LLR-5545.1 — an empty focused field shows the examples
# =========================================================================== #
async def test_TC_5874_an_empty_field_shows_the_examples(frozen, tmp_path):
    """LLR-5545.1 (4/4): a new project dialog's empty `#f-start` → the `start:` line, and
    its empty `#f-due` → the `due:` line; a new task dialog's two fields → the same two.
    RED on base: both key lines keep the keys."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for field in ("f-start", "f-due"):
            await _focus(pilot, app, field)
            _assert_echo(app, _line(field[2:], ""))
        await _close(pilot, app)
        await _open_task(pilot, app)
        for field in ("f-start", "f-due"):
            await _focus(pilot, app, field)
            _assert_echo(app, _line(field[2:], ""))


# =========================================================================== #
# LLR-5545.2 — a filled field shows no examples
# =========================================================================== #
async def test_TC_5875_a_filled_field_shows_no_examples(frozen, tmp_path):
    """LLR-5545.2 (2/2): with `fri` typed the line holds `start → Fri Dec 18` and not
    `fri · +3d · jan 11`; the field's value is `fri`. RED on base: the echo is absent."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        _assert_echo(app, _line("start", "fri"))
        _assert_absent(app, "fri · +3d · jan 11", "the examples stayed beside the echo")
        assert app.screen.query_one("#f-start", Input).value == "fri"


# =========================================================================== #
# LLR-5545.3 — the placeholders name the fields
# =========================================================================== #
async def test_TC_5884_the_placeholders_name_the_fields(frozen, tmp_path):
    """LLR-5545.3 (4/4): the project dialog's `#f-start`/`#f-due` placeholders are `start`
    and `due`, and the task dialog's too. RED on base: the project dialog says `optional`."""
    want = EXAMPLES["placeholders"]
    app = _app(_board(tmp_path))
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        for field, name in (("f-start", "start"), ("f-due", "due")):
            got = app.screen.query_one(f"#{field}", Input).placeholder
            assert got == want[name], f"the project dialog's {field}: {got!r} != {want[name]!r}"
            assert got != EXAMPLES["date_examples"], \
                f"the examples are in the {field} placeholder"
        await _close(pilot, app)
        await _open_task(pilot, app)
        for field, name in (("f-start", "start"), ("f-due", "due")):
            got = app.screen.query_one(f"#{field}", Input).placeholder
            assert got == want[name], f"the task dialog's {field}: {got!r} != {want[name]!r}"


# =========================================================================== #
# LLR-5546.1 — an echo writes nothing
# =========================================================================== #
async def test_TC_5876_an_echo_writes_nothing(frozen, tmp_path):
    """LLR-5546.1 (4/4) — a regression pin of the incB2 save: project dialog, `fri` in
    start and `banana` in due, no save → the board file's bytes are unchanged and the
    fields hold their text; task dialog, `fri` in start → the bytes are unchanged."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        before = board.path.read_bytes()
        await _fill(pilot, app, "f-start", "fri")
        await _fill(pilot, app, "f-due", "banana")
        assert board.path.read_bytes() == before, "an echo wrote the board file"
        assert app.screen.query_one("#f-start", Input).value == "fri"
        assert app.screen.query_one("#f-due", Input).value == "banana"
        await _close(pilot, app)
        await _open_task(pilot, app)
        before = board.path.read_bytes()
        await _fill(pilot, app, "f-start", "fri")
        assert board.path.read_bytes() == before, "an echo wrote the board file (task dialog)"


# =========================================================================== #
# LLR-5546.2 — the refusal is the shipped one
# =========================================================================== #
async def test_TC_5877_the_refusal_is_the_shipped_one(frozen, tmp_path):
    """LLR-5546.2 (4/4): `banana` in start, `alt+s` → the shipped refusal notice (plain
    text, `markup=False`), the dialog stays, the file's bytes are unchanged, and the line
    still reads `start → not a date`. The notice and the refusal are incB2's (a pin); the
    echo on the line is the increment's (RED on base)."""
    board = _board(tmp_path)
    app = _app(board)
    notice = EXAMPLES["notices"]["start"]["banana"]
    async with app.run_test(size=(140, 40), notifications=True) as pilot:
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-start", "banana")
        before = board.path.read_bytes()
        await pilot.press("alt+s")
        await pilot.pause()
        assert type(app.screen).__name__ == "ProjectModal", "a refused save dismissed the dialog"
        notes = [n for n in app._notifications if str(n.message) == notice]
        assert notes, [str(n.message) for n in app._notifications]
        assert notes[-1].markup is False, "the refusal notice was sent as markup"
        assert board.path.read_bytes() == before, "a refused save wrote the board file"
        _assert_echo(app, _line("start", "banana"))


# =========================================================================== #
# LLR-5546.3 — the save stores the date the fields resolve to
# =========================================================================== #
async def test_TC_5878_the_save_stores_the_resolved_date(frozen, tmp_path):
    """LLR-5546.3 (2/2) — a regression pin: project dialog, `fri` in start and `+3d` in
    due, `alt+s` → the project's `start_date` is 2026-12-18 and its `due_date`
    2026-12-14; task dialog, `fri` in start, `alt+s` → the task's `start_date` is
    2026-12-18 (the ISO values from the oracle's `echo.*.iso`)."""
    board = _board(tmp_path)
    app = _app(board)
    start_iso = _ex("echo", "fri", "board", "iso")
    due_iso = _ex("echo", "+3d", "board", "iso")
    async with app.run_test(size=(140, 40)) as pilot:
        await _open_project(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        await _fill(pilot, app, "f-due", "+3d")
        await pilot.press("alt+s")
        await pilot.pause()
        assert type(app.screen).__name__ != "ProjectModal", "a valid save did not dismiss"
        project = app.board.projects[-1]
        assert project.start_date == start_iso, project.start_date
        assert project.due_date == due_iso, project.due_date
        before = {t.id for t in app.board.tasks}
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "fri")
        await pilot.press("alt+s")
        await pilot.pause()
        assert type(app.screen).__name__ != "TaskModal", "a valid save did not dismiss"
        new = [t for t in app.board.tasks if t.id not in before]
        assert len(new) == 1, new
        assert new[0].start_date == start_iso, new[0].start_date
