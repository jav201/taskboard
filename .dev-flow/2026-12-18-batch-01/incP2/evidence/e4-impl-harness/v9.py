from h import *
import builtins, pathlib
from taskboard import boards as B, models as M
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    paths=[str(b.path) for b in g["BOARDS"].values()]
    log=[]
    def watch(name, orig):
        def w(self_or_path,*a,**k):
            p=str(self_or_path)
            if any(p.startswith(os.path.dirname(x)) or p==x for x in paths) or "boards.json" in p: log.append((name,p))
            return orig(self_or_path,*a,**k)
        return w
    async with app.run_test(size=(196,62)) as pilot:
        await pilot.pause()
        if type(app.screen).__name__=="BoardsHome": await pilot.press("escape"); await pilot.pause()
        await pilot.press("4"); await pilot.pause(); app.focused_project_id="p-globex"
        mp.setattr(pathlib.Path,"read_text",watch("read_text",pathlib.Path.read_text))
        mp.setattr(pathlib.Path,"read_bytes",watch("read_bytes",pathlib.Path.read_bytes))
        mp.setattr(builtins,"open",watch("open",builtins.open))
        for nm in ("peek_board",):
            mp.setattr(B,nm,watch(nm,getattr(B,nm)))
        import taskboard.app as A
        mp.setattr(M.Board,"load",classmethod(lambda cls,*a,**k:(log.append(("Board.load",str(a))) or (_ for _ in ()).throw(RuntimeError("load")))))
        rq=A.read_board_quiet; calls=[]
        mp.setattr(A,"read_board_quiet",lambda p: (calls.append(str(p)), rq(p))[1])
        before={p:open(p,"rb").read() for p in paths}
        log.clear()
        await pilot.press("p"); await pilot.pause(0.5)
        scr=app.screen
        opened=list(log)
        print("reads at open:", [(n,os.path.basename(os.path.dirname(p))) for n,p in opened], "quiet calls", [os.path.basename(os.path.dirname(c)) for c in calls])
        log.clear()
        await put(pilot,scr,SC["typed"]["text"],(1,0))
        for ch in "abcdefghijklmnopqrst": await pilot.press(ch)
        await pilot.press("alt+5","alt+0","alt+s"); await pilot.pause(0.4)
        await pilot.press("escape"); await pilot.pause(0.3)
        print("reads/writes while typing+close:", [(n,os.path.basename(p)) for n,p in log])
        after={p:open(p,"rb").read() for p in paths}
        print("board bytes unchanged:", before==after)
asyncio.run(main())
