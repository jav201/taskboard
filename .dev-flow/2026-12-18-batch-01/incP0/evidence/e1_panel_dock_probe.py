"""E1 probe (incP0): Textual 8.2.8 — where the tray panel can sit.

(a) docked right on the screen beside a bottom-docked statusbar: docks in one layer are
    arranged against the same region, so the panel takes the FULL height and lies over
    the right end of the clock row, the status line (the counter) and the key bar;
(b) the board area and the panel in one horizontal row above the statusbar (the round's
    prototype): the board area narrows by the panel's width, the statusbar keeps the
    full width — but the app mounts its one-line strips `after="#viewport"`, which
    would then land INSIDE the row, beside the board area;
(c) docked right as (a) with its height set to the screen height less the statusbar's
    3 rows (on mount and on every resize): no overlap, the board area and the strips
    below it narrow, the statusbar keeps the full width.
No taskboard import."""
import asyncio

from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Static

CSS = """
#viewport { height: 1fr; }
#statusbar { dock: bottom; height: 3; }
#ribbon, #status, #keys { height: 1; }
#tray { width: 56; height: 1fr; border-left: solid #334154; padding: 0 1; display: none; }
#tray.-open { display: block; }
#tray.-full { width: 1fr; }
#mainrow { height: 1fr; }
#mainrow > #viewport { width: 1fr; }
"""


class Docked(App):
    CSS = CSS + "#tray { dock: right; }"

    def compose(self):
        yield Static("board", id="viewport")
        with Vertical(id="statusbar"):
            yield Static("clock", id="ribbon")
            yield Static("status", id="status")
            yield Static("keys", id="keys")
        yield Static("NOTICES", id="tray")


class DockedSized(Docked):
    def on_resize(self, event) -> None:
        self.query_one("#tray").styles.height = self.size.height - 3

    def on_mount(self) -> None:
        self.query_one("#tray").styles.height = self.size.height - 3


class Row(App):
    CSS = CSS

    def compose(self):
        with Horizontal(id="mainrow"):
            yield Static("board", id="viewport")
            yield Static("NOTICES", id="tray")
        with Vertical(id="statusbar"):
            yield Static("clock", id="ribbon")
            yield Static("status", id="status")
            yield Static("keys", id="keys")


async def main(cls, w: int, h: int) -> None:
    app = cls()
    async with app.run_test(size=(w, h)) as pilot:
        r = lambda q: app.query_one(q).region
        closed = r("#viewport")
        tray = app.query_one("#tray")
        tray.add_class("-open")
        if w < 120:
            tray.add_class("-full")
            app.query_one("#viewport").display = False
        await pilot.pause()
        print(f"{cls.__name__:11s} {w}x{h}: closed viewport={closed} | open viewport="
              f"{r('#viewport') if w >= 120 else 'hidden'} tray={r('#tray')} "
              f"content_w={tray.content_region.width} statusbar={r('#statusbar')}")


for cls in (Docked, Row, DockedSized):
    for size in ((196, 62), (120, 30), (80, 24)):
        asyncio.run(main(cls, *size))
