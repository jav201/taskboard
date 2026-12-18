"""incT1 — tags on projects: the stored shape and the normalisation rule at layer 0.

Batch 2026-12-17-batch-01 · US-5601 · HLR-5601..5603, HLR-5607, HLR-5608 ·
LLR-5601.1/.2, LLR-5602.1-.5, LLR-5603.1-.8, LLR-5607.3, LLR-5608.1 ·
TC-5901..5913, TC-5928, TC-5929, TC-5932, TC-5933.

Every expected value comes from `incT1/examples/examples.json` (loaded here,
never retyped).  New seams are reached lazily (`importlib.import_module` +
`getattr` inside the test body), so the suite collects on the base tree and
every node fails RED individually there (an absent new function is an assertion
failure, never a module-level import error).
"""
from __future__ import annotations

import copy
import importlib
import json
import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from taskboard import keymap
from taskboard.models import Board, Project
from taskboard.team_sync import TeamState

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-17-batch-01" / "incT1"
                  / "examples" / "examples.json")
EXAMPLES = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))

def _models():
    return importlib.import_module("taskboard.models")


def _need(name):
    fn = getattr(_models(), name, None)
    assert fn is not None, f"taskboard.models.{name} is not on this tree"
    return fn


def _row(value, sample=EXAMPLES) -> dict:
    return sample[value] if isinstance(value, str) else value


def _write_raw_board(path: Path, projects: list[dict], tasks: list[dict] | None = None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "phases": ["Backlog", "Doing", "Done"],
        "projects": projects,
        "tasks": tasks or [],
        "settings": {"migrations": {"links": 1, "milestones": 1},
                     "seen_view_renumber_2026_07": True},
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def _team_state(tmp_path: Path, projects: list[dict]) -> TeamState:
    shared = tmp_path / "shared"
    shared.mkdir(parents=True, exist_ok=True)
    (shared / "team.json").write_text(json.dumps({
        "version": 1,
        "phases": ["Backlog", "Doing", "Done"],
        "roster": [{"id": "a", "name": "A", "hue": "sky"}],
        "projects": projects,
    }), encoding="utf-8")
    state = TeamState.from_settings(str(shared), "a")
    assert state is not None and state.load_config() is True
    return state


def _frame_sig(text) -> tuple[str, list[tuple[int, int, str]]]:
    return (text.plain, [(s.start, s.end, str(s.style)) for s in text.spans])


# =========================================================================== #
# HLR-5601 — stored shape and the one reader
# =========================================================================== #
def test_TC_5901_stored_shape_and_round_trip(tmp_path):
    """LLR-5601.1: `\"tags\"` is the normalised JSON list, written only when
    non-empty; a board with no tags saves byte-identical.  RED on base: the
    typed case lands in `extra` raw (`Acme` survives)."""
    models = _models()
    Board = models.Board
    Project = models.Project
    typed = EXAMPLES["normalization"][7]["input"]        # `acme, lanzamiento` / `Acme, lanzamiento`
    raw_value = ["Acme", "lanzamiento"]
    with_tags = EXAMPLES["stored_shape"]["with_tags"]
    project = Project.from_dict({"id": "p1", "name": "App móvil", "tags": raw_value})
    path1 = tmp_path / "with.json"
    Board([project], [], path1).save()
    saved = json.loads(path1.read_text(encoding="utf-8"))["projects"][0]
    for key, expected in with_tags.items():
        assert saved.get(key) == expected, (key, typed)

    plain = Project.from_dict({"id": "p2", "name": "Plain"})
    path2 = tmp_path / "without.json"
    Board([plain], [], path2).save()
    saved2 = json.loads(path2.read_text(encoding="utf-8"))["projects"][0]
    assert not any(key in saved2 for key in with_tags)

    path3 = tmp_path / "roundtrip.json"
    Board([Project.from_dict({"id": "p3", "name": "Alpha", "color": "sky",
                              "status": "on_track"})], [], path3).save()
    before = path3.read_bytes()
    assert b'"tags"' not in before
    Board.load(path3).save()
    assert path3.read_bytes() == before


def test_TC_5902_project_tags_is_the_one_reader():
    """LLR-5601.2: stored order, duplicates dropped (first kept); `()` for
    None / non-Project / unreadable; legacy extra only when the field is
    absent, never when present and empty."""
    project_tags = _need("project_tags")
    Project = _models().Project
    assert project_tags(None) == tuple(EXAMPLES["project_tags"]["none"])
    assert project_tags({}) == tuple(EXAMPLES["project_tags"]["non_project_dict"])
    assert project_tags(7) == tuple(EXAMPLES["project_tags"]["non_project_int"])
    for row in EXAMPLES["stored"]:
        project = Project.from_dict({"id": "p1", "name": "P", "tags": row["value"]})
        assert project_tags(project) == tuple(row["tags"])

    assert project_tags(SimpleNamespace(tags=[], extra={"tags": ["old"]})) == tuple(
        EXAMPLES["project_tags"]["empty_field_with_legacy_extra"])
    assert project_tags(SimpleNamespace(tags=["new"], extra={"tags": ["old"]})) == tuple(
        EXAMPLES["project_tags"]["present_field_ignores_legacy_extra"])
    assert project_tags(SimpleNamespace(extra={"tags": ["Acme"]})) == tuple(
        EXAMPLES["project_tags"]["legacy_absent_field"])


# =========================================================================== #
# HLR-5602 — normalisation
# =========================================================================== #
def test_TC_5903_entry_case_nfc_leading_hash_and_controls():
    """LLR-5602.1: strip controls → NFC → trim → one leading `#` → Unicode
    lower-case per entry (rows 0, 2, 4, 6, 12)."""
    entry = _need("normalise_tag_entry")
    norm = _need("normalise_tags")
    for idx in (0, 2, 4, 6, 12):
        row = EXAMPLES["normalization"][idx]
        assert entry(row["input"]) == row["tags"][0], (idx, row["input"])
        assert norm([row["input"]]) == tuple(row["tags"]), idx


def test_TC_5904_entries_split_on_commas_and_whitespace():
    """LLR-5602.2: commas and whitespace separate entries; empty pieces and a
    piece exactly `#` are ignored (rows 3, 7, 8, 22, 23; stored[1])."""
    parse = _need("parse_tag_field")
    norm = _need("normalise_tags")
    for idx in (3, 7, 8, 22, 23):
        row = EXAMPLES["normalization"][idx]
        assert parse(row["input"]) == (tuple(row["tags"]), row["error"]), idx
    row = EXAMPLES["stored"][1]
    assert norm(row["value"]) == tuple(row["tags"])


def test_TC_5905_tag_characters_and_length_bounds():
    """LLR-5602.3: 1..max_tag_len of Unicode letters/digits/`-`/`_`, starting
    and ending alphanumeric; 9/9 (rows 1, 5, 10, 11, 13, 14, 15, 16, 17)."""
    entry = _need("normalise_tag_entry")
    parse = _need("parse_tag_field")
    for idx in (1, 5, 10, 11, 13, 14, 15, 16, 17):
        row = EXAMPLES["normalization"][idx]
        expected = row["tags"][0] if row["tags"] else None
        assert entry(row["input"]) == expected, idx
        assert parse(row["input"]) == (tuple(row["tags"]), row["error"]), idx


def test_TC_5906_duplicates_keep_first_and_order():
    """LLR-5602.4: first occurrence kept, order kept (row 9 and stored[0])."""
    parse = _need("parse_tag_field")
    norm = _need("normalise_tags")
    project_tags = _need("project_tags")
    row = EXAMPLES["normalization"][9]
    assert parse(row["input"]) == (tuple(row["tags"]), row["error"])
    stored = EXAMPLES["stored"][0]
    assert norm(stored["value"]) == tuple(stored["tags"])
    project = _models().Project.from_dict({"id": "p1", "name": "P",
                                           "tags": stored["value"]})
    assert project_tags(project) == tuple(stored["tags"])


def test_TC_5907_at_most_eight_tags():
    """LLR-5602.5: first 8 valid tags in order; 12 stored entries, 5,000
    entries and the 8-tag field (rows 19, over_max, thousands)."""
    parse = _need("parse_tag_field")
    norm = _need("normalise_tags")
    project_tags = _need("project_tags")
    over = EXAMPLES["hostile"]["over_max"]
    assert norm(over["value"]) == tuple(over["tags"])
    assert project_tags(_models().Project.from_dict(
        {"id": "p1", "name": "P", "tags": over["value"]})) == tuple(over["tags"])
    thousands = EXAMPLES["hostile"]["thousands"]
    values = [f"tag{i}" for i in range(thousands["count"])]
    assert norm(values) == tuple(thousands["tags"])
    row = EXAMPLES["normalization"][19]
    assert parse(row["input"]) == (tuple(row["tags"]), row["error"])


# =========================================================================== #
# HLR-5603 — hostile stored tags and team.json
# =========================================================================== #
@pytest.mark.parametrize("row", EXAMPLES["hostile"]["not_list"],
                         ids=[repr(r["value"]) for r in EXAMPLES["hostile"]["not_list"]])
def test_TC_5908_non_list_stored_tags_read_empty(tmp_path, row):
    """LLR-5603.1: a non-list stored value gives `()` and a clean load report,
    never raising (5/5)."""
    project_tags = _need("project_tags")
    Project = _models().Project
    project = Project.from_dict({"id": "p1", "name": "Alpha", "tags": row["value"]})
    assert project_tags(project) == tuple(row["tags"])
    path = _write_raw_board(tmp_path / "hostile.json",
                            [{"id": "p1", "name": "Alpha", "tags": row["value"]}])
    board = _models().Board.load(path)
    assert len(board.projects) == 1
    assert board.load_report.get("projects_rescued", 0) == 0
    assert project_tags(board.projects[0]) == tuple(row["tags"])


def test_TC_5909_non_strings_and_nested_lists_are_ignored():
    """LLR-5603.2: non-string entries ignored and nested lists never flattened."""
    project_tags = _need("project_tags")
    norm = _need("normalise_tags")
    Project = _models().Project
    for key in ("non_strings", "nested"):
        row = EXAMPLES["hostile"][key]
        assert norm(row["value"]) == tuple(row["tags"]), key
        project = Project.from_dict({"id": "p1", "name": "P", "tags": row["value"]})
        assert project_tags(project) == tuple(row["tags"]), key


def test_TC_5910_controls_removed_from_stored_tags():
    """LLR-5603.3: control characters are removed before normalising.

    The one-entry canonicaliser is checked directly as well as through
    `normalise_tags`/`project_tags`: the stored path strips controls before it
    calls the entry canonicaliser, so only a direct entry call tells whether
    the canonicaliser itself obeys the rule.
    """
    project_tags = _need("project_tags")
    norm = _need("normalise_tags")
    entry = _need("normalise_tag_entry")
    row = EXAMPLES["hostile"]["controls"]
    for raw, expected in zip(row["value"], row["tags"]):
        assert entry(raw) == expected, raw
    assert norm(row["value"]) == tuple(row["tags"])
    project = _models().Project.from_dict(
        {"id": "p1", "name": "P", "tags": row["value"]})
    assert project_tags(project) == tuple(row["tags"])


def test_TC_5911_overlong_stored_entry_ignored_not_truncated():
    """LLR-5603.4: a stored entry longer than max_tag_len is ignored, never
    truncated into a tag."""
    project_tags = _need("project_tags")
    norm = _need("normalise_tags")
    huge = EXAMPLES["hostile"]["huge"]
    value = ["a" * huge["entry_length"], "acme"]
    assert norm(value) == tuple(huge["tags"])
    assert project_tags(_models().Project.from_dict(
        {"id": "p1", "name": "P", "tags": value})) == tuple(huge["tags"])
    too_long = "a" * (EXAMPLES["max_tag_len"] + 1)
    assert norm([too_long]) == ()
    assert project_tags(_models().Project.from_dict(
        {"id": "p1", "name": "P", "tags": [too_long]})) == ()


def test_TC_5912_thousands_of_stored_entries_read_totally(tmp_path):
    """LLR-5603.5: 5,000 stored entries read totally, first 8 valid kept, the
    board opens without a rescue."""
    project_tags = _need("project_tags")
    norm = _need("normalise_tags")
    row = EXAMPLES["hostile"]["thousands"]
    values = [f"tag{i}" for i in range(row["count"])]
    assert norm(values) == tuple(row["tags"])
    path = _write_raw_board(tmp_path / "thousands.json",
                            [{"id": "p1", "name": "Alpha", "tags": values}])
    board = _models().Board.load(path)
    assert board.load_report.get("projects_rescued", 0) == 0
    assert board.projects[0].name == "Alpha"
    assert not board.projects[0].extra.get("_rescued")
    assert project_tags(board.projects[0]) == tuple(row["tags"])


def test_TC_5913_team_json_new_project_takes_normalised_tags(tmp_path):
    """LLR-5603.6: a synced team.json project new to the board is built through
    the same loading rule (`Acme, 7, ['x'], diseño` → acme, diseño)."""
    project_tags = _need("project_tags")
    synced = {"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"], "diseño"]}
    state = _team_state(tmp_path, [synced])
    board = Board([], [], tmp_path / "team.json")
    state.apply_config_to_board(board)
    project = next(p for p in board.projects if p.id == "p1")
    expected = tuple(EXAMPLES["normalization"][0]["tags"]
                     + EXAMPLES["normalization"][5]["tags"])
    assert project_tags(project) == expected


def test_TC_5932_team_json_existing_project_keeps_its_tags(tmp_path):
    """LLR-5603.7: an existing board project keeps its own tags when a synced
    entry with the same id carries another list."""
    project_tags = _need("project_tags")
    state = _team_state(tmp_path, [{"id": "p1", "name": "Shared", "tags": ["new"]}])
    existing = Project.from_dict({"id": "p1", "name": "Old", "tags": ["old"]})
    board = Board([existing], [], tmp_path / "team.json")
    state.apply_config_to_board(board)
    assert project_tags(existing) == ("old",)


def test_TC_5933_team_json_hostile_tags_new_project_no_raise(tmp_path):
    """LLR-5603.8: a synced team.json project with hostile tags is read totally."""
    project_tags = _need("project_tags")
    hostile = next(r for r in EXAMPLES["hostile"]["not_list"] if r["value"] == 7)
    state = _team_state(tmp_path, [{"id": "p2", "name": "Second",
                                    "tags": hostile["value"]}])
    board = Board([], [], tmp_path / "team.json")
    state.apply_config_to_board(board)
    project = next(p for p in board.projects if p.id == "p2")
    assert project_tags(project) == tuple(hostile["tags"])


# =========================================================================== #
# HLR-5607 / HLR-5608 — keys and scope guards at layer 0
# =========================================================================== #
def test_TC_5928_keymap_keeps_p_P_and_binds_no_tags_key():
    """LLR-5607.3 (layer-0 half, amended by batch 2026-12-18-batch-01): Q → add_project,
    p → plan, P → manage_projects, ProjectPicker `e` → edit, no keymap entry mentions
    tags, key list unchanged."""
    from taskboard.modals import ProjectPicker
    keys = keymap.KEYMAP
    # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan (P2's LLR-5840.6)
    assert any(k.keys == "Q" and k.action == "add_project" for k in keys)
    assert any(k.keys == "p" and k.action == "plan" for k in keys)
    assert any(k.keys == "P" and k.action == "manage_projects" for k in keys)
    bound = {}
    for b in ProjectPicker.BINDINGS:
        key = b.key if hasattr(b, "key") else b[0]
        action = b.action if hasattr(b, "action") else b[1]
        for part in key.split(","):
            bound[part.strip()] = action
    assert bound.get("e") == "edit"
    # R-E4-1: incT1 binds no tags key; the only tags action is incT3's picker (I-T3-2).
    # Matched as a WORD (batch 7 R-BE-4, as R-BE-3): incG3's `stage_move` action
    # holds the letters "tag" inside "stage".
    for k in keys:
        assert (not re.search(r"(^|[^a-z])tags?([^a-z]|$)", k.action.lower())
                or k.action == "tag_lens"), k


@pytest.mark.parametrize("mode, render", [
    ("kanban", lambda b: __import__("taskboard.views", fromlist=["render_view"]).render_view(
        "kanban", b, False, None, date(2026, 12, 17), width=100, height=30, tick=0)),
    ("gantt", lambda b: __import__("taskboard.views", fromlist=["render_view"]).render_view(
        "gantt", b, False, None, date(2026, 12, 17), width=100, height=30, tick=0)),
    ("presentation", lambda b: __import__("taskboard.views", fromlist=["render_present"]).render_present(
        b, None, None, date(2026, 12, 17), 100, 30)),
])
def test_TC_5929_tags_draw_nowhere_else(tmp_path, mode, render):
    """LLR-5608.1: kanban, gantt and presentation frames of a tagged board equal
    the same board with every `tags` key removed; the keymap's key list is
    unchanged."""
    import project_tags_fixture as fx
    projects = fx.board_projects(fx.BOARDS_DATA[0][3])
    stripped = copy.deepcopy(projects)
    for p in stripped:
        p.pop("tags", None)
    tasks = [{"id": "t1", "title": "Alpha work", "project_id": projects[0]["id"],
              "phase": "Doing", "due_date": "2026-12-20"}]
    with_path = _write_raw_board(tmp_path / f"with-{mode}.json", projects, tasks)
    without_path = _write_raw_board(tmp_path / f"without-{mode}.json", stripped, tasks)
    with_board = _models().Board.load(with_path)
    without_board = _models().Board.load(without_path)
    with_frame = render(with_board)
    without_frame = render(without_board)
    assert _frame_sig(with_frame) == _frame_sig(without_frame)
