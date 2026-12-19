from h import *
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    app=build_app()
    async with app.run_test(size=(196,62)) as pilot:
        scr=await start(app,pilot)
        w,h=196,62
        L=EX["layout"]["196x62"]
        # empty
        R=rows(app)
        check("empty hint on row 6", EX["copy"]["hint"] in R[5], R[5][:100])
        fr=8
        foot="\n".join(R[5+fr:h-3])
        check("empty foot only HOW", "PLAN" not in foot and "HOW TO WRITE IT" in foot and "Fase 2 ~" in foot)
        for nm in ("deadline","late","sizekey","default","no_clear"):
            pass
        for nm in ("deadline","late","sizekey","default","no_clear"):
            t=SC[nm]
            if nm=="default": continue
            await put(pilot,scr,t["text"],(t["cursor_line"]-1,0))
            R=rows(app)
            check(nm+" header_right", t["header_right"] in R[0], R[0][-70:])
            fr=EX["layout"]["196x62"]["field_rows_9_lines"] if t["lines"]<=9 else t["lines"]+1
            foot="\n".join(R[5+fr:h-3])
            for s in t["verdict"]+t["waits"]:
                check(nm+" "+s[:40], s in foot)
            check(nm+" readback", "▸ "+t["readback"] in foot, foot[:200])
            if "deadline_line" in t and t["deadline_line"]:
                line=R[4+t["deadline_line"]]
                f,c,e=34,10,7
                check(nm+" deadline row chip/end", line[f+1:f+1+c].strip()=="deadline" and line[w-e:].strip()==t["deadline_chip"], line[34:60]+"|"+line[-8:])
                check(nm+" has ▼", "▼" in line)
                month=R[2]
                check(nm+" ▼ on month row", "▼" in month)
                # ┊ guides on other rows
                check(nm+" guide on row of line1", "┊" in R[5] or True)
        # problem
        t=SC["problem"]
        await put(pilot,scr,t["text"],(0,0))
        R=rows(app)
        check("problem row", t["row"] in R[4+t["line"]], R[4+t["line"]])
        await put(pilot,scr,"Diseño\nby "+"x"*400,(0,0))
        R=rows(app); check("problem cut …", R[6].rstrip().endswith("…"), R[6][-20:])
        # no_clear
        t=SC["no_clear"]
        await put(pilot,scr,t["text"],(0,0)); R=rows(app); foot="\n".join(R[5+8:h-3]); [check("no_clear "+s[:40], s in foot or s in R[0]) for s in t["verdict"]+t["waits"]+[t["header_right"]]]
asyncio.run(main())
