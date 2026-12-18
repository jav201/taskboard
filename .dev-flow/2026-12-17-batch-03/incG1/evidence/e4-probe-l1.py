"""incG1 E4 pilot examples probe (TaskboardApp.run_test, frozen TODAY)."""
import asyncio, dataclasses, json, os, re, sys, tempfile
from datetime import date
from pathlib import Path
os.environ["HOME"] = tempfile.mkdtemp(prefix="g1-l1-")
ROOT = Path(sys.argv[1]); sys.path.insert(0, str(ROOT))
from rich.text import Text
from textual import events
from textual.widgets import Button, Input, Label, OptionList, Select
from taskboard import app as app_module, models, views, modals
from taskboard.app import TaskboardApp
from taskboard.models import Board, Project, Task, project_stages, task_stage
EX = json.loads((ROOT / ".dev-flow/2026-12-17-batch-03/incG1/examples/examples.json").read_text())
TODAY = date(2026, 12, 17)
class _Today(date):
    @classmethod
    def today(cls): return TODAY
for mod in (app_module, models, views, modals):
    mod.date = _Today
PORTAL = EX["stored_shape"]["with_stages"]["stages"]
res = []
def check(tag, got, want):
    ok = got == want; res.append(ok)
    print(("HELD " if ok else "FAIL ") + tag + ("" if ok else f"  got={got!r} want={want!r}"))
def make_board(path, stages=PORTAL, extra_projects=()):
    b = Board([Project("Portal", id="p1", stages=stages), *extra_projects],
              [Task("t1", project_id="p1", id="t1", stage="s2"), Task("t2", project_id="p1", id="t2", stage="s3"),
               Task("t3", project_id="p1", id="t3", stage="s9"), Task("t4", project_id="p1", id="t4")],
              path)
    b.save(); return path
async def settle(p, n=3):
    for _ in range(n): await p.pause()
async def post_key(pilot, key, char):
    ev = events.Key(key, char); ev.set_sender(pilot.app); pilot.app._driver.send_message(ev)
    await settle(pilot, 2)
async def typ(pilot, text):
    for ch in text: await pilot.press("space" if ch == " " else ch)
    await pilot.pause()
async def open_edit(pilot, app):
    if type(app.screen).__name__ == "BoardsHome":
        await pilot.press("escape"); await settle(pilot)
    await pilot.press("P"); await settle(pilot)
    app.screen.query_one("#proj-list", OptionList).highlighted = 0
    await pilot.pause(); await pilot.press("e"); await settle(pilot)
    assert type(app.screen).__name__ == "ProjectModal", type(app.screen).__name__
    return app.screen
async def open_new(pilot, app):
    if type(app.screen).__name__ == "BoardsHome":
        await pilot.press("escape"); await settle(pilot)
    await pilot.press("p"); await settle(pilot)
    assert type(app.screen).__name__ == "ProjectModal"
    return app.screen
def rows(s): 
    ol = s.query_one("#f-stages", OptionList)
    return [ol.get_option_at_index(i).prompt for i in range(ol.option_count)]
def plain_rows(s): return [r.plain if isinstance(r, Text) else str(r) for r in rows(s)]
def fields(s): return {"name": s.query_one("#f-stage-name", Input).value, "start": s.query_one("#f-stage-start", Input).value,
                       "end": s.query_one("#f-stage-end", Input).value, "state": s.query_one("#f-stage-state", Select).value}
def hl(s): return s.query_one("#f-stages", OptionList).highlighted
def notes(app): return [str(n.message) for n in app._notifications]
def newapp(path): return TaskboardApp(board_path=str(path), team_sync_interval=1e9)

async def t_prefill_and_layout(tmp, size):
    path = make_board(tmp / f"b-{size[0]}.json"); app = newapp(path)
    async with app.run_test(size=size) as pilot:
        s = await open_edit(pilot, app)
        P = EX["form"]["prefill"]
        tag = f"@{size[0]}x{size[1]}"
        check(f"prefill.rows {tag}", plain_rows(s), P["rows"])
        check(f"prefill.highlight {tag}", hl(s), P["highlighted"])
        check(f"prefill.fields {tag}", fields(s), P["fields"])
        lab = s.query_one("#f-stages-label", Label).content
        check(f"label text {tag}", lab.plain if hasattr(lab, 'plain') else str(lab), EX["stage_label"])
        check(f"placeholders {tag}", {k: s.query_one(f"#f-stage-{k}", Input).placeholder for k in ("name", "start", "end")}, P["placeholders"])
        sel = s.query_one("#f-stage-state", Select)
        check(f"state options {tag}", [v for _, v in sel._options], P["state_options"])
        grid = s.query_one(".modal-grid")
        check(f"none inside .modal-grid {tag}", [w for w in ("#f-stages-label", "#f-stages", "#f-stage-name", "#f-stage-start", "#f-stage-end", "#f-stage-state") if grid.query(w)], [])
        check(f"buttons {tag}", sorted(b.id for b in s.query(Button)), sorted(["save", "cancel", "cal-f-start", "cal-f-due"]))
        check(f"box width {tag}", s.query_one("#modal-box").outer_size.width, EX["project_box_width"])
        check(f"grid heights {tag}", [c.outer_size.height for c in grid.children], EX["grid_heights"])
        keys = s.query_one(".modal-keys", Label).content
        check(f"key line {tag}", keys.plain if hasattr(keys, "plain") else str(keys), EX["project_key_line"])
        check(f"label width fits {tag}", s.query_one("#f-stages-label").content_region.width >= EX["stage_label_width"], True)
        # tab order: f-date-links -> f-stages before save
        s.query_one("#f-date-links").focus(); await pilot.pause()
        await pilot.press("tab"); await pilot.pause()
        check(f"tab f-date-links -> f-stages {tag}", app.focused.id, "f-stages")
        order = []
        for _ in range(6):
            await pilot.press("tab"); await pilot.pause(); order.append(app.focused.id)
        check(f"tab order after f-stages {tag}", order, ["f-stage-name", "f-stage-start", "f-stage-end", "f-stage-state", "save", "cancel"])

async def t_editor(tmp):
    path = make_board(tmp / "b-ed.json"); app = newapp(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        s = await open_edit(pilot, app)
        before = path.read_bytes()
        s.query_one("#f-stages").focus(); await pilot.pause()
        await pilot.press("down"); await settle(pilot)
        check("LLR-5704.3 row1 fields", fields(s), {"name": "Diseño", "start": "2026-11-30", "end": "2026-12-11", "state": "active"})
        nm = s.query_one("#f-stage-name", Input); nm.focus(); await pilot.pause()
        await typ(pilot, "Diseño 2")   # focus selects the field's text (Textual's Input), typing replaces it
        check("LLR-5704.3 row text follows", plain_rows(s)[1], "Diseño 2")
        check("LLR-5704.3 board bytes unchanged", path.read_bytes(), before)
        s.query_one("#f-stages").focus(); await pilot.pause()
        await pilot.press("up"); await settle(pilot)
        check("back to row 0 fields", fields(s)["name"], "Descubrimiento")
        await pilot.press("down"); await settle(pilot)
        check("row 1 keeps typed name", fields(s)["name"], "Diseño 2")
        # alt+n as the terminal delivers it, from the name field
        nm.focus(); await pilot.pause()
        await post_key(pilot, "alt+n", "n")
        check("alt+n rows", len(plain_rows(s)), 4)
        check("alt+n highlight", hl(s), 3)
        check("alt+n row text", plain_rows(s)[3], EX["form"]["add_draft"]["row"])
        check("alt+n fields", fields(s), {k: EX["form"]["add_draft"][k] for k in ("name", "start", "end", "state")})
        check("alt+n focus", app.focused.id, "f-stage-name")
        nid = s._stages[3]["id"]
        check("alt+n new id pattern", bool(re.fullmatch(EX["new_id"]["pattern"], nid)) and nid not in ("s1", "s2", "s3"), True)
        await pilot.press("n"); await pilot.press("x"); await pilot.pause()
        check("n/x typed in #f-stage-name stay text", (nm.value, len(plain_rows(s))), ("nx", 4))
        check("row text follows typed name", plain_rows(s)[3], "nx")
        for fid in ("f-stage-start", "f-stage-end", "f-name"):
            w = s.query_one(f"#{fid}", Input); old = w.value; w.focus(); w.cursor_position = len(old); await pilot.pause()
            await pilot.press("n"); await pilot.press("x"); await pilot.pause()
            check(f"n/x typed in #{fid} stay text", (w.value.endswith("nx"), len(plain_rows(s))), (True, 4))
            w.value = old; await pilot.pause()
        # n / x with the list focused
        s.query_one("#f-stages").focus(); await pilot.pause()
        await pilot.press("n"); await settle(pilot)
        check("n in list adds", len(plain_rows(s)), 5)
        s.query_one("#f-stages").focus(); await pilot.pause()
        await pilot.press("x"); await settle(pilot)
        check("x in list deletes", len(plain_rows(s)), 4)
        # E3-G1-9: n/x with focus on #f-color and on #save change nothing
        for fid in ("f-color", "save"):
            s.query_one(f"#{fid}").focus(); await pilot.pause()
            n0 = [d["id"] for d in s._stages]
            await pilot.press("n"); await pilot.press("x"); await settle(pilot)
            check(f"n/x with focus on #{fid} no stage change", ([d["id"] for d in s._stages], type(app.screen).__name__), (n0, "ProjectModal"))
        check("board bytes unchanged through edits", path.read_bytes(), before)
        await pilot.press("escape"); await settle(pilot)

async def t_delete(tmp):
    path = make_board(tmp / "b-del.json"); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app); before = path.read_bytes()
        s.query_one("#f-stages").focus(); await pilot.pause()
        await pilot.press("down"); await settle(pilot)
        await post_key(pilot, "alt+x", "x")
        check("alt+x rows", plain_rows(s), ["Descubrimiento", "Integración"])
        check("alt+x highlight", hl(s), 1)
        check("alt+x fields", fields(s), {"name": "Integración", "start": "2026-12-07", "end": "2026-12-23", "state": "planned"})
        await post_key(pilot, "alt+x", "x"); await post_key(pilot, "alt+x", "x")
        check("delete last -> empty", (plain_rows(s), hl(s), fields(s)), ([], None, {"name": "", "start": "", "end": "", "state": "planned"}))
        await post_key(pilot, "alt+x", "x")
        check("alt+x on empty changes nothing", (plain_rows(s), hl(s)), ([], None))
        check("bytes unchanged", path.read_bytes(), before)
        await pilot.press("escape"); await settle(pilot)

async def t_too_many(tmp):
    st = [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(32)]
    path = make_board(tmp / "b-32.json", stages=st); app = newapp(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        s = await open_edit(pilot, app)
        f0, h0 = fields(s), hl(s)
        await post_key(pilot, "alt+n", "n")
        check("too_many count", len(s._stages), EX["form"]["too_many"]["after_add_count"])
        check("too_many highlight/fields unchanged", (hl(s), fields(s)), (h0, f0))
        check("too_many notice", notes(app).count(EX["form"]["too_many"]["notice"]), 1)
        await pilot.press("escape"); await settle(pilot)
    path = make_board(tmp / "b-31.json", stages=st[:31]); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app)
        await post_key(pilot, "alt+n", "n")
        check("31-stage draft adds the 32nd", len(s._stages), 32)

async def t_hostile_rows(tmp):
    st = [{"id": f"h{i}", "name": r["raw"]} for i, r in enumerate(EX["form"]["hostile_rows"])]
    path = make_board(tmp / "b-h.json", stages=st); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app)
        for r, prompt in zip(EX["form"]["hostile_rows"], rows(s)):
            check(f"hostile row {r['raw']}", (prompt.plain, len(prompt.spans)), (r["row_plain"], r["row_spans"]))
        s.query_one("#f-stages").focus(); await settle(pilot)
        s.query_one("#f-stages").scroll_visible(animate=False); await settle(pilot)
        await pilot.click("#f-stages", offset=(2, 1)); await settle(pilot)
        check("click on a hostile row runs nothing", type(app.screen).__name__, "ProjectModal")

async def set_stage(pilot, s, idx, **vals):
    s._highlight(idx); await pilot.pause()
    for k, v in vals.items():
        if k == "state":
            s.query_one("#f-stage-state", Select).value = v
        else:
            s.query_one(f"#f-stage-{k}", Input).value = v
        await pilot.pause()
    await settle(pilot)

async def t_dates_and_refusals(tmp):
    # date words saved
    for word, iso in EX["date_words"].items():
        path = make_board(tmp / f"b-w.json"); app = newapp(path)
        async with app.run_test(size=(118, 30)) as pilot:
            s = await open_edit(pilot, app)
            await set_stage(pilot, s, 2, start=word, end="")
            await pilot.press("alt+s"); await settle(pilot)
            rec = json.loads(path.read_text())["projects"][0]["stages"][2]
            check(f"date word {word!r}", (rec["start"], rec["end"]), (iso, None))
    refusals = [("start_banana", "start", "banana"), ("end_banana", "end", "banana"), ("start_ime", "start", "mañana"),
                ("start_control", "start", "fri\x07"), ("start_long", "start", "a" * 100_000)]
    for key, fld, text in refusals:
        path = make_board(tmp / "b-r.json"); app = newapp(path)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            s = await open_edit(pilot, app); before = path.read_bytes()
            await set_stage(pilot, s, 1, **{fld: text})
            s._highlight(0); await pilot.pause()
            await pilot.press("alt+s"); await settle(pilot)
            check(f"refusal {key}", (type(app.screen).__name__, hl(s), app.focused.id, path.read_bytes() == before, notes(app).count(EX["date_refusals"][key])),
                  ("ProjectModal", 1, f"f-stage-{fld}", True, 1))
    cases = [("end_before_start", {"start": "2026-12-11", "end": "2026-12-01"}, "f-stage-end", EX["form"]["refusals"]["end_before_start"]),
             ("no_name", {"name": "   "}, "f-stage-name", EX["form"]["refusals"]["no_name"]),
             ("name_too_long", {"name": "a" * 81}, "f-stage-name", EX["form"]["refusals"]["name_too_long"])]
    for key, vals, fid, notice in cases:
        path = make_board(tmp / "b-r2.json"); app = newapp(path)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            s = await open_edit(pilot, app); before = path.read_bytes()
            await set_stage(pilot, s, 2, **vals); s._highlight(0); await pilot.pause()
            await pilot.press("alt+s"); await settle(pilot)
            check(f"refusal {key}", (type(app.screen).__name__, hl(s), app.focused.id, path.read_bytes() == before, notes(app).count(notice)),
                  ("ProjectModal", 2, fid, True, 1))
    accepts = [("same_day", {"start": "2026-12-11", "end": "2026-12-11"}, ("2026-12-11", "2026-12-11")),
               ("end_only", {"start": "", "end": "2026-12-11"}, (None, "2026-12-11")),
               ("name 80", {"name": "a" * 80}, None), ("controls name", {"name": "Dise\xf1o\x07  r\x00apido\n"}, None)]
    for key, vals, want in accepts:
        path = make_board(tmp / "b-a.json"); app = newapp(path)
        async with app.run_test(size=(118, 30)) as pilot:
            s = await open_edit(pilot, app)
            await set_stage(pilot, s, 2, **vals)
            await pilot.press("alt+s"); await settle(pilot)
            rec = json.loads(path.read_text())["projects"][0]["stages"][2]
            got = (rec["start"], rec["end"]) if want else rec["name"]
            exp = want if want else ("a" * 80 if key == "name 80" else EX["hostile"]["controls"]["stage"]["name"])
            check(f"accepted {key}", (type(app.screen).__name__ != "ProjectModal", got), (True, exp))

async def t_save_new(tmp):
    path = tmp / "b-new.json"; Board([], [], path).save(); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_new(pilot, app)
        check("new project prefill", (plain_rows(s), hl(s), fields(s)), (EX["form"]["prefill"]["empty_project"]["rows"], None, EX["form"]["prefill"]["empty_project"]["fields"]))
        s.query_one("#f-name", Input).value = "App móvil"
        await post_key(pilot, "alt+n", "n")
        await set_stage(pilot, s, 0, name="Descubrimiento", start="2026-11-16", end="2026-11-27", state="done")
        await post_key(pilot, "alt+n", "n")
        await set_stage(pilot, s, 1, name="Diseño", start="2026-12-01", end="2026-12-11", state="active")
        undo0 = len(app._undo_stack)
        await pilot.press("alt+s"); await settle(pilot)
        rec = next(p for p in json.loads(path.read_text())["projects"] if p["name"] == "App móvil")
        want = EX["form"]["saved_payload"]["stages"]
        got = rec["stages"]
        check("new.saved ids pattern", all(re.fullmatch(EX["new_id"]["pattern"], g["id"]) for g in got), True)
        exp = [dict(w, id=g["id"]) for w, g in zip(want, got)]
        exp[0]["closed"] = EX["stage_closed"]["editor"]["new_done"]   # a new stage set done is stamped TODAY
        check("new.saved payload (ids minted; new done stamped today)", got, exp)
        check("new.undo unchanged", len(app._undo_stack), undo0)
        s = await open_new(pilot, app)
        s.query_one("#f-name", Input).value = "Plain"; await pilot.press("alt+s"); await settle(pilot)
        rec = next(p for p in json.loads(path.read_text())["projects"] if p["name"] == "Plain")
        check("new.empty payload writes no stages key", "stages" in rec, False)

async def t_save_edit(tmp):
    path = make_board(tmp / "b-e.json"); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app)
        await set_stage(pilot, s, 1, name="Diseño 2")
        s._highlight(1); await pilot.pause()
        await post_key(pilot, "alt+x", "x")      # delete s2 (renamed)
        undo0 = len(app._undo_stack)
        await pilot.press("alt+s"); await settle(pilot)
        b = Board.load(path)
        check("orphan.after", [{"task": t.id, "stage": t.stage} for t in b.tasks], EX["form"]["orphan"]["after"])
        check("orphan saved ids", [st.id for st in project_stages(b.projects[0])], EX["form"]["orphan"]["saved_stage_ids"])
        check("orphan s1 keeps closed", project_stages(b.projects[0])[0].closed, "2026-11-27")
        check("edit undo unchanged", len(app._undo_stack), undo0)
    path = make_board(tmp / "b-e2.json"); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app)
        await set_stage(pilot, s, 1, name="Diseño 2")
        await pilot.press("alt+s"); await settle(pilot)
        b = Board.load(path)
        check("rename keeps id and tasks", ([st.id for st in project_stages(b.projects[0])][1], project_stages(b.projects[0])[1].name, b.tasks[0].stage), ("s2", "Diseño 2", "s2"))
    # clear all
    path = make_board(tmp / "b-c.json"); app = newapp(path)
    got = []
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app)
        orig = s.dismiss
        s.dismiss = lambda r=None: (got.append(r), orig(r))[1]
        for _ in range(3): await post_key(pilot, "alt+x", "x")
        await pilot.press("alt+s"); await settle(pilot)
        check("clear_all.payload", {"stages": got[0]["stages"]}, EX["form"]["clear_all"]["payload"])
        b = Board.load(path)
        check("clear_all.stored_project", {k: v for k, v in json.loads(path.read_text())["projects"][0].items() if k == "stages"}, EX["form"]["clear_all"]["stored_project"])
        check("clear_all.after", [{"task": t.id, "stage": t.stage} for t in b.tasks], EX["form"]["clear_all"]["after"])
        check("clear_all in memory", (project_stages(app.board.projects[0]), [t.stage for t in app.board.tasks]), ((), [None] * 4))
    # cancel
    for how in ("escape", "cancel"):
        path = make_board(tmp / "b-x.json"); app = newapp(path)
        async with app.run_test(size=(118, 30)) as pilot:
            s = await open_edit(pilot, app); before = path.read_bytes(); undo0 = len(app._undo_stack)
            await post_key(pilot, "alt+n", "n"); await set_stage(pilot, s, 0, name="Renamed"); s._highlight(1); await post_key(pilot, "alt+x", "x")
            if how == "escape": await pilot.press("escape")
            else: s.query_one("#cancel", Button).press()
            await settle(pilot)
            check(f"cancel ({how}) leaves everything", (path.read_bytes() == before, [st.id for st in project_stages(app.board.projects[0])], [t.stage for t in app.board.tasks], len(app._undo_stack)),
                  (True, ["s1", "s2", "s3"], ["s2", "s3", "s9", None], undo0))
    path = tmp / "b-xn.json"; Board([], [], path).save(); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_new(pilot, app); s.query_one("#f-name", Input).value = "Nope"
        await post_key(pilot, "alt+n", "n"); await pilot.press("escape"); await settle(pilot)
        check("cancelled new project adds none", [p.name for p in app.board.projects], [])

async def t_closed_editor(tmp):
    E = EX["stage_closed"]["editor"]
    st = [{"id": "a", "name": "A", "state": "active"}, {"id": "b", "name": "B", "state": "done", "closed": "2026-11-27"},
          {"id": "c", "name": "C", "state": "done", "closed": "2026-11-27"}]
    path = make_board(tmp / "b-cl.json", stages=st); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        s = await open_edit(pilot, app)
        await set_stage(pilot, s, 0, state="done"); await set_stage(pilot, s, 1, state="active")
        await post_key(pilot, "alt+n", "n"); await set_stage(pilot, s, 3, name="D", state="done")
        await post_key(pilot, "alt+n", "n"); await set_stage(pilot, s, 4, name="E", state="planned")
        await pilot.press("alt+s"); await settle(pilot)
        c = [x["closed"] for x in json.loads(path.read_text())["projects"][0]["stages"]]
        check("closed editor", {"becomes_done": c[0], "leaves_done": c[1], "stays_done": c[2], "new_done": c[3], "new_planned": c[4]}, E)

async def t_rollback(tmp):
    def boom(self, *a, **k): raise PermissionError(13, "Permission denied")
    path = make_board(tmp / "b-rb.json"); app = newapp(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        s = await open_new(pilot, app); s.query_one("#f-name", Input).value = "App móvil"
        await post_key(pilot, "alt+n", "n"); await set_stage(pilot, s, 0, name="Uno")
        before = path.read_bytes(); undo0 = len(app._undo_stack)
        orig = Board.save; Board.save = boom
        try:
            await pilot.press("alt+s"); await settle(pilot)
        finally:
            Board.save = orig
        check("rollback new", ([p.name for p in app.board.projects], path.read_bytes() == before, len(app._undo_stack), notes(app).count(EX["messages"]["save_failed"])),
              (["Portal"], True, undo0, 1))
    path = make_board(tmp / "b-rb2.json"); app = newapp(path)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        s = await open_edit(pilot, app)
        s.query_one("#f-name", Input).value = "Renamed"
        await set_stage(pilot, s, 1, name="Diseño 2"); s._highlight(1); await post_key(pilot, "alt+x", "x")
        before = path.read_bytes(); undo0 = len(app._undo_stack)
        orig = Board.save; Board.save = boom
        try:
            await pilot.press("alt+s"); await settle(pilot)
        finally:
            Board.save = orig
        p = app.board.projects[0]
        line = app.screen.query_one("#proj-list", OptionList).get_option_at_index(0).prompt.plain if type(app.screen).__name__ == "ProjectPicker" else None
        check("rollback edit", (p.name, [st.id for st in project_stages(p)], project_stages(p)[1].name, [t.stage for t in app.board.tasks],
                                type(app.screen).__name__, path.read_bytes() == before, len(app._undo_stack), notes(app).count(EX["messages"]["save_failed"])),
              ("Portal", ["s1", "s2", "s3"], "Diseño", ["s2", "s3", "s9", None], "ProjectPicker", True, undo0, 1))
        check("rollback picker lists the project unchanged", line.startswith("Portal"), True)

async def t_echo_once(tmp):
    path = make_board(tmp / "b-echo.json"); app = newapp(path)
    calls = []
    orig = modals.DatePickerMixin.show_echo
    def counting(self): calls.append(1); return orig(self)
    modals.DatePickerMixin.show_echo = counting
    try:
        async with app.run_test(size=(118, 30)) as pilot:
            s = await open_edit(pilot, app)
            w = s.query_one("#f-start", Input); w.focus(); await settle(pilot)
            n0 = len(calls); w.value = "fri"; await settle(pilot)
            k = s.query_one(".modal-keys", Label).content
            check("echo once per change", len(calls) - n0, 1)
            check("echo text", k.plain if hasattr(k, "plain") else str(k), "start → Fri Dec 18")
            check("echo changed no stage draft", [d["name"] for d in s._stages], ["Descubrimiento", "Diseño", "Integración"])
            nm = s.query_one("#f-stage-name", Input); nm.focus(); await settle(pilot)
            kb = s.query_one(".modal-keys", Label).content.plain; n1 = len(calls)
            nm.value = "Diseño 2"; await settle(pilot)
            check("typing in stage name leaves the echo", (len(calls) - n1, s.query_one(".modal-keys", Label).content.plain == kb), (0, True))
    finally:
        modals.DatePickerMixin.show_echo = orig

async def t_person(tmp):
    from taskboard.modals import PersonForm
    from taskboard.people import Person
    EM = EX["email"]
    path = make_board(tmp / "b-p.json"); app = newapp(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        got = []
        app.push_screen(PersonForm(Person("ana.ruiz", "Ana Ruiz", "PM", "", EM["valid"]["clean"])), got.append); await settle(pilot)
        check("PersonForm #f-email prefill", app.screen.query_one("#f-email", Input).value, EM["valid"]["clean"])
        app.screen.query_one("#f-email", Input).value = EM["shape"]["raw"]
        await pilot.press("alt+s"); await settle(pilot)
        check("PersonForm dismisses 4-tuple", got[0], ("Ana Ruiz", "PM", "", EM["shape"]["clean"]))
        p = app.people.add(*got[0])
        app.push_screen(PersonForm(app.people.get(p.id)), got.append); await settle(pilot)
        check("PersonForm reopen shows stored", app.screen.query_one("#f-email", Input).value, EM["shape"]["clean"])
        board_bytes = path.read_bytes()
        check("email not in board file", EM["shape"]["clean"].encode() in board_bytes, False)

async def main():
    tmp = Path(tempfile.mkdtemp(prefix="g1-pilot-"))
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    if not only:
        for size in ((118, 30), (80, 24)):
            await t_prefill_and_layout(tmp, size)
    for t in (t_editor, t_delete, t_too_many, t_hostile_rows, t_dates_and_refusals, t_save_new, t_save_edit, t_closed_editor, t_rollback, t_echo_once, t_person):
        if only and t.__name__ not in only:
            continue
        try:
            await t(tmp)
        except Exception as exc:
            import traceback; traceback.print_exc(); res.append(False); print("FAIL (raised)", t.__name__, exc)
    print(f"\n{sum(res)}/{len(res)} held")
asyncio.run(main())
