"""Real-app captures for dev-flow E5, batch 2026-12-11-batch-01 (the calendar, finished).

Proves "the UI changed" for incC1 (the Setup calendar section), incC2 (the counters in
working days) and incC3 (the task dialog's Team select, the gantt's country slot and its
row shading). The REAL `TaskboardApp`, driven by real keys through `run_test`, over a board
built here in a temporary HOME, with today frozen at 2026-12-11 (a Friday). Saved with
`export_screenshot` (SVG, `@font-face` stripped, `xml:space="preserve"` so rsvg keeps the
spaces) plus rsvg-convert (PNG) and the frame's text.

    python .dev-flow/2026-12-11-batch-01/evidence/capture_batch3.py
"""
from __future__ import annotations

import asyncio
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import date

HOME = tempfile.mkdtemp(prefix="tb-capture-")         # never the operator's home
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
OUT = pathlib.Path(__file__).resolve().parent / "captures"
TODAY = date(2026, 12, 11)


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


from taskboard import app as app_module, modals, models, views  # noqa: E402
for _m in (app_module, models, views, modals):
    _m.date = _Today
from taskboard.app import TaskboardApp  # noqa: E402
from taskboard.models import Board, Project, Task  # noqa: E402

RENUMBER = "seen_view_renumber_2026_07"


def board(counters: str = "calendar") -> Board:
    path = pathlib.Path(HOME) / f"board-{counters}.json"
    projects = [Project(name="Client A portal", color="sky", id="pa"),
                Project(name="Data platform", color="violet", id="pd", extra={"country": "IN"})]
    tasks = [
        Task("Design system", "pa", "Doing", start_date="2026-12-07", due_date="2026-12-18",
             phase_changed="2026-12-04", id="t1"),
        Task("Build API", "pa", "Next", start_date="2026-12-21", due_date="2027-01-29",
             depends_on=["t1"], extra={"country": "IN"}, phase_changed="2026-12-09", id="t2"),
        Task("QA pass", "pa", "Backlog", start_date="2027-01-04", due_date="2027-01-15",
             extra={"country": "DE"}, id="t3"),
        Task("Launch", "pa", "Backlog", due_date="2027-01-29", milestone=True, id="t4"),
        Task("Ingest jobs", "pd", "Doing", start_date="2026-12-01", due_date="2026-12-04",
             phase_changed="2026-11-27", id="t5"),
        Task("Schema review", "pd", "Next", start_date="2026-12-10", due_date="2026-12-14", id="t6"),
    ]
    b = Board(projects, tasks, path)
    b.settings[RENUMBER] = True
    b.settings["migrations"] = {"links": 1}
    b.settings["calendar"] = {"weekend": [5, 6], "countries": ["MX", "US"],
                              "add": ["2027-01-28"], "drop": ["2027-02-01"],
                              "counters": counters}
    b.save()
    return b


async def shoot(name: str, size: tuple[int, int], counters: str, keys: list[str],
                setup=None) -> None:
    b = board(counters)
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    async with app.run_test(size=size) as pilot:
        await pilot.pause()
        for k in keys:
            if k.startswith("@"):                 # a callable step: "@name"
                await setup(app, pilot)
                continue
            await pilot.press(k)
            await pilot.pause()
        for _ in range(3):
            await pilot.pause()
        svg = app.export_screenshot(title=f"batch-03 · {name}")
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg).replace("<svg ", '<svg xml:space="preserve" ', 1)
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".svg").write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 10)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))], check=True)
    print("captured", stem.with_suffix(".png"))


async def open_editor_on_t2(app, pilot) -> None:
    app.selected_task_id = "t2"
    app.refresh_view()
    await pilot.pause()
    await pilot.press("e")                    # `e` edits (the key row's `e`)
    for _ in range(4):
        await pilot.pause()


async def main() -> None:
    OUT.mkdir(exist_ok=True)
    for size in (() if "--dialog-only" in sys.argv else ((196, 62), (118, 30))):
        # incC1 + incC2: Setup's calendar section, cursor on it, the counters row
        await shoot("setup-calendar", size, "workdays_holidays", ["0", "tab", "tab", "tab"])
        # incC2: the kanban in working days, holidays off
        await shoot("kanban-wd", size, "workdays_holidays", ["4"])
        # incC2: the same kanban in calendar days (unchanged)
        await shoot("kanban-calendar", size, "calendar", ["4"])
        # incC3: the gantt with the country slot and per-row shading
        await shoot("gantt-countries", size, "calendar", ["3"])
    # incC3: the task dialog's Team select in the title row (80x24 is the tight size)
    if "--dialog-only" in sys.argv:
        pass
    for size in ((196, 62), (80, 24)):
        await shoot("task-dialog-team", size, "calendar", ["4", "@"], setup=open_editor_on_t2)


if __name__ == "__main__":
    asyncio.run(main())
