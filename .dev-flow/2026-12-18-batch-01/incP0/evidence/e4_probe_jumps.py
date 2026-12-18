
"""E4 implementer probe (incP0): the panel's keys, jumps, refusals and the <120 rule."""
import asyncio, importlib.util, json, sys, tempfile, os
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
__file__ = str(HERE / "e4_probe_screens.py"); exec(open(HERE / "e4_probe_screens.py").read().split("async def main():")[0])

async def run():
    # 196x62: rows 0 and 1, panel stays open
    app = new_app()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(app, pilot)
        await pilot.press("y"); await settle(pilot)
        await pilot.press("enter"); await settle(pilot)
        print("row0:", app.board_id, app.view_mode, app.focused_project_id, app.stage_sel, "open", app._tray_open, "cursor", app._tray_cursor)
        await pilot.press("down"); await pilot.press("enter"); await settle(pilot)
        print("row1:", app.board_id, app.view_mode, app.focused_project_id, app.stage_sel, "open", app._tray_open, "cursor", app._tray_cursor)
        # globex row (index 2)
        await pilot.press("down"); await pilot.press("enter"); await settle(pilot)
        print("row2 (globex):", app.board_id, app.stage_sel, "open", app._tray_open, [n.text for n in app.tray.notices[:2]])
        # bad row Calidad (3) then Legal (4)
        await pilot.press("down"); await pilot.press("enter"); await settle(pilot)
        n0 = len(app.tray.notices)
        print("calidad row: board", app.board_id, "notices", n0)
        await pilot.press("down"); await pilot.press("enter"); await settle(pilot)
        print("legal row: board", app.board_id, "notices", len(app.tray.notices), app._tray_cursor)
        # keys with the panel open at >=120
        await pilot.press("3"); await settle(pilot)
        print("after 3:", app.view_mode, app._tray_open)
        print("E strip:"); await pilot.press("E"); await settle(pilot)
        print("  strip", app._when_strip, app.query_one("#board").region.width, app._tray_open)
        await pilot.press("escape"); await settle(pilot)
        print("  after esc:", app._when_strip, app._tray_open)
        await pilot.press("escape"); await settle(pilot)
        print("  after esc2:", app._tray_open, app.query_one("#tray").display)
    # 80x24
    app = new_app()
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await start(app, pilot)
        await pilot.press("y"); await settle(pilot)
        print("80: tray", app.query_one("#tray").region, "viewport display", app.query_one("#viewport").display)
        L = rows(app); print([r.rstrip() for r in L[:5]])
        await pilot.press("E"); await settle(pilot)
        print("80 E:", app._tray_open, app._when_strip, app._when_strip.region if app._when_strip else None, app.screen.get_widget_at(1, 24 - 5)[0])
        await pilot.press("escape"); await settle(pilot)
        await pilot.press("y"); await settle(pilot)
        await pilot.press("enter"); await settle(pilot)
        print("80 enter:", app._tray_open, app.view_mode, app.stage_sel, app.query_one("#viewport").region)
        await pilot.press("y"); await settle(pilot)
        await pilot.press("down"); await pilot.press("down"); await pilot.press("down"); await pilot.press("down"); await pilot.press("down"); await pilot.press("down"); await pilot.press("down"); await pilot.press("enter"); await settle(pilot)
        print("80 legal (row 6?):", app._tray_cursor, app._tray_open, [n.text[:50] for n in app.tray.notices[:1]])
        # resize crossing 120
        await pilot.resize_terminal(196, 62); await settle(pilot)
        print("resized 196:", app.query_one("#tray").region, app.query_one("#viewport").region, app._tray_open)
        await pilot.resize_terminal(100, 30); await settle(pilot)
        print("resized 100:", app.query_one("#tray").region, app.query_one("#viewport").display)
        await pilot.click("#tray", offset=(5, 3)); await settle(pilot)
        print("click:", app._tray_cursor, app.board_id, app._tray_open)

asyncio.run(run())
