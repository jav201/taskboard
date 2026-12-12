"""incD3 — waiting notes on the capture pad: the TCs (batch 2026-12-11-batch-02,
US-5503 · HLR-5521..5526 · LLR-5521.1–5526.2 · TC-5781..5799, TC-5801..5815).

Every case of `incD3/02-test-cases-D3.md` is here, both layers: the pure reading of
a wait line (`wait_target`, `wait_of`, `wait_key`), the date arithmetic
(`wait_since_label`), the first-seen store (`Inbox.load` / `Inbox.write_pad`), the
blocked filing (`dump_note`), the append's blocked flag (`append_note`) and the undo
(`_unchanged` / `undo_dump` / `undo_append`) at layer 0, and the pad's keys, rail,
header and notices through Textual's pilot.

WHY the names are reached lazily: this file must collect on the base tree (incD1 +
incD2, no waiting at all), where `wait_target`, `wait_of`, `wait_key`,
`wait_since_label` and the `wait_seen` map do not exist.  Each test asks for its own
seam inside the body (`fx.need(inbox, "wait_target")`, …), so a missing name is that
test's own RED, not a collection error.

Every expected date, day count, rail row, header and `wait_seen` shape is read from
`incD3/examples/examples.json`; none is typed by hand.  The `then →` rows are built
in the test from fixture F's own suggestions through `suggest_all` (the pad's mixed
project+task list, I-D2-1) and the shipped `hit_text` — the example file's
`then_row` was computed with the project-only `suggest` and is superseded here.

Today is the requirements' fixed Friday 2026-12-11, frozen through the `date` seam
in `models`/`views`/`app`/`inbox` and the `datetime` seam in `app`/`inbox`.
CLIPBOARD: nothing here reads or writes it; the pad is driven by keys and `set_pad`.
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
from taskboard import keymap, models, views
from taskboard.suggest import corpus, options

REPO = Path(__file__).resolve().parents[1]
EXAMPLES_PATH = (REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD3"
                 / "examples" / "examples.json")
EX = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = _date.fromisoformat(EX["today"])
TODAY_ISO = EX["today"]
WAIT_ALREADY = "This note already waits."
NO_NOTE = "No note under the cursor."
ARROW_RE = re.compile(r"^[ ▌]  → ")


# --------------------------------------------------------------------------- #
# the clock (the requirements' fixed Friday 2026-12-11T12:00)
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
    """Fixture F under `home`, the store written before the app starts, the app
    started as `taskboard` starts it, the home left (`escape`), `n`."""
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


def title_rows(lines: list[str]) -> list[str]:
    return [x for x in lines if re.match(r"^[ ▌]\d+ ", x)]


def blocks(lines: list[str]) -> list[list[str]]:
    """The rail's per-note blocks, split at the numbered title rows."""
    starts = [i for i, r in enumerate(lines) if re.match(r"^[ ▌]\d+ ", r)]
    return [lines[s:(starts[k + 1] if k + 1 < len(starts) else len(lines))]
            for k, s in enumerate(starts)]


def wait_key_of(note: str) -> str:
    return fx.need("inbox", "wait_key")(note)


def f_docs(tmp_path):
    return corpus(fx.f_lanes(Path(tmp_path) / "lanes"), fx.f_marks())


def options_for(note: str, tmp_path) -> list:
    nt = fx.need("inbox", "note_task")(note)
    hits = fx.need(app_module, "suggest_all")(nt.title + "\n" + nt.notes, f_docs(tmp_path))
    return options(hits)


def expected_then(note: str, index: int, cursor: bool, tmp_path) -> str:
    """The `then →` row LLR-5523.6 requires: marker, two spaces, the destination
    as `hit_text` draws it, cut to the rail's width.  Built from fixture F's own
    options through `suggest_all` (never the project-only `suggest`)."""
    hit = options_for(note, tmp_path)[index]
    row = Text(("▌" if cursor else " ") + "  then → " + app_module.hit_text(hit).plain,
               no_wrap=True)
    row.truncate(EX["rail_width"], overflow="ellipsis")
    return row.plain


def expected_arrow(note: str, index: int, cursor: bool, tmp_path) -> str:
    """The shipped `→` destination row for a note that does not wait."""
    hit = options_for(note, tmp_path)[index]
    row = Text(("▌" if cursor else " ") + "  → " + app_module.hit_text(hit).plain,
               no_wrap=True)
    row.truncate(EX["rail_width"], overflow="ellipsis")
    return row.plain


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
        cut = text.index(start_at)
        j = 0
        while j < cut:
            if cells[j][0]:
                j += 1
        cells = cells[j:]
    bad = [(c, fg) for c, fg in cells if c and fg != hex_code]
    assert not bad, f"row {expected!r} is not all {hex_code}: {bad}"


# --------------------------------------------------------------------------- #
# HLR-5521 — the wait state is plain text (LLR-5521.1–.6)
# --------------------------------------------------------------------------- #
def test_TC_5781_a_wait_line_is_recognised():
    """LLR-5521.1: `wait @maria`, `Wait: the quote from the vendor`,
    `wait:the quote` and `  wait @maria` (two leading spaces, R-E1-35) each make
    the note wait; 4/4.  NC: lower-case `wait` only.  Expected `who` from
    `examples.json` `who_examples`."""
    wait_target = fx.need("inbox", "wait_target")
    wait_of = fx.need("inbox", "wait_of")
    who = {e["line"]: e["who"] for e in EX["who_examples"]}
    for line in ("wait @maria", "Wait: the quote from the vendor",
                 "wait:the quote", "  wait @maria"):
        assert wait_target(line) is not None, line
        assert wait_of(line) == (line.lstrip(" "), who[line]), line


def test_TC_5782_the_at_handle_is_who():
    """LLR-5521.2: `wait @maria` → `@maria`; `wait ask @maria, now` → `@maria`
    (the trailing comma is not part of the handle); 2/2.  Expected from
    `examples.json` `who_examples`."""
    wait_of = fx.need("inbox", "wait_of")
    who = {e["line"]: e["who"] for e in EX["who_examples"]}
    for line in ("wait @maria", "wait ask @maria, now"):
        assert wait_of("Confirmar el presupuesto\n" + line)[1] == who[line], line


def test_TC_5783_the_rest_is_who():
    """LLR-5521.3: a rest with no `@handle` is `<who>` itself — `Wait: the quote
    from the vendor`, `wait:the quote`, `WAIT: pay now`, `wait ` (empty); 4/4.
    Expected from `examples.json` `who_examples`."""
    wait_of = fx.need("inbox", "wait_of")
    who = {e["line"]: e["who"] for e in EX["who_examples"]}
    for line in ("Wait: the quote from the vendor", "wait:the quote",
                 "WAIT: pay now", "wait "):
        assert wait_of(line)[1] == who[line], line


def test_TC_5784_the_first_wait_line_wins():
    """LLR-5521.4: `a\\nwait @maria\\nwait @dan` → the first line's who; the second
    line alone → `@dan`; 2/2.  The expected handles are read from the lines with
    the shipped tokeniser, never counted."""
    from taskboard.suggest import WORD_RE
    wait_of = fx.need("inbox", "wait_of")

    def first_handle(line: str) -> str:
        return next(w for w in WORD_RE.findall(line) if w.startswith("@"))

    assert wait_of("a\nwait @maria\nwait @dan")[1] == first_handle("wait @maria")
    assert wait_of("wait @dan")[1] == first_handle("wait @dan")


def test_TC_5785_a_control_byte_is_dropped():
    """LLR-5521.5: `wait: pay\\x07 now` reads with the BEL removed (line and
    who); the note `Pagar\\nimg: recibo.png\\nwait: pay\\x07 now` keys as
    `Pagar\\nwait: pay now`; 2/2.  Both from `examples.json` (`control_example`,
    `wait_keys`)."""
    wait_of = fx.need("inbox", "wait_of")
    wait_key = fx.need("inbox", "wait_key")
    ce = EX["control_example"]
    assert wait_of(ce["raw"]) == (ce["cleaned"], ce["who"])
    note = "Pagar\nimg: recibo.png\nwait: pay\x07 now"
    entry = next(e for e in EX["wait_keys"] if e["note"] == note)
    assert wait_key(note) == entry["key"]


def test_TC_5809_a_plain_line_is_not_a_wait_line():
    """LLR-5521.6: `waiting @maria`, `wait,@maria`, `wait\\t@maria` and a bare
    `wait` leave the note not waiting; 4/4.  The expected `null` who values come
    from `examples.json` `who_examples`."""
    wait_target = fx.need("inbox", "wait_target")
    wait_of = fx.need("inbox", "wait_of")
    plain = [e["line"] for e in EX["who_examples"] if e["who"] is None]
    assert len(plain) == 4
    for line in plain:
        assert wait_target(line) is None, line
        assert wait_of(line) is None, line


# --------------------------------------------------------------------------- #
# HLR-5522 — alt+w (LLR-5522.1–.5)
# --------------------------------------------------------------------------- #
async def test_TC_5786_alt_w_appends_the_wait_line(home):
    """LLR-5522.1: pad `Pintar las paredes\\nantes del viernes`, cursor in the
    note → `alt+w` leaves `…\\nwait ` and the cursor at (2, 5); a note whose last
    line is `img: recibo.png` gains the line after the image line; 2/2.
    `alt+w` is posted as a terminal delivers it (char `w`)."""
    for pad in ("Pintar las paredes\nantes del viernes",
                "Pintar las paredes\nimg: recibo.png"):
        async with capture(home, pad=pad, cursor=(0, 0)) as (app, pilot, _p):
            await fx.post_key(pilot, "alt+w", "w")
            await pilot.pause()
            assert fx.pad_of(app).text == pad + "\nwait "
            assert fx.pad_of(app).cursor_location == (2, 5)


async def test_TC_5787_alt_w_on_a_waiting_note_refuses(home):
    """LLR-5522.2: a note that already waits (`Confirmar…\\nwait @maria`, and a
    just-typed `wait `) is byte-identical after `alt+w` and one notice reads
    `This note already waits.`; 2/2.  NC: append a second wait line."""
    for pad in ("Confirmar el presupuesto\nwait @maria", "wait "):
        async with capture(home, pad=pad, cursor=(0, 0)) as (app, pilot, _p):
            await fx.post_key(pilot, "alt+w", "w")
            await pilot.pause()
            assert fx.pad_of(app).text == pad
            assert len(fx.notified(app, WAIT_ALREADY)) == 1, fx.messages(app)


async def test_TC_5788_alt_w_is_inert_with_the_field_open(home):
    """LLR-5522.3: `alt+n` opens the project-name field; `alt+w` appends no line,
    shows no notice, types nothing into the field and leaves it open; 1/1.  The
    seat is checked first, so the base (no `alt+w`) is RED for the right reason."""
    async with capture(home, pad="Pintar las paredes\nantes del viernes") as (app, pilot, _p):
        view = fx.capture_view(app)
        assert any(b.key == "alt+w" and b.priority for b in view.BINDINGS), \
            "the pad declares no priority alt+w binding"
        await fx.press(pilot, "alt+n")
        assert field_open(app)
        before_text = fx.pad_of(app).text
        before_field = field(app).value
        await fx.post_key(pilot, "alt+w", "w")
        await pilot.pause()
        assert fx.pad_of(app).text == before_text
        assert field(app).value == before_field
        assert field_open(app)
        assert not fx.notified(app, WAIT_ALREADY)
        assert not [m for m in fx.messages(app) if "wait" in m.lower()]


async def test_TC_5789_alt_w_without_a_note_refuses(home):
    """LLR-5522.4: an empty pad, and the pad `____\\nb` with the cursor on the
    divider row 0 (no note above it) → `No note under the cursor.`, unchanged;
    2/2.  NC: write a `wait ` line into the pad's only row."""
    async with capture(home, pad="") as (app, pilot, _p):
        await fx.post_key(pilot, "alt+w", "w")
        await pilot.pause()
        assert len(fx.notified(app, NO_NOTE)) == 1, fx.messages(app)
        assert fx.pad_of(app).text == ""
    async with capture(home, pad="____\nb", cursor=(0, 0)) as (app, pilot, _p):
        await fx.post_key(pilot, "alt+w", "w")
        await pilot.pause()
        assert len(fx.notified(app, NO_NOTE)) == 1, fx.messages(app)
        assert fx.pad_of(app).text == "____\nb"


async def test_TC_5790_the_key_row_is_unchanged(home):
    """LLR-5522.5 (guard): at 118x30 the key row is
    `keymap.key_line(CAPTURE_KEYS, 116).plain` with the shipped nine entries and
    holds no `alt+w`; 1/1.  GREEN on the base by design: the protected behaviour
    is that `CAPTURE_KEYS` did not grow; the NC adds an entry."""
    async with capture(home) as (app, _pilot, _p):
        row = fx.keys_row(app)
        assert row == keymap.key_line(app_module.CAPTURE_KEYS, fx.W118[0] - 2).plain
        assert "alt+w" not in row


# --------------------------------------------------------------------------- #
# HLR-5523 — the rail and the header (LLR-5523.1–.7)
# --------------------------------------------------------------------------- #
async def test_TC_5791_the_waiting_rail_line(home):
    """LLR-5523.1: the waiting note's destination row is the cursor marker, two
    spaces, then `⧗ waiting on <who> · since <Mon D> (<N> day|days)`; on it the
    marker is `▌`; 2/2.  Both rows from `examples.json` `wait_row`."""
    note = EX["wait_keys"][0]["note"]
    pad = note + "\n____\nComprar un regalo\npara mi sobrina"
    raw = raw_store(pad, {wait_key_of(note): "2026-12-09"})
    async with capture(home, store_raw=raw, cursor=(3, 0)) as (app, pilot, _p):
        assert EX["wait_row"]["plain"] in fx.rail_lines(app)
        assert EX["wait_row"]["cursor"][1:] == EX["wait_row"]["plain"][1:]
        await fx.cursor_to(pilot, app, 0, 0)
        assert EX["wait_row"]["cursor"] in fx.rail_lines(app)


async def test_TC_5792_the_waiting_line_is_soon(home):
    """LLR-5523.2: every cell from `⧗` to the closing `)` is the `soon` hue
    `#fbbf24`; the cursor marker keeps the accent; 2/2."""
    note = EX["wait_keys"][0]["note"]
    pad = note + "\n____\nComprar un regalo\npara mi sobrina"
    raw = raw_store(pad, {wait_key_of(note): "2026-12-09"})
    async with capture(home, store_raw=raw, cursor=(3, 0)) as (app, pilot, _p):
        soon = views.HEX["soon"]
        assert_tone(app, EX["wait_row"]["plain"], soon, start_at="⧗")
        await fx.cursor_to(pilot, app, 0, 0)
        cells = cells_for(app, EX["wait_row"]["cursor"])
        assert cells[0][0] == "▌" and cells[0][1] == views.HEX["accent"]


async def test_TC_5793_no_destination_line_when_waiting(home, tmp_path):
    """LLR-5523.3: fixture F's N1 + `\\nwait @maria` (a note that scores a real
    destination) shows the waiting line and no `→ ` line; fixture F's N2, which
    does not wait, still shows its `→ ` line; 2/2.  Expected wait label from
    `examples.json` `wait_label`; N2's row computed from its own option."""
    note = EX["then_row"]["note"]
    pad = note + "\n____\n" + fx.N2
    raw = raw_store(pad)
    async with capture(home, store_raw=raw, cursor=(4, 0)) as (app, _pilot, _p):
        lines = fx.rail_lines(app)
        wait_block = blocks(lines)[0]
        label = EX["wait_label"]["@maria|" + TODAY_ISO]
        assert "   " + label in wait_block
        assert not [r for r in wait_block if ARROW_RE.match(r)], wait_block
        assert not [r for r in wait_block if "why " in r], wait_block
        n2_block = blocks(lines)[1]
        arrows = [r for r in n2_block if ARROW_RE.match(r)]
        assert arrows, n2_block
        assert arrows[0] == expected_arrow(fx.N2, 0, True, tmp_path), arrows


async def test_TC_5794_the_header_counts_waiting(home):
    """LLR-5523.4 re-baselined by incD4's LLR-5538.1 (R-E1-18, E3-incD4-7): the
    full four-count head carries ` · <W> waiting` — one waiting note, two, and
    none (0 waiting), 3/3."""
    one = EX["wait_keys"][0]["note"]
    two = EX["wait_keys"][1]["note"]
    async with capture(home, pad=one) as (app, _pilot, _p):
        # LLR-5538.1 (R-E1-18): `CAPTURE  <N> notes · <A> to file · <W> waiting · <L> loose`
        assert fx.head(app) == "CAPTURE  1 note · 0 to file · 1 waiting · 0 loose"
    async with capture(home, pad=one + "\n____\n" + two) as (app, _pilot, _p):
        assert fx.head(app) == "CAPTURE  2 notes · 0 to file · 2 waiting · 0 loose"
    async with capture(home, pad="Comprar un regalo\npara mi sobrina") as (app, _pilot, _p):
        # incD4's LLR-5538.1 always draws the four counts (incD3's "only when
        # W > 0" is superseded), so `0 waiting` stays in the head
        assert fx.head(app) == "CAPTURE  1 note · 0 to file · 0 waiting · 1 loose"


async def test_TC_5795_a_wide_waiting_line_is_cut(home):
    """LLR-5523.5: a who wider than the 48-cell rail is cut with `…` as its last
    cell; the row from `examples.json` `truncated_row`, its width from
    `rail_width`."""
    note = "Confirmar el presupuesto\nwait " + EX["truncated_row"]["who"]
    pad = note + "\n____\nComprar un regalo\npara mi sobrina"
    raw = raw_store(pad)
    async with capture(home, store_raw=raw, cursor=(3, 0)) as (app, _pilot, _p):
        row = EX["truncated_row"]["row"]
        assert row in fx.rail_lines(app)
        assert len(row) == EX["rail_width"]


async def test_TC_5810_the_then_line_shows_the_destination(home, tmp_path):
    """LLR-5523.6: under the waiting line, in place of the `why` line, the rail
    draws the cursor marker, two spaces, `then → ` and the destination as
    `hit_text` draws it, every cell in the dim tone, and no `why` line; a note
    that scores no project reads `+ new project`; 3/3.  The destination row is
    computed from fixture F's own `suggest_all` options (E3-incD3-2 superseded
    for the mixed list); `then_row.new` is the example."""
    note = EX["then_row"]["note"]
    pad = note + "\n____\n" + fx.N2
    async with capture(home, store_raw=raw_store(pad), cursor=(4, 0)) as (app, pilot, _p):
        expected = expected_then(note, 0, False, tmp_path)
        block = blocks(fx.rail_lines(app))[0]
        assert expected in block, block
        assert not [r for r in block if "why " in r], block
        assert_tone(app, expected, views.HEX["dim"])
        await fx.cursor_to(pilot, app, 0, 0)
        assert expected_then(note, 0, True, tmp_path) in fx.rail_lines(app)
    no_project = EX["wait_keys"][0]["note"]
    pad = no_project + "\n____\n" + fx.N2
    async with capture(home, store_raw=raw_store(pad), cursor=(3, 0)) as (app, _pilot, _p):
        assert expected_then(no_project, 0, False, tmp_path) == EX["then_row"]["new"]
        assert EX["then_row"]["new"] in fx.rail_lines(app)


async def test_TC_5811_alt_o_still_cycles_a_waiting_note(home, tmp_path):
    """LLR-5523.7: `alt+o` on a waiting note leaves the pad byte-identical and
    moves the `then →` row to the next option, wrapping after the last; 2/2."""
    note = EX["then_row"]["note"]
    opts = options_for(note, tmp_path)
    assert len(opts) >= 2, opts
    async with capture(home, pad=note, cursor=(0, 0)) as (app, pilot, _p):
        before = fx.pad_of(app).text
        assert expected_then(note, 0, True, tmp_path) in fx.rail_lines(app)
        await fx.press(pilot, "alt+o")
        assert fx.pad_of(app).text == before
        assert expected_then(note, 1, True, tmp_path) in fx.rail_lines(app)
        for _ in range(len(opts) - 1):
            await fx.press(pilot, "alt+o")
        assert fx.pad_of(app).text == before
        assert expected_then(note, 0, True, tmp_path) in fx.rail_lines(app)


# --------------------------------------------------------------------------- #
# HLR-5524 — the first-seen date (LLR-5524.1–.10)
# --------------------------------------------------------------------------- #
def test_TC_5796_the_first_seen_date_and_day_count():
    """LLR-5524.1: `wait_since_label(first_seen, TODAY)` — Dec 9 → `since Dec 9
    (2 days)`, Dec 10 → `(1 day)`, Nov 28 → `(13 days)`, Dec 11 → `(0 days)`;
    4/4.  From `examples.json` `wait_since`."""
    label = fx.need("inbox", "wait_since_label")
    for iso in ("2026-12-09", "2026-12-10", "2026-11-28", "2026-12-11"):
        assert label(_date.fromisoformat(iso), TODAY) == EX["wait_since"][iso], iso


async def test_TC_5798_no_entry_reads_today(home):
    """LLR-5524.3: with no store entry the note's date is today and the rail row
    is `wait_label[@maria|today]` (independent of the who); 2/2."""
    label = fx.need("inbox", "wait_since_label")
    today_label = EX["wait_since"][TODAY_ISO]
    assert label(TODAY, TODAY) == today_label
    note = EX["wait_keys"][0]["note"]
    raw = raw_store(note)                       # no wait_seen at all
    async with capture(home, store_raw=raw, cursor=(0, 0)) as (app, _pilot, _p):
        row = EX["wait_label"]["@maria|" + TODAY_ISO]
        assert "▌  " + row in fx.rail_lines(app)


def test_TC_5797_today_is_recorded_once(tmp_path):
    """LLR-5524.2: a fresh store's write records today for the waiting note's
    key (`examples.json` `store_example`); a key already at `2026-12-09` keeps
    it; two notes whose title line is a wait line share one key; 3/3."""
    inbox = fx.inbox()
    note, key = EX["wait_keys"][0]["note"], EX["wait_keys"][0]["key"]
    store = tmp_path / "inbox.json"
    box = inbox.Inbox.load(store)
    box.write_pad(note)
    assert fx.read_store(tmp_path)["wait_seen"] == EX["store_example"]["wait_seen"]
    fx.write_store(tmp_path, raw=raw_store(note, {key: "2026-12-09"}))
    box = inbox.Inbox.load(store)
    box.write_pad(note + "\n____\nOtra nota")
    assert fx.read_store(tmp_path)["wait_seen"][key] == "2026-12-09"
    a = next(e for e in EX["wait_keys"] if e["note"] == "wait @maria\nmañana")
    b = next(e for e in EX["wait_keys"] if e["note"] == "wait @maria\nluego")
    assert a["key"] == b["key"] and a["key"].startswith("wait @maria\n")
    box = inbox.Inbox.load(store)
    box.write_pad(a["note"] + "\n____\n" + b["note"])
    assert fx.read_store(tmp_path)["wait_seen"] == {a["key"]: TODAY_ISO}


def test_TC_5799_a_departed_note_loses_its_entry(tmp_path):
    """LLR-5524.4: two waiting notes, then a write without the first → only the
    second's key stays; a non-waiting pad keeps no entry; 2/2."""
    inbox = fx.inbox()
    a, b = EX["wait_keys"][0], EX["wait_keys"][1]
    store = tmp_path / "inbox.json"
    box = inbox.Inbox.load(store)
    box.write_pad(a["note"] + "\n____\n" + b["note"])
    held = fx.read_store(tmp_path)["wait_seen"]
    assert set(held) == {a["key"], b["key"]}
    box.write_pad(b["note"])
    held = fx.read_store(tmp_path)["wait_seen"]
    assert held == {b["key"]: TODAY_ISO}
    box.write_pad("Comprar un regalo\npara mi sobrina")
    assert fx.read_store(tmp_path).get("wait_seen", {}) == {}


def test_TC_5801_an_absent_map_holds_no_entry(tmp_path):
    """LLR-5524.5: a store with no `wait_seen` loads and holds no entry (1/1)."""
    inbox = fx.inbox()
    note = EX["wait_keys"][0]["note"]
    fx.write_store(tmp_path, raw=json.dumps({"version": 1, "pad": note, "dumped": []}))
    box = inbox.Inbox.load(tmp_path / "inbox.json")
    assert getattr(box, "wait_seen", None) == {}
    label = fx.need(inbox, "wait_since_label")
    assert label(TODAY, TODAY) == EX["wait_since"][TODAY_ISO]


@pytest.mark.parametrize("value", [7, [], "x"])
def test_TC_5802_a_map_of_the_wrong_type_holds_no_entry(tmp_path, value):
    """LLR-5524.6: `wait_seen` of 7, [] or `"x"` reads as no entry — the pad
    loads and the note reads today; 3/3."""
    inbox = fx.inbox()
    note = EX["wait_keys"][0]["note"]
    fx.write_store(tmp_path, raw=raw_store(note, value))
    box = inbox.Inbox.load(tmp_path / "inbox.json")
    assert getattr(box, "wait_seen", None) == {}
    assert fx.need(inbox, "wait_since_label")(TODAY, TODAY) == EX["wait_since"][TODAY_ISO]


@pytest.mark.parametrize("bad", ["2026-13-40", "9 Dec", 12, "2026-12-11T09:00"])
def test_TC_5803_a_bad_date_reads_today(tmp_path, bad):
    """LLR-5524.7: a value that is not a `YYYY-MM-DD` string is dropped (each
    reads today), while a well-formed date beside it stays; 5/5."""
    inbox = fx.inbox()
    note = EX["wait_keys"][0]["note"]
    key = EX["wait_keys"][0]["key"]
    fx.write_store(tmp_path, raw=raw_store(note, {key: bad, "good": "2026-11-28"}))
    box = inbox.Inbox.load(tmp_path / "inbox.json")
    held = getattr(box, "wait_seen", None)
    assert isinstance(held, dict), held
    assert key not in held
    assert held.get("good") == "2026-11-28"
    assert fx.need(inbox, "wait_since_label")(TODAY, TODAY) == EX["wait_since"][TODAY_ISO]


def test_TC_5804_over_the_cap_holds_no_entry(tmp_path):
    """LLR-5524.8: 1,001 entries reads as no entry; 1,000 keeps the note's Dec 9
    (2 days); 2/2.  The cap from `examples.json` `wait_seen_max`."""
    inbox = fx.inbox()
    note = EX["wait_keys"][0]["note"]
    key = EX["wait_keys"][0]["key"]
    cap = EX["wait_seen_max"]
    over = {key: "2026-12-09"}
    over.update({f"filler-{i}": "2026-12-09" for i in range(cap)})
    assert len(over) == cap + 1
    fx.write_store(tmp_path, raw=raw_store(note, over))
    box = inbox.Inbox.load(tmp_path / "inbox.json")
    assert getattr(box, "wait_seen", None) == {}
    exact = {key: "2026-12-09"}
    exact.update({f"filler-{i}": "2026-12-09" for i in range(cap - 1)})
    assert len(exact) == cap
    fx.write_store(tmp_path, raw=raw_store(note, exact))
    box = inbox.Inbox.load(tmp_path / "inbox.json")
    held = getattr(box, "wait_seen", None)
    assert isinstance(held, dict) and held.get(key) == "2026-12-09"


def test_TC_5805_the_store_keeps_its_other_keys(tmp_path):
    """LLR-5524.9: a store holding a pad, one dumped entry and `divider_notice:
    true` keeps all of them through a pad write, and gains `wait_seen`; 2/2."""
    inbox = fx.inbox()
    note = EX["wait_keys"][0]["note"]
    entry = fx.entry("old note", "a1", "Old note", tmp_path / "a" / "board.json", "pe",
                     at="2026-12-11T11:00:00")
    state = {"version": 1, "pad": note, "dumped": [entry], "divider_notice": True}
    fx.write_store(tmp_path, raw=json.dumps(state, ensure_ascii=False))
    box = inbox.Inbox.load(tmp_path / "inbox.json")
    box.write_pad(note + "\n____\nOtra nota")
    data = fx.read_store(tmp_path)
    assert data["version"] == 1
    assert data["pad"] == note + "\n____\nOtra nota"
    assert len(data["dumped"]) == 1
    assert {k: data["dumped"][0][k] for k in entry} == entry
    assert data["divider_notice"] is True
    assert data["wait_seen"] == {EX["wait_keys"][0]["key"]: TODAY_ISO}


def test_TC_5812_a_future_date_reads_today():
    """LLR-5524.10: entries after today read as today (`0 days`), a past entry
    beside them still reads its own age; 3/3.  From `examples.json`
    `wait_since`."""
    label = fx.need("inbox", "wait_since_label")
    for iso in ("2026-12-12", "2026-12-20", "2026-12-09"):
        assert label(_date.fromisoformat(iso), TODAY) == EX["wait_since"][iso], iso


# --------------------------------------------------------------------------- #
# HLR-5525 — filing blocks the task (LLR-5525.1–.4)
# --------------------------------------------------------------------------- #
def test_TC_5806_filing_creates_a_blocked_task(tmp_path, monkeypatch):
    """LLR-5525.1: each `examples.json` `filing` case filed into fixture S's
    `Eval harness` gives `blocked` on and the example title/notes (a first-line
    wait line is the title and is not repeated); 3/3."""
    inbox = fx.inbox()
    p = fx.build_s(tmp_path)
    fx.seq_ids(monkeypatch)
    DumpTarget = fx.need(inbox, "DumpTarget")
    dump_note = fx.need(inbox, "dump_note")
    target = DumpTarget(p["A"], "Client A", None)
    for case in EX["filing"]:
        out = dump_note(target, "pe", None, case["note"], p["F"], "Eval harness")
        assert out.ok, out.notice
        rec = next(t for t in fx.tasks_of(p["A"]) if t["id"] == out.task.id)
        assert rec["blocked"] is True, case["note"]
        assert rec["title"] == case["title"], case["note"]
        assert rec["notes"] == case["notes"], case["note"]


def test_TC_5808_a_plain_note_is_not_blocked(tmp_path, monkeypatch):
    """LLR-5525.3: `Pintar las paredes\\nantes del viernes` filed into `Eval
    harness` gives `blocked` off and no wait line; 1/1.  (GREEN on base: the
    flag defaults off — the NC is setting it on every note.)"""
    inbox = fx.inbox()
    p = fx.build_s(tmp_path)
    fx.seq_ids(monkeypatch)
    DumpTarget = fx.need(inbox, "DumpTarget")
    out = fx.need(inbox, "dump_note")(DumpTarget(p["A"], "Client A", None), "pe", None,
                                      "Pintar las paredes\nantes del viernes", p["F"],
                                      "Eval harness")
    assert out.ok, out.notice
    rec = next(t for t in fx.tasks_of(p["A"]) if t["id"] == out.task.id)
    assert rec["blocked"] is False
    assert "wait" not in rec["notes"].lower()


def _open_task(tmp_path):
    """Fixture F on disk and its open board in memory, with the `Question bank`
    task the append example names."""
    home = Path(tmp_path) / ".taskboard"
    p = fx.build_f(home)
    live = models.Board.load(p["A"])
    task = next(t for t in live.tasks if t.id == EX["append"]["id"])
    return home, p, live, task


def test_TC_5807_filing_to_a_task_blocks_it(tmp_path):
    """LLR-5525.2: the incD2 append path on fixture F's `Question bank` sets the
    task `blocked` on, keeps its notes ending with the appended block, adds no
    task, and the record holds `blocked_before` false; 1/1.  (incD2's path; the
    blocked flag is this increment's.)"""
    inbox = fx.inbox()
    home, p, live, task = _open_task(tmp_path)
    note = EX["then_row"]["note"]
    before = len(live.tasks)
    out = fx.need(inbox, "append_note")(fx.need(inbox, "DumpTarget")(p["A"], "Client A", live),
                                        task.id, note, home / "inbox-images")
    assert out.ok, out.notice
    assert task.blocked is True
    assert out.blocked_before is False
    assert len(live.tasks) == before
    assert task.notes.endswith(out.block)
    entry = fx.need(inbox, "append_entry_for")(out, note, p["A"],
                                               _datetime(2026, 12, 11, 12, 0))
    assert entry["blocked_before"] is False


def test_TC_5815_undo_of_a_waiting_append_restores_blocked(tmp_path):
    """LLR-5525.4: a waiting note appended to fixture F's open `Question bank`
    (blocked off) sets it blocked and records `blocked_before` false; the undo
    restores the flag and the notes; 1/1."""
    inbox = fx.inbox()
    home, p, live, task = _open_task(tmp_path)
    note = EX["then_row"]["note"]
    before_notes = task.notes
    out = fx.need(inbox, "append_note")(fx.need(inbox, "DumpTarget")(p["A"], "Client A", live),
                                        task.id, note, home / "inbox-images")
    assert out.ok, out.notice
    assert task.blocked is True
    entry = fx.need(inbox, "append_entry_for")(out, note, p["A"],
                                               _datetime(2026, 12, 11, 12, 0))
    assert entry["blocked_before"] is False
    undone = fx.need(inbox, "undo_append")(entry, live, home / "inbox-images")
    assert undone.state == "undone", undone
    assert task.blocked is False
    assert task.notes == before_notes


# --------------------------------------------------------------------------- #
# HLR-5526 — undo of a waiting note's filing (LLR-5526.1–.2)
# --------------------------------------------------------------------------- #
def _filed(tmp_path, monkeypatch):
    inbox = fx.inbox()
    p = fx.build_s(tmp_path)
    fx.seq_ids(monkeypatch)
    case = EX["filing"][0]
    DumpTarget = fx.need(inbox, "DumpTarget")
    out = fx.need(inbox, "dump_note")(DumpTarget(p["A"], "Client A", None), "pe", None,
                                      case["note"], p["F"], "Eval harness")
    assert out.ok, out.notice
    entry = fx.need(inbox, "entry_for")(out, case["note"], p["A"],
                                        _datetime(2026, 12, 11, 12, 0))
    return inbox, p, case, out, entry


def test_TC_5813_undo_of_a_waiting_filing(tmp_path, monkeypatch):
    """LLR-5526.1: the record carries `blocked_before` false; the unchanged check
    compares the filed task with `blocked` on (R-E3-4) and still compares a
    record written before the field with `blocked` off (R-E3-3); the undo removes
    the task and returns the note; 3/3.  `unchanged` from `examples.json`."""
    inbox, p, case, out, entry = _filed(tmp_path, monkeypatch)
    assert entry.get("blocked_before") is False
    unchanged = fx.need(inbox, "_unchanged")
    board = models.Board.load(p["A"])
    filed = board.task_by_id(out.task.id)
    assert filed.blocked is True
    assert unchanged(board, filed, entry, case["title"], case["notes"]) is True
    no_field = {k: v for k, v in entry.items() if k != "blocked_before"}
    assert unchanged(board, filed, no_field, case["title"], case["notes"]) is False
    prefield = models.Task(case["title"], project_id="pe", phase=board.phases[0],
                           notes=case["notes"], id=out.task.id, created=filed.created,
                           blocked=False)
    assert unchanged(board, prefield, no_field, case["title"], case["notes"]) is True
    undone = fx.need(inbox, "undo_dump")(entry, None, p["F"])
    assert undone.state == "undone", undone
    assert models.Board.load(p["A"]).task_by_id(out.task.id) is None
    assert undone.note_text == case["note"]


def _archive_or_delete(path: Path, task_id: str, mode: str) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    if mode == "delete":
        data["tasks"] = [t for t in data["tasks"] if t["id"] != task_id]
    else:
        for task in data["tasks"]:
            if task["id"] == task_id:
                task["archived"] = True
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


@pytest.mark.parametrize("mode", ["delete", "archive"])
def test_TC_5814_undo_when_the_task_is_gone(tmp_path, monkeypatch, mode):
    """LLR-5526.2: the task deleted (and, a second run, archived) after the
    filing → the undo reads `gone`, puts the note back, and the note text is the
    R-E1-31 wording's `<task title>`; 2/2."""
    inbox, p, case, out, entry = _filed(tmp_path, monkeypatch)
    _archive_or_delete(p["A"], out.task.id, mode)
    out2 = fx.need(inbox, "undo_dump")(entry, None, p["F"])
    assert out2.state == "gone", (mode, out2)
    assert out2.note_text == case["note"]
    # the record still names the title the gone notice must use
    assert entry["title"] == case["title"]
