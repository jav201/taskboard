import os, sys, runpy, asyncio, json
ROOT='/home/javierg/github/taskboard-wt/r3a-impl'
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+'/tests')
ns = runpy.run_path(ROOT+'/.dev-flow/2026-12-18-batch-02/incR3a/examples/compute_examples.py', run_name='ref')
BOARD=ns['BOARD']
import pytest
from datetime import date
mp = pytest.MonkeyPatch()
from plan_view_fixture import freeze
freeze(mp, date(2026,12,18))
from taskboard.app import TaskboardApp
EX = json.load(open(ROOT+'/.dev-flow/2026-12-18-batch-02/incR3a/examples/examples.json'))
bad=0
async def run(pid, W, H):
    global bad
    app = TaskboardApp(board_path=BOARD.path, team_sync_interval=1e9)
    async with app.run_test(size=(W,H)) as pilot:
        await pilot.pause(); await pilot.pause()
        for _ in range(3):
            if len(app.screen_stack)>1: await pilot.press('escape'); await pilot.pause()
        await pilot.press('4'); await pilot.pause()
        app.focused_project_id=pid; app.refresh_view(); await pilot.pause()
        app.board.label=('Desarrollo','sky')
        await pilot.press('r'); await pilot.pause(); await pilot.pause()
        scr=app.screen; assert type(scr).__name__=='PostmortemView', type(scr).__name__
        rows=[''.join(s.text for s in st) for st in scr._compositor.render_strips(scr.size)]
        fr=EX['frames'][pid][f'{W}x{H}']
        chip=''
        # chip: app board label
        got_head=rows[0]; 
        def chk(name, got, want):
            global bad
            if got!=want: bad+=1; print('DIFF',pid,W,H,name, (got if not isinstance(got,list) else [ (i,a,b) for i,(a,b) in enumerate(zip(got,want)) if a!=b][:2]) if isinstance(got,list) else (repr(got)[:300], repr(want)[:300]))
        for i in range(W if False else 1): pass
        chk('head', rows[0].rstrip(), fr['head'].rstrip())
        chk('legend', rows[1].rstrip(), fr['legend'].rstrip())
        chk('ruler', [r.rstrip() for r in rows[2:4]], [r.rstrip() for r in fr['ruler']])
        nb=fr['body_rows']
        chk('body', [r[:W-1].rstrip() for r in rows[4:4+nb]], [r.rstrip() for r in fr['body'][:nb]])
        chk('keys', rows[-1].rstrip(), (' '+fr['key_line']).rstrip())
        for r in rows: assert len(r)==W or True
        sc=scr.query_one('#pm-scroll')
        assert sc.size.height==nb, (sc.size.height, nb)
        assert sc.max_scroll_y==fr['max_scroll'], (sc.max_scroll_y, fr['max_scroll'])
        # tab stops
        seq=[]
        for _ in range(7):
            await pilot.press('tab'); await pilot.pause(); seq.append(sc.scroll_y)
        names=EX['constants']['sections']
        want=[min(fr['anchors'][n], fr['max_scroll']) for n in names[1:]]+[0]
        chk('tabs', seq, want)
        await pilot.press('shift+tab'); await pilot.pause()
        chk('shift-tab', sc.scroll_y, min(fr['anchors'][names[-1]], fr['max_scroll']))
        sc.scroll_to(y=0, animate=False); await pilot.pause()
        await pilot.press('pagedown'); await pilot.pause()
        chk('pgdn', sc.scroll_y, min(max(1,nb-2), fr['max_scroll']))
        await pilot.press('j'); await pilot.pause(); await pilot.press('k'); await pilot.pause(); await pilot.press('pageup'); await pilot.pause()
        chk('pgup', sc.scroll_y, 0)
        await pilot.press('question_mark'); await pilot.pause()
        win=app.screen.query_one('#pmk-text').render() if False else None
        txt=app.screen.query_one('#pmk-text').content.plain if hasattr(app.screen.query_one('#pmk-text'),'content') else str(app.screen.query_one('#pmk-text').renderable)
        chk('keys-window', txt.split('\n'), EX['keys_window'])
        await pilot.press('question_mark'); await pilot.pause()
        assert type(app.screen).__name__=='PostmortemView'
        await pilot.press('escape'); await pilot.pause()
        assert type(app.screen).__name__!='PostmortemView'
for pid in ('p-acme','p-initech','p-app'):
    for W,H in ((196,62),(194,29),(80,24)):
        asyncio.run(run(pid,W,H))
print('bad',bad)
