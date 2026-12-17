"""Real-app captures for dev-flow, batch 2026-12-11-batch-02 (the capture pad, round 2).

Proves "the UI changed" for incD1 (a note's link count), incD2 (`add to:` a task), incD3
(a waiting note and its `then →` line), incD4 (the four-count header, the `recent` block,
the pad's highlights) and incD5 (the typed-date echo in the task dialog's key line).
The REAL `TaskboardApp`, opened as `taskboard` opens it, driven by real keys through
`run_test`, over fixture F written in a temporary HOME (never the operator's home; the
clipboard is never read or written). Today is frozen at 2026-12-11 (a Friday) for the
echo. Saved with `export_screenshot` (SVG, `@font-face` stripped, `xml:space="preserve"`
so rsvg keeps the spaces) plus rsvg-convert (PNG).

    python .dev-flow/2026-12-11-batch-02/evidence/capture_batch4.py
"""
from __future__ import annotations

import asyncio
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta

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


from taskboard import app as app_module, modals, models, views  # noqa: E402
for _m in (app_module, models, views, modals):
    _m.date = _Today
import capture_fixture as fx  # noqa: E402

STORE = pathlib.Path(HOME) / ".taskboard"
PAD = "\n____\n".join([
    "Golden set: 12 questions still have no answer key",
    "Read the eval paper and the harness repo before the client review on Thursday\n"
    "paper https://arxiv.org/abs/2406.01234 · repo https://github.com/example/evals",
    "Answer key for the golden set\nwait Ana: she sends it after the steering call",
    "Buy a birthday present",
])


def setup_home() -> None:
    p = fx.build_f(STORE)
    now = datetime.now()

    def at(minutes: int) -> str:
        return (now - timedelta(minutes=minutes)).isoformat(timespec="seconds")

    records = [
        fx.entry("Steering notes", "a5", "Steering committee", p["A"], "pr", at=at(26 * 60)),
        fx.entry("Rubric draft", "a2", "Judge rubric", p["A"], "pe", at=at(95)),
        fx.entry("Report outline", "a3", "Eval report v1", p["A"], "pe", at=at(3)),
    ]
    fx.write_store(STORE, pad=PAD, dumped=records)


async def shoot(name: str, size: tuple[int, int], steps) -> None:
    setup_home()
    app = fx.open_f_app()
    async with app.run_test(size=size) as pilot:
        await fx.leave_home(pilot)
        await steps(app, pilot)
        for _ in range(3):
            await pilot.pause()
        svg = app.export_screenshot(title=f"batch-04 · {name}")
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg).replace("<svg ", '<svg xml:space="preserve" ', 1)
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".svg").write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 10)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))], check=True)
    print("captured", stem.with_suffix(".png"))


async def pad_first_note(app, pilot) -> None:
    await fx.open_capture(pilot, app)
    await fx.cursor_to(pilot, app, 0, 0)


async def pad_waiting_note(app, pilot) -> None:
    await fx.open_capture(pilot, app)
    await fx.cursor_to(pilot, app, 6, 0)


async def task_dialog_echo(app, pilot, typed: str = "fri") -> None:
    await fx.press(pilot, "4")                       # the kanban
    app.selected_task_id = "a1"
    app.refresh_view()
    await pilot.pause()
    await fx.press(pilot, "e")                       # edit the selected task
    for _ in range(4):
        await pilot.pause()
    app.screen.query_one("#f-start").focus()
    await pilot.pause()
    for ch in typed:
        await pilot.press("space" if ch == " " else ch)
    await pilot.pause()


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for size in ((196, 62), (194, 29)):
        await shoot("pad-add-to-task", size, pad_first_note)
        await shoot("pad-waiting", size, pad_waiting_note)
    for size in ((196, 62), (80, 24)):
        await shoot("task-dialog-echo", size, task_dialog_echo)

    async def refused(app, pilot):
        await task_dialog_echo(app, pilot, "next fri")
    await shoot("task-dialog-echo-refused", (80, 24), refused)


if __name__ == "__main__":
    asyncio.run(main())
