"""incG3 — the gantt with stages, its colour rule, the LOG band and the frame at four sizes
(batch 2026-12-17-batch-03 · US-5703).

AT-5721, AT-5722, AT-5723, AT-5728 · HLR-5721, HLR-5722, HLR-5723, HLR-5728 ·
LLR-5721.1-.5, LLR-5722.1-.3, LLR-5723.1-.4, LLR-5728.1-.6 · TC-6381..TC-6391, TC-6407..
TC-6410, TC-6415, TC-6416, TC-6418, TC-6480, TC-6488.

Why it matters: the owner reads his stages on the same axis as the log of what happened
to them, with today as the pivot. A stage that is blocked must read rose as a whole, one
that closed late must show by how much, the log must sit on the very days, and the whole
frame must fit the terminal he works in (196×62, 194×29, 118×30, 80×24) without a row
lost or a line wrapped — and a board without stages must not change by one byte.

Every frame is the one the running `TaskboardApp` delivers to `#board` (`app.run_test`
at the real terminal sizes, the keys pressed as the owner presses them); every expected
value is read from `incG3/examples/examples.json` (`ex`) or computed from it.
"""
from __future__ import annotations

import copy

from rich.cells import cell_len
from rich.text import Text

from stage_gantt_fixture import (FRAME_H, HEXES, SIZES, TODAY, block_at, bg, boot,  # noqa: F401
                                 build, cols, content_rows, fg, field_col, fixture_projects, focus,
                                 frame, frozen, gantt_rows, legend_index, line_of, lines,
                                 make_app, need, no_clipboard, no_stage_projects, open_scope,
                                 press, project_names, rows_map, rule_at, search, section,
                                 shot, stage_record, state, style_at, stripped, to_gantt,
                                 with_mark_either)
from stage_gantt_fixture import ex as _g3_ex


def ex(*path):
    """One committed incG3 expected value (`stage_gantt_fixture.ex`), re-baselined for incR0b
    (R-OWN-9-2, R-E3-B9-3; LLR-5723.3, LLR-5724.2/.4, LLR-5726.2 amended): a silent
    roadblock's LOG lane chip `<W>wd`, its OPEN ROADBLOCKS cell ` NO FOLLOW-UP · <W>wd `
    (21 cells below 100 columns, the title giving the 2) and its THREAD line `· <W>wd` —
    `<W>` its days without follow-up in working days on the fixture boards' own calendar
    (`r0b_fixture.rebase_stage`); every other value as committed."""
    import stage_gantt_fixture as sg
    from r0b_fixture import rebase_stage, settings_calendar
    titles = [e["text"] for ps in sg.PROJECTS.values() for p in ps for e in p["entries"]]
    return rebase_stage(_g3_ex(*path), path, sg.TODAY, settings_calendar(sg._settings()),
                        titles)


PORTAL_HUE = HEXES["blue"]


def _row_index(all_lines, needle, start=0):
    i = line_of(all_lines, needle, start)
    assert i is not None, f"no frame row holds {needle!r}"
    return i


# =========================================================================== #
# HLR-5721 — the gantt with stages, and the shipped gantt without stages
# =========================================================================== #
async def test_TC_6381_LLR_5721_1_head_title_right_and_lens_chip(tmp_path):
    """TC-6381 (LLR-5721.1): the head of each fixture scope carries `headers.<scope>.title`
    (the focus suffix only when one project is focused) and ends with its right summary;
    a lens head holds its chip text."""
    for name in ("project", "board", "lens_acme", "all", "retro"):
        txt, _st = await shot(tmp_path / name, "196x62", name)
        head = lines(txt)[0].rstrip()
        h = ex("headers", name)
        assert h["title"] in head, (name, head)
        if "(focused:" not in h["title"]:
            assert "(focused:" not in head, (name, head)
        assert head.endswith(h["right"]), (name, head)
        if h["chip"] and h["chip"][1] == "lens":
            word, _, rest = h["chip"][0].partition(" · ")
            assert f" {word}  {rest} " in head, (name, head)


async def test_TC_6381_LLR_5721_1_a_part_whose_count_is_0_is_left_out(tmp_path):
    """TC-6381 (LLR-5721.1, E5 mutant ruling F-1): every fixture scope above has a blocked
    stage and a roadblock without follow-up, so none can see the clause "each part omitted
    when its count is 0 except the open count". App móvil focused has neither (no blocked
    task or open roadblock; its one roadblock is resolved): its head's right summary is the
    open count alone, `0 open roadblocks` — no `▲<n> blocked stage` part and no `without
    follow-up` part, while the open count stays even at 0 (1/1)."""
    app = make_app(build(tmp_path / "app"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await to_gantt(pilot)
        await focus(pilot, "p-app")
        head = lines(frame(app))[0].rstrip()
    title = "◆ GANTT · STAGES (focused: App móvil)"
    assert title in head, head
    right = head[head.index(title) + len(title):].strip()
    assert right == "0 open roadblocks", head
    assert "▲" not in head and "blocked stage" not in head, head
    assert "without follow-up" not in head, head


async def test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today(tmp_path):
    """TC-6382 (LLR-5721.2): the axis is fitted to the stages, entries, goals and TODAY
    with a day's margin (32-day past cap for several projects): the ruler's field equals
    the shipped `gantt_month_row`/`gantt_day_row` drawn on the axis `axes.<scope>.<w>`
    (`start`, `k`) — today's rule at `tc`, the goal `◆` at `goal_cells` — for Portal Acme
    at the four widths and `* every board` at 196."""
    from datetime import date as _date
    from taskboard import views
    for name, size in (("project", "196x62"), ("project", "194x29"), ("project", "118x30"),
                       ("project", "80x24"), ("all", "196x62")):
        w = SIZES[size][0]
        label_w, _c, fw = cols(w)
        ax = ex("axes", name, str(w))
        assert ax["w"] == fw
        axis = views.GanttAxis(_date.fromisoformat(ax["start"]), ax["k"], fw, TODAY)
        marks = {cell: ("◆", "blue") for _pid, cell in ax["goal_cells"].items()}
        month = views._strip("".join(views.gantt_month_row(axis, TODAY, marks)))
        day = views._strip("".join(views.gantt_day_row(axis, TODAY, None)[0]))
        txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
        got_m, got_d = lines(txt)[1], lines(txt)[2]
        a, b = label_w + 1, label_w + 1 + fw
        assert got_m[a:b] == month, (name, size, got_m)
        assert got_d[a:b] == day, (name, size, got_d)
        for _pid, cell in ax["goal_cells"].items():
            assert got_m[field_col(w, cell)] == "◆", (name, size)


async def test_TC_6383_LLR_5721_3_project_stage_and_task_rows(tmp_path):
    """TC-6383 (LLR-5721.3): the gantt rows equal `rows.project.<size>` at the four sizes
    and `rows.all.194x29`; the fold-0 block holds 1 project + `counts.project.stages`
    stages + `counts.project.tasks` tasks and its LOG chips sum to `counts.project.entries`."""
    for name, size in (("project", "196x62"), ("project", "194x29"), ("project", "118x30"),
                       ("project", "80x24"), ("all", "194x29")):
        txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
        got = gantt_rows(lines(txt))
        assert got == [r.rstrip() for r in ex("rows", name, size)], (name, size)
    counts = ex("counts", "project")
    assert len(ex("rows", "project", "196x62")) == 1 + counts["stages"] + counts["tasks"]
    txt, _st = await shot(tmp_path / "count", "196x62", "project")
    log = section(lines(txt), "LOG")
    chips = [r.split()[-1] for r in log]
    assert sum(int(c) for c in chips if c.isdigit()) == counts["entries"], log


async def test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte(tmp_path):
    """TC-6384 (LLR-5721.4): a board whose scope holds no staged project draws exactly what
    the shipped `views.render_gantt` draws (plain, styles, row map), with no stage legend
    and no LOG band; with a `/` query the shipped filtered frame and its bar too; and
    `render_view(..., stage_rows=)` leaves its out-dict empty."""
    from taskboard import views
    from taskboard.app import _RENDER_TICK
    for size in ("196x62", "118x30"):
        for query in (None, "pagos"):
            built = build(tmp_path / f"{size}-{query}", no_stage_projects())
            app = make_app(built)
            async with app.run_test(size=SIZES[size]) as pilot:
                await to_gantt(pilot)
                if query:
                    await search(pilot, query)
                got = frame(app)
                bw = app.query_one("#board")
                w = bw.size.width
                h = app.query_one("#viewport").size.height
                lm: dict = {}
                sa, sel = app.show_archived, app.selected_task_id
                if query:
                    fb = views.filtered_board(app.board, query, sa)
                    shipped = views.render_gantt(fb, sa, sel, TODAY, w, max(1, h - 2), lm,
                                                 tick=_RENDER_TICK,
                                                 focus=app.focused_project_id,
                                                 previous=app._gantt_previous)
                    for k in list(lm):
                        lm[k] += 2
                    shipped = views._apply_search_overlay(
                        shipped, query, len(fb.visible_tasks(sa)),
                        len(app.board.visible_tasks(sa)), views._clamp_width(w),
                        app.board.people, app.board.marks)
                else:
                    shipped = views.render_gantt(app.board, sa, sel, TODAY, w, h, lm,
                                                 tick=_RENDER_TICK,
                                                 focus=app.focused_project_id,
                                                 previous=app._gantt_previous)
                assert got.plain == shipped.plain, (size, query)
                assert got.spans == shipped.spans, (size, query)
                assert app._line_map == lm, (size, query)
                assert "◆ GANTT · STAGES" not in got.plain
                assert ex("legend_raw") not in got.plain
                assert rule_at(lines(got), "LOG") is None
                out: dict = {}
                views.render_view("gantt", app.board, sa, sel, today=TODAY, width=w, height=h,
                                  gantt_focus=app.focused_project_id, stage_sel=None,
                                  stage_rows=out, search_query=query)
                assert out == {}, (size, query)


async def test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh(tmp_path):
    """TC-6415 (LLR-5721.4): a board with stages only in Portal Acme, focused (from the
    kanban's `F`) on the stage-less App móvil, draws the shipped frame; a scope that
    becomes staged draws the stage frame on the next refresh without leaving the view."""
    from taskboard import views
    from taskboard.app import _RENDER_TICK
    projects = fixture_projects()
    app_p = projects["dev"][1]
    app_p["stages"], app_p["entries"] = [], []
    for t in app_p["tasks"]:
        t["stage"] = None
    app = make_app(build(tmp_path / "focus", projects))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await boot(pilot)
        await press(pilot, "4")                 # the kanban
        for _ in range(6):                      # the kanban's shipped F cycle
            if app.focused_project_id == "p-app":
                break
            await press(pilot, "F")
        await press(pilot, "3")
        assert app.focused_project_id == "p-app"
        got = frame(app)
        w = app.query_one("#board").size.width
        h = app.query_one("#viewport").size.height
        lm: dict = {}
        shipped = views.render_gantt(app.board, app.show_archived, app.selected_task_id,
                                     TODAY, w, h, lm, tick=_RENDER_TICK, focus="p-app",
                                     previous=app._gantt_previous)
        assert got.plain == shipped.plain
        assert getattr(app, "stage_sel", "<absent>") is None
    # a scope that becomes staged: the next refresh draws the stage frame
    app2 = make_app(build(tmp_path / "late", no_stage_projects()))
    async with app2.run_test(size=SIZES["196x62"]) as pilot:
        await to_gantt(pilot)
        assert "◆ GANTT · STAGES" not in frame(app2).plain
        src = next(p for p in fixture_projects()["dev"] if p["id"] == "p-portal")
        proj = app2.board.project_by_id("p-portal")
        proj.stages = [stage_record(s) for s in src["stages"]]
        for t in src["tasks"]:
            app2.board.task_by_id(t["id"]).stage = t["stage"]
        app2.refresh_view()
        await press(pilot)
        assert "◆ GANTT · STAGES" in lines(frame(app2))[0]


async def test_TC_6480_LLR_5721_5_ruler_and_goal_marks(tmp_path):
    """TC-6480 (LLR-5721.5): the two ruler lines at 196 equal `ruler_project_196`; Portal
    Acme's goal `◆` sits at `axes.project.<w>.goal_cells` at 196, 194, 118 and 80, in its
    project hue."""
    for size in ("196x62", "194x29", "118x30", "80x24"):
        w = SIZES[size][0]
        txt, _st = await shot(tmp_path / size, size, "project")
        if size == "196x62":
            assert stripped(txt)[1:3] == [r.rstrip() for r in ex("ruler_project_196")]
        cell = ex("axes", "project", str(w), "goal_cells", "p-portal")
        col = field_col(w, cell)
        assert lines(txt)[1][col] == "◆", size
        assert fg(style_at(txt, 1, col)) == PORTAL_HUE, size


async def test_AT_5721_HLR_5721_the_stage_gantt_and_the_shipped_fallback(tmp_path):
    """AT-5721 (HLR-5721): Desarrollo in the gantt (`3`) draws the stage head, the ruler
    and `rows.board.196x62`; `F` focuses Portal Acme (`headers.project.title`,
    `rows.project.196x62`); a board without stages keeps the shipped `◆ GANTT` frame."""
    app = make_app(build(tmp_path / "dev"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await to_gantt(pilot)
        txt = frame(app)
        head = lines(txt)[0].rstrip()
        assert ex("headers", "board", "title") in head and head.endswith(
            ex("headers", "board", "right"))
        assert stripped(txt)[1:3] == [r.rstrip() for r in ex("ruler_project_196")]
        assert gantt_rows(lines(txt)) == [r.rstrip() for r in ex("rows", "board", "196x62")]
        await press(pilot, "F")
        txt = frame(app)
        assert ex("headers", "project", "title") in lines(txt)[0]
        assert gantt_rows(lines(txt)) == [r.rstrip() for r in ex("rows", "project", "196x62")]
    txt, st = await shot(tmp_path / "plain", "196x62", "board", projects=no_stage_projects())
    assert "◆ GANTT · STAGES" not in txt.plain and "◆ GANTT" in lines(txt)[0]
    assert st["stage_sel"] is None


# =========================================================================== #
# HLR-5722 — the stage colour rule and the overrun
# =========================================================================== #
async def test_TC_6385_LLR_5722_1_stage_glyph_chip_and_name_tones(tmp_path):
    """TC-6385 (LLR-5722.1): every stage row's glyph, glyph tone, chip tone and name tone
    follow its display state (`stage_info`): done ✓ `done` / chip `done` / name `reached`;
    blocked ▲ `over` / chip `over` / name hue bold; upcoming ○ `dim` / chip `mut`; on track
    ● hue / name bold — Portal Acme, App móvil and Soporte Acme in `* every board`."""
    txt, _st = await shot(tmp_path / "all", "196x62", "all")
    ls = lines(txt)
    hue = {"p-portal": HEXES["blue"], "p-app": HEXES["pink"], "o-acme": HEXES["violet"]}
    checked = 0
    for pid, stages in ex("stage_info").items():
        if pid == "c-q4":
            continue                                   # finished: no gantt row here
        for sid, info in stages.items():
            i = _row_index(ls, f"{info['glyph']} {info['name']}")
            ln = ls[i]
            g = ln.index(info["glyph"])
            assert fg(style_at(txt, i, g)) == info["glyph_tone"], (pid, sid)
            name_st = style_at(txt, i, g + 2)
            done = info["state"] == "done"
            assert fg(name_st) == (HEXES["reached"] if done else hue[pid]), (pid, sid)
            if info["state"] in ("blocked", "on track"):
                assert name_st.bold, (pid, sid)
            chip_col = len(ln.rstrip()) - 1
            chip_tone = fg(style_at(txt, i, chip_col))
            want = (HEXES["done"] if done else HEXES["over"]
                    if info["state"] in ("blocked", "late") else HEXES["mut"])
            assert chip_tone == want, (pid, sid, ln[-10:])
            checked += 1
    assert checked == 8


async def test_TC_6386_LLR_5722_2_stage_bar_cells_tones_clip_and_today(tmp_path):
    """TC-6386 (LLR-5722.2): Portal Acme's blocked `s3` bar runs `┣` at cell 44 to `┫` at
    77 (`stage_cells.project.196.s3`) in `over`, done `s1` in `reached`, upcoming `s4` in
    blue; TODAY's cell 64 on s3 holds the today rule, not `━`; a stage starting before the
    window starts `◂` and one ending after it ends `▸`."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    tones = {"s1": HEXES["reached"], "s3": HEXES["over"], "s4": HEXES["blue"]}
    for sid, tone in tones.items():
        info = ex("stage_info", "p-portal", sid)
        cells = ex("stage_cells", "project", "196", sid)
        i = _row_index(ls, f"{info['glyph']} {info['name']}")
        a, b = field_col(196, cells["start_cell"]), field_col(196, cells["end_cell"])
        assert ls[i][a] == "┣" and ls[i][b] == "┫", (sid, ls[i])
        assert fg(style_at(txt, i, a)) == tone and fg(style_at(txt, i, b)) == tone, sid
        if sid == "s3":
            for c in range(a + 1, b):
                if ls[i][c] == "━":
                    assert fg(style_at(txt, i, c)) == tone
    s3 = _row_index(ls, "▲ Integración")
    tc = field_col(196, ex("axes", "project", "196", "tc"))
    want = [r for r in ex("rows", "project", "196x62") if "Integración" in r][0]
    assert ls[s3][tc] == want[tc] and ls[s3][tc] != "━"
    # clipping: a stage from 2026-10-01 (before the 32-day cap) and one ending in 2036
    projects = fixture_projects()
    app_p = projects["dev"][1]
    app_p["stages"] = [("m0", "Previo", "10-01", "11-30", "done"), app_p["stages"][0],
                       {"id": "m2", "name": "Publicación", "start": "2027-01-04",
                        "end": "2036-01-22", "state": "planned", "closed": None}]
    txt, _st = await shot(tmp_path / "clip", "196x62", "board", projects=projects)
    ls = lines(txt)
    _l, _c, fw = cols(196)
    m0 = _row_index(ls, "Previo")
    assert ls[m0][field_col(196, 0)] == "◂", ls[m0]
    m2 = _row_index(ls, "Publicación")
    assert ls[m2][field_col(196, fw - 1)] == "▸", ls[m2]


async def test_TC_6387_LLR_5722_3_overrun_run_and_close_in_soon(tmp_path):
    """TC-6387 (LLR-5722.3): Campaña Q4's Producción (`q2`) closed after its plan end draws
    its plan bar in `reached` to cell 67, the overrun `┅` in `soon` over cells 68-74 and its
    closing `┫` in `soon` at 75 (`stage_cells.retro.194.q2.overrun_cells`); the row equals
    its `rows.retro.194x29` row."""
    txt, _st = await shot(tmp_path / "r", "194x29", "retro")
    ls = lines(txt)
    i = _row_index(ls, "✓ Producción")
    cells = ex("stage_cells", "retro", "194", "q2")
    end = field_col(194, cells["end_cell"])
    assert ls[i][end] == "┫" and fg(style_at(txt, i, end)) == HEXES["reached"]
    lo, hi = cells["overrun_cells"]
    for c in range(lo, hi):
        col = field_col(194, c)
        assert ls[i][col] == "┅" and fg(style_at(txt, i, col)) == HEXES["soon"], c
    col = field_col(194, hi)
    assert ls[i][col] == "┫" and fg(style_at(txt, i, col)) == HEXES["soon"]
    want = [r for r in ex("rows", "retro", "194x29") if "Producción" in r][0]
    assert ls[i].rstrip() == want.rstrip()


async def test_TC_6416_LLR_5722_3_no_overrun_when_closed_on_or_before_plan(tmp_path):
    """TC-6416 (LLR-5722.3): a done stage closed on its plan end (`q1`) or before it
    (`q3`) draws no `┅`; Producción keeps its overrun."""
    projects = fixture_projects()
    st = projects["com"][0]["stages"]
    st[0] = st[0][:5] + (st[0][3],)                     # q1 closed on its plan end
    st[2] = st[2][:5] + ("11-20",)                      # q3 closed before its plan end
    txt, _s = await shot(tmp_path / "r", "194x29", "retro", projects=projects)
    ls = lines(txt)
    for name in ("Estrategia", "Lanzamiento"):
        i = _row_index(ls, f"✓ {name}")
        assert "┅" not in ls[i], ls[i]
    assert "┅" in ls[_row_index(ls, "✓ Producción")]


async def test_AT_5722_HLR_5722_stage_colour_and_overrun(tmp_path):
    """AT-5722 (HLR-5722): Portal Acme focused: the blocked Integración bar is rose
    (`#f43f5e`) with chip `Dec 23`, done stages grey, Lanzamiento blue; at 194×29 the stage
    rows equal `rows.project.194x29`; Campaña Q4 focused shows the amber overrun."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    i = _row_index(ls, "▲ Integración")
    a = field_col(196, ex("stage_cells", "project", "196", "s3", "start_cell"))
    assert fg(style_at(txt, i, a)) == ex("stage_info", "p-portal", "s3", "tone")
    assert ls[i].rstrip().endswith(ex("rows", "project", "196x62")[7].rstrip()[-6:])
    txt, _st = await shot(tmp_path / "p194", "194x29", "project")
    assert gantt_rows(lines(txt)) == [r.rstrip() for r in ex("rows", "project", "194x29")]
    txt, _st = await shot(tmp_path / "r", "194x29", "retro")
    ls = lines(txt)
    j = _row_index(ls, "✓ Producción")
    lo, _hi = ex("stage_cells", "retro", "194", "q2", "overrun_cells")
    assert fg(style_at(txt, j, field_col(194, lo))) == HEXES["soon"]


# =========================================================================== #
# HLR-5723 — the LOG band on the same axis
# =========================================================================== #
async def test_TC_6388_LLR_5723_1_log_rule_rows_and_lanes(tmp_path):
    """TC-6388 (LLR-5723.1): Portal Acme at 196×62 draws the LOG rule
    `logs.project.196x62.rule` and exactly its 5 rows (no row for Lanzamiento, which has no
    entry); `* every board` at 194×29 draws `logs.all.194x29.rows` (project rows with `▌`)."""
    for name, size in (("project", "196x62"), ("all", "194x29")):
        txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
        ls = lines(txt)
        log = ex("logs", name, size)
        r = rule_at(ls, "LOG")
        assert r is not None and ls[r].rstrip() == log["rule"].rstrip(), (name, size)
        assert section(ls, "LOG") == [x.rstrip() for x in log["rows"]], (name, size)
    assert not [x for x in ex("logs", "project", "196x62", "rows") if "Lanzamiento" in x]


async def test_TC_6389_LLR_5723_2_closed_entry_marks_and_tones(tmp_path):
    """TC-6389 (LLR-5723.2): in Portal Acme's LOG rows a note is `●` in `hd`, a task `+`
    in `sky`, a resolved roadblock `△` `mut` · `─` `reached` · `•` `reached` · `✓` `done`,
    at the example rows' cells; a note on the day a roadblock resolved wins the cell."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    rows = ex("logs", "project", "196x62", "rows")
    start = block_at(ls, rows)
    assert start is not None
    from taskboard.views import HEX
    tone = {"●": HEXES["hd"], "+": HEX["sky"], "△": HEXES["mut"], "─": HEXES["reached"],
            "✓": HEXES["done"]}
    label_w, _c, fw = cols(196)
    for k, row in enumerate(rows[:3]):
        for c in range(fw):
            col = field_col(196, c)
            ch = row[col]
            if ch in tone:
                assert fg(style_at(txt, start + k, col)) == tone[ch], (k, c, ch)
            if ch == "•":
                assert fg(style_at(txt, start + k, col)) == HEXES["reached"], (k, c)
    # a note on the resolution day of e3 (Dec 8) wins over its ✓
    projects = fixture_projects()
    portal = projects["dev"][0]
    portal["entries"].append({"id": "n-same", "stage": "s2", "kind": "note",
                              "at": "2026-12-08", "text": "Nota del mismo día", "owner": None,
                              "next": None, "stakeholders": [], "parent": None,
                              "task_id": None})
    txt2, _s = await shot(tmp_path / "same", "196x62", "project", projects=projects)
    ls2 = lines(txt2)
    d = _row_index(ls2, "  Diseño", rule_at(ls2, "LOG"))
    tick = rows[1].index("✓", label_w + 1)
    assert ls2[d][tick] == "●", ls2[d]


async def test_TC_6390_LLR_5723_3_open_roadblock_lanes(tmp_path):
    """TC-6390 (LLR-5723.3): the silent e4 lane is `logs.project.196x62.rows[3]` (`▲━•…◇┄`
    all `over`, chip `2d` bold `over`) and e6's is `rows[4]` (next `◇` in `ink`, chip
    `open` in `mut`); at 118 and 80 the lane label is cut to `cuts.log_lane_fit_23` /
    `cuts.log_lane_fit_13`."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    rows = ex("logs", "project", "196x62", "rows")
    start = block_at(ls, rows)
    assert start is not None
    _l, _c, fw = cols(196)
    for k, want_next in ((3, HEXES["over"]), (4, HEXES["ink"])):
        row = rows[k]
        for c in range(fw):
            col = field_col(196, c)
            ch = row[col]
            if ch in "▲━•┄":
                assert fg(style_at(txt, start + k, col)) == HEXES["over"], (k, c, ch)
            if ch == "◇":
                assert fg(style_at(txt, start + k, col)) == want_next, (k, c)
        lab = row.index("▲")
        assert fg(style_at(txt, start + k, lab)) == HEXES["over"]
    chip_e4 = len(rows[3].rstrip()) - 1
    st = style_at(txt, start + 3, chip_e4)
    assert fg(st) == HEXES["over"] and st.bold
    assert fg(style_at(txt, start + 4, len(rows[4].rstrip()) - 1)) == HEXES["mut"]
    for size, cut in (("118x30", "log_lane_fit_23"), ("80x24", "log_lane_fit_13")):
        txt, _st = await shot(tmp_path / size, size, "project")
        lane = section(lines(txt), "LOG")[3]
        assert lane == ex("logs", "project", size, "rows")[3].rstrip(), size
        assert ("▲ " + ex("cuts", cut)) in lane, (size, lane)


async def test_TC_6391_LLR_5723_4_entries_outside_the_window(tmp_path):
    """TC-6391 (LLR-5723.4): on Desarrollo (several projects: the window starts at the
    32-day cap), a note dated 2026-10-01 draws no mark but is counted in Portal Acme's
    chip; a resolved roadblock straddling the window edge clips its `─` at cell 0 with no
    `△`; an open roadblock opened before the window draws `━` from cell 0 and no `▲`."""
    projects = fixture_projects()
    portal = projects["dev"][0]

    def e(eid, kind, at, text, **kw):
        base = {"id": eid, "stage": "s1", "kind": kind, "at": at, "text": text,
                "owner": "ana", "next": None, "stakeholders": [], "parent": None,
                "task_id": None}
        base.update(kw)
        return base
    portal["entries"] = [e("n-old", "note", "2026-10-01", "Nota vieja"),
                         e("r-old", "roadblock", "2026-11-01", "Bloqueo viejo",
                           next="2026-11-10"),
                         e("r-old-r", "resolved", "2026-11-20", "Resuelto", parent="r-old"),
                         e("o-old", "roadblock", "2026-11-01", "Abierto desde antes",
                           stage="s3", next="2026-12-20")] + portal["entries"]
    txt, _st = await shot(tmp_path / "b", "196x62", "board", projects=projects)
    ls = lines(txt)
    label_w, _c, _fw = cols(196)
    base_row = ex("logs", "board", "196x62", "rows")[0]
    r = rule_at(ls, "LOG")
    assert r is not None, "no LOG rule"
    i = next(k for k in range(r, len(ls)) if ls[k][:label_w].strip()
             == base_row[:label_w].strip())
    assert ls[i].split()[-1] == str(int(base_row.split()[-1]) + 3), ls[i]
    assert ls[i][field_col(196, 0)] == "─", ls[i]
    assert ls[i].count("△") == base_row.count("△")
    lane = _row_index(ls, "▲ Abierto desde antes", r)
    field = ls[lane][label_w + 1:]
    assert ls[lane][field_col(196, 0)] == "━" and "▲" not in field, ls[lane]


async def test_AT_5723_HLR_5723_the_log_band(tmp_path):
    """AT-5723 (HLR-5723): Portal Acme focused at 196×62 shows the LOG rule and its 5 rows
    (Diseño's resolved life, Integración's `+`, the lanes `2d` and `open`); `* every board`
    at 194×29 matches `logs.all.194x29.rows`."""
    for name, size in (("project", "196x62"), ("all", "194x29")):
        txt, _st = await shot(tmp_path / name, size, name)
        ls = lines(txt)
        r = rule_at(ls, "LOG")
        assert r is not None and ls[r].rstrip() == ex("logs", name, size, "rule").rstrip()
        assert block_at(ls, ex("logs", name, size, "rows")) is not None, (name, size)


# =========================================================================== #
# HLR-5728 — the folds, the lower half and the frame at four sizes
# =========================================================================== #
async def test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order(tmp_path):
    """TC-6407 (LLR-5728.1): Portal Acme chooses fold 1 at 194×29 and fold 3 at 80×24,
    `* every board` fold 4 at 194×29 (rows `rows.*`, counts `folds.*.rows`); at 80×25 (one
    more row of room) fold 2 draws the blocked stage's tasks (`rows_by_fold_sel_s3_80["2"]`
    rows) and, once Descubrimiento is selected, that stage's tasks instead."""
    for name, size in (("project", "194x29"), ("project", "80x24"), ("all", "194x29")):
        txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
        got = gantt_rows(lines(txt))
        assert len(got) == ex("folds", name, size, "rows"), (name, size)
        assert got == [r.rstrip() for r in ex("rows", name, size)], (name, size)
    app = make_app(build(tmp_path / "fold2"))
    async with app.run_test(size=(80, 25)) as pilot:
        await open_scope(pilot, "project")
        got = gantt_rows(lines(frame(app)))
        assert len(got) == ex("rows_by_fold_sel_s3_80", "2"), got
        s3_titles = [t["title"] for t in fixture_projects()["dev"][0]["tasks"]
                     if t["stage"] == "s3"]
        assert all(any(t[:10] in r for r in got) for t in s3_titles), got
        await press(pilot, "down")                       # ↓ from none: Descubrimiento
        assert getattr(app, "stage_sel", None) == ("stage", "p-portal", "s1")
        got = gantt_rows(lines(frame(app)))
        s1_titles = [t["title"] for t in fixture_projects()["dev"][0]["tasks"]
                     if t["stage"] == "s1"]
        assert all(any(t[:10] in r for r in got) for t in s1_titles), got
        assert not any(t[:10] in r for t in s3_titles for r in got), got


async def test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend(tmp_path):
    """TC-6408 (LLR-5728.2): the legend is the last row, `legend.<w>` (`legend_raw` at 196)
    in `dim`; at 194×29 (spare 1) one blank row sits between the gantt and the LOG rule, at
    118×30 (spare 2) one more before the lower half; head < ruler < gantt < LOG < OPEN
    ROADBLOCKS < AHEAD < legend."""
    for size in ("196x62", "194x29", "118x30", "80x24"):
        w = SIZES[size][0]
        txt, _st = await shot(tmp_path / size, size, "project")
        ls = stripped(txt)
        li = legend_index(txt, w)
        assert li is not None and not any(x.strip() for x in ls[li + 1:]), size
        assert fg(style_at(txt, li, 0)) == HEXES["dim"], size
        if size == "196x62":
            assert ls[li] == ex("legend_raw").rstrip()
        log = rule_at(ls, "LOG")
        rb = rule_at(ls, "OPEN ROADBLOCKS")
        ahead = next(i for i, x in enumerate(ls) if x.startswith(" AHEAD"))
        assert 0 < 3 <= log < rb < ahead < li, size
        spare = ex("folds", "project", size, "spare")
        if spare >= 1:
            assert ls[log - 1] == "", size
        if spare >= 2:
            assert ls[rb - 1] == "", size
    assert ex("folds", "project", "194x29", "spare") == 1
    assert ex("folds", "project", "118x30", "spare") == 2


async def test_TC_6418_LLR_5728_3_every_line_exactly_the_width(tmp_path):
    """TC-6418 (LLR-5728.3): every line of the frame of Portal Acme, `* every board` and
    Campaña Q4 at the four sizes is exactly the width in cells; a 400-character roadblock
    title is cut to `literal.long_400_cut_40` at 40 cells and never wraps."""
    for name in ("project", "all", "retro"):
        for size in ("196x62", "194x29", "118x30", "80x24"):
            # the frame's width is the content width the shipped `#viewport` leaves
            # (its scrollbar's cells off when the frame scrolls, LLR-5728.6; E4)
            w = ex("folds", name, size, "content_w")
            scrolls = ex("folds", name, size, "scrolls")
            assert (w < SIZES[size][0]) if scrolls else (w == SIZES[size][0]), (name, size)
            txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
            bad = [(i, cell_len(x)) for i, x in enumerate(lines(txt)) if cell_len(x) != w]
            assert not bad, (name, size, bad[:3])
    projects = fixture_projects()
    portal = projects["dev"][0]
    portal["entries"].append({"id": "e-long", "stage": "s3", "kind": "roadblock",
                              "at": "2026-12-16", "text": "a" * 400, "owner": "luis",
                              "next": "2026-12-21", "stakeholders": [], "parent": None,
                              "task_id": None})
    txt, _st = await shot(tmp_path / "long", "196x62", "project", projects=projects)
    assert any(("▲ " + ex("literal", "long_400_cut_40")) in x for x in lines(txt))
    assert all(cell_len(x) == 196 for x in lines(txt))


async def test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes(tmp_path):
    """TC-6410 (LLR-5728.4): for the five fixture scopes at the four sizes the gantt rows
    equal `rows.<scope>.<size>` (the fold each names), the rows before the legend equal
    `folds.*.frame_rows`, and the frame is the view height unless `folds.*.scrolls`, when
    it keeps all `total_rows`."""
    for name in ("project", "board", "lens_acme", "all", "retro"):
        for size in ("196x62", "194x29", "118x30", "80x24"):
            # the frame's width is the content width the shipped `#viewport` leaves
            # (its scrollbar's cells off when the frame scrolls, LLR-5728.6; E4)
            w = ex("folds", name, size, "content_w")
            f = ex("folds", name, size)
            txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
            got = gantt_rows(lines(txt))
            want = ex("rows", name, size)
            assert len(got) == len(want), (name, size, f["chosen"])
            for g, row in zip(got, want):
                ok = with_mark_either(row, w) if name == "retro" else {row.rstrip()}
                assert g in ok, (name, size, g)
            assert content_rows(txt, w) == f["frame_rows"], (name, size)
            n = len(lines(txt))
            assert n == (f["total_rows"] if f["scrolls"] else FRAME_H[size]), (name, size, n)


async def test_TC_6488_LLR_5728_5_fold_marks(tmp_path):
    """TC-6488 (LLR-5728.5): a folded stage reads ` <N>▸` in `dim` (N its tasks in the
    fold-0 rows) — Portal Acme at 80×24 and its done stages at 194×29 — and at fold 4 a
    project reads ` ✓<D>` in `done` (D its done stages): `* every board` at 194×29."""
    full = ex("rows", "project", "196x62")
    names = {s["name"]: s for s in ex("stage_info", "p-portal").values()}
    count, cur = {}, None
    for r in full[1:]:
        label = r[:cols(196)[0]].strip()
        stage = next((n for n in names if label.endswith(" " + n)), None)
        if stage and label[0] in "✓▲○●":
            cur = stage
            count[cur] = 0
        elif cur:
            count[cur] += 1
    for size, which in (("80x24", list(names)), ("194x29", [n for n, s in names.items()
                                                             if s["state"] == "done"])):
        txt, _st = await shot(tmp_path / size, size, "project")
        ls = lines(txt)
        label_w = cols(SIZES[size][0])[0]
        for n in which:
            mark = f" {count[n]}▸"
            i = next((k for k, x in enumerate(ls)
                      if x[:label_w].lstrip().startswith(f"{names[n]['glyph']} {n[:6]}")
                      and x[:label_w].rstrip().endswith(mark)), None)
            assert i is not None, (size, n, mark)
            col = ls[i][:label_w].rstrip().rindex(mark) + 1
            assert fg(style_at(txt, i, col)) == HEXES["dim"], (size, n)
    txt, _st = await shot(tmp_path / "all", "194x29", "all")
    ls = lines(txt)
    for pid, pname in (("p-portal", "Portal Acme"), ("o-acme", "Soporte Acme")):
        d = sum(1 for s in ex("stage_info", pid).values() if s["state"] == "done")
        i = _row_index(ls, f"▾ {pname}")
        col = ls[i].index(f"✓{d}")
        assert ls[i][col - 1] == " "
        assert fg(style_at(txt, i, col)) == HEXES["done"], pname


async def test_TC_6409_LLR_5728_6_overflow_keeps_every_row_and_scrolls(tmp_path):
    """TC-6409 (LLR-5728.6): `* every board` at 80×24 needs `folds.all.80x24.frame_rows`
    rows before its legend (more than the 21-row view): the delivered Text keeps its 3 OPEN
    ROADBLOCKS rows, its AHEAD line and its finished line; Portal Acme at 80×24 fits in
    `folds.project.80x24.frame_rows` rows plus the legend."""
    f = ex("folds", "all", "80x24")
    assert f["scrolls"] and f["frame_rows"] > FRAME_H["80x24"]
    txt, _st = await shot(tmp_path / "all", "80x24", "all")
    ls = lines(txt)
    assert content_rows(txt, f["content_w"]) == f["frame_rows"]    # scrolls: 80 - scrollbar
    assert block_at(ls, ex("roadblocks", "all", "80x24", "rows")) is not None
    assert ex("ahead", "all", "80x24").rstrip() in [x.rstrip() for x in ls]
    r = ex("retro")
    assert any(x.rstrip() == f"✓ {r['project']} · {r['board']} · finished {r['finished_md']}"
               " · F reads its log back" for x in ls)
    txt, _st = await shot(tmp_path / "p", "80x24", "project")
    assert content_rows(txt, 80) == ex("folds", "project", "80x24", "frame_rows")
    assert len(lines(txt)) == FRAME_H["80x24"]


async def test_AT_5728_HLR_5728_folds_and_frame_at_four_sizes(tmp_path):
    """AT-5728 (HLR-5728): for Portal Acme and `* every board` at the four sizes the chosen
    folds' rows equal `rows`, every line is the width and the legend is the last row; at
    `* every board` 80×24 the 24 rows before the legend are kept and the view scrolls."""
    for name in ("project", "all"):
        for size in ("196x62", "194x29", "118x30", "80x24"):
            # the frame's width is the content width the shipped `#viewport` leaves
            # (its scrollbar's cells off when the frame scrolls, LLR-5728.6; E4)
            w = ex("folds", name, size, "content_w")
            txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
            assert gantt_rows(lines(txt)) == [r.rstrip() for r in ex("rows", name, size)]
            assert all(cell_len(x) == w for x in lines(txt)), (name, size)
            li = legend_index(txt, w)
            assert li is not None and not any(x.strip() for x in lines(txt)[li + 1:])
    assert content_rows(txt, ex("folds", "all", "80x24", "content_w")) == \
        ex("folds", "all", "80x24", "frame_rows")


# =========================================================================== #
# Amended canon (§8 of incG3/01-requirements.md): the clauses no TC above checks
# (added at the E4 mutant pass; amendments that only extend: no RED-on-base run)
# =========================================================================== #
async def test_HLR_107_LLR_102_4_a_selected_task_leaves_the_ruler_unechoed(tmp_path):
    """HLR-107 / LLR-102.4 as amended by incG3: in the stage gantt a selected task puts no
    `⟦━⟧` bracket echo on the day row and no selected-project label on the month row —
    both ruler lines stay `ruler_project_196`, as with nothing selected — and the
    selection reads as the reverse-video title on the task's own row. Why: the owner's
    cue is the row he is on; a second echo on the ruler would point at a task row the
    stage gantt already marks."""
    from stage_gantt_fixture import walk_to
    app = make_app(build(tmp_path / "p"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        tid = ex("stage_move", "back_from_s3", "task")
        assert await walk_to(pilot, ("task", tid))
        assert app.selected_task_id == tid
        txt = frame(app)
        assert stripped(txt)[1:3] == [r.rstrip() for r in ex("ruler_project_196")]
        assert "⟦" not in lines(txt)[2] and "⟧" not in lines(txt)[2]
        row = next(i for i, k in rows_map(app) if k == ("task", tid))
        title = app.board.task_by_id(tid).title
        assert style_at(txt, row, lines(txt)[row].index(title)).reverse


async def test_HLR_209_LLR_209_1_weekend_ground_is_saturday_and_sunday_only(tmp_path):
    """HLR-209 / LLR-209.1 as amended by incG3: at k <= 1 the stage gantt's field shades
    every Saturday and Sunday cell (`ax.weekends()`) and no weekday — a weekday the board's
    calendar names a holiday (a country holiday, a board-added day) keeps the plain ground,
    though the shipped calendar counts it a non-working day. Why: the stage rows hold no
    per-task country, so shading a calendar would claim a rule the stage gantt does not
    apply; only the board-free weekend is drawn."""
    import importlib
    import json
    from datetime import date, timedelta
    models = importlib.import_module("taskboard.models")
    size = "118x30"
    w = ex("folds", "project", size, "content_w")
    ax = ex("axes", "project", str(w))
    assert ax["k"] == 1                       # one day per cell: the cell of day d is d - start
    start = date.fromisoformat(ax["start"])
    built = build(tmp_path / "cal")
    path = built["paths"]["dev"]
    raw = json.loads(path.read_text(encoding="utf-8"))
    monday = TODAY + timedelta(days=7 - TODAY.weekday())
    raw["settings"]["calendar"] = {"weekend": [5, 6], "countries": ["MX"],
                                   "add": [monday.isoformat()]}
    path.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
    cal = models.board_calendar(models.Board.load(path))
    days = [start + timedelta(days=x) for x in range(ax["w"])]
    weekend = [d for d in days if d.weekday() >= 5]
    holiday = [d for d in days if d.weekday() < 5 and not cal.is_workday(d)]
    assert monday in holiday and len(holiday) >= 2, holiday   # board-added + MX's own
    app = make_app(built)
    async with app.run_test(size=SIZES[size], notifications=True) as pilot:
        await open_scope(pilot, "project")
        txt = frame(app)
        i = _row_index(lines(txt), "○ " + ex("stage_info", "p-portal", "s4", "name"))
        ground = {bg(style_at(txt, i, field_col(w, (d - start).days))) for d in weekend}
        assert len(ground) == 1 and None not in ground, ground
        for d in holiday:
            assert bg(style_at(txt, i, field_col(w, (d - start).days))) not in ground, d


def test_LLR_5016_3_the_help_legend_stays_the_shipped_gantt_legend(tmp_path):
    """LLR-5016.3 as amended by incG3: the `?` help's gantt legend is the shipped gantt's
    — the same entries for the fixture board with and without its stages and entries — and
    names none of the stage gantt's LOG vocabulary, which only the pinned one-line legend
    carries (`legend_raw`). Why: the help explains the shipped marks; reading it as the
    stage legend would explain marks the frame never draws."""
    import importlib
    views = importlib.import_module("taskboard.views")
    models = importlib.import_module("taskboard.models")
    staged = models.Board.load(build(tmp_path / "s")["paths"]["dev"])
    plain = models.Board.load(build(tmp_path / "n", no_stage_projects())["paths"]["dev"])
    for size in ("196x62", "118x30"):
        wd, ht = SIZES[size]
        got = views.legend_entries("gantt", staged, TODAY, wd, ht)
        assert got and got == views.legend_entries("gantt", plain, TODAY, wd, ht), size
        meanings = " ".join(m for _s, m in got)
        for word in ("roadblock", "follow-up", "LOG"):
            assert word in ex("legend_raw") and word not in meanings, (size, word)
