"""R0b implementer check: draws the real code of THIS worktree and compares it with the oracle
`incR0b/examples/examples.json` (read, never retyped). Run:
  HOME=$(mktemp -d) python check_examples.py <worktree> <oracle examples.json>"""
from __future__ import annotations
import asyncio, json, os, pathlib, sys, tempfile, time, importlib
from datetime import date, timedelta

ROOT = pathlib.Path(sys.argv[1]).resolve()
ORACLE = json.load(open(sys.argv[2], encoding="utf-8"))
HOME = tempfile.mkdtemp(prefix="tb-r0b-check-")
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
import pytest
import taskboard
assert pathlib.Path(taskboard.__file__).resolve().is_relative_to(ROOT)
import plan_view_fixture as pf
MP = pytest.MonkeyPatch(); pf.freeze(MP)
from taskboard import app as app_mod, dates, models, modals, plan_view, tray, views
from rich.cells import cell_len
from rich.text import Text
for m in (models, app_mod, modals):
    for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                    ("grab_clipboard_image", None)):
        if hasattr(m, fn):
            MP.setattr(m, fn, lambda *a, _r=ret, **k: _r)
TODAY = pf.TODAY
RES = []
def check(name, got, want):
    ok = got == want
    RES.append((name, ok))
    print(("HELD     " if ok else "DID NOT HOLD ") + name)
    if not ok:
        print("   got :", repr(got)[:600]); print("   want:", repr(want)[:600])
def glyphs(cells): return "".join(g if g != " " else "." for g, _t in cells)
def screen_text(app):
    import io
    from rich.console import Console
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True, color_system="truecolor",
                  record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True, screen_stack=app._background_screens))
    return [r.rstrip() for r in con.export_text(clear=False).split("\n")[:h]]

# ---- bar units, tasks, board rows, widths -------------------------------------------------
ax = views.gantt_axis(20, TODAY, TODAY, TODAY + timedelta(days=59), TODAY)
for name, c in ORACLE["bar_units"].items():
    if name in ("axis", "sweep", "one_cell_field", "task_units", "today_next_cell"):
        continue
    st = models.Stage(id="x", name="", start=c["start"], end=c["end"], closed=c["closed"])
    check(f"bar_units.{name}", glyphs(views._stage_cells(ax, st, "violet", TODAY, None, "━")), c["r0b"])
    check(f"bar_units.{name}.form_off", glyphs(views._stage_cells(ax, st, "violet", TODAY, None, "━", form=False)), c["r0b_form_off"])
    if name == "overrun_far":
        got = views._stage_cells(ax, st, "violet", TODAY, None, "━")
        check("bar_units.overrun_far.tones", [t for g, t in got if g != " "], c["r0b_tones"])
c = ORACLE["bar_units"]["today_next_cell"]
axt = views.gantt_axis(20, TODAY, TODAY - timedelta(days=30), TODAY + timedelta(days=29), TODAY - timedelta(days=30))
s_t = axt.day(axt.tc - 1)
st = models.Stage(id="x", name="", start=s_t.isoformat(), end=(s_t + timedelta(days=1)).isoformat())
check("bar_units.today_next_cell", glyphs(views._stage_cells(axt, st, "violet", TODAY)), c["r0b"])
one = views.gantt_axis(1, TODAY, TODAY, TODAY + timedelta(days=1), TODAY)
st = models.Stage(id="x", name="", start=TODAY.isoformat(), end=(TODAY + timedelta(days=1)).isoformat())
check("bar_units.one_cell_field", "".join(g for g, _ in views._stage_cells(one, st, "violet")), ORACLE["bar_units"]["one_cell_field"]["r0b"])
# sweep: the shipped drawing is the base's; compare against stage_cells(form=False) for one-cell spans, and count non-one-cell differences vs form=False
import random
rnd = random.Random(5907); same = differ = forms = 0
for _ in range(4000):
    w = rnd.choice([2, 3, 10, 39, 40, 120]); k_days = rnd.choice([10, 30, 60, 200, 700])
    axr = views.gantt_axis(w, TODAY, TODAY, TODAY + timedelta(days=k_days), TODAY)
    s0 = TODAY + timedelta(days=rnd.randint(-40, k_days + 40)); e0 = s0 + timedelta(days=rnd.randint(0, 30))
    c0 = e0 + timedelta(days=rnd.randint(1, 30)) if rnd.random() < 0.3 else None
    st = models.Stage(id="x", name="", start=s0.isoformat(), end=e0.isoformat(), closed=c0.isoformat() if c0 else None)
    if axr.cell(s0) == axr.end_cell(e0) and 0 <= axr.cell(s0) < axr.w and axr.w >= 2:
        forms += 1
    elif views._stage_cells(axr, st, "violet", TODAY) == views._stage_cells(axr, st, "violet", TODAY, form=False):
        same += 1
    else:
        differ += 1
sw = ORACLE["bar_units"]["sweep"]
check("bar_units.sweep", (forms, same, differ), (sw["one_cell_forms"], sw["same_as_shipped"], sw["differ"]))
# sweep vs the BASE drawing: form=False must be the base for every span
import subprocess
for name, spans in {"one_cell_then_next": None}.items(): pass
def compose(spans):
    cells = [(" ", "dim")] * ax.w
    for s, e in spans:
        st = models.Stage(id="x", name="", start=s.isoformat(), end=e.isoformat())
        for x, cell in enumerate(views._stage_cells(ax, st, "violet", TODAY, form=False)):
            if cell[0] != " ": cells[x] = cell
    return glyphs(cells)
d = lambda x, k=0: ax.day(x) + timedelta(days=k)
cases = {"one_cell_then_next": [(d(3), d(6, 2)), (d(7), d(7, 1)), (d(8), d(11, 2))],
         "last_cell_after_stage": [(d(14), d(18, 2)), (d(19), d(19, 1))],
         "two_one_cell_stages": [(d(8), d(8, 1)), (d(9), d(9, 1))]}
for n, sp in cases.items():
    check(f"board_rows.{n}(form=False==shipped)", compose(sp), ORACLE["board_rows"][n]["shipped"])
# task units through line_row are checked in the Plan frames below
for w, o in ORACLE["plan_80x24"]["widths_tiers"].items():
    check(f"plan_widths({w})", list(plan_view.plan_widths(int(w))), o["r0b"])

# ---- Plan frames ---------------------------------------------------------------------------
async def plan_frame(text, size):
    built = pf.build(pathlib.Path(HOME) / ".taskboard")
    app = pf.make_app(built)
    async with app.run_test(size=size) as pilot:
        await pf.boot(pilot, app); await pf.open_plan(pilot, app, draft=text); await pf.idle(pilot)
        return screen_text(app)
def row(frame, needle, start=0):
    return next(l for i, l in enumerate(frame) if i >= start and needle in l)
async def plan_checks():
    P = ORACLE["plan_80x24"]
    import shutil
    for key in ("typed", "deadline", "task"):
        shutil.rmtree(pathlib.Path(HOME) / ".taskboard", ignore_errors=True)
        fr = await plan_frame(P[key]["text"], (80, 24))
        mask = lambda f: [l if "clock" not in l else l for l in f]
        if key == "typed":
            check("plan.typed.lanzamiento", row(fr, "Lanzamiento 2"), P[key]["lanzamiento_after"])
        if key == "deadline":
            check("plan.deadline.row", row(fr, "by mar 26"), P[key]["deadline_row_after"])
            check("plan.deadline.lanzamiento", row(fr, "Lanzamiento 2"), P[key]["lanzamiento_after"])
        if key == "task":
            i = next(i for i, l in enumerate(fr) if "Lanzamiento 2" in l)
            check("plan.task.stage", fr[i], P[key]["stage_after"])
            check("plan.task.task", row(fr, "- Aviso", i), P[key]["task_after"])
        want = P[key]["frame_after"]
        diff = [i for i, (a, b) in enumerate(zip(fr, want)) if a != b]
        check(f"plan.{key}.frame_after: rows differing from oracle (the clock row 0 aside)", [i for i in diff if i != 0], [])
asyncio.run(plan_checks())

# ---- working days ---------------------------------------------------------------------------
default = models.board_calendar(models.Board([], [], pathlib.Path(HOME) / "x.json", None))
cal_add = models.board_calendar(models.Board([], [], pathlib.Path(HOME) / "y.json", {"calendar": {"weekend": [5, 6], "countries": [], "add": ["2026-12-16"]}}))
none_cal = models.board_calendar(models.Board([], [], pathlib.Path(HOME) / "z.json", {"calendar": {"weekend": [5, 6], "countries": []}}))
bad_cal = models.board_calendar(models.Board([], [], pathlib.Path(HOME) / "w.json", {"calendar": "garbage"}))
cals = {"mon_to_fri": none_cal, "fri_to_sat": none_cal, "thu_to_fri": none_cal, "board_holiday": cal_add, "default_mx_us": default, "bad_setting": bad_cal}
for name, cal in cals.items():
    w = ORACLE["wd"][name]
    check(f"wd.{name}", views.silent_wd(w["next"], date.fromisoformat(w["today"]), cal), w["r0b_wd"])
fp = ORACLE["wd"]["far_past"]
best = min((lambda t0: (views.silent_wd(fp["next"], TODAY, default), time.perf_counter() - t0)[1])(time.perf_counter()) for _ in range(3))
check("wd.far_past value", views.silent_wd(fp["next"], TODAY, default), fp["r0b_wd"])
runs = []
for _ in range(2000):
    t0 = time.perf_counter(); views.silent_wd(fp["next"], TODAY, default); runs.append(time.perf_counter() - t0)
runs.sort()
print(f"MEASURE wd.far_past silent_wd(0001-01-02): best-of-3 {best*1000:.4f} ms; over 2000 runs min {runs[0]*1000:.4f} ms median {runs[1000]*1000:.4f} ms p99 {runs[1980]*1000:.4f} ms max {runs[-1]*1000:.4f} ms (budget 1 ms)")
check("wd.far_past under 1 ms (best of 3)", best < 0.001, True)

# ---- the tray -------------------------------------------------------------------------------
import tray_fixture as tf
from taskboard.app import read_board_quiet
def plain(result): return [x.plain if hasattr(x, "plain") else str(x) for x in result[0]]
root = pathlib.Path(HOME) / "tray"
built = tf.write_fixture(root)
def lanes_of():
    out = []
    for name, _f, _p, _t in tf.LAYOUT:
        b, s = read_board_quiet(built["paths"][name]); out.append((name, "sky", b, s))
    return out
lanes = lanes_of(); live = tray.live_groups(lanes, TODAY)
T = ORACLE["tray"]
check("tray.r0b_wd", [r.silent_wd for r in live.silent], T["r0b_wd"])
check("tray.g1_count", len(live.silent), T["g1_count_r0b"])
check("tray.panel_r0b", plain(tray.panel_lines(live, [], 0, 53, TODAY, None)), T["panel_r0b"])
com = next(r for r in live.silent if r.board != lanes[0][0])
com_name = next(n for n, _c, b, _s in lanes if b is not None and str(b.path) == com.path)
day = models.parse_iso(com.next) + timedelta(days=1)
while day.weekday() >= 5: day += timedelta(days=1)
raw = json.loads(built["paths"][com_name].read_text(encoding="utf-8")); raw["settings"]["calendar"]["add"] = [day.isoformat()]
built["paths"][com_name].write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
live2 = tray.live_groups(lanes_of(), TODAY)
check("tray.other_board", {r.text: r.silent_wd for r in live2.silent}, T["other_board"]["r0b_wd"])
E, P_ = tf.FX["E"], tf.FX["P"]; sat = date(2026, 12, 12)
ent = E("s-e1", None, "roadblock", "2026-12-01", "Firma pendiente", "ana", "2026-12-11")
sb, ss = read_board_quiet(tf.write_board(root / "sat.json", [P_("s-p", "Portal", (), (ent,))]))
sl = tray.live_groups([("Sábado", "sky", sb, "")], sat)
check("tray.saturday.in_g1/wd", (len(sl.silent), sl.silent[0].silent_wd), (1, T["saturday"]["r0b_wd"]))
check("tray.saturday.row", next(l for l in plain(tray.panel_lines(sl, [], 0, 53, sat, None)) if "silent" in l), T["saturday"]["row"])
# the tray's silent_wd is arithmetic on the roadblock's own board per row: timing the whole live_groups
t0 = time.perf_counter(); n = 200
for _ in range(n): tray.live_groups(lanes, TODAY)
print(f"MEASURE tray.live_groups over 5 boards ({len(live.silent)} G1 rows): {(time.perf_counter()-t0)/n*1000:.3f} ms per call")

# ---- the stage gantt and the LOG blocks -----------------------------------------------------
import stage_gantt_fixture as sg
S = ORACLE["stage"]; ST = date.fromisoformat(S["today"])
sgb = sg.build(pathlib.Path(HOME) / "sg"); board = models.Board.load(sgb["paths"]["dev"])
scope = views._stage_scope(board, today=ST)
projs = [views._stage_proj(board, sc, ST) for sc in scope.active]
silent = [(sp.project, rb) for sp in projs for rb in sp.opens if rb.silent_days is not None]
project, rb = silent[0]
frames = {}
for w, h in ((80, 21), (120, 27), (196, 59)):
    text, _ = views.stage_gantt(board, scope, ("entry", project.id, rb.entry.id), ST, w, h)
    frames[f"{w}x{h}"] = text.plain.split("\n")
for k in frames:
    check(f"stage.frame {k} equals oracle frames_after", frames[k], S["frames_after"][k])
check("stage.log_block_after", {str(w): Text.from_markup(views.present_entry_row(project, rb.entry, ST, w)).plain for w in (80, 196)}, S["log_block_after"])
deck = views.present_entries_data(board, [project.id], ST)[project.id]
check("stage.deck_after", next(r for r in deck if rb.entry.text in r), S["deck_after"])
for n, v in S["narrow_cell"].items():
    check(f"stage.narrow_cell.{n}", views.fit(v["word"], 21), v["r0b_cell_21"])

# ---- the help -------------------------------------------------------------------------------
async def help_checks():
    import shutil
    for key, size in (("4", (80, 24)), ("3", (80, 24)), ("1", (80, 24)), ("6", (80, 24)), ("4", (196, 62)), ("3", (196, 62)), ("4", (194, 29)), ("3", (118, 30))):
        shutil.rmtree(pathlib.Path(HOME) / ".taskboard", ignore_errors=True)
        built = pf.build(pathlib.Path(HOME) / ".taskboard"); app = pf.make_app(built)
        async with app.run_test(size=size) as pilot:
            await pf.boot(pilot, app, key); await pf.press(pilot, "question_mark"); await pf.settle(pilot, 3)
            scr = app.screen; assert type(scr).__name__ == "HelpModal"
            frame = screen_text(app)
            nm = f"{app.view_mode}@{size[0]}x{size[1]}"; o = ORACLE["help"][nm]["r0b"]
            cols = scr.query_one("#help-cols")
            check(f"help.{nm}.stacked", cols.has_class("stacked"), o["stacked"])
            lines = [w for w in scr.query("_HelpLine") if w.parent.id == "help-right"]
            painted = [str(w.render().plain) for w in lines]
            check(f"help.{nm}.legend no cut where whole", [p for p, f in zip(painted, o["legend"]) if p != f and cell_len(f) <= o["width"]], [])
            if o["stacked"]:
                right, left = scr.query_one("#help-right"), scr.query_one("#help-left")
                ex = next(w for w in scr.query("Label") if "Example" in str(w.render()))
                keys_t = scr.query_one("#help-keys-title")
                check(f"help.{nm}.order Legend/Example above Usage above Keys",
                      right.region.y < ex.region.y < left.region.y < keys_t.region.y, True)
            ml = scr.query_one("#help-meaning").size.height if scr.query("#help-meaning") else 0
            check(f"help.{nm}.meaning rows", ml, len(o["meaning_rows"]))
            if nm == "kanban@80x24" or nm == "gantt@80x24":
                print("\n".join(frame))
asyncio.run(help_checks())
bad = [n for n, ok in RES if not ok]
print(f"\nSUMMARY: {len(RES)-len(bad)} held, {len(bad)} did not hold", bad)
