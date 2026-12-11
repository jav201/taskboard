# E4 deviations and rulings — incB1

The implementer (DeepSeek v4 Pro via Hermes) followed the graph with no deviation. It
reported four findings where the requirement thresholds, written before any run, disagreed
with the product.

- **R-E4-1 (F1) — the kanban finish candidate counts without the due it replaces.**
  - Retail RAG's finish is on its due. So the finish candidate omits `project due +12d`
    (LLR-5102.1), and at 118 it fits with the same milestone run as the bare candidate.
  - The graph draws it. The E1 threshold had predicted "no `ends` at 118", by counting the
    omitted due among the other facts.
  - Nothing is lost: the date and "on the due" say what the due fact said. So the graph
    stands.
  - The definition of "other facts" and the LLR-5101.1 threshold are amended. AT-5101 now
    names 80 only.
- **R-E4-2 (F2) — Data Warehouse fits at 118.**
  - In `kg_board`'s default modes, Data Warehouse's row fits at 118 with its `ends` fact,
    on base too. The E1 threshold had carried R-E5-8's list, which was measured with Data
    Warehouse in `together` mode, from batch 1.
  - The LLR-5101.2 threshold is now stated as the rule: every band keeps every fact it
    draws without the finish. Only the bands that do shed are named.
- **R-E4-3 (F3) — the milestone title at 80 is shed by `band_milestone_facts`, as on base.**
  - At 80 Retail RAG's run reads `◆ Nov 1 · in 12d`: the 14-character title needs 31 cells
    and has 16.
  - That is the shipped milestone layout (out of scope). The threshold says `◆ Nov 1` run.
- **R-E4-4 (F4) — the tests that pin the batch-1 layout at narrow or mid widths are
  re-baselined.**
  - `test_project_finish.py::test_AT_5013_the_bands_through_keys[80]`: at 80 `ends` is now
    shed first.
  - `test_chainmap.py::test_TC_801_*` and `test_TC_802_*`: the C-2b oracle frames at 118
    and 80 were regenerated in batch 1 (R-E5-5) with `ends` first. They are regenerated
    again from the product.
  - `test_kanban_milestones.py::test_AT_603_*` at 160: Website Redesign's band now drops
    `ends` so the milestone keeps its title, `◆ Dec 20 Launch new homepage · in 10d`.
    That is R-OWN-1's intent: the finish yields to the band's existing facts.
  - TC-5163 still passes (fixture F at 118 keeps every `ends`), contrary to the brief's
    prediction.
