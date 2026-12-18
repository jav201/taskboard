"""Dump presentation frames (plain + spans) for Fixture G/P with entries hidden,
and with entries shown on a board WITHOUT entries — run once against the base tree
(HEAD, shipped) and once against the worktree; the caller diffs the two dumps."""
import json, sys, pickle
sys.dont_write_bytecode = True
pkg_root = sys.argv[1]; mode = sys.argv[2]; out = sys.argv[3]
sys.path.insert(0, pkg_root)
sys.path.insert(1, "/home/javierg/github/taskboard-wt/g4-impl/.dev-flow/2026-12-17-batch-03/incG4/evidence/e4-impl-harness")
import taskboard
assert taskboard.__file__.startswith(pkg_root), taskboard.__file__
print("taskboard.__file__ =", taskboard.__file__)
from fx import FX, TODAY, board
from taskboard import views
from pathlib import Path
G = board(FX["DEV"], Path("/tmp/g4impl/g.json"))
P = board(FX["SMALL_BOARD"], Path("/tmp/g4impl/p.json"))
kw = {"entries": False} if mode == "hidden" else {}     # "base", "hidden", "noent-base", "noent-shown"
if mode.startswith("noent"):                    # the same boards with no entries; shown (default)
    for b_ in (G, P):
        for p_ in b_.projects:
            p_.extra.pop("entries", None)
def dump(t):
    return (t.plain, [(s.start, s.end, str(s.style)) for s in t.spans])
res = {}
for (w, h) in ((196, 62), (118, 30), (80, 24), (118, 8)):
    for view in ("gantt", "split"):
        for cur in (None, "t-p-portal", "t2-p-portal"):
            res[f"G {view} {w}x{h} {cur}"] = dump(views.render_present(G, "p-portal", cur, TODAY, w, h, view, 0, **kw))
            res[f"G {view} {w}x{h} {cur} scroll1"] = dump(views.render_present(G, "p-portal", cur, TODAY, w, h, view, 1, **kw))
    for cur in (None, ("proj", "sp1"), ("task", "t-sp2")):
        a = views.render_present_all(P, cur, TODAY, w, h, **kw)
        res[f"P all {w}x{h} {cur}"] = (dump(a.frame), dump(a.timeline), a.stops, a.cursor)
        a = views.render_present_all(G, cur, TODAY, w, h, **kw)
        res[f"G all {w}x{h} {cur}"] = (dump(a.frame), dump(a.timeline), a.stops, a.cursor)
pickle.dump(res, open(out, "wb"))
print(len(res), "frames")
