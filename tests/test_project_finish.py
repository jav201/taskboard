"""incA2 — the plan finish as a fact (batch 2026-12-08-batch-01 · US-5001 ·
HLR-5011..5016 · LLR-5011.1–5016.4 · AT-5011..AT-5016).

The independent tester's file. Every expected value comes from the requirement's
own example (`01-requirements.md` §1 fixture F, the LLR thresholds and the AT
text) or is computed HERE from the shipped axis/board functions — never counted
by hand, never taken from the product's new code.

Fixture F (requirements §1, "finish fixture F"), TODAY 2026-01-08:
    P1 Portal  (lime,   due 2026-01-15): t-design 01-05, t-build 01-08, t-qa 01-10,
                                       t-ship MILESTONE 01-12, t-notes undated,
                                       t-closed Done 01-25      → finish 01-12, gap +3
    P2 Signals (violet, due 2026-01-08): t-record 01-04, t-edit 01-11,
                                       t-lab MILESTONE 01-11    → finish 01-11, gap −3
    P3 Refresh (sky,    no due):         t-audit 01-10           → finish 01-10, no gap
    P4 Empty   (pink,   due 2026-01-20): no dated open task      → no finish

The new seams (`models.project_end`, `Plan.project_end_before/after`,
`views.plan_finish_text`, `views._place_finish`) are reached LAZILY inside each
test body (`importlib.import_module` + `getattr`), so this file collects on the
base tree and every node fails RED on its own there.

Nothing here writes the operator's home folder or the clipboard: the boards live
in `tmp_path` and `tests/conftest.py` already points `Path.home()` at a
temporary folder.
"""
from __future__ import annotations

import importlib
import re
from datetime import date, timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len

TODAY = date(2026, 1, 8)


# --------------------------------------------------------------------------- #
# the seams, reached lazily (the file must collect on the base tree)
# --------------------------------------------------------------------------- #
def _models():
    return importlib.import_module("taskboard.models")


def _views():
    return importlib.import_module("taskboard.views")


def _app():
    return importlib.import_module("taskboard.app")


# --------------------------------------------------------------------------- #
# fixture F and the boards the extra arms need
# --------------------------------------------------------------------------- #
def _iso(month: int, day: int) -> str:
    return date(2026, month, day).isoformat()


def fixture_f(path) -> object:
    """Fixture F of the requirements, in memory (nothing is saved)."""
    m = _models()
    portal = m.Project(name="Portal", color="lime", due_date=_iso(1, 15), id="Portal")
    signals = m.Project(name="Signals", color="violet", due_date=_iso(1, 8), id="Signals")
    refresh = m.Project(name="Refresh", color="sky", id="Refresh")
    empty = m.Project(name="Empty", color="pink", due_date=_iso(1, 20), id="Empty")
    tasks = [
        m.Task(title="Design", project_id="Portal", phase="Backlog",
               due_date=_iso(1, 5), id="t-design"),
        m.Task(title="Build", project_id="Portal", phase="Doing",
               due_date=_iso(1, 8), id="t-build"),
        m.Task(title="QA", project_id="Portal", phase="Backlog",
               due_date=_iso(1, 10), id="t-qa"),
        m.Task(title="Ship", project_id="Portal", phase="Backlog",
               start_date=_iso(1, 12), due_date=_iso(1, 12), milestone=True, id="t-ship"),
        m.Task(title="Notes", project_id="Portal", phase="Backlog", id="t-notes"),
        m.Task(title="Closed", project_id="Portal", phase="Done",
               due_date=_iso(1, 25), id="t-closed"),
        m.Task(title="Record", project_id="Signals", phase="Backlog",
               due_date=_iso(1, 4), id="t-record"),
        m.Task(title="Edit", project_id="Signals", phase="Doing",
               due_date=_iso(1, 11), id="t-edit"),
        m.Task(title="Lab", project_id="Signals", phase="Backlog",
               start_date=_iso(1, 11), due_date=_iso(1, 11), milestone=True, id="t-lab"),
        m.Task(title="Audit", project_id="Refresh", phase="Backlog",
               due_date=_iso(1, 10), id="t-audit"),
    ]
    return m.Board([portal, signals, refresh, empty], tasks, Path(path))


def board_on_due(path) -> object:
    """A project whose plan finish IS its committed due (the ` · on the due` arm)."""
    m = _models()
    p = m.Project(name="OnDue", color="amber", start_date=_iso(1, 8),
                  due_date=_iso(1, 12), id="OnDue")
    t = m.Task(title="On the due", project_id="OnDue", phase="Backlog",
               due_date=_iso(1, 12), id="t-ondue")
    return m.Board([p], [t], Path(path))


def board_past(path) -> object:
    """A finish already past: the date form stays `ends <Mon> <D>` (R-E3-11)."""
    m = _models()
    p = m.Project(name="Past", color="amber", start_date=_iso(1, 1),
                  due_date=_iso(1, 20), id="Past")
    t = m.Task(title="Past work", project_id="Past", phase="Backlog",
               due_date=_iso(1, 3), id="t-past")
    return m.Board([p], [t], Path(path))


def board_early(path) -> object:
    """A finish left of the today rule: the text would cover the today cell."""
    m = _models()
    p = m.Project(name="Early", color="amber", start_date=_iso(1, 1),
                  due_date=_iso(1, 6), id="Early")
    t = m.Task(title="Early work", project_id="Early", phase="Backlog",
               due_date=_iso(1, 5), id="t-early")
    return m.Board([p], [t], Path(path))


def board_far(path) -> object:
    """A finish beyond the drawn window (the off-window arm, LLR-5013.4)."""
    m = _models()
    far = (TODAY + timedelta(days=700)).isoformat()
    p = m.Project(name="Far", color="amber", due_date=far, id="Far")
    tasks = [
        m.Task(title="Near", project_id="Far", phase="Backlog",
               due_date=TODAY.isoformat(), id="t-near"),
        m.Task(title="Far", project_id="Far", phase="Backlog", due_date=far, id="t-far"),
    ]
    return m.Board([p], tasks, Path(path))


def board_solo(path) -> object:
    """One project, one dated open task — the `ends Jan 12 → no due` arm. The
    task carries a start so the after-view (a start, NO due) is a plan the
    toast can state."""
    m = _models()
    p = m.Project(name="Solo", color="amber", id="Solo")
    t = m.Task(title="Solo work", project_id="Solo", phase="Backlog",
               start_date=_iso(1, 10), due_date=_iso(1, 12), id="t-solo")
    return m.Board([p], [t], Path(path))


def board_dateless(path) -> object:
    """A project with NO stored dates whose open work still has a finish — the
    cap must be drawn there, and the legend must name it only if it is."""
    m = _models()
    p = m.Project(name="Dateless", color="sky", id="Dateless")
    t = m.Task(title="Dateless work", project_id="Dateless", phase="Backlog",
               due_date=_iso(1, 10), id="t-dateless")
    return m.Board([p], [t], Path(path))


def board_quiet(path) -> object:
    """A project whose only open work is undated — a band with no finish."""
    m = _models()
    p = m.Project(name="Quiet", color="amber", due_date=_iso(1, 20), id="Quiet")
    t = m.Task(title="Undated work", project_id="Quiet", phase="Backlog", id="t-quiet")
    return m.Board([p], [t], Path(path))


def board_bare(path) -> object:
    """A board on which NO project has a plan finish (the ghost-mark arm)."""
    m = _models()
    p = m.Project(name="Bare", color="lime", start_date=_iso(1, 1), due_date=_iso(1, 20),
                  id="Bare")
    tasks = [
        m.Task(title="Undated", project_id="Bare", phase="Backlog", id="t-bare"),
        m.Task(title="Finished", project_id="Bare", phase="Done",
               due_date=_iso(1, 2), id="t-bare-done"),
    ]
    return m.Board([p], tasks, Path(path))


# --------------------------------------------------------------------------- #
# the oracle: the requirement's law, written out here (never the product's)
# --------------------------------------------------------------------------- #
def _md(d: date) -> str:
    """`<Mon> <D>` — the date form of R-A2-6, no leading zero."""
    return f"{d:%b} {d.day}"


def _last_workday(d: date) -> date:
    """The last working day on or before `d` (the R-E1-9 rule, Mon-Fri)."""
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def _wd_between(a: date, b: date) -> int:
    """Working days in (a, b], negated when b < a — the HLR-5124 definition."""
    sign = 1 if b >= a else -1
    lo, hi = (a, b) if b >= a else (b, a)
    n = 0
    x = lo
    while x < hi:
        x += timedelta(days=1)
        if x.weekday() < 5:
            n += 1
    return sign * n


def _law_text(end: date | None, due: date | None) -> str:
    """`ends <Mon> <D>` + the gap clause — the oracle.

    Re-baselined under HLR-5124 (incB3): each date is taken back to the last
    working day on or before it (R-E1-9), the gap is working days, and the unit
    is `wd` (` · <N> wd spare`, ` · ▲<N> wd over`, ` · on the due`, ` · no due`).
    """
    if end is None:
        return ""
    head = f"ends {_md(end)}"
    if due is None:
        return f"{head} · no due"
    n = _wd_between(_last_workday(end), _last_workday(due))
    if n > 0:
        return f"{head} · {n} wd spare"
    if n < 0:
        return f"{head} · ▲{-n} wd over"
    return f"{head} · on the due"


def _plan_finish_text(end: date | None, due: date | None) -> str:
    """The product's plan-finish words, reached lazily: three arguments with a
    calendar on the working-day tree (I-B3-3), the base's two otherwise."""
    v = _views()
    fn = getattr(v, "plan_finish_text")
    Calendar = getattr(_models(), "Calendar", None)
    if Calendar is not None:
        return fn(end, due, Calendar())
    return fn(end, due)


def _expected_finish(b, pid: str) -> date | None:
    """The latest due of the project's open dated work — computed HERE."""
    m = _models()
    dues = [d for t in b.tasks if t.project_id == pid and m.is_open(b, t)
            and (d := m.parse_iso(t.due_date)) is not None]
    return max(dues) if dues else None


def _axis(b, width: int, selected_id=None):
    """The shipped fitted axis for this board at this width (never hand-counted)."""
    v = _views()
    label_w, chip_w, field_w = v.gantt_columns(v._clamp_width(width))
    groups = v.gantt_plan(b, False, selected_id, TODAY, 10 ** 6, None, None, None, True)
    ax = v.gantt_axis(field_w, TODAY, *v.gantt_window(groups, TODAY))
    return label_w, chip_w, field_w, ax


def _gantt_lines(b, width: int, height: int = 30, selected_id=None) -> list[str]:
    v = _views()
    return v.render_gantt(b, False, selected_id, TODAY, width=width,
                          height=height).plain.split("\n")


def _span_line(lines: list[str], name: str, width: int) -> str:
    """The project's span row, found by its `▾`/`▸` label."""
    v = _views()
    label_w, _chip, _field = v.gantt_columns(v._clamp_width(width))
    for ln in lines:
        if ln.startswith(("▾", "▸")) and name in ln[:label_w + 1]:
            return ln
    raise AssertionError(f"no span row for {name!r} in:\n" + "\n".join(lines))


def _field_of(line: str, width: int) -> str:
    """The span row's FIELD cells — one glyph per cell, exactly field_w wide."""
    v = _views()
    label_w, _chip, field_w = v.gantt_columns(v._clamp_width(width))
    field = line[label_w + 1:label_w + 1 + field_w]
    assert cell_len(field) == field_w, (cell_len(field), field_w, line)
    return field


def _placement(b, width: int, name: str):
    """(field_w, ax, end, due, cap_c, diamond_c, start, text, head) for one project."""
    m = _models()
    _label_w, _chip_w, field_w, ax = _axis(b, width)
    end = _expected_finish(b, name)
    due = m.parse_iso(b.project_by_id(name).due_date)
    cap_c = ax.cell(end) if end is not None else None
    diamond_c = ax.cell(due) if due is not None else None
    marks = [c for c in (cap_c, diamond_c) if c is not None]
    start = max(marks) + 2 if marks else None
    text = _law_text(end, due)
    head = text.split(" · ")[0] if text else ""
    return field_w, ax, end, due, cap_c, diamond_c, start, text, head


def _fits(start: int | None, text: str, field_w: int) -> bool:
    """The law's own fit test: the text must END BEFORE the field's last cell."""
    return start is not None and start + cell_len(text) <= field_w - 1


def _ground_and_marks():
    """(ground glyphs, span-row mark glyphs) of the shipped gantt field."""
    v = _views()
    ground = {" ", v.LATTICE, v.FIELD_WEEK, v.RULE} | set(v.RULE_PHASES)
    marks = {v.FIELD_REACH, v.PROGRESS_DOT, "◆", "┤", v.OFF_LEFT, v.OFF_RIGHT} \
        | set(v.PULSE_PHASES)
    return ground, marks


def _saved(b):
    """Save a board for the app (the one-time renumber toast already answered)."""
    app_mod = _app()
    b.settings[app_mod.RENUMBER_NOTICE_KEY] = True
    b.save()
    return b.path


def _mk_app(path):
    app_mod = _app()
    return app_mod.TaskboardApp(board_path=str(path), team_sync_interval=1e9)


def _painted(app) -> list[str]:
    return app.query_one("#board").render().plain.split("\n")


def _move_toasts(app) -> list[str]:
    """The Move toasts the app painted (title `Move`), rendered plain."""
    out = []
    for t in app.screen.query("Toast"):
        text = str(t.render())
        if text.split("\n", 1)[0] == "Move":
            out.append(text)
    return out


def _help_lines(app) -> list[str]:
    """Every painted line of the `?` modal's two columns."""
    out = []
    for col in ("#help-left", "#help-right"):
        out += [str(child.render()) for child in app.screen.query_one(col).children]
    return out


@pytest.fixture
def frozen(monkeypatch):
    """The app reads `date.today()`; the fixture F boards are dated 2026-01-08."""
    class _Today(date):
        @classmethod
        def today(cls):
            return TODAY

    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


# =========================================================================== #
# HLR-5011 — the plan-finish fact (models.project_end)
# =========================================================================== #
def test_TC_5131_the_latest_open_due_is_the_plan_finish(tmp_path):
    """LLR-5011.1: F → Portal 2026-01-12, Signals 2026-01-11, Refresh 2026-01-10."""
    project_end = getattr(_models(), "project_end")
    b = fixture_f(tmp_path / "board.json")
    assert project_end(b, "Portal") == date(2026, 1, 12)
    assert project_end(b, "Signals") == date(2026, 1, 11)
    assert project_end(b, "Refresh") == date(2026, 1, 10)


def test_TC_5132_a_milestones_due_counts_as_open_dated_work(tmp_path):
    """LLR-5011.2: Portal's finish IS the milestone t-ship (01-12), Signals' IS
    the milestone t-lab (01-11) — a max over non-milestone dues reads 01-10."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    ship, lab = b.task_by_id("t-ship"), b.task_by_id("t-lab")
    assert ship.milestone and lab.milestone
    assert project_end(b, "Portal") == m.parse_iso(ship.due_date) == date(2026, 1, 12)
    assert project_end(b, "Signals") == m.parse_iso(lab.due_date) == date(2026, 1, 11)
    plain = [m.parse_iso(t.due_date) for t in b.tasks
             if t.project_id == "Portal" and not t.milestone and m.is_open(b, t)
             and m.parse_iso(t.due_date)]
    assert max(plain) == date(2026, 1, 10) < project_end(b, "Portal")


def test_TC_5133_done_and_archived_work_never_become_the_finish(tmp_path):
    """LLR-5011.3: t-closed (Done, due 01-25) and an archived task (due 01-30)
    do not become Portal's finish."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    b.tasks.append(m.Task(title="Archived", project_id="Portal", phase="Backlog",
                          due_date=_iso(1, 30), archived=True, id="t-archived"))
    closed, archived = b.task_by_id("t-closed"), b.task_by_id("t-archived")
    assert b.is_done(closed) and not closed.archived
    assert archived.archived and not b.is_done(archived)
    assert m.parse_iso(closed.due_date) == date(2026, 1, 25)
    assert m.parse_iso(archived.due_date) == date(2026, 1, 30)
    assert project_end(b, "Portal") == date(2026, 1, 12)


def test_TC_5134_no_open_dated_work_means_no_plan_finish(tmp_path):
    """LLR-5011.4: P4 Empty → None; a project whose only open tasks are
    undated → None."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    assert project_end(b, "Empty") is None
    b.projects.append(m.Project(name="Quiet", color="amber", due_date=_iso(1, 20),
                                id="Quiet"))
    b.tasks.append(m.Task(title="Undated", project_id="Quiet", phase="Backlog",
                          id="t-quiet"))
    assert project_end(b, "Quiet") is None


def test_TC_5135_an_unreadable_due_is_undated(tmp_path):
    """LLR-5011.5: dues `""`, `"not-a-date"`, `"2026-13-40"` (and a non-text due)
    are ignored; the finish reads from the remaining readable dues."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    b.projects.append(m.Project(name="Junk", color="amber", id="Junk"))
    for i, due in enumerate(("", "not-a-date", "2026-13-40")):
        b.tasks.append(m.Task(title=f"Junk {i}", project_id="Junk", phase="Backlog",
                              due_date=due, id=f"t-junk-{i}"))
    b.tasks.append(m.Task(title="Junk non-text", project_id="Junk", phase="Backlog",
                          due_date=20260112, id="t-junk-int"))
    b.tasks.append(m.Task(title="Readable", project_id="Junk", phase="Backlog",
                          due_date=_iso(1, 9), id="t-readable"))
    assert project_end(b, "Junk") == date(2026, 1, 9)
    b.task_by_id("t-readable").archived = True        # only unreadable dues left
    assert project_end(b, "Junk") is None


def test_TC_5136_a_start_without_a_due_contributes_no_due(tmp_path):
    """LLR-5011.6: a start-only task (start 2027-01-01, no due) in Portal leaves
    the finish at 2026-01-12."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    b.tasks.append(m.Task(title="Start only", project_id="Portal", phase="Backlog",
                          start_date="2027-01-01", id="t-start-only"))
    assert m.parse_iso(b.task_by_id("t-start-only").start_date) == date(2027, 1, 1)
    assert b.task_by_id("t-start-only").due_date is None
    assert project_end(b, "Portal") == date(2026, 1, 12)


def test_TC_5137_no_project_id_never_scans_the_inbox(tmp_path):
    """LLR-5011.7: `project_end(board, None)` and `project_end(board,
    "no-such-project")` both return None, even with dated Inbox work on the board."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    b.tasks.append(m.Task(title="Loose", project_id=None, phase="Backlog",
                          due_date=_iso(1, 20), id="t-inbox"))
    assert b.project_by_id(None) is None
    assert m.parse_iso(b.task_by_id("t-inbox").due_date) == date(2026, 1, 20)
    assert project_end(b, None) is None
    assert project_end(b, "no-such-project") is None


def test_TC_5138_a_moved_due_of_none_makes_the_task_undated_after(tmp_path):
    """LLR-5011.8: `moved={"t-ship": (2026-01-19, None)}` → t-ship contributes
    no due, so Portal's finish reads 2026-01-10."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    assert project_end(b, "Portal", moved={"t-ship": (date(2026, 1, 19), None)}) \
        == date(2026, 1, 10)
    # the same move WITH a due is the after-view of TC-5171
    assert project_end(b, "Portal",
                       moved={"t-ship": (date(2026, 1, 19), date(2026, 1, 19))}) \
        == date(2026, 1, 19)


def test_TC_5171_plan_move_records_the_finish_before_and_after(tmp_path):
    """LLR-5015.1: move Portal's t-ship +7d → `project_end_before` 2026-01-12 and
    `project_end_after` 2026-01-19 (the after-view reads the PLAN, not the board)."""
    m = _models()
    b = fixture_f(tmp_path / "board.json")
    plan = m.plan_move(b, "t-ship", 0, 7, m.resolve_mode(b, "t-ship"), TODAY)
    assert plan.project_end_before == date(2026, 1, 12)
    assert plan.project_end_after == date(2026, 1, 19)
    assert m.parse_iso(b.task_by_id("t-ship").due_date) == date(2026, 1, 12), \
        "plan_move writes nothing"


# =========================================================================== #
# HLR-5012 — the gantt span-row text
# =========================================================================== #
@pytest.mark.parametrize("width", [118, 80])
def test_TC_5141_the_span_field_states_the_finish_and_the_chip_column_stays(tmp_path, width):
    """LLR-5012.1: F → the field states `ends Jan 12` / `ends Jan 11` /
    `ends Jan 10`; the span-row chip column is unchanged (R-A2-1)."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    lines = _gantt_lines(b, width)
    _label_w, chip_w, _field_w = v.gantt_columns(v._clamp_width(width))
    for name, head in (("Portal", "ends Jan 12"), ("Signals", "ends Jan 11"),
                       ("Refresh", "ends Jan 10")):
        line = _span_line(lines, name, width)
        assert head in _field_of(line, width), (name, line)
        chip = v._strip(v.gantt_due_chip(b.project_by_id(name).due_date, TODAY, chip_w))
        assert line.endswith(chip), (name, chip, line)


def test_TC_5142_the_date_form_is_ends_mon_d(tmp_path):
    """LLR-5012.2: finish 2026-01-03 → `ends Jan 3`, 2026-01-08 → `ends Jan 8`,
    2026-01-12 → `ends Jan 12` — also for a finish already past (R-E3-11)."""
    assert _plan_finish_text(date(2026, 1, 3), None) == "ends Jan 3 · no due"
    assert _plan_finish_text(date(2026, 1, 8), None) == "ends Jan 8 · no due"
    assert _plan_finish_text(date(2026, 1, 12), None) == "ends Jan 12 · no due"
    # on the painted field: a past finish keeps the date form, never `ends ▲5d`
    b = board_past(tmp_path / "past.json")
    field = _field_of(_span_line(_gantt_lines(b, 118), "Past", 118), 118)
    assert "ends Jan 3" in field, field
    assert "ends ▲" not in field, field


def test_TC_5143_no_finish_draws_no_ends_text_on_the_span_field(tmp_path):
    """LLR-5012.3: P4 Empty's span-row field carries no `ends` text (R-A2-2)."""
    b = fixture_f(tmp_path / "board.json")
    field = _field_of(_span_line(_gantt_lines(b, 118), "Empty", 118), 118)
    assert "ends" not in field, field
    assert "┤" not in field, field


def test_TC_5144_the_gap_clause_says_spare_over_or_on_the_due(tmp_path):
    """LLR-5012.4: Portal `ends Jan 12 · 3 wd spare`, Signals `ends Jan 11 ·
    ▲1 wd over`, a finish equal to its due ` · on the due`.
    Re-baselined under HLR-5124 (incB3)."""
    v = _views()
    assert _plan_finish_text(date(2026, 1, 12), date(2026, 1, 15)) == "ends Jan 12 · 3 wd spare"
    assert _plan_finish_text(date(2026, 1, 11), date(2026, 1, 8)) == "ends Jan 11 · ▲1 wd over"
    assert _plan_finish_text(date(2026, 1, 12), date(2026, 1, 12)) == "ends Jan 12 · on the due"
    b = fixture_f(tmp_path / "board.json")
    lines = _gantt_lines(b, 118)
    assert "ends Jan 12 · 3 wd spare" in _field_of(_span_line(lines, "Portal", 118), 118)
    assert "ends Jan 11 · ▲1 wd over" in _field_of(_span_line(lines, "Signals", 118), 118)
    # the on-the-due arm, painted: the ◆ stays, no ┤ is drawn over it (R-E2-5)
    o = board_on_due(tmp_path / "ondue.json")
    field_w, ax, end, due, cap_c, diamond_c, start, text, head = _placement(o, 118, "OnDue")
    field = _field_of(_span_line(_gantt_lines(o, 118), "OnDue", 118), 118)
    assert end == due == date(2026, 1, 12)
    assert cap_c == diamond_c
    assert field[cap_c] == "◆", field
    assert "┤" not in field, field
    assert field[start:start + len(text)] == text == "ends Jan 12 · on the due", field


def test_TC_5145_no_committed_due_says_no_due(tmp_path):
    """LLR-5012.5: Refresh's field reads `ends Jan 10 · no due` (the exact words)."""
    b = fixture_f(tmp_path / "board.json")
    field = _field_of(_span_line(_gantt_lines(b, 118), "Refresh", 118), 118)
    assert "ends Jan 10 · no due" in field, field
    assert "no committed due" not in field, field


def _assert_placement_law(b, lines, width: int) -> None:
    """LLR-5012.6 on the painted frame: the text starts two cells right of the
    rightmost of the `┤` cap and the `◆` cell, one glyph per cell, never covers
    the today-rule cell or a mark, and sheds the gap clause before the text."""
    for name in ("Portal", "Signals", "Refresh"):
        field_w, ax, end, due, cap_c, diamond_c, start, text, head = \
            _placement(b, width, name)
        field = _field_of(_span_line(lines, name, width), width)
        assert start == max(c for c in (cap_c, diamond_c) if c is not None) + 2
        if _fits(start, text, field_w):
            assert field.count(text) == 1, (name, field)
            assert field.find(text) == start, (name, start, field)
        elif _fits(start, head, field_w):
            assert field.count(head) == 1, (name, field)
            assert field.find(head) == start, (name, start, field)
            assert text not in field, (name, "the gap clause was not shed", field)
        else:
            assert "ends" not in field, (name, "no room for the head", field)
        if "ends" in field:
            at = field.find("ends")
            assert not (at <= ax.tc < at + len(head)), (name, "covers the today rule")
            assert at > cap_c, (name, "covers the cap")
            if diamond_c is not None:
                assert at > diamond_c, (name, "covers the ◆")
        assert all(cell_len(ch) == 1 for ch in field), (name, "one glyph per cell")


@pytest.mark.parametrize("width", [118, 80, 60])
def test_TC_5146_the_text_starts_two_cells_right_of_the_rightmost_mark(tmp_path, width):
    """LLR-5012.6: the text starts two cells right of the rightmost of the `┤`
    cap and the `◆` cell, written one glyph per cell, ending before the field's
    last cell and covering neither the today-rule cell nor a mark; the gap
    clause sheds first, then the whole text. At 118 and 80 (the requirement's
    two widths) the whole text fits; at 60 the clause sheds."""
    b = fixture_f(tmp_path / "board.json")
    _assert_placement_law(b, _gantt_lines(b, width), width)


@pytest.mark.parametrize("width", [70, 50])
def test_TC_5146_the_text_must_end_before_the_fields_last_cell(tmp_path, width):
    """LLR-5012.6's own words: the text "must end before the field's last cell"
    — a text whose LAST cell IS the field's last cell does not fit, so the gap
    clause sheds (70, Signals) and, when the head alone would still end on that
    cell, no text is drawn (50, Portal)."""
    b = fixture_f(tmp_path / "board.json")
    _assert_placement_law(b, _gantt_lines(b, width), width)


def test_TC_5146_the_text_is_shed_when_it_would_cover_the_today_rule(tmp_path):
    """LLR-5012.6 (the today-rule arm): a finish left of the today rule leaves
    no room — no text is drawn and the cap stays."""
    b = board_early(tmp_path / "early.json")
    field_w, ax, end, due, cap_c, diamond_c, start, text, head = _placement(b, 118, "Early")
    field = _field_of(_span_line(_gantt_lines(b, 118), "Early", 118), 118)
    assert start is not None and start <= ax.tc < start + cell_len(head), \
        (start, ax.tc, head)
    assert field[cap_c] == "┤", field
    assert "ends" not in field, field


def test_TC_5146_place_finish_writes_one_glyph_per_cell_and_sheds(tmp_path):
    """LLR-5012.6 at the pinned seam I-5: `_place_finish(cells, text, cap_c,
    diamond_c, tc, field_w)` — whole, gap clause shed, all shed, off-window; and
    never a `run:` tone writer (SEC-9)."""
    v = _views()
    place = getattr(v, "_place_finish")
    text = "ends Jan 12 · 3 wd spare"
    head = "ends Jan 12"

    def blank(n):
        return [(" ", "dim")] * n

    def glyphs(cells):
        return "".join(g for g, _ in cells)

    # whole: two cells right of the rightmost of cap 20 / ◆ 26, inside field_w 60
    out = place(blank(60), text, 20, 26, 12, 60)
    assert glyphs(out)[28:28 + len(text)] == text
    assert glyphs(out)[:28].strip() == "" and glyphs(out)[28 + len(text):].strip() == ""
    assert all(not tone.startswith("run:") for _g, tone in out)

    # no committed due: the start is two cells right of the cap alone
    out = place(blank(60), text, 16, None, 12, 60)
    assert glyphs(out)[18:18 + len(text)] == text

    # the gap clause would cover a non-blank cell → the clause is shed
    cells = blank(60)
    cells[45] = ("◆", "lime")
    out = place(cells, text, 20, 26, 12, 60)
    assert glyphs(out)[28:28 + len(head)] == head
    assert out[45] == ("◆", "lime")
    assert "spare" not in glyphs(out)

    # the head itself would cover a non-blank cell → no text at all
    cells = blank(60)
    cells[30] = ("●", "lime")
    assert glyphs(place(cells, text, 20, 26, 12, 60)) == glyphs(cells)

    # the head would cover the today-rule cell → no text at all
    assert glyphs(place(blank(60), text, 20, 26, 30, 60)) == " " * 60

    # the head would not end before the field's last cell → no text at all
    assert glyphs(place(blank(32), text, 20, 26, 12, 32)) == " " * 32

    # the finish is outside the drawn window (no cap) → no text at all
    assert glyphs(place(blank(60), text, None, 26, 12, 60)) == " " * 60


@pytest.mark.parametrize("width", [118, 80])
def test_TC_5147_every_gantt_line_is_exactly_the_view_width(tmp_path, width):
    """LLR-5012.7: `cell_len` of each line of `render_gantt(…).plain` == width."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    w = v._clamp_width(width)
    lines = _gantt_lines(b, width)
    assert lines
    assert all(cell_len(ln) == w for ln in lines), \
        [(i, cell_len(ln), ln) for i, ln in enumerate(lines) if cell_len(ln) != w]


# =========================================================================== #
# HLR-5013 — the gantt span-row marks
# =========================================================================== #
def test_TC_5151_the_cap_stands_at_the_plan_finish_cell(tmp_path):
    """LLR-5013.1: `┤` at Portal's 01-12 cell and Signals' 01-11 cell (and
    Refresh's 01-10 cell), each inside the drawn window — a project with no
    stored dates of its own still gets its cap."""
    for b, names in ((fixture_f(tmp_path / "board.json"),
                      ("Portal", "Signals", "Refresh")),
                     (board_dateless(tmp_path / "dateless.json"), ("Dateless",))):
        lines = _gantt_lines(b, 118)
        for name in names:
            field_w, ax, end, due, cap_c, diamond_c, start, text, head = \
                _placement(b, 118, name)
            assert 0 <= cap_c < field_w, (name, cap_c, field_w)
            field = _field_of(_span_line(lines, name, 118), 118)
            assert field[cap_c] == "┤", (name, cap_c, field)
            assert field.count("┤") == 1, (name, field)


def test_TC_5152_no_dashed_run_between_the_diamond_and_the_cap(tmp_path):
    """LLR-5013.2: Signals draws NO cell between its `◆` (01-08) and its `┤`
    (01-11); Portal (finish before due) draws no dashed cell anywhere; and no
    span row holds a glyph outside the shipped span vocabulary + the placed text."""
    b = fixture_f(tmp_path / "board.json")
    lines = _gantt_lines(b, 118)
    ground, marks = _ground_and_marks()
    for name in ("Portal", "Signals", "Refresh"):
        field_w, ax, end, due, cap_c, diamond_c, start, text, head = \
            _placement(b, 118, name)
        field = _field_of(_span_line(lines, name, 118), 118)
        if diamond_c is not None and cap_c > diamond_c:        # the overrun
            between = field[diamond_c + 1:cap_c]
            assert all(ch in ground for ch in between), (name, between, field)
        allowed = ground | marks | set(text)
        at = field.find(text)
        for i, ch in enumerate(field):
            if at != -1 and at <= i < at + len(text):
                continue
            assert ch in allowed, (name, i, ch, field)


def test_TC_5153_the_committed_due_diamond_stays_and_is_distinct(tmp_path):
    """LLR-5013.3: the committed-due cell never holds the `┤` cap and the finish
    cell never holds the `◆` — two marks, two cells, never merged."""
    b = fixture_f(tmp_path / "board.json")
    lines = _gantt_lines(b, 118)
    for name in ("Portal", "Signals"):
        field_w, ax, end, due, cap_c, diamond_c, start, text, head = \
            _placement(b, 118, name)
        field = _field_of(_span_line(lines, name, 118), 118)
        assert cap_c != diamond_c, (name, cap_c, diamond_c)
        assert field[cap_c] == "┤", (name, cap_c, field)
        assert field[cap_c] != "◆", (name, "the finish cell must not hold the ◆")
        assert field[diamond_c] != "┤", (name, "the committed due must not hold the cap")


def test_TC_5153_the_committed_due_diamond_is_painted_at_the_committed_due_cell(tmp_path):
    """LLR-5013.3's threshold: `◆` at Portal's 01-15 and at Signals' 01-08. On a
    cell shared by the committed-due `◆` and the progress dot `●` the shipped
    renderer draws `●` (`_gantt_span` writes the dot after the diamond, as at
    base) — R-E4-5: assert the `◆` except where the `●` holds the cell, and the
    `┤` never takes the `◆`'s cell."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    lines = _gantt_lines(b, 118)
    for name in ("Portal", "Signals"):
        field_w, ax, end, due, cap_c, diamond_c, start, text, head = \
            _placement(b, 118, name)
        field = _field_of(_span_line(lines, name, 118), 118)
        assert field[diamond_c] in ("◆", v.PROGRESS_DOT), (name, diamond_c, field)
        assert field[diamond_c] != "┤", (name, "the cap took the ◆'s cell", field)


def test_TC_5154_no_cap_and_no_text_without_a_finish_or_off_window(tmp_path):
    """LLR-5013.4: P4 draws no cap and no run; a finish off-screen right draws
    no `┤` and no field text."""
    b = fixture_f(tmp_path / "board.json")
    empty = _field_of(_span_line(_gantt_lines(b, 118), "Empty", 118), 118)
    assert "┤" not in empty, empty
    assert "ends" not in empty, empty
    far = board_far(tmp_path / "far.json")
    field_w, ax, end, due, cap_c, diamond_c, start, text, head = _placement(far, 118, "Far")
    assert cap_c >= field_w, (cap_c, field_w)                 # the precondition
    field = _field_of(_span_line(_gantt_lines(far, 118), "Far", 118), 118)
    assert "┤" not in field, field
    assert "ends" not in field, field


# =========================================================================== #
# HLR-5014 — the kanban and chain-map band text
# =========================================================================== #
def _kanban_band_lines(b, width: int, height: int = 30) -> dict[str, str]:
    v = _views()
    lines = v.render_kanban(b, False, None, TODAY, width=width, height=height).plain.split("\n")
    out = {}
    for ln in lines:
        if ln.startswith("▐ "):
            for name in ("Portal", "Signals", "Refresh", "Empty", "Quiet"):
                if ln[2:].startswith(name):
                    out[name] = ln
    return out


def _chainmap_band_lines(b, width: int, height: int = 30) -> dict[str, str]:
    v = _views()
    lines = v.render_chainmap(b, False, None, TODAY, width=width,
                              height=height).plain.split("\n")
    out = {}
    for ln in lines:
        if ln.startswith("─▌"):
            for name in ("Portal", "Signals", "Refresh", "Empty", "Quiet"):
                if ln[2:].startswith(name):
                    out[name] = ln
    return out


def _band_facts(b, width: int, name: str):
    """The facts list `band_rule_facts` builds for the named project band."""
    v = _views()
    plan = v.kanban_plan(b, False, None, TODAY, width, 30)
    band = next((x for x in plan.bands if x.name == name), None)
    if band is None:
        return None, None
    return v.band_rule_facts(b, band, TODAY, False, width)


def test_TC_5161_the_kanban_band_states_the_finish_after_the_counts(tmp_path):
    """LLR-5014.1: kanban grouped by project, F → Portal's band carries
    `ends Jan 12 · 3 wd spare`, Signals `ends Jan 11 · ▲1 wd over`, Refresh
    `ends Jan 10 · no due`, right after the count facts and before the shipped
    `project due …` fact. Re-baselined under HLR-5124 (incB3)."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    bands = _kanban_band_lines(b, 118)
    for name, text in (("Portal", "ends Jan 12 · 3 wd spare"),
                       ("Signals", "ends Jan 11 · ▲1 wd over"),
                       ("Refresh", "ends Jan 10 · no due")):
        assert name in bands, (name, sorted(bands))
        line = bands[name]
        assert text in line, (name, line)
        assert line.index("ends") > line.index("open"), (name, line)
        if "project due" in line:
            assert line.index("ends") < line.index("project due"), (name, line)
        facts, _carries = _band_facts(b, 118, name)
        texts = [f[0] for f in facts]
        i_open = next(i for i, t in enumerate(texts) if "open" in t)
        i_ends = next(i for i, t in enumerate(texts) if text in t)
        assert i_open < i_ends, (name, texts)
        if any("project due" in t for t in texts):
            i_due = next(i for i, t in enumerate(texts) if "project due" in t)
            assert i_ends < i_due, (name, texts)
    assert "Empty" not in bands or "ends" not in bands["Empty"]


def test_TC_5161_a_band_without_a_finish_states_no_ends_fact(tmp_path):
    """LLR-5014.1 / R-A2-2: a band that IS drawn but whose project has no plan
    finish states no `ends` fact at all."""
    b = board_quiet(tmp_path / "quiet.json")
    bands = _kanban_band_lines(b, 118)
    assert "Quiet" in bands, sorted(bands)
    assert "ends" not in bands["Quiet"], bands["Quiet"]
    facts, _carries = _band_facts(b, 118, "Quiet")
    assert not [f for f in facts if "ends" in f[0]], facts
    chain = _chainmap_band_lines(b, 118)
    assert "Quiet" in chain, sorted(chain)
    assert "ends" not in chain["Quiet"], chain["Quiet"]


def test_TC_5162_the_chainmap_band_states_the_finish_after_the_name(tmp_path):
    """LLR-5014.2: chain map, F → Portal's band carries `ends Jan 12 · 3 wd spare`
    and Refresh's `ends Jan 10 · no due`, right after the band name and before
    the shipped `N linked` fact; P4 states no `ends` fact.
    Re-baselined under HLR-5124 (incB3)."""
    b = fixture_f(tmp_path / "board.json")
    bands = _chainmap_band_lines(b, 118)
    for name, text in (("Portal", "ends Jan 12 · 3 wd spare"),
                       ("Refresh", "ends Jan 10 · no due")):
        assert name in bands, (name, sorted(bands))
        line = bands[name]
        assert text in line, (name, line)
        assert line.index("ends") > line.index(name), (name, line)
        assert line.index("ends") < line.index("linked"), (name, line)
    assert "Empty" in bands, sorted(bands)
    assert "ends" not in bands["Empty"], bands["Empty"]


@pytest.mark.parametrize("width", [118, 80])
def test_TC_5163_every_band_line_is_the_view_width(tmp_path, width):
    """LLR-5014.3, amended under R-E1-1: every band-rule line is exactly the
    view width; the claim that at 118 every band shows its `ends` fact whole
    no longer holds (R-E1-1 makes the `ends` fact the first a band gives up),
    and the kanban `carries a ◆` legend flag stays true for the bands that
    carry a milestone."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    w = v._clamp_width(width)
    for lines in (_kanban_band_lines(b, width), _chainmap_band_lines(b, width)):
        assert lines
        for name, ln in lines.items():
            assert cell_len(ln) == w, (name, cell_len(ln), ln)
    plan = v.kanban_plan(b, False, None, TODAY, width, 30)
    for band in plan.bands:
        facts, carries = v.band_rule_facts(b, band, TODAY, False, width)
        wants = bool(v.band_milestones(b, band.project, TODAY, False))
        assert carries is wants, (band.name, carries, wants)
        if wants:
            assert any("◆" in f[0] for f in facts), (band.name, facts)


# =========================================================================== #
# HLR-5016 — the legend and the name
# =========================================================================== #
FINISH_MEANING = "the plan finish: where the open dated work ends"


def test_TC_5181_the_legend_explains_the_cap(tmp_path):
    """LLR-5016.1: the `?` list gains the `┤` entry — swatch `┤` in `hue`, like
    the shipped committed-due entry, meaning `the plan finish: where the open
    dated work ends` — and the one-line legend names it too."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    entries = v.legend_entries("gantt", b, TODAY, 118, 30)
    caps = [(s, m) for s, m in entries if v._strip(s) == "┤"]
    assert len(caps) == 1, entries
    assert caps[0][1] == FINISH_MEANING, caps
    due_swatch = next(s for s, m in entries if m == "the project's committed due date")
    assert caps[0][0] == due_swatch.replace("◆", "┤"), (caps[0][0], due_swatch)
    # the one-line legend (the frame's spare row) names it as well
    legend = [ln for ln in _gantt_lines(b, 118) if "plan finish" in ln]
    assert len(legend) == 1, _gantt_lines(b, 118)
    assert "┤" in legend[0], legend[0]


def test_TC_5183_no_legend_entry_names_a_mark_the_frame_does_not_draw(tmp_path):
    """LLR-5016.3: the ghost-mark law over F and a bare board — every swatch
    occurs in the painted view — and the `┤` entry is listed exactly when a cap
    is drawn, on a board whose only finish belongs to a project with no stored
    dates of its own too."""
    v = _views()
    for b in (fixture_f(tmp_path / "f.json"), board_bare(tmp_path / "bare.json")):
        painted = v.render_view("gantt", b, False, None, TODAY,
                                width=118, height=30).plain
        for swatch, meaning in v.legend_entries("gantt", b, TODAY, 118, 30):
            plain = v._strip(swatch)
            assert any(ch in painted for ch in plain if ch != " "), \
                (plain, meaning)
    for b in (fixture_f(tmp_path / "f2.json"), board_bare(tmp_path / "bare2.json"),
              board_dateless(tmp_path / "dateless.json")):
        painted = v.render_view("gantt", b, False, None, TODAY,
                                width=118, height=30).plain
        entries = v.legend_entries("gantt", b, TODAY, 118, 30)
        caps_listed = [m for s, m in entries if v._strip(s) == "┤"]
        caps_drawn = "┤" in painted
        assert bool(caps_listed) is caps_drawn, (caps_listed, caps_drawn)
        assert bool([ln for ln in painted.split("\n") if "plan finish" in ln]) \
            is caps_drawn, painted
        if caps_listed:
            assert caps_listed == [FINISH_MEANING], caps_listed


async def test_TC_5184_no_forecast_or_predicted_in_the_new_text(tmp_path, frozen):
    """LLR-5016.4: no text this increment adds or changes carries `forecast` or
    `predicted` — the painted surfaces, the legend meanings and the Move toast's
    own text (a real +7d plan_move of Portal's t-ship, R-E5-9) included (the
    report disclaimers are out of scope and are negations)."""
    v = _views()
    m = _models()
    banned = re.compile(r"forecast|predicted", re.I)
    texts = [_plan_finish_text(date(2026, 1, 12), date(2026, 1, 15)),
             _plan_finish_text(date(2026, 1, 11), date(2026, 1, 8)),
             _plan_finish_text(date(2026, 1, 12), None),
             FINISH_MEANING]
    b = fixture_f(tmp_path / "board.json")
    for width in (118, 80):
        texts += _gantt_lines(b, width)
        texts += list(_kanban_band_lines(b, width).values())
        texts += list(_chainmap_band_lines(b, width).values())
    texts += [mm for _s, mm in v.legend_entries("gantt", b, TODAY, 118, 30)]
    # the Move toast's own text (R-E5-9): a real +7d plan_move of Portal's t-ship
    app = _mk_app(_saved(fixture_f(tmp_path / "toast.json")))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app.board
        plan = m.plan_move(board, "t-ship", 0, 7, m.resolve_mode(board, "t-ship"), TODAY)
        texts.append(app._cascade_toast(board.task_by_id("t-ship"), plan, 0))
    for t in texts:
        assert not banned.search(t), t


# =========================================================================== #
# HLR-5015 — the date move states the finish before and after (the app)
# =========================================================================== #
async def test_TC_5172_the_toast_states_ends_before_arrow_after(tmp_path, frozen):
    """LLR-5015.2: move Portal's t-ship +7d → the toast contains
    `ends Jan 12 → Jan 19`."""
    b = fixture_f(tmp_path / "board.json")
    app = _mk_app(_saved(b))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        m = _models()
        board = app.board
        plan = m.plan_move(board, "t-ship", 0, 7, m.resolve_mode(board, "t-ship"), TODAY)
        row = app._cascade_toast(board.task_by_id("t-ship"), plan, 0)
        assert "ends Jan 12 → Jan 19" in row, row


async def test_TC_5173_the_toast_renders_no_due_for_a_missing_finish(tmp_path, frozen):
    """LLR-5015.3: a project that gains a finish → `ends no due → Jan 12`; a move
    that removes the finish → `ends Jan 12 → no due`."""
    m = _models()
    project_end = getattr(m, "project_end")
    # gains a finish: the only open task is undated; +4d from TODAY lands on 01-12
    b = board_quiet(tmp_path / "quiet.json")
    app = _mk_app(_saved(b))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app.board
        plan = m.plan_move(board, "t-quiet", 0, 4, m.resolve_mode(board, "t-quiet"), TODAY)
        assert plan.project_end_before is None
        assert plan.project_end_after == date(2026, 1, 12)
        row = app._cascade_toast(board.task_by_id("t-quiet"), plan, 0)
        assert "ends no due → Jan 12" in row, row

    # removes the finish: the only dated open task is undated after the move
    s = board_solo(tmp_path / "solo.json")
    app2 = _mk_app(_saved(s))
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app2.board
        plan = m.plan_move(board, "t-solo", 0, 7, m.resolve_mode(board, "t-solo"), TODAY)
        assert plan.project_end_before == date(2026, 1, 12)
        plan.moved["t-solo"] = (plan.moved["t-solo"][0], None)     # the I-1 arm
        plan.project_end_after = project_end(board, "Solo", plan.moved)
        assert plan.project_end_after is None
        row = app2._cascade_toast(board.task_by_id("t-solo"), plan, 0)
        assert "ends Jan 12 → no due" in row, row


async def test_TC_5174_the_inbox_move_states_no_ends(tmp_path, frozen):
    """LLR-5015.4: a move of an Inbox task states no `ends` segment."""
    m = _models()
    b = fixture_f(tmp_path / "board.json")
    b.tasks.append(m.Task(title="Loose", project_id=None, phase="Backlog",
                          due_date=_iso(1, 20), id="t-inbox"))
    app = _mk_app(_saved(b))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app.board
        plan = m.plan_move(board, "t-inbox", 0, 1, m.resolve_mode(board, "t-inbox"), TODAY)
        assert board.task_by_id("t-inbox").project_id is None
        row = app._cascade_toast(board.task_by_id("t-inbox"), plan, 0)
        assert "ends" not in row, row


@pytest.mark.parametrize("size", [(118, 30), (80, 24), (60, 20), (40, 20), (30, 20)])
async def test_TC_5175_the_toast_row_never_exceeds_its_width(tmp_path, frozen, size):
    """LLR-5015.5: at a width that forces the ladder down the returned row is
    never wider than the width (the shipped `fit`; the segment may be cut)."""
    m = _models()
    b = fixture_f(tmp_path / "board.json")
    app = _mk_app(_saved(b))
    async with app.run_test(size=size, notifications=True) as pilot:
        await pilot.pause()
        board = app.board
        plan = m.plan_move(board, "t-ship", 0, 7, m.resolve_mode(board, "t-ship"), TODAY)
        assert plan.project_end_before != plan.project_end_after, \
            "the move must carry an `ends` segment for this case to bite"
        row = app._cascade_toast(board.task_by_id("t-ship"), plan, 0)
        assert cell_len(row) <= app.screen.size.width, (cell_len(row), row)
        assert "ends" in row or "…" in row, row


async def test_TC_5176_an_unchanged_finish_states_no_ends(tmp_path, frozen):
    """LLR-5015.6: a move of a task in a project with no dated open work, and a
    move of a task that is not the project's latest due, state no `ends`."""
    m = _models()
    # (a) a project with no dated open work: moving a START leaves no finish
    q = board_quiet(tmp_path / "quiet.json")
    app = _mk_app(_saved(q))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app.board
        plan = m.plan_move(board, "t-quiet", 1, 0, m.resolve_mode(board, "t-quiet"), TODAY)
        assert plan.project_end_before is None and plan.project_end_after is None
        row = app._cascade_toast(board.task_by_id("t-quiet"), plan, 1)
        assert "ends" not in row, row
    # (b) a task that is not the project's latest due
    b = fixture_f(tmp_path / "board.json")
    app2 = _mk_app(_saved(b))
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app2.board
        plan = m.plan_move(board, "t-design", 0, 1, m.resolve_mode(board, "t-design"), TODAY)
        assert plan.project_end_before == plan.project_end_after == date(2026, 1, 12)
        row = app2._cascade_toast(board.task_by_id("t-design"), plan, 0)
        assert "ends" not in row, row


# =========================================================================== #
# the black-box acceptance tests (through keys where the view has them)
# =========================================================================== #
def test_AT_5011_the_fact_over_fixture_F(tmp_path):
    """AT-5011: `project_end` → Portal 2026-01-12 (milestone counted, done and
    archived excluded, start-only excluded), Signals 2026-01-11, Refresh
    2026-01-10, P4 None; unreadable dues ignored."""
    m = _models()
    project_end = getattr(m, "project_end")
    b = fixture_f(tmp_path / "board.json")
    b.tasks.append(m.Task(title="Archived", project_id="Portal", phase="Backlog",
                          due_date=_iso(1, 30), archived=True, id="t-archived"))
    b.tasks.append(m.Task(title="Start only", project_id="Portal", phase="Backlog",
                          start_date="2027-01-01", id="t-start-only"))
    b.tasks.append(m.Task(title="Junk", project_id="Portal", phase="Backlog",
                          due_date="not-a-date", id="t-junk"))
    assert project_end(b, "Portal") == date(2026, 1, 12)
    assert project_end(b, "Signals") == date(2026, 1, 11)
    assert project_end(b, "Refresh") == date(2026, 1, 10)
    assert project_end(b, "Empty") is None


@pytest.mark.parametrize("size", [(118, 30), (80, 24)])
async def test_AT_5012_the_gantt_row_through_keys(tmp_path, frozen, size):
    """AT-5012: the gantt (`3`) at 118x30 and 80x24 — every span field, cap and
    `◆` of fixture F, no dashed run, an off-window finish silent, every line
    exactly the painted width. Re-baselined under HLR-5124 (incB3). At 80 the
    gap clause sheds first (LLR-5012.6), so a field that cannot draw the full
    `ends …` text draws its head alone."""
    v = _views()
    m = _models()
    b = fixture_f(tmp_path / "board.json")
    app = _mk_app(_saved(b))
    async with app.run_test(size=size, notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        lines = _painted(app)
        width = cell_len(lines[0])
        assert all(cell_len(ln) == width for ln in lines), \
            [(i, cell_len(ln)) for i, ln in enumerate(lines) if cell_len(ln) != width]
        ground, marks = _ground_and_marks()
        for name, text in (("Portal", "ends Jan 12 · 3 wd spare"),
                           ("Signals", "ends Jan 11 · ▲1 wd over"),
                           ("Refresh", "ends Jan 10 · no due")):
            field_w, ax, end, due, cap_c, diamond_c, start, law, head = \
                _placement(app.board, width, name)
            field = _field_of(_span_line(lines, name, width), width)
            want = text if text in field else head      # the gap clause sheds first
            assert field.count(want) == 1, (name, field)
            assert field.find(want) == start, (name, start, field)
            assert field[cap_c] == "┤", (name, cap_c, field)
            if diamond_c is not None:
                # R-E4-5: on a cell shared by the committed-due `◆` and the
                # progress dot `●` the shipped renderer draws `●` (base
                # precedence, out of scope) — assert the `◆` except there.
                assert field[diamond_c] in ("◆", _views().PROGRESS_DOT), \
                    (name, diamond_c, field)
                if cap_c > diamond_c:
                    assert all(ch in ground for ch in field[diamond_c + 1:cap_c]), \
                        (name, field)
            allowed = ground | marks | set(text)
            at = field.find(want)
            for i, ch in enumerate(field):
                if at <= i < at + len(want):
                    continue
                assert ch in allowed, (name, i, ch, field)
        empty = _field_of(_span_line(lines, "Empty", width), width)
        assert "ends" not in empty and "┤" not in empty, empty

    far = board_far(tmp_path / "far.json")
    app2 = _mk_app(_saved(far))
    async with app2.run_test(size=size, notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        lines = _painted(app2)
        width = cell_len(lines[0])
        _lw, _cw, field_w, ax = _axis(app2.board, width)
        assert ax.cell(_expected_finish(app2.board, "Far")) >= field_w
        field = _field_of(_span_line(lines, "Far", width), width)
        assert "┤" not in field and "ends" not in field, field


@pytest.mark.parametrize("size", [(118, 30), (80, 24)])
async def test_AT_5013_the_bands_through_keys(tmp_path, frozen, size):
    """AT-5013: the kanban (`4`, grouped by project) and the chain map (`6`) on
    F — every band's `ends` fact, its place in the rule, every band line exactly
    the painted width. Re-baselined under R-E4-4 (R-OWN-1): where a band cannot
    draw its `ends` fact beside its other facts (at 80) the fact is omitted, so
    the `ends` checks hold for every band that draws it; at 118 every band of F
    still draws it. Re-baselined under HLR-5124 (incB3)."""
    b = fixture_f(tmp_path / "board.json")
    app = _mk_app(_saved(b))
    async with app.run_test(size=size, notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        lines = _painted(app)
        width = cell_len(lines[0])
        kanban = {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith("▐ ")}
        for name, text in (("Portal", "ends Jan 12 · 3 wd spare"),
                           ("Signals", "ends Jan 11 · ▲1 wd over"),
                           ("Refresh", "ends Jan 10 · no due")):
            line = next(ln for key, ln in kanban.items() if key.startswith(name))
            assert cell_len(line) == width, (name, line)
            if size[0] == 80 and "ends" not in line:
                continue                      # shed first (R-OWN-1, LLR-5101.1)
            assert text in line, (name, line)
            assert line.index("ends") > line.index("open"), (name, line)
            if "project due" in line:
                assert line.index("ends") < line.index("project due"), (name, line)
        assert not [ln for ln in lines if ln.startswith("▐ Empty") and "ends" in ln]

        await pilot.press("6")
        await pilot.pause()
        lines = _painted(app)
        width = cell_len(lines[0])
        chain = {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith("─▌")}
        for name, text in (("Portal", "ends Jan 12 · 3 wd spare"),
                           ("Signals", "ends Jan 11 · ▲1 wd over"),
                           ("Refresh", "ends Jan 10 · no due")):
            line = next(ln for key, ln in chain.items() if key.startswith(name))
            assert cell_len(line) == width, (name, line)
            if size[0] == 80 and "ends" not in line:
                continue                      # shed first (R-OWN-1, LLR-5101.2)
            assert text in line, (name, line)
            assert line.index("ends") < line.index("linked"), (name, line)
        empty = next((ln for key, ln in chain.items() if key.startswith("Empty")), None)
        assert empty is not None and "ends" not in empty, empty


async def test_AT_5014_the_toast_through_keys(tmp_path, frozen):
    """AT-5014: the Move toast — `+` on Portal's t-ship states
    `ends Jan 12 → Jan 13`; an Inbox move states no `ends`; a move that gives a
    project its first finish states `ends no due → …`; a move that does not
    change the finish states no `ends`; the +7d example
    (`ends Jan 12 → Jan 19`) is driven through the app's own move seat, because
    no key moves more than one day."""
    m = _models()
    b = fixture_f(tmp_path / "board.json")
    b.tasks.append(m.Task(title="Loose", project_id=None, phase="Backlog",
                          due_date=_iso(1, 20), id="t-inbox"))
    app = _mk_app(_saved(b))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        # a move that does not change the finish: t-design is not the latest due
        app.selected_task_id = "t-design"
        app.refresh_view()
        await pilot.pause()
        await pilot.press("+")
        await pilot.pause()
        said = "\n".join(_move_toasts(app))
        assert "ends" not in said, said
        # the Inbox
        app.selected_task_id = "t-inbox"
        app.refresh_view()
        await pilot.pause()
        await pilot.press("+")
        await pilot.pause()
        said = "\n".join(_move_toasts(app))
        assert "ends" not in said, said
        # the +7d example, through the app's own date-move seat
        board = app.board
        assert m.parse_iso(board.task_by_id("t-ship").due_date) == date(2026, 1, 12)
        app._apply_cascade(board.task_by_id("t-ship"), 0, 7)
        await pilot.pause()
        said = "\n".join(_move_toasts(app))
        assert "ends Jan 12 → Jan 19" in said, said

    # a move that gives a project its first finish
    q = board_quiet(tmp_path / "quiet.json")
    app2 = _mk_app(_saved(q))
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app2.selected_task_id = "t-quiet"
        app2.refresh_view()
        await pilot.pause()
        await pilot.press("+")
        await pilot.pause()
        said = "\n".join(_move_toasts(app2))
        after = _expected_finish(app2.board, "Quiet")
        assert after == TODAY + timedelta(days=1), after
        assert f"ends no due → {_md(after)}" in said, said


async def test_AT_5015_the_legend_through_keys(tmp_path, frozen):
    """AT-5015: `?` on the gantt of F — the `┤` entry is painted, no dashed-run
    entry exists, no entry names an absent mark, no meaning addresses the
    reader."""
    v = _views()
    b = fixture_f(tmp_path / "board.json")
    app = _mk_app(_saved(b))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        painted = "\n".join(_painted(app))
        await pilot.press("question_mark")
        for _ in range(3):
            await pilot.pause()
        lines = _help_lines(app)
        hits = [ln for ln in lines if "┤" in ln and FINISH_MEANING in ln]
        assert len(hits) == 1, lines
        assert not [ln for ln in lines if re.search(r"overrun|dashed", ln, re.I)], lines
        banned = re.compile(r"\b(you|your|yours|please|should|must|don't|do not)\b", re.I)
        assert not [ln for ln in lines if banned.search(ln)], lines
        entries = v.legend_entries("gantt", app.board, TODAY, 118, 30)
        for swatch, meaning in entries:
            plain = v._strip(swatch)
            assert any(ch in painted for ch in plain if ch != " "), (plain, meaning)


async def test_AT_5016_the_name_is_plan_finish(tmp_path, frozen):
    """AT-5016: grep the changed surfaces and the toasts for `forecast` /
    `predicted` → 0 hits — the Move toast's own text (a real +7d plan_move,
    R-E5-9) included (the report disclaimers are excluded)."""
    v = _views()
    m = _models()
    project_end = getattr(m, "project_end")
    banned = re.compile(r"forecast|predicted", re.I)
    b = fixture_f(tmp_path / "board.json")
    assert project_end(b, "Portal") == date(2026, 1, 12)
    surfaces = [_plan_finish_text(date(2026, 1, 12), date(2026, 1, 15))]
    for width in (118, 80):
        surfaces += _gantt_lines(b, width)
        surfaces += list(_kanban_band_lines(b, width).values())
        surfaces += list(_chainmap_band_lines(b, width).values())
    surfaces += [s + " " + mm for s, mm in v.legend_entries("gantt", b, TODAY, 118, 30)]
    # the Move toast's own text (R-E5-9): a real +7d plan_move of Portal's t-ship
    app = _mk_app(_saved(fixture_f(tmp_path / "toast.json")))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        board = app.board
        plan = m.plan_move(board, "t-ship", 0, 7, m.resolve_mode(board, "t-ship"), TODAY)
        surfaces.append(app._cascade_toast(board.task_by_id("t-ship"), plan, 0))
    hits = [t for t in surfaces if banned.search(t)]
    assert not hits, hits
