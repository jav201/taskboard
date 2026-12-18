"""E4 implementer: run the graph's app examples (TaskboardApp.*, strip.WhenStrip.*)
through the Textual pilot. Not a test file; HOME must be a throwaway folder."""
from __future__ import annotations

import asyncio
import copy
import json
import tempfile
from pathlib import Path

import g2fix as fx
from g2fix import ex, TODAY

fx.freeze_today()
import taskboard.app as app_mod                                   # noqa: E402
from taskboard import entries, history, models, strip              # noqa: E402
from taskboard.app import TaskboardApp                             # noqa: E402
from taskboard.models import Board                                 # noqa: E402
from textual.screen import ModalScreen                             # noqa: E402

app_mod.milestones_marked = lambda settings: True
RESULTS = []


def check(name, got, want):
    ok = got == want
    RESULTS.append((name, ok))
    print(("HELD      " if ok else "NOT HELD  ") + name
          + ("" if ok else f"\n    got:  {got!r}\n    want: {want!r}"))


def new_board(**kw):
    tmp = Path(tempfile.mkdtemp())
    return fx.make_board(tmp / "board.json", **kw)


async def boot(board, size=(196, 40)):
    app = TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)
    ctx = app.run_test(size=size, notifications=True)
    pilot = await ctx.__aenter__()
    await pilot.pause()
    app.board.people.update(fx.PEOPLE)
    app.clear_notifications()
    return app, pilot, ctx


async def typed(pilot, text):
    for ch in text:
        await pilot.press({" ": "space", ":": "colon", "@": "at", "+": "plus"}.get(ch, ch))
    await pilot.pause()


def strips(app):
    return list(app.query(strip.WhenStrip))


def status(app):
    from taskboard.ribbon import StatusLine
    return app.query_one("#statusline", StatusLine)


def stored(app, pid="p-portal"):
    return json.loads(Path(app.board.path).read_text(encoding="utf-8"))


def file_entries(app, pid="p-portal"):
    proj = next(p for p in stored(app)["projects"] if p["id"] == pid)
    return proj.get("entries")


class SaveSpy:
    def __init__(self):
        self.n = 0
        self.orig = Board.save

    def __enter__(self):
        spy = self

        def save(board):
            spy.n += 1
            return spy.orig(board)
        Board.save = save
        return self

    def __exit__(self, *a):
        Board.save = self.orig


class SaveBoom:
    def __enter__(self):
        self.o1, self.o2, self.o3 = Board.save, Board.save_atomic, models.write_atomic

        def boom(*a, **k):
            raise PermissionError("denied")
        Board.save = boom
        Board.save_atomic = boom
        models.write_atomic = boom
        return self

    def __exit__(self, *a):
        Board.save, Board.save_atomic, models.write_atomic = self.o1, self.o2, self.o3


S3 = ("stage", "p-portal", "s3")


# --- AT-5713: E opens the one strip -------------------------------------------
async def at_5713():
    board = new_board()
    app, pilot, ctx = await boot(board)
    before = Path(board.path).read_bytes()
    for view in ("3", "4"):
        await pilot.press(view)
        await pilot.pause()
        app.stage_sel = S3
        await pilot.press("E")
        await pilot.pause()
        ws = strips(app)
        check(f"AT-5713 E opens one entry strip (view {view})",
              (len(ws), ws[0].kind if ws else None), (1, "entry"))
        w = ws[0]
        check(f"AT-5713 focused, empty, placeholder (view {view})",
              (app.focused is w.when_input, w.when_input.value, w.when_input.placeholder,
               any(isinstance(s, ModalScreen) for s in app.screen_stack)),
              (True, "", ex("placeholder"), False))
        check(f"AT-5713 height 3 + hint row (view {view})",
              (w.styles.height.value, w.hint_line is not None), (3, True))
        check(f"AT-5713 empty echo is the cue (view {view})", w.echo.text, ex("echo", "state_only_cue"))
        check(f"AT-5713 hint at 196 (view {view})", str(w.hint_line.render()), ex("hint", "plain_194"))
        await pilot.press("E")            # typed as text, never a second strip
        await pilot.pause()
        check(f"AT-5713 E again: one strip, typed (view {view})",
              (len(strips(app)), w.when_input.value), (1, "E"))
        await pilot.press("escape")
        await pilot.pause()
        check(f"TC-6351 esc closes unchanged (view {view})",
              (len(strips(app)), Path(board.path).read_bytes() == before, app.stage_sel),
              (0, True, S3))
    # E while the add strip is open
    await pilot.press("a")
    await pilot.pause()
    await pilot.press("E")
    await pilot.pause()
    check("AT-5713 E while the add strip is open: one strip",
          [w.kind for w in strips(app)], ["add"])
    await pilot.press("escape")
    await pilot.pause()
    # partial line keeps the cue; tab/shift+tab keep focus
    await pilot.press("E")
    await typed(pilot, "b: @maria next fri")
    w = strips(app)[0]
    check("TC-6350 partial line shows the cue", (w.echo.text, w.echo.ok), (ex("echo", "partial_cue"), False))
    await pilot.press("tab")
    await pilot.press("shift+tab")
    await pilot.pause()
    check("TC-6351 tab/shift+tab keep focus on the strip input", app.focused is w.when_input, True)
    await pilot.press("enter")
    await pilot.pause()
    check("TC-6357 enter on the cue: strip open, no write",
          (len(strips(app)), Path(board.path).read_bytes() == before, len(app._undo_stack)), (1, True, 0))
    await pilot.press("escape")
    await pilot.pause()
    # E over a modal, the capture view and the added list
    for key, label in (("question_mark", "help modal"), ("N", "added list"), ("n", "capture view")):
        await pilot.press(key)
        await pilot.pause()
        depth = len(app.screen_stack)
        await pilot.press("E")
        await pilot.pause()
        check(f"AT-5713 E over the {label} opens no strip",
              (depth > 1, len(list(app.screen_stack[0].query(strip.WhenStrip)))), (True, 0))
        while len(app.screen_stack) > 1:
            app.pop_screen()
            await pilot.pause()
    await ctx.__aexit__(None, None, None)


async def at_5713_widths():
    for size, hint_key, cut_key in (((194, 40), "plain_194", "cut_194"), ((80, 40), "plain_80", "cut_80"),
                                    ((118, 40), "plain_118", None)):
        board = new_board()
        app, pilot, ctx = await boot(board, size=size)
        app.stage_sel = S3
        await pilot.press("E")
        await pilot.pause()
        w = strips(app)[0]
        check(f"TC-6350 hint at {size[0]}", str(w.hint_line.render()), ex("hint", hint_key))
        if cut_key:
            w.when_input.value = ("b: el proveedor no entrega los certificados de la API de pagos ni la "
                                  "documentación técnica del servicio @maria next mon +jlopez")
            await pilot.pause()
            check(f"TC-6350 echo cut at {size[0]}", str(w.echo_line.render()), ex("echo_cut", cut_key))
        await ctx.__aexit__(None, None, None)


# --- TC-6353: printable keys by name, no seat action -------------------------
async def tc_6353():
    board = new_board()
    app, pilot, ctx = await boot(board)
    app.stage_sel = S3
    await pilot.press("E")
    await pilot.pause()
    for k in ("n", "colon", "space", "a", "t", "plus", "l", "a", "u", "r", "a", "space", "e", "b", "at"):
        await pilot.press(k)
    await pilot.pause()
    w = strips(app)[0]
    check("TC-6353 key names insert text, no seat action",
          (w.when_input.value, len(app.screen_stack), app.focused is w.when_input),
          ("n: at+laura eb@", 1, True))
    await ctx.__aexit__(None, None, None)


# --- TC-6352: paste is cleaned --------------------------------------------------
async def tc_6352():
    from textual import events
    board = new_board()
    app, pilot, ctx = await boot(board)
    app.stage_sel = S3
    await pilot.press("E")
    await pilot.pause()
    w = strips(app)[0]
    w.when_input.post_message(events.Paste("b: api\r\ncaída\x07 @maria"))
    await pilot.pause()
    check("TC-6352 pasted CRLF/controls cleaned", w.when_input.value, ex("clean", "crlf"))
    w.when_input.value = ""
    w.when_input.post_message(events.Paste("b: " + "x" * 250))
    await pilot.pause()
    check("TC-6352 250-char paste capped", (len(w.when_input.value), w.when_input.value[-4:]),
          (ex("clean", "long_len"), ex("clean", "long_tail")))
    await ctx.__aexit__(None, None, None)


# --- AT-5711/5717/5719: commit, outcome, undo ----------------------------------
async def commit(app, pilot, line, sel, key="enter"):
    app.stage_sel = sel
    await pilot.press("E")
    await pilot.pause()
    strips(app)[0].when_input.value = line
    await pilot.pause()
    await pilot.press(key)
    await pilot.pause()


async def at_commits():
    cases = [  # (name, line, selection, outcome key, undo key)
        ("roadblock_owner", "b: el proveedor no entrega los certificados @maria next mon +jlo", S3,
         "roadblock_owner", "roadblock"),
        ("roadblock_no_owner", "b: ambiente de QA caído", S3, "roadblock_no_owner", "roadblock"),
        ("note", "n: diseño entregado a desarrollo", ("entry", "p-portal", "e5"), "note", None),
        ("followup_next", "n: llamada al proveedor next fri", ("entry", "p-portal", "e4"),
         "followup_next", None),
        ("followup_no_next", "n: sin fecha", ("entry", "p-portal", "e4"), "followup_no_next", None),
        ("resolved", "r: servidor de QA reinstalado", ("entry", "p-portal", "e6"), "resolved", "resolved"),
        ("task", "t: probar pagos en sandbox fri +jlopez", S3, "task", "task"),
    ]
    for name, line, sel, okey, ukey in cases:
        board = new_board()
        app, pilot, ctx = await boot(board)
        before = Path(board.path).read_bytes()
        with SaveSpy() as spy:
            await commit(app, pilot, line, sel)
        ents = file_entries(app)
        new = ents[-1]
        check(f"AT-5719 {name}: one save, strip closed, one undo record",
              (spy.n, len(strips(app)), len(app._undo_stack), len(ents)), (1, 0, 1, 13))
        check(f"TC-6373 {name}: outcome on the status line, no toast",
              (status(app).outcome, len(app._notifications)), ((ex("outcomes", okey), True), 0))
        check(f"LLR-5717.3 {name}: ten keys in order, at today, id", (list(new), new["at"], bool(new["id"])),
              (ex("constants", "entry_keys"), "2026-12-17", True))
        if name == "roadblock_owner":
            want = dict(ex("stored", "roadblock"))
            check("AT-5711 stored.roadblock except id", {**new, "id": want["id"]}, want)
            check("AT-5711 no-entry project gains no key",
                  "entries" in next(p for p in stored(app)["projects"] if p["id"] == "p-app"), False)
            check("TC-6373 status_line.roadblock_owner",
                  str(status(app).render()), ex("outcomes", "status_line", "roadblock_owner"))
        if name == "roadblock_no_owner":
            want = dict(ex("stored", "with_no_owner"))
            check("TC-6358 stored.with_no_owner except id", {**new, "id": want["id"]}, want)
        if name == "note":
            want = {k: v for k, v in ex("plans", "note_s2").items() if k != "project_id"}
            check("TC-6366 plans.note_s2 stored", {k: new[k] for k in want}, want)
        if name in ("followup_next", "followup_no_next"):
            want = {k: v for k, v in ex("plans", "followup" if name == "followup_next" else
                                       "followup_no_next").items() if k != "project_id"}
            check(f"TC-6361 {name} stored", {k: new[k] for k in want}, want)
            rb = next(r for r in entries.open_roadblocks(app.board.project_by_id("p-portal"), TODAY)
                      if r.entry.id == "e4")
            check(f"TC-6361 {name}: e4 next/silent after commit", (rb.next, rb.silent_days),
                  ("2026-12-18" if name == "followup_next" else "2026-12-15", None))
        if name == "resolved":
            p = app.board.project_by_id("p-portal")
            check("TC-6362 resolved: only e4 open, s3 still blocked",
                  ([r.entry.id for r in entries.open_roadblocks(p, TODAY)],
                   entries.stage_blocked(p, "s3", TODAY)), (["e4"], True))
        if name == "task":
            t = app.board.tasks[-1]
            got = {"title": t.title, "project_id": t.project_id, "phase": t.phase,
                   "start_date": t.start_date, "due_date": t.due_date, "stage": t.stage, "extra": t.extra}
            check("TC-6367 plans.task_fields", got, ex("plans", "task_fields"))
            check("TC-6367 task_id == task.id; created stamped",
                  (new["task_id"] == t.id, bool(t.created)), (True, True))
            check("TC-6367 entry equals stored.task except ids",
                  {**new, "id": "e-new-t", "task_id": "t-new"}, ex("stored", "task"))
            filed = next(x for x in stored(app)["tasks"] if x["id"] == t.id)
            check("TC-6367 board file task holds stage s3, created, no extra stage",
                  (filed.get("stage"), "created" in filed, "stage" in filed.get("extra", {})), ("s3", True, False))
            reloaded = Board.load(board.path)
            check("TC-6367 task_stage after reload",
                  models.task_stage(reloaded.project_by_id("p-portal"), reloaded.task_by_id(t.id)),
                  ex("plans", "task_stage", "after_reload"))
            check("TC-6373 status_line.task", str(status(app).render()), ex("outcomes", "status_line", "task"))
        # undo
        with SaveSpy() as spy:
            await pilot.press("u")
            await pilot.pause()
        after = file_entries(app)
        check(f"TC-6374 {name}: u removes only that entry (one save)",
              ([x["id"] for x in after], spy.n, len(app._undo_stack)),
              ([x["id"] for x in fx.ENTRIES], 1, 0))
        if name == "task":
            check("TC-6374 task: u removes the task too",
                  [t.id for t in app.board.tasks], ["t-sso", "t-pagos", "t-nostage", "t-ghost"])
        if ukey:
            check(f"TC-6374 {name}: undo confirmation", status(app).outcome, (ex("undo", ukey), False))
        if name == "resolved":
            check("TC-6374 resolved roadblock open again",
                  [r.entry.id for r in entries.open_roadblocks(app.board.project_by_id("p-portal"), TODAY)],
                  ["e4", "e6"])
        if name == "followup_next":
            rb = next(r for r in entries.open_roadblocks(app.board.project_by_id("p-portal"), TODAY)
                      if r.entry.id == "e4")
            check("TC-6374 followed roadblock reverts", (rb.next, rb.silent_days), ("2026-12-15", 2))
        await ctx.__aexit__(None, None, None)


async def ctrl_m():
    board = new_board()
    app, pilot, ctx = await boot(board)
    await commit(app, pilot, "n: algo", S3, key="ctrl+m")
    check("TC-6351 ctrl+m commits one entry, no modal",
          (len(file_entries(app)), len(app.screen_stack), len(strips(app))), (13, 1, 0))
    await ctx.__aexit__(None, None, None)


async def bytes_roundtrip():
    board = new_board()
    del board.project_by_id("p-portal").extra["entries"]
    board.save()
    before = Path(board.path).read_bytes()
    app, pilot, ctx = await boot(board)
    await commit(app, pilot, "n: algo", S3)
    check("TC-6374 commit wrote an entries key", len(file_entries(app) or []), 1)
    await pilot.press("u")
    await pilot.pause()
    check("TC-6374 commit + undo on an entry-less project restore the bytes",
          Path(board.path).read_bytes() == before, True)
    await ctx.__aexit__(None, None, None)


async def stage_gone_undo():
    for line, ukey in (("n: algo", "stage_gone"), ("t: algo fri", "task_stage_gone")):
        board = new_board()
        app, pilot, ctx = await boot(board)
        await commit(app, pilot, line, S3)
        p = app.board.project_by_id("p-portal")
        p.stages = [s for s in p.stages if s["id"] != "s3"]
        await pilot.press("u")
        await pilot.pause()
        check(f"TC-6374 undo.{ukey}", status(app).outcome, (ex("undo", ukey), False))
        await ctx.__aexit__(None, None, None)


async def stale_records():
    board = new_board()
    app, pilot, ctx = await boot(board)
    await commit(app, pilot, "n: algo", S3)
    p = app.board.project_by_id("p-portal")
    p.extra["entries"] = p.extra["entries"][:-1]            # removed by hand
    app.board.save()
    before = Path(board.path).read_bytes()
    with SaveSpy() as spy:
        await pilot.press("u")
        await pilot.pause()
    check("TC-6374 record whose entry is gone: skipped, no write",
          (spy.n, Path(board.path).read_bytes() == before, len(app._undo_stack)), (0, True, 0))
    await commit(app, pilot, "n: otra", S3)
    p.extra["entries"] = 7
    with SaveSpy() as spy:
        await pilot.press("u")
        await pilot.pause()
    check("TC-6374 record whose stored value became 7: skipped, no write",
          (spy.n, len(app._undo_stack)), (0, 0))
    await ctx.__aexit__(None, None, None)


async def save_failures():
    for line in ("n: algo", "t: algo fri"):
        board = new_board()
        app, pilot, ctx = await boot(board)
        before_file = Path(board.path).read_bytes()
        p = app.board.project_by_id("p-portal")
        before_entries = copy.deepcopy(p.extra["entries"])
        before_tasks = list(app.board.tasks)
        app.stage_sel = S3
        await pilot.press("E")
        await pilot.pause()
        w = strips(app)[0]
        w.when_input.value = line
        await pilot.pause()
        app.clear_notifications()
        with SaveBoom():
            await pilot.press("enter")
            await pilot.pause()
        notes = [str(n.message) for n in app._notifications]
        check(f"TC-6375 save failure on {line!r}: memory, stack, strip, notice, file",
              (p.extra["entries"] == before_entries, app.board.tasks == before_tasks, len(app._undo_stack),
               len(strips(app)), app.focused is w.when_input,
               len(notes), notes[0].startswith(ex("messages", "save_failure_prefix")) if notes else None,
               Path(board.path).read_bytes() == before_file),
              (True, True, 0, 1, True, 1, True, True))
        if line.startswith("t:"):
            recs, _ = history.read(board.path)
            births = [r for r in recs if r.get("from") is None
                      and r.get("task") not in {t.id for t in before_tasks}]
            check("TC-6375 one birth line stays after the failed t: commit", len(births), 1)
        await ctx.__aexit__(None, None, None)
    # undo failure
    for line in ("n: algo", "t: algo fri"):
        board = new_board()
        app, pilot, ctx = await boot(board)
        await commit(app, pilot, line, S3)
        p = app.board.project_by_id("p-portal")
        ents_after = copy.deepcopy(p.extra["entries"])
        tasks_after = list(app.board.tasks)
        app.clear_notifications()
        with SaveBoom():
            await pilot.press("u")
            await pilot.pause()
        notes = [str(n.message) for n in app._notifications]
        check(f"TC-6376 undo save failure after {line!r}: restored, record re-pushed, notice",
              (p.extra["entries"] == ents_after, app.board.tasks == tasks_after, len(app._undo_stack),
               len(notes), notes[0].startswith(ex("messages", "save_failure_prefix")) if notes else None),
              (True, True, 1, 1, True))
        await pilot.press("u")
        await pilot.pause()
        check(f"TC-6376 second u after the fix removes it ({line!r})",
              (len(p.extra["entries"]), len(app.board.tasks), len(app._undo_stack)), (12, 4, 0))
        await ctx.__aexit__(None, None, None)


async def refusals_write_nothing():
    two = new_board()
    app, pilot, ctx = await boot(two)
    before = Path(two.path).read_bytes()
    cases = [("n: algo", None, ex("echo", "no_target")),
             ("n: algo", ("stage", "p-portal", "nope"), ex("echo", "no_target")),
             ("n: algo", ("task", "t-nostage"), ex("echo", "no_target")),
             ("n: algo", ("task", "t-ghost"), ex("echo", "no_target")),
             ("r: listo", S3, ex("echo", "resolve_no_roadblock")),
             ("r: listo", ("entry", "p-portal", "e3"), ex("echo", "resolve_no_roadblock_e3")),
             ("r: listo", ("entry", "p-portal", "e5"), ex("echo", "resolve_no_roadblock_e5")),
             ("b: algo @nadie", S3, ex("echo", "unknown_owner")),
             ("b: algo @ma", S3, ex("echo", "ambiguous_owner")),
             ("b: algo @maria @luis", S3, ex("echo", "many_owners")),
             ("n: algo +nadie", S3, ex("echo", "unknown_stake")),
             ("n: algo +ma", S3, ex("echo", "ambiguous_stake"))]
    for line, sel, want in cases:
        if sel is None or sel == ("stage", "p-portal", "nope"):
            continue                      # run below on a board with no task to select
        await commit(app, pilot, line, sel)
        w = strips(app)
        check(f"TC-6363/6365/6358/6359 enter refused {line!r} on {sel}",
              (w[0].echo.text if w else None, len(w), Path(two.path).read_bytes() == before,
               len(app._undo_stack)), (want, 1, True, 0))
        await pilot.press("escape")
        await pilot.pause()
    await ctx.__aexit__(None, None, None)
    # no selection / a stale stage id with NO task to fall through to: the app
    # selects the first task on every refresh, so the board holds no task
    bare = new_board()
    bare.tasks = []
    bare.save()
    app, pilot, ctx = await boot(bare)
    before = Path(bare.path).read_bytes()
    for sel in (None, ("stage", "p-portal", "nope")):
        await commit(app, pilot, "n: algo", sel)
        w = strips(app)
        check(f"TC-6365 enter refused 'n: algo' on {sel} (two projects, no task)",
              (app.selected_task_id, w[0].echo.text if w else None, len(w),
               Path(bare.path).read_bytes() == before, len(app._undo_stack)),
              (None, ex("echo", "no_target"), 1, True, 0))
        await pilot.press("escape")
        await pilot.pause()
    await ctx.__aexit__(None, None, None)
    one = new_board(two=False)
    app, pilot, ctx = await boot(one)
    app.selected_task_id = None
    await commit(app, pilot, "r: listo", None)
    check("TC-6363 r: with no selection on a one-project board",
          strips(app)[0].echo.text, ex("echo", "resolve_no_roadblock_none_single"))
    await ctx.__aexit__(None, None, None)


async def commit_hostile():
    for key, value in (("not_a_list", 7), ("over_max", [fx.e(f"e{i}", "s3", "note", "2026-12-17", "x")
                                                        for i in range(1001)]),
                       ("non_dict_items", [7, "x", fx.e("e1", "s3", "note", "2026-12-16", "Previa")])):
        board = new_board(entries=value)
        app, pilot, ctx = await boot(board)
        await commit(app, pilot, "n: nueva", S3)
        p = app.board.project_by_id("p-portal")
        got = [x.id for x in entries.project_entries(p)]
        want = [("e-new" if i == "e-new" else i) for i in ex("commit_hostile", key)]
        new_id = got[-1] if got else None
        check(f"TC-6377 commit_hostile.{key}", [("e-new" if i == new_id else i) for i in got], want)
        if key == "non_dict_items":
            check("TC-6377 non_dict_items_stored_len", len(p.extra["entries"]),
                  ex("commit_hostile", "non_dict_items_stored_len"))
        await ctx.__aexit__(None, None, None)
    board = new_board(entries=[fx.e(f"x{i}", "s3", "note", "2026-12-17", "x") for i in range(1000)])
    app, pilot, ctx = await boot(board)
    before = Path(board.path).read_bytes()
    await commit(app, pilot, "n: algo", S3)
    check("TC-6378 full log refused, nothing written",
          (strips(app)[0].echo.text, Path(board.path).read_bytes() == before, len(app._undo_stack)),
          (ex("messages", "entries_full"), True, 0))
    await ctx.__aexit__(None, None, None)


async def selection_cases():
    board = new_board()
    app, pilot, ctx = await boot(board)
    cases = {"stage_sel_entry_e5": (("entry", "p-portal", "e5"), "t-sso", "p-portal"),
             "stage_sel_stage_s2": (("stage", "p-portal", "s2"), None, None),
             "stage_sel_task_t_sso": (("task", "t-sso"), None, None),
             "foreign_entry_then_task": (("entry", "p-other", "e9"), "t-sso", None),
             "stale_stage_then_project": (("stage", "p-portal", "nope"), None, "p-portal"),
             "nothing": (None, None, None)}
    for name, (sel, tid, pid) in cases.items():
        app.stage_sel, app.selected_task_id, app.focused_project_id = sel, tid, pid
        got = app._entry_selection()
        t = entries.entry_target(app.board, got, TODAY)
        check(f"TC-6380 selection.{name}",
              {"selection": list(got) if got else None, "target_stage": t[1].id if t and t[1] else None},
              ex("selection", name))
    check("TC-6380 no incG2 selection attribute",
          (hasattr(app, "selected_entry_id"), hasattr(app, "selected_stage_id")), (False, False))
    await ctx.__aexit__(None, None, None)


async def main():
    for fn in (at_5713, at_5713_widths, tc_6353, tc_6352, at_commits, ctrl_m, bytes_roundtrip,
               stage_gone_undo, stale_records, save_failures, refusals_write_nothing, commit_hostile,
               selection_cases):
        try:
            await fn()
        except Exception as exc:
            import traceback
            traceback.print_exc()
            RESULTS.append((fn.__name__, False))
            print(f"COULD NOT RUN {fn.__name__}: {exc!r}")
    print(f"\n{sum(ok for _, ok in RESULTS)}/{len(RESULTS)} held")


if __name__ == "__main__":
    asyncio.run(main())
