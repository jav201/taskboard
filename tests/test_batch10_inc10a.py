"""inc10A (batch 2026-12-21-batch-01 · US-6001, US-6002):
English-only ctrl+p palette (A-R0a-4), unwrapped POSTMORTEM KEYS modal, unclipped 32 MiB
Transition log FULL_MESSAGE, first-outcome cascade room (B8-2), and atomic Plan keep undo (B8-5).

HLR-6001..6005 · LLR-6001.1..6005.2 · AT-6001..6005 · TC-7501..7514.

Every expected value is read from `.dev-flow/2026-12-21-batch-01/inc10A/examples/examples.json`.
"""
from __future__ import annotations

import inspect
import json
from datetime import date, timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len

import plan_keep_fixture as pk_fx
import postmortem_view_fixture as pm_fx
from taskboard import app as app_mod, history, keymap, models, postmortem_view, ribbon, tray
from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp

REPO = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (REPO / ".dev-flow" / "2026-12-21-batch-01" / "inc10A" / "examples" / "examples.json")
    .read_text(encoding="utf-8")
)


def ex(*keys):
    node = EXAMPLES
    for k in keys:
        node = node[k]
    return node


def _painted_rows(app) -> list[str]:
    return [s.text for s in app.screen._compositor.render_strips(app.screen.size)]


async def _settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


# =========================================================================== #
# HLR-6001 — English-only ctrl+p palette (A-R0a-4)
# =========================================================================== #
def test_tc_7501_seat_words_english_only():
    """TC-7501 (LLR-6001.1/1; re-baselined R-BE-B11-3 for Batch 11 inc11B LLR-6110.1):
    only the 8 inc10A seat rows plus Batch 11 inc11B's English `D Project info` row carry
    extra search words, all strictly English or key names; zero Spanish words remain."""
    inc11b = json.loads(
        (REPO / ".dev-flow" / "2026-12-22-batch-01" / "inc11B" / "examples" / "examples.json")
        .read_text(encoding="utf-8")
    )["seat"]
    want = {**ex("palette", "words"), inc11b["show"]: list(inc11b["words"])}
    got = {k.show: list(k.words) for k in keymap.KEYMAP if k.words}
    assert got == want
    assert len(got) == ex("palette", "rows_with_words") + 1


def test_tc_7502_retired_spanish_queries_match_no_seat_row():
    """TC-7502 (LLR-6001.2/1): every retired Spanish alias returns 0 seat hits, while English
    aliases (`tray`, `retro`, `metrics`, `new project`, key names) match their rows."""
    for q in ex("palette", "retired_spanish"):
        cleaned = keymap.clean_query(q)
        folded = keymap._fold(cleaned)
        hits = [k.show for k in keymap.KEYMAP if keymap.palette_tier(k, cleaned, folded) > 0]
        assert hits == [], f"retired Spanish query {q!r} still matched {hits}"
    for q, want in (("tray", "y"), ("retro", "r"), ("metrics", "r"), ("new project", "Q"),
                    ("tab", "⇥"), ("enter", "↵"), ("escape", "esc"), ("delete", "del"),
                    ("space", "␣"), ("ctrl+s", "^s")):
        cleaned = keymap.clean_query(q)
        folded = keymap._fold(cleaned)
        hits = [k.show for k in keymap.KEYMAP if keymap.palette_tier(k, cleaned, folded) > 0]
        assert want in hits, (q, hits)


def test_tc_7503_english_guard_has_no_key_words_exemption():
    """TC-7503 (LLR-6001.3/1): `test_english.test_TC_206_no_literal_in_the_source_carries_the_old_copy`
    carries no `Key(words=...)` exemption for `keymap.py` and passes across every source file."""
    import test_english
    fn = test_english.test_TC_206_no_literal_in_the_source_carries_the_old_copy
    src = inspect.getsource(fn)
    assert "keymap.py" not in src and "R-E4-B9-4" not in src
    fn()


def test_tc_7504_readme_ctrl_p_row_english_only():
    """TC-7504 (LLR-6001.4/1): README `## Keys` table holds `palette.readme_ctrl_p_row` once
    after `| `B` |` with no mention of Spanish."""
    lines = (REPO / "README.md").read_text(encoding="utf-8").splitlines()
    keys_sec = lines[lines.index("## Keys"):]
    row = ex("palette", "readme_ctrl_p_row")
    assert keys_sec.count(row) == 1
    assert "Spanish" not in row
    b_idx = next(i for i, ln in enumerate(keys_sec) if ln.startswith("| `B` |"))
    assert keys_sec.index(row) > b_idx


async def test_at_6001_english_only_palette_guard_and_readme(tmp_path):
    """AT-6001 (HLR-6001/1): end-to-end check across the live `SeatCommands` provider,
    `KEYMAP`, `test_english`, and `README.md`."""
    test_tc_7501_seat_words_english_only()
    test_tc_7503_english_guard_has_no_key_words_exemption()
    test_tc_7504_readme_ctrl_p_row_english_only()
    b = models.Board([models.Project("Alpha", "sky", id="p1")],
                     [models.Task("First", "p1", "Doing", id="t1")],
                     tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    async with app.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        prov = app_mod.SeatCommands(app.screen, None)
        for q in ("avisos", "nuevo proyecto", "tarjetas", "retrospectiva"):
            hits = [h async for h in prov.search(q)]
            assert hits == [], (q, hits)
        tray_hits = [h async for h in prov.search("tray")]
        assert any("Notices" in str(getattr(h, "text", h)) for h in tray_hits)


# =========================================================================== #
# HLR-6002 — Unwrapped POSTMORTEM KEYS modal
# =========================================================================== #
def test_tc_7505_keys_window_lines_fit_inner_width():
    """TC-7505 (LLR-6002.1/1): every binding line in `postmortem_view.keys_window()` matches
    `pm_keys.lines` and fits within `pm_keys.box_inner` (66 cells; max 61)."""
    lines = postmortem_view.keys_window().plain.splitlines()
    binding_lines = [ln for ln in lines if ln.startswith("  ")]
    assert binding_lines == ex("pm_keys", "lines")
    assert max(cell_len(ln) for ln in lines) <= ex("pm_keys", "box_inner")


@pytest.mark.parametrize("size", [(80, 24), (194, 29), (196, 62)],
                         ids=["80x24", "194x29", "196x62"])
async def test_at_6002_tc_7506_keys_modal_no_wrapped_lines_at_all_sizes(tmp_path, size):
    """AT-6002 / TC-7506 (HLR-6002/1, LLR-6002.2/1): pressing `?` in PostmortemView paints
    every binding row whole on one line inside the modal box with zero wrapped lines."""
    built = pm_fx.build(tmp_path)
    app = TaskboardApp(board_path=str(built.open), team_sync_interval=1e9)
    async with app.run_test(size=size) as pilot:
        await _settle(pilot)
        app.action_view("kanban")
        app.focused_project_id = "p-acme"
        app.refresh_view()
        await _settle(pilot)
        await pilot.press("r")
        await _settle(pilot)
        assert type(app.screen).__name__ == "PostmortemView"
        await pilot.press("question_mark")
        await _settle(pilot)
        assert type(app.screen).__name__ == "PostmortemKeys"
        rows = _painted_rows(app)
        for want in ex("pm_keys", "lines"):
            needle = want.strip()
            assert any(needle in r for r in rows), f"{size}: missing unwrapped row {needle!r}"
        assert not any(r.lstrip("│ ").startswith("wheel too)") for r in rows), rows


# =========================================================================== #
# HLR-6003 — Unclipped Transition log FULL_MESSAGE
# =========================================================================== #
def test_tc_7507_cap_refusal_uses_concise_full_message(tmp_path):
    """TC-7507 (LLR-6003.1/1): cap refusal sets `HISTORY_ERROR` and `LAST_FAILURE` to
    `full_message.new` (80 chars)."""
    p = tmp_path / "board.json"
    hp = history.history_path(p)
    with open(hp, "wb") as f:
        f.truncate(history.CAP_BYTES)
    rec = {"kind": "blocked", "task": "t1", "project": "p1", "from": False, "to": True,
           "at": "2026-12-18T09:00:00"}
    history.STOPPED.clear()
    try:
        assert history.append_records(p, [rec]) == 0
        assert history.FULL_MESSAGE == ex("full_message", "new")
        assert history.HISTORY_ERROR == ex("full_message", "new")
        assert history.LAST_FAILURE == ex("full_message", "new")
    finally:
        history.STOPPED.clear()
        hp.unlink(missing_ok=True)


@pytest.mark.parametrize("w", [194, 196])
def test_tc_7508_clock_row_paints_full_message_unclipped(w):
    """TC-7508 (LLR-6003.2/1): at 194 and 196 columns (72-cell clock), `toast_row` paints
    `FULL_MESSAGE` in full including `The board is saved.` with no ellipsis."""
    spec = ex("full_message", "toast_at_width", str(w))
    rendered = tray.toast_row("warning", "Transition log", history.FULL_MESSAGE,
                              spec["room"], main=True).plain
    assert rendered == spec["new_plain"]
    assert "The board is saved." in rendered
    assert "\u2026" not in rendered


@pytest.mark.parametrize("size", [(196, 62), (194, 29), (80, 24)],
                         ids=["196x62", "194x29", "80x24"])
async def test_at_6003_tc_7509_full_message_in_clock_row_and_tray_panel(tmp_path, size):
    """AT-6003 / TC-7509 (HLR-6003/1, LLR-6003.3/1): real cap refusal shows full unclipped
    notice on the clock row at 196/194 cols, and shows the complete text including
    `The board is saved.` when expanded in the `y` notice panel at all 3 sizes."""
    b = models.Board([models.Project("Alpha", "sky", id="p1")],
                     [models.Task("First", "p1", "Backlog", id="t1")],
                     tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    hp = history.history_path(b.path)
    with open(hp, "wb") as f:
        f.truncate(history.CAP_BYTES)
    history.STOPPED.clear()
    try:
        app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
        async with app.run_test(size=size) as pilot:
            await _settle(pilot)
            app.clear_notifications()
            app.selected_task_id = "t1"
            await pilot.press("right_square_bracket")
            await _settle(pilot)
            rows = _painted_rows(app)
            if size[0] >= 194:
                assert any("The board is saved." in r and "\u2026" not in r for r in rows), rows[:3]
            await pilot.press("y")
            await _settle(pilot)
            assert app._tray_open is True
            # Read the expanded notice panel rows painted on screen
            panel_rows = _painted_rows(app)
            joined = " ".join(r.strip() for r in panel_rows)
            assert "history.jsonl full (32 MiB)" in joined
            assert "The board is saved." in joined
    finally:
        history.STOPPED.clear()
        hp.unlink(missing_ok=True)


# =========================================================================== #
# HLR-6004 — First-outcome cascade room (B8-2)
# =========================================================================== #
@pytest.mark.parametrize("w", [196, 194, 118, 80])
async def test_tc_7510_empty_tray_reserves_counter_room(tmp_path, w):
    """TC-7510 (LLR-6004.1/1): on an empty tray (0 notices, 0 live roadblocks),
    `_counter_text(screen, with_notice=True)` reserves the `y notices` / `y` counter width."""
    b = models.Board([models.Project("Alpha", "sky", id="p1")],
                     [models.Task("First", "p1", "Doing", id="t1")],
                     tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    async with app.run_test(size=(w, 30)) as pilot:
        await _settle(pilot)
        app.tray.notices.clear()
        app._tray_live = tray.LiveGroups((), (), ())
        spec = ex("first_outcome", "widths", str(w))
        assert app._counter_text(app.screen).cell_len == spec["empty_counter_cells"]
        got_c = app._counter_text(app.screen, with_notice=True).cell_len
        assert got_c == spec["first_outcome_counter_cells"]
        assert ribbon.outcome_room(w - 2, got_c) - 9 == spec["new_ladder_width"]


async def test_tc_7511_non_empty_tray_unchanged(tmp_path):
    """TC-7511 (LLR-6004.2/1): when the tray already holds a notice, `_counter_text` with
    `with_notice=True` equals `_counter_text` without it."""
    b = models.Board([models.Project("Alpha", "sky", id="p1")],
                     [models.Task("First", "p1", "Doing", id="t1")],
                     tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    async with app.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        app.say_outcome("Prior outcome", undo=False)
        assert app.tray.notices
        assert app._counter_text(app.screen, with_notice=True) == app._counter_text(app.screen)


@pytest.mark.parametrize("size", [(118, 30), (80, 24)], ids=["118x30", "80x24"])
async def test_at_6004_tc_7512_first_cascade_outcome_never_clipped_by_counter(tmp_path, size):
    """AT-6004 / TC-7512 (HLR-6004/1, LLR-6004.3/1): the very first cascade move of an empty
    session picks a rung sized for the post-notice room so `StatusLine` never clips the chosen
    rung after `y notices` / `y` mounts."""
    w, h = size
    spec = ex("first_outcome", "widths", str(w))
    # Construct a dependent task title so the named-dependent rung lands strictly inside
    # (new_ladder_width, old_ladder_width] — RED if `_cascade_toast` forgets `with_notice=True`.
    today = date(2026, 12, 14)  # Monday
    d1 = today.isoformat()
    d2 = (today + timedelta(days=1)).isoformat()
    d_late = (today + timedelta(days=14)).isoformat()
    p = models.Project("Alpha", "sky", id="p1")
    p.extra["date_links"] = "push_delta"
    t1 = models.Task("Lead", "p1", "Doing", id="t1", start_date=d1, due_date=d1)
    t2 = models.Task("DepA", "p1", "Doing", id="t2", start_date=d2, due_date=d2,
                     depends_on=["t1"])
    t3 = models.Task("DepB", "p1", "Doing", id="t3", start_date=d2, due_date=d2,
                     depends_on=["t1"])
    # Pin project end far out so `ends_seg` stays empty and rung 0..6 degrade cleanly
    t4 = models.Task("Anchor", "p1", "Doing", id="t4", start_date=d_late, due_date=d_late)
    b = models.Board([p], [t1, t2, t3, t4], tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    async with app.run_test(size=size) as pilot:
        await _settle(pilot)
        app.tray.notices.clear()
        app._tray_live = tray.LiveGroups((), (), ())
        app._tray_changed()
        await _settle(pilot)
        # Size the real loaded task's title so rung 0/2 lands strictly inside
        # (new_ladder_width, old_ladder_width]: RED if `_cascade_toast` omits `with_notice=True`.
        lead = app.board.task_by_id("t1")
        rung0_len = len(f"▌{lead.title} due Dec 15 (+1 wd) · pushed DepA, DepB +1 wd each"
                        f" · m change for this move")
        target = spec["new_ladder_width"] + min(2, spec["delta_cells"])
        if target > rung0_len:
            lead.title = "Lead" + "x" * (target - rung0_len)
        else:
            # At 80 cols (new=66, old=69), rung 2 (`m change`) sits at 62 with "Lead"; pad to 68
            rung2_len = len(f"▌{lead.title} due Dec 15 (+1 wd) · pushed DepA, DepB +1 wd each"
                            f" · m change")
            lead.title = "Lead" + "x" * max(0, target - rung2_len)
        app.board.save()
        # Re-clear tray so this cascade move is strictly the first notice of the session
        app.tray.notices.clear()
        app._tray_live = tray.LiveGroups((), (), ())
        app._tray_changed()
        await _settle(pilot)
        app.selected_task_id = "t1"
        await pilot.press("plus")
        await _settle(pilot)
        sl = app.query_one("#statusline")
        painted = sl.render().plain
        room = ribbon.outcome_room(w - 2, spec["first_outcome_counter_cells"])
        assert painted.endswith(" \u00b7 u undo"), painted
        assert cell_len(painted) <= room, (cell_len(painted), room, painted)
        # Must NOT have been clipped with ellipsis by StatusLine (the ladder should have fit it)
        assert "\u2026" not in painted, f"first outcome clipped by StatusLine at {size}: {painted!r}"


# =========================================================================== #
# HLR-6005 — Atomic Plan keep undo (B8-5)
# =========================================================================== #
async def test_at_6005_tc_7513_plan_keep_undo_uses_save_atomic(tmp_path, monkeypatch):
    """AT-6005 / TC-7513 (HLR-6005/1, LLR-6005.1/1): `u` undoing a kept Plan writes via one
    `Board.save_atomic()` (0 `Board.save()`) before one `history.append_records(..., undo=True)`."""
    app, _built = pk_fx.make_app(tmp_path / "boards")
    events: list[tuple] = []
    real_save = models.Board.save
    real_atomic = models.Board.save_atomic
    real_append = history.append_records

    def spy_save(self, *a, **k):
        events.append(("save", str(self.path)))
        return real_save(self, *a, **k)

    def spy_atomic(self, *a, **k):
        events.append(("save_atomic", str(self.path)))
        return real_atomic(self, *a, **k)

    def spy_append(path, recs, undo=False):
        events.append(("append_records", bool(undo), len(recs)))
        return real_append(path, recs, undo=undo)

    async with app.run_test(size=pk_fx.SIZE) as pilot:
        await pk_fx.boot(pilot)
        await pk_fx.open_plan(pilot)
        pk_fx.field(app).text = pk_fx.DEADLINE_TEXT
        await _settle(pilot)
        await pilot.press("ctrl+s")
        await _settle(pilot)
        assert type(app.screen).__name__ != "PlanView"
        events.clear()
        monkeypatch.setattr(models.Board, "save", spy_save)
        monkeypatch.setattr(models.Board, "save_atomic", spy_atomic)
        monkeypatch.setattr(history, "append_records", spy_append)
        await pilot.press("u")
        await _settle(pilot)
    saves = [e for e in events if e[0] == "save"]
    atomics = [e for e in events if e[0] == "save_atomic"]
    appends = [e for e in events if e[0] == "append_records"]
    assert len(atomics) == 1 and len(saves) == 0, events
    assert len(appends) == 1 and appends[0][1] is True, events
    assert events.index(atomics[0]) < events.index(appends[0]), events


async def test_tc_7514_plan_keep_undo_atomic_failure_rolls_back(tmp_path, monkeypatch):
    """TC-7514 (LLR-6005.2/1): if `Board.save_atomic()` raises `PermissionError` during Plan
    keep undo, in-memory stages/tasks/due roll back, the disk board and history file stay
    unchanged, and the undo entry stays on the stack."""
    app, _built = pk_fx.make_app(tmp_path / "boards")
    async with app.run_test(size=pk_fx.SIZE) as pilot:
        await pk_fx.boot(pilot)
        await pk_fx.open_plan(pilot)
        pk_fx.field(app).text = pk_fx.DEADLINE_TEXT
        await _settle(pilot)
        await pilot.press("ctrl+s")
        await _settle(pilot)
        proj = app.board.project_by_id(pk_fx.PID)
        before_stages = list(proj.stages)
        before_tasks = [t.id for t in app.board.tasks]
        before_due = proj.due_date
        before_undo_len = len(app._undo_stack)
        before_board_bytes = app.board.path.read_bytes()
        hp = history.history_path(app.board.path)
        before_hist_bytes = hp.read_bytes() if hp.exists() else b""

        def boom(self):
            raise PermissionError(13, "Permission denied")

        monkeypatch.setattr(models.Board, "save_atomic", boom)
        await pilot.press("u")
        await _settle(pilot)
        assert proj.stages == before_stages
        assert [t.id for t in app.board.tasks] == before_tasks
        assert proj.due_date == before_due
        assert len(app._undo_stack) == before_undo_len
        assert app.board.path.read_bytes() == before_board_bytes
        assert (hp.read_bytes() if hp.exists() else b"") == before_hist_bytes
