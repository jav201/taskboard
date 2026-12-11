"""incB1 — the owner's band rulings (batch 2026-12-10-batch-01 · US-5101 ·
HLR-5101..5102 · LLR-5101.1–5101.5 · LLR-5102.1–5102.4 · AT-5101..5102).

The independent tester's file for group B1 (the kanban and chain-map band
rules).  Every expected value comes from the requirement's own example
(`01-requirements.md` §1 fixtures and §4 thresholds) or is computed HERE from
the committed fixtures (`tests/multi_board_fixture.py`, `tests/kg_board.py`,
fixture F of `tests/test_project_finish.py`) — never counted by hand, never
taken from the product's new code.  A date, position or width is asserted only
on the text the fixtures/renders actually produce.

The private seams (`_band_facts`, `band_rule_facts`, `_chainmap_band_rule`,
`render_kanban`, `render_chainmap`) are reached LAZILY inside each test body
(`importlib.import_module("taskboard.views")` + attribute access), so this file
collects on the base tree and each test fails RED on its own there.

The `cb239a1` frames the 196-equality thresholds are judged against live in
`tests/band_shed_base_frames.json` (written by the committed generator
`tests/make_band_shed_base_frames.py`); the tests load that file, never retype
a frame.

Nothing here writes the operator's home folder or the clipboard: the boards
live in `tmp_path` and `tests/conftest.py` already points `Path.home()` at a
temporary folder.
"""
from __future__ import annotations

import importlib
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len

import kg_board
import multi_board_fixture as mfb
import test_project_finish as tpf

BASE_FRAMES_PATH = Path(__file__).with_name("band_shed_base_frames.json")
#: the band lines the APP paints at 196x62 on the base (AT-5102): the app opens
#: `kg_board` with API Platform on track, so these differ from the direct renders
#: (written by `tests/make_band_shed_app_frames.py`, run on the base tree)
APP_FRAMES_PATH = Path(__file__).with_name("band_shed_app_frames.json")


# --------------------------------------------------------------------------- #
# the seams, reached lazily (the file must collect on the base tree)
# --------------------------------------------------------------------------- #
def _views():
    return importlib.import_module("taskboard.views")


def _models():
    return importlib.import_module("taskboard.models")


def _app_mod():
    return importlib.import_module("taskboard.app")


def _base_frames() -> dict:
    return json.loads(BASE_FRAMES_PATH.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# the requirement's own laws, re-derived here (never the product's code)
# --------------------------------------------------------------------------- #
def _law_due(due: date, today: date) -> str:
    """The `project …` due fact (LLR-5102.2/.3/.4): `project <N>d late` /
    `project due today` / `project due +Nd` — calendar days."""
    n = (due - today).days
    if n < 0:
        return f"project {-n}d late"
    if n == 0:
        return "project due today"
    return f"project due +{n}d"


# --------------------------------------------------------------------------- #
# band-line extraction (the text the renderers actually paint)
# --------------------------------------------------------------------------- #
def _kanban_bands(b, today, width, height=60) -> dict[str, str]:
    v = _views()
    lines = v.render_kanban(b, False, None, today, width=width,
                            height=height).plain.split("\n")
    return {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith("▐ ")}


def _chainmap_bands(b, today, width, height=60) -> dict[str, str]:
    v = _views()
    lines = v.render_chainmap(b, False, None, today, width=width,
                              height=height).plain.split("\n")
    return {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith("─▌")}


def _band_for(b, name: str, today: date, width: int = 196):
    """The KanbanBand whose name starts with `name` (the band seat)."""
    v = _views()
    plan = v.kanban_plan(b, False, None, today, width, 60)
    for band in plan.bands:
        if band.name.startswith(name):
            return band
    raise AssertionError(f"{name!r} not among {[x.name for x in plan.bands]}")


def _find_band(bands: dict[str, str], name: str) -> str:
    for key, ln in bands.items():
        if key.startswith(name):
            return ln
    raise AssertionError(f"{name!r} not among {sorted(bands)}")


_DUE_SEG = re.compile(r" · project (due \+\d+d|due today)")


def _text_part(line: str) -> str:
    """A band line without its trailing rule fill (`─`, `┼`, spaces): the facts only."""
    return line.rstrip("─┼ ")


def _after_r_own_2(bands: dict[str, str]) -> dict[str, str]:
    """The base frames' text parts with the change R-OWN-2 makes on purpose: a band
    whose finish is on a future due loses its `project due …` fact (LLR-5102.1,
    R-E4-1); every other band is unchanged (LLR-5101.5)."""
    return {n: _text_part(_DUE_SEG.sub("", ln) if " · on the due" in ln else ln)
            for n, ln in bands.items()}


_GAP = re.compile(r" · ▲?\d+ ?(?:wd|d) (?:spare|over)")
#: a run of rule fill: its length follows the text beside it, so it is compared as one mark
_FILL = re.compile(r"[─┼]{2,}")


def _masked(bands: dict[str, str]) -> dict[str, str]:
    """Text parts with the plan-finish gap amount masked: incB3 (HLR-5124) rewrites the
    amount and its unit on purpose (`3d spare` -> `3 wd spare`), and its own tests
    judge that amount; everything else on the band must still equal the base."""
    return {n: _FILL.sub("─…", _GAP.sub(" · <gap>", _text_part(ln))) for n, ln in bands.items()}


_CHAIN_FACTS = re.compile(r"\d+ linked|\d+ open not linked|critical chain")


def _keeps_other_facts(narrow: str, wide: str) -> bool:
    """LLR-5101.2's rule: a narrow chain-map band that still draws `ends` draws every
    other fact the wide (196) band draws."""
    return "ends" not in narrow or all(f in narrow for f in _CHAIN_FACTS.findall(wide))


def _project_end(b, pid: str) -> date | None:
    return _models().project_end(b, pid)


# --------------------------------------------------------------------------- #
# the fixtures, loaded from the committed builders
# --------------------------------------------------------------------------- #
def _fixture_f(tmp_path) -> object:
    return tpf.fixture_f(tmp_path / "fixture-f.json")


def _kg(tmp_path) -> object:
    return kg_board.build(tmp_path / "kg.json")


def _main(tmp_path) -> object:
    return mfb.build_board(tmp_path, "main")


def _retail_rag_due_today(tmp_path) -> object:
    """A Retail RAG copy whose committed due and finish are both TODAY (the
    `on the due` + `due today` arm of LLR-5102.1)."""
    m = _models()
    today = mfb.TODAY
    p = m.Project(name="Retail RAG · pilot", color="sky",
                  due_date=today.isoformat(), id="pmr")
    t = m.Task(title="Pilot sign-off", project_id="pmr", phase="Backlog",
               due_date=today.isoformat(), milestone=True, id="tr5")
    return m.Board([p], [t], Path(tmp_path) / "retail-rag-due-today.json")


# =========================================================================== #
# HLR-5101 — the `ends` fact is the first a band gives up
# =========================================================================== #
def test_TC_5201_the_kanban_band_sheds_ends_before_its_milestone_run(tmp_path):
    """LLR-5101.1 (amended by R-E4-1): Retail RAG at 80 draws its milestone run and no
    `ends`; at 118 it draws `ends Nov 1 · on the due` with the same run (the due it
    replaces is omitted, LLR-5102.1); fixture F at 196 draws every project band's
    `ends` fact."""
    v = _views()
    m = _models()
    mb = _main(tmp_path)
    milestone = mb.task_by_id("tr5")
    assert milestone.milestone
    mark = "◆ " + tpf._md(m.parse_iso(milestone.due_date))       # `◆ Nov 1`
    line80 = _find_band(_kanban_bands(mb, mfb.TODAY, 80), "Retail RAG")
    assert mark in line80, line80                   # the milestone run is drawn
    assert "ends" not in line80, line80             # the ends fact is shed
    end = _project_end(mb, "pmr")
    due = m.parse_iso(mb.project_by_id("pmr").due_date)
    line118 = _find_band(_kanban_bands(mb, mfb.TODAY, 118), "Retail RAG")
    assert tpf._law_text(end, due) in line118, line118   # R-E4-1: it fits at 118
    assert mark in line118 and milestone.title in line118, line118   # run unchanged

    f = _fixture_f(tmp_path)
    bands = _kanban_bands(f, tpf.TODAY, 196)
    for name in ("Portal", "Signals", "Refresh"):
        end = _project_end(f, name)
        due = m.parse_iso(f.project_by_id(name).due_date)
        assert tpf._law_text(end, due) in bands[name], (name, bands[name])


def test_TC_5202_the_chainmap_band_sheds_ends_before_its_other_facts(tmp_path):
    """LLR-5101.2 (amended by R-E4-2): at 118 and 80 every band that draws `ends` also
    draws every other fact it draws at 196; at 118 Mobile App sheds `ends` and keeps
    `open not linked`; at 80 Website Redesign and API Platform do; at 196 every band
    draws its `ends` fact."""
    kg = _kg(tmp_path)
    wide = _chainmap_bands(kg, kg_board.TODAY, 196)
    for width in (118, 80):
        for name, line in _chainmap_bands(kg, kg_board.TODAY, width).items():
            assert _keeps_other_facts(line, wide[name]), (width, name, line)
    for name in ("Mobile App",):
        line = _find_band(_chainmap_bands(kg, kg_board.TODAY, 118), name)
        assert "open not linked" in line, (name, line)
        assert "ends" not in line, (name, line)
    for name in ("Website Redesign", "API Platform"):
        line = _find_band(_chainmap_bands(kg, kg_board.TODAY, 80), name)
        assert "open not linked" in line, (name, line)
        assert "ends" not in line, (name, line)
    for name, line in _chainmap_bands(kg, kg_board.TODAY, 196).items():
        assert "ends" in line, (name, line)


def test_TC_5203_the_ends_fact_keeps_its_base_place(tmp_path):
    """LLR-5101.3: fixture F at 196 — every `ends` fact sits at the same cell
    offset as on `cb239a1` (kanban: after the counts, before `project …`;
    chain map: right after the name)."""
    f = _fixture_f(tmp_path)
    base = _base_frames()
    for name in ("Portal", "Signals", "Refresh"):
        base_line = base["fixture_f"]["kanban"][name]
        new_line = _kanban_bands(f, tpf.TODAY, 196)[name]
        assert "ends" in base_line, base_line
        assert new_line.index("ends") == base_line.index("ends"), \
            (name, new_line, base_line)
    for name in ("Portal", "Signals", "Refresh"):
        base_line = base["fixture_f"]["chainmap"][name]
        new_line = _chainmap_bands(f, tpf.TODAY, 196)[name]
        assert new_line.index("ends") == base_line.index("ends"), \
            (name, new_line, base_line)


@pytest.mark.parametrize("width", [80, 118, 196])
def test_TC_5204_every_band_line_is_exactly_the_view_width(tmp_path, width):
    """LLR-5101.4: the three fixture boards at 80, 118 and 196, both views —
    every band line `cell_len` == width."""
    for b, today in ((_fixture_f(tmp_path), tpf.TODAY),
                     (_kg(tmp_path), kg_board.TODAY),
                     (_main(tmp_path), mfb.TODAY)):
        for bands in (_kanban_bands(b, today, width),
                      _chainmap_bands(b, today, width)):
            for name, ln in bands.items():
                assert cell_len(ln) == width, (name, cell_len(ln), ln)


def test_TC_5205_the_196_frames_equal_the_base(tmp_path):
    """LLR-5101.5: fixture F and `kg_board` at 196, both views — every band line
    equals the `cb239a1` frame (the committed base frames), except the `project due …`
    fact R-OWN-2 removes from a band whose finish is on a future due (LLR-5102.1).
    Re-baselined under HLR-5124 (incB3): the gap amount and unit are masked on both
    sides (incB3 changes them on purpose and judges them itself); the committed base
    frames stay the `cb239a1` frames."""
    f = _fixture_f(tmp_path)
    kg = _kg(tmp_path)
    base = _base_frames()
    assert _masked(_kanban_bands(f, tpf.TODAY, 196)) == _masked(base["fixture_f"]["kanban"])
    assert _masked(_chainmap_bands(f, tpf.TODAY, 196)) == _masked(base["fixture_f"]["chainmap"])
    assert _masked(_kanban_bands(kg, kg_board.TODAY, 196)) == \
        _masked(_after_r_own_2(base["kg_board"]["kanban"]))
    assert _masked(_chainmap_bands(kg, kg_board.TODAY, 196)) == _masked(base["kg_board"]["chainmap"])


# =========================================================================== #
# HLR-5102 — the kanban band does not repeat the due
# =========================================================================== #
def test_TC_5211_the_kanban_band_does_not_repeat_the_due(tmp_path):
    """LLR-5102.1: Retail RAG at 196 has `ends Nov 1 · on the due` and no
    `project due`; a copy whose due is today has `on the due` and no
    `due today`."""
    v = _views()
    m = _models()
    mb = _main(tmp_path)
    band = _band_for(mb, "Retail RAG", mfb.TODAY, 196)
    facts, _ = v.band_rule_facts(mb, band, mfb.TODAY, False, 196)
    texts = [f[0] for f in facts]
    end = _project_end(mb, "pmr")
    due = m.parse_iso(mb.project_by_id("pmr").due_date)
    assert tpf._law_text(end, due) in "".join(texts), (end, due, texts)
    assert not any("project due" in t for t in texts), texts

    copy = _retail_rag_due_today(tmp_path)
    band2 = _band_for(copy, "Retail RAG", mfb.TODAY, 196)
    facts2, _ = v.band_rule_facts(copy, band2, mfb.TODAY, False, 196)
    texts2 = [f[0] for f in facts2]
    assert tpf._law_text(mfb.TODAY, mfb.TODAY) in "".join(texts2), texts2
    assert not any("due today" in t for t in texts2), texts2


def test_TC_5212_a_late_due_is_not_repeated(tmp_path):
    """LLR-5102.2 (amended by the owner's verdict i2, R-OWN-3): Retail RAG read
    on TODAY 2026-11-04 draws `ends Nov 1 · on the due` and NO `project 3d late`
    — the band does not repeat a due its finish already names, past or not.
    Why that loses nothing: the band's own milestone still says `3d late`
    (`◆ Nov 1 Pilot sign-off · 3d late`), so the lateness stays on the line."""
    v = _views()
    m = _models()
    mb = _main(tmp_path)
    today = date(2026, 11, 4)
    band = _band_for(mb, "Retail RAG", today, 196)
    facts, _ = v.band_rule_facts(mb, band, today, False, 196)
    texts = [f[0] for f in facts]
    end = _project_end(mb, "pmr")                          # Nov 1 (the milestone)
    due = m.parse_iso(mb.project_by_id("pmr").due_date)    # Nov 1
    assert end == due
    assert tpf._law_text(end, due) in "".join(texts), (end, texts)
    assert not any(" · project " in t for t in texts), (due, today, texts)
    line = _find_band(_kanban_bands(mb, today, 196), "Retail RAG")
    assert _law_due(due, today).removeprefix("project ") in line, line


def test_TC_5213_the_due_is_drawn_when_the_ends_fact_is_shed(tmp_path):
    """LLR-5102.3: Retail RAG at 80 draws `project due +12d` and no `ends`."""
    m = _models()
    mb = _main(tmp_path)
    line = _find_band(_kanban_bands(mb, mfb.TODAY, 80), "Retail RAG")
    due = m.parse_iso(mb.project_by_id("pmr").due_date)
    assert "ends" not in line, line
    assert _law_due(due, mfb.TODAY) in line, line


def test_TC_5214_spare_and_over_gaps_keep_the_due(tmp_path):
    """LLR-5102.4: fixture F at 196 — Portal's `3 wd spare` and Signals'
    `▲1 wd over` bands keep their `project due …` fact.
    Re-baselined under HLR-5124 (incB3)."""
    m = _models()
    f = _fixture_f(tmp_path)
    bands = _kanban_bands(f, tpf.TODAY, 196)
    for name, tid in (("Portal", "t-ship"), ("Signals", "t-lab")):
        end = m.parse_iso(f.task_by_id(tid).due_date)
        due = m.parse_iso(f.project_by_id(name).due_date)
        assert tpf._law_text(end, due) in bands[name], (name, bands[name])
        assert _law_due(due, tpf.TODAY) in bands[name], (name, bands[name])


# =========================================================================== #
# the black-box acceptance tests (through keys with Textual's pilot)
# =========================================================================== #
def _freeze(monkeypatch, today: date) -> None:
    class _Today(date):
        @classmethod
        def today(cls):
            return today
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


def _saved(b) -> str:
    app_mod = _app_mod()
    b.settings[app_mod.RENUMBER_NOTICE_KEY] = True
    b.save()
    return b.path


def _mk_app(path):
    return _app_mod().TaskboardApp(board_path=str(path), team_sync_interval=1e9)


def _painted(app) -> list[str]:
    return str(app.query_one("#board").render()).split("\n")


def _band_lines(lines: list[str], marker: str) -> dict[str, str]:
    return {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith(marker)}


@pytest.mark.parametrize("size", [(80, 24), (118, 30)])
async def test_AT_5101_narrow_widths(tmp_path, monkeypatch, size):
    """AT-5101: `multi_board_fixture` key 4 (kanban) — Retail RAG's band shows
    `◆ Nov 1 …`, `project due +12d` and no `ends`; `kg_board` key 6 (chain
    map) — the LLR-5101.2 bands show their `open not linked` count; every line
    is exactly the painted width."""
    m = _models()
    width, _height = size

    mb = _main(tmp_path)
    milestone = mb.task_by_id("tr5")
    mark = "◆ " + tpf._md(m.parse_iso(milestone.due_date))
    due = m.parse_iso(mb.project_by_id("pmr").due_date)
    due_fact = _law_due(due, mfb.TODAY)
    _freeze(monkeypatch, mfb.TODAY)
    app = _mk_app(_saved(mb))
    async with app.run_test(size=size, notifications=True) as pilot:
        await pilot.press("4")
        await pilot.pause()
        lines = _painted(app)
        w = cell_len(lines[0])
        assert all(cell_len(ln) == w for ln in lines), \
            [(i, cell_len(ln)) for i, ln in enumerate(lines) if cell_len(ln) != w]
        rag = _find_band(_band_lines(lines, "▐ "), "Retail RAG")
        assert mark in rag, rag
        if width == 80:                              # shed first (R-OWN-1)
            assert due_fact in rag, rag
            assert "ends" not in rag, rag
        else:                                        # it fits at 118 (R-E4-1)
            assert "ends" in rag and due_fact not in rag, rag

    kg = _kg(tmp_path)
    _freeze(monkeypatch, kg_board.TODAY)
    app2 = _mk_app(_saved(kg))
    names = ("Mobile App",) if width == 118 \
        else ("Website Redesign", "API Platform")      # R-E4-2
    async with app2.run_test(size=size, notifications=True) as pilot:
        await pilot.press("6")
        await pilot.pause()
        lines = _painted(app2)
        w = cell_len(lines[0])
        assert all(cell_len(ln) == w for ln in lines)
        chain = _band_lines(lines, "─▌")
        for name in names:
            line = _find_band(chain, name)
            assert "open not linked" in line, (name, line)
            assert "ends" not in line, (name, line)


async def test_AT_5102_the_owners_width(tmp_path, monkeypatch):
    """AT-5102: both boards at 196x62, keys 4 and 6 — every band carries its
    `ends` fact at its base place; Retail RAG reads `ends Nov 1 · on the due`
    with no `project due`; fixture F and `kg_board` bands equal the frames the app
    painted on the base (`band_shed_app_frames.json`), but for R-OWN-2's due.
    Re-baselined under HLR-5124 (incB3): the gap amount and unit are masked on both
    sides; the committed app frames stay the base frames."""
    m = _models()
    base = json.loads(APP_FRAMES_PATH.read_text(encoding="utf-8"))
    size = (196, 62)

    mb = _main(tmp_path)
    end = _project_end(mb, "pmr")
    due = m.parse_iso(mb.project_by_id("pmr").due_date)
    finish = tpf._law_text(end, due)
    _freeze(monkeypatch, mfb.TODAY)
    app = _mk_app(_saved(mb))
    async with app.run_test(size=size, notifications=True) as pilot:
        await pilot.press("4")
        await pilot.pause()
        rag = _find_band(_band_lines(_painted(app), "▐ "), "Retail RAG")
        assert finish in rag, rag
        assert "project due" not in rag, rag

    f = _fixture_f(tmp_path)
    _freeze(monkeypatch, tpf.TODAY)
    app_f = _mk_app(_saved(f))
    async with app_f.run_test(size=size, notifications=True) as pilot:
        await pilot.press("4")
        await pilot.pause()
        assert _masked(_band_lines(_painted(app_f), "▐ ")) == _masked(base["fixture_f"]["kanban"])
        await pilot.press("6")
        await pilot.pause()
        assert _masked(_band_lines(_painted(app_f), "─▌")) == _masked(base["fixture_f"]["chainmap"])

    kg = _kg(tmp_path)
    _freeze(monkeypatch, kg_board.TODAY)
    app_kg = _mk_app(_saved(kg))
    async with app_kg.run_test(size=size, notifications=True) as pilot:
        await pilot.press("4")
        await pilot.pause()
        assert _masked(_band_lines(_painted(app_kg), "▐ ")) == \
            _masked(_after_r_own_2(base["kg_board"]["kanban"]))
        await pilot.press("6")
        await pilot.pause()
        assert _masked(_band_lines(_painted(app_kg), "─▌")) == _masked(base["kg_board"]["chainmap"])
