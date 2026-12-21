exec(open("pilot.py").read().split("async def one")[0])
async def run(ctx, view, typed, expect_sub):
    shutil.rmtree(STORE,ignore_errors=True)
    app=pf.make_app(pf.build(STORE))
    async with app.run_test(size=(196,62)) as pilot:
        await pf.boot(pilot,app)
        if ctx=="plan": await pf.open_plan(pilot,app)
        elif ctx=="capture": await pf.press(pilot,"n")
        elif ctx=="home": await pf.press(pilot,"B")
        elif ctx=="gantt": await pf.press(pilot,"3")
        elif ctx=="help": await pf.press(pilot,"question_mark","question_mark")
        await pf.settle(pilot,3)
        n0=len(app.screen_stack); before=len(app._notifications) if hasattr(app,'_notifications') else 0
        if ctx!="help": await pf.press(pilot,"ctrl+p")
        await pf.settle(pilot,3)
        for ch in typed: await pf.press(pilot,ch if ch!=" " else "space")
        await pf.settle(pilot,5)
        await pf.press(pilot,"enter"); await pf.settle(pilot,5)
        notes=[(n.severity,n.title,n.message) for n in app._notifications]
        print(ctx,typed,"->",type(app.screen).__name__,[type(s).__name__ for s in app.screen_stack],app.view_mode,notes[-1:] )
async def main():
    await run("gantt","","s Sort".replace(" ","")[:0]+"sort","")
    await run("plan","","notices","")
    await run("capture","","all boards","")
    await run("home","","all boards","")
    await run("help","","sort","")
    await run("kanban","","tray","")
    await run("kanban","","avisos","")
asyncio.run(main())
