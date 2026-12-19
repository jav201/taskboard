"""incG4 (batch 2026-12-17-batch-03 · US-5704): what the entries look like in the
presentation `R`, and the frame when they are hidden.

HLR-5735 / LLR-5735.1-.6 · AT-5735 · TC-6437 … TC-6441, TC-6456, TC-6457, TC-6461, TC-6463 —
the LOG block in views 1/2 under the `─` separator and in view 3 inside the timeline,
glyphs, tails, order, the 5-row cap, the cut and the padding.
HLR-5736 / LLR-5736.1-.2 · AT-5736 · TC-6442, TC-6443 — hidden (or no) entries leave the
shipped frame byte for byte; entries are no cursor stops.
HLR-5738 / LLR-5738.2-.4 · AT-5738 · TC-6449 … TC-6451, TC-6462 — board text painted
literally, controls flattened, rows measured and cut in display cells.

Expected rows are `incG4/examples/examples.json`'s (`entries`, `markup`, `control`,
`wide`); the shipped frames are `present_entries_shipped.json`, computed once on the
base tree. The `entries=` keyword and the row/block helpers are reached lazily.
"""
from __future__ import annotations

import pytest
from rich.style import Style

from followup_present_fixture import (APP, CURSOR, EX, FRAME_H, FX, LOG_HEAD, PORTAL,
                                      SHIPPED, SMALL_P1, TODAY, WIDTHS, dev_board,
                                      frame_record, frozen, load, log_block_at, need,
                                      no_clipboard, open_present, paint, painted,
                                      painted_lines, press, project_rec,
                                      single_app, small_board, snapshot, takes_entries,
                                      write_board)

__all__ = ["frozen", "no_clipboard"]

# re-baselined for incR0b (R-OWN-9-2, R-E3-B9-3; LLR-5735.3 amended): a silent roadblock's
# LOG block and `x` deck token reads `NO FOLLOW-UP · <W>wd`, `<W>` its days without
# follow-up in working days on the fixture boards' own calendar
# (`r0b_fixture.rebase_tokens`); every other committed value as it is
from followup_present_fixture import settings as _fp_settings  # noqa: E402
from r0b_fixture import rebase_tokens, settings_calendar, wd_of  # noqa: E402,F401

_CAL = settings_calendar(_fp_settings())
EX = rebase_tokens(EX, TODAY, _CAL)

ENT = EX["entries"]


def views_mod():
    from taskboard import views
    return views


def present(board, view="gantt", w=118, h=30, *, pid="p-portal", cursor=CURSOR, entries=True):
    v = views_mod()
    takes_entries(v.render_present)
    return v.render_present(board, pid, cursor, TODAY, w, h, view, 0, entries=entries)


def present_all(board, cursor, w=118, h=30, *, rail=False, entries=True, folded=frozenset()):
    v = views_mod()
    takes_entries(v.render_present_all)
    return v.render_present_all(board, cursor, TODAY, w, h, folded, rail, entries=entries)


def block_in(lines: list[str], n: int) -> list[str]:
    i = log_block_at(lines)
    assert i is not None, "no LOG rule in the frame"
    return lines[i:i + n]


def g_board(tmp_path, **kw):
    return load(dev_board(tmp_path / "g.json", **kw))


def p_board(tmp_path, **kw):
    return load(small_board(tmp_path / "p.json", **kw))


def one_project_board(tmp_path, project, name="b.json"):
    return load(write_board(tmp_path / name, [project_rec(project)]))


# =========================================================================== #
# HLR-5735 — views 1/2
# =========================================================================== #
@pytest.mark.parametrize("view", ["gantt", "split"])
@pytest.mark.parametrize("w", WIDTHS)
def test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator(tmp_path, view, w):
    """TC-6437 / TC-6456 (LLR-5735.1): Fixture G's Portal Acme in views 1 and 2 — directly
    under the `─` separator the block equals `entries.views.<w>.block` (the rule
    `entries.views.<w>.rule` padded, five rows, `  … +6 more entries`), each line padded to
    the width; the elision is `entries.views.<w>.elision` (3/3 per width and view)."""
    v = views_mod()
    want = ENT["views"][str(w)]["block"]
    lines = present(g_board(tmp_path), view, w).plain.split("\n")
    i = log_block_at(lines)
    assert i is not None, lines
    assert lines[i - 1] == "─" * w, lines[i - 1]
    assert lines[i:i + len(want)] == want
    assert lines[i].rstrip("─") == ENT["views"][str(w)]["rule"].rstrip("─")
    assert v.vis(lines[i]) == w and lines[i].startswith(ENT["views"][str(w)]["rule"][:20])
    assert lines[i + len(want) - 1] == ENT["views"][str(w)]["elision"]
    assert len(want) == 1 + ENT["max_rows"] + 1
    assert sum(1 for ln in lines if ln.startswith(LOG_HEAD)) == 1


@pytest.mark.parametrize("w", WIDTHS)
def test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline(tmp_path, w):
    """TC-6438 / TC-6457 (LLR-5735.2): Fixture P in view 3 — the timeline width is
    `entries.view3.<w>.timeline_width` (93 at 118), the block equals
    `entries.view3.<w>.block` after the last project's rows, the rail column untouched
    beside it, and no `+N more rows not shown` row covers a block line at 118x30 (3/3)."""
    v = views_mod()
    board = p_board(tmp_path)
    pa = present_all(board, ("proj", "sp1"), w, 30)
    want = ENT["view3"][str(w)]
    assert pa.timeline_w == want["timeline_width"]
    tl = pa.timeline.plain.split("\n")
    i = log_block_at(tl)
    assert i is not None, tl
    assert tl[i:i + len(want["block"])] == want["block"]
    heads = [k for k, ln in enumerate(tl) if "■ " in ln]
    assert heads and max(heads) < i, (heads, i)
    assert not any("more rows not shown" in ln for ln in tl)
    frame = pa.frame.plain.split("\n")
    if w >= v.PRESENT_RAIL_MIN:
        rw = v.PRESENT_RAIL_W
        for k, line in enumerate(want["block"]):
            assert frame[i + k][rw] == "│"
            assert frame[i + k][rw + 1:] == line
            assert not frame[i + k][:rw].startswith(LOG_HEAD)
    else:
        assert frame == tl


def test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails(tmp_path):
    """TC-6439 / TC-6463 (LLR-5735.3): every Portal Acme row drawn at 196 is one of
    `entries.portal_rows` (`●` note, `✓` resolved roadblock with `@ana`, `•` follow-up,
    `✓` resolved, `▲ … @maria · NO FOLLOW-UP · 2wd`, `▲ … @luis · next Dec 18`, `+` task);
    Soporte's owner-less roadblock ends `no owner · NO FOLLOW-UP · 3wd` (both re-baselined
    for incR0b, R-OWN-9-2 / R-E3-B9-3: working days); the open
    roadblock with no `next` and the one with an unparsable `next` end ` · @luis`, nothing
    raised (`entries.tails`) (10/10)."""
    from taskboard import entries as ent_mod
    row = need("taskboard.views", "present_entry_row")
    g = g_board(tmp_path)
    portal = g.project_by_id("p-portal")
    got = [paint([row(portal, e, TODAY, 196)], 196)[0] for e in ent_mod.project_entries(portal)]
    assert all(views_mod().vis(r) == 196 for r in got)
    assert sorted(r.rstrip() for r in got) == sorted(ENT["portal_rows"])
    for key, want in ENT["sample_rows"].items():
        assert want in [r.rstrip() for r in got], key
    glyphs = ENT["glyphs"]
    assert want_glyph(ENT["sample_rows"]["roadblock_silent"]) == glyphs["roadblock_open"]
    assert want_glyph(ENT["sample_rows"]["roadblock_resolved"]) == glyphs["resolved"]
    nd = ENT["tails"]["next_date"]
    e6 = next(e for e in ent_mod.project_entries(portal) if e.id == nd["entry"])
    assert paint([row(portal, e6, TODAY, 196)], 196)[0].rstrip().endswith(nd["tail"])
    # Soporte Acme's roadblock has no owner: `no owner`
    src = EX["notice"]["sources"]["silent"][1]
    sup = one_project_board(tmp_path, FX["SUPPORT"], "s.json").projects[0]
    o_e2 = next(e for e in ent_mod.project_entries(sup) if e.id == src["id"])
    # re-baselined for incR0b (R-OWN-9-2, R-E3-B9-3): `<W>wd`, working days
    want_tail = (f" · {ENT['owner_none']} · {ENT['no_follow_up']} · "
                 f"{wd_of(src['days'], TODAY, _CAL)}wd")
    assert paint([row(sup, o_e2, TODAY, 196)], 196)[0].rstrip().endswith(want_tail)
    for key, fx in (("next_none", FX["NEXTLESS"]), ("next_bad", FX["NEXTBAD"])):
        t = ENT["tails"][key]
        proj = one_project_board(tmp_path, fx, f"{key}.json").projects[0]
        e = next(e for e in ent_mod.project_entries(proj) if e.id == t["entry"])
        drawn = paint([row(proj, e, TODAY, 196)], 196)[0].rstrip()   # never raises
        assert drawn.endswith(t["tail"]) and " · next " not in drawn, (key, drawn)
        assert ENT["no_follow_up"] not in drawn
    assert ENT["tails"]["next_bad"]["raised"] is None


def want_glyph(row: str) -> str:
    """The glyph of a committed row: the cell after `  <Mon D>  `."""
    return row.split("  ")[2][0]


def _token_spans(text, line_no: int, token: str):
    lines = text.plain.split("\n")
    start = sum(len(ln) + 1 for ln in lines[:line_no])
    at = lines[line_no].find(token)
    return start, at, [s for s in text.spans if s.start < start + len(lines[line_no])
                       and s.end > start]


def test_TC_6439_LLR_5735_3_the_no_follow_up_token_is_reverse_over_only_when_whole(tmp_path):
    """TC-6439 (LLR-5735.3): at 118 the uncut `NO FOLLOW-UP · 2wd` (re-baselined, R-OWN-9-2)
    lies in one span styled
    reverse `over`; at 80 the row cut inside the token (`entries.views.80.block[5]`) holds
    no reverse span."""
    v = views_mod()
    g = g_board(tmp_path)
    days = EX["notice"]["sources"]["silent"][0]["days"]
    # re-baselined for incR0b (R-OWN-9-2, R-E3-B9-3): the token in working days, `<W>wd`
    token = f"{ENT['no_follow_up']} · {wd_of(days, TODAY, _CAL)}wd"
    text = present(g, "gantt", 118)
    lines = text.plain.split("\n")
    k = lines.index(ENT["views"]["118"]["block"][5])
    start, at, spans = _token_spans(text, k, token)
    assert at >= 0, lines[k]
    whole = [s for s in spans if s.start <= start + at and s.end >= start + at + len(token)
             and "reverse" in str(s.style)]
    assert whole, [(s.start - start, s.end - start, str(s.style)) for s in spans]
    assert v.HEX["over"] in str(whole[0].style)
    text80 = present(g, "gantt", 80)
    lines80 = text80.plain.split("\n")
    k80 = lines80.index(ENT["views"]["80"]["block"][5])
    assert lines80[k80].rstrip().endswith("…") and token not in lines80[k80]
    _s, _a, spans80 = _token_spans(text80, k80, token)
    assert not [s for s in spans80 if "reverse" in str(s.style)], spans80


def test_TC_6440_LLR_5735_4_order_and_scope(tmp_path):
    """TC-6440 (LLR-5735.4): Portal Acme's rows run by date (`entries.views.118.block[1:6]`,
    Nov 16 … Dec 9), the presented project's only — the first-visible fallback draws the
    same block; view 3 lists Portal Acme's rows then App móvil's
    (`entries.view3.118.block[1:]`) and hiding App móvil removes its rows (3/3)."""
    g = g_board(tmp_path)
    want = ENT["views"]["118"]["block"]
    assert block_in(present(g).plain.split("\n"), len(want)) == want
    fallback = present(g, pid=None, cursor=None).plain.split("\n")
    assert block_in(fallback, len(want)) == want
    app_texts = [e.text for e in APP.entries]
    assert not any(t in ln for ln in want for t in app_texts)
    p3 = ENT["view3"]["118"]["block"]
    tl = present_all(p_board(tmp_path / "shown"), ("proj", "sp1")).timeline.plain.split("\n")
    assert block_in(tl, len(p3)) == p3
    hidden_board = p_board(tmp_path / "hidden", app_show=False)
    tl2 = present_all(hidden_board, ("proj", "sp1")).timeline.plain.split("\n")
    suffix = f" · {SMALL_P1.name}"
    kept = [p3[0]] + [ln for ln in p3[1:] if suffix in ln]
    assert len(kept) == 1 + len(SMALL_P1.entries)
    i = log_block_at(tl2)
    assert tl2[i:i + len(kept)] == kept
    assert not tl2[i + len(kept)].strip(), tl2[i + len(kept)]


@pytest.mark.parametrize("w", [80, 118])
def test_TC_6441_TC_6451_LLR_5735_5_LLR_5738_4_wide_rows_cut_on_a_glyph_boundary(tmp_path, w):
    """TC-6441 / TC-6451 (LLR-5735.5, LLR-5738.4): the CJK note row equals `wide.<w>.row` —
    at 80 cut to 80 cells with `…` last (48 codepoints), at 118 its 89 cells uncut — padded
    to the width, never a half glyph (3/3)."""
    v = views_mod()
    board = one_project_board(tmp_path, FX["_wide_project"])
    lines = present(board, "gantt", w, pid="wp", cursor=None).plain.split("\n")
    i = log_block_at(lines)
    row = lines[i + 1]
    want = EX["wide"][str(w)]
    assert row == want["row"] + " " * (w - want["cells"])
    clipped = row[:len(want["row"])]
    assert v.vis(clipped) == want["cells"] and len(clipped) == want["codepoints"]
    assert clipped.endswith("…") is want["ends_ellipsis"]
    assert v.vis(row) == w


@pytest.mark.parametrize("w", WIDTHS)
def test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width(tmp_path, w):
    """TC-6461 (LLR-5735.6): with entries shown, views 1/2 on Fixture G and view 3 on
    Fixture P pass `_present_finish`'s width assertion; the block's lines measure
    `entries.views.<w>.block_cells` and `entries.view3.<w>.block_cells` (3/3)."""
    v = views_mod()
    g = g_board(tmp_path)
    for view in ("gantt", "split"):
        lines = present(g, view, w).plain.split("\n")
        assert all(v.vis(ln) == w for ln in lines)
        blk = block_in(lines, len(ENT["views"][str(w)]["block"]))
        assert [v.vis(ln) for ln in blk] == ENT["views"][str(w)]["block_cells"]
    assert ENT["views"][str(w)]["every_line_is_width"] is True
    pa = present_all(p_board(tmp_path), ("proj", "sp1"), w, 30)
    tl = pa.timeline.plain.split("\n")
    assert all(v.vis(ln) == pa.timeline_w for ln in tl)
    blk = block_in(tl, len(ENT["view3"][str(w)]["block"]))
    assert [v.vis(ln) for ln in blk] == ENT["view3"][str(w)]["block_cells"]
    assert all(v.vis(ln) == w for ln in pa.frame.plain.split("\n"))
    block = need("taskboard.views", "present_entries_block")
    lines = block(g, ("p-portal",), TODAY, w, project_suffix=False)
    assert paint(lines, w) == ENT["views"][str(w)]["block"]


@pytest.mark.parametrize("h, w", [(10, 80), (8, 118)])
def test_LLR_5735_2_view_3_at_a_small_height_keeps_a_whole_frame(tmp_path, h, w):
    """E3-G4-9 addendum (LLR-5735.2, rule left open — see the gap list): Fixture G's
    Desarrollo (two projects, a 7-line block) at 80x10 and 118x8 — the frame is whole
    (every row the width, `h` rows), every project head is drawn, the LOG rule sits after
    the last head, and what of the block is drawn is the block's own lines in order, up to
    the frame's last row (which may be the overflow row)."""
    v = views_mod()
    g = g_board(tmp_path)
    tall = present_all(g, ("proj", "p-portal"), w, 60).timeline.plain.split("\n")
    full = tall[log_block_at(tall):]
    full = [ln for ln in full if ln.strip()]
    assert len(full) == 7, full
    pa = present_all(g, ("proj", "p-portal"), w, h)
    tl = pa.timeline.plain.split("\n")
    assert len(tl) == h and all(v.vis(ln) == pa.timeline_w for ln in tl)
    heads = [k for k, ln in enumerate(tl) if "■ " in ln]
    assert len(heads) == 2, tl
    i = log_block_at(tl)
    if i is not None:
        assert i > max(heads)
        drawn = [ln for ln in tl[i:] if ln.strip()]
        last = drawn[-1]
        body = drawn[:-1] if "more rows not shown" in last else drawn
        assert body == full[:len(body)] or (body[:-1] == full[:len(body) - 1]
                                            and body[-1].lstrip().startswith("…")), body


@pytest.mark.parametrize("w, h, rows", [(80, 11, 1), (80, 10, 0), (80, 9, None),
                                        (118, 8, None)])
def test_TC_6438_LLR_5735_2_E3_G4_9_the_block_shortens_first_then_is_not_drawn(
        tmp_path, w, h, rows):
    """LLR-5735.2 as amended at integration (R-E4-2, E3-G4-9): on Fixture G's Desarrollo
    (two projects) the block shortens before any project is cut — at 80x11 its rule, its
    first row and `  … +<K> more entries` (K every entry less the one drawn), at 80x10 its
    rule and the elision with K every entry — and with fewer than 2 rows left under the
    projects (80x9, 118x8) no `── LOG` rule is drawn; both project heads are drawn at each.
    The entry count comes from the tall frame's block (its rows plus its own elision)."""
    g = g_board(tmp_path)
    tall = present_all(g, ("proj", "p-portal"), w, 60).timeline.plain.split("\n")
    full = [ln.rstrip() for ln in tall[log_block_at(tall):] if ln.strip()]
    total = len(full) - 2 + int(full[-1].split("+", 1)[1].split()[0])
    tl = present_all(g, ("proj", "p-portal"), w, h).timeline.plain.split("\n")
    assert len([ln for ln in tl if "■ " in ln]) == 2, tl
    i = log_block_at(tl)
    if rows is None:
        assert i is None, tl
        return
    got = [ln.rstrip() for ln in tl[i:] if ln.strip()]
    assert got[:1 + rows] == full[:1 + rows], got
    assert got[1 + rows:] == [f"  … +{total - rows} more entries"], got


# =========================================================================== #
# HLR-5736 — hidden (or no) entries leave the shipped frame
# =========================================================================== #
@pytest.mark.parametrize("w, h", [(118, FRAME_H), (80, 23)])
def test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame(tmp_path, w, h):
    """TC-6442 (LLR-5736.1): with entries hidden, views 1, 2 and 3 of Fixture G and view 3
    of Fixture P equal the shipped frames byte for byte (plain and spans), with no `── LOG`
    and no reserved row; a scope with no entries, shown, equals them too (2/2)."""
    g = g_board(tmp_path)
    p = p_board(tmp_path)
    frames = SHIPPED["frames"]
    for view in ("gantt", "split"):
        got = present(g, view, w, h, entries=False)
        assert frame_record(got) == frames[f"G:{view}:{w}x{h}"], view
        assert not any(ln.startswith(LOG_HEAD) for ln in got.plain.split("\n"))
    for name, board, cur in (("G", g, ("proj", "p-portal")), ("P", p, ("proj", "sp1"))):
        for rail in (False, True):
            got = present_all(board, cur, w, h, rail=rail, entries=False).frame
            assert frame_record(got) == frames[f"{name}:all:{w}x{h}:rail={rail}"], (name, rail)
    bare = load(write_board(tmp_path / "bare.json", [project_rec(PORTAL, entries=None),
                                                      project_rec(APP, entries=None)]))
    for view in ("gantt", "split"):
        assert frame_record(present(bare, view, w, h)) == frames[f"G:{view}:{w}x{h}"], view
    for rail in (False, True):
        got = present_all(bare, ("proj", "p-portal"), w, h, rail=rail).frame
        assert frame_record(got) == frames[f"G:all:{w}x{h}:rail={rail}"], rail


def test_TC_6443_LLR_5736_2_entries_are_no_cursor_stops(tmp_path):
    """TC-6443 (LLR-5736.2): view 3's stops are the same projects and tasks with entries
    shown or hidden — never an entry — and its drawn cursor stays on Portal Acme (1/1)."""
    p = p_board(tmp_path)
    for w in (118, 80):
        shown = present_all(p, ("proj", "sp1"), w, 30)
        hidden = present_all(p, ("proj", "sp1"), w, 30, entries=False)
        assert shown.stops == hidden.stops
        assert {kind for kind, _ in shown.stops} <= {"proj", "task"}
        assert shown.cursor == hidden.cursor == ("proj", "sp1")


async def test_TC_6443_AT_5736_the_toggle_keeps_the_cursor_and_the_board(tmp_path, frozen):
    """TC-6443 / AT-5736 (LLR-5736.2): `e` in view 1 with the cursor on `Pasarela de pagos`
    keeps it, `↓`/`↑` move between tasks only; in view 3 the cursor stays on Portal Acme;
    the board file's bytes are unchanged (2/2)."""
    app = single_app(tmp_path / "b" / "board.json",
                     [project_rec(PORTAL), project_rec(APP)])
    before = snapshot(tmp_path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        scr = app.screen
        assert scr._cursor_id == CURSOR
        assert log_block_at(painted_lines(app)) is not None        # shown when `R` opens
        await press(pilot, "e")
        assert log_block_at(painted_lines(app)) is None            # the toggle acted
        assert scr._cursor_id == CURSOR
        stops = scr._shown_ids()
        await press(pilot, "down")
        assert scr._cursor_id == stops[stops.index(CURSOR) + 1]
        await press(pilot, "up")
        assert scr._cursor_id == CURSOR
        await press(pilot, "e", "3")
        cur = scr._all_cur
        assert cur == ("proj", "p-portal")
        await press(pilot, "e")
        assert scr._all_cur == cur
        await press(pilot, "e")
        assert scr._all_cur == cur
    assert snapshot(tmp_path) == before


async def test_AT_5735_AT_5736_the_frames_through_the_pilot(tmp_path, frozen):
    """AT-5735 / AT-5736: `R` at 118x30 paints `entries.views.118.block` under the
    separator in views 1 and 2; after `e` each view equals its shipped frame; a Fixture P
    board's view 3 paints `entries.view3.118.block` in its timeline columns."""
    app = single_app(tmp_path / "g" / "board.json", [project_rec(PORTAL), project_rec(APP)])
    want = ENT["views"]["118"]["block"]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        assert block_in(painted_lines(app), len(want)) == want
        await press(pilot, "2")
        assert block_in(painted_lines(app), len(want)) == want
        await press(pilot, "e")
        assert frame_record(painted(app)) == SHIPPED["frames"][f"G:split:118x{FRAME_H}"]
        await press(pilot, "1")
        assert frame_record(painted(app)) == SHIPPED["frames"][f"G:gantt:118x{FRAME_H}"]
    app = single_app(tmp_path / "p" / "board.json",
                     [project_rec(SMALL_P1), project_rec(FX["SMALL_P2"])])
    p3 = ENT["view3"]["118"]["block"]
    rw = views_mod().PRESENT_RAIL_W
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot, task="sp-pagos")
        await press(pilot, "3")
        lines = [ln[rw + 1:] for ln in painted_lines(app)]
        assert block_in(lines, len(p3)) == p3
        await press(pilot, "e")
        assert frame_record(painted(app)) == SHIPPED["frames"][f"P:all:118x{FRAME_H}:rail=True"]


# =========================================================================== #
# HLR-5738 — markup, control and wide text in the frame
# =========================================================================== #
def _meta(span) -> dict:
    st = span.style if isinstance(span.style, Style) else Style.parse(str(span.style))
    return dict(st.meta or {})


def test_TC_6449_LLR_5738_2_markup_in_board_text_is_painted_literally(tmp_path):
    """TC-6449 (LLR-5738.2): the hostile entry's row at 118 paints `markup.row_painted_118`
    — the brackets of `markup.row_plain` literal, cut to `markup.row_clipped_118` — with no
    click action and no MarkupError (2/2)."""
    board = one_project_board(tmp_path, FX["HOSTILE_PROJECT"])
    text = present(board, "gantt", 118, pid="hp", cursor=None)
    lines = text.plain.split("\n")
    row = lines[log_block_at(lines) + 1]
    assert row == EX["markup"]["row_painted_118"]
    assert row.rstrip() == EX["markup"]["row_clipped_118"].rstrip()
    assert EX["markup"]["row_painted_118_equals_padded_clip"] is True
    assert not any(_meta(s) for s in text.spans), [s for s in text.spans if _meta(s)]


def test_TC_6462_LLR_5738_2_backslashes_paint_exactly_at_every_width(tmp_path):
    """TC-6462 (LLR-5738.2): the backslash row `markup.backslash.row_plain` (text
    `markup.backslash.text`, stage `markup.backslash.stage`) paints as its plain cut,
    padded, at every width of `markup.backslash.widths` — `literal_exact_count` of
    `widths_count` (1/1)."""
    v = views_mod()
    bs = EX["markup"]["backslash"]
    block = need("taskboard.views", "present_entries_block")
    board = one_project_board(tmp_path, FX["_bs_project"])
    exact = 0
    lo, hi = bs["widths"]
    for w in range(lo, hi + 1):
        lines = block(board, ("bp",), TODAY, w, project_suffix=False)
        got = paint(lines, w)[1]
        cut = v.clip(bs["row_plain"], w)
        exact += got == cut + " " * (w - v.vis(cut))
    assert (hi - lo + 1, exact) == (bs["widths_count"], bs["literal_exact_count"])
    assert paint(block(board, ("bp",), TODAY, bs["row_cells"], project_suffix=False),
                 bs["row_cells"])[1] == bs["painted_at_row_cells"]


def test_TC_6450_LLR_5738_3_controls_flattened_in_a_row(tmp_path):
    """TC-6450 (LLR-5738.3): the control text's row is `control.row_plain` — one line, no
    control byte (`control.has_control_after` false) (1/1)."""
    board = one_project_board(tmp_path, FX["_control_project"])
    lines = present(board, "gantt", 118, pid="cp", cursor=None).plain.split("\n")
    i = log_block_at(lines)
    assert lines[i + 1].rstrip() == EX["control"]["row_plain"]
    assert EX["control"]["has_control_after"] is False
    assert not any(ord(ch) < 0x20 for ln in lines for ch in ln)


def test_TC_6450_LLR_5738_3_a_CR_LF_TAB_project_name_flat_in_the_view_3_suffix(tmp_path):
    """TC-6450 (LLR-5738.3, E5 mutant ruling F-3): the control above sits in an entry's
    text, which the entries reader already flattens; a project NAME reaches view 3's row
    suffix only through the row's own flatten. Fixture P's first project named
    `Portal\\tAcme\\r\\nDos`: every LOG row names it ` · Portal Acme Dos` on one line, and
    view 3's LOG block holds no control byte (2/2). (View 3's own project header row, a
    surface older than LLR-5738.3, still paints the raw name — reported, not ruled here.)"""
    v = views_mod()
    rec = project_rec(SMALL_P1)
    rec["name"] = "Portal\tAcme\r\nDos"
    board = load(write_board(tmp_path / "p.json", [rec]))
    block = v.present_entries_block(board, (SMALL_P1.id,), TODAY, 200, project_suffix=True)
    rows = [v._strip(r) for r in block[1:]]
    named = [r for r in rows if "more entries" not in r]
    assert named and all(" · Portal Acme Dos" in r for r in named), rows    # a tail may follow
    assert not any(ord(ch) < 0x20 for r in rows for ch in r), rows
    tl = present_all(board, ("proj", SMALL_P1.id)).timeline.plain.split("\n")
    i = log_block_at(tl)
    assert i is not None, tl
    log = tl[i + 1:i + 1 + len(rows)]
    assert [ln for ln in log if " · Portal Acme Dos" in ln], log
    assert not any(ord(ch) < 0x20 for ln in log for ch in ln), log


def test_LLR_4502_1_the_LOG_block_holds_no_entry_of_a_hidden_task(tmp_path):
    """HLR-4502 / LLR-4502.1 as amended by incG4 ("no entry of a hidden project/task"; E5
    mutant ruling F-4), the presentation's side of the deck's test: Portal Acme logging e5,
    e6, e6f1 and e7 — e7 the `task` entry whose `task_id` is `t-sso`. With `t-sso` shown,
    views 1, 2 and 3 each draw e7's row; with `t-sso` hidden from the presentation none
    draws it and the other three rows stay; the hidden task's title is drawn nowhere
    (2 x 3)."""
    import json
    from followup_present_fixture import entry_rec
    keep = [entry_rec(e) for e in PORTAL.entries if e.id in ("e5", "e6", "e6f1", "e7")]
    (e7,) = [e for e in PORTAL.entries if e.task_id == "t-sso"]
    others = [e.text[:20] for e in PORTAL.entries if e.id in ("e5", "e6", "e6f1")]
    for hide in (False, True):
        path = dev_board(tmp_path / f"hide-{hide}" / "g.json", portal_entries=keep)
        if hide:
            data = json.loads(path.read_text(encoding="utf-8"))
            for t in data["tasks"]:
                if t["id"] == "t-sso":
                    t["show_in_present"] = False
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        board = load(path)
        frames = {"gantt": present(board, "gantt").plain.split("\n"),
                  "split": present(board, "split").plain.split("\n"),
                  "all": present_all(board, ("proj", PORTAL.id)).timeline.plain.split("\n")}
        for view, ls in frames.items():
            i = log_block_at(ls)
            assert i is not None, (hide, view, ls)
            block = ls[i:i + 6]
            assert any(e7.text[:20] in ln for ln in block) is not hide, (hide, view, block)
            assert all(any(t in ln for ln in block) for t in others), (hide, view, block)
            if hide:
                assert not any("Login con SSO" in ln for ln in ls), (view, ls)


def test_TC_6452_LLR_5738_5_hostile_entries_draw_only_the_valid_ones_clipped(tmp_path):
    """TC-6452 (LLR-5738.5): stored entries `7`, `[None, {"text": 12}]`, a 40-deep list
    beside a valid entry, and a 100,000-character text — no raise; the first two projects
    draw no block, the third draws its one valid entry, the fourth one row clipped to the
    width with `…` last (3/3)."""
    from test_followup_notice import _hostile_projects
    v = views_mod()
    board = load(write_board(tmp_path / "h.json", _hostile_projects()))
    for pid, rows in (("h1", 0), ("h2", 0), ("h3", 1), ("h4", 1)):
        lines = present(board, "gantt", 118, pid=pid, cursor=None).plain.split("\n")
        i = log_block_at(lines)
        if rows == 0:
            assert i is None, pid
            continue
        assert lines[i + 2].strip() == "" or not lines[i + 2].startswith("  "), pid
        row = lines[i + 1]
        assert v.vis(row) == 118
        if pid == "h4":
            assert row.endswith("…") and "x" * 50 in row
