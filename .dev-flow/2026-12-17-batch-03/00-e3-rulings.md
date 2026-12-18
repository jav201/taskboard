# E3 rulings — batch 2026-12-17-batch-03 (conductor, Opus 5.5)

Four MiniMax-M4 reviewers ran in parallel, one per increment. The reviews are in `inc*/e3-review.md`.

| inc | BLOCKER | MAJOR | MINOR |
|---|---|---|---|
| G1 | 1 | 7 | 3 |
| G2 | 2 | 6 | 13 |
| G3 | 4 | 9 | 2 |
| G4 | 2 | 5 | 7 |

## R-E3-1. Blanket ruling

- **Every BLOCKER and MAJOR is accepted with the reviewer's proposed fix,** except where R-E3-2 to
  R-E3-4 pin it otherwise.
- **A `design-gap` fix updates both the requirements and the graph.** The graph is re-linted to
  `not read=0`.
- **MINOR findings go to E4 as addenda,** except text fixes to a requirement, which the correction
  pass applies.

## R-E3-2. Where a task's stage is stored (E3-G1-1, E3-G2-1)

- The stage is the `Task.stage: str | None` FIELD (incG1).
- `extra["stage"]` is read only as a legacy value when the field is absent from the file.
- Every writer sets the field, incG2's `t:` included.

## R-E3-3. The one selection seam (E3-G2-2, E3-G3-1, E3-G3-4)

- **`TaskboardApp.stage_sel`** is the one selection in the stage gantt. Its forms:
  - `("stage", project_id, stage_id)`;
  - `("task", task_id)`;
  - `("entry", project_id, entry_id)`;
  - `None`.
- **incG3** sets it from the drawn rows.
  - `views.stage_gantt(...)` returns the frame plus its geometry: the row → selection map.
  - The app holds `stage_sel` and the key handling.
  - `render_view`'s gantt branch dispatches to `stage_gantt` when the board in scope holds stages.
    A board without stages draws the shipped gantt, byte for byte.
- **incG2** reads `stage_sel` to place an entry. It never defines `selected_entry_id` or
  `selected_stage_id`. Until incG3 lands, incG2's tests set `stage_sel` directly.

## R-E3-4. A read-only read of other boards (E3-G4-1)

- The start notice reads every active board without writing anything, not even a `.corrupt`
  sidecar. For a board that cannot be read, use a reader that never writes, as the reviewer
  proposes.
- **For the owner:** the same `peek_board` path serves the agenda `A`, the list `N` and batch 5's
  lens.
  - Today it writes a `.corrupt` backup beside a board that is already corrupt.
  - This is pre-existing and protective, but it is a write.
  - It is recorded for the batch end and the backlog, so it is not lost.

## R-E3-5. Tasks with no stage in the stage gantt (incG3's corrector found that R-E1-2's `>` cannot be reached)

- When a project with stages holds tasks that have no stage, incG3 draws them in a group
  `no stage`, after the project's stages, with the same row grammar as a stage's tasks.
- `>` on such a task puts it in the project's first stage. `<` refuses.
- A project with no stages draws as today. The byte-identical requirement for a board without
  stages stands.

## R-E3-6. Test-case ids renumbered (E3 found an overlap)

- incG1 ran past its TC block (6301–6340) into incG2's (6341–6380). incG1's TC-6341 to TC-6353 are
  renumbered to TC-6501 to TC-6513 before E4. No test exists yet.
- incG3's new cases use TC-6480 to TC-6491, which overlap nothing.

## R-E3-7. Accepted from the correctors

- incG3 grows to 58 requirements. That is above the 25–45 guide and under the cap of 80. The
  splits came from making every requirement have one `shall`.
- incG4's Roadblock dates are ISO strings read through `parse_iso`, matching the I-G2-1 amendment.
- The incG2 seam, `E` on another board's row in a lens, places nothing for now. It is listed for
  E4 as an addendum. The lens refuses edit keys on another board's rows anyway.

## R-E4-1. incG2's mutant survivors (first pass 43/45)

- **F-1 (HLR-5713, the one-strip guard in `action_entry_strip`).** The key path cannot reach it:
  the strip's input takes `E` as text, and `check_action` refuses `entry_strip` while a strip is
  open. The guard is still a real code path, for example the command palette.
  - Add a test that calls `action_entry_strip()` twice and asserts there is ONE strip.
  - Re-run the mutant and append the ruled re-run.
- **F-2 (LLR-5711.3, the list check in `project_entries`).** EQUIVALENT: the reader's catch-all
  already turns a non-list into `()`, the required result.
  - The NC is rewritten to a change that can be observed: drop the catch-all, so a non-list
    raises and the test goes RED.
  - The equivalence and the proof are recorded in the transcript's ruled section.
- **Tool note for the batch end.** `trace_check` reads only the FIRST id of a §9 amended-canon
  table row. Every amended id in such a row gets its case row at the batch end, in this batch and
  in batches 5 and 6.

## R-E4-2. incG4 at integration

- **The `e`/`E` row in `PRESENT_KEYS`** (`keymap.py`, slice unit 10) lands at integration:
  `PresentKey((("e", "entries"), ("E", "entries")), "e E", "show / hide the entries", "CURATE")`.
  The brief had left out `keymap.py`. incG4 now uses 4 source files: `app.py`, `views.py`,
  `report_deck.py` and `keymap.py`.
- **Archived projects** are not counted by the start notice, as the lens and tags leave them out.
- **The examples' mirror** takes a roadblock's `next` from its latest follow-up, incG2's rule
  (R-E4-1, E3-G2-10).
- **E3-G4-9.** At small heights, view 3's LOG block shortens before projects are cut, and below 2
  rows it is not drawn. This rule is written into LLR-5735.2 and the graph at integration.

## R-E4-3. incG3 at integration

- **Where an example and a requirement disagree, the requirement wins.** The examples are
  recomputed:
  - the 80-column OPEN ROADBLOCKS rule cut to the frame (LLR-5728.3);
  - no THREAD below 45 rows (LLR-5726.4);
  - the shipped header dropping the summary at 80.
- **F1.** An entry whose date cannot be read is dropped by incG2's reader, which is the one reader
  (I-G2-1). LLR-5729.4 is amended so such an entry is not counted. Nothing raises.
- **F2.** `E` is refused in a lens (R-E3-7). LLR-5727.9's lens targets are amended to that refusal,
  and `stage_sel` stays unchanged.
- **The law-guard re-baselines** are integration items. Each is computed, never typed:
  - the README rows for `<` and `>`;
  - `KEYBAR_BASE`;
  - the markup-census exemption key;
  - `len(KEYMAP)` of 73.
- **E3-G3-15.** The `▌` board mark shows on a focused project inside a lens. The implementer's
  choice is accepted.
- **F5, backlog.** 500 open roadblocks in one project take about 580 ms per frame. The fixture
  frame takes about 16 ms, and a log is capped at 1,000 entries.
