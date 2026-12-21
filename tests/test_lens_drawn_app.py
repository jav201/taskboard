"""incT4 — the lens drawn and presented through the real app (ATs + keys).

US-5604 · HLR-5631..HLR-5639 · AT-5631..AT-5639 · TC-6046, TC-6059.

Every AT drives the real `TaskboardApp` over the prototype's three-board
fixture under `tmp_path`, pressing the keys a terminal delivers; the calendar
is frozen on 2026-12-17 (`examples.json` `today`).  Expected values come from
`.dev-flow/2026-12-17-batch-01/incT4/examples/examples.json`; no real home,
registry or clipboard is touched.
"""
from __future__ import annotations

import hashlib
import html
import importlib
import json
import re
from datetime import date
from pathlib import Path

import pytest
from rich.console import Console

import lens_drawn_fixture as fx
import palette_fixture as r0a   # incR0a: the palette's gather wait
from lens_drawn_fixture import (EXAMPLES, LONG_BOARD, LONG_PROJECT, PHASES,
                                ROOT, TODAY, app_custom, app_three,
                                golden_sha256, one_project_spec)

_CONSOLE = Console(width=400, color_system="truecolor", force_terminal=True)
PROBES = ["* every board", "# acme", "# globex", "# lanzamiento"]
PROBES_ONE = ["* every board", "# acme"]


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture(autouse=True)
def _pin_today(monkeypatch):
    for mod_name in ("taskboard.app", "taskboard.models",
                     "taskboard.views", "taskboard.modals"):
        mod = importlib.import_module(mod_name)
        monkeypatch.setattr(mod, "date", _Today)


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


async def _settle(pilot, n: int = 2):
    for _ in range(n):
        await pilot.pause()


async def _press(pilot, *keys):
    for key in keys:
        await pilot.press(key)
        await _settle(pilot)


def _plain(widget) -> str:
    rendered = widget.render()
    if hasattr(rendered, "plain"):
        return rendered.plain
    content = getattr(widget, "content", None)
    if hasattr(content, "plain"):
        return content.plain
    return str(content if content is not None else rendered)


def _board_render(app):
    return app.query_one("#board").render()


def _board_lines(app) -> list[str]:
    rendered = _board_render(app)
    text = rendered.plain if hasattr(rendered, "plain") else _plain(app.query_one("#board"))
    return [ln.rstrip() for ln in text.split("\n")]


def _paint_lines(app) -> list[str]:
    strips = app.screen._compositor.render_strips(app.screen.size)
    return ["".join(seg.text for seg in strip) for strip in strips]


def _cursor_index(app, probes) -> int:
    lines = _paint_lines(app)
    entries = []
    for probe in probes:
        idx = next(i for i, line in enumerate(lines)
                   if probe in line and ("project" in line or "open" in line))
        line = lines[idx]
        j = line.find(probe)
        start = max(0, j - 2)
        entries.append((probe, line[start:start + 2] == "▶ "))
    marked = [i for i, (_p, cur) in enumerate(entries) if cur]
    assert len(marked) == 1, entries
    return marked[0]


async def _enter_board(pilot, app, view: str = "4"):
    await _settle(pilot)
    if type(app.screen).__name__ == "BoardsHome":
        await _press(pilot, "escape")
    await _press(pilot, view)


async def _pick_tag(pilot, app, tag, probes=None):
    probes = probes or PROBES
    want = "* every board" if tag is None else f"# {tag}"
    await _press(pilot, "number_sign")
    await _settle(pilot)
    cur = _cursor_index(app, probes)
    target = probes.index(want)
    if target > cur:
        for _ in range(target - cur):
            await _press(pilot, "down")
    elif target < cur:
        for _ in range(cur - target):
            await _press(pilot, "up")
    await _press(pilot, "enter")
    await _settle(pilot)


async def _select(app, pilot, tid):
    app.selected_task_id = tid
    app.refresh_view()
    await _settle(pilot)


def _notes_since(app, before: int):
    return [(str(n.message), n.title, n.markup)
            for n in list(app._notifications)[before:]]


def _present_screen(app):
    return next(s for s in reversed(app.screen_stack)
                if type(s).__name__ == "PresentScreen")


def _framelines(scr) -> list[str]:
    return scr._frame_text().plain.split("\n")


def _frame_first_line(scr) -> str:
    return _framelines(scr)[0].rstrip()


def _content_color(style):
    fg = getattr(style, "foreground", None)
    if fg is None:
        fg = getattr(style, "color", None)
    if fg is None:
        return None
    return getattr(fg, "hex", str(fg)).lower()


def _rich_style_hex(style):
    return (style.color.triplet.hex.lower()
            if style is not None and style.color is not None
            and style.color.triplet else None)


def _line_offsets(plain: str) -> list[int]:
    out, pos = [], 0
    for ln in plain.split("\n"):
        out.append(pos)
        pos += len(ln) + 1
    return out


def _assert_painted_in_order(lines, expected, what: str):
    norm = [ln.rstrip() for ln in lines]
    pos = 0
    for exp in expected:
        want = exp.rstrip()
        try:
            idx = norm.index(want, pos)
        except ValueError:
            sample = [ln for ln in norm[:8]]
            raise AssertionError(f"{what}: missing {want!r} (first lines {sample!r})") from None
        pos = idx + 1


def _assert_marked_mode(app, mode: str, pres: str, w: int):
    key = f"{w}-lanes" if pres == "lanes" else str(w)
    exp = EXAMPLES["kanban_modes"][mode][key]
    lines = _board_lines(app)
    n_marks = sum(ln.count("▌") for ln in lines)
    assert n_marks == exp["marked_cards"], (mode, pres, w, n_marks)
    hits = [ln for ln in lines if "▌" in ln]
    assert hits, (mode, pres, w)
    assert all("▌" in ln for ln in hits) == exp["all_marked"]
    if w == 196:
        assert hits[0] == exp["sample"], (mode, pres, hits[0])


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


# =========================================================================== #
# ATs
# =========================================================================== #
async def test_AT_5631_the_kanban_band_of_a_lens(tmp_path):
    """AT-5631: compose `# acme`, view 4; the three band lines and high band
    equal the examples at 196×62, 194×29, 118×30 and 80×24; the long name's
    80-column band matches kanban_long; matrix/lanes and priority/horizon
    groupings carry their recorded rows, counts and samples."""
    v = _views()
    for w, h in ((196, 62), (194, 29), (118, 30), (80, 24)):
        app, _built = app_three(tmp_path / f"at5631-{w}")
        async with app.run_test(size=(w, h)) as pilot:
            await _enter_board(pilot, app, "4")
            await _pick_tag(pilot, app, "acme", PROBES)
            lines = _board_lines(app)
            exp = EXAMPLES["kanban"][str(w)]
            _assert_painted_in_order(lines, exp["bands"], f"bands {w}")
            for ln, want_len in zip(exp["bands"], exp["band_plain_lengths"]):
                assert v.vis(ln) == want_len == w
            high = [ln for ln in lines if ln.startswith("── high")]
            assert high and high[0] == exp["high_band"], w

    long_spec = one_project_spec(
        project_id="lp", project_name=LONG_PROJECT, tags=["acme"],
        task_id="lt", title="Una tarea cualquiera", start=-2, due=10)
    app_long, _built_long = app_custom(
        tmp_path / "at5631-long",
        [("dev", LONG_BOARD, "sky", long_spec, None, None)], open_id="dev")
    async with app_long.run_test(size=(80, 24)) as pilot:
        await _enter_board(pilot, app_long, "4")
        await _pick_tag(pilot, app_long, "acme", PROBES_ONE)
        lines = _board_lines(app_long)
        exp = EXAMPLES["kanban_long"]["80"]
        assert exp in lines, (exp, lines[:8])
        assert v.vis(exp) == 80

    app_m, _built_m = app_three(tmp_path / "at5631-modes")
    async with app_m.run_test(size=(196, 62)) as pilot:
        await _enter_board(pilot, app_m, "4")
        await _pick_tag(pilot, app_m, "acme", PROBES)
        await _press(pilot, "tab")            # matrix, group project
        _assert_painted_in_order(
            _board_lines(app_m),
            EXAMPLES["kanban_modes"]["matrix"]["196"]["rows"], "matrix")
        await _press(pilot, "tab")            # lanes, group project
        _assert_painted_in_order(
            _board_lines(app_m),
            EXAMPLES["kanban_modes"]["lanes"]["196"]["rows"], "lanes")
        await _press(pilot, "g")              # lanes priority
        _assert_marked_mode(app_m, "priority", "lanes", 196)
        await _press(pilot, "tab")            # grouped priority
        _assert_marked_mode(app_m, "priority", "grouped", 196)
        await _press(pilot, "g")              # grouped horizon
        _assert_marked_mode(app_m, "horizon", "grouped", 196)
        await _press(pilot, "tab")            # matrix horizon
        await _press(pilot, "tab")            # lanes horizon
        _assert_marked_mode(app_m, "horizon", "lanes", 196)


async def test_AT_5632_the_gantts_board_marks(tmp_path):
    """AT-5632: compose `# acme`, view 3; at 196/118/80 the three span labels
    equal gantt[<w>].labels, their `▌` is painted in marker_hex, and the long
    project's labels equal gantt_long."""
    for w, h in ((196, 62), (118, 40), (80, 40)):
        app, _built = app_three(tmp_path / f"at5632-{w}")
        async with app.run_test(size=(w, h)) as pilot:
            await _enter_board(pilot, app, "3")
            await _pick_tag(pilot, app, "acme", PROBES)
            txt = _board_render(app)
            plain = txt.plain
            lines = plain.split("\n")
            exp = EXAMPLES["gantt"][str(w)]
            labels = [ln[:exp["label_w"]].rstrip() for ln in lines
                      if ln.startswith("▌")]
            assert labels == exp["labels"], w
            starts = _line_offsets(plain)
            cols = []
            for i, ln in enumerate(lines):
                if ln.startswith("▌"):
                    cols.append(_content_color(txt.get_style_at_offset(starts[i])))
            assert cols == exp["marker_hex"], w

    long_spec = one_project_spec(
        project_id="lp", project_name=LONG_PROJECT, tags=["acme"],
        task_id="lt", title="Una tarea cualquiera", start=-2, due=10)
    for w in (196, 118, 80):
        app_l, _built_l = app_custom(
            tmp_path / f"at5632-long-{w}",
            [("dev", LONG_BOARD, "sky", long_spec, None, None)], open_id="dev")
        async with app_l.run_test(size=(w, 40)) as pilot:
            await _enter_board(pilot, app_l, "3")
            await _pick_tag(pilot, app_l, "acme", PROBES_ONE)
            exp = EXAMPLES["gantt_long"][str(w)]
            lines = _board_lines(app_l)
            lab = next(ln[:exp["label_w"]].rstrip() for ln in lines
                       if ln.startswith("▌"))
            assert lab == exp["label"], w


async def test_AT_5633_the_present_view3_board_marks(tmp_path):
    """AT-5633: compose `# acme`, `R`, `3`; at 196×62, 194×29, 118×30 and
    80×24 the three project labels equal present_labels[<w>].labels, each
    marker in its board colour, and the shed boundary keeps the marker's
    fewer cell (present_label_shed.with_marker)."""
    v = _views()
    marker_hex = EXAMPLES["gantt"]["196"]["marker_hex"]
    for w, h in ((196, 62), (194, 29), (118, 30), (80, 24)):
        app, _built = app_three(tmp_path / f"at5633-{w}")
        async with app.run_test(size=(w, h)) as pilot:
            await _enter_board(pilot, app, "4")
            await _pick_tag(pilot, app, "acme", PROBES)
            await _press(pilot, "R")
            assert type(app.screen).__name__ == "PresentScreen"
            await _press(pilot, "3")
            scr = _present_screen(app)
            if w < v.PRESENT_RAIL_MIN:
                # below the rail the shipped view 3 opens on the cursor task's
                # row; the recorded examples use the project header cursor
                while scr._all_cur is not None and scr._all_cur[0] != "proj":
                    await _press(pilot, "up")
            pa = scr._render_all()
            exp = EXAMPLES["present_labels"][str(w)]
            assert pa.timeline_w == exp["timeline_w"], w
            lw = exp["label_w"]
            lines = pa.timeline.plain.split("\n")
            labels = [ln[:lw].rstrip() for ln in lines if "■ " in ln[:lw]]
            assert labels == exp["labels"], w
            tlines = pa.timeline.split("\n", allow_blank=True)
            cols = []
            for i, ln in enumerate(lines):
                if "■ " in ln[:lw]:
                    assert ln.startswith("▌"), (w, i, ln)
                    st = tlines[i].get_style_at_offset(_CONSOLE, 0)
                    cols.append(_rich_style_hex(st))
            assert cols == marker_hex, (w, cols)

    shed_spec = one_project_spec(
        project_id="sp", project_name="Acme Web", tags=["acme"],
        task_id="st", title="Tarea", start=-2, due=-1)
    app_s, _built_s = app_custom(
        tmp_path / "at5633-shed",
        [("dev", "Desarrollo", "sky", shed_spec, None, None)], open_id="dev")
    async with app_s.run_test(size=(196, 62)) as pilot:
        await _enter_board(pilot, app_s, "4")
        await _pick_tag(pilot, app_s, "acme", PROBES_ONE)
        await _press(pilot, "R")
        await _press(pilot, "3")
        scr = _present_screen(app_s)
        pa = scr._render_all()
        shed = EXAMPLES["present_label_shed"]
        lw = shed["label_w"]
        line = next(ln for ln in pa.timeline.plain.split("\n")
                    if "■ " in ln[:lw])
        assert line[:lw].rstrip() == shed["with_marker"]


async def test_AT_5634_the_lens_chip_in_the_head_row_and_key_line(tmp_path):
    """AT-5634: with `# acme` and `every board` the kanban and gantt heads
    equal head.<key>.*_head_<w> at 196/118/80; board_chip/board_chip_text
    callers draw the same chip; the key line equals present_hint; the frame
    carries no tag; setup leaves the lens first; the 20-column fallback is
    exact."""
    v = _views()
    for key, tag in (("acme", "acme"), ("every", None)):
        for w, h in ((196, 30), (118, 30), (80, 30)):
            app, _built = app_three(tmp_path / f"at5634-{key}-{w}")
            async with app.run_test(size=(w, h)) as pilot:
                await _enter_board(pilot, app, "4")
                await _pick_tag(pilot, app, tag, PROBES)
                assert _board_lines(app)[0] == \
                    EXAMPLES["head"][key][f"kanban_head_{w}"], (key, w)
                await _press(pilot, "3")
                assert _board_lines(app)[0] == \
                    EXAMPLES["head"][key][f"gantt_head_{w}"], (key, w)
                lens = app.board
                assert v.board_chip(lens.label) == \
                    EXAMPLES["head"][key]["board_chip_markup"]
                assert v.board_chip_text(lens.label).plain == \
                    EXAMPLES["head"][key]["chip_text_plain"]
                await _press(pilot, "R")
                assert type(app.screen).__name__ == "PresentScreen"
                hint = _plain(app.screen.query_one("#present-hint")).rstrip()
                assert hint == EXAMPLES["present_hint"][key][str(w)], (key, w, hint)
                await _press(pilot, "3")
                frame = _plain(app.screen.query_one("#present-frame"))
                tag_word = EXAMPLES["head"][key]["label"].split(" · ")[0]
                assert (tag_word in frame) == \
                    EXAMPLES["present_frame_no_chip"][key]["has_tag"] is False
                await _press(pilot, "escape")
                await _press(pilot, "0")
                assert getattr(app, "lens_tag", None) is None
                assert tag_word not in "\n".join(_board_lines(app)[:2])
    fb = EXAMPLES["head"]["fallback"]
    lens, _built = fx.three_lens(tmp_path / "at5634-fb")
    plain = v._strip(v.header("KANBAN · grouped", "11 tasks", fb["width"],
                              chip=lens.label)).rstrip()
    assert plain == fb["plain"]


async def test_AT_5635_r_presents_the_lens(tmp_path):
    """AT-5635: `# acme` with Login con SSO selected; R opens view 1 header,
    2 split, 3 all with the three labels; `com:t-renov` gives foreign_gantt;
    an empty lens refuses with the exact notice and pushes no presentation."""
    app, _built = app_three(tmp_path / "at5635")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app, "4")
        await _pick_tag(pilot, app, "acme", PROBES)
        await _select(app, pilot, "t-sso")
        await _press(pilot, "R")
        assert type(app.screen).__name__ == "PresentScreen"
        scr = _present_screen(app)
        assert _frame_first_line(scr) == EXAMPLES["present_headers"]["gantt"]
        await _press(pilot, "2")
        assert _frame_first_line(scr) == EXAMPLES["present_headers"]["split"]
        await _press(pilot, "3")
        pa = scr._render_all()
        assert pa.timeline.plain.split("\n")[0].rstrip() == \
            EXAMPLES["present_headers"]["all"]
        count = len(pa.rail_stops) or len(app.board.projects)
        assert count == EXAMPLES["present_headers"]["projects_in_all"]
        lw = EXAMPLES["present_labels"]["118"]["label_w"]
        labels = [ln[:lw].rstrip() for ln in pa.timeline.plain.split("\n")
                  if "■ " in ln[:lw]]
        assert labels == EXAMPLES["present_labels"]["118"]["labels"]
        await _press(pilot, "escape")
        await _select(app, pilot, "com:t-renov")
        await _press(pilot, "R")
        scr = _present_screen(app)
        assert _frame_first_line(scr) == EXAMPLES["present_headers"]["foreign_gantt"]
        await _press(pilot, "escape")

        app.enter_lens("ghost")
        await _settle(pilot)
        assert app.board.projects == []
        assert app.board.visible_projects(False) == []
        before = len(app._notifications)
        await _press(pilot, "R")
        notes = _notes_since(app, before)
        assert notes == [("No project to present.", "Present", False)], notes
        assert not any(type(s).__name__ == "PresentScreen"
                       for s in app.screen_stack)


async def test_AT_5636_x_exports_the_lens_deck(tmp_path):
    """AT-5636: `# acme`, R, 3, x writes reports/present-2026-12-17.html with
    the three board lanes, each slide/overview/cover naming its board and no
    project outside the lens; view 1 writes present-portal-acme-2026-12-17.html
    with only the Desarrollo lane; hostile strings escape."""
    app, built = app_three(tmp_path / "at5636")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app, "4")
        await _pick_tag(pilot, app, "acme", PROBES)
        await _press(pilot, "R")
        await _press(pilot, "3")
        await _press(pilot, "x")
        await _settle(pilot)
        folder = Path(built["paths"]["dev"]).parent / "reports"
        file3 = folder / EXAMPLES["present_headers"]["file_view3"]
        assert file3.exists()
        page = file3.read_text(encoding="utf-8")
        assert _slides(page) == EXAMPLES["deck"]["slides"]
        assert _overview_boards(page) == EXAMPLES["deck"]["overview_boards"]
        assert _cover_rows(page) == EXAMPLES["deck"]["cover_rows"]
        assert EXAMPLES["deck"]["excluded_projects_absent"] is True
        for name in ("App móvil", "Propuesta Globex", "Guardias"):
            assert name not in page
        assert hashlib.sha256(page.encode("utf-8")).hexdigest() == \
            EXAMPLES["deck"]["sha256_view3"]
        assert not (Path(built["paths"]["com"]).parent / "reports").exists()
        assert not (Path(built["paths"]["ops"]).parent / "reports").exists()
        assert not (Path(built["paths"]["dev"]).parent / "lens-never-written.json").exists()

        await _press(pilot, "1")
        await _press(pilot, "x")
        await _settle(pilot)
        file1 = folder / EXAMPLES["present_headers"]["file_view12"]
        assert file1.exists()
        page1 = file1.read_text(encoding="utf-8")
        slides1 = _slides(page1)
        assert len(slides1) == 1
        assert [s["board"] for s in slides1] == EXAMPLES["deck"]["view1_slide_boards"]
        assert slides1[0]["project"] == "Portal Acme"
        assert slides1[0]["sub"].startswith("Desarrollo · ")

    hostile = EXAMPLES["hostile"]
    hspec = one_project_spec(
        project_id="hp", project_name=hostile["project"], tags=["acme"],
        task_id="ht", title="Hostile task", start=0, due=5)
    app_h, built_h = app_custom(
        tmp_path / "at5636-hostile",
        [("dev", hostile["board"], "sky", hspec, None, None)], open_id="dev")
    async with app_h.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app_h, "4")
        await _pick_tag(pilot, app_h, "acme", PROBES_ONE)
        await _press(pilot, "R")
        await _press(pilot, "3")
        await _press(pilot, "x")
        await _settle(pilot)
        folder_h = Path(built_h["paths"]["dev"]).parent / "reports"
        file_h = folder_h / EXAMPLES["present_headers"]["file_view3"]
        assert file_h.exists()
        page_h = file_h.read_text(encoding="utf-8")
        assert ("<script>&" in page_h) == hostile["deck_raw_script"] is False
        assert html.escape(hostile["board"], quote=True) in page_h
        assert hostile["project"] in html.unescape(page_h)


async def test_TC_6067_presentation_curation_refuses_in_a_lens(tmp_path):
    """TC-6067 (LLR-5635.5): in a presentation opened on a lens, hide
    (`space`), show all (`a`), the hidden picker (`u`) and reorder
    (`K`/`J`/`shift+up`/`shift+down`) refuse with the lens message (title
    `# acme`, markup off), open no picker, write nothing and change no
    `show_in_present`/`present_rank`; the views and `x` export still work."""
    app, built = app_three(tmp_path / "present-curate")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app, "4")
        await _pick_tag(pilot, app, "acme", PROBES)
        await _select(app, pilot, "t-sso")
        await _press(pilot, "R")
        assert type(app.screen).__name__ == "PresentScreen"
        scr = _present_screen(app)
        files_before = {k: Path(p).read_bytes() for k, p in built["paths"].items()}

        def snap():
            return (
                [p.id for p in app.board.projects],
                [(p.id, p.show_in_present, p.present_rank)
                 for p in app.board.projects],
                [(t.id, t.show_in_present) for t in app.board.tasks],
            )

        state_before = snap()
        title = "# acme"

        async def refused(key: str, verb: str):
            before = len(app._notifications)
            await _press(pilot, key)
            notes = _notes_since(app, before)
            want = f"{verb} works on one board — esc leaves the lens first."
            assert any(msg == want and ntitle == title and markup is False
                       for msg, ntitle, markup in notes), (key, notes)
            assert type(app.screen).__name__ == "PresentScreen", key
            assert not any(type(s).__name__ == "PresentHiddenPicker"
                           for s in app.screen_stack), key
            assert snap() == state_before, key
            assert {k: Path(p).read_bytes()
                    for k, p in built["paths"].items()} == files_before, key

        for key, verb in (("space", "Hide"), ("a", "Show all"),
                          ("u", "Hidden list")):
            await refused(key, verb)

        await _press(pilot, "3")
        assert scr._all()
        for key, verb in (("space", "Hide"), ("a", "Show all"),
                          ("u", "Hidden list"),
                          ("K", "Presentation order"),
                          ("J", "Presentation order"),
                          ("shift+up", "Presentation order"),
                          ("shift+down", "Presentation order")):
            await refused(key, verb)

        # views and the export still work
        await _press(pilot, "1")
        assert _present_screen(app)._view == 0
        await _press(pilot, "2")
        assert _present_screen(app)._view == 1
        await _press(pilot, "3")
        assert _present_screen(app)._view == 2
        await _press(pilot, "tab")
        assert _present_screen(app)._view == 0
        await _press(pilot, "shift+tab")
        assert _present_screen(app)._view == 2
        await _press(pilot, "x")
        await _settle(pilot)
        folder = Path(built["paths"]["dev"]).parent / "reports"
        out = folder / EXAMPLES["present_headers"]["file_view3"]
        assert out.exists()
        page = out.read_text(encoding="utf-8")
        assert hashlib.sha256(page.encode("utf-8")).hexdigest() == \
            EXAMPLES["deck"]["sha256_view3"]
        assert {k: Path(p).read_bytes()
                for k, p in built["paths"].items() if k != "dev"} == \
            {k: v for k, v in files_before.items() if k != "dev"}


async def test_AT_5637_no_lens_goldens_and_origin_probe(tmp_path):
    """AT-5637: with no lens open the shipped golden files' recorded SHA-256
    values and counts are unchanged (68/68); on a composed lens board every
    project/task has its origin and a project outside a lens has none."""
    gold = EXAMPLES["goldens"]
    total = 0
    for key in ("band_base", "band_app"):
        g = gold[key]
        path = ROOT / g["path"]
        assert golden_sha256(path) == g["sha256"]
        data = json.loads(path.read_text(encoding="utf-8"))
        lines = sum(len(m) for vs in data.values() for m in vs.values())
        assert lines == g["lines"] == 17
        total += lines
    gp = gold["present"]
    ppath = ROOT / gp["path"]
    assert golden_sha256(ppath) == gp["sha256"]
    pdata = json.loads(ppath.read_text(encoding="utf-8"))
    rows = sum(len(r) for r in pdata["rows"].values())
    assert rows == gp["rows"] == 22
    assert len(pdata["rows"]) == gp["row_frames"] == 6
    assert len(pdata["hint"]) == gp["hints"] == 6
    decks = len(pdata["deck_l0"]) + len(pdata["deck_app"])
    assert decks == gp["deck_hashes"] == 6
    total += rows + gp["hints"] + gp["deck_hashes"]
    assert total == 68

    app, _built = app_three(tmp_path / "at5637")
    origin = _need("taskboard.lens", "origin")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app, "4")
        await _pick_tag(pilot, app, "acme", PROBES)
        lens = app.board
        probe = EXAMPLES["origin_probe"]
        p_origins = [origin(lens, p) for p in lens.projects]
        assert all(o is not None for o in p_origins)
        assert len(p_origins) == probe["lens_projects"]
        t_origins = [origin(lens, t) for t in lens.tasks]
        assert all(o is not None for o in t_origins)
        assert len(t_origins) == probe["lens_tasks"]
        seen = []
        for o in p_origins:
            if o.board_id not in seen:
                seen.append(o.board_id)
        assert seen == probe["boards"]
        assert {p.name: origin(lens, p).board_name for p in lens.projects} == \
            probe["names"]
        from taskboard.models import Project
        outside = Project("Not in a lens", color="sky", id="np")
        assert (origin(lens, outside) is not None) == \
            probe["non_lens_project_origin"]


async def test_AT_5638_hostile_and_wide_text(tmp_path):
    """AT-5638: hostile board/project/tag strings stay literal on the band,
    gantt label and head; the East-Asian/emoji cuts equal board_chip_cut; a
    control-byte board file loads clean; whitespace board names render on one
    line; unknown/hostile colours draw violet."""
    v = _views()
    hostile = EXAMPLES["hostile"]
    _board, lens, _built = fx.single_board(
        tmp_path / "at5638-hostile", board_name=hostile["board"],
        board_colour="sky",
        spec=one_project_spec(project_id="hp", project_name=hostile["project"],
                              tags=["acme"], task_id="ht", title="Hostile task",
                              start=0, due=5),
        tag="acme", label=(f"{hostile['tag']} · 1 board · 1 project", "lens"))
    klines = v.render_kanban(lens, False, None, TODAY, width=118,
                             height=30).plain.split("\n")
    band = next(ln for ln in klines if " ▐ " in ln or ln.startswith("▐ ")).rstrip()
    assert band == hostile["band"]
    assert (v.fit(hostile["board"], 14).rstrip() in band) == \
        hostile["band_chip_literal"] is True
    g = v.render_gantt(lens, False, None, TODAY, width=118, height=30).plain.split("\n")
    gl = next(ln for ln in g if " ▐ " in ln or ln.startswith("▌"))
    label = gl[:v.gantt_columns(118)[0]].rstrip()
    assert label == hostile["gantt_label"]
    assert label.startswith("▌") and hostile["project"] in v.render_gantt(
        lens, False, None, TODAY, width=196, height=30).plain
    head = klines[0].rstrip()
    assert head == hostile["head"]
    assert hostile["tag"] in head

    for case in EXAMPLES["board_chip_cut"]:
        assert v.vis(case["name"]) == case["vis"]
        fitted = v.fit(case["name"], 14).rstrip()
        assert fitted == case["fitted"] and v.vis(fitted) == case["fitted_vis"]
        fact = f" {fitted} "
        assert fact == case["fact"] and v.vis(fact) == case["fact_cells"]

    ctrl = EXAMPLES["control_example"]
    ctrl_dir = tmp_path / "at5638-ctrl"
    ctrl_dir.mkdir()
    ctrl_path = ctrl_dir / "board.json"
    ctrl_path.write_text(json.dumps({
        "phases": PHASES,
        "projects": [{"id": "cp", "name": ctrl["raw"], "color": "sky"}],
        "tasks": [],
    }), encoding="utf-8")
    from taskboard.models import Board
    from taskboard import boards as boards_module
    loaded = Board.load(ctrl_path)
    assert loaded.projects[0].name == ctrl["loaded"] == "Portal"
    assert ctrl["stripped_by_load"] is True
    assert boards_module.clean_name(ctrl["registry_raw"]) == ctrl["registry_cleaned"]

    for key in ("short", "long"):
        ws = EXAMPLES["whitespace_board_name"][key]
        _b, wlens, _bu = fx.single_board(
            tmp_path / f"at5638-ws-{key}", board_name=ws["raw"],
            board_colour="sky",
            spec=one_project_spec(project_id=f"ws-{key}-p",
                                  project_name="Proyecto ws", tags=[],
                                  task_id=f"ws-{key}-t", title="Tarea",
                                  start=-1, due=5),
            tag=None, label=("# rare · 1 board · 1 project", "lens"))
        lines = v.render_kanban(wlens, False, None, TODAY, width=118,
                                height=30).plain.split("\n")
        band = next(ln for ln in lines if " ▐ " in ln or ln.startswith("▐ ")).rstrip()
        assert band == ws["band"]
        assert not any(ch in band for ch in "\n\t\r")
        head = lines[0].rstrip()
        assert head == ws["head"]
        assert not any(ch in head for ch in "\n\t\r")
        assert ws["flat"] in v._strip(v.board_chip((ws["raw"], "sky")))

    for key in ("not_a_colour", "hostile_colour"):
        case = EXAMPLES["unknown_colour_band"][key]
        _b, ulens, _bu = fx.single_board(
            tmp_path / f"at5638-uc-{key}", board_name="Tablero raro",
            board_colour=case["colour"],
            spec=one_project_spec(project_id="uc-p", project_name="Proyecto raro",
                                  tags=["acme"], task_id="uc-t", title="Tarea",
                                  start=-1, due=5),
            tag="acme", label=("# rare · 1 board · 1 project", "lens"))
        assert v.board_hex(case["colour"]) == case["board_hex"] == \
            EXAMPLES["board_hex_unknown_fallback"]
        text = v.render_kanban(ulens, False, None, TODAY, width=118, height=30)
        band = next(ln for ln in text.plain.split("\n")
                    if " ▐ " in ln or ln.startswith("▐ ")).rstrip()
        assert band == case["band"]


async def test_AT_5639_key_delivery_and_marks_head(tmp_path):
    """AT-5639: in a lens R opens the presentation, 1/2/3 pick the views and
    tab/shift+tab cycle them, x alone writes the deck; render_marks opens with
    `% Milestone classes` at 196/118/80; the palette fallback lists Present
    and runs action_present."""
    from textual import events
    from textual._xterm_parser import XTermParser
    from textual.command import CommandPalette
    from taskboard.modals import HelpModal
    # re-baselined (incR0a, R-OWN-9-1 / R-E1-R0-2, A-R0a-5): `?` in the help opens the
    # `ctrl+p` palette (Textual's `CommandPalette`); a typed word is searched before `↵`
    keymap = _module("taskboard.keymap")
    keys = EXAMPLES["keys"]
    assert next(k.keys for k in keymap.KEYMAP if k.action == "present") == \
        keys["present"]
    binds = {b.action: b for b in keymap.app_bindings()}
    assert binds["present"].key == keys["present"]
    for chunk, want in (("R", "R"), ("x", "x"), ("1", "1"), ("2", "2"),
                        ("3", "3"), ("\t", "tab"), ("\x1b[Z", "shift+tab")):
        parser = XTermParser()
        got = [e.key for e in list(parser.feed(chunk)) + list(parser.feed(""))
               if isinstance(e, events.Key)]
        assert got == [want], (chunk, got)

    v = _views()
    marks_module = _module("taskboard.marks")
    for w in (196, 118, 80):
        directory = marks_module.Directory(tmp_path / f"at5639-marks-{w}.json")
        first = v.render_marks(directory, 0, w, 8).plain.split("\n")[0].rstrip()
        assert first == EXAMPLES["marks_head"][str(w)], w

    app, built = app_three(tmp_path / "at5639")
    views_mod = _views()
    words = views_mod.PRESENT_SCREEN_VIEWS
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app, "4")
        await _pick_tag(pilot, app, "acme", PROBES)
        await _press(pilot, "R")
        assert type(app.screen).__name__ == "PresentScreen"
        scr = _present_screen(app)
        assert words[scr._view] == "gantt"
        await _press(pilot, "2")
        assert words[scr._view] == "split"
        await _press(pilot, "3")
        assert words[scr._view] == "all"
        await _press(pilot, "1")
        assert words[scr._view] == "gantt"
        await _press(pilot, "tab")
        assert words[scr._view] == "split"
        await _press(pilot, "tab")
        assert words[scr._view] == "all"
        await _press(pilot, "shift+tab")
        assert words[scr._view] == "split"
        await _press(pilot, "x")
        await _settle(pilot)
        folder = Path(built["paths"]["dev"]).parent / "reports"
        assert (folder / EXAMPLES["present_headers"]["file_view12"]).exists()
        await _press(pilot, "escape")
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, HelpModal)
        assert "Present" in _plain(app.screen.query_one("#help-global"))
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, CommandPalette)
        await _press(pilot, *"present")
        await r0a.settled(pilot)
        await _press(pilot, "enter")
        await _settle(pilot)
        assert type(app.screen).__name__ == "PresentScreen"


# =========================================================================== #
# TCs that need the app: empty lens refusal and the R palette/Windows path
# =========================================================================== #
async def test_TC_6046_empty_lens_refuses_with_the_exact_notice(tmp_path):
    """TC-6046 (LLR-5635.4): a lens with no visible project, R -> one notice
    `No project to present.`, title `Present`, markup=False, no PresentScreen;
    present_project_id is None."""
    v = _views()
    _b, lens, _bu = fx.single_board(
        tmp_path / "t6046-layer", board_name="Desarrollo", board_colour="sky",
        spec=[], tag="ghost", label=("# ghost · 0 boards · 0 projects", "lens"))
    assert v.present_project_id(lens, None, None) == \
        EXAMPLES["empty_present"]["present_project_id"] is None

    app, _built = app_three(tmp_path / "t6046")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app, "4")
        app.enter_lens("ghost")
        await _settle(pilot)
        assert app.board.visible_projects(False) == []
        before = len(app._notifications)
        await _press(pilot, "R")
        notes = _notes_since(app, before)
        assert notes == [("No project to present.", "Present", False)], notes
        assert not any(type(s).__name__ == "PresentScreen"
                       for s in app.screen_stack)


async def test_TC_6059_r_key_seat_windows_path_and_palette_fallback(tmp_path):
    """TC-6059 (LLR-5639.1): the seat binds R to present, the Windows parser
    delivers Key('R','R') for the UnicodeChar, the binding normalises to `R`,
    and HelpModal -> palette lists Present and runs action_present (3/3)."""
    from textual import events
    from textual._xterm_parser import XTermParser
    from textual.command import CommandPalette
    from taskboard.modals import HelpModal
    # re-baselined (incR0a, R-OWN-9-1 / R-E1-R0-2, A-R0a-5): `?` in the help opens the
    # `ctrl+p` palette (Textual's `CommandPalette`); a typed word is searched before `↵`
    keymap = _module("taskboard.keymap")
    keys = EXAMPLES["keys"]
    seat = next(k for k in keymap.KEYMAP if k.action == "present")
    assert seat.keys == keys["present"] == "R"
    binds = {b.action: b for b in keymap.app_bindings()}
    assert binds["present"].key == keys["present"]
    parser = XTermParser()
    got = [(e.key, e.character)
           for e in list(parser.feed("R")) + list(parser.feed(""))
           if isinstance(e, events.Key)]
    assert got == [("R", "R")]

    app, _built = app_three(tmp_path / "t6059")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app, "4")
        await _pick_tag(pilot, app, "acme", PROBES)
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, HelpModal)
        assert "Present" in _plain(app.screen.query_one("#help-global"))
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, CommandPalette)
        await _press(pilot, *"present")
        await r0a.settled(pilot)
        await _press(pilot, "enter")
        await _settle(pilot)
        assert type(app.screen).__name__ == "PresentScreen"


async def test_LLR_2408_1_the_start_modals_show_the_lens_chip(tmp_path):
    """LLR-2408.1 / HLR-2408 (amended): the milestone offer and team identity
    picker titles call `board_chip_text`, so with a lens label they open with
    the lens chip, their key lines unchanged."""
    from taskboard import modals
    lens, _built = fx.three_lens(tmp_path / "llr2408-lens", tag="acme")
    chip = EXAMPLES["head"]["acme"]["chip_text_plain"]
    cands = [(t, True) for t in lens.tasks[:1]]
    app, _built2 = app_three(tmp_path / "llr2408")
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        app.push_screen(modals.MilestoneOffer(lens, cands, TODAY))
        await pilot.pause()
        title = _plain(app.screen.query(".modal-title").first())
        assert title.startswith(chip + "◆ Milestones"), title
        app.pop_screen()
        app.push_screen(modals.TeamIdentityPicker(
            [{"id": "u1", "name": "Ana"}], lens.label))
        await pilot.pause()
        title = _plain(app.screen.query(".modal-title").first())
        assert title.startswith(chip + "Operator identity"), title
        assert _plain(app.screen.query_one("#identity-keys")) == "↵ pick   esc cancel"


# --------------------------------------------------------------------------- #
# Batch-end R-BE-1 — the lens chip's rest on the normal background (LLR-5634.1/.3)
# --------------------------------------------------------------------------- #
def _cell(style) -> tuple[str | None, str | None, bool]:
    """(ink hex, background hex, bold) of one rendered cell's style."""
    def _hex(colour):
        if colour is None:
            return None
        return colour.triplet.hex.lower() if colour.triplet else colour.name
    return _hex(style.color), _hex(style.bgcolor), bool(style.bold)


def _text_cells(text, n: int) -> list[tuple]:
    """The first `n` cells of a Rich `Text` as Rich renders them — the base
    style AND the spans, so a base style that leaks onto appended parts shows."""
    return [(text.plain[i], *_cell(text.get_style_at_offset(_CONSOLE, i)))
            for i in range(n)]


def _painted_row_cells(app, region) -> list[tuple]:
    """The painted cells of a one-row widget, read from the compositor."""
    strips = app.screen._compositor.render_strips(app.screen.size)
    row = strips[region.y].crop(region.x, region.x + region.width)
    return [(ch, *_cell(seg.style)) for seg in row for ch in seg.text]


async def test_R_BE_1_the_lens_chip_rest_is_muted_on_the_normal_background(tmp_path):
    """Batch-end R-BE-1 (batch 5, LLR-5634.1/.3): the lens chip is ` <word> ` in
    bold board-background ink on the accent, then ` <B> boards · <P> projects `
    in `mut` on the NORMAL background — exactly as `board_chip`'s markup form
    draws it in the kanban/gantt heads. Why: the rest painted grey on the
    turquoise accent is barely legible, and the presentation's key line (the
    `board_chip_text` caller) is where the lens is read during a review. The
    comparison is cell by cell (ink, background, bold) against the markup form,
    first on `board_chip_text` itself, then on the painted key line."""
    from rich.text import Text
    v = _views()
    accent, mut = EXAMPLES["accent"].lower(), EXAMPLES["mut"].lower()
    for key, tag in (("acme", "acme"), ("every", None)):
        exp = EXAMPLES["head"][key]
        n = exp["chip_text_cells"]
        word_cells = len(exp["label"].split(" · ")[0]) + 2      # ` <word> `
        app, _built = app_three(tmp_path / f"rbe1-{key}")
        async with app.run_test(size=(118, 30)) as pilot:
            await _enter_board(pilot, app, "4")
            await _pick_tag(pilot, app, tag, PROBES)
            label = app.board.label
            ref = _text_cells(Text.from_markup(v.board_chip(label), emoji=False), n)
            # the reference itself: the word on the accent, the rest on no background
            assert all(c[1:] == ("#0d1117", accent, True) for c in ref[:word_cells]), ref
            assert all(c[1:] == (mut, None, False) for c in ref[word_cells:]), ref
            got = _text_cells(v.board_chip_text(label), n)
            assert got == ref, (key, [(i, g, r) for i, (g, r)
                                      in enumerate(zip(got, ref)) if g != r][:3])
            # the painted key line of the presentation
            await _press(pilot, "R")
            assert type(app.screen).__name__ == "PresentScreen"
            cells = _painted_row_cells(app, app.screen.query_one("#present-hint").region)
            plain = "".join(c[0] for c in cells)
            at = plain.find(exp["chip_text_plain"])
            assert at >= 1, (key, plain)
            normal = cells[at - 1][2]          # the key line's own background
            assert normal is not None and normal != accent, (key, normal)
            want = [(ch, ink, normal if bg is None else bg, bold)
                    for ch, ink, bg, bold in ref]
            painted = cells[at:at + n]
            assert painted == want, (key, [(i, p, w) for i, (p, w)
                                           in enumerate(zip(painted, want)) if p != w][:3])
