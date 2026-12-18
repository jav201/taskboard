import sys, asyncio, os, json, time
sys.path.insert(0,"/tmp/p2h")
import fx
from datetime import date, timedelta
from pathlib import Path
import pytest
from taskboard.models import Board, Project, Task
from taskboard.boards import BoardEntry, Registry
from taskboard.app import TaskboardApp
TODAY=date(2026,12,18)
VOCAB=("Descubrimiento","Diseño","Desarrollo","Integración","QA","Capacitación","Lanzamiento","Estrategia")
def hist_board(path,k0,nproj,ntasks):
    ps=[]
    for k in range(nproj):
        p=Project(name=f"Histórico {k0+k}",color="sky",id=f"h{k0+k}")
        p.stages=[{"id":f"s{j}","name":f"{VOCAB[(k+j)%8]} fase {j}","start":(date(2025,1,6)+timedelta(days=7*((k*32+j)%90))).isoformat(),"end":(date(2025,1,6)+timedelta(days=7*((k*32+j)%90)+2+(k+j)%12)).isoformat(),"state":"done","closed":(date(2025,1,6)+timedelta(days=7*((k*32+j)%90)+2+(k+j)%12)).isoformat()} for j in range(32)]
        ps.append(p)
    ts=[Task(f"t{i}",project_id=ps[i%nproj].id,id=f"x{k0}-{i}") for i in range(ntasks)]
    b=Board(ps,ts,path,{},None); b.path.parent.mkdir(parents=True,exist_ok=True); b.save(); return b
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    home=Path(os.environ["HOME"])
    # open board: 40 projects, 20 staged x4, 500 tasks
    ps=[]
    for k in range(40):
        p=Project(name=f"Proyecto {k}",color="violet",id=f"p{k}")
        if k<20:
            p.stages=[{"id":f"s{j}","name":f"{VOCAB[j%8]}","start":(TODAY+timedelta(days=7*j)).isoformat(),"end":(TODAY+timedelta(days=7*j+5)).isoformat(),"state":"planned","closed":None,"solo":j==2} for j in range(4)]
        ps.append(p)
    ts=[Task(f"t{i}",project_id=ps[i%40].id,id=f"t{i}") for i in range(500)]
    dev=Board(ps,ts,home/"dev"/"board.json",{},None); dev.path.parent.mkdir(parents=True); dev.save()
    hist_board(home/"h1"/"board.json",0,80,200); hist_board(home/"h2"/"board.json",100,80,200)
    reg=Registry(path=home/"boards.json",entries=[BoardEntry("dev","Dev","violet",str(dev.path)),BoardEntry("h1","H1","sky",str(home/"h1"/"board.json")),BoardEntry("h2","H2","lime",str(home/"h2"/"board.json"))],last="dev",main_path=str(dev.path))
    app=TaskboardApp(board_path=str(dev.path),registry=reg,team_sync_interval=1e9)
    async with app.run_test(size=(196,62)) as pilot:
        await pilot.pause()
        if type(app.screen).__name__=="BoardsHome": await pilot.press("escape"); await pilot.pause()
        await pilot.press("4"); await pilot.pause()
        app.focused_project_id="p30"
        t0=time.perf_counter(); await pilot.press("p"); await pilot.pause(); print("open Plan s:",round(time.perf_counter()-t0,3))
        scr=app.screen
        print("index", len(scr._finished))
        text="\n".join(("! " if k%2 else "")+f"{VOCAB[k%8]} {k} ~" for k in range(32))+"\nby +52w"
        scr.field.load_text(text); await pilot.pause(0.4)
        runs=[]
        for _ in range(5):
            t=time.perf_counter(); scr._preview(); runs.append(time.perf_counter()-t)
        runs.sort(); print("TIMING preview runs", [round(x,4) for x in runs], "second fastest", round(runs[1],4))
        pr=[]
        for _ in range(5):
            t=time.perf_counter(); scr._paint(); pr.append(time.perf_counter()-t)
        pr.sort(); print("TIMING repaint (cursor move)", [round(x,4) for x in pr])
        # typing: n previews for 20 keys with no pause
        n0=scr.previews
        scr.field.move_cursor(scr.field.document.end)
        t=time.perf_counter()
        for ch in "abcdefghijklmnopqrst": await pilot.press(ch)
        el=time.perf_counter()-t
        await pilot.pause(0.5)
        import taskboard.plan_view as PV
        stamps=[]
        origp=PV.PlanView._preview
        def spy(self): stamps.append(time.perf_counter()); return origp(self)
        PV.PlanView._preview=spy
        for ch in "QA final 4":
            await pilot.press("space" if ch==" " else ch)
        tlast=time.perf_counter()
        await pilot.pause(0.6)
        print("IDLE: previews after burst",len(stamps),"first preview",round((stamps[0]-tlast)*1000),"ms after the last key press returned (idle_ms=120)")
        print("20 keys: previews",scr.previews-n0,"elapsed for 20 presses (incl. pilot)",round(el,3))
asyncio.run(main())
