"""incD4 — the recent block and the visual pass: the black-box acceptance tests
AT-5531..AT-5536 (batch 2026-12-11-batch-02 · US-5504 · HLR-5531..5538).

Every AT runs the real `TaskboardApp` in pytest (`app.run_test`) over the
examples' board written under `tmp_path`, and drives it with the keys a terminal
delivers: `n` opens the pad, `alt+r` is posted as a terminal posts it
(`fx.post_key(pilot, "alt+r", "r")`; the pilot's own `press("alt+…")` sends char
None), `alt+l` divides, `↵`/`esc` leave the Added list. No clipboard is read or
written.

Every expected rule, row, colour, header line and age is read from
`incD4/examples/examples.json`; the store's records are stamped `now − offset_s`
from the same file and today is frozen to `today` through the `date` seam in
`models`/`views`/`app`/`inbox` and the `datetime` seam in `app`/`inbox`, so the
7-day window's kept half is exact and every age comes out as the example says.
The pad's spans are asserted on the painted rows (foreground from Textual's
compositor, bold and underline from the pad's rendered segments).
"""
from __future__ import annotations

import importlib
import json
import re
from contextlib import asynccontextmanager
from datetime import date as _date
from datetime import datetime as _datetime
from datetime import timedelta as _timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len
from rich.style import Style
from rich.text import Text

import capture_fixture as fx
from capture_fixture import home  # noqa: F401
from taskboard import app as app_module
from taskboard import models

REPO = Path(__file__).resolve().parents[1]
EXAMPLES_PATH = (REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD4"
                 / "examples" / "examples.json")
EX = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
NOW = _datetime.fromisoformat(EX["now"])
TODAY = _date.fromisoformat(EX["today"])
T = EX["tones"]
RULE = EX["rule"]["rule"]
HEADING = EX["recent_heading"]
ROWS = EX["recent"]["rows_text"]
LOOSE = EX["loose_line"]

PROJECTS = (("p-portal", "Portal cliente", "blue"), ("p-ingest", "Ingest de datos", "indigo"),
            ("p-huerta", "Huerta", "green"), ("p-coche", "Coche", "fuchsia"),
            ("p-reforma", "Reforma", "pink"))
TASKS = (("t-0", "Leer el libro", None), ("t-1", "Pintar las paredes", "p-reforma"),
         ("t-2", "Documentar la API", None), ("t-3", "Llamar a la abuela", "p-ingest"),
         ("t-4", "Regar los tomates", "p-huerta"), ("t-5", "Cambiar ruedas", "p-coche"),
         ("t-6", "Arreglar el login", "p-portal"),
         ("t-old", "Old one", "p-huerta"), ("t-new", "Newer", "p-huerta"))
CREATED = {"t-old": "2026-01-01T09:00:00", "t-new": "2026-02-01T09:00:00"}
LOOSE_NOTES = ("comprar un regalo", "zzyzx", "qwerty", "xyzzy")
WAIT_NOTE = "wait @maria"


@pytest.fixture(autouse=True)
def frozen(monkeypatch):
    class _Today(_date):
        @classmethod
        def today(cls):
            return TODAY

    class _Now(_datetime):
        @classmethod
        def now(cls, tz=None):
            return _datetime(NOW.year, NOW.month, NOW.day, NOW.hour, NOW.minute,
                             NOW.second, tzinfo=tz)

    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.inbox"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today, raising=False)
    for name in ("taskboard.app", "taskboard.inbox"):
        monkeypatch.setattr(importlib.import_module(name), "datetime", _Now, raising=False)


# --------------------------------------------------------------------------- #
# the examples' board, its records, and the pilot
# --------------------------------------------------------------------------- #
def board(path: Path) -> models.Board:
    projects = [models.Project(name, colour, id=pid) for pid, name, colour in PROJECTS]
    tasks = [models.Task(title, project_id=project, phase="Backlog", id=tid,
                         created=CREATED.get(tid))
             for tid, title, project in TASKS]
    return models.Board(projects, tasks, Path(path), fx.settings(),
                        ["Backlog", "Doing", "Done"])


def at_of(offset_s: float) -> str:
    return (NOW - _timedelta(seconds=offset_s)).isoformat(timespec="seconds")


@asynccontextmanager
async def capture(home, pad: str = "", records=None, size=fx.W118, cursor=None,
                  missing: tuple = ()):
    p = fx.build_f(home, extra_boards=[("casa", "Casa", "sky",
                                        board(home / "boards" / "casa" / "board.json"))]
                   + [(bid, bid.title(), "sky", None) for bid in missing],
                   last="casa")
    fx.write_store(home, pad=pad, dumped=list(records or []))
    app = fx.open_f_app()
    async with app.run_test(size=size) as pilot:
        await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        if cursor is not None:
            await fx.cursor_to(pilot, app, *cursor)
        yield app, pilot, p


def records_from_examples(board_path: Path) -> list[dict]:
    """The examples' seven filings, oldest first (the store appends them)."""
    return [fx.entry(rec["title"], rec["task"], rec["title"], board_path, rec["project"],
                     at=at_of(rec["offset_s"]))
            for rec in EX["recent"]["records"]]


def append_record(board_path: Path, title: str, project: str, offset_s: float,
                  task: str = "t-4") -> dict:
    text = "otra nota, no el titulo"
    e = fx.entry(text, task, title, board_path, project, at=at_of(offset_s))
    e["kind"] = "append"
    e["appended"] = {"block": "— Dec 9, from capture —\n" + text, "urls": [],
                     "images": [], "sources": []}
    return e


# --------------------------------------------------------------------------- #
# reading what the product drew
# --------------------------------------------------------------------------- #
def cells_for(app, expected: str) -> list[tuple[str, str | None]]:
    for cells in fx.painted(app):
        joined = "".join(c for c, _ in cells)
        pos = joined.find(expected)
        if pos < 0:
            continue
        i = seen = 0
        while seen < pos and i < len(cells):
            if cells[i][0]:
                seen += 1
            i += 1
        out, j = [], 0
        while j < len(expected) and i < len(cells):
            ch, fg = cells[i]
            out.append((ch, fg))
            if ch:
                j += 1
            i += 1
        if j == len(expected):
            return out
    raise AssertionError(f"row {expected!r} is not painted: {fx.screen_rows(app)}")


def assert_tone(app, expected: str, hex_code: str) -> None:
    cells = cells_for(app, expected)
    bad = [(c, fg) for c, fg in cells if c and fg != hex_code]
    assert not bad, f"row {expected!r} is not all {hex_code}: {bad}"


def assert_seg(app, row: str, segment: str, hex_code: str) -> None:
    cells = cells_for(app, row)
    vis, idx = [], []
    for i, (ch, _fg) in enumerate(cells):
        if ch:
            vis.append(ch)
            idx.append(i)
    text = "".join(vis)
    a = text.index(segment)
    got = [cells[idx[k]] for k in range(a, a + len(segment))]
    bad = [(c, fg) for c, fg in got if c and fg != hex_code]
    assert not bad, f"{segment!r} in {row!r} is not {hex_code}: {bad}"


def text_styles(t: Text) -> list[tuple[str | None, bool]]:
    out: list[tuple[str | None, bool]] = [(None, False)] * len(t.plain)
    for a, b, style in t.spans:
        st = Style.parse(str(style))
        fg = st.color.triplet.hex.lower() if st.color and st.color.triplet else None
        for i in range(a, min(b, len(out))):
            out[i] = (fg, bool(st.bold))
    return out


def rail_text(app) -> Text:
    widget = fx.by_id(app, "cap-rail")
    content = getattr(widget, "content", None)
    assert isinstance(content, Text), type(content)
    return content


def assert_bold(app, needle: str) -> None:
    t = rail_text(app)
    a = t.plain.index(needle)
    styles = text_styles(t)
    assert {styles[i][1] for i in range(a, a + len(needle))} == {True}, needle


def rail_rows(app) -> list[str]:
    return [x.strip() for x in fx.rail_lines(app) if x.strip().startswith("✓")]


def rail_block(app) -> tuple[list[str], int]:
    lines = [x.strip() for x in fx.rail_lines(app)]
    for i, line in enumerate(lines):
        if line == RULE:
            return lines, i
    return lines, -1


def blocks(app) -> list[list[str]]:
    lines = fx.rail_lines(app)
    starts = [i for i, r in enumerate(lines) if re.match(r"^[ ▌]\d+ ", r)]
    return [lines[s:(starts[k + 1] if k + 1 < len(starts) else len(lines))]
            for k, s in enumerate(starts)]


def pad_cells(pad, row: int) -> list[tuple[str, str | None, bool, bool]]:
    out: list[tuple[str, str | None, bool, bool]] = []
    for seg in pad.render_line(row):
        st = seg.style
        fg = st.color.triplet.hex.lower() if st and st.color and st.color.triplet else None
        bold = bool(getattr(st, "bold", False)) if st else False
        under = bool(getattr(st, "underline", False)) if st else False
        for ch in seg.text:
            out.append((ch, fg, bold, under))
            out += [("", fg, bold, under)] * (cell_len(ch) - 1)
    return out


def pad_line(pad, row: int, text: str) -> list[tuple[str, str | None, bool, bool]]:
    cells = pad_cells(pad, row)
    visible = "".join(c for c, *_rest in cells)
    assert visible.startswith(text), (row, repr(visible[:len(text)]), repr(text))
    return cells[:len(text)]


def list_rows(app) -> list[str]:
    body = fx.plain(fx.by_id(app, "al-body", screen=app.screen))
    return [line.split("│")[0] for line in body.split("\n")]


def counts_of(header: str) -> tuple[int, int, int, int]:
    m = re.search(r"CAPTURE  (\d+) notes? · (\d+) to file · (\d+) waiting · (\d+) loose", header)
    assert m, header
    return tuple(int(x) for x in m.groups())


def eleven_note_pad() -> str:
    notes = ["huerta", "portal cliente", "arreglar el login", "regar los tomates",
             "tomates", "coche", WAIT_NOTE] + list(LOOSE_NOTES)
    return "\n____\n".join(notes)


def four_note_pad() -> str:
    return "\n____\n".join(["huerta", "regar los tomates", WAIT_NOTE, LOOSE_NOTES[0]])


# --------------------------------------------------------------------------- #
# AT-5531 — the recent block (HLR-5531, HLR-5532, HLR-5533, LLR-5532.2/.3/.6)
# --------------------------------------------------------------------------- #
async def test_AT_5531_the_recent_block_under_the_notes(home):
    """AT-5531: with the seven example records and a two-note pad, `n` draws the
    forty-`─` rule, `recent`, then the five `recent.rows_text` in order; the
    omitted and dropped filings appear nowhere and no line holds `✓ dumped`; the
    project names carry their colours; each row's `✓` is bold `done`, its title
    `ink`, each ` · ` `dim` and its age `mut`; a second run's two append records
    give `recent.append.rows_text` with `Huerta` green and `no project` violet."""
    board_path = home / "boards" / "casa" / "board.json"
    async with capture(home, pad="una nota\n____\notra nota",
                       records=records_from_examples(board_path)) as (app, _p, _):
        lines, i = rail_block(app)
        assert i >= 0, lines
        assert lines[i] == RULE, lines[max(0, i - 3):i + 3]
        assert lines[i + 1] == HEADING, lines[max(0, i - 3):i + 4]
        assert lines[i + 2:i + 2 + len(ROWS)] == ROWS, lines[i:i + 8]
        text = fx.rail_text(app)
        for gone in EX["recent"]["omitted"] + EX["recent"]["dropped"]:
            assert gone not in text, gone
        assert "✓ dumped" not in text
        assert_seg(app, ROWS[0], "Portal cliente", T["blue"])
        assert_seg(app, ROWS[2], "Huerta", T["green"])
        assert_seg(app, ROWS[1], "Coche", T["fuchsia"])
        row = ROWS[0]
        assert_bold(app, "✓")
        assert_seg(app, row, "✓", T["done"])
        assert_seg(app, row, EX["recent"]["rows"][0]["title"], T["ink"])
        assert_seg(app, row, EX["recent"]["rows"][0]["age"], T["mut"])
        assert_seg(app, row, " · ", T["dim"])

    append = EX["recent"]["append"]
    # the store appends (R-E1-45), so the older 2 h filing is written first and
    # the 30 min one last; the block reads the store newest first
    appends = [append_record(board_path, append["rows"][1]["title"],
                             append["rows"][1]["project"],
                             EX["ages"]["two_hours_7200s"]["offset_s"]),
               append_record(board_path, append["rows"][0]["title"],
                             append["rows"][0]["project"],
                             EX["ages"]["two_min_150s"]["offset_s"] * 12)]
    async with capture(home, pad="una nota", records=appends) as (app, _p, _):
        rows = rail_rows(app)
        assert rows == append["rows_text"], rows
        assert_seg(app, rows[1], "Huerta", T["green"])
        assert_seg(app, rows[0], append["standalone"]["project"], T["violet"])


# --------------------------------------------------------------------------- #
# AT-5532 — the block hides (HLR-5534, LLR-5531.5)
# --------------------------------------------------------------------------- #
async def test_AT_5532_the_block_hides_when_there_is_nothing(home):
    """AT-5532: an empty store draws no `recent` and no rule; a store whose only
    record is 8 days old draws neither; a pad with no note and one kept filing
    reads `no notes yet`, the rule, `recent` and one row."""
    board_path = home / "boards" / "casa" / "board.json"
    async with capture(home, pad="una nota") as (app, _p, _):
        lines, i = rail_block(app)
        assert i < 0, lines
        assert not any(x == HEADING for x in lines), lines

    stale = EX["recent"]["records"][0]
    async with capture(home, pad="una nota",
                       records=[fx.entry(stale["title"], stale["task"], stale["title"],
                                         board_path, stale["project"],
                                         at=at_of(stale["offset_s"]))]) as (app, _p, _):
        lines, i = rail_block(app)
        assert i < 0, lines
        assert not any(x == HEADING for x in lines), lines

    newest = ROWS[0].split(" · ")[0][2:]
    async with capture(home, pad="", records=[fx.entry(newest, "t-6", newest, board_path,
                                                       "p-portal",
                                                       at=at_of(EX["ages"]["three_min_180s"]["offset_s"]))]) as (app, _p, _):
        lines = [x.strip() for x in fx.rail_lines(app)]
        assert lines[0] == "no notes yet", lines
        assert RULE in lines, lines
        i = lines.index(RULE)
        assert lines[i + 1] == HEADING, lines
        assert rail_rows(app) == [ROWS[0]], rail_rows(app)


# --------------------------------------------------------------------------- #
# AT-5533 — alt+r (HLR-5535, LLR-5535.1)
# --------------------------------------------------------------------------- #
async def test_AT_5533_alt_r_opens_the_added_list_on_the_filing(home):
    """AT-5533: the newest filing names `Old one` while `Newer` is the list's
    first row → `n`, `alt+r` puts the Added list on top with `▶` on `Old one`'s
    row (not `Newer`'s), and `↵` opens the filing's board on `Old one`; a second
    run's `n`, `alt+r`, `esc` returns to the pad unchanged."""
    board_path = home / "boards" / "casa" / "board.json"
    old = next(t for t in TASKS if t[0] == "t-old")
    new = next(t for t in TASKS if t[0] == "t-new")
    rec = fx.entry(old[1], old[0], old[1], board_path, "p-huerta",
                   at=at_of(EX["ages"]["three_min_180s"]["offset_s"]))
    async with capture(home, pad="una nota", records=[rec]) as (app, pilot, _p):
        await fx.post_key(pilot, "alt+r", "r")
        await pilot.pause(0.3)
        assert type(app.screen).__name__ == "AddedList", fx.screen_names(app)
        rows = list_rows(app)
        first = next((x for x in rows if new[1] in x), None)
        target = next((x for x in rows if old[1] in x), None)
        assert first is not None and not first.startswith("▶"), rows[:12]
        assert target is not None and target.startswith("▶"), rows[:12]
        await pilot.press("enter")
        await pilot.pause(0.4)
        assert app.selected_task_id == old[0], app.selected_task_id
        assert Path(app.board.path).resolve() == board_path.resolve(), app.board.path

    async with capture(home, pad="una nota", records=[rec]) as (app, pilot, _p):
        before = fx.pad_of(app).text
        await fx.post_key(pilot, "alt+r", "r")
        await pilot.pause(0.3)
        assert type(app.screen).__name__ == "AddedList", fx.screen_names(app)
        await pilot.press("escape")
        await pilot.pause(0.3)
        assert fx.on_capture(app), fx.screen_names(app)
        assert fx.pad_of(app).text == before


# --------------------------------------------------------------------------- #
# AT-5534 — the pad's highlights (HLR-5536)
# --------------------------------------------------------------------------- #
async def test_AT_5534_the_pads_highlights(home):
    """AT-5534: rows 0, 3, 6, 9 bold `#e6edf7` and rows 1, 4 not bold; row 7
    every cell `#fbbf24` with its URL cells underlined and row 1's URL cells
    underlined; row 2 `─` only, `#5b6675`, with no highlight-map entry; a body
    line's pen shows `ask` in `#60a5fa`; a first line's pen is bold with
    `Arreglar el login` in `#60a5fa` and no bright cell; the non-ASCII pad's
    title ends at its 18th byte and `wait @maría` is `#fbbf24`; the pen keeps its
    hue beside a URL and beside the wait tone."""
    lines = EX["pad"]["lines"]
    async with capture(home, pad="\n".join(lines)) as (app, _p, _):
        pad = fx.pad_of(app)
        for row in EX["pad"]["titles"]:
            cells = pad_line(pad, row, lines[row])
            assert {c[2] for c in cells} == {True}, row
            assert {c[1] for c in cells} == {T["bright"]}, row
        for row in (1, 4):
            cells = pad_line(pad, row, lines[row])
            assert not any(c[2] for c in cells), row
        start, end = EX["pad"]["urls"]["1"][0]
        row1 = pad_line(pad, 1, lines[1])
        assert all(c[3] for c in row1[start:end]), row1[start:end]
        assert not any(c[3] for c in row1[:start] + row1[end:]), row1
        wait_row = EX["pad"]["waits"][0]
        cells = pad_line(pad, wait_row, lines[wait_row])
        assert {c[1] for c in cells} == {T["soon"]}, wait_row
        start, end = EX["pad"]["urls"][str(wait_row)][0]
        assert all(c[3] for c in cells[start:end]), cells[start:end]
        divider_row = next(i for i, x in enumerate(lines) if x == "____")
        assert not pad._highlights.get(divider_row), pad._highlights.get(divider_row)
        divider = pad_cells(pad, divider_row)
        glyphs = [c for c in divider if c[0] and c[0] != " "]
        assert glyphs and {c[0] for c in glyphs} == {"─"}, {c[0] for c in glyphs}
        assert {c[1] for c in glyphs} == {T["dim"]}, {c[1] for c in glyphs}

    pen_line = EX["pad"]["pen_line"]
    async with capture(home, pad="arreglar el login\n" + pen_line["line"]) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), 1, pen_line["line"])
        at = pen_line["line"].index(pen_line["coloured"])
        assert {cells[i][1] for i in range(at, at + len(pen_line["coloured"]))} == \
            {pen_line["hex"]}, cells

    title_pen = EX["pad"]["title_pen"]
    async with capture(home, pad="\n".join(title_pen["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), title_pen["row"],
                         title_pen["lines"][title_pen["row"]])
        assert {c[2] for c in cells} == {True}, cells
        assert T["bright"] not in {c[1] for c in cells}, {c[1] for c in cells}
        assert {cells[i][1] for i in range(*title_pen["inner"])} == {title_pen["hex"]}, cells

    non = EX["pad"]["nonascii"]
    async with capture(home, pad="\n".join(non["lines"])) as (app, _p, _):
        pad = fx.pad_of(app)
        title = non["lines"][0]
        cells = pad_line(pad, 0, title)
        assert {c[2] for c in cells} == {True}, cells
        assert cell_len(title) < len(title.encode("utf-8")), title
        spans = pad._highlights.get(0) or []
        assert spans and max(b for _a, b, _n in spans) == len(title.encode("utf-8")), spans
        wait_row = non["waits"][0]
        wcells = pad_line(pad, wait_row, non["lines"][wait_row])
        assert {c[1] for c in wcells} == {T["soon"]}, wcells
        start, end = non["urls"]["1"][0]
        url_cells = pad_line(pad, 1, non["lines"][1])
        assert all(c[3] for c in url_cells[start:end]), url_cells[start:end]

    pen_url = EX["pad"]["pen_url"]
    async with capture(home, pad="\n".join(pen_url["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), pen_url["row"], pen_url["lines"][pen_url["row"]])
        start, end = pen_url["url"]
        assert all(c[3] for c in cells[start:end]), cells[start:end]
        assert {c[1] for c in cells[start:end]} == {title_pen["hex"]}, cells[start:end]

    pen_wait = EX["pad"]["pen_wait"]
    async with capture(home, pad="\n".join(pen_wait["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), pen_wait["row"],
                         pen_wait["lines"][pen_wait["row"]])
        for a, b in ((0, 12), (26, 35)):
            assert {cells[i][1] for i in range(a, b)} == {T["soon"]}, (a, b, cells[a:b])
        assert {cells[i][1] for i in range(18, 23)} == {title_pen["hex"]}, cells[18:23]


# --------------------------------------------------------------------------- #
# AT-5535 — the rail's colours (HLR-5537)
# --------------------------------------------------------------------------- #
async def test_AT_5535_the_rails_colours_and_the_loose_line(home):
    """AT-5535: the project destination `Huerta` is `#4ade80`; the task
    destination's title and project are `#60a5fa`; the `why` words are
    `#5b6675`; the loose note reads `· loose — stays here` in `#5b6675` with no
    `→` line; the waiting note reads its `⧗` line then `then → …` in `#5b6675`,
    with no loose line and no `why` line."""
    pad = "\n____\n".join(["huerta", "arreglar el login", WAIT_NOTE, LOOSE_NOTES[0]])
    async with capture(home, pad=pad) as (app, _p, _):
        lines = fx.rail_lines(app)
        project_row = next(x.strip() for x in lines if "→ Huerta" in x)
        task_row = next(x.strip() for x in lines if "→ add to: Arreglar el login" in x)
        why_row = next(x[x.index("why "):] for x in lines if "why " in x and "login" in x)
        loose_block = next(b for b in blocks(app) if LOOSE_NOTES[0] in "\n".join(b))
        wait_block = next(b for b in blocks(app) if "⧗" in "\n".join(b))
        assert_seg(app, project_row, "Huerta", T["green"])
        assert_seg(app, task_row, "Arreglar el login", T["blue"])
        assert_seg(app, task_row, "Portal cliente", T["blue"])
        assert_tone(app, why_row, T["dim"])
        assert any(LOOSE in x for x in loose_block), loose_block
        assert_tone(app, LOOSE, T["dim"])
        assert not [x for x in loose_block if "→" in x], loose_block
        who = fx.need("inbox", "wait_of")(WAIT_NOTE)[1]
        label = fx.need("inbox", "wait_since_label")(TODAY, TODAY)
        wait_text = f"⧗ waiting on {who} · {label}"
        assert any(wait_text in x for x in wait_block), wait_block
        assert_tone(app, wait_text, T["soon"])
        then_text = "then → " + app_module.hit_text(None).plain
        assert_tone(app, then_text, T["dim"])
        assert LOOSE not in "\n".join(wait_block), wait_block
        assert not [x for x in wait_block if "why " in x], wait_block


# --------------------------------------------------------------------------- #
# AT-5536 — the header (HLR-5538)
# --------------------------------------------------------------------------- #
async def test_AT_5536_the_headers_counts_and_tones(home):
    """AT-5536: a four-note pad reads `header.four` with its four tones; `alt+l`
    and a fifth loose note typed → `header.recount`; a run with one board's file
    missing → `header.unread`; a run with the started pad → `header.started`
    (the started note counts, R-E3-10)."""
    async with capture(home, pad=four_note_pad()) as (app, pilot, _):
        assert fx.head(app) == EX["header"]["four"], fx.head(app)
        head_row = fx.head(app)
        for pattern, tone in ((r"(\d+) notes", T["mut"]), (r"(\d+) to file", T["accent"]),
                              (r"(\d+) waiting", T["soon"]), (r"(\d+) loose", T["dim"])):
            m = re.search(pattern, head_row)
            assert m, head_row
            assert_seg(app, head_row, m.group(0), tone)
        await fx.press(pilot, "alt+l")
        await fx.type_text(pilot, LOOSE_NOTES[2])
        await pilot.pause(0.3)
        assert fx.head(app) == EX["header"]["recount"], fx.head(app)

    missing_pad = "\n____\n".join(["huerta", LOOSE_NOTES[1]])
    async with capture(home, pad=missing_pad, missing=("gone",)) as (app, _p, _):
        assert fx.head(app) == EX["header"]["unread"], fx.head(app)

    async with capture(home, pad="\n".join([LOOSE_NOTES[1], "____", ""])) as (app, _p, _):
        assert fx.head(app) == EX["header"]["started"], fx.head(app)

    async with capture(home, pad=eleven_note_pad()) as (app, _p, _):
        assert fx.head(app) == EX["header"]["eleven"], fx.head(app)
        counts = counts_of(fx.head(app))
        assert sum(counts[1:]) == counts[0], counts
