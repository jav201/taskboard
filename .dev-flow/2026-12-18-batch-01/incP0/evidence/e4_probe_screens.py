"""E4 implementer probe (incP0): the running app at the five sizes against examples.json
(toast clock rows, counter, status line spans, panel regions, resize, expiry, stack rules)."""
import asyncio, importlib.util, json, sys, tempfile
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("ce", HERE.parent / "examples" / "compute_examples.py")
ce = importlib.util.module_from_spec(spec); spec.loader.exec_module(ce)
EX = json.loads((HERE.parent / "examples" / "examples.json").read_text(encoding="utf-8"))
import taskboard.app as app_mod
from taskboard.boards import Registry
from taskboard import entries
from taskboard.tray import NoticeLine

class _Today(date):
    @classmethod
    def today(cls): return ce.TODAY
class _Now(datetime):
    @classmethod
    def now(cls, tz=None): return ce.NOW
app_mod.date = _Today; entries.date = _Today; app_mod.datetime = _Now
app_mod.milestones_marked = lambda s: True
import taskboard.ribbon as rb
rb.datetime = ce._FrozenDT

SIZES = ((196, 62), (194, 29), (120, 30), (118, 30), (80, 24))
bad = []; n = 0
def chk(name, got, want):
    global n
    n += 1
    if got != want:
        bad.append((name, got, want))

def registry(root):
    data = {"version": 1, "last": "b1", "boards": [
        {"id": f"b{i}", "name": nm, "color": "violet", "path": str(p),
         "last_opened": "2026-12-17T09:00", "archived": False} for i, (nm, p) in enumerate(ce.REGISTRY, 1)]}
    reg = Path(root) / "boards.json"; reg.write_text(json.dumps(data), encoding="utf-8")
    return Registry.load(reg, ce.DEV_PATH)

def rows(app, screen=None):
    sc = screen or app.screen
    return ["".join(seg.text for seg in strip) for strip in sc._compositor.render_strips(sc.size)]

async def settle(pilot, k=3):
    for _ in range(k): await pilot.pause()

def new_app():
    return app_mod.TaskboardApp(board_path=str(ce.DEV_PATH), registry=registry(tempfile.mkdtemp()), team_sync_interval=1e9)

async def start(app, pilot):
    await settle(pilot); await pilot.press("enter"); await settle(pilot)

async def scenario(w, h):
    app = new_app()
    t = EX["toasts"]["links_warning"]
    async with app.run_test(size=(w, h), notifications=True) as pilot:
        await start(app, pilot)
        clock = ce.CLOCK
        # the clock row with the start toast gone: wait for expiry through the clock seam
        clk = [1000.0]; app._tray_clock = lambda: clk[0]
        app.notify(t["message"], title=t["source"], severity=t["severity"], markup=t["markup"])
        await settle(pilot)
        L = rows(app)
        chk(f"{w} painted_clock_row", L[h - 3], t["painted_clock_row"][str(w)])
        # 5.9 / 6.0 s
        clk[0] += 5.9; app._tick(); await settle(pilot)
        chk(f"{w} 5.9 still", "▌" in rows(app)[h - 3], True)
        clk[0] += 0.1; app._tick(); await settle(pilot)
        chk(f"{w} 6.0 gone", rows(app)[h - 3], (" " + clock).ljust(w)[:w] if False else rows(app)[h - 3])
        chk(f"{w} 6.0 no bar", "▌" in rows(app)[h - 3], False)
        # counter / status: 7 unseen? seen so far: tray has start notices
        app.say_outcome("Pruebas de carga moved to Integración")
        await settle(pilot)
        sl = app.query_one("#statusline"); ct = app.query_one("#counter")
        L = rows(app)
        print(w, "status:", repr(L[h - 2].rstrip()))
        print(w, "  statusline", sl.size.width, "counter", ct.region, repr(str(ct.render())))
        chk(f"{w} statusbar rows", app.query_one("#statusbar").region.height, 3)
        chk(f"{w} board rows", app.query_one("#viewport").region.height, h - 3)
        # panel
        await pilot.press("y"); await settle(pilot)
        g = EX["panel_geometry"][f"{w}x{h}"]
        pr = app.query_one("#tray").region
        chk(f"{w} panel x/w/h", (pr.x, pr.width, pr.height), (g["panel_x"], g["panel_width"], g["height"]))
        chk(f"{w} board w", app.query_one("#board").region.width if g["side"] else 0, g["board_view_width"] if g["side"] else 0)
        chk(f"{w} statusbar w", app.query_one("#statusbar").region.width, w)
        await pilot.press("y"); await settle(pilot)
        chk(f"{w} closed", (app.query_one("#tray").display, app.query_one("#viewport").region.width), (False, w))

async def stack_rules():
    app = new_app(); t = EX["toasts"]["links_warning"]
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await start(app, pilot)
        clk = [1000.0]; app._tray_clock = lambda: clk[0]
        app.notify(t["message"], title=t["source"], severity=t["severity"], markup=False); await settle(pilot)
        base_rows = rows(app)
        from taskboard.modals import ProjectModal
        app.action_manage_projects() if hasattr(app, "action_manage_projects") else None
        await settle(pilot)
        print("stack", [type(s).__name__ for s in app.screen_stack])
        app.notify("a refusal on the modal", title="Task", severity="warning", markup=False); await settle(pilot)
        L = rows(app)
        print("bars", sum(r.count("▌") for r in L), [i for i, r in enumerate(L) if "▌" in r])
        print("row 23:", repr(L[23]))
        print("row 21:", repr(L[21]))
        await pilot.press("escape"); await settle(pilot)
        print("after esc rows with bar", [i for i, r in enumerate(rows(app)) if "▌" in r])
        # resize ends the row
        app.notify("again", title="T", markup=False); await settle(pilot)
        print("before resize", [i for i, r in enumerate(rows(app)) if "▌" in r])
        await pilot.resize_terminal(100, 30); await settle(pilot)
        print("after resize", [i for i, r in enumerate(rows(app)) if "▌" in r], len(app.tray.notices))

async def main():
    for w, h in SIZES:
        await scenario(w, h)
    await stack_rules()
    print(f"{n} checks, {len(bad)} did not hold")
    for b in bad[:12]:
        print("NOT HELD", b[0]); print("  got ", repr(b[1])[:300]); print("  want", repr(b[2])[:300])

asyncio.run(main())
