"""incR0b (batch 2026-12-18-batch-02 · US-5901, R0b's part): the three 80×24 flaws in the
running app — HLR-5907 (AT-5907, TC-7031, TC-7075 at 80×24), HLR-5908 (AT-5908, TC-7036,
TC-7037) and HLR-5909 (AT-5909, TC-7038..TC-7043). TC-7036 and TC-7042 moved here from R0a
(R-E3-B9-1).

Why it matters: 80×24 is the size the owner's second terminal and every CI capture runs at.
There the Plan drew a 2-day stage as a lone `┫` and its task as a lone `╴`, cut the deadline
row's chip to `deadli…`, and the help cut its Legend lines with `…` (`▐  project band, by…`)
— the one place that explains the view's glyphs was unreadable exactly where room is
scarce. The fix must leave the wide help as it was (the meaning's wrap aside).

Every frame is the one the real `TaskboardApp` paints (`app.run_test` at the size, the real
keys: `4`, `p`, the field's own edit, `?`); every expected row, width and line is read from
`incR0b/examples/examples.json` (`plan_80x24`, `help`, `help_class_case`,
`help_examples_*`). The boards are P2's Plan boards (`plan_view_fixture.build`), as the
examples' script drew them; TODAY is frozen at Friday 2026-12-18.
"""
from __future__ import annotations

import json

import pytest
from rich.cells import cell_len
from rich.text import Text

import plan_view_fixture as pf
from r0b_fixture import (TODAY, ex, freeze, no_clipboard, painted,  # noqa: F401
                         plain, press, screen_text, settle)

SIZE = (80, 24)
VIEWS_80 = (("4", "kanban"), ("3", "gantt"), ("1", "swimlanes"), ("6", "chainmap"))
WIDE = (("4", "kanban", (196, 62)), ("3", "gantt", (196, 62)), ("4", "kanban", (194, 29)),
        ("3", "gantt", (118, 30)))


# --------------------------------------------------------------------------- #
# the Plan at 80×24
# --------------------------------------------------------------------------- #
async def _plan(tmp_path, monkeypatch, scenario: str, size=SIZE) -> list[str]:
    """The Plan over P2's boards with `plan_80x24.<scenario>.text` typed in its field: the
    screen as painted (right-stripped rows)."""
    freeze(monkeypatch)
    app = pf.make_app(pf.build(tmp_path / scenario))
    async with app.run_test(size=size) as pilot:
        await pf.boot(pilot, app)
        await pf.open_plan(pilot, app, draft=ex("plan_80x24", scenario, "text"))
        await pf.idle(pilot)
        return screen_text(app)


def _row(frame: list[str], needle: str, start: int = 0) -> str:
    return frame[pf.index_of(frame, needle, start)]


def _clock_masked(frame: list[str], want: list[str]) -> tuple[list[str], list[str]]:
    """Both frames with the clock row (the one holding the frozen instant) masked."""
    clock = pf.NOW.strftime("%H:%M:%S")
    rows = [i for i, ln in enumerate(want) if clock in ln]
    assert len(rows) == 1, rows
    mask = lambda f: [("<clock>" if i in rows else ln) for i, ln in enumerate(f)]  # noqa: E731
    return mask(frame), mask(want)


async def test_at_5907_one_cell_stage(tmp_path, monkeypatch):
    """AT-5907 (TC-7050; HLR-5907/1): `p` over the kanban, the typed plan → at 80×24 the
    `Lanzamiento 2` row reads `plan_80x24.typed.lanzamiento_after` (`┣┫`); with the task
    line `  - Aviso` under it, the task row reads `plan_80x24.task.task_after` (`╶╴`) under
    `task.stage_after`. NC: the shipped drawing → `typed.lanzamiento_before` (a lone `┫`):
    RED."""
    frame = await _plan(tmp_path, monkeypatch, "typed")
    row = _row(frame, "Lanzamiento 2")
    assert row == ex("plan_80x24", "typed", "lanzamiento_after"), row
    frame = await _plan(tmp_path, monkeypatch, "task")
    i = pf.index_of(frame, "Lanzamiento 2")
    assert frame[i] == ex("plan_80x24", "task", "stage_after")
    assert _row(frame, "- Aviso", i) == ex("plan_80x24", "task", "task_after")


@pytest.mark.parametrize("variant", ["plan-80x24"])
async def test_tc_7031_one_cell_form(tmp_path, monkeypatch, variant):
    """TC-7031 (LLR-5907.1/2): at 80×24 the one-cell stage `Lanzamiento 2` draws `┣┫` in the
    typed plan (`plan_80x24.typed.lanzamiento_after`) and in the plan with a deadline
    (`plan_80x24.deadline.lanzamiento_after`). NC: the shipped drawing →
    `typed.lanzamiento_before`: RED."""
    for scenario in ("typed", "deadline"):
        frame = await _plan(tmp_path, monkeypatch, scenario)
        row = _row(frame, "Lanzamiento 2")
        assert row == ex("plan_80x24", scenario, "lanzamiento_after"), (scenario, row)
        assert "┣┫" in row and row != ex("plan_80x24", scenario, "lanzamiento_before")


@pytest.mark.parametrize("variant", ["plan-80x24"])
async def test_tc_7075_task_form(tmp_path, monkeypatch, variant):
    """TC-7075 (LLR-5907.7/2): a task under the one-cell stage draws `╶╴` on the stage's two
    cells — at 80×24 the task row is `plan_80x24.task.task_after`, its `╶╴` in the columns of
    the `┣┫` of `task.stage_after` above it. NC: the shipped task branch →
    `task.task_before` (a lone `╴`): RED."""
    frame = await _plan(tmp_path, monkeypatch, "task")
    i = pf.index_of(frame, "Lanzamiento 2")
    stage, task = frame[i], _row(frame, "- Aviso", i)
    assert stage == ex("plan_80x24", "task", "stage_after")
    assert task == ex("plan_80x24", "task", "task_after")
    assert stage.index("┣┫") == task.index("╶╴")


def test_tc_7036_width_tiers():
    """TC-7036 (LLR-5908.1/1): `plan_view.plan_widths(w)` for the nine widths of
    `plan_80x24.widths_tiers` is its `r0b` (field, chip, end, gantt): under 100 columns the
    chip is 8 and the gantt field one cell less, from 100 as shipped. NC: the shipped tier →
    80 gives chip 7: RED."""
    from taskboard import plan_view
    tiers = ex("plan_80x24", "widths_tiers")
    for w, tier in tiers.items():
        got = list(plan_view.plan_widths(int(w)))
        assert got == tier["r0b"], (w, got)
        if int(w) >= 100:
            assert got == tier["shipped"], w
    assert list(plan_view.plan_widths(SIZE[0])) == ex("plan_80x24", "widths_r0b")


def test_tc_7036_chip_words_fit():
    """TC-7036 (LLR-5908.1/2): every chip word — `task`, `deadline` and the widest size
    `~260d !` (`plan_80x24.chip_words`) — fits the chip `plan_widths(80)` gives, whole and
    right-aligned (`chip_after`). NC: the 7-cell chip → `deadli…` (`chip_before`): RED."""
    from taskboard import plan_view, views
    chip = plan_view.plan_widths(SIZE[0]).chip
    for name, word in ex("plan_80x24", "chip_words").items():
        cut = views.fit(word, chip, "right")
        assert cut.strip() == word and cell_len(cut) == chip, (name, cut)
    assert views.fit(plan_view.DEADLINE_CHIP, chip, "right").strip() == \
        ex("plan_80x24", "chip_after")


async def test_at_5908_the_deadline_chip(tmp_path, monkeypatch):
    """AT-5908 (TC-7051; HLR-5908/1): the Plan at 80×24 with the deadline `by mar 26` typed
    is the frame `plan_80x24.deadline.frame_after` row by row (the clock row masked): the
    deadline row's chip reads `deadline` whole. NC: the shipped tiers → `deadli…`: RED."""
    frame = await _plan(tmp_path, monkeypatch, "deadline")
    got, want = _clock_masked(frame, ex("plan_80x24", "deadline", "frame_after"))
    assert got == want
    assert "deadli…" not in "\n".join(frame)


@pytest.mark.parametrize("variant", ["deadline-row", "typed-frame", "deadline-frame"])
async def test_tc_7037_plan_at_80x24(tmp_path, monkeypatch, variant):
    """TC-7037 (LLR-5908.2/1–3): at 80×24 the deadline row is
    `plan_80x24.deadline.deadline_row_after` (chip `deadline`); the typed and the deadline
    frames equal their `frame_after` row by row, the clock row masked. NC: the shipped Plan
    → `deadline_row_before` (`deadli…`): RED."""
    scenario = "typed" if variant == "typed-frame" else "deadline"
    frame = await _plan(tmp_path, monkeypatch, scenario)
    if variant == "deadline-row":
        row = _row(frame, "by mar 26")
        assert row == ex("plan_80x24", "deadline", "deadline_row_after"), row
        return
    got, want = _clock_masked(frame, ex("plan_80x24", scenario, "frame_after"))
    for i, (g, w) in enumerate(zip(got, want)):
        assert g == w, (i, g, w)
    assert len(got) == len(want)


# --------------------------------------------------------------------------- #
# the help (`?`)
# --------------------------------------------------------------------------- #
def _help_example(key: str, size) -> dict:
    view = dict(VIEWS_80)[key]
    return ex("help", f"{view}@{size[0]}x{size[1]}")


def _label(scr, text: str):
    """The help's widget whose rendered text is `text` (a heading, the example, the
    meaning)."""
    got = [w for w in scr.query("Label") if plain(w).strip() == text]
    assert got, f"no help widget reads {text!r}"
    return got[0]


async def _rows_of(pilot, app, widget) -> list[str]:
    """`widget`'s painted rows, scrolled into view at the top of the help box first."""
    box = app.screen.query_one("#help-modal-box")
    box.scroll_to_widget(widget, animate=False, top=True)
    await settle(pilot, 3)
    r = widget.region.intersection(box.scrollable_content_region)
    grid = painted(app)
    return ["".join(c[0] for c in grid[y][r.x:r.x + r.width]).rstrip()
            for y in range(r.y, r.y + r.height)]


async def _help(tmp_path, monkeypatch, key: str, size, probe, *, board=None):
    """`?` over view `key` at `size` on P2's boards (or `board(root) -> built`); returns
    `await probe(pilot, app)`."""
    freeze(monkeypatch)
    root = tmp_path / f"{key}-{size[0]}x{size[1]}"
    built = board(root) if board else pf.build(root)
    app = pf.make_app(built)
    async with app.run_test(size=size) as pilot:
        await pf.boot(pilot, app, key)
        await press(pilot, "question_mark")
        await settle(pilot, 3)
        assert type(app.screen).__name__ == "HelpModal", type(app.screen).__name__
        return await probe(pilot, app)


def _heading_ys(app) -> dict:
    scr = app.screen
    out = {t: _label(scr, t).region.y for t in ("Legend", "Example", "Usage")}
    out["Keys"] = scr.query_one("#help-keys-title").region.y
    return out


async def _layout(pilot, app) -> dict:
    return {"view": app.view_mode, "ys": _heading_ys(app), "frame": screen_text(app),
            "widgets": [plain(w).rstrip() for w in app.screen.query("Label")]}


@pytest.mark.parametrize("variant", ["80x24", "wide", "class-name"])
async def test_tc_7038_stacked_when_narrow(tmp_path, monkeypatch, variant):
    """TC-7038 (LLR-5909.1/1–3): the help stacks (Legend above Usage) exactly when its right
    column is narrower than its widest fixed Legend line or its Example line
    (`help.<view>@<size>.r0b.stacked`): the kanban, gantt, lanes and chains at 80×24 stacked;
    the kanban and gantt at 196×62, the kanban at 194×29 and the gantt at 118×30 side by side
    (Legend on Usage's row); a 70-cell milestone class line (`help_class_case`) keeps the
    gantt at 118×30 side by side and is clipped with `…` (LLR-1104.1). NC: the shipped
    layout → side by side at 80×24: RED."""
    if variant == "class-name":
        case = ex("help_class_case")
        line = case["class_line"]
        suffix = " · a milestone class"
        name = line[len("◆  "):-len(suffix)]
        shape = "▲"              # a class shape (`marks.SHAPES`; `◆` is the unclassed mark's)
        assert cell_len(shape + line[1:]) == case["class_cells"]

        def board(root):
            built = pf.build(root, extra={pf.OPEN: [dict(
                title="Hito con clase", project_id=pf.PROJECT_ID, milestone=True,
                mark="cls-long", start_date=TODAY.isoformat(), due_date=TODAY.isoformat())]})
            (root / "marks.json").write_text(json.dumps(
                {"version": 1, "marks": [{"id": "cls-long", "name": name, "shape": shape,
                                          "colour": "violet"}]}, ensure_ascii=False),
                encoding="utf-8")
            return built

        async def probe(pilot, app):
            out = await _layout(pilot, app)
            out["class"] = [plain(w).rstrip() for w in app.screen.query("Label")
                            if plain(w).startswith(f"{shape}  " + name[:8])]
            return out
        got = await _help(tmp_path, monkeypatch, "3", (118, 30), probe, board=board)
        assert got["view"] == "gantt"
        assert case["stacked_fixed_rule"] is False
        assert got["ys"]["Legend"] == got["ys"]["Usage"], got["ys"]
        assert len(got["class"]) == 1 and got["class"][0].endswith("…"), got["class"]
        assert cell_len(got["class"][0]) <= case["right"]
        return
    cases = ([(k, SIZE) for k, _v in VIEWS_80] if variant == "80x24"
             else [(k, s) for k, _v, s in WIDE])
    for key, size in cases:
        want = _help_example(key, size)
        got = await _help(tmp_path, monkeypatch, key, size, _layout)
        assert got["view"] == want["view"]
        ys = got["ys"]
        if want["r0b"]["stacked"]:
            assert ys["Legend"] < ys["Usage"], (want["view"], size, ys)
        else:
            assert ys["Legend"] == ys["Usage"], (want["view"], size, ys)
        assert want["r0b"]["stacked"] is (variant == "80x24")


async def test_tc_7039_stacked_order(tmp_path, monkeypatch):
    """TC-7039 (LLR-5909.2/1): stacked at 80×24 in the kanban, the `Legend` heading is above
    `Example`, which is above `Usage`, and the Keys band's heading below all three. NC: keep
    the DOM order → `Usage` above `Legend`: RED."""
    got = await _help(tmp_path, monkeypatch, "4", SIZE, _layout)
    ys = got["ys"]
    assert ys["Legend"] < ys["Example"] < ys["Usage"] < ys["Keys"], ys
    assert ex("help", "kanban@80x24", "r0b", "order") == ["Legend", "Example", "Usage", "Keys"]


async def test_tc_7040_legend_whole(tmp_path, monkeypatch):
    """TC-7040 (LLR-5909.3/1): at 80×24 the kanban's, gantt's, lanes' and chains' Legend
    lines are painted whole — each of `help.<view>@80x24.r0b.legend` is one help line's text,
    none ends in `…` (shipped: `legend_cut`, 3, 4, 6 and 0 lines cut). NC: clip at the
    side-by-side right column → `▐  project band, by…`: RED."""
    for key, view in VIEWS_80:
        want = ex("help", f"{view}@80x24")
        got = await _help(tmp_path, monkeypatch, key, SIZE, _layout)
        for line in want["r0b"]["legend"]:
            assert line in got["widgets"], (view, line)
        for cut in want["legend_cut"]:
            assert cut not in got["widgets"], (view, cut)


@pytest.mark.parametrize("variant", ["80", "196", "one-row"])
async def test_tc_7041_meaning_wraps(tmp_path, monkeypatch, variant):
    """TC-7041 (LLR-5909.4/1–3): the Example's meaning wraps at spaces into rows no wider
    than its column: the kanban at 80×24 paints `help.kanban@80x24.r0b.meaning_rows` (2 rows
    at 69), at 196×62 `help.kanban@196x62.r0b.meaning_rows` (2 rows at 56), the gantt at
    80×24 `help.gantt@80x24.r0b.meaning_rows` (1 row). NC: the shipped `Label` → one row,
    the 196 meaning ends `· 2 wa`: RED."""
    key, view, size = {"80": ("4", "kanban", SIZE), "196": ("4", "kanban", (196, 62)),
                       "one-row": ("3", "gantt", SIZE)}[variant]
    want = ex("help", f"{view}@{size[0]}x{size[1]}")

    async def probe(pilot, app):
        return await _rows_of(pilot, app, _label(app.screen, want["meaning"]))
    rows = await _help(tmp_path, monkeypatch, key, size, probe)
    assert [r.strip() for r in rows if r.strip()] == want["r0b"]["meaning_rows"], rows
    assert all(cell_len(r.strip()) <= want["r0b"]["width"] for r in rows)


def test_tc_7042_examples_fit_80():
    """TC-7042 (LLR-5909.5/1): every view's Example line (`views.help_example`, as painted:
    its markup's plain text) is `help_examples_all.<view>.example_cells` cells, the widest
    `help_examples_widest`, at most the help's content width at 80 columns
    (`help.kanban@80x24.inner`, 69). NC: an Example line of 70 cells → cut at 80: RED."""
    from taskboard import views
    inner = ex("help", "kanban@80x24", "inner")
    widest = 0
    for mode, want in ex("help_examples_all").items():
        example, _meaning = views.help_example(mode)
        cells = cell_len(Text.from_markup(example).plain) if example else 0
        assert cells == want["example_cells"], mode
        assert cells <= inner, (mode, cells, inner)
        widest = max(widest, cells)
    assert widest == ex("help_examples_widest")


async def test_tc_7043_wide_help_unchanged(tmp_path, monkeypatch):
    """TC-7043 (LLR-5909.6/1): side by side the help is as shipped but for the meaning's
    wrap: at 196×62 (kanban, gantt), 194×29 (kanban) and 118×30 (gantt) the frame equals the
    shipped `help.<view>@<size>.frame` row by row — the pinned foot rows masked
    (`pinned_foot_rows`, R0a's Global line), and on the meaning's rows only the cells left of
    the right column compared — and the meaning's rows read `r0b.meaning_rows` there. NC:
    always stack → the 196 kanban draws Legend above Usage: RED.

    Batch 2026-12-23-batch-01 inc12A (LLR-6201.1) added `⇥   Layout` to Gantt's Keys band,
    adding one row inside `#help-body` (centering shifts `gantt@196x62`'s box up by 1 row
    and adjusts the 1-cell scrollbar thumb at `gantt@118x30`). For `gantt`, Legend, Example,
    Usage, and every row from top border `╭` through the `Keys` heading remain unchanged
    (modulo that 1-cell scrollbar glyph at `118×30`), `╰` and below match verbatim, and
    `⇥   Layout` is pinned in the Keys band; `kanban` stays row-for-row identical."""
    sb_glyphs = set(" ▁▂▃▄▅▆▇█┃│")
    for key, view, size in WIDE:
        want = ex("help", f"{view}@{size[0]}x{size[1]}")
        got = await _help(tmp_path, monkeypatch, key, size, _layout)
        frame, shipped = got["frame"], want["frame"]
        assert len(frame) == len(shipped)
        assert got["ys"]["Legend"] == got["ys"]["Usage"], (view, size)
        head = pf.index_of(shipped, "Legend")
        x = shipped[head].index("Legend")
        meaning = want["r0b"]["meaning_rows"]
        at = pf.index_of(frame, meaning[0])
        assert frame[at].index(meaning[0]) == x, (view, size)
        for k, part in enumerate(meaning):
            row = frame[at + k]
            assert row[x:x + len(part)] == part and row[x + len(part)] == " ", \
                (view, size, k, row)
        rows = set(range(at, at + len(meaning)))
        if view == "gantt":
            assert any("⇥   Layout" in w for w in got["widgets"]), (view, size)
            top_g, top_s = pf.index_of(frame, "╭"), pf.index_of(shipped, "╭")
            keys_s = pf.index_of(shipped, "Keys")
            bot_g, bot_s = pf.index_of(frame, "╰"), pf.index_of(shipped, "╰")
            shift = top_g - top_s
            assert shift == (-1 if size == (196, 62) else 0), (view, size, shift)
            assert bot_g == bot_s and frame[bot_g:] == shipped[bot_s:], (view, size)
            sb = shipped[top_s].rindex("╮") - 3 if size == (118, 30) else None
            for s_i in range(top_s, keys_s + 1):
                g_i = s_i + shift
                g, s = frame[g_i], shipped[s_i]
                if g_i in rows:
                    assert g[:x] == s[:x], (view, size, g_i)
                elif sb is not None and g != s:
                    assert g[:sb] == s[:sb] and g[sb + 1:] == s[sb + 1:], (view, size, g_i)
                    assert g[sb] in sb_glyphs and s[sb] in sb_glyphs, (view, size, g_i)
                else:
                    assert g == s, (view, size, g_i, g, s)
            if size == (196, 62):
                assert any("⇥   Layout" in r for r in frame[keys_s + shift:bot_g])
            continue
        for i, (g, s) in enumerate(zip(frame, shipped)):
            if i in want["pinned_foot_rows"]:
                continue
            if i in rows:
                assert g[:x] == s[:x], (view, size, i)
            else:
                assert g == s, (view, size, i, g, s)


async def test_at_5909_the_legend_column(tmp_path, monkeypatch):
    """AT-5909 (TC-7052; HLR-5909/1): `?` at 80×24 in the kanban, gantt, lanes and chains →
    stacked, Legend first, no Legend line cut (`help.<view>@80x24.r0b.legend` whole); at
    196×62, 194×29 and 118×30 side by side. NC: the shipped help at 80×24 →
    `help.kanban@80x24.legend_cut` (3 lines end in `…`): RED."""
    for key, view in VIEWS_80:
        want = ex("help", f"{view}@80x24")
        got = await _help(tmp_path, monkeypatch, key, SIZE, _layout)
        assert got["ys"]["Legend"] < got["ys"]["Example"] < got["ys"]["Usage"], view
        assert all(line in got["widgets"] for line in want["r0b"]["legend"]), view
    for key, view, size in WIDE:
        got = await _help(tmp_path, monkeypatch, key, size, _layout)
        assert got["ys"]["Legend"] == got["ys"]["Usage"], (view, size)
