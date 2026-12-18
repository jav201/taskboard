#!/usr/bin/env python3
"""Ruled re-run of incG2's two first-pass survivors (conductor ruling R-E4-1, batch
2026-12-17-batch-03). Generated evidence, never typed by hand.

It drives `mutant_runner.py` (this folder) unchanged, with three overrides only:
- `REPO` is the tree this file sits in (the E4 integration worktree), not the first pass's;
- `OUT` is a file in the scratch folder: the first-pass transcript is never written;
- `MUTANTS` is the ruled subset below.

The subset:
1. `HLR-5713 ...` — the runner's own mutant, unchanged (F-1: the one-strip guard dropped).
   Its `-k` (`tc_6349 or tc_6350 or tc_6351`) now selects the new TC-6349 node that calls
   `action_entry_strip()` twice.
2. `LLR-5711.3 ...` — the runner's own first-pass mutant, unchanged (F-2: the list check
   dropped). Re-run as the equivalence evidence: it must SURVIVE.
3. `LLR-5711.3 (NC rewritten ...)` — the rewritten NC: the list check dropped AND the
   reader's catch-all dropped (its `except Exception` re-raises), so a non-list is iterated
   as a list and nothing absorbs the error.
4. `probe: catch-all only` — not an NC: the catch-all dropped with the list check kept, run
   to show which half the rewritten NC needs.

After the battery, an equivalence probe calls `entries.project_entries` on a project whose
stored `entries` is each JSON non-list kind (number, float, bool, string, object, null)
under the pristine reader, the first-pass mutant and the rewritten NC.

Usage: HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d>
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mutant_runner", HERE / "mutant_runner.py")
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)          # reads sys.argv[1] as its scratch folder

mr.REPO = HERE.parents[3]            # evidence -> incG2 -> batch -> .dev-flow -> repo root
mr.OUT = mr.SCRATCH / "ruled-rerun.txt"

LIST_CHECK = "        if not isinstance(raw, list) or len(raw) > ENTRIES_MAX:\n"
NO_LIST_CHECK = "        if raw is None or len(raw) > ENTRIES_MAX:\n"     # the first pass's
CATCH_ALL = "        return tuple(out)\n    except Exception:\n        return ()\n"
NO_CATCH_ALL = "        return tuple(out)\n    except Exception:\n        raise\n"


def _pick(prefix: str):
    (m,) = [m for m in mr.MUTANTS if m[0].startswith(prefix)]
    return m


HLR_5713 = _pick("HLR-5713 ")
LLR_5711_3 = _pick("LLR-5711.3 ")
assert LLR_5711_3[1] == [(mr.ENTRIES, LIST_CHECK, NO_LIST_CHECK)], LLR_5711_3[1]
REWRITTEN = ("LLR-5711.3 (NC rewritten, R-E4-1 F-2) iterate a non-list as a list with the "
             "reader's catch-all dropped",
             [(mr.ENTRIES, LIST_CHECK, NO_LIST_CHECK), (mr.ENTRIES, CATCH_ALL, NO_CATCH_ALL)],
             "tc_6343")
CATCH_ONLY = ("probe: catch-all only (list check kept) — not an NC",
              [(mr.ENTRIES, CATCH_ALL, NO_CATCH_ALL)], "tc_6343")


def _apply(text: str, replacements) -> str:
    for _path, old, new in replacements:
        assert text.count(old) == 1, old
        text = text.replace(old, new, 1)
    return text


PROBE = r'''
from taskboard import entries
from taskboard.models import Project
for name, value in (("number", 7), ("float", 3.5), ("bool", True), ("string", "abc"),
                    ("object", {"id": "a", "kind": "note", "at": "2026-12-17", "text": "x"}),
                    ("null", None)):
    project = Project.from_dict({"id": "p", "name": "P", "entries": value})
    try:
        print(f"    {name:<7} {value!r:<62} -> {entries.project_entries(project)!r}")
    except Exception as exc:
        print(f"    {name:<7} {value!r:<62} -> RAISES {type(exc).__name__}: {exc}")
'''


def equivalence_probe() -> list[str]:
    path = mr.TREE / mr.ENTRIES
    pristine = path.read_text(encoding="utf-8")
    lines = ["equivalence probe: entries.project_entries on each JSON non-list stored value"]
    try:
        for label, reps in (("pristine reader", []),
                            ("first-pass mutant (list check dropped)", LLR_5711_3[1]),
                            ("rewritten NC (list check and catch-all dropped)", REWRITTEN[1])):
            path.write_text(_apply(pristine, reps), encoding="utf-8")
            proc = subprocess.run([mr.PY, "-c", PROBE], cwd=mr.TREE, capture_output=True,
                                  text=True, encoding="utf-8", env=mr._env())
            lines.append(f"  {label}: exit {proc.returncode}")
            lines.extend(proc.stdout.rstrip().splitlines())
            lines.extend(f"    stderr: {ln}" for ln in proc.stderr.strip().splitlines()[-2:])
    finally:
        path.write_text(pristine, encoding="utf-8")
    return lines


def main() -> int:
    mr.MUTANTS[:] = [HLR_5713, LLR_5711_3, REWRITTEN, CATCH_ONLY]
    code = mr.main()
    if code != 0:
        return code
    probe = equivalence_probe()
    with mr.OUT.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(probe) + "\n")
    print("\n".join(probe))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
