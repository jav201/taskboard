#!/usr/bin/env python3
"""E4 mutfix pass, batch 2026-12-18-batch-01, P0 + P1 (R-E4-B8-20).

Reuses `e4_mutants_p0p1.py` as is: its MUTANTS (the exact anchors), `prepare` (a scratch tree)
and `run_one` (the battery's own verdict: the requirement's TC tests, `-x -k TC_<n>`). Nothing in
the first pass's table or JSON is touched; the re-run writes `e4-mutfix-p0p1.json`.

usage:  python e4_mutfix_p0p1.py redgreen <REQ> <pytest node or -k expr ...>
            one scratch tree; runs the given tests on the pristine tree (GREEN expected), then
            with the mutant applied by the runner's anchor (RED expected), printing both runs
        python e4_mutfix_p0p1.py probe <REQ> <probe_test_file.py>
            an equivalence probe run on the pristine tree and on the mutant; its PROBE lines
            must be identical
        python e4_mutfix_p0p1.py rerun <REQ,REQ,...>
            the battery's verdict for the named survivors, written to e4-mutfix-p0p1.json
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e4_mutants_p0p1 as R  # noqa: E402

SCRATCH = Path("/tmp/e4mutfix")
OUT_JSON = Path(__file__).with_name("e4-mutfix-p0p1.json")


# The re-check of the first pass's n/a LLR-5804.3a: the NC's observable half ("its render ends
# `y notices`") has a minimal edit after all — `#statusline` paints the counter after the
# outcome (the `#counter` span left as it is). Not the full structural merge; recorded as such.
EXTRA = {
    "LLR-5804.3a": dict(
        req="LLR-5804.3a", nc="paint the counter inside #statusline (TC-6625) — approximated: "
        "#statusline paints the counter text after the outcome", file="taskboard/ribbon.py",
        edits=[("        self.update(format_outcome(self._text, self._undo, self._content_width()))\n",
                "        _c = getattr(self.app, \"_counter_text\", None)\n"
                "        self.update(Text.assemble(format_outcome(self._text, self._undo, "
                "self._content_width()), \"  \", _c(self.screen) if _c else \"\"))\n")],
        tcs=[6625], group="P0", serial=False, note="first pass n/a (structural); approximated"),
}


def mutant(req: str) -> dict:
    if req in EXTRA:
        return EXTRA[req]
    found = [m for m in R.MUTANTS if m["req"] == req]
    assert len(found) == 1, req
    return found[0]


def anchors_ok(m: dict) -> list[str]:
    text = (R.REPO / m["file"]).read_text(encoding="utf-8")
    return [f"anchor matches {text.count(old)}x: {old[:70]!r}" for old, _ in m["edits"]
            if text.count(old) != 1]


def pytest(tree: Path, args: list[str]) -> int:
    env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4fixhome-"), "PYTHONDONTWRITEBYTECODE": "1"}
    cmd = [R.PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=line", "-rfs", *args]
    print("$", " ".join(cmd[2:]), flush=True)
    p = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, timeout=R.TIMEOUT)
    print(p.stdout.rstrip()[-3000:], flush=True)
    print(f"exit {p.returncode}", flush=True)
    return p.returncode


def redgreen(req: str, args: list[str]) -> int:
    m = mutant(req)
    bad = anchors_ok(m)
    if bad:
        print(req, "ANCHOR-MISSING", bad)
        return 2
    tree = SCRATCH / req.replace(".", "_")
    R.prepare(tree)
    src = tree / m["file"]
    pristine = src.read_text(encoding="utf-8")
    print(f"== {req} pristine ({m['file']})")
    green = pytest(tree, args)
    text = pristine
    for old, new in m["edits"]:
        assert text.count(old) == 1
        text = text.replace(old, new, 1)
    src.write_text(text, encoding="utf-8")
    try:
        print(f"== {req} mutant applied: {m['nc']}")
        red = pytest(tree, args)
    finally:
        src.write_text(pristine, encoding="utf-8")
    print(f"== {req}: pristine exit {green} ({'GREEN' if green == 0 else 'NOT GREEN'}), "
          f"mutant exit {red} ({'RED' if red == 1 else 'NOT RED'})")
    return 0 if (green == 0 and red == 1) else 1


def probe(req: str, probe_file: str) -> int:
    """An equivalence probe: the probe (a pytest file printing `PROBE ...` lines) runs on the
    pristine tree and with the mutant applied; the two runs' PROBE lines must be identical."""
    m = mutant(req)
    tree = SCRATCH / f"probe_{req.replace('.', '_')}"
    R.prepare(tree)
    dest = tree / "tests" / Path(probe_file).name
    dest.write_text(Path(probe_file).read_text(encoding="utf-8"), encoding="utf-8")
    src = tree / m["file"]
    pristine = src.read_text(encoding="utf-8")
    seen = {}
    for label in ("pristine", "mutant"):
        text = pristine
        if label == "mutant":
            for old, new in m["edits"]:
                assert text.count(old) == 1
                text = text.replace(old, new, 1)
        src.write_text(text, encoding="utf-8")
        env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4fixhome-"), "PYTHONDONTWRITEBYTECODE": "1"}
        p = subprocess.run([R.PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-s", "--tb=short",
                            f"tests/{dest.name}"], cwd=tree, env=env, capture_output=True, text=True,
                           timeout=R.TIMEOUT)
        src.write_text(pristine, encoding="utf-8")
        lines = [ln for ln in p.stdout.splitlines() if ln.startswith("PROBE")]
        seen[label] = lines
        print(f"== {req} probe on the {label} tree: exit {p.returncode}")
        print("\n".join(lines))
        if p.returncode != 0:
            print(p.stdout[-2000:])
    same = seen["pristine"] == seen["mutant"] and seen["pristine"]
    print(f"== {req}: PROBE lines {'IDENTICAL' if same else 'DIFFER'} "
          f"({len(seen['pristine'])} / {len(seen['mutant'])})")
    return 0 if same else 1


def rerun(reqs: list[str]) -> int:
    done = json.loads(OUT_JSON.read_text()) if OUT_JSON.exists() else []
    done = {r["req"]: r for r in done}
    pristine_cache = {f: (R.REPO / f).read_text(encoding="utf-8")
                      for f in {m["file"] for m in [*R.MUTANTS, *EXTRA.values()] if m["file"]}}
    for req in reqs:
        m = mutant(req)
        bad = anchors_ok(m)
        if bad:
            r = {"req": req, "nc": m["nc"], "group": m["group"], "result": "ANCHOR-MISSING",
                 "detail": "; ".join(bad), "seconds": 0}
        else:
            tree = SCRATCH / f"rerun_{req.replace('.', '_')}"
            R.prepare(tree)
            r = R.run_one(m, tree, pristine_cache)
        done[req] = r
        OUT_JSON.write_text(json.dumps(list(done.values()), indent=1, ensure_ascii=False))
        print(f"{r['result']:14s} {req:12s} {r.get('seconds', 0):6}s  {r.get('tests', '')}  "
              f"{r.get('detail', '')}", flush=True)
    return 0


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "redgreen":
        raise SystemExit(redgreen(sys.argv[2], sys.argv[3:]))
    if mode == "probe":
        raise SystemExit(probe(sys.argv[2], sys.argv[3]))
    raise SystemExit(rerun(sys.argv[2].split(",")))
