from h import *
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    async with app.run_test(size=(194,29)) as pilot:
        scr=await start(app,pilot)
        sc=EX["scroll"]
        await put(pilot,scr,sc["text"],(39,0)); await pilot.pause(0.3)
        R=rows(app)
        top=int(scr.field.scroll_offset.y); print("scroll_y",top,"field_rows",sc["field_rows"])
        ok=True
        for r in range(sc["field_rows"]):
            ln=top+r+1
            chip=R[5+r][-7:].strip()
            want=sc["end_chips"].get(str(ln),"")
            if chip!=want and want: ok=False; print("row",r,"line",ln,repr(chip),want)
        check("scroll bars follow field (cursor 40)", ok)
        scr.field.move_cursor((0,0)); await pilot.pause(0.3)
        R=rows(app); check("row1 holds line1 chip", R[5][-7:].strip()==sc["end_chips"]["1"], R[5][-10:])
        # live resize
        await pilot.resize_terminal(80,24); await pilot.pause(0.3)
        R=rows(app); check("resized 80x24 widths", all(__import__("rich.cells").cells.cell_len(r)==80 for r in R) and len(R)==24, (len(R),[len(r) for r in R][:3]))
        check("resized keys", EX["key_line"]["80x24"] in R[-1])
        await pilot.resize_terminal(196,62); await pilot.pause(0.3)
        R=rows(app); check("resized back", len(R)==62 and all(len(r)==196 for r in R))
asyncio.run(main())
