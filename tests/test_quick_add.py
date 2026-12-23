"""incS2 — quick add on `a` (US-5652, HLR-5661..5669, TC-6141..TC-6176).

The pure add-strip layer and the black-box acceptance tests through the pilot.
Every expected value is loaded from
`.dev-flow/2026-12-17-batch-02/incS2/examples/examples.json`; none is retyped.
The new strip symbols are reached lazily inside the test bodies (the suite
collects on the base tree and every node fails RED on its own).  Boards and home
folders live under tmp_path only; no test touches the OS clipboard.
"""
from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

import pytest
from rich.cells import cell_len
from textual import events
from textual._xterm_parser import XTermParser
from textual.screen import ModalScreen
from textual.widgets import Checkbox, Input, Select, Static, TextArea

from taskboard import dates, keymap, modals
from taskboard.app import AddedList, CaptureView, TaskboardApp
from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-17-batch-02" / "incS2"
                  / "examples" / "examples.json")
EXAMPLES = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EXAMPLES["today"])
SETTINGS = {
    "calendar": {"weekend": [5, 6], "countries": []},
    "migrations": {"links": 1, "milestones": 1},
    "seen_view_renumber_2026_07": True,
}


def ex(*keys):
    node = EXAMPLES
    for key in keys:
        node = node[key]
    return node


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


def _clear_caches():
    from taskboard import models
    for name in ("_country_calendar", "_board_holidays"):
        cache = getattr(models, name, None)
        if cache is not None and hasattr(cache, "cache_clear"):
            cache.cache_clear()


@pytest.fixture
def frozen(monkeypatch):
    for name in ("taskboard.models", "taskboard.views", "taskboard.app",
                 "taskboard.modals", "taskboard.dates", "taskboard.strip"):
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        if hasattr(mod, "date"):
            monkeypatch.setattr(mod, "date", _Today)
    _clear_caches()
    yield
    _clear_caches()


def _strip():
    return importlib.import_module("taskboard.strip")


def _attr(name):
    return getattr(_strip(), name)


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def _board(path, *, phases=None, with_tasks=True, selected_phase="Doing",
           project_extra=None) -> Board:
    projects = [Project("Portal", "sky", id="p-portal"),
                Project("Casa", "lime", id="p-casa")]
    if project_extra:
        for p in projects:
            if p.id in project_extra:
                p.extra.update(project_extra[p.id])
    tasks = []
    if with_tasks:
        tasks = [Task("Existing task", "p-portal", selected_phase, id="t-existing")]
    b = Board(projects, tasks, Path(path), settings=dict(SETTINGS), phases=phases)
    if phases:
        for t in b.tasks:
            t.phase = selected_phase if selected_phase in phases else phases[0]
    b.save()
    return b


def _board_file(path) -> Board:
    return Board.load(Path(path))


def _probe(app):
    mod = _strip()
    strips = list(app.query(mod.WhenStrip))
    assert len(strips) == 1, (
        f"expected one WhenStrip, found {len(strips)} "
        f"(screen {type(app.screen).__name__})")
    strip = strips[0]
    inp = strip.query_one("#when-input", Input)
    echo_widget = strip.query_one("#when-echo", Static)
    return strip, inp, echo_widget, mod


def _painted(app, widget) -> str:
    strips = app.screen._compositor.render_strips(app.screen.size)
    r = widget.region
    rows = [strips[y].crop(r.x, r.x + r.width).text
            for y in range(r.y, r.y + r.height)]
    return "\n".join(rows).rstrip()


def _strip_rows(app, strip) -> list[str]:
    strips = app.screen._compositor.render_strips(app.screen.size)
    r = strip.region
    return [strips[y].crop(r.x, r.x + r.width).text.rstrip()
            for y in range(r.y, r.y + r.height)]


async def _boot(pilot, app) -> None:
    await pilot.pause()
    app.clear_notifications()


async def _select(pilot, app, tid: str) -> None:
    app.selected_task_id = tid
    app.refresh_view()
    await pilot.pause()


async def _type(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


async def _paste(pilot, inp, raw: str) -> None:
    inp.post_message(events.Paste(raw))
    await pilot.pause()


async def _open_strip(pilot, app):
    await pilot.press("a")
    await pilot.pause()
    return _probe(app)


def _notes(app):
    return list(app._notifications)


def _notice(app, message: str):
    matches = [n for n in app._notifications if str(n.message) == message]
    assert matches, (
        f"no notification {message!r}; got "
        f"{[(str(n.title), str(n.message), n.markup) for n in app._notifications]!r}")
    return matches[-1]


def _status(app) -> str:
    """incS3: main-screen outcomes live on the status line (I-S3-1)."""
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r))


def _spy_outcome(app):
    calls = []
    orig = app._outcome

    def wrapper(text, *args, **kwargs):
        undo = kwargs.get("undo", args[0] if args else True)
        title = kwargs.get("title", args[1] if len(args) > 1 else None)
        calls.append({"text": text, "undo": undo, "title": title})
        return orig(text, *args, **kwargs)

    app._outcome = wrapper
    return calls


def _due_iso(value):
    return value.isoformat() if hasattr(value, "isoformat") else value


def _new_tasks(before_ids, board: Board):
    return [t for t in board.tasks if t.id not in before_ids]


def _assert_defaults(task: Task, *, phase: str, project_id):
    d = ex("task_defaults")
    assert task.project_id == project_id
    assert task.phase == phase
    assert task.priority == d["priority"]
    assert task.start_date == d["start_date"]
    assert task.notes == d["notes"]
    assert task.urls == d["urls"]
    assert task.images == d["images"]
    assert task.archived is d["archived"]
    assert task.pinned is d["pinned"]
    assert task.blocked is d["blocked"]
    assert task.milestone is d["milestone"]
    assert task.show_in_present is d["show_in_present"]


def _assert_outcome(calls, expected_text: str, *, undo: bool):
    assert calls, "the outcome seat was never called"
    assert calls[-1]["text"] == expected_text, calls[-1]
    assert calls[-1]["undo"] is undo, calls[-1]


def _assert_key_bar_snapshot(view: str, width_s: str, layer: str, snap: dict) -> None:
    from taskboard.keymap import fit_bar, key_bar_plain
    width = int(width_s)
    plain = key_bar_plain(width, view, layer)
    entries, _dropped = fit_bar(width, view, layer)
    assert any(show == "a" for show, _label in entries) is snap["a_key"], \
        (view, width_s, layer)
    assert any(show == "a" and label == "Add"
               for show, label in entries) is snap["a_add"], (view, width_s, layer)
    assert plain == snap["plain"], (view, width_s, layer)


# =========================================================================== #
# LLR-5661.1 / TC-6141 — a opens the docked add strip
# =========================================================================== #
async def test_TC_6141_LLR_5661_1_a_opens_the_docked_add_strip(frozen, tmp_path):
    """TC-6141 (LLR-5661.1): a opens one focused empty add strip above the status
    bar with its placeholder, hints and empty echo; no screen is pushed; a second
    a is typed into the focused strip."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert len(app.screen_stack) == 1
        assert not isinstance(app.screen, ModalScreen)
        assert inp.has_focus or app.focused is inp
        assert inp.value == ""
        assert inp.placeholder == ex("placeholder")
        assert _painted(app, echo_widget) == ex("empty_echo")
        status = app.query_one("#statusbar")
        viewport = app.query_one("#viewport")
        assert strip.region.y >= viewport.region.y
        assert strip.region.bottom <= status.region.y
        # a second `a` inserts into the focused strip, no second strip/screen
        await pilot.press("a")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert inp.value == "a"
        assert len(app.screen_stack) == 1


# =========================================================================== #
# LLR-5661.2 / TC-6142 — setup keeps its own a
# =========================================================================== #
async def test_TC_6142_LLR_5661_2_setup_keeps_its_own_a(frozen, tmp_path):
    """TC-6142 (LLR-5661.2): on setup proyectos row 0, roster row 0 and the own
    days off group, a opens a TextPrompt and no add strip."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    mod = _strip()
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("0")
        await pilot.pause()
        assert app.view_mode == "setup"
        for section in (1, 2):
            app._setup_state["cursor_section"] = section
            app._setup_state["cursor_row"] = 0
            await pilot.press("a")
            await pilot.pause()
            assert isinstance(app.screen, modals.TextPrompt), section
            assert not list(app.query(mod.WhenStrip)), section
            await pilot.press("escape")
            await pilot.pause()
        # calendar section: the own days off group (the add group row)
        app._setup_state["cursor_section"] = 3
        max_rows = app._setup_cursor_item()[2]
        own = next(r for r in range(max_rows)
                   if app._calendar_row(r)[0] == "group_add")
        app._setup_state["cursor_row"] = own
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, modals.TextPrompt)
        assert not list(app.query(mod.WhenStrip))


# =========================================================================== #
# LLR-5661.3 / TC-6143 — the seat law holds for a
# =========================================================================== #
async def test_TC_6143_LLR_5661_3_seat_gating_with_screens(frozen, tmp_path):
    """TC-6143 (LLR-5661.3): a mounts no strip behind a modal/home/capture/Added
    list; check_action('add_task') is False with AddedList or CaptureView on the
    stack and True on the bare main screen."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    mod = _strip()
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        assert app.check_action("add_task", ()) is True
        app.push_screen(AddedList())
        await pilot.pause()
        assert app.check_action("add_task", ()) is False
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, AddedList)
        assert not list(app.query(mod.WhenStrip))
        app.pop_screen()
        await pilot.pause()
        app.push_screen(CaptureView())
        await pilot.pause()
        assert app.check_action("add_task", ()) is False
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, CaptureView)
        assert not list(app.query(mod.WhenStrip))
        app.pop_screen()
        await pilot.pause()
        # a behind TaskModal
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        stack = len(app.screen_stack)
        count = len(app.board.tasks)
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        assert len(app.screen_stack) == stack
        assert len(app.board.tasks) == count
        assert not list(app.query(mod.WhenStrip))
        await pilot.press("escape")
        await pilot.pause()
        # a behind ConfirmModal
        app.push_screen(modals.ConfirmModal("Delete 'x'?"))
        await pilot.pause()
        stack = len(app.screen_stack)
        count = len(app.board.tasks)
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, modals.ConfirmModal)
        assert len(app.screen_stack) == stack
        assert len(app.board.tasks) == count
        assert not list(app.query(mod.WhenStrip))


# =========================================================================== #
# LLR-5661.4 / TC-6144 — the add key hint
# =========================================================================== #
async def test_TC_6144_LLR_5661_4_add_strip_key_hint(frozen, tmp_path):
    """TC-6144 (LLR-5661.4): the add strip paints its key hint at 118x30 and
    80x24, built from keymap.key_line, with the three key glyphs."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        rows = _strip_rows(app, strip)
        assert ex("key_hint") in rows, rows
        await pilot.resize_terminal(80, 24)
        await pilot.pause()
        await pilot.pause()
        rows = _strip_rows(app, strip)
        assert ex("key_hint_80") in rows, rows
        hint = ex("key_hint_80")
        assert "↵" in hint and "⇥" in hint and "esc" in hint


# =========================================================================== #
# LLR-5662.1..4 / TC-6145..6148 — reading the line
# =========================================================================== #
def test_TC_6145_LLR_5662_1_longest_trailing_date_word(frozen, tmp_path):
    """TC-6145 (LLR-5662.1): longest trailing date word (2 words then 1) through
    dates.read_date_word; two-word fallback; multi-word date phrases."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    base_title = ex("cases", "Call the printer", "title")
    for word, entry in ex("trailing_word").items():
        line = f"{base_title} {word}"
        cleaned, title, due = read(line, TODAY)
        assert cleaned == line, word
        assert title == base_title, (word, title)
        assert _due_iso(due) == entry["due"], (word, due)
    for line, entry in ex("multiword_date").items():
        cleaned, title, due = read(line, TODAY)
        assert (title, _due_iso(due)) == (entry["title"], entry["due"]), line
    for line, entry in ex("two_word_fallback").items():
        cleaned, title, due = read(line, TODAY)
        assert (title, _due_iso(due)) == (entry["title"], entry["due"]), line
    # no other spelling is a due
    line = f"{base_title} blob"
    cleaned, title, due = read(line, TODAY)
    assert title == line and due is None


def test_TC_6146_LLR_5662_2_no_date_word_keeps_whole_title(frozen, tmp_path):
    """TC-6146 (LLR-5662.2): ASAP, a trailing number and 3d are not dates/sizes."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    lines = list(ex("size_words")) + ["Call the printer ASAP"]
    for line in lines:
        entry = ex("cases", line)
        cleaned, title, due = read(line, TODAY)
        assert cleaned == entry["cleaned"]
        assert title == entry["title"] == line
        assert due is None, line


def test_TC_6147_LLR_5662_3_date_only_line_is_the_title(frozen, tmp_path):
    """TC-6147 (LLR-5662.3): a line that is only a date word/phrase is the title."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    echo_add = getattr(_strip(), "echo_add")
    for line, entry in ex("date_only").items():
        cleaned, title, due = read(line, TODAY)
        assert title == entry["title"] == line
        assert due is None
        echo = echo_add(board, None, line, TODAY)
        assert echo.ok is True
        assert echo.text == entry["echo"]
        assert echo.plan.title == entry["title"]
        assert echo.plan.due_date is None


def test_TC_6148_LLR_5662_4_not_trailing_date_stays_in_title(frozen, tmp_path):
    """TC-6148 (LLR-5662.4): a date word before the end is ignored, title whole."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    echo_add = getattr(_strip(), "echo_add")
    for line, entry in ex("not_trailing").items():
        cleaned, title, due = read(line, TODAY)
        assert title == entry["title"] == line
        assert due is None
        echo = echo_add(board, None, line, TODAY)
        assert echo.text == entry["echo"]
        assert echo.plan.due_date is None


# =========================================================================== #
# LLR-5663.1..3 / TC-6149..6151 — the echo texts
# =========================================================================== #
async def test_TC_6149_LLR_5663_1_echo_without_due(frozen, tmp_path):
    """TC-6149 (LLR-5663.1): exact echo for a title and no due; whitespace runs
    collapse to the same value; the pilot paints the same echo."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    echo_add = getattr(_strip(), "echo_add")
    for line in ("Call the printer", "Call   the  printer"):
        entry = ex("cases", line)
        echo = echo_add(board, None, line, TODAY)
        assert echo.ok is True
        assert echo.text == entry["echo"]
        assert echo.plan.title == entry["title"]
        assert echo.plan.due_date is None
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        assert _painted(app, echo_widget) == ex("cases", "Call the printer", "echo")


async def test_TC_6150_LLR_5663_2_echo_with_due(frozen, tmp_path):
    """TC-6150 (LLR-5663.2): exact echo with the resolved due label, not the raw
    word; through echo_add and the pilot."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    echo_add = getattr(_strip(), "echo_add")
    for line in ("Call the printer fri", "Call the printer tomorrow",
                 "Call the printer 2027-01-05"):
        entry = ex("cases", line)
        expected = (f"new task {entry['title']} · in {entry['project']} · "
                    f"{entry['phase']} · due {entry['due_label']}")
        assert entry["echo"] == expected
        echo = echo_add(board, None, line, TODAY)
        assert echo.ok is True
        assert echo.text == entry["echo"]
        assert echo.plan.due_date == entry["due"]
        assert echo.plan.title == entry["title"]
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        assert _painted(app, echo_widget) == ex("cases", "Call the printer fri", "echo")


async def test_TC_6151_LLR_5663_3_empty_echo(frozen, tmp_path):
    """TC-6151 (LLR-5663.3): empty, spaces and controls-only lines show the empty
    prompt with ok False and title ''; painted on open."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    echo_add = getattr(_strip(), "echo_add")
    for key, entry in ex("empty").items():
        echo = echo_add(board, None, entry["raw"], TODAY)
        assert echo.ok is False, key
        assert echo.text == entry["echo"] == ex("empty_echo")
        assert echo.plan.title == ""
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert _painted(app, echo_widget) == ex("empty_echo")


# =========================================================================== #
# LLR-5663.4 / TC-6152 — the live echo without touching the board
# =========================================================================== #
async def test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert(frozen, tmp_path):
    """TC-6152 (LLR-5663.4): typing key by key echoes the exact text without
    touching the board, selection or undo; markup is painted literally; the next
    character after an empty-Enter refusal clears it."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before_bytes = app.board.path.read_bytes()
        before_count = len(app.board.tasks)
        before_sel = app.selected_task_id
        before_undo = len(app._undo_stack)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        assert _painted(app, echo_widget) == ex("cases", "Call the printer fri", "echo")
        assert app.board.path.read_bytes() == before_bytes
        assert len(app.board.tasks) == before_count
        assert app.selected_task_id == before_sel
        assert len(app._undo_stack) == before_undo
        await pilot.press("escape")
        await pilot.pause()
        # markup-looking title is painted literally with no markup span
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, ex("markup", "line"))
        painted = _painted(app, echo_widget)
        expected = ex("markup", "case", "echo")
        assert painted == expected
        content = getattr(echo_widget, "content", None)
        plain = content.plain if hasattr(content, "plain") else str(content)
        marked_title = ex("markup", "case", "title")
        assert marked_title in plain
        if hasattr(content, "spans"):
            at = plain.index(marked_title)
            for span in content.spans:
                if span.start < at + len(marked_title) and span.end > at:
                    style = str(span.style).lower()
                    assert not any(w in style for w in ("bold", "link", "click", "action")), \
                        f"markup styled the echoed title: {style}"
        await pilot.press("escape")
        await pilot.pause()
        # an empty Enter refuses; the next typed character clears the refusal
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await pilot.press("enter")
        await pilot.pause()
        assert _painted(app, echo_widget) == ex("empty_refusal")
        await pilot.press("C")
        await pilot.pause()
        assert _painted(app, echo_widget) != ex("empty_refusal")
        await _type(pilot, "all the printer")
        assert _painted(app, echo_widget) == ex("cases", "Call the printer", "echo")
        assert app.board.path.read_bytes() == before_bytes
        assert len(app.board.tasks) == before_count
        assert len(app._undo_stack) == before_undo


# =========================================================================== #
# LLR-5663.5 / TC-6176 — echo width cut
# =========================================================================== #
async def test_TC_6176_LLR_5663_5_echo_cut_at_widths(frozen, tmp_path):
    """TC-6176 (LLR-5663.5): long-title, CJK and long-project echo lines equal
    examples.json echo_cut at 196/194/118/80 on one row with … as last cell."""
    echo_add = getattr(_strip(), "echo_add")
    for case_name in ("long_title", "cjk", "long_project"):
        case = ex("echo_cut", "cases", case_name)
        if case_name == "long_project":
            marker = " · in "
            tail = f" · {ex('cases', 'Call the printer fri', 'phase')}"
            due_tail = f" · due {ex('cases', 'Call the printer fri', 'due_label')}"
            middle = case["text"]
            name = middle.split(marker, 1)[1].split(tail + due_tail, 1)[0]
            board = Board([Project(name, "violet", id="p-long")], [],
                          tmp_path / f"{case_name}.json", settings=dict(SETTINGS))
            board.save()
            line = ex("landing", "focused", "line")
            app = _app(board)
            focused = "p-long"
        else:
            board = _board(tmp_path / f"{case_name}.json", with_tasks=False)
            prefix = "new task "
            suffix = f" · in {ex('landing', 'inbox', 'project')} · {ex('landing', 'inbox', 'phase')}"
            title = case["text"][len(prefix):-len(suffix)]
            line = title
            app = _app(board)
            focused = None
        expected_echo = echo_add(board, None, line, TODAY,
                                 focused_project_id=focused)
        assert expected_echo.text == case["text"], case_name
        async with app.run_test(size=(196, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            if focused is not None:
                app.focused_project_id = focused
                app.refresh_view()
                await pilot.pause()
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            if len(line) < 40:
                await _type(pilot, line)
            else:
                await _paste(pilot, inp, line)
            for width in ex("echo_cut", "widths"):
                await pilot.resize_terminal(width, 30)
                await pilot.pause()
                await pilot.pause()
                painted = _painted(app, echo_widget)
                assert painted == case["cuts"][str(width)], (case_name, width)
                assert cell_len(painted) <= width, (case_name, width)
                assert cell_len(painted) == case["cut_widths"][str(width)], (case_name, width)
                assert painted.endswith("…"), (case_name, width)


# =========================================================================== #
# LLR-5664.1..4 / TC-6153..6156 — Enter creates the task
# =========================================================================== #
async def test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped(frozen, tmp_path):
    """TC-6153 (LLR-5664.1): Enter creates one task with the parsed title/due and
    a created stamp through Board.add_task, persisted; a second line with no due
    stores due None."""
    board = _board(tmp_path / "board.json", phases=["Idea", "Doing", "Done"])
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        for line in ("Call the printer fri", "Call the printer"):
            entry = ex("cases", line)
            before = {t.id for t in app.board.tasks}
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, line)
            await pilot.press("enter")
            await pilot.pause()
            added = _new_tasks(before, app.board)
            assert len(added) == 1, line
            task = added[0]
            assert task.title == entry["title"]
            assert task.due_date == entry["due"]
            assert task.created is not None
            assert len(task.created) == 19 and task.created[10] == "T" and task.created[4] == "-"
            fresh = _board_file(app.board.path).task_by_id(task.id)
            assert fresh is not None, line
            assert fresh.title == entry["title"]
            assert fresh.due_date == entry["due"]
            assert fresh.created == task.created


async def test_TC_6154_LLR_5664_2_landing_project_phase_defaults(frozen, tmp_path):
    """TC-6154 (LLR-5664.2): selected task's project with F off, focused project
    with F on, Inbox with no selection; board's first phase and the shipped
    new-task defaults."""
    line = ex("landing", "selected", "line")
    # arm 1: selected task in Portal, F off, default board
    board = _board(tmp_path / "selected.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        await pilot.press("enter")
        await pilot.pause()
        task = _new_tasks(before, app.board)[0]
        _assert_defaults(task, phase=board.phases[0],
                         project_id=ex("landing", "selected", "project_id"))
        assert board.phases[0] == ex("landing", "selected", "phase")
    # arm 2: F on focused Casa
    board = _board(tmp_path / "focused.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.focused_project_id = ex("landing", "focused", "project_id")
        await _select(pilot, app, "t-existing")
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        await pilot.press("enter")
        await pilot.pause()
        task = _new_tasks(before, app.board)[0]
        _assert_defaults(task, phase=board.phases[0],
                         project_id=ex("landing", "focused", "project_id"))
        assert board.phases[0] == ex("landing", "focused", "phase")
    # arm 3: no selection, F off, Inbox; default board and custom-phase board
    board = _board(tmp_path / "inbox.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        assert app.selected_task_id is None
        before = set()
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        await pilot.press("enter")
        await pilot.pause()
        task = _new_tasks(before, app.board)[0]
        _assert_defaults(task, phase=ex("task_defaults", "phase"),
                         project_id=ex("landing", "inbox", "project_id"))
    phases = ["Idea", "Doing", "Done"]
    board = _board(tmp_path / "inbox-idea.json", phases=phases, with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = set()
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        await pilot.press("enter")
        await pilot.pause()
        task = _new_tasks(before, app.board)[0]
        _assert_defaults(task, phase=phases[0],
                         project_id=ex("landing", "inbox", "project_id"))


async def test_TC_6155_LLR_5664_3_strip_closed_task_selected_saved(frozen, tmp_path):
    """TC-6155 (LLR-5664.3): Enter closes the strip, selects the created task and
    saves it; the selection holds in gantt and kanban after refresh_view."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, ex("cases", "Call the printer fri", "raw"))
        await pilot.press("enter")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        task = _new_tasks(before, app.board)[0]
        assert app.selected_task_id == task.id
        fresh = _board_file(app.board.path)
        assert fresh.task_by_id(task.id) is not None
        assert len(fresh.tasks) == len(before) + 1
        for key in ("3", "4"):
            await pilot.press(key)
            await pilot.pause()
            app.refresh_view()
            await pilot.pause()
            assert app.selected_task_id == task.id
            assert app.selected_task.id == task.id


async def test_TC_6156_LLR_5664_4_outcome_text(frozen, tmp_path):
    """TC-6156 (LLR-5664.4): the exact outcome text (without the suffix) goes to
    the one _outcome(passed, undo=True) seat, markup off; the markup title shows
    literally."""
    for line in ("Call the printer", "Call the printer fri"):
        board = _board(tmp_path / f"{line.replace(' ', '_')}.json", with_tasks=False)
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            calls = _spy_outcome(app)
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, line)
            await pilot.press("enter")
            await pilot.pause()
            expected = ex("cases", line, "outcome")
            _assert_outcome(calls, expected, undo=True)
            assert _status(app) == expected + " · u undo"
    board = _board(tmp_path / "markup.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        calls = _spy_outcome(app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, ex("markup", "line"))
        await pilot.press("enter")
        await pilot.pause()
        expected = ex("markup", "case", "outcome")
        _assert_outcome(calls, expected, undo=True)
        assert _status(app) == expected + " · u undo"
        assert ex("markup", "line").split()[0:2] == ["Call", "[red]"]
        assert "[red]" in _status(app)


# =========================================================================== #
# LLR-5665.1..2 / TC-6157..6158 — empty refusal and esc
# =========================================================================== #
async def test_TC_6157_LLR_5665_1_empty_refusal_in_place(frozen, tmp_path):
    """TC-6157 (LLR-5665.1): Enter on an empty/whitespace/controls-only line
    refuses in place with examples.json empty_refusal, writes nothing, pushes no
    undo or screen; the next typed text clears it and Enter creates the task."""
    for idx, key in enumerate(("blank", "spaces", "controls_only")):
        entry = ex("empty", key)
        board = _board(tmp_path / f"empty-{idx}.json", with_tasks=False)
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            before_bytes = app.board.path.read_bytes()
            before_count = len(app.board.tasks)
            undo_before = len(app._undo_stack)
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            if entry["raw"]:
                await _paste(pilot, inp, entry["raw"])
            await pilot.press("enter")
            await pilot.pause()
            assert _painted(app, echo_widget) == ex("empty_refusal"), key
            assert len(list(app.query(mod.WhenStrip))) == 1
            assert len(app.screen_stack) == 1
            assert app.board.path.read_bytes() == before_bytes
            assert len(app.board.tasks) == before_count
            assert len(app._undo_stack) == undo_before
            await _type(pilot, ex("cases", "Call the printer", "raw"))
            assert _painted(app, echo_widget) == ex("cases", "Call the printer", "echo")
            await pilot.press("enter")
            await pilot.pause()
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert any(t.title == ex("cases", "Call the printer", "title")
                       for t in _board_file(app.board.path).tasks)


async def test_TC_6158_LLR_5665_2_esc_closes_unchanged(frozen, tmp_path):
    """TC-6158 (LLR-5665.2): esc closes the add strip unchanged — no task, no
    board write, no undo entry, same selection."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        before_bytes = app.board.path.read_bytes()
        before_tasks = [(t.id, t.title, t.due_date) for t in app.board.tasks]
        before_sel = app.selected_task_id
        undo_before = len(app._undo_stack)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, ex("cases", "Call the printer fri", "raw"))
        await pilot.press("escape")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert len(app.screen_stack) == 1
        assert app.board.path.read_bytes() == before_bytes
        assert [(t.id, t.title, t.due_date) for t in app.board.tasks] == before_tasks
        assert app.selected_task_id == before_sel
        assert len(app._undo_stack) == undo_before


# =========================================================================== #
# LLR-5666.1..5 / TC-6159..6163 — tab opens TaskModal prefilled
# =========================================================================== #
async def test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal(frozen, tmp_path):
    """TC-6159 (LLR-5666.1): tab closes the strip and opens the New task
    TaskModal with the parsed title, ISO due and landing project in six arms."""
    # the four Inbox arms
    board = _board(tmp_path / "inbox.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for key in ("Call the printer fri", "Call the printer", "fri", ""):
            entry = ex("prefill", key)
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            if key:
                await _type(pilot, key)
            await pilot.press("tab")
            await pilot.pause()
            assert isinstance(app.screen, modals.TaskModal), key
            assert len(list(app.query(mod.WhenStrip))) == 0
            assert "New task" in str(app.screen.query_one(".modal-title").content)
            assert "Edit task" not in str(app.screen.query_one(".modal-title").content)
            assert getattr(app.screen, "_edit_task", None) is None
            assert app.screen.query_one("#f-title", Input).value == entry["title"], key
            assert app.screen.query_one("#f-due", Input).value == entry["due_field"], key
            assert app.screen.query_one("#f-project", Select).value == entry["project_value"], key
            await pilot.press("escape")
            await pilot.pause()
    # selected task in Portal, F off
    board = _board(tmp_path / "selected.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert app.screen.query_one("#f-title", Input).value == \
            ex("landing", "selected", "prefill", "title")
        assert app.screen.query_one("#f-due", Input).value == \
            ex("landing", "selected", "prefill", "due_field")
        assert app.screen.query_one("#f-project", Select).value == \
            ex("landing", "selected", "prefill", "project_value")
    # F on focused Casa
    board = _board(tmp_path / "focused.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.focused_project_id = ex("landing", "focused", "project_id")
        await _select(pilot, app, "t-existing")
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert app.screen.query_one("#f-project", Select).value == \
            ex("landing", "focused", "prefill", "project_value")


async def test_LLR_2503_2_tab_modal_keeps_the_people_directory(frozen, tmp_path):
    """LLR-2503.2 (amended): the prefilled TaskModal opened from the add strip's
    `⇥` gets `self.people`, so `@` in its notes opens the mention picker."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    app = _app(board)
    app.people.add("Ana Ruiz", "ops")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, modals.TaskModal)
        notes = scr.query_one("#f-notes", TextArea)
        notes.focus()
        notes.move_cursor(notes.document.end)
        await pilot.pause()
        for key in ("at", "a", "n"):
            await pilot.press(key)
        await pilot.pause(0.2)
        drop = scr.query_one("#mdrop", modals.MentionDrop)
        assert drop.display
        listing = str(drop.query_one("#md-list", Static).render())
        assert "Ana Ruiz" in listing


async def test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line(frozen, tmp_path):
    """TC-6160 (LLR-5666.2): every other field is the shipped new-task default,
    the id set matches the shipped modal, the key line is unchanged at both
    sizes, and the Team Default label follows the prefilled landing project."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, modals.TaskModal)
        assert scr.query_one("#f-project", Select).value == \
            ex("prefill", "Call the printer fri", "project_value")
        assert scr.query_one("#f-phase", Select).value == ex("task_defaults", "phase")
        assert scr.query_one("#f-priority", Select).value == ex("task_defaults", "priority")
        assert scr.query_one("#f-start", Input).value == ""
        assert scr.query_one("#f-present", Checkbox).value is True
        for flag in ("blocked", "archived", "pinned", "milestone"):
            assert scr.query_one(f"#f-{flag}", Checkbox).value is False, flag
        assert scr.query_one("#f-notes", TextArea).text == ""
        assert scr.query_one("#f-urls", TextArea).text == ""
        assert scr.query_one("#f-images", TextArea).text == ""
        prefilled_ids = {w.id for w in scr.query("*") if getattr(w, "id", None)}
        assert len(prefilled_ids) >= 18
        keys = list(modals.TASK_KEYS)
        if not scr.query("#f-mark"):
            keys = [k for k in keys if k[0] != "alt+m"]
        expected_line = keymap.key_line(keys, 118 - 2).plain
        assert _painted(app, scr.query_one("#task-keys", Static)) == expected_line
        # shipped modal id set / key line compared directly
        await pilot.press("escape")
        await pilot.pause()
        app.push_screen(modals.TaskModal(app.board, people=app.people,
                                         marks=app.marks))
        await pilot.pause()
        plain = app.screen
        plain_ids = {w.id for w in plain.query("*") if getattr(w, "id", None)}
        assert plain_ids == prefilled_ids
        assert _painted(app, plain.query_one("#task-keys", Static)) == expected_line
        await pilot.press("escape")
        await pilot.pause()
        # 80x24 key line
        await pilot.resize_terminal(80, 24)
        await pilot.pause()
        await pilot.pause()
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        keys80 = list(modals.TASK_KEYS)
        if not scr.query("#f-mark"):
            keys80 = [k for k in keys80 if k[0] != "alt+m"]
        assert _painted(app, scr.query_one("#task-keys", Static)) == \
            keymap.key_line(keys80, 80 - 2).plain
    # focused Casa arm (F on)
    board = _board(tmp_path / "focused.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.focused_project_id = ex("landing", "focused", "project_id")
        await _select(pilot, app, "t-existing")
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        assert app.screen.query_one("#f-project", Select).value == \
            ex("landing", "focused", "prefill", "project_value")
    # the Team Default label follows the prefilled landing project (E3-S2-17)
    board = _board(tmp_path / "country.json", project_extra={"p-casa": {"country": "IN"}})
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        app.focused_project_id = ex("landing", "focused", "project_id")
        await _select(pilot, app, "t-existing")
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        team = app.screen.query_one("#f-team", Select)
        assert str(team._options[0][0]) == f"Default ({dates.COUNTRY_NAMES['IN']})"


async def test_TC_6161_LLR_5666_3_modal_save_creates_without_undo(frozen, tmp_path):
    """TC-6161 (LLR-5666.3): alt+s on the prefilled form creates the task through
    the shipped modal add, selects/persists it and pushes no undo entry; u says
    nothing to undo and the task stays (selected and Inbox arms)."""
    arms = [("selected", _board(tmp_path / "selected.json"), True,
             ex("landing", "selected")),
            ("inbox", _board(tmp_path / "inbox.json", with_tasks=False), False,
             ex("landing", "inbox"))]
    for name, board, selected_arm, landing in arms:
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            if selected_arm:
                await _select(pilot, app, "t-existing")
            before_ids = {t.id for t in app.board.tasks}
            undo_before = len(app._undo_stack)
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, "Call the printer fri")
            await pilot.press("tab")
            await pilot.pause()
            assert isinstance(app.screen, modals.TaskModal)
            await pilot.press("alt+s")
            await pilot.pause()
            assert not isinstance(app.screen, modals.TaskModal), name
            added = _new_tasks(before_ids, app.board)
            assert len(added) == 1, name
            task = added[0]
            assert task.title == ex("prefill", "Call the printer fri", "title")
            assert task.due_date == ex("prefill", "Call the printer fri", "due_field")
            assert task.project_id == landing["project_id"], name
            assert task.phase == board.phases[0]
            assert app.selected_task_id == task.id
            fresh = _board_file(app.board.path)
            assert fresh.task_by_id(task.id) is not None
            assert len(app._undo_stack) == undo_before
            app.clear_notifications()
            await pilot.press("u")
            await pilot.pause()
            _notice(app, "Nothing to undo.")
            assert app.board.task_by_id(task.id) is not None
            assert fresh.task_by_id(task.id) is not None
            assert _board_file(app.board.path).task_by_id(task.id) is not None


async def test_TC_6162_LLR_5666_4_modal_esc_cancels_cleanly(frozen, tmp_path):
    """TC-6162 (LLR-5666.4): esc in the prefilled modal cancels with no task, no
    write, the strip closed and screen stack depth 1."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        before_bytes = app.board.path.read_bytes()
        before_count = len(app.board.tasks)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, modals.TaskModal)
        assert not list(app.query(mod.WhenStrip))
        assert len(app.screen_stack) == 1
        assert len(app.board.tasks) == before_count
        assert app.board.path.read_bytes() == before_bytes


async def test_TC_6163_LLR_5666_5_hostile_prefill_is_cleaned(frozen, tmp_path):
    """TC-6163 (LLR-5666.5): control, CRLF and 10,000-char pastes prefill the
    same cleaned/capped title, due and landing project Enter would create."""
    # control paste
    control = ex("hostile", "control")
    board = _board(tmp_path / "control.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, control["raw"])
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, modals.TaskModal)
        assert scr.query_one("#f-title", Input).value == control["title"]
        assert scr.query_one("#f-due", Input).value == control["prefill_due"]
        assert scr.query_one("#f-project", Select).value == \
            ex("prefill", control["cleaned"], "project_value")
        assert not list(app.query(mod.WhenStrip))
    # CRLF paste
    crlf = ex("hostile", "crlf")
    board = _board(tmp_path / "crlf.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, crlf["raw"])
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, modals.TaskModal)
        entry = ex("prefill", crlf["cleaned"])
        assert scr.query_one("#f-title", Input).value == entry["title"]
        assert scr.query_one("#f-due", Input).value == entry["due_field"]
        assert scr.query_one("#f-project", Select).value == entry["project_value"]
        assert "\r" not in entry["title"] and "\n" not in entry["title"]
    # 10,000-char paste
    paste = ex("size", "paste_10000")
    head = paste["title_head"][0]
    raw = head * paste["raw_len"]
    board = _board(tmp_path / "paste.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, raw)
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, modals.TaskModal)
        assert len(scr.query_one("#f-title", Input).value) == paste["title_len"]
        assert scr.query_one("#f-due", Input).value == ""


# =========================================================================== #
# LLR-5667.1..3 / TC-6164..6166 — undo
# =========================================================================== #
async def test_TC_6164_LLR_5667_1_one_undo_entry_per_commit(frozen, tmp_path):
    """TC-6164 (LLR-5667.1): two commits grow the undo stack by exactly two, one
    entry per commit."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        undo_before = len(app._undo_stack)
        for i, line in enumerate(("Call the printer", "Call the bank"), start=1):
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, line)
            await pilot.press("enter")
            await pilot.pause()
            assert len(app._undo_stack) == undo_before + i, line
        assert len(app._undo_stack) == undo_before + 2


async def test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale(frozen, tmp_path):
    """TC-6165 (LLR-5667.2): u removes the last created task with the exact Undone
    text via _outcome(..., undo=False, title='Undo'), clears its selection, walks
    down the stack, then says Nothing to undo; a stale created entry is skipped
    with no write and no notice."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        ids = {}
        for line in ("Call the printer", "Call the bank"):
            before = {t.id for t in app.board.tasks}
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, line)
            await pilot.press("enter")
            await pilot.pause()
            added = _new_tasks(before, app.board)
            assert len(added) == 1
            ids[line] = added[0].id
            assert app.selected_task_id == added[0].id
        calls = _spy_outcome(app)
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id(ids["Call the bank"]) is None
        assert app.board.task_by_id(ids["Call the printer"]) is not None
        fresh = _board_file(app.board.path)
        assert fresh.task_by_id(ids["Call the bank"]) is None
        assert fresh.task_by_id(ids["Call the printer"]) is not None
        expected = "Undone — Call the bank left the board."
        _assert_outcome(calls, expected, undo=False)
        assert calls[-1]["title"] == "Undo"
        assert _status(app) == expected
        assert app.selected_task_id != ids["Call the bank"]
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id(ids["Call the printer"]) is None
        assert _board_file(app.board.path).task_by_id(ids["Call the printer"]) is None
        assert calls[-1]["text"] == "Undone — Call the printer left the board."
        assert calls[-1]["undo"] is False
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")
    # stale created entry: task removed from the board before u
    board = _board(tmp_path / "stale.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        await pilot.press("enter")
        await pilot.pause()
        created = _new_tasks(before, app.board)[0]
        # the task leaves the board before undo
        app.board.tasks = [t for t in app.board.tasks if t.id != created.id]
        app.board.save()
        app.selected_task_id = None
        app.refresh_view()
        await pilot.pause()
        stale_bytes = app.board.path.read_bytes()
        app.clear_notifications()
        calls = _spy_outcome(app)
        await pilot.press("u")
        await pilot.pause()
        assert app.board.path.read_bytes() == stale_bytes
        assert not [c for c in calls if "Undone" in str(c["text"])]
        assert not [n for n in app._notifications
                    if str(n.message).startswith("Undone")]
        assert len(app._undo_stack) == 0
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")


async def test_TC_6166_LLR_5667_3_modal_save_stays_outside_undo(frozen, tmp_path):
    """TC_6166 (LLR-5667.3): a, title, tab, alt+s adds the task with the undo
    stack unchanged; u says Nothing to undo and the task stays."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        undo_before = len(app._undo_stack)
        before_ids = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        await pilot.press("tab")
        await pilot.pause()
        await pilot.press("alt+s")
        await pilot.pause()
        added = _new_tasks(before_ids, app.board)
        assert len(added) == 1
        task = added[0]
        assert len(app._undo_stack) == undo_before
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")
        assert app.board.task_by_id(task.id) is not None
        assert _board_file(app.board.path).task_by_id(task.id) is not None


# =========================================================================== #
# LLR-5668.1..5 / TC-6167..6171 — hostile typed and pasted input
# =========================================================================== #
async def test_TC_6167_LLR_5668_1_controls_removed(frozen, tmp_path):
    """TC-6167 (LLR-5668.1): BEL and ESC are removed before reading, echoing and
    committing; the saved title has no control character."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    echo_add = getattr(_strip(), "echo_add")
    for key in ("control", "control_esc"):
        entry = ex("hostile", key)
        cleaned, title, due = read(entry["raw"], TODAY)
        assert cleaned == entry["cleaned"], key
        assert title == entry["title"], key
        assert _due_iso(due) == entry["due"], key
        echo = echo_add(board, None, entry["raw"], TODAY)
        assert echo.ok is True and echo.text == entry["echo"], key
        assert echo.plan.title == entry["title"] and echo.plan.due_date == entry["due"]
        app = _app(_board(tmp_path / f"{key}.json", with_tasks=False))
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            calls = _spy_outcome(app)
            before = {t.id for t in app.board.tasks}
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _paste(pilot, inp, entry["raw"])
            assert _painted(app, echo_widget) == entry["echo"], key
            await pilot.press("enter")
            await pilot.pause()
            _assert_outcome(calls, entry["outcome"], undo=True)
            added = _new_tasks(before, app.board)
            assert len(added) == 1, key
            saved = _board_file(app.board.path).task_by_id(added[0].id)
            assert saved.title == entry["title"], key
            assert not any(ord(ch) < 0x20 for ch in saved.title), key


async def test_TC_6168_LLR_5668_2_line_breaks_read_as_space(frozen, tmp_path):
    """TC-6168 (LLR-5668.2): pasted CRLF/LF/leading break/tab clean by the one
    rule; the same CRLF paste through ctrl+v (patched clipboard) caps/stores the
    cleaned title."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    clean_line = _attr("clean_line")
    echo_add = getattr(_strip(), "echo_add")
    for key in ("crlf", "lf", "leading_break", "tab"):
        entry = ex("hostile", key)
        assert clean_line(entry["raw"]) == entry["cleaned"], key
        cleaned, title, due = read(entry["raw"], TODAY)
        assert (title, _due_iso(due)) == (entry["title"], entry["due"]), key
        echo = echo_add(board, None, entry["raw"], TODAY)
        assert echo.text == entry["echo"], key
    crlf = ex("hostile", "crlf")
    # Paste path
    app = _app(_board(tmp_path / "paste.json", with_tasks=False))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, crlf["raw"])
        assert inp.value == crlf["cleaned"]
        assert _painted(app, echo_widget) == crlf["echo"]
        await pilot.press("enter")
        await pilot.pause()
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        assert _board_file(app.board.path).task_by_id(added[0].id).title == crlf["title"]
    # ctrl+v path with a monkeypatched app.clipboard (never the OS clipboard)
    app = _app(_board(tmp_path / "ctr_v.json", with_tasks=False))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        orig = type(app).clipboard
        type(app).clipboard = property(lambda self: crlf["raw"])
        try:
            await pilot.press("ctrl+v")
            await pilot.pause()
            assert inp.value == crlf["cleaned"]
            await pilot.press("enter")
            await pilot.pause()
        finally:
            type(app).clipboard = orig
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        assert _board_file(app.board.path).task_by_id(added[0].id).title == crlf["title"]


async def test_TC_6169_LLR_5668_3_cap_at_strip_max_chars(frozen, tmp_path):
    """TC-6169 (LLR-5668.3): the cleaned line is cut to STRIP_MAX_CHARS (200)
    and read, echoed, pasted and committed from the cut."""
    assert _attr("STRIP_MAX_CHARS") == ex("strip_max_chars")
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    clean_line = _attr("clean_line")
    echo_add = getattr(_strip(), "echo_add")
    word = ex("placeholder").split()[-1]
    keep = ex("size", "keep_199")
    raw = keep["title_head"][0] * keep["title_len"] + " " + word
    assert len(raw) == keep["raw_len"]
    cleaned, title, due = read(raw, TODAY)
    assert len(cleaned) == keep["cleaned_len"]
    assert len(title) == keep["title_len"]
    assert _due_iso(due) == keep["due"]
    echo = echo_add(board, None, raw, TODAY)
    assert echo.ok is keep["echo_ok"]
    assert len(echo.text) == keep["echo_len"]
    assert (" · due " in echo.text) is keep["echo_has_due"]
    cut = ex("size", "cut_204")
    raw = cut["title_head"][0] * ex("strip_max_chars") + " " + word
    assert len(raw) == cut["raw_len"]
    assert len(clean_line(raw)) == cut["cleaned_len"] == ex("strip_max_chars")
    cleaned, title, due = read(raw, TODAY)
    assert len(cleaned) == cut["cleaned_len"]
    assert len(title) == cut["title_len"]
    assert due is None
    assert echo_add(board, None, raw, TODAY).text == echo_add(board, None, raw[:ex("strip_max_chars")], TODAY).text
    paste = ex("size", "paste_10000")
    raw = paste["title_head"][0] * paste["raw_len"]
    assert len(clean_line(raw)) == paste["cleaned_len"] == ex("strip_max_chars")
    cleaned, title, due = read(raw, TODAY)
    assert len(title) == paste["title_len"] and due is None
    echo = echo_add(board, None, raw, TODAY)
    assert len(echo.text) == paste["echo_len"]
    assert (" · due " in echo.text) is paste["echo_has_due"]
    # through the strip: a 10,000-char paste is capped in the input and commit
    app = _app(_board(tmp_path / "paste.json", with_tasks=False))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, raw)
        assert len(inp.value) == paste["cleaned_len"]
        assert cell_len(_painted(app, echo_widget)) <= 118
        await pilot.press("enter")
        await pilot.pause()
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        saved = _board_file(app.board.path).task_by_id(added[0].id)
        assert len(saved.title) == paste["title_len"]
        assert saved.due_date is None


async def test_TC_6170_LLR_5668_4_out_of_range_trailing_word(frozen, tmp_path):
    """TC-6170 (LLR-5668.4): +9999d and 2049-01-01 are out of the reader's bound:
    no due, whole line title, ok True, no refusal, prefilled due empty, committed
    with no due."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    echo_add = getattr(_strip(), "echo_add")
    for line, entry in ex("out_of_range").items():
        token = line.split()[-1]
        with pytest.raises(dates.DateWordError):
            dates.read_date_word(token, TODAY)
        cleaned, title, due = read(line, TODAY)
        assert (cleaned, title) == (entry["cleaned"], entry["title"])
        assert due is None
        echo = echo_add(board, None, line, TODAY)
        assert echo.ok is True and echo.text == entry["echo"]
        assert echo.plan.due_date is None
    line = "Call the printer +9999d"
    entry = ex("out_of_range", line)
    app = _app(_board(tmp_path / "app.json", with_tasks=False))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        # ⇥ prefill due field is empty
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        assert app.screen.query_one("#f-title", Input).value == entry["title"]
        assert app.screen.query_one("#f-due", Input).value == entry["prefill_due"] == ""
        await pilot.press("escape")
        await pilot.pause()
        # Enter commits with no due and that title, no refusal
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        assert _painted(app, echo_widget) == entry["echo"]
        await pilot.press("enter")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        assert added[0].title == entry["title"]
        assert added[0].due_date is None
        assert not [n for n in app._notifications
                    if str(n.message) == ex("empty_refusal")]


async def test_TC_6171_LLR_5668_5_unicode_kept_literally(frozen, tmp_path):
    """TC-6171 (LLR-5668.5): accented and emoji lines keep their characters in
    the line, title, echo and saved title."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    read = _attr("read_add_line")
    echo_add = getattr(_strip(), "echo_add")
    for line, entry in ex("unicode").items():
        cleaned, title, due = read(line, TODAY)
        assert cleaned == entry["cleaned"] and title == entry["title"] and due is None
        echo = echo_add(board, None, line, TODAY)
        assert echo.text == entry["echo"]
    app = _app(_board(tmp_path / "app.json", with_tasks=False))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for line, entry in ex("unicode").items():
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            if any(ord(ch) > 0xFFFF for ch in line):
                await _paste(pilot, inp, line)
            else:
                await _type(pilot, line)
            assert inp.value == entry["cleaned"], line
            assert _painted(app, echo_widget) == entry["echo"], line
            await pilot.press("escape")
            await pilot.pause()
        before = {t.id for t in app.board.tasks}
        line = "Llamar a Lucía"
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        await pilot.press("enter")
        await pilot.pause()
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        assert _board_file(app.board.path).task_by_id(added[0].id).title == \
            ex("unicode", line, "title") == line


# =========================================================================== #
# LLR-5669.1..4 / TC-6172..6175 — key reach and routing
# =========================================================================== #
async def test_TC_6172_LLR_5669_1_printable_keys_and_seat_release(frozen, tmp_path):
    """TC-6172 (LLR-5669.1): while the add strip is open, add_task/cursor/hmove
    are released, down/j/h change nothing, printable keys including a insert into
    the one strip's line."""
    board = _board(tmp_path / "board.json")
    board.tasks[0].project_id = None          # Inbox: the echo matches cases["aba"]
    board.save()
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        await pilot.press("4")
        await pilot.pause()
        before_bytes = app.board.path.read_bytes()
        before_dates = [(t.id, t.start_date, t.due_date) for t in app.board.tasks]
        before_sel = app.selected_task_id
        before_view = (app.view_mode, getattr(app, "kanban_presentation", None),
                       getattr(app, "focused_project_id", None), app.search_query)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert app.check_action("add_task", ()) is False
        assert app.check_action("cursor", (1,)) is False
        assert app.check_action("hmove", (-1,)) is False
        for key in ("down", "j", "h"):
            await pilot.press(key)
            await pilot.pause()
        assert app.selected_task_id == before_sel
        assert [(t.id, t.start_date, t.due_date) for t in app.board.tasks] == before_dates
        assert (app.view_mode, getattr(app, "kanban_presentation", None),
                getattr(app, "focused_project_id", None), app.search_query) == before_view
        assert app.board.path.read_bytes() == before_bytes
        inp.value = ""
        await pilot.pause()
        for key in ("a", "b", "a"):
            await pilot.press(key)
            await pilot.pause()
        assert inp.value == "aba"
        assert _painted(app, echo_widget) == ex("cases", "aba", "echo")
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert len(app.screen_stack) == 1
        assert app.board.path.read_bytes() == before_bytes


async def test_TC_6173_LLR_5669_2_tab_does_not_toggle_layout(frozen, tmp_path):
    """TC-6173 (LLR-5669.2): tab on the add strip opens TaskModal without running
    the priority tab layout toggle; grouped survives."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("4")
        await pilot.pause()
        assert app.kanban_presentation == "grouped"
        view_mode = app.view_mode
        focused = app.focused_project_id
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert app.check_action("toggle_presentation", ()) is False
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        assert app.kanban_presentation == "grouped"
        await pilot.press("escape")
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.kanban_presentation == "grouped"
        assert app.view_mode == view_mode
        assert app.focused_project_id == focused


async def test_TC_6174_LLR_5669_3_esc_keeps_search_and_focus(frozen, tmp_path):
    """TC-6174 (LLR-5669.3): esc on the add strip closes it without running
    focus_exit; the live filter and project focus stay."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await pilot.press("4")
        await pilot.pause()
        await pilot.press("F")
        await pilot.pause()
        await pilot.press("/")
        await pilot.pause()
        await _type(pilot, "Existing")
        await pilot.press("enter")
        await pilot.pause()
        assert app.search_query is not None
        assert app.focused_project_id is not None
        query, focused = app.search_query, app.focused_project_id
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert app.check_action("focus_exit", ()) is False
        await pilot.press("escape")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert app.search_query == query
        assert app.focused_project_id == focused


async def test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged(frozen, tmp_path):
    """TC-6175 (LLR-5669.4): KEYMAP keeps the one a row and adds no strip row;
    the post-incS1 key bar snapshots equal examples.json key_bar."""
    from taskboard.keymap import KEYMAP, fit_bar, key_bar_plain
    a_rows = [k for k in KEYMAP if k.show == "a"]
    assert len(a_rows) == 1
    row = a_rows[0]
    assert (row.keys, row.show, row.action, row.label, row.primary, row.views) == \
        ("a", "a", "add_task", "Add", True, None)
    assert any(k.action == "toggle_presentation" and k.keys == "tab" for k in KEYMAP)
    assert any(k.action == "focus_exit" and k.keys == "escape" for k in KEYMAP)
    assert any(k.action == "details" and k.keys == "enter" for k in KEYMAP)
    # merged batch 5/6 seat: base 64 + 6 new keys; incG2 (batch 2026-12-17-batch-03)
    # adds `E` Entry (LLR-5713.1): 71; incG3 (same batch) adds `<` Stage− and `>`
    # Stage+ (LLR-5729.2, R-E4-3): 73, computed from the merged KEYMAP; re-baselined
    # (R-E4-B8-8, batch 2026-12-18-batch-01 incP0 LLR-5808.4): `y` Notices adds one: 74;
    # re-baselined (R-E4-B8-22, incP3 LLR-5851.2): `Q` New project adds one (`p` stays one
    # row, now the Plan, incP2 LLR-5840.6): 75; re-baselined (incR0a, E3-R0-11, LLR-5905.1):
    # the `^p Palette` seat row adds one: 76; re-baselined (R-E1-B9-8 / R-E1-R3-6,
    # 00-e1-rulings.md, batch 2026-12-18-batch-02 incR3a, LLR-5972.1): the `r Postmortem`
    # seat row adds one: 77; re-baselined (batch 2026-12-22-batch-01 inc11B, LLR-6110.1):
    # the `D Project info` seat row adds one: 78
    assert len(KEYMAP) == 78
    assert not [k for k in KEYMAP if "ctrl+i" in k.keys or "ctrl+m" in k.keys
                or "ctrl+[" in k.keys or "left_square_brace" in k.keys]
    for view, by_width in ex("key_bar", "views").items():
        for width_s, by_layer in by_width.items():
            for layer, snap in by_layer.items():
                _assert_key_bar_snapshot(view, width_s, layer, snap)


async def test_TC_6178_LLR_5664_5_add_strip_save_failure_rolls_back(
        frozen, tmp_path, monkeypatch):
    """TC-6178 (LLR-5664.5): a failed add-strip save removes the just-appended
    task, leaves the undo stack unchanged, keeps the strip open with its text
    and warns plain."""
    from taskboard import models as models_mod
    board = _board(tmp_path / "board.json")
    app = _app(board)
    line = "Call the printer"

    def boom(*_args, **_kwargs):
        raise PermissionError(13, "Permission denied")

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before_ids = [t.id for t in app.board.tasks]
        before_bytes = app.board.path.read_bytes()
        undo_before = len(app._undo_stack)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        monkeypatch.setattr(Board, "save", boom)
        monkeypatch.setattr(Board, "save_atomic", boom)
        monkeypatch.setattr(models_mod, "write_atomic", boom)
        app.clear_notifications()
        await pilot.press("enter")
        await pilot.pause()
        assert [t.id for t in app.board.tasks] == before_ids, \
            "the failed add left the new task in memory"
        assert app.board.path.read_bytes() == before_bytes
        assert len(app._undo_stack) == undo_before, \
            "the failed add pushed its undo entry"
        strips = list(app.query(mod.WhenStrip))
        assert len(strips) == 1, "the strip closed on a failed save"
        assert inp.value == line, "the typed line was lost on a failed save"
        assert inp.has_focus or app.focused is inp, "the strip lost focus after a failed save"
        notes = [n for n in app._notifications if n.markup is False]
        assert any(n.severity == "warning"
                   and "Could not save the board" in str(n.message)
                   and "Permission denied" in str(n.message)
                   for n in notes), [(str(n.title), str(n.message), n.severity)
                                     for n in app._notifications]
        assert not [n for n in app._notifications
                    if " · u undo" in str(n.message)], \
            "a failed add was shown as an outcome"


async def test_TC_6179_LLR_5667_4_created_undo_save_failure_rolls_back(
        frozen, tmp_path, monkeypatch):
    """TC-6179 (LLR-5667.4): a failed created-task undo keeps the task and its
    position, the undo entry, selection and status line, and warns plain."""
    from taskboard import models as models_mod
    board = _board(tmp_path / "board.json")
    app = _app(board)

    def boom(*_args, **_kwargs):
        raise PermissionError(13, "Permission denied")

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        await pilot.press("enter")
        await pilot.pause()
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        created = added[0]
        before_ids = [t.id for t in app.board.tasks]
        before_bytes = app.board.path.read_bytes()
        undo_before = list(app._undo_stack)
        status_before = _status(app)
        selected_before = app.selected_task_id
        monkeypatch.setattr(Board, "save", boom)
        monkeypatch.setattr(Board, "save_atomic", boom)
        monkeypatch.setattr(models_mod, "write_atomic", boom)
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        assert [t.id for t in app.board.tasks] == before_ids, \
            "the failed undo removed the created task from memory"
        assert app.board.task_by_id(created.id) is not None
        assert app.board.path.read_bytes() == before_bytes
        assert len(app._undo_stack) == len(undo_before), \
            "the failed undo consumed its entry"
        assert app.selected_task_id == selected_before
        assert _status(app) == status_before, \
            "the failed undo changed the status line"
        notes = [n for n in app._notifications if n.markup is False]
        assert any(n.severity == "warning"
                   and "Could not save the board" in str(n.message)
                   and "Permission denied" in str(n.message)
                   for n in notes), [(str(n.title), str(n.message), n.severity)
                                     for n in app._notifications]
        assert not [n for n in app._notifications
                    if str(n.message).startswith("Undone")]


# =========================================================================== #
# AT-5661..AT-5669 — the black-box acceptance tests through keys
# =========================================================================== #
async def test_AT_5661_opening_setup_and_the_seat(frozen, tmp_path):
    """AT-5661 (HLR-5661): a opens the strip with placeholder/hint/empty echo, no
    screen; setup a opens TextPrompt; seat gating holds."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    mod = _strip()
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, _ = await _open_strip(pilot, app)
        assert inp.placeholder == ex("placeholder")
        assert _painted(app, echo_widget) == ex("empty_echo")
        assert ex("key_hint") in _strip_rows(app, strip)
        assert len(app.screen_stack) == 1
        await pilot.press("escape")
        await pilot.pause()
        await pilot.press("0")
        await pilot.pause()
        app._setup_state["cursor_section"] = 1
        app._setup_state["cursor_row"] = 0
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, modals.TextPrompt)
        assert not list(app.query(mod.WhenStrip))
        await pilot.press("escape")
        await pilot.pause()
        await pilot.press("escape")
        await pilot.pause()
        assert app.view_mode != "setup"
        count = len(app.board.tasks)
        app.push_screen(AddedList())
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, AddedList)
        assert len(app.board.tasks) == count
        assert app.check_action("add_task", ()) is False
        app.pop_screen()
        await pilot.pause()
        app.push_screen(CaptureView())
        await pilot.pause()
        assert app.check_action("add_task", ()) is False
        app.pop_screen()
        await pilot.pause()
        assert app.check_action("add_task", ()) is True


async def test_AT_5662_reading_the_line(frozen, tmp_path):
    """AT-5662 (HLR-5662): through the strip, each line's echo and parsed
    title/due match examples.json; Enter creates the parsed tasks."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    app = _app(board)
    read = _attr("read_add_line")
    entries = [
        ex("cases", "Call the printer fri"),
        ex("cases", "Call the printer 5"),
        ex("date_only", "fri"),
        ex("not_trailing", "Call fri the printer"),
        ex("cases", "Call the printer +3d"),
        ex("cases", "Call the printer eom"),
        ex("multiword_date", "Llamar al proveedor jan 11"),
        ex("two_word_fallback", "Call the printer at fri"),
    ]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        for entry in entries:
            line = entry["raw"]
            cleaned, title, due = read(line, TODAY)
            assert cleaned == entry["cleaned"]
            assert (title, _due_iso(due)) == (entry["title"], entry["due"])
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, line)
            assert inp.value == entry["cleaned"]
            assert _painted(app, echo_widget) == entry["echo"], line
            await pilot.press("escape")
            await pilot.pause()
        for entry in (ex("cases", "Call the printer fri"), ex("date_only", "fri")):
            before = {t.id for t in app.board.tasks}
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, entry["raw"])
            await pilot.press("enter")
            await pilot.pause()
            added = _new_tasks(before, app.board)
            assert len(added) == 1
            assert added[0].title == entry["title"]
            assert added[0].due_date == entry["due"]


async def test_AT_5663_the_live_echo(frozen, tmp_path):
    """AT-5663 (HLR-5663): the live echo, board inertness, literal markup and
    the width cuts at 196/194/118/80 with … as last cell."""
    board = _board(tmp_path / "board.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before_bytes = app.board.path.read_bytes()
        before_count = len(app.board.tasks)
        before_sel = app.selected_task_id
        before_undo = len(app._undo_stack)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert _painted(app, echo_widget) == ex("empty_echo")
        await _type(pilot, "Call the printer fri")
        assert _painted(app, echo_widget) == ex("cases", "Call the printer fri", "echo")
        assert app.board.path.read_bytes() == before_bytes
        assert len(app.board.tasks) == before_count
        assert app.selected_task_id == before_sel
        assert len(app._undo_stack) == before_undo
        await pilot.press("escape")
        await pilot.pause()
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        assert _painted(app, echo_widget) == ex("cases", "Call the printer", "echo")
        await pilot.press("escape")
        await pilot.pause()
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, ex("markup", "line"))
        assert _painted(app, echo_widget) == ex("markup", "case", "echo")
    # width cuts (fresh boards per case)
    echo_add = getattr(_strip(), "echo_add")
    for case_name in ("long_title", "cjk", "long_project"):
        case = ex("echo_cut", "cases", case_name)
        if case_name == "long_project":
            marker = " · in "
            tail = f" · {ex('cases', 'Call the printer fri', 'phase')}"
            due_tail = f" · due {ex('cases', 'Call the printer fri', 'due_label')}"
            name = case["text"].split(marker, 1)[1].split(tail + due_tail, 1)[0]
            board = Board([Project(name, "violet", id="p-long")], [],
                          tmp_path / f"at-{case_name}.json", settings=dict(SETTINGS))
            board.save()
            line = ex("landing", "focused", "line")
            focused = "p-long"
        else:
            board = _board(tmp_path / f"at-{case_name}.json", with_tasks=False)
            suffix = f" · in {ex('landing', 'inbox', 'project')} · {ex('landing', 'inbox', 'phase')}"
            line = case["text"][len("new task "):-len(suffix)]
            focused = None
        expected_echo = echo_add(board, None, line, TODAY,
                                 focused_project_id=focused)
        assert expected_echo.text == case["text"], case_name
        app = _app(board)
        async with app.run_test(size=(196, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            if focused is not None:
                app.focused_project_id = focused
                app.refresh_view()
                await pilot.pause()
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            if len(line) < 40:
                await _type(pilot, line)
            else:
                await _paste(pilot, inp, line)
            for width in ex("echo_cut", "widths"):
                await pilot.resize_terminal(width, 30)
                await pilot.pause()
                await pilot.pause()
                painted = _painted(app, echo_widget)
                assert painted == case["cuts"][str(width)], (case_name, width)
                assert painted.endswith("…"), (case_name, width)
                assert cell_len(painted) <= width


async def test_AT_5664_enter_creates(frozen, tmp_path):
    """AT-5664 (HLR-5664): custom-phase board; Enter creates with the landing
    project, first phase, defaults, created stamp, selection, outcome and file."""
    phases = ["Idea", "Doing", "Done"]
    board = _board(tmp_path / "board.json", phases=phases)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        line = ex("cases", "Call the printer fri")
        calls = _spy_outcome(app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line["raw"])
        await pilot.press("enter")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        task = added[0]
        assert task.title == line["title"] and task.due_date == line["due"]
        _assert_defaults(task, phase=phases[0],
                         project_id=ex("landing", "selected", "project_id"))
        assert task.created is not None
        assert app.selected_task_id == task.id
        _assert_outcome(calls, ex("landing", "selected", "outcome"), undo=True)
        fresh = _board_file(app.board.path)
        assert fresh.task_by_id(task.id) is not None
    # second run: no selection, Inbox; no due, the exact cases outcome
    board = _board(tmp_path / "plain.json", phases=phases, with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        plain = ex("cases", "Call the printer")
        calls = _spy_outcome(app)
        before = set()
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, plain["raw"])
        await pilot.press("enter")
        await pilot.pause()
        added = _new_tasks(before, app.board)
        assert len(added) == 1
        assert added[0].title == plain["title"] and added[0].due_date == plain["due"]
        _assert_outcome(calls, plain["outcome"], undo=True)


async def test_AT_5665_empty_refusal_and_esc(frozen, tmp_path):
    """AT-5665 (HLR-5665): empty Enter refuses in place with no write, then a
    typed line creates; esc closes unchanged."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        before_bytes = app.board.path.read_bytes()
        before_count = len(app.board.tasks)
        before_undo = len(app._undo_stack)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await pilot.press("enter")
        await pilot.pause()
        assert _painted(app, echo_widget) == ex("empty_refusal")
        assert len(list(app.query(mod.WhenStrip))) == 1
        assert app.board.path.read_bytes() == before_bytes
        assert len(app.board.tasks) == before_count
        assert len(app._undo_stack) == before_undo
        await _type(pilot, ex("cases", "Call the printer", "raw"))
        await pilot.press("enter")
        await pilot.pause()
        assert any(t.title == ex("cases", "Call the printer", "title")
                   for t in app.board.tasks)
        mid_bytes = app.board.path.read_bytes()
        mid_tasks = len(app.board.tasks)
        mid_sel = app.selected_task_id
        mid_undo = len(app._undo_stack)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("escape")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert len(app.board.tasks) == mid_tasks
        assert app.board.path.read_bytes() == mid_bytes
        assert app.selected_task_id == mid_sel
        assert len(app._undo_stack) == mid_undo


async def test_AT_5666_tab_opens_the_prefilled_form(frozen, tmp_path):
    """AT-5666 (HLR-5666): tab prefills title/due/project with the full modal
    intact; alt+s saves through the modal add with no undo; esc cancels."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        entry = ex("prefill", "Call the printer fri")
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, modals.TaskModal)
        assert scr.query_one("#f-title", Input).value == entry["title"]
        assert scr.query_one("#f-due", Input).value == entry["due_field"]
        assert scr.query_one("#f-project", Select).value == \
            ex("landing", "selected", "prefill", "project_value")
        assert scr.query_one("#f-priority", Select).value == ex("task_defaults", "priority")
        assert scr.query_one("#f-present", Checkbox).value is True
        await pilot.press("escape")
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert not list(app.query(mod.WhenStrip))
        # alt+s creates through the modal path with no undo entry
        undo_before = len(app._undo_stack)
        before_ids = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        await pilot.press("alt+s")
        await pilot.pause()
        added = _new_tasks(before_ids, app.board)
        assert len(added) == 1
        task = added[0]
        assert task.title == entry["title"] and task.due_date == entry["due_field"]
        assert task.project_id == ex("landing", "selected", "project_id")
        assert len(app._undo_stack) == undo_before
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")
        assert app.board.task_by_id(task.id) is not None
        # empty line and fri prefill arms (fresh app without a selection)
    board2 = _board(tmp_path / "empty.json", with_tasks=False)
    app2 = _app(board2)
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app2)
        for line in ("", "fri"):
            pre = ex("prefill", line)
            strip, inp, echo_widget, mod = await _open_strip(pilot, app2)
            if line:
                await _type(pilot, line)
            await pilot.press("tab")
            await pilot.pause()
            assert app2.screen.query_one("#f-title", Input).value == pre["title"]
            assert app2.screen.query_one("#f-due", Input).value == pre["due_field"]
            assert app2.screen.query_one("#f-project", Select).value == pre["project_value"]
            await pilot.press("escape")
            await pilot.pause()


async def test_AT_5667_undo(frozen, tmp_path):
    """AT-5667 (HLR-5667): two adds undo LIFO with the exact Undone text, stale
    entries are skipped silently, and the modal add stays outside undo."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        undo_before = len(app._undo_stack)
        ids = {}
        for line in ("Call the printer", "Call the bank"):
            before = {t.id for t in app.board.tasks}
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            await _type(pilot, line)
            await pilot.press("enter")
            await pilot.pause()
            added = _new_tasks(before, app.board)
            assert len(added) == 1
            ids[line] = added[0].id
        assert len(app._undo_stack) == undo_before + 2
        calls = _spy_outcome(app)
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id(ids["Call the bank"]) is None
        assert app.board.task_by_id(ids["Call the printer"]) is not None
        expected = "Undone — Call the bank left the board."
        _assert_outcome(calls, expected, undo=False)
        assert _status(app) == expected
        await pilot.press("u")
        await pilot.pause()
        assert app.board.task_by_id(ids["Call the printer"]) is None
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")
    # stale entry
    board = _board(tmp_path / "stale.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        await pilot.press("enter")
        await pilot.pause()
        created = _new_tasks(before, app.board)[0]
        app.board.tasks = [t for t in app.board.tasks if t.id != created.id]
        app.board.save()
        app.selected_task_id = None
        app.refresh_view()
        await pilot.pause()
        stale_bytes = app.board.path.read_bytes()
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        assert app.board.path.read_bytes() == stale_bytes
        assert not [n for n in app._notifications
                    if str(n.message).startswith("Undone")]
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")
    # modal path
    board = _board(tmp_path / "modal.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        undo_before = len(app._undo_stack)
        before_ids = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer")
        await pilot.press("tab")
        await pilot.pause()
        await pilot.press("alt+s")
        await pilot.pause()
        added = _new_tasks(before_ids, app.board)
        assert len(added) == 1
        assert len(app._undo_stack) == undo_before
        app.clear_notifications()
        await pilot.press("u")
        await pilot.pause()
        _notice(app, "Nothing to undo.")
        assert app.board.task_by_id(added[0].id) is not None


async def test_AT_5668_hostile_input(frozen, tmp_path):
    """AT-5668 (HLR-5668): controls removed, CR/LF/CRLF read as a space,
    10,000-char cap, out-of-range kept in the title, Unicode kept; the saved
    board has no control character or line break."""
    control = ex("hostile", "control")
    board = _board(tmp_path / "control.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, control["raw"])
        assert inp.value == control["cleaned"]
        assert _painted(app, echo_widget) == control["echo"]
        await pilot.press("enter")
        await pilot.pause()
        saved = _new_tasks(before, app.board)[0]
        saved = _board_file(app.board.path).task_by_id(saved.id)
        assert saved.title == control["title"]
        assert not any(ord(ch) < 0x20 for ch in saved.title)
    crlf = ex("hostile", "crlf")
    board = _board(tmp_path / "crlf.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, crlf["raw"])
        assert inp.value == crlf["cleaned"]
        await pilot.press("enter")
        await pilot.pause()
        saved = _new_tasks(before, app.board)[0]
        saved = _board_file(app.board.path).task_by_id(saved.id)
        assert saved.title == crlf["title"]
        assert "\r" not in saved.title and "\n" not in saved.title
    # ctrl+v with a monkeypatched clipboard
    board = _board(tmp_path / "v.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        orig = type(app).clipboard
        type(app).clipboard = property(lambda self: crlf["raw"])
        try:
            await pilot.press("ctrl+v")
            await pilot.pause()
            assert inp.value == crlf["cleaned"]
            await pilot.press("enter")
            await pilot.pause()
        finally:
            type(app).clipboard = orig
        saved = _new_tasks(before, app.board)[0]
        saved = _board_file(app.board.path).task_by_id(saved.id)
        assert saved.title == crlf["title"]
    # 10,000-char paste
    paste = ex("size", "paste_10000")
    raw = paste["title_head"][0] * paste["raw_len"]
    board = _board(tmp_path / "paste.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _paste(pilot, inp, raw)
        assert len(inp.value) == paste["cleaned_len"]
        await pilot.press("escape")
        await pilot.pause()
    # unicode typed and pasted
    for line in ("Llamar a Lucía", "Comprar 🎂"):
        entry = ex("unicode", line)
        board = _board(tmp_path / f"u{len(line)}.json", with_tasks=False)
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            strip, inp, echo_widget, mod = await _open_strip(pilot, app)
            if any(ord(ch) > 0xFFFF for ch in line):
                await _paste(pilot, inp, line)
            else:
                await _type(pilot, line)
            assert _painted(app, echo_widget) == entry["echo"]
            await pilot.press("escape")
            await pilot.pause()
    # out-of-range trailing word
    line = "Call the printer +9999d"
    entry = ex("out_of_range", line)
    board = _board(tmp_path / "oor.json", with_tasks=False)
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        before = {t.id for t in app.board.tasks}
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, line)
        assert _painted(app, echo_widget) == entry["echo"]
        await pilot.press("enter")
        await pilot.pause()
        saved = _new_tasks(before, app.board)[0]
        assert saved.title == entry["title"] and saved.due_date is None


async def test_AT_5669_key_reach_and_routing(frozen, tmp_path):
    """AT-5669 (HLR-5669): key reach, seat release, layout/search/focus kept,
    KEYMAP/key bar snapshots and Windows-delivered tokens in separate feeds."""
    board = _board(tmp_path / "board.json")
    app = _app(board)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _boot(pilot, app)
        await _select(pilot, app, "t-existing")
        await pilot.press("4")
        await pilot.pause()
        await pilot.press("F")
        await pilot.pause()
        await pilot.press("/")
        await pilot.pause()
        await _type(pilot, "Existing")
        await pilot.press("enter")
        await pilot.pause()
        query, focused = app.search_query, app.focused_project_id
        assert query is not None and focused is not None
        before_dates = [(t.id, t.start_date, t.due_date) for t in app.board.tasks]
        before_sel = app.selected_task_id
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        assert app.check_action("add_task", ()) is False
        assert app.check_action("cursor", (1,)) is False
        assert app.check_action("hmove", (-1,)) is False
        for key in ("down", "j", "h"):
            await pilot.press(key)
            await pilot.pause()
        assert app.selected_task_id == before_sel
        assert [(t.id, t.start_date, t.due_date) for t in app.board.tasks] == before_dates
        inp.value = ""
        await pilot.pause()
        await _type(pilot, "aba")
        assert inp.value == "aba"
        await pilot.press("escape")
        await pilot.pause()
        assert len(list(app.query(mod.WhenStrip))) == 0
        assert app.search_query == query and app.focused_project_id == focused
        # tab opens TaskModal and escaping leaves grouped
        assert app.kanban_presentation == "grouped"
        strip, inp, echo_widget, mod = await _open_strip(pilot, app)
        await _type(pilot, "Call the printer fri")
        await pilot.press("tab")
        await pilot.pause()
        assert isinstance(app.screen, modals.TaskModal)
        await pilot.press("escape")
        await pilot.pause()
        assert app.kanban_presentation == "grouped"
        # Windows-delivered tokens, in separate feeds
        p = XTermParser()
        got = [getattr(m.key, "value", m.key) for m in p.feed("a\t")]
        assert got == ["a", "tab"], got
        p = XTermParser()
        got = [getattr(m.key, "value", m.key) for m in p.feed("\r")]
        assert got == ["enter"], got
        p = XTermParser()
        got = [getattr(m.key, "value", m.key)
               for m in p._sequence_to_key_events("\x1b")]
        assert got == ["escape"], got
    # keymap and key bar snapshots
    from taskboard.keymap import KEYMAP, fit_bar, key_bar_plain
    a_rows = [k for k in KEYMAP if k.show == "a"]
    assert len(a_rows) == 1
    row = a_rows[0]
    assert (row.keys, row.show, row.action, row.label, row.primary, row.views) == \
        ("a", "a", "add_task", "Add", True, None)
    for view, by_width in ex("key_bar", "views").items():
        for width_s, by_layer in by_width.items():
            for layer, snap in by_layer.items():
                _assert_key_bar_snapshot(view, width_s, layer, snap)
