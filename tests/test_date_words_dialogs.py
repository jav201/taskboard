"""Dialog-level tests for incB2 — date words with refusal — through Textual's pilot.

The dialog arms that `tests/test_date_words.py` cannot cover: TC-5241's board-file bytes,
TC-5242's notice sent with `markup=False`, TC-5246's focus, TC-5247's both-refused order, and
the three black-box ATs (AT-5111..5113) driven with the shipped keys (`a` new task, `P` then `e`
edit project, `alt+s` save).

On base the dialog behaviour EXISTS (a junk due is stored as typed), so TC-5241 and AT-5113 run
RED here; on the green tree the same tests pass. Expected dates come from
`incB2/examples/examples.json`; the `date` seen by the dialogs is patched to the requirements'
fixed TODAY 2026-12-09, and boards live under `tmp_path` only (the suite-wide `Path.home` seam in
`conftest.py` plus these tmp boards keep the operator's home and boards untouched).
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from textual.widgets import Button, Input, OptionList

from taskboard import app as app_module, models, modals, views
from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.modals import ProjectModal, TaskModal
from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-10-batch-01" / "incB2"
                  / "examples" / "examples.json")

_TODAY = "2026-12-09"          # the requirements' fixed TODAY, a key of examples.json
_NOTICE_FORMS = "fri, +3d, +2w, jan 11, eom or YYYY-MM-DD"

TODAY = date.fromisoformat(_TODAY)


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


def _exp(today_key: str, text: str) -> str:
    """The committed expected ISO date, loaded from examples.json — never retyped."""
    return _examples()[today_key][text]


def _notice(field: str, text: str | None = None) -> str:
    """The pinned refusal notice: full when `text` is given, short otherwise."""
    body = f' "{text}"' if text is not None else ""
    return f"Not a date: {field}{body} — use {_NOTICE_FORMS}"


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture
def today(monkeypatch):
    """Pin the date the dialogs read (`date.today()` in `modals`) to 2026-12-09."""
    for mod in (app_module, models, views, modals):
        monkeypatch.setattr(mod, "date", _Today)


def _board(tmp_path: Path) -> Board:
    p = Project("Plat", "sky")
    t = Task("A task", p.id, "Doing")
    b = Board([p], [t], tmp_path / "board.json", {RENUMBER_NOTICE_KEY: True})
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


async def _open_task(pilot, app) -> None:
    await pilot.pause()
    await pilot.press("a")
    await pilot.pause()
    await pilot.press("tab")
    await pilot.pause()
    assert isinstance(app.screen, TaskModal), "`a`, `⇥` did not open the task dialog"


async def _type(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


async def _fill(pilot, app, field_id: str, text: str) -> None:
    inp = app.screen.query_one(f"#{field_id}", Input)
    inp.focus()
    await pilot.pause()
    await _type(pilot, text)


def _refusal_notes(app) -> list:
    return [n for n in app._notifications if str(n.message).startswith("Not a date:")]


# --------------------------------------------------------------------------- #
# TC-5241 — the refused dialog keeps the board file byte-identical
# --------------------------------------------------------------------------- #
async def test_TC_5241_a_refused_due_keeps_the_dialog_and_the_board_file(today, tmp_path):
    """LLR-5112.1 (dialog arm): a junk due saves nothing — the dialog stays and the board
    file is byte-identical. RED on base: the junk text reaches disk."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _open_task(pilot, app)
        await _type(pilot, "x")                  # a title, so base's save would store a task
        await _fill(pilot, app, "f-due", "junk")
        before = board.path.read_bytes()
        await pilot.press("alt+s")
        await pilot.pause()
        assert isinstance(app.screen, TaskModal), "a junk due must not dismiss the dialog"
        assert board.path.read_bytes() == before, "a junk due must not change the board file"


# --------------------------------------------------------------------------- #
# TC-5242 — the notice is plain text, never markup
# --------------------------------------------------------------------------- #
async def test_TC_5242_the_refusal_notice_is_plain_text_not_markup(today, tmp_path):
    """LLR-5112.2 (dialog arm): the refusal notice is sent with `markup=False`, holding the
    typed text (`[red]x[/red]`) verbatim, as a warning."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-due", "[red]x[/red]")
        await pilot.press("alt+s")
        await pilot.pause()
        notes = _refusal_notes(app)
        assert notes, "no refusal notice was shown"
        note = notes[-1]
        assert note.message == _notice("due", "[red]x[/red]")
        assert "[red]x[/red]" in note.message   # the markup-looking text stays literal
        assert note.markup is False             # plain text, never markup
        assert note.severity == "warning"


# --------------------------------------------------------------------------- #
# TC-5246 / TC-5247 — focus after refusal
# --------------------------------------------------------------------------- #
async def test_TC_5246_refusal_moves_the_focus_to_the_field(today, tmp_path):
    """LLR-5112.6: a refused due keeps the dialog and moves the focus to `#f-due`.
    The focus is put on the title before the save, so only the refusal can bring it
    back to `#f-due` (the E4 mutant `leave-focus` survived the first version, which
    saved with the focus already on the field)."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-due", "junk")
        app.screen.query_one("#f-title", Input).focus()
        await pilot.pause()
        assert app.focused is not None and app.focused.id == "f-title"
        await pilot.press("alt+s")
        await pilot.pause()
        assert isinstance(app.screen, TaskModal)
        assert app.focused is not None and app.focused.id == "f-due", \
            f"focus should be on #f-due, not {app.focused and app.focused.id!r}"


async def test_TC_5247_both_refused_reports_and_focuses_start(today, tmp_path):
    """LLR-5112.7: with both fields refused, the notice names `start` and the focus is on
    `#f-start` (the start field is read and reported first)."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _open_task(pilot, app)
        await _fill(pilot, app, "f-start", "aa")
        await _fill(pilot, app, "f-due", "bb")
        await pilot.press("alt+s")
        await pilot.pause()
        assert isinstance(app.screen, TaskModal)
        notes = _refusal_notes(app)
        assert notes and notes[-1].message == _notice("start", "aa"), \
            f"the notice must name start \"aa\", got {[n.message for n in notes]!r}"
        assert app.focused is not None and app.focused.id == "f-start"


# --------------------------------------------------------------------------- #
# AT-5111 / AT-5112 — the dialogs read words
# --------------------------------------------------------------------------- #
async def test_AT_5111_the_task_dialog_reads_words(today, tmp_path):
    """AT-5111 (HLR-5111, LLR-5111.2, .4): `a`, a title, `fri` in start and `+2w` in due,
    `alt+s` — the saved task has start 2026-12-11 and due 2026-12-23."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30)) as pilot:
        await _open_task(pilot, app)
        await _type(pilot, "x")
        await _fill(pilot, app, "f-start", "fri")
        await _fill(pilot, app, "f-due", "+2w")
        await pilot.press("alt+s")
        await pilot.pause()
        assert not isinstance(app.screen, TaskModal), "a valid save must dismiss the dialog"
    task = next(t for t in app.board.tasks if t.title == "x")
    assert task.start_date == _exp(_TODAY, "fri")
    assert task.due_date == _exp(_TODAY, "+2w")


async def test_AT_5112_the_project_dialog_reads_words(today, tmp_path):
    """AT-5112 (HLR-5111, LLR-5111.5, .6): open the project dialog on a project (`P` → `e`),
    type `jan 11` in due and `eom` in start, save — the project stores 2027-01-11 and
    2026-12-31."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("P")
        await pilot.pause()
        app.screen.query_one("#proj-list", OptionList).highlighted = 0   # the first project
        await pilot.press("e")
        await pilot.pause()
        assert isinstance(app.screen, ProjectModal), "`P` then `e` did not open the project dialog"
        await _fill(pilot, app, "f-start", "eom")
        await _fill(pilot, app, "f-due", "jan 11")
        await pilot.press("alt+s")
        await pilot.pause()
        assert not isinstance(app.screen, ProjectModal), "a valid save must dismiss the dialog"
    project = app.board.projects[0]
    assert project.start_date == _exp(_TODAY, "eom")
    assert project.due_date == _exp(_TODAY, "jan 11")


# --------------------------------------------------------------------------- #
# AT-5113 — refusal in place
# --------------------------------------------------------------------------- #
async def test_AT_5113_refusal_in_place(today, tmp_path):
    """AT-5113 (HLR-5112, LLR-5112.1, .2, .6): `junk` in due and save — the dialog stays, the
    notice is the exact refusal text, the focus is on due, the board file is byte-identical;
    then `fri` and save stores the task. RED on base: `junk` is stored as typed."""
    board = _board(tmp_path)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _open_task(pilot, app)
        await _type(pilot, "x")
        await _fill(pilot, app, "f-due", "junk")
        before = board.path.read_bytes()
        await pilot.press("alt+s")
        await pilot.pause()
        assert isinstance(app.screen, TaskModal), "the dialog must stay on a junk due"
        notes = _refusal_notes(app)
        assert notes and notes[-1].message == _notice("due", "junk"), \
            f"exact refusal text, got {[n.message for n in notes]!r}"
        assert notes[-1].markup is False
        assert app.focused is not None and app.focused.id == "f-due"
        assert board.path.read_bytes() == before, "a refused save must not write the board"
        # then type `fri` over the junk and save: the task is stored
        due = app.screen.query_one("#f-due", Input)
        due.value = ""
        due.focus()
        await _type(pilot, "fri")
        await pilot.press("alt+s")
        await pilot.pause()
        assert not isinstance(app.screen, TaskModal), "a valid save must dismiss the dialog"
    task = next(t for t in app.board.tasks if t.title == "x")
    assert task.due_date == _exp(_TODAY, "fri")
