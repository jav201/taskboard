"""Inc A1 — the performance floor: the idle board, the frozen tick, the resting
pointer and the bounded row memo (HLR-5001..5008, LLR-5001.1 .. LLR-5008.2).

Every seam is reached INSIDE a test body (`importlib.import_module` + `getattr`),
so this file collects on the base tree and each node fails RED on its own: a
missing `_STRIP_CACHE_MAX` or `_RENDER_TICK` is an assertion failure of the one
test that needs it, never an import error of the file.

Expected values are computed here, never typed: widths come from `views.vis`,
packet columns and today-rule glyphs are read out of the text the product
painted, and the "byte-identical to base" oracle is the same render run with the
memo cold (base `_strip`/`_pad` measured every row from scratch).
"""
from __future__ import annotations

import importlib
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

TODAY = date(2026, 7, 24)
PHASES = ["Backlog", "Doing", "Done"]
SIZE = (118, 31)
VIEW_KEYS = {"1": "swimlanes", "2": "agenda", "3": "gantt", "4": "kanban",
             "5": "focus", "6": "chainmap", "7": "flow", "8": "standup",
             "9": "people", "0": "setup"}

# LLR-5008.2's eight titles, in the order the requirement lists them.
HOSTILE = [
    "a]b[/]",
    "[@click=app.quit]x",
    "\\",
    "x\\",
    "a\\[b]",
    "日本語のタイトル",
    "ctl\x07char",
    "L" * 10000,
]
# The control bytes the renderer drops (C0 except tab/newline, DEL, C1): the
# product's own door (`models.strip_controls`) and rich's parse both remove them,
# so the literal-holding clause cannot hold for that arm — see TC-5172.
_CONTROL = {chr(c) for c in range(0x100)
            if (c < 0x20 and chr(c) not in "\t\n") or 0x7F <= c <= 0x9F}


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


# --------------------------------------------------------------------------- #
# seams — reached lazily, never imported at module level
# --------------------------------------------------------------------------- #
def _app_mod():
    return importlib.import_module("taskboard.app")


def _views():
    return importlib.import_module("taskboard.views")


def _models():
    return importlib.import_module("taskboard.models")


@pytest.fixture
def frozen(monkeypatch):
    """The board's own today, in every module that reads the clock."""
    for mod in (_views(), _app_mod(), _models()):
        monkeypatch.setattr(mod, "date", _Today)


def _board(path: Path, *, title: str = "shipping", tasks: int = 3):
    """A board with an in-progress long-reach task (the flow packet), a task
    carrying a URL (a link region) and a backlog task — never saved by itself."""
    models = _models()
    project = models.Project(
        name="Atlas", color="amber", id="p1",
        start_date=(TODAY - timedelta(days=3)).isoformat(),
        due_date=(TODAY + timedelta(days=21)).isoformat())
    made = [models.Task(
        title=title, project_id="p1", phase="Doing", id="t1",
        start_date=(TODAY - timedelta(days=2)).isoformat(),
        due_date=(TODAY + timedelta(days=16)).isoformat())]
    if tasks >= 2:
        made.append(models.Task(
            title="linked", project_id="p1", phase="Doing", id="t2",
            start_date=(TODAY - timedelta(days=1)).isoformat(),
            due_date=(TODAY + timedelta(days=9)).isoformat(),
            urls=["https://example.org/x"]))
    if tasks >= 3:
        made.append(models.Task(
            title="later", project_id="p1", phase="Backlog", id="t3",
            start_date=TODAY.isoformat(),
            due_date=(TODAY + timedelta(days=14)).isoformat()))
    return models.Board([project], made, Path(path), phases=PHASES)


def _open_app(tmp_path, board):
    """The product's app on a board file under `tmp_path`."""
    board.path = Path(tmp_path / "board.json")
    board.save()
    return _app_mod().TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def _rows(widget) -> list[str]:
    """The text the widget paints, one string per row."""
    return str(widget.render()).split("\n")


def _painted(board) -> list[tuple]:
    """Every painted line of the board as (text, style) segments — what a repaint
    would change."""
    out = []
    for y in range(board.size.height):
        out.append(tuple((seg.text, seg.style) for seg in board.render_line(y)))
    return out


def _tick_timer(app):
    """The app's single 1 s interval, asserted to be armed on `_tick` — the
    product route the fired ticks stand in for."""
    timers = [t for t in list(app._timers)
              if getattr(t, "_callback", None) == app._tick]
    assert timers, "the app armed no 1 s interval on TaskboardApp._tick"
    for timer in timers:
        timer.stop()          # the test fires the ticks itself, deterministically
    return timers[0]


def _render_probe(monkeypatch):
    """Count and record every `render_view` the app makes (its own call site)."""
    app_mod = _app_mod()
    real = app_mod.render_view
    calls = []

    def probe(*args, **kwargs):
        out = real(*args, **kwargs)
        calls.append({"args": args, "kwargs": dict(kwargs), "out": out})
        return out

    monkeypatch.setattr(app_mod, "render_view", probe)
    return calls


def _paint_probe(monkeypatch):
    """Count the board's repaints: lines painted and repaint requests."""
    board_cls = _app_mod().BoardView
    counts = {"render_line": 0, "refresh": 0}
    real_line, real_refresh = board_cls.render_line, board_cls.refresh

    def line(self, y):
        counts["render_line"] += 1
        return real_line(self, y)

    def refresh(self, *args, **kwargs):
        counts["refresh"] += 1
        return real_refresh(self, *args, **kwargs)

    monkeypatch.setattr(board_cls, "render_line", line)
    monkeypatch.setattr(board_cls, "refresh", refresh)
    return counts


def _quiet_presence(monkeypatch):
    """No presence marker is written or renewed while a test fires ticks."""
    app_mod = _app_mod()
    monkeypatch.setattr(app_mod, "renew", lambda marker: True)
    monkeypatch.setattr(app_mod, "announce", lambda path, now: None)


def _packet_cells(rows) -> list[tuple[int, int]]:
    """(row, column) of every `▬` flow packet painted in the frame."""
    return [(i, r.index("▬")) for i, r in enumerate(rows) if "▬" in r]


def _moves(app, key: str) -> bool:
    """Would `key` move the selection? Read from the app's own navigation model,
    which is the only thing that knows what the cursor can reach."""
    cols = app._nav_columns()
    col = next((c for c in cols if app.selected_task_id in c), None)
    if col is None:
        return True                        # nothing located: the key re-selects
    step = 1 if key in ("down", "j") else -1
    return 0 <= col.index(app.selected_task_id) + step < len(col)


async def _step_into_range(pilot, app, key: str) -> None:
    """A cursor key at the end of its column is a no-op by design, so step back
    first: the measured press must be one that really moves."""
    if not _moves(app, key):
        await pilot.press("up" if key in ("down", "j") else "down")
        await pilot.pause()
    assert _moves(app, key), f"the cursor cannot move with {key!r}"


def _rule_glyphs(rows, views) -> list[tuple[int, int, str]]:
    """(row, column, glyph) of every lanes today-rule glyph painted in the frame."""
    phases = set(views.RULE_PHASES)
    return [(i, c, ch) for i, r in enumerate(rows) for c, ch in enumerate(r)
            if ch in phases]


def _frame_bytes(text) -> tuple:
    """A rendered frame as comparable bytes: its plain text and its styled spans."""
    return (text.plain, tuple(text.spans))


def _holds_title(rows, title) -> bool:
    """The frame draws the title whole, or its own `…` cut — literal text."""
    return any(title in r for r in rows) or _cut_prefix(rows, title) > 0


def _cut_prefix(rows, title) -> int:
    """The longest prefix of `title` the frame draws before its `…` cut."""
    best = 0
    for r in rows:
        for k in range(min(len(title), 400), 0, -1):
            if title[:k] + "…" in r:
                best = max(best, k)
                break
    return best


# --------------------------------------------------------------------------- #
# the row-measurement memo, discovered by shape and never by name
# --------------------------------------------------------------------------- #
class _Memo:
    """One bounded memo of `taskboard.views`, whatever shape it has."""

    def __init__(self, name, obj):
        self.name, self.obj = name, obj
        self.lru = hasattr(obj, "cache_info")

    def clear(self):
        if self.lru:
            self.obj.cache_clear()
        else:
            self.obj.clear()

    def size(self) -> int:
        return self.obj.cache_info().currsize if self.lru else len(self.obj)

    def misses(self):
        return self.obj.cache_info().misses if self.lru else None

    def cached(self, row):
        """Was `row` already in the memo before the call under test?"""
        return self.obj.cache_info().misses if self.lru else row in self.obj

    def missed(self, before, row) -> bool:
        """Did the call that started from `before` recompute (a cache miss)?"""
        if self.lru:
            return self.obj.cache_info().misses > before
        return not before


def _fed_memos(views, probe_row: str) -> dict[str, _Memo]:
    """The memos that actually receive a measured row — found by feeding one row
    and watching what grows, never by name. Nothing else in the module is
    touched: an unrelated module-level mapping is never cleared."""
    candidates = {}
    for name, obj in list(vars(views).items()):
        if callable(obj) and hasattr(obj, "cache_info") and hasattr(obj, "cache_clear"):
            candidates[name] = _Memo(name, obj)      # an lru wrapper: a cache
        elif isinstance(obj, dict):
            candidates[name] = _Memo(name, obj)
    for memo in candidates.values():
        if memo.lru:
            memo.clear()
    before = {n: m.size() for n, m in candidates.items()}
    _feed(views, probe_row)
    fed = {}
    for name, memo in candidates.items():
        if memo.lru:
            if memo.size() > before[name]:
                fed[name] = memo
        elif probe_row in memo.obj:
            fed[name] = memo
    return fed


def _row(i: int) -> str:
    """A distinct composed markup row, its width varying with `i`."""
    return f"[#c0ffee]row {i:05d}{'x' * (i % 7)}[/]"


def _feed(views, row: str, width: int = 40) -> None:
    """Measure one row through both row-measurement entry points."""
    views._strip(row)
    views._pad(row, width)


# --------------------------------------------------------------------------- #
# HLR-5001 — the tick still drives the clock
# --------------------------------------------------------------------------- #
async def test_TC_5101_the_tick_updates_the_ribbon_clock_once(tmp_path, monkeypatch, frozen):
    """TC-5101 (LLR-5001.1, HLR-5001). 60 fired ticks → 60 `Ribbon.update_clock`
    calls, and the ribbon's painted text across two consecutive ticks differs
    only in its `HH:MM:SS` field (count, first sample, second sample — 3/3).

    The clock is frozen so two consecutive ticks are one second apart; the ribbon
    reads `datetime` from its own module, which is the seam the app's tick calls.
    """
    app_mod, ribbon_mod = _app_mod(), importlib.import_module("taskboard.ribbon")
    _quiet_presence(monkeypatch)
    start = datetime(2026, 7, 24, 9, 5, 10)

    class _Clock:
        def __init__(self):
            self.seconds = 0

        def now(self, tz=None):
            at = start + timedelta(seconds=self.seconds)
            if tz is None:
                self.seconds += 1
                return at
            return at.replace(tzinfo=tz)

    monkeypatch.setattr(ribbon_mod, "datetime", _Clock())
    calls = []
    real_update = ribbon_mod.Ribbon.update_clock

    def spy(self, now=None):
        out = real_update(self, now)
        calls.append(out)
        return out

    monkeypatch.setattr(ribbon_mod.Ribbon, "update_clock", spy)

    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        ribbon = app.query_one("#ribbon")
        calls.clear()
        samples = []
        for i in range(60):
            app._tick()
            if i < 2:
                await pilot.pause()
                samples.append(str(ribbon.render()))
        assert len(calls) == 60, f"60 fired ticks → {len(calls)} update_clock calls"

    clock = re.compile(r"\d{2}:\d{2}:\d{2}")
    first, second = samples
    found_first, found_second = clock.findall(first), clock.findall(second)
    assert len(found_first) == 1 and len(found_second) == 1, (first, second)
    assert found_first[0] != found_second[0], (first, second)
    assert clock.sub("<clock>", first) == clock.sub("<clock>", second), (first, second)


# --------------------------------------------------------------------------- #
# HLR-5002 — the tick still renews presence
# --------------------------------------------------------------------------- #
async def test_TC_5111_presence_is_renewed_on_every_thirtieth_tick(tmp_path, monkeypatch, frozen):
    """TC-5111 (LLR-5002.1, HLR-5002). With a presence marker set and `renew`
    reporting it gone, 60 ticks renew it exactly twice — at ticks 30 and 60 — and
    with no marker set, 60 ticks renew nothing (2/2)."""
    app_mod = _app_mod()
    announced, renewed = [], []

    def renew(marker):
        renewed.append(marker)
        return False                       # the marker went: the gate must renew

    def announce(path, now):
        announced.append(app._tick_n)
        return Path(tmp_path / f"marker-{len(announced)}.json")

    monkeypatch.setattr(app_mod, "renew", renew)
    monkeypatch.setattr(app_mod, "announce", announce)

    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)

        app._tick_n, app._presence = 0, Path(tmp_path / "mine.json")
        announced.clear()
        for _ in range(60):
            app._tick()
        assert announced == [30, 60], f"announce ran at ticks {announced}"

        app._tick_n, app._presence = 0, None
        announced.clear()
        renewed.clear()
        for _ in range(60):
            app._tick()
        assert announced == [], f"announce ran with no marker at ticks {announced}"
        assert renewed == [], f"renew ran with no marker: {renewed}"


# --------------------------------------------------------------------------- #
# HLR-5003 — the idle floor
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("key,mode", [("3", "gantt"), ("1", "swimlanes")])
async def test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes(
        tmp_path, monkeypatch, frozen, key, mode):
    """AT-5001 (pilot, gantt then lanes). TC-5121 (LLR-5003.1, gantt) and TC-5122 (LLR-5003.2, lanes): 60 fired
    ticks leave the board renderer uncalled and the painted board text
    byte-identical (count, bytes — 2/2)."""
    _quiet_presence(monkeypatch)
    calls = _render_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        await pilot.press(key)
        await pilot.pause()
        assert app.view_mode == mode
        board = app.query_one("#board")
        before, renders = _rows(board), len(calls)
        for _ in range(60):
            app._tick()
        await pilot.pause()
        assert len(calls) - renders == 0, (
            f"{len(calls) - renders} board renders on 60 ticks of the {mode} view")
        assert _rows(board) == before, f"the {mode} board repainted on the tick"


async def test_TC_5123_each_selection_key_renders_exactly_once(tmp_path, monkeypatch, frozen):
    """TC-5123 (LLR-5003.3, HLR-5003): three keys that move the selection
    (`↓`, `↑`, `j`) each invoke the board renderer exactly once (3/3)."""
    _quiet_presence(monkeypatch)
    calls = _render_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        await pilot.press("3")
        await pilot.pause()
        for key in ("down", "up", "j"):
            await _step_into_range(pilot, app, key)
            before = len(calls)
            await pilot.press(key)
            await pilot.pause()
            assert len(calls) - before == 1, (
                f"key {key!r} made {len(calls) - before} board renders")


async def test_TC_5124_the_tick_renders_once_when_the_date_changes(tmp_path, monkeypatch, frozen):
    """TC-5124 (LLR-5003.4, HLR-5003): the tick whose calendar date differs from
    the date of the last board render invokes the board renderer exactly once,
    and the later ticks of that same date invoke it zero times (2/2). The date
    the renderers read is `views.date.today()`; `_tick` and `refresh_view` read
    `app.date.today()` — both patched to one rolling clock, the seam the test
    steps across midnight."""
    _quiet_presence(monkeypatch)
    views, app_mod = _views(), _app_mod()

    class _Clock(date):
        today_value = TODAY

        @classmethod
        def today(cls):
            return cls.today_value

    monkeypatch.setattr(views, "date", _Clock)
    monkeypatch.setattr(app_mod, "date", _Clock)

    calls = _render_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        await pilot.press("3")
        await pilot.pause()
        assert app.view_mode == "gantt"
        renders = len(calls)

        for _ in range(60):                 # the same date: the idle floor holds
            app._tick()
        await pilot.pause()
        assert len(calls) - renders == 0, (
            f"{len(calls) - renders} board renders on 60 same-date ticks")

        _Clock.today_value = TODAY + timedelta(days=1)   # midnight passes
        app._tick()
        await pilot.pause()
        assert len(calls) - renders == 1, (
            f"{len(calls) - renders} board renders on the first tick after the date change")

        for _ in range(60):                 # later ticks of the new date: nothing
            app._tick()
        await pilot.pause()
        assert len(calls) - renders == 1, (
            f"{len(calls) - renders} board renders across the date change and its later ticks")


# --------------------------------------------------------------------------- #
# HLR-5004 — the frozen tick
# --------------------------------------------------------------------------- #
async def test_TC_5131_every_render_receives_the_same_tick(tmp_path, monkeypatch, frozen):
    """TC-5131 (LLR-5004.1, HLR-5004): the render at start and the render after
    five fired ticks and a key carry the same `tick` kwarg, and that value is the
    named frozen constant `_RENDER_TICK` (R-A1-1: 0) — 2/2."""
    _quiet_presence(monkeypatch)
    app_mod = _app_mod()
    calls = _render_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        await pilot.press("3")
        await pilot.pause()
        assert calls, "the app rendered no board at start"
        first = calls[-1]["kwargs"]["tick"]
        for _ in range(5):
            app._tick()
        await _step_into_range(pilot, app, "down")
        before = len(calls)
        await pilot.press("down")
        await pilot.pause()
        assert len(calls) > before, "the key rendered no board"
        second = calls[-1]["kwargs"]["tick"]
        assert second == first, f"the tick moved between renders: {first} → {second}"
        assert hasattr(app_mod, "_RENDER_TICK"), (
            "the app module names no frozen _RENDER_TICK")
        assert second == app_mod._RENDER_TICK == 0, (
            f"the frozen tick is {second!r}, not the pinned _RENDER_TICK = 0")


async def test_TC_5132_the_packet_and_the_today_rule_do_not_move(tmp_path, monkeypatch, frozen):
    """AT-5002 (pilot, keys). TC-5132 (LLR-5004.2, HLR-5004): five key-driven refreshes interleaved with
    fired ticks leave the gantt's `▬` packet columns and the lanes today-rule
    glyph exactly where the first render put them (5/5)."""
    _quiet_presence(monkeypatch)
    views = _views()
    calls = _render_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    keys = ["down", "up", "j", "up", "down"]
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        board = app.query_one("#board")

        await pilot.press("3")
        await pilot.pause()
        packets = []
        for i, key in enumerate(keys):
            for _ in range(3):
                app._tick()
            await _step_into_range(pilot, app, key)
            before = len(calls)
            await pilot.press(key)
            await pilot.pause()
            assert len(calls) > before, f"refresh {i} rendered nothing"
            packets.append(_packet_cells(_rows(board)))
        assert packets[0], "the board painted no flow packet to compare"
        assert all(p == packets[0] for p in packets), (
            f"the packet columns moved across refreshes: {packets}")

        await pilot.press("1")
        await pilot.pause()
        await pilot.press("tab")            # grid → waves: the lanes today rule
        await pilot.pause()
        assert app.lanes_presentation == "waves"
        rules = []
        for i, key in enumerate(keys):
            for _ in range(3):
                app._tick()
            await _step_into_range(pilot, app, key)
            before = len(calls)
            await pilot.press(key)
            await pilot.pause()
            assert len(calls) > before, f"lanes refresh {i} rendered nothing"
            rules.append(_rule_glyphs(_rows(board), views))
        assert rules[0], "the lanes frame painted no today-rule glyph to compare"
        assert all(r == rules[0] for r in rules), (
            f"the today-rule glyph moved across refreshes: {rules}")


# --------------------------------------------------------------------------- #
# HLR-5005 — the pointer rests
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("key,mode", [("3", "gantt"), ("1", "swimlanes"), ("4", "kanban")])
async def test_TC_5141_the_pointer_neither_repaints_nor_highlights(tmp_path, monkeypatch, frozen, key, mode):
    """AT-5003 (pilot, pointer sweep). TC-5141 (LLR-5005.1, HLR-5005): the mounted board has `auto_links` off; a
    sweep of pointer moves across the board's spans — over a task's link region
    included — paints nothing on the gantt, the lanes and the kanban: no board
    repaint, no link highlight, the painted lines unchanged (flag, repaint
    count, no highlight — 3/3, on each of the three views)."""
    _quiet_presence(monkeypatch)
    counts = _paint_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        await pilot.press(key)              # the task title is a link in each view
        await pilot.pause()
        board = app.query_one("#board")
        assert app.view_mode == mode, f"key {key} left {app.view_mode}"
        assert board.auto_links is False, "the board still tracks links"

        rows = _rows(board)
        title = "linked"
        row_i = next(i for i, r in enumerate(rows) if title in r)
        col_i = rows[row_i].index(title)
        before_paint, before_counts = _painted(board), dict(counts)

        landed, over_link = [], []
        sweep = [(col_i, row_i)] + [(x, row_i) for x in range(0, 100, 9)]
        for x, y in sweep:
            landed.append(await pilot.hover(board, offset=(x, y)))
            over_link.append(board.hover_style.link_id)
        await pilot.pause()

        assert all(landed), f"the sweep left the board: {landed}"
        assert any(over_link), "the sweep never crossed a link region"
        assert {k: counts[k] - before_counts[k] for k in counts} == {
            "render_line": 0, "refresh": 0}, (
            f"the pointer repainted the board: {counts} vs {before_counts}")
        assert board.highlight_link_id == "", (
            f"a link region was highlighted: {board.highlight_link_id!r}")
        assert _painted(board) == before_paint, "the pointer changed what is painted"


# --------------------------------------------------------------------------- #
# HLR-5006 — no drag selection
# --------------------------------------------------------------------------- #
async def test_TC_5151_a_drag_selects_nothing(tmp_path, monkeypatch, frozen):
    """AT-5003 (pilot, press-drag-release). TC-5151 (LLR-5006.1, HLR-5006): the mounted board has `ALLOW_SELECT` off;
    mouse-down, drag and mouse-up across the board leave no selection and paint
    no reverse video (flag, no selection state, nothing painted — 3/3).

    Textual 8.2.8 posts `events.TextSelected` on EVERY mouse-up, with or without
    a selection, so "no Selected event posted" cannot be asserted as written; the
    product observable it stands for — no selection state, nothing painted — is
    what this test holds."""
    _quiet_presence(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        await pilot.press("4")
        await pilot.pause()
        board = app.query_one("#board")
        assert board.ALLOW_SELECT is False, "the board still allows drag selection"

        before = _painted(board)
        # Non-card drag across empty Kanban canvas selects no text and repaints nothing
        assert _views().hit_at(app._hit_map, 2, 10) is None
        await pilot.mouse_down(board, offset=(2, 10))
        for x in range(6, 60, 6):
            await pilot.hover(board, offset=(x, 10))
        await pilot.mouse_up(board, offset=(60, 10))
        await pilot.pause()

        assert app.screen._select_state is None, (
            f"the drag left a selection: {app.screen._select_state}")
        assert app.screen._selecting is False
        assert _painted(board) == before, "the drag painted a selection"

        # Card drag on (2, 5) -> (60, 5) also selects no text and never repaints board before drop (Batch 14 inc14c, E3 F-2)
        await pilot.mouse_down(board, offset=(2, 5))
        for x in range(6, 60, 6):
            await pilot.hover(board, offset=(x, 5))
        await pilot.pause()
        assert board.ALLOW_SELECT is False
        assert app.screen._select_state is None
        assert app.screen._selecting is False
        assert _painted(board) == before, "card drag painted board before release"
        await pilot.mouse_up(board, offset=(60, 5))
        await pilot.pause()
        assert app.screen._select_state is None
        assert app.screen._selecting is False


# --------------------------------------------------------------------------- #
# HLR-5007 — the memo is bounded
# --------------------------------------------------------------------------- #
def test_TC_5161_the_row_memo_never_grows_past_the_bound():
    """AT-5004 (bound). TC-5161 (LLR-5007.1, HLR-5007): `_STRIP_CACHE_MAX` is the named bound
    (1024); three batches of distinct rows, 2700 in all, never leave a
    row-measurement memo holding more than the bound (3/3)."""
    views = _views()
    assert hasattr(views, "_STRIP_CACHE_MAX"), "views names no _STRIP_CACHE_MAX"
    bound = views._STRIP_CACHE_MAX
    assert bound == 1024, f"the bound is {bound!r}, not 1024"

    memos = _fed_memos(views, _row(0))
    assert memos, "no row-measurement memo exists: nothing bounds the measurement"
    for memo in memos.values():
        memo.clear()

    for batch in range(3):
        for i in range(batch * 900, (batch + 1) * 900):
            _feed(views, _row(i))
        for name, memo in memos.items():
            assert 0 < memo.size() <= bound, (
                f"batch {batch + 1}: memo {name} holds {memo.size()} entries, "
                f"bound {bound}")


def test_TC_5162_the_row_memo_evicts_the_least_recently_used():
    """TC-5162 (LLR-5007.2, HLR-5007): fill every row-measurement memo to the
    bound, re-measure the oldest entry, then measure one new row — the re-touched
    entry is still cached, the next-oldest is the one evicted, and the memo stays
    within the bound (3/3)."""
    views = _views()
    bound = getattr(views, "_STRIP_CACHE_MAX", None)
    assert bound == 1024, f"the bound is {bound!r}, not 1024"

    fed = _fed_memos(views, _row(0))
    assert fed, "no row-measurement memo exists: eviction cannot be observed"
    for memo in fed.values():
        memo.clear()
    for i in range(bound):
        _feed(views, _row(i))
    for name, memo in fed.items():
        assert memo.size() == bound, f"memo {name} holds {memo.size()}, not {bound}"

    def measure(row: str) -> set[str]:
        """The memos that had to recompute `row`."""
        before = {n: m.cached(row) for n, m in fed.items()}
        _feed(views, row)
        return {n for n, m in fed.items() if m.missed(before[n], row)}

    assert measure(_row(0)) == set(), "the re-touched oldest entry was evicted"
    assert measure(_row(bound)) == set(fed), "the new row was not measured afresh"
    assert measure(_row(1)) == set(fed), (
        "the next-oldest entry was not the one evicted (FIFO or unbounded, not LRU)")
    for name, memo in fed.items():
        assert memo.size() <= bound, f"memo {name} grew to {memo.size()}"


# --------------------------------------------------------------------------- #
# HLR-5008 — byte-identical output
# --------------------------------------------------------------------------- #
def test_TC_5171_pad_is_byte_identical_to_the_unmemoized_pad():
    """TC-5171 (LLR-5008.1, HLR-5008): for a corpus of rows the product itself
    composes, the memoized `_pad` returns exactly what base's `_pad` returned —
    `markup + " " * max(0, width - vis(_strip(markup)))` — and every padded row
    measures exactly the width it was given, at three widths (3/3)."""
    views = _views()
    board = _board(Path("never-written.json"))
    lines, *_ = views._gantt_frame(board, False, "t1", TODAY, 48, 24)
    cards = [row for task in board.tasks
             for row in views.kanban_card(task, board, 24, task.id == "t1", today=TODAY)]
    corpus = list(lines) + cards + [views.header("GANTT", "3 open", 48),
                                    views.c("x", "bright"), "[bold]x[/bold]"]
    widths = (48, 68, 96)
    corpus = [row for row in corpus if views.vis(views._strip(row)) <= min(widths)]
    assert len(corpus) >= 10, f"the corpus is too small to mean anything: {len(corpus)}"

    for width in widths:
        for row in corpus:
            padded = views._pad(row, width)
            base = row + " " * max(0, width - views.vis(views._strip(row)))
            assert padded == base, f"_pad({row!r}, {width}) left base's row"
            assert views.vis(views._strip(padded)) == width, (
                f"_pad({row!r}, {width}) measures "
                f"{views.vis(views._strip(padded))} cells")


@pytest.mark.parametrize("title", HOSTILE)
def test_TC_5172_hostile_titles_stay_literal_and_exact_width(title):
    """TC-5172 (LLR-5008.2, HLR-5008): each hostile title, measured through the
    memo and rendered, raises nothing, leaves every row exactly the view width,
    is drawn as literal text (or its own `…` cut) and renders byte-identical to
    the same frame with the memo cold — base's behaviour (8/8)."""
    views = _views()
    from rich.cells import cell_len

    width = 118
    board = _board(Path("never-written.json"), title=title, tasks=1)
    memos = _fed_memos(views, _row(0))
    for memo in memos.values():
        memo.clear()

    frames = []
    for mode in ("gantt", "kanban"):
        warm = views.render_view(mode, board, False, "t1", today=TODAY, width=width,
                                 height=24, line_map={}, tick=0)
        frames.append(warm)
    if memos:
        # on a tree with no memo there is nothing to prove; with one, the render
        # must have measured through it or the comparison below proves nothing
        assert any(memo.size() > 0 for memo in memos.values()), (
            "the render measured no row through the memo: the comparison below "
            "would prove nothing")
    for memo in memos.values():          # cold again: base measured every row
        memo.clear()
    for mode, warm in zip(("gantt", "kanban"), frames):
        cold = views.render_view(mode, board, False, "t1", today=TODAY, width=width,
                                 height=24, line_map={}, tick=0)
        assert _frame_bytes(warm) == _frame_bytes(cold), (
            f"{mode}: the memo changed the frame of {title[:20]!r}")

    for mode, frame in zip(("gantt", "kanban"), frames):
        rows = frame.plain.split("\n")
        bad = [(i, cell_len(r)) for i, r in enumerate(rows)
               if r.strip() and cell_len(r) != width]
        assert not bad, f"{mode} with {title[:20]!r}: rows {bad[:4]} left {width} cells"
        # the title is drawn whole, or its own `…` cut; a control byte is dropped
        # by the product's doors, so that arm is checked on its sanitised form.
        sanitised = "".join(ch for ch in title if ch not in _CONTROL)
        assert _holds_title(rows, title) or _holds_title(rows, sanitised), (
            f"{mode} with {title[:20]!r} did not draw the title literally")
        if not any(title in r for r in rows):
            # the cut form must be the title's, not any row's stray `…`
            assert _cut_prefix(rows, "Z" * 500) == 0, (
                f"{mode}: the cut matcher is not specific to the title")


# --------------------------------------------------------------------------- #
# AT-5005 — the memos do not change the frame
# --------------------------------------------------------------------------- #
async def test_AT_5005_every_view_frame_equals_the_memo_bypassed_frame(tmp_path, monkeypatch, frozen):
    """AT-5005 (HLR-5008, partial): for every view the app renders, the frame
    rendered with the row-measurement memos bypassed (`_strip`/`_pad_width`
    `__wrapped__` — base measured every row from scratch) is byte-identical to
    the frame rendered with the memos warm (rendered twice, the second kept),
    plain and markup.

    The only render-path change incA1 makes is the two memos, so base-identity
    is the cold frame; a memo that returns a wrong width (e.g. keyed on
    `len(markup)` alone) reds this on the view whose row it mismeasures. A
    tick-0 self-comparison is vacuous (the frozen `_RENDER_TICK` forces the
    oracle to equal the recorded call), and a frozen `2050ec4` oracle is
    rejected — incA2 changes three frames on purpose — so base byte-identity
    across the batch rests on this test plus the pre-existing golden-frame and
    width-law suites (R-E5-1)."""
    _quiet_presence(monkeypatch)
    views = _views()
    strip_memo, pad_memo = views._strip, views._pad_width
    assert hasattr(strip_memo, "__wrapped__") and hasattr(pad_memo, "__wrapped__"), (
        "the memos expose no __wrapped__: the bypass seam is gone")
    calls = _render_probe(monkeypatch)
    app = _open_app(tmp_path, _board(tmp_path))
    problems = []
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        _tick_timer(app)
        for key, mode in VIEW_KEYS.items():
            await pilot.press(key)
            await pilot.pause()
            assert app.view_mode == mode, f"key {key} left {app.view_mode}"
            # cold: the memos bypassed — base measured every row from scratch
            monkeypatch.setattr(views, "_strip", strip_memo.__wrapped__)
            monkeypatch.setattr(views, "_pad_width", pad_memo.__wrapped__)
            before = len(calls)
            await pilot.press(key)
            await pilot.pause()
            assert len(calls) > before, f"the {mode} view rendered nothing (cold)"
            cold = calls[-1]["out"]
            # warm: the memos restored, rendered twice, the second kept
            monkeypatch.setattr(views, "_strip", strip_memo)
            monkeypatch.setattr(views, "_pad_width", pad_memo)
            for _ in range(2):
                before = len(calls)
                await pilot.press(key)
                await pilot.pause()
                assert len(calls) > before, f"the {mode} view rendered nothing (warm)"
            warm = calls[-1]["out"]
            if _frame_bytes(cold) != _frame_bytes(warm):
                problems.append(f"{mode}: the memos changed the frame")
    assert not problems, "views whose memos changed the frame:\n" + "\n".join(problems)
