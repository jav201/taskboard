# Test cases — incB1, group B1 (the kanban and chain-map band rules)

Requirements: `.dev-flow/2026-12-10-batch-01/incB1/01-requirements.md`.
Rulings: `.dev-flow/2026-12-10-batch-01/00-e1-rulings.md` (R-E1-1, R-E1-2).
Id patterns for the ATs this file verifies: `HLR-5101`, `HLR-5102`.

Every expected value is taken from the requirement's example (the §1 fixtures and
the §4 thresholds) or computed in the test from the committed fixtures — never
retyped, never hand-counted.  `full` = the product itself paints the asserted
text (the real renderers, the `band_rule_facts` seat, or the app through keys).

## Case table

| requirement / alternative | example id | test name | full or partial |
|---|---|---|---|
| HLR-5101/1 | TC-5201 | test_TC_5201_the_kanban_band_sheds_ends_before_its_milestone_run | full |
| HLR-5101/2 | TC-5202 | test_TC_5202_the_chainmap_band_sheds_ends_before_its_other_facts | full |
| HLR-5101/3 | TC-5203 | test_TC_5203_the_ends_fact_keeps_its_base_place | full |
| HLR-5101/4 | TC-5204 | test_TC_5204_every_band_line_is_exactly_the_view_width | full |
| HLR-5101/5 | TC-5205 | test_TC_5205_the_196_frames_equal_the_base | full |
| HLR-5102/1 | TC-5211 | test_TC_5211_the_kanban_band_does_not_repeat_the_due | full |
| HLR-5102/2 | TC-5212 | test_TC_5212_a_late_due_is_not_repeated | full |
| HLR-5102/3 | TC-5213 | test_TC_5213_the_due_is_drawn_when_the_ends_fact_is_shed | full |
| HLR-5102/4 | TC-5214 | test_TC_5214_spare_and_over_gaps_keep_the_due | full |
| LLR-5101.1/1 | TC-5201 | test_TC_5201_the_kanban_band_sheds_ends_before_its_milestone_run (Retail RAG at 80) | full |
| LLR-5101.1/2 | TC-5201 | test_TC_5201_the_kanban_band_sheds_ends_before_its_milestone_run (Retail RAG at 118) | full |
| LLR-5101.1/3 | TC-5201 | test_TC_5201_the_kanban_band_sheds_ends_before_its_milestone_run (fixture F at 196) | full |
| LLR-5101.2/1 | TC-5202 | test_TC_5202_the_chainmap_band_sheds_ends_before_its_other_facts (kg at 118) | full |
| LLR-5101.2/2 | TC-5202 | test_TC_5202_the_chainmap_band_sheds_ends_before_its_other_facts (kg at 80) | full |
| LLR-5101.2/3 | TC-5202 | test_TC_5202_the_chainmap_band_sheds_ends_before_its_other_facts (kg at 196) | full |
| LLR-5101.3/1 | TC-5203 | test_TC_5203_the_ends_fact_keeps_its_base_place (fixture F kanban at 196) | full |
| LLR-5101.3/2 | TC-5203 | test_TC_5203_the_ends_fact_keeps_its_base_place (fixture F chain map at 196) | full |
| LLR-5101.4/1 | TC-5204 | test_TC_5204_every_band_line_is_exactly_the_view_width (three boards × 80/118/196 × both views) | full |
| LLR-5101.5/1 | TC-5205 | test_TC_5205_the_196_frames_equal_the_base (fixture F, both views) | full |
| LLR-5101.5/2 | TC-5205 | test_TC_5205_the_196_frames_equal_the_base (kg_board, both views) | full |
| LLR-5102.1/1 | TC-5211 | test_TC_5211_the_kanban_band_does_not_repeat_the_due (Retail RAG at 196) | full |
| LLR-5102.1/2 | TC-5211 | test_TC_5211_the_kanban_band_does_not_repeat_the_due (copy whose due is today) | full |
| LLR-5102.2/1 | TC-5212 | test_TC_5212_a_late_due_is_not_repeated (Retail RAG read on 2026-11-04) | full |
| LLR-5102.3/1 | TC-5213 | test_TC_5213_the_due_is_drawn_when_the_ends_fact_is_shed (Retail RAG at 80) | full |
| LLR-5102.4/1 | TC-5214 | test_TC_5214_spare_and_over_gaps_keep_the_due (fixture F at 196) | full |
| AT-5101/1 | AT-5101 | test_AT_5101_narrow_widths (multi_board key 4, Retail RAG) | full |
| AT-5101/2 | AT-5101 | test_AT_5101_narrow_widths (kg_board key 6, the LLR-5101.2 bands) | full |
| AT-5101/3 | AT-5101 | test_AT_5101_narrow_widths (every line exactly the width) | full |
| AT-5102/1 | AT-5102 | test_AT_5102_the_owners_width (Retail RAG `on the due`, no `project due`) | full |
| AT-5102/2 | AT-5102 | test_AT_5102_the_owners_width (fixture F and kg_board equal the base frames) | full |

## The tests

All tests live in `tests/test_band_shed.py` (new) except the amended TC-5163
(`tests/test_project_finish.py`).  The base frames the 196-equality thresholds
are judged against live in `tests/band_shed_base_frames.json`, written by the
committed generator `tests/make_band_shed_base_frames.py`; the tests load that
file and never retype a frame.

- **TC-5201** — `band_rule_facts`/`render_kanban`.  Retail RAG on the
  `multi_board_fixture` "main" board at 80 and 118: the milestone run head
  `◆ Nov 1` (computed from task `tr5`'s due) is drawn and no `ends` text; at
  118 the milestone title `Pilot sign-off` fits whole.  fixture F at 196:
  Portal, Signals and Refresh each draw their `ends` fact (the oracle
  `_law_text`).
- **TC-5202** — `render_chainmap` on `kg_board`.  At 118 Mobile App and Data
  Warehouse keep `open not linked` and shed `ends`; at 80 Website Redesign and
  API Platform keep it and shed `ends`; at 196 every band draws `ends`.
- **TC-5203** — fixture F at 196, kanban and chain map: every `ends` fact sits
  at the `cb239a1` cell offset (the committed base frames).
- **TC-5204** — the three boards at 80, 118 and 196, both views: every band
  line `cell_len` == width.
- **TC-5205** — fixture F and `kg_board` at 196, both views: every band line
  equals the committed `cb239a1` frame.
- **TC-5211** — `band_rule_facts`: Retail RAG at 196 has `ends Nov 1 · on the
  due` and no `project due`; a copy whose due is today has `on the due` and no
  `due today`.
- **TC-5212** — `band_rule_facts`: Retail RAG read on 2026-11-04 draws
  `ends Nov 1 · on the due` and NO `project 3d late`; the rendered band line keeps
  the milestone's `3d late` (amended at the batch end by R-OWN-3, the owner's verdict i2).
- **TC-5213** — `render_kanban`: Retail RAG at 80 draws `project due +12d` and
  no `ends` (the due is never lost entirely).
- **TC-5214** — `render_kanban`: fixture F at 196 — Portal (`3d spare`) and
  Signals (`▲3d over`) keep their `project due …` fact.
- **AT-5101** — black-box, keys `4` and `6` at 80x24 and 118x30.
- **AT-5102** — black-box, keys `4` and `6` at 196x62, against the committed
  base frames.
- **TC-5163** (amended under R-E1-1, in `tests/test_project_finish.py`) — the
  width invariant stays; the "at 118 every band shows its `ends` fact whole"
  claim is dropped; the `carries a ◆` legend flag invariant stays.

## Gaps and discrepancies left open (for the E1 designer / conductor)

These are threshold values that the committed fixtures do not reproduce; each is
asserted exactly as the requirement writes it, so the GREEN run will surface
them.  The RED transcript (`evidence/e4-incB1-red.txt`: 8 failed, 6 passed) shows the shed
and due tests failing on the base for the right reason (the base keeps `ends` first
and repeats the due); TC-5203, TC-5204 (x3), TC-5212 and TC-5214 are regression
guards the base already satisfies, so they pass there (E5-B1-2).

1. **kg_board TODAY**: the requirements and the conductor's card say
   `kg_board` TODAY is 2026-10-20; the committed fixture is
   `kg_board.TODAY == 2026-09-30`.  The tests use the committed value
   (`kg_board.TODAY`), never a retyped date.  The shedding decisions are
   today-invariant (verified), so only the base-frame dates differ.
2. **LLR-5101.2 at 118**: the threshold names "Mobile App and Data Warehouse";
   on the committed `kg_board` only Mobile App's full facts (it carries the
   `━ critical chain`) fail to fit at 118 — Data Warehouse fits with ~8 cells
   of slack, so a faithful `_chainmap_band_rule` keeps its `ends` at 118.
3. **LLR-5101.2 at 80**: the threshold names "Website Redesign and API
   Platform"; the same rule also sheds `ends` for Data Warehouse and Ops &
   Security at 80 (Mobile App sheds `ends` but still drops `open not linked`).
4. **LLR-5101.1 at 118 / AT-5101**: the threshold says Retail RAG sheds `ends`
   at 118.  Under the graph-proto rule together with R-E1-2 (the `on the due`
   due is dropped), Retail RAG's finish candidate fits at 118, so its `ends`
   stays and its `project due` is dropped — the opposite of the threshold's
   "no `ends` at 118".  At 80 the title `Pilot sign-off` does not fit (only
   `◆ Nov 1 · in 12d` is drawn).
5. **LLR-5101.5 / AT-5102 at 196**: the threshold says every `kg_board` band
   equals the base at 196, but HLR-5102 drops the `project due` of Mobile App
   and Data Warehouse (both `on the due`, due ≥ today) at 196 — so those two
   kanban bands legitimately differ from the base frame.
