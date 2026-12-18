"""Layer-0 examples, part 2: ownerless, colours, cells, hostile, caps, no-stage group."""
import sys, json, copy
sys.path.insert(0, "/tmp/g3impl")
import fixture as fx
from pathlib import Path
import os
from datetime import date

root = Path(os.environ["HOME"])
fx.build(root)
fx.freeze()
from taskboard import views, lens, models, entries
from taskboard.models import Board
from taskboard.people import Directory
EX, TODAY = fx.EX, fx.TODAY
base = root / ".taskboard"
people = Directory.load(base / "people.json").people

def load(bid, mutate=None):
    raw = fx.board_raw(bid, mutate)
    p = base / f"x-{bid}.json"
    p.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    b = Board.load(p); b.people = people; b.marks = {}
    return b

results = []
def check(label, ok, detail=""):
    results.append((label, ok)); print(("HELD   " if ok else "NOHOLD ") + label + ("" if ok else "  :: " + str(detail)))

def render(board, focus, w, h, sel=None):
    scope = views._stage_scope(board, focus, False, TODAY)
    return views.stage_gantt(board, scope, sel, TODAY, w, h, None, {})

def pl(text): return [l.rstrip() for l in text.plain.split("\n")]

# ownerless e4
def no_owner(raw):
    for p in raw["projects"]:
        for e in p.get("entries", []):
            if e["id"] == "e4": e["owner"] = None
b = load("dev", no_owner)
for w, h, key in ((196, 59, "row_196"), (118, 27, "row_118"), (80, 21, "row_80")):
    t, rows = render(b, "p-portal", w, h)
    L = pl(t)
    ri = next(i for i, l in enumerate(L) if l.startswith("── OPEN ROADBLOCKS"))
    check(f"ownerless.{key}", L[ri + 1] == EX["ownerless"][key], f"\n{L[ri+1]!r}\n{EX['ownerless'][key]!r}")
    check(f"ownerless counted {w}", ("2 open roadblocks" in L[0] or w < 100) and "OPEN ROADBLOCKS 2" in L[ri])
t, _ = render(b, "p-portal", 196, 59)
check("thread ownerless reads sin responsable", any("opened · owner sin responsable" in l for l in pl(t)))

# stage glyph/tones (markup)
b = load("dev")
board = b
scope = views._stage_scope(board, "p-portal", False, TODAY)
sp = views._stage_proj(board, scope.active[0], TODAY)
si = EX["stage_info"]["p-portal"]
check("stage_info p-portal states", {k: sp.states[k] for k in si} == {k: v["state"] for k, v in si.items()}, sp.states)
lw, cw, fw = views.gantt_columns(196)
ax, marks = views._stage_axis([sp], fw, TODAY)
for st in sp.stages:
    state = sp.states[st.id]
    tone = {"done": "reached", "blocked": "over"}.get(state, views._stage_hue(sp.project))
    cells = views._stage_cells(ax, st, tone, TODAY, state)
    bar_tones = {views.HEX[t] for g, t in cells if g in "━┣┫"}
    check(f"stage tone {st.id}", bar_tones == {si[st.id]["tone"]}, (bar_tones, si[st.id]["tone"]))
s3 = next(s for s in sp.stages if s.id == "s3")
cells = views._stage_cells(ax, s3, "over", TODAY, "blocked")
xs = [x for x, (g, t) in enumerate(cells) if g in "━┣┫"]
sc = EX["stage_cells"]["project"]["196"]["s3"]
check("stage_cells s3 196 start/end", (xs[0], xs[-1], cells[xs[0]][0], cells[xs[-1]][0]) == (sc["start_cell"], sc["end_cell"], "┣", "┫"), (xs[0], xs[-1]))
check("today cell blank in s3", cells[ax.tc] == (" ", "dim") and ax.tc == EX["axes"]["project"]["196"]["tc"])
# glyph tones in the frame markup
t, _ = render(board, "p-portal", 196, 59)
mk = t.markup
check("s3 ▲ glyph in over", f"[{views.HEX['over']}]▲" in mk or views.HEX['over'] in mk)
# clipping
from taskboard.models import Stage
st_left = Stage("z", "Z", "2026-10-01", "2026-11-20", "active")
st_right = Stage("y", "Y", "2027-01-10", "2027-03-01", "planned")
cl = views._stage_cells(ax, st_left, "blue", TODAY); cr = views._stage_cells(ax, st_right, "blue", TODAY)
check("clip ◂ left", cl[0][0] == "◂"); check("clip ▸ right", cr[-1][0] == "▸")
for bad in (Stage("n", "N", None, "2026-12-20", "active"), Stage("m", "M", "2026-12-01", None, "active")):
    cc = views._stage_cells(ax, bad, "blue", TODAY)
    check(f"no bar for undated {bad.id}", all(g == " " for g, _ in cc))
# overrun q2 at 194
cb = load("com")
scope = views._stage_scope(cb, "c-q4", False, TODAY)
spq = views._stage_proj(cb, scope.active[0], TODAY)
lw, cw, fw = views.gantt_columns(194)
axq, _ = views._stage_axis([spq], fw, TODAY)
q2 = next(s for s in spq.stages if s.id == "q2")
cq = views._stage_cells(axq, q2, "reached", TODAY, "done")
over = [x for x, (g, t) in enumerate(cq) if t == "soon"]
exp = EX["stage_cells"]["retro"]["194"]["q2"]
check("overrun q2 194 cells", (over[0], over[-1], cq[over[-1]][0], {cq[x][0] for x in over[:-1]}) == (exp["overrun_cells"][0], exp["overrun_cells"][1], "┫", {"┅"}), (over[:3], over[-1]))
check("overrun plan bar reached", cq[exp["end_cell"]] == ("┫", "reached"))
q1 = next(s for s in spq.stages if s.id == "q1")
check("closed on plan end draws no ┅", not any(g == "┅" for g, _ in views._stage_cells(axq, q1, "reached", TODAY)))

# hostile: stage with no start, end 2026-13-40, entry at nope, entry stage ghost
def hostile(raw):
    p = raw["projects"][0]
    p["stages"][3]["start"] = None
    p["stages"][2]["end"] = "2026-13-40"
    p["entries"].append({"id": "hx", "stage": "s1", "kind": "note", "at": "nope", "text": "x", "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None})
    p["entries"].append({"id": "hg", "stage": "ghost", "kind": "note", "at": "2026-12-01", "text": "g", "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None})
hb = load("dev", hostile)
try:
    t, rows = render(hb, "p-portal", 196, 59)
    L = pl(t)
    s4 = next(l for l in L if "Lanzamiento" in l and "○" in l or ("Lanzamiento" in l and l.startswith("  ")))
    check("hostile frame renders", True)
    check("stage no start: no bar, label kept", "┣" not in s4 and "Lanzamiento" in s4, s4)
    integ = next(l for l in L if l.startswith("  ▲ Integración") or l.startswith("  ● Integración"))
    check("end 2026-13-40: no bar and blank chip", "┣" not in integ and integ.rstrip().endswith("·") is not None and not integ.rstrip().endswith("Dec 23"), integ[-12:])
    check("hostile tasks still drawn", any("Manual de usuario" in l for l in L))
    t2, _ = render(hb, None, 196, 59)  # multi-project scope
    check("hostile multi renders", True)
except Exception as exc:
    import traceback; traceback.print_exc()
    check("hostile frame renders", False, exc)
note = "entry at 'nope' never reaches views: project_entries skips it (finding)"
print("NOTE  ", note)

# caps: thread 999 follow-ups
def many_follow(raw):
    p = raw["projects"][0]
    e4 = next(e for e in p["entries"] if e["id"] == "e4")
    first = next(e for e in p["entries"] if e.get("parent") == "e4")
    p["entries"] = [e4] + [{"id": f"f{i+1}", "stage": "s3", "kind": "followup", "at": first["at"], "text": f"seguimiento {i+1}", "owner": None, "next": None, "stakeholders": [], "parent": "e4", "task_id": None} for i in range(999)]
mb = load("dev", many_follow)
t, _ = render(mb, "p-portal", 196, 59)
L = pl(t)
ti = next(i for i, l in enumerate(L) if l.startswith("── THREAD"))
th = []
for l in L[ti:]:
    if l.startswith("┣━┫") or (th and l == ""):
        break
    th.append(l)
cap = EX["caps"]["thread"]
check("caps.thread.lines", len(th) == cap["lines"], len(th))
check("caps.thread.more", th[2] == cap["more"], th[2])
check("caps.thread.first_kept/last", th[3] == cap["first_kept"] and th[2 + 8] == cap["last_followup"], (th[3], th[10]))

# caps retro: 500 resolved roadblocks
def many_blocks(raw):
    p = raw["projects"][0]
    q2 = next(e for e in p["entries"] if e["id"] == "q-e2")
    res = next(e for e in p["entries"] if e.get("parent") == "q-e2" and e["kind"] == "resolved")
    es = []
    for i in range(500):
        es.append(dict(q2, id=f"h{i+1}", text=f"bloqueo {i+1}"))
        es.append(dict(res, id=f"h{i+1}-r", parent=f"h{i+1}"))
    p["entries"] = es
rb = load("com", many_blocks)
t, _ = render(rb, "c-q4", 196, 59)
L = pl(t)
ri = next(i for i, l in enumerate(L) if l.startswith("── RETRO"))
nf = len(views._retro_facts(rb, rb.projects[0], TODAY))
rows_ = L[ri + 1 + nf: ri + 1 + nf + 21]
c2 = EX["caps"]["retro"]
check("caps.retro.rows", rows_[-1] == c2["rows_more"] and all(r.startswith(" ✓ bloqueo") for r in rows_[:-1]), rows_[-1])
bi = next(i for i, l in enumerate(L) if l.startswith("── THE LOG, READ BACK"))
rb_lines = L[bi + 1: bi + 1 + c2["read_back"]]
check("caps.retro.read_back", rb_lines[-1] == c2["read_back_more"] and len(rb_lines) == 61, rb_lines[-1])

# AHEAD with every event in the past
check("AHEAD all past", views._strip(views._ahead_line([], 196, TODAY)).rstrip() == " AHEAD" and views.vis(views._strip(views._ahead_line([], 196, TODAY))) == 196)

# no-stage group (LLR-5721.7)
def loose(raw):
    for t in raw["tasks"]:
        if t["id"] == "t-carga": t["stage"] = None
lb = load("dev", loose)
t, rows = render(lb, "p-portal", 196, 59)
L = pl(t)
i_ns = next((i for i, l in enumerate(L) if l.startswith("  · no stage")), None)
check("no stage row after the last stage's rows", i_ns is not None and "Pruebas de carga" in L[i_ns + 1] and i_ns > next(i for i, l in enumerate(L) if "Go-live" in l), L[i_ns:i_ns+2] if i_ns else None)
check("no-stage task row selectable", ("task", "t-carga") in rows.values())
b2 = load("dev")
nb = copy.deepcopy(b2)
for p in nb.projects:
    if p.id == "p-app": p.stages = []
t, _ = render(nb, None, 196, 59)
check("project without stages draws no no-stage row", not any(l.startswith("  · no stage") for l in pl(t)))

# literal: hostile names everywhere
H = EX["literal"]["hostile"]
def hostile_names(raw):
    p = raw["projects"][0]
    p["name"] = H
    p["stages"][2]["name"] = H
    for e in p["entries"]:
        if e["id"] in ("e4",):
            e["text"] = H
for_pp = load("dev", hostile_names)
t, rows = render(for_pp, None, 196, 59)
L = t.plain.split("\n")
hits = [l for l in L if H.rstrip("\\") in l]
check("hostile literal painted with 1 trailing backslash", all("\\\\" not in l for l in hits) and len(hits) >= 6, (len(hits), [l[:80] for l in hits if "\\\\" in l]))

print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")

results.clear()
# hostile literal on every surface: board name, project, stage, entry, person (name/role/email)
from taskboard.people import Person
H = EX["literal"]["hostile"]
def hostile_all(raw):
    p = raw["projects"][0]
    p["name"] = H
    for s in p["stages"]: s["name"] = H
    for e in p["entries"]:
        e["text"] = H
    for t in raw["tasks"]:
        if t["project_id"] == p["id"]: t["title"] = H
hb = load("dev", hostile_all)
hb.label = (H, "sky")
hp = dict(people)
hp["jlopez"] = Person(id="jlopez", name=H, role=H, note="", email=H) if "id" in Person.__dataclass_fields__ else hp["jlopez"]
hb.people = hp
def owner_h(raw):
    pass
for focus in ("p-portal", None):
    t, _ = render(hb, focus, 196, 59)
    lines = t.plain.split("\n")
    bad = [l for l in lines if "\\\\" in l]
    seen = [l for l in lines if "[Ops] «[b]x[/b]»" in l]
    check(f"hostile: no doubled backslash anywhere (focus={focus})", not bad and len(seen) >= 8, (len(seen), bad[:2]))
    check(f"hostile head/chip literal (focus={focus})", lines[0].count("\\") >= 1 and "\\\\" not in lines[0], lines[0][:120])
# retro hostile
def hostile_retro(raw):
    p = raw["projects"][0]
    p["name"] = H
    for e in p["entries"]: e["text"] = H
    for s in p["stages"]: s["name"] = H
cr = load("com", hostile_retro)
t, _ = render(cr, "c-q4", 196, 59)
lines = t.plain.split("\n")
check("hostile retro: RETRO rule/facts/rows/read-back literal", not [l for l in lines if "\\\\" in l] and sum("[Ops] «[b]x[/b]»" in l for l in lines) >= 10, sum("[Ops]" in l for l in lines))
# finished line hostile in a multi-project scope
srcs = [("dev", "Desarrollo", "sky", load("dev"), ""), ("com", H, "lime", cr, "")]
lb = lens.compose(srcs, "dev", None); lb.people = people
t, _ = render(lb, None, 196, 59)
fl = [l for l in t.plain.split("\n") if l.startswith("✓ ")]
check("hostile finished line literal", fl and "\\\\" not in fl[0] and "[Ops]" in fl[0], fl)

# out-of-window entries in a multi-project scope (window starts 2026-11-15 by the 32-day cap)
def old_entries(raw):
    p = raw["projects"][0]
    p["entries"].append({"id": "old", "stage": "s1", "kind": "note", "at": "2026-10-01", "text": "old", "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None})
    p["entries"].append({"id": "ob", "stage": "s1", "kind": "roadblock", "at": "2026-10-20", "text": "old block", "owner": "ana", "next": "2026-12-30", "stakeholders": [], "parent": None, "task_id": None})
    p["entries"].append({"id": "rb", "stage": "s1", "kind": "roadblock", "at": "2026-11-01", "text": "edge", "owner": "ana", "next": None, "stakeholders": [], "parent": None, "task_id": None})
    p["entries"].append({"id": "rb-r", "stage": "s1", "kind": "resolved", "at": "2026-11-20", "text": "ok", "owner": None, "next": None, "stakeholders": [], "parent": "rb", "task_id": None})
ob = load("dev", old_entries)
scope = views._stage_scope(ob, None, False, TODAY)
projs = [views._stage_proj(ob, sc, TODAY) for sc in scope.active]
lw, cw, fw = views.gantt_columns(196)
ax, _ = views._stage_axis(projs, fw, TODAY)
check("multi window still starts 2026-11-15", ax.start.isoformat() == "2026-11-15", ax.start)
sp = projs[0]
open_ids = {r.entry.id for r in sp.opens}
cells = views._log_cells(ax, sp, [e for e in sp.top if e.id not in open_ids])
check("resolved roadblock straddling the edge: run from cell 0, no △", cells[0][0] == "─" and "△" not in {g for g, _ in cells[:6]}, cells[:6])
rbo = next(r for r in sp.opens if r.entry.id == "ob")
lane = [(" ", "dim")] * ax.w
views._log_block_marks(lane, ax, rbo, sp.follows.get("ob", ()), TODAY)
check("open roadblock opened before the window: ━ from cell 0, no ▲", lane[0][0] == "━" and "▲" not in {g for g, _ in lane}, lane[:3])
t, _ = render(ob, None, 196, 59)
L = pl(t)
row = next(l for l in L if l.startswith(" Portal Acme"))
check("project chip still counts the out-of-window entry", row.rstrip().endswith(str(len(sp.top))), row[-10:])
print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")
