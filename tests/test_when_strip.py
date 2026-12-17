"""incS1 — the pure when-strip layer (US-5651, HLR-5651..5659, LLR-5651.1..5659.5).

Covers AT-5651..AT-5659 and TC-6101..TC-6137 at layer 0: the key seat rows,
one parser, the exact live echoes and WhenPlan payloads, the shared clean_line
rule, the refusal notices and the FIXED 7 apply_plan start write.  Every expected
value is loaded from incS1/examples/examples.json; the new strip module is
reached lazily inside each test body so the suite collects on the base tree.
"""
from __future__ import annotations

import importlib

from taskboard import dates, models
from taskboard.keymap import KEYMAP, app_bindings, fit_bar

import when_strip_fixture as fx

TASK_VIEWS = ("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")


def _strip():
    return importlib.import_module("taskboard.strip")


def _echo(board, tid: str, raw: str):
    return _strip().echo_due(board, board.task_by_id(tid), raw, fx.TODAY)


def _assert_plan(plan, expected: dict) -> None:
    assert plan is not None, "an ok echo must carry a WhenPlan"
    for key, value in expected.items():
        assert getattr(plan, key) == value, (key, getattr(plan, key), value)


# =========================================================================== #
# HLR-5651 / LLR-5651.1-.2 — the key seat
# =========================================================================== #
def test_TC_6101_LLR_5651_1_delete_row_has_no_d_alias():
    """TC-6101 (LLR-5651.1): one delete row bound to `delete` alone, shown `del`."""
    rows = [k for k in KEYMAP if k.action == "delete"]
    assert len(rows) == 1
    row = rows[0]
    assert row.keys == "delete"
    assert row.show == "del"
    assert row.action == "delete"
    assert row.label == "Del"
    assert row.primary is True
    assert row.group == "task"
    assert "d" not in [part.strip() for part in row.keys.split(",")]
    bound = {b.key for b in app_bindings()}
    assert "delete" in bound
    assert "d,delete" not in bound
    from taskboard.app import TaskboardApp
    app_bound = {b.key for b in TaskboardApp.BINDINGS}
    assert "delete" in app_bound and "d,delete" not in app_bound


def test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope():
    """TC-6102 (LLR-5651.2): `d` Due, `w` Week later, `W` Week earlier in the six task views."""
    from taskboard.app import VIEW_ORDER
    by_action = {k.action: k for k in KEYMAP}
    for action, show, label, group, primary in (
            ("due", "d", "Due", "task", True),
            ("week_later", "w", "Week later", "date", False),
            ("week_earlier", "W", "Week earlier", "date", False)):
        assert action in by_action, action
        row = by_action[action]
        assert row.show == show
        assert row.label == label
        assert row.group == group
        assert row.primary is primary
        assert row.views == TASK_VIEWS
    for view in VIEW_ORDER:
        entries, _dropped = fit_bar(400, view)
        shows = {s for s, _label in entries}
        if view in TASK_VIEWS:
            assert ("d", "Due") in entries, view
            assert "w" in shows and "W" in shows, view
        else:
            assert not ({"d", "w", "W"} & shows), (view, shows)


# =========================================================================== #
# HLR-5653 / LLR-5653.1-.7 — reading the typed text
# =========================================================================== #
def test_TC_6106_LLR_5653_1_one_parser_and_no_none_sent(tmp_path, monkeypatch):
    """TC-6106 (LLR-5653.1): every date word resolves through dates.read_date_word; none never passed."""
    board = fx.make_board(tmp_path / "board.json")
    seen: list[str] = []
    real = dates.read_date_word

    def spy(word, today):
        seen.append(word)
        return real(word, today)

    monkeypatch.setattr(dates, "read_date_word", spy)
    strip_mod = _strip()
    if hasattr(strip_mod, "read_date_word"):
        monkeypatch.setattr(strip_mod, "read_date_word", spy)

    words = fx.ex("date_words")
    for word, expected in words.items():
        echo = _echo(board, "t-solo", word)
        assert echo.ok is True, word
        assert echo.plan is not None, word
        assert getattr(echo.plan, "target_iso") == expected["date"], word
        assert expected["md"] in echo.text, (word, echo.text)
        assert word in seen, f"{word!r} did not reach dates.read_date_word"
    seen.clear()
    for tid, raw in (("t-clear", "none"), ("t-design", "start none"),
                     ("t-solo", "None")):
        _echo(board, tid, raw)
    assert seen == [], f"the clear word reached the parser: {seen!r}"


def test_TC_6107_LLR_5653_2_start_word_and_due_default(tmp_path):
    """TC-6107 (LLR-5653.2): plain word due, leading start (any case) start, bare start refused."""
    board = fx.make_board(tmp_path / "board.json")
    assert _echo(board, "t-design", "fri").text == fx.ex("echo", "due_fri", "text")
    assert _echo(board, "t-startonly", "start fri").text == fx.ex("echo", "start_fri", "text")
    assert _echo(board, "t-startonly", "START fri").text == fx.ex("echo", "start_fri", "text")
    echo = _echo(board, "t-solo", "start  jan 11")
    assert echo.ok is True and echo.plan is not None
    assert getattr(echo.plan, "field") == "start"
    assert getattr(echo.plan, "target_iso") == fx.ex("date_words", "jan 11", "date")
    assert fx.ex("date_words", "jan 11", "md") in echo.text
    alone = _echo(board, "t-design", "start")
    assert alone.text == fx.ex("echo", "start_alone", "text")
    assert alone.ok is False and alone.plan is None


def test_TC_6108_LLR_5653_3_none_clears_and_clear_is_refused(tmp_path):
    """TC-6108 (LLR-5653.3): none/None clear due, start none clears start, clear is refused."""
    board = fx.make_board(tmp_path / "board.json")
    for raw in ("none", "None"):
        echo = _echo(board, "t-clear", raw)
        assert echo.text == fx.ex("echo", "due_clear", "text")
        assert echo.ok is True
        _assert_plan(echo.plan, fx.ex("echo", "due_clear", "plan"))
    start = _echo(board, "t-design", "start none")
    assert start.text == fx.ex("echo", "start_clear", "text")
    assert start.ok is True
    _assert_plan(start.plan, fx.ex("echo", "start_clear", "plan"))
    refused = _echo(board, "t-design", "clear")
    assert refused.text == fx.ex("echo", "clear_word_refused", "text")
    assert refused.text == dates.refusal_notice("due", "clear")
    assert refused.ok is False and refused.plan is None
    other = _echo(board, "t-design", "no date")
    assert other.text == dates.refusal_notice("due", "no date")
    assert other.ok is False and other.plan is None


def test_TC_6109_LLR_5653_4_parser_refusal_notices(tmp_path):
    """TC-6109 (LLR-5653.4): blob / start blob show dates.refusal_notice, no plan."""
    board = fx.make_board(tmp_path / "board.json")
    for raw, key in (("blob", "refused"), ("start blob", "refused_start")):
        echo = _echo(board, "t-design", raw)
        field = "start" if raw.startswith("start ") else "due"
        word = raw.split()[-1]
        assert echo.text == fx.ex("echo", key, "text")
        assert echo.text == dates.refusal_notice(field, word)
        assert echo.ok is False and echo.plan is None


def test_TC_6110_LLR_5653_5_ordering_refusals(tmp_path):
    """TC-6110 (LLR-5653.5): due before start and start after due refuse; milestone skips ordering."""
    board = fx.make_board(tmp_path / "board.json")
    due = _echo(board, "t-design", "2026-12-01")
    assert due.text == fx.ex("ordering", "due_before_start")
    assert due.text == fx.ex("echo", "due_before_start", "text")
    assert due.ok is False and due.plan is None
    start = _echo(board, "t-design", "start 2026-12-30")
    assert start.text == fx.ex("ordering", "start_after_due")
    assert start.text == fx.ex("echo", "start_after_due", "text")
    assert start.ok is False and start.plan is None
    milestone = _echo(board, "t-launch", "fri")
    assert milestone.ok is True, "a milestone's due word skips the ordering check"


def test_TC_6111_LLR_5653_6_milestone_start_refused(tmp_path):
    """TC-6111 (LLR-5653.6): any start word on a milestone, including start none, is refused."""
    board = fx.make_board(tmp_path / "board.json")
    for raw, key in (("start fri", "milestone_start"),
                     ("start none", "milestone_start_none")):
        echo = _echo(board, "t-launch", raw)
        assert echo.text == fx.ex("echo", key, "text")
        assert echo.text == fx.ex("ordering", key)
        assert echo.ok is False and echo.plan is None


def test_TC_6112_LLR_5653_7_empty_unchanged_clear_absent(tmp_path):
    """TC-6112 (LLR-5653.7): empty, same date and none on an absent field are no-change echoes."""
    board = fx.make_board(tmp_path / "board.json")
    empty = _echo(board, "t-design", "")
    assert empty.text == fx.ex("echo", "empty", "text")
    assert empty.ok is False and empty.plan is None
    unchanged = _echo(board, "t-design", "2026-12-10")
    assert unchanged.text == fx.ex("echo", "unchanged", "text")
    assert unchanged.ok is False and unchanged.plan is None
    absent = _echo(board, "t-solo", "none")
    assert absent.text == fx.ex("echo", "clear_absent", "text")
    assert absent.ok is False and absent.plan is None


# =========================================================================== #
# HLR-5654 / LLR-5654.1-.6 — the live echo
# =========================================================================== #
def test_TC_6113_LLR_5654_1_change_echo_texts(tmp_path):
    """TC-6113 (LLR-5654.1): the exact change echo and WhenPlan of four examples."""
    board = fx.make_board(tmp_path / "board.json")
    for tid, raw, key in (
            ("t-design", "fri", "due_fri"),
            ("t-design", "+3d", "due_plus3d"),
            ("t-startonly", "start fri", "start_fri"),
            ("t-solo", "today", "direct_due_today"),
            ("t-solo", "start today", "direct_start_today")):
        echo = _echo(board, tid, raw)
        expected = fx.ex("echo", key)
        assert echo.text == expected["text"], key
        assert bool(echo.ok) == bool(expected["ok"]), key
        _assert_plan(echo.plan, expected["plan"])


def test_TC_6114_LLR_5654_2_push_clause(tmp_path):
    """TC-6114 (LLR-5654.2): pushes nothing, three titles, and `and K more`."""
    board = fx.make_board(tmp_path / "board.json")
    assert _echo(board, "t-startonly", "start fri").text == fx.ex("echo", "start_fri", "text")
    assert " · pushes nothing" in _echo(board, "t-startonly", "start fri").text
    due = _echo(board, "t-design", "fri")
    assert due.text == fx.ex("echo", "due_fri", "text")
    assert " · pushes " in due.text and " · pushes nothing" not in due.text
    many = _echo(board, "m-lead", "fri")
    assert many.text == fx.ex("echo", "four_pushes", "text")
    moved = fx.ex("echo", "four_pushes", "moved")
    extra = len(moved) - 1 - 3
    assert extra == 1
    assert f" and {extra} more" in many.text


def test_TC_6115_LLR_5654_3_ends_clause(tmp_path):
    """TC-6115 (LLR-5654.3): ends before → after only when the project finish changes."""
    board = fx.make_board(tmp_path / "board.json")
    due = _echo(board, "t-design", "fri")
    assert due.text == fx.ex("echo", "due_fri", "text")
    assert " · ends " in due.text
    clear = _echo(board, "t-clear", "none")
    assert clear.text == fx.ex("echo", "due_clear", "text")
    assert " · ends " in clear.text and "→ no due" in clear.text
    for tid, raw, key in (("t-startonly", "start fri", "start_fri"),
                          ("t-solo", "today", "direct_due_today")):
        echo = _echo(board, tid, raw)
        assert echo.text == fx.ex("echo", key, "text")
        assert " · ends " not in echo.text


def test_TC_6116_LLR_5654_4_clear_echo(tmp_path):
    """TC-6116 (LLR-5654.4): due clear and start clear echoes with their plans."""
    board = fx.make_board(tmp_path / "board.json")
    for tid, raw, key in (("t-clear", "none", "due_clear"),
                          ("t-design", "start none", "start_clear")):
        echo = _echo(board, tid, raw)
        expected = fx.ex("echo", key)
        assert echo.text == expected["text"]
        assert " → none" in echo.text and " · ↵ clears it" in echo.text
        assert echo.ok is True
        _assert_plan(echo.plan, expected["plan"])


def test_TC_6117_LLR_5654_5_echo_leaves_board_identical(tmp_path):
    """TC-6117 (LLR-5654.5): three echoes leave tasks, projects and settings identical."""
    board = fx.make_board(tmp_path / "board.json")
    before = fx.board_snapshot(board)
    for tid, raw in (("t-design", "fri"), ("t-startonly", "start fri"),
                     ("t-clear", "none")):
        echo = _echo(board, tid, raw)
        assert echo.text
        assert fx.board_snapshot(board) == before, (tid, raw)


def test_TC_6119_LLR_5655_1_preview_plan_cascade(tmp_path):
    """TC-6119 (LLR-5655.1): preview plans for due fri and start fri equal the examples."""
    board = fx.make_board(tmp_path / "board.json")
    due = _echo(board, "t-design", "fri")
    assert due.ok is True
    _assert_plan(due.plan, fx.ex("echo", "due_fri", "plan"))
    start = _echo(board, "t-startonly", "start fri")
    assert start.ok is True
    _assert_plan(start.plan, fx.ex("echo", "start_fri", "plan"))


def test_TC_6120_LLR_5655_2_preview_plan_direct_set(tmp_path):
    """TC-6120 (LLR-5655.2): today on an absent field previews the direct-set plan."""
    board = fx.make_board(tmp_path / "board.json")
    due = _echo(board, "t-solo", "today")
    assert due.ok is True
    _assert_plan(due.plan, fx.ex("echo", "direct_due_today", "plan"))
    start = _echo(board, "t-solo", "start today")
    assert start.ok is True
    _assert_plan(start.plan, fx.ex("echo", "direct_start_today", "plan"))


def test_TC_6121_LLR_5655_3_preview_plan_clear(tmp_path):
    """TC-6121 (LLR-5655.3): none and start none preview the clear plan."""
    board = fx.make_board(tmp_path / "board.json")
    due = _echo(board, "t-clear", "none")
    assert due.ok is True
    _assert_plan(due.plan, fx.ex("echo", "due_clear", "plan"))
    start = _echo(board, "t-design", "start none")
    assert start.ok is True
    _assert_plan(start.plan, fx.ex("echo", "start_clear", "plan"))


# =========================================================================== #
# HLR-5657 / LLR-5657.1-.5 — clean_line and the hostile texts
# =========================================================================== #
def test_TC_6127_LLR_5657_1_clean_line_caps_the_long_paste(tmp_path):
    """TC-6127 (LLR-5657.1): 250 x's clean to strip_max_chars x's; shorthand refusal."""
    board = fx.make_board(tmp_path / "board.json")
    strip_mod = _strip()
    raw = "x" * fx.ex("hostile", "long", "raw_len")
    cleaned = strip_mod.clean_line(raw)
    assert strip_mod.STRIP_MAX_CHARS == fx.ex("strip_max_chars")
    assert len(cleaned) == fx.ex("hostile", "long", "cleaned_len")
    assert len(cleaned) == fx.ex("strip_max_chars")
    assert cleaned == fx.ex("hostile", "long", "cleaned")
    echo = _echo(board, "t-design", raw)
    assert echo.text == fx.ex("hostile", "long", "echo", "text")
    assert echo.ok is False and echo.plan is None


def test_TC_6128_LLR_5657_2_clean_line_removes_controls_and_tab(tmp_path):
    """TC-6128 (LLR-5657.2): BEL and tab clean to fri and echo due_fri."""
    board = fx.make_board(tmp_path / "board.json")
    strip_mod = _strip()
    for key in ("control", "control_tab"):
        raw = fx.ex("hostile", key, "raw")
        assert strip_mod.clean_line(raw) == fx.ex("hostile", key, "cleaned") == "fri"
        echo = _echo(board, "t-design", raw)
        assert echo.text == fx.ex("hostile", key, "echo", "text")
        assert echo.text == fx.ex("echo", "due_fri", "text")
        assert fx.ex("hostile", key, "echo_is_due_fri") is True
        assert echo.ok is True


def test_TC_6129_LLR_5657_3_clean_line_reads_line_breaks_as_space(tmp_path):
    """TC-6129 (LLR-5657.3): CRLF, LF and CR each read as one space (fri junk refused)."""
    board = fx.make_board(tmp_path / "board.json")
    strip_mod = _strip()
    for key in ("crlf", "lf", "cr"):
        raw = fx.ex("hostile", key, "raw")
        assert strip_mod.clean_line(raw) == fx.ex("hostile", key, "cleaned") == "fri junk"
        echo = _echo(board, "t-design", raw)
        assert echo.text == fx.ex("hostile", key, "echo", "text")
        assert echo.text == fx.ex("hostile", "crlf", "echo", "text")
        assert fx.ex("hostile", key, "echo_is_due_fri") is False
        assert echo.ok is False and echo.plan is None


def test_TC_6130_LLR_5657_4_ime_composition_refused(tmp_path):
    """TC-6130 (LLR-5657.4): mañana keeps its accent and shows the full refusal notice."""
    board = fx.make_board(tmp_path / "board.json")
    strip_mod = _strip()
    raw = fx.ex("hostile", "ime", "raw")
    assert strip_mod.clean_line(raw) == fx.ex("hostile", "ime", "cleaned")
    echo = _echo(board, "t-design", raw)
    assert echo.text == fx.ex("hostile", "ime", "echo", "text")
    assert echo.text == fx.ex("hostile", "ime", "refusal")
    assert echo.text == dates.refusal_notice("due", raw)
    assert echo.ok is False and echo.plan is None


def test_TC_6131_LLR_5657_5_out_of_range_date_refused(tmp_path):
    """TC-6131 (LLR-5657.5): +9999d is refused with the full notice."""
    board = fx.make_board(tmp_path / "board.json")
    raw = fx.ex("hostile", "out_of_range", "raw")
    echo = _echo(board, "t-design", raw)
    assert echo.text == fx.ex("hostile", "out_of_range", "echo", "text")
    assert echo.text == fx.ex("hostile", "out_of_range", "refusal")
    assert echo.text == dates.refusal_notice("due", raw)
    assert echo.ok is False and echo.plan is None


# =========================================================================== #
# HLR-5658 / LLR-5658.1 — FIXED 7 apply_plan writes a missing start
# =========================================================================== #
def test_TC_6132_LLR_5658_1_apply_plan_writes_missing_start(tmp_path):
    """TC-6132 (LLR-5658.1): apply_plan writes a planned start on a task with no start; vanished task skipped."""
    from taskboard.models import Task
    board = fx.make_fixed7_board(tmp_path / "fixed7.json")
    task = board.task_by_id("t7")
    assert task.start_date == fx.ex("fixed7", "before", "start_date")
    assert task.due_date == fx.ex("fixed7", "before", "due_date")
    plan = models.plan_move(board, "t7", 7, 0,
                            models.resolve_mode(board, "t7"), fx.TODAY)
    ns, nd = plan.moved["t7"]
    planned = {"start": ns.isoformat() if ns is not None else None,
               "due": nd.isoformat() if nd is not None else None}
    assert planned == fx.ex("fixed7", "plan")
    models.apply_plan(board, plan)
    assert task.start_date == fx.ex("fixed7", "fixed_expected", "start_date")
    assert task.due_date == fx.ex("fixed7", "fixed_expected", "due_date")
    assert task.title == fx.ex("fixed7", "task") and task.project_id == "p7"

    # a task that vanished since the plan is skipped; the rest stays untouched
    board2 = fx.make_fixed7_board(tmp_path / "fixed7b.json")
    vanished = board2.task_by_id("t7")
    board2.tasks.remove(vanished)
    keep = Task("Keep", "p7", start_date="2026-12-01", due_date="2026-12-02",
                id="tkeep")
    board2.tasks.append(keep)
    models.apply_plan(board2, plan)
    assert board2.task_by_id("t7") is None
    assert (keep.start_date, keep.due_date) == ("2026-12-01", "2026-12-02")
