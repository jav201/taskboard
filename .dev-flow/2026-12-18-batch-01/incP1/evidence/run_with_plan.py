"""E4 harness (implementer, P1): run examples/compute_examples.py with the mirrored engine
swapped for taskboard.plan and taskboard.models. The mirror stays only as the reference the
bisection is scanned against (`linear=True`) and as a differential check on `schedule`.
The output goes to evidence/examples.plan.json; examples/examples.json is not touched.
Run: HOME=$(mktemp -d) <venv>/bin/python evidence/run_with_plan.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "examples" / "compute_examples.py"
src = SCRIPT.read_text(encoding="utf-8")
MARK = "# --- the round's fixture"
assert src.count(MARK) == 1
SWAP = '''
# ===== swapped for the real modules (evidence/run_with_plan.py) =====
import taskboard.plan as P
assert Path(P.__file__).resolve().is_relative_to(ROOT), P.__file__
assert P.STOP_WORDS == frozenset(STOP_WORDS) and P.PLAN_STOP == PLAN_STOP
for _n in ("NO_NAME", "NAME_LONG", "STAGES_MANY", "NOT_SIZE", "SIZE_RANGE", "BAR_FIRST",
           "TASK_FIRST", "TASK_LONG", "TASKS_MANY", "DEADLINE_TWICE"):
    assert getattr(P, _n) == globals()[_n], _n
for _n in ("SIZE_MAX", "WEEK_DAYS", "DEFAULT_DAYS", "TASKS_MAX", "TASK_TITLE_MAX", "SCAN_BACK",
           "ESTIMATE", "EDGE_DAYS"):
    assert getattr(P, _n) == globals()[_n], _n
_mirror_schedule = schedule
Step, Size, Finished, Row = P.Step, P.Size, P.Finished, P.Row
read_plan, with_size, with_solo, words = P.read_plan, P.with_size, P.with_solo, P.words
_stage_parts, _kind = P._stage_parts, P._kind
finished_stages, median, size_of, busy_solo = P.finished_stages, P._median, P.size_of, P.busy_solo
plan_records = P.plan_records
StageP1 = models.Stage
normalise_stage_entry_solo = models.normalise_stage_entry
normalise_stages_solo = models.normalise_stages
project_stages_solo = models.project_stages


def apply_project_stages_solo(stored, payload):
    proj = SimpleNamespace(id="p", stages=list(stored))
    models.apply_project_stages(SimpleNamespace(tasks=[]), proj, payload)
    return proj.stages


def schedule(steps, sizes, busy, cal, today, deadline, first_override=None, linear=False):
    ref = _mirror_schedule(steps, sizes, busy, cal, today, deadline, first_override, linear)
    if linear:
        return ref
    got = P.schedule(steps, sizes, busy, cal, first_override or today, deadline)
    key = lambda rows: [(r.step, r.size, r.start, r.end, r.wait, r.behind) for r in rows]
    assert key(got.rows) == key(ref.rows) and (got.fits, got.latest_start, got.short) == (
        ref.fits, ref.latest_start, ref.short), "plan.schedule differs from the mirror"
    return SimpleNamespace(rows=got.rows, fits=got.fits, latest_start=got.latest_start,
                           short=got.short, limit=ref.limit, earliest=ref.earliest,
                           tries=ref.tries, l0=getattr(ref, "l0", None),
                           window=getattr(ref, "window", None))

'''
src = src.replace(MARK, SWAP + MARK)
OUT = 'out = Path(__file__).with_name("examples.json")'
assert src.count(OUT) == 1
src = src.replace(OUT, f'out = Path({str(HERE / "examples.plan.json")!r})')
sys.argv = [str(SCRIPT)]
exec(compile(src, str(SCRIPT), "exec"), {"__file__": str(SCRIPT), "__name__": "__main__"})
