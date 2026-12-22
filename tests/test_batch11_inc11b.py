"""Batch 11 inc11B tests — D key seat, subtle `· info` indicators, P list, and app wiring.

Requirements: .dev-flow/2026-12-22-batch-01/inc11B/01-requirements.md
  US-6102 · HLR-6110..6113 · LLR-6110.1..6113.2 · AT-6110..6113 · TC-7850..7858
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from rich.text import Text
from textual.binding import Binding
from textual.widgets import Label

from taskboard import keymap, modals, models, views
from taskboard.app import TaskboardApp
from taskboard.views import HEX, vis


def strip_markup(s: str) -> str:
    return Text.from_markup(s).plain

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-22-batch-01/inc11B/examples/examples.json").read_text(
        encoding="utf-8"
    )
)
TODAY = date(2026, 12, 22)


def _sample_board(tmp_path: Path) -> models.Board:
    tmp_path.mkdir(parents=True, exist_ok=True)
    p_pop = models.Project(
        name="Client Portal", color="violet", id="p-portal",
        start_date="2026-12-01", due_date="2027-01-22",
        notes="Staging deploy Tue/Thu", urls=["https://a.invalid"],
        stages=[
            {"id": "st1", "name": "API & Auth", "start": "2026-12-14",
             "end": "2027-01-08", "state": "active"},
        ],
    )
    p_mig = models.Project(
        name="Mobile Checkout", color="sky", id="p-mobile",
        start_date="2026-12-07", due_date="2027-01-08",
        stages=[
            {"id": "st2", "name": "Payment Flow", "start": "2026-12-21",
             "end": "2027-01-08", "state": "active"},
        ],
    )
    p_empty = models.Project(
        name="Legacy Cleanup", color="lime", id="p-legacy",
        due_date="2027-01-29",
    )
    tasks = [
        models.Task(id="t-p1", project_id="p-portal", title="OAuth flow",
                    phase="Doing", due_date="2026-12-29", stage="st1"),
        models.Task(id="t-p-info", project_id="p-portal", title="INFO",
                    phase="Backlog", notes="Extra info"),
        models.Task(id="t-m-info", project_id="p-mobile", title="INFO",
                    phase="Backlog", notes="Gateway sandbox"),
        models.Task(id="t-l1", project_id="p-legacy", title="Drop v1 queues",
                    phase="Doing", due_date="2027-01-15"),
        models.Task(id="t-inbox", project_id=None, title="Standalone note",
                    phase="Backlog"),
    ]
    b = models.Board(
        [p_pop, p_mig, p_empty], tasks, path=tmp_path / "board.json",
        settings={
            "migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True,
            "calendar": {"weekend": [5, 6], "countries": ["MX", "US"]},
        },
    )
    b.save_atomic()
    return b


# --------------------------------------------------------------------------- #
# HLR-6110 / LLR-6110.1..2 — Key seat D & README
# --------------------------------------------------------------------------- #
def test_tc_7850_keymap_d_seat_position_and_scoping():
    """TC-7850 (LLR-6110.1): D Project info sits right after r Postmortem, bar=False."""
    seat = EXAMPLES["seat"]
    assert len(keymap.KEYMAP) == seat["target_keymap_len"]
    pm_idx = next(i for i, k in enumerate(keymap.KEYMAP) if k.action == "postmortem")
    pi_idx = next(i for i, k in enumerate(keymap.KEYMAP) if k.action == seat["action"])
    assert pi_idx == pm_idx + 1
    row = keymap.KEYMAP[pi_idx]
    assert row.keys == seat["key"]
    assert row.show == seat["show"]
    assert row.label == seat["label"]
    assert row.bar is False
    assert row.views == tuple(seat["views"])
    assert row.also == seat["also"]
    assert row.words == tuple(seat["words"])
    # Never appears on any view's key bar
    for v in keymap.VIEWS:
        assert seat["show"] not in {k.show for k in keymap.bar_keys(v)}
    # Appears on ? Global line in kanban and gantt (after r Postmortem), absent in agenda
    for v in ("kanban", "gantt"):
        g = [f"{k.show} {k.label}" for k in keymap.global_keys(v)]
        assert seat["global_entry"] in g
        assert g.index(seat["global_entry"]) == g.index("r Postmortem") + 1
    assert seat["global_entry"] not in [f"{k.show} {k.label}" for k in keymap.global_keys("agenda")]


def test_tc_7851_readme_documents_d_after_r():
    """TC-7851 (LLR-6110.2): README.md documents `| `D` | Project info |` right after `r`."""
    lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    r_idx = next(i for i, ln in enumerate(lines) if ln.startswith("| `r` | Postmortem |"))
    assert lines[r_idx + 1].startswith("| `D` | Project info |"), lines[r_idx : r_idx + 3]


def test_at_6110_seat_help_palette_and_readme():
    """AT-6110 (HLR-6110): seat contract, Global line, and README alignment."""
    test_tc_7850_keymap_d_seat_position_and_scoping()
    test_tc_7851_readme_documents_d_after_r()


# --------------------------------------------------------------------------- #
# HLR-6111 / LLR-6111.1..3 — Subtle `· info` indicators across Kanban, Gantt, Stage Gantt
# --------------------------------------------------------------------------- #
def test_tc_7852_kanban_band_info_indicator_and_milestone_priority(tmp_path):
    """TC-7852 (LLR-6111.1): Kanban grouped band shows ` · info` when room permits, never drops milestones."""
    ind = EXAMPLES["indicators"]
    # 1. Empty project matches baseline 100% verbatim
    p_empty = models.Project(name="Legacy Cleanup", color="lime", id="p-legacy", due_date="2027-01-29")
    t_empty = models.Task(title="Drop v1 queues", project_id="p-legacy", phase="Doing",
                          id="t-l1", due_date="2027-01-15")
    b_empty = models.Board([p_empty], [t_empty], path=tmp_path / "e.json")
    band_e = views.KanbanBand("Legacy Cleanup", "lime", p_empty, [[t_empty]], [], [], 1, 0)
    facts_e, has_m_e = views.band_rule_facts(b_empty, band_e, TODAY, False, 194)
    assert "".join(f[0] for f in facts_e) == ind["empty_band_plain_194"]
    assert has_m_e is ind["empty_band_has_milestone"]
    assert ind["kanban_token"] not in "".join(f[0] for f in facts_e)

    # 2. Populated project with milestone: wide shows ` · info` AND milestone
    p_pop = models.Project(name="Client Portal", color="violet", id="p-portal",
                           due_date="2027-01-22", notes="Staging access")
    t_ms = models.Task(title="API freeze", project_id="p-portal", phase="Backlog",
                       id="t-ms", due_date="2027-01-06", milestone=True)
    b_pop = models.Board([p_pop], [t_ms], path=tmp_path / "p.json")
    band_p = views.KanbanBand("Client Portal", "violet", p_pop, [[t_ms]], [], [], 1, 0)
    facts_wide, has_m_wide = views.band_rule_facts(b_pop, band_p, TODAY, False, 194)
    plain_wide = "".join(f[0] for f in facts_wide)
    assert has_m_wide is True
    assert ind["kanban_token"] in plain_wide
    assert "API freeze" in plain_wide
    assert sum(vis(f[0]) for f in facts_wide) <= 194
    assert (" · info", "mut") in facts_wide

    # 3. Tight width where bare + milestone fits ONLY without ` · info`: milestone wins, ` · info` sheds!
    bare_facts = views._band_facts(band_p, TODAY, b_pop)
    bare_w = sum(vis(f[0]) for f in bare_facts)
    # Find width where bare + full milestone fits, but +7 cells for ` · info` would shorten/drop it
    tight_w = None
    for cand_w in range(bare_w + 18, bare_w + 55):
        bare_only_run = views.band_milestone_facts(
            views.band_milestones(b_pop, p_pop, TODAY, False),
            cand_w - bare_w - 6, "violet", TODAY, b_pop,
        )
        info_only_run = views.band_milestone_facts(
            views.band_milestones(b_pop, p_pop, TODAY, False),
            cand_w - (bare_w + len(" · info")) - 6, "violet", TODAY, b_pop,
        )
        if bare_only_run and bare_only_run != info_only_run:
            tight_w = cand_w
            break
    assert tight_w is not None
    facts_tight, _ = views.band_rule_facts(b_pop, band_p, TODAY, False, tight_w)
    plain_tight = "".join(f[0] for f in facts_tight)
    assert ind["kanban_token"] not in plain_tight
    assert sum(vis(f[0]) for f in facts_tight) <= tight_w


def test_tc_7853_gantt_group_label_info_bit_and_shedding():
    """TC-7853 (LLR-6111.2): Gantt group label shows dim `info` at wide label_w and sheds first."""
    ind = EXAMPLES["indicators"]
    p_pop = models.Project(name="Portal", color="violet", id="p1", urls=["https://a.invalid"])
    p_empty = models.Project(name="Portal", color="violet", id="p2")
    t1 = models.Task(id="t1", project_id="p1", title="Work", phase="Doing", due_date="2026-12-20")
    g_pop = views.GanttGroup(p_pop, [t1], [], 1, True)
    g_empty = views.GanttGroup(p_empty, [t1], [], 1, True)

    for lw in (30, 26, 20, 14):
        s_pop = views._gantt_group_label(g_pop, lw)
        s_emp = views._gantt_group_label(g_empty, lw)
        assert vis(strip_markup(s_pop)) == lw
        assert vis(strip_markup(s_emp)) == lw
        assert ind["gantt_token"] not in strip_markup(s_emp)

    # At wide label_w=30, populated project displays dim `info` AND late count `▲1`
    wide_plain = strip_markup(views._gantt_group_label(g_pop, 30))
    assert ind["gantt_token"] in wide_plain
    assert "▲1" in wide_plain
    # Below wide threshold (label_w=20), `info` is omitted cleanly
    assert ind["gantt_token"] not in strip_markup(views._gantt_group_label(g_pop, 20))
    # When name + ▲1 + info would be tight at label_w=26, `info` sheds before `▲1`
    p_long = models.Project(name="Very Long Project Name", color="violet", id="p3", notes="hi")
    g_long = views.GanttGroup(p_long, [t1], [], 1, True)
    tight_plain = strip_markup(views._gantt_group_label(g_long, 26))
    assert vis(tight_plain) == 26
    assert "▲1" in tight_plain


def test_tc_7854_stage_gantt_info_indicator_no_truncation(tmp_path):
    """TC-7854 (LLR-6111.3): Stage Gantt shows ` · info` only when it fits without clipping name."""
    ind = EXAMPLES["indicators"]
    b = _sample_board(tmp_path)
    p_long = models.Project(
        name="Super Long Enterprise Project Name", color="lime", id="p-long",
        notes="Notes",
        stages=[{"id": "st3", "name": "Build", "start": "2026-12-14",
                 "end": "2027-01-08", "state": "active"}],
    )
    b.projects.append(p_long)
    b.tasks.append(models.Task(id="t-long", project_id="p-long", title="Task",
                               phase="Doing", stage="st3", due_date="2026-12-30"))
    scope = views._stage_scope(b, None)
    assert scope is not None
    frame, _row_map = views.stage_gantt(b, scope, None, TODAY, 194, 29)
    lines = frame.plain.splitlines()
    for ln in lines:
        assert vis(ln) == 194
    portal_line = next(ln for ln in lines if "▾ Client Portal" in ln)
    mobile_line = next(ln for ln in lines if "▾ Mobile Checkout" in ln)
    long_line = next(ln for ln in lines if "▾ Super Long" in ln)
    assert ind["stage_gantt_token"] in portal_line[:30]
    assert ind["stage_gantt_token"] not in mobile_line[:30]
    assert ind["stage_gantt_token"] not in long_line[:30]


def test_at_6111_subtle_info_indicators_without_clutter(tmp_path):
    """AT-6111 (HLR-6111): Kanban, Gantt, and Stage Gantt indicators with zero clutter."""
    test_tc_7852_kanban_band_info_indicator_and_milestone_priority(tmp_path / "k")
    test_tc_7853_gantt_group_label_info_bit_and_shedding()
    test_tc_7854_stage_gantt_info_indicator_no_truncation(tmp_path / "s")


# --------------------------------------------------------------------------- #
# HLR-6112 / LLR-6112.1..2 — ProjectPicker D binding, title, and row badges
# --------------------------------------------------------------------------- #
def test_tc_7856_project_picker_row_badges(tmp_path):
    """TC-7856 (LLR-6112.2): ProjectPicker._project_line renders `· info`, `· INFO↑`, or clean."""
    b = _sample_board(tmp_path)
    picker = modals.ProjectPicker(b)
    rows = EXAMPLES["picker_rows"]
    t_pop = picker._project_line(b.project_by_id("p-portal"))
    t_mig = picker._project_line(b.project_by_id("p-mobile"))
    t_emp = picker._project_line(b.project_by_id("p-legacy"))
    assert t_pop.plain == rows["populated_with_info_task"]
    assert t_mig.plain == rows["empty_with_info_task"]
    assert t_emp.plain == rows["empty_no_info_task"]
    # Verify exact accent & soon tones on the badge spans
    assert any(s.style == HEX["accent"] for s in t_pop.spans)
    assert any(s.style == HEX["soon"] for s in t_mig.spans)


async def test_tc_7855_project_picker_d_binding_title_and_action(tmp_path):
    """TC-7855 (LLR-6112.1): P binds D, shows `D info` in title, calls open_project_info(from_list=True)."""
    keys = [b.key if isinstance(b, Binding) else b[0] for b in modals.ProjectPicker.BINDINGS]
    assert "D" in keys

    b = _sample_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    calls: list[tuple[str, bool]] = []
    app.open_project_info = lambda pid, from_list=False: calls.append((pid, from_list))

    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("P")
        await pilot.pause()
        assert isinstance(app.screen, modals.ProjectPicker)
        app.screen.query_one("#proj-list").highlighted = 0
        await pilot.pause()
        title = str(app.screen.query_one("#picker-box .modal-title", Label).render())
        assert EXAMPLES["picker_title_snippet"] in title
        await pilot.press("D")
        await pilot.pause()
    assert calls == [("p-portal", True)]


async def test_at_6112_project_picker_d_binding_and_badges(tmp_path):
    """AT-6112 (HLR-6112): ProjectPicker binding, title, and row badges."""
    test_tc_7856_project_picker_row_badges(tmp_path / "r")
    await test_tc_7855_project_picker_d_binding_title_and_action(tmp_path / "a")


# --------------------------------------------------------------------------- #
# HLR-6113 / LLR-6113.1..2 — TaskboardApp dispatch, refusals, and palette_run
# --------------------------------------------------------------------------- #
async def test_tc_7857_app_action_project_info_dispatch_and_refusals(tmp_path):
    """TC-7857 (LLR-6113.1): D dispatches on Kanban/Gantt (focused or selected); refuses Agenda/Inbox."""
    b = _sample_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    calls: list[tuple[str, bool]] = []
    notices: list[tuple[str, str]] = []
    app.open_project_info = lambda pid, from_list=False: calls.append((pid, from_list))
    orig_notify = app.notify

    def _spy_notify(msg, *a, **k):
        notices.append((str(msg), k.get("severity", "information")))
        return orig_notify(msg, *a, **k)

    app.notify = _spy_notify

    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        # 1. Agenda (2) -> refusal warning, no open call
        await pilot.press("2")
        await pilot.pause()
        await pilot.press("D")
        await pilot.pause()
        assert calls == []
        assert any(sev == "warning" and "Kanban" in m for m, sev in notices)

        # 2. Kanban (4) with selected task in p-portal (focused_project_id=None) -> resolves task's project
        notices.clear()
        await pilot.press("4")
        await pilot.pause()
        app.focused_project_id = None
        app.selected_task_id = "t-p1"
        await pilot.press("D")
        await pilot.pause()
        assert calls == [("p-portal", False)]

        # 3. Kanban (4) with focused_project_id='p-mobile' -> focused wins over selected task
        app.focused_project_id = "p-mobile"
        app.selected_task_id = "t-p1"
        await pilot.press("D")
        await pilot.pause()
        assert calls == [("p-portal", False), ("p-mobile", False)]

        # 4. Kanban (4) with Inbox task (project_id=None) & no focus -> refusal warning
        app.focused_project_id = None
        app.selected_task_id = "t-inbox"
        await pilot.press("D")
        await pilot.pause()
        assert len(calls) == 2
        assert any(sev == "warning" for _, sev in notices)

        # 5. Gantt (3) with focused project -> dispatches cleanly
        app.focused_project_id = "p-portal"
        await pilot.press("3")
        await pilot.pause()
        await pilot.press("D")
        await pilot.pause()
        assert calls == [("p-portal", False), ("p-mobile", False), ("p-portal", False)]


async def test_tc_7858_palette_run_project_info_over_project_picker(tmp_path):
    """TC-7858 (LLR-6113.2): palette_run('project_info') over ProjectPicker delegates to P's D."""
    b = _sample_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    calls: list[tuple[str, bool]] = []
    app.open_project_info = lambda pid, from_list=False: calls.append((pid, from_list))

    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("P")
        await pilot.pause()
        assert isinstance(app.screen, modals.ProjectPicker)
        app.screen.query_one("#proj-list").highlighted = 0
        await pilot.pause()
        await app.palette_run("project_info")
        await pilot.pause()
    assert calls == [("p-portal", True)]


async def test_at_6113_app_dispatch_refusal_and_palette_forwarding(tmp_path):
    """AT-6113 (HLR-6113): end-to-end dispatch, refusals, and palette forwarding."""
    await test_tc_7857_app_action_project_info_dispatch_and_refusals(tmp_path / "d")
    await test_tc_7858_palette_run_project_info_over_project_picker(tmp_path / "p")
