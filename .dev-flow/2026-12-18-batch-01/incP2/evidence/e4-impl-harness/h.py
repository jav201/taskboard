import sys, asyncio, os, json
sys.path.insert(0,"/tmp/p2h")
import fx
g=fx.load()
from taskboard.app import TaskboardApp
from taskboard import plan_view
import pytest
TODAY=g["TODAY"]; EX=json.load(open("/home/javierg/github/taskboard-wt/p2-impl/.dev-flow/2026-12-18-batch-01/incP2/examples/examples.json"))
SC=EX["scenarios"]
def rows(app):
    return ["".join(s.text for s in st) for st in app.screen._compositor.render_strips()]
class H:
    def __init__(self, size=(196,62), reg_mod=None):
        self.mp=pytest.MonkeyPatch(); fx.freeze(self.mp.setattr,TODAY)
        self.size=size
    async def open(self, pilot_ctx, project="p-globex", board=None):
        pass
def build_app():
    dev,reg=fx.build(g)
    return TaskboardApp(board_path=str(dev), registry=reg, team_sync_interval=1e9)
async def start(app,pilot,pid="p-globex"):
    await pilot.pause()
    if type(app.screen).__name__=="BoardsHome":
        await pilot.press("escape"); await pilot.pause()
    await pilot.press("4"); await pilot.pause()
    app.focused_project_id=pid
    await pilot.press("p"); await pilot.pause()
    return app.screen
async def put(pilot,scr,text,cursor=None):
    scr.field.load_text(text); await pilot.pause(0.35)
    if cursor is not None:
        scr.field.move_cursor(cursor); await pilot.pause(0.1)
def check(name, cond, info=""):
    print(("ok   " if cond else "FAIL ")+name, "" if cond else info)
    return cond
