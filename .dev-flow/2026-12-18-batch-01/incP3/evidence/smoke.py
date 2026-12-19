import asyncio, sys, json, datetime as dt
from pathlib import Path
sys.path.insert(0, "/home/javierg/github/taskboard-wt/p3-impl/tests")
sys.path.insert(0, "/home/javierg/github/taskboard-wt/p3-impl")
import plan_fixture as pf
from taskboard import plan_view, models
from taskboard.app import TaskboardApp
from taskboard.modals import ConfirmModal
EX = json.load(open("/home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01/incP2/examples/examples.json"))
TEXT = EX["scenarios"]["deadline"]["text"]
class FD(dt.date):
    @classmethod
    def today(cls): return cls(2026,12,18)
plan_view.date = FD

async def main():
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    b = pf.dev_board(); b.path = tmp/"b.json"
    b.tasks = [models.Task(title=f"t{i}", project_id="p-portal", phase="Backlog") for i in range(3)]
    b.settings = {"calendar": {"weekend":[5,6],"countries":["MX"]}, "migrations":{"links":1,"milestones":1}, "seen_view_renumber_2026_07": True}
    b.save()
    app = TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)
    exits = []
    app.exit = lambda *a, **k: exits.append(1)
    async with app.run_test(size=(196, 40)) as pilot:
        await pilot.pause()
        app.focused_project_id = "p-globex"
        await pilot.press("4"); await pilot.press("p"); await pilot.pause()
        print("screen", type(app.screen).__name__)
        app.screen.field.load_text(TEXT); await pilot.pause(0.5)
        print("waiting", app.waiting_drafts())
        await pilot.press("ctrl+q"); await pilot.pause()
        print("top", type(app.screen).__name__, app.screen.message, exits)
        await pilot.press("q"); await pilot.press("ctrl+q"); await pilot.pause()
        print("stack", [type(s).__name__ for s in app.screen_stack], exits)
        await pilot.press("n"); await pilot.pause()
        print("top", type(app.screen).__name__)
        await pilot.press("ctrl+s"); await pilot.pause()
        print("view", app.view_mode, app.focused_project_id, [type(s).__name__ for s in app.screen_stack])
        print(app.query_one("#statusline").render() if hasattr(app.query_one("#statusline"),"render") else "")
        proj = app.board.project_by_id("p-globex")
        print(len(proj.stages), proj.due_date, len(app.board.tasks), app._undo_stack[-1]["plan"]["due_written"])
        print("waiting", app.waiting_drafts())
        await pilot.press("q"); await pilot.pause(); print("exit after keep", exits)
        await pilot.press("u"); await pilot.pause()
        print(len(proj.stages), proj.due_date, len(app.board.tasks), "waiting", app.waiting_drafts())
        print(app.query_one("#statusline").render())
        saved = json.load(open(b.path)); print("file stages", [len(p.get("stages",[])) for p in saved["projects"]])
        # refusals
        await pilot.press("4"); await pilot.press("p"); await pilot.pause()
        app.screen.field.load_text("Diseño\nby banana"); await pilot.pause(0.3)
        await pilot.press("ctrl+s"); await pilot.pause(); print([n.message for n in app._notifications] if hasattr(app,'_notifications') else '')
        await pilot.press("Q"); 
asyncio.run(main())
