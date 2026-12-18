from h import *
from taskboard.models import Project
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    async with app.run_test(size=(196,62)) as pilot:
        await pilot.pause()
        if type(app.screen).__name__=="BoardsHome": await pilot.press("escape"); await pilot.pause()
        # refusals
        notes=lambda: [str(n.message) for n in app._notifications]
        await pilot.press("3"); await pilot.press("p"); await pilot.pause()
        check("refuse not kanban", EX["copy"]["refuse_not_kanban"] in notes() and type(app.screen).__name__!="PlanView", notes())
        await pilot.press("4"); await pilot.pause()
        app.focused_project_id=None; app.selected_task_id=None
        await pilot.press("p"); await pilot.pause()
        check("refuse no project", EX["copy"]["refuse_no_project"] in notes(), notes())
        t=[t for t in app.board.tasks if t.title=="Pruebas de carga"][0]
        app.selected_task_id=t.id; await pilot.press("p"); await pilot.pause()
        check("refuse has stages", EX["copy_examples"]["refuse_has_stages"] in notes(), notes())
        t=[t for t in app.board.tasks if t.title=="Accesos a SAP"][0]
        app.selected_task_id=t.id; await pilot.press("p"); await pilot.pause()
        check("selected card opens Plan", type(app.screen).__name__=="PlanView" and app.screen.project_id=="p-globex" and app.screen.field.text=="" and app.screen.field.has_focus)
        # Eterno
        await pilot.press("escape"); await pilot.pause()
        e=Project(name="Eterno",color="pink",id="e-eterno"); e.stages=[{"id":"e1","name":"QA","start":"2024-01-01","end":"2027-12-31","state":"active","closed":None,"solo":True}]
        app.board.projects.append(e)
        await pilot.press("p"); await pilot.pause()
        scr=app.screen
        await put(pilot,scr,"! QA 2\nby 2027-01-15",(0,0))
        R=rows(app); t=SC["no_clear"]
        txt="\n".join(R)
        check("no_clear header", t["header_right"] in R[0], R[0][-40:])
        for s in t["verdict"]+t["waits"]: check("no_clear "+s[:30], s in txt)
        check("no_clear readback", t["readback"] in txt, "")
        print([r[:100] for r in R if "Eterno" in r])
        # overdue active solo slot: A5
        e.stages=[{"id":"e1","name":"QA","start":"2026-12-01","end":"2026-12-10","state":"active","closed":None,"solo":True}]
        scr.on_date_change(TODAY); await pilot.pause(0.3)
        R=rows(app)
        for r in R:
            if "Eterno" in r: print(r[:60], "|", r[45:110])
asyncio.run(main())
