"""incG1 E4 pilot probe part 2: hostile board (AT-5702), frames (LLR-5709.1), other boards (LLR-5709.2)."""
import asyncio, json, os, sys, tempfile
from datetime import date
from pathlib import Path
os.environ["HOME"] = tempfile.mkdtemp(prefix="g1-l1b-")
ROOT = Path(sys.argv[1]); sys.path.insert(0, str(ROOT))
from textual.widgets import Input, OptionList
from taskboard import app as app_module, models, views, modals
from taskboard.app import TaskboardApp
from taskboard.boards import Registry
from taskboard.models import Board, Project, Task, project_stages
from taskboard.views import render_view
EX = json.loads((ROOT / ".dev-flow/2026-12-17-batch-03/incG1/examples/examples.json").read_text())
TODAY = date(2026, 12, 17)
class _Today(date):
    @classmethod
    def today(cls): return TODAY
for mod in (app_module, models, views, modals): mod.date = _Today
res = []
def check(tag, got, want):
    ok = got == want; res.append(ok)
    print(("HELD " if ok else "FAIL ") + tag + ("" if ok else f"  got={got!r:.300} want={want!r:.300}"))
async def settle(p, n=3):
    for _ in range(n): await p.pause()
def plain_rows(s):
    ol = s.query_one("#f-stages", OptionList)
    return [ol.get_option_at_index(i).prompt.plain for i in range(ol.option_count)]
async def edit(pilot, app, i):
    if type(app.screen).__name__ == "BoardsHome": await pilot.press("escape"); await settle(pilot)
    await pilot.press("P"); await settle(pilot)
    app.screen.query_one("#proj-list", OptionList).highlighted = i; await pilot.pause()
    await pilot.press("e"); await settle(pilot)
    return app.screen
async def hostile(tmp):
    H = EX["hostile"]
    projects = [{"id": "p0", "name": "NotList", "stages": "s1"},
                {"id": "p1", "name": "NonObj", "stages": H["non_objects"]["raw"]},
                {"id": "p2", "name": "Dups", "stages": H["duplicates"]["raw"]},
                {"id": "p3", "name": "Long", "stages": [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(5000)]},
                {"id": "p4", "name": "Ctrl", "stages": [H["controls"]["raw"], H["end_before_start"]["before"] | {"id": "s9"},
                                                         {"id": "s8", "name": "a" * 100_000, "state": "blocked", "start": "2026-1-5"}]}]
    path = tmp / "hostile.json"
    path.write_text(json.dumps({"phases": ["Backlog", "Doing", "Done"], "projects": projects, "tasks": [], "settings": {}}), encoding="utf-8")
    app = TaskboardApp(board_path=str(path), team_sync_interval=1e9)
    async with app.run_test(size=(118, 30)) as pilot:
        want = {0: [], 1: ["A", "B"], 2: ["First", "Third"], 3: [f"Stage {i}" for i in range(32)],
                4: ["Diseño rapido", "A", "a" * 80]}
        for i, rows in want.items():
            s = await edit(pilot, app, i)
            check(f"AT-5702 project {projects[i]['name']} rows", (type(s).__name__, plain_rows(s)), ("ProjectModal", rows))
            if i == 4:
                s._highlight(1); await pilot.pause()
                check("AT-5702 end-before-start shows start, no end", (s.query_one("#f-stage-start", Input).value, s.query_one("#f-stage-end", Input).value), ("2026-12-11", ""))
            if i == 3:
                await pilot.press("alt+s"); await settle(pilot)
                rec = next(p for p in json.loads(path.read_text())["projects"] if p["id"] == "p3")
                check("AT-5702 saving the long project writes 32 normalised stages", rec["stages"], H["count"]["stages"])
                await pilot.press("escape"); await settle(pilot)
            else:
                await pilot.press("escape"); await settle(pilot); await pilot.press("escape"); await settle(pilot)
def frames(tmp):
    stages = EX["stored_shape"]["with_stages"]["stages"]
    def mk(with_stages):
        b = Board([Project("Portal", id="p1", stages=stages if with_stages else [], due_date="2026-12-31", start_date="2026-11-16")],
                  [Task("Diseñar", project_id="p1", id="t1", stage="s2" if with_stages else None, start_date="2026-12-01", due_date="2026-12-11"),
                   Task("Probar", project_id="p1", id="t2", stage="s3" if with_stages else None, phase="Doing", due_date="2026-12-20")],
                  tmp / "fr.json")
        return b
    for mode in ("kanban", "gantt", "agenda", "swimlanes"):
        try:
            a = render_view(mode, mk(True), False, None, TODAY, width=118, height=30, tick=0)
            b = render_view(mode, mk(False), False, None, TODAY, width=118, height=30, tick=0)
            sig = lambda f: f.plain if hasattr(f, "plain") else str(f)
            check(f"LLR-5709.1 {mode} frame identical with/without stages", sig(a) == sig(b), True)
        except Exception as exc:
            print("COULD NOT RUN", mode, type(exc).__name__, exc)
async def registry(tmp):
    home = Path(os.environ["HOME"])
    stages = EX["stored_shape"]["with_stages"]["stages"]
    paths = []
    for n in ("one", "two", "three"):
        d = tmp / n; d.mkdir()
        p = d / "board.json"; Board([Project(f"P-{n}", id=f"p-{n}", stages=stages)], [], p).save(); paths.append(p)
    reg_path = tmp / "boards.json"
    reg = Registry.load(reg_path, paths[0])
    for p in paths[1:]:
        reg.register(p)
    others = {p: (p.read_bytes(), p.stat().st_mtime_ns, sorted(x.name for x in p.parent.iterdir())) for p in paths[1:]}
    app = TaskboardApp(board_path=str(paths[0]), registry=reg, team_sync_interval=1e9)
    async with app.run_test(size=(118, 30)) as pilot:
        await settle(pilot, 5)
        if type(app.screen).__name__ == "BoardsHome": await pilot.press("escape"); await settle(pilot)
        own0 = paths[0].read_bytes()
        s = await edit(pilot, app, 0)
        check("LLR-5709.2 opening the form writes nothing", paths[0].read_bytes(), own0)
        s.query_one("#f-name", Input).value = "P-one renamed"
        await pilot.press("alt+s"); await settle(pilot)
        check("LLR-5709.2 saving changes the open board", paths[0].read_bytes() != own0, True)
        now = {p: (p.read_bytes(), p.stat().st_mtime_ns, sorted(x.name for x in p.parent.iterdir())) for p in paths[1:]}
        check("LLR-5709.2 other boards' bytes, mtimes and folders unchanged", now, others)
        check("LLR-5709.2 open board folder has no sidecar", sorted(x.name for x in paths[0].parent.iterdir()), ["board.json"])
async def main():
    tmp = Path(tempfile.mkdtemp(prefix="g1-pilot2-"))
    for t in ((registry,) if len(sys.argv) > 2 else (hostile, registry)):
        try: await t(tmp)
        except Exception as exc:
            import traceback; traceback.print_exc(); print("COULD NOT RUN", t.__name__, exc)
    if len(sys.argv) <= 2: frames(tmp)
    print(f"\n{sum(res)}/{len(res)} held")
asyncio.run(main())
