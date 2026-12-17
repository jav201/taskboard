# E3 corrections — incT2 (batch 2026-12-17-batch-01)

Applied findings: E3-T2-1 (BLOCKER), E3-T2-2..E3-T2-6 (MAJOR), E3-T2-7..E3-T2-11 (MINOR text
fixes). Deferred to E4: E3-T2-12, E3-T2-13.

## Per-finding changes

- **E3-T2-1** — LLR-5617.4 threshold now names both README oracles
  (`tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat` and
  `tests/test_readme.py::test_TC_120_every_key_the_readme_documents_is_bound`) and the
  `tests/test_readme.py` `spelled` re-baseline (`"K,shift+up": "K"`, `"J,shift+down": "J"`);
  HLR-5617 validation, §6 slice unit 6 (`tests/test_readme.py` added as test re-baseline),
  §6 count and §8 note/tests paragraph updated; graph node `README.key_table` updated; no new
  examples keys.
- **E3-T2-2** — HLR-5614, LLR-5614.4, Scope/In, Scope/Not in and the Presentation-order
  definition now state the true invariant: `present_rank` values unchanged, ranked projects
  keep rank order, unranked projects keep the shipped board-order tie-break and follow a move;
  AT-5614 and §6 unit 6 wording updated; graph `TaskboardApp.action_project_move` func/AT-5614
  example and `Project.present_rank` entity updated; baseline `present_order` example updated;
  examples keys `present.unranked_ranks_before`, `present.unranked_ranks_after`,
  `present.unranked_order_before`, `present.unranked_order_after`,
  `present.unranked_board_order_after`; outcome template now says the presentation's ranked
  projects keep their rank.
- **E3-T2-3** — LLR-5617.3 threshold now requires `fit_bar`/`key_bar_plain` at 196/194/118/80
  (K/J shown at 196/194/118) and records the width outputs; HLR-5617 validation, AT-5617 and
  §6 unit 5 (rows placed after `z`, before `F`) updated; graph `KEYMAP` func/TC-5963 example
  and the kanban key-bar interface entity updated; examples keys `keys.bar.widths` (196, 194,
  118, 80: `plain`, `dropped`, `shows_K`, `shows_J`),
  `keys.bar.kanban_more_has_up`/`_down`, `keys.bar.kanban_palette_has_up`/`_down`,
  `keys.bar.gantt_more_has_neither`, `keys.bar.kanban_primary_has_neither` (computed with the
  two rows temporarily installed after `z`).
- **E3-T2-4** — LLR-5614.3 (statement/threshold/NC) and AT-5614 now quote the painted renderer
  output at 118×30; HLR-5614 validation updated; graph `TaskboardApp.action_project_move`
  AT-5614 example and baseline `_kanban_matrix`/`_kanban_lanes` examples updated; examples keys
  `propagation.before.matrix_rows`, `propagation.before.kanban_lanes`,
  `propagation.after.matrix_rows`, `propagation.after.kanban_lanes` recomputed from
  `views._kanban_matrix` / `views._kanban_lanes` (Inbox row/lane and clipped names included).
- **E3-T2-5** — HLR-5616 traceability/validation, LLR-5616.2 and AT-5616 now use the tall
  26-project matrix fixture at 80×24 where row 27 ≥ viewport height 22, with
  `scroll_offset.y` 7 > 0 and the row inside `[7, 29)`; graph
  `TaskboardApp.action_project_move` AT-5616 example, `TaskboardApp.selected_task_id` entity
  and baseline `_scroll_selected_into_view` example updated; examples keys `selection.tall_80`
  (`size`, `presentation`, `project_count`, `selected_task`, `viewport_height`, `row_before`,
  `top_before`, `row_after`, `top_after`, `in_view`, `row_ge_viewport`).
- **E3-T2-6** — Definitions/LLR-5618.4 threshold now covers top/bottom/save-failed literal
  notices and title `Order` / `Undo` with `markup=False`; §6 units 2 and 3 state
  `markup=False` and title `Order`/`Undo` on every notify (including refusal and save-failure
  branches); graph `TaskboardApp.action_project_move` func and AT-5618 examples, and the board
  file entity, updated; examples keys `literal.top`, `literal.bottom`,
  `literal.save_failed`.
- **E3-T2-7** — LLR-5611.3 NC parenthetical corrected from `{"p-old": 5}` to `{"p-old": 4}`;
  no graph/examples change.
- **E3-T2-8** — §6 slice unit 4 and graph `TaskboardApp.BOARD_ACTIONS` node corrected: only
  the four-seat tests read `BOARD_ACTIONS`; no production code consults it and `check_action`
  does not use it.
- **E3-T2-9** — Outcome notice reworded to remove the Lanes view claim (`the kanban and the
  gantt keep this order`); definitions, LLR-5618.4 threshold, §6 unit 6 README sentence, graph
  `TaskboardApp.action_project_move` AT-5618 example, and examples keys `messages.outcome_up`,
  `messages.outcome_down`, `literal.outcome` updated (from the compute template).
- **E3-T2-10** — Scope/In, HLR-5616, LLR-5616.1 and AT-5616 now scope the selection-stays law
  to a task the view draws and state the shipped `_select_first` F-3 relocation precedence;
  graph `TaskboardApp.action_project_move` func/AT-5616 example and `selected_task_id` entity
  updated; examples key `selection.folded_80` (at 80×24 `t-app-done` relocates to
  `t-portal-high` at row 4 before any move).
- **E3-T2-11** — Definitions and LLR-5618.4 now define `<project>` as
  `views.clip(Project.name, 40)` and HLR-5618/AT-5618/§6 unit 2 updated; graph
  `TaskboardApp.action_project_move` func and AT-5618 example updated; examples keys
  `literal.long_name`, `literal.clipped_name`, `literal.long_top` (short-name notices
  unchanged).
- **E3-T2-12** — Not applied here; listed under Addenda for E4 (changes the undo restore
  algorithm and adds a duplicate-id hostile case/threshold, not a text-only requirement fix).
- **E3-T2-13** — Not applied here; listed under Addenda for E4 (needs an I-T2-1 interface
  proposal and a new delta contract, not a text-only requirement fix).

## Addenda for E4

- **E3-T2-12 (duplicate project ids on undo/restore).** Specify an identity/positional restore
  (per-id queues of objects, or an index permutation over the pre-undo list) instead of a
  `{p.id: p}` map in LLR-5615.3 / LLR-5618.2 and `action_undo`'s `project_order` branch; add a
  duplicate-id hostile case to the LLR-5615.3 / LLR-5618.2 thresholds and `examples.json`;
  update the graph `TaskboardApp.action_undo` node (and its Board restore path if changed).
- **E3-T2-13 (`Board.move_project` delta contract).** Require `delta in (-1, 1)` (any other
  value returns `False` with the order unchanged) in the graph `Board.move_project` node and a
  requirement sentence; propose the corresponding I-T2-1 wording to the conductor; add
  `delta = 0` / `delta = 2` cases to the examples if E4 adopts the contract.

## Final lint and counts

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-01/incT2/graph-baseline-T2.cw.md
not read=0 nodes=33 entities=4 edges=21
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-01/incT2/graph-proto-T2.cw.md
not read=0 nodes=6 entities=6 edges=19
```

Requirement count: **44** (9 HLR + 35 LLR; 9 AT, 35 TC, unchanged). Slice counts: 5 slice
units in 3 source files, plus `README.md` (docs) and `tests/test_readme.py` (test re-baseline).
