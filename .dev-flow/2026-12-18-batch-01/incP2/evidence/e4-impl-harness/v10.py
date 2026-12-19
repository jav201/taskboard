from h import *
def cell_styles(app, y, x0, x1):
    st=app.screen._compositor.render_strips()[y]
    out=[]; x=0
    for seg in st:
        for ch in seg.text:
            if x0<=x<x1:
                s=seg.style; fg=s.color.triplet.hex if s and s.color and s.color.triplet else None
                bg=s.bgcolor.triplet.hex if s and s.bgcolor and s.bgcolor.triplet else None
                out.append((ch,fg,bg,bool(s and s.bold)))
            x+=1
    return out
def find(app, y, ch):
    line="".join(s.text for s in app.screen._compositor.render_strips()[y])
    return line.index(ch)
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    async with app.run_test(size=(196,62)) as pilot:
        scr=await start(app,pilot)
        t=SC["typed"]; await put(pilot,scr,t["text"],(1,0))
        # row of QA is line 7 -> y=4+7=11
        y=11; x=find(app,y,"┄")
        print("wait ┄", cell_styles(app,y,x,x+1))
        x=find(app,y,"!"); print("solo ! chip", cell_styles(app,y,x,x+1))
        x=find(app,4+3,"╶"); print("task run", cell_styles(app,4+3,x,x+2))
        y=4+1; x=find(app,y,"╍"); print("estimated bar", cell_styles(app,y,x,x+2))
        y=4+5; x=find(app,y,"━"); print("typed bar", cell_styles(app,y,x,x+2))
        y=4+2 ; print("cursor line bg (line 2)", cell_styles(app,y,100,102))
        # chips
        print("chip ~11d", cell_styles(app,4+2,37,45))
        print("chip 15d", cell_styles(app,4+5,37,45))
        t=SC["late"]; await put(pilot,scr,t["text"],(0,0))
        x=find(app,4+10,"▼"); print("late deadline ▼", cell_styles(app,4+10,x,x+1)); x=find(app,2,"▼"); print("late month ▼", cell_styles(app,2,x,x+1))
        print("late header", cell_styles(app,0,150,196)[:30])
        t=SC["deadline"]; await put(pilot,scr,t["text"],(0,0))
        x=find(app,4+10,"▼"); print("fit deadline ▼", cell_styles(app,4+10,x,x+1))
        x=find(app,5,"┊") if "┊" in "".join(s.text for s in app.screen._compositor.render_strips()[5]) else None; print("guide", x and cell_styles(app,5,x,x+1))
        await put(pilot,scr,"Diseño\nby banana",(0,0))
        print("problem", cell_styles(app,4+2,35,40))
asyncio.run(main())
