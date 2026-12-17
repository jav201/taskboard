"""incD3 — waiting notes: the black-box acceptance tests AT-5521..AT-5527
(batch 2026-12-11-batch-02 · US-5503 · HLR-5521..5526).

Every AT runs the real `TaskboardApp` in pytest (`app.run_test`) over fixture F
written under `tmp_path`, and drives it with the keys a terminal delivers —
`alt+w` through `fx.post_key(pilot, "alt+w", "w")` (the pilot's own
`press("alt+…")` sends char None and cannot reach a non-priority path).  No
clipboard is read or written; the pad is typed or pasted through the widget.

Every expected date, day count, rail label and header is read from
`incD3/examples/examples.json`.  The `then →` rows are built from fixture F's own
options through `suggest_all` (the pad's mixed project+task list) and the shipped
`hit_text`, because the example file's `then_row` was computed with the
project-only `suggest`.

Today is the requirements' fixed Friday 2026-12-11, frozen through the `date`
seam in `models`/`views`/`app`/`inbox` and the `datetime` seam in
`app`/`inbox`.
"""
from __future__ import annotations

import importlib
import json
import re
from contextlib import asynccontextmanager
from datetime import date as _date
from datetime import datetime as _datetime
from pathlib import Path

import pytest
from rich.text import Text

import capture_fixture as fx
from capture_fixture import home  # noqa: F401
from taskboard import app as app_module
from taskboard import models, views
from taskboard.suggest import corpus, options

REPO = Path(__file__).resolve().parents[1]
EXAMPLES_PATH = (REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD3"
                 / "examples" / "examples.json")
EX = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = _date.fromisoformat(EX["today"])
TODAY_ISO = EX["today"]
WAIT_ALREADY = "This note already waits."
ARROW_RE = re.compile(r"^[ ▌]  → ")

COURSE_NOTE = (fx.N2_TITLE + "\nthe oracle script expects /mnt/c\nmodule volumes\n"
               "wait @maria")


@pytest.fixture(autouse=True)
def frozen(monkeypatch):
    class _Today(_date):
        @classmethod
        def today(cls):
            return TODAY

    class _Now(_datetime):
        @classmethod
        def now(cls, tz=None):
            return _datetime(2026, 12, 11, 12, 0, tzinfo=tz)

    for name in ("taskboard.models", "taskboard.views", "taskboard.app",
                 "taskboard.inbox"):
        mod = importlib.import_module(name)
        monkeypatch.setattr(mod, "date", _Today, raising=False)
    for name in ("taskboard.app", "taskboard.inbox"):
        mod = importlib.import_module(name)
        monkeypatch.setattr(mod, "datetime", _Now, raising=False)


# --------------------------------------------------------------------------- #
# fixtures, stores and pilot helpers
# --------------------------------------------------------------------------- #
def raw_store(pad: str, wait_seen=None, dumped=None) -> str:
    data = {"version": 1, "pad": pad, "dumped": list(dumped or [])}
    if wait_seen is not None:
        data["wait_seen"] = wait_seen
    return json.dumps(data, ensure_ascii=False)


@asynccontextmanager
async def capture(home, pad: str | None = None, size=fx.W118, cursor=None,
                  store_raw: str | None = None):
    p = fx.build_f(home)
    if store_raw is not None:
        (home / "inbox.json").write_text(store_raw, encoding="utf-8")
    elif pad is not None:
        fx.write_store(home, pad=pad)
    app = fx.open_f_app()
    async with app.run_test(size=size) as pilot:
        await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        if cursor is not None:
            await fx.cursor_to(pilot, app, *cursor)
        yield app, pilot, p


def field(app):
    return fx.by_id(app, "cap-new")


def field_open(app) -> bool:
    return field(app).has_class("on")


def blocks(lines: list[str]) -> list[list[str]]:
    """The rail's per-note blocks, split at the numbered title rows."""
    starts = [i for i, r in enumerate(lines) if re.match(r"^[ ▌]\d+ ", r)]
    return [lines[s:(starts[k + 1] if k + 1 < len(starts) else len(lines))]
            for k, s in enumerate(starts)]


def wait_key_of(note: str) -> str:
    return fx.need("inbox", "wait_key")(note)


def options_for(note: str, tmp_path) -> list:
    nt = fx.need("inbox", "note_task")(note)
    hits = fx.need(app_module, "suggest_all")(nt.title + "\n" + nt.notes,
                                              corpus(fx.f_lanes(Path(tmp_path) / "lanes"),
                                                     fx.f_marks()))
    return options(hits)


def expected_then(note: str, index: int, cursor: bool, tmp_path) -> str:
    hit = options_for(note, tmp_path)[index]
    row = Text(("▌" if cursor else " ") + "  then → " + app_module.hit_text(hit).plain,
               no_wrap=True)
    row.truncate(EX["rail_width"], overflow="ellipsis")
    return row.plain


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


async def file_current(pilot, app, project_name: str) -> None:
    """`alt+d` on the cursor's note; when the note's choice is `+ new project`
    (the shipped field opens), name the project and `enter`."""
    await fx.press(pilot, "alt+d")
    await pilot.pause(0.1)
    if field_open(app):
        await fx.type_text(pilot, project_name)
        await fx.press(pilot, "enter")
    await pilot.pause(0.3)


# --------------------------------------------------------------------------- #
# AT-5521 — the waiting note in the rail and the header (HLR-5523)
# --------------------------------------------------------------------------- #
async def test_AT_5521_the_waiting_note_in_the_rail_and_the_header(home, tmp_path):
    """AT-5521 (HLR-5523, LLR-5523.1–.4, .6, .7): fixture F's N1 + `\\nwait
    @maria` (first seen 2026-12-09) draws the `⧗` line in `soon` and the dim
    `then →` line, no `→ ` and no `why` line; the header reads `head.two_one`;
    `alt+o` leaves the pad byte-identical and moves the `then →` row."""
    note = EX["then_row"]["note"]
    pad = note + "\n____\n" + fx.N2
    raw = raw_store(pad, {wait_key_of(note): "2026-12-09"})
    async with capture(home, store_raw=raw, cursor=(4, 0)) as (app, pilot, _p):
        lines = fx.rail_lines(app)
        block = blocks(lines)[0]
        assert EX["wait_row"]["plain"] in block, block
        then = expected_then(note, 0, False, tmp_path)
        assert then in block, block
        assert not [r for r in block if ARROW_RE.match(r)], block
        assert not [r for r in block if "why " in r], block
        assert_tone(app, EX["wait_row"]["plain"], views.HEX["soon"], start_at="⧗")
        assert_tone(app, then, views.HEX["dim"])
        # LLR-5538.1 (R-E1-18, E3-incD4-7): the four-count head, one note waiting
        # and the other to file
        assert fx.head(app) == "CAPTURE  2 notes · 1 to file · 1 waiting · 0 loose"
        before = fx.pad_of(app).text
        await fx.cursor_to(pilot, app, 0, 0)
        await fx.press(pilot, "alt+o")
        assert fx.pad_of(app).text == before
        assert expected_then(note, 1, True, tmp_path) in fx.rail_lines(app)


# --------------------------------------------------------------------------- #
# AT-5522 — alt+w writes the wait line (HLR-5521, HLR-5522)
# --------------------------------------------------------------------------- #
async def test_AT_5522_alt_w_writes_the_wait_line(home):
    """AT-5522 (HLR-5521, HLR-5522, LLR-5521.1, LLR-5522.1/.2, LLR-5524.3):
    `alt+w` appends `wait `, puts the cursor after it, and the rail reads
    `wait_label[|today]`; a second `alt+w` changes nothing and says
    `This note already waits.`"""
    pad = "Pintar las paredes\nantes del viernes"
    async with capture(home, pad=pad, cursor=(1, 0)) as (app, pilot, _p):
        await fx.post_key(pilot, "alt+w", "w")
        await pilot.pause()
        assert fx.pad_of(app).text == pad + "\nwait "
        assert fx.pad_of(app).cursor_location == (2, 5)
        label = EX["wait_label"]["|" + TODAY_ISO]
        assert label in fx.rail_text(app)
        before = fx.pad_of(app).text
        await fx.post_key(pilot, "alt+w", "w")
        await pilot.pause()
        assert fx.pad_of(app).text == before
        assert len(fx.notified(app, WAIT_ALREADY)) == 1, fx.messages(app)


# --------------------------------------------------------------------------- #
# AT-5523 — the first date, and the drop when the note leaves (HLR-5524)
# --------------------------------------------------------------------------- #
async def test_AT_5523_the_first_date_and_the_drop(home):
    """AT-5523 (HLR-5524, LLR-5524.2/.4): a fresh store records today for the
    waiting note after the 1.0 s debounce (`store_example`); filing the note
    (`alt+d`, name the new project, `enter`) drops the entry."""
    note = EX["wait_keys"][0]["note"]
    key = EX["wait_keys"][0]["key"]
    async with capture(home, pad="") as (app, pilot, _p):
        await fx.set_pad(pilot, app, note)
        await pilot.pause(1.3)
        assert fx.read_store(home).get("wait_seen") == EX["store_example"]["wait_seen"]
        await file_current(pilot, app, "Confirmar")
        assert note not in fx.pad_of(app).text
        assert key not in fx.read_store(home).get("wait_seen", {})


# --------------------------------------------------------------------------- #
# AT-5524 — filing creates the task blocked (HLR-5525)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("index", [0, 1, 2])
async def test_AT_5524_filing_creates_the_task_blocked(home, index):
    """AT-5524 (HLR-5525, LLR-5525.1): each `examples.json` `filing` case,
    filed through `alt+d` (naming the new project when the field opens), leaves
    a board task with `blocked` true and the example title/notes."""
    case = EX["filing"][index]
    async with capture(home, pad=case["note"]) as (app, pilot, p):
        await file_current(pilot, app, "Proyecto " + str(index))
        rec = next(t for t in fx.tasks_of(p["A"]) if t["title"] == case["title"])
        assert rec["blocked"] is True, case["note"]
        assert rec["notes"] == case["notes"], case["note"]


# --------------------------------------------------------------------------- #
# AT-5525 — a hostile store reads leniently (HLR-5524)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("shape", ["wrong-type", "bad-date", "over-cap"])
async def test_AT_5525_a_hostile_store_reads_leniently(home, shape):
    """AT-5525 (LLR-5524.6/.7/.8): `wait_seen` as 7, as a bad date under the
    note's key, and as 1,001 entries → each opens the pad with no traceback and
    the rail reads `since Dec 11 (0 days)`."""
    note = EX["wait_keys"][0]["note"]
    key = EX["wait_keys"][0]["key"]
    cap = EX["wait_seen_max"]
    if shape == "wrong-type":
        wait_seen = 7
    elif shape == "bad-date":
        wait_seen = {key: "nope"}
    else:
        wait_seen = {key: "2026-12-09"}
        wait_seen.update({f"filler-{i}": "2026-12-09" for i in range(cap)})
        assert len(wait_seen) == cap + 1
    async with capture(home, store_raw=raw_store(note, wait_seen)) as (app, _pilot, _p):
        assert fx.on_capture(app)
        assert EX["wait_label"]["@maria|" + TODAY_ISO] in fx.rail_text(app)
        # LLR-5538.1 (R-E1-18, E3-incD4-7): the four-count head
        assert fx.head(app) == "CAPTURE  1 note · 0 to file · 1 waiting · 0 loose"


# --------------------------------------------------------------------------- #
# AT-5526 — filing into an existing task blocks it (HLR-5525)
# --------------------------------------------------------------------------- #
async def test_AT_5526_filing_to_an_existing_task_blocks_it(home):
    """AT-5526 (HLR-5525, LLR-5525.2/.4): fixture F's N1 + `\\nwait @maria`
    chooses the open task `Question bank`; `alt+d` appends, the task reads
    `blocked` true, its notes end with the appended block, and no task is added;
    `alt+u` restores the flag and the notes."""
    note = EX["then_row"]["note"]
    nt = fx.need("inbox", "note_task")(note)
    separator = f"— {EX['mon_d'][TODAY_ISO]}, from capture —"
    block = separator + "\n" + nt.title + (("\n" + nt.notes) if nt.notes else "")
    async with capture(home, pad=note) as (app, pilot, p):
        before = next(t for t in fx.tasks_of(p["A"]) if t["id"] == EX["append"]["id"])
        count = len(fx.tasks_of(p["A"]))
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        filed = next(t for t in fx.tasks_of(p["A"]) if t["id"] == EX["append"]["id"])
        assert filed["blocked"] is True
        assert filed["notes"] == before["notes"] + "\n" + block
        assert len(fx.tasks_of(p["A"])) == count
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        undone = next(t for t in fx.tasks_of(p["A"]) if t["id"] == EX["append"]["id"])
        assert undone["blocked"] is False
        assert undone["notes"] == before["notes"]


# --------------------------------------------------------------------------- #
# AT-5527 — the undo of a waiting note's filing (HLR-5526)
# --------------------------------------------------------------------------- #
def _mutate(path: Path, task_id: str, mode: str) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    if mode == "delete":
        data["tasks"] = [t for t in data["tasks"] if t["id"] != task_id]
    else:
        for task in data["tasks"]:
            if task["id"] == task_id:
                task["archived"] = True
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


async def test_AT_5527_the_undo_of_a_waiting_filing(home, tmp_path):
    """AT-5527 (HLR-5526, LLR-5526.1/.2): a waiting note filed to Course's
    `Module 4 · Volumes` (`alt+d`), then `alt+u` → the task leaves the board,
    the file is back to its earlier bytes, the note is in the pad and the store
    holds no record; filed again, then the task deleted (and, a third run,
    archived) → `<title> is gone — the note is back in the pad.` and the note is
    in the pad."""
    title = fx.need("inbox", "note_task")(COURSE_NOTE).title
    gone = f"{title} is gone — the note is back in the pad."

    async with capture(home, pad=COURSE_NOTE) as (app, pilot, p):
        before = p["C"].read_bytes()
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        filed = next(t for t in fx.tasks_of(p["C"]) if t["title"] == title)
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert p["C"].read_bytes() == before
        assert all(t["id"] != filed["id"] for t in fx.tasks_of(p["C"]))
        assert COURSE_NOTE in fx.pad_of(app).text
        assert fx.read_store(home)["dumped"] == []

    for mode in ("delete", "archive"):
        async with capture(home, pad=COURSE_NOTE) as (app, pilot, p):
            await fx.press(pilot, "alt+d")
            await pilot.pause(0.3)
            filed = next(t for t in fx.tasks_of(p["C"]) if t["title"] == title)
            _mutate(p["C"], filed["id"], mode)
            before = p["C"].read_bytes()
            await fx.press(pilot, "alt+u")
            await pilot.pause(0.3)
            assert len(fx.notified(app, gone)) == 1, fx.messages(app)
            assert COURSE_NOTE in fx.pad_of(app).text
            assert p["C"].read_bytes() == before
            assert fx.read_store(home)["dumped"] == []
