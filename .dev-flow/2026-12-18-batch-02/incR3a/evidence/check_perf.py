exec(open('/tmp/chk.py').read().split("if __name__")[0])
import time, gc
def best(fn, n=7):
    fn(); gc.disable(); t=[]
    for _ in range(n):
        a=time.perf_counter(); fn(); t.append(time.perf_counter()-a)
    gc.enable(); return min(t)
hp = ns['hostile_project']()
for name,b,pid,pm in (('acme',BOARD,'p-acme',ns['COMPILE'](BOARD,RECORDS,'p-acme',CAL,TODAY)),('hostile',hp['board'],'p-big',hp['pm'])):
    for w,h in ((196,62),(80,24)):
        bw=w-1
        def paint():
            cols,ax,cut=V.cols_for(bw,pm,TODAY)
            rows,an=V.body_rows(pm,b,cols,ax,bw,0,False,cal=CAL,today=TODAY)
            V.head_text(pm,chip,w,TODAY); V.legend_text(pm,w); V.ruler_texts(ax,pm,cols,w,TODAY,cut)
            from taskboard.postmortem_view import _t
            _t(*[p for i,r in enumerate(rows) for p in (("\n",) if i else ())+(r,)])
        print(name,w,h,'paint best %.4f s'%best(paint))
    def comp(): V.compile_postmortem(b,list(RECORDS) if name=='acme' else hp['records'],pid,CAL,TODAY)
    print(name,'compile best %.4f s'%best(comp))
