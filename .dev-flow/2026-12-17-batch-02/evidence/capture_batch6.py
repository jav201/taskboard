"""Real-app captures for dev-flow, batch 2026-12-17-batch-02 (batch 6, variant A).

Proves "the UI changed" for incS1 (the when strip with its live echo pushed
through the cascade, a refused word in place, the week shift on `w` with its
outcome on the status line), incS2 (the add strip with `in <project> · <phase> ·
due …`) and incS3 (the one status line after an outcome and after `u`).  The
REAL `TaskboardApp`, opened as `taskboard` opens it, driven by real keys through
`run_test`, over a fixture board written in a temporary HOME (never the
operator's home; the clipboard is never read or written).  Today is frozen at
2026-12-11 (a Friday) for the date word and the labels.  Saved with
`export_screenshot` (SVG, `@font-face` stripped, `xml:space="preserve"`
so rsvg keeps the spaces) plus rsvg-convert (PNG).

    python .dev-flow/2026-12-17-batch-02/evidence/capture_batch6.py
"""
from __future__ import annotations

import asyncio
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone

HOME = tempfile.mkdtemp(prefix="tb-capture-")         # never the operator's home
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]

ROOT = pathlib.Path(__file__).resolve().parents[3]
if not (ROOT / "taskboard").is_dir():                  # run from a scratch copy
    ROOT = pathlib.Path(os.environ["TASKBOARD_ROOT"])
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
OUT = pathlib.Path(os.environ.get("CAPTURE_OUT",
                                  pathlib.Path(__file__).resolve().parent / "captures"))
TODAY = date(2026, 12, 11)


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


class _FixedDateTime(datetime):
    """Deterministic ribbon clock: local 2026-12-11 12:34:56 (UTC 18:34:56)."""

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls(2026, 12, 11, 12, 34, 56)
        return cls(2026, 12, 11, 18, 34, 56, tzinfo=timezone.utc)


from taskboard import (app as app_module, dates, models, modals,  # noqa: E402
                       ribbon, strip, views)
for _m in (app_module, models, views, modals, dates, strip, ribbon):
    if hasattr(_m, "date"):
        _m.date = _Today
if hasattr(ribbon, "datetime"):
    ribbon.datetime = _FixedDateTime
import capture_fixture as fx  # noqa: E402

STORE = pathlib.Path(HOME) / ".taskboard"
SETTINGS = {
    "calendar": {"weekend": [5, 6], "countries": []},
    "migrations": {"links": 1, "milestones": 1},
    "seen_view_renumber_2026_07": True,
}


def fixture_board(path: pathlib.Path) -> models.Board:
    """The examples' board: Design system pushes Build, QA and Launch; the
    project's last date (Launch) is its `ends` value."""
    projects = [
        models.Project("Client A portal", "sky", due_date="2026-12-18", id="p-portal"),
        models.Project("Clearable project", "lime", id="p-clear"),
    ]
    tasks = [
        models.Task("Design system", "p-portal", start_date="2026-12-08",
                    due_date="2026-12-10", id="t-design"),
        models.Task("Build portal pages", "p-portal", start_date="2026-12-14",
                    due_date="2026-12-18", depends_on=["t-design"], id="t-build"),
        models.Task("QA", "p-portal", start_date="2026-12-21",
                    due_date="2026-12-23", depends_on=["t-build"], id="t-qa"),
        models.Task("Launch", "p-portal", start_date="2026-12-24",
                    due_date="2026-12-24", milestone=True,
                    depends_on=["t-qa"], id="t-launch"),
        models.Task("Write notes", "p-portal", id="t-solo"),
    ]
    b = models.Board(projects, tasks, path, dict(SETTINGS),
                     ["Backlog", "Doing", "Done"])
    for t in b.tasks:
        t.phase = b.phases[0]
    b.save()
    return b


def setup_home() -> None:
    p = fx.build_f(STORE)
    fixture_board(p["A"])
    fx.write_store(STORE)


async def shoot(name: str, size: tuple[int, int], steps) -> None:
    setup_home()
    app = fx.open_f_app()
    async with app.run_test(size=size) as pilot:
        await fx.leave_home(pilot)
        await steps(app, pilot, size)
        for _ in range(3):
            await pilot.pause()
        svg = app.export_screenshot(title=f"batch-06 · {name}")
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg).replace("<svg ", '<svg xml:space="preserve" ', 1)
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".svg").write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 10)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))], check=True)
    print("captured", stem.with_suffix(".png"))


# --- pilot helpers ---------------------------------------------------------
async def select(pilot, app, tid: str) -> None:
    app.selected_task_id = tid
    app.refresh_view()
    await pilot.pause()


async def type_text(pilot, text: str) -> None:
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


def painted(app, widget) -> str:
    strips = app.screen._compositor.render_strips(app.screen.size)
    r = widget.region
    rows = [strips[y].crop(r.x, r.x + r.width).text
            for y in range(r.y, r.y + r.height)]
    return "\n".join(rows).rstrip()


def one_strip(app):
    strips = list(app.query(strip.WhenStrip))
    assert len(strips) == 1, (
        f"expected one WhenStrip, found {len(strips)} "
        f"(screen {type(app.screen).__name__})")
    s = strips[0]
    inp = s.query_one("#when-input")
    echo = s.query_one("#when-echo")
    return s, inp, echo


def status_text(app) -> str:
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r))


# --- scenes ----------------------------------------------------------------
ECHO_DUE_FRI = ("due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes "
                "Build portal pages, QA, Launch · ends Dec 24 → Dec 31 · ↵ sets it")
REFUSED_BLOB = ('Not a date: due "blob" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD')


async def when_strip_live_echo(app, pilot, size):
    await select(pilot, app, "t-design")
    await pilot.press("d")
    await pilot.pause()
    s, inp, echo = one_strip(app)
    await type_text(pilot, "fri")
    assert inp.value == "fri"
    assert s.echo is not None and s.echo.ok is True
    assert s.echo.text == ECHO_DUE_FRI, s.echo.text
    p = painted(app, echo)
    if size[0] >= 194:
        assert p == ECHO_DUE_FRI, p
    else:
        assert p.startswith("due of Design system: Dec 10 → Dec 18 (+6 wd)")
        assert p.endswith("…"), p
    assert "pushes Build portal pages, QA, Launch" in ECHO_DUE_FRI
    assert "ends Dec 24 → Dec 31" in ECHO_DUE_FRI


async def when_strip_refused(app, pilot, size):
    await select(pilot, app, "t-design")
    await pilot.press("d")
    await pilot.pause()
    s, inp, echo = one_strip(app)
    await type_text(pilot, "blob")
    assert inp.value == "blob"
    assert s.echo is not None and s.echo.ok is False
    assert s.echo.text == REFUSED_BLOB, s.echo.text
    p = painted(app, echo)
    assert p.startswith('Not a date: due "blob"'), p
    if size[0] >= 194:
        assert p == REFUSED_BLOB, p
    assert list(app._notifications) == [], "the refusal was posted as a notice"


async def week_shift_status(app, pilot, size):
    await select(pilot, app, "t-design")
    await pilot.press("w")
    await pilot.pause()
    t = app.board.task_by_id("t-design")
    assert (t.start_date, t.due_date) == ("2026-12-15", "2026-12-17")
    line = status_text(app)
    assert line.endswith(" · u undo"), line
    assert "due Dec 17 (+5 wd)" in line, line
    assert "ends Dec 24 → Dec 30" in line, line
    assert not any(str(n.message) == line for n in app._notifications), \
        "the week-shift outcome was posted as a toast"


async def add_strip_echo(app, pilot, size):
    await select(pilot, app, "t-design")
    await pilot.press("a")
    await pilot.pause()
    s, inp, echo = one_strip(app)
    await type_text(pilot, "Call the printer fri")
    assert inp.value == "Call the printer fri"
    expected = "new task Call the printer · in Client A portal · Backlog · due Dec 18"
    assert s.echo is not None and s.echo.ok is True
    assert s.echo.text == expected, s.echo.text
    assert painted(app, echo) == expected
    hint = s.query_one("#when-hint")
    assert "↵ add" in painted(app, hint)


async def _due_today(app, pilot):
    await select(pilot, app, "t-solo")
    await pilot.press("d")
    await pilot.pause()
    s, inp, echo = one_strip(app)
    await type_text(pilot, "today")
    assert inp.value == "today"
    await pilot.press("enter")
    await pilot.pause()
    assert list(app.query(strip.WhenStrip)) == []
    assert app.board.task_by_id("t-solo").due_date == "2026-12-11"


async def status_outcome(app, pilot, size):
    await _due_today(app, pilot)
    line = status_text(app)
    assert line == "▌Write notes due Dec 11 · u undo", line
    assert painted(app, app.query_one("#statusline")).strip() == line


async def status_after_undo(app, pilot, size):
    await _due_today(app, pilot)
    assert status_text(app) == "▌Write notes due Dec 11 · u undo"
    await pilot.press("u")
    await pilot.pause()
    line = status_text(app)
    assert line == "Undone — Write notes is back as it was.", line
    assert " · u undo" not in line
    assert app.board.task_by_id("t-solo").due_date is None
    assert painted(app, app.query_one("#statusline")).strip() == line


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for size in ((196, 62), (194, 29), (80, 24)):
        await shoot("when-strip-live-echo", size, when_strip_live_echo)
        await shoot("when-strip-refused", size, when_strip_refused)
        await shoot("add-strip-echo", size, add_strip_echo)
    for size in ((196, 62), (194, 29)):
        await shoot("week-shift-status", size, week_shift_status)
        await shoot("status-outcome", size, status_outcome)
        await shoot("status-after-undo", size, status_after_undo)


if __name__ == "__main__":
    asyncio.run(main())
