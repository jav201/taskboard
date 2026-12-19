"""incT3 — the lens across boards: keys, picker, lens and editing through the pilot.

US-5603 · HLR-5621..5629 · AT-5621..AT-5629 · TC-5981, TC-5982, TC-5984,
TC-5985, TC-5986, TC-5991, TC-5993, TC-5994, TC-5995, TC-5996, TC-5997,
TC-5999, TC-6000, TC-6001, TC-6002, TC-6004, TC-6005, TC-6007, TC-6008,
TC-6009, TC-6010, TC-6011, TC-6012, TC-6013, TC-6016, TC-6018, TC-6019,
TC-6020, TC-6021, TC-6022, TC-6023, TC-6024, TC-6025.

Every expected picker row, count, label, message, refusal, phase and freshness
value is read from `.dev-flow/2026-12-17-batch-01/incT3/examples/examples.json`.
Every test drives the real `TaskboardApp` through Textual's pilot over boards
under the test's own `tmp_path`; no real home or clipboard is touched.  The new
seams are reached lazily inside the test bodies.
"""
from __future__ import annotations

import importlib
import inspect
import json
from datetime import date
from pathlib import Path

from textual.widgets import Select

import palette_fixture as r0a   # incR0a: the palette's gather wait
from lens_fixture import (COM_DEPS, COM_SPEC, DEV_EXTRA_TASKS, DEV_SPEC,
                          EXAMPLES, OPS_SPEC, PHASES, app_custom, app_single,
                          app_three, app_unlisted, board_ids, build_three,
                          folder_snapshot, make_board, origin_dict)

SIZE = (118, 30)
DEV_ROW_PROBES = ["* every board"] + [
    f"# {r['tag']}" for r in EXAMPLES["picker"]["rows_open_dev"]
    if r["tag"] is not None
]
# R-E4-B8-4 (batch 2026-12-18-batch-01): New project moved to `Q` (R-E3-B8-1, LLR-5624.5
# amended), so its board-wide row is pressed as `Q`; its message keeps the key `p` it is
# filed under in incT3's examples. `p` (the Plan) refuses with P2's own message (TC-6804).
BOARD_WIDE = [dict(e, show="Q") if e["action"] == "add_project" else e
              for e in EXAMPLES["board_wide"]]
ROW_EDIT_KEYS = EXAMPLES["row_edit_keys"]


def _module(name: str):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name == name:
            raise AssertionError(f"{name} is missing") from None
        raise


def _need(module_name: str, symbol: str):
    obj = getattr(_module(module_name), symbol, None)
    assert obj is not None, f"{module_name}.{symbol} is missing"
    return obj


def _lens_board_cls():
    return _need("taskboard.lens", "LensBoard")


def _origin():
    return _need("taskboard.lens", "origin")


async def _settle(pilot, n: int = 2):
    for _ in range(n):
        await pilot.pause()


async def _press(pilot, *keys):
    for key in keys:
        await pilot.press(key)
        await _settle(pilot)


async def _enter_board(pilot, app, view: str = "4"):
    """Leave the multi-board home (if shown) and switch to `view`."""
    await _settle(pilot)
    if type(app.screen).__name__ == "BoardsHome":
        await _press(pilot, "escape")
    await _press(pilot, view)


async def _select(app, pilot, tid):
    app.selected_task_id = tid
    app.refresh_view()
    await _settle(pilot)


def _plain(widget) -> str:
    rendered = widget.render()
    if hasattr(rendered, "plain"):
        return rendered.plain
    content = getattr(widget, "content", None)
    if hasattr(content, "plain"):
        return content.plain
    return str(content if content is not None else rendered)


def _paint_lines(app) -> list[str]:
    strips = app.screen._compositor.render_strips(app.screen.size)
    return ["".join(seg.text for seg in strip) for strip in strips]


def _screen_text(app) -> str:
    return "\n".join(_paint_lines(app))


def _board_text(app) -> str:
    return _plain(app.query_one("#board"))


def _row_entries(app, probes):
    """[(probe, cursor?, text_from_marker)] for the painted picker rows."""
    lines = _paint_lines(app)
    out = []
    for probe in probes:
        idx = next((i for i, line in enumerate(lines)
                    if probe in line and ("project" in line or "open" in line)), None)
        assert idx is not None, (probe, lines)
        line = lines[idx]
        j = line.find(probe)
        start = max(0, j - 2)
        cursor = line[start:start + 2] == "▶ "
        out.append((probe, cursor, line[start:].rstrip()))
    return out


def _cursor_index(app, probes=DEV_ROW_PROBES) -> int:
    entries = _row_entries(app, probes)
    marked = [i for i, (_p, cur, _t) in enumerate(entries) if cur]
    assert len(marked) == 1, entries
    return marked[0]


def _assert_picker_lines(app, expected_lines, probes):
    entries = _row_entries(app, probes)
    assert len(entries) == len(expected_lines), entries
    for (_probe, _cur, got), want in zip(entries, expected_lines):
        assert got.startswith(want), (got, want)
    painted = _paint_lines(app)
    positions = []
    for probe in probes:
        idx = next((i for i, line in enumerate(painted)
                    if probe in line and ("project" in line or "open" in line)),
                   None)
        assert idx is not None, (probe, painted)
        positions.append(idx)
    assert positions == sorted(positions) and len(set(positions)) == len(positions), \
        ("painted picker rows out of order", list(zip(probes, positions)))


async def _pick(pilot, app, target_tag, probes=None):
    """Open `#`, move the cursor to `target_tag` (None = `*`) and press ↵."""
    probes = probes or DEV_ROW_PROBES
    want_probe = "* every board" if target_tag is None else f"# {target_tag}"
    await _press(pilot, "number_sign")
    await _settle(pilot)
    cur = _cursor_index(app, probes)
    target = probes.index(want_probe)
    if target > cur:
        for _ in range(target - cur):
            await _press(pilot, "down")
    elif target < cur:
        for _ in range(cur - target):
            await _press(pilot, "up")
    await _press(pilot, "enter")
    await _settle(pilot)


def _notes_since(app, before: int):
    return [(str(n.message), n.title, n.markup)
            for n in list(app._notifications)[before:]]


def _notes(app):
    return [(str(n.message), n.title, n.markup) for n in app._notifications]


def _lens_state(app):
    lens = app.board
    return (
        [(p.id, p.name, p.pinned, p.archived) for p in lens.projects],
        [(t.id, t.phase, t.priority, t.blocked, t.pinned, t.archived,
          t.due_date, t.project_id, tuple(t.depends_on)) for t in lens.tasks],
    )


def _files(paths):
    return {k: Path(p).read_bytes() for k, p in paths.items()}


def _folders(paths):
    return {k: folder_snapshot(Path(p).parent) for k, p in paths.items()}


def _lens_label(app):
    return getattr(app.board, "label", None)


def _lens_tag(app):
    return getattr(app, "lens_tag", "MISSING")


def _read_board(path):
    from taskboard.models import Board
    return Board.load(path)


def _write_board_data(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False),
                          encoding="utf-8")


def _add_tag(path, project_id, tag):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for proj in data["projects"]:
        if proj["id"] == project_id:
            tags = list(proj.get("tags", []))
            if tag not in tags:
                tags.append(tag)
            proj["tags"] = tags
    _write_board_data(path, data)


def _row_key(entry: str) -> str:
    return entry.split(",")[0]


# =========================================================================== #
# HLR-5621 — `#` opens the tag picker (TC-5981, TC-5982, TC-5984, TC-5985,
# TC-5986, TC-6018)
# =========================================================================== #
async def test_TC_5981_hash_opens_picker_in_kanban_and_gantt_and_guards(tmp_path):
    """TC-5981 (LLR-5621.1, LLR-5627.1): `#` opens TagPicker in kanban and
    gantt; it is inert behind home, the picker, the marks manager and a modal;
    check_action('tag_lens') is true on the main screen and false behind them."""
    TagPicker = _need("taskboard.modals", "TagPicker")
    app, _built = app_three(tmp_path / "guards")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        assert app.check_action("tag_lens", ()) is False
        await _press(pilot, "number_sign")
        assert type(app.screen).__name__ == "BoardsHome", "# behind home opened something"
        await _press(pilot, "escape")
        await _press(pilot, "4")
        assert app.check_action("tag_lens", ()) is True
        await _press(pilot, "number_sign")
        assert isinstance(app.screen, TagPicker)
        assert app.check_action("tag_lens", ()) is False
        await _press(pilot, "number_sign")          # behind the picker itself
        assert isinstance(app.screen, TagPicker)
        await _press(pilot, "escape")
        await _press(pilot, "3")                    # gantt
        assert app.check_action("tag_lens", ()) is True
        await _press(pilot, "number_sign")
        assert isinstance(app.screen, TagPicker)
        await _press(pilot, "escape")
        # behind the marks manager: `%` opens it, `#` stays inert
        await _press(pilot, "percent_sign")
        assert type(app.screen).__name__ == "MarksManager"
        assert app.check_action("tag_lens", ()) is False
        await _press(pilot, "number_sign")
        assert type(app.screen).__name__ == "MarksManager"
        await _press(pilot, "escape")
        # behind a modal
        await _press(pilot, "4")
        await _select(app, pilot, "t-sso")
        await _press(pilot, "e")
        assert type(app.screen).__name__ == "TaskModal"
        assert app.check_action("tag_lens", ()) is False
        await _press(pilot, "number_sign")
        assert type(app.screen).__name__ == "TaskModal"
        await _press(pilot, "escape")


async def test_TC_5981_initial_cursor_follows_the_lens_and_rows(tmp_path):
    """TC-5981 (LLR-5621.1): initial cursor is `picker.initial_cursor` — no lens,
    current acme, current `*`, current globex, and no tags anywhere."""
    ic = EXAMPLES["picker"]["initial_cursor"]
    app, _built = app_three(tmp_path / "cursor")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        assert _cursor_index(app, DEV_ROW_PROBES) == ic["no_lens"]
        await _press(pilot, "escape")

        await _pick(pilot, app, "acme")
        await _press(pilot, "number_sign")
        assert _cursor_index(app, DEV_ROW_PROBES) == ic["current_acme"]
        await _press(pilot, "escape")

        await _pick(pilot, app, None)
        await _press(pilot, "number_sign")
        assert _cursor_index(app, DEV_ROW_PROBES) == ic["current_every"]
        await _press(pilot, "escape")

        await _pick(pilot, app, "globex")
        await _press(pilot, "number_sign")
        assert _cursor_index(app, DEV_ROW_PROBES) == ic["current_globex"]
        await _press(pilot, "escape")

    no_tag_spec = [("p1", "Plain", "lime", [], [("t1", "One", "Doing")])]
    app2, _path = app_single(tmp_path / "notags", no_tag_spec, name="board.json")
    async with app2.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        await _press(pilot, "4")
        await _press(pilot, "number_sign")
        assert _cursor_index(app2, ["* every board"]) == ic["no_tags"]
        await _press(pilot, "escape")


async def test_TC_5982_picker_head_and_key_line_are_painted(tmp_path):
    """TC-5982 (LLR-5621.2): the painted head and key line equal `picker.head`
    and `picker.keys_line`."""
    app, _built = app_three(tmp_path / "head")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        text = _screen_text(app)
        assert EXAMPLES["picker"]["head"] in text
        assert EXAMPLES["picker"]["keys_line"] in text
        await _press(pilot, "escape")


async def test_TC_5983_painted_picker_lines_dev_ops_and_no_tags(tmp_path):
    """TC-5983 (LLR-5621.3): painted lines equal `lines_open_dev` for Desarrollo
    and `lines_open_ops` for Operación (cursor marker included), and no tags
    paints `no_tag_lines[0]`."""
    ex = EXAMPLES["picker"]
    app, _built = app_three(tmp_path / "dev")
    async with app.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        _assert_picker_lines(app, [r["line"] for r in ex["lines_open_dev"]],
                             DEV_ROW_PROBES)
        await _press(pilot, "escape")

    app_ops, _built_ops = app_three(tmp_path / "ops", open_id="ops")
    async with app_ops.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app_ops)
        await _press(pilot, "number_sign")
        _assert_picker_lines(app_ops, [r["line"] for r in ex["lines_open_ops"]],
                             DEV_ROW_PROBES)
        await _press(pilot, "escape")

    no_tag_spec = [("p1", "Plain", "lime", [], [("t1", "One", "Doing")])]
    app_nt, _built_nt = app_custom(tmp_path / "notags", [
        ("nt", "No tags", "lime", no_tag_spec, None, None)], open_id="nt")
    async with app_nt.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        await _press(pilot, "4")
        await _press(pilot, "number_sign")
        _assert_picker_lines(app_nt, ex["no_tag_lines"], ["* every board"])
        await _press(pilot, "escape")


async def test_TC_5984_cursor_moves_clamps_and_marks_only_the_cursor_row(tmp_path):
    """TC-5984 (LLR-5621.4): starting at 1, ↓→2, j→3, ↓ stays 3, ↑→2, k→1,
    k→0, ↑ stays 0; the `▶ ` marker is on the cursor row and nowhere else."""
    app, _built = app_three(tmp_path / "moves")
    before_bytes = None
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        before_bytes = {k: Path(p).read_bytes() for k, p in _built["paths"].items()}
        assert _cursor_index(app) == 1
        expected = [2, 3, 3, 2, 1, 0, 0]
        keys = ["down", "j", "down", "up", "k", "k", "up"]
        for key, want in zip(keys, expected):
            await _press(pilot, key)
            assert _cursor_index(app) == want, (key, want)
            entries = _row_entries(app, DEV_ROW_PROBES)
            assert sum(1 for _p, cur, _t in entries if cur) == 1
        assert {k: Path(p).read_bytes() for k, p in _built["paths"].items()} == before_bytes
        await _press(pilot, "escape")


async def test_TC_5985_enter_returns_choice_and_composes_the_two_lenses(tmp_path):
    """TC-5985 (LLR-5621.5): ↵ on `# acme` yields `"acme"` and the acme lens;
    ↵ on `* every board` yields `"*"` and the every-board lens."""
    lenses = EXAMPLES["lenses"]
    app, _built = app_three(tmp_path / "choose")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert type(app.screen).__name__ != "TagPicker"
        assert _lens_tag(app) == "acme"
        assert [p.id for p in app.board.projects] == lenses["acme"]["project_ids"]
        assert _lens_label(app) == (lenses["acme"]["label"], lenses["acme"]["label_colour"])
        await _press(pilot, "escape")

        await _pick(pilot, app, None)
        assert _lens_tag(app) == "*"
        assert [p.id for p in app.board.projects] == lenses["every"]["project_ids"]
        assert _lens_label(app) == (lenses["every"]["label"], lenses["every"]["label_colour"])


async def test_TC_5986_esc_cancels_and_writes_nothing(tmp_path):
    """TC-5986 (LLR-5621.6): `#` then `esc` returns with no lens and unchanged
    DEV bytes; from an acme lens `#`, two moves, `esc` keeps the lens and every
    board file byte-identical."""
    lenses = EXAMPLES["lenses"]
    app, built = app_three(tmp_path / "cancel")
    dev_path = built["paths"]["dev"]
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        before_dev = dev_path.read_bytes()
        await _press(pilot, "number_sign")
        await _press(pilot, "escape")
        assert type(app.screen).__name__ != "TagPicker"
        assert not isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) is None
        assert dev_path.read_bytes() == before_dev

        await _pick(pilot, app, "acme")
        files_before = _files(built["paths"])
        folders_before = _folders(built["paths"])
        tasks_before = [t.id for t in app.board.tasks]
        await _press(pilot, "number_sign")
        await _press(pilot, "down", "down")
        await _press(pilot, "escape")
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) == "acme"
        assert _lens_label(app) == (lenses["acme"]["label"], lenses["acme"]["label_colour"])
        assert [t.id for t in app.board.tasks] == tasks_before
        assert _files(built["paths"]) == files_before
        assert _folders(built["paths"]) == folders_before


async def test_TC_6018_width_cases_clip_many_rows_and_scroll_body(tmp_path):
    """TC-6018 (LLR-5621.7): the 24-char tag and two 60-char board names paint
    exactly rows_194/rows_118/rows_80 at those widths, each ≤ its width, the
    word field ends `…`; 12 tags give `many_rows_count` rows with head/key line
    still painted at 80×24."""
    wc = EXAMPLES["picker"]["width_cases"]
    long_spec_a = [("p-long1", "Long project one", "violet", [wc["tag"]],
                    [("t-long1", "Long task one", "Doing")])]
    long_spec_b = [("p-long2", "Long project two", "lime", [wc["tag"]],
                    [("t-long2", "Long task two", "Doing")])]
    specs = [
        ("long1", wc["boards"][0], "violet", long_spec_a, None, None),
        ("long2", wc["boards"][1], "lime", long_spec_b, None, None),
    ]
    for width in (194, 118, 80):
        app, built = app_custom(tmp_path / f"w{width}", specs, open_id="long1")
        async with app.run_test(size=(width, 30)) as pilot:
            await _enter_board(pilot, app)
            await _press(pilot, "number_sign")
            expected = wc[f"rows_{width}"]
            entries = _row_entries(app, ["* every board", "# tag-"])
            assert len(entries) == 2
            for (_probe, _cur, got), want in zip(entries, expected):
                assert got.startswith(want), (width, got, want)
                assert len(got[:len(want)]) <= width
            assert "…" in entries[1][2]
            await _press(pilot, "escape")

    many_spec = [
        (f"p{i:02d}", f"Project {i:02d}", "sky", [f"t{i:02d}"],
         [(f"task{i:02d}", f"Task {i:02d}", "Doing")])
        for i in range(1, 13)
    ]
    app_m, _path = app_single(tmp_path / "many", many_spec, name="board.json")
    async with app_m.run_test(size=(80, 24)) as pilot:
        await _settle(pilot)
        await _press(pilot, "4")
        await _press(pilot, "number_sign")
        entries = _row_entries(app_m, ["* every board"] + [
            f"# t{i:02d}" for i in range(1, 13)
        ])
        assert len(entries) == EXAMPLES["picker"]["many_rows_count"]
        text = _screen_text(app_m)
        assert EXAMPLES["picker"]["head"] in text
        assert EXAMPLES["picker"]["keys_line"] in text
        scrollables = [w for w in app_m.screen.walk_children()
                       if str(w.styles.overflow_y) in ("auto", "scroll")]
        assert scrollables, "the picker rows are not in a vertically scrolling body"
        await _press(pilot, "escape")


# =========================================================================== #
# HLR-5622 / LLR-5622.5 — edits in a lens recompose it (TC-5991, TC-5996)
# =========================================================================== #
async def test_TC_5991_edit_saved_in_lens_recomposes_and_moves_selection(tmp_path):
    """TC-5991 (LLR-5622.5): editing own `t-sso` to `p-app` drops it from the
    acme lens, recomposes the task ids, keeps the label word and selects
    `recompose.selection`; foreign files stay byte-identical."""
    rec = EXAMPLES["recompose"]
    lenses = EXAMPLES["lenses"]
    app, built = app_three(tmp_path / "recompose")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert [t.id for t in app.board.tasks] == rec["before_task_ids"]
        await _select(app, pilot, "t-sso")
        com_before = built["paths"]["com"].read_bytes()
        ops_before = built["paths"]["ops"].read_bytes()
        await _press(pilot, "e")
        assert type(app.screen).__name__ == "TaskModal"
        app.screen.query_one("#f-project", Select).value = "p-app"
        await _settle(pilot)
        await _press(pilot, "alt+s")
        assert type(app.screen).__name__ != "TaskModal"
        assert [t.id for t in app.board.tasks] == rec["after_task_ids"]
        assert rec["removed"] == [tid for tid in rec["before_task_ids"]
                                  if tid not in [t.id for t in app.board.tasks]]
        assert app.selected_task_id == rec["selection"]
        assert _lens_label(app) == (rec["label"], lenses["acme"]["label_colour"])
        assert built["paths"]["com"].read_bytes() == com_before
        assert built["paths"]["ops"].read_bytes() == ops_before
    saved = _read_board(built["paths"]["dev"])
    assert saved.task_by_id("t-sso").project_id == "p-app"


async def test_TC_5996_editor_reads_open_board_projects_phases_people_marks(tmp_path):
    """TC-5996 (LLR-5624.3): `#f-project` offers only Inbox + DEV's projects,
    `#f-phase` offers DEV's own phases (never the merged lens list), people and
    marks are the open board's; saving p-app writes DEV only and recomposes."""
    rec = EXAMPLES["recompose"]
    specs = [
        ("dev", "Desarrollo", "sky", DEV_SPEC, PHASES,
         {"extra_tasks": DEV_EXTRA_TASKS}),
        ("com", "Comercial", "lime", COM_SPEC, ["Backlog", "Doing", "Shipped"],
         {"deps": COM_DEPS}),
        ("ops", "Operación", "violet", OPS_SPEC, ["Idea", "Doing", "Done"], None),
    ]
    app, built = app_custom(tmp_path / "editor", specs, open_id="dev")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert "Idea" in [str(p) for p in app.board.phases]
        await _select(app, pilot, "t-sso")
        await _press(pilot, "e")
        assert type(app.screen).__name__ == "TaskModal"
        modal = app.screen
        proj_sel = modal.query_one("#f-project", Select)
        proj_values = [v for _p, v in proj_sel._options]
        assert proj_values == ["__none__", "p-portal", "p-app", "p-ingest", "p-infra"]
        assert "com:c-acme" not in proj_values and "ops:o-acme" not in proj_values
        phase_sel = modal.query_one("#f-phase", Select)
        phase_values = [v for _p, v in phase_sel._options]
        assert phase_values == PHASES
        assert "Idea" not in phase_values and "Shipped" not in phase_values
        assert modal._people is app.people and modal._marks is app.marks
        com_before = built["paths"]["com"].read_bytes()
        ops_before = built["paths"]["ops"].read_bytes()
        proj_sel.value = "p-app"
        await _settle(pilot)
        await _press(pilot, "alt+s")
        assert [t.id for t in app.board.tasks] == rec["after_task_ids"]
        assert app.selected_task_id == rec["selection"]
        assert built["paths"]["com"].read_bytes() == com_before
        assert built["paths"]["ops"].read_bytes() == ops_before
    saved = _read_board(built["paths"]["dev"])
    assert saved.task_by_id("t-sso").project_id == "p-app"


# =========================================================================== #
# HLR-5623 / LLR-5623.2, LLR-5623.3 — label in the head, directories
# (TC-5993, TC-6019)
# =========================================================================== #
async def test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag(tmp_path):
    """TC-5993 (LLR-5623.2): Board.label is the lens tuple; kanban and gantt
    heads at 194 columns hold `# acme`; `*` and the solo fixture give the
    every/solo labels."""
    lenses = EXAMPLES["lenses"]
    app, _built = app_three(tmp_path / "heads")
    async with app.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert app.board.label == (lenses["acme"]["label"], lenses["acme"]["label_colour"])
        kanban_head = "\n".join(_board_text(app).split("\n")[:2])
        assert "# acme" in kanban_head
        assert "3 boards" in kanban_head
        await _press(pilot, "3")
        gantt_head = "\n".join(_board_text(app).split("\n")[:2])
        assert "# acme" in gantt_head
        assert app.board.label == (lenses["acme"]["label"], lenses["acme"]["label_colour"])
        await _press(pilot, "4")
        await _press(pilot, "escape")                 # leave lens
        await _pick(pilot, app, None)
        assert app.board.label == (lenses["every"]["label"], lenses["every"]["label_colour"])

    solo_spec = [("p1", "Solo", "lime", ["acme"], [("t1", "One", "Doing")])]
    app_s, _path = app_single(tmp_path / "solo", solo_spec, name="solo.json")
    async with app_s.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        await _press(pilot, "4")
        await _press(pilot, "number_sign")
        await _press(pilot, "enter")                  # cursor is on the acme row
        assert app_s.board.label == (lenses["solo"]["label"], lenses["solo"]["label_colour"])


async def test_TC_6019_label_board_keeps_lens_label_and_directories(tmp_path):
    """TC-6019 (LLR-5623.3): with the acme lens on, B + rename another board +
    save, or B + archive another board, then esc keeps the lens label tuple;
    lens board and real open board carry the app's people/marks directories."""
    lenses = EXAMPLES["lenses"]
    app, built = app_three(tmp_path / "label")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")

        await _press(pilot, "B")
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "right")                  # dev -> com
        await _press(pilot, "e")
        assert type(app.screen).__name__ == "BoardForm"
        app.screen.query_one("#bf-name").value = "Comercial Renombrado"
        await _settle(pilot)
        await _press(pilot, "enter")
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "escape")
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) == "acme"
        assert app.board.label == (lenses["acme"]["label"], lenses["acme"]["label_colour"])
        home = getattr(app, "_lens_home_board", None)
        assert home is not None
        assert app.board.people is app.people.people
        assert app.board.marks is app.marks.marks
        assert home.people is app.people.people
        assert home.marks is app.marks.marks

        await _press(pilot, "B")
        await _press(pilot, "right")
        await _press(pilot, "x")
        assert type(app.screen).__name__ == "ConfirmModal"
        await _press(pilot, "y")
        await _press(pilot, "escape")
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) == "acme"
        assert app.board.label == (lenses["acme"]["label"], lenses["acme"]["label_colour"])


# =========================================================================== #
# HLR-5624 — editing in a lens: refusals, own edits, board-wide keys, undo
# (TC-5994, TC-5995, TC-5997, TC-6020, TC-6021)
# =========================================================================== #
async def test_TC_5994_foreign_row_refuses_all_thirteen_keys_and_clips_title(tmp_path):
    """TC-5994 (LLR-5624.1): each of the 13 row edit keys on `ops:t-mesa`
    shows `refusal.text`, changes nothing, pushes no undo entry and saves no
    file; a long title shows `refusal.clipped_text` (clip(title, 40))."""
    refusal = EXAMPLES["refusal"]
    app, built = app_three(tmp_path / "refuse")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        files_before = _files(built["paths"])
        state_before = _lens_state(app)
        undo_before = len(app._undo_stack)
        for entry in ROW_EDIT_KEYS:
            key = _row_key(entry)
            before = len(app._notifications)
            await _press(pilot, key)
            notes = _notes_since(app, before)
            assert notes, (key, "no notice")
            assert any(msg == refusal["text"] for msg, _t, _m in notes), (key, notes)
            assert all(markup is False for _msg, _t, markup in notes), (key, notes)
            assert type(app.screen).__name__ not in ("TaskModal", "ConfirmModal"), key
            assert _lens_state(app) == state_before, key
            assert len(app._undo_stack) == undo_before, key
            assert _files(built["paths"]) == files_before, key
            assert _lens_tag(app) == "acme" and isinstance(app.board, _lens_board_cls())

    # the clipped long title
    ops_long = [
        (pid, name, color, tags,
         [(tid, refusal["long_title"] if tid == "t-mesa" else title, phase)
          for tid, title, phase in tasks])
        for pid, name, color, tags, tasks in OPS_SPEC
    ]
    specs = [
        ("dev", "Desarrollo", "sky", DEV_SPEC, None,
         {"extra_tasks": DEV_EXTRA_TASKS}),
        ("com", "Comercial", "lime", COM_SPEC, None, {"deps": COM_DEPS}),
        ("ops", "Operación", "violet", ops_long, None, None),
    ]
    app2, _built2 = app_custom(tmp_path / "long", specs, open_id="dev")
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app2)
        await _pick(pilot, app2, "acme")
        await _select(app2, pilot, "ops:t-mesa")
        before = len(app2._notifications)
        await _press(pilot, "]")
        notes = _notes_since(app2, before)
        assert any(msg == refusal["clipped_text"] for msg, _t, _m in notes), notes


async def test_TC_5995_own_row_edit_keys_apply_to_dev_only(tmp_path):
    """TC-5995 (LLR-5624.2): each of the 13 base row edit keys on own `t-sso`
    produces its shipped effect on DEV and saves DEV only; foreign files stay
    byte-identical."""
    from taskboard.models import next_priority
    dev_own = [
        (pid, name, color, tags,
         [(tid, title, phase, "2026-12-17") if tid == "t-sso"
          else (tid, title, phase) for tid, title, phase in tasks])
        for pid, name, color, tags, tasks in DEV_SPEC
    ]
    specs = [
        ("dev", "Desarrollo", "sky", dev_own, None,
         {"extra_tasks": DEV_EXTRA_TASKS}),
        ("com", "Comercial", "lime", COM_SPEC, None, {"deps": COM_DEPS}),
        ("ops", "Operación", "violet", OPS_SPEC, None, None),
    ]
    for i, entry in enumerate(ROW_EDIT_KEYS):
        key = _row_key(entry)
        root = tmp_path / f"own{i}"
        app, built = app_custom(root, specs, open_id="dev")
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _enter_board(pilot, app)
            await _pick(pilot, app, "acme")
            await _select(app, pilot, "t-sso")
            com_before = built["paths"]["com"].read_bytes()
            ops_before = built["paths"]["ops"].read_bytes()
            com_folder = folder_snapshot(built["folders"]["com"])
            ops_folder = folder_snapshot(built["folders"]["ops"])
            dev_before = built["paths"]["dev"].read_bytes()
            before_notes = len(app._notifications)
            await _press(pilot, key)
            assert isinstance(app.board, _lens_board_cls()) and _lens_tag(app) == "acme", key
            assert built["paths"]["com"].read_bytes() == com_before, key
            assert built["paths"]["ops"].read_bytes() == ops_before, key
            assert folder_snapshot(built["folders"]["com"]) == com_folder, key
            assert folder_snapshot(built["folders"]["ops"]) == ops_folder, key

            saved = _read_board(built["paths"]["dev"])
            task = saved.task_by_id("t-sso")
            if key == "e":
                assert type(app.screen).__name__ == "TaskModal", key
                await _press(pilot, "escape")
                assert built["paths"]["dev"].read_bytes() == dev_before
            elif key == "delete":
                assert type(app.screen).__name__ == "ConfirmModal", key
                await _press(pilot, "y")
                assert _read_board(built["paths"]["dev"]).task_by_id("t-sso") is None
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "[":
                assert task.phase == "Next", task.phase
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "]":
                assert task.phase == "Review", task.phase
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "!":
                assert task.priority == next_priority("normal")
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "b":
                assert task.blocked is True
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "+":
                assert task.due_date != "2026-12-17"
                assert date.fromisoformat(task.due_date) > date(2026, 12, 17)
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "-":
                assert task.due_date != "2026-12-17"
                assert date.fromisoformat(task.due_date) < date(2026, 12, 17)
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "x":
                assert task.archived is True
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "t":
                assert task.pinned is True
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "T":
                assert saved.project_by_id("p-portal").pinned is True
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "M":
                assert task.milestone is True
                assert built["paths"]["dev"].read_bytes() != dev_before
            elif key == "m":
                notes = _notes_since(app, before_notes)
                assert any("m re-applies the last date move — nothing to re-apply" in msg
                           for msg, _t, _m in notes), notes
                assert built["paths"]["dev"].read_bytes() == dev_before
            else:
                raise AssertionError(f"unexpected row edit key {key!r}")


async def test_TC_5997_link_refused_in_kanban_and_gantt(tmp_path):
    """TC-5997 (LLR-5624.4): `L` on any row in a lens is refused with
    `board_wide_refusal.messages["L"]`, opens no LinkPicker/GanttLinkMode,
    changes no file, in both kanban and gantt."""
    message = EXAMPLES["board_wide_refusal"]["messages"]["L"]
    title = EXAMPLES["board_wide_refusal"]["title"]
    app, built = app_three(tmp_path / "link")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "t-sso")
        files_before = _files(built["paths"])
        for view in ("kanban", "gantt"):
            if view == "gantt":
                await _press(pilot, "3")
            before = len(app._notifications)
            await _press(pilot, "L")
            notes = _notes_since(app, before)
            assert any(msg == message and ntitle == title and markup is False
                       for msg, ntitle, markup in notes), (view, notes)
            assert type(app.screen).__name__ not in ("LinkPicker", "GanttLinkMode"), view
            assert _files(built["paths"]) == files_before, view
            assert isinstance(app.board, _lens_board_cls()), view


async def test_TC_6026_details_modal_L_refused_in_a_lens(tmp_path):
    """TC-6026 (LLR-5624.4): `L` inside TaskDetails opened on an own row of
    a lens is refused in the kanban and the gantt with
    `board_wide_refusal.messages["L"]` (title `# acme`, markup off), opens no
    LinkPicker/GanttLinkMode and leaves every board file byte-identical."""
    message = EXAMPLES["board_wide_refusal"]["messages"]["L"]
    title = EXAMPLES["board_wide_refusal"]["title"]
    app, built = app_three(tmp_path / "detailL")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "t-sso")
        files_before = _files(built["paths"])
        for view in ("kanban", "gantt"):
            if view == "gantt":
                await _press(pilot, "3")
            await _press(pilot, "enter")
            assert type(app.screen).__name__ == "TaskDetails", view
            before = len(app._notifications)
            await _press(pilot, "L")
            notes = _notes_since(app, before)
            assert any(msg == message and ntitle == title and markup is False
                       for msg, ntitle, markup in notes), (view, notes)
            assert type(app.screen).__name__ == "TaskDetails", view
            assert not any(type(s).__name__ in ("LinkPicker", "GanttLinkMode")
                           for s in app.screen_stack), view
            assert _files(built["paths"]) == files_before, view
            assert isinstance(app.board, _lens_board_cls()), view
            if view == "kanban":
                await _press(pilot, "escape")
                assert type(app.screen).__name__ != "TaskDetails"


async def test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows(tmp_path):
    """TC-6020 (LLR-5624.5): each of the 10 board-wide key entries refuses on
    an own row and on `ops:t-mesa` with its exact message and title `# acme`
    (and `every board` for the `*` lens), opens no modal, changes nothing."""
    refusal = EXAMPLES["board_wide_refusal"]
    app, built = app_three(tmp_path / "wide")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        files_before = _files(built["paths"])
        state_before = _lens_state(app)
        undo_before = len(app._undo_stack)
        for row_id in ("t-sso", "ops:t-mesa"):
            await _select(app, pilot, row_id)
            for entry in BOARD_WIDE:
                key = entry["show"]
                before = len(app._notifications)
                await _press(pilot, key)
                notes = _notes_since(app, before)
                want = refusal["messages"][entry["keys"]]
                assert any(msg == want and ntitle == refusal["title"]
                           and markup is False for msg, ntitle, markup in notes), \
                    (row_id, key, notes)
                assert type(app.screen).__name__ not in (
                    "TaskModal", "ProjectPicker", "PhaseEditor", "ConfirmModal",
                    "MoveTarget", "LinkPicker", "GanttLinkMode", "TemplatePicker"), \
                    (row_id, key)
                assert _lens_state(app) == state_before, (row_id, key)
                assert len(app._undo_stack) == undo_before, (row_id, key)
                assert _files(built["paths"]) == files_before, (row_id, key)
                assert _lens_tag(app) == "acme", (row_id, key)
        # every-board title
        app.clear_notifications()
        await _settle(pilot)
        await _press(pilot, "escape")
        await _pick(pilot, app, None)
        await _select(app, pilot, "t-sso")
        for entry in BOARD_WIDE:
            key = entry["show"]
            before = len(app._notifications)
            await _press(pilot, key)
            notes = _notes_since(app, before)
            want = refusal["messages"][entry["keys"]]
            assert any(msg == want and ntitle == refusal["every_title"]
                       and markup is False for msg, ntitle, markup in notes), (key, notes)


async def test_TC_6028_I_templates_refused_in_a_lens(tmp_path):
    """TC-6028 (LLR-5624.7): `I` (templates) in a lens is refused on an own
    row and on a foreign row with `Templates works on one board — esc leaves
    the lens first.` (title `# acme`, markup off), opens no TemplatePicker and
    leaves every board file byte-identical."""
    i_entry = next(e for e in BOARD_WIDE if e["keys"] == "I")
    message = i_entry["message"]
    assert message == "Templates works on one board — esc leaves the lens first."
    title = EXAMPLES["board_wide_refusal"]["title"]
    app, built = app_three(tmp_path / "templates")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        files_before = _files(built["paths"])
        state_before = _lens_state(app)
        for row_id in ("t-sso", "ops:t-mesa"):
            await _select(app, pilot, row_id)
            before = len(app._notifications)
            await _press(pilot, "I")
            notes = _notes_since(app, before)
            assert any(msg == message and ntitle == title and markup is False
                       for msg, ntitle, markup in notes), (row_id, notes)
            assert type(app.screen).__name__ not in ("TemplatePicker", "TemplateEditor"), row_id
            assert not any(type(s).__name__ in ("TemplatePicker", "TemplateEditor")
                           for s in app.screen_stack), row_id
            assert _lens_state(app) == state_before, row_id
            assert _files(built["paths"]) == files_before, row_id
            assert _lens_tag(app) == "acme", row_id


async def test_TC_6021_undo_restores_only_open_board_entry_in_lens(tmp_path):
    """TC-6021 (LLR-5624.6): after own `]` on t-sso, `u` restoring Doing on DEV
    and in the lens, shrinks the undo stack and leaves COM/OPS untouched; with
    no open-board entry shows `Nothing to undo.` and writes nothing."""
    lu = EXAMPLES["lens_undo"]
    app, built = app_three(tmp_path / "undo")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, lu["task"])
        assert next(t for t in app.board.tasks if t.id == lu["task"]).phase == lu["before"]
        com_before = built["paths"]["com"].read_bytes()
        ops_before = built["paths"]["ops"].read_bytes()
        await _press(pilot, "]")
        assert next(t for t in app.board.tasks if t.id == lu["task"]).phase == lu["after_move"]
        assert _read_board(built["paths"]["dev"]).task_by_id(lu["task"]).phase == lu["after_move"]
        stack_before = len(app._undo_stack)
        await _press(pilot, "u")
        assert len(app._undo_stack) == stack_before - 1
        assert next(t for t in app.board.tasks if t.id == lu["task"]).phase == lu["after_undo"]
        assert _read_board(built["paths"]["dev"]).task_by_id(lu["task"]).phase == lu["after_undo"]
        assert built["paths"]["com"].read_bytes() == com_before
        assert built["paths"]["ops"].read_bytes() == ops_before

        files_before = _files(built["paths"])
        state_before = _lens_state(app)
        before = len(app._notifications)
        await _press(pilot, "u")
        notes = _notes_since(app, before)
        assert any(msg == "Nothing to undo." for msg, _t, _m in notes), notes
        assert _files(built["paths"]) == files_before
        assert _lens_state(app) == state_before


# =========================================================================== #
# HLR-5625 — nothing writes another board's file (TC-5999)
# =========================================================================== #
async def test_TC_5999_nothing_writes_another_boards_file_in_a_session(tmp_path):
    """TC-5999 (LLR-5625.2): across entering, moving, refusing all foreign row
    and board-wide keys, editing own rows, undo, search, focus and leaving,
    every non-open board's file and folder are byte-identical and no entry is
    added beside it."""
    app, built = app_three(tmp_path / "nowrite")
    com_path, ops_path = built["paths"]["com"], built["paths"]["ops"]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        com_before, ops_before = com_path.read_bytes(), ops_path.read_bytes()
        com_folder = folder_snapshot(built["folders"]["com"])
        ops_folder = folder_snapshot(built["folders"]["ops"])
        await _pick(pilot, app, "acme")
        # move the cursor
        await _press(pilot, "down", "up")
        # all 13 row edit keys on a foreign row
        await _select(app, pilot, "ops:t-mesa")
        for entry in ROW_EDIT_KEYS:
            await _press(pilot, _row_key(entry))
        # all 10 board-wide keys on the foreign row and on an own row
        for entry in BOARD_WIDE:
            await _press(pilot, entry["show"])
        await _select(app, pilot, "t-sso")
        for entry in BOARD_WIDE:
            await _press(pilot, entry["show"])
        # edit an own row and undo
        await _press(pilot, "]", "!", "x")
        await _press(pilot, "u")
        # search, focus, clear both and leave the lens
        await _press(pilot, "slash", *"sso", "alt+s")
        assert app.search_query == "sso"
        await _press(pilot, "F")
        assert app.focused_project_id is not None
        await _press(pilot, "escape")                 # clear search
        await _press(pilot, "escape")                 # clear focus
        await _press(pilot, "escape")                 # leave lens
        assert not isinstance(app.board, _lens_board_cls())
        assert com_path.read_bytes() == com_before
        assert ops_path.read_bytes() == ops_before
        assert folder_snapshot(built["folders"]["com"]) == com_folder
        assert folder_snapshot(built["folders"]["ops"]) == ops_folder
    # DEV changed for the own saves/undo, holding no prefixed id / foreign row
    dev_data = json.loads(built["paths"]["dev"].read_text(encoding="utf-8"))
    ids = ([p["id"] for p in dev_data["projects"]]
           + [t["id"] for t in dev_data["tasks"]])
    assert not any(":" in str(i) for i in ids)
    assert all(p["name"] not in ("Contrato Acme", "Soporte Acme")
               for p in dev_data["projects"])


# =========================================================================== #
# HLR-5626 — jumping and leaving (TC-6000, TC-6001, TC-6002, TC-6025)
# =========================================================================== #
async def test_TC_6000_enter_on_a_foreign_row_opens_it_on_its_board(tmp_path):
    """TC-6000 (LLR-5626.1): ↵ on `ops:t-mesa` leaves the lens, opens ops and
    selects `t-mesa`; on `com:t-renov` opens com and selects `t-renov`."""
    jump = EXAMPLES["jump"]
    lenses = EXAMPLES["lenses"]
    for i, (tid, bid, original) in enumerate((
            ("ops:t-mesa", jump["board_id"], jump["task_id"]),
            ("com:t-renov", "com", "t-renov"))):
        app, built = app_three(tmp_path / f"jump{i}")
        async with app.run_test(size=(118, 30)) as pilot:
            await _enter_board(pilot, app)
            await _pick(pilot, app, "acme")
            await _select(app, pilot, tid)
            await _press(pilot, "enter")
            assert not isinstance(app.board, _lens_board_cls())
            assert _lens_tag(app) is None
            assert app.board_id == bid
            assert app.selected_task_id == original
            assert app.board.label != (lenses["acme"]["label"], "lens")


async def test_TC_6001_esc_clears_search_then_focus_then_the_lens(tmp_path):
    """TC-6001 (LLR-5626.2): with search `sso` and focus `p-portal` on the
    acme lens, first esc clears search and keeps lens/focus; second clears
    focus and keeps the lens; third leaves the lens."""
    lenses = EXAMPLES["lenses"]
    app, _built = app_three(tmp_path / "escorder")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        app.search_query = "sso"
        app.focused_project_id = "p-portal"
        app.refresh_view()
        await _settle(pilot)
        await _press(pilot, "escape")
        assert app.search_query is None
        assert app.focused_project_id == "p-portal"
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_label(app) == (lenses["acme"]["label"], "lens")
        await _press(pilot, "escape")
        assert app.search_query is None and app.focused_project_id is None
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_label(app) == (lenses["acme"]["label"], "lens")
        await _press(pilot, "escape")
        assert not isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) is None
        assert app.board.label != (lenses["acme"]["label"], "lens")


async def test_TC_6002_leaving_restores_open_board_and_previous_selection(tmp_path):
    """TC-6002 (LLR-5626.3): DEV selected t-sso, enter lens, select foreign
    ops:t-mesa, esc → DEV with t-sso selected and DEV bytes unchanged; after
    deleting own t-pdf in the lens and esc, selection is DEV's shipped first
    task and t-pdf is gone from DEV's file."""
    app, built = app_three(tmp_path / "leave")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _select(app, pilot, "t-sso")
        dev_before = built["paths"]["dev"].read_bytes()
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        await _press(pilot, "escape")
        assert not isinstance(app.board, _lens_board_cls())
        assert app.board_id == "dev"
        assert app.selected_task_id == "t-sso"
        assert _lens_label(app) != (EXAMPLES["lenses"]["acme"]["label"], "lens")
        assert built["paths"]["dev"].read_bytes() == dev_before

    app2, built2 = app_three(tmp_path / "leave2")
    async with app2.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app2)
        await _select(app2, pilot, "t-pdf")
        await _pick(pilot, app2, "acme")
        await _select(app2, pilot, "t-pdf")
        await _press(pilot, "delete")
        assert type(app2.screen).__name__ == "ConfirmModal"
        await _press(pilot, "y")
        assert _read_board(built2["paths"]["dev"]).task_by_id("t-pdf") is None
        await _press(pilot, "escape")
        assert not isinstance(app2.board, _lens_board_cls())
        first = _read_board(built2["paths"]["dev"]).visible_tasks(False)[0].id
        assert app2.selected_task_id == first
        assert app2.selected_task_id != "ops:t-mesa"


async def test_TC_6022_reentry_keeps_home_and_prev_selection_empty_lens_none(tmp_path):
    """TC-6022 (LLR-5626.4): re-entry with `#` → `*` keeps the original home
    board and pre-lens selection; leaving restores DEV/t-sso and clears the
    saved state; an empty lens has no selection and esc returns to DEV/t-sso."""
    app, built = app_three(tmp_path / "reentry")
    dev_real_probe = built["paths"]["dev"]
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _select(app, pilot, "t-sso")
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        await _pick(pilot, app, None)                 # re-entry keeps state
        assert getattr(app, "_lens_home_board").path == dev_real_probe
        assert getattr(app, "_lens_prev_selection") == "t-sso"
        await _press(pilot, "escape")
        assert not isinstance(app.board, _lens_board_cls())
        assert app.board_id == "dev"
        assert app.selected_task_id == "t-sso"
        assert _lens_tag(app) is None
        assert getattr(app, "_lens_home_board", None) is None
        assert getattr(app, "_lens_prev_selection", None) is None

    # empty lens: a foreign-only tag becomes unreadable between # and ↵
    app2, built2 = app_three(tmp_path / "empty")
    async with app2.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app2)
        await _select(app2, pilot, "t-sso")
        await _press(pilot, "number_sign")
        cur = _cursor_index(app2)
        target = DEV_ROW_PROBES.index("# globex")
        for _ in range(target - cur):
            await _press(pilot, "down")
        built2["paths"]["com"].write_text("{bad", encoding="utf-8")
        built2["paths"]["ops"].write_text("{bad", encoding="utf-8")
        await _press(pilot, "enter")
        assert isinstance(app2.board, _lens_board_cls())
        assert list(app2.board.projects) == [] and list(app2.board.tasks) == []
        assert app2.selected_task_id is None
        await _press(pilot, "escape")
        assert not isinstance(app2.board, _lens_board_cls())
        assert app2.board_id == "dev"
        assert app2.selected_task_id == "t-sso"


async def test_TC_6025_jump_failure_keeps_lens_and_names_the_target(tmp_path,
                                                                    monkeypatch):
    """TC-6025 (LLR-5626.5, E3-T3-19): when the target board disappears or
    becomes unreadable between compose and ↵, the lens, label and selection
    stay and the notice is `jump_failure.missing` / `jump_failure.unreadable`;
    a failed link migration rolls the lens back."""
    from taskboard import app as app_module
    from taskboard.models import LinkMigration
    jf = EXAMPLES["jump_failure"]
    lens_tuple = (EXAMPLES["lenses"]["acme"]["label"], "lens")
    app, built = app_three(tmp_path / "jumpfail")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        label_before = _lens_label(app)
        assert label_before == lens_tuple
        built["paths"]["ops"].unlink()
        before = len(app._notifications)
        await _press(pilot, "enter")
        notes = _notes_since(app, before)
        assert any(msg == jf["missing"] and markup is False
                   for msg, _t, markup in notes), notes
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) == "acme"
        assert _lens_label(app) == lens_tuple
        assert app.selected_task_id == "ops:t-mesa"

        built["paths"]["ops"].write_text("{bad", encoding="utf-8")
        before = len(app._notifications)
        await _press(pilot, "enter")
        notes = _notes_since(app, before)
        assert any(msg == jf["unreadable"] and markup is False
                   for msg, _t, markup in notes), notes
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_label(app) == lens_tuple
        assert app.selected_task_id == "ops:t-mesa"

    # failed link migration on the target board: rollback restores the lens
    app2, built2 = app_three(tmp_path / "jumpfail2")
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app2)
        await _pick(pilot, app2, "acme")
        await _select(app2, pilot, "ops:t-mesa")
        real = app_module.run_link_migration

        def failing(board):
            if Path(board.path) == built2["paths"]["ops"]:
                return LinkMigration([], error="disk full")
            return real(board)

        monkeypatch.setattr(app_module, "run_link_migration", failing)
        await _press(pilot, "enter")
        assert isinstance(app2.board, _lens_board_cls())
        assert _lens_tag(app2) == "acme"
        assert _lens_label(app2) == lens_tuple
        assert getattr(app2, "_lens_home_board").path == built2["paths"]["dev"]


# =========================================================================== #
# HLR-5627 — `%` marks manager, picker inert keys, palette/help fallback
# (TC-6004, TC-6005, TC-6006)
# =========================================================================== #
async def test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert(tmp_path):
    """TC-6004 (LLR-5627.2): `%` on the home opens MarksManager; `%` closes it;
    `esc` closes it; `#` while open leaves it open and opens no tag picker."""
    from taskboard.app import MarksManager
    bound = {}
    for b in MarksManager.BINDINGS:
        key = b.key if hasattr(b, "key") else b[0]
        action = b.action if hasattr(b, "action") else b[1]
        for part in key.split(","):
            bound[part.strip()] = action
    assert "percent_sign" in bound and "escape" in bound
    assert "number_sign" not in bound

    app, _built = app_three(tmp_path / "manager")
    async with app.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "percent_sign")
        assert isinstance(app.screen, MarksManager)
        await _press(pilot, "percent_sign")
        assert not isinstance(app.screen, MarksManager)
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "percent_sign")
        assert isinstance(app.screen, MarksManager)
        await _press(pilot, "escape")
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "escape")                 # main screen
        await _press(pilot, "percent_sign")
        assert isinstance(app.screen, MarksManager)
        await _press(pilot, "number_sign")
        assert isinstance(app.screen, MarksManager)
        assert type(app.screen).__name__ != "TagPicker"
        await _press(pilot, "escape")


async def test_TC_6005_other_keys_in_the_picker_change_nothing(tmp_path):
    """TC-6005 (LLR-5627.3): pressing x, a, [, ], space, q, B and / in the open
    picker leaves it up with its rows and cursor unchanged and every board file
    byte-identical."""
    app, built = app_three(tmp_path / "inert")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        entries_before = _row_entries(app, DEV_ROW_PROBES)
        cursor_before = _cursor_index(app)
        files_before = _files(built["paths"])
        for key in ("x", "a", "[", "]", "space", "q", "B", "slash"):
            await _press(pilot, key)
            assert type(app.screen).__name__ == "TagPicker", key
            assert _row_entries(app, DEV_ROW_PROBES) == entries_before, key
            assert _cursor_index(app) == cursor_before, key
            assert _files(built["paths"]) == files_before, key
        await _press(pilot, "escape")


async def test_TC_6006_palette_opens_each_screen_and_help_lists_both(tmp_path):
    """TC-6006 (LLR-5627.4): choosing each palette command opens its screen;
    `?` global line holds `% Milestone classes` and the per-view Keys band in
    kanban and gantt holds `# Tags`."""
    from textual.command import CommandPalette
    from taskboard.modals import HelpModal
    # re-baselined (incR0a, R-OWN-9-1 / R-E1-R0-2, A-R0a-5): `?` in the help opens the
    # `ctrl+p` palette (Textual's `CommandPalette`); a typed word is searched before `↵`
    pal = EXAMPLES["palette"]
    app, _built = app_three(tmp_path / "palette")
    async with app.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app)

        # help modal in kanban
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, HelpModal)
        await _settle(pilot, 3)
        glob = _plain(app.screen.query_one("#help-global"))
        band = _plain(app.screen.query_one("#help-keys"))
        assert pal["help_global"][0] in " ".join(glob.split()), glob
        assert pal["help_view_keys"]["kanban"][0] in " ".join(band.split()), band
        # palette -> `# Tags` opens TagPicker
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, CommandPalette)
        await _press(pilot, *"tags")
        await r0a.settled(pilot)
        await _press(pilot, "enter")
        assert type(app.screen).__name__ == "TagPicker"
        await _press(pilot, "escape")
        while type(app.screen).__name__ in ("HelpModal", "CommandPalette"):
            await _press(pilot, "escape")
        # palette -> `% Milestone classes` opens MarksManager
        await _press(pilot, "question_mark")
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, CommandPalette)
        await _press(pilot, *"classes")
        await r0a.settled(pilot)
        await _press(pilot, "enter")
        assert type(app.screen).__name__ == "MarksManager"
        await _press(pilot, "escape")
        while type(app.screen).__name__ in ("HelpModal", "CommandPalette"):
            await _press(pilot, "escape")
        # gantt help band
        await _press(pilot, "3")
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, HelpModal)
        await _settle(pilot, 3)
        glob2 = _plain(app.screen.query_one("#help-global"))
        band2 = _plain(app.screen.query_one("#help-keys"))
        assert pal["help_global"][0] in " ".join(glob2.split()), glob2
        assert pal["help_view_keys"]["gantt"][0] in " ".join(band2.split()), band2
        await _press(pilot, "escape")


# =========================================================================== #
# HLR-5628 — freshness, switching, home card, report and team sync
# (TC-6007, TC-6008, TC-6009, TC-6010, TC-6011, TC-6023)
# =========================================================================== #
async def test_TC_6007_hash_reads_other_boards_again(tmp_path):
    """TC-6007 (LLR-5628.1): first # shows acme at freshness.before; adding an
    acme tag to COM's c-q1 on disk, esc, # again shows after_tag_acme."""
    fr = EXAMPLES["freshness"]
    app, built = app_three(tmp_path / "fresh1")
    async with app.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        acme_line = _row_entries(app, DEV_ROW_PROBES)[1][2]
        assert f"{fr['before']['projects']} projects" in acme_line
        assert f"{fr['before']['open']:>2} open" in acme_line
        await _press(pilot, "escape")
        _add_tag(built["paths"]["com"], "c-q1", "acme")
        await _press(pilot, "number_sign")
        acme_line2 = _row_entries(app, DEV_ROW_PROBES)[1][2]
        assert f"{fr['after_tag_acme']['projects']} projects" in acme_line2
        assert f"{fr['after_tag_acme']['open']:>2} open" in acme_line2
        await _press(pilot, "escape")


async def test_TC_6008_enter_rereads_and_lens_is_a_snapshot(tmp_path):
    """TC-6008 (LLR-5628.2): a tag written while the picker is open reaches the
    lens at ↵; a later change on disk does not change the open lens across
    refresh and kanban/gantt switch; leaving and re-entering picks it up."""
    fr = EXAMPLES["freshness"]
    app, built = app_three(tmp_path / "fresh2")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        _add_tag(built["paths"]["com"], "c-q1", "acme")
        await _press(pilot, "enter")                  # cursor on acme
        assert [p.id for p in app.board.projects] == fr["after_tag_acme"]["lens_projects"]
        assert _lens_label(app) == (fr["after_tag_acme"]["lens_label"], "lens")

        _add_tag(built["paths"]["ops"], "o-guardias", "acme")
        await _press(pilot, "down")
        app.refresh_view()
        await _settle(pilot)
        await _press(pilot, "3")
        await _press(pilot, "4")
        assert [p.id for p in app.board.projects] == fr["after_tag_acme"]["lens_projects"]
        assert _lens_label(app) == (fr["after_tag_acme"]["lens_label"], "lens")

        await _press(pilot, "escape")
        await _pick(pilot, app, "acme")
        assert [p.id for p in app.board.projects] == fr["after_second_change"]["lens_projects"]
        assert _lens_label(app) == (fr["after_second_change"]["lens_label"], "lens")


async def test_TC_6009_switch_views_leaves_lens_setup_stages_open_board(tmp_path):
    """TC-6009 (LLR-5628.3): views 4 and 3 keep the acme lens; B then esc keeps
    it; views 1, 2, 5–0 leave the lens first and draw DEV, and setup stages
    DEV's projects, not the lens's."""
    lenses = EXAMPLES["lenses"]
    lens_label = (lenses["acme"]["label"], "lens")
    dev_ids = [row[0] for row in DEV_SPEC]
    app, built = app_three(tmp_path / "views")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _press(pilot, "4")
        assert _lens_label(app) == lens_label
        await _press(pilot, "3")
        assert _lens_label(app) == lens_label and isinstance(app.board, _lens_board_cls())
        await _press(pilot, "B")
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "escape")
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_label(app) == lens_label

        for view in ("1", "2", "5", "6", "7", "8", "9", "0"):
            await _press(pilot, "4")
            await _pick(pilot, app, "acme")
            assert isinstance(app.board, _lens_board_cls())
            await _press(pilot, view)
            assert not isinstance(app.board, _lens_board_cls()), view
            assert _lens_tag(app) is None, view
            assert _lens_label(app) != lens_label, view
            if view == "0":
                staged = getattr(app, "_setup_state", None)
                assert staged is not None
                assert [p["id"] for p in staged["projects"]] == dev_ids
                await _press(pilot, "escape")
            # return to kanban for the next iteration
            await _press(pilot, "4")


async def test_TC_6010_home_open_card_reads_the_open_board_not_the_lens(tmp_path):
    """TC-6010 (LLR-5628.4): on the home over the 3-project acme lens on the
    4-project DEV, the open card reads 4 projects, not 3."""
    app, built = app_three(tmp_path / "homecard")
    async with app.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _press(pilot, "B")
        home = app.screen
        assert type(home).__name__ == "BoardsHome"
        assert not isinstance(home.boards["dev"], _lens_board_cls())
        assert len(home.boards["dev"].projects) == 4
        card = _plain(home.query_one("#card-0"))
        assert "4 projects" in card, card
        assert "3 projects" not in card, card


async def test_TC_6011_home_open_drops_lens_and_rollback_restores_it(tmp_path,
                                                                     monkeypatch):
    """TC-6011 (LLR-5628.5): B + COM opens com with no lens; B + DEV opens DEV
    with no lens; a failed migration on the target rolls back to DEV's acme
    lens with lens_tag, home board and label intact."""
    from taskboard import app as app_module
    from taskboard.models import LinkMigration
    lenses = EXAMPLES["lenses"]
    lens_label = (lenses["acme"]["label"], "lens")
    app, built = app_three(tmp_path / "homeopen")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _press(pilot, "B")
        await _press(pilot, "right")                  # dev -> com
        await _press(pilot, "enter")
        assert app.board_id == "com"
        assert not isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) is None
        assert _lens_label(app) != lens_label
        assert "c-acme" in [p.id for p in app.board.projects]
        assert "Portal Acme" not in _board_text(app)

    # choosing the currently open DEV from the home drops the lens
    app2, built2 = app_three(tmp_path / "homedev")
    async with app2.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app2)
        await _pick(pilot, app2, "acme")
        await _press(pilot, "B")
        await _press(pilot, "enter")                  # cursor starts on dev
        assert app2.board_id == "dev"
        assert not isinstance(app2.board, _lens_board_cls())
        assert _lens_tag(app2) is None
        assert _lens_label(app2) != lens_label

    # failed migration on the target board: rollback restores the lens
    app3, built3 = app_three(tmp_path / "homerollback")
    async with app3.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app3)
        await _pick(pilot, app3, "acme")
        home_board = getattr(app3, "_lens_home_board")
        real = app_module.run_link_migration

        def failing(board):
            if Path(board.path) == built3["paths"]["com"]:
                return LinkMigration([], error="disk full")
            return real(board)

        monkeypatch.setattr(app_module, "run_link_migration", failing)
        await _press(pilot, "B")
        await _press(pilot, "right")
        await _press(pilot, "enter")
        assert app3.is_running
        assert isinstance(app3.board, _lens_board_cls())
        assert _lens_tag(app3) == "acme"
        assert getattr(app3, "_lens_home_board") is home_board
        assert _lens_label(app3) == lens_label
        assert app3.board_id == "dev"


async def test_TC_6023_team_sync_and_report_use_the_real_open_board(tmp_path,
                                                                    monkeypatch):
    """TC-6023 (LLR-5628.6): the team-sync tick and the `H` report act on the
    real DEV behind the lens (4 projects), DEV's reports folder, never the lens,
    and write no foreign board's file or folder."""
    from taskboard import app as app_module
    from taskboard import report_html
    app, built = app_three(tmp_path / "sync")
    com_before = built["paths"]["com"].read_bytes()
    ops_before = built["paths"]["ops"].read_bytes()
    com_folder = folder_snapshot(built["folders"]["com"])
    ops_folder = folder_snapshot(built["folders"]["ops"])
    synced = []

    class FakeTeam:
        def sync(self, board):
            synced.append(("sync", board))

        def apply_config_to_board(self, board):
            synced.append(("config", board))

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        home = getattr(app, "_lens_home_board")
        app.team_state = FakeTeam()
        app._run_team_sync()
        await _settle(pilot)
        assert synced and all(board is home for _kind, board in synced), synced
        assert len(home.projects) == 4
        assert not isinstance(synced[0][1], _lens_board_cls())

        seen = {}
        orig_extract = report_html.extract

        # re-baselined by R-E3-B9-22 (A-R3b-1): `H`'s call may pass `postmortem=`; the spy takes it
        def spy_extract(boards, people, marks, today, project=None, **kw):
            seen["boards"] = boards
            seen["project"] = project
            return orig_extract(boards, people, marks, today, project=project, **kw)

        def spy_write_reports(data, kinds, folder, today):
            seen["folder"] = Path(folder)
            return [Path(folder) / "report.html"]

        monkeypatch.setattr(report_html, "extract", spy_extract)
        monkeypatch.setattr(report_html, "write_reports", spy_write_reports)
        await _select(app, pilot, "t-sso")
        await _press(pilot, "H")
        assert type(app.screen).__name__ == "ReportExport"
        assert Path(app.screen.folder) == built["paths"]["dev"].parent / "reports"
        await _press(pilot, "b")
        await _settle(pilot)
        assert seen.get("folder") == built["paths"]["dev"].parent / "reports"
        dev_entry = next(b for b in seen["boards"] if b[0] == "dev")
        assert not isinstance(dev_entry[3], _lens_board_cls())
        assert len(dev_entry[3].projects) == 4
    assert built["paths"]["com"].read_bytes() == com_before
    assert built["paths"]["ops"].read_bytes() == ops_before
    assert folder_snapshot(built["folders"]["com"]) == com_folder
    assert folder_snapshot(built["folders"]["ops"]) == ops_folder


# =========================================================================== #
# HLR-5629 — hostile boards and literal text (TC-6012, TC-6013, TC-6016)
# =========================================================================== #
async def test_TC_6012_picker_paints_missing_notice_and_lens_skips_it(tmp_path):
    """TC-6012 (LLR-5629.1): with Operación's file removed the picker paints
    `Operación: file missing` after the rows, skips its boards and opens the
    lens from the remaining boards without crashing."""
    app, built = app_three(tmp_path / "missing")
    built["paths"]["ops"].unlink()
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        entries = _row_entries(app, DEV_ROW_PROBES)
        assert all("Operación" not in text for _p, _c, text in entries)
        assert EXAMPLES["missing"] in _screen_text(app)
        await _press(pilot, "enter")
        assert isinstance(app.board, _lens_board_cls())
        assert "ops:o-acme" not in [p.id for p in app.board.projects]
        assert _lens_label(app) == (
            EXAMPLES["lenses"]["acme"]["label"]
            .replace("3 boards", "2 boards").replace("3 projects", "2 projects"),
            "lens")


async def test_TC_6013_picker_paints_unreadable_and_enter_warns_when_it_changes(tmp_path):
    """TC-6013 (LLR-5629.2): an unreadable Comercial paints `Comercial: file
    unreadable`, skips it and adds no file; when it becomes unreadable after
    the picker opens, ↵ still opens the lens from the remaining boards and
    shows the unreadable notice."""
    app, built = app_three(tmp_path / "unreadable")
    built["paths"]["com"].write_text("{bad", encoding="utf-8")
    com_folder = built["folders"]["com"]
    before = folder_snapshot(com_folder)
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        entries = _row_entries(app, DEV_ROW_PROBES)
        assert all("Comercial" not in text for _p, _c, text in entries)
        assert EXAMPLES["unreadable"] in _screen_text(app)
        assert folder_snapshot(com_folder) == before
        await _press(pilot, "escape")

    app2, built2 = app_three(tmp_path / "becomes")
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app2)
        await _press(pilot, "number_sign")
        built2["paths"]["com"].write_text("{bad", encoding="utf-8")
        before_notes = len(app2._notifications)
        await _press(pilot, "enter")
        assert isinstance(app2.board, _lens_board_cls())
        assert "com:c-acme" not in [p.id for p in app2.board.projects]
        assert "ops:o-acme" in [p.id for p in app2.board.projects]
        notes = _notes_since(app2, before_notes)
        assert any(msg == EXAMPLES["unreadable"] and markup is False
                   for msg, _t, markup in notes), notes


async def test_TC_6016_brackets_are_painted_and_notified_literally(tmp_path):
    """TC-6016 (LLR-5629.5): a board `[Ops]` and task `[x] Mesa` paint the
    literal picker row, refusal notice `refusal.brackets_text` with markup off,
    and the lens label function keeps brackets literal."""
    refusal = EXAMPLES["refusal"]
    dev_spec = [("p-portal", "Portal Acme", "blue", ["acme"], [
        ("t-sso", "Login con SSO", "Doing"),
    ])]
    ops_br = [("o-acme", "Soporte", "violet", ["acme"], [
        ("t-mesa", "[x] Mesa", "Doing"),
    ])]
    specs = [
        ("dev", "Desarrollo", "sky", dev_spec, None, None),
        ("opsb", "[Ops]", "violet", ops_br, None, None),
    ]
    app, _built = app_custom(tmp_path / "brackets", specs, open_id="dev")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        text = _screen_text(app)
        assert "▌[Ops]" in text, text
        await _press(pilot, "enter")                  # acme lens
        assert isinstance(app.board, _lens_board_cls())
        await _select(app, pilot, "opsb:t-mesa")
        before = len(app._notifications)
        await _press(pilot, "]")
        notes = _notes_since(app, before)
        assert any(msg == refusal["brackets_text"] and markup is False
                   for msg, _t, markup in notes), notes
        assert "[x] Mesa" in notes[-1][0] and "[Ops]" in notes[-1][0]
    lens_label = _need("taskboard.lens", "lens_label")
    text, colour = lens_label("[x]", 1, 1)
    assert text == EXAMPLES["lenses"]["solo"]["label"].replace("acme", "[x]")
    assert colour == EXAMPLES["lenses"]["solo"]["label_colour"]


# =========================================================================== #
# E4 addenda — unlisted open board through the keys (TC-6024)
# =========================================================================== #
async def test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps(tmp_path):
    """TC-6024 (LLR-5622.6): an `--open` unlisted board is prepended, counts
    once in the label, has Origin.board_id None, and its foreign row jumps to
    the listed board by its registry id."""
    ex = EXAMPLES["unlisted"]
    origin = _origin()
    app, built = app_unlisted(tmp_path / "unlisted")
    async with app.run_test(size=(118, 30)) as pilot:
        await _settle(pilot)
        await _press(pilot, "4")
        probes = ["* every board", "# acme"]
        await _press(pilot, "number_sign")
        entries = _row_entries(app, probes)
        assert len(entries) == 2
        assert entries[1][1] is True              # cursor on the first tag row
        await _press(pilot, "escape")
        await _pick(pilot, app, "acme", probes=probes)
        assert [p.id for p in app.board.projects] == ex["project_ids"]
        assert [t.id for t in app.board.tasks] == ex["task_ids"]
        assert app.board.label == (ex["label"], ex["label_colour"])
        open_proj = next(p for p in app.board.projects if p.id == "p-u")
        assert origin_dict(origin(app.board, open_proj)) == ex["origins"]["open"]
        await _select(app, pilot, "listed:t-l")
        await _press(pilot, "enter")
        assert not isinstance(app.board, _lens_board_cls())
        assert app.board_id == ex["jump"]["board_id"]
        assert app.selected_task_id == ex["jump"]["task_id"]


# =========================================================================== #
# The acceptance tests — AT-5621..AT-5629 (HLR-5621..5629)
# =========================================================================== #
async def test_AT_5621_the_tag_picker(tmp_path):
    """AT-5621 (HLR-5621, LLR-5621.1-.7): head/key line/rows/lines/cursor,
    movement, esc cancel, guards, and the two choices through the real keys."""
    TagPicker = _need("taskboard.modals", "TagPicker")
    ex = EXAMPLES["picker"]
    lenses = EXAMPLES["lenses"]
    app, built = app_three(tmp_path / "at5621")
    async with app.run_test(size=(194, 30)) as pilot:
        await _settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "number_sign")
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "escape", "4")
        await _press(pilot, "number_sign")
        assert isinstance(app.screen, TagPicker)
        text = _screen_text(app)
        assert ex["head"] in text and ex["keys_line"] in text
        _assert_picker_lines(app, [r["line"] for r in ex["lines_open_dev"]],
                             DEV_ROW_PROBES)
        assert _cursor_index(app) == ex["initial_cursor"]["no_lens"]
        await _press(pilot, "down")
        assert _cursor_index(app) == 2
        await _press(pilot, "up")
        assert _cursor_index(app) == 1
        files_before = _files(built["paths"])
        await _press(pilot, "escape")
        assert type(app.screen).__name__ != "TagPicker"
        assert _files(built["paths"]) == files_before
        assert _lens_tag(app) is None
        await _pick(pilot, app, "acme")
        assert _lens_tag(app) == "acme"
        assert [p.id for p in app.board.projects] == lenses["acme"]["project_ids"]
        await _press(pilot, "escape")
        await _pick(pilot, app, None)
        assert _lens_tag(app) == "*"
        assert [p.id for p in app.board.projects] == lenses["every"]["project_ids"]


async def test_AT_5622_the_composed_lens(tmp_path):
    """AT-5622 (HLR-5622, LLR-5622.1-.6): project/task ids, own objects real,
    foreign copies, remapped dependency, every board, and open board first."""
    lenses = EXAMPLES["lenses"]
    app, built = app_three(tmp_path / "at5622")
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert [p.id for p in app.board.projects] == lenses["acme"]["project_ids"]
        assert [t.id for t in app.board.tasks] == lenses["acme"]["task_ids"]
        home = getattr(app, "_lens_home_board")
        com_board = next(b for eid, _n, _c, b, _s in app._lens_sources
                         if eid == "com")
        assert next(p for p in app.board.projects if p.id == "p-portal") is \
            home.project_by_id("p-portal")
        assert next(t for t in app.board.tasks if t.id == "t-sso") is home.task_by_id("t-sso")
        assert next(p for p in app.board.projects if p.id == "com:c-acme") is not \
            com_board.project_by_id("c-acme")
        assert next(t for t in app.board.tasks if t.id == "com:t-renov") is not \
            com_board.task_by_id("t-renov")
        assert next(t for t in app.board.tasks if t.id == EXAMPLES["remapped_dep"]["task"]
                    ).depends_on == EXAMPLES["remapped_dep"]["depends_on"]
        await _press(pilot, "escape")
        await _pick(pilot, app, None)
        assert [p.id for p in app.board.projects] == lenses["every"]["project_ids"]
        assert [t.id for t in app.board.tasks] == lenses["every"]["task_ids"]
        assert len(app.board.tasks) == lenses["every"]["task_count"]
        assert "t-inbox" not in [t.id for t in app.board.tasks]

    app_ops, _built_ops = app_three(tmp_path / "at5622ops", open_id="ops")
    async with app_ops.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app_ops)
        await _pick(pilot, app_ops, "acme")
        assert [p.id for p in app_ops.board.projects] == lenses["acme_open_ops"]["project_ids"]


async def test_AT_5623_the_label_and_the_phases(tmp_path):
    """AT-5623 (HLR-5623, LLR-5623.1-.3): Board.label tuple, heads naming
    `# acme`, every/solo labels, B rename/archive leaving the label, merged
    phases and Shipped mapping."""
    lenses = EXAMPLES["lenses"]
    pm = EXAMPLES["phase_merge"]
    app, _built = app_three(tmp_path / "at5623")
    async with app.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert app.board.label == (lenses["acme"]["label"], "lens")
        assert "# acme" in "\n".join(_board_text(app).split("\n")[:2])
        await _press(pilot, "3")
        assert "# acme" in "\n".join(_board_text(app).split("\n")[:2])
        await _press(pilot, "4")
        await _press(pilot, "B")
        await _press(pilot, "right")
        await _press(pilot, "x")
        assert type(app.screen).__name__ == "ConfirmModal"
        await _press(pilot, "y")
        await _press(pilot, "escape")
        assert isinstance(app.board, _lens_board_cls())
        assert app.board.label == (lenses["acme"]["label"], "lens")
        assert app.board.people is app.people.people
        assert app.board.marks is app.marks.marks

    app_every, _built_every = app_three(tmp_path / "at5623every")
    async with app_every.run_test(size=(194, 30)) as pilot:
        await _enter_board(pilot, app_every)
        await _pick(pilot, app_every, None)
        assert app_every.board.label == (lenses["every"]["label"], "lens")

    from taskboard.models import Board, Project, Task
    open_b = Board([Project("Open", color="sky", tags=["acme"], id="p1")],
                   [Task("Open task", project_id="p1", phase="Done", id="t-open")],
                   Path("/nonexistent/open.json"), phases=pm["open"])
    ship_b = Board([Project("Shipped thing", color="lime", tags=["acme"], id="p2")],
                   [Task("Shipped task", project_id="p2", phase="Shipped", id="t-shipped"),
                    Task("Doing task", project_id="p2", phase="Doing", id="t-doing")],
                   Path("/nonexistent/ship.json"), phases=pm["others"][0])
    idea_b = Board([Project("Idea thing", color="violet", tags=["acme"], id="p3")],
                   [Task("Idea task", project_id="p3", phase="Idea", id="t-idea")],
                   Path("/nonexistent/idea.json"), phases=pm["others"][1])
    lens = _need("taskboard.lens", "compose")(
        [("open", "Open board", "sky", open_b, ""),
         ("ship", "Shipped board", "lime", ship_b, ""),
         ("idea", "Idea board", "violet", idea_b, "")], "open", "acme")
    assert [str(p) for p in lens.phases] == pm["merged"]
    assert next(t for t in lens.tasks if t.id == "ship:t-shipped").phase == "Done"
    assert next(t for t in lens.tasks if t.id == "ship:t-doing").phase == "Doing"


async def test_AT_5624_editing_in_a_lens(tmp_path):
    """AT-5624 (HLR-5624, LLR-5624.1-.8, LLR-5622.5): foreign row refusals,
    board-wide refusals, own `]`/`!`/`delete`/`u`, and the editor options + save."""
    from taskboard.models import next_priority
    refusal = EXAMPLES["refusal"]
    bw = EXAMPLES["board_wide_refusal"]
    rec = EXAMPLES["recompose"]
    lu = EXAMPLES["lens_undo"]
    app, built = app_three(tmp_path / "at5624")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        files_before = _files(built["paths"])
        state_before = _lens_state(app)
        undo_before = len(app._undo_stack)
        for entry in ROW_EDIT_KEYS:
            before = len(app._notifications)
            await _press(pilot, _row_key(entry))
            assert any(msg == refusal["text"] for msg, _t, _m
                       in _notes_since(app, before)), entry
        assert _lens_state(app) == state_before
        assert _files(built["paths"]) == files_before
        assert len(app._undo_stack) == undo_before
        for entry in BOARD_WIDE:
            before = len(app._notifications)
            await _press(pilot, entry["show"])
            assert any(msg == bw["messages"][entry["keys"]] and ntitle == bw["title"]
                       for msg, ntitle, _m in _notes_since(app, before)), entry
            assert type(app.screen).__name__ not in (
                "TaskModal", "ProjectPicker", "PhaseEditor", "ConfirmModal",
                "MoveTarget", "LinkPicker", "GanttLinkMode", "TemplatePicker")
        assert _lens_state(app) == state_before

        await _select(app, pilot, "t-sso")
        com_before = built["paths"]["com"].read_bytes()
        ops_before = built["paths"]["ops"].read_bytes()
        await _press(pilot, "]")
        assert next(t for t in app.board.tasks if t.id == "t-sso").phase == lu["after_move"]
        await _press(pilot, "!")
        assert _read_board(built["paths"]["dev"]).task_by_id("t-sso").priority == \
            next_priority("normal")
        await _press(pilot, "u")
        await _press(pilot, "u")
        await _press(pilot, "delete")
        assert type(app.screen).__name__ == "ConfirmModal"
        await _press(pilot, "y")
        assert _read_board(built["paths"]["dev"]).task_by_id("t-sso") is None
        assert built["paths"]["com"].read_bytes() == com_before
        assert built["paths"]["ops"].read_bytes() == ops_before

    # editor options and save to p-app, via a lens over a differing-phases fixture
    specs = [
        ("dev", "Desarrollo", "sky", DEV_SPEC, PHASES,
         {"extra_tasks": DEV_EXTRA_TASKS}),
        ("com", "Comercial", "lime", COM_SPEC, ["Backlog", "Doing", "Shipped"],
         {"deps": COM_DEPS}),
        ("ops", "Operación", "violet", OPS_SPEC, ["Idea", "Doing", "Done"], None),
    ]
    app2, built2 = app_custom(tmp_path / "at5624ed", specs, open_id="dev")
    async with app2.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app2)
        await _pick(pilot, app2, "acme")
        await _select(app2, pilot, "t-sso")
        await _press(pilot, "e")
        modal = app2.screen
        assert type(modal).__name__ == "TaskModal"
        proj_vals = [v for _p, v in modal.query_one("#f-project", Select)._options]
        assert proj_vals == ["__none__", "p-portal", "p-app", "p-ingest", "p-infra"]
        phase_vals = [v for _p, v in modal.query_one("#f-phase", Select)._options]
        assert phase_vals == PHASES
        modal.query_one("#f-project", Select).value = "p-app"
        await _settle(pilot)
        await _press(pilot, "alt+s")
        assert [t.id for t in app2.board.tasks] == rec["after_task_ids"]
        assert app2.selected_task_id == rec["selection"]


async def test_AT_5625_origin_and_no_foreign_writes(tmp_path):
    """AT-5625 (HLR-5625, LLR-5625.1-.3): origin fields, LensBoard delegation,
    and byte-identical non-open files/folders around a lens session."""
    origins = EXAMPLES["origins"]
    origin = _origin()
    app, built = app_three(tmp_path / "at5625")
    com_before = built["paths"]["com"].read_bytes()
    ops_before = built["paths"]["ops"].read_bytes()
    com_folder = folder_snapshot(built["folders"]["com"])
    ops_folder = folder_snapshot(built["folders"]["ops"])
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        lens = app.board
        assert Path(lens.path) == built["paths"]["dev"]
        assert "com:" not in lens._serialized() and "ops:" not in lens._serialized()
        assert origin_dict(origin(lens, next(p for p in lens.projects
                                            if p.id == "p-portal"))) == origins["open_project"]
        assert origin_dict(origin(lens, next(p for p in lens.projects
                                            if p.id == "com:c-acme"))) == origins["foreign_project"]
        assert origin_dict(origin(lens, next(t for t in lens.tasks
                                            if t.id == "ops:t-mesa"))) == origins["foreign_task"]
        assert origin_dict(origin(lens, next(t for t in lens.tasks
                                            if t.id == "t-sso"))) == origins["open_task"]
        assert origin(lens, object()) is origins["outside"]
        await _select(app, pilot, "ops:t-mesa")
        for entry in ROW_EDIT_KEYS:
            await _press(pilot, _row_key(entry))
        await _select(app, pilot, "t-sso")
        await _press(pilot, "]", "!", "u")
        await _press(pilot, "slash", *"sso", "alt+s")
        await _press(pilot, "F")
        await _press(pilot, "escape", "escape", "escape")
        assert not isinstance(app.board, _lens_board_cls())
    assert built["paths"]["com"].read_bytes() == com_before
    assert built["paths"]["ops"].read_bytes() == ops_before
    assert folder_snapshot(built["folders"]["com"]) == com_folder
    assert folder_snapshot(built["folders"]["ops"]) == ops_folder
    dev_data = json.loads(built["paths"]["dev"].read_text(encoding="utf-8"))
    assert all(":" not in str(i) for i in
               [p["id"] for p in dev_data["projects"]] + [t["id"] for t in dev_data["tasks"]])


async def test_AT_5626_jump_and_leave(tmp_path):
    """AT-5626 (HLR-5626, LLR-5626.1-.5): jump to ops:t-mesa; esc clears
    search, then focus, then the lens; leave restores DEV/t-sso; re-entry
    keeps the home board and pre-lens selection; an empty lens leaves None."""
    jump = EXAMPLES["jump"]
    lenses = EXAMPLES["lenses"]
    app, built = app_three(tmp_path / "at5626")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        await _press(pilot, "enter")
        assert app.board_id == jump["board_id"] and app.selected_task_id == jump["task_id"]
        assert _lens_tag(app) is None
        # back to the open board DEV so the lens's focus names DEV's project
        await _press(pilot, "B")
        await _press(pilot, "left", "left")
        await _press(pilot, "enter")
        await _settle(pilot)
        await _press(pilot, "4")
        await _select(app, pilot, "t-sso")
        await _pick(pilot, app, "acme")
        assert app.board.label == (lenses["acme"]["label"], "lens")
        app.search_query = "sso"
        app.focused_project_id = "p-portal"
        app.refresh_view()
        await _settle(pilot)
        await _press(pilot, "escape")
        assert app.search_query is None and app.focused_project_id == "p-portal"
        assert isinstance(app.board, _lens_board_cls())
        await _press(pilot, "escape")
        assert app.focused_project_id is None and isinstance(app.board, _lens_board_cls())
        await _press(pilot, "escape")
        assert not isinstance(app.board, _lens_board_cls())
        assert app.selected_task_id == "t-sso"
        # re-entry keeps the home board and pre-lens selection
        await _select(app, pilot, "t-sso")
        await _pick(pilot, app, "acme")
        await _select(app, pilot, "ops:t-mesa")
        await _pick(pilot, app, None)
        assert getattr(app, "_lens_prev_selection") == "t-sso"
        await _press(pilot, "escape")
        assert app.selected_task_id == "t-sso"

    # target missing after compose keeps the lens and warns
    app2, built2 = app_three(tmp_path / "at5626b")
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app2)
        await _pick(pilot, app2, "acme")
        await _select(app2, pilot, "ops:t-mesa")
        built2["paths"]["ops"].unlink()
        before = len(app2._notifications)
        await _press(pilot, "enter")
        assert isinstance(app2.board, _lens_board_cls())
        assert any(msg == EXAMPLES["jump_failure"]["missing"]
                   for msg, _t, _m in _notes_since(app2, before))


async def test_AT_5627_the_keys(tmp_path):
    """AT-5627 (HLR-5627, LLR-5627.1-.4): the `#`/`%` seats, bars, guards,
    picker inert keys, palette screens and help lines."""
    from taskboard import keymap
    from textual.command import CommandPalette
    from taskboard.modals import HelpModal
    # re-baselined (incR0a, R-OWN-9-1 / R-E1-R0-2, A-R0a-5): `?` in the help opens the
    # `ctrl+p` palette (Textual's `CommandPalette`); a typed word is searched before `↵`
    from taskboard.app import MarksManager
    pal = EXAMPLES["palette"]
    seats = {k.action: k for k in keymap.KEYMAP}
    assert seats["tag_lens"].keys == "number_sign" and seats["tag_lens"].show == "#"
    assert seats["marks_manager"].keys == "percent_sign" and seats["marks_manager"].show == "%"
    for view in ("kanban", "gantt"):
        entries, _d = keymap.fit_bar(194, view, "more")
        assert any(s == "#" for s, _l in entries)
    app, built = app_three(tmp_path / "at5627")
    async with app.run_test(size=(194, 30)) as pilot:
        await _settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "percent_sign")
        assert isinstance(app.screen, MarksManager)
        await _press(pilot, "number_sign")
        assert isinstance(app.screen, MarksManager)
        await _press(pilot, "percent_sign")
        assert type(app.screen).__name__ == "BoardsHome"
        await _press(pilot, "percent_sign")
        assert isinstance(app.screen, MarksManager)
        await _press(pilot, "escape")
        await _press(pilot, "escape", "4")
        files_before = _files(built["paths"])
        await _press(pilot, "number_sign")
        assert type(app.screen).__name__ == "TagPicker"
        for key in ("x", "a", "[", "]", "space", "q", "B", "slash"):
            await _press(pilot, key)
            assert type(app.screen).__name__ == "TagPicker", key
            assert _files(built["paths"]) == files_before, key
        await _press(pilot, "escape")
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, HelpModal)
        await _settle(pilot, 3)
        assert pal["help_global"][0] in " ".join(
            _plain(app.screen.query_one("#help-global")).split())
        assert pal["help_view_keys"]["kanban"][0] in " ".join(
            _plain(app.screen.query_one("#help-keys")).split())
        await _press(pilot, "question_mark")
        assert isinstance(app.screen, CommandPalette)
        await _press(pilot, *"tags")
        await r0a.settled(pilot)
        await _press(pilot, "enter")
        assert type(app.screen).__name__ == "TagPicker"
        await _press(pilot, "escape")
        while type(app.screen).__name__ in ("HelpModal", "CommandPalette"):
            await _press(pilot, "escape")
        await _press(pilot, "question_mark", "question_mark")
        await _press(pilot, *"classes")
        await r0a.settled(pilot)
        await _press(pilot, "enter")
        assert type(app.screen).__name__ == "MarksManager"
        await _press(pilot, "escape")


async def test_AT_5628_freshness_and_switching(tmp_path, monkeypatch):
    """AT-5628 (HLR-5628, LLR-5628.1-.6): picker freshness at # and ↵, lens
    snapshot, view switching, home card and board drops, rollback, team sync
    and H report on DEV."""
    from taskboard import app as app_module
    from taskboard import report_html
    from taskboard.models import LinkMigration
    fr = EXAMPLES["freshness"]
    lenses = EXAMPLES["lenses"]
    lens_label = (lenses["acme"]["label"], "lens")
    second_label = (fr["after_second_change"]["lens_label"], "lens")
    app, built = app_three(tmp_path / "at5628")
    async with app.run_test(size=(194, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        assert f"{fr['before']['projects']} projects" in \
            _row_entries(app, DEV_ROW_PROBES)[1][2]
        _add_tag(built["paths"]["com"], "c-q1", "acme")
        await _press(pilot, "escape")
        await _press(pilot, "number_sign")
        assert f"{fr['after_tag_acme']['projects']} projects" in \
            _row_entries(app, DEV_ROW_PROBES)[1][2]
        await _press(pilot, "escape")
        await _press(pilot, "number_sign")
        _add_tag(built["paths"]["com"], "c-q1", "acme")   # idempotent on disk
        await _press(pilot, "enter")
        assert [p.id for p in app.board.projects] == fr["after_tag_acme"]["lens_projects"]
        _add_tag(built["paths"]["ops"], "o-guardias", "acme")
        app.refresh_view()
        await _settle(pilot)
        await _press(pilot, "3")
        await _press(pilot, "4")
        assert [p.id for p in app.board.projects] == fr["after_tag_acme"]["lens_projects"]
        assert _lens_label(app) == (fr["after_tag_acme"]["lens_label"], "lens")
        await _press(pilot, "escape")
        await _pick(pilot, app, "acme")
        assert [p.id for p in app.board.projects] == fr["after_second_change"]["lens_projects"]
        assert _lens_label(app) == (fr["after_second_change"]["lens_label"], "lens")

        # views 4/3 keep, B+esc keeps, 1/2/5-0 leave DEV drawn, setup stages DEV
        await _press(pilot, "4")
        assert _lens_label(app) == (fr["after_second_change"]["lens_label"], "lens")
        await _press(pilot, "3")
        assert isinstance(app.board, _lens_board_cls())
        await _press(pilot, "B")
        await _press(pilot, "escape")
        assert isinstance(app.board, _lens_board_cls())
        await _press(pilot, "escape")
        await _press(pilot, "4")
        await _pick(pilot, app, "acme")
        assert _lens_label(app) == second_label
        await _press(pilot, "1")
        assert not isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) is None
        await _press(pilot, "4")
        await _pick(pilot, app, "acme")
        await _press(pilot, "0")
        assert not isinstance(app.board, _lens_board_cls())
        assert [p["id"] for p in app._setup_state["projects"]] == [row[0] for row in DEV_SPEC]
        await _press(pilot, "escape", "4")

        # home open card reads DEV (4 projects), B+COM and B+DEV drop the lens
        await _pick(pilot, app, "acme")
        await _press(pilot, "B")
        assert len(app.screen.boards["dev"].projects) == 4
        await _press(pilot, "right")
        await _press(pilot, "enter")
        assert app.board_id == "com" and not isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) is None
        await _press(pilot, "4")
        await _pick(pilot, app, "acme")
        await _press(pilot, "B")
        await _press(pilot, "left")
        await _press(pilot, "enter")
        assert app.board_id == "dev" and not isinstance(app.board, _lens_board_cls())

        # failed switch rollback restores the lens
        await _press(pilot, "4")
        await _pick(pilot, app, "acme")
        real = app_module.run_link_migration

        def failing(board):
            if Path(board.path) == built["paths"]["com"]:
                return LinkMigration([], error="disk full")
            return real(board)

        monkeypatch.setattr(app_module, "run_link_migration", failing)
        await _press(pilot, "B")
        await _press(pilot, "right")
        await _press(pilot, "enter")
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_label(app) == second_label

        # team-sync tick and H report use the real DEV
        synced = []

        class FakeTeam:
            def sync(self, board):
                synced.append(board)

            def apply_config_to_board(self, board):
                synced.append(board)

        await _press(pilot, "4")
        await _press(pilot, "escape")
        await _pick(pilot, app, "acme")
        app.team_state = FakeTeam()
        app._run_team_sync()
        await _settle(pilot)
        assert synced and all(len(b.projects) == 4 and not isinstance(b, _lens_board_cls())
                              for b in synced)
        seen = {}
        orig_extract = report_html.extract
        # re-baselined by R-E3-B9-22 (A-R3b-1): `H`'s call may pass `postmortem=`; the spy takes it
        monkeypatch.setattr(report_html, "extract",
                            lambda boards, people, marks, today, project=None, **kw: (
                                seen.__setitem__("boards", boards),
                                orig_extract(boards, people, marks, today,
                                             project=project, **kw))[1])
        monkeypatch.setattr(report_html, "write_reports",
                            lambda data, kinds, folder, today: (
                                seen.__setitem__("folder", Path(folder)),
                                [Path(folder) / "report.html"])[1])
        await _press(pilot, "H")
        assert Path(app.screen.folder) == built["paths"]["dev"].parent / "reports"
        await _press(pilot, "b")
        await _settle(pilot)
        dev_entry = next(b for b in seen["boards"] if b[0] == "dev")
        assert len(dev_entry[3].projects) == 4


async def test_AT_5629_hostile_and_windows_reads(tmp_path, monkeypatch):
    """AT-5629 (HLR-5629, LLR-5629.1-.5): missing board named and skipped;
    unreadable forms named and skipped with no file added; hostile tags; the
    Windows path seam verbatim; brackets literal."""
    from taskboard.models import Board, Project, Task
    from lens_fixture import write_registry
    from taskboard.boards import BoardEntry, Registry
    from taskboard.app import TaskboardApp
    refusal = EXAMPLES["refusal"]
    # missing Operación
    app, built = app_three(tmp_path / "at5629miss")
    built["paths"]["ops"].unlink()
    async with app.run_test(size=(118, 30)) as pilot:
        await _enter_board(pilot, app)
        await _press(pilot, "number_sign")
        assert EXAMPLES["missing"] in _screen_text(app)
        assert all("Operación" not in text for _p, _c, text in
                   _row_entries(app, DEV_ROW_PROBES))
        await _press(pilot, "enter")
        assert "ops:o-acme" not in [p.id for p in app.board.projects]

    # unreadable forms
    for form in ("{bad", "[]", "[" * 5000 + "1" + "]" * 5000):
        app_u, built_u = app_three(tmp_path / f"at5629u{abs(hash(form))}")
        com_path = built_u["paths"]["com"]
        com_path.write_text(form, encoding="utf-8")
        folder = built_u["folders"]["com"]
        before = folder_snapshot(folder)
        async with app_u.run_test(size=(118, 30)) as pilot:
            await _enter_board(pilot, app_u)
            await _press(pilot, "number_sign")
            assert EXAMPLES["unreadable"] in _screen_text(app_u)
            assert folder_snapshot(folder) == before
            await _press(pilot, "escape")
    # PermissionError injected seam
    app_p, built_p = app_three(tmp_path / "at5629p")
    lens_mod = _module("taskboard.lens")
    _need("taskboard.lens", "_read_board_path")
    com_str = str(built_p["paths"]["com"])
    real = lens_mod._read_board_path
    monkeypatch.setattr(lens_mod, "_read_board_path",
                        lambda path: (_ for _ in ()).throw(PermissionError("denied"))
                        if str(path) == com_str else real(path))
    sources_fn = _need("taskboard.lens", "sources")
    sources = sources_fn(app_p)
    assert {s[0]: s[4] for s in sources}["com"] == "unreadable"
    monkeypatch.setattr(lens_mod, "_read_board_path", real)

    # hostile tags
    for hostile in EXAMPLES["hostile_tags"]:
        b = Board([Project("P", color="lime", id="p1")],
                  [Task("T", project_id="p1", phase="Doing", id="t1")],
                  Path("/nonexistent-h.json"), phases=PHASES)
        b.projects[0].tags = hostile["stored"]
        rows = _need("taskboard.lens", "tag_rows")([("h", "H", "lime", b, "")])
        assert len(rows) == hostile["row_count"]

    # Windows path verbatim at the reader seam
    root = tmp_path / "at5629win"
    dev_path = root / "boards" / "dev" / "dev.json"
    make_board(dev_path, DEV_SPEC, extra_tasks=DEV_EXTRA_TASKS)
    stored = r"G:\boards\ops\board.json"
    reg_path = write_registry(root, [("dev", "Desarrollo", "sky", dev_path),
                                     ("win", "Win", "sky", stored)], "dev")
    registry = Registry.load(reg_path, dev_path)
    if registry.get("win") is None:
        registry.entries.append(BoardEntry("win", "Win", "sky", stored))
    app_w = TaskboardApp(board_path=str(dev_path),
                         registry=registry,
                         team_sync_interval=1e9)
    seen = []

    def spy(path):
        seen.append(path)
        return Board([], [], Path("/nonexistent-dummy.json"), phases=PHASES)

    monkeypatch.setattr(lens_mod, "_read_board_path", spy)
    sources_fn(app_w)
    assert stored in seen, seen
    monkeypatch.setattr(lens_mod, "_read_board_path", real)

    # brackets literal
    dev_spec = [("p-portal", "Portal Acme", "blue", ["acme"], [
        ("t-sso", "Login con SSO", "Doing"),
    ])]
    ops_br = [("o-acme", "Soporte", "violet", ["acme"], [
        ("t-mesa", "[x] Mesa", "Doing"),
    ])]
    app_b, _built_b = app_custom(tmp_path / "at5629b", [
        ("dev", "Desarrollo", "sky", dev_spec, None, None),
        ("opsb", "[Ops]", "violet", ops_br, None, None),
    ], open_id="dev")
    async with app_b.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app_b)
        await _press(pilot, "number_sign")
        assert "▌[Ops]" in _screen_text(app_b)
        await _press(pilot, "enter")
        await _select(app_b, pilot, "opsb:t-mesa")
        before = len(app_b._notifications)
        await _press(pilot, "]")
        assert any(msg == refusal["brackets_text"] and markup is False
                   for msg, _t, markup in _notes_since(app_b, before))



# =========================================================================== #
# Cross-batch integration (batch 6): `d`, `w`/`W` and `a` in a lens
# =========================================================================== #
def _timed_spec(spec, dated: set[str]):
    """The fixture spec with a due date on the named task ids."""
    out = []
    for pid, name, color, tags, tasks in spec:
        rows = [(tid, title, phase, "2026-12-17") if tid in dated
                else (tid, title, phase) for tid, title, phase in tasks]
        out.append((pid, name, color, tags, rows))
    return out


async def test_TC_6030_d_when_strip_refused_on_foreign_row_works_on_open_row(tmp_path):
    """R-E3-4 (batch 6): `d` on another board's row is refused with the lens
    row refusal; on an open-board row it opens the when strip and commits to
    the open board only, leaving every foreign file byte-identical."""
    WhenStrip = _need("taskboard.strip", "WhenStrip")
    refusal = EXAMPLES["refusal"]
    specs = [
        ("dev", "Desarrollo", "sky", _timed_spec(DEV_SPEC, {"t-sso"}), None,
         {"extra_tasks": DEV_EXTRA_TASKS}),
        ("com", "Comercial", "lime", COM_SPEC, None, {"deps": COM_DEPS}),
        ("ops", "Operación", "violet", _timed_spec(OPS_SPEC, {"t-mesa"}), None, None),
    ]
    app, built = app_custom(tmp_path / "d_lens", specs, open_id="dev")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert isinstance(app.board, _lens_board_cls())
        com_before = built["paths"]["com"].read_bytes()
        ops_before = built["paths"]["ops"].read_bytes()
        state_before = _lens_state(app)

        await _select(app, pilot, "ops:t-mesa")
        before = len(app._notifications)
        await _press(pilot, "d")
        notes = _notes_since(app, before)
        assert any(msg == refusal["text"] and ntitle == "# acme" and markup is False
                   for msg, ntitle, markup in notes), notes
        assert not list(app.query(WhenStrip)), "the when strip opened on a foreign row"
        assert _lens_state(app) == state_before
        assert built["paths"]["com"].read_bytes() == com_before
        assert built["paths"]["ops"].read_bytes() == ops_before

        await _select(app, pilot, "t-sso")
        await _press(pilot, "d")
        strips = list(app.query(WhenStrip))
        assert len(strips) == 1, "the when strip did not open on an open-board row"
        for ch in "none":
            await pilot.press(ch)
        await pilot.pause()
        await _press(pilot, "enter")
        assert _read_board(built["paths"]["dev"]).task_by_id("t-sso").due_date is None
        assert isinstance(app.board, _lens_board_cls())
        assert _lens_tag(app) == "acme"
        assert built["paths"]["com"].read_bytes() == com_before
        assert built["paths"]["ops"].read_bytes() == ops_before


async def test_TC_6031_w_W_week_shift_refused_on_foreign_row_works_on_open_row(tmp_path):
    """R-E3-4 (batch 6): `w`/`W` on another board's row are refused with the
    lens row refusal and move no file; on an open-board row they shift the
    open task's date one week later/earlier and recompose the lens."""
    refusal = EXAMPLES["refusal"]
    for key, later in (("w", True), ("W", False)):
        specs = [
            ("dev", "Desarrollo", "sky", _timed_spec(DEV_SPEC, {"t-sso"}), None,
             {"extra_tasks": DEV_EXTRA_TASKS}),
            ("com", "Comercial", "lime", COM_SPEC, None, {"deps": COM_DEPS}),
            ("ops", "Operación", "violet", _timed_spec(OPS_SPEC, {"t-mesa"}), None, None),
        ]
        app, built = app_custom(tmp_path / f"w_lens_{key}", specs, open_id="dev")
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _enter_board(pilot, app)
            await _pick(pilot, app, "acme")
            assert isinstance(app.board, _lens_board_cls())
            com_before = built["paths"]["com"].read_bytes()
            ops_before = built["paths"]["ops"].read_bytes()
            dev_before = built["paths"]["dev"].read_bytes()
            state_before = _lens_state(app)

            await _select(app, pilot, "ops:t-mesa")
            before = len(app._notifications)
            await _press(pilot, key)
            notes = _notes_since(app, before)
            assert any(msg == refusal["text"] and ntitle == "# acme" and markup is False
                       for msg, ntitle, markup in notes), (key, notes)
            assert _lens_state(app) == state_before, key
            assert built["paths"]["dev"].read_bytes() == dev_before, key
            assert built["paths"]["com"].read_bytes() == com_before, key
            assert built["paths"]["ops"].read_bytes() == ops_before, key

            await _select(app, pilot, "t-sso")
            before_due = _read_board(built["paths"]["dev"]).task_by_id("t-sso").due_date
            await _press(pilot, key)
            after_due = _read_board(built["paths"]["dev"]).task_by_id("t-sso").due_date
            assert after_due != before_due, (key, before_due, after_due)
            assert (after_due > before_due) is later, (key, before_due, after_due)
            assert isinstance(app.board, _lens_board_cls()), key
            assert _lens_tag(app) == "acme", key
            assert built["paths"]["com"].read_bytes() == com_before, key
            assert built["paths"]["ops"].read_bytes() == ops_before, key


async def test_TC_6032_a_add_strip_refused_in_a_lens(tmp_path):
    """R-E3-2/R-E3-4 (batch 6): `a` opens the add strip only outside a lens;
    in a lens it is refused on an own and a foreign row with the board-wide
    message, opens no strip or modal, changes no lens state or file."""
    WhenStrip = _need("taskboard.strip", "WhenStrip")
    message = "Add task works on one board — esc leaves the lens first."
    assert next(e for e in BOARD_WIDE if e["keys"] == "a")["message"] == message
    app, built = app_three(tmp_path / "a_lens")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _enter_board(pilot, app)
        await _pick(pilot, app, "acme")
        assert isinstance(app.board, _lens_board_cls())
        files_before = _files(built["paths"])
        state_before = _lens_state(app)
        undo_before = len(app._undo_stack)
        for row_id in ("t-sso", "ops:t-mesa"):
            await _select(app, pilot, row_id)
            before = len(app._notifications)
            await _press(pilot, "a")
            notes = _notes_since(app, before)
            assert any(msg == message and ntitle == "# acme" and markup is False
                       for msg, ntitle, markup in notes), (row_id, notes)
            assert not list(app.query(WhenStrip)), row_id
            assert type(app.screen).__name__ not in ("TaskModal", "WhenStrip"), row_id
            assert _lens_state(app) == state_before, row_id
            assert len(app._undo_stack) == undo_before, row_id
            assert _files(built["paths"]) == files_before, row_id
            assert isinstance(app.board, _lens_board_cls()) and _lens_tag(app) == "acme"
