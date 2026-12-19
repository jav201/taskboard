"""E4 implementer probe (incP0): drives the real app over the examples' fixture boards and
prints what it paints, to compare with `examples/examples.json`. Run:
HOME=$(mktemp -d) .venv/bin/python -I e4_probe_app.py <scenario>
Writes nothing but a throwaway HOME and boards folder."""
import asyncio, importlib.util, json, os, sys, tempfile
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("ce", HERE.parent / "examples" / "compute_examples.py")
ce = importlib.util.module_from_spec(spec); spec.loader.exec_module(ce)
EX = json.loads((HERE.parent / "examples" / "examples.json").read_text(encoding="utf-8"))

import taskboard.app as app_mod
from taskboard.boards import Registry
from taskboard import ribbon, entries


class _Today(date):
    @classmethod
    def today(cls): return ce.TODAY
class _Now(datetime):
    @classmethod
    def now(cls, tz=None): return ce.NOW
app_mod.date = _Today
entries.date = _Today
app_mod.datetime = _Now
app_mod.milestones_marked = lambda s: True


def registry(root):
    data = {"version": 1, "last": "b1", "boards": [
        {"id": f"b{i}", "name": n, "color": "violet", "path": str(p),
         "last_opened": "2026-12-17T09:00", "archived": False}
        for i, (n, p) in enumerate(ce.REGISTRY, 1)]}
    reg = Path(root) / "boards.json"
    reg.write_text(json.dumps(data), encoding="utf-8")
    return Registry.load(reg, ce.DEV_PATH)


def rows(app):
    return ["".join(seg.text for seg in strip)
            for strip in app.screen._compositor.render_strips(app.screen.size)]


async def settle(pilot, n=3):
    for _ in range(n):
        await pilot.pause()


async def main(scn):
    root = tempfile.mkdtemp(prefix="p0probe-")
    reg = registry(root)
    app = app_mod.TaskboardApp(board_path=str(ce.DEV_PATH), registry=reg, team_sync_interval=1e9)
    size = (196, 62) if scn[-3:] != "s80" else (80, 24)
    async with app.run_test(size=size, notifications=True) as pilot:
        await settle(pilot)
        print("stack", [type(s).__name__ for s in app.screen_stack])
        await pilot.press("enter") ; await settle(pilot)
        print("stack", [type(s).__name__ for s in app.screen_stack])
        H = size[1]
        L = rows(app)
        print("clock row:", repr(L[H - 3]))
        print("status row:", repr(L[H - 2]))
        print("counter", app.query_one("#counter").region, repr(str(app.query_one("#counter").render())))
        print("start toast", [n for n in app.tray.notices], len(app._notifications))
        app.notify("Pasarela de pagos is due Mon Dec 21 and still blocked: Login con SSO waits on it", title="Links", severity="warning", markup=False)
        await settle(pilot)
        L = rows(app); print("toast row:", repr(L[H - 3]))
        print("status row:", repr(L[H - 2]))
        await pilot.press("y"); await settle(pilot)
        print("tray", app.query_one("#tray").region, app.query_one("#viewport").region)
        L = rows(app)
        for r in L[:20]: print(repr(r[size[0] - 56 if size[0] >= 120 else 0:]))
        print("status row:", repr(L[H - 2]))
        await pilot.press("down"); await settle(pilot)
        await pilot.press("enter"); await settle(pilot)
        print("board", app.board_id, app.view_mode, app.stage_sel, app.focused_project_id, app._tray_open)
        await pilot.press("y"); await settle(pilot)
        print("closed", app.query_one("#tray").display, app.query_one("#viewport").region)

asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "full"))
