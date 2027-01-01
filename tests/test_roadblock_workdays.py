"""incR0b (batch 2026-12-18-batch-02 · US-5960, R-OWN-9-2, R-E3-B9-3): a roadblock's days
without follow-up in working days on its own board's calendar — HLR-5960 (the notice tray,
AT-5960, TC-7060..TC-7067) and HLR-5961 (the stage gantt and the LOG blocks, AT-5961,
TC-7068..TC-7073).

Why it matters: the owner chose «Hábiles en ambos». A roadblock silent since Friday is not
"3 days" late on Monday: the weekend is nobody's fault. The postmortem and the Plan already
count working days; the tray and the stage gantt counted calendar days, so the same roadblock
read `6d` in one place and `4wd` in another. One unit everywhere, on the board that holds the
roadblock (its holidays, not the open board's), counted arithmetically so a garbage year-1
date cannot freeze the tray. Which roadblocks are silent does not change — only the number.

Every expected value is read from `incR0b/examples/examples.json` (`wd`, `tray`, `stage`)
or computed through the shipped per-day reference `dates.workdays_between` (every `wd.*`
example equals it). The boards are batch 8's tray boards (`tray_fixture`) and batch 7's
stage gantt boards (`stage_gantt_fixture`), as the examples' script drew them. The new seams
(`views.silent_wd`, `LiveRow.silent_wd`) are reached lazily (`need`) inside each test.
"""
from __future__ import annotations

import copy
import json
import re
import time
from datetime import date, timedelta
from pathlib import Path

import pytest
from rich.text import Text

import stage_gantt_fixture as sg
import tray_fixture as tf
from r0b_fixture import (INC, STAGE_TODAY, TODAY, calendar_of, ex as _r0b_ex, freeze, need,  # noqa: F401
                         no_clipboard, painted, press, rebase_rows, rebase_since_age,
                         rebase_token, settings_calendar, settle)

ST = STAGE_TODAY
_SIZE_RE = re.compile(r"^(\d+)x\d+$")


def ex(*path):
    """`r0b_fixture.ex` with inc10B's `since <wmd> · <W>wd` open-age re-baseline
    (`B9-2`, `LLR-6010.1`) applied to `stage.*_after` rows."""
    val = _r0b_ex(*path)
    if not path or path[0] != "stage" or len(path) < 2 or not str(path[1]).endswith("_after"):
        return val
    cal = settings_calendar(sg._settings())

    def walk(node, width: int | None):
        if isinstance(node, str):
            return rebase_since_age(node, ST, cal, wide=(width or 0) >= 180)
        if isinstance(node, list):
            return [walk(x, width) for x in node]
        if isinstance(node, dict):
            out = {}
            for k, v in node.items():
                m = _SIZE_RE.match(str(k))
                out[k] = walk(v, int(m.group(1)) if m else width)
            return out
        return node

    width = None
    for part in path:
        m = _SIZE_RE.match(str(part))
        if m:
            width = int(m.group(1))
    return walk(val, width)
SCRIPT = (INC / "examples" / "compute_examples.py").read_text(encoding="utf-8")


def _script_holiday() -> str:
    """The board's own `add` holiday of `wd.board_holiday` — the examples script's input,
    read from its source (never retyped) and, since the integrator's regeneration
    (R-E4-B9-10), from `examples.json` too (`wd.board_holiday.holiday_added`): both agree."""
    m = re.search(r'"add": \["(\d{4}-\d{2}-\d{2})"\]', SCRIPT)
    assert m, "the examples script no longer adds a holiday"
    assert ex("wd", "board_holiday", "holiday_added") == m.group(1)
    return m.group(1)


def _board(settings) -> object:
    from taskboard import models
    return models.Board([], [], Path("unused.json"), settings)


def _cals() -> dict:
    """The calendars of `wd.*`, as the examples' script builds them: the default (no
    setting: Mexico and the US), the board's own holiday, none, and an unreadable setting."""
    from taskboard import models
    return {"default": models.board_calendar(_board(None)),
            "add": models.board_calendar(_board({"calendar": {
                "weekend": [5, 6], "countries": [], "add": [_script_holiday()]}})),
            "none": models.board_calendar(_board({"calendar": {"weekend": [5, 6],
                                                               "countries": []}})),
            "bad": models.board_calendar(_board({"calendar": "garbage"}))}


WD_CAL = {"mon_to_fri": "none", "thu_to_fri": "none", "fri_to_sat": "none",
          "board_holiday": "add", "default_mx_us": "default", "bad_setting": "bad"}


def _ref(next_iso: str, today: date, cal) -> int:
    from taskboard import dates, models
    return dates.workdays_between(models.parse_iso(next_iso), today, cal)


# --------------------------------------------------------------------------- #
# the tray boards
# --------------------------------------------------------------------------- #
def _lanes(built) -> list:
    """`notice_lanes`' shape over the written tray boards, in registry order."""
    from taskboard.app import read_board_quiet
    out = []
    for name, _fname, _projs, _text in tf.LAYOUT:
        board, state = read_board_quiet(built["paths"][name])
        out.append((name, "sky", board, state))
    return out


def _plain(lines) -> list[str]:
    return [x.plain if hasattr(x, "plain") else str(x) for x in lines]


def _live_wd(live) -> dict:
    """Each G1 row's `silent_wd` (A-R0b-1) by its text."""
    for r in live.silent:
        assert hasattr(r, "silent_wd"), "LiveRow.silent_wd does not exist"
    return {r.text: r.silent_wd for r in live.silent}


async def _tray_rows(app, pilot) -> list[str]:
    await tf.start(pilot)
    await press(pilot, "y")
    await settle(pilot)
    assert tf.panel_open(app)
    return tf.panel_rows(app)


# =========================================================================== #
# HLR-5960 — the tray
# =========================================================================== #
def test_tc_7060_working_days_count(monkeypatch):
    """TC-7060 (LLR-5960.1/1): `views.silent_wd(next, today, cal)` counts the working days
    strictly after `next` and not after TODAY: `wd.mon_to_fri` 9 (11 calendar days),
    `thu_to_fri` 1, `fri_to_sat` 0, `board_holiday` 8 (the board's own holiday),
    `default_mx_us` 4 (Mexico's Revolution Day) — each its `r0b_wd` and its
    `per_day_reference`. NC: calendar days → `mon_to_fri` 11: RED."""
    freeze(monkeypatch)
    silent_wd = need("taskboard.views", "silent_wd")
    cals = _cals()
    for name in ("mon_to_fri", "thu_to_fri", "fri_to_sat", "board_holiday", "default_mx_us"):
        case = ex("wd", name)
        today = date.fromisoformat(case["today"])
        cal = cals[WD_CAL[name]]
        got = silent_wd(case["next"], today, cal)
        assert got == case["r0b_wd"] == case["per_day_reference"] == \
            _ref(case["next"], today, cal), (name, got)
    assert ex("wd", "mon_to_fri", "calendar_days") != ex("wd", "mon_to_fri", "r0b_wd")


@pytest.mark.parametrize("variant", ["panel", "app", "saturday"])
async def test_tc_7061_wd_silent(tmp_path, monkeypatch, variant):
    """TC-7061 (LLR-5960.2/1–3): G1's roadblock rows end `<N>wd silent`.
    [panel] (partial: layer 0) over batch 8's tray boards the panel at 53 cells is
    `tray.panel_r0b` — `3wd silent`, `4wd silent`, `2wd silent`, every other line
    `tray.panel_shipped`'s; [app] `y` at 196×62 paints G1's rows as `tray.panel_r0b`'s `▲`
    lines; [saturday] a roadblock due Friday reads `0wd silent` on Saturday
    (`tray.saturday.row`). NC: the shipped `<N>d silent` → `tray.panel_shipped`: RED."""
    from taskboard import tray
    from taskboard.app import read_board_quiet
    if variant == "panel":
        live = tray.live_groups(_lanes(tf.write_fixture(tmp_path / variant)), TODAY)
        lines = _plain(tray.panel_lines(live, [], 0, 53, TODAY, None)[0])
        assert lines == ex("tray", "panel_r0b")
        shipped, after = ex("tray", "panel_shipped"), ex("tray", "panel_r0b")
        same = [i for i, (a, b) in enumerate(zip(shipped, after)) if a == b]
        assert [lines[i] for i in same] == [shipped[i] for i in same]
        return
    if variant == "app":
        freeze(monkeypatch)
        app, _built = tf.fixture_app(tmp_path / variant)
        async with app.run_test(size=(196, 62), notifications=True) as pilot:
            rows = await _tray_rows(app, pilot)
        want = [ln for ln in ex("tray", "panel_r0b") if ln.startswith("▲ ")]
        assert [ln for ln in rows if ln.startswith("▲ ")] == want
        return
    case = ex("tray", "saturday")
    sat = date.fromisoformat(case["today"])
    text = case["row"][2:].split("  ")[0]
    ent = tf.FX["E"]("s-e1", None, "roadblock", "2026-12-01", text, "ana", case["next"])
    path = tf.write_board(tmp_path / "sat.json", [tf.FX["P"]("s-p", "Portal", (), (ent,))])
    board, state = read_board_quiet(path)
    assert state == ""
    live = tray.live_groups([("Sábado", "sky", board, "")], sat)
    lines = _plain(tray.panel_lines(live, [], 0, 53, sat, None)[0])
    assert [ln for ln in lines if ln.startswith("▲ ")] == [case["row"]]


async def test_tc_7062_wd_silent_tone(tmp_path, monkeypatch):
    """TC-7062 (LLR-5960.3/1): at 196×62 the panel's first G1 row paints `▲` and the whole
    `3wd silent` in `over`, its text in `ink`. NC: only the digits in `over` → `wd silent`
    in `ink`: RED."""
    from taskboard.views import HEX
    freeze(monkeypatch)
    app, _built = tf.fixture_app(tmp_path)
    want = next(ln for ln in ex("tray", "panel_r0b") if ln.startswith("▲ "))
    right = want[want.rindex("  ") + 2:]
    text = ex("tray", "rows")[0]["text"]
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        rows = await _tray_rows(app, pilot)
        assert want in rows, [ln for ln in rows if ln.startswith("▲ ")]
        r = tf.panel(app).content_region
        cells = painted(app)
        y = r.y + rows.index(want)
        row = cells[y][r.x:r.x + r.width]
    line = "".join(c[0] for c in row)

    def tones(part: str) -> set:
        i = line.index(part)
        return {c[1] for c in row[i:i + len(part)] if c[0].strip()}
    assert right.endswith("wd silent")
    assert tones("▲") == {HEX["over"].lower()}
    assert tones(right) == {HEX["over"].lower()}
    assert tones(text) == {HEX["ink"].lower()}


def test_tc_7063_another_boards_calendar(tmp_path):
    """TC-7063 (LLR-5960.4/1): `Operación` with the holiday `tray.other_board.holiday_added`
    in its own calendar → its roadblocks count on it (`tray.other_board.r0b_wd`: `Falta
    acceso VPN…` 3, `Contrato sin firmar` 2), the open board's row unchanged. NC: the open
    board's calendar → `Falta acceso VPN…` 4 (`on_open_board_calendar`): RED."""
    from taskboard import tray
    case = ex("tray", "other_board")
    built = tf.write_fixture(tmp_path)
    path = built["paths"][case["board"]]
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["settings"]["calendar"]["add"] = [case["holiday_added"]]
    path.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
    got = _live_wd(tray.live_groups(_lanes(built), TODAY))
    assert got == case["r0b_wd"]
    assert got != case["on_open_board_calendar"]


def test_tc_7064_far_past_timed(monkeypatch):
    """TC-7064 (LLR-5960.5/1): a `next` of `wd.far_past.next` (year 1) counts
    `far_past.r0b_wd` (528,517, its `per_day_reference`) in under 1 ms, best of 3
    (`time.perf_counter`). NC: the per-day walk → about `per_day_walk_s`: RED."""
    freeze(monkeypatch)
    silent_wd = need("taskboard.views", "silent_wd")
    case = ex("wd", "far_past")
    cal = _cals()["default"]
    times, got = [], None
    for _ in range(3):
        t0 = time.perf_counter()
        got = silent_wd(case["next"], TODAY, cal)
        times.append(time.perf_counter() - t0)
    assert got == case["r0b_wd"] == case["per_day_reference"]
    assert min(times) < 0.001, times


def test_tc_7065_who_is_silent_unchanged(tmp_path):
    """TC-7065 (LLR-5960.6/1): which roadblocks are without follow-up is unchanged — G1 holds
    `tray.g1_count_r0b` rows (= `g1_count_shipped`), G2 `tray.g2_count`; the Saturday roadblock
    stays in G1 with `tray.saturday.r0b_wd` (0) working days. NC: only rows above 0 → the
    Saturday row leaves G1: RED."""
    from taskboard import tray
    from taskboard.app import read_board_quiet
    live = tray.live_groups(_lanes(tf.write_fixture(tmp_path / "f")), TODAY)
    assert len(live.silent) == ex("tray", "g1_count_r0b") == ex("tray", "g1_count_shipped")
    assert len(live.due_today) == ex("tray", "g2_count")
    assert list(_live_wd(live).values()) == ex("tray", "r0b_wd")
    case = ex("tray", "saturday")
    sat = date.fromisoformat(case["today"])
    ent = tf.FX["E"]("s-e1", None, "roadblock", "2026-12-01", "Firma pendiente", "ana",
                     case["next"])
    path = tf.write_board(tmp_path / "sat.json", [tf.FX["P"]("s-p", "Portal", (), (ent,))])
    board, _state = read_board_quiet(path)
    slive = tray.live_groups([("Sábado", "sky", board, "")], sat)
    assert (len(slive.silent) == 1) is case["in_g1"]
    assert list(_live_wd(slive).values()) == [case["r0b_wd"]]


def test_tc_7066_unreadable_calendar_setting(tmp_path, monkeypatch):
    """TC-7066 (LLR-5960.7/1): a board whose `settings.calendar` is `"garbage"` counts on the
    default calendar — `views.silent_wd` gives `wd.bad_setting.r0b_wd` (=
    `default_mx_us`'s), and through `tray.live_groups` its roadblock stays in G1 with that
    count. NC: read the setting strictly → the count raises and the rows are lost: RED."""
    freeze(monkeypatch)
    from taskboard import tray
    from taskboard.app import read_board_quiet
    silent_wd = need("taskboard.views", "silent_wd")
    case = ex("wd", "bad_setting")
    today = date.fromisoformat(case["today"])
    assert ex("wd", "bad_setting_equals_default") is True
    assert silent_wd(case["next"], today, _cals()["bad"]) == case["r0b_wd"] == \
        ex("wd", "default_mx_us", "r0b_wd")
    opened = (date.fromisoformat(case["next"]) - timedelta(days=7)).isoformat()
    ent = tf.FX["E"]("g-e1", None, "roadblock", opened, "Sin calendario", "ana", case["next"])
    path = tf.write_board(tmp_path / "bad.json", [tf.FX["P"]("g-p", "Portal", (), (ent,))])
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["settings"]["calendar"] = "garbage"
    path.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
    board, state = read_board_quiet(path)
    assert state == ""
    live = tray.live_groups([("Mal", "sky", board, "")], today)
    assert _live_wd(live) == {"Sin calendario": case["r0b_wd"]}


async def test_tc_7067_recount_after_setup_save(tmp_path, monkeypatch):
    """TC-7067 (LLR-5960.8/1): over the tray boards, `y` shows `El proveedor…` with
    `tray.r0b_wd[0]` working days; `0` Setup, the board's own holiday (the examples' `add`
    day, inside that roadblock's silence) added, `ctrl+s`; the next `y` shows it one working
    day less — the count on the saved calendar. NC: counts keyed by roadblock alone, not by
    `board.writes` → the row keeps its count: RED."""
    from textual.widgets import Input
    from taskboard import views
    freeze(monkeypatch)
    rb = ex("tray", "rows")[0]
    before = ex("tray", "r0b_wd")[0]
    holiday = _script_holiday()
    assert rb["next"] < holiday <= TODAY.isoformat()
    app, built = tf.fixture_app(tmp_path)
    row_of = (lambda rows: next(ln for ln in rows if ln.startswith("▲ " + rb["text"])))
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        rows = await _tray_rows(app, pilot)
        assert row_of(rows).endswith(f"{before}wd silent"), row_of(rows)
        await press(pilot, "y")
        await press(pilot, "0")
        assert app.view_mode == "setup"
        # the Setup calendar's `own days off` row (the shipped Setup tests' seam,
        # test_setup_calendar_app.py `_cursor`), then `a`, the date, `↵`, `ctrl+s`
        app._setup_state["cursor_section"] = 3
        app._setup_state["cursor_row"] = 1 + len(views.HOLIDAY_CODES)
        await press(pilot, "a")
        app.screen.query_one("#f-text", Input).value = holiday
        await press(pilot, "enter")
        await press(pilot, "ctrl+s")
        assert app.view_mode != "setup"
        saved = json.loads(built["paths"][tf.LAYOUT[0][0]].read_text(encoding="utf-8"))
        assert holiday in saved["settings"]["calendar"]["add"]
        await press(pilot, "y")
        await settle(pilot)
        after = tf.panel_rows(app)
    want = _ref(rb["next"], TODAY, calendar_of(built["paths"][tf.LAYOUT[0][0]]))
    assert want == before - 1
    assert row_of(after).endswith(f"{want}wd silent"), row_of(after)


async def test_tc_7067_recount_with_the_panel_open(tmp_path, monkeypatch):
    """TC-7067 (LLR-5960.8/1, the write-stamp arm; R-E4-B9-11): as above, but the panel stays
    open at 196 columns through `0` Setup, the holiday and `ctrl+s` — no second `y`, so no
    full read. The recount is the repaint's own (LLR-5806.5), and only the write stamp
    (`board.writes` in `_held_stamp`) tells it the board changed: the same projects, the same
    entries, the same day. The open panel shows the row one working day less, and no full
    read ran (`_tray_reads` unchanged). NC: the stamp keyed by the roadblocks alone, not by
    `board.writes` → the row keeps its count: RED."""
    from textual.widgets import Input
    from taskboard import views
    freeze(monkeypatch)
    rb = ex("tray", "rows")[0]
    before = ex("tray", "r0b_wd")[0]
    holiday = _script_holiday()
    assert rb["next"] < holiday <= TODAY.isoformat()
    app, built = tf.fixture_app(tmp_path)
    row_of = (lambda rows: next(ln for ln in rows if ln.startswith("▲ " + rb["text"])))
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        rows = await _tray_rows(app, pilot)
        assert row_of(rows).endswith(f"{before}wd silent"), row_of(rows)
        reads = app._tray_reads
        await press(pilot, "0")
        assert app.view_mode == "setup"
        assert tf.panel_open(app)
        app._setup_state["cursor_section"] = 3
        app._setup_state["cursor_row"] = 1 + len(views.HOLIDAY_CODES)
        await press(pilot, "a")
        app.screen.query_one("#f-text", Input).value = holiday
        await press(pilot, "enter")
        await press(pilot, "ctrl+s")
        await settle(pilot)
        assert app.view_mode != "setup"
        saved = json.loads(built["paths"][tf.LAYOUT[0][0]].read_text(encoding="utf-8"))
        assert holiday in saved["settings"]["calendar"]["add"]
        assert tf.panel_open(app)
        assert app._tray_reads == reads
        after = tf.panel_rows(app)
    want = _ref(rb["next"], TODAY, calendar_of(built["paths"][tf.LAYOUT[0][0]]))
    assert want == before - 1
    assert row_of(after).endswith(f"{want}wd silent"), row_of(after)


async def test_at_5960_the_tray_in_working_days(tmp_path, monkeypatch):
    """AT-5960 (TC-7076; HLR-5960/1): batch 8's tray boards, `y` → G1's rows read
    `tray.panel_r0b` in their tones (`▲` and `<N>wd silent` in `over`); with `Operación`'s
    own holiday (`tray.other_board`) the next app's `y` reads `tray.other_board.r0b_wd`
    for its rows, the open board's unchanged. NC: the shipped tray → `3d silent`: RED."""
    from taskboard.views import HEX
    freeze(monkeypatch)
    app, built = tf.fixture_app(tmp_path)
    want = [ln for ln in ex("tray", "panel_r0b") if ln.startswith("▲ ")]
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        rows = await _tray_rows(app, pilot)
        assert [ln for ln in rows if ln.startswith("▲ ")] == want
        r = tf.panel(app).content_region
        y = r.y + rows.index(want[0])
        row = painted(app)[y][r.x:r.x + r.width]
        tail = want[0][want[0].rindex("  ") + 2:]
        i = "".join(c[0] for c in row).index(tail)
        assert {c[1] for c in row[i:i + len(tail)] if c[0].strip()} == {HEX["over"].lower()}
    case = ex("tray", "other_board")
    path = built["paths"][case["board"]]
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["settings"]["calendar"]["add"] = [case["holiday_added"]]
    path.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
    app = tf.make_app(built)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        rows = await _tray_rows(app, pilot)
    for text, n in case["r0b_wd"].items():
        line = next(ln for ln in rows if ln.startswith("▲ " + text))
        assert line.endswith(f"  {n}wd silent"), line


# =========================================================================== #
# HLR-5961 — the stage gantt and the LOG blocks
# =========================================================================== #
def _stage_board(tmp_path, projects=None):
    """Batch 7's boards (`stage_gantt_fixture`); the open board `Desarrollo` as loaded."""
    from taskboard import models
    built = sg.build(tmp_path, projects)
    return built, models.Board.load(built["paths"]["dev"])


def _silent(board, today=ST):
    """The first open roadblock without follow-up in the board scope (the examples'
    `stage.roadblock`), with its project."""
    from taskboard import views
    scope = views._stage_scope(board, today=today)
    projs = [views._stage_proj(board, sc, today) for sc in scope.active]
    project, rb = next((sp.project, rb) for sp in projs for rb in sp.opens
                       if rb.silent_days is not None)
    assert rb.entry.text == ex("stage", "roadblock")
    return scope, projs, project, rb


def _frames(board, scope, sel, today=ST) -> dict:
    from taskboard import views
    out = {}
    for size in ex("stage", "frames_after"):
        w, h = (int(x) for x in size.split("x"))
        text, rows = views.stage_gantt(board, scope, sel, today, w, h)
        out[size] = (text.plain.split("\n"), rows)
    return out


def _pick(lines, needle) -> list[str]:
    return [ln.rstrip() for ln in lines if needle in ln]


def test_tc_7068_log_lane_chip(tmp_path, monkeypatch):
    """TC-7068 (LLR-5961.1/1): on `stage.today` (a Monday) the silent roadblock's LOG lane
    and OPEN ROADBLOCKS rows at 196×59 and 120×27 are `stage.silent_rows_after` — the lane's
    chip `4wd`. NC: calendar days → `silent_rows_before` (`6d`): RED."""
    freeze(monkeypatch, ST)
    _built, board = _stage_board(tmp_path)
    scope, _projs, project, rb = _silent(board)
    frames = _frames(board, scope, ("entry", project.id, rb.entry.id))
    for size in ("196x59", "120x27"):
        got = _pick(frames[size][0], rb.entry.text[:20])
        assert got == ex("stage", "silent_rows_after", size), size
        assert got[0].endswith(f"{ex('stage', 'r0b_wd')}wd")


def test_tc_7069_open_roadblocks_cell(tmp_path, monkeypatch):
    """TC-7069 (LLR-5961.2/1): the OPEN ROADBLOCKS rows at 196×59, 120×27 and 80×21 are
    `stage.no_follow_up_after` (`NO FOLLOW-UP · 4wd`, `NO FOLLOW-UP · 1wd`). NC: calendar
    days → `no_follow_up_before` (`NO FOLLOW-UP · 6d`): RED."""
    freeze(monkeypatch, ST)
    _built, board = _stage_board(tmp_path)
    scope, _projs, project, rb = _silent(board)
    frames = _frames(board, scope, ("entry", project.id, rb.entry.id))
    for size, want in ex("stage", "no_follow_up_after").items():
        assert _pick(frames[size][0], "NO FOLLOW-UP") == want, size


def _with_roadblock(projects, wd: int, cal, *, owner="maria") -> tuple[dict, str]:
    """`projects` plus one roadblock of Portal Acme silent for `wd` working days on `cal` at
    `stage.today` (opened the day before its `next`, no follow-up)."""
    from taskboard import dates
    nxt = ST - timedelta(days=1)
    while dates.workdays_between(nxt, ST, cal) < wd:
        nxt -= timedelta(days=1)
    text = f"Bloqueo de {wd} días hábiles"
    out = copy.deepcopy(projects)
    out["dev"][0]["entries"].append(sg.entry(
        f"e-wd{wd}", "roadblock", "s3", (nxt - timedelta(days=1)).isoformat(), text,
        owner=owner, nxt=nxt.isoformat()))
    return out, text


@pytest.mark.parametrize("variant", ["units", "frame"])
def test_tc_7070_narrow_cell_21(tmp_path, monkeypatch, variant):
    """TC-7070 (LLR-5961.3/1–2): below 100 columns the follow-up cell is 21 cells and the
    title gives the 2: a roadblock silent 5, 12, 99 or 123 working days ends its 80×21 row
    with `stage.narrow_cell.<n>.r0b_cell_21` (`99wd` whole, `123wd` cut with `…`), its
    title fitted to `narrow_title_cells.owner_8.r0b` cells (`owner_15` with no owner); the
    80×21 rows of `no_follow_up_after` end in their count whole. NC: keep 19 cells →
    `narrow_cell.5.wd_in_19` (` NO FOLLOW-UP · 5w…`): RED."""
    from taskboard import views
    freeze(monkeypatch, ST)
    if variant == "frame":
        _built, board = _stage_board(tmp_path)
        scope, _projs, project, rb = _silent(board)
        rows = _pick(_frames(board, scope, ("entry", project.id, rb.entry.id))["80x21"][0],
                     "NO FOLLOW-UP")
        assert rows == ex("stage", "no_follow_up_after", "80x21")
        assert all(re.search(r"NO FOLLOW-UP · \d+wd$", r) for r in rows), rows
        return
    cal = calendar_of(sg.build(tmp_path / "cal")["paths"]["dev"])
    for n, case in ex("stage", "narrow_cell").items():
        for owner, key in (("maria", "owner_8"), (None, "owner_15")):
            projects, text = _with_roadblock(sg.fixture_projects(), int(n), cal, owner=owner)
            _built, board = _stage_board(tmp_path / f"{n}-{key}", projects)
            scope = views._stage_scope(board, today=ST)
            lines, _rows = views.stage_gantt(board, scope, None, ST, 80, 21)
            row = next(ln for ln in lines.plain.split("\n")
                       if ln.startswith(" ▲ " + text[:6]) and "NO FOLLOW-UP" in ln)
            assert row.rstrip().endswith(case["r0b_cell_21"].rstrip()), (n, key, row)
            title = views.fit(text, ex("stage", "narrow_title_cells", key, "r0b"))
            assert row.startswith(" ▲ " + title + "  "), (n, key, row)


def test_tc_7071_thread_line(tmp_path, monkeypatch):
    """TC-7071 (LLR-5961.4/1): the THREAD at 196×59 reads `stage.thread_after.196x59`
    (`… nothing written since · 4wd`). NC: the shipped words → `thread_before` (`· 6
    days`): RED."""
    freeze(monkeypatch, ST)
    _built, board = _stage_board(tmp_path)
    scope, _projs, project, rb = _silent(board)
    frames = _frames(board, scope, ("entry", project.id, rb.entry.id))
    assert _pick(frames["196x59"][0], "nothing written since") == \
        ex("stage", "thread_after", "196x59")


@pytest.mark.parametrize("variant", ["views", "deck"])
def test_tc_7072_log_block_and_deck(tmp_path, monkeypatch, variant):
    """TC-7072 (LLR-5961.5/1–2): the LOG block row of the silent roadblock
    (`views.present_entry_row`) at 196 ends `NO FOLLOW-UP · 4wd` (`stage.log_block_after.
    196`), at 80 is clipped as shipped (`log_block_after.80`); the `x` deck's entry row
    (`views.present_entries_data`) is `stage.deck_after`. NC: calendar days →
    `log_block_before.196` (`NO FOLLOW-UP · 6d`): RED."""
    from taskboard import views
    freeze(monkeypatch, ST)
    _built, board = _stage_board(tmp_path)
    _scope, _projs, project, rb = _silent(board)
    if variant == "views":
        for w, want in ex("stage", "log_block_after").items():
            got = Text.from_markup(views.present_entry_row(project, rb.entry, ST, int(w))).plain
            assert got == want, w
        return
    deck = views.present_entries_data(board, [project.id], ST)[project.id]
    assert next(r for r in deck if rb.entry.text in r) == ex("stage", "deck_after")


def test_tc_7073_one_count_per_roadblock(tmp_path, monkeypatch):
    """TC-7073 (LLR-5961.6/1): the same roadblock shows `stage.r0b_wd` (4; `calendar_days` 6)
    in the four seats — the LOG lane chip, the OPEN ROADBLOCKS cell, the THREAD, the LOG
    block row — equal to `views.silent_wd` on `models.board_calendar` of the board drawn;
    the OPEN ROADBLOCKS order is `stage.order`, its silent counts non-increasing. NC: the
    board's counter unit (`calendar` here) → 6: RED."""
    from taskboard import models, views
    silent_wd = need("taskboard.views", "silent_wd")
    freeze(monkeypatch, ST)
    _built, board = _stage_board(tmp_path)
    scope, _projs, project, rb = _silent(board)
    n = ex("stage", "r0b_wd")
    assert silent_wd(rb.next, ST, models.board_calendar(board)) == n
    assert n != ex("stage", "calendar_days")
    lines, rows = _frames(board, scope, ("entry", project.id, rb.entry.id))["196x59"]
    rows_of = _pick(lines, rb.entry.text[:20])
    lane = next(r for r in rows_of if r.startswith("    ▲ "))
    cell = next(r for r in rows_of if r.startswith(" ▲ "))
    assert lane.endswith(f" {n}wd") and f"NO FOLLOW-UP · {n}wd " in cell + " "
    assert _pick(lines, "nothing written since")[0].endswith(f" · {n}wd")
    log = Text.from_markup(views.present_entry_row(project, rb.entry, ST, 196)).plain
    assert log.rstrip().endswith(f"NO FOLLOW-UP · {n}wd")
    order = [k[2] for _i, k in sorted(rows.items()) if k and k[0] == "entry"]
    assert list(dict.fromkeys(order)) == ex("stage", "order")
    assert ex("stage", "order_wd_non_increasing") is True
    wds = ex("stage", "silent_wd_in_order")
    assert wds == sorted(wds, reverse=True) and wds[0] == n


async def test_at_5961_the_stage_gantt_in_working_days(tmp_path, monkeypatch):
    """AT-5961 (TC-7077; HLR-5961/1): batch 7's boards on `stage.today`, `3`, the silent
    roadblock selected (`↓` until it is) at 196×62 → the LOG lane, the OPEN ROADBLOCKS rows
    and the THREAD read `stage.silent_rows_after`, `no_follow_up_after` and `thread_after`
    (196×59); then Portal Acme's card, `R` (views 1 and 2) → the LOG block row
    `stage.log_block_after.196` (a board whose Portal Acme log starts at the roadblock, so
    the block's first five entries hold it). NC: the shipped stage gantt →
    `NO FOLLOW-UP · 6d`: RED."""
    freeze(monkeypatch, ST)
    built = sg.build(tmp_path)
    app = sg.make_app(built)
    _b, board = _stage_board(tmp_path / "read")
    _scope, _projs, project, rb = _silent(board)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await sg.to_gantt(pilot)
        assert await sg.walk_to(pilot, ("entry", project.id, rb.entry.id))
        lines = sg.lines(sg.frame(app))
        assert _pick(lines, rb.entry.text[:20]) == ex("stage", "silent_rows_after", "196x59")
        assert _pick(lines, "NO FOLLOW-UP") == ex("stage", "no_follow_up_after", "196x59")
        assert _pick(lines, "nothing written since") == ex("stage", "thread_after", "196x59")
    # the present LOG block draws a project's first `PRESENT_ENTRY_MAX` entries by date, so
    # this board holds Portal Acme's entries from the roadblock's own day on (its row does
    # not depend on the entries before it)
    projects = sg.fixture_projects()
    portal = projects["dev"][0]
    portal["entries"] = [e for e in portal["entries"] if e["at"] >= rb.entry.at]
    app = sg.make_app(sg.build(tmp_path / "present", projects))
    want = ex("stage", "log_block_after", "196").rstrip()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await sg.boot(pilot)
        await press(pilot, "4")
        app.selected_task_id = "t-pagos"
        await press(pilot, "R")
        assert type(app.screen).__name__ == "PresentScreen"
        for view in ("1", "2"):
            await press(pilot, view)
            frame = app.screen.query_one("#present-frame").content.plain.split("\n")
            assert want in [ln.rstrip() for ln in frame], (view, [
                ln.rstrip() for ln in frame if rb.entry.text in ln])


def test_rebaseline_rule_reproduces_the_r0b_oracle(tmp_path):
    """The re-baseline rule (`r0b_fixture.rebase_rows`, used by the batch-7/8 tests re-based
    under R-OWN-9-2 / R-E3-B9-3) turns R0b's own `stage.frames_before` into
    `stage.frames_after` row by row at 80×21, 120×27 and 196×59, and the LOG block and deck
    rows `*_before` into `*_after`: the amended rows those tests expect are the ones the
    examples' mirror of R0b draws."""
    cal = calendar_of(sg.build(tmp_path)["paths"]["dev"])
    titles = [e["text"] for ps in sg.PROJECTS.values() for p in ps for e in p["entries"]]
    for size, before in ex("stage", "frames_before").items():
        got = rebase_rows(before, ST, cal, width=int(size.split("x")[0]), titles=titles)
        assert [g.rstrip() for g in got] == [a.rstrip() for a in ex("stage", "frames_after",
                                                                    size)], size
    for w in ("80", "196"):
        assert rebase_token(ex("stage", "log_block_before", w), ST, cal) == \
            ex("stage", "log_block_after", w)
    assert rebase_token(ex("stage", "deck_before"), ST, cal) == ex("stage", "deck_after")
