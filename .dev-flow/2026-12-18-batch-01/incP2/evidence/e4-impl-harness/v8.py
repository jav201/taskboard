from h import *
from collections import defaultdict
def accent_cells(app):
    out=defaultdict(str)
    for y,st in enumerate(app.screen._compositor.render_strips()):
        x=0
        for seg in st:
            s=seg.style
            col=None
            if s is not None and s.color is not None:
                col=s.color.triplet.hex if s.color.triplet else None
            bg=None
            if s is not None and s.bgcolor is not None and s.bgcolor.triplet: bg=s.bgcolor.triplet.hex
            if (col or "").lower()=="#2dd4bf" or (bg or "").lower()=="#2dd4bf":
                out[y]+=seg.text.replace(" ","·") if seg.text.strip()=="" else seg.text
            x+=len(seg.text)
    return out
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    async with app.run_test(size=(196,62)) as pilot:
        scr=await start(app,pilot)
        for nm in ("empty","typed","deadline","late"):
            if nm!="empty":
                t=SC[nm]; await put(pilot,scr,t["text"],(t["cursor_line"]-1,0))
            ac=accent_cells(app)
            print(nm, {y:v[:30] for y,v in sorted(ac.items())})
asyncio.run(main())
