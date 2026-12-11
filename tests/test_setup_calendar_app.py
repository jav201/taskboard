"""The five black-box acceptance tests for incC1 (batch 2026-12-11-batch-01 ·
US-5401): AT-5401..AT-5405, driven through `TaskboardApp` with Textual's pilot,
pressing the real keys over a board file in `tmp_path`.

Every expected value is read from `incC1/examples/examples.json` — none is retyped
by hand and no position/length/width is hand-counted.  TODAY is frozen to Friday
2026-12-11 through the `models.date` seam (and `views`/`app` if they read today),
exactly as `tests/test_holidays_app.py` does.  The cursor is placed by setting
`app._setup_state` fields, as `tests/test_setup_help.py` does.

On the base tree every AT runs RED: base has no calendar section, so the header,
the rows, the preview, the toggles, the save and the refusals all differ from what
each AT asserts.
"""

from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

import pytest

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project

TODAY = date(2026, 12, 11)
JAN_28 = date(2027, 1, 28)
FEB_1 = date(2027, 2, 1)

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC1"
                  / "examples" / "examples.json")

_ABSENT = object()

ROW_MX, ROW_US, ROW_DE = 1, 2, 3
ROW_OWN = 6          # the `own days off` group heading (with no added date)


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


def _freeze(monkeypatch, today: date) -> None:
    class _Today(date):
        @classmethod
        def today(cls):
            return today
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


@pytest.fixture
def frozen(monkeypatch):
    _freeze(monkeypatch, TODAY)


def _board(tmp_path, *, calendar=_ABSENT) -> Board:
    b = Board([Project(name="P", color="amber", id="P")], [],
              tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not _ABSENT:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def _render(app) -> str:
    return str(app.query_one("#board").render())


def _countries(app) -> list:
    return (app._setup_state or {}).get("calendar", {}).get("countries", [])


def _notices(app, message: str):
    return [n for n in app._notifications if str(n.message) == message]


def _cursor(app, section: int, row: int) -> None:
    app._setup_state["cursor_section"] = section
    app._setup_state["cursor_row"] = row


async def _press(pilot, key: str) -> None:
    await pilot.press(key)
    await pilot.pause()


async def _open_setup(pilot) -> None:
    await pilot.press("0")
    await pilot.pause()


async def _type_date(pilot, app, row: int, text: str) -> None:
    from textual.widgets import Input
    _cursor(app, 3, row)
    await _press(pilot, "a")
    inp = app.screen.query_one("#f-text", Input)
    inp.value = text
    await _press(pilot, "enter")


def _preview(ex, key: str) -> str:
    return "next off: " + " · ".join(ex[key])


async def test_AT_5401_the_section_cycle_rows_and_preview(frozen, tmp_path):
    """AT-5401 (HLR-5401, HLR-5402; LLR-5406.2, LLR-5407.1): press `0`, `tab` three
    times — the four-section header, the calendar section and its rows, and the
    default preview.  RED on base: three sections, no calendar."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        for _ in range(3):
            await _press(pilot, "tab")
        assert app._setup_state["cursor_section"] == 3
        text = _render(app)
        assert "SETUP" in text and "· team · projects · roster · calendar" in text
        assert "working days" in text and "Mon–Fri" in text
        positions = []
        for name in ex["country_names"].values():
            idxs = [i for i, ln in enumerate(text.splitlines()) if name in ln]
            assert idxs, name
            positions.append(idxs[0])
        assert positions == sorted(positions)         # the five rows, in order
        assert "own days off" in text and "not a day off" in text
        assert _preview(ex, "next_off_default") in text


async def test_AT_5402_edit_and_save_writes_the_file(frozen, tmp_path):
    """AT-5402 (HLR-5403, HLR-5406; LLR-5404.1, LLR-5404.2, LLR-5406.1, LLR-5406.4,
    LLR-5406.5, LLR-5408.2): toggle MX off and DE on, add a date; `esc` leaves the
    file byte-identical; `ctrl+s` writes codes and returns to the previous view.
    RED on base: the toggles/add stage nothing, so the file never gains the
    calendar entry."""
    ex = _examples()
    b = _board(tmp_path)
    app = _app(b)
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        before = b.path.read_bytes()
        await _open_setup(pilot)
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")                 # MX off
        _cursor(app, 3, ROW_DE)
        await _press(pilot, "space")                 # DE on
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        await _press(pilot, "escape")
        assert app.view_mode != "setup"
        assert b.path.read_bytes() == before         # LLR-5406.5: esc writes nothing
        await _open_setup(pilot)
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")
        _cursor(app, 3, ROW_DE)
        await _press(pilot, "space")
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        await _press(pilot, "ctrl+s")
        assert app.view_mode == "swimlanes"
    raw = json.loads(b.path.read_text(encoding="utf-8"))
    expected = {
        "weekend": ex["save_example"]["weekend"],
        "countries": ["US", "DE"],
        "add": [JAN_28.isoformat()],
        "drop": [],
        # incC2 on: the save writes the staged counter unit always (R-E1-25, LLR-5412.3)
        "counters": "calendar",
    }
    assert raw["settings"]["calendar"] == expected
    assert "United States" not in json.dumps(raw["settings"]["calendar"])  # codes


async def test_AT_5403_the_refusals(frozen, tmp_path):
    """AT-5403 (LLR-5404.5, LLR-5405.2): a non-date word refuses in place; a date
    added twice notices `is already listed` and keeps one row.  RED on base: no
    date prompt, so no refusal."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40), notifications=True) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        await _type_date(pilot, app, ROW_OWN, "banana")
        assert _notices(app, ex["refusal_full"])
        assert (app._setup_state or {}).get("calendar", {}).get("add", []) == []
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert (app._setup_state or {}).get("calendar", {}).get("add", []) == [JAN_28]
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _notices(app, ex["already_listed_notice"])
        assert (app._setup_state or {}).get("calendar", {}).get("add", []) == [JAN_28]


async def test_AT_5404_the_preview_follows_a_toggle(frozen, tmp_path):
    """AT-5404 (LLR-5407.2): the preview reads the staged state, so toggling US off
    changes it before save.  RED on base: no preview."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        assert _preview(ex, "next_off_default") in _render(app)
        _cursor(app, 3, ROW_US)
        await _press(pilot, "space")                 # US off
        assert _preview(ex, "next_off_mx") in _render(app)


async def test_AT_5405_every_country_off_is_allowed(frozen, tmp_path):
    """AT-5405 (LLR-5408.1, LLR-5407.3): every country off is allowed — all five
    rows `off`, no warning, and the preview reads `next off: none`.  RED on base:
    the calendar is never staged."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40), notifications=True) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        before = len(app._notifications)
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")
        _cursor(app, 3, ROW_US)
        await _press(pilot, "space")
        assert _countries(app) == []                 # all off, not refused
        assert len(app._notifications) == before     # nothing else warns
        assert ex["next_off_none"] in _render(app)
