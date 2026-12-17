"""E4 implementer: decisions D4/D5 smoke (setup view, lens refusal). Not a test file."""
import asyncio
import run_pilot as rp            # reuses the fixture, the frozen date and the helpers
from run_pilot import new_board, boot, strips, check, RESULTS


async def main():
    board = new_board()
    app, pilot, ctx = await boot(board)
    await pilot.press("0")
    await pilot.pause()
    await pilot.press("E")
    await pilot.pause()
    check("D5 E in the setup view opens the entry strip", (app.view_mode, [w.kind for w in strips(app)]),
          ("setup", ["entry"]))
    await pilot.press("escape")
    await pilot.pause()
    await pilot.press("3")
    await pilot.pause()
    app.lens_tag, app._lens_home_board = "*", app.board
    app.clear_notifications()
    app.action_entry_strip()
    await pilot.pause()
    check("D4 E in a lens is refused like a (no strip, one warning)",
          (len(strips(app)), [str(n.message) for n in app._notifications]),
          (0, ["Entry works on one board — esc leaves the lens first."]))
    app.lens_tag, app._lens_home_board = None, None
    await ctx.__aexit__(None, None, None)
    print(f"\n{sum(ok for _, ok in RESULTS)}/{len(RESULTS)} held (extra)")

RESULTS.clear()
asyncio.run(main())
