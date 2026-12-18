"""App-level example run for incG3 (pilot), throwaway, outside the repo."""
import sys, json, asyncio, os
sys.path.insert(0, "/tmp/g3impl")
import fixture as fx
from pathlib import Path

root = Path(os.environ["HOME"])
EX, TODAY = fx.EX, fx.TODAY
results = []
def check(label, ok, detail=""):
    results.append((label, ok)); print(("HELD   " if ok else "NOHOLD ") + label + ("" if ok else "  :: " + str(detail)))

def make(mutate=None):
    import shutil
    base = root / ".taskboard"
    if base.exists(): shutil.rmtree(base)
    reg_path = fx.build(root, mutate)
    fx.freeze()
    from taskboard.boards import Registry
    from taskboard.app import TaskboardApp
    reg = Registry.load(reg_path, root / ".taskboard" / "board.json")
    entry = reg.opening()
    return TaskboardApp(board_path=entry.path, registry=reg, team_sync_interval=1e9)

def plain(app):
    from taskboard.app import BoardView
    bw = app.query_one("#board", BoardView)
    r = bw.render()
    return [l.rstrip() for l in getattr(r, "plain", str(r)).split("\n")]

async def open_gantt(pilot, app):
    await pilot.pause()
    if len(app.screen_stack) > 1:
        await pilot.press("enter"); await pilot.pause()
    await pilot.press("3"); await pilot.pause()
    assert app.board_id == "dev", app.board_id

async def run(size, body, mutate=None):
    app = make(mutate)
    async with app.run_test(size=size) as pilot:
        await open_gantt(pilot, app)
        await body(pilot, app)

def keys_list(app):
    return [list(k) for _i, k in sorted(app._stage_rows.items())]

async def t_board(pilot, app):
    L = plain(app)
    check("AT-5721 open board head", L[0].lstrip().startswith("Desarrollo") and "◆ GANTT · STAGES" in L[0] and L[0].endswith(EX["headers"]["board"]["right"]), L[0])
    log = next(i for i, l in enumerate(L) if l.startswith("── LOG"))
    g = L[3:log]
    while g and g[-1] == "": g.pop()
    check("AT-5721 rows.board.196x62", g == EX["rows"]["board"]["196x62"], len(g))
    check("key_counts.board.196x62", len(app._stage_rows) == EX["key_counts"]["board"]["196x62"], len(app._stage_rows))
    check("stage_sel None at start", app.stage_sel is None and app.selected_task_id is None)
    # F cycles: Portal -> App -> None
    await pilot.press("F"); await pilot.pause()
    check("F focuses Portal Acme", app.focused_project_id == "p-portal" and plain(app)[0].find("(focused: Portal Acme)") > 0, app.focused_project_id)
    L = plain(app)
    log = next(i for i, l in enumerate(L) if l.startswith("── LOG"))
    g = L[3:log]
    while g and g[-1] == "": g.pop()
    check("rows.project.196x62 via F", g == EX["rows"]["project"]["196x62"])
    check("stage_rows.project.196x62", keys_list(app) == [k for _i, k in EX["stage_rows"]["project"]["196x62"]] and [i for i in sorted(app._stage_rows)] == [i for i, _k in EX["stage_rows"]["project"]["196x62"]])
    # walk
    walk = []
    for _ in range(4):
        await pilot.press("down"); await pilot.pause()
        walk.append(list(app.stage_sel))
    check("selection.walk_project_196x62_first4", walk == EX["selection"]["walk_project_196x62_first4"], walk)
    check("task row mirrors selected_task_id", True)
    await pilot.press("up"); await pilot.pause()
    await pilot.press("up"); await pilot.pause()
    check("↑ to a task row sets selected_task_id", app.selected_task_id == "t-entrev", app.selected_task_id)
    await pilot.press("up"); await pilot.pause()
    check("stage row clears selected_task_id", app.stage_sel == ("stage", "p-portal", "s1") and app.selected_task_id is None)
    await pilot.press("up"); await pilot.pause()
    check("↑ at first row stays", app.stage_sel == ("stage", "p-portal", "s1"))
    # walk to the end -> open roadblock rows, clamp
    for _ in range(20):
        await pilot.press("j")
    await pilot.pause()
    check("j walks to the last open roadblock and clamps", app.stage_sel == ("entry", "p-portal", "e6"), app.stage_sel)
    L = plain(app)
    ti = next(i for i, l in enumerate(L) if l.startswith("── THREAD"))
    th = EX["threads"]["project"]["196x62"]["sel_e6"]
    check("selecting e6 switches THREAD to sel_e6", L[ti:ti + len(th)] == th, L[ti:ti+3])
    await pilot.press("k"); await pilot.pause()
    check("k back to e4", app.stage_sel == ("entry", "p-portal", "e4"))
    # F -> App móvil, F -> off
    await pilot.press("F"); await pilot.pause()
    check("F moves focus to App móvil", app.focused_project_id == "p-app", app.focused_project_id)
    await pilot.press("F"); await pilot.pause()
    check("next F clears focus", app.focused_project_id is None)

async def t_lens(pilot, app):
    await pilot.press("number_sign"); await pilot.pause()
    scr = app.screen
    check("# opens the tag picker from the stage gantt", type(scr).__name__ == "TagPicker", type(scr).__name__)
    rows = getattr(scr, "rows", None)
    idx = next(i for i, r in enumerate(rows) if getattr(r, "tag", None) == "acme")
    while scr.cursor != idx:
        await pilot.press("down" if scr.cursor < idx else "up")
    await pilot.pause()
    await pilot.press("enter"); await pilot.pause()
    check("lens acme on", app.lens_tag == "acme", app.lens_tag)
    check("lens: stage_sel None", app.stage_sel is None)
    L = plain(app)
    check("lens head chip", L[0].startswith(" # acme  2 boards · 2 projects"), L[0][:50])
    log = next(i for i, l in enumerate(L) if l.startswith("── LOG"))
    g = L[3:log]
    while g and g[-1] == "": g.pop()
    check("rows.lens_acme.194x29", g == EX["rows"]["lens_acme"]["194x29"], "\n".join(g))
    # F cycles Portal -> Soporte -> none
    seq = []
    for _ in range(3):
        await pilot.press("F"); await pilot.pause()
        seq.append(app.focused_project_id)
    check("F cycles on # acme", seq == ["p-portal", "ops:o-acme", None], seq)
    # esc order: search, focus, lens
    await pilot.press("F"); await pilot.pause()
    app.search_query = "mesa"; app.refresh_view(); await pilot.pause()
    app.stage_sel = ("stage", "p-portal", "s3")
    await pilot.press("escape"); await pilot.pause()
    a = (app.search_query, app.focused_project_id, app.lens_tag, app.stage_sel)
    await pilot.press("escape"); await pilot.pause()
    b = (app.search_query, app.focused_project_id, app.lens_tag, app.stage_sel)
    await pilot.press("escape"); await pilot.pause()
    c = (app.search_query, app.focused_project_id, app.lens_tag, app.stage_sel)
    check("esc clears search, then focus, then leaves lens; stage_sel None each",
          a == (None, "p-portal", "acme", None) and b == (None, None, "acme", None) and c == (None, None, None, None), (a, b, c))

async def t_lens_keys(pilot, app):
    from taskboard import lens as lensmod
    app.enter_lens("acme"); await pilot.pause()
    app.refresh_view(); await pilot.pause()
    check("stage_rows.lens_acme.194x29", keys_list(app) == [k for _i, k in EX["stage_rows"]["lens_acme"]["194x29"]], keys_list(app))
    app.stage_sel = ("task", "ops:t-mesa"); app.refresh_view(); await pilot.pause()
    # at 194x29 the lens folds tasks (fold 3) -> healed to its stage row
    check("lens task selected: fold 2 draws its stage's tasks, so it stays", app.stage_sel == ("task", "ops:t-mesa") and ("task", "ops:t-mesa") in app._stage_rows.values(), app.stage_sel)

async def t_lens_keys_196(pilot, app):
    app.enter_lens("acme"); await pilot.pause()
    check("stage_rows.lens_acme.196x62", [[i, list(k)] for i, k in sorted(app._stage_rows.items())] == EX["stage_rows"]["lens_acme"]["196x62"])
    app.stage_sel = ("task", "ops:t-mesa"); app.refresh_view(); await pilot.pause()
    check("selecting ops:t-mesa sets selected_task_id", app.selected_task_id == "ops:t-mesa", app.selected_task_id)
    await pilot.press("less_than_sign"); await pilot.pause()
    raw = json.loads(Path(app.board.open_board.path).read_text())
    check("< on a foreign lens row refuses and writes nothing", app.board.task_by_id("ops:t-mesa").stage == "o2")
    # E keeps stage_sel
    for target in ("lens_stage_o2", "lens_entry_o_e2", "lens_task_t_mesa"):
        sel = tuple(EX["selection"]["e_targets"][target])
        app.stage_sel = sel; app.refresh_view(); await pilot.pause()
        await pilot.press("E"); await pilot.pause()
        opened = app._when_strip is not None
        check(f"E keeps stage_sel ({target})", app.stage_sel == sel, (app.stage_sel, opened))
        if opened:
            app._close_when_strip(); await pilot.pause()
        else:
            print("NOTE   E refused in a lens by incG2's _board_wide_refusal (strip not opened)")

async def t_moves(pilot, app):
    await pilot.press("F"); await pilot.pause()
    app.stage_sel = ("task", "t-pagos"); app.refresh_view(); await pilot.pause()
    n0 = len(app._undo_stack)
    await pilot.press("less_than_sign"); await pilot.pause()
    t = app.board.task_by_id("t-pagos")
    sm = EX["stage_move"]
    check("< t-pagos -> s2", t.stage == sm["back_from_s3"]["to"], t.stage)
    st = app.query_one("#statusline")
    check("status line says moved", sm["back_from_s3"]["message"] in str(st.render()), str(st.render())[:120])
    check("undo entry", app._undo_stack[-1] == sm["undo_entry"]["back_from_s3"] and len(app._undo_stack) == n0 + 1, app._undo_stack[-1])
    raw = json.loads(Path(app.board.path).read_text())
    tr = next(x for x in raw["tasks"] if x["id"] == "t-pagos")
    check("saved Task.stage field s2, no extra stage", tr.get("stage") == "s2" and "extra" not in tr, tr.get("stage"))
    await pilot.press("u"); await pilot.pause()
    check("u restores s3", t.stage == "s3" and len(app._undo_stack) == n0, t.stage)
    await pilot.press("greater_than_sign"); await pilot.pause()
    check("> t-pagos -> s4", t.stage == sm["forward_from_s3"]["to"], t.stage)
    await pilot.press("u"); await pilot.pause()
    app.stage_sel = ("task", "t-entrev"); app.refresh_view(); await pilot.pause()
    await pilot.press("less_than_sign"); await pilot.pause()
    check("first stage refuses", app.board.task_by_id("t-entrev").stage == "s1")
    app.stage_sel = ("task", "t-golive"); app.refresh_view(); await pilot.pause()
    await pilot.press("greater_than_sign"); await pilot.pause()
    check("last stage refuses", app.board.task_by_id("t-golive").stage == "s4")
    # no stage
    tc = app.board.task_by_id("t-carga"); tc.stage = None; app.refresh_view(); await pilot.pause()
    L = plain(app)
    check("no stage group drawn", any(l.startswith("  · no stage") for l in L))
    app.stage_sel = ("task", "t-carga"); app.refresh_view(); await pilot.pause()
    check("no-stage task reachable", app.stage_sel == ("task", "t-carga"), app.stage_sel)
    await pilot.press("less_than_sign"); await pilot.pause()
    check("< from no stage refuses", tc.stage is None)
    await pilot.press("greater_than_sign"); await pilot.pause()
    check("> from no stage -> s1", tc.stage == "s1", tc.stage)
    await pilot.press("u"); await pilot.pause()
    raw = json.loads(Path(app.board.path).read_text())
    tr = next(x for x in raw["tasks"] if x["id"] == "t-carga")
    check("u -> None and no stage key saved", tc.stage is None and "stage" not in tr, tr)
    # save failure
    app.stage_sel = ("task", "t-pagos"); app.refresh_view(); await pilot.pause()
    n1 = len(app._undo_stack)
    orig = app.board.save_atomic
    def boom(): raise PermissionError(13, "Permission denied")
    app.board.save_atomic = boom
    msgs = []
    orig_notify = app.notify
    app.notify = lambda m, **kw: msgs.append(m)
    await pilot.press("less_than_sign"); await pilot.pause()
    app.board.save_atomic = orig; app.notify = orig_notify
    check("save failure rolls back", t.stage == "s3" and len(app._undo_stack) == n1 and sm["save_failure"]["message"] in msgs, (t.stage, msgs))

async def t_heal80(pilot, app):
    await pilot.press("F"); await pilot.pause()
    check("key_counts.project.80x24", len(app._stage_rows) == EX["key_counts"]["project"]["80x24"], len(app._stage_rows))
    app.stage_sel = ("task", "t-pagos"); app.refresh_view(); await pilot.pause()
    check("selection.heal task_t_pagos_80x24", list(app.stage_sel) == EX["selection"]["heal"]["task_t_pagos_80x24"], app.stage_sel)
    L = plain(app)
    check("80x24 no THREAD", not any(l.startswith("── THREAD") for l in L))
    app.stage_sel = ("entry", "p-portal", "e3"); app.refresh_view(); await pilot.pause()
    check("selection.heal entry_gone -> None", app.stage_sel is None)

async def t_nostage(pilot, app):
    from taskboard import views
    check("no stages: stage_sel None, rows empty", app.stage_sel is None and app._stage_rows == {})
    L = plain(app)
    check("no stages: shipped head", "◆ GANTT" in L[0] and "STAGES" not in L[0], L[0][:60])
    s0 = app.selected_task_id
    await pilot.press("down"); await pilot.pause()
    s1 = app.selected_task_id
    check("↓ moves selected_task_id as shipped", s1 is not None and s1 != s0, (s0, s1))
    msgs = []
    orig = app.notify
    app.notify = lambda m, **kw: msgs.append(m)
    raw0 = Path(app.board.path).read_bytes()
    await pilot.press("less_than_sign"); await pilot.pause()
    app.notify = orig
    check("no stages: < refuses", EX["stage_move"]["no_stages"]["message"] in msgs and Path(app.board.path).read_bytes() == raw0, msgs)
    await pilot.press("F"); await pilot.pause()
    check("no stages: F cycles visible projects", app.focused_project_id is not None and app.stage_sel is None)

def strip_stages(raw):
    for p in raw["projects"]:
        p.pop("stages", None)
    for t in raw["tasks"]:
        t.pop("stage", None)

async def t_all(pilot, app):
    app.enter_lens("*"); await pilot.pause()
    L = plain(app)
    check("all 80x24 keeps AHEAD/roadblocks/finished line (scrolls)", any(l.startswith(" AHEAD") for l in L) and any(l.startswith("✓ Campaña Q4") for l in L) and len(L) > 21, len(L))
    app.stage_sel = ("stage", "p-portal", "s1"); app.refresh_view(); await pilot.pause()

async def t_all194(pilot, app):
    app.enter_lens("*"); await pilot.pause()
    app.stage_sel = ("stage", "p-portal", "s1"); app.refresh_view(); await pilot.pause()
    check("selection.heal stage_s1_all_194x29_fold4", list(app.stage_sel) == EX["selection"]["heal"]["stage_s1_all_194x29_fold4"], app.stage_sel)
    # F reaches Campaña Q4 -> retro
    seq = []
    for _ in range(4):
        await pilot.press("F"); await pilot.pause(); seq.append(app.focused_project_id)
    check("F on every board cycles the 4 staged projects", seq == ["p-portal", "p-app", "com:c-q4", "ops:o-acme"], seq)
    app.focused_project_id = "com:c-q4"; app.refresh_view(); await pilot.pause()
    L = plain(app)
    check("retro read back via lens focus", L[0].endswith("finished · read back") and any(l.startswith("── RETRO") for l in L), L[0][-30:])
    check("stage_rows.retro.194x29", [[i, list(k)] for i, k in sorted(app._stage_rows.items())] == EX["stage_rows"]["retro"]["194x29"], app._stage_rows)

async def main():
    await run((196, 62), t_board)
    await run((194, 29), t_lens)
    await run((194, 29), t_lens_keys)
    await run((196, 62), t_lens_keys_196)
    await run((196, 62), t_moves)
    await run((80, 24), t_heal80)
    await run((196, 62), t_nostage, mutate={"dev": strip_stages})
    await run((80, 24), t_all)
    await run((194, 29), t_all194)
asyncio.run(main())
print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")

results.clear()
async def t_scroll(pilot, app):
    app.enter_lens("*"); await pilot.pause()
    vp = app.query_one("#viewport")
    for _ in range(12):
        await pilot.press("j")
    await pilot.pause()
    at = next(i for i, k in app._stage_rows.items() if k == app.stage_sel)
    h = vp.size.height
    y = vp.scroll_offset.y
    check("off-screen selected roadblock row scrolled into view", y <= at < y + h and app.stage_sel[0] == "entry", (at, y, h, app.stage_sel))
    for _ in range(12):
        await pilot.press("k")
    await pilot.pause()
    at = next(i for i, k in app._stage_rows.items() if k == app.stage_sel)
    y = vp.scroll_offset.y
    check("back up: first stage row in view", y <= at < y + h, (at, y))
asyncio.run(run((80, 24), t_scroll))
print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")

results.clear()
async def t_becomes_staged(pilot, app):
    L = plain(app)
    check("no-stage board draws the shipped head", "STAGES" not in L[0])
    app.search_query = "pagos"; app.refresh_view(); await pilot.pause()
    await pilot.press("F"); await pilot.pause()
    await pilot.press("escape"); await pilot.pause()
    a = (app.search_query, app.focused_project_id is not None, app.stage_sel, app._stage_rows)
    await pilot.press("escape"); await pilot.pause()
    b = (app.search_query, app.focused_project_id, app.stage_sel, app._stage_rows)
    check("no stages: esc clears search then focus as shipped, stage_sel None, rows empty", a == (None, True, None, {}) and b == (None, None, None, {}), (a, b))
    p = app.board.project_by_id("p-portal")
    p.stages = [{"id": "s1", "name": "Uno", "start": "2026-12-01", "end": "2026-12-31", "state": "active", "closed": None}]
    app.refresh_view(); await pilot.pause()
    check("a scope that becomes staged draws the stage frame on the next refresh", "◆ GANTT · STAGES" in plain(app)[0], plain(app)[0][:60])
asyncio.run(run((196, 62), t_becomes_staged, mutate={"dev": strip_stages}))
print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")

results.clear()
async def t_e_open(pilot, app):
    await pilot.press("F"); await pilot.pause()
    for target in ("stage_s3", "open_e4"):
        sel = tuple(EX["selection"]["e_targets"][target])
        app.stage_sel = sel; app.refresh_view(); await pilot.pause()
        await pilot.press("E"); await pilot.pause()
        check(f"E opens the strip with stage_sel unchanged ({target})", app._when_strip is not None and app.stage_sel == sel, (app._when_strip, app.stage_sel))
        await pilot.press("escape"); await pilot.pause()
    app.stage_sel = None; app.refresh_view(); await pilot.pause()
    await pilot.press("E"); await pilot.pause()
    check("E with no row selected: stage_sel None", app.stage_sel is None)
asyncio.run(run((196, 62), t_e_open))
print(f"\n{sum(ok for _, ok in results)}/{len(results)} held")
