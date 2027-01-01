"""Batch 14, inc14a tests: pure hit-map geometry, board click/double-click/wheel, and clickable KeyBar.

Covers US-6401..US-6402 (LLR-6401.1..LLR-6402.2, TC-8201..TC-8208).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from textual import events

from taskboard import keymap, views
from taskboard.app import TaskboardApp
from taskboard.marks import Mark
from taskboard.modals import TaskDetails, TextPrompt
from taskboard.models import Board, Project, Task


TODAY = date(2026, 12, 18)


def _rich_board(tmp_path: Path) -> tuple[Board, Project, Project, list[Task]]:
    p1 = Project("Alpha", "sky")
    p2 = Project("Beta", "pink")
    t1 = Task("Alpha Backlog", p1.id, "Backlog", "normal",
              start_date="2026-12-14", due_date="2026-12-19", pinned=True)
    t2 = Task("Alpha Doing", p1.id, "Doing", "normal",
              start_date="2026-12-15", due_date="2026-12-20",
              depends_on=[t1.id], pinned=True)
    t3 = Task("Alpha Done", p1.id, "Done", "normal",
              start_date="2026-12-10", due_date="2026-12-12", pinned=True)
    t4 = Task("Beta Backlog", p2.id, "Backlog", "normal",
              start_date="2026-12-14", due_date="2026-12-21", pinned=True)
    t5 = Task("Beta Doing", p2.id, "Doing", "normal",
              start_date="2026-12-16", due_date="2026-12-22", pinned=True)
    m1 = Task("Milestone One", p1.id, "Backlog", "normal",
              due_date="2026-12-19", milestone=True)
    m2 = Task("Milestone Two", p1.id, "Backlog", "normal",
              due_date="2026-12-24", milestone=True)
    tasks = [t1, t2, t3, t4, t5, m1, m2]
    b = Board([p1, p2], tasks, tmp_path / "board.json",
              phases=["Backlog", "Doing", "Review", "Done"])
    b.save()
    return b, p1, p2, tasks


def _staged_board(tmp_path: Path) -> tuple[Board, Project, Task]:
    p = Project("Launch", "sky")
    p.stages = [
        {"id": "s1", "name": "Build", "start": "2026-12-10", "end": "2026-12-18"},
        {"id": "s2", "name": "Verify", "start": "2026-12-19", "end": "2026-12-28"},
    ]
    p.extra["entries"] = [
        {"id": "rb1", "stage": "s1", "kind": "roadblock", "at": "2026-12-12",
         "text": "Staging firewall open", "owner": "ana", "next": "2026-12-15",
         "stakeholders": [], "parent": None, "task_id": None},
    ]
    t1 = Task("Ship API", p.id, "Doing", "normal",
              start_date="2026-12-11", due_date="2026-12-17", stage="s1")
    b = Board([p], [t1], tmp_path / "staged.json",
              phases=["Backlog", "Doing", "Done"])
    b.save()
    return b, p, t1


def _find_span(hit_map: dict, kind: str, target) -> tuple[int, int, int] | None:
    for y, spans in sorted(hit_map.get("rows", {}).items()):
        for x0, x1, k, tgt in spans:
            if k == kind and tgt == target:
                return y, x0, x1
    return None


def test_tc_8201_llr_6401_1_pure_hit_map_across_all_views(tmp_path):
    """TC-8201 (LLR-6401.1): hit_map captures exact multi-column, overlay, focus, milestone, and windowed setup geometry with zero span meta."""
    assert hasattr(views, "hit_at"), "views.hit_at missing"
    b, p1, p2, tasks = _rich_board(tmp_path)
    t1, t2, t3, t4, t5, m1, m2 = tasks

    # 1. Kanban grouped: shared y across col 0 (t1) & col 1 (t2), both rows of card, rail done (t3), and kanban cols schema
    hm_kb: dict = {}
    lm_kb: dict = {}
    frame_kb = views.render_view("kanban", b, False, t1.id, today=TODAY,
                                 width=118, height=30, line_map=lm_kb,
                                 presentation="grouped", hit_map=hm_kb)
    assert all(not getattr(sp.style, "meta", None) for sp in frame_kb.spans)
    assert "kanban" in hm_kb and len(hm_kb["kanban"]["cols"]) >= 4
    assert hm_kb["kanban"]["cols"][-1][3] is True
    s1 = _find_span(hm_kb, "task", t1.id)
    s2 = _find_span(hm_kb, "task", t2.id)
    s3 = _find_span(hm_kb, "task", t3.id)
    assert s1 is not None and s2 is not None and s3 is not None
    assert s1[0] == s2[0] and s1[2] <= s2[1]
    assert views.hit_at(hm_kb, s1[1] + 1, s1[0]) == ("task", t1.id)
    assert views.hit_at(hm_kb, s2[1] + 1, s2[0]) == ("task", t2.id)
    assert views.hit_at(hm_kb, s2[1] + 1, s2[0] + 1) == ("task", t2.id)
    assert views.hit_at(hm_kb, s3[1] + 1, s3[0]) == ("task", t3.id)

    # 1b. Kanban grouped cut band at compact height
    many = list(tasks) + [
        Task(f"Extra Backlog {i}", p1.id, "Backlog", "normal",
             start_date="2026-12-14", due_date="2026-12-22")
        for i in range(6)
    ]
    b_cut = Board([p1, p2], many, tmp_path / "cut.json",
                  phases=["Backlog", "Doing", "Review", "Done"])
    hm_cut: dict = {}
    frame_cut = views.render_view("kanban", b_cut, False, t1.id, today=TODAY,
                                  width=118, height=12, presentation="grouped",
                                  hit_map=hm_cut)
    cut_lines = frame_cut.plain.splitlines()
    s1_cut = _find_span(hm_cut, "task", t1.id)
    assert s1_cut is not None and "Alpha Backlog" in cut_lines[s1_cut[0]]
    cut_more_ys = [y for y, ln in enumerate(cut_lines) if "below" in ln or "more" in ln]
    for cy in cut_more_ys:
        assert views.hit_at(hm_cut, 2, cy) is None

    # 2. Search overlay shifts body rows by +2 while leaving row 0 unshifted; negative shift drops OOB bars and clamps body_y0
    hm_q: dict = {}
    views.render_view("kanban", b, False, t1.id, today=TODAY,
                      width=118, height=30, presentation="grouped",
                      search_query="Alpha", hit_map=hm_q)
    sq = _find_span(hm_q, "task", t1.id)
    assert sq is not None and sq[0] == s1[0] + 2
    hm_shift = {"rows": {0: [(0, 10, "chip", "hdr")], 3: [(0, 10, "task", "a")]},
                "gantt": {"bars": {"a": (3, 10, 20)}},
                "kanban": {"body_y0": 3, "cols": []}}
    views._shift_hit_map(hm_shift, 2, min_y=1)
    assert views.hit_at(hm_shift, 2, 0) == ("chip", "hdr")
    assert views.hit_at(hm_shift, 2, 5) == ("task", "a")
    assert hm_shift["gantt"]["bars"]["a"][0] == 5
    assert hm_shift["kanban"]["body_y0"] == 5
    hm_neg = {"rows": {0: [(0, 5, "chip", "h")], 1: [(0, 5, "task", "a")]},
              "gantt": {"bars": {"a": (1, 10, 20)}},
              "kanban": {"body_y0": 1, "cols": []}}
    views._shift_hit_map(hm_neg, -2, min_y=1)
    assert 1 not in hm_neg["rows"]
    assert "a" not in hm_neg["gantt"]["bars"]
    assert hm_neg["kanban"]["body_y0"] == 0
    hm_bool = {"rows": {}, "kanban": {"body_y0": True, "cols": []}}
    views._shift_hit_map(hm_bool, 2, min_y=0)
    assert hm_bool["kanban"]["body_y0"] is True

    # 3. Kanban lanes & matrix
    hm_kl: dict = {}
    views.render_view("kanban", b, False, t1.id, today=TODAY,
                      width=118, height=30, presentation="lanes", hit_map=hm_kl)
    sl1 = _find_span(hm_kl, "task", t1.id)
    sl2 = _find_span(hm_kl, "task", t2.id)
    assert sl1 is not None and sl2 is not None and sl1[2] <= sl2[1]
    assert "kanban" in hm_kl and hm_kl["kanban"]["cols"][0][3] is False

    hm_km: dict = {}
    views.render_view("kanban", b, False, t1.id, today=TODAY,
                      width=118, height=30, presentation="matrix", hit_map=hm_km)
    assert _find_span(hm_km, "task", t1.id) is not None

    # 4. Swimlanes grid (2 columns on startup), waves (concrete task row alignment), and agenda (line_map=None)
    hm_sg: dict = {}
    views.render_view("swimlanes", b, False, t1.id, today=TODAY,
                      width=118, height=30, lanes_presentation="grid", hit_map=hm_sg)
    g1 = _find_span(hm_sg, "task", t1.id)
    g4 = _find_span(hm_sg, "task", t4.id)
    assert g1 is not None and g4 is not None
    assert g1[0] == g4[0] and g1[2] <= g4[1]
    assert views.hit_at(hm_sg, g4[1] + 2, g4[0]) == ("task", t4.id)

    hm_sw: dict = {}
    frame_sw = views.render_view("swimlanes", b, False, t1.id, today=TODAY,
                                 width=118, height=30, lanes_presentation="waves",
                                 hit_map=hm_sw)
    sw4 = _find_span(hm_sw, "task", t4.id)
    assert sw4 is not None
    assert "Beta Backlog" in frame_sw.plain.splitlines()[sw4[0]]

    hm_ag: dict = {}
    frame_ag = views.render_view("agenda", b, False, t1.id, today=TODAY,
                                 width=118, height=30, hit_map=hm_ag)
    ag1 = _find_span(hm_ag, "task", t1.id)
    assert ag1 is not None
    assert "Alpha Backlog" in frame_ag.plain.splitlines()[ag1[0]]

    # 5. Classic Gantt: bars schema, shared milestone lane distinct x targets, and milestone-class strip +1 shift
    hm_gt: dict = {}
    views.render_view("gantt", b, False, t1.id, today=TODAY,
                      width=118, height=30, gantt_presentation="tasks", hit_map=hm_gt)
    assert "gantt" in hm_gt and "ax" in hm_gt["gantt"]
    assert t1.id in hm_gt["gantt"]["bars"]
    sm1 = _find_span(hm_gt, "task", m1.id)
    sm2 = _find_span(hm_gt, "task", m2.id)
    assert sm1 is not None and sm2 is not None
    assert sm1[0] == sm2[0] and sm1[1] != sm2[1]
    assert views.hit_at(hm_gt, sm2[1], sm2[0]) == ("task", m2.id)

    b.marks = {"gate": Mark(id="gate", name="Gate", shape="★", colour="cyan")}
    m1.mark = "gate"
    hm_gt_m: dict = {}
    frame_gt_m = views.render_view("gantt", b, False, t1.id, today=TODAY,
                                   width=118, height=30, gantt_presentation="tasks",
                                   hit_map=hm_gt_m)
    gt_t1_y = hm_gt["gantt"]["bars"][t1.id][0]
    gtm_t1_y = hm_gt_m["gantt"]["bars"][t1.id][0]
    assert gtm_t1_y == gt_t1_y + 1
    assert "Alpha Backlog" in frame_gt_m.plain.splitlines()[gtm_t1_y]
    m1.mark = None
    b.marks = {}

    # 6. Stage Gantt: stage, task, entry rows + gantt schema + search overlay +2 shift
    sb, sp, st1 = _staged_board(tmp_path)
    hm_stg: dict = {}
    views.render_view("gantt", sb, False, st1.id, today=TODAY,
                      width=118, height=30, gantt_presentation="stages",
                      stage_sel=("task", st1.id), hit_map=hm_stg)
    stg_t = _find_span(hm_stg, "task", st1.id)
    assert _find_span(hm_stg, "stage", ("stage", sp.id, "s1")) is not None
    assert stg_t is not None
    assert _find_span(hm_stg, "entry", ("entry", sp.id, "rb1")) is not None
    assert "gantt" in hm_stg and st1.id in hm_stg["gantt"]["bars"]

    hm_stg_q: dict = {}
    frame_stg_q = views.render_view("gantt", sb, False, st1.id, today=TODAY,
                                    width=118, height=30, gantt_presentation="stages",
                                    stage_sel=("task", st1.id), search_query="Ship",
                                    hit_map=hm_stg_q)
    stg_tq = _find_span(hm_stg_q, "task", st1.id)
    assert stg_tq is not None and stg_tq[0] == stg_t[0] + 2
    assert "Ship API" in frame_stg_q.plain.splitlines()[stg_tq[0]]
    assert hm_stg_q["gantt"]["bars"][st1.id][0] == hm_stg["gantt"]["bars"][st1.id][0] + 2

    # 7. Focus: all 6 presentations with exact rendered-separator alignment checks
    for pres in ("tiles", "stale", "review", "inspector", "cards", "images"):
        hm_f: dict = {}
        frame_f = views.render_view("focus", b, False, t1.id, today=TODAY,
                                    width=120, height=30, focus_presentation=pres, hit_map=hm_f)
        f_lines = frame_f.plain.splitlines()
        f1 = _find_span(hm_f, "task", t1.id)
        f2 = _find_span(hm_f, "task", t2.id)
        assert f1 is not None and f2 is not None, f"missing focus hits in {pres}"
        if pres in ("tiles", "stale"):
            row0_y = min(f1[0], f2[0])
            row0_spans = hm_f["rows"][row0_y]
            assert len(row0_spans) >= 2 and row0_spans[0][1] <= row0_spans[1][0]
            left_tid = row0_spans[0][3]
            right_tid = row0_spans[1][3]
            phase_y = next(row0_y + r for r in range(11) if "due 2026-12-" in f_lines[row0_y + r])
            phase_ln = f_lines[phase_y]
            due_end = phase_ln.index("due 2026-12-") + len("due 2026-12-19") - 1
            assert views.hit_at(hm_f, due_end, phase_y) == ("task", left_tid)
            right_span = next(sp for sp in hm_f["rows"][phase_y] if sp[3] == right_tid)
            assert phase_ln[right_span[0]] in ("▌", "█")
            assert views.hit_at(hm_f, right_span[0], phase_y) == ("task", right_tid)
        if pres == "stale":
            assert min(f1[0], f2[0]) == 2
        if pres == "inspector":
            bar_x = f_lines[1].index("│")
            assert views.hit_at(hm_f, bar_x, 1) is None
            assert views.hit_at(hm_f, bar_x - 1, 1) is not None
            assert views.hit_at(hm_f, bar_x + 1, 1) == ("task", t1.id)
        if pres == "review":
            for rev_w in (68, 120):
                hm_r: dict = {}
                fr_r = views.render_view("focus", b, False, t1.id, today=TODAY,
                                         width=rev_w, height=30, focus_presentation="review",
                                         hit_map=hm_r)
                r_ln5 = fr_r.plain.splitlines()[5]
                due_end = r_ln5.index("due 2026-12-19") + len("due 2026-12-19") - 1
                assert views.hit_at(hm_r, due_end, 5) == ("task", t1.id)
                rail_spans = [sp for sp in hm_r["rows"][5] if sp[3] != t1.id]
                assert rail_spans
                rx0, rx1, _, rtid = rail_spans[0]
                assert views.hit_at(hm_r, rx0, 5) == ("task", rtid)
                assert views.hit_at(hm_r, rx1 - 1, 5) == ("task", rtid)

    # 8. Chainmap: depth-0 (t1) and depth-1 (t2) occupy distinct horizontal rects + body_h clamping
    hm_cm: dict = {}
    views.render_view("chainmap", b, False, t1.id, today=TODAY,
                      width=118, height=30, hit_map=hm_cm)
    c1 = _find_span(hm_cm, "task", t1.id)
    c2 = _find_span(hm_cm, "task", t2.id)
    assert c1 is not None and c2 is not None and c1[2] <= c2[1]

    hm_cm_s: dict = {}
    frame_cm_s = views.render_view("chainmap", b_cut, False, t1.id, today=TODAY,
                                   width=118, height=8, hit_map=hm_cm_s)
    cm_s_lines = frame_cm_s.plain.splitlines()
    if hm_cm_s.get("rows"):
        assert max(hm_cm_s["rows"]) < len(cm_s_lines)
    for y, ln in enumerate(cm_s_lines):
        if "more ↓" in ln:
            assert views.hit_at(hm_cm_s, 2, y) is None

    # 9. Windowed Setup: visible rows match post-window y and more-markers return None
    setup_state = {
        "enabled": False, "shared_dir": "", "interval_minutes": 30,
        "user_id": None, "projects": [{"id": p1.id, "name": "Alpha", "color": "sky", "shared": False}],
        "roster": [{"id": "u1", "name": "Ana", "hue": "sky"}],
        "calendar": {"countries": ["MX", "US"], "add": [], "drop": [], "counters": "calendar"},
        "cursor_section": 3, "cursor_row": 8,
    }
    hm_set: dict = {}
    txt_set = views.render_setup(setup_state, b, width=118, height=20, hit_map=hm_set)
    plain_lines = txt_set.plain.splitlines()
    for y, ln in enumerate(plain_lines):
        if "↑ more" in ln or "↓ more" in ln or "next off:" in ln:
            assert views.hit_at(hm_set, 4, y) is None, f"phantom hit on {ln!r}"
    cur_y = next(y for y, ln in enumerate(plain_lines) if ln.startswith("> "))
    assert views.hit_at(hm_set, 4, cur_y) == ("setup", (3, 8))


def test_tc_8202_llr_6401_2_hit_at_rejects_malformed_and_oob():
    """TC-8202 (LLR-6401.2): hit_at rejects bools, negative/OOB coordinates, and malformed hit_map safely."""
    assert hasattr(views, "hit_at"), "views.hit_at missing"
    hm = {
        "rows": {
            0: [(0, 20, "task", "t0")],
            1: [(0, 20, "task", "t1")],
            2: [(4, 20, "task", "t2")],
        }
    }
    assert views.hit_at(hm, 4, 2) == ("task", "t2")
    assert views.hit_at(hm, 19, 2) == ("task", "t2")
    assert views.hit_at(hm, 20, 2) is None
    assert views.hit_at(hm, 3, 2) is None
    assert views.hit_at(hm, -1, 2) is None
    assert views.hit_at(hm, 4, -1) is None
    assert views.hit_at(hm, True, 1) is None
    assert views.hit_at(hm, 0, False) is None
    assert views.hit_at(hm, "4", 2) is None
    assert views.hit_at(hm, 10**9, 10**9) is None
    assert views.hit_at(None, 4, 2) is None
    assert views.hit_at("bad", 4, 2) is None
    assert views.hit_at({"rows": "bad"}, 4, 2) is None
    assert views.hit_at({"rows": {2: "bad"}}, 4, 2) is None


async def test_tc_8203_llr_6401_3_left_click_selects_across_views(tmp_path):
    """TC-8203 (LLR-6401.3): left click selects tasks in Kanban/rail/grid/Stage Gantt, stages/entries, and setup rows; ignores empty/non-left."""
    b, p1, p2, tasks = _rich_board(tmp_path)
    t1, t2, t3, t4, t5, *_ = tasks
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        # 1. Startup grid view: right-column click selects Beta task t4
        assert app.view_mode == "swimlanes"
        g4 = _find_span(app._hit_map, "task", t4.id)
        assert g4 is not None
        await pilot.click("#board", offset=(g4[1] + 2, g4[0]))
        await pilot.pause()
        assert app.selected_task_id == t4.id

        # 2. Kanban grouped: click column-1 card t2 and click done rail t3
        await pilot.press("4")
        await pilot.pause()
        s2 = _find_span(app._hit_map, "task", t2.id)
        assert s2 is not None
        await pilot.click("#board", offset=(s2[1] + 2, s2[0] + 1))
        await pilot.pause()
        assert app.selected_task_id == t2.id

        s3 = _find_span(app._hit_map, "task", t3.id)
        assert s3 is not None
        await pilot.click("#board", offset=(s3[1] + 2, s3[0]))
        await pilot.pause()
        assert app.selected_task_id == t3.id

        # Right-click (button 3) does NOT change selection in inc14a
        s1 = _find_span(app._hit_map, "task", t1.id)
        assert s1 is not None
        await pilot.click("#board", offset=(s1[1] + 2, s1[0]), button=3)
        await pilot.pause()
        assert app.selected_task_id == t3.id

        # Empty header click does not crash or alter selection
        await pilot.click("#board", offset=(2, 0))
        await pilot.pause()
        assert app.selected_task_id == t3.id

        # 3. Setup view: single left-click selects a Setup row; malformed setup target returns False safely
        await pilot.press("0")
        await pilot.pause()
        proj_span = _find_span(app._hit_map, "setup", (1, 0))
        assert proj_span is not None
        await pilot.click("#board", offset=(4, proj_span[0]))
        await pilot.pause()
        assert (app._setup_state["cursor_section"], app._setup_state["cursor_row"]) == (1, 0)
        app._hit_map["rows"][99] = [(0, 20, "setup", (True, 0))]
        assert app._board_click(4, 99, chain=1) is False

    # 4. Stage Gantt: clicking task sets stage_sel=("task", tid) + selected_task_id; clicking stage/entry updates stage_sel
    sb, sp, st1 = _staged_board(tmp_path)
    app2 = TaskboardApp(board_path=str(sb.path))
    async with app2.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        st_span = _find_span(app2._hit_map, "stage", ("stage", sp.id, "s2"))
        rb_span = _find_span(app2._hit_map, "entry", ("entry", sp.id, "rb1"))
        tk_span = _find_span(app2._hit_map, "task", st1.id)
        assert st_span and rb_span and tk_span
        await pilot.click("#board", offset=(4, st_span[0]))
        await pilot.pause()
        assert app2.stage_sel == ("stage", sp.id, "s2")
        assert app2.selected_task_id is None
        await pilot.click("#board", offset=(4, rb_span[0]))
        await pilot.pause()
        assert app2.stage_sel == ("entry", sp.id, "rb1")
        await pilot.click("#board", offset=(4, tk_span[0]))
        await pilot.pause()
        assert app2.stage_sel == ("task", st1.id)
        assert app2.selected_task_id == st1.id


async def test_tc_8204_llr_6401_4_double_click_opens_details_and_setup_without_drift(tmp_path):
    """TC-8204 (LLR-6401.4): double-click opens TaskDetails on tasks, ignores stages/entries, opens Setup edit/toggle, and preserves Setup target across recentering."""
    sb, sp, st1 = _staged_board(tmp_path)
    app = TaskboardApp(board_path=str(sb.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        # Double-click on stage row does NOT push TaskDetails
        st_span = _find_span(app._hit_map, "stage", ("stage", sp.id, "s2"))
        assert st_span is not None
        await pilot.click("#board", offset=(4, st_span[0]), times=2)
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.stage_sel == ("stage", sp.id, "s2")

        # Double-click on roadblock entry row does NOT push TaskDetails
        rb_span = _find_span(app._hit_map, "entry", ("entry", sp.id, "rb1"))
        assert rb_span is not None
        await pilot.click("#board", offset=(4, rb_span[0]), times=2)
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app.stage_sel == ("entry", sp.id, "rb1")

        # Double-click on task row opens TaskDetails
        tk_span = _find_span(app._hit_map, "task", st1.id)
        assert tk_span is not None
        await pilot.click("#board", offset=(4, tk_span[0]), times=2)
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        await pilot.press("escape")
        await pilot.pause()
        assert len(app.screen_stack) == 1

        # Setup view: double-click toggle row (0, 0) and edit row (0, 1) -> TextPrompt
        await pilot.press("0")
        await pilot.pause()
        tm_span = _find_span(app._hit_map, "setup", (0, 0))
        assert tm_span is not None
        before_enabled = app._setup_state["enabled"]
        await pilot.click("#board", offset=(4, tm_span[0]), times=2)
        await pilot.pause()
        assert app._setup_state["enabled"] is (not before_enabled)

        folder_span = _find_span(app._hit_map, "setup", (0, 1))
        assert folder_span is not None
        await pilot.click("#board", offset=(4, folder_span[0]), times=2)
        await pilot.pause()
        assert isinstance(app.screen, TextPrompt)
        await pilot.press("escape")
        await pilot.pause()

    # Compact Setup view at 118x18: prove click-1 recenters the window and shifts row y, yet double-click still triggers the original row
    app_compact = TaskboardApp(board_path=str(sb.path))
    async with app_compact.run_test(size=(118, 18)) as pilot:
        await pilot.pause()
        await pilot.press("0")
        await pilot.pause()
        # Cursor at (0, 0): pick "sync every" row (0, 3) near the bottom of the compact window
        target = (0, 3)
        before_span = _find_span(app_compact._hit_map, "setup", target)
        assert before_span is not None
        y0 = before_span[0]
        # Verify single-click genuinely recenters the window and moves target away from y0
        await pilot.click("#board", offset=(4, y0), times=1)
        await pilot.pause()
        after_span = _find_span(app_compact._hit_map, "setup", target)
        assert after_span is not None and after_span[0] != y0
        assert views.hit_at(app_compact._hit_map, 4, y0) != ("setup", target)

        # Reset cursor to (0, 0), verify target sits at y0 again, then double-click (4, y0):
        # _last_click must preserve (1, 0) and open TextPrompt("Project name") rather than whatever shifted into y0
        app_compact._setup_state["cursor_section"] = 0
        app_compact._setup_state["cursor_row"] = 0
        app_compact._last_click = None
        app_compact.refresh_view()
        await pilot.pause()
        assert _find_span(app_compact._hit_map, "setup", target)[0] == y0
        await pilot.click("#board", offset=(4, y0), times=2)
        await pilot.pause()
        assert isinstance(app_compact.screen, TextPrompt)
        assert (app_compact._setup_state["cursor_section"],
                app_compact._setup_state["cursor_row"]) == target


async def test_tc_8205_llr_6401_5_wheel_navigates_selectable_views_only(tmp_path):
    """TC-8205 (LLR-6401.5): wheel moves cursor and suppresses native scroll in selectable views while preserving native scroll in flow/standup/people."""
    b, p1, p2, tasks = _rich_board(tmp_path)
    for i in range(25):
        b.tasks.append(Task(f"Agenda Filler {i}", p1.id, "Backlog", "normal",
                            due_date="2026-12-20"))
    b.save()
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 22)) as pilot:
        await pilot.pause()
        calls: list[int] = []
        orig_cursor = app.action_cursor

        def spy_cursor(delta: int):
            calls.append(delta)
            return orig_cursor(delta)

        app.action_cursor = spy_cursor  # type: ignore[method-assign]
        vp = app.query_one("#viewport")

        # Selectable view 1: Kanban
        await pilot.press("4")
        await pilot.pause()
        first = app.selected_task_id
        vp.post_message(events.MouseScrollDown(vp, 10, 8, 0, 1, 0, False, False, False, 10, 8))
        await pilot.pause()
        assert calls == [1]
        assert app.selected_task_id != first
        vp.post_message(events.MouseScrollUp(vp, 10, 8, 0, -1, 0, False, False, False, 10, 8))
        await pilot.pause()
        assert calls == [1, -1]
        assert app.selected_task_id == first

        # Selectable view 2: tall Agenda (proves native scroll suppression: vp.scroll_y stays 0)
        await pilot.press("2")
        await pilot.pause()
        calls.clear()
        vp.scroll_to(y=0, animate=False)
        await pilot.pause()
        vp.post_message(events.MouseScrollDown(vp, 10, 8, 0, 1, 0, False, False, False, 10, 8))
        await pilot.pause()
        assert calls == [1]
        assert vp.scroll_y == 0

        # Selectable views 3 & 4: Gantt and Setup
        for key in ("3", "0"):
            await pilot.press(key)
            await pilot.pause()
            calls.clear()
            vp.post_message(events.MouseScrollDown(vp, 10, 8, 0, 1, 0, False, False, False, 10, 8))
            await pilot.pause()
            assert calls == [1], f"wheel missed in view key {key}"

        # Non-selectable views: Flow (7), Standup (8), People (9) must NOT call action_cursor
        for key in ("7", "8", "9"):
            await pilot.press(key)
            await pilot.pause()
            calls.clear()
            vp.post_message(events.MouseScrollDown(vp, 10, 8, 0, 1, 0, False, False, False, 10, 8))
            await pilot.pause()
            assert calls == [], f"wheel hijacked in non-selectable view key {key}"


async def test_tc_8206_llr_6401_6_board_mouse_blocked_behind_overlays(tmp_path):
    """TC-8206 (LLR-6401.6): board clicks and wheel are ignored behind modals, when-strip, notice tray, and project info drawer."""
    b, p1, p2, tasks = _rich_board(tmp_path)
    t1, t2 = tasks[0], tasks[1]
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(130, 30)) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = t1.id
        app.refresh_view()
        await pilot.pause()
        s2 = _find_span(app._hit_map, "task", t2.id)
        assert s2 is not None

        # 1. Behind open Notice Tray (side-by-side at width 130)
        await pilot.press("y")
        await pilot.pause()
        assert app._tray_open is True
        assert app._board_click(s2[1] + 2, s2[0], chain=2) is False
        assert app._board_wheel(1) is False
        assert app.selected_task_id == t1.id
        assert len(app.screen_stack) == 1
        await pilot.press("escape")
        await pilot.pause()

        # 2. Behind Project Info drawer (D)
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open is True
        assert app._board_click(s2[1] + 2, s2[0], chain=1) is False
        assert app._board_wheel(1) is False
        await pilot.press("escape")
        await pilot.pause()

        # 3. Behind active WhenStrip (d)
        await pilot.press("d")
        await pilot.pause()
        assert app._when_strip is not None
        assert app._board_click(s2[1] + 2, s2[0], chain=1) is False
        assert app._board_wheel(1) is False
        await pilot.press("escape")
        await pilot.pause()

        # 4. Behind TaskDetails modal
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        assert app._board_click(s2[1] + 2, s2[0], chain=1) is False
        assert app._board_wheel(1) is False


def test_tc_8207_llr_6402_1_bar_hit_map_exact_alignment():
    """TC-8207 (LLR-6402.1): bar_hit_map slices match key_bar_plain exactly across widths/views/layers without changing render_key_bar."""
    assert hasattr(keymap, "bar_hit_map"), "keymap.bar_hit_map missing"
    for view in ("kanban", "gantt", "swimlanes", "setup"):
        for layer in ("primary", "more"):
            for width in (60, 80, 118, 160):
                plain = keymap.key_bar_plain(width, view, layer)
                spans = keymap.bar_hit_map(width, view, layer)
                entries, _dropped = keymap.fit_bar(width, view, layer)
                assert len(spans) == len(entries)
                for (x0, x1, key), (show, label) in zip(spans, entries):
                    expected = f"{show} {label}".strip()
                    assert plain[x0:x1] == expected, (view, layer, width, x0, x1, plain[x0:x1], expected)
                    assert key.show == show
                for a, b_span in zip(spans, spans[1:]):
                    assert b_span[0] - a[1] == len(keymap.SEP)


async def test_tc_8208_llr_6402_2_keybar_click_dispatches_and_isolates_modals(tmp_path):
    """TC-8208 (LLR-6402.2): clicking KeyBar adjusts padding, runs action through check_action, ignores gaps/overflow/vpad/right-click, and blocks behind modals."""
    b, *_ = _rich_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        kb = app.query_one("#keybar", keymap.KeyBar)
        spans = keymap.bar_hit_map(kb.content_size.width or kb.size.width, kb.view_mode, kb.bar_layer)
        pad_l = kb.styles.padding.left
        assert pad_l == 1

        # Left padding cell (x=0) is a no-op
        start_view = app.view_mode
        await pilot.click("#keybar", offset=(0, 0))
        await pilot.pause()
        assert app.view_mode == start_view

        # Click '4 Kanban' entry on KeyBar
        k4 = next(sp for sp in spans if sp[2].show == "4")
        await pilot.click("#keybar", offset=(pad_l + k4[0], 0))
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Click gap between first two keys -> no-op
        gap_x = pad_l + spans[0][1]
        await pilot.click("#keybar", offset=(gap_x, 0))
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Right-click on '3 Gantt' -> ignored
        spans_kb = keymap.bar_hit_map(kb.content_size.width or kb.size.width, kb.view_mode, kb.bar_layer)
        k3 = next(sp for sp in spans_kb if sp[2].show == "3")
        await pilot.click("#keybar", offset=(pad_l + k3[0], 0), button=3)
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Vertical padding mismatch (y != padding.top) -> ignored
        ev_vpad = events.Click(kb, pad_l + k3[0], 1, 0, 0, 1, False, False, False, pad_l + k3[0], 29)
        await kb.on_click(ev_vpad)
        await pilot.pause()
        assert app.view_mode == "kanban"

        # Behind open WhenStrip, KeyBar '3 Gantt' is blocked by check_action (run_action honors check_action)
        await pilot.press("d")
        await pilot.pause()
        assert app._when_strip is not None
        await pilot.click("#keybar", offset=(pad_l + k3[0], 0))
        await pilot.pause()
        assert app.view_mode == "kanban"
        await pilot.press("escape")
        await pilot.pause()

        # Behind open TaskDetails modal, clicking KeyBar '3 Gantt' is BLOCKED
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetails)
        ev = events.Click(kb, pad_l + k3[0], 0, 0, 0, 1, False, False, False, pad_l + k3[0], 29)
        await kb.on_click(ev)
        await pilot.pause()
        assert app.view_mode == "kanban"
        assert isinstance(app.screen, TaskDetails)

    # Narrow terminal (width 40): overflow '+N' indicator click is ignored
    app_narrow = TaskboardApp(board_path=str(b.path))
    async with app_narrow.run_test(size=(40, 30)) as pilot:
        await pilot.pause()
        kb_n = app_narrow.query_one("#keybar", keymap.KeyBar)
        w_n = kb_n.content_size.width or kb_n.size.width
        plain_n = keymap.key_bar_plain(w_n, kb_n.view_mode, kb_n.bar_layer)
        assert "+" in plain_n
        plus_x = kb_n.styles.padding.left + plain_n.index("+")
        start_v = app_narrow.view_mode
        await pilot.click("#keybar", offset=(plus_x, 0))
        await pilot.pause()
        assert app_narrow.view_mode == start_v
        assert len(app_narrow.screen_stack) == 1
