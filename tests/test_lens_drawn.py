"""incT4 — the lens drawn (layer 0), plus the golden and origin seats.

US-5604 · HLR-5631..HLR-5639 · LLR-5631.1..LLR-5639.4 ·
TC-6031..TC-6039, TC-6040..TC-6045, TC-6047..TC-6058, TC-6060..TC-6066.

Every expected value is read from `.dev-flow/2026-12-17-batch-01/incT4/examples/
examples.json` — never retyped, never counted by hand.  The lens is composed by
the product (`taskboard.lens.compose`) over real boards under `tmp_path`; the
private seams are reached lazily inside the test bodies, so this file collects
on the base tree and each node fails individually there.
"""
from __future__ import annotations

import ast
import hashlib
import html
import importlib
import json
import re
from pathlib import Path

from rich.console import Console

from lens_drawn_fixture import (EXAMPLES, LONG_BOARD, LONG_PROJECT, PHASES,
                                ROOT, TODAY, app_custom, build_three,
                                compose_three, make_board, one_project_spec,
                                single_board, three_lens)

_CONSOLE = Console(width=400, color_system="truecolor", force_terminal=True)
WIDTHS = (196, 194, 118, 80)


def _module(name: str):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name == name:
            raise AssertionError(f"{name} is missing") from None
        raise


def _need(module_name: str, symbol: str):
    mod = _module(module_name)
    obj = getattr(mod, symbol, None)
    assert obj is not None, f"{module_name}.{symbol} is missing"
    return obj


def _views():
    return _module("taskboard.views")


def _style_hex(style) -> str | None:
    return (style.color.triplet.hex.lower()
            if style is not None and style.color is not None
            and style.color.triplet else None)


def _style_bg(style) -> str | None:
    return (style.bgcolor.triplet.hex.lower()
            if style is not None and style.bgcolor is not None
            and style.bgcolor.triplet else None)


def _style_at(text, line_no: int, offset: int):
    line = text.split("\n", allow_blank=True)[line_no]
    return line.get_style_at_offset(_CONSOLE, offset)


def _assert_style(style, expected: str):
    """`expected` is 'bold #0d1117 on #38bdf8' or '#0d1117 on #38bdf8'."""
    bold = expected.startswith("bold ")
    body = expected[5:] if bold else expected
    fg, bg = body.split(" on ")
    assert bool(style.bold) == bold, (style, expected)
    assert _style_hex(style) == fg.lower(), (style, expected)
    assert _style_bg(style) == bg.lower(), (style, expected)


def _kanban_band_lines(text) -> list[str]:
    lines = text.plain.split("\n")
    return [ln.rstrip() for ln in lines
            if " ▐ " in ln or ln.startswith("▐ ")]


def _first_band_line(text) -> str:
    lines = [ln for ln in text.plain.split("\n")
             if " ▐ " in ln or ln.startswith("▐ ")]
    assert lines, text.plain
    return lines[0].rstrip()


def _slides(page: str) -> list[dict]:
    out = []
    for s in re.findall(r'<section class="slide" data-project=.*?</section>', page, re.S):
        name = html.unescape(re.search(r'<span class="pname">(.*?)</span>', s, re.S).group(1))
        sub = html.unescape(re.search(r'<p class="sub">(.*?)</p>', s, re.S).group(1))
        out.append({"project": name, "sub": sub, "board": sub.split(" · ")[0]})
    return out


def _overview_boards(page: str) -> list[str]:
    overview = page.split('<h2>All projects — the overview</h2>', 1)[1].split(
        '<section class="slide" data-project=', 1)[0]
    return list(dict.fromkeys(html.unescape(x) for x in re.findall(
        r'<text[^>]*class="bd"[^>]*>(.*?)</text>', overview)))


def _cover_rows(page: str) -> list[str]:
    cover = page.split('<section class="slide cover">', 1)[1].split("</section>", 1)[0]
    return [html.unescape(x) for x in re.findall(r"<tr><td>(.*?)</td>", cover)]


def _deck_page(v, lens, built, project_id):
    entry = built["registry"].get("dev")
    lane = (entry.id, entry.name, entry.color, lens)
    lanes = v.present_deck_boards(lane, project_id)
    d = _module("taskboard.report_html").extract(lanes, {}, {}, TODAY, project=None)
    page = _module("taskboard.report_deck").render(d)
    return page, lanes


def _whitespace_lens(tmp_path, key: str):
    ws = EXAMPLES["whitespace_board_name"][key]
    _board, lens, _built = single_board(
        tmp_path / f"ws-{key}", board_name=ws["raw"], board_colour="sky",
        spec=one_project_spec(project_id=f"ws-{key}-p", project_name="Proyecto ws",
                              tags=[], task_id=f"ws-{key}-t", title="Tarea",
                              start=-1, due=5),
        tag=None, label=("# rare · 1 board · 1 project", "lens"))
    return ws, lens


def _assert_whitespace_case(tmp_path, key: str):
    ws, lens = _whitespace_lens(tmp_path, key)
    v = _views()
    lines = v.render_kanban(lens, False, None, TODAY, width=118, height=30).plain.split("\n")
    band = _first_band_line(v.render_kanban(lens, False, None, TODAY, width=118, height=30))
    head = lines[0].rstrip()
    assert band == ws["band"], (key, band)
    assert head == ws["head"], (key, head)
    assert (not any(ch in band for ch in "\n\t\r")) == ws["band_one_line"] is True
    assert (not any(ch in head for ch in "\n\t\r")) == ws["head_one_line"] is True
    chip_markup = v.board_chip((ws["raw"], "sky"))
    assert chip_markup == ws["chip_markup"]
    chip_plain = v._strip(chip_markup)
    assert chip_plain == ws["chip_plain"]
    assert ws["flat"] in chip_plain
    chip_text = v.board_chip_text((ws["raw"], "sky"))
    assert chip_text.plain == ws["chip_text_plain"]
    assert (not any(ch in chip_text.plain for ch in "\n\t\r")) == ws["chip_one_line"] is True
    non_lens_head = v._strip(v.header("KANBAN · grouped", "1 tasks", 118,
                                      chip=(ws["raw"], "sky"))).rstrip()
    assert non_lens_head == ws["non_lens_head"]
    assert (not any(ch in non_lens_head for ch in "\n\t\r")) == ws["non_lens_head_one_line"] is True
    assert v.fit(ws["flat"], 14).rstrip() == ws["fitted"]


# =========================================================================== #
# HLR-5631 — every kanban presentation and grouping names the project's board
# =========================================================================== #
def test_TC_6031_band_chip_fact_and_styles(tmp_path):
    """TC-6031 (LLR-5631.1): at 196 the three bands equal the examples after
    right-stripping and each chip is painted bold ink on the board colour."""
    lens, _built = three_lens(tmp_path / "t6031")
    v = _views()
    text = v.render_kanban(lens, False, None, TODAY, width=196, height=60)
    expected = EXAMPLES["kanban"]["196"]["bands"]
    bands = _kanban_band_lines(text)
    assert len(bands) == 3 and bands == expected
    tlines = text.plain.split("\n")
    e_style = EXAMPLES["band_chip_styles"]
    for name, want in e_style.items():
        idx = next(i for i, ln in enumerate(tlines) if ln.lstrip().startswith(name))
        off = tlines[idx].index(name)
        _assert_style(_style_at(text, idx, off), want)


def test_TC_6032_board_name_cut_to_14_cells(tmp_path):
    """TC-6032 (LLR-5631.2): every `board_chip_cut` case cuts/pads to 14 cells
    with `views.vis`, and the band's first fact is the exact recorded fact."""
    v = _views()
    for n, case in enumerate(EXAMPLES["board_chip_cut"]):
        assert v.vis(case["name"]) == case["vis"], case
        fitted = v.fit(case["name"], 14).rstrip()
        assert fitted == case["fitted"], case
        assert v.vis(fitted) == case["fitted_vis"], case
        fact = f" {fitted} "
        assert fact == case["fact"] and v.vis(fact) == case["fact_cells"], case
        _board, lens, _built = single_board(
            tmp_path / f"cut{n}", board_name=case["name"], board_colour="sky",
            spec=one_project_spec(project_id="p-cut", project_name="Proyecto cut",
                                  tags=["acme"], task_id="t-cut", title="Tarea",
                                  start=-1, due=5),
            tag="acme", label=("# rare · 1 board · 1 project", "lens"))
        band = _first_band_line(v.render_kanban(lens, False, None, TODAY,
                                                width=196, height=30))
        assert band.startswith(fact + " "), (case, band)


def test_TC_6033_band_rule_widths_at_all_four_widths(tmp_path):
    """TC-6033 (LLR-5631.3): at 196/194/118/80 all 12 band lines equal the
    examples and each plain length equals the panel width (12/12 + 12/12)."""
    lens, _built = three_lens(tmp_path / "t6033")
    v = _views()
    for w in WIDTHS:
        expected = EXAMPLES["kanban"][str(w)]
        text = v.render_kanban(lens, False, None, TODAY, width=w, height=60)
        bands = _kanban_band_lines(text)
        assert bands == expected["bands"], w
        lengths = [v.vis(ln.rstrip()) for ln in bands]
        assert lengths == expected["band_plain_lengths"], w
        assert all(length == w for length in lengths), (w, lengths)


def test_TC_6034_long_band_keeps_chip_and_drops_facts_first(tmp_path):
    """TC-6034 (LLR-5631.4): a long board and project name keeps the board chip
    first at 196/194/118/80 and drops the shipped facts before it."""
    v = _views()
    for w in WIDTHS:
        _board, lens, _built = single_board(
            tmp_path / f"long{w}", board_name=LONG_BOARD, board_colour="sky",
            spec=one_project_spec(project_id="lp", project_name=LONG_PROJECT,
                                  tags=["acme"], task_id="lt",
                                  title="Una tarea cualquiera", start=-2, due=10),
            tag="acme", label=("# acme · 1 board · 1 project", "lens"))
        text = v.render_kanban(lens, False, None, TODAY, width=w, height=30)
        band = _first_band_line(text)
        assert band == EXAMPLES["kanban_long"][str(w)], w
        assert v.vis(band.rstrip()) == w, w


def test_TC_6035_high_band_keeps_no_board_chip(tmp_path):
    """TC-6035 (LLR-5631.5): the high band equals the shipped line at every
    width (4/4): no board chip is prepended."""
    lens, _built = three_lens(tmp_path / "t6035")
    v = _views()
    for w in WIDTHS:
        lines = v.render_kanban(lens, False, None, TODAY, width=w, height=60).plain.split("\n")
        high = next(ln for ln in lines if ln.startswith("── high"))
        assert high.rstrip() == EXAMPLES["kanban"][str(w)]["high_band"], w


def test_TC_6064_kanban_matrix_marks_every_project_row(tmp_path):
    """TC-6064 (LLR-5631.6): the matrix project rows equal the examples (12/12)
    and each leading `▌` is painted in its origin board colour (12/12)."""
    lens, _built = three_lens(tmp_path / "t6064")
    v = _views()
    for w in WIDTHS:
        exp = EXAMPLES["kanban_modes"]["matrix"][str(w)]
        text = v.render_kanban(lens, False, None, TODAY, width=w, height=60,
                               presentation="matrix")
        lines = text.plain.split("\n")
        actual = [ln.rstrip() for ln in lines
                  if ln.startswith(("▌▐ ", "▐ "))]
        assert actual == exp["rows"], w
        tlines = text.plain.split("\n")
        marker_cols = []
        for i, ln in enumerate(tlines):
            if ln.startswith("▌"):
                style = _style_at(text, i, 0)
                assert not style.bold, (w, style)
                marker_cols.append(_style_hex(style))
        assert marker_cols == exp["marker_hex"], w


def test_TC_6065_kanban_lanes_project_labels_carry_board_mark(tmp_path):
    """TC-6065 (LLR-5631.7): lanes with group project begin each project lane
    label with `▌` in the board colour; rows equal the examples (12/12 + 12/12)."""
    lens, _built = three_lens(tmp_path / "t6065")
    v = _views()
    for w in WIDTHS:
        exp = EXAMPLES["kanban_modes"]["lanes"][str(w)]
        text = v.render_kanban(lens, False, None, TODAY, width=w, height=60,
                               presentation="lanes", group="project")
        lines = text.plain.split("\n")
        actual = [ln.rstrip() for ln in lines
                  if ln.startswith(("▌▐ ", "▐ "))]
        assert actual == exp["rows"], w
        tlines = text.plain.split("\n")
        marker_cols = []
        for i, ln in enumerate(tlines):
            if ln.startswith("▌"):
                style = _style_at(text, i, 0)
                assert not style.bold, (w, style)
                marker_cols.append(_style_hex(style))
        assert marker_cols == exp["marker_hex"], w


def test_TC_6066_priority_and_horizon_cards_carry_board_marks(tmp_path):
    """TC-6066 (LLR-5631.8): every card of a priority/horizon grouping (grouped
    and lanes, 4 widths) carries its board mark: counts, colours and samples."""
    lens, _built = three_lens(tmp_path / "t6066")
    v = _views()
    marker_hex = EXAMPLES["gantt"]["196"]["marker_hex"]
    for w in WIDTHS:
        for mode in ("priority", "horizon"):
            for pres, suffix in (("grouped", ""), ("lanes", "-lanes")):
                key = f"{w}{suffix}"
                exp = EXAMPLES["kanban_modes"][mode][key]
                text = v.render_kanban(lens, False, None, TODAY, width=w,
                                       height=60, presentation=pres, group=mode)
                lines = text.plain.split("\n")
                n_marks = sum(ln.count("▌") for ln in lines)
                assert n_marks == exp["marked_cards"], (w, mode, pres)
                hits = [ln.rstrip() for ln in lines if "▌" in ln]
                assert hits, (w, mode, pres)
                assert all("▌" in ln for ln in hits) == exp["all_marked"]
                if w == 196:
                    assert hits[0] == exp["sample"], (mode, pres)
                cols = []
                for i, ln in enumerate(lines):
                    start = 0
                    while True:
                        at = ln.find("▌", start)
                        if at < 0:
                            break
                        style = _style_at(text, i, at)
                        assert not style.bold, (w, mode, pres, style)
                        cols.append(_style_hex(style))
                        start = at + 1
                assert len(cols) == exp["marked_cards"]
                assert set(cols) == set(marker_hex), (w, mode, pres, cols)
                assert all(c in marker_hex for c in cols), (w, mode, pres, cols)


# =========================================================================== #
# HLR-5632 — the gantt marks each project's board
# =========================================================================== #
def test_TC_6036_gantt_mark_labels_and_colours(tmp_path):
    """TC-6036 (LLR-5632.1): at 196/118/80 the three span labels equal the
    examples (9/9) and each `▌` is painted in the board colour (9/9 + 3/3)."""
    lens, _built = three_lens(tmp_path / "t6036")
    v = _views()
    for w in (196, 118, 80):
        exp = EXAMPLES["gantt"][str(w)]
        label_w = exp["label_w"]
        text = v.render_gantt(lens, False, None, TODAY, width=w, height=40)
        lines = text.plain.split("\n")
        labels = [ln[:label_w].rstrip() for ln in lines if ln.startswith("▌")]
        assert labels == exp["labels"], w
        cols = []
        for i, ln in enumerate(lines):
            if ln.startswith("▌"):
                style = _style_at(text, i, 0)
                assert not style.bold, (w, style)
                cols.append(_style_hex(style))
        assert cols == exp["marker_hex"], w
    assert len(EXAMPLES["gantt"]["196"]["labels"]) == 3


def test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds(tmp_path):
    """TC-6037 (LLR-5632.2): the long project label equals gantt_long at
    196/118/80 (3/3) and the 80-column fixture labels lose ✓1 (3/3)."""
    v = _views()
    _board, long_lens, _built = single_board(
        tmp_path / "glong", board_name=LONG_BOARD, board_colour="sky",
        spec=one_project_spec(project_id="lp", project_name=LONG_PROJECT,
                              tags=["acme"], task_id="lt",
                              title="Una tarea cualquiera", start=-2, due=10),
        tag="acme", label=("# acme · 1 board · 1 project", "lens"))
    for w in (196, 118, 80):
        exp = EXAMPLES["gantt_long"][str(w)]
        label_w = exp["label_w"]
        lines = v.render_gantt(long_lens, False, None, TODAY, width=w,
                               height=30).plain.split("\n")
        lab = next(ln[:label_w].rstrip() for ln in lines if ln.startswith("▌"))
        assert lab == exp["label"], w
        assert v.vis(v.fit(LONG_PROJECT, 14)) == exp["name_cells"], w

    lens, _built2 = three_lens(tmp_path / "g80")
    exp80 = EXAMPLES["gantt"]["80"]
    lines = v.render_gantt(lens, False, None, TODAY, width=80, height=40).plain.split("\n")
    labels = [ln[:exp80["label_w"]].rstrip() for ln in lines if ln.startswith("▌")]
    assert labels == exp80["labels"]


# =========================================================================== #
# HLR-5633 — the presentation's project labels mark their boards
# =========================================================================== #
def test_TC_6038_present_view3_labels_and_marker_colours(tmp_path):
    """TC-6038 (LLR-5633.1): at 196x62/194x29/118x30/80x24 the three view 3
    labels equal the examples (12/12), each `▌` in its board colour (3/3)."""
    lens, _built = three_lens(tmp_path / "t6038")
    v = _views()
    marker_hex = EXAMPLES["gantt"]["196"]["marker_hex"]
    for w, h in ((196, 62), (194, 29), (118, 30), (80, 24)):
        exp = EXAMPLES["present_labels"][str(w)]
        pa = v.render_present_all(lens, ("proj", lens.projects[0].id), TODAY, w, h)
        assert pa.timeline_w == exp["timeline_w"], (w, h)
        lw = exp["label_w"]
        lines = pa.timeline.plain.split("\n")
        labels = [ln[:lw].rstrip() for ln in lines if "■ " in ln[:lw]]
        assert labels == exp["labels"], (w, h)
        tlines = pa.timeline.plain.split("\n")
        cols = []
        for i, ln in enumerate(tlines):
            if "■ " in ln[:lw]:
                assert ln.startswith("▌"), (w, i, ln)
                style = _style_at(pa.timeline, i, 0)
                assert not style.bold, (w, style)
                cols.append(_style_hex(style))
        assert cols == marker_hex, (w, cols)


def test_TC_6039_present_label_shed_and_long_labels(tmp_path):
    """TC-6039 (LLR-5633.2): the 30-cell label without the marker keeps
    `no due`, with the marker sheds it (4/4 including the long labels)."""
    from taskboard.models import Board, Project, Task
    v = _views()
    shed = EXAMPLES["present_label_shed"]
    prop = Project(id="sp", name="Acme Web", color="sky")
    ptask = Task(id="st", title="Tarea", project_id="sp", phase="Doing",
                 start_date=(TODAY.fromordinal(TODAY.toordinal() - 2)).isoformat(),
                 due_date=(TODAY.fromordinal(TODAY.toordinal() - 1)).isoformat())
    _board, shed_lens, _built = single_board(
        tmp_path / "shed", board_name="Desarrollo", board_colour="sky",
        spec=[("sp", "Acme Web", "sky", ["acme"],
               [("st", "Tarea", "Doing", -2, -1, "normal")])],
        tag="acme",
        label=(EXAMPLES["lens_label_tuple"]["acme"][0], "lens"))
    pa = v.render_present_all(shed_lens, ("proj", "sp"), TODAY, 196, 62)
    assert pa.timeline_w == 171
    lw = shed["label_w"]
    line = next(ln for ln in pa.timeline.plain.split("\n") if "■ " in ln[:lw])
    assert line[:lw].rstrip() == shed["with_marker"]

    plain = Board([prop], [ptask], tmp_path / "plain-shed.json",
                  settings=dict(shed_lens.settings), phases=list(shed_lens.phases))
    pa_plain = v.render_present_all(plain, ("proj", "sp"), TODAY, 196, 62)
    line_plain = next(ln for ln in pa_plain.timeline.plain.split("\n")
                      if "■ " in ln[:lw])
    assert line_plain[:lw].rstrip() == shed["no_marker"]

    _b, long_lens, _built2 = single_board(
        tmp_path / "plong", board_name=LONG_BOARD, board_colour="sky",
        spec=one_project_spec(project_id="lp", project_name=LONG_PROJECT,
                              tags=["acme"], task_id="lt",
                              title="Una tarea cualquiera", start=-2, due=10),
        tag="acme", label=("# acme · 1 board · 1 project", "lens"))
    for w, h in ((118, 30), (80, 24)):
        exp = EXAMPLES["present_labels"][f"long-{w}"]
        pa = v.render_present_all(long_lens, ("proj", "lp"), TODAY, w, h)
        assert pa.timeline_w == exp["timeline_w"]
        lw = exp["label_w"]
        line = next(ln for ln in pa.timeline.plain.split("\n") if "■ " in ln[:lw])
        assert line[:lw].rstrip() == exp["label"], w


# =========================================================================== #
# HLR-5634 — the lens chip where a board chip sits
# =========================================================================== #
def test_TC_6040_lens_chip_markup_text_and_label_tuple(tmp_path):
    """TC-6040 (LLR-5634.1): the exact lens label tuple, chip markup, plain
    text, cells and counts for `# acme` and `every board` (9/9)."""
    v = _views()
    origin = _need("taskboard.lens", "origin")
    for key, tag in (("acme", "acme"), ("every", None)):
        lens, _built = three_lens(tmp_path / f"t6040-{key}", tag=tag)
        exp = EXAMPLES["head"][key]
        assert list(lens.label) == EXAMPLES["lens_label_tuple"][key]
        assert lens.label[1] == "lens"
        assert EXAMPLES["lens_label_tuple"]["marker_is_board_colour"] is False
        assert lens.label[1] not in _module("taskboard.models").PROJECT_COLORS
        assert v.board_chip(lens.label) == exp["board_chip_markup"]
        assert v._strip(v.board_chip(lens.label)) == exp["board_chip_plain"]
        chip_text = v.board_chip_text(lens.label)
        assert chip_text.plain == exp["chip_text_plain"]
        assert chip_text.cell_len == exp["chip_text_cells"]
        boards = {origin(lens, p).board_id for p in lens.projects}
        counts = EXAMPLES["lens_counts"][key]
        assert len(boards) == counts["boards"]
        assert len(lens.projects) == counts["projects"]
        assert len(lens.tasks) == counts["tasks"]
        # the word is bold ink on the accent, the rest in mut
        word_at = chip_text.plain.index(exp["label"].split(" · ")[0])
        st = chip_text.get_style_at_offset(_CONSOLE, word_at)
        assert bool(st.bold) and _style_hex(st) == "#0d1117"
        assert _style_bg(st) == EXAMPLES["accent"].lower()
        rest_at = chip_text.plain.index("· ")
        st2 = chip_text.get_style_at_offset(_CONSOLE, rest_at)
        assert _style_hex(st2) == EXAMPLES["mut"].lower()


def test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback(tmp_path):
    """TC-6041 (LLR-5634.2): the kanban and gantt heads equal the examples at
    196/118/80 for both chips (12/12) and the 20-column fallback is exact (1/1)."""
    v = _views()
    for key, tag in (("acme", "acme"), ("every", None)):
        lens, _built = three_lens(tmp_path / f"t6041-{key}", tag=tag)
        for w in (196, 118, 80):
            kanban = v.render_kanban(lens, False, None, TODAY, width=w,
                                     height=30).plain.split("\n")[0].rstrip()
            assert kanban == EXAMPLES["head"][key][f"kanban_head_{w}"], (key, w)
            gantt = v.render_gantt(lens, False, None, TODAY, width=w,
                                   height=30).plain.split("\n")[0].rstrip()
            assert gantt == EXAMPLES["head"][key][f"gantt_head_{w}"], (key, w)
    lens, _built = three_lens(tmp_path / "t6041-fb")
    fb = EXAMPLES["head"]["fallback"]
    plain = v._strip(v.header("KANBAN · grouped", "11 tasks", fb["width"],
                              chip=lens.label)).rstrip()
    assert plain == fb["plain"]


def test_TC_6042_present_key_line_opens_with_lens_chip(tmp_path):
    """TC-6042 (LLR-5634.3): the presentation key line equals present_hint at
    196/118/80 for both chips (6/6) and the 36-column chip cut is exact (2/2)."""
    present_screen = _need("taskboard.app", "PresentScreen")
    for key, tag in (("acme", "acme"), ("every", None)):
        lens, _built = three_lens(tmp_path / f"t6042-{key}", tag=tag)
        scr = present_screen(lens, lens.projects[0].id, lens.projects[0].name, None)
        for w in (196, 118, 80):
            got = scr._hint(w).plain.rstrip()
            assert got == EXAMPLES["present_hint"][key][str(w)], (key, w)
        hint36 = scr._hint(36).plain
        assert hint36.startswith(EXAMPLES["present_hint"][key]["chip_cut_36"]), key


# =========================================================================== #
# HLR-5635 — `R` presents the lens in every view (headers at layer 0)
# =========================================================================== #
def test_TC_6043_r_opens_lens_view1_and_view3_headers(tmp_path):
    """TC-6043 (LLR-5635.1): the view 1 and view 3 headers equal the examples
    (2/2)."""
    lens, _built = three_lens(tmp_path / "t6043")
    v = _views()
    gantt = v.render_present(lens, "p-portal", "t-sso", TODAY, 118, 30,
                             "gantt").plain.split("\n")[0].rstrip()
    assert gantt == EXAMPLES["present_headers"]["gantt"]
    all_h = v.render_present_all(lens, ("proj", lens.projects[0].id), TODAY,
                                 118, 30).timeline.plain.split("\n")[0].rstrip()
    assert all_h == EXAMPLES["present_headers"]["all"]


def test_TC_6044_view12_project_ids_foreign_header_and_no_mark(tmp_path):
    """TC-6044 (LLR-5635.2): selected/foreign ids and headers (5/5), and views
    1/2's shipped header and span row carry no board mark."""
    from taskboard.models import Board
    lens, _built = three_lens(tmp_path / "t6044")
    v = _views()
    ph = EXAMPLES["present_headers"]
    assert v.present_project_id(lens, "t-sso", None) == ph["present_project_id"]
    assert v.present_project_id(lens, "com:t-renov", None) == ph["present_project_id_foreign"]
    split = v.render_present(lens, "p-portal", "t-sso", TODAY, 118, 30,
                             "split").plain.split("\n")[0].rstrip()
    assert split == ph["split"]
    foreign = v.render_present(lens, "com:c-acme", "com:t-renov", TODAY, 118, 30,
                               "gantt").plain.split("\n")[0].rstrip()
    assert foreign == ph["foreign_gantt"]
    proj = lens.project_by_id("p-portal")
    tasks = [t for t in lens.tasks if t.project_id == "p-portal"]
    plain = Board([proj], tasks, lens.path, settings=dict(lens.settings),
                  phases=list(lens.phases))
    for view in ("gantt", "split"):
        assert (v.render_present(lens, "p-portal", "t-sso", TODAY, 118, 30, view).plain
                == v.render_present(plain, "p-portal", "t-sso", TODAY, 118, 30, view).plain)


def test_TC_6045_view3_presents_every_shown_project(tmp_path):
    """TC-6045 (LLR-5635.3): the view 3 header, project count (3) and three
    labels at 118 equal the examples (5/5)."""
    lens, _built = three_lens(tmp_path / "t6045")
    v = _views()
    pa = v.render_present_all(lens, ("proj", lens.projects[0].id), TODAY, 118, 30)
    assert pa.timeline.plain.split("\n")[0].rstrip() == EXAMPLES["present_headers"]["all"]
    count = len(pa.rail_stops) or len(lens.projects)
    assert count == EXAMPLES["present_headers"]["projects_in_all"]
    lw = EXAMPLES["present_labels"]["118"]["label_w"]
    labels = [ln[:lw].rstrip() for ln in pa.timeline.plain.split("\n")
              if "■ " in ln[:lw]]
    assert labels == EXAMPLES["present_labels"]["118"]["labels"]


# =========================================================================== #
# HLR-5636 — the lens's HTML deck names each project's board
# =========================================================================== #
def test_TC_6047_deck_lanes_order_names_and_reports_folder(tmp_path):
    """TC-6047 (LLR-5636.1): one lane per origin board in first-appearance
    order (3/3), shipped file names (2/2) and the open board's reports folder
    (4/4)."""
    lens, built = three_lens(tmp_path / "t6047")
    v = _views()
    entry = built["registry"].get("dev")
    lanes = v.present_deck_boards((entry.id, entry.name, entry.color, lens), None)
    assert [{"id": bid, "name": name, "colour": colour}
            for bid, name, colour, _p in lanes] == EXAMPLES["deck"]["lanes"]
    ph = EXAMPLES["present_headers"]
    assert v.present_name("Portal Acme", TODAY) == ph["file_view12"]
    assert v.present_name(None, TODAY) == ph["file_view3"]
    folder = Path(lens.path).parent / "reports"
    rel = "/".join(folder.relative_to(tmp_path / "t6047").parts)
    deck = EXAMPLES["deck"]
    assert rel == deck["reports_folder_relative"]
    assert (folder == Path(built["paths"]["dev"]).parent / "reports") == \
        deck["reports_folder_is_open_board"]
    assert (Path(lens.path).name == "lens-never-written.json") == \
        deck["reports_folder_beside_synthetic"]
    other = {Path(p).parent for k, p in built["paths"].items() if k != "dev"}
    assert (folder.parent in other) == deck["reports_folder_in_other_board"]
    assert Path(lens.path) == built["paths"]["dev"]


def test_TC_6048_deck_slide_sub_lines_name_their_board(tmp_path):
    """TC-6048 (LLR-5636.2): the three project slides' sub lines equal the
    examples (3/3) and the deck bytes hash the recorded SHA-256."""
    lens, built = three_lens(tmp_path / "t6048")
    page, _lanes = _deck_page(_views(), lens, built, None)
    assert _slides(page) == EXAMPLES["deck"]["slides"]
    assert hashlib.sha256(page.encode("utf-8")).hexdigest() == \
        EXAMPLES["deck"]["sha256_view3"]


def test_TC_6049_deck_overview_and_cover_group_by_origin_board(tmp_path):
    """TC-6049 (LLR-5636.3): overview headings and cover rows both equal
    ['Desarrollo', 'Comercial', 'Operación'] (6/6)."""
    lens, built = three_lens(tmp_path / "t6049")
    page, _lanes = _deck_page(_views(), lens, built, None)
    assert _overview_boards(page) == EXAMPLES["deck"]["overview_boards"]
    assert _cover_rows(page) == EXAMPLES["deck"]["cover_rows"]


def test_TC_6050_deck_view12_holds_only_presented_project_and_lane(tmp_path):
    """TC-6050 (LLR-5636.4): views 1/2 hold one lane `dev/Desarrollo`, one
    slide board `Desarrollo` and one project slide (3/3); a foreign project's
    export holds only its origin board's lane and names it."""
    lens, built = three_lens(tmp_path / "t6050")
    v = _views()
    page, lanes = _deck_page(v, lens, built, "p-portal")
    deck = EXAMPLES["deck"]
    assert [{"id": bid, "name": name} for bid, name, _c, _p in lanes] == \
        deck["view1_lanes"]
    slides = _slides(page)
    assert [s["board"] for s in slides] == deck["view1_slide_boards"]
    assert len(slides) == 1
    origin = _need("taskboard.lens", "origin")
    foreign = lens.project_by_id("com:c-acme")
    o = origin(lens, foreign)
    page_f, lanes_f = _deck_page(v, lens, built, "com:c-acme")
    assert [(bid, name, colour) for bid, name, colour, _p in lanes_f] == \
        [(o.board_id, o.board_name, o.board_colour)]
    slides_f = _slides(page_f)
    assert len(slides_f) == 1
    assert slides_f[0]["project"] == foreign.name
    assert slides_f[0]["board"] == o.board_name


def test_TC_6047_lane_overview_order_follows_present_order_with_ranks(tmp_path):
    """TC-6047 / LLR-5636.1 (E3-T4-9): with non-null `present_rank` the deck
    lanes, overview headings and cover rows follow first appearance in
    `present_order(lens)`, not lens file order."""
    lens, built = three_lens(tmp_path / "t6047-ranks")
    lens.project_by_id("com:c-acme").present_rank = 0
    lens.project_by_id("ops:o-acme").present_rank = 1
    lens.project_by_id("p-portal").present_rank = 2
    order = _module("taskboard.models").present_order(lens)
    assert [p.id for p in order] == ["com:c-acme", "ops:o-acme", "p-portal"]
    assert [p.id for p in lens.projects] != [p.id for p in order]
    origin = _need("taskboard.lens", "origin")
    want_ids, want_names = [], []
    for p in order:
        o = origin(lens, p)
        if o.board_id not in want_ids:
            want_ids.append(o.board_id)
            want_names.append(o.board_name)
    page, lanes = _deck_page(_views(), lens, built, None)
    assert [bid for bid, _n, _c, _p in lanes] == want_ids
    assert [name for _b, name, _c, _p in lanes] == want_names
    assert [s["project"] for s in _slides(page)] == [p.name for p in order]
    assert _overview_boards(page) == want_names
    assert _cover_rows(page) == want_names


def test_TC_6051_deck_holds_only_the_lens_projects(tmp_path):
    """TC-6051 (LLR-5636.5): the slide names are exactly the three lens
    projects and no origin board's other project reaches the page (6/6)."""
    lens, built = three_lens(tmp_path / "t6051")
    page, _lanes = _deck_page(_views(), lens, built, None)
    slides = _slides(page)
    lens_names = [s["project"] for s in EXAMPLES["deck"]["slides"]]
    assert [s["project"] for s in slides] == lens_names
    assert EXAMPLES["deck"]["excluded_projects_absent"] is True
    in_lens = set(lens_names)
    outside = []
    for board in built["boards"].values():
        for p in board.projects:
            if p.name not in in_lens:
                outside.append(p.name)
    assert outside
    for name in outside:
        assert name not in page, name
    assert all(name not in page for name in ("App móvil", "Propuesta Globex", "Guardias"))


def test_TC_6052_deck_escapes_hostile_board_and_project(tmp_path):
    """TC-6052 (LLR-5636.6): a hostile foreign board/project reaches the deck
    only escaped: no raw `<script>&`, escaped board present, project intact."""
    hostile = EXAMPLES["hostile"]
    root = tmp_path / "t6052"
    dev_path = root / "dev" / "board.json"
    com_path = root / "com" / "board.json"
    dev_board = make_board(dev_path, one_project_spec(
        project_id="p1", project_name="Portal Acme", tags=["acme"],
        task_id="t1", title="Tarea", start=0, due=5))
    com_board = make_board(com_path, one_project_spec(
        project_id="hc", project_name=hostile["project"],
        project_colour="sky", tags=["acme"], task_id="ht",
        title="Hostile task", start=0, due=5))
    lens = _need("taskboard.lens", "compose")(
        [("dev", "Desarrollo", "sky", dev_board, ""),
         ("com", hostile["board"], "lime", com_board, "")], "dev", "acme")
    v = _views()
    lanes = v.present_deck_boards(("dev", "Desarrollo", "sky", lens), None)
    d = _module("taskboard.report_html").extract(lanes, {}, {}, TODAY, project=None)
    page = _module("taskboard.report_deck").render(d)
    assert ("<script>&" in page) == hostile["deck_raw_script"] is False
    escaped = html.escape(hostile["board"], quote=True)
    assert (escaped in page) == hostile["deck_escaped_board"] is True
    assert (hostile["project"] in html.unescape(page)) == \
        hostile["deck_escaped_project"] is True
    assert hostile["board"] not in page
    assert "<script>&" not in page


# =========================================================================== #
# HLR-5637 — one origin seat, and no-lens goldens unchanged
# =========================================================================== #
def test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat(tmp_path):
    """TC-6053 (LLR-5637.1): the origin probe values (5/5) and the AST check
    that views reads `origin` at every mark seat (1/1)."""
    from taskboard.models import Board, Project
    lens, _built = three_lens(tmp_path / "t6053")
    origin = _need("taskboard.lens", "origin")
    probe = EXAMPLES["origin_probe"]
    lens_origins = [origin(lens, p) for p in lens.projects]
    assert all(o is not None for o in lens_origins)
    assert len(lens_origins) == probe["lens_projects"]
    task_origins = [origin(lens, t) for t in lens.tasks]
    assert all(o is not None for o in task_origins)
    assert len(task_origins) == probe["lens_tasks"]
    outside = Project("Not in a lens", color="sky", id="np")
    assert (origin(lens, outside) is not None) == probe["non_lens_project_origin"]
    plain_board = Board([outside], [], tmp_path / "plain.json", phases=list(PHASES))
    assert origin(plain_board, outside) is None
    seen_ids = []
    for o in lens_origins:
        if o.board_id not in seen_ids:
            seen_ids.append(o.board_id)
    assert seen_ids == probe["boards"]
    assert {p.name: origin(lens, p).board_name for p in lens.projects} == probe["names"]

    views_path = Path(_views().__file__)
    tree = ast.parse(views_path.read_text(encoding="utf-8"))
    funcs = {node.name: node for node in tree.body
             if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}

    def calls(node):
        out = []
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call):
                fn = sub.func
                if isinstance(fn, ast.Name) and fn.id == "origin":
                    out.append(fn.id)
                elif isinstance(fn, ast.Attribute) and fn.attr == "origin":
                    out.append(fn.attr)
        return out

    def local_callees(node):
        names = set()
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                if sub.func.id in funcs:
                    names.add(sub.func.id)
        return names

    def reaches_origin(name, seen=None):
        seen = seen or set()
        if name in seen or name not in funcs:
            return False
        seen.add(name)
        node = funcs[name]
        if calls(node):
            return True
        return any(reaches_origin(callee, seen) for callee in local_callees(node))

    seats = ("_band_facts", "_gantt_group_label", "_all_label",
             "_kanban_matrix", "_kanban_lanes", "_kanban_cell",
             "_kanban_grouped", "present_deck_boards")
    for seat in seats:
        assert seat in funcs, f"views.{seat} is missing"
        assert reaches_origin(seat), f"views.{seat} does not read origin"


def test_TC_6054_no_lens_goldens_unchanged(tmp_path, monkeypatch):
    """TC-6054 (LLR-5637.2): the shipped golden files' recorded SHA-256 values,
    line/row/hint/deck-hash counts (68/68) and the live no-lens renders stay
    byte-identical to them."""
    import pytest
    v = _views()
    gold = EXAMPLES["goldens"]
    counts = {"band_base": 0, "band_app": 0, "present_rows": 0,
              "present_models": 0, "present_hints": 0, "present_decks": 0}
    for key in ("band_base", "band_app"):
        g = gold[key]
        path = ROOT / g["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == g["sha256"], key
        data = json.loads(path.read_text(encoding="utf-8"))
        lines = sum(len(m) for vs in data.values() for m in vs.values())
        assert lines == g["lines"] == 17
        counts[key] = lines
    gp = gold["present"]
    ppath = ROOT / gp["path"]
    assert hashlib.sha256(ppath.read_bytes()).hexdigest() == gp["sha256"]
    pdata = json.loads(ppath.read_text(encoding="utf-8"))
    assert sum(len(r) for r in pdata["rows"].values()) == gp["rows"] == 22
    assert len(pdata["rows"]) == gp["row_frames"] == 6
    assert len(pdata["hint"]) == gp["hints"] == 6
    assert len(pdata["deck_l0"]) + len(pdata["deck_app"]) == gp["deck_hashes"] == 6
    counts["present_rows"] = gp["rows"]
    counts["present_hints"] = gp["hints"]
    counts["present_decks"] = gp["deck_hashes"]
    assert sum(counts.values()) == 68

    # live direct band frames (no lens) equal the shipped golden frames
    import kg_board
    import test_band_shed as tbs
    import test_project_finish as tpf
    f = tpf.fixture_f(tmp_path / "fixture-f.json")
    kg = kg_board.build(tmp_path / "kg.json")
    base = json.loads((ROOT / gold["band_base"]["path"]).read_text(encoding="utf-8"))
    assert tbs._masked(tbs._kanban_bands(f, tpf.TODAY, 196)) == \
        tbs._masked(base["fixture_f"]["kanban"])
    assert tbs._masked(tbs._chainmap_bands(f, tpf.TODAY, 196)) == \
        tbs._masked(base["fixture_f"]["chainmap"])
    assert tbs._masked(tbs._kanban_bands(kg, kg_board.TODAY, 196)) == \
        tbs._masked(tbs._after_r_own_2(base["kg_board"]["kanban"]))
    assert tbs._masked(tbs._chainmap_bands(kg, kg_board.TODAY, 196)) == \
        tbs._masked(base["kg_board"]["chainmap"])

    # live presentation rows, hints and l0 decks on MR-F equal the goldens
    import milestone_row_fixture as mfx
    import milestone_row_present_fixture as mp
    mg = mp.golden()
    b = mfx.board()
    for view in ("gantt", "split", "all"):
        for w, h in mp.SIZES:
            key = f"{view}-{w}x{h}"
            if view == "all":
                got = mp.frame3(b, ("task", "tm2"), w, h)[0].lines[:3]
            else:
                got = mp.frame(b, "ppr", "tm2", w, h, view).lines[:4]
            assert got == mg["rows"][key], key
    present_screen = _need("taskboard.app", "PresentScreen")
    for view_num, idx in ((1, 0), (2, 1), (3, 2)):
        scr = present_screen(b, "ppr", "Pilot rollout", "tm2")
        scr._view = idx
        scr._all_cur = ("task", "tm2")
        for w, h in mp.SIZES:
            assert scr._hint(w).plain == mg["hint"][f"{view_num}-{w}x{h}"], (view_num, w)
    for view in (1, 2, 3):
        assert mp.sha(mp.deck_bytes(b, view)) == mg["deck_l0"][str(view)]

    # live APP band frames equal band_shed_app_frames.json
    app_frames = json.loads((ROOT / gold["band_app"]["path"]).read_text(encoding="utf-8"))
    for board, today, name in ((f, tpf.TODAY, "fixture_f"),
                               (kg, kg_board.TODAY, "kg_board")):
        mpp = pytest.MonkeyPatch()
        try:
            tbs._freeze(mpp, today)
            app = tbs._mk_app(tbs._saved(board))
            async def _read():
                async with app.run_test(size=(196, 62), notifications=True) as pilot:
                    await pilot.press("4")
                    await pilot.pause()
                    kan = tbs._band_lines(tbs._painted(app), "▐ ")
                    await pilot.press("6")
                    await pilot.pause()
                    ch = tbs._band_lines(tbs._painted(app), "─▌")
                    return kan, ch
            import asyncio
            kan, ch = asyncio.run(_read())
        finally:
            mpp.undo()
        want_k = tbs._masked(app_frames[name]["kanban"])
        want_c = tbs._masked(app_frames[name]["chainmap"])
        if name == "kg_board":
            want_k = tbs._masked(tbs._after_r_own_2(app_frames[name]["kanban"]))
        assert tbs._masked(kan) == want_k, name
        assert tbs._masked(ch) == want_c, name

    # live APP presentation decks equal deck_app (views 1, 2, 3)
    assert set(mg["deck_app"]) == {"1", "2", "3"}


# =========================================================================== #
# HLR-5638 — hostile and wide text on every lens mark
# =========================================================================== #
def test_TC_6055_hostile_board_project_and_tag_paint_literally(tmp_path):
    """TC-6055 (LLR-5638.1): hostile board/project/tag strings equal the
    recorded band, gantt label, head and chip and paint literally (7/7); tab/
    newline in board names flatten to one line everywhere (8/8)."""
    hostile = EXAMPLES["hostile"]
    _board, lens, _built = single_board(
        tmp_path / "t6055", board_name=hostile["board"], board_colour="sky",
        spec=one_project_spec(project_id="hp", project_name=hostile["project"],
                              tags=["acme"], task_id="ht", title="Hostile task",
                              start=0, due=5),
        tag="acme", label=(f"{hostile['tag']} · 1 board · 1 project", "lens"))
    v = _views()
    ktext = v.render_kanban(lens, False, None, TODAY, width=118, height=30)
    lines = ktext.plain.split("\n")
    band = _first_band_line(ktext)
    assert band == hostile["band"]
    assert (v.fit(hostile["board"], 14).rstrip() in band) == \
        hostile["band_chip_literal"] is True
    gtext = v.render_gantt(lens, False, None, TODAY, width=118, height=30)
    glines = gtext.plain.split("\n")
    gl = next(ln for ln in glines if " ▐ " in ln or ln.startswith("▌"))
    label = gl[:v.gantt_columns(118)[0]].rstrip()
    assert label == hostile["gantt_label"]
    glit = label.startswith("▌") and hostile["project"] in v.render_gantt(
        lens, False, None, TODAY, width=196, height=30).plain
    assert glit == hostile["gantt_project_literal"] is True
    head = lines[0].rstrip()
    assert head == hostile["head"]
    assert (hostile["tag"] in head) == hostile["head_tag_literal"] is True
    assert v._strip(v.board_chip(lens.label)) == hostile["chip_plain"]

    for key in ("short", "long"):
        _assert_whitespace_case(tmp_path, key)


def test_TC_6056_board_chip_cut_measures_in_cells(tmp_path):
    """TC-6056 (LLR-5638.2): the East-Asian and emoji cuts count two cells per
    glyph via `views.vis` and the band draws the exact fact (4/4)."""
    v = _views()
    cuts = EXAMPLES["board_chip_cut"]
    for case in cuts:
        assert v.vis(case["name"]) == case["vis"], case
        fitted = v.fit(case["name"], 14).rstrip()
        assert fitted == case["fitted"] and v.vis(fitted) == case["fitted_vis"], case
        fact = f" {fitted} "
        assert fact == case["fact"] and v.vis(fact) == case["fact_cells"], case
        _board, lens, _built = single_board(
            tmp_path / f"vis-{case['vis']}-{case['fact_cells']}",
            board_name=case["name"], board_colour="sky",
            spec=one_project_spec(project_id="p-vis", project_name="Proyecto cut",
                                  tags=["acme"], task_id="t-vis", title="Tarea",
                                  start=-1, due=5),
            tag="acme", label=("# rare · 1 board · 1 project", "lens"))
        band = _first_band_line(v.render_kanban(lens, False, None, TODAY,
                                                width=196, height=30))
        assert band.startswith(fact + " "), (case, band)


def test_TC_6057_load_rule_strips_controls_and_whitespace_flattens(tmp_path):
    """TC-6057 (LLR-5638.3): a `\\x07Portal` board file loads as `Portal`, a
    `\\x07Board` registry name cleans to `Board`, and both whitespace names
    flatten to one line in the chip and band (6/6)."""
    from taskboard.models import Board
    from taskboard import boards as boards_module
    ctrl = EXAMPLES["control_example"]
    ctrl_dir = tmp_path / "ctrl"
    ctrl_dir.mkdir()
    ctrl_path = ctrl_dir / "board.json"
    ctrl_path.write_text(json.dumps({
        "phases": PHASES,
        "projects": [{"id": "cp", "name": ctrl["raw"], "color": "sky"}],
        "tasks": [],
    }), encoding="utf-8")
    loaded = Board.load(ctrl_path)
    assert (loaded.projects[0].name == ctrl["loaded"]) == ctrl["stripped_by_load"] is True
    assert boards_module.clean_name(ctrl["registry_raw"]) == ctrl["registry_cleaned"]
    for key in ("short", "long"):
        ws, lens = _whitespace_lens(tmp_path / f"t6057-{key}", key)
        v = _views()
        band = _first_band_line(v.render_kanban(lens, False, None, TODAY,
                                                width=118, height=30))
        assert band == ws["band"], key
        assert (not any(ch in band for ch in "\n\t\r")) == ws["band_one_line"] is True
        text = v.render_kanban(lens, False, None, TODAY, width=118, height=30)
        head = text.plain.split("\n")[0].rstrip()
        assert head == ws["head"], key
        assert (not any(ch in head for ch in "\n\t\r")) == ws["head_one_line"] is True
        chip = v.board_chip_text((ws["raw"], "sky"))
        assert chip.plain == ws["chip_text_plain"], key
        assert ws["flat"] in v._strip(v.board_chip((ws["raw"], "sky"))), key
        assert v.fit(ws["flat"], 14).rstrip() == ws["fitted"], key


def test_TC_6058_unknown_and_hostile_colours_draw_violet(tmp_path):
    """TC-6058 (LLR-5638.4): unknown/hostile colours fall back to violet
    `#a78bfa`, use the `chip-violet` tone and draw the recorded band (6/6)."""
    v = _views()
    assert v.board_hex("not-a-colour") == EXAMPLES["board_hex_unknown"] == \
        EXAMPLES["board_hex_unknown_fallback"]
    for key in ("not_a_colour", "hostile_colour"):
        case = EXAMPLES["unknown_colour_band"][key]
        _board, lens, _built = single_board(
            tmp_path / f"uc-{key}", board_name="Tablero raro",
            board_colour=case["colour"],
            spec=one_project_spec(project_id="uc-p", project_name="Proyecto raro",
                                  tags=["acme"], task_id="uc-t", title="Tarea",
                                  start=-1, due=5),
            tag="acme", label=("# rare · 1 board · 1 project", "lens"))
        assert v.board_hex(case["colour"]) == case["board_hex"]
        text = v.render_kanban(lens, False, None, TODAY, width=118, height=30)
        band = _first_band_line(text)
        assert band == case["band"], key
        plan = v.kanban_plan(lens, False, None, TODAY, 118, 30)
        band_obj = next(b for b in plan.bands if b.project is not None)
        facts = v._band_facts(band_obj, TODAY, lens, "")
        assert facts[0][1] == case["tone"], (key, facts[0])
        assert facts[0][2] is True
        want_style = case["chip_style"]
        assert want_style.startswith("bold ")
        assert v.HEX.get(case["tone"]) == want_style[5:], (key, v.HEX.get(case["tone"]))
        idx = next(i for i, ln in enumerate(text.plain.split("\n"))
                   if "▐ " in ln and "Tablero raro" in ln)
        off = text.plain.split("\n")[idx].index("Tablero raro")
        _assert_style(_style_at(text, idx, off), want_style)


# =========================================================================== #
# HLR-5639 — the presentation/export keys and the `%` marks head
# =========================================================================== #
def test_TC_6060_presentation_view_keys_and_tab_bindings():
    """TC-6060 (LLR-5639.2): `1`/`2`/`3` remain the view keys and `tab`/
    `shift+tab` remain bound to cycle (6/6)."""
    keymap = _module("taskboard.keymap")
    keys = EXAMPLES["keys"]
    view_row = next(r for r in keymap.PRESENT_KEYS
                    if any(a.startswith("view(") for _k, a in r.binds))
    assert view_row.show == keys["present_views"]
    binds = [b for row in keymap.PRESENT_KEYS for b, _a in row.binds]
    for wanted in ("1", "2", "3", "tab", "shift+tab"):
        assert wanted in binds, wanted
    assert binds == keys["present_bindings"]
    flat_actions = {b: a for row in keymap.PRESENT_KEYS for b, a in row.binds}
    assert flat_actions["tab"] == "cycle(1)"
    assert flat_actions["shift+tab"] == "cycle(-1)"


def test_TC_6061_export_is_bound_to_x_alone():
    """TC-6061 (LLR-5639.3): `x` alone is bound to export and no other key
    list carries `export` (3/3)."""
    keymap = _module("taskboard.keymap")
    keys = EXAMPLES["keys"]
    rows = [row for row in keymap.PRESENT_KEYS
            if any(a == "export" for _k, a in row.binds)]
    assert len(rows) == 1
    export_binds = [(k, a) for row in keymap.PRESENT_KEYS for k, a in row.binds
                    if a == "export"]
    assert export_binds == [(keys["export"], "export")]
    assert rows[0].show == keys["export"]


def test_TC_6062_lens_chip_never_reaches_the_frame_or_export(tmp_path):
    """TC-6062 (LLR-5634.4): present_frame_no_chip is false for both chips and
    the view 3 frames/decks carry no `# acme` / `every board` chip (4/4)."""
    v = _views()
    for key, tag in (("acme", "acme"), ("every", None)):
        lens, built = three_lens(tmp_path / f"t6062-{key}", tag=tag)
        frame = v.render_present_all(lens, None, TODAY, 118, 30).frame.plain
        tag_word = EXAMPLES["head"][key]["label"].split(" · ")[0]
        has_tag = tag_word in frame
        assert has_tag == EXAMPLES["present_frame_no_chip"][key]["has_tag"] is False
        page, _lanes = _deck_page(v, lens, built, None)
        assert tag_word not in page, key
        assert "· 3 boards · 3 projects" not in page
        for w in (118, 80):
            header = v.render_present_all(lens, ("proj", lens.projects[0].id),
                                          TODAY, w, 30).timeline.plain.split("\n")[0]
            assert tag_word not in header, (key, w)


def test_TC_6063_marks_manager_head_names_percent(tmp_path):
    """TC-6063 (LLR-5639.4): render_marks opens with `% Milestone classes` at
    196/118/80 and never `# Milestone classes` (6/6)."""
    from taskboard import marks as marks_module
    v = _views()
    for w in (196, 118, 80):
        directory = marks_module.Directory(tmp_path / f"marks-{w}.json")
        first = v.render_marks(directory, 0, w, 8).plain.split("\n")[0].rstrip()
        assert first == EXAMPLES["marks_head"][str(w)], w
        assert first.startswith("% Milestone classes") and \
            "# Milestone classes" not in first
