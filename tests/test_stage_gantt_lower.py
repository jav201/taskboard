"""incG3 — the lower half of the stage gantt: OPEN ROADBLOCKS, AHEAD, the THREAD, the
scope and the finished project (batch 2026-12-17-batch-03 · US-5703).

AT-5724, AT-5725, AT-5726, AT-5727 · HLR-5724..HLR-5727 · LLR-5724.1-.4, LLR-5725.1-.2,
LLR-5726.1-.5, LLR-5727.1, LLR-5727.3-.6, LLR-5727.10 · TC-6392..TC-6401, TC-6403..TC-6406,
TC-6417, TC-6482, TC-6483, TC-6487.

Why it matters: under the gantt the owner reads whether anyone follows each problem up —
who owns it (or that nobody does: «no owner»), how long it has been open, the
follow-up that was missed and by how many days — what is coming next, and the story of
one roadblock; a finished project reads back as a retrospective. A roadblock left out,
a missed follow-up shown as fine, or a past date shown as ahead, would hide exactly what
the view exists to show.

Every frame is the one the running `TaskboardApp` delivers (`app.run_test` at the real
sizes, the real keys); every expected value is read from `incG3/examples/examples.json`
(`ex`) or computed from it.
"""
from __future__ import annotations

from rich.cells import cell_len
from rich.text import Text

from stage_gantt_fixture import (FRAME_H, HEXES, SIZES, TODAY, as_key, bg, block_at,  # noqa: F401
                                 build, cols, fg, fixture_projects, focus, frame, frozen,
                                 gantt_rows, line_of, lines, make_app, no_clipboard,
                                 open_scope, pick_tag, press, project_names, rows_map,
                                 rule_at, search, section, shot, state, style_at, stripped,
                                 to_gantt, walk_to)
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


def _idx(all_lines, needle, start=0):
    i = line_of(all_lines, needle, start)
    assert i is not None, f"no frame row holds {needle!r}"
    return i


def _thread(all_lines) -> list[str]:
    """The THREAD rule and its lines, up to the first blank row."""
    i = rule_at(all_lines, "THREAD")
    if i is None:
        return []
    out = []
    for ln in all_lines[i:]:
        if not ln.strip():
            break
        out.append(ln.rstrip())
    return out


def _ahead(all_lines) -> str | None:
    return next((x for x in all_lines if x.startswith(" AHEAD")), None)


def _finished_line() -> str:
    r = ex("retro")
    return (f"✓ {r['project']} · {r['board']} · finished {r['finished_md']}"
            " · F reads its log back")


def _entry(eid, kind, stage, at, text, **kw) -> dict:
    out = {"id": eid, "stage": stage, "kind": kind, "at": at, "text": text, "owner": None,
           "next": None, "stakeholders": [], "parent": None, "task_id": None}
    out.update(kw)
    return out


def _set_e4(projects, **fields):
    for e in projects["dev"][0]["entries"]:
        if e["id"] == "e4":
            e.update(fields)
    return projects


# =========================================================================== #
# HLR-5724 — OPEN ROADBLOCKS with owner, age and follow-up
# =========================================================================== #
async def test_TC_6392_LLR_5724_1_rule_order_and_none_open(tmp_path):
    """TC-6392 (LLR-5724.1): Portal Acme's rule is `roadblocks.project.196x62.rule` and its
    rows come in `order` (e4, e6); `* every board` lists o-e2, e4, e6 (silent first by
    descending days, then followed) — read from the row map's entry keys; a scope with no
    open roadblock (App móvil) draws `   none open` in `dim`."""
    app = make_app(build(tmp_path / "p"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await open_scope(pilot, "project")
        ls = lines(frame(app))
        r = rule_at(ls, "OPEN ROADBLOCKS")
        assert r is not None
        assert ls[r].rstrip() == ex("roadblocks", "project", "196x62", "rule").rstrip()
        ents = [k[2] for _i, k in rows_map(app) if k[0] == "entry"]
        assert ents == ex("roadblocks", "project", "196x62", "order")
    app = make_app(build(tmp_path / "all"))
    async with app.run_test(size=SIZES["194x29"]) as pilot:
        await open_scope(pilot, "all")
        ents = [k for _i, k in rows_map(app) if k[0] == "entry"]
        assert [k[2] for k in ents] == ex("roadblocks", "all", "194x29", "order")
        want = [as_key(k) for _i, k in ex("stage_rows", "all", "194x29") if k[0] == "entry"]
        assert ents == want
    app = make_app(build(tmp_path / "none"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await open_scope(pilot, "board")
        await focus(pilot, "p-app")
        txt = frame(app)
        ls = lines(txt)
        r = rule_at(ls, "OPEN ROADBLOCKS")
        assert r is not None and ls[r + 1].rstrip() == "   none open"
        assert fg(style_at(txt, r + 1, 3)) == HEXES["dim"]


async def test_TC_6393_LLR_5724_2_wide_rows_follow_up_cell_and_last_note(tmp_path):
    """TC-6393 (LLR-5724.2): at 196 Portal Acme's rows equal `roadblocks.project.196x62.rows`
    and `* every board`'s `roadblocks.all.196x62.rows` (o-e2 with `no follow-up yet  +Laura
    Méndez`); the title is cut to `cuts.title_fit_40`; `NO FOLLOW-UP · 2d` is bold reverse
    on `over` and ` was Dec 15` is `over`; the title is bold `bright`."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    rows = ex("roadblocks", "project", "196x62", "rows")
    at = block_at(ls, rows)
    assert at is not None
    assert ex("cuts", "title_fit_40") in rows[0]
    e4 = ls[at]
    j = e4.index("NO FOLLOW-UP")
    st = style_at(txt, at, j)
    assert st.bold and (bg(st) == HEXES["over"] or (st.reverse and fg(st) == HEXES["over"]))
    k = e4.index("was ")
    assert fg(style_at(txt, at, k)) == HEXES["over"]
    t = e4.index("El proveedor")
    tst = style_at(txt, at, t)
    assert tst.bold and fg(tst) == HEXES["bright"]
    txt, _st = await shot(tmp_path / "all", "196x62", "all")
    ls = lines(txt)
    rows = ex("roadblocks", "all", "196x62", "rows")
    assert block_at(ls, rows) is not None
    stake = ", ".join(ex("roadblock_fields", "o-e2", "stakeholders"))
    assert ("  +" + stake) in rows[0]


async def test_TC_6394_LLR_5724_3_ownerless_roadblock_sin_responsable(tmp_path):
    """TC-6394 (LLR-5724.3): e4 with no owner is listed at 196/118/80 as
    `ownerless.row_<w>` (`no owner` whole, in `over` bold, the owner column widened
    to 15) and stays counted in the head (`2 open roadblocks`)."""
    for size in ("196x62", "118x30", "80x24"):
        w = SIZES[size][0]
        projects = _set_e4(fixture_projects(), owner=None)
        txt, _st = await shot(tmp_path / size, size, "project", projects=projects)
        ls = lines(txt)
        want = ex("ownerless", f"row_{w}").rstrip()
        i = next((k for k, x in enumerate(ls) if x.rstrip() == want), None)
        assert i is not None, (size, [x.rstrip() for x in ls if "El proveedor" in x])
        col = ls[i].index(ex("ownerless", "owner_text"))
        st = style_at(txt, i, col)
        assert fg(st) == HEXES["over"] and st.bold, size
        # counted in the list at every width; in the head where the shipped header keeps
        # its right summary — at 80 it drops it (R-E4-3), so 80 reads the list alone
        rb = ex("roadblocks", "project", size)
        assert ls[rule_at(ls, "OPEN ROADBLOCKS")].startswith(f"── OPEN ROADBLOCKS {rb['count']}")
        if size != "80x24":
            assert ex("headers", "project", "right").split(" · ")[1] in ls[0]


async def test_TC_6395_LLR_5724_4_narrow_column_sets(tmp_path):
    """TC-6395 (LLR-5724.4): at 118×30 the rows equal `roadblocks.project.118x30.rows`
    (title `cuts.title_fit_26`), at 80×24 `roadblocks.project.80x24.rows` (no where, no
    last note, no ` was` clause); every row is exactly the width."""
    for size in ("118x30", "80x24"):
        w = SIZES[size][0]
        txt, _st = await shot(tmp_path / size, size, "project")
        ls = lines(txt)
        rows = ex("roadblocks", "project", size, "rows")
        at = block_at(ls, rows)
        assert at is not None, size
        for k in range(len(rows)):
            assert cell_len(ls[at + k]) == w, (size, k)
    assert ex("cuts", "title_fit_26") in ex("roadblocks", "project", "118x30", "rows")[0]
    assert " was" not in ex("roadblocks", "project", "80x24", "rows")[0]


async def test_TC_6417_LLR_5724_4_narrow_rows_padded_and_ownerless_80(tmp_path):
    """TC-6417 (LLR-5724.4): `* every board` at 118×30 and 80×24 lists
    `roadblocks.all.<size>.rows`, each padded to exactly the width; the ownerless list's 80
    row is `ownerless.row_80`."""
    for size in ("118x30", "80x24"):
        w = ex("folds", "all", size, "content_w")     # 80x24 scrolls: 80 - scrollbar (E4)
        txt, _st = await shot(tmp_path / size, size, "all")
        ls = lines(txt)
        at = block_at(ls, ex("roadblocks", "all", size, "rows"))
        assert at is not None, size
        assert all(cell_len(ls[at + k]) == w for k in range(3)), size
    projects = _set_e4(fixture_projects(), owner=None)
    txt, _st = await shot(tmp_path / "own80", "80x24", "project", projects=projects)
    assert ex("ownerless", "row_80").rstrip() in stripped(txt)


async def test_AT_5724_HLR_5724_open_roadblocks(tmp_path):
    """AT-5724 (HLR-5724): Portal Acme focused: the rule and rows at 196×62, 118×30 and
    80×24 equal `roadblocks.project.<size>`, every line the width; `* every board` at
    194×29 lists `roadblocks.all.194x29.order`."""
    for size in ("196x62", "118x30", "80x24"):
        txt, _st = await shot(tmp_path / size, size, "project")
        ls = lines(txt)
        assert block_at(ls, ex("roadblocks", "project", size, "rows")) is not None, size
        assert all(cell_len(x) == SIZES[size][0] for x in ls), size
    txt, _st = await shot(tmp_path / "all", "194x29", "all")
    assert block_at(lines(txt), ex("roadblocks", "all", "194x29", "rows")) is not None


# =========================================================================== #
# HLR-5725 — the AHEAD line
# =========================================================================== #
async def test_TC_6396_LLR_5725_1_ahead_events_and_order(tmp_path):
    """TC-6396 (LLR-5725.1): Portal Acme's AHEAD line at 196 is `ahead.project.196x62`,
    `* every board`'s is `ahead.all.196x62` (no event of the finished Campaña Q4); the
    silent e4's missed follow-up appears in neither; the dates are `accent`, `AHEAD` bold
    `bright`."""
    for name in ("project", "all"):
        txt, _st = await shot(tmp_path / name, "196x62", name)
        ls = lines(txt)
        line = _ahead(ls)
        assert line is not None and line.rstrip() == ex("ahead", name, "196x62").rstrip()
        assert ex("roadblock_fields", "e4", "text") not in line
        assert ex("retro", "project") not in line
        i = ls.index(line)
        a = line.index("AHEAD")
        st = style_at(txt, i, a)
        assert st.bold and fg(st) == HEXES["bright"]
        first_date = ex("roadblock_fields", "e6", "words").split("next ", 1)[1]
        assert fg(style_at(txt, i, line.index(first_date))) == HEXES["accent"]


async def test_TC_6397_LLR_5725_2_ahead_fit_and_empty(tmp_path):
    """TC-6397 (LLR-5725.2): the AHEAD line at 118×30 and 80×24 equals
    `ahead.project.<size>` (whole pieces only, no cut mark); at the four widths no piece
    reaches past `width - 1`; a scope whose events are all past reads ` AHEAD ` padded."""
    for size in ("196x62", "194x29", "118x30", "80x24"):
        w = SIZES[size][0]
        txt, _st = await shot(tmp_path / size, size, "project")
        line = _ahead(lines(txt))
        assert line is not None, size
        assert len(line.rstrip()) <= w - 1 and cell_len(line) == w, size
        if size in ("118x30", "80x24"):
            assert line.rstrip() == ex("ahead", "project", size).rstrip(), size
            assert "…" not in line
    projects = fixture_projects()
    projects["dev"].append(dict(
        id="p-old", name="Proyecto viejo", color="amber", tags=[], start="2026-11-01",
        due="2026-11-20", stages=[("x1", "Cierre", "11-01", "11-20", "done")],
        tasks=[dict(id="t-old", title="Pendiente viejo", stage="x1", phase="Doing",
                    s="11-01", e="11-20", prio="normal", blocked=False, milestone=False,
                    people=[])],
        entries=[]))
    app = make_app(build(tmp_path / "past", projects))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await to_gantt(pilot)
        await focus(pilot, "p-old")
        line = _ahead(lines(frame(app)))
        assert line is not None and line.rstrip() == " AHEAD" and cell_len(line) == 196


async def test_AT_5725_HLR_5725_the_ahead_line(tmp_path):
    """AT-5725 (HLR-5725): Portal Acme focused: AHEAD at 196×62, 118×30, 80×24 equals
    `ahead.project.<size>`; `* every board` at 196×62 equals `ahead.all.196x62`."""
    for name, size in (("project", "196x62"), ("project", "118x30"), ("project", "80x24"),
                       ("all", "196x62")):
        txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
        line = _ahead(lines(txt))
        assert line is not None and line.rstrip() == ex("ahead", name, size).rstrip()


# =========================================================================== #
# HLR-5726 — the THREAD of the selected roadblock
# =========================================================================== #
async def test_TC_6398_LLR_5726_1_thread_pick_and_header(tmp_path):
    """TC-6398 (LLR-5726.1): at 196×62 with nothing selected Portal Acme's THREAD is the
    most urgent e4's (`threads.project.196x62.sel_none`), selecting e6 switches it to
    `sel_e6`, and `* every board` picks o-e2 (`threads.all.196x62.sel_none`)."""
    app = make_app(build(tmp_path / "p"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await open_scope(pilot, "project")
        th = _thread(lines(frame(app)))
        assert th[:1] == [ex("threads", "project", "196x62", "sel_none")[0].rstrip()]
        assert await walk_to(pilot, ("entry", "p-portal", "e6"))
        th = _thread(lines(frame(app)))
        assert th == [x.rstrip() for x in ex("threads", "project", "196x62", "sel_e6")]
    txt, _st = await shot(tmp_path / "all", "196x62", "all")
    assert _thread(lines(txt)) == [x.rstrip() for x in ex("threads", "all", "196x62",
                                                           "sel_none")]


async def test_TC_6399_LLR_5726_2_thread_fact_lines(tmp_path):
    """TC-6399 (LLR-5726.2): the selected-none THREAD's fact lines equal
    `threads.project.196x62.sel_none[1:5]` (opened with the owner's email, the two
    follow-ups, the silent line with the SILENT days) in their tones; a resolved roadblock's
    thread (Campaña Q4 read back: its longest one) ends `✓ <resolution>` in `done`."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    want = ex("threads", "project", "196x62", "sel_none")
    th = _thread(ls)
    assert th[1:5] == [x.rstrip() for x in want[1:5]]
    i = rule_at(ls, "THREAD")
    tones = {1: ("▲", HEXES["over"]), 2: ("•", HEXES["over"]), 4: ("◇", HEXES["over"])}
    for k, (glyph, tone) in tones.items():
        assert fg(style_at(txt, i + k, ls[i + k].index(glyph))) == tone, k
    words = ls[i + 4].index("follow-up was due")
    assert fg(style_at(txt, i + 4, words)) == HEXES["over"]
    assert fg(style_at(txt, i + 1, 3)) == HEXES["mut"]
    txt, _st = await shot(tmp_path / "r", "196x62", "retro")
    ls = lines(txt)
    longest = ex("retro", "facts")[1].split("«", 1)[1].split("»", 1)[0]
    th = _thread(ls)
    assert th and f"«{longest}»" in th[0], th[:1]
    block = next(b for b in ex("retro", "blocks") if longest in b)
    resolution = block.rsplit("✓ ", 1)[1].rstrip()
    i = rule_at(ls, "THREAD")
    k = next(n for n, x in enumerate(th) if ("✓ " + resolution) in x)
    stake = ex("threads", "project", "196x62", "sel_none")[5]
    indent = " " * (len(stake) - len(stake.lstrip()))
    assert all(x.startswith(indent + "+ ") for x in th[k + 1:]), th[k:]
    col = ls[i + k].index("✓ " + resolution)
    assert fg(style_at(txt, i + k, col)) == HEXES["done"]
    assert fg(style_at(txt, i + k, col + 2)) == HEXES["done"]


async def test_TC_6400_LLR_5726_3_stakeholder_lines(tmp_path):
    """TC-6400 (LLR-5726.3): e4's thread ends with `threads.project.196x62.sel_none[5]`
    (`+ ` in `accent`, the name in `bright`), o-e2's with `threads.all.196x62.sel_none[3]`;
    an ownerless roadblock reads `opened · owner no owner`; a stakeholder handle
    the directory does not hold draws no line."""
    txt, _st = await shot(tmp_path / "p", "196x62", "project")
    ls = lines(txt)
    th = _thread(ls)
    want = ex("threads", "project", "196x62", "sel_none")
    assert th and th[-1] == want[5].rstrip(), th
    i = rule_at(ls, "THREAD") + len(th) - 1
    plus = ls[i].index("+ ")
    assert fg(style_at(txt, i, plus)) == HEXES["accent"]
    assert fg(style_at(txt, i, plus + 2)) == HEXES["bright"]
    txt, _st = await shot(tmp_path / "all", "196x62", "all")
    assert _thread(lines(txt))[-1] == ex("threads", "all", "196x62", "sel_none")[3].rstrip()
    projects = _set_e4(fixture_projects(), owner=None)
    txt, _st = await shot(tmp_path / "own", "196x62", "project", projects=projects)
    th = _thread(lines(txt))
    # batch-end R-BE-8: an ownerless roadblock reads `opened · no owner`, never
    # `opened · owner no owner`
    assert th and th[1].endswith("opened · " + ex("ownerless", "owner_text")), th[:2]
    assert "owner " + ex("ownerless", "owner_text") not in th[1], th[:2]
    projects = _set_e4(fixture_projects(), stakeholders=["jlopez", "ghost"])
    txt, _st = await shot(tmp_path / "ghost", "196x62", "project", projects=projects)
    assert _thread(lines(txt)) == [x.rstrip() for x in want]


async def test_TC_6482_LLR_5726_4_no_thread_below_45_rows(tmp_path):
    """TC-6482 (LLR-5726.4): at 194×29, 118×30 and 80×24 neither Portal Acme's nor
    `* every board`'s frame holds a THREAD rule or line."""
    for name in ("project", "all"):
        for size in ("194x29", "118x30", "80x24"):
            txt, _st = await shot(tmp_path / f"{name}-{size}", size, name)
            ls = lines(txt)
            # the stage frame IS drawn (its lower half is there) — only the THREAD is not
            assert block_at(ls, ex("roadblocks", name, size, "rows")) is not None, (name, size)
            assert rule_at(ls, "THREAD") is None, (name, size)
            # the drawn THREAD is empty below 45 rows (examples recomputed, R-E4-3);
            # `suppressed` keeps the prototype's lines the requirement leaves out
            assert ex("threads", name, size, "sel_none") == [], (name, size)
            fact = ex("threads", name, size, "suppressed")[1].rstrip()
            assert fact not in [x.rstrip() for x in ls], (name, size)


async def test_TC_6483_LLR_5726_5_thread_keeps_the_8_latest_follow_ups(tmp_path):
    """TC-6483 (LLR-5726.5): a roadblock holding 999 follow-ups (1,000 entries) draws
    `caps.thread.lines` THREAD lines, its line `caps.thread.more_at` is `caps.thread.more`,
    the first kept follow-up `caps.thread.first_kept` and the last `last_followup`."""
    cap = ex("caps", "thread")
    projects = fixture_projects()
    portal = projects["dev"][0]
    e4 = [e for e in portal["entries"] if e["id"] == "e4"][0]
    first = [e for e in portal["entries"] if e.get("parent") == "e4"][0]
    many = [_entry(f"e4-h{i + 1}", "followup", "s3", first["at"], f"seguimiento {i + 1}",
                   parent="e4") for i in range(cap["followups"])]
    portal["entries"] = [e4] + many
    assert len(portal["entries"]) == cap["entries"]
    txt, _st = await shot(tmp_path / "h", "196x62", "project", projects=projects)
    th = _thread(lines(txt))
    assert len(th) == cap["lines"], len(th)
    assert th[cap["more_at"]] == cap["more"]
    assert th[cap["more_at"] + 1] == cap["first_kept"]
    assert th[cap["more_at"] + ex("caps", "thread_follow_max")] == cap["last_followup"]
    assert fg(style_at(txt, rule_at(lines(txt), "THREAD") + cap["more_at"], 3)) == \
        HEXES["dim"]


async def test_AT_5726_HLR_5726_the_thread(tmp_path):
    """AT-5726 (HLR-5726): Portal Acme focused at 196×62: the THREAD equals
    `threads.project.196x62.sel_none`; the arrows onto e6's row switch it to `sel_e6`; at
    194×29 no THREAD rule is drawn."""
    app = make_app(build(tmp_path / "p"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await open_scope(pilot, "project")
        assert _thread(lines(frame(app))) == [
            x.rstrip() for x in ex("threads", "project", "196x62", "sel_none")]
        for _ in range(ex("key_counts", "project", "196x62")):
            await press(pilot, "down")
        assert _thread(lines(frame(app))) == [
            x.rstrip() for x in ex("threads", "project", "196x62", "sel_e6")]
    txt, _st = await shot(tmp_path / "s", "194x29", "project")
    assert rule_at(lines(txt), "THREAD") is None


# =========================================================================== #
# HLR-5727 — the scope and the finished project
# =========================================================================== #
async def test_TC_6401_LLR_5727_1_scope_from_the_view_state(tmp_path):
    """TC-6401 (LLR-5727.1): the drawn projects equal `scopes.<scope>.active_names` for the
    open board, `# acme`, `* every board` and the focused Portal Acme, with the `▌` mark on
    every project row of a lens and none outside a lens; an archived project is never in
    scope."""
    for name, size in (("board", "196x62"), ("lens_acme", "194x29"), ("all", "196x62"),
                       ("project", "196x62")):
        w = SIZES[size][0]
        txt, _st = await shot(tmp_path / name, size, name)
        rows = gantt_rows(lines(txt))
        assert project_names(rows, w) == ex("scopes", name, "active_names"), (name, rows)
        spans = [r for r in rows if r.lstrip("▌").startswith("▾ ")]
        lens = name in ("lens_acme", "all")
        assert all(r.startswith("▌") == lens for r in spans), (name, spans)
    projects = fixture_projects()
    projects["dev"][1]["archived"] = True
    txt, _st = await shot(tmp_path / "arch", "196x62", "board", projects=projects)
    assert not any("App móvil" in x for x in gantt_rows(lines(txt)))
    assert "◆ GANTT · STAGES" in lines(txt)[0]


async def test_TC_6403_LLR_5727_3_finished_project_in_a_multi_project_scope(tmp_path):
    """TC-6403 (LLR-5727.3): `* every board` at 194×29 draws Campaña Q4 only as its finished
    line (`✓` `done`, the name bold in its hue, the rest `mut`) — no gantt, LOG or roadblock
    row; a scope whose projects are all finished draws no active row."""
    txt, _st = await shot(tmp_path / "all", "194x29", "all")
    ls = lines(txt)
    fin = _finished_line()
    i = next((k for k, x in enumerate(ls) if x.rstrip() == fin), None)
    assert i is not None
    assert [k for k, x in enumerate(ls) if ex("retro", "project") in x] == [i]
    assert fg(style_at(txt, i, 0)) == HEXES["done"]
    nst = style_at(txt, i, 2)
    assert nst.bold and fg(nst) == HEXES["lime"]
    assert fg(style_at(txt, i, ls[i].index(" · ") + 1)) == HEXES["mut"]
    projects = fixture_projects()
    twin = dict(projects["com"][0])
    twin = {**twin, "id": "c-q3", "name": "Campaña Q3",
            "tasks": [dict(t, id=t["id"] + "-q3") for t in twin["tasks"]],
            "entries": [dict(e, id=e["id"] + "-q3",
                             parent=(e["parent"] + "-q3") if e["parent"] else None)
                        for e in twin["entries"]]}
    projects["com"].append(twin)
    app = make_app(build(tmp_path / "fin", projects))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await to_gantt(pilot)
        await pick_tag(pilot, "marketing")
        ls = lines(frame(app))
        assert "◆ GANTT · STAGES" in ls[0]
        assert not [x for x in gantt_rows(ls) if x.lstrip("▌").startswith("▾ ")]
        assert len([x for x in ls if x.rstrip().endswith("· F reads its log back")]) == 2


async def test_TC_6404_LLR_5727_4_retro_head_rule_and_facts(tmp_path):
    """TC-6404 (LLR-5727.4): Campaña Q4 as the only project: the head's right is
    `finished · read back` in `done`, the RETRO rule is `retro.rule`, the facts are
    `retro.facts` (the lesson in `accent`), with no OPEN ROADBLOCKS rule and no AHEAD; at
    194×29 the RETRO block is drawn with fold 1 (`rows.retro.194x29`)."""
    txt, _st = await shot(tmp_path / "r", "196x62", "retro")
    ls = lines(txt)
    right = ex("headers", "retro", "right")
    assert ls[0].rstrip().endswith(right)
    assert fg(style_at(txt, 0, ls[0].rindex(right))) == HEXES["done"]
    r = rule_at(ls, "RETRO")
    assert r is not None and ls[r].rstrip() == ex("retro", "rule").rstrip()
    for fact in ex("retro", "facts"):
        assert any(fact in x for x in ls[r + 1:]), fact
    lesson = ex("retro", "facts")[3]
    k = _idx(ls, lesson, r)
    assert fg(style_at(txt, k, ls[k].index(lesson))) == HEXES["accent"]
    assert rule_at(ls, "OPEN ROADBLOCKS") is None and _ahead(ls) is None
    txt, _st = await shot(tmp_path / "r194", "194x29", "retro")
    ls = lines(txt)
    assert rule_at(ls, "RETRO") is not None
    assert len(gantt_rows(ls)) == len(ex("rows", "retro", "194x29"))
    assert ex("folds", "retro", "194x29", "chosen") == 1


async def test_TC_6405_LLR_5727_5_retro_rows_and_the_log_read_back(tmp_path):
    """TC-6405 (LLR-5727.5): at 194×29 Campaña Q4's resolved roadblocks read as
    `retro.blocks`; at 196×62 `── THE LOG, READ BACK` is followed by `retro.log_back`
    (`retro_log_back_count` lines); below 45 rows (194×29, 118×30) no read-back."""
    txt, _st = await shot(tmp_path / "r194", "194x29", "retro")
    ls = lines(txt)
    assert block_at(ls, ex("retro", "blocks")) is not None
    assert rule_at(ls, "THE LOG, READ BACK") is None
    txt, _st = await shot(tmp_path / "r196", "196x62", "retro")
    ls = lines(txt)
    assert block_at(ls, ex("retro", "blocks_196")) is not None
    r = rule_at(ls, "THE LOG, READ BACK")
    assert r is not None
    back = ex("retro", "log_back")
    assert len(back) == ex("retro_log_back_count")
    assert [x.rstrip() for x in ls[r + 1:r + 1 + len(back)]] == [x.rstrip() for x in back]
    txt, _st = await shot(tmp_path / "r118", "118x30", "retro")
    assert rule_at(lines(txt), "THE LOG, READ BACK") is None


async def test_TC_6406_LLR_5727_6_search_filters_only_task_rows(tmp_path):
    """TC-6406 (LLR-5727.6): `/sso` on Portal Acme draws `search.project.rows`; on
    Desarrollo App móvil draws no row while the LOG keeps both projects
    (`logs.board.196x62.rows`); `/zzqx` keeps the stage frame with 0 gantt rows, its LOG
    and its OPEN ROADBLOCKS rows; the frame is `search.project.frame_height` + the two bar
    rows; the first selectable row sits 2 rows lower than without a query; the bar counts
    `search.project.hits` of `total`."""
    from taskboard import views
    sp = ex("search", "project")
    app = make_app(build(tmp_path / "p"))
    async with app.run_test(size=SIZES["196x62"]) as pilot:
        await open_scope(pilot, "project", sp["query"])
        txt = frame(app)
        ls = lines(txt)
        assert gantt_rows(ls, query=True) == [r.rstrip() for r in sp["rows"]]
        assert len(ls) == sp["frame_height"] + 2
        first = rows_map(app)[0][0]
        assert first == ex("stage_rows", "project", "196x62")[0][0] + 2
        assert first == sp["first_selectable_row"]      # LLR-5727.6 (generator fixed at E4)
        bar = Text.from_markup("\n".join(views.filter_bar(
            sp["query"], sp["hits"], sp["total"], 196, app.board.people,
            app.board.marks))).plain.split("\n")
        assert block_at(ls, bar) is not None
    sb = ex("search", "board")
    txt, _st = await shot(tmp_path / "b", "196x62", "board", query=sb["query"])
    ls = lines(txt)
    rows = gantt_rows(ls, query=True)
    assert len(rows) == sb["row_count"] and not any("App móvil" in r for r in rows)
    assert section(ls, "LOG") == [r.rstrip() for r in ex("logs", "board", "196x62", "rows")]
    assert len(section(ls, "LOG")) == sb["log_rows"]
    nm = ex("search", "no_match")
    txt, _st = await shot(tmp_path / "nm", "196x62", "project", query=nm["query"])
    ls = lines(txt)
    assert "◆ GANTT · STAGES" in ls[0]
    assert len(gantt_rows(ls, query=True)) == nm["row_count"]
    assert section(ls, "LOG") == [r.rstrip() for r in ex("logs", "project", "196x62", "rows")]
    assert len(section(ls, "LOG")) == nm["log_rows"]
    rbs = ex("roadblocks", "project", "196x62", "rows")
    assert block_at(ls, rbs) is not None and len(rbs) == nm["roadblock_rows"]


async def test_TC_6487_LLR_5727_10_retro_caps(tmp_path):
    """TC-6487 (LLR-5727.10): a finished project of 500 resolved roadblocks (1,000 entries)
    reads back `caps.retro.rows` RETRO rows ending `caps.retro.rows_more` and
    `caps.retro.read_back` read-back lines ending `caps.retro.read_back_more`."""
    cap = ex("caps", "retro")
    projects = fixture_projects()
    q4 = projects["com"][0]
    q2 = [e for e in q4["entries"] if e["kind"] == "roadblock"][0]
    res = [e for e in q4["entries"] if e["kind"] == "resolved" and e["parent"] == q2["id"]][0]
    many = []
    for i in range(cap["roadblocks"]):
        many.append(dict(q2, id=f"h{i + 1}", text=f"bloqueo {i + 1}"))
        many.append(dict(res, id=f"h{i + 1}-r", parent=f"h{i + 1}"))
    q4["entries"] = many
    assert len(many) == cap["entries"]
    txt, _st = await shot(tmp_path / "caps", "196x62", "retro", projects=projects)
    ls = [x.rstrip() for x in lines(txt)]
    assert cap["rows_more"] in ls and cap["read_back_more"] in ls
    m = ls.index(cap["rows_more"])
    rows = [x for x in ls[:m] if x.startswith(" ✓ bloqueo ")]
    assert len(rows) + 1 == cap["rows"]
    r = rule_at(ls, "THE LOG, READ BACK")
    assert r is not None
    end = ls.index(cap["read_back_more"], r)
    assert end - r == cap["read_back"]
    assert fg(style_at(txt, end, 3)) == HEXES["dim"]


async def test_AT_5727_HLR_5727_scope_and_finished_project(tmp_path):
    """AT-5727 (HLR-5727): `#` `↵` on `acme` draws Portal Acme and Soporte Acme with `▌`;
    `* every board` draws the three active projects and the finished line; Campaña Q4
    focused reads back (`retro.rule`, `retro.facts`, `retro.blocks`, `retro.log_back`);
    `/sso` draws `search.project.rows`."""
    app = make_app(build(tmp_path / "a"))
    async with app.run_test(size=SIZES["194x29"]) as pilot:
        await to_gantt(pilot)
        await pick_tag(pilot, "acme")
        rows = gantt_rows(lines(frame(app)))
        assert project_names(rows, 194) == ex("scopes", "lens_acme", "active_names")
        await press(pilot, "escape")
        await pick_tag(pilot, None)
        ls = lines(frame(app))
        assert project_names(gantt_rows(ls), 194) == ex("scopes", "all", "active_names")
        assert _finished_line() in [x.rstrip() for x in ls]
    txt, _st = await shot(tmp_path / "r", "196x62", "retro")
    ls = lines(txt)
    r = rule_at(ls, "RETRO")
    assert r is not None and ls[r].rstrip() == ex("retro", "rule").rstrip()
    assert block_at(ls, ex("retro", "blocks_196")) is not None
    assert block_at(ls, ex("retro", "log_back")) is not None
    txt, _st = await shot(tmp_path / "s", "196x62", "project", query="sso")
    assert gantt_rows(lines(txt), query=True) == [
        r.rstrip() for r in ex("search", "project", "rows")]
