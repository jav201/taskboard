#!/usr/bin/env python3
"""Ruled re-run of incG3's three first-pass survivors (conductor ruling, E5 second fix
round, batch 2026-12-17-batch-03). Generated evidence, never typed by hand.

It drives `mutant_runner.py` (this folder) UNCHANGED, with three overrides only, as
incG2's `e4-ruled-rerun.py` did (the runner has no per-mutant selector, and run whole it
would overwrite the first-pass transcript):
- `REPO` is the tree this file sits in (the E5 fix worktree), not the first pass's;
- `OUT` is a file in the scratch folder: the first-pass transcript is never written;
- `MUTANTS` is the ruled subset below — the runner's own mutants, unchanged (no product
  line they anchor on moved: every incG3 fix of this round is a test strengthening).

The subset:
1. `LLR-5721.1 ...` (F-1) — `if blocked:` -> `if True:`; now seen by the new TC-6381 node
   (App móvil focused: 0 blocked stages).
2. `LLR-5727.9 ...` (F-2) — `_entry_selection` hands `("task", selected_task_id)`; now
   seen by TC-6486's spy on the selection `strip.echo_entry` receives.
3. `LLR-5729.3 ...` (F-3) — `escape(cut.rstrip())`; now seen by TC-6413 checking every
   occurrence of the hostile name, the focus suffix included.

Usage: HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d>
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mutant_runner", HERE / "mutant_runner.py")
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)          # reads sys.argv[1] as its scratch folder

mr.REPO = HERE.parents[3]            # evidence -> incG3 -> batch -> .dev-flow -> repo root
mr.OUT = mr.SCRATCH / "ruled-rerun.txt"


def _pick(prefix: str):
    (m,) = [m for m in mr.MUTANTS if m[0].startswith(prefix)]
    return m


def main() -> int:
    mr.MUTANTS[:] = [_pick("LLR-5721.1 "), _pick("LLR-5727.9 "), _pick("LLR-5729.3 ")]
    return mr.main()


if __name__ == "__main__":
    raise SystemExit(main())
