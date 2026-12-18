#!/usr/bin/env python3
"""Ruled re-run of incG4's three first-pass survivors (conductor ruling, E5 second fix
round, batch 2026-12-17-batch-03). Generated evidence, never typed by hand.

It drives `mutant_runner.py` (this folder) UNCHANGED, with three overrides only, as
incG2's `e4-ruled-rerun.py` did (the runner has no per-mutant selector, and run whole it
would overwrite the first-pass transcript):
- `REPO` is the tree this file sits in (the E5 fix worktree), not the first pass's;
- `OUT` is a file in the scratch folder: the first-pass transcript is never written;
- `MUTANTS` is the ruled subset below.

The subset:
1. `LLR-5733.5 ...` (F-1) — the runner's own mutant, unchanged (the notice cut with
   `len()`); now seen by the new TC-6431 node, a line of 40 CJK glyphs.
2. `LLR-5737.3 ...` (F-2) — the same defect re-anchored on the fixed code. F-4's fix makes
   `action_export` read the entry rows through the presented board
   (`present_entries_data(self._board, ids, today)`, the hidden-task rule needs the tasks
   the proxy drops), so the first pass's anchor line moved; the scope still comes from
   the proxy's projects (`ids`). The mutant iterates the source board's projects instead
   of the deck's: the mutated lines are byte-identical to the first pass's mutant. Now
   seen by TC-6446's spy on the dict handed to `report_deck.render`.
3. `LLR-5738.3 ...` (F-3) — the runner's own mutant, unchanged (`_entry_flat` returns
   `str(value)`); now seen by the TC-6450 nodes on a CR/LF/TAB project, stage and board
   name (notice, view 3 suffix, deck).

Usage: HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d>
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mutant_runner", HERE / "mutant_runner.py")
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)          # reads sys.argv[1] as its scratch folder

mr.REPO = HERE.parents[3]            # evidence -> incG4 -> batch -> .dev-flow -> repo root
mr.OUT = mr.SCRATCH / "ruled-rerun.txt"

FIXED_SCOPE = ('                ids = tuple(p.id for p in proxy.projects)\n'
               '                for pid, rows in present_entries_data(self._board, ids, today)'
               '.items():\n')


def _pick(prefix: str):
    (m,) = [m for m in mr.MUTANTS if m[0].startswith(prefix)]
    return m


def main() -> int:
    first = _pick("LLR-5737.3 ")
    ((path, old, new),) = first[1]
    assert old == mr.EXPORT_SCOPE, old
    rehomed = (first[0] + " (re-anchored on the E5 fix)", [(path, FIXED_SCOPE, new)], first[2])
    mr.MUTANTS[:] = [_pick("LLR-5733.5 "), rehomed, _pick("LLR-5738.3 ")]
    return mr.main()


if __name__ == "__main__":
    raise SystemExit(main())
