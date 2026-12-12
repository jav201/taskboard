"""incD4 — the recent block and the visual pass: the test cases (batch
2026-12-11-batch-02 · US-5504 · HLR-5531..5538 · LLR-5531.1–5538.5 ·
TC-5821..TC-5859).

Every case of `incD4/02-test-cases-D4.md` is here, both layers: the pure seams
(`pad_highlights`, `age_label`, `head_counts` and `capture_head`'s text) at layer
0, and the rail's block, the pad's painted tones, the header's tones, `alt+r`,
`alt+l` and typing through Textual's pilot on the real `TaskboardApp`.

WHY the names are reached lazily: this file must collect on the base tree, where
`pad_highlights`, `age_label`, `head_counts` and the `recent` block do not exist.
Each test asks for its own seam inside the body (`fx.need(app_module, "...")`), so
a missing name is that test's own RED, never a collection error.

WHY the clock is frozen: every expected age, round-2 row, rule and header is read
from `incD4/examples/examples.json`, computed at `now` = 2026-12-11T09:30:00. The
store's records are stamped `now − offset_s` from that same file, and today is
2026-12-11 through the `date` seam in `models`/`views`/`app`/`inbox` and the
`datetime` seam in `app`/`inbox` (as `tests/test_holidays_app.py` does), so the
7-day window's kept half (604 800 s) is exact and every age comes out as the
example says. Nothing is retyped: each expected value is loaded from the file.

CLIPBOARD: nothing here reads or writes it. The pad is driven by keys and
`fx.set_pad`; the store and the boards live under `tmp_path` only (the
`conftest.py` home seam plus `tests/capture_fixture.py`'s `home`).
"""
from __future__ import annotations

import importlib
import json
import re
import time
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
from taskboard.suggest import corpus, options, suggest_all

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

#: the board the examples' filings name (its projects carry the round-2 colours)
PROJECTS = (("p-portal", "Portal cliente", "blue"), ("p-ingest", "Ingest de datos", "indigo"),
            ("p-huerta", "Huerta", "green"), ("p-coche", "Coche", "fuchsia"),
            ("p-reforma", "Reforma", "pink"))
TASKS = (("t-0", "Leer el libro", None), ("t-1", "Pintar las paredes", "p-reforma"),
         ("t-2", "Documentar la API", None), ("t-3", "Llamar a la abuela", "p-ingest"),
         ("t-4", "Regar los tomates", "p-huerta"), ("t-5", "Cambiar ruedas", "p-coche"),
         ("t-6", "Arreglar el login", "p-portal"),
         ("t-old", "Old one", "p-huerta"), ("t-new", "Newer", "p-huerta"))
CREATED = {"t-old": "2026-01-01T09:00:00", "t-new": "2026-02-01T09:00:00"}

#: the six notes the eleven-note pad files (a real hit each: probe-verified)
TO_FILE_NOTES = ("huerta", "portal cliente", "arreglar el login", "regar los tomates",
                 "tomates", "coche")
#: four notes no document shares a word with (weak or no hit: `+ new project`)
LOOSE_NOTES = ("comprar un regalo", "zzyzx", "qwerty", "xyzzy")
WAIT_NOTE = "wait @maria"


# --------------------------------------------------------------------------- #
# the clock: the requirements' frozen now (2026-12-11T09:30:00, a Friday)
# --------------------------------------------------------------------------- #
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
# fixtures: the examples' board, its records, and the pilot
# --------------------------------------------------------------------------- #
def board(path: Path) -> models.Board:
    """The examples' five projects and the tasks their filings name (plus the
    `Old one` / `Newer` pair TC-5839's cursor case needs)."""
    projects = [models.Project(name, colour, id=pid) for pid, name, colour in PROJECTS]
    tasks = [models.Task(title, project_id=project, phase="Backlog", id=tid,
                         created=CREATED.get(tid))
             for tid, title, project in TASKS]
    return models.Board(projects, tasks, Path(path), fx.settings(),
                        ["Backlog", "Doing", "Done"])


def at_of(offset_s: float) -> str:
    """The stamp `offset_s` seconds before the examples' `now`."""
    return (NOW - _timedelta(seconds=offset_s)).isoformat(timespec="seconds")


def offset_for(label: str) -> float:
    """The seconds-before-now offset a committed age label is computed from
    (`30 min`, which the ages table does not hold, is the label's own minutes)."""
    for case in EX["ages"].values():
        if case["label"] == label:
            return case["offset_s"]
    m = re.fullmatch(r"(\d+) min", label)
    assert m, label
    return int(m.group(1)) * 60


@asynccontextmanager
async def capture(home, pad: str = "", records=None, size=fx.W118, raw: str | None = None,
                  cursor=None, missing: tuple = ()):
    """The examples' board `Casa` under `home`, the store written before the app
    starts, the app started as `taskboard` starts it, the home left (`escape`),
    `n`. `missing`: registry entries whose board file does not exist."""
    p = fx.build_f(home, extra_boards=[("casa", "Casa", "sky",
                                        board(home / "boards" / "casa" / "board.json"))]
                   + [(bid, bid.title(), "sky", None) for bid in missing],
                   last="casa")
    if raw is not None:
        (home / "inbox.json").write_text(raw, encoding="utf-8")
    else:
        fx.write_store(home, pad=pad, dumped=list(records or []))
    app = fx.open_f_app()
    async with app.run_test(size=size) as pilot:
        await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        if cursor is not None:
            await fx.cursor_to(pilot, app, *cursor)
        yield app, pilot, p


def records_from_examples(board_path: Path, keys=None) -> list[dict]:
    """The examples' seven filings, oldest first (the store appends), stamped
    `now − offset_s`."""
    out = []
    for rec in EX["recent"]["records"]:
        if keys is not None and rec["title"] not in keys:
            continue
        out.append(fx.entry(rec["title"], rec["task"], rec["title"], board_path,
                            rec["project"], at=at_of(rec["offset_s"])))
    return out


def append_record(board_path: Path, title: str, project: str, offset_s: float,
                  task: str = "t-4") -> dict:
    """One append record (I-D2-1, E3-incD4-8): its title is the task's, its
    project a name, and its `text` deliberately not its title."""
    text = "otra nota, no el titulo"
    e = fx.entry(text, task, title, board_path, project, at=at_of(offset_s))
    e["kind"] = "append"
    e["appended"] = {"block": "— Dec 9, from capture —\n" + text, "urls": [],
                     "images": [], "sources": []}
    return e


# --------------------------------------------------------------------------- #
# the seam, reached lazily
# --------------------------------------------------------------------------- #
def seam(name: str):
    return fx.need(app_module, name)


def ink_highlights(lines: list[str]):
    from taskboard.modals import ink_highlights as fn
    return fn(lines)


def norm_map(spans) -> dict:
    """`{row: sorted [(start, end, name)]}`, empty rows dropped."""
    out = {}
    for row, items in (spans or {}).items():
        rows = sorted((int(a), int(b), str(name)) for a, b, name in items)
        if rows:
            out[int(row)] = rows
    return out


def ex_map(spans) -> dict:
    """The examples' `spans` shape (`{"row": [[a, b, name]]}`) normalised."""
    return norm_map({int(k): v for k, v in spans.items()})


# --------------------------------------------------------------------------- #
# reading what the product drew
# --------------------------------------------------------------------------- #
def cells_for(app, expected: str) -> list[tuple[str, str | None]]:
    """The painted cells covering `expected` on some screen row."""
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


def assert_tone(app, expected: str, hex_code: str, start_at: str | None = None) -> None:
    cells = cells_for(app, expected)
    if start_at is not None:
        text = "".join(c for c, _ in cells)
        j = 0
        while j < text.index(start_at):
            if cells[j][0]:
                j += 1
        cells = cells[j:]
    bad = [(c, fg) for c, fg in cells if c and fg != hex_code]
    assert not bad, f"row {expected!r} is not all {hex_code}: {bad}"


def assert_seg(app, row: str, segment: str, hex_code: str) -> None:
    """`segment`'s cells inside the painted `row` are all `hex_code`."""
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
    """Per character of `t.plain`: (foreground hex | None, bold)."""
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


def assert_bold(app, needle: str, bold: bool = True) -> None:
    t = rail_text(app)
    a = t.plain.index(needle)
    styles = text_styles(t)
    got = {styles[i][1] for i in range(a, a + len(needle))}
    assert got == {bold}, (needle, got)


def rail_rows(app) -> list[str]:
    """The rail's recent rows, stripped, in order (`✓ dumped` included)."""
    return [x.strip() for x in fx.rail_lines(app) if x.strip().startswith("✓")]


def rail_block(app) -> tuple[list[str], int]:
    """(stripped rail lines, the index of the rule line) or (lines, -1)."""
    lines = [x.strip() for x in fx.rail_lines(app)]
    for i, line in enumerate(lines):
        if line == RULE:
            return lines, i
    return lines, -1


def blocks(app) -> list[list[str]]:
    """The rail's per-note blocks, split at the numbered title rows."""
    lines = fx.rail_lines(app)
    starts = [i for i, r in enumerate(lines) if re.match(r"^[ ▌]\d+ ", r)]
    return [lines[s:(starts[k + 1] if k + 1 < len(starts) else len(lines))]
            for k, s in enumerate(starts)]


def pad_cells(pad, row: int) -> list[tuple[str, str | None, bool, bool]]:
    """One pad row's rendered cells: (char, fg hex, bold, underline)."""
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
    """The cells of the document line `text` on the pad's row `row` (asserted
    to be the line the widget actually renders)."""
    cells = pad_cells(pad, row)
    visible = "".join(c for c, *_rest in cells)
    assert visible.startswith(text), (row, repr(visible[:len(text)]), repr(text))
    return cells[:len(text)]


def eleven_note_pad() -> str:
    """The round-2 frame's eleven states in one pad: six notes with a real
    destination, one waiting note, four loose ones (6 · 1 · 4)."""
    notes = list(TO_FILE_NOTES) + [WAIT_NOTE] + list(LOOSE_NOTES)
    return "\n____\n".join(notes)


def four_note_pad() -> str:
    """Two to file, one waiting, one loose (the `header.four` pad)."""
    return "\n____\n".join(["huerta", "regar los tomates", WAIT_NOTE, LOOSE_NOTES[0]])


def counts_of(header: str) -> tuple[int, int, int, int]:
    """The four counts a committed header line carries (never retyped)."""
    m = re.search(r"CAPTURE  (\d+) notes? · (\d+) to file · (\d+) waiting · (\d+) loose", header)
    assert m, header
    return tuple(int(x) for x in m.groups())


# --------------------------------------------------------------------------- #
# HLR-5531 — the recent block under the rail's notes (TC-5821..TC-5825)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("size", [(196, 62), (100, 30)])
async def test_TC_5821_the_block_opens_with_a_forty_dash_rule(home, size):
    """LLR-5531.1: at 196x62 and at 100x30, with the six kept filings, the rail's
    line after the notes is the forty-`─` rule (`rule.rule`) and the line after
    it reads `recent` (`recent_heading`), then the example rows; 2/2."""
    async with capture(home, pad="una nota\n____\notra nota", size=size,
                       records=records_from_examples(home / "boards" / "casa" / "board.json")) as (app, _p, _):
        lines, i = rail_block(app)
        assert i >= 0, lines
        assert lines[i] == RULE, lines[max(0, i - 3):i + 3]
        assert lines[i + 1] == HEADING, lines[max(0, i - 3):i + 4]
        assert lines[i + 2:i + 2 + len(ROWS)] == ROWS, lines[i:i + 8]
        assert fx.rail_lines(app)[i] .strip() == RULE


async def test_TC_5822_the_rule_and_recent_are_dim(home):
    """LLR-5531.2: every painted cell of the rule and of `recent` is the dim
    `#5b6675` (`tones.dim`); 2/2. The positive half is the rule's own cells, so
    a missing block cannot pass this."""
    async with capture(home, pad="una nota",
                       records=records_from_examples(home / "boards" / "casa" / "board.json")) as (app, _p, _):
        assert_tone(app, RULE, T["dim"])
        assert_tone(app, HEADING, T["dim"])
        assert T["dim"] != T["bright"]


@pytest.mark.parametrize("size, shown", [((99, 30), False), ((100, 30), True)])
async def test_TC_5823_no_block_in_the_narrow_layout(home, size, shown):
    """LLR-5531.3: at 99x30 the rail holds no `recent` and no forty-`─` line; at
    100x30 both appear; 2/2."""
    async with capture(home, pad="una nota", size=size,
                       records=records_from_examples(home / "boards" / "casa" / "board.json")) as (app, _p, _):
        lines, i = rail_block(app)
        if shown:
            assert i >= 0 and lines[i + 1] == HEADING, lines
        else:
            assert i < 0, lines
            assert not any(x.strip() == HEADING for x in lines), lines


async def test_TC_5824_the_dumped_line_is_gone(home):
    """LLR-5531.4 (supersedes LLR-4405.13): with three kept filings the rail
    holds no `✓ dumped`, and its last lines are the block's rows; 2/2."""
    kept = {rec["title"] for rec in EX["recent"]["records"][-3:]}
    async with capture(home, pad="una nota",
                       records=records_from_examples(home / "boards" / "casa" / "board.json",
                                                     keys=kept)) as (app, _p, _):
        text = fx.rail_text(app)
        assert "✓ dumped" not in text, text
        assert "kept 7 days" not in text, text
        assert rail_rows(app) == ROWS[:len(kept)], rail_rows(app)
        lines = [x for x in (y.strip() for y in fx.rail_lines(app)) if x]
        assert lines[-1] == ROWS[len(kept) - 1], lines[-4:]


async def test_TC_5825_the_block_over_an_empty_pad(home):
    """LLR-5531.5 (R-E1-42): an empty pad and one kept filing → the rail reads
    `no notes yet`, then the rule, `recent` and one row; 2/2."""
    async with capture(home, pad="",
                       records=records_from_examples(home / "boards" / "casa" / "board.json",
                                                     keys={ROWS[0].split(" · ")[0][2:]})) as (app, _p, _):
        lines = [x.strip() for x in fx.rail_lines(app)]
        assert lines[0] == "no notes yet", lines
        assert RULE in lines, lines
        i = lines.index(RULE)
        assert lines[i + 1] == HEADING, lines
        assert rail_rows(app) == ROWS[:1], rail_rows(app)


# --------------------------------------------------------------------------- #
# HLR-5532 — the last five filings (TC-5826..TC-5831)
# --------------------------------------------------------------------------- #
async def test_TC_5826_five_filings_newest_first(home):
    """LLR-5532.1: the seven-record example store (six kept, `recent.kept`) →
    exactly five rows, newest first, in `recent.rows_text`; `Pintar las paredes`
    (`recent.omitted`) and `Leer el libro` (`recent.dropped`) appear nowhere;
    2/2."""
    board_path = home / "boards" / "casa" / "board.json"
    records = records_from_examples(board_path)
    assert len(records) == len(EX["recent"]["records"])
    async with capture(home, pad="una nota", records=records) as (app, _p, _):
        assert rail_rows(app) == ROWS, rail_rows(app)
        text = fx.rail_text(app)
        for gone in EX["recent"]["omitted"] + EX["recent"]["dropped"]:
            assert gone not in text, (gone, text)


def test_TC_5827b_a_newline_inside_the_first_48_characters_cuts_the_title():
    """LLR-5532.2, made able to fail (E5-D4-4): TC-5827's hostile title has its
    first newline 2 000 000 characters in, so a build that only cut to 48 passed.
    Here the newline is inside the first 48: the row keeps `Arreglar` and nothing
    of the fake filing after it."""
    at = (NOW - _timedelta(seconds=180)).isoformat(timespec="seconds")
    rec = {"at": at, "kind": "dump", "text": "x", "task": "t-1",
           "title": "Arreglar\n✓ fake · Coche · just now", "board": "b",
           "project": "p-x"}
    rows = seam("recent_rows")([rec], {"p-x": ("Coche", "sky")}, NOW)
    assert [r["title"] for r in rows] == ["Arreglar"], rows


def test_TC_5827c_the_drawn_project_name_is_cut_and_looked_up_whole():
    """R-E5-7 (E5-D4-2): the cut applies to the project name actually drawn, and
    the lookup uses the stored text whole. A readable board's project name holding
    a newline draws only its first line (no second, fake filing line), and an
    append naming a 54-character project keeps that project's colour."""
    at = (NOW - _timedelta(seconds=180)).isoformat(timespec="seconds")
    base = {"at": at, "kind": "dump", "text": "x", "task": "t-1", "board": "b"}
    fake = "Huerta\n✓ Regar los tomates · Huerta · 1 h"
    rows = seam("recent_rows")([dict(base, title="Arreglar", project="p-x")],
                               {"p-x": (fake, "green")}, NOW)
    assert [(r["project"], r["colour"]) for r in rows] == [("Huerta", "green")], rows
    long = "N" * 54
    rows = seam("recent_rows")([dict(base, kind="append", title="Arreglar", project=long)],
                               {"p-y": (long, "sky")}, NOW)
    assert [(r["project"], r["colour"]) for r in rows] == [("N" * 48, "sky")], rows


async def test_TC_5827_each_row_reads_tick_title_project_age(home):
    """LLR-5532.2: each row is `✓ ` (bold, `done`) + the title (`ink`) + ` · `
    (`dim`) + the project + ` · ` + the age (`mut`); a 97-cell row is cut to 48
    with `…` (`recent.long_row`, `recent.long_row_len`); a 2 MB title holding
    newlines gives one row of `recent.hostile.row_title_len` cells with no
    newline; 8/8."""
    board_path = home / "boards" / "casa" / "board.json"
    async with capture(home, pad="una nota", records=records_from_examples(board_path)) as (app, _p, _):
        row = ROWS[0]
        assert rail_rows(app)[0] == row
        assert_bold(app, "✓")
        assert_seg(app, row, "✓", T["done"])
        title = EX["recent"]["rows"][0]["title"]
        assert_seg(app, row, title, T["ink"])
        assert_seg(app, row, EX["recent"]["rows"][0]["age"], T["mut"])
        assert_seg(app, row, " · ", T["dim"])

    # a 97-cell row, cut to the rail's 48 with `…`
    long_title = EX["recent"]["long_title"]
    long_rec = [fx.entry(long_title, "t-6", long_title, board_path, "p-portal",
                         at=at_of(EX["ages"]["three_min_180s"]["offset_s"]))]
    assert cell_len(EX["recent"]["long_full"]) == EX["recent"]["long_full_len"]
    async with capture(home, pad="una nota", records=long_rec) as (app, _p, _):
        rows = rail_rows(app)
        assert rows == [EX["recent"]["long_row"]], rows
        assert cell_len(rows[0]) == EX["recent"]["long_row_len"]
        assert rows[0].endswith("…"), rows

    # a 2 MB title holding newlines: one row, its title cut to 48 with no newline
    hostile = EX["recent"]["hostile"]
    huge = "A" * hostile["title_len"] + "\nsegunda linea\notra"
    huge_rec = fx.entry(huge, "t-6", huge, board_path, "p-portal",
                        at=at_of(EX["ages"]["three_min_180s"]["offset_s"]))
    listed = seam("recent_rows")([huge_rec], {}, NOW)
    assert len(listed) == hostile["rows"], listed
    assert listed[0]["title"] == hostile["row_title"], listed[0]["title"][:60]
    assert cell_len(listed[0]["title"]) == hostile["row_title_len"]
    assert "\n" not in listed[0]["title"]
    async with capture(home, pad="una nota", records=[huge_rec]) as (app, _p, _):
        rows = rail_rows(app)
        assert len(rows) == hostile["rows"], rows
        assert "\n" not in "".join(rows)
        assert hostile["row_title"][:10] in rows[0], rows[0][:60]


async def test_TC_5828_an_unknown_project_shows_its_text(home):
    """LLR-5532.3 (R-E1-40): an id on no readable board shows the stored text in
    the violet `#a78bfa`; an append record's name on a readable board shows that
    project's name in its colour, and a standalone append shows `no project` in
    violet; 5/5."""
    board_path = home / "boards" / "casa" / "board.json"
    async with capture(home, pad="una nota", records=records_from_examples(board_path)) as (app, _p, _):
        rows = rail_rows(app)
        assert rows == ROWS, rows
        assert_seg(app, ROWS[4], EX["recent"]["rows"][4]["project"], T["violet"])
        assert_seg(app, ROWS[2], EX["recent"]["rows"][2]["project"], T["green"])

    unknown = EX["recent"]["unknown_text"]
    # the examples' `rows` are newest first (R-E1-45); the store appends, so it
    # holds them oldest first — the block reads the store in reverse
    two = [fx.entry(r["title"], "t-4", r["title"], board_path, r["project"],
                    at=at_of(offset_for(r["age"])))
           for r in reversed(unknown["rows"])]
    async with capture(home, pad="una nota", records=two) as (app, _p, _):
        rows = rail_rows(app)
        assert rows == unknown["rows_text"], rows
        assert_seg(app, rows[1], unknown["rows"][1]["project"], T["violet"])

    append = EX["recent"]["append"]
    appends = [
        append_record(board_path, append["rows"][1]["title"], append["rows"][1]["project"],
                      offset_for(append["rows"][1]["age"])),
        append_record(board_path, append["rows"][0]["title"], append["rows"][0]["project"],
                      offset_for(append["rows"][0]["age"])),
    ]
    async with capture(home, pad="una nota", records=appends) as (app, _p, _):
        rows = rail_rows(app)
        assert rows == append["rows_text"], rows
        assert_seg(app, rows[1], "Huerta", T["green"])
        assert_seg(app, rows[0], append["standalone"]["project"], T["violet"])


async def test_TC_5829_a_bad_stamp_is_left_out(home):
    """LLR-5532.4: a record whose `at` is not a local stamp (`yesterday`) is left
    out — the five example rows and no row for it; 2/2."""
    board_path = home / "boards" / "casa" / "board.json"
    bad = "Un archivo raro"
    records = records_from_examples(board_path) + [
        fx.entry(bad, "t-2", bad, board_path, "p-portal", at="yesterday")]
    async with capture(home, pad="una nota", records=records) as (app, _p, _):
        assert rail_rows(app) == ROWS, rail_rows(app)
        assert bad not in fx.rail_text(app), fx.rail_text(app)


async def test_TC_5830_a_stamp_past_seven_days_is_left_out(home):
    """LLR-5532.5: the 8-day filing (`recent.dropped`) is absent, while a filing
    exactly 604 800 s old at the examples' `now` is kept and reads
    `ages.seven_days_604800s`'s label; 2/2."""
    board_path = home / "boards" / "casa" / "board.json"
    stale = EX["recent"]["records"][0]
    async with capture(home, pad="una nota",
                       records=[fx.entry(stale["title"], stale["task"], stale["title"],
                                         board_path, stale["project"],
                                         at=at_of(stale["offset_s"]))]) as (app, _p, _):
        lines, i = rail_block(app)
        assert i < 0, lines
        assert stale["title"] not in fx.rail_text(app)

    week = EX["ages"]["seven_days_604800s"]
    async with capture(home, pad="una nota",
                       records=[fx.entry(stale["title"], stale["task"], stale["title"],
                                         board_path, stale["project"],
                                         at=at_of(week["offset_s"]))]) as (app, _p, _):
        rows = rail_rows(app)
        assert len(rows) == 1, rows
        assert rows[0].endswith(" · " + week["label"]), rows
        assert rows[0].startswith("✓ " + stale["title"]), rows


async def test_TC_5831_the_projects_name_in_its_colour(home):
    """LLR-5532.6: `Portal cliente` `#60a5fa`, `Huerta` `#4ade80`, `Coche`
    `#e879f9`; 3/3."""
    async with capture(home, pad="una nota",
                       records=records_from_examples(home / "boards" / "casa" / "board.json")) as (app, _p, _):
        rows = rail_rows(app)
        assert rows == ROWS, rows
        assert_seg(app, ROWS[0], "Portal cliente", T["blue"])
        assert_seg(app, ROWS[2], "Huerta", T["green"])
        assert_seg(app, ROWS[1], "Coche", T["fuchsia"])


# --------------------------------------------------------------------------- #
# HLR-5533 — the ages (TC-5832..TC-5836, layer 0 over `age_label`)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("key", ["now_30s"])
def test_TC_5832_under_a_minute_is_just_now(key):
    """LLR-5533.1: 30 s → `just now`; 1/1."""
    case = EX["ages"][key]
    assert seam("age_label")(case["at"], NOW) == case["label"]


@pytest.mark.parametrize("key", ["one_min_60s", "ninety_s_90s", "two_min_150s",
                                 "three_min_180s", "fiftynine_min_3540s"])
def test_TC_5833_minutes_round_to_the_nearest(key):
    """LLR-5533.2: 60 s → `1 min`, 90 s → `2 min`, 150 s → `2 min`, 180 s →
    `3 min`, 3 540 s → `59 min` (half to even); 5/5."""
    case = EX["ages"][key]
    assert seam("age_label")(case["at"], NOW) == case["label"]


@pytest.mark.parametrize("key", ["fiftynine_half_3570s", "one_hour_3600s",
                                 "ninety_min_5400s", "twentythree_h_82800s"])
def test_TC_5834_hours_round_to_the_nearest(key):
    """LLR-5533.3: 3 570 s → `1 h`, 3 600 s → `1 h`, 5 400 s → `2 h`, 82 800 s →
    `23 h`; 4/4."""
    case = EX["ages"][key]
    assert seam("age_label")(case["at"], NOW) == case["label"]


@pytest.mark.parametrize("key", ["one_day_86400s", "thirty_six_h_129600s",
                                 "two_days_172800s", "seven_days_604800s"])
def test_TC_5835_days_one_and_many(key):
    """LLR-5533.4: 86 400 s → `1 day`, 129 600 s → `2 days`, 172 800 s →
    `2 days`, 604 800 s → `7 days`; 4/4."""
    case = EX["ages"][key]
    assert seam("age_label")(case["at"], NOW) == case["label"]


@pytest.mark.parametrize("key", ["future_30s"])
def test_TC_5836_a_future_stamp_is_just_now(key):
    """LLR-5533.5: a stamp 30 s after now → `just now`; 1/1."""
    case = EX["ages"][key]
    assert seam("age_label")(case["at"], NOW) == case["label"]


# --------------------------------------------------------------------------- #
# HLR-5534 — the hidden block (TC-5837, TC-5838)
# --------------------------------------------------------------------------- #
async def test_TC_5837_no_store_no_block(home):
    """LLR-5534.1: an empty store with three notes → neither `recent` nor the
    forty-`─` rule, and the notes are unchanged; 2/2."""
    async with capture(home, pad="primera\n____\nsegunda\n____\ntercera") as (app, _p, _):
        lines, i = rail_block(app)
        assert i < 0, lines
        assert not any(x.strip() == HEADING for x in lines), lines
        titles = [x for x in fx.rail_lines(app) if re.match(r"^[ ▌]\d+ ", x)]
        assert len(titles) == 3, titles


@pytest.mark.parametrize("kept", [False, True])
async def test_TC_5838_every_stamp_too_old_no_block(home, kept):
    """LLR-5534.2: one filing 8 days old → no `recent`; the same filing at the
    604 800 s edge → the block; 2/2."""
    board_path = home / "boards" / "casa" / "board.json"
    rec = EX["recent"]["records"][0]
    offset = EX["ages"]["seven_days_604800s"]["offset_s"] if kept else rec["offset_s"]
    async with capture(home, pad="una nota",
                       records=[fx.entry(rec["title"], rec["task"], rec["title"], board_path,
                                         rec["project"], at=at_of(offset))]) as (app, _p, _):
        lines, i = rail_block(app)
        if kept:
            assert i >= 0 and lines[i + 1] == HEADING, lines
            assert len(rail_rows(app)) == 1, rail_rows(app)
        else:
            assert i < 0, lines
            assert not any(x.strip() == HEADING for x in lines), lines


# --------------------------------------------------------------------------- #
# HLR-5535 — alt+r and the Added list (TC-5839..TC-5842)
# --------------------------------------------------------------------------- #
def list_rows(app) -> list[str]:
    """The Added list's left column, one string per body row."""
    body = fx.plain(fx.by_id(app, "al-body", screen=app.screen))
    return [line.split("│")[0] for line in body.split("\n")]


async def test_TC_5839_alt_r_opens_the_list_on_the_filings_task(home):
    """LLR-5535.1: the newest kept filing names `Old one` while `Newer` is the
    list's first row → the Added list is the top screen and `▶` is on `Old one`'s
    row, not on `Newer`'s; 2/2."""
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
        assert first is not None and not first.startswith("▶"), rows[:12]
        target = next((x for x in rows if old[1] in x), None)
        assert target is not None and target.startswith("▶"), rows[:12]
        assert not first.startswith("▶")


@pytest.mark.parametrize("size", [(196, 62)])
async def test_TC_5840_the_key_row_names_alt_r(home, size):
    """LLR-5535.2: the pad's key row holds `alt+d dump   alt+o other   alt+r
    recent   alt+n new project`; 1/1."""
    async with capture(home, pad="una nota", size=size) as (app, _p, _):
        row = fx.keys_row(app)
        assert "alt+d dump   alt+o other   alt+r recent   alt+n new project" in row, row
        keys = dict(app_module.CAPTURE_KEYS)
        assert keys.get("alt+r") == "recent", app_module.CAPTURE_KEYS


async def test_TC_5841_no_filing_opens_the_list_at_its_first_row(home):
    """LLR-5535.3 (R-E1-41): an empty store and two added tasks → the Added list
    is the top screen, its cursor on its first row, and no toast; 1/1."""
    async with capture(home, pad="una nota") as (app, pilot, _p):
        before = len(fx.notes_of(app))
        await fx.post_key(pilot, "alt+r", "r")
        await pilot.pause(0.3)
        assert type(app.screen).__name__ == "AddedList", fx.screen_names(app)
        rows = list_rows(app)
        marked = [x for x in rows if x.strip().startswith("▶")]
        assert marked, rows[:12]
        assert rows.index(marked[0]) == next(i for i, x in enumerate(rows) if "■" in x), rows[:12]
        assert len(fx.notes_of(app)) == before, fx.messages(app)


@pytest.mark.parametrize("mode", ["archive", "delete"])
async def test_TC_5842_a_task_gone_from_the_list_opens_at_its_first_row(home, mode):
    """LLR-5535.4 (R-E1-41): the filing's task archived (the list hides it), and
    deleted (no board holds it) → the cursor is on the first row either time, no
    toast; 2/2."""
    board_path = home / "boards" / "casa" / "board.json"
    old = next(t for t in TASKS if t[0] == "t-old")
    rec = fx.entry(old[1], old[0], old[1], board_path, "p-huerta",
                   at=at_of(EX["ages"]["three_min_180s"]["offset_s"]))
    async with capture(home, pad="una nota", records=[rec]) as (app, pilot, p):
        data = json.loads(p["registry"].parent.joinpath("boards/casa/board.json")
                          .read_text(encoding="utf-8"))
        assert p
        raw = json.loads(board_path.read_text(encoding="utf-8"))
        if mode == "archive":
            for task in raw["tasks"]:
                if task["id"] == old[0]:
                    task["archived"] = True
        else:
            raw["tasks"] = [t for t in raw["tasks"] if t["id"] != old[0]]
        board_path.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
        assert data
        # `board_lanes` hands the list the *open* board from memory, so the same
        # change has to land there too — else `alt+r` still finds the task
        if mode == "archive":
            next(t for t in app.board.tasks if t.id == old[0]).archived = True
        else:
            app.board.tasks = [t for t in app.board.tasks if t.id != old[0]]
        app.refresh_view()
        await pilot.pause(0.1)
        await fx.post_key(pilot, "alt+r", "r")
        await pilot.pause(0.3)
        assert type(app.screen).__name__ == "AddedList", fx.screen_names(app)
        rows = list_rows(app)
        marked = [x for x in rows if x.strip().startswith("▶")]
        assert marked, rows[:12]
        assert rows.index(marked[0]) == next(i for i, x in enumerate(rows) if "■" in x), rows[:12]
        assert old[1] not in "\n".join(x for x in rows if x.strip().startswith("▶"))


# --------------------------------------------------------------------------- #
# HLR-5536 — the pad's highlights (TC-5843..TC-5850)
# --------------------------------------------------------------------------- #
async def test_TC_5843_the_first_line_is_bold_and_takes_its_tone(home):
    """LLR-5536.1 (R-E3-2, R-E1-47): each note's first row (rows 0, 3, 6, 9) is
    bold and `#e6edf7`, the body rows 1 and 4 neither; `::b:: Arreglar el login`
    is bold with no bright cell; `Arreglar el botón`'s span ends at its 18th byte
    and every cell is bold; 6/6."""
    lines = EX["pad"]["lines"]
    async with capture(home, pad="\n".join(lines)) as (app, _p, _):
        pad = fx.pad_of(app)
        for row in EX["pad"]["titles"]:
            cells = pad_line(pad, row, lines[row])
            assert {c[2] for c in cells} == {True}, (row, cells)
            assert {c[1] for c in cells} == {T["bright"]}, (row, {c[1] for c in cells})
        for row in (1, 4):
            cells = pad_line(pad, row, lines[row])
            assert not any(c[2] for c in cells), (row, cells)
            assert T["bright"] not in {c[1] for c in cells}, (row, cells)
    assert norm_map(seam("pad_highlights")(lines)) == ex_map(EX["pad"]["spans"])

    pen = EX["pad"]["title_pen"]
    async with capture(home, pad="\n".join(pen["lines"])) as (app, _p, _):
        pad = fx.pad_of(app)
        cells = pad_line(pad, pen["row"], pen["lines"][pen["row"]])
        assert {c[2] for c in cells} == {True}, cells
        assert T["bright"] not in {c[1] for c in cells}, {c[1] for c in cells}
        assert {cells[i][1] for i in range(*pen["inner"])} == {pen["hex"]}, cells

    non = EX["pad"]["nonascii"]
    title = non["lines"][0]
    async with capture(home, pad="\n".join(non["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), 0, title)
        assert {c[2] for c in cells} == {True}, cells
    spans = norm_map(seam("pad_highlights")(non["lines"]))
    assert spans[0] == sorted(tuple(x) for x in non["spans"]["0"]), spans[0]
    assert spans[0][-1][1] == len(title.encode("utf-8")), spans[0]


async def test_TC_5844_the_wait_line_is_soon(home):
    """LLR-5536.2 (R-E3-9): the pad example's row 7 is `#fbbf24` on every cell and
    its URL cells are underlined; row 4 (`sin fecha`) is not soon; `wait @maría`
    is soon across its 12-byte span; `wait:` spans `[0, 5)` while a bare `wait`
    has none; 4/4."""
    lines = EX["pad"]["lines"]
    row = EX["pad"]["waits"][0]
    async with capture(home, pad="\n".join(lines)) as (app, _p, _):
        pad = fx.pad_of(app)
        cells = pad_line(pad, row, lines[row])
        assert {c[1] for c in cells} == {T["soon"]}, {c[1] for c in cells}
        start, end = EX["pad"]["urls"][str(row)][0]
        assert all(c[3] for c in cells[start:end]), cells[start:end]
        assert not any(c[3] for c in cells[:start] + cells[end:]), cells
        body = pad_line(pad, 4, lines[4])
        assert T["soon"] not in {c[1] for c in body}, body

    non = EX["pad"]["nonascii"]
    wait_row = non["waits"][0]
    async with capture(home, pad="\n".join(non["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), wait_row, non["lines"][wait_row])
        assert {c[1] for c in cells} == {T["soon"]}, cells
    spans = norm_map(seam("pad_highlights")(non["lines"]))
    assert spans[wait_row] == sorted(tuple(x) for x in non["spans"][str(wait_row)]), spans

    wait_pad = EX["pad"]["wait_pad"]
    got = norm_map(seam("pad_highlights")(wait_pad["lines"]))
    assert got[4] == sorted(tuple(x) for x in wait_pad["spans"]["4"]), got.get(4)
    bare = next(i for i, x in enumerate(wait_pad["lines"]) if x == "wait")
    assert wait_pad["lines"][bare] == "wait"
    assert bare not in got, got.get(bare)
    assert EX["pad"]["wait_cases"]["bare"] is None


async def test_TC_5845_a_url_is_underlined(home):
    """LLR-5536.3 (I-D1-1): row 1's URL cells 4–35 are underlined and the row's
    other cells are not; the same URL twice gives two spans; `foohttps://…` none;
    `https://x.example/a(b)` one; the non-ASCII line's span is `[14, 33)`; 5/5."""
    lines = EX["pad"]["lines"]
    async with capture(home, pad="\n".join(lines)) as (app, _p, _):
        pad = fx.pad_of(app)
        cells = pad_line(pad, 1, lines[1])
        start, end = EX["pad"]["urls"]["1"][0]
        assert all(c[3] for c in cells[start:end]), cells[start:end]
        assert not any(c[3] for c in cells[:start] + cells[end:]), cells

    for key in ("twice", "inside", "paren"):
        case = EX["pad"]["url_cases"][key]
        got = norm_map(seam("pad_highlights")(["nota", case["line"]]))
        want = sorted((int(a), int(b), "pad.url") for a, b in case["spans"])
        assert got.get(1, []) == want, (key, got.get(1))

    non = EX["pad"]["nonascii"]
    got = norm_map(seam("pad_highlights")(non["lines"]))
    assert got[1] == sorted(tuple(x) for x in non["spans"]["1"]), got.get(1)


async def test_TC_5846_the_divider_is_the_dim_rule(home):
    """LLR-5536.4 (LLR-4402.18): the divider row is `─` in `#5b6675` and holds no
    highlight-map entry; the non-ASCII pad keeps its title span on row 0 while its
    divider row 5 has none; 3/3."""
    lines = EX["pad"]["lines"]
    dividers = [i for i, x in enumerate(lines) if x == "____"]
    assert dividers, lines
    got = norm_map(seam("pad_highlights")(lines))
    for row in dividers:
        assert row not in got, (row, got.get(row))
    assert 0 in got, got
    async with capture(home, pad="\n".join(lines)) as (app, _p, _):
        pad = fx.pad_of(app)
        row = dividers[0]
        assert not pad._highlights.get(row), pad._highlights.get(row)
        cells = pad_cells(pad, row)
        glyphs = [c for c in cells if c[0] and c[0] != " "]
        assert glyphs and {c[0] for c in glyphs} == {"─"}, {c[0] for c in glyphs}
        assert {c[1] for c in glyphs} == {T["dim"]}, {c[1] for c in glyphs}

    non = EX["pad"]["nonascii"]
    spans = norm_map(seam("pad_highlights")(non["lines"]))
    assert spans[0] == sorted(tuple(x) for x in non["spans"]["0"])
    for row in (i for i, x in enumerate(non["lines"]) if x == "____"):
        assert row not in spans, (row, spans.get(row))


async def test_TC_5847_the_first_line_wins(home):
    """LLR-5536.5: `wait @maria` as a note's first line is a title only (no cell
    soon); a URL-only first line is a title only (no cell underlined); the
    non-ASCII first line holding a URL takes one title span and no URL span;
    3/3."""
    lines = EX["pad"]["lines"]
    wait_row = EX["pad"]["titles"][1]
    url_row = EX["pad"]["titles"][3]
    assert lines[wait_row].startswith("wait ")
    async with capture(home, pad="\n".join(lines)) as (app, _p, _):
        pad = fx.pad_of(app)
        wait_cells = pad_line(pad, wait_row, lines[wait_row])
        assert T["soon"] not in {c[1] for c in wait_cells}, wait_cells
        assert {c[2] for c in wait_cells} == {True}, wait_cells
        url_cells = pad_line(pad, url_row, lines[url_row])
        assert not any(c[3] for c in url_cells), url_cells
        assert {c[2] for c in url_cells} == {True}, url_cells
    got = norm_map(seam("pad_highlights")(lines))
    assert got[wait_row] == sorted(tuple(x) for x in EX["pad"]["spans"][str(wait_row)])
    assert got[url_row] == sorted(tuple(x) for x in EX["pad"]["spans"][str(url_row)])

    non = EX["pad"]["nonascii"]
    spans = norm_map(seam("pad_highlights")(non["lines"]))
    first = non["titles"][3]
    assert spans[first] == sorted(tuple(x) for x in non["spans"][str(first)])
    assert [x for x in spans[first] if x[2] == "pad.url"] == [], spans[first]


async def test_TC_5848_the_pen_colours_are_kept(home):
    """LLR-5536.6 (R-E3-9, R-E1-47): a body line's pen keeps its hue with dim
    markers; a pen on a first line keeps its hue and the line is bold with no
    bright cell; a URL beside a pen is underlined and keeps the pen; the wait
    tone colours only the cells no pen colours; the non-ASCII pen spans are
    bytes; 6/6."""
    pen_line = EX["pad"]["pen_line"]
    async with capture(home, pad="arreglar el login\n" + pen_line["line"]) as (app, _p, _):
        pad = fx.pad_of(app)
        cells = pad_line(pad, 1, pen_line["line"])
        at = pen_line["line"].index(pen_line["coloured"])
        assert {cells[i][1] for i in range(at, at + len(pen_line["coloured"]))} == \
            {pen_line["hex"]}, cells

    title_pen = EX["pad"]["title_pen"]
    async with capture(home, pad="\n".join(title_pen["lines"])) as (app, _p, _):
        pad = fx.pad_of(app)
        cells = pad_line(pad, title_pen["row"], title_pen["lines"][title_pen["row"]])
        assert {c[2] for c in cells} == {True}, cells
        assert T["bright"] not in {c[1] for c in cells}, {c[1] for c in cells}
        assert {cells[i][1] for i in range(*title_pen["inner"])} == {title_pen["hex"]}, cells
        assert {cells[i][1] for i in range(*title_pen["mark"])} == {title_pen["mark_hex"]}, cells

    pen_url = EX["pad"]["pen_url"]
    async with capture(home, pad="\n".join(pen_url["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), pen_url["row"], pen_url["lines"][pen_url["row"]])
        start, end = pen_url["url"]
        assert all(c[3] for c in cells[start:end]), cells[start:end]
        assert {c[1] for c in cells[start:end]} == {title_pen["hex"]}, cells[start:end]

    pen_wait = EX["pad"]["pen_wait"]
    async with capture(home, pad="\n".join(pen_wait["lines"])) as (app, _p, _):
        cells = pad_line(fx.pad_of(app), pen_wait["row"], pen_wait["lines"][pen_wait["row"]])
        for a, b in ((0, 12), (26, 35)):
            assert {cells[i][1] for i in range(a, b)} == {T["soon"]}, (a, b, cells[a:b])
        assert {cells[i][1] for i in range(18, 23)} == {title_pen["hex"]}, cells[18:23]

    for key, pad_lines in (("title_pen", EX["pad"]["title_pen"]["lines"]),
                           ("pen_url", EX["pad"]["pen_url"]["lines"]),
                           ("pen_wait", EX["pad"]["pen_wait"]["lines"]),
                           ("nonascii", EX["pad"]["nonascii"]["lines"])):
        case = EX["pad"][key]
        pen = ink_highlights(pad_lines)
        pad_spans = seam("pad_highlights")(pad_lines, pen)
        # LLR-5536.6 (R-E3-9): the map the pad paints is the pad's spans first,
        # the pen's after, per row — `PadArea._build_highlight_map` merges them
        got = norm_map({row: list(pad_spans.get(row, [])) + list(pen.get(row, []))
                        for row in set(pad_spans) | set(pen)})
        if isinstance(case["spans"], list):
            want = {case["row"]: sorted(tuple(x) for x in case["spans"])}
            assert {k: v for k, v in got.items() if k == case["row"]} == want, (key, got)
        else:
            assert got == ex_map(case["spans"]), (key, got)


async def test_TC_5849_a_long_line_has_no_pad_span(home):
    """LLR-5536.7 (E3-incD4-12): a 2 001-character body line carries no span while
    its title row does; a 1 000-note pad spans only the title rows under the
    120-row cap; a text change on that pad repaints in under 250 ms; 3/3."""
    long_case = EX["pad"]["long_nonascii"]
    lines = long_case["lines"]
    assert len(lines[1]) == long_case["chars"], len(lines[1])
    assert len(lines[1].encode("utf-8")) == long_case["bytes"], len(lines[1].encode("utf-8"))
    got = norm_map(seam("pad_highlights")(lines))
    assert got.get(0) == sorted(tuple(x) for x in long_case["spans"]["0"]), got.get(0)
    assert 1 not in got, got.get(1)

    cap = EX["pad"]["cap_rows"]
    notes = cap["notes"]
    rows: list[str] = []
    for i in range(notes - 1):
        rows += [f"nota {i}", "____"]
    rows += [f"nota {notes - 1}", ""]
    assert len(rows) == cap["lines"], len(rows)
    spans = norm_map(seam("pad_highlights")(rows))
    titled = [r for r, items in spans.items() if any(n == "pad.title" for *_x, n in items)]
    assert len(titled) == cap["spanned"], len(titled)
    assert max(titled) < cap["cap"], max(titled)
    assert cap["first_unspanned"] not in spans, spans.get(cap["first_unspanned"])
    assert rows[cap["first_unspanned"]].startswith("nota "), rows[cap["first_unspanned"]]

    async with capture(home, pad="\n".join(rows), size=(99, 30)) as (app, _p, _):
        pad = fx.pad_of(app)
        times = []
        for _ in range(3):
            t0 = time.perf_counter()
            pad.insert("x")
            await _p.pause()
            times.append(time.perf_counter() - t0)
        times.sort()
        assert times[1] < 0.250, times


async def test_TC_5850_an_unencodable_pad_keeps_working(home):
    """LLR-5536.8: a pad holding `\\ud800 x` opens, raises nothing and a typed `y`
    still reaches it; `pad_highlights` gives it no span at all; 2/2."""
    assert norm_map(seam("pad_highlights")(["\ud800 x"])) == {}
    async with capture(home, pad="") as (app, pilot, _p):
        pad = await fx.set_pad(pilot, app, "\ud800 x")
        await pilot.pause()
        assert fx.on_capture(app)
        assert not any(pad._highlights.values()), pad._highlights
        await pilot.press("y")
        await pilot.pause()
        assert "y" in pad.text, repr(pad.text)


async def test_TC_5850b_an_unencodable_pad_with_a_pen_keeps_working(home):
    """LLR-5536.8, made able to fail (NC-5536.8 survived TC-5850): with a pen
    colour on the pad, `ink_highlights` gives spans, so the unencodable-text
    guard `InkArea._build_highlight_map` keeps is what stops Textual's strict
    paint from raising. The pad opens, raises nothing, keeps no span, and a
    typed `y` still reaches it."""
    async with capture(home, pad="") as (app, pilot, _p):
        pad = await fx.set_pad(pilot, app, "!!red!! \ud800 x")
        await pilot.pause()
        assert fx.on_capture(app)
        assert app._exception is None, app._exception
        assert not any(pad._highlights.values()), pad._highlights
        await pilot.press("y")
        await pilot.pause()
        assert "y" in pad.text, repr(pad.text)


async def test_TC_5860_a_hostile_project_id_never_breaks_the_capture_view(home):
    """R-E5-6 (E5-D4-1): a readable board whose project `id` is a JSON object (the
    loader keeps it) once made incD4's project map raise `unhashable type` on
    mount, and the app exited. The capture view now opens, raises nothing, and the
    recent block still draws its rows."""
    import json as _json
    async with capture(home, pad="huerta", records=records_from_examples(
            home / "boards" / "casa" / "board.json")) as (app, pilot, p):
        pass                                        # the healthy board: built and saved
    path = home / "boards" / "casa" / "board.json"
    raw = _json.loads(path.read_text(encoding="utf-8"))
    raw["projects"].append({"name": "Hostile", "id": {"x": 1}, "color": "sky"})
    path.write_text(_json.dumps(raw), encoding="utf-8")
    app = fx.open_f_app()
    async with app.run_test(size=fx.W118) as pilot:
        await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        await pilot.pause()
        assert app._exception is None, app._exception
        assert fx.on_capture(app)
        assert "recent" in fx.rail_text(app), fx.rail_text(app)


# --------------------------------------------------------------------------- #
# HLR-5537 — the rail's colours (TC-5851..TC-5854)
# --------------------------------------------------------------------------- #
async def test_TC_5851_the_destination_is_in_its_project_colour(home):
    """LLR-5537.1 (E3-incD4-4): a project destination's `Huerta` is `#4ade80`; a
    task destination's title and its project's name are `#60a5fa`; 3/3."""
    pad = "\n____\n".join(["huerta", "arreglar el login"])
    async with capture(home, pad=pad) as (app, _p, _):
        lines = fx.rail_lines(app)
        project_row = next(x.strip() for x in lines if "→ Huerta" in x)
        task_row = next(x.strip() for x in lines if "→ add to: Arreglar el login" in x)
        assert_seg(app, project_row, "Huerta", T["green"])
        assert_seg(app, task_row, "Arreglar el login", T["blue"])
        assert_seg(app, task_row, "Portal cliente", T["blue"])


async def test_TC_5852_the_why_words_are_dim(home):
    """LLR-5537.2: the `why` words are `#5b6675` (the shipped rail draws them
    `#8b98a5`); 2/2."""
    async with capture(home, pad="arreglar el login") as (app, _p, _):
        line = next((x for x in fx.rail_lines(app) if "why " in x), None)
        assert line is not None, fx.rail_lines(app)
        row = line[line.index("why "):]
        assert row.startswith("why "), row
        assert_tone(app, row, T["dim"])
        assert_seg(app, row, "why", T["dim"])
        cells = cells_for(app, row)
        words = [fg for c, fg in cells if c]
        assert T["mut"] not in words, words


async def test_TC_5853_a_loose_note_reads_loose_stays_here(home):
    """LLR-5537.3: a note no project shares a word with reads `· loose — stays
    here` in `#5b6675`, with no `→` line and no `why` line; 2/2."""
    async with capture(home, pad=LOOSE_NOTES[0]) as (app, _p, _):
        block = blocks(app)[0]
        line = next((x for x in block if LOOSE in x), None)
        assert line is not None, block
        assert_tone(app, LOOSE, T["dim"])
        assert not [x for x in block if "→" in x], block
        assert not [x for x in block if "why " in x], block
        assert "no project shares a word" not in "\n".join(block), block


async def test_TC_5854_a_waiting_note_shows_no_loose_line(home):
    """LLR-5537.4 (R-E1-37, E3-incD4-18): a waiting note draws its `⧗` line in
    `soon`, then `then → + new project` in `#5b6675`, with no loose line and no
    `why` line; 3/3."""
    note = WAIT_NOTE
    who = fx.need("inbox", "wait_of")(note)[1]
    label = fx.need("inbox", "wait_since_label")(TODAY, TODAY)
    wait_text = f"⧗ waiting on {who} · {label}"
    then_text = "then → " + app_module.hit_text(None).plain
    async with capture(home, pad=note) as (app, _p, _):
        block = blocks(app)[0]
        assert any(wait_text in x for x in block), block
        assert_tone(app, wait_text, T["soon"])
        assert any("then →" in x for x in block), block
        assert_tone(app, then_text, T["dim"])
        assert LOOSE not in "\n".join(block), block
        assert not [x for x in block if "why " in x], block


# --------------------------------------------------------------------------- #
# HLR-5538 — the header (TC-5855..TC-5859)
# --------------------------------------------------------------------------- #
async def test_TC_5855_the_header_reads_the_four_counts(home):
    """LLR-5538.1: `header.eleven` through the eleven-note pad, `header.one` and
    `header.empty` as text, and `header.started` for the pad `a\\n____\\n` (the
    started note counts, R-E3-10); 4/4."""
    head = seam("capture_head")
    for key in ("eleven", "one", "empty", "started"):
        counts = counts_of(EX["header"][key])
        assert head(*counts, 0, 200).plain == EX["header"][key], key

    async with capture(home, pad="") as (app, _p, _):
        assert fx.head(app) == EX["header"]["empty"]
    async with capture(home, pad="\n".join([LOOSE_NOTES[1], "____", ""])) as (app, _p, _):
        assert fx.head(app) == EX["header"]["started"]
    async with capture(home, pad=eleven_note_pad()) as (app, _p, _):
        assert fx.head(app) == EX["header"]["eleven"], fx.head(app)


async def test_TC_5856_each_count_in_its_tone(home):
    """LLR-5538.2: `<N> notes` `#8b98a5`, `<A> to file` `#2dd4bf`, `<W> waiting`
    `#fbbf24`, `<L> loose` `#5b6675`; 4/4."""
    counts = counts_of(EX["header"]["eleven"])
    head = seam("capture_head")(*counts, 0, 200)
    styles = text_styles(head)
    for phrase, tone in ((f"{counts[0]} notes", T["mut"]), (f"{counts[1]} to file", T["accent"]),
                         (f"{counts[2]} waiting", T["soon"]), (f"{counts[3]} loose", T["dim"])):
        at = head.plain.index(phrase)
        got = {styles[i][0] for i in range(at, at + len(phrase))}
        assert got == {tone}, (phrase, got)
    async with capture(home, pad=four_note_pad()) as (app, _p, _):
        head_row = fx.head(app)
        for pattern, tone in ((r"(\d+) notes", T["mut"]), (r"(\d+) to file", T["accent"]),
                              (r"(\d+) waiting", T["soon"]), (r"(\d+) loose", T["dim"])):
            m = re.search(pattern, head_row)
            assert m, head_row
            assert_seg(app, head_row, m.group(0), tone)


async def test_TC_5857_the_counts_follow_the_pad(home):
    """LLR-5538.3: four notes (two to file, one waiting, one loose) →
    `header.four`; `alt+l` and a fifth loose note typed → `header.recount`;
    2/2."""
    async with capture(home, pad=four_note_pad()) as (app, pilot, _):
        assert fx.head(app) == EX["header"]["four"], fx.head(app)
        await fx.press(pilot, "alt+l")
        await fx.type_text(pilot, LOOSE_NOTES[2])
        await pilot.pause(0.3)
        assert fx.head(app) == EX["header"]["recount"], fx.head(app)


@pytest.mark.parametrize("posts", [1, 2])
async def test_TC_5858_the_unread_board_suffix(home, posts):
    """LLR-5538.4 (R-E1-44): one board's file missing → `header.unread`, two →
    `header.unread_two`, after the four counts; 2/2."""
    key = "unread" if posts == 1 else "unread_two"
    counts = counts_of(EX["header"][key])
    assert seam("capture_head")(*counts, posts, 200).plain == EX["header"][key], key
    pad = "\n____\n".join(["huerta", LOOSE_NOTES[1]])
    missing = tuple(f"gone{i}" for i in range(posts))
    async with capture(home, pad=pad, missing=missing) as (app, _p, _):
        assert fx.head(app) == EX["header"][key], fx.head(app)


async def test_TC_5859_the_three_states_sum_to_the_notes(home):
    """LLR-5538.5 (R-E1-43, R-E3-10): the eleven-note pad's counts sum to its
    notes; a weak hit whose chosen destination is `+ new project` is loose; the
    started pad's counts sum too; 3/3."""
    head_counts = seam("head_counts")
    docs = corpus([("Casa", "sky", board(home / "boards" / "casa" / "board.json"),
                     "")], fx.f_marks())

    def chosen(note: str):
        got = options(suggest_all(note, docs))[0]
        assert got is not None, note
        return got

    notes = [app_module.RailNote(n, 0, None, chosen(n), [], 0, None) for n in TO_FILE_NOTES]
    notes.append(app_module.RailNote(WAIT_NOTE, 0, None, None, [],
                                     0, ("@maria", fx.need("inbox", "wait_since_label")(TODAY, TODAY))))
    notes += [app_module.RailNote(n, 0, None, None, [], 0, None) for n in LOOSE_NOTES]
    counts = head_counts(notes)
    assert counts == counts_of(EX["header"]["eleven"]), counts
    assert sum(counts[1:]) == counts[0], counts

    weak = app_module.RailNote(LOOSE_NOTES[0], 0, None, None,
                               suggest_all("huerta", docs), 0, None)
    assert head_counts([weak])[1:] == (0, 0, 1), head_counts([weak])

    started_text = "\n".join([LOOSE_NOTES[1], "____", ""])
    started = [app_module.RailNote(LOOSE_NOTES[1], 0, None, None, [], 0, None),
               app_module.RailNote("", 0, None, None, [], 0, None)]
    assert fx.need("inbox", "note_count")(started_text) == 2
    got = head_counts(started)
    assert got == counts_of(EX["header"]["started"]), got
    assert sum(got[1:]) == got[0], got

    async with capture(home, pad=four_note_pad()) as (app, _p, _):
        got = counts_of(fx.head(app))
        assert sum(got[1:]) == got[0], got
