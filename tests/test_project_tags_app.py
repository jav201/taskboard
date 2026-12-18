"""incT1 — tags on projects: the project form, its in-use label and saves.

Batch 2026-12-17-batch-01 · US-5601 · HLR-5604..5608 ·
LLR-5604.1-.5, LLR-5605.1-.3, LLR-5606.1-.5, LLR-5607.1-.5, LLR-5608.2/.3 ·
AT-5601..AT-5608 · TC-5914..5927, TC-5930, TC-5931, TC-5934..TC-5936.

Every AT and TC drives the real `TaskboardApp` through Textual's pilot over
boards under `tmp_path` (the suite's conftest fakes `Path.home`).  Expected
labels, prefills, notices, stored shapes and the key line come from
`incT1/examples/examples.json`; none is retyped.  No clipboard key is pressed.
The new seams (`#f-tags`, `#f-tags-label`, `tags_in_use`) are absent on the
base tree, so these tests run RED there on their first product query/assertion.
"""
from __future__ import annotations

import copy
import importlib
import json
import re
from datetime import date, datetime as dt
from pathlib import Path

import pytest
from rich.text import Text
from textual.widgets import Button, Input, Label, OptionList

import project_tags_fixture as fx
from taskboard import dates, keymap
from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.boards import BoardEntry, Registry
from taskboard.models import Board, Project
from taskboard.views import render_view

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-17-batch-01" / "incT1"
                  / "examples" / "examples.json")
EXAMPLES = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))

TODAY = date(2026, 12, 17)
NOW = dt(2026, 12, 17, 9, 30)
TEN_THOUSAND_TAGS = ", ".join(f"tag{i}" for i in range(10_000))
TAG_PREFIX = EXAMPLES["in_use"]["label"].split("in use:")[0] + "in use: "


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


class _Now(dt):
    @classmethod
    def now(cls, tz=None):
        return NOW


@pytest.fixture
def frozen(tmp_path, monkeypatch):
    """`Path.home()` → this test's folder; the app's date and clock frozen."""
    from taskboard import app as app_module, models, views, modals
    import taskboard.__main__ as entry
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    for mod in (app_module, models, views, modals):
        monkeypatch.setattr(mod, "date", _Today)
    monkeypatch.setattr(app_module, "datetime", _Now)
    monkeypatch.setattr(entry, "datetime", _Now)
    return tmp_path


def _expected_label(counts: dict[str, int]) -> str:
    if not counts:
        return EXAMPLES["in_use"]["label_none"]
    order = sorted(counts, key=lambda tag: (-counts[tag], tag))
    return TAG_PREFIX + " · ".join(f"{tag} {counts[tag]}" for tag in order)


def _app_single(path) -> TaskboardApp:
    return TaskboardApp(board_path=str(path), team_sync_interval=1e9)


def _app_registry(reg_path, board_path) -> TaskboardApp:
    registry = Registry.load(reg_path, board_path)
    return TaskboardApp(board_path=str(board_path), registry=registry,
                        team_sync_interval=1e9)


async def _press(pilot, *keys):
    for key in keys:
        await pilot.press(key)
        await pilot.pause()


async def _settle(pilot, n: int = 3):
    for _ in range(n):
        await pilot.pause()


async def _type(pilot, text: str):
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


def _plain(widget) -> str:
    content = widget.content
    return content.plain if hasattr(content, "plain") else str(content)


def _notes(app) -> list[str]:
    return [str(n.message) for n in app._notifications]


def _records(path: Path) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))["projects"]


def _record_named(path: Path, name: str) -> dict:
    return next(p for p in _records(path) if p.get("name") == name)


def _folder_snapshot(folder: Path, read_file=None):
    folder = Path(folder)
    read_file = read_file or (lambda item: item.read_bytes())
    out = []
    for item in sorted(folder.rglob("*")):
        rel = str(item.relative_to(folder))
        if item.is_dir():
            out.append((rel, "dir"))
        else:
            out.append((rel, "file", read_file(item), item.stat().st_mtime_ns))
    return out


def _frame_sig(text) -> tuple[str, list[tuple[int, int, str]]]:
    return (text.plain, [(s.start, s.end, str(s.style)) for s in text.spans])


def _assert_frames_match_tagged_board(path: Path, tmp_path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    stripped = copy.deepcopy(data)
    for proj in stripped["projects"]:
        proj.pop("tags", None)
    other = tmp_path / "stripped-frame-board.json"
    other.write_text(json.dumps(stripped, indent=2, ensure_ascii=False),
                     encoding="utf-8")
    with_tags = Board.load(path)
    without_tags = Board.load(other)
    for mode in ("kanban", "gantt"):
        frame_with = render_view(mode, with_tags, False, None, TODAY,
                                 width=100, height=30, tick=0)
        frame_without = render_view(mode, without_tags, False, None, TODAY,
                                    width=100, height=30, tick=0)
        assert _frame_sig(frame_with) == _frame_sig(frame_without), mode


async def _open_new(pilot, app):
    await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
    await _settle(pilot)
    assert type(app.screen).__name__ == "ProjectModal", "`p` did not open the form"
    return app.screen


async def _start_on_board(pilot, app):
    """Leave the multi-board home the app opens on, if it is showing."""
    await pilot.pause()
    if type(app.screen).__name__ == "BoardsHome":
        await pilot.press("escape")
        await _settle(pilot)
    assert type(app.screen).__name__ != "BoardsHome"


async def _open_edit(pilot, app, index: int = 0):
    await pilot.press("P")
    await pilot.pause()
    assert type(app.screen).__name__ == "ProjectPicker", "`P` did not open Projects"
    app.screen.query_one("#proj-list", OptionList).highlighted = index
    await pilot.pause()
    await pilot.press("e")
    await _settle(pilot)
    assert type(app.screen).__name__ == "ProjectModal", "`e` did not open the form"
    return app.screen


async def _close_modals(pilot, app):
    for _ in range(4):
        if type(app.screen).__name__ in ("ProjectModal", "ProjectPicker"):
            await pilot.press("escape")
            await pilot.pause()
        else:
            break


def _tags_input(screen) -> Input:
    return screen.query_one("#f-tags", Input)


def _tags_label(screen) -> Label:
    return screen.query_one("#f-tags-label", Label)


def _assert_tags_directly_under_name(screen):
    box = screen.query_one("#modal-box")
    ids = [c.id for c in box.children]
    assert "f-name" in ids, ids
    pos = ids.index("f-name")
    assert ids[pos + 1:pos + 3] == ["f-tags-label", "f-tags"], ids
    grid = screen.query_one(".modal-grid")
    assert len(grid.query("#f-tags")) == 0
    assert len(grid.query("#f-tags-label")) == 0


# =========================================================================== #
# AT-5601 — stored shape and round-trip
# =========================================================================== #
async def test_AT_5601_stored_shape_and_round_trip(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "seed", "name": "Seed", "color": "sky", "status": "on_track"},
    ])
    seeded = Board.load(path)
    seeded.settings["calendar"] = {"weekend": [5, 6], "countries": ["MX", "US"]}
    seeded.save()
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        before = path.read_bytes()
        app.board.save()
        await pilot.pause()
        assert path.read_bytes() == before

        await _open_new(pilot, app)
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-name"
        await _type(pilot, "App móvil")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _type(pilot, "Acme, lanzamiento")
        await pilot.press("alt+s")
        await _settle(pilot)
        saved = _record_named(path, "App móvil")
        for key, expected in EXAMPLES["stored_shape"]["with_tags"].items():
            assert saved.get(key) == expected

        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "Plain")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await pilot.press("alt+s")
        await _settle(pilot)
        plain = _record_named(path, "Plain")
        assert not any(k in plain for k in EXAMPLES["stored_shape"]["with_tags"])


# =========================================================================== #
# AT-5602 — normalisation through the form
# =========================================================================== #
COMBINED_TAGS = (list(EXAMPLES["normalization"][0]["tags"])
                 + list(EXAMPLES["normalization"][3]["tags"])
                 + list(EXAMPLES["normalization"][5]["tags"]))


@pytest.mark.parametrize("arm, text, expected", [
    ("combined", "Acme, ACME , lanzamiento q1, #diseño", COMBINED_TAGS),
    ("dedupe", EXAMPLES["normalization"][9]["input"],
     EXAMPLES["normalization"][9]["tags"]),
    ("eight", EXAMPLES["normalization"][19]["input"],
     EXAMPLES["normalization"][19]["tags"]),
], ids=["combined", "dedupe", "eight"])
async def test_AT_5602_normalisation_through_the_form(frozen, arm, text, expected):
    home = frozen / ".taskboard"
    path = fx.write_board(home / f"{arm}.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        tags = _tags_input(app.screen)
        tags.focus()
        await pilot.pause()
        await _type(pilot, text)
        await pilot.press("alt+s")
        await _settle(pilot)
    rec = _records(path)[0]
    assert rec.get("tags") == list(expected), arm


# =========================================================================== #
# AT-5603 — a hostile board file opens and saves safely
# =========================================================================== #
async def test_AT_5603_hostile_board_opens_and_saves_safely(frozen):
    home = frozen / ".taskboard"
    hostile = EXAMPLES["hostile"]
    not_list = {r["value"] if isinstance(r["value"], (str, int, type(None), bool))
                else json.dumps(r["value"]): r["tags"] for r in hostile["not_list"]}
    projects = [
        {"id": "p1", "name": "NonListString", "color": "sky", "status": "on_track",
         "tags": "acme"},
        {"id": "p2", "name": "NonListInt", "color": "sky", "status": "on_track",
         "tags": 7},
        {"id": "p3", "name": "NonStrings", "color": "sky", "status": "on_track",
         "tags": hostile["non_strings"]["value"]},
        {"id": "p4", "name": "Controls", "color": "sky", "status": "on_track",
         "tags": hostile["controls"]["value"]},
        {"id": "p5", "name": "Huge", "color": "sky", "status": "on_track",
         "tags": ["a" * hostile["huge"]["entry_length"], "acme"]},
        {"id": "p6", "name": "Thousands", "color": "sky", "status": "on_track",
         "tags": [f"tag{i}" for i in range(hostile["thousands"]["count"])]},
    ]
    expected_prefills = {
        "p1": ", ".join(not_list["acme"]),
        "p2": ", ".join(not_list[7]),
        "p3": ", ".join(hostile["non_strings"]["tags"]),
        "p4": ", ".join(hostile["controls"]["tags"]),
        "p5": ", ".join(hostile["huge"]["tags"]),
        "p6": ", ".join(hostile["thousands"]["tags"]),
    }
    path = fx.write_board(home / "board.json", projects)
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        assert app.board.load_report.get("projects_rescued", 0) == 0
        await pilot.press("P")
        await pilot.pause()
        picker = app.screen
        assert type(picker).__name__ == "ProjectPicker"
        for i, proj in enumerate(app.board.projects):
            picker.query_one("#proj-list", OptionList).highlighted = i
            await pilot.pause()
            await pilot.press("e")
            await _settle(pilot)
            assert type(app.screen).__name__ == "ProjectModal"
            assert _tags_input(app.screen).value == expected_prefills[proj.id], proj.id
            if proj.id == "p6":
                await pilot.press("alt+s")
                await _settle(pilot)
                assert type(app.screen).__name__ == "ProjectPicker"
            else:
                await pilot.press("escape")
                await pilot.pause()
                assert type(app.screen).__name__ == "ProjectPicker"
    saved = _record_named(path, "Thousands")
    assert saved.get("tags") == list(hostile["thousands"]["tags"])


# =========================================================================== #
# AT-5604 — a teammate's team.json project
# =========================================================================== #
async def test_AT_5604_team_json_project_tags(frozen):
    home = frozen / ".taskboard"
    shared = frozen / "shared"
    shared.mkdir()
    expected_shared = (EXAMPLES["normalization"][0]["tags"]
                       + EXAMPLES["normalization"][5]["tags"])
    hostile_seven = next(r for r in EXAMPLES["hostile"]["not_list"] if r["value"] == 7)
    (shared / "team.json").write_text(json.dumps({
        "version": 1,
        "phases": ["Backlog", "Doing", "Done"],
        "roster": [{"id": "me", "name": "Me", "hue": "sky"}],
        "projects": [
            {"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"], "diseño"]},
            {"id": "p2", "name": "Second", "tags": 7},
            {"id": "p3", "name": "Synced Existing", "tags": ["new"]},
        ],
    }), encoding="utf-8")
    settings = {
        "migrations": {"links": 1, "milestones": 1},
        RENUMBER_NOTICE_KEY: True,
        "calendar": {"weekend": [5, 6], "countries": ["MX", "US"]},
        "team_shared_dir": str(shared),
        "team_user_id": "me",
    }
    path = fx.write_board(home / "board.json", [
        {"id": "p3", "name": "Existing", "color": "sky", "status": "on_track",
         "tags": ["old"]},
    ], settings=settings)
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        names = [p.name for p in app.board.projects]
        assert "Shared" in names and "Second" in names
        await pilot.press("P")
        await pilot.pause()
        picker = app.screen
        expected = {
            "Shared": ", ".join(expected_shared),
            "Second": ", ".join(hostile_seven["tags"]),
            # The shipped sync copies the name from team.json; the tags stay old.
            "Synced Existing": "old",
        }
        for name, prefill in expected.items():
            idx = [p.name for p in app.board.projects].index(name)
            picker.query_one("#proj-list", OptionList).highlighted = idx
            await pilot.pause()
            await pilot.press("e")
            await _settle(pilot)
            assert type(app.screen).__name__ == "ProjectModal"
            assert _tags_input(app.screen).value == prefill, name
            await pilot.press("escape")
            await pilot.pause()
            assert type(app.screen).__name__ == "ProjectPicker"


# =========================================================================== #
# AT-5605 — the new-project form, its label and the open board only
# =========================================================================== #
async def test_AT_5605_new_project_form_label_and_open_board_only(frozen, tmp_path):
    root = frozen / ".taskboard"
    reg_path, paths = fx.build_registry(root, fx.BOARDS_DATA)
    app = _app_registry(reg_path, paths["desarrollo"])
    other_folders = [paths["comercial"].parent, paths["operacion"].parent]
    other_before = [_folder_snapshot(f) for f in other_folders]
    other_bytes_before = [paths[k].read_bytes() for k in ("comercial", "operacion")]
    async with app.run_test(size=(118, 30)) as pilot:
        await _start_on_board(pilot, app)
        await _open_new(pilot, app)
        assert _plain(_tags_label(app.screen)) == EXAMPLES["in_use"]["label"]
        assert _tags_input(app.screen).placeholder == EXAMPLES["prefill"]["placeholder"]
        assert app.screen.query_one("#modal-box").region.width == EXAMPLES["project_box_width"]
        _assert_tags_directly_under_name(app.screen)
        assert [_folder_snapshot(f) for f in other_folders] == other_before
        tags = _tags_input(app.screen)
        tags.focus()
        await pilot.pause()
        await _type(pilot, "diseño")
        await pilot.press("alt+s")
        await _settle(pilot)
    created = _records(paths["desarrollo"])[-1]
    assert created.get("tags") == list(EXAMPLES["normalization"][5]["tags"])
    assert [paths[k].read_bytes() for k in ("comercial", "operacion")] == other_bytes_before
    assert [_folder_snapshot(f) for f in other_folders] == other_before
    _assert_frames_match_tagged_board(paths["desarrollo"], tmp_path)


async def test_AT_5605_hostile_and_missing_boards_keep_the_form_open(frozen, monkeypatch):
    root = frozen / ".taskboard"
    open_path = fx.write_board(root / "boards" / "desarrollo" / "board.json",
                               fx.board_projects(fx.BOARDS_DATA[0][3]))
    missing = root / "boards" / "missing" / "board.json"
    missing.parent.mkdir(parents=True, exist_ok=True)
    bad = root / "boards" / "bad" / "board.json"
    bad.parent.mkdir(parents=True, exist_ok=True)
    bad.write_text("{oops", encoding="utf-8")
    noperm = root / "boards" / "noperm" / "board.json"
    noperm.parent.mkdir(parents=True, exist_ok=True)
    noperm.write_text("{}", encoding="utf-8")
    noperm_key = str(noperm.resolve())
    orig_read_text, orig_read_bytes = Path.read_text, Path.read_bytes

    def read_text(self, *args, **kwargs):
        if str(Path(self).resolve()) == noperm_key:
            raise PermissionError("denied")
        return orig_read_text(self, *args, **kwargs)

    def read_bytes(self, *args, **kwargs):
        if str(Path(self).resolve()) == noperm_key:
            raise PermissionError("denied")
        return orig_read_bytes(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    entries = [
        BoardEntry("desarrollo", "Desarrollo", "lime", str(open_path.resolve())),
        BoardEntry("missing", "Missing", "sky", str(missing)),
        BoardEntry("bad", "Bad", "sky", str(bad)),
        BoardEntry("noperm", "NoPerm", "sky", str(noperm)),
        BoardEntry("win", "Win", "sky", "G:\\work\\board.json"),
    ]
    registry = Registry(path=root / "boards.json", entries=entries,
                        last="desarrollo", main_path=str(open_path.resolve()))
    app = TaskboardApp(board_path=str(open_path), registry=registry,
                       team_sync_interval=1e9)
    folders = [missing.parent, bad.parent, noperm.parent]
    before = [_folder_snapshot(f, read_file=lambda p: orig_read_bytes(p))
              for f in folders]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _start_on_board(pilot, app)
        app.clear_notifications()
        await pilot.pause()
        await _open_new(pilot, app)
        assert _plain(_tags_label(app.screen)) == EXAMPLES["in_use"]["open_only"]["label"]
        assert _notes(app) == []
        assert [_folder_snapshot(f, read_file=lambda p: orig_read_bytes(p))
                for f in folders] == before


# =========================================================================== #
# AT-5606 — editing, clearing and cancelling
# =========================================================================== #
async def test_AT_5606_editing_clearing_and_cancelling(frozen):
    home = frozen / ".taskboard"
    original = {"id": "p1", "name": "Alpha", "color": "sky", "status": "paused",
                "start_date": "2026-12-01", "due_date": "2026-12-15",
                "date_links": "together", "country": "MX",
                "tags": ["Diseño", "ACME"]}
    path = fx.write_board(home / "board.json", [original])
    expected_tags = (list(EXAMPLES["normalization"][0]["tags"])
                     + list(EXAMPLES["normalization"][5]["tags"]))
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        assert _tags_input(app.screen).value == EXAMPLES["prefill"]["with_tags"]
        tags = _tags_input(app.screen)
        tags.value = "Acme, diseño, acme"
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        rec = _records(path)[0]
        assert rec.get("tags") == expected_tags
        for key in ("name", "color", "status", "start_date", "due_date",
                    "date_links", "country"):
            assert rec.get(key) == original[key], key
        await _close_modals(pilot, app)

        await _open_edit(pilot, app, 0)
        _tags_input(app.screen).value = ""
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        rec = _records(path)[0]
        assert "tags" not in rec
        for key in ("name", "color", "status", "start_date", "due_date",
                    "date_links", "country"):
            assert rec.get(key) == original[key], key
        await _close_modals(pilot, app)

        await _open_edit(pilot, app, 0)
        tags = _tags_input(app.screen)
        tags.focus()
        await pilot.pause()
        await _type(pilot, "old")
        before = path.read_bytes()
        await pilot.press("escape")
        await _settle(pilot)
    assert path.read_bytes() == before
    assert "tags" not in _records(path)[0]


# =========================================================================== #
# AT-5607 — refusals in place
# =========================================================================== #
async def test_AT_5607_refusals_in_place(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["keep"]},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        arms = [
            (EXAMPLES["normalization"][13]["input"], EXAMPLES["messages"]["invalid_echo"]),
            (EXAMPLES["normalization"][17]["input"],
             EXAMPLES["messages"]["invalid_too_long_echo"]),
            ("a" * EXAMPLES["normalization"][18]["length"],
             EXAMPLES["messages"]["invalid_no_echo"]),
            (EXAMPLES["normalization"][20]["input"], EXAMPLES["messages"]["too_many"]),
        ]
        for entry, notice in arms:
            await _open_edit(pilot, app, 0)
            before = path.read_bytes()
            app.clear_notifications()
            tags = _tags_input(app.screen)
            tags.value = entry
            tags.focus()
            await pilot.pause()
            await pilot.press("alt+s")
            await _settle(pilot)
            assert type(app.screen).__name__ == "ProjectModal", notice
            assert notice in _notes(app), _notes(app)
            assert _tags_input(app.screen).has_focus
            assert path.read_bytes() == before
            await _close_modals(pilot, app)

        # control characters are removed before reading entries
        await _open_edit(pilot, app, 0)
        controls = EXAMPLES["hostile"]["controls"]
        _tags_input(app.screen).value = ", ".join(controls["value"][:2])
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        await _close_modals(pilot, app)
        assert _records(path)[0].get("tags") == list(controls["tags"][:2])

        # a refused date and Tags together: neither is written
        await _open_edit(pilot, app, 0)
        before = path.read_bytes()
        app.clear_notifications()
        app.screen.query_one("#f-start", Input).value = "banana"
        _tags_input(app.screen).value = "acme"
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal"
        assert dates.refusal_notice("start", "banana") in _notes(app)
        assert path.read_bytes() == before
        await _close_modals(pilot, app)

        # a valid date with a refused tag: neither is written
        await _open_edit(pilot, app, 0)
        before = path.read_bytes()
        app.clear_notifications()
        app.screen.query_one("#f-start", Input).value = "2026-12-20"
        _tags_input(app.screen).value = EXAMPLES["normalization"][13]["input"]
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal"
        assert EXAMPLES["messages"]["invalid_echo"] in _notes(app)
        assert path.read_bytes() == before


# =========================================================================== #
# AT-5608 — keys, geometry and Windows-first input
# =========================================================================== #
@pytest.mark.parametrize("size", [(118, 30), (80, 24)], ids=["118x30", "80x24"])
async def test_AT_5608_keys_geometry_and_typed_input(frozen, size):
    home = frozen / ".taskboard"
    path = fx.write_board(home / f"board-{size[0]}.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    expected_tags = EXAMPLES["normalization"][21]["tags"]
    typed_text = EXAMPLES["normalization"][21]["input"]
    app = _app_single(path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        assert app.screen.query_one("#modal-box").region.width == EXAMPLES["project_box_width"]
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-name"
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-color"
        tags = _tags_input(app.screen)
        tags.focus()
        await pilot.pause()
        await _type(pilot, typed_text)
        await pilot.press("alt+s")
        await _settle(pilot)
        assert _records(path)[-1].get("tags") == list(expected_tags)

        await _open_new(pilot, app)
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-name"
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _type(pilot, typed_text)
        for _ in range(30):
            await pilot.press("tab")
            await pilot.pause()
            if getattr(app.focused, "id", None) == "save":
                break
        assert getattr(app.focused, "id", None) == "save"
        await pilot.press("enter")
        await _settle(pilot)
        assert _records(path)[-1].get("tags") == list(expected_tags)

        await pilot.press("P")
        await pilot.pause()
        picker = app.screen
        picker.query_one("#proj-list", OptionList).highlighted = 0
        await pilot.pause()
        await pilot.press("e")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal"
        assert app.screen.query_one("#f-name", Input).value == "Alpha"

        assert app.screen.query_one("#modal-box").region.width == EXAMPLES["project_box_width"]
        _assert_tags_directly_under_name(app.screen)
        heights = [w.region.height
                   for w in app.screen.query_one(".modal-grid").children]
        assert heights == [2, 3, 2, 3, 2, 3, 2, 3, 2, 3]
        grid = app.screen.query_one(".modal-grid")
        assert len(grid.query("#f-tags")) == 0
        assert len(grid.query("#f-tags-label")) == 0
        assert _plain(app.screen.query_one(".modal-keys")) == EXAMPLES["project_key_line"]
        for k in keymap.KEYMAP:
            text = " ".join(str(getattr(k, f, "")) for f in
                            ("keys", "action", "label", "show")).lower()
            # R-E4-1: incT1 binds no tags key; the only tags action is incT3's
            # tag picker (LLR-5607.3, I-T3-2). Matched as a WORD (batch 7 R-BE:
            # incG3's `Stage−`/`Stage+` rows hold the letters "tag" inside "stage").
            assert not re.search(r"(^|[^a-z])tags?([^a-z]|$)", text) or k.action == "tag_lens", k


# =========================================================================== #
# TC-5914 — the Tags field and its prefill
# =========================================================================== #
async def test_TC_5914_tags_field_prefill_and_placeholder(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["Diseño", "ACME"]},
        {"id": "p2", "name": "Beta", "color": "sky", "status": "on_track",
         "tags": ["lanzamiento"]},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        assert _tags_input(app.screen).value == EXAMPLES["prefill"]["with_tags"]
        assert _tags_input(app.screen).placeholder == EXAMPLES["prefill"]["placeholder"]
        _assert_tags_directly_under_name(app.screen)
        await _close_modals(pilot, app)

        await _open_edit(pilot, app, 1)
        assert _tags_input(app.screen).value == EXAMPLES["prefill"]["single"]
        await _close_modals(pilot, app)

        await _open_new(pilot, app)
        assert _tags_input(app.screen).value == EXAMPLES["prefill"]["none"]
        assert _tags_input(app.screen).placeholder == EXAMPLES["prefill"]["placeholder"]
        models = importlib.import_module("taskboard.models")
        assert models.project_tags(None) == tuple(EXAMPLES["project_tags"]["none"])
        await _close_modals(pilot, app)


# =========================================================================== #
# TC-5915 — the in-use label and its none form
# =========================================================================== #
async def test_TC_5915_in_use_label_and_none(frozen):
    root = frozen / ".taskboard"
    reg_path, paths = fx.build_registry(root, fx.BOARDS_DATA)
    app = _app_registry(reg_path, paths["desarrollo"])
    async with app.run_test(size=(118, 30)) as pilot:
        await _start_on_board(pilot, app)
        await _open_new(pilot, app)
        assert _plain(_tags_label(app.screen)) == EXAMPLES["in_use"]["label"]
        await _close_modals(pilot, app)
    empty_home = frozen / ".taskboard-empty"
    empty_path = fx.write_board(empty_home / "board.json", [
        {"id": "p1", "name": "Plain", "color": "sky", "status": "on_track"},
    ])
    app2 = _app_single(empty_path)
    async with app2.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app2)
        assert _plain(_tags_label(app2.screen)) == EXAMPLES["in_use"]["label_none"]


# =========================================================================== #
# TC-5916 — counting rules, one read, nothing written beside other boards
# =========================================================================== #
async def test_TC_5916_archived_excluded_one_read_and_nothing_written(frozen, monkeypatch):
    root = frozen / ".taskboard"
    reg_path, paths = fx.build_registry(root, fx.BOARDS_DATA)
    app = _app_registry(reg_path, paths["desarrollo"])
    targets = {str(paths["comercial"].resolve()), str(paths["operacion"].resolve())}
    counts = {}
    active = {"on": False}
    orig_read_text, orig_read_bytes = Path.read_text, Path.read_bytes

    def _note(self):
        key = str(Path(self).resolve())
        if active["on"] and key in targets:
            counts[key] = counts.get(key, 0) + 1

    def read_text(self, *args, **kwargs):
        _note(self)
        return orig_read_text(self, *args, **kwargs)

    def read_bytes(self, *args, **kwargs):
        _note(self)
        return orig_read_bytes(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    folders = [p.parent for p in (paths["comercial"], paths["operacion"])]
    before = [_folder_snapshot(f) for f in folders]
    async with app.run_test(size=(118, 30)) as pilot:
        await _start_on_board(pilot, app)
        active["on"] = True
        await _open_new(pilot, app)
        active["on"] = False
        assert _plain(_tags_label(app.screen)) == EXAMPLES["in_use"]["label"]
        assert len(counts) == 2 and set(counts.values()) == {1}, counts
        assert [_folder_snapshot(f) for f in folders] == before


async def test_TC_5916_duplicates_once_and_unsaved_open_board_tag(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["acme", "Acme"]},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        assert _plain(_tags_label(app.screen)) == _expected_label({"acme": 1})
        await _close_modals(pilot, app)

        memory = Project.from_dict({"id": "mem", "name": "Unsaved", "tags": ["memtag"]})
        app.board.projects.append(memory)
        await pilot.pause()
        await _open_new(pilot, app)
        assert _plain(_tags_label(app.screen)) == _expected_label(
            {"acme": 1, "memtag": 1})


# =========================================================================== #
# TC-5917 — missing, unreadable, PermissionError and G:\ boards are skipped
# =========================================================================== #
async def test_TC_5917_missing_unreadable_permission_and_windows_path(frozen, monkeypatch):
    root = frozen / ".taskboard"
    open_path = fx.write_board(root / "boards" / "desarrollo" / "board.json",
                               fx.board_projects(fx.BOARDS_DATA[0][3]))
    missing = root / "boards" / "missing" / "board.json"
    missing.parent.mkdir(parents=True, exist_ok=True)
    bad = root / "boards" / "bad" / "board.json"
    bad.parent.mkdir(parents=True, exist_ok=True)
    bad.write_text("{oops", encoding="utf-8")
    noperm = root / "boards" / "noperm" / "board.json"
    noperm.parent.mkdir(parents=True, exist_ok=True)
    noperm.write_text("{}", encoding="utf-8")
    noperm_key = str(noperm.resolve())
    orig_read_text, orig_read_bytes = Path.read_text, Path.read_bytes

    def read_text(self, *args, **kwargs):
        if str(Path(self).resolve()) == noperm_key:
            raise PermissionError("denied")
        return orig_read_text(self, *args, **kwargs)

    def read_bytes(self, *args, **kwargs):
        if str(Path(self).resolve()) == noperm_key:
            raise PermissionError("denied")
        return orig_read_bytes(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    entries = [
        BoardEntry("desarrollo", "Desarrollo", "lime", str(open_path.resolve())),
        BoardEntry("missing", "Missing", "sky", str(missing)),
        BoardEntry("bad", "Bad", "sky", str(bad)),
        BoardEntry("noperm", "NoPerm", "sky", str(noperm)),
        BoardEntry("win", "Win", "sky", "G:\\work\\board.json"),
    ]
    registry = Registry(path=root / "boards.json", entries=entries,
                        last="desarrollo", main_path=str(open_path.resolve()))
    folders = [missing.parent, bad.parent, noperm.parent]
    before = [_folder_snapshot(f, read_file=lambda p: orig_read_bytes(p))
              for f in folders]
    app = TaskboardApp(board_path=str(open_path), registry=registry,
                       team_sync_interval=1e9)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _start_on_board(pilot, app)
        app.clear_notifications()
        await pilot.pause()
        await _open_new(pilot, app)
        assert _plain(_tags_label(app.screen)) == EXAMPLES["in_use"]["open_only"]["label"]
        assert _notes(app) == []
        assert [_folder_snapshot(f, read_file=lambda p: orig_read_bytes(p))
                for f in folders] == before


# =========================================================================== #
# TC-5918 — the 12-tag label wraps inside the 62-column box
# =========================================================================== #
async def test_TC_5918_twelve_tag_label_wraps_inside_the_box(frozen):
    from taskboard.modals import ProjectModal
    root = frozen / ".taskboard"
    reg_path, paths = fx.build_registry(root, fx.TWELVE_BOARDS_DATA)
    app = _app_registry(reg_path, paths["desarrollo"])
    twelve = EXAMPLES["in_use"]["twelve"]
    async with app.run_test(size=(118, 30)) as pilot:
        await _start_on_board(pilot, app)
        await _open_new(pilot, app)
        label = _tags_label(app.screen)
        assert _plain(label) == twelve["label"]
        assert label.region.width <= twelve["label_width_max"]
        assert label.region.height >= 2
        assert app.screen.query_one("#modal-box").region.width == EXAMPLES["project_box_width"]
        assert isinstance(label.content, Text)
        css = re.sub(r"\s+", " ",
                     getattr(ProjectModal, "DEFAULT_CSS", "") or "")
        assert (re.search(
            r"#f-tags-label\s*\{[^}]*\bwidth:\s*100%\s*;[^}]*\bheight:\s*auto\b", css)
            or re.search(
                r"#f-tags-label\s*\{[^}]*\bheight:\s*auto\b[^}]*\bwidth:\s*100%\s*;",
                css)), css


# =========================================================================== #
# TC-5919 / TC-5920 / TC-5921 — saving, replacing and cancelling
# =========================================================================== #
async def test_TC_5919_new_project_saves_normalised_tags(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "seed", "name": "Seed", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "App móvil")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _type(pilot, "Acme, lanzamiento")
        await pilot.press("alt+s")
        await _settle(pilot)
        rec = _record_named(path, "App móvil")
        for key, expected in EXAMPLES["stored_shape"]["with_tags"].items():
            assert rec.get(key) == expected
        created = next(p for p in app.board.projects if p.name == "App móvil")
        for key, expected in EXAMPLES["stored_shape"]["with_tags"].items():
            assert getattr(created, key) == expected

        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "Plain")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await pilot.press("alt+s")
        await _settle(pilot)
        plain = _record_named(path, "Plain")
        assert not any(k in plain for k in EXAMPLES["stored_shape"]["with_tags"])
        created_plain = next(p for p in app.board.projects if p.name == "Plain")
        assert not created_plain.tags


async def test_TC_5920_edit_replaces_tags_and_clearing_removes_the_key(frozen):
    home = frozen / ".taskboard"
    original = {"id": "p1", "name": "Alpha", "color": "sky", "status": "paused",
                "start_date": "2026-12-01", "due_date": "2026-12-15",
                "date_links": "together", "country": "MX", "tags": ["old"]}
    path = fx.write_board(home / "board.json", [original])
    expected_tags = (list(EXAMPLES["normalization"][0]["tags"])
                     + list(EXAMPLES["normalization"][5]["tags"]))
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        _tags_input(app.screen).value = "Acme, diseño, acme"
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        rec = _records(path)[0]
        assert rec.get("tags") == expected_tags
        for key in ("name", "color", "status", "start_date", "due_date",
                    "date_links", "country"):
            assert rec.get(key) == original[key], key
        await _close_modals(pilot, app)

        await _open_edit(pilot, app, 0)
        _tags_input(app.screen).value = ""
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        rec = _records(path)[0]
        assert "tags" not in rec
        for key in ("name", "color", "status", "start_date", "due_date",
                    "date_links", "country"):
            assert rec.get(key) == original[key], key
        await _close_modals(pilot, app)


async def test_TC_5921_cancel_changes_nothing(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["old"]},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        before = path.read_bytes()
        await _open_edit(pilot, app, 0)
        tags = _tags_input(app.screen)
        tags.value = ""
        tags.focus()
        await pilot.pause()
        await _type(pilot, "acme")
        await pilot.press("escape")
        await _settle(pilot)
        assert path.read_bytes() == before
        assert _records(path)[0].get("tags") == ["old"]
        await _close_modals(pilot, app)

        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "Temp")
        await _press(pilot, "tab")
        await _type(pilot, "acme")
        app.screen.query_one("#cancel", Button).press()
        await _settle(pilot)
        assert path.read_bytes() == before
        assert len(_records(path)) == 1


# =========================================================================== #
# TC-5922 / TC-5923 / TC-5924 — refusals and controls
# =========================================================================== #
@pytest.mark.parametrize("label, entry, notice", [
    ("slash", EXAMPLES["normalization"][13]["input"], EXAMPLES["messages"]["invalid_echo"]),
    ("25chars", EXAMPLES["normalization"][17]["input"],
     EXAMPLES["messages"]["invalid_too_long_echo"]),
    ("100kchars", "a" * EXAMPLES["normalization"][18]["length"],
     EXAMPLES["messages"]["invalid_no_echo"]),
], ids=["slash", "25chars", "100kchars"])
async def test_TC_5922_invalid_entry_is_refused_in_place(frozen, label, entry, notice):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["old"]},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        before = path.read_bytes()
        app.clear_notifications()
        tags = _tags_input(app.screen)
        tags.value = entry
        tags.focus()
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal", label
        assert notice in _notes(app), _notes(app)
        assert _tags_input(app.screen).has_focus
        assert path.read_bytes() == before


@pytest.mark.parametrize("label, entry", [
    ("nine", EXAMPLES["normalization"][20]["input"]),
    ("ten_thousand", TEN_THOUSAND_TAGS),
], ids=["nine", "ten_thousand"])
async def test_TC_5923_too_many_tags_is_refused_in_place(frozen, label, entry):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["old"]},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        before = path.read_bytes()
        app.clear_notifications()
        tags = _tags_input(app.screen)
        tags.value = entry
        tags.focus()
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal", label
        assert EXAMPLES["messages"]["too_many"] in _notes(app)
        assert _tags_input(app.screen).has_focus
        assert path.read_bytes() == before


async def test_TC_5923_one_distinct_tag_repeated_is_accepted(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "seed", "name": "Seed", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "Many")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        _tags_input(app.screen).value = (
            "acme, Acme, acme, ACME, acme, acme, acme, acme, acme")
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        rec = _record_named(path, "Many")
        assert rec.get("tags") == list(EXAMPLES["normalization"][8]["tags"])


async def test_TC_5924_control_characters_are_removed_before_reading(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "tags": ["old"]},
    ])
    controls = EXAMPLES["hostile"]["controls"]
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        _tags_input(app.screen).value = ", ".join(controls["value"][:2])
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        await _close_modals(pilot, app)
    assert _records(path)[0].get("tags") == list(controls["tags"][:2])


# =========================================================================== #
# TC-5925 / TC-5934 — the date/tag refusal order
# =========================================================================== #
async def test_TC_5925_refused_date_writes_neither_date_nor_tags(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "start_date": "2026-12-01"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        before = path.read_bytes()
        app.clear_notifications()
        app.screen.query_one("#f-start", Input).value = "banana"
        _tags_input(app.screen).value = "acme"
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal"
        assert dates.refusal_notice("start", "banana") in _notes(app)
        assert path.read_bytes() == before


async def test_TC_5934_refused_tag_with_valid_date_writes_nothing(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track",
         "start_date": "2026-12-01"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await _open_edit(pilot, app, 0)
        before = path.read_bytes()
        app.clear_notifications()
        app.screen.query_one("#f-start", Input).value = "2026-12-20"
        _tags_input(app.screen).value = EXAMPLES["normalization"][13]["input"]
        await pilot.pause()
        await pilot.press("alt+s")
        await _settle(pilot)
        assert type(app.screen).__name__ == "ProjectModal"
        assert EXAMPLES["messages"]["invalid_echo"] in _notes(app)
        assert _tags_input(app.screen).has_focus
        assert path.read_bytes() == before


# =========================================================================== #
# TC-5926 / TC-5927 / TC-5928 — keys and typed input
# =========================================================================== #
async def test_TC_5926_shipped_keys_p_P_e_alt_s_and_escape(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        assert app.screen.query_one("#modal-box") is not None
        await _press(pilot, "tab")
        await _type(pilot, "Saved")
        await pilot.press("alt+s")
        await _settle(pilot)
        assert any(p.name == "Saved" for p in app.board.projects)

        await _open_new(pilot, app)
        count = len(app.board.projects)
        await pilot.press("escape")
        await _settle(pilot)
        assert type(app.screen).__name__ != "ProjectModal"
        assert len(app.board.projects) == count

        await _open_edit(pilot, app, 0)
        assert app.screen.query_one("#f-name", Input).value == "Alpha"


async def test_TC_5927_typed_tags_save_with_alt_s(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "seed", "name": "Seed", "color": "sky", "status": "on_track"},
    ])
    typed_text = EXAMPLES["normalization"][21]["input"]
    expected = EXAMPLES["normalization"][21]["tags"]
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "Typed")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _type(pilot, typed_text)
        await pilot.press("alt+s")
        await _settle(pilot)
        assert _records(path)[-1].get("tags") == list(expected)


async def test_TC_5927_typed_tags_save_by_tab_to_save_and_enter(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "seed", "name": "Seed", "color": "sky", "status": "on_track"},
    ])
    typed_text = EXAMPLES["normalization"][21]["input"]
    expected = EXAMPLES["normalization"][21]["tags"]
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        await _press(pilot, "tab")
        await _type(pilot, "Typed")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _type(pilot, typed_text)
        for _ in range(30):
            await pilot.press("tab")
            await pilot.pause()
            if getattr(app.focused, "id", None) == "save":
                break
        assert getattr(app.focused, "id", None) == "save"
        await pilot.press("enter")
        await _settle(pilot)
        assert _records(path)[-1].get("tags") == list(expected)


async def test_TC_5928_p_and_P_e_open_the_project_form(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        await _close_modals(pilot, app)
        await _open_edit(pilot, app, 0)
        assert app.screen.query_one("#f-name", Input).value == "Alpha"


# =========================================================================== #
# TC-5930 / TC-5931 / TC-5936 — geometry, scope guard and key line
# =========================================================================== #
@pytest.mark.parametrize("size", [(118, 30), (80, 24)], ids=["118x30", "80x24"])
async def test_TC_5930_project_form_geometry_is_unchanged(frozen, size):
    home = frozen / ".taskboard"
    path = fx.write_board(home / f"geo-{size[0]}.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=size) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        assert app.screen.query_one("#modal-box").region.width == EXAMPLES["project_box_width"]
        _assert_tags_directly_under_name(app.screen)
        heights = [w.region.height
                   for w in app.screen.query_one(".modal-grid").children]
        assert heights == [2, 3, 2, 3, 2, 3, 2, 3, 2, 3]
        grid = app.screen.query_one(".modal-grid")
        assert len(grid.query("#f-tags")) == 0
        assert len(grid.query("#f-tags-label")) == 0
        assert _plain(app.screen.query_one(".modal-keys")) == EXAMPLES["project_key_line"]


async def test_TC_5931_saving_writes_only_the_open_board(frozen):
    root = frozen / ".taskboard"
    reg_path, paths = fx.build_registry(root, fx.BOARDS_DATA)
    app = _app_registry(reg_path, paths["desarrollo"])
    others = ("comercial", "operacion")
    folders = [paths[k].parent for k in others]
    before_folders = [_folder_snapshot(f) for f in folders]
    before_others = {k: paths[k].read_bytes() for k in others}
    before_open = paths["desarrollo"].read_bytes()
    async with app.run_test(size=(118, 30)) as pilot:
        await _start_on_board(pilot, app)
        await _open_new(pilot, app)
        assert [_folder_snapshot(f) for f in folders] == before_folders
        await _press(pilot, "tab")
        await _type(pilot, "Guard")
        await _press(pilot, "tab")
        assert getattr(app.focused, "id", None) == "f-tags"
        await _type(pilot, "acme")
        await pilot.press("alt+s")
        await _settle(pilot)
    assert paths["desarrollo"].read_bytes() != before_open
    assert _records(paths["desarrollo"])[-1].get("tags") == list(
        EXAMPLES["normalization"][0]["tags"])
    for key in others:
        assert paths[key].read_bytes() == before_others[key], key
    assert [_folder_snapshot(f) for f in folders] == before_folders


@pytest.mark.parametrize("size", [(118, 30), (80, 24)], ids=["118x30", "80x24"])
async def test_TC_5936_project_key_line_is_unchanged(frozen, size):
    home = frozen / ".taskboard"
    path = fx.write_board(home / f"keys-{size[0]}.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=size) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        assert _plain(app.screen.query_one(".modal-keys")) == EXAMPLES["project_key_line"]


# =========================================================================== #
# TC-5935 — tab order through Name, Tags and the remaining fields
# =========================================================================== #
async def test_TC_5935_tab_order_name_tags_color(frozen):
    home = frozen / ".taskboard"
    path = fx.write_board(home / "board.json", [
        {"id": "p1", "name": "Alpha", "color": "sky", "status": "on_track"},
    ])
    app = _app_single(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        await _open_new(pilot, app)
        seen = []
        for _ in range(3):
            await pilot.press("tab")
            await pilot.pause()
            seen.append(getattr(app.focused, "id", None))
        assert seen == ["f-name", "f-tags", "f-color"]


# =========================================================================== #
# TC-5914 also covers prefill single/with-tags; TC-5915 etc above.
# =========================================================================== #
