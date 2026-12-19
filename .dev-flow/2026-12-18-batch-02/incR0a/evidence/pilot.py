import json, os, sys, tempfile, pathlib, asyncio, shutil
HOME=tempfile.mkdtemp(); os.environ["HOME"]=HOME
pathlib.Path.home=classmethod(lambda cls: pathlib.Path(HOME))
R="/home/javierg/github/taskboard-wt/r0a-impl"; sys.path.insert(0,R); sys.path.insert(0,R+"/tests"); sys.dont_write_bytecode=True
import pytest, plan_view_fixture as pf
MP=pytest.MonkeyPatch(); pf.freeze(MP)
from taskboard import app as am, keymap
D=json.load(open("/home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR0a/examples/examples.json"))
G=D["gate_screens"]
for m in (am,):
    for fn,ret in (("grab_clipboard_text",None),("stash_clipboard_text",False),("grab_clipboard_image",None)):
        if hasattr(m,fn): MP.setattr(m,fn,lambda *a,_r=ret,**k:_r)
STORE=pathlib.Path(HOME)/".taskboard"
txt=lambda k:f"{k.show}  {k.label}"
async def one(ctx):
    shutil.rmtree(STORE,ignore_errors=True)
    app=pf.make_app(pf.build(STORE))
    async with app.run_test(size=(196,62)) as pilot:
        await pf.boot(pilot,app)
        keys={"home":"B","capture":"n","plan":None,"form":"Q","agenda":"A","people":"at","marks":"percent_sign","added":"N","present":"R","picker":"number_sign","kanban":None}
        if ctx=="plan": await pf.open_plan(pilot,app)
        elif keys[ctx]: await pf.press(pilot,keys[ctx])
        await pf.settle(pilot,3)
        before=len(app.screen_stack)
        await pf.press(pilot,"ctrl+p"); await pf.settle(pilot,3)
        top=type(app.screen).__name__
        ok_open = top=="CommandPalette"
        listed=None
        if ok_open:
            from textual.widgets import OptionList
            ol=app.screen.query(OptionList).first()
            listed=[o.prompt.plain if hasattr(o.prompt,'plain') else str(o.prompt) for o in ol.options]
        await pf.press(pilot,"escape"); await pf.settle(pilot,3)
        # gate
        res={}
        home=ctx=="home"
        for k in keymap.palette_rows(app.view_mode,home):
            shutil.rmtree(STORE,ignore_errors=True)
        return ok_open, listed, G[ctx].get("listed")
async def main():
    for ctx in ("kanban","home","capture","plan","form","agenda","people","marks","added","present","picker"):
        ok,listed,n=await one(ctx)
        print(ctx,ok, None if listed is None else len(listed), n, listed[:2] if listed else None, listed[-4:] if listed else None)
asyncio.run(main())
