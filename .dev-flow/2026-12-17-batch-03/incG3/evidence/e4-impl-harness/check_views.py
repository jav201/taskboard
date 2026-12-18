"""Layer-0 example run for incG3's view nodes (throwaway, outside the repo)."""
import sys, json, copy
sys.path.insert(0, "/tmp/g3impl")
import fixture as fx
from pathlib import Path
import os, tempfile

root = Path(os.environ["HOME"])
reg_path = fx.build(root)
fx.freeze()
from taskboard import views, lens, models, entries
from taskboard.models import Board
from taskboard.people import Directory

EX = fx.EX
TODAY = fx.TODAY
base = root / ".taskboard"
people = Directory.load(base / "people.json").people
boards = {}
for bid, name, colour, rel in fx.BOARDS:
    b = Board.load(base / rel)
    b.people = people
    b.marks = {}
    boards[bid] = b
boards["dev"].label = ("Desarrollo", "sky")

def lens_board(tag):
    srcs = [(bid, name, colour, boards[bid], "") for bid, name, colour, _r in fx.BOARDS]
    lb = lens.compose(srcs, "dev", tag)
    lb.people = people
    return lb

SIZES = {"196x62": (196, 59), "194x29": (194, 26), "118x30": (118, 27), "80x24": (80, 21)}

def scope_of(name):
    if name == "project":
        return boards["dev"], "p-portal"
    if name == "board":
        return boards["dev"], None
    if name == "lens_acme":
        return lens_board("acme"), None
    if name == "all":
        return lens_board(None), None
    if name == "retro":
        return lens_board(None), "com:c-q4"

def frame(name, size, sel=None, query=None):
    board, focus = scope_of(name)
    w, h = SIZES[size]
    scope = views._stage_scope(board, focus, False, TODAY)
    lm = {}
    text, rows = views.stage_gantt(board, scope, sel, TODAY, w, h - (2 if query else 0), query, lm)
    return text, rows, scope, lm

def plain_lines(text):
    return [l.rstrip() for l in text.plain.split("\n")]

def split(lines):
    log = next(i for i, l in enumerate(lines) if l.startswith("── LOG"))
    g = lines[3:log]
    while g and g[-1] == "":
        g.pop()
    return g, log

results = []
def check(label, ok, detail=""):
    results.append((label, ok))
    print(("HELD   " if ok else "NOHOLD ") + label + ("" if ok else "  :: " + detail))

# headers
for name in ("project", "board", "lens_acme", "all", "retro"):
    text, rows, scope, _ = frame(name, "196x62")
    head = plain_lines(text)[0]
    exp = EX["headers"][name]
    check(f"headers.{name}.title/right", exp["title"] in head and head.endswith(exp["right"]), head)
    if exp["chip"] and exp["chip"][1] == "lens":
        word, _, rest = exp["chip"][0].partition(" · ")
        check(f"headers.{name}.lens chip", head.startswith(f" {word}  {rest}"), head[:60])

# axes
for name in ("project", "all"):
    for size in SIZES:
        w = SIZES[size][0]
        board, focus = scope_of(name)
        scope = views._stage_scope(board, focus, False, TODAY)
        projs = [views._stage_proj(board, sc, TODAY) for sc in scope.active]
        lw, cw, fw = views.gantt_columns(w)
        ax, marks = views._stage_axis(projs, fw, TODAY)
        e = EX["axes"][name][str(w)]
        check(f"axes.{name}.{w}", (ax.start.isoformat(), ax.k, ax.tc) == (e["start"], e["k"], e["tc"])
              and all(any(m == x for m in marks) for x in e["goal_cells"].values()),
              f"{ax.start} {ax.k} {ax.tc} marks={list(marks)} exp={e}")

# ruler
text, rows, scope, _ = frame("project", "196x62")
pl = plain_lines(text)
check("ruler_project_196", pl[1:3] == EX["ruler_project_196"], "\n" + "\n".join(pl[1:3]) + "\n" + "\n".join(EX["ruler_project_196"]))

# rows / folds / stage_rows / logs / roadblocks / ahead / threads
for name in ("project", "board", "lens_acme", "all", "retro"):
    for size in SIZES:
        text, rows, scope, lm = frame(name, size)
        pl = plain_lines(text)
        g, log_i = split(pl)
        exp_rows = EX["rows"][name][size]
        check(f"rows.{name}.{size}", g == exp_rows,
              "\n".join(f"  got {a!r}\n  exp {b!r}" for a, b in zip(g, exp_rows) if a != b)[:3000]
              + f" len {len(g)} vs {len(exp_rows)}")
        got_map = [[i, list(k)] for i, k in rows.items()]
        check(f"stage_rows.{name}.{size}", got_map == EX["stage_rows"][name][size],
              f"{got_map} vs {EX['stage_rows'][name][size]}")
        w = SIZES[size][0]
        lg = EX["logs"][name][size]
        n = len(lg["rows"])
        got_log = pl[log_i + 1: log_i + 1 + n]
        check(f"logs.{name}.{size}", pl[log_i] == lg["rule"] and got_log == lg["rows"],
              "\n".join(f"  got {a!r}\n  exp {b!r}" for a, b in zip(got_log, lg["rows"]) if a != b)
              + f"\n rule {pl[log_i]!r}")
        # frame width law
        raw = text.plain.split("\n")
        check(f"width.{name}.{size}", all(views.vis(x) == w for x in raw),
              str([views.vis(x) for x in raw if views.vis(x) != w]))
        check(f"legend.{name}.{size}", pl[-1] == EX["legend"][str(w)], pl[-1])
        fo = EX["folds"][name][size]
        check(f"folds.{name}.{size}.total", len(raw) == max(fo["total_rows"], SIZES[size][1])
              and (len(raw) > SIZES[size][1]) == fo["scrolls"], f"{len(raw)} vs {fo}")
        if name != "retro":
            rb = EX["roadblocks"][name][size]
            ri = next(i for i, l in enumerate(pl) if l.startswith("── OPEN ROADBLOCKS"))
            got_rb = pl[ri + 1: ri + 1 + len(rb["rows"])]
            check(f"roadblocks.{name}.{size}.rows", got_rb == rb["rows"],
                  "\n".join(f"  got {a!r}\n  exp {b!r}" for a, b in zip(got_rb, rb["rows"]) if a != b))
            if size == "80x24":
                # deviation: the example rule is 95 cells at 80 columns; LLR-5728.3 wins
                check(f"roadblocks.{name}.{size}.rule (80: right part dropped, width 80)",
                      pl[ri].startswith(rb["rule"].split("  owner")[0] + " ─") and views.vis(text.plain.split("\n")[ri]) == 80, f"{pl[ri]!r}")
            else:
                check(f"roadblocks.{name}.{size}.rule", pl[ri] == rb["rule"], f"{pl[ri]!r}")
            ah = pl[ri + 1 + len(rb["rows"])]
            check(f"ahead.{name}.{size}", ah == EX["ahead"][name][size], f"{ah!r} vs {EX['ahead'][name][size]!r}")
            th = EX["threads"][name][size]["sel_none"]
            if SIZES[size][1] >= 45:
                ti = next((i for i, l in enumerate(pl) if l.startswith("── THREAD")), None)
                got_th = pl[ti: ti + len(th)] if ti is not None else []
                check(f"threads.{name}.{size}.sel_none", got_th == th,
                      "\n".join(f"  got {a!r}\n  exp {b!r}" for a, b in zip(got_th, th) if a != b))
            else:
                check(f"threads.{name}.{size}.absent", not any(l.startswith("── THREAD") for l in pl))

# thread sel_e6
for name in ("project", "all"):
    text, rows, scope, _ = frame(name, "196x62", sel=("entry", "p-portal", "e6"))
    pl = plain_lines(text)
    th = EX["threads"][name]["196x62"]["sel_e6"]
    ti = next(i for i, l in enumerate(pl) if l.startswith("── THREAD"))
    check(f"threads.{name}.196x62.sel_e6", pl[ti: ti + len(th)] == th, str(pl[ti: ti + len(th)]))

# retro
for size, blocks_key in (("194x29", "blocks"), ("196x62", "blocks_196")):
    text, rows, scope, _ = frame("retro", size)
    pl = plain_lines(text)
    ri = next(i for i, l in enumerate(pl) if l.startswith("── RETRO"))
    r = EX["retro"]
    check(f"retro.rule.{size}", size != "196x62" or pl[ri] == r["rule"], pl[ri])
    check(f"retro.facts.{size}", [l.strip() for l in pl[ri + 1: ri + 5]] == r["facts"], str(pl[ri+1:ri+5]))
    check(f"retro.{blocks_key}", pl[ri + 5: ri + 8] == r[blocks_key],
          "\n".join(f"  got {a!r}\n  exp {b!r}" for a, b in zip(pl[ri+5:ri+8], r[blocks_key]) if a != b))
    rbi = next((i for i, l in enumerate(pl) if l.startswith("── THE LOG, READ BACK")), None)
    if size == "196x62":
        check("retro.log_back", pl[rbi + 1: rbi + 13] == r["log_back"],
              "\n".join(f"  got {a!r}\n  exp {b!r}" for a, b in zip(pl[rbi+1:rbi+13], r["log_back"]) if a != b))
    else:
        check("retro.log_back absent 194x29", rbi is None)
    check(f"retro head right {size}", pl[0].endswith("finished · read back"), pl[0])

# all: finished line
text, rows, scope, _ = frame("all", "194x29")
pl = plain_lines(text)
check("finished line all 194x29", "✓ Campaña Q4 · Comercial · finished Nov 27 · F reads its log back" in pl, "")

# selection fold sel s3 at 80
board, focus = scope_of("project")
scope = views._stage_scope(board, focus, False, TODAY)
projs = [views._stage_proj(board, sc, TODAY) for sc in scope.active]
lw, cw, fw = views.gantt_columns(80)
ax, marks = views._stage_axis(projs, fw, TODAY)
geo = (ax.guides(), ax.weekends())
cnt = {str(f): len(views._stage_gantt_rows(projs, board, ax, geo, lw, cw, 80, f, ("stage", "p-portal", "s3"), {}, 3, TODAY)) for f in range(5)}
check("rows_by_fold_sel_s3_80", cnt == EX["rows_by_fold_sel_s3_80"], f"{cnt}")

# search
for name in ("project", "board"):
    board, focus = scope_of(name)
    lm = {}; sr = {}
    t = views.render_view("gantt", board, False, None, TODAY, width=196, height=59, line_map=lm,
                          gantt_focus=focus, search_query="sso", stage_rows=sr)
    pl = plain_lines(t)
    sx = EX["search"][name]
    log_i = next(i for i, l in enumerate(pl) if l.startswith("── LOG"))
    g = pl[5:log_i]
    while g and g[-1] == "": g.pop()
    check(f"search.{name}.rows", g == sx["rows"], "\n".join(g))
    first = min(sr.items())
    check(f"search.{name}.first_selectable", [first[0], list(first[1])] == sx["first_selectable_row"], str(first))
    check(f"search.{name}.height", len(t.plain.split("\n")) == 59, str(len(t.plain.split("\n"))))
    check(f"search.{name}.bar", f"{sx['hits']}/{sx['total']} tasks" in pl[1], pl[1])
board, focus = scope_of("project")
sr = {}
t = views.render_view("gantt", board, False, None, TODAY, width=196, height=59, gantt_focus=focus, search_query="zzqx", stage_rows=sr)
pl = plain_lines(t)
check("search.no_match keeps stage frame", "GANTT · STAGES" in pl[0] and any(l.startswith("── LOG") for l in pl) and len(sr) == EX["search"]["no_match"]["selectable"], str(sr))

# literal
from taskboard.views import _literal_cell, to_text
L = EX["literal"]
check("literal.painted_40", to_text([_literal_cell(L["hostile"], 40)], 1, 40).plain.rstrip() == L["painted_40"])
check("literal.controls", to_text([_literal_cell(L["controls_in"], 40)], 1, 40).plain.rstrip() == L["controls_painted_40"])
check("literal.long", to_text([_literal_cell("a" * 400, 40)], 1, 40).plain.rstrip() == L["long_400_cut_40"])

# no stages -> shipped byte identical
nb = copy.deepcopy(boards["dev"])
for p in nb.projects: p.stages = []
for tk in nb.tasks: tk.stage = None
for size in ("196x62", "118x30"):
    w, h = SIZES[size]
    lm1, lm2, sr = {}, {}, {}
    a = views.render_view("gantt", nb, False, None, TODAY, width=w, height=h, line_map=lm1, stage_rows=sr)
    b = views.render_gantt(nb, False, None, TODAY, w, h, lm2)
    check(f"no-stages byte identical {size}", a.markup == b.markup and lm1 == lm2 and sr == {})
a = views.render_view("gantt", nb, False, None, TODAY, width=196, height=59, search_query="sso")
fb = views.filtered_board(nb, "sso", False)
b = views._apply_search_overlay(views.render_gantt(fb, False, None, TODAY, 196, 57, {}), "sso", len(fb.visible_tasks(False)), len(nb.visible_tasks(False)), 196, nb.people, nb.marks)
check("no-stages with query byte identical", a.markup == b.markup)

print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")
