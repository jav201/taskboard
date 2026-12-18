import json, sys, types, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/javierg/github/taskboard-wt/g4-impl/.dev-flow/2026-12-17-batch-03/incG4/evidence/e4-impl-harness")
from fx import FX, X, TODAY, board, project, WT
import taskboard
print("taskboard.__file__ =", taskboard.__file__)
from pathlib import Path
from taskboard import app, views, report_deck, report_html
from taskboard.models import Board, Project
R = []
def check(name, got, want):
    ok = got == want; R.append(ok)
    print(("HELD " if ok else "DID NOT HOLD ") + name)
    if not ok:
        print("   got :", repr(got)[:800]); print("   want:", repr(want)[:800])

# --- E3-G4-9: view 3 at small heights (Fixture P, 2 projects, 5-line block) ---
P = board(FX["SMALL_BOARD"], Path("/tmp/g4impl/p.json"))
for (w, h) in ((80, 10), (118, 8), (80, 7), (118, 6), (118, 5)):
    a = views.render_present_all(P, None, TODAY, w, h, entries=True)
    tl = a.timeline.plain.split("\n")
    print(f"--- view 3 Fixture P {w}x{h} timeline (w={a.timeline_w}) ---")
    for l in tl:
        print("   |" + l.rstrip())
    blk = [l for l in tl if l.startswith("── LOG") or l.startswith("  ") and (" · Portal Acme" in l or " · App móvil" in l or "more entries" in l)]
    check(f"{w}x{h}: no `+N more rows not shown` row covers the block; every line {a.timeline_w} cells",
          (any("more rows not shown" in l for l in tl), all(views.vis(l) == a.timeline_w for l in tl), len(tl)),
          (False, True, h))

# --- TC-1904 re-baseline: measured from the implemented _keys_hint ---
src = (WT / ".dev-flow/2026-12-17-batch-03/incG4/examples/compute_examples.py").read_text(encoding="utf-8")
ns = {"PRESENT_MIN_WIDTH": views.PRESENT_MIN_WIDTH, "views": views}
i = src.index("_HELP_CELLS = "); exec(src[i:src.index("_N2, _N1 =", i)], ns)
i = src.index("_N2, _N1 ="); exec(src[i:src.index("def _shipped_hint", i)], ns)
i = src.index("def _incg4_rows"); exec(src[i:src.index("def _shipped_rows", i)], ns)
def impl_hint(view, w, hidden):
    fake = types.SimpleNamespace(_view=("gantt", "split", "all").index(view), _all=lambda: view == "all")
    return app.PresentScreen._keys_hint(fake, w, hidden, w - 2)
table = {f"{v},{h}": ns["_first_chosen"](impl_hint, v, h, ns["_wordings_from"](ns["_incg4_rows"](v)))
         for v in ("gantt", "split") for h in (0, 1, 3, 10)}
check("hints.narrow_rebaseline.thresholds from the implemented _keys_hint (TC-1904 re-baseline)",
      table, X["hints"]["narrow_rebaseline"]["thresholds"])

# --- TC-6452: hostile stored entries ---
tmp = Path(tempfile.mkdtemp(prefix="g4-hostile-"))
def deep(n):
    v = "x"
    for _ in range(n): v = [v]
    return v
valid = {"id": "ok1", "stage": "s3", "kind": "roadblock", "at": "2026-12-09", "text": "Valid silent roadblock",
         "owner": "maria", "next": "2026-12-15", "stakeholders": [], "parent": None, "task_id": None}
huge = dict(valid, id="huge", text="Z" * 100_000)
hostile = [Project(name="H7", id="h7", extra={"entries": 7}),
           Project(name="Hnone", id="hn", extra={"entries": [None, {"text": 12}]}),
           Project(name="Hdeep", id="hd", extra={"entries": [deep(40), valid]}),
           Project(name="Hhuge", id="hh", extra={"entries": [huge]})]
HB = Board(hostile, [], tmp / "h.json")
lanes = [("Hostil", "sky", HB, "")] + [(n, c, b, s) for n, c, b, s in [("Calidad", "orange", None, "file unreadable")]]
try:
    t, m, n = app.followup_notice_lines(lanes, TODAY, 118); err = None
except Exception as exc:
    t = m = n = None; err = type(exc).__name__
print("   notice:", t, "|", m and m.split("\n"))
check("TC-6452 notice over hostile entries: no raise, the valid silent roadblocks listed", (err, n), (None, 2))
for view_args in (("gantt",), ("split",)):
    for pid in ("h7", "hn", "hd", "hh"):
        try:
            fr = views.render_present(HB, pid, None, TODAY, 118, 30, *view_args, entries=True); err = None
            ok_w = all(views.vis(l) == 118 for l in fr.plain.split("\n"))
        except Exception as exc:
            err, ok_w = type(exc).__name__, False
        check(f"TC-6452 render_present {view_args[0]} {pid}: no raise, every line 118", (err, ok_w), (None, True))
a = views.render_present_all(HB, None, TODAY, 118, 30, entries=True)
hb = [l for l in a.timeline.plain.split("\n") if "ZZZ" in l]
check("TC-6452 the 100,000-char text drawn clipped to the timeline width with `…`",
      (len(hb), hb and hb[0].endswith("…"), hb and views.vis(hb[0]) == a.timeline_w), (1, True, True))

# --- report_deck: no entries map (H's path) leaves the deck byte-identical ---
G = board(FX["DEV"], Path("/tmp/g4impl/g.json"))
lane = ("dev", "Desarrollo", "sky", G)
bs = views.present_deck_boards(lane, "p-portal")
d = report_html.extract(bs, {}, {}, TODAY, project="dev:p-portal")
plain = report_deck.render(d)
d2 = dict(d); d2["entries"] = {"dev:p-portal": views.present_entries_data(bs[0][3], ("p-portal",), TODAY)["p-portal"]}
shown = report_deck.render(d2)
check("deck with entries attached holds deck.section once, between notes and foot",
      (shown.count(X["deck"]["section"]), shown.index(X["deck"]["section"]) < shown.index('<p class="foot">', shown.index('data-project="dev:p-portal"'))), (1, True))
check("deck without `entries` key == deck with the Entries section removed (H/hidden path unchanged)",
      plain == shown.replace(X["deck"]["section"], ""), True)
check("deck without entries holds no entry text / heading (LLR-5737.2)",
      [s for s in ("<h3>Entries</h3>", "El proveedor no entrega la API de pagos", "Kickoff con Acme", "NO FOLLOW-UP", "María escribió") if s in plain], [])
print(f"\nSUMMARY: {sum(R)}/{len(R)} held")
