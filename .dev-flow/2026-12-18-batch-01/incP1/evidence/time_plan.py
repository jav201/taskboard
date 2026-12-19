"""R-E3-B8-6 timing cases against taskboard.plan alone (best of 5). The inputs are those of
examples/compute_examples.py `performance` (same constructions)."""
import os, sys, tempfile, time, platform
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
os.environ["HOME"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from taskboard import dates, models, plan as P
TODAY = date(2026, 12, 18)
CAL = dates.Calendar(holidays=models._board_holidays(("MX",), (), (), TODAY.year))
iso = lambda d: d.isoformat() if d else None

def best(fn, n=5):
    b, r = None, None
    for _ in range(n):
        t = time.perf_counter(); r = fn(); dt = time.perf_counter() - t
        b = dt if b is None else min(b, dt)
    return b, r

lines = []
for k in range(100_000):
    lines.append(("Etapa k{k}", "- tarea {k}", "  - otra {k}", "- más {k}", "-", "- y {k}",
                  "- z {k}", "- w {k}", "- v {k}", "", "by fri {k}")[k % 11].format(k=k))
big = "\n".join(lines)
t_read, pb = best(lambda: P.read_plan(big, TODAY))
print(f"read_plan 100,000 lines: {t_read:.3f} s (limit 1.0); steps {len(pb.steps)}, "
      f"tasks {sum(len(s.tasks) for s in pb.steps)}")

busy = [(TODAY + timedelta(days=3 + 7 * k), TODAY + timedelta(days=5 + 7 * k), f"Proyecto {k} · QA")
        for k in range(200)]
z = lambda p: [P.size_of(s, [], "x") for s in p.steps]
p = P.read_plan("\n".join(("! " if k % 2 else "") + f"Etapa {k} 5" for k in range(32)) + "\nby +52w", TODAY)
sz = z(p)
t, r = best(lambda: P.schedule(p.steps, sz, busy, CAL, TODAY, p.deadline))
print(f"schedule (32 steps, 200 slots, by +52w): {t:.3f} s (limit 0.2); fits {r.fits} short {r.short} latest {iso(r.latest_start)}")

fit = P.read_plan("\n".join(f"Etapa {k} 52w" for k in range(15)) + "\n! QA 1\nby +1040w", TODAY)
fb = [(date(2042, 6, 1), date(2051, 12, 31), "Otro · QA")]
t, r = best(lambda: P.schedule(fit.steps, z(fit), fb, CAL, TODAY, fit.deadline))
print(f"schedule_fit: {t:.3f} s (limit 0.2); fits {r.fits} latest {iso(r.latest_start)}")

late = P.read_plan("\n".join(f"Etapa {k} 52w" for k in range(31)) + "\n! QA 52w\nby +52w", TODAY)
lb = [(date(1990, 1, 1), date(2059, 12, 31), "Eterno · QA")]
t, r = best(lambda: P.schedule(late.steps, z(late), lb, CAL, TODAY, late.deadline))
print(f"schedule_late: {t:.3f} s (limit 0.2); fits {r.fits} short {r.short} latest {iso(r.latest_start)}")

VOCAB = ("Descubrimiento", "Diseño", "Desarrollo", "Integración", "QA", "Capacitación",
         "Lanzamiento", "Estrategia")
def proj(pid, name, stages): return SimpleNamespace(id=pid, name=name, archived=False, stages=stages)
hist = SimpleNamespace(projects=[proj(f"h{k}", f"Histórico {k}", [
    {"id": f"s{j}", "name": f"{VOCAB[(k + j) % len(VOCAB)]} fase {j}",
     "start": (date(2025, 1, 6) + timedelta(days=7 * ((k * 32 + j) % 90))).isoformat(),
     "state": "done",
     "closed": (date(2025, 1, 6) + timedelta(days=7 * ((k * 32 + j) % 90) + 2 + (k + j) % 12)).isoformat()}
    for j in range(32)]) for k in range(157)])
idx = P.finished_stages([("historico", "Histórico", hist, CAL)])[:5000]
kp = P.read_plan("\n".join(("! " if k % 2 else "") + f"{VOCAB[k % 8]} {k} ~" for k in range(32)) + "\nby +52w", TODAY)
def keystroke():
    s = [P.size_of(x, idx, "historico") for x in kp.steps]
    return s, P.schedule(kp.steps, s, busy, CAL, TODAY, kp.deadline)
t, (s, r) = best(keystroke)
print(f"keystroke (32 size_of x {len(idx)} finished + schedule): {t:.3f} s (limit 0.05); rungs {sorted({x.rung for x in s})} fits {r.fits}")

pf = SimpleNamespace(projects=[proj(f"f{k}", f"P{k}", [
    {"id": f"s{j}", "name": f"Etapa {j}", "start": "2006-12-18", "state": "done", "closed": "2026-12-18"}
    for j in range(32)]) for k in range(157)])
t, r = best(lambda: P.finished_stages([("largo", "Largo", pf, CAL)]))
print(f"finished_stages 5,024 stages: {t:.3f} s (limit 1.0); {len(r)} kept")
print(f"[{platform.system()} {platform.python_version()}]")
