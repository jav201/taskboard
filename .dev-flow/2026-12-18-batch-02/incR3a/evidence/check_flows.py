import os, sys, runpy, asyncio, json
ROOT='/home/javierg/github/taskboard-wt/r3a-impl'
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+'/tests')
ns = runpy.run_path(ROOT+'/.dev-flow/2026-12-18-batch-02/incR3a/examples/compute_examples.py', run_name='ref')
BOARD=ns['BOARD']
import pytest
from datetime import date, datetime
mp = pytest.MonkeyPatch()
from plan_view_fixture import freeze
Clock = freeze(mp, date(2026,12,18))
from taskboard.app import TaskboardApp
from taskboard import postmortem_view as V
notes=[]
async def main():
    app = TaskboardApp(board_path=BOARD.path, team_sync_interval=1e9)
    orig = app.notify
    def spy(msg, **kw): notes.append((msg, kw.get('title'), kw.get('severity'), kw.get('markup'))); return orig(msg, **kw)
    app.notify = spy
    async with app.run_test(size=(194,29)) as pilot:
        await pilot.pause(); await pilot.pause()
        for _ in range(3):
            if len(app.screen_stack)>1: await pilot.press('escape'); await pilot.pause()
        stack=lambda: [type(s).__name__ for s in app.screen_stack]
        await pilot.press('2'); await pilot.pause(); notes.clear()
        await pilot.press('r'); await pilot.pause(); print('agenda r', stack(), notes)
        await pilot.press('4'); await pilot.pause(); notes.clear()
        app.focused_project_id=None; app.selected_task_id=None
        await pilot.press('r'); await pilot.pause(); print('noproj', stack(), notes)
        # stageless
        p=app.board.project_by_id('p-globex'); saved=p.stages; p.stages=[]
        app.focused_project_id='p-globex'; notes.clear()
        await pilot.press('r'); await pilot.pause(); print('stageless', stack(), notes)
        p.stages=saved
        # P list
        await pilot.press('P'); await pilot.pause(); print(stack())
        notes.clear()
        await pilot.press('r'); await pilot.pause(); await pilot.pause(); print('list r', stack(), notes)
        await pilot.press('escape'); await pilot.pause(); print('after esc', stack())
        await pilot.press('escape'); await pilot.pause()
        # palette_run in kanban
        app.focused_project_id='p-acme'
        await app.palette_run('postmortem'); await pilot.pause(); print('palette kanban', stack())
        # held keys
        for k in ('A','n','N','@','%','3','p','R'):
            await pilot.press(k); await pilot.pause()
        print('after held keys', stack())
        notes.clear()
        for act in ('report_export','open_url','legend','agenda_all','postmortem'):
            await app.palette_run(act); await pilot.pause()
        print('palette over pm', stack()); [print('  ',n) for n in notes]
        # date change
        scr=app.screen
        print('head before', scr.query_one('#pm-head').render().plain[:60] if hasattr(scr.query_one('#pm-head').render(),'plain') else '')
        await pilot.press('escape'); await pilot.pause()
        app.focused_project_id='p-initech'
        await pilot.press('r'); await pilot.pause()
        scr=app.screen
        t0=scr._shown['#pm-head'].plain
        print(t0[:70])
        Clock.today=date(2026,12,19); Clock.now=datetime(2026,12,19,10,0,0)
        reads=[]
        import taskboard.history as H
        orig_read=H.read
        H.read=lambda *a,**k: (reads.append(1), orig_read(*a,**k))[1]
        app._tick(); await pilot.pause()
        print('after tick', scr._shown['#pm-head'].plain[:70], 'reads', len(reads))
        H.read=orig_read
        await pilot.press('o'); await pilot.pause()
        print('o no offer ok')
asyncio.run(main())
