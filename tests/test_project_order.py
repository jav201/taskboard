"""incT2 — kanban project order: layer-0, key-seat and README tests.

US-5602 · HLR-5611, HLR-5614, HLR-5617, HLR-5618 · TC-5941, TC-5942, TC-5943,
TC-5951, TC-5952, TC-5953, TC-5954, TC-5961, TC-5962, TC-5963, TC-5964, TC-5969.

Every expected value is read from the committed examples
(`.dev-flow/2026-12-17-batch-01/incT2/examples/examples.json`); never retyped.
The new `Board.move_project` is reached lazily so the base tree collects every
node and fails it RED on an assertion, not an import error.
"""
from __future__ import annotations

import importlib
import re
from datetime import date
from pathlib import Path

from project_order_fixture import (EXAMPLES, ROOT, archived_positions, ids,
                                   make_archived_pair, make_board)

DAY = date(2026, 12, 17)          # the batch's date, an input to the renderers


def _need(module_name: str, symbol: str):
    mod = importlib.import_module(module_name)
    obj = getattr(mod, symbol, None)
    assert obj is not None, f"{module_name}.{symbol} is missing"
    return obj


def _move(board, project_id, delta: int) -> bool:
    cls = _need("taskboard.models", "Board")
    fn = getattr(cls, "move_project", None)
    assert callable(fn), "Board.move_project is missing"
    return fn(board, project_id, delta)


def _painted_labels(lines) -> list[str]:
    from rich.text import Text
    out = []
    for raw in lines:
        plain = Text.from_markup(raw).plain
        if plain.startswith("▐ "):
            out.append(plain.split("│", 1)[0].rstrip())
    return out


# --------------------------------------------------------------------------- #
# HLR-5611 / LLR-5611.1-.3 — the move in board.projects
# --------------------------------------------------------------------------- #
def test_TC_5941_the_move_swaps_with_the_nearest_non_archived_project(tmp_path):
    """TC-5941 (HLR-5611, LLR-5611.1) — p-app up and p-ingest up across the archived p-old."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="up.json")
    assert ids(board) == ex["orders"]["initial"]
    assert _move(board, "p-app", -1) is True
    assert ids(board) == ex["orders"]["app_up"]

    board = make_board(tmp_path, name="ingest.json")
    assert _move(board, "p-ingest", -1) is True
    assert ids(board) == ex["orders"]["ingest_up_crosses_archived"]
    assert archived_positions(board) == ex["archived_places"]["after_app_up"]


def test_TC_5942_the_move_swaps_with_the_nearest_following_non_archived_project(tmp_path):
    """TC-5942 (LLR-5611.2) — p-app down and p-portal down."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="down.json")
    assert _move(board, "p-app", 1) is True
    assert ids(board) == ex["orders"]["app_down"]

    board = make_board(tmp_path, name="portal.json")
    assert _move(board, "p-portal", 1) is True
    assert ids(board) == ex["orders"]["portal_down"]


def test_TC_5943_archived_projects_keep_their_places(tmp_path):
    """TC-5943 (LLR-5611.3) — one archived project keeps index 2; two keep both indices."""
    ex = EXAMPLES
    board = make_board(tmp_path, name="one.json")
    assert archived_positions(board) == ex["archived_places"]["before"]
    assert _move(board, "p-app", -1) is True
    assert archived_positions(board) == ex["archived_places"]["after_app_up"]

    pair = make_archived_pair(tmp_path)
    assert ids(pair) == ex["archived_pair"]["before"]
    assert archived_positions(pair) == ex["archived_pair"]["archived_before"]
    assert _move(pair, "p-3", -1) is True
    assert ids(pair) == ex["archived_pair"]["after"]
    assert archived_positions(pair) == ex["archived_pair"]["archived_after"]
    assert archived_positions(pair) == ex["archived_pair"]["archived_before"]


# --------------------------------------------------------------------------- #
# HLR-5614 / LLR-5614.1-.4 — the new order in the views
# --------------------------------------------------------------------------- #
def test_TC_5951_the_kanban_grouped_bands_follow_the_new_order(tmp_path):
    """TC-5951 (HLR-5614, LLR-5614.1) — kanban_order bands before and after the move."""
    ex = EXAMPLES["propagation"]
    views = importlib.import_module("taskboard.views")
    board = make_board(tmp_path, name="bands.json")

    def bands():
        return [name for name, _colour, _items in
                views.kanban_order(board, board.visible_tasks(False), False,
                                   group="project", sort="project")]

    assert bands() == ex["before"]["kanban_bands"]
    assert _move(board, "p-app", -1) is True
    assert bands() == ex["after"]["kanban_bands"]


def test_TC_5952_the_gantt_project_groups_follow_the_new_order(tmp_path):
    """TC-5952 (LLR-5614.2) — gantt_plan groups before and after the move."""
    ex = EXAMPLES["propagation"]
    views = importlib.import_module("taskboard.views")
    board = make_board(tmp_path, name="gantt.json")

    def groups():
        plan = views.gantt_plan(board, False, None, DAY, 0)
        return ["Inbox" if g.project is None else g.project.name for g in plan]

    assert groups() == ex["before"]["gantt_groups"]
    assert _move(board, "p-app", -1) is True
    assert groups() == ex["after"]["gantt_groups"]


def test_TC_5953_the_lanes_and_matrix_paint_the_new_order(tmp_path):
    """TC-5953 (LLR-5614.3) — painted `_kanban_matrix` rows and `_kanban_lanes` labels."""
    ex = EXAMPLES["propagation"]
    views = importlib.import_module("taskboard.views")
    board = make_board(tmp_path, name="paint.json")
    sel = EXAMPLES["fixture"]["selected_task"]

    def painted():
        matrix = _painted_labels(
            views._kanban_matrix(board, False, sel, DAY, 118, 30, {}))
        lanes = _painted_labels(
            views._kanban_lanes(board, False, sel, DAY, 118, 30, {},
                                sort="project", group="project"))
        return {"matrix_rows": matrix, "kanban_lanes": lanes}

    before = painted()
    assert before["matrix_rows"] == ex["before"]["matrix_rows"]
    assert before["kanban_lanes"] == ex["before"]["kanban_lanes"]
    assert _move(board, "p-app", -1) is True
    after = painted()
    assert after["matrix_rows"] == ex["after"]["matrix_rows"]
    assert after["kanban_lanes"] == ex["after"]["kanban_lanes"]


def test_TC_5954_present_ranks_stay_and_unranked_follow_board_order(tmp_path):
    """TC-5954 (LLR-5614.4) — ranked keep rank order; unranked follow the move."""
    ex = EXAMPLES["present"]
    models = importlib.import_module("taskboard.models")
    board = make_board(tmp_path, name="ranked.json", ranks=True)
    assert {p.id: p.present_rank for p in board.projects} == ex["ranks_before"]
    assert [p.id for p in models.present_order(board)] == ex["order_before"]
    assert _move(board, "p-app", -1) is True
    assert {p.id: p.present_rank for p in board.projects} == ex["ranks_after"]
    assert {p.id: p.present_rank for p in board.projects} == ex["ranks_before"]
    assert [p.id for p in models.present_order(board)] == ex["order_after"]
    assert [p.id for p in models.present_order(board)] == ex["order_before"]
    assert ids(board) == ex["board_order_after"]

    unranked = make_board(tmp_path, name="unranked.json", ranks=False)
    assert {p.id: p.present_rank for p in unranked.projects} == ex["unranked_ranks_before"]
    assert [p.id for p in models.present_order(unranked)] == ex["unranked_order_before"]
    assert _move(unranked, "p-app", -1) is True
    assert {p.id: p.present_rank for p in unranked.projects} == ex["unranked_ranks_after"]
    assert {p.id: p.present_rank for p in unranked.projects} == ex["unranked_ranks_before"]
    assert [p.id for p in models.present_order(unranked)] == ex["unranked_order_after"]
    assert ids(unranked) == ex["unranked_board_order_after"]


# --------------------------------------------------------------------------- #
# HLR-5617 / LLR-5617.1-.4 — the keys are in the seat and on the screen
# --------------------------------------------------------------------------- #
def _key_row(keys: str):
    keymap = importlib.import_module("taskboard.keymap")
    return next((k for k in keymap.KEYMAP if k.keys == keys), None)


def _row_dict(row) -> dict:
    return {"keys": row.keys, "show": row.show, "action": row.action,
            "label": row.label,
            "views": list(row.views) if row.views is not None else None,
            "group": row.group, "bar": row.bar}


def test_TC_5961_the_up_row_is_in_the_key_seat():
    """TC-5961 (LLR-5617.1) — the raw KEYMAP up row equals keys.up; action registered."""
    ex = EXAMPLES["keys"]["up"]
    row = _key_row(ex["keys"])
    assert row is not None, f"no KEYMAP row with keys {ex['keys']!r}"
    assert _row_dict(row) == ex
    app_cls = _need("taskboard.app", "TaskboardApp")
    assert "project_move" in app_cls.BOARD_ACTIONS


def test_TC_5962_the_down_row_is_in_the_key_seat():
    """TC-5962 (LLR-5617.2) — the raw KEYMAP down row equals keys.down."""
    ex = EXAMPLES["keys"]["down"]
    row = _key_row(ex["keys"])
    assert row is not None, f"no KEYMAP row with keys {ex['keys']!r}"
    assert _row_dict(row) == ex


def test_TC_5963_the_bars_and_help_list_the_keys_only_in_the_kanban():
    """TC-5963 (LLR-5617.3) — bar/palette/widths for the kanban; neither elsewhere."""
    ex = EXAMPLES["keys"]["bar"]
    keymap = importlib.import_module("taskboard.keymap")
    up = ("K", EXAMPLES["keys"]["up"]["label"], EXAMPLES["keys"]["up"]["action"])
    down = ("J", EXAMPLES["keys"]["down"]["label"], EXAMPLES["keys"]["down"]["action"])

    kanban_more = [(k.show, k.label, k.action) for k in keymap.bar_keys("kanban", "more")]
    assert (up in kanban_more) is ex["kanban_more_has_up"]
    assert (down in kanban_more) is ex["kanban_more_has_down"]
    # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
    # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
    palette = [(k.show, k.label, k.action) for k in keymap.palette_rows("kanban")]
    assert (up in palette) is ex["kanban_palette_has_up"]
    assert (down in palette) is ex["kanban_palette_has_down"]
    primary = [(k.show, k.label, k.action) for k in keymap.bar_keys("kanban", "primary")]
    has_neither_primary = not any(show in ("K", "J") for show, _l, _a in primary)
    assert has_neither_primary is ex["kanban_primary_has_neither"]
    for view in ("swimlanes", "agenda", "gantt", "focus"):
        more = [(k.show, k.label, k.action) for k in keymap.bar_keys(view, "more")]
        assert not any(show in ("K", "J") for show, _l, _a in more), view

    for width_key, expected in ex["widths"].items():
        width = int(width_key)
        entries, dropped = keymap.fit_bar(width, "kanban", "more")
        assert keymap.key_bar_plain(width, "kanban", "more") == expected["plain"], width_key
        assert dropped == expected["dropped"], width_key
        assert any(show == "K" for show, _label in entries) is expected["shows_K"], width_key
        assert any(show == "J" for show, _label in entries) is expected["shows_J"], width_key


def test_TC_5964_the_readme_documents_both_seat_spellings():
    """TC-5964 (LLR-5617.4) — README key table holds both exact backticked spellings."""
    ex_up = EXAMPLES["keys"]["up"]["keys"]
    ex_down = EXAMPLES["keys"]["down"]["keys"]
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    table_rows = [ln for ln in text.splitlines() if ln.startswith("| `")]
    assert any(f"`{ex_up}`" in ln for ln in table_rows), ex_up
    assert any(f"`{ex_down}`" in ln for ln in table_rows), ex_down
    # and the kanban prose describes the project-order move
    kanban = text.split("\n## Kanban\n", 1)[1].split("\n## ", 1)[0]
    assert re.search(r"project", kanban, re.I) and "K" in kanban and "J" in kanban


# --------------------------------------------------------------------------- #
# HLR-5618 / LLR-5618.3 — hostile ids and hostile deltas
# --------------------------------------------------------------------------- #
def test_TC_5969_hostile_ids_and_deltas_never_move_or_raise(tmp_path):
    """TC-5969 (LLR-5618.3) — hostile_ids, hostile_deltas and the archived/missing refusals."""
    ex = EXAMPLES
    cases = list(ex["hostile_ids"]) + list(ex["hostile_deltas"])
    cases += [ex["refusals"]["archived_down"], ex["refusals"]["missing"]]
    for i, case in enumerate(cases):
        board = make_board(tmp_path, name=f"hostile-{i}.json")
        assert ids(board) == case["order"]
        ok = _move(board, case["project_id"], case["delta"])
        assert ok is case["ok"], case
        assert ids(board) == case["order"], case
        assert (ids(board) == ex["orders"]["initial"]) is case["unchanged"], case
