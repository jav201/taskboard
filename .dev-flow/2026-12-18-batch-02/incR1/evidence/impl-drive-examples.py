"""Scratch (not in the repo): run the examples script with the mirrored recorder, writer and
reader replaced by the product's, then diff the routes against examples.json."""
import json, re, sys
from pathlib import Path
SRC = Path("/home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR1/examples/compute_examples.py")
WT = "/home/javierg/github/taskboard-wt/r1-impl"
s = SRC.read_text(encoding="utf-8")
s = s.replace("ROOT = Path(__file__).resolve().parents[4]", f"ROOT = Path({WT!r})")
s = s.replace('out = Path(__file__).with_name("examples.json")', 'out = Path("/tmp/r1ev/product.json")')
# product recorder
i, j = s.index("class Recorder:"), s.index("REC = Recorder()")
rec = '''
import builtins
_orig_open = builtins.open
OPENS = {"n": 0}
def _counting_open(file, mode="r", *a, **k):
    if str(file).endswith("history.jsonl") and "r" in mode and "+" not in mode:
        OPENS["n"] += 1
    return _orig_open(file, mode, *a, **k)
builtins.open = _counting_open
history.now = lambda: NOW
_prod_read = history.read

class _F:
    def update(self, *a, **k): pass
    def __setitem__(self, k, v): pass
    def __getitem__(self, k):
        return {"count": history.FAILURES, "error": history.HISTORY_ERROR, "last": history.LAST_FAILURE}[k]
FAIL = _F()

BOARDS = {}
class _Base(dict):
    def __setitem__(self, k, v):
        b = BOARDS[k]
        b._logged = history.snapshot(b)

class Recorder:
    def __init__(self):
        self.base = _Base()
    def track(self, board, take=None):
        BOARDS[id(board)] = board
        if take is None:
            board._logged = history.snapshot(board)
        if take is not None:
            real = history.snapshot
            history.snapshot = take
            try:
                board._logged = board._take_baseline()
            finally:
                history.snapshot = real
    def write(self, board, explicit=(), undo=False, fail=False):
        hp = history.history_path(board.path)
        before = hp.read_bytes() if hp.exists() else b""
        board.log_next(list(explicit), undo)
        if fail:
            real = Path.write_text
            def boom(self_, *a, **k):
                raise PermissionError("read-only")
            Path.write_text = boom
            try:
                board.save()
            except PermissionError:
                pass
            finally:
                Path.write_text = real
        else:
            board.save()
        after = hp.read_bytes() if hp.exists() else b""
        assert after.startswith(before)
        return [json.loads(x) for x in after[len(before):].decode("ascii").splitlines() if x.strip()]

'''
s = s[:i] + rec + s[j:]
# product writer: replace the mirror `append`
i, j = s.index("def append(path, recs, cap=CAP_BYTES):"), s.index("g = TMP / \"guard\"")
app = '''def append(path, recs, cap=CAP_BYTES):
    n0 = history.FAILURES
    history.append_records(path.parent / "board.json", recs)
    return None if history.FAILURES == n0 else history.LAST_FAILURE

'''
s = s[:i] + app + s[j:]
# product reader
i, j = s.index("MEMO = {}"), s.index("def shipped(path):")
rd = '''MEMO = history.MEMO
def read(board_path, every_kind=False):
    return _prod_read(board_path, every_kind)
def _read_file(path, every_kind):
    return history._read_file(path, every_kind)

'''
s = s[:i] + rd + s[j:]
s = s.replace("history.read = lambda p: read(p)  ", "history.read = lambda p, every_kind=False: read(p, every_kind)  ")
s = s.replace("EX = {\"today\"", "snapshot = history.snapshot\nchanges = history.changes\nEX = {\"today\"", 1)
s = s.replace('"add_task_appends_before_save": body.index("history.append(") < body.index("self.save()"),', '"add_task_appends_before_save": False,')
exec(compile(s, "compute_product", "exec"), {"__name__": "__main__", "__file__": str(SRC)})
