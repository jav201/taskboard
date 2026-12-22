"""Shared seams for incR0b's tests (batch 2026-12-18-batch-02 · US-5901, R0b's part, and
US-5960): a stage in one cell, the Plan's deadline chip, the help's Legend column at 80×24,
and a roadblock's days without follow-up in working days (R-OWN-9-2, R-E3-B9-3).

Every expected value is read from `incR0b/examples/examples.json` (`EX`, `ex`), or computed
in the test from a seam the requirements name (`dates.workdays_between`, the per-day
reference every `wd.*` example equals); none is retyped, and no width or position is counted
by hand (tester card rule 2).

R0b imports no R0a fixture (R-E3-B9-1). It reuses the boards of the batches its examples were
drawn from, exactly as `incR0b/examples/compute_examples.py` does: P2's Plan boards
(`plan_view_fixture`), batch 8's tray boards (`tray_fixture`) and batch 7's stage gantt
boards (`stage_gantt_fixture`) — their builders only, never their autouse fixtures.

Product seams that do not exist on the base tree (`views.silent_wd`, `LiveRow.silent_wd`, the
`form` flag) are reached lazily inside each test body (`need`, `need_param`), so every file
collects on base and each node fails RED on its own. TODAY is frozen per test (`freeze`);
`Path.home()` is faked by `tests/conftest.py`; the clipboard is never touched
(`no_clipboard`, autouse wherever imported).

The re-baseline helpers at the end (`wd_of`, `rebase_*`) rewrite a batch-7/8 expected row
by the amended canon (R-OWN-9-2, R-E3-B9-3: LLR-5810.3, LLR-5723.3, LLR-5724.2/.4,
LLR-5726.2, LLR-5735.3): the same row with each roadblock's calendar-day count `<N>d`
replaced by its working days `<W>wd` on the board's calendar. They are checked against
R0b's own oracle (`stage.frames_before` → `stage.frames_after`) by
`test_roadblock_workdays.py::test_rebaseline_rule_reproduces_the_r0b_oracle`.
"""
from __future__ import annotations

import copy
import importlib
import inspect
import io
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len

_REPO = Path(__file__).resolve().parents[1]
INC = _REPO / ".dev-flow" / "2026-12-18-batch-02" / "incR0b"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))

TODAY = date.fromisoformat(EX["today"])                   # Friday 2026-12-18
assert TODAY.strftime("%A") == EX["today_weekday"]
STAGE_TODAY = date.fromisoformat(EX["stage"]["today"])    # Monday 2026-12-21
assert STAGE_TODAY.strftime("%A") == EX["stage"]["today_weekday"]


def ex(*path):
    """One committed expected value, by its path in `examples.json` (a deep copy)."""
    node = EX
    for key in path:
        node = node[str(key)] if isinstance(node, dict) else node[key]
    return copy.deepcopy(node)


def need(module: str, name: str | None = None):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    if name is None:
        return mod
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def need_param(fn, name: str):
    """`fn`, asserted to take the keyword `name` (absent on base: RED as an assertion)."""
    assert name in inspect.signature(fn).parameters, \
        f"{getattr(fn, '__qualname__', fn)} takes no `{name}`"
    return fn


# --------------------------------------------------------------------------- #
# the frozen date, the clipboard
# --------------------------------------------------------------------------- #
def freeze(monkeypatch, day: date = TODAY):
    """`date.today()` / `datetime.now()` at `day` in every loaded `taskboard` module, the
    calendar caches cleared (P2's `freeze`, the one `compute_examples.py` uses)."""
    import plan_view_fixture as pf
    return pf.freeze(monkeypatch, day)


@pytest.fixture(autouse=True)
def no_clipboard(monkeypatch):
    """Tester card rule 4: the operator's clipboard is never read or written."""
    calls: list = []

    def _rec(name, result):
        def fn(*args, **kwargs):
            calls.append((name, args))
            return result
        return fn

    for modname in ("taskboard.models", "taskboard.app", "taskboard.modals"):
        mod = importlib.import_module(modname)
        for name, result in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                             ("grab_clipboard_image", None)):
            if hasattr(mod, name):
                monkeypatch.setattr(mod, name, _rec(name, result))
    return calls


# --------------------------------------------------------------------------- #
# the pilot and the painted screen
# --------------------------------------------------------------------------- #
async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for key in keys:
        await pilot.press(key)
        await settle(pilot, 2)


def screen_text(app) -> list[str]:
    """What the terminal shows: the top screen composited over the ones under it, as plain
    rows right-stripped (the path `compute_examples.py` drew its frames with)."""
    from rich.console import Console
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True,
                  color_system="truecolor", record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True,
                                                   screen_stack=app._background_screens))
    return [r.rstrip() for r in con.export_text(clear=False).split("\n")[:h]]


def painted(app) -> list[list[tuple]]:
    """The top screen as painted: per row, per CELL `(char, fg hex, bg hex, bold)`."""
    out = []
    for strip in app.screen._compositor.render_strips(app.screen.size):
        row = []
        for seg in strip:
            st = seg.style
            fg = st.color.triplet.hex.lower() if st and st.color and st.color.triplet else None
            bg = (st.bgcolor.triplet.hex.lower()
                  if st and st.bgcolor and st.bgcolor.triplet else None)
            for ch in seg.text:
                row.append((ch, fg, bg, bool(st and st.bold)))
                row += [("", fg, bg, bool(st and st.bold))] * (cell_len(ch) - 1)
        out.append(row)
    return out


def glyphs(cells) -> str:
    """A bar's cells as the examples write them: one glyph per cell, a blank cell `.`."""
    return "".join(g if g != " " else "." for g, _t in cells)


def plain(widget) -> str:
    r = widget.render()
    return str(getattr(r, "plain", r))


# --------------------------------------------------------------------------- #
# working days (the per-day reference the examples' `wd.*` equal) and the re-baselines
# --------------------------------------------------------------------------- #
def calendar_of(path) -> object:
    """`models.board_calendar` of the board file at `path` (its own `settings.calendar`)."""
    from taskboard import models
    return models.board_calendar(models.Board.load(Path(path)))


def wd_of(calendar_days: int, today: date, cal) -> int:
    """The working days strictly after `next` and not after `today` on `cal`, for the
    roadblock whose calendar-day silence is `calendar_days` (so `next = today − N`), by the
    shipped per-day reference `dates.workdays_between` (LLR-5960.1's threshold seam)."""
    from taskboard import dates
    return dates.workdays_between(today - timedelta(days=calendar_days), today, cal)


def _keep_cells(old: str, new: str) -> str:
    """`new` brought back to `old`'s cell length by its trailing pad (a padded row stays
    exactly its width); a row that was right-stripped stays right-stripped."""
    if old == old.rstrip():
        return new.rstrip()
    want = cell_len(old)
    body = new.rstrip()
    assert cell_len(body) <= want, f"no pad left for the longer count: {old!r}"
    return body + " " * (want - cell_len(body))


_TOKEN = re.compile(r"NO FOLLOW-UP · (\d+)d(?![\w])")
_THREAD = re.compile(r"(nothing written since · )(\d+) days")
_LANE = re.compile(r"^    ▲ .*?(\d+)d$")


def rebase_token(line: str, today: date, cal) -> str:
    """A LOG block row / `x` deck entry row (LLR-5735.3 amended): `NO FOLLOW-UP · <N>d` →
    `NO FOLLOW-UP · <W>wd`, the row's width kept by its trailing pad."""
    new = _TOKEN.sub(lambda m: f"NO FOLLOW-UP · {wd_of(int(m.group(1)), today, cal)}wd",
                     line)
    return line if new == line else _keep_cells(line, new)


def rebase_thread(line: str, today: date, cal) -> str:
    """The THREAD's silent line (LLR-5726.2 amended): `· <N> days` → `· <W>wd`."""
    new = _THREAD.sub(lambda m: f"{m.group(1)}{wd_of(int(m.group(2)), today, cal)}wd", line)
    return line if new == line else _keep_cells(line, new)


def rebase_lane(line: str, today: date, cal) -> str:
    """A LOG lane of a silent roadblock (LLR-5723.3 amended): its right-aligned chip `<N>d`
    → `<W>wd`, still right-aligned in the same cells."""
    body = line.rstrip()
    m = _LANE.match(body)
    if not m:
        return line
    old_tok = f"{m.group(1)}d"
    new_tok = f"{wd_of(int(m.group(1)), today, cal)}wd"
    head = body[:len(body) - len(old_tok)]
    grow = len(new_tok) - len(old_tok)
    if grow > 0:
        assert head.endswith(" " * (grow + 1)), f"the chip has no room: {line!r}"
        head = head[:len(head) - grow]
    else:
        head += " " * -grow
    return _keep_cells(line, head + new_tok) if line != body else head + new_tok


_SINCE_AGE = re.compile(r"since ([A-Z][a-z]{2} [A-Z][a-z]{2} \d{1,2}) · (\d+)d")
_MONTHS = {m: i + 1 for i, m in enumerate(
    ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"))}
_HELD_SPAN = re.compile(r"([A-Z][a-z]{2} \d{1,2}) → ([A-Z][a-z]{2} \d{1,2}) · held (\d+)d")
_AFTER_PLAN = re.compile(r"(ended )([A-Z][a-z]{2} \d{1,2})(, )(\d+) days after its plan \(([A-Z][a-z]{2} \d{1,2})\)")


def _parse_md(md: str, year: int) -> date:
    mon, day = md.split()
    return date(year, _MONTHS[mon], int(day))


def rebase_since_age(line: str, today: date, cal, *, wide: bool) -> str:
    """An OPEN ROADBLOCKS row's open age (inc10B, B9-2, LLR-6010.1): replace
    `since <wmd> · <N>d` inside its 24-cell (wide) or 22-cell (<180) slot with
    `since <wmd> · <W>wd`, preserving exact slot and row cell width."""
    from taskboard import views
    if not line.startswith(" ▲ ") or "since " not in line:
        return line
    m = _SINCE_AGE.search(line)
    if not m:
        return line
    slot_w = 24 if wide else 22
    at = m.start()
    padded = line + " " * slot_w
    new_cell = views.fit(f"since {m.group(1)} · {wd_of(int(m.group(2)), today, cal)}wd", slot_w)
    new = padded[:at] + new_cell + padded[at + slot_w:]
    return _keep_cells(line, new[:len(line) + slot_w]) if line != line.rstrip() else new.rstrip()


def rebase_retro_line(line: str, cal, *, year: int = 2026) -> str:
    """A RETRO fact or roadblock row (inc10B, B9-2, LLR-6012.1-.3): convert
    calendar-day held/slip counts to working days on `cal`, keeping the 26-cell
    held slot intact."""
    from taskboard import dates, views
    m = _HELD_SPAN.search(line)
    if m:
        d1, d2 = _parse_md(m.group(1), year), _parse_md(m.group(2), year)
        wd = max(0, dates.workdays_between(d1, d2, cal))
        at = m.start()
        padded = line + " " * 26
        new_cell = views.fit(f"{m.group(1)} → {m.group(2)} · held {wd}wd", 26)
        new = padded[:at] + new_cell + padded[at + 26:]
        return _keep_cells(line, new[:len(line) + 26]) if line != line.rstrip() else new.rstrip()
    m = _AFTER_PLAN.search(line)
    if m:
        closed = _parse_md(m.group(2), year)
        end = _parse_md(m.group(5), year)
        slip = max(0, dates.workdays_between(end, closed, cal))
        return _AFTER_PLAN.sub(f"\\g<1>\\g<2>\\g<3>{slip} wd after its plan (\\g<5>)", line)
    if line == "3 roadblocks · 13 days blocked in total":
        total = sum(
            max(0, dates.workdays_between(date(year, m1, d1), date(year, m2, d2), cal))
            for m1, d1, m2, d2 in ((10, 22, 10, 27), (10, 28, 11, 4), (11, 12, 11, 13))
        )
        return f"3 roadblocks · {total} wd blocked in total"
    if "longest: «La imprenta se retrasa 5 días» · 7d · @carla" in line:
        wd = max(0, dates.workdays_between(date(year, 10, 28), date(year, 11, 4), cal))
        return line.replace("· 7d ·", f"· {wd}wd ·")
    return line


def rebase_roadblock_row(line: str, today: date, cal, *, narrow: bool, titles,
                         wide: bool = False) -> str:
    """An OPEN ROADBLOCKS row (LLR-5724.2/.4 amended, LLR-5961.2/.3): the silent follow-up
    cell ` NO FOLLOW-UP · <N>d ` → ` NO FOLLOW-UP · <W>wd `. From 100 columns the cell keeps
    its 31 cells (the word, then ` was <md>` when it fits); below 100 every row's follow-up
    cell grows from 19 to 21 cells and its title gives the 2 (the title re-fitted from its
    full text, one of `titles`)."""
    from taskboard import views
    if not line.startswith(" ▲ ") or "since " not in line:
        return line
    m = re.search(r" NO FOLLOW-UP · (\d+)d ?", line)
    padded = line + " " * 40
    if not narrow:
        if not m:
            return rebase_since_age(line, today, cal, wide=wide)
        n = int(m.group(1))
        word_old = f" NO FOLLOW-UP · {n}d "
        word_new = f" NO FOLLOW-UP · {wd_of(n, today, cal)}wd "
        at = m.start()
        old_cell = padded[at:at + 31]
        was = old_cell[len(word_old):].rstrip()
        cell = word_new if cell_len(word_new) <= 31 else views.fit(word_new, 31)
        if was and cell_len(cell) + cell_len(was) <= 31:
            cell += was
        new = padded[:at] + views.fit(cell, 31) + padded[at + 31:]
        res = _keep_cells(line, new[:len(line) + 40]) if line != line.rstrip() \
            else new.rstrip()
        return rebase_since_age(res, today, cal, wide=wide)
    # below 100 columns: " ▲ " + title(tw) + "  " + owner + "  " + since(22) + "  " + fol(19)
    found = None
    for text in titles:
        for tw in range(1, cell_len(line)):
            seg = views.fit(text, tw)
            if (padded[3:3 + tw] == seg and padded[3 + tw:5 + tw] == "  "
                    and padded[5 + tw] != " "):
                found = (text, tw)
                break
        if found:
            break
    assert found, f"no roadblock title fits this row: {line!r}"
    text, tw = found
    fol_at = padded.index("since ", 3 + tw) + 22 + 2
    old_cell = padded[fol_at:fol_at + 19]
    if old_cell.startswith(" NO FOLLOW-UP · "):
        assert m and m.start() == fol_at, f"a cut count cannot be re-based: {line!r}"
        word = f" NO FOLLOW-UP · {wd_of(int(m.group(1)), today, cal)}wd "
        cell = word if cell_len(word) <= 21 else views.fit(word, 21)
    else:
        cell = old_cell.rstrip()
    new = " ▲ " + views.fit(text, tw - 2) + padded[3 + tw:fol_at] + views.fit(cell, 21)
    res = _keep_cells(line, new) if line != line.rstrip() else new.rstrip()
    return rebase_since_age(res, today, cal, wide=False)


def rebase_rows(rows, today: date, cal, *, width: int, titles=()) -> list[str]:
    """Every rule above applied to each row of a batch-7/8 expected block (a row no rule
    names comes back unchanged)."""
    out = []
    for ln in rows:
        ln = rebase_roadblock_row(ln, today, cal, narrow=width < 100, titles=titles,
                                  wide=width >= 180)
        ln = rebase_lane(ln, today, cal)
        ln = rebase_thread(ln, today, cal)
        if not ln.startswith(" ▲ "):
            ln = rebase_token(ln, today, cal)
        ln = rebase_retro_line(ln, cal, year=today.year)
        out.append(ln)
    return out


def g1_line(text: str, wd: int, width: int) -> str:
    """The notice tray's G1 roadblock head line (LLR-5810.3 amended): `▲ <text>` and
    `<W>wd silent` at the right end, the text clipped in cells to the room left (`tray.clip`,
    LLR-5802.6) — the shipped composition with the amended right end."""
    from taskboard import tray, views
    head, right = "▲ ", f"{wd}wd silent"
    room = width - views.vis(head) - views.vis(right) - 1
    body = tray.clip(text, max(1, room))
    gap = " " * max(1, width - views.vis(head) - views.vis(body) - views.vis(right))
    return head + body + gap + right


_G1 = re.compile(r"^▲ (.*?) +(\d+)d silent$")


def rebase_g1(line: str, today: date, cal) -> str:
    """A notice tray G1 head line (LLR-5810.3 amended): `▲ <text> … <N>d silent` →
    `g1_line(<text>, <W>, <width>)`, the width kept. The painted text stands for the whole
    one: `<W>wd silent` is never shorter than `<N>d silent`, so the room only shrinks, and a
    text already cut with `…` cuts again on the same first cells."""
    m = _G1.match(line)
    if not m:
        return line
    return g1_line(m.group(1), wd_of(int(m.group(2)), today, cal), cell_len(line))


def rebase_tray(value, today: date, cal):
    """`rebase_g1` over every string of a batch-8 expected value (lists, tuples and dicts
    walked; every other value as it is)."""
    if isinstance(value, str):
        return rebase_g1(value, today, cal)
    if isinstance(value, list):
        return [rebase_tray(v, today, cal) for v in value]
    if isinstance(value, tuple):
        return tuple(rebase_tray(v, today, cal) for v in value)
    if isinstance(value, dict):
        return {k: rebase_tray(v, today, cal) for k, v in value.items()}
    return value


def settings_calendar(settings: dict):
    """`models.board_calendar` of a board holding `settings` (a fixture's own settings)."""
    from taskboard import models
    return models.board_calendar(models.Board([], [], Path("unused.json"), settings))


_SIZE = re.compile(r"^(\d+)x\d+$|^row_(\d+)$")


def rebase_stage(value, path, today: date, cal, titles, width: int | None = None):
    """`rebase_rows` over every string of a batch-7 expected value (lists and dicts walked),
    the frame width read from the path (`<W>x<H>` or `row_<W>`, the nearest one); an OPEN
    ROADBLOCKS row with no width to read fails loud."""
    for key in path:
        m = _SIZE.match(str(key))
        if m:
            width = int(next(g for g in m.groups() if g))
    if isinstance(value, str):
        if value.startswith(" ▲ ") and "since " in value:
            assert width is not None, f"no frame width for {value!r}"
        return rebase_rows([value], today, cal, width=width or 0, titles=titles)[0]
    if isinstance(value, list):
        return [rebase_stage(v, (), today, cal, titles, width) for v in value]
    if isinstance(value, tuple):
        return tuple(rebase_stage(v, (), today, cal, titles, width) for v in value)
    if isinstance(value, dict):
        return {k: rebase_stage(v, (k,), today, cal, titles, width) for k, v in value.items()}
    return value


def rebase_tokens(value, today: date, cal):
    """`rebase_token` over every string of a batch-7 present/deck expected value (lists,
    tuples and dicts walked): `NO FOLLOW-UP · <N>d` → `NO FOLLOW-UP · <W>wd` (LLR-5735.3
    amended), a padded row kept at its width."""
    if isinstance(value, str):
        return rebase_token(value, today, cal)
    if isinstance(value, list):
        return [rebase_tokens(v, today, cal) for v in value]
    if isinstance(value, tuple):
        return tuple(rebase_tokens(v, today, cal) for v in value)
    if isinstance(value, dict):
        return {k: rebase_tokens(v, today, cal) for k, v in value.items()}
    return value
