"""Real-app captures for dev-flow E5 (batch 2026-12-10-batch-01 (copied from batch 2026-12-08-batch-01)).

Proves "the UI changed": every scene of incA2's plan-finish feature, captured
from the REAL app (taskboard.app.TaskboardApp) over the ux_revamp design-round
fixture (prototypes/ux_revamp/fixture.py, TODAY 2026-12-08), driven by real
keys through run_test and saved with export_screenshot (SVG, @font-face
stripped) plus rsvg-convert (PNG).

Usage
    # the "after" run: every scene at every size, plus index.json
    python capture_batch1.py

    # the "before" run: gantt/kanban/chains at 196x62 over the base tree
    python capture_batch1.py --tree <base-tree> --label before \
        --scenes gantt,kanban,chains --sizes 196x62 --no-index

Run with HOME pointed at the scratch home (never the real one).
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent            # .../evidence
REPO = HERE.parents[2]                            # the worktree root (taskboard package)
SCRATCH_HOME = Path(os.environ.get("HOME") or
                    "/tmp/claude-1000/s/237172654234/scratchpad/caphome")

# The fixture board lands here; the app's registry, people/marks/inbox sidecars
# sit beside it (Registry.single), so everything stays inside the scratch home.
BOARD_PATH = SCRATCH_HOME / "boards" / "fixture" / "board.json"

# --- the 5 scenes (key order = the task's order) --------------------------- #
SCENES = ("gantt", "kanban", "chains", "toast", "legend")
SIZES = ((196, 62), (118, 30), (194, 29))

CAPTIONS = {
    "gantt": "Gantt: la fila de cada proyecto dice «ends <fecha> · <holgura>» "
             "con el tope ┤ en el fin planificado; tarea de «Client A portal» seleccionada",
    "kanban": "Kanban agrupado por proyecto: la banda del proyecto lleva "
              "«ends <fecha> · <holgura>»",
    "chains": "Mapa de cadena: la banda del proyecto lleva "
              "«ends <fecha> · <holgura>»",
    "toast": "Toast de movimiento de fecha: «ends A → B» (fin planificado "
             "antes y después del cambio)",
    "legend": "Ayuda del gantt (?): la leyenda explica el tope ┤ como fin planificado",
}


def setup_paths(tree: Path) -> None:
    """Point sys.path at `tree` so `taskboard` imports from it, and pin the
    scratch home so no path resolves to the real one."""
    SCRATCH_HOME.mkdir(parents=True, exist_ok=True)
    os.environ["HOME"] = str(SCRATCH_HOME)
    Path.home = classmethod(lambda cls: SCRATCH_HOME)   # noqa: the conftest way
    sys.path.insert(0, str(tree))


def load_modules(tree: Path):
    """Import the target tree's taskboard, then the fixture (which binds to the
    already-imported taskboard.models, whatever tree it came from)."""
    import taskboard.app as app_mod
    import taskboard.boards as boards_mod  # noqa: F401  (imported for completeness)
    import taskboard.modals as modals
    import taskboard.models as models
    import taskboard.views as views

    spec = importlib.util.spec_from_file_location(
        "ux_revamp_fixture", str(REPO / "prototypes" / "ux_revamp" / "fixture.py"))
    fixture = importlib.util.module_from_spec(spec)
    sys.modules["ux_revamp_fixture"] = fixture
    spec.loader.exec_module(fixture)

    # the fixture's own sys.path.insert puts the worktree first; re-assert the
    # target tree so nothing re-imports taskboard from the wrong tree later.
    sys.path.insert(0, str(tree))
    return app_mod, boards_mod, modals, models, views, fixture


def freeze(app_mod, models, views, modals, today: date) -> None:
    """Freeze 'today' the way tests do, and answer the milestone offer once."""
    class _Today(date):
        @classmethod
        def today(cls):
            return today

    for mod in (models, views, app_mod, modals):
        mod.date = _Today
    app_mod.milestones_marked = lambda settings: True


def build_fixture_board(models, app_mod, fixture):
    """The fixture board, saved once via the model's own serialiser to a copy
    whose path points at $HOME/boards/fixture/board.json (the prototype board's
    own path is /dev/null, so a bare save would fail)."""
    b = fixture.build_board()
    links = getattr(models, "LINKS_MIGRATION", 1)
    milestones = getattr(models, "MILESTONES_MIGRATION", 1)
    renumber = getattr(app_mod, "RENUMBER_NOTICE_KEY", "seen_view_renumber_2026_07")
    settings = dict(b.settings)
    settings.setdefault("migrations", {"links": links, "milestones": milestones})
    settings[renumber] = True
    copy = models.Board(list(b.projects), list(b.tasks), BOARD_PATH,
                        settings, list(b.phases))
    copy.save()
    return copy


async def _settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


def _select(app, task_id: str) -> None:
    app.selected_task_id = task_id
    app.refresh_view()


async def _drive(app, pilot, scene: str) -> None:
    """Real key presses: the view keys and the one `+` bump for the toast."""
    if scene == "gantt":
        await pilot.press("3")
        await pilot.pause()
        _select(app, "t-design")          # a task of "Client A portal"
        await pilot.pause()
    elif scene == "kanban":
        await pilot.press("4")
        await pilot.pause()
    elif scene == "chains":
        await pilot.press("6")
        await pilot.pause()
    elif scene == "toast":
        await pilot.press("3")
        await pilot.pause()
        # the project's latest open due (offset +31, = t-launch and t-a11y);
        # a non-milestone so `+` moves the due cleanly one day.
        _select(app, "t-a11y")
        await pilot.pause()
        await pilot.press("+")
        await pilot.pause()
    elif scene == "legend":
        await pilot.press("3")
        await pilot.pause()
        await pilot.press("question_mark")
        await pilot.pause()
        await pilot.pause()


def save_svg(app, name: str, out: Path) -> Path:
    svg = app.export_screenshot(title=f"taskboard · {name}")
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg)
    path = out / f"{name}.svg"
    path.write_text(svg, encoding="utf-8")
    return path


def to_png(svg: Path, width_cells: int) -> Path:
    png = svg.with_suffix(".png")
    w = min(2400, width_cells * 10)
    subprocess.run(["rsvg-convert", "-w", str(w), "-o", str(png), str(svg)],
                   check=True, capture_output=True)
    return png


async def capture_one(app_mod, models, fixture, scene: str, size, label: str,
                      out: Path):
    """One scene at one size in a fresh app on a freshly-saved board."""
    build_fixture_board(models, app_mod, fixture)   # pristine board each time
    W, H = size
    name = f"{label}{scene}-{W}x{H}"
    app = app_mod.TaskboardApp(board_path=str(BOARD_PATH), team_sync_interval=1e9)
    async with app.run_test(size=(W, H), notifications=True) as pilot:
        await _settle(pilot)
        await _drive(app, pilot, scene)
        svg = save_svg(app, name, out)
    png = to_png(svg, W)
    print(f"{name}  {W}x{H}  svg={svg.name}  png={png.name}")
    return {"id": name, "size": f"{W}x{H}", "caption": CAPTIONS[scene],
            "svg": svg.name, "png": png.name}


async def main_async(args) -> list[dict]:
    tree = Path(args.tree).resolve()
    setup_paths(tree)
    app_mod, _boards, modals, models, views, fixture = load_modules(tree)
    freeze(app_mod, models, views, modals, fixture.TODAY)

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    sizes = [tuple(int(x) for x in s.lower().split("x"))
             for s in args.sizes.split(",")]
    scenes = [s for s in args.scenes.split(",") if s]
    label = f"{args.label}-" if args.label else ""

    rows = []
    for size in sizes:
        for scene in scenes:
            rows.append(await capture_one(app_mod, models, fixture, scene, size,
                                          label, out))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(REPO),
                    help="repo root to import taskboard from")
    ap.add_argument("--label", default="", help="filename prefix ('' or 'before')")
    ap.add_argument("--scenes", default=",".join(SCENES))
    ap.add_argument("--sizes", default=",".join(f"{w}x{h}" for w, h in SIZES))
    ap.add_argument("--out", default=str(HERE / "captures"))
    ap.add_argument("--no-index", action="store_true")
    args = ap.parse_args()

    rows = asyncio.run(main_async(args))
    if not args.no_index:
        index = Path(args.out) / "index.json"
        index.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
        print(f"index={index}")


if __name__ == "__main__":
    main()
