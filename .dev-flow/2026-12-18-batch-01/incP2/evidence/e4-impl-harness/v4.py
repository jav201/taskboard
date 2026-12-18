from h import *
import time, os
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    # small sizes
    for (w,h),nm in (((60,16),"60x16"),((40,12),"40x12")):
        app=build_app()
        async with app.run_test(size=(w,h)) as pilot:
            scr=await start(app,pilot)
            await put(pilot,scr,SC["typed"]["text"],(1,0))
            R=rows(app)
            check(nm+" paints", len(R)==h and type(app.screen).__name__=="PlanView", len(R))
            check(nm+" key line", EX["key_line"][nm] in "\n".join(R), R[-1])
    app=build_app()
    async with app.run_test(size=(196,62)) as pilot:
        scr=await start(app,pilot)
        # ribbon tick: clock row
        R=rows(app)
        print("clock row:", R[59][:50])
        # burst
        n0=scr.previews
        for ch in "QA final 4": await pilot.press(ch) if ch!=" " else await pilot.press("space")
        await pilot.pause(0.5)
        print("previews in burst", scr.previews-n0, "text", repr(scr.field.text))
        # live with pauses
        await put(pilot,scr,"Descubrimiento\nDiseño\n",(2,0)); 
        for e in EX["scenarios"]["live"][:4]:
            scr.field.load_text("Descubrimiento\nDiseño\n"+e["typed"]); scr.field.move_cursor((2,len(e["typed"]))); await pilot.pause(0.35)
            R=rows(app)
            check("live "+e["typed"], e["chip"] in R[4+3][35:45], R[7][35:45])
        # failure
        import taskboard.plan as P
        orig=P.schedule
        def boom(*a,**k): raise ZeroDivisionError("division by zero")
        mp.setattr(P,"schedule",boom)
        await pilot.press("x"); await pilot.pause(0.35)
        R=rows(app)
        check("preview failed line", EX["copy_examples"]["preview_failed_zero"] in R[60], R[60])
        check("draft holds key", app.plan_drafts[(str(app.board.path),"p-globex")]["text"]==scr.field.text)
        check("still plan", type(app.screen).__name__=="PlanView")
        mp.setattr(P,"schedule",orig)
        await pilot.press("y"); await pilot.pause(0.35)
        R=rows(app); check("failure cleared", EX["copy_examples"]["preview_failed_zero"] not in R[60], R[60])
asyncio.run(main())
