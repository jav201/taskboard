"""incR3a — the postmortem view, layer 0 (batch 2026-12-18-batch-02 · US-5906).

TC-7413 (LLR-5972.1) · TC-7418 (LLR-5972.6) · TC-7421 (LLR-5973.3) · TC-7425 (LLR-5973.7) ·
TC-7429 (LLR-5974.4) · TC-7430 (LLR-5974.5) · TC-7431 (LLR-5974.6) · TC-7433 (LLR-5975.2) ·
TC-7434 (LLR-5975.3) · TC-7435 (LLR-5975.4) · TC-7438 (LLR-5976.3) · TC-7439 (LLR-5976.4) ·
TC-7442 (LLR-5977.2) · TC-7447 (LLR-5979.2) · TC-7449 (LLR-5980.2) · TC-7450 (LLR-5980.3) ·
TC-7451 (LLR-5981.1).

Why it matters: the owner reads a closed project's numbers off one screen. A seat row on the
wrong key, a README that forgets it, a cell rule that paints the whole actual in the project's
hue (hiding the days past the planned size), a scale that draws one kind's single entry as
tall as another kind's two, or a glyph two cells wide would each make the screen lie.

These are the painters the pilot route also uses (`tests/test_postmortem_view_app.py` reads
them off the painted screen), called on R2's real compilation of R2's fixture board, or on the
inputs `formats.*` names; most rows are `partial` by the case table. Every expected value is
read from `incR3a/examples/examples.json`; the inputs the examples keep only as outputs are read
off `compute_examples.py` (`script_inputs`). The painters live in `taskboard.postmortem_view`,
reached lazily (`pmv`) by the graph's names and signatures (`graph-R3a.cw.md`), so on the base
tree each node fails on its own.
"""
from __future__ import annotations

import dataclasses
import unicodedata
from datetime import date

import pytest
from rich.cells import cell_len

import postmortem_fixture as r2
import postmortem_view_fixture as fx
from postmortem_view_fixture import R, TODAY, day, ex, plain, pmv
from taskboard import dates, models, views

SIZES = list(fx.SIZES)


@pytest.fixture
def ref(tmp_path, monkeypatch):
    # integrator fix (R3 integration, test side): the examples' frames were painted at TODAY,
    # and `cols_for` / the ruler read today's cell off the clock when no day is passed, so the
    # clock is frozen at TODAY here as the pilot arms freeze it (`fx.freeze`): run on any other
    # day, `axis.today_cell` was off by the days since TODAY
    fx.freeze(monkeypatch)
    return fx.reference(tmp_path)


def _x(pm, board, cols, ax, bw):
    """The section builders' one argument (integrator fix, R3 integration, test side;
    R-E4-B9-I8 proposed): the code bundles the graph's separate inputs (`pm`, `board`, `cols`,
    `ax`, `bw`) into `postmortem_view.Ctx`, with the project's hue and the calendar, built as
    `body_rows` builds it; every expected value is unchanged. (E5-B9-11: `Ctx` no longer
    carries the day, which no painter read; the axis holds it.)"""
    hue = views._stage_hue(board.project_by_id(pm.project_id))
    return pmv("Ctx")(pm, board, cols, ax, bw, hue, models.board_calendar(board))


def a_stage(ref, **kw):
    """A real `StageRow` of R2's (Acme's first) with `kw` changed: every field the painter
    may read is R2's own."""
    pm = ref.compile("p-acme")
    return R(pm.stages.rows[0], **kw)


def cells_text(cells) -> str:
    return "".join(g for g, _t in cells)


# =========================================================================== #
# HLR-5972 — the seat row and the README row (TC-7413, TC-7418)
# =========================================================================== #
def _seat_rows():
    from taskboard.keymap import KEYMAP
    return [k for k in KEYMAP if "r" in k.keys.split(",")]


def test_tc_7413_one_seat_row_after_p():
    """TC-7413 (LLR-5972.1/1): KEYMAP holds exactly one row on `r`, equal to `seat.row` with
    `also` = `seat.also`, right after the `p` row (`seat.index_in_seat`), not priority.
    NC `priority=True`: the row differs from `seat.row`'s priority False: RED."""
    from taskboard.keymap import KEYMAP, Key
    assert "also" in Key._fields, "Key has no field `also` (LLR-5972.1)"
    hits = _seat_rows()
    assert len(hits) == 1, hits
    k = hits[0]
    # LLR-6001.1 (inc10A): English-only words on `r` (`retro`, `metrics`)
    want = {**ex("seat", "row"), "words": ["retro", "metrics"]}
    got = {f: (list(v) if isinstance(v, tuple) else v) for f, v in k._asdict().items()
           if f in want}
    assert got == want
    assert k.also == ex("seat", "also")
    assert k.priority is False
    i = list(KEYMAP).index(k)
    assert i == ex("seat", "index_in_seat")
    assert KEYMAP[i - 1].action == ex("seat", "after")


def test_tc_7413_r_was_free():
    """TC-7413 (LLR-5972.1/2): `seat.free_before` — no shipped row held `r` (`seat.clash` is
    empty), so the one row on `r` is the postmortem's.
    NC a second row on `r` (a clash): two hits: RED."""
    assert ex("seat", "free_before") is True and ex("seat", "clash") == []
    hits = _seat_rows()
    assert [k.action for k in hits] == [ex("seat", "row", "action")]


def test_tc_7413_generated_binding():
    """TC-7413 (LLR-5972.1/3): the app's generated `BINDINGS` hold `r` → `postmortem`, not
    priority, as many bindings as seat rows.
    NC no seat row: no binding on `r`: RED."""
    from taskboard.app import TaskboardApp
    from taskboard.keymap import KEYMAP
    binds = [b for b in TaskboardApp.BINDINGS if b.key == "r"]
    assert [(b.action, b.priority) for b in binds] == [(ex("seat", "row", "action"), False)]
    assert len(TaskboardApp.BINDINGS) == len(KEYMAP)


def test_tc_7413_also_only_on_the_r_row():
    """TC-7413 (LLR-5972.1/5; re-baselined R-BE-B11-6 for Batch 11 inc11B LLR-6110.1):
    KEYMAP has `seat.keymap_len_after + 1` (78) rows; only `r Postmortem` and inc11B's
    `D Project info` carry `also` (`the P list`), every other row has `""`."""
    from taskboard.keymap import KEYMAP
    assert len(KEYMAP) == ex("seat", "keymap_len_after") + 1
    allowed = {ex("seat", "row", "action"), "project_info"}
    with_also = {k.action: k.also for k in KEYMAP if k.also}
    assert with_also == {a: "the P list" for a in allowed}


def test_tc_7418_readme_row():
    """TC-7418 (LLR-5972.6/1): the README's Keys table holds `seat.readme_row` once, right
    after the row that starts `seat.readme_after` (`p` Plan).
    NC no README row: the row is missing: RED."""
    lines = fx.README.read_text(encoding="utf-8").splitlines()
    row = ex("seat", "readme_row")
    assert lines.count(row) == 1
    i = lines.index(row)
    assert lines[i - 1].startswith(ex("seat", "readme_after")), lines[i - 1]


# =========================================================================== #
# HLR-5973 — the axis span and the columns (TC-7421, layer 0), the glyph table (TC-7425)
# =========================================================================== #
def _axis_case(ref, pid, size):
    pm = ref.compile(pid)
    a = ex("frames", pid, size, "axis")
    cols = ex("frames", pid, size, "cols")
    lo, hi, clipped = pmv("axis_span")(pm)
    assert (lo.isoformat(), hi.isoformat()) == (a["lo"], a["hi"])
    assert list(clipped) == []
    got_cols, ax, cut = pmv("cols_for")(fx.bw_of(size), pm)
    assert (ax.start.isoformat(), ax.k, ax.w, ax.tc) == (a["start"], a["k"], a["w"],
                                                         a["today_cell"])
    assert bool(cut) is a["cut"]
    assert {f: getattr(got_cols, f) for f in cols} == cols


def test_tc_7421_axis_p_acme_196x62(ref):
    """TC-7421 (LLR-5973.3/1): Acme's span `frames.p-acme.196x62.axis` (lo, hi) and the axis
    and columns `cols_for` gives at the body width. NC take every slip value: see TC-7421/11."""
    _axis_case(ref, "p-acme", "196x62")


def test_tc_7421_axis_p_acme_194x29(ref):
    """TC-7421 (LLR-5973.3/2): `frames.p-acme.194x29.axis`."""
    _axis_case(ref, "p-acme", "194x29")


def test_tc_7421_axis_p_acme_80x24(ref):
    """TC-7421 (LLR-5973.3/3): `frames.p-acme.80x24.axis` (k 2, the narrow tier)."""
    _axis_case(ref, "p-acme", "80x24")


def test_tc_7421_axis_p_initech_196x62(ref):
    """TC-7421 (LLR-5973.3/4): `frames.p-initech.196x62.axis` (hi holds the moved stage end)."""
    _axis_case(ref, "p-initech", "196x62")


def test_tc_7421_axis_p_initech_194x29(ref):
    """TC-7421 (LLR-5973.3/5): `frames.p-initech.194x29.axis`."""
    _axis_case(ref, "p-initech", "194x29")


def test_tc_7421_axis_p_initech_80x24(ref):
    """TC-7421 (LLR-5973.3/6): `frames.p-initech.80x24.axis`."""
    _axis_case(ref, "p-initech", "80x24")


def test_tc_7421_axis_p_app_196x62(ref):
    """TC-7421 (LLR-5973.3/7): `frames.p-app.196x62.axis` (a pre-log project)."""
    _axis_case(ref, "p-app", "196x62")


def test_tc_7421_axis_p_app_194x29(ref):
    """TC-7421 (LLR-5973.3/8): `frames.p-app.194x29.axis`."""
    _axis_case(ref, "p-app", "194x29")


def test_tc_7421_axis_p_app_80x24(ref):
    """TC-7421 (LLR-5973.3/9): `frames.p-app.80x24.axis`."""
    _axis_case(ref, "p-app", "80x24")


def test_tc_7425_glyph_table_one_cell():
    """TC-7425 (LLR-5973.7/1): every entry of `glyphs` is one cell wide and East Asian Width
    N, Na or A, as the examples state and as Rich and `unicodedata` measure it here; `◂` and
    `⇥` are in it, and so is every glyph of the postmortem's own key rows (`PM_KEYS` shows).
    NC `🚧` (2 cells, W) for the opened mark: outside the table (TC-7425/2)."""
    table = ex("glyphs")
    assert "◂" in table and "⇥" in table
    shows = "".join(row[1] for row in pmv("PM_KEYS"))    # the key line's own glyphs
    assert {ch for ch in shows if ord(ch) > 127} <= set(table), shows
    for g, row in table.items():
        assert cell_len(g) == row["cell_len"] == 1, g
        assert unicodedata.east_asian_width(g) == row["east_asian_width"], g
        assert row["east_asian_width"] in ("N", "Na", "A"), g


# =========================================================================== #
# HLR-5974 — the head and the legend (layer 0)
# =========================================================================== #
def _chip():
    return views.board_chip_text((fx.DEV_NAME, fx.DEV_COLOUR))


def test_tc_7429_head_unknown_plan(ref):
    """TC-7429 (LLR-5974.4/1): Acme with the summary's `planned_days` and `delta` unknown →
    `variants.head_unknown_plan_196x62` (`plan — wd → actual 68 wd`, no delta, no percent).
    NC f-strings over R2's values: `plan None wd`: RED."""
    pm = fx.v_unknown_plan(ref.compile("p-acme"))
    got = plain(pmv("head_text")(pm, _chip(), 196, TODAY))
    assert got == ex("variants", "head_unknown_plan_196x62")
    assert "None" not in got


def test_tc_7429_chip_with_no_planned_size(ref):
    """TC-7429 (LLR-5974.4/7): a stage with no planned size and 6 actual days → the chip
    `formats.chips.actual_only` (`—→6wd`). NC `None→6wd`: RED."""
    _fn, (n, width) = fx.script_inputs()["calls"]["chips"]["actual_only"]
    st = a_stage(ref, planned_days=n.planned_days, actual_days=n.actual_days, delta=n.delta)
    got = plain(pmv("stage_chip")(st, width))
    assert got == ex("formats", "chips", "actual_only")


def test_tc_7430_legend_mixed(ref):
    """TC-7430 (LLR-5974.5/3): Acme with one of five stages planned from stored values →
    `variants.legend_mixed_196x62` (`… · 1 of 5 stages as they are now`).
    NC read the first stage only: `the plan as kept` alone: RED."""
    pm = fx.v_mixed(ref.compile("p-acme"))
    assert plain(pmv("legend_text")(pm, 196)) == ex("variants", "legend_mixed_196x62")


def test_tc_7431_legend_key_basis_today(ref):
    """TC-7431 (LLR-5974.6/6): Campaña Globex with the end basis `today` → the full key and no
    `▼` piece (`variants.basis_today_196x62.legend`).
    NC always `▼ closed`: the legend names a `▼` it does not draw: RED."""
    pm = fx.v_basis_today(ref.compile("p-globex"))
    got = plain(pmv("legend_text")(pm, 196))
    assert got == ex("variants", "basis_today_196x62", "legend")
    assert "▼" not in got


# =========================================================================== #
# HLR-5975 — the chips, the cells, the right part (layer 0)
# =========================================================================== #
def _chip_case(ref, key):
    _fn, (n, width) = fx.script_inputs()["calls"]["chips"][key]
    st = a_stage(ref, planned_days=n.planned_days, actual_days=n.actual_days, delta=n.delta,
                 state="done", so_far=None)
    return plain(pmv("stage_chip")(st, width)), ex("formats", "chips", key)


def test_tc_7433_chip_over(ref):
    """TC-7433 (LLR-5975.2/1): 10 planned, 13 actual, +3 → `formats.chips.over`.
    NC no sign part: `10→13wd`: RED."""
    got, want = _chip_case(ref, "over")
    assert got == want


def test_tc_7433_chip_within(ref):
    """TC-7433 (LLR-5975.2/2): 5, 5, 0 → `formats.chips.within` (` =`)."""
    got, want = _chip_case(ref, "within")
    assert got == want


def test_tc_7433_chip_under(ref):
    """TC-7433 (LLR-5975.2/3): 9, 7, −2 → `formats.chips.under` (` -2`)."""
    got, want = _chip_case(ref, "under")
    assert got == want


def test_tc_7433_chip_narrow_over(ref):
    """TC-7433 (LLR-5975.2/4): under a 10-cell chip only the sign part → `formats.chips.
    narrow_over` (`+3`). NC the long form cut: `10→13…`: RED."""
    got, want = _chip_case(ref, "narrow_over")
    assert got == want


def test_tc_7433_chip_planned_only(ref):
    """TC-7433 (LLR-5975.2/5): no actual → `<planned>wd` (`formats.chips.planned_only`)."""
    got, want = _chip_case(ref, "planned_only")
    assert got == want


def test_tc_7433_chip_actual_only(ref):
    """TC-7433 (LLR-5975.2/7): no planned size → `—→<actual>wd` (`formats.chips.actual_only`)."""
    got, want = _chip_case(ref, "actual_only")
    assert got == want


def test_tc_7434_stage_cells_past_size(ref):
    """TC-7434 (LLR-5975.3/1): a stage planned Sep 28–Oct 9, done Sep 28–Oct 14, R2's size end
    Oct 9 (an input) → `formats.stage_past.cells`: `┣`, `━` through the size end, `┅` past
    it, `┫` on the closed day. NC ignore `size_end`: the `┅` are `━`: RED."""
    fp = ex("formats", "stage_past")
    st = a_stage(ref, planned_start=day(fp["planned"][0]), planned_end=day(fp["planned"][1]),
                 planned_days=fp["planned_days"], start=day(fp["actual"][0]),
                 closed=day(fp["actual"][1]), state="done", size_end=day(fp["size_end"]))
    cells = pmv("stage_cells")(fx.formats_axis(), st, fx.formats_end(), "sky")
    assert cells_text(cells) == fp["cells"]
    assert "┅" in fp["cells"]


def test_tc_7434_stage_cells_without_size_end(ref):
    """TC-7434 (LLR-5975.3/3): the same stage with no size end (R2's None) → every actual
    cell `━` (`formats.stage_past_no_size_end`). NC `┅` from the planned end: RED."""
    fp = ex("formats", "stage_past")
    st = a_stage(ref, planned_start=day(fp["planned"][0]), planned_end=day(fp["planned"][1]),
                 planned_days=fp["planned_days"], start=day(fp["actual"][0]),
                 closed=day(fp["actual"][1]), state="done", size_end=None)
    cells = pmv("stage_cells")(fx.formats_axis(), st, fx.formats_end(), "sky")
    assert cells_text(cells) == ex("formats", "stage_past_no_size_end")


def test_tc_7434_stage_cells_active(ref):
    """TC-7434 (LLR-5975.3/2): an active stage (the script's `active`, R2's size end Dec 4)
    running to today → `formats.stage_active.cells`, ending `▶`.
    NC draw `┫` for an active stage: RED."""
    a = fx.script_inputs()["active"]
    st = a_stage(ref, planned_start=a.planned_start, planned_end=a.planned_end,
                 planned_days=a.planned_days, start=a.start, closed=a.closed, state=a.state,
                 size_end=day(ex("formats", "stage_active", "size_end")))
    cells = pmv("stage_cells")(fx.formats_axis(), st, TODAY, "sky")
    got = cells_text(cells)
    assert got == ex("formats", "stage_active", "cells")
    assert got.rstrip()[-1] == ex("formats", "stage_active", "end_glyph")


def test_tc_7434_size_end_agrees_with_r2s_delta(ref):
    """TC-7434 (LLR-5975.3/9, R-E3-B9-19): for every stage of R2's fixture with a positive
    delta, the working days in (R2's `size_end`, closed] on the board's calendar equal R2's
    `delta` — 8 stages, 0 mismatches (`r2_seam.size_end_check`), so painting `┅` after
    `size_end` paints exactly the days past the planned size.
    The view's `stage_cells` on each such stage paints `━` through `size_end`'s cell and `┅`
    from there to the closed day's `┫`.
    NC a `size_end` one working day late: every row mismatches: RED."""
    want = ex("r2_seam", "size_end_check")
    assert want["mismatch"] == []
    stage_cells, cols_for = pmv("stage_cells"), pmv("cols_for")
    got = {}
    for p in ref.board.projects:
        pm = ref.compile(p.id)
        _cols, ax, _cut = cols_for(195, pm)
        for r in pm.stages.rows:
            if r.delta is not None and r.delta > 0 and r.size_end is not None \
                    and r.closed is not None:
                between = dates.workdays_between(r.size_end, r.closed, r2.CAL)
                got[f"{p.id}:{r.stage_id}"] = {"size_end": r.size_end.isoformat(),
                                               "closed": r.closed.isoformat(),
                                               "delta": r.delta, "between": between}
                assert between == r.delta, (p.id, r.stage_id)
                g = cells_text(stage_cells(ax, r, pm.end, "sky"))
                k, z = ax.end_cell(r.size_end), ax.end_cell(r.closed)
                inside = [x for x in range(ax.cell(r.start), z) if 0 <= x < ax.w]
                assert all(g[x] in "┣━" for x in inside if x <= k), (p.id, r.stage_id, g)
                assert all(g[x] == "┅" for x in inside if x > k), (p.id, r.stage_id, g)
                if 0 <= z < ax.w:
                    assert g[z] == "┫", (p.id, r.stage_id, g)
    assert got == want["rows"]


def test_tc_7435_stage_right_all_bits(ref):
    """TC-7435 (LLR-5975.4/6): a done stage started 8 wd late with 1 roadblock, 1 date moved
    later and 1 task added → `formats.start_shift_right` (`started 8 wd late · ▲ 1 · 1 slip ·
    +1 added`). NC `1 slips`: RED."""
    _fn, args = fx.script_inputs()["calls"]["start_shift_right"]
    n, shift = args[1], args[2]
    st = a_stage(ref, state=n.state, actual_days=n.actual_days, why=n.why, start_shift=shift)
    # integrator fix (R-E4-B9-I8 proposed): the code's order is (stage, shift, slips, added,
    # rbs), the start shift passed as the stage's own `start_shift`; 1 roadblock, 1 slip, 1 added
    got = plain(pmv("stage_right")(st, st.start_shift, 1, 1, 1))
    assert got == ex("formats", "start_shift_right")


# =========================================================================== #
# HLR-5976 — the roadblock cells and the owner bars (layer 0)
# =========================================================================== #
def _roadblock(ref, followups=None):
    fr = ex("formats", "roadblock")
    pm = ref.compile("p-acme")
    Span = fx.need("taskboard.postmortem", "SilentSpan")
    silent = tuple(Span(day(a), day(b), dates.workdays_between(day(a) - fx.ONE, day(b),
                                                               r2.CAL))
                   for a, b in fr["silent"])
    return R(pm.roadblocks.rows[0], opened=day(fr["opened"]), resolved=day(fr["resolved"]),
             followups=tuple(day(d) for d in (followups or fr["followups"])), silent=silent)


def test_tc_7438_roadblock_cells(ref):
    """TC-7438 (LLR-5976.3/1): opened Oct 1, follow-ups Oct 2 and 7, silent Oct 9–12,
    resolved Oct 13 → `formats.roadblock.cells`; each mark on its `cell_of` cell.
    NC no silent span: the `┄` are `─`: RED."""
    fr = ex("formats", "roadblock")
    ax = fx.formats_axis()
    got = cells_text(pmv("roadblock_cells")(ax, _roadblock(ref), fx.formats_end()))
    assert got == fr["cells"]
    co = fr["cell_of"]
    assert got[co["opened"]] == "▲" and got[co["resolved"]] == "✓"
    assert [got[x] for x in co["followups"]] == ["•"] * len(co["followups"])
    for a, b in co["silent"]:
        assert set(got[a:b + 1]) == {"┄"}


def test_tc_7438_followup_drawn_over_a_span(ref):
    """TC-7438 (LLR-5976.3/2): a follow-up day inside a silent span is drawn `•` over the
    span's `┄` (follow-ups are painted after the spans). The follow-up's glyph is read off
    `formats.roadblock.cells`. NC paint the follow-ups before the spans: `┄`: RED."""
    fr = ex("formats", "roadblock")
    ax = fx.formats_axis()
    mark = fr["cells"][fr["cell_of"]["followups"][0]]
    inside = day(fr["silent"][0][0]) + fx.ONE
    rb = _roadblock(ref, followups=[*fr["followups"], inside.isoformat()])
    got = cells_text(pmv("roadblock_cells")(ax, rb, fx.formats_end()))
    assert got[ax.cell(inside)] == mark


def _owner_bar(key):
    _fn, args = fx.script_inputs()["calls"]["owner_bars"][key]
    return plain(pmv("owner_bar")(*args)).rstrip()


def test_tc_7439_owner_bar():
    """TC-7439 (LLR-5976.4/3): 14 days open, 3 silent, 2 cells a day, a 40-cell field →
    `formats.owner_bars.open14_silent3_per2_w40` (`━` for 11 days, `┄` for 3).
    NC `━` for every open day: RED."""
    assert _owner_bar("open14_silent3_per2_w40") == \
        ex("formats", "owner_bars", "open14_silent3_per2_w40")


def test_tc_7439_owner_bar_clipped():
    """TC-7439 (LLR-5976.4/4): 90 days at 1 cell a day in 40 cells → clipped at the field
    (`formats.owner_bars.over_field_open90_per1_w40`). NC no clip: 90 cells: RED."""
    got = _owner_bar("over_field_open90_per1_w40")
    assert got == ex("formats", "owner_bars", "over_field_open90_per1_w40")
    assert cell_len(got) <= fx.script_inputs()["calls"]["owner_bars"][
        "over_field_open90_per1_w40"][1][3]


# =========================================================================== #
# HLR-5977..HLR-5981 — entries, slips, phases, notes (layer 0)
# =========================================================================== #
def _cols_ax(pm, bw=195):
    cols, ax, _cut = pmv("cols_for")(bw, pm)
    return cols, ax


def test_tc_7442_one_scale_for_every_kind(ref):
    """TC-7442 (LLR-5977.2/3): Acme with one roadblock week raised to 2 entries →
    `variants.entries_two_heights` (rule `tallest 2`; that week `█`, every 1-entry week of
    every kind `▄`). NC each kind on its own tallest week: the notes' weeks draw `█`: RED."""
    pm = fx.v_two_heights(ref.compile("p-acme"))
    cols, ax = _cols_ax(pm)
    got = [plain(x).rstrip() for x in pmv("entry_rows")(_x(pm, ref.board, cols, ax, 195))]
    want = ex("variants", "entries_two_heights")
    assert got == [want["rule"], *want["rows"]]


def test_tc_7447_slip_cells_and_right(ref):
    """TC-7447 (LLR-5979.2/1): the values Nov 18 → Nov 25 → Dec 1 → Dec 2 → `formats.slip.cells`
    (`◇` on the first, `◆` on each later one, `╌` between) on the cells `cell_of`; a task-due
    row of those values ends with the right part `formats.slip.right`.
    NC draw only the first and last values: the middle `◆` are `╌`: RED."""
    fs = ex("formats", "slip")
    ax = fx.formats_axis()
    values = tuple(day(v) for v in fs["values"])
    got = cells_text(pmv("slip_cells")(ax, values))
    assert got == fs["cells"]
    assert [got[x] for x in fs["cell_of"]] == ["◇"] + ["◆"] * (len(values) - 1)
    pm = ref.compile("p-acme")
    row = next(r for r in pm.slips.rows if r.scope == "task")
    row = R(row, values=values, slips=len(values) - 1)
    one = R(pm, slips=R(pm.slips, rows=(row,)))
    painted = [plain(x) for x in pmv("slip_rows")(_x(one, ref.board, fx.formats_cols(), ax,
                                                     ex("formats", "axis", "body_width")))]
    assert any(x.rstrip().endswith(fs["right"]) for x in painted), painted


def test_tc_7447_a_far_value_is_clipped(ref):
    """TC-7447 (LLR-5979.2/3): a value off the field (2062) is drawn on the edge cell as `▸`
    (`formats.slip_far`). NC no clip: the row has no `▸` and the walk is cut: RED."""
    ff = ex("formats", "slip_far")
    got = cells_text(pmv("slip_cells")(fx.formats_axis(), tuple(day(v) for v in ff["values"])))
    assert got == ff["cells"]
    assert got[-1] == ff["last_glyph"]


def _phase_bar(key):
    _fn, args = fx.script_inputs()["calls"]["phase_bars"][key]
    return plain(pmv("phase_bar")(*args)).rstrip()


def test_tc_7449_phase_bar():
    """TC-7449 (LLR-5980.2/2): median 2, p90 3, top 10, 100 cells → `formats.phase_bars.
    median2_p90_3_top10_w100` (4 cells a day: `━`×8, `╌`×4, `┤`).
    NC scale on 1 cell a day: `━━╌┤`: RED."""
    assert _phase_bar("median2_p90_3_top10_w100") == \
        ex("formats", "phase_bars", "median2_p90_3_top10_w100")


def test_tc_7449_phase_bar_clipped():
    """TC-7449 (LLR-5980.2/3): median 20, p90 61 in 40 cells → `━` to the edge and `▸`
    (`formats.phase_bars.clipped_median20_p90_61_top10_w40`). NC no clip: RED."""
    assert _phase_bar("clipped_median20_p90_61_top10_w40") == \
        ex("formats", "phase_bars", "clipped_median20_p90_61_top10_w40")


def test_tc_7450_no_lead_row_when_empty(ref, tmp_path):
    """TC-7450 (LLR-5980.3/2): Acme with the lead's count 0 → the PHASE LEAD TIMES rows
    `variants.lead_count_0_rows`, no lead row. NC always the lead row: RED."""
    pm = fx.v_lead_0(ref.compile("p-acme"))
    cols, ax = _cols_ax(pm)
    assert list(ref.board.phases)        # the code reads the phases off the Ctx's board
    got = [plain(x).rstrip() for x in pmv("phase_rows")(_x(pm, ref.board, cols, ax, 195))]
    assert got == ex("variants", "lead_count_0_rows")


def test_tc_7451_stages_note_first(ref):
    """TC-7451 (LLR-5981.1/3): Acme with a stages note → the note is the body's first row
    (`   ◌ <note>`), the project row follows (`variants.stages_note_rows`).
    NC drop the notes: the project row first: RED."""
    pm = fx.v_stage_note(ref.compile("p-acme"))
    cols, ax = _cols_ax(pm)
    got = [plain(x).rstrip() for x in pmv("stage_rows")(_x(pm, ref.board, cols, ax, 195))]
    assert got[:2] == ex("variants", "stages_note_rows")


def _unread_params(fn) -> set:
    """The parameters of `fn` its body never reads (an `ast.Name` load)."""
    import ast
    import inspect
    import textwrap
    tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    loads = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)
             and isinstance(n.ctx, ast.Load)}
    return set(inspect.signature(fn).parameters) - loads


def test_tc_e5_b9_11_one_cut_helper_and_no_dead_ctx_field():
    """TC-E5-B9-11 (E5-B9-11, inspection; no behaviour changes): the postmortem cuts a stored
    string with the Plan's own `_lit` — one helper, so the two screens cannot cut a name
    differently — every field of `Ctx` is read by a painter (`x.<field>`), and `body_rows`
    reads every parameter it takes. NC a copy of `_lit` in the module, `Ctx.today` set and
    never read: RED."""
    import ast
    import inspect
    from taskboard import plan_view
    ctx = pmv("Ctx")
    assert pmv("_lit") is plan_view._lit
    tree = ast.parse(inspect.getsource(inspect.getmodule(ctx)))
    read = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)
            and isinstance(n.value, ast.Name) and n.value.id == "x"}
    assert set(ctx._fields) - read == set()
    assert _unread_params(pmv("body_rows")) == set()
