import sys; sys.argv=['x']
exec(open('/tmp/chk.py').read().split("if __name__")[0])
import dataclasses, copy
R = dataclasses.replace
pm = ns['COMPILE'](BOARD, RECORDS, 'p-acme', CAL, TODAY)
# unstarted
def unstart(keep):
    def edit(b):
        p=b.project_by_id('p-initech')
        for s in p.stages: s['start'],s['closed'],s['state']=None,None,'planned'
        if not keep: p.start_date=None
    return edit
for keep in (True, False):
    b=ns['board_variant'](unstart(keep)); upm=ns['COMPILE'](b,RECORDS,'p-initech',CAL,TODAY)
    for w,h in ns['SIZES']: frame_check('p-initech',w,h,board=b,pm=upm,tag=f' unst{keep}')
gpm = ns['COMPILE'](BOARD, RECORDS, 'p-globex', CAL, TODAY)
frame_check('p-globex',196,62,pm=R(gpm,end_basis='today',end=TODAY),tag=' today')
early=__import__('datetime').date(2024,11,4)
rows=list(pm.stages.rows); rows[0]=R(rows[0],planned_start=early,start=early)
lpm=R(pm,start=early,stages=R(pm.stages,rows=tuple(rows)),summary=R(pm.summary,planned_start=early))
frame_check('p-acme',80,24,pm=lpm,tag=' long')
srows=list(pm.slips.rows); j=next(k for k,r in enumerate(srows) if r.scope=='stage')
srows[j]=R(srows[j],values=(srows[j].values[0],__import__('datetime').date(2062,11,13))+srows[j].values[1:])
frame_check('p-acme',196,62,pm=R(pm,slips=R(pm.slips,rows=tuple(srows))),tag=' far')
frame_check('p-acme',196,62,skipped=3,tag=' skip3')
frame_check('p-acme',196,62,pm=pm,skipped=1,unreadable=True,tag=' unread')
frame_check('p-hostil',196,62,tag=' hostil')
# lead 0
f=R(pm,phases=R(pm.phases,lead=R(pm.phases.lead,count=0))); frame_check('p-acme',196,62,pm=f,tag=' lead0')
# stages note, unknown plan
frame_check('p-acme',196,62,pm=R(pm,stages=R(pm.stages,notes=("no data before 2026-09-01",))),tag=' note')
frame_check('p-acme',196,62,pm=R(pm,summary=R(pm.summary,planned_days=None,delta=None)),tag=' unkplan')
rows=list(pm.stages.rows); rows[2]=R(rows[2],planned_from='stored')
frame_check('p-acme',196,62,pm=R(pm,stages=R(pm.stages,rows=tuple(rows))),tag=' mixed')
# hostile big
hp=ns['hostile_project']()
for w,h in ns['SIZES']:
    frame_check('p-big',w,h,board=hp['board'],pm=hp['pm'],tag=' big')
import time
t=time.perf_counter()
cols,ax,cut=V.cols_for(195,hp['pm'],TODAY); V.body_rows(hp['pm'],hp['board'],cols,ax,195,cal=CAL,today=TODAY)
print('hostile body secs',time.perf_counter()-t)
print('bad',bad)
