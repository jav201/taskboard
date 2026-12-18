"""E4 implementer probe (incP0): resize across 120, click, modals' `y`, toast on modals and the
`e` form, hostile notices, 1,001 notices, no file written."""
import asyncio, importlib.util, json, sys, tempfile, os, hashlib
from datetime import date, datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
__file__ = str(HERE / "e4_probe_screens.py"); exec(open(__file__).read().split("async def main():")[0])

def snap(root):
    return {str(p): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) for p in Path(root).rglob("*") if p.is_file()}

async def run():
    app = new_app()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(app, pilot)
        await pilot.press("y"); await settle(pilot)
        await pilot.resize_terminal(100, 30); await settle(pilot)
        print("100:", app.query_one("#tray").region, app.query_one("#viewport").display, app.query_one("#tray").content_size.width)
        await pilot.resize_terminal(196, 62); await settle(pilot)
        print("196:", app.query_one("#tray").region, app.query_one("#viewport").region.width, app.query_one("#board").region.width)
        # click row 1's second line (panel line 5 -> y=5)
        await pilot.click("#tray", offset=(5, 5)); await settle(pilot)
        print("click:", app._tray_cursor, app.board_id, app._tray_open, app.stage_sel)
        # a notice while open stays seen; cursor stays on same row
        before = app._tray_cursor
        app.notify("new while open", title="X", markup=False); await settle(pilot)
        print("cursor kept:", before, "->", app._tray_cursor, "unseen", app.tray.unseen())
        await pilot.press("y"); await settle(pilot)
        print("unseen after close:", app.tray.unseen())
        # board-key legend with panel open
        await pilot.press("y"); await settle(pilot)
        await pilot.press("question_mark"); await settle(pilot)
        print("help:", [type(s).__name__ for s in app.screen_stack])
        await pilot.press("escape"); await settle(pilot)
        await pilot.press("y"); await settle(pilot)
        # modals: y
        await pilot.press("a"); await settle(pilot)
        print("modal:", [type(s).__name__ for s in app.screen_stack], "y open?", app._tray_open)
        await pilot.press("y"); await settle(pilot)
        print("  after y in form:", [type(s).__name__ for s in app.screen_stack], app._tray_open)
        app.notify("refusal in form", title="Task", severity="warning", markup=False); await settle(pilot)
        L = rows(app); print("  bars at rows", [i for i, r in enumerate(L) if "▌" in r], repr(L[61][-50:]))
        await pilot.press("escape"); await settle(pilot); await pilot.press("escape"); await settle(pilot)
        # hostile + 1001 notices
        for i in range(1001): app.tray.record(app.tray.notices[0].__class__(datetime.now(), "information", "", f"n{i}", "x", None, False, True))
        print("kept", len(app.tray.notices), app.tray.notices[0].text, app.tray.notices[-1].text)
        for msg, mk in (("[b]ok[/b] done", True), ("[b]bold[/b]", False), ("日本語\x1b[31m\r\nx", False), ("", False)):
            app.notify(msg, title="# [b]t\n", markup=mk); await settle(pilot)
        print("hostile ok", app.tray.notices[0].text, repr(app.tray.notices[0].source))

async def run2():
    root = tempfile.mkdtemp()
    app = new_app()
    before = None
    async with app.run_test(size=(120, 30), notifications=True) as pilot:
        await start(app, pilot)
        before = snap(ce.BOARDS_DIR)
        for k in ("y", "down", "y"): await pilot.press(k); await settle(pilot)
        for i in range(50): app.notify(f"n{i}", markup=False)
        await settle(pilot)
        after = snap(ce.BOARDS_DIR)
        print("files changed:", [k for k in after if before.get(k) != after[k]], "legal created:", ce.LEG_PATH.exists())
        # toolkit list unchanged: 
        print("toolkit list", len(app._notifications), "toast widgets visible", [t.visible for t in app.screen.query("Toast")][:3])
        L = rows(app)
        print("toolkit message painted outside toast row:", sum("n49" in r for r in L))

asyncio.run(run()); asyncio.run(run2())
