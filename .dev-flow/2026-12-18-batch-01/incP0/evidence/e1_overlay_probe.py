"""Probe 3: a one-row overlay sized to its text and placed at the right end of
row H-3, on main and modal screens; ribbon text left of it stays painted; resize."""
import asyncio
from textual.app import App
from textual.screen import ModalScreen, Screen
from textual.widgets import Static
from textual.containers import Vertical
from rich.text import Text

class Line(Static):
    DEFAULT_CSS = ("Line { layer: _loading; dock: bottom; height: 1; width: auto; "
                   "margin-bottom: 2; background: #161b22; }")
    def place(self):
        w = self.screen.size.width
        self.styles.margin = (0, 0, 2, max(0, w - self.text_w))
    def __init__(self, text):
        super().__init__(text)
        self.text_w = text.cell_len
    def on_mount(self):
        self.place()
    def on_resize(self, e):
        pass

class M(ModalScreen):
    DEFAULT_CSS = "M { align: center middle; } #box { width: 30; height: 5; background: #333; }"
    def compose(self):
        yield Static("modal box", id="box")

class Full(Screen):
    DEFAULT_CSS = "#k { dock: bottom; height: 1; } #b { height: 1fr; }"
    def compose(self):
        yield Static("full body line\n" * 30, id="b")
        yield Static("full keys", id="k")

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
            yield Static(" 12:34:56 · Fri 18 Dec 2026 · W51 · Mexico City 12:34 · New York 13:34", id="ribbon")
            yield Static("status", id="status")
            yield Static("keys", id="keys")

def lines(app):
    return ["".join(seg.text for seg in strip) for strip in app.screen._compositor.render_strips(app.screen.size)]

async def main(w):
    app = A()
    async with app.run_test(size=(w, 24), notifications=False) as pilot:
        await app.screen.mount(Line(Text("▌ ! Links: hello [b]world  · y")))
        await pilot.pause()
        L = lines(app)
        print(w, "main row21:", repr(L[21]))
        print(w, "body region:", app.query_one("#body").region)
        await app.push_screen(M()); await pilot.pause()
        await app.screen.mount(Line(Text("▌ ! Task: a refusal"))); await pilot.pause()
        print(w, "modal row21:", repr(L := lines(app)[21]))
        app.pop_screen(); await pilot.pause()
        await app.push_screen(Full()); await pilot.pause()
        await app.screen.mount(Line(Text("▌ • Boards: from full"))); await pilot.pause()
        L = lines(app)
        print(w, "full rows 20-23:", [repr(x[-30:]) for x in L[20:24]])
for w in (80, 120):
    asyncio.run(main(w))
