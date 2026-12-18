import faulthandler; faulthandler.dump_traceback_later(25, exit=True)
from h import *
import time, os, stat
from taskboard.ribbon import Ribbon
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    # a FIFO and an unreadable board registered
    from taskboard.boards import BoardEntry
    root=app.board.path.parent.parent
    fifo=root/"fifo.json"; (os.mkfifo(fifo) if os.environ.get("FIFO") else fifo.write_text("{x"))
    bad=root/"bad"; bad.mkdir(); (bad/"board.json").write_text("{nope")
    async with app.run_test(size=(196,62)) as pilot:
        await pilot.pause()
        if type(app.screen).__name__=="BoardsHome":
            await pilot.press("escape"); await pilot.pause()
        app.registry.entries.append(BoardEntry("fifo","Fifo","sky",str(fifo)))
        app.registry.entries.append(BoardEntry("bad","Bad","sky",str(bad/"board.json")))
        # count update_clock calls
        calls={"n":0}
        orig=Ribbon.update_clock
        def counting(self,now=None):
            calls["n"]+=1; return orig(self,now)
        scr=await start(app,pilot)
        await put(pilot,scr,SC["typed"]["text"],(1,0))
        R=rows(app)
        foot="\n".join(R[15:59])
        check("unreadable row (2)", EX["copy_examples"]["unreadable_two"] in foot, foot[-400:]); print("   plan open ok; unreadable", scr.unreadable)
        check("sizes same as typed where", all(w["source"] in foot for w in SC["typed"]["where"]))
        mp.setattr(Ribbon,"update_clock",counting)
        app._tick(); await pilot.pause(0.05)
        print("ribbon updates per tick:", calls["n"])
        # hostile
        for nm,text in (("link","[LINK=http://e]x"),("emoji",":smile: [b]y[/b]"),("bs","x\\\\\\"),("cjk","日本語 🚀 Diseño")):
            await put(pilot,scr,text+"\nDiseño",(0,0))
            R=rows(app)
            check("hostile "+nm+" up and widths", type(app.screen).__name__=="PlanView" and all(__import__("rich.cells").cells.cell_len(r)==196 for r in R), [len(r) for r in R if len(r)!=196][:3])
            print("   ",R[5][:80].rstrip()); 
            fnd=[r for r in R if r.startswith(" ▸ ")]
            print("   ",fnd[0][:90].rstrip() if fnd else None)
        # calendar ends
        for t in ("Diseño 3\nby 9999-12-30","Diseño 3\nby 0001-01-02"):
            await put(pilot,scr,t,(0,0)); check("edge "+t[-10:], type(app.screen).__name__=="PlanView")
asyncio.run(main())
