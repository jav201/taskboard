"""incG4 through the running app (`run_test`), Fixture G on throwaway files."""
import asyncio, json, os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/javierg/github/taskboard-wt/g4-impl/.dev-flow/2026-12-17-batch-03/incG4/evidence/e4-impl-harness")
from fx import FX, X, TODAY, board, project, WT
import taskboard
print("taskboard.__file__ =", taskboard.__file__)
from datetime import date
from pathlib import Path
from taskboard import app as app_module, models, views, modals, keymap
from taskboard.app import TaskboardApp, PresentScreen, BoardsHome
from taskboard.boards import BoardEntry, Registry
from taskboard.models import Board

class _Today(date):
    @classmethod
    def today(cls):
        return TODAY
for m in (app_module, models, views, modals):
    m.date = _Today

R = []
def check(name, got, want):
    ok = got == want; R.append(ok)
    print(("HELD " if ok else "DID NOT HOLD ") + name)
    if not ok:
        print("   got :", repr(got)[:700]); print("   want:", repr(want)[:700])

TITLE2 = X["notice"]["title_two"]
def followups(app):
    return [n for n in list(app._notifications) if "without follow-up" in (n.title or "")]

def fixture_g(root: Path, with_bad=True):
    paths = {}
    for bid, bname, colour, bfx, state in FX["LANES"]:
        if not with_bad and bfx is None:
            continue
        p = root / bid / "board.json"; p.parent.mkdir(parents=True, exist_ok=True); paths[bid] = p
        if bfx is not None:
            b = board(bfx, p); b.settings = {"migrations": {"links": models.LINKS_MIGRATION,
                                                            "milestones": models.MILESTONES_MIGRATION},
                                             "seen_view_renumber_2026_07": True}
            b.save()
    if with_bad:
        (root / "qa" / "board.json").write_text("{ not json", encoding="utf-8")
    entries = [BoardEntry(bid, bname, colour, str(paths[bid]))
               for bid, bname, colour, bfx, _s in FX["LANES"] if bid in paths]
    return paths, entries

def snap(folder: Path):
    return {str(q.relative_to(folder)): (q.read_bytes(), q.stat().st_mtime_ns)
            for q in sorted(folder.rglob("*")) if q.is_file()}

async def press(pilot, *keys):
    for k in keys:
        await pilot.press(k); await pilot.pause()

# ---------------- AT-5731: home first, notice after enter, once per session -------------
async def at5731_multi():
    root = Path(tempfile.mkdtemp(prefix="g4-pilot-"))
    paths, entries = fixture_g(root)
    reg = Registry(root / "boards.json", entries, "dev")
    app = TaskboardApp(board_path=str(paths["dev"]), registry=reg, team_sync_interval=1e9)
    calls = {"notify": 0, "lanes": 0}
    orig_n, orig_l = app._notify_followups, app_module.notice_lanes
    def spy_n():
        calls["notify"] += 1; return orig_n()
    def spy_l(a):
        calls["lanes"] += 1; return orig_l(a)
    app._notify_followups = spy_n; app_module.notice_lanes = spy_l
    others = [root / b for b in ("com", "ops", "qa", "legal")]
    try:
        async with app.run_test(size=(196, 62)) as pilot:
            await pilot.pause()
            check("AT-5731 3+ boards: the home is on top at start", isinstance(app.screen, BoardsHome), True)
            check("AT-5731 under the home: no follow-up toast, _notify_followups/notice_lanes not called",
                  (len(followups(app)), calls["notify"], calls["lanes"]), (0, 0, 0))
            before = {str(f): snap(f) for f in others}
            await press(pilot, "enter")
            fu = followups(app)
            check("AT-5731 after enter: exactly one warning toast, title/message/timeout/markup",
                  [(n.title, n.message, n.severity, n.timeout, n.markup) for n in fu],
                  [(TITLE2, X["notice"]["196"]["message"], "warning", 60, False)])
            after = {str(f): snap(f) for f in others}
            check("LLR-5733.1 the notice wrote nothing in the other boards' folders (no Legal file, no .corrupt)",
                  (after == before, (root / "legal" / "board.json").exists()), (True, False))
            # B -> Comercial, B -> Operación, B -> Desarrollo
            for name in ("com", "ops", "dev"):
                await press(pilot, "B"); await pilot.pause()
                home = app.screen
                home.cursor = [e.id for e in home.entries].index(name); home._paint()
                await press(pilot, "enter")
            check("AT-5731/LLR-5731.3 board switches: still exactly one follow-up toast in the session",
                  (len(followups(app)), app.board_id, app._followup_noticed), (1, "dev", True))
    finally:
        app_module.notice_lanes = orig_l

# ---------------- AT-5731: single board at mount, and no silent roadblock ----------------
async def at5731_single(silent=True):
    root = Path(tempfile.mkdtemp(prefix="g4-single-"))
    p = root / "dev" / "board.json"; p.parent.mkdir(parents=True)
    b = board(FX["DEV"], p)
    if not silent:
        for pr in b.projects:
            pr.extra.pop("entries", None)
    b.settings = {"migrations": {"links": models.LINKS_MIGRATION, "milestones": models.MILESTONES_MIGRATION},
                  "seen_view_renumber_2026_07": True}
    b.save()
    reg = Registry(root / "boards.json", [BoardEntry("dev", "Desarrollo", "sky", str(p))], "dev")
    app = TaskboardApp(board_path=str(p), registry=reg, team_sync_interval=1e9)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        fu = followups(app)
        if silent:
            check("AT-5731 single board, silent roadblock: toast at mount (118 cols)",
                  [(n.title, n.message.split("\n")) for n in fu],
                  [(X["notice"]["one"]["title"], [X["notice"]["118"]["lines"][0], X["notice"]["footer"]])])
        else:
            check("LLR-5739.3 single board, no silent roadblock: no follow-up toast", len(fu), 0)

# ---------------- AT-5734..5737 in the presentation ----------------
def seat_row():
    """SIMULATION of the missing keymap.py row (not my file): in memory only."""
    row = keymap.PresentKey((("e", "entries"), ("E", "entries")), "e E", "show / hide the entries", "CURATE")
    keys = list(keymap.PRESENT_KEYS)
    keys.insert(next(i for i, r in enumerate(keys) if r.show == "u") + 1, row)
    keymap.PRESENT_KEYS = tuple(keys)
    modals.PRESENT_KEYS = keymap.PRESENT_KEYS     # modals imported the tuple by name
    PresentScreen.BINDINGS = keymap.present_bindings()
    PresentScreen._merged_bindings = PresentScreen._merge_bindings()

def block_of(frame_plain, w):
    ls = frame_plain.split("\n")
    i = next((k for k, l in enumerate(ls) if l.startswith("── LOG")), None)
    return None if i is None else ls[i:i + 7]

async def present(simulated_keys: bool):
    root = Path(tempfile.mkdtemp(prefix="g4-present-"))
    p = root / "dev" / "board.json"; p.parent.mkdir(parents=True)
    b = board(FX["DEV"], p)
    b.settings = {"migrations": {"links": models.LINKS_MIGRATION, "milestones": models.MILESTONES_MIGRATION},
                  "seen_view_renumber_2026_07": True}
    b.save()
    reg = Registry(root / "boards.json", [BoardEntry("dev", "Desarrollo", "sky", str(p))], "dev")
    app = TaskboardApp(board_path=str(p), registry=reg, team_sync_interval=1e9)
    app.selected_task_id = "t-p-portal"
    tag = "[keys simulated] " if simulated_keys else "[shipped seat] "
    async with app.run_test(size=(118, 31)) as pilot:
        await pilot.pause()
        while len(app.screen_stack) > 1:
            app.pop_screen(); await pilot.pause()
        bytes0 = p.read_bytes()
        await press(pilot, "R")
        s = app.screen
        check(tag + "R opens with _entries True and the LOG block of entries.views.118.block",
              (isinstance(s, PresentScreen), s._entries, block_of(s._frame_text().plain, 118)),
              (True, True, X["entries"]["views"]["118"]["block"]))
        await press(pilot, "e")
        if not simulated_keys:
            check(tag + "`e` without the PRESENT_KEYS row: nothing toggles (keymap.py row missing)", s._entries, True)
            s.action_entries(); await pilot.pause()
        check(tag + "e hides: no `── LOG`, frame == render_present(entries=False)",
              (s._entries, block_of(s._frame_text().plain, 118),
               s._frame_text().plain == views.render_present(s._board, s._project_id, s._cursor_id, TODAY, 118, 30, "gantt", 0, entries=False).plain),
              (False, None, True))
        if simulated_keys:
            await press(pilot, "e"); a = s._entries
            await press(pilot, "E"); b_ = s._entries
            await press(pilot, "E"); c_ = s._entries
            check(tag + "e shows, E hides, E shows (LLR-5734.1/5739.2)", (a, b_, c_), (True, False, True))
            await press(pilot, "e")
        else:
            s.action_entries(); s.action_entries(); await pilot.pause()   # hidden again
        check(tag + "cursor unchanged across the toggle (LLR-5736.2)", s._cursor_id, "t-p-portal")
        for v in ("2", "3", "1"):
            await press(pilot, v)
            check(tag + f"view {v}: state kept hidden, no LOG block (LLR-5734.2)",
                  (s._entries, "── LOG" in s._frame_text().plain), (False, False))
        hint = s.query_one("#present-hint").render()
        check(tag + "hint row at 118 (gantt) equals hints.gantt.118.plain",
              str(getattr(hint, "plain", hint)) if hasattr(hint, "plain") else None, X["hints"]["gantt"]["118"]["plain"])
        # export hidden
        await press(pilot, "x")
        out = p.parent / "reports" / f"present-portal-acme-{TODAY.isoformat()}.html"
        html = out.read_text(encoding="utf-8")
        check(tag + "x with entries hidden: no Entries heading, no entry text (LLR-5737.2)",
              [t for t in ("<h3>Entries</h3>", "El proveedor no entrega la API de pagos", "Kickoff con Acme", "NO FOLLOW-UP", "María escribió", "Integración") if t in html], [])
        # export shown
        if simulated_keys:
            await press(pilot, "E")
        else:
            s.action_entries(); await pilot.pause()
        await press(pilot, "x")
        html = out.read_text(encoding="utf-8")
        check(tag + "x with entries shown: deck.heading once + all 11 deck.items in order (LLR-5737.1)",
              (html.count(X["deck"]["heading"]), X["deck"]["section"] in html), (1, True))
        check(tag + "view 1 deck excludes App móvil's entries (LLR-5737.3)",
              ("Se eligió Flutter" in html, "Apple aprobó" in html), (False, False))
        # PermissionError on the write
        orig = Path.write_text
        def boom(self, *a, **k):
            if self.suffix == ".html":
                raise PermissionError(13, "Permission denied")
            return orig(self, *a, **k)
        Path.write_text = boom
        try:
            await press(pilot, "x")
        finally:
            Path.write_text = orig
        msgs = [n.message for n in list(app._notifications)]
        check(tag + "PermissionError on x: `Report not (fully) written: [Errno 13] Permission denied`, no offer",
              ("Report not (fully) written: [Errno 13] Permission denied" in msgs, app._report_offer), (True, None))
        # split scroll reset
        await press(pilot, "2")
        s._scroll = 2
        if simulated_keys:
            await press(pilot, "e")
        else:
            s.action_entries(); await pilot.pause()
        check(tag + "split: toggle resets _scroll to 0 (LLR-5734.1)", s._scroll, 0)
        await press(pilot, "1")
        check(tag + "board file bytes unchanged after toggles and exports", p.read_bytes() == bytes0, True)
        # leave and reopen: shown again
        await press(pilot, "escape", "R")
        check(tag + "reopen R: _entries True again, block shown (LLR-5734.2)",
              (app.screen._entries, block_of(app.screen._frame_text().plain, 118) is not None), (True, True))
        if simulated_keys:
            await press(pilot, "question_mark")
            lines = [str(l) for l in getattr(app.screen, "lines", lambda: [])()] if hasattr(app.screen, "lines") else None
            from taskboard.modals import PresentKeys
            per_view = [PresentKeys(v).lines().plain.count("  e E       show / hide the entries") for v in ("gantt", "split", "all")]
            check(tag + "? window lists `  e E       show / hide the entries` once in each view (LLR-5734.3)",
                  (type(app.screen).__name__, per_view), ("PresentKeys", [1, 1, 1]))

async def narrow():
    root = Path(tempfile.mkdtemp(prefix="g4-narrow-"))
    p = root / "dev" / "board.json"; p.parent.mkdir(parents=True)
    b = board(FX["DEV"], p); b.save()
    reg = Registry(root / "boards.json", [BoardEntry("dev", "Desarrollo", "sky", str(p))], "dev")
    app = TaskboardApp(board_path=str(p), registry=reg, team_sync_interval=1e9)
    async with app.run_test(size=(30, 12)) as pilot:
        await pilot.pause()
        while len(app.screen_stack) > 1:
            app.pop_screen(); await pilot.pause()
        await press(pilot, "R")
        s = app.screen
        f0 = s._frame_text().plain
        s.action_entries(); await pilot.pause()
        check("30 columns: action_entries changes nothing (narrow frame)", (s._entries, s._frame_text().plain == f0, f0.strip() in views.PRESENT_NARROW), (True, True, True))

async def main():
    await at5731_multi()
    await at5731_single(True)
    await at5731_single(False)
    await present(False)
    await narrow()
    seat_row()
    await present(True)
    print(f"\nSUMMARY: {sum(R)}/{len(R)} held")
asyncio.run(main())
