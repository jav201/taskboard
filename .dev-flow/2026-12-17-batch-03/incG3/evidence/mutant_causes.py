"""Scratch only: re-run every mutant of the committed runner with --tb=line and print the
first failure line, to rule each KILLED on its cause (an assertion vs a broken mutant)."""
import importlib.util, os, re, subprocess, sys, tempfile
spec = importlib.util.spec_from_file_location(
    "mr", "/home/javierg/github/taskboard-wt/g3-mut/.dev-flow/2026-12-17-batch-03/incG3/evidence/mutant_runner.py")
sys.argv = [sys.argv[0], sys.argv[1]]
mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
mr.prepare_tree()
pristine = {}
for _n, reps, _k in mr.MUTANTS:
    for path, _o, _nw in reps:
        pristine.setdefault(path, (mr.TREE / path).read_text(encoding="utf-8"))
for name, reps, k in mr.MUTANTS:
    texts = dict(pristine)
    for path, old, new in reps:
        texts[path] = texts[path].replace(old, new, 1)
    touched = sorted({p for p, _o, _n in reps})
    for p in touched:
        (mr.TREE / p).write_text(texts[p], encoding="utf-8")
    proc = subprocess.run([mr.PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=line",
                           *mr.files_for(k), "-k", k], cwd=mr.TREE, capture_output=True,
                          text=True, env=mr._env(), timeout=900)
    for p in touched:
        (mr.TREE / p).write_text(pristine[p], encoding="utf-8")
    errs = [ln for ln in proc.stdout.splitlines() if re.search(r"\.py:\d+: \w+", ln)]
    first = errs[0] if errs else proc.stdout.strip().splitlines()[-1]
    first = re.sub(r"^.*/tree/", "", first)
    print(f"{name[:48]:48} exit {proc.returncode} | {first[:170]}", flush=True)
