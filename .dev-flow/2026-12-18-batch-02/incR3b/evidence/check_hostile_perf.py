import json, runpy, sys, time, tempfile
from pathlib import Path
from html.parser import HTMLParser
HERE = Path(__file__).resolve().parent
N = runpy.run_path(str(HERE.parent / "examples" / "compute_examples.py"), run_name="chk")
A = N["A"]; TODAY = N["TODAY"]
from taskboard import report_html, report_workspace, report_deck, views
O = json.loads(Path("/home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR3b/examples/examples.json").read_text())
hp = A["hostile_project"]()
board = hp["board"]
class P(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.tags=set(); s.attrs=set(); s.text=[]; s.c=0; s.tr=0; s.rects=0
    def handle_starttag(s,t,a): s.tags.add(t); s.attrs|={k for k,_ in a}; s.tr+= t=="tr"
    def handle_data(s,d): s.text.append(d)
    def handle_comment(s,d): s.c+=1
ok=True
def chk(n,c,d=""):
    global ok; ok&=bool(c); print(("HELD    " if c else "FAILED  ")+n+("" if c else " :: "+str(d)))
for scope in ("project","all"):
    boards=[("h","</script><script>window.__x=6</script> tablero","violet",board)]
    d=report_html.extract(boards,{},{},TODAY,project="h:p-big" if scope=="project" else None)
    page=report_workspace.render(d)
    f=Path(tempfile.mkdtemp())/f"{scope}.html"; f.write_text(page,encoding="utf-8")
    # parse the whole written file; the section/data live in the JSON element so also parse the part html
    part=d["postmortem"]; frag = part["html"] if scope=="project" else "<table><tbody>"+"".join(r["html"] for r in part["rows"])+"</tbody></table>"
    p=P(); p.feed(frag); p.close()
    chk(f"{scope}: tags subset of constant_tags", p.tags<=set(O["hostile"]["constant_tags"]), p.tags-set(O["hostile"]["constant_tags"]))
    chk(f"{scope}: no on*/href/src attr", not [a for a in p.attrs if a.startswith("on") or a in("href","src")], p.attrs)
    chk(f"{scope}: no comment", p.c==0)
    txt="".join(p.text)
    need = O["hostile"]["fields"]
    keys = ["project_name"] + (["stage_name","roadblock_text","owner_handle","added_task_title","slipped_task_title"] if scope=="project" else ["board_name"])
    for k in keys:
        chk(f"{scope}: field {k} present as text", views._plain_line(need[k]) in txt)
    for k in keys:
        chk(f"{scope}: escaped form {k} in source", O["hostile"]["escaped"][k] in frag)
    # the whole written page: the data element JSON has no raw < > &
    data=page.split('<script id="board-data" type="application/json">')[1].split("</script>")[0]
    chk(f"{scope}: data element has no raw < > &", not any(c in data for c in "<>&"))
    # the shell outside data/js has no board text
    shell=page.split('<script id="board-data"')[0]
    chk(f"{scope}: shell holds no project name", "Hostil" not in shell and "onerror" not in shell)
    if scope=="project":
        chk("roadblock table rows == 1000 (+head)", p.tr>=1000+1, p.tr)
        chk("project chart roadblock rows capped 50", frag.count('stroke-width="2"/>')==50, frag.count('stroke-width="2"/>'))
# deck ignores the part
boards=[("dev","Desarrollo","violet",N["BOARD"])]
d=report_html.extract(boards,{},{},TODAY,project="dev:p-acme")
d2=dict(d); d2["postmortem"]=None
chk("deck bytes equal with/without part", report_deck.render(d)==report_deck.render(d2))
# perf: project extract
t=time.perf_counter(); d=report_html.extract([("h","H","violet",board)],{},{},TODAY,project="h:p-big"); t1=time.perf_counter()-t
chk(f"hostile project extract {t1:.2f}s <= 1s (R2 compile alone {hp['seconds']:.2f}s)", t1<=1.0)
# many closed projects
import copy
from taskboard import models
b=copy.deepcopy(N["BOARD"])
src=b.project_by_id("p-acme")
N_CL=20
for i in range(N_CL):
    q=copy.deepcopy(src); q.id=f"p-c{i}"; q.name=f"Cerrado {i}"; b.projects.append(q)
t=time.perf_counter(); dd=report_html.extract([("dev","D","violet",b)],{},{},TODAY,postmortem=False); off=time.perf_counter()-t
t=time.perf_counter(); dd=report_html.extract([("dev","D","violet",b)],{},{},TODAY); on=time.perf_counter()-t
rows=len(dd["postmortem"]["rows"])
per=(on-off)/rows
chk(f"{rows} closed rows: on {on:.2f}s off {off:.2f}s -> {per:.3f}s per closed project <= 0.25", per<=0.25)
print("ALL", ok); sys.exit(0 if ok else 1)
