import os, sys, runpy, json, tempfile
ROOT='/home/javierg/github/taskboard-wt/r3a-impl'
os.chdir(ROOT); sys.path.insert(0, ROOT)
ns = runpy.run_path(ROOT+'/.dev-flow/2026-12-18-batch-02/incR3a/examples/compute_examples.py', run_name='ref')
from datetime import date
from taskboard import postmortem_view as V, views, models
EX = json.load(open(ROOT+'/.dev-flow/2026-12-18-batch-02/incR3a/examples/examples.json'))
TODAY = ns['TODAY']; BOARD=ns['BOARD']; RECORDS=ns['RECORDS']; CAL=ns['CAL']
chip = views.board_chip_text(("Desarrollo","sky"))
bad = 0
def cmp(name, mine, ref):
    global bad
    if mine != ref:
        bad += 1
        print("DIFF", name); print("  mine:", repr(mine)); print("  ref :", repr(ref))
def frame_check(pid, w, h, board=None, pm=None, skipped=0, unreadable=False, tag=""):
    b = board or BOARD
    if pm is None:
        pm = ns['COMPILE'](b, RECORDS, pid, CAL, TODAY)
    ref, _ = ns['frame'](pid, w, h, chip=chip.plain, pm=pm, board=b, skipped=skipped, unreadable=unreadable)
    bw = w-1
    cols, ax, cut = V.cols_for(bw, pm, TODAY)
    cmp(f"{pid} {w}x{h} cols{tag}", dict(zip(cols._fields, cols)) | {}, {k:v for k,v in ref['cols'].items()})
    hue = views._stage_hue(b.project_by_id(pid))
    rows, anchors = V.body_rows(pm, b, cols, ax, bw, skipped, unreadable, cal=CAL, today=TODAY)
    cmp(f"{pid} {w}x{h} head{tag}", V.head_text(pm, chip, w, TODAY, hue).plain, ref['head'])
    cmp(f"{pid} {w}x{h} legend{tag}", V.legend_text(pm, w, hue).plain, ref['legend'])
    cmp(f"{pid} {w}x{h} ruler{tag}", [r.plain for r in V.ruler_texts(ax, pm, cols, w, TODAY, cut)], ref['ruler'])
    cmp(f"{pid} {w}x{h} body{tag}", [r.plain for r in rows], ref['body'])
    cmp(f"{pid} {w}x{h} anchors{tag}", anchors, ref['anchors'])
    for r in rows: assert r.cell_len == bw, (r.cell_len, bw, r.plain)
    return ref
if __name__ == '__main__':
    n=0
    for pid in ('p-acme','p-initech','p-app'):
        for w,h in ns['SIZES']+ns['SMALL']:
            frame_check(pid,w,h); n+=1
            ex = EX['frames'][pid][f'{w}x{h}']
            ref,_ = ns['frame'](pid,w,h,chip=chip.plain)
            for k in ('head','legend','ruler','body','anchors'):
                cmp(f"EXJSON {pid} {w}x{h} {k}", ref[k], ex[k])
    print("frames", n, "bad", bad)
