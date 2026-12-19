# Requirements — taskboard — incR3 (batch 2026-12-18-batch-02): split into incR3a and incR3b

**This file defines no requirement.** At E3, R3 was split by R-E1-B9-7 and R-E3-B9-17 (finding
E3-R3-8) because it held 6 source files and 109 requirements, over the cap of 4 files and the
~80 bound:

- **`incR3a/01-requirements.md`** — the postmortem view: US-5906, HLR-5970..HLR-5983, their LLRs,
  AT-5970..AT-5983; TC-7400..TC-7468 less TC-7460, and its E3 additions TC-7490..TC-7492
  (LLR-5974.7, LLR-5982.9; TC-7490 is LLR-5982.5's id since TC-7460 moved). Files:
  `postmortem_view.py` (new), `app.py`, `keymap.py`, `modals.py` (the `P` list's `r`), the
  README row. 85 requirements.
- **`incR3b/01-requirements.md`** — the H section and the «Closed projects» table: US-5907,
  HLR-5984..HLR-5988, their LLRs, AT-5984..AT-5988; TC-7469..TC-7489, TC-7460 (moved here from
  R3a as the integration case of `H` on the postmortem, R-E3-B9-17) and TC-7493 (LLR-5984.7).
  Files: `report_html.py`, `report_workspace.py`. 27 requirements.
- **The order is R3a, then R3b**: R3b imports R3a's pure names (`axis_span`, `per_stage`, the
  None rule, the copy) and never re-implements them.

Every id kept its number where it moved. Each increment has its own `01-requirements.md`,
`graph-baseline-*.cw.md`, `graph-*.cw.md`, `02-test-cases-*.md`, `examples/` (R3b's script runs
R3a's in memory) and `e3-corrections.md` (the ruling applied to each finding of
`incR3/e3-review.md`, and where).

The E1 text of this file (109 requirements, 6 source files) is kept in git:
`git show 509715b:.dev-flow/2026-12-18-batch-02/incR3/01-requirements.md`. The other incR3
records stay as E1 and E3 wrote them: `e1-notes.md` (R-E1-R3-1..15 and I-R3-1..4, cited by both
increments; its E3 status section notes what E3 changed), `examples/` (E1's),
`graph-baseline-R3.cw.md`, `graph-R3.cw.md`, `02-test-cases-R3.md` and `e3-review.md`.
