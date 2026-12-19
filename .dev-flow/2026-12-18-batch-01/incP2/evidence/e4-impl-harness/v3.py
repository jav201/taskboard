from h import *
from textual import events
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    board_file=app.board.path
    async with app.run_test(size=(196,62)) as pilot:
        scr=await start(app,pilot)
        # keys on line
        for nm,k in EX["keys_on_line"].items():
            await put(pilot,scr,k["before"],(0,0))
            await pilot.press(k["key"]); await pilot.pause(0.05)
            check("key "+nm, scr.field.text==k["after"], (scr.field.text,k["after"]))
        # the text is the field's: letters typed
        await put(pilot,scr,"",(0,0))
        await pilot.press(*list("qayu4?;BjkhlE"))
        check("typed letters are text", scr.field.text=="qayu4?;BjkhlE", scr.field.text)
        check("still plan", type(app.screen).__name__=="PlanView")
        await pilot.press("tab"); check("tab nothing", scr.field.text=="qayu4?;BjkhlE" and type(app.screen).__name__=="PlanView")
        # on a task line alt+5 leaves it
        await put(pilot,scr,"  - Mockups",(0,3)); await pilot.press("alt+5")
        check("alt5 on task unchanged", scr.field.text=="  - Mockups", scr.field.text)
        # paste
        await put(pilot,scr,"",(0,0))
        scr.field.post_message(events.Paste(EX["paste"]["mixed"]["raw"])); await pilot.pause(0.1)
        check("paste mixed", scr.field.text==EX["paste"]["mixed"]["clean"], repr(scr.field.text))
        await put(pilot,scr,"",(0,0))
        scr.field.post_message(events.Paste(EX["paste"]["only_controls"]["raw"])); await pilot.pause(0.1)
        check("paste only controls", scr.field.text=="")
        # cap
        await put(pilot,scr,("a"*99+"\n")*199+"a"*99,(0,0))
        n=len(scr.field.text); print("len",n)
        scr.field.move_cursor(scr.field.document.end)
        # make 19999 chars
        await put(pilot,scr,"x"*19999,None); scr.field.move_cursor(scr.field.document.end)
        await pilot.press("x"); await pilot.pause(0.05)
        check("cap accepts 20000", len(scr.field.text)==20000, len(scr.field.text))
        await pilot.press("y"); await pilot.pause(0.05)
        check("cap refuses 20001", len(scr.field.text)==20000)
        notes=[n.message for n in app._notifications] if hasattr(app,"_notifications") else []
        check("cap notice", any(EX["copy"]["text_cap"] in str(m) for m in notes), notes[-2:])
        await put(pilot,scr,"",(0,0))
        scr.field.post_message(events.Paste("z"*25000)); await pilot.pause(0.2)
        check("paste 25000 refused", scr.field.text=="", len(scr.field.text))
        # draft
        await put(pilot,scr,SC["typed"]["text"],(8,13))
        key=(str(app.board.path),"p-globex")
        check("draft held", app.plan_drafts[key]["text"]==SC["typed"]["text"] and app.plan_drafts[key]["project"]=="Portal Globex")
        await pilot.press("escape"); await pilot.pause()
        check("closed", type(app.screen).__name__!="PlanView")
        await pilot.press("p"); await pilot.pause()
        scr=app.screen
        check("reopen text", scr.field.text==SC["typed"]["text"])
        check("reopen cursor", tuple(scr.field.cursor_location)==(EX["draft_cursor"]["row"],EX["draft_cursor"]["column"]), scr.field.cursor_location)
        # date change
        before_reads=0
        dc=EX["date_change"]
        import datetime
        class _T(datetime.date):
            @classmethod
            def today(cls): return datetime.date.fromisoformat(dc["today"])
        for name in ("taskboard.models","taskboard.views","taskboard.app","taskboard.modals","taskboard.dates","taskboard.strip","taskboard.ribbon","taskboard.plan_view"):
            import importlib; mod=importlib.import_module(name)
            if hasattr(mod,"date"): mp.setattr(mod,"date",_T)
        app._tick(); await pilot.pause(0.1)
        R=rows(app)
        check("date change label", dc["ruler_label"] in R[2], R[2][:60])
        check("date change header", dc["header_right"] in R[0], R[0][-60:])
asyncio.run(main())
