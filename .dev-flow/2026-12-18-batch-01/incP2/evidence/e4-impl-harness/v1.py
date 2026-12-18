from h import *
async def main():
    mp=pytest.MonkeyPatch(); fx.freeze(mp.setattr,TODAY)
    for (w,h),name in (((196,62),"196x62"),((194,29),"194x29"),((80,24),"80x24")):
        app=build_app()
        async with app.run_test(size=(w,h)) as pilot:
            scr=await start(app,pilot)
            check(name+" is plan", type(scr).__name__=="PlanView")
            L=EX["layout"][name]
            t=SC["typed"]
            await put(pilot,scr,t["text"],(t["cursor_line"]-1,0))
            R=rows(app)
            check(name+" every row width", all(len(r)==w for r in R) , [len(r) for r in R if len(r)!=w][:3])
            check(name+" row count", len(R)==h, len(R))
            fr=L["field_rows_9_lines"]
            # rows 0..4 head, field rows, foot, 3 bottom
            check(name+" header_left", t["header_left"] in R[0], R[0][:80])
            check(name+" header_right", t["header_right"] in R[0] or w<100, R[0][-60:])
            ax=EX["axis"][name]
            check(name+" axis start", scr.reading is not None)
            # bars geometry
            f,c,e,gt=L["field"],L["chip"],L["end"],L["gantt"]
            for row in t["rows"]:
                line=R[4+row["line"]]
                chipcol=line[f+1:f+1+c].strip(); endcol=line[w-e:].strip()
                ok = chipcol==row["chip"] and endcol==row["end_chip"]
                if w<100 and not ok: ok=chipcol==row["chip"]
                check(f"{name} line{row['line']} chip/end {row['chip']}/{row['end_chip']}", ok, (chipcol,endcol))
                g0=f+1+c+1
                gl=line[g0:g0+gt]
                nm=row["name"]
                a=EX["axis"][name]["rows"][nm]
                seg=gl[a["first_cell"]:a["last_cell"]+1]
                good = (seg[:1]=="┣" and seg[-1:]=="┫") if a["last_cell"]>a["first_cell"] else True
                if row["bar_fill"]=="╍" and len(seg)>2: good = good and "╍" in seg
                if row["bar_fill"]=="━" and len(seg)>2: good = good and "━" in seg and "╍" not in seg
                check(f"{name} line{row['line']} bar {a['first_cell']}-{a['last_cell']}", good, seg)
            # foot
            foot_top=5+fr
            ftxt="\n".join(R[foot_top:h-3])
            check(name+" readback", "▸ "+t["readback"][:60] in ftxt or w<100, ftxt[:200])
            if name=="196x62":
                for s in (t["verdict"]+t["waits"]+[t["plan_rule"],t["rule_board"],t["rule_where"]]):
                    check(name+" foot has "+s[:40], s in ftxt)
                for wh in t["where"]:
                    check(name+" where "+wh["name"], wh["name"] in ftxt and wh["size"] in ftxt and wh["source"] in ftxt)
                for b in t["busy_rows"]: check("busy "+b["label"], b["label"] in ftxt and b["end_chip"] in ftxt)
                for b in t["board_rows"]: check("board "+b["label"], b["label"] in ftxt and b["end_chip"] in ftxt)
                check("cues 8 rows", all(c[0].strip() in ftxt for c in EX["copy"]["cues"]))
            if name=="194x29":
                check(name+" foot rows", h-3-foot_top==EX["layout"][name]["foot_rows_9_lines"], h-3-foot_top)
                check(name+" overflow last", R[h-4].strip().startswith("… ") , R[h-4])
            if name=="80x24":
                check(name+" foot rows", h-3-foot_top==EX["layout"][name]["foot_rows_9_lines"], h-3-foot_top)
                check(name+" overflow", R[h-4].strip().startswith("… "), R[h-4])
            check(name+" key line", EX["key_line"][name] in R[h-1], R[h-1])
            leg=R[1]
            check(name+" legend end", leg.rstrip().endswith("▼ deadline" if w>=196 else "┄ waits  ▼"), leg[-40:])
asyncio.run(main())
