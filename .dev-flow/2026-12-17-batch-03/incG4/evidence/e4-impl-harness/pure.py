"""incG4 examples that need no other group's code: the pure readers/formatters."""
import json, os, sys, tempfile, types
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/javierg/github/taskboard-wt/g4-impl/.dev-flow/2026-12-17-batch-03/incG4/evidence/e4-impl-harness")
from fx import FX, X, TODAY, board, project, WT          # noqa: E402
import taskboard                                         # noqa: E402
print("taskboard.__file__ =", taskboard.__file__)
from datetime import timedelta
from pathlib import Path
from rich.text import Text
from taskboard import app, views, report_deck, models, boards as boards_mod
from taskboard.models import Board, Project

R = []
def check(name, got, want):
    ok = got == want
    R.append((name, ok))
    print(("HELD " if ok else "DID NOT HOLD ") + name)
    if not ok:
        print("   got :", repr(got)[:600]); print("   want:", repr(want)[:600])

# ---------- Fixture G lanes (as notice_lanes builds them; files on disk) ----------
root = Path(tempfile.mkdtemp(prefix="g4-fxg-"))
paths = {}
for bid, bname, colour, bfx, state in FX["LANES"]:
    p = root / bid / "board.json"; p.parent.mkdir(parents=True); paths[bid] = p
    if bfx is not None:
        board(bfx, p).save()
(root / "qa" / "board.json").write_text("{ not json", encoding="utf-8")
# legal: folder exists, file missing
from taskboard.boards import Registry
reg_path = root / "boards.json"
reg_path.write_text(json.dumps({"version": 1, "last": "dev", "boards": [
    {"id": bid, "name": bname, "color": colour, "path": str(paths[bid]), "archived": False}
    for bid, bname, colour, _b, _s in FX["LANES"]]}), encoding="utf-8")
def snapshot():
    return {str(q): (q.read_bytes(), q.stat().st_mtime_ns) for q in sorted(root.rglob("*")) if q.is_file()}
before = snapshot()
reg = Registry.load(reg_path, paths["dev"])
dev = Board.load(paths["dev"])
fake = types.SimpleNamespace(registry=reg, board_id="dev", board=dev, _real_board=lambda: dev)
lanes = app.notice_lanes(fake)
check("notice_lanes order/states (TC-6427)", [(n, s) for n, _c, _b, s in lanes],
      [("Desarrollo", ""), ("Comercial", ""), ("Operación", ""), ("Calidad", "file unreadable"), ("Legal", "file missing")])
check("notice_lanes open board is the app's object", lanes[0][2] is dev, True)
for w in X["widths"]:
    t, m, n = app.followup_notice_lines(lanes, TODAY, w)
    check(f"notice.{w} title (AT-5732)", t, X["notice"][str(w)]["title"])
    check(f"notice.{w} lines (AT-5732/LLR-5733.5)", m.split("\n"), X["notice"][str(w)]["lines"])
    check(f"notice.{w} count", n, 2)
    cw = X["toast"]["content_width"][str(w)]
    check(f"notice.{w} every line <= content width {cw}", all(views.vis(l) <= cw for l in m.split("\n")), True)
after = snapshot()
check("Fixture G files byte+mtime identical, no file created (LLR-5733.1)", after == before, True)
check("no Legal file created", (root / "legal" / "board.json").exists(), False)

# one / many / long / only_bad
ONE = [("Desarrollo", "sky", Board([project(FX["PORTAL"])], [], root / "x.json"), "")]
t, m, n = app.followup_notice_lines(ONE, TODAY, 196)
check("notice.one title (LLR-5732.1)", t, X["notice"]["one"]["title"])
check("notice.one lines", m.split("\n"), X["notice"]["one"]["lines"])
def rb_project(name, items):
    ents = []
    for i, (text, owner, days) in enumerate(items):
        nxt = TODAY - timedelta(days=days)
        ents.append({"id": f"r{i}", "stage": None, "kind": "roadblock",
                     "at": (nxt - timedelta(days=1)).isoformat(), "text": text, "owner": owner,
                     "next": nxt.isoformat(), "stakeholders": [], "parent": None, "task_id": None})
    return Project(name=name, id="pm", extra={"entries": ents})
many = [("B", "sky", Board([rb_project("Portal Acme", [(f"Bloqueo {i}", "maria", i) for i in range(1, 11)])], [], root / "m.json"), "")]
t, m, n = app.followup_notice_lines(many, TODAY, 196)
check("notice.many title", t, X["notice"]["many"]["title"])
check("notice.many lines (LLR-5733.4)", m.split("\n"), X["notice"]["many"]["lines"])
check("notice.many elision", m.split("\n")[8], X["notice"]["many"]["elision"])
long_text = "El proveedor de pagos no entrega los certificados de la API antes del cierre de mes"
longl = [("B", "sky", Board([rb_project("Portal Acme", [(long_text, "maria", 2)])], [], root / "l.json"), ""),
         ("Dirección de Calidad y Procesos Internos", "sky", None, "file unreadable")]
for w in X["widths"]:
    t, m, n = app.followup_notice_lines(longl, TODAY, w)
    check(f"notice.long.{w} lines (LLR-5733.5/5738.4)", m.split("\n"), X["notice"]["long"][str(w)]["lines"])
only_bad = [l for l in lanes if l[2] is None]
t, m, n = app.followup_notice_lines(only_bad, TODAY, 196)
check("notice.only_bad count 0 (TC-6464)", n, X["notice"]["only_bad"]["count"])
ctrl = [("B", "sky", Board([rb_project("Portal Acme", [(FX["CONTROL_TEXT"], "maria", 2)])], [], root / "c.json"), "")]
t, m, n = app.followup_notice_lines(ctrl, TODAY, 196)
check("notice control text flattened, one line, no control byte (LLR-5738.3)",
      (m.split("\n")[0].startswith("«Fix bug now»"), any(ord(ch) < 32 for ch in m.replace("\n", ""))), (True, False))

# ---------- read_board_quiet probe (TC-6460/6427/6429/6465/6452) ----------
probe = Path(tempfile.mkdtemp(prefix="g4-ro-"))
def nest(depth, leaf, kind):
    v = leaf
    for _ in range(depth):
        v = {"x": v} if kind == "dict" else [v]
    return v
good = {"id": "p-portal", "name": "Portal Acme", "entries": [{"id": "e4", "kind": "roadblock", "at": "2026-12-09", "text": "El proveedor no entrega la API de pagos"}]}
(probe / "deep1000.json").write_text(json.dumps({"projects": [], "tasks": [], "extra_deep": nest(1000, "x", "dict")}), encoding="utf-8")
(probe / "deep40.json").write_text(json.dumps({"projects": [dict(good, deep=nest(40, "x", "list"))], "tasks": []}), encoding="utf-8")
(probe / "calidad.json").write_text("{ not json", encoding="utf-8")
(probe / "array.json").write_text("[1, 2]", encoding="utf-8")
locked = probe / "locked"; locked.mkdir()
(locked / "board.json").write_text(json.dumps({"projects": [], "tasks": []}), encoding="utf-8")
fb = sorted(q.name for q in probe.iterdir())
states = {n: app.read_board_quiet(probe / n)[1] for n in ("deep1000.json", "deep40.json", "calidad.json", "array.json", "legal.json")}
check("read_board_quiet states", states, X["notice"]["readonly"]["states"])
b40, _ = app.read_board_quiet(probe / "deep40.json")
check("deep40 projects/entries kept", ([p.name for p in b40.projects], len(b40.projects[0].extra.get("entries", []))),
      (X["notice"]["readonly"]["deep40_projects"], X["notice"]["readonly"]["deep40_entries_kept"]))
os.chmod(locked, 0)
try:
    ls = app.read_board_quiet(locked / "board.json")[1]; lx = (locked / "board.json").exists()
finally:
    os.chmod(locked, 0o700)
check("locked folder -> file unreadable, exists() says False (TC-6465)", (ls, lx),
      (X["notice"]["readonly"]["locked_state"], X["notice"]["readonly"]["locked_path_exists_says"]))
check("no file created by the quiet read (new_files [])", sorted(set(q.name for q in probe.iterdir()) - set(fb)),
      X["notice"]["readonly"]["new_files"])

# ---------- entries in views 1/2 (render_present) ----------
G = board(FX["DEV"], root / "dev" / "board.json")
portal = G.project_by_id("p-portal")
def frame_lines(text):
    return text.plain.split("\n")
for w in X["widths"]:
    blk = views.present_entries_block(G, ("p-portal",), TODAY, w)
    painted = [views.to_text([ln], 1, w).plain for ln in blk]
    check(f"entries.views.{w}.block (LLR-5735.1/.6)", painted, X["entries"]["views"][str(w)]["block"])
    for view in ("gantt", "split"):
        fr = views.render_present(G, "p-portal", None, TODAY, w, 30, view, 0, entries=True)
        ls = frame_lines(fr)
        i = next(k for k, l in enumerate(ls) if l.startswith("── LOG"))
        check(f"render_present {view} {w}x30 block under the ─ separator",
              (ls[i - 1] == "─" * w, ls[i:i + 7]), (True, X["entries"]["views"][str(w)]["block"]))
        check(f"render_present {view} {w}x30 every line {w} cells", all(views.vis(l) == w for l in ls), True)
check("entries.rule at 118", X["entries"]["views"]["118"]["block"][0], views.to_text([views.present_entries_block(G, ("p-portal",), TODAY, 118)[0]], 1, 118).plain)
# rows (unpadded plain) = portal_rows
ctx = views._entry_ctx(portal, TODAY)
rows = [views.to_text([views.present_entry_row(portal, e, TODAY, 500, ctx=ctx)], 1, 500).plain.rstrip()
        for e in views._entries_in_order(portal)]
check("entries.portal_rows order/glyphs/tails (LLR-5735.3/.4)", rows, X["entries"]["portal_rows"])

# reverse `over` span on the uncut token at 118, none at 80 (cut inside the token)
e4 = next(e for e in views.project_entries(portal) if e.id == "e4")
def spans(w):
    t = views.to_text([views.present_entry_row(portal, e4, TODAY, w)], 1, w)
    return t, [(s.start, s.end, s.style) for s in t.spans]
t118, sp118 = spans(118)
tok = "NO FOLLOW-UP · 2d"
i = t118.plain.index(tok)
rev = [(a, b) for a, b, st in sp118 if "reverse" in str(st) and views.HEX["over"].lower() in str(st).lower()]
check("118: uncut token in one reverse `over` span (LLR-5735.3)", rev, [(i, i + len(tok))])
t80, sp80 = spans(80)
check("80: row equals entries.views.80.block[5] and has no reverse span",
      (t80.plain, [s for s in sp80 if "reverse" in str(s[2])]), (X["entries"]["views"]["80"]["block"][5], []))

# tails
def tail_of(fxp, eid):
    p = project(fxp); e = next(x for x in views.project_entries(p) if x.id == eid)
    return views.present_entry_tail(p, e, TODAY)
check("tails.next_date", tail_of(FX["PORTAL"], "e6"), X["entries"]["tails"]["next_date"]["tail"])
nx = FX["ProjectFx"]("nx", "Portal Acme", FX["PORTAL"].stages, (FX["E"]("nx-e1", "s3", "roadblock", "2026-12-16", "Falta el certificado SSL", "luis", None),))
nb = FX["ProjectFx"]("nb", "Portal Acme", FX["PORTAL"].stages, (FX["E"]("nb-e1", "s3", "roadblock", "2026-12-16", "Falta el certificado SSL", "luis", "2026-13-45"),))
check("tails.next_none (TC-6463)", tail_of(nx, "nx-e1"), X["entries"]["tails"]["next_none"]["tail"])
try:
    got, raised = tail_of(nb, "nb-e1"), None
except Exception as exc:
    got, raised = None, type(exc).__name__
check("tails.next_bad, nothing raised (TC-6463)", (got, raised), (X["entries"]["tails"]["next_bad"]["tail"], None))
sup = project(FX["SUPPORT"]); oe2 = next(e for e in views.project_entries(sup) if e.id == "o-e2")
check("Soporte o-e2 owner none -> sin responsable tail", views.present_entry_tail(sup, oe2, TODAY), " · sin responsable · NO FOLLOW-UP · 3d")

# ---------- view 3 (render_present_all) on Fixture P ----------
P = board(FX["SMALL_BOARD"], root / "p.json")
for w in X["widths"]:
    pa = views.render_present_all(P, None, TODAY, w, 30, entries=True)
    tl = pa.timeline.plain.split("\n")
    i = next(k for k, l in enumerate(tl) if l.startswith("── LOG"))
    v3 = X["entries"]["view3"][str(w)]
    check(f"view3.{w} timeline_w (LLR-5735.2)", pa.timeline_w, v3["timeline_width"])
    check(f"view3.{w} block (LLR-5735.2/.4)", tl[i:i + len(v3["block"])], v3["block"])
    check(f"view3.{w} no overflow row, every frame line {w} cells",
          (any("more rows not shown" in l for l in tl), all(views.vis(l) == w for l in pa.frame.plain.split("\n"))), (False, True))
# hiding App móvil removes its rows
P.project_by_id("sp2").show_in_present = False
tl = views.render_present_all(P, None, TODAY, 118, 30, entries=True).timeline.plain
check("view3 App móvil hidden -> its rows absent", ("App móvil" in tl.split("── LOG")[1], "Portal Acme" in tl.split("── LOG")[1]), (False, True))
P.project_by_id("sp2").show_in_present = True

# ---------- deck ----------
data = views.present_entries_data(G, ("p-portal",), TODAY)
check("deck.rows (LLR-5737.1)", data["p-portal"], X["deck"]["rows"])
check("deck.section", report_deck._entries({"dev:p-portal": data["p-portal"]}, "dev:p-portal"), X["deck"]["section"])
check("deck.empty_section", report_deck._entries({}, "dev:p-portal"), X["deck"]["empty_section"])
check("deck.small_rows", views.present_entries_data(P, ("sp1",), TODAY)["sp1"], X["deck"]["small_rows"])

# ---------- markup / control / wide ----------
hp = project(FX["HOSTILE_PROJECT"]); he = views.project_entries(hp)[0]
hrow = views.present_entry_row(hp, he, TODAY, 118)
check("markup.row_painted_118 (literal, padded) (LLR-5738.2)", views.to_text([hrow], 1, 118).plain, X["markup"]["row_painted_118"])
check("markup: no click/action meta in the painted Text", any(getattr(s.style, "meta", None) for s in views.to_text([hrow], 1, 118).spans), False)
hd = views.present_entries_data(Board([hp], [], root / "h.json"), ("hp",), TODAY)["hp"][0]
check("markup.deck_row_plain", hd, X["markup"]["deck_row_plain"])
check("markup.deck_item (LLR-5738.1)", report_deck._entries({"k": [hd]}, "k"), "<h3>Entries</h3><ul>" + X["markup"]["deck_item"] + "</ul>")
bp = project(FX["_bs_project"]); be = views.project_entries(bp)[0]
full = views.to_text([views.present_entry_row(bp, be, TODAY, 500)], 1, 500).plain.rstrip()
check("markup.backslash.row_plain", full, X["markup"]["backslash"]["row_plain"])
lo, hi = X["markup"]["backslash"]["widths"]
exact = 0
for w in range(lo, hi + 1):
    cl = views.clip(full, w)
    if views.to_text([views.present_entry_row(bp, be, TODAY, w)], 1, w).plain == cl + " " * (w - views.vis(cl)):
        exact += 1
check("markup.backslash literal_exact_count (TC-6462)", exact, X["markup"]["backslash"]["literal_exact_count"])
cp = project(FX["_control_project"]); ce = views.project_entries(cp)[0]
check("control.row_plain (LLR-5738.3)", views.to_text([views.present_entry_row(cp, ce, TODAY, 500)], 1, 500).plain.rstrip(), X["control"]["row_plain"])
wp = project(FX["_wide_project"]); we = views.project_entries(wp)[0]
for w in X["widths"]:
    r = views.to_text([views.present_entry_row(wp, we, TODAY, w)], 1, w).plain
    want = X["wide"][str(w)]
    check(f"wide.{w} row/cells (LLR-5735.5/5738.4)", (r.rstrip() if not want["ends_ellipsis"] else r, views.vis(r) == w),
          (want["row"], True))

# ---------- hints (PresentScreen._keys_hint, the shipped first-fits rule) ----------
for view in ("gantt", "split", "all"):
    for w in X["widths"]:
        fake_s = types.SimpleNamespace(_view=("gantt", "split", "all").index(view), _all=lambda v=view: v == "all")
        got = app.PresentScreen._keys_hint(fake_s, w, 0, w - 2).plain
        check(f"hints.{view}.{w}.plain (LLR-5734.4)", got, X["hints"][view][str(w)]["plain"])
fake_s = types.SimpleNamespace(_view=0, _all=lambda: False)
check("hint at 30 columns: esc leave", app.PresentScreen._keys_hint(fake_s, 30, 0, 28).plain, "esc leave")

print(f"\nSUMMARY: {sum(ok for _, ok in R)}/{len(R)} held")
