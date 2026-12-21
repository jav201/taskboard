import json, os, sys, tempfile, pathlib, asyncio, time
HOME=tempfile.mkdtemp(); os.environ["HOME"]=HOME
pathlib.Path.home=classmethod(lambda cls: pathlib.Path(HOME))
R="/home/javierg/github/taskboard-wt/r0a-impl"; sys.path.insert(0,R); sys.path.insert(0,R+"/tests"); sys.dont_write_bytecode=True
from taskboard import keymap, models
D=json.load(open("/home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR0a/examples/examples.json"))
bad=0
def chk(n,a,b):
    global bad
    if a!=b: bad+=1; print("FAIL",n,str(a)[:200],"!=",str(b)[:200])
txt=lambda k:f"{k.show}  {k.label}"
chk("seat",len(keymap.KEYMAP),D["seat_r0a"]["rows"])
chk("words",{k.show:list(k.words) for k in keymap.KEYMAP if k.words},D["seat_r0a"]["words"])
chk("idx",[k.action for k in keymap.KEYMAP].index("command_palette"),D["seat_r0a"]["ctrl_p_index"])
for v,d in D["palette"].items():
    if v=="home": continue
    if "rows" in d: chk("rows "+v,[txt(k) for k in keymap.palette_rows(v)],d["rows"])
    if "help" in d:
        chk("help "+v,{txt(k):keymap.help_line(k) for k in keymap.palette_rows(v) if keymap.help_line(k)},d["help"]) 
chk("home",[txt(k) for k in keymap.palette_rows("kanban",home=True)],D["palette"]["home"]["rows"])
print(list(D["search"]["kanban"].items())[:2]); 
import importlib
for v,words in D["search"].items():
    for w,exp in words.items():
        c=keymap.clean_query(w); f=keymap._fold(c)
        rows=keymap.palette_rows(v)
        got=[txt(k) for t,i,k in sorted((-keymap.palette_tier(k,c,f),i,k) for i,k in enumerate(rows) if keymap.palette_tier(k,c,f))]
        chk(f"search {v} {w}",got,exp)
for k,exp in D["refuse_view"].items():
    key=next(x for x in keymap.KEYMAP if x.show==k); chk("rv "+k,keymap.refuse_view(key),exp)
for k,exp in D["refuse_screen"].items():
    key=next(x for x in keymap.KEYMAP if x.show==k); chk("rs "+k,keymap.refuse_screen(key),exp)
print("bad",bad)
def run(v,q,titles=("Keys","Screenshot","Theme")):
    c=keymap.clean_query(q); f=keymap._fold(c)
    rows=[(txt(k),k.show,k.label,k.words) for k in keymap.palette_rows(v)]+[(t,"",t,()) for t in titles]
    if not f: return [r[0] for r in rows]
    sc=[(-keymap.title_tier(s,l,w,c,f),i,t) for i,(t,s,l,w) in enumerate(rows)]
    return [t for s,i,t in sorted(sc) if s]
for k,exp in D["search_more"].items():
    q=k.strip("'") if k.startswith("'") else k
    q={"'   '":"   "}.get(k,q)
    if k.startswith("'") and k.endswith("'"): q=k[1:-1]
    got=run("kanban",q)
    if got!=exp: print("search_more",repr(k),got[:6],exp[:6] if isinstance(exp,list) else exp)
for k,exp in D["search_es_first"].items(): 
    got=run("kanban",k)
    if not got or got[0]!=exp: print("es",k,got[:2],exp)
for k,exp in D["search_keynames_first"].items(): 
    got=run("kanban",k)
    if not got or got[0]!=exp: print("kn",k,got[:2],exp)
print("search_more keys",list(D["search_more"])[:12])
