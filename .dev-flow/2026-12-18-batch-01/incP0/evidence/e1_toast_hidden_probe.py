"""E1 probe (incP0): Textual 8.2.8 — an app stylesheet rule `Toast { visibility: hidden; }`
keeps every notification in `App._notifications` (what 361 test reads use) and keeps the
`Toast` widget mounted (its `render()` still answers, what the painted-toast tests read),
while no toast cell is painted (read off the compositor's strips). Runs with
notifications on (the real app) and off (the pilot's default)."""
import asyncio

from textual.app import App
from textual.containers import Vertical
from textual.widgets import Static


class A(App):
    CSS = """
    Toast { visibility: hidden; }
    #body { height: 1fr; }
    #statusbar { dock: bottom; height: 3; }
    #ribbon, #status, #keys { height: 1; }
    """

    def compose(self):
        yield Static("body " * 30, id="body")
        with Vertical(id="statusbar"):
            yield Static(" 12:34:56 · Fri 18 Dec 2026", id="ribbon")
            yield Static("status", id="status")
            yield Static("keys", id="keys")


def lines(app):
    return ["".join(seg.text for seg in strip)
            for strip in app.screen._compositor.render_strips(app.screen.size)]


async def main(notifications: bool) -> None:
    app = A()
    async with app.run_test(size=(80, 24), notifications=notifications) as pilot:
        app.notify("hello [b]world", title="T", severity="warning", timeout=6)
        await pilot.pause()
        await pilot.pause()
        toasts = list(app.screen.query("Toast"))
        print(f"notifications={notifications}: store={[str(n.message) for n in app._notifications]}"
              f" mounted={len(toasts)} render={[str(t.render()) for t in toasts]}"
              f" visible={[t.visible for t in toasts]}"
              f" painted={any('hello' in ln for ln in lines(app))}")


asyncio.run(main(True))
asyncio.run(main(False))


async def click_through() -> None:
    """A click where the hidden toast sits reaches the widget below, and the toast is not
    dismissed (a visible toast is dismissed by a click)."""
    hits = []

    class B(A):
        def on_click(self, event) -> None:
            hits.append(event.widget.id if event.widget else None)

    app = B()
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        app.notify("hello", title="T", timeout=30)
        await pilot.pause()
        await pilot.pause()
        toast = app.screen.query("Toast").first()
        x, y = toast.region.x + 2, toast.region.y + 1
        under = app.screen.get_widget_at(x, y)[0]
        await pilot.click(offset=(x, y))
        await pilot.pause()
        print(f"toast region={toast.region} rack region={toast.parent.parent.region}")
        print(f"click at {(x, y)} on the hidden toast's cells: widget there={under.id!r}"
              f" click reached={hits} toast still listed={len(app._notifications)}")


asyncio.run(click_through())
