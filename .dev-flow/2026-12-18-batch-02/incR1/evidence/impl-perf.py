import os, tempfile, time, json
from pathlib import Path
from taskboard import history, models
from taskboard.models import Board, Project, Task
tmp = Path(tempfile.mkdtemp(prefix="r1perf-"))
projects, tasks = [], []
for p in range(50):
    pr = Project(f"Proyecto {p}", "sky", id=f"p{p:03d}")
    pr.stages = [{"id": f"p{p:03d}s{s:02d}", "name": f"Etapa {s}", "start": "2026-01-05",
                  "end": "2026-02-27", "state": "active", "closed": None} for s in range(32)]
    pr.extra["entries"] = [{"id": f"p{p:03d}e{e:03d}", "stage": f"p{p:03d}s00", "kind": "note",
                            "at": "2026-12-01", "text": "texto " * 10, "owner": None, "next": None,
                            "stakeholders": [], "parent": None, "task_id": None} for e in range(200)]
    projects.append(pr)
for i in range(2000):
    tasks.append(Task(f"Tarea {i}", f"p{i % 50:03d}", "Doing", start_date="2026-12-01",
                      due_date="2026-12-31", id=f"t{i:05d}", stage=f"p{i % 50:03d}s{i % 32:02d}"))
b = Board(projects, tasks, tmp / "board.json")
def best(fn, n=5):
    out = []
    for _ in range(n):
        t0 = time.perf_counter(); fn(); out.append((time.perf_counter() - t0) * 1000)
    return min(out)
b.save()
t_base = best(lambda: history.snapshot(b))
b.tasks[0].due_date = "2027-01-04"
base = history.snapshot(Board(projects, tasks, tmp / "x.json")) if False else None
state0 = b._logged
t_record = best(lambda: history.changes(state0, history.snapshot(b)))
# whole save with and without the recording
def save_with_change(i=[0]):
    i[0] += 1
    b.tasks[i[0] % 2000].due_date = f"2027-02-{(i[0] % 27) + 1:02d}"
    b.save()
t_save = best(save_with_change)
orig = Board._log_write
Board._log_write = lambda self, wrote: None
t_plain = best(save_with_change)
Board._log_write = orig
def log_only(i=[0]):
    i[0] += 1
    b.tasks[i[0] % 2000].due_date = f"2028-02-{(i[0] % 27) + 1:02d}"
    b._log_write(True)
t_log = best(log_only)
print(f"baseline snapshot {t_base:.1f} ms | record (snapshot+changes, 1 due change) {t_record:.1f} ms | "
      f"_log_write (snapshot+changes+append) {t_log:.1f} ms | Board.save with recording {t_save:.1f} ms vs without {t_plain:.1f} ms "
      f"(serialisation+write dominates)")
