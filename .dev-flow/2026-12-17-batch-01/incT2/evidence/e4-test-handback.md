# E4 tester hand-back — incT2 (kanban project order)

Files written (no change under `taskboard/`; no git state changed):
- `.dev-flow/2026-12-17-batch-01/incT2/02-test-cases-T2.md` (case table: HLR-5611..5619, LLR-5611.1..5619.5, AT-5611..5619)
- `tests/test_project_order.py` (layer-0, key seat, README: TC-5941..5943, 5951..5954, 5961..5964, 5969)
- `tests/test_project_order_app.py` (pilot: TC-5944..5960, 5965..5968, 5970..5975, AT-5611..AT-5619)
- `tests/project_order_fixture.py` (fixture builder loading the committed `examples.json`)
- `tests/test_readme.py` (re-baselined `spelled` map only: `"K,shift+up": "K"`, `"J,shift+down": "J"`)
- E4 addenda applied to `01-requirements.md`, `examples/compute_examples.py`, `examples/examples.json`
  (regenerated: `undo.duplicate_ids`, `hostile_deltas`), `graph-proto-T2.cw.md` (both lint
  `not read=0`), plus definitions/LLR-5615.3/LLR-5618.2/LLR-5618.3 (E3-T2-12, E3-T2-13).

## trace_check (run from the repository root)

Command:
`python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md --tests tests --ids 'HLR-561*' 'LLR-561*' 'AT-561*' 'TC-59[4-7]*'`

Output:
```
trace_check: 44 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

## RED transcript — `tests/test_project_order.py` (cwd = base worktree)

```
/home/javierg/github/taskboard-wt/t2-test/taskboard/__init__.py
FFFFFFFFFFFF                                                             [100%]
=================================== FAILURES ===================================
...
FAILED tests/test_project_order.py::test_TC_5941_the_move_swaps_with_the_nearest_non_archived_project
FAILED tests/test_project_order.py::test_TC_5942_the_move_swaps_with_the_nearest_following_non_archived_project
FAILED tests/test_project_order.py::test_TC_5943_archived_projects_keep_their_places
FAILED tests/test_project_order.py::test_TC_5951_the_kanban_grouped_bands_follow_the_new_order
FAILED tests/test_project_order.py::test_TC_5952_the_gantt_project_groups_follow_the_new_order
FAILED tests/test_project_order.py::test_TC_5953_the_lanes_and_matrix_paint_the_new_order
FAILED tests/test_project_order.py::test_TC_5954_present_ranks_stay_and_unranked_follow_board_order
FAILED tests/test_project_order.py::test_TC_5961_the_up_row_is_in_the_key_seat
FAILED tests/test_project_order.py::test_TC_5962_the_down_row_is_in_the_key_seat
FAILED tests/test_project_order.py::test_TC_5963_the_bars_and_help_list_the_keys_only_in_the_kanban
FAILED tests/test_project_order.py::test_TC_5964_the_readme_documents_both_seat_spellings
FAILED tests/test_project_order.py::test_TC_5969_hostile_ids_and_deltas_never_move_or_raise
12 failed in 0.28s
```
Base causes: `Board.move_project` missing (`assert callable(fn)`), KEYMAP `K,shift+up` /
`J,shift+down` rows missing, README spellings missing.

## RED transcript — `tests/test_project_order_app.py` (cwd = base worktree)

```
/home/javierg/github/taskboard-wt/t2-test/taskboard/__init__.py
FFFFFFFFFFFFFF.FFFFFFFFFFFFFFFFF                                         [100%]
...
FAILED tests/test_project_order_app.py::test_TC_5944_every_kanban_card_kind_resolves_its_project
FAILED tests/test_project_order_app.py::test_TC_5945_inbox_and_ghost_cards_refuse_to_move
FAILED tests/test_project_order_app.py::test_TC_5946_no_selection_refuses
FAILED tests/test_project_order_app.py::test_TC_5947_search_filter_moves_in_the_real_board_order
FAILED tests/test_project_order_app.py::test_TC_5948_the_first_project_refuses_to_move_up
FAILED tests/test_project_order_app.py::test_TC_5949_the_last_project_refuses_to_move_down
FAILED tests/test_project_order_app.py::test_TC_5950_refusals_change_nothing
FAILED tests/test_project_order_app.py::test_TC_5955_one_undo_entry_per_move
FAILED tests/test_project_order_app.py::test_TC_5956_undo_restores_archived_places
FAILED tests/test_project_order_app.py::test_TC_5957_undo_restores_stale_and_duplicate_members
FAILED tests/test_project_order_app.py::test_TC_5958_undo_shows_the_project_order_notice
FAILED tests/test_project_order_app.py::test_TC_5959_selection_stays_on_the_same_task
FAILED tests/test_project_order_app.py::test_TC_5960_selection_stays_drawn_and_scrolled
FAILED tests/test_project_order_app.py::test_TC_5965_K_and_J_and_shift_arrows_move
FAILED tests/test_project_order_app.py::test_TC_5967_move_and_undo_write_atomically
FAILED tests/test_project_order_app.py::test_TC_5968_failed_save_rolls_back
FAILED tests/test_project_order_app.py::test_TC_5970_literal_names_and_clipping_in_notices
FAILED tests/test_project_order_app.py::test_TC_5971_non_project_grouping_refuses
FAILED tests/test_project_order_app.py::test_TC_5972_matrix_allows_the_move
FAILED tests/test_project_order_app.py::test_TC_5973_focus_moves_among_all_non_archived
FAILED tests/test_project_order_app.py::test_TC_5974_archived_project_card_refuses
FAILED tests/test_project_order_app.py::test_TC_5975_show_archived_active_project_moves
FAILED tests/test_project_order_app.py::test_AT_5611_the_move_and_the_file
FAILED tests/test_project_order_app.py::test_AT_5612_the_selected_cards_project
FAILED tests/test_project_order_app.py::test_AT_5613_the_two_ends
FAILED tests/test_project_order_app.py::test_AT_5614_the_order_propagates
FAILED tests/test_project_order_app.py::test_AT_5615_one_undo_entry_per_move
FAILED tests/test_project_order_app.py::test_AT_5616_the_selection_stays
FAILED tests/test_project_order_app.py::test_AT_5617_the_keys_and_the_maps
FAILED tests/test_project_order_app.py::test_AT_5618_save_failure_hostile_ids_and_literal_names
FAILED tests/test_project_order_app.py::test_AT_5619_grouping_focus_and_archived_shown
31 failed, 1 passed in 14.80s
```
Base causes: pressing `K`/`J`/`shift+arrows` on the base changes nothing and shows no
`Order` notice (no `action_project_move`/seat rows); the one pass is `test_TC_5966` — the
presentation's own `K` reorder already works on base and `board.projects` does not change
(a preservation pin; its raw-row seat assertions are covered by TC-5961/5962).

## Shipped README/keymap oracles (re-baselined `tests/test_readme.py`)

```
/home/javierg/github/taskboard-wt/t2-test/taskboard/__init__.py
.................................                                        [100%]
35 passed in 1.27s
```
(Both oracles pass on base; TC-5964 is the RED arm for the missing README spellings, and the
re-baselined `spelled` map keeps `test_TC_120_every_key_the_readme_documents_is_bound` true
once the seat rows and README row land.)

## Gaps left open (one line each)

- GREEN was not run: this worktree is the base tree; the implementation slice lands in the implementer worktree.
- E3-T2-13 interface proposal for the conductor: amend I-T2-1 in `interfaces.md` to require `delta in (-1, +1)` (any other delta returns `False`, order unchanged); pinned interfaces.md was not edited.
- README key-table row and §Kanban prose remain docs work for the implementer; TC-5964 and `test_the_readme_keybinding_table_matches_the_seat` go RED until they land.
- TC-5966 is a base-PASS preservation pin (the presentation's K/J reorder is shipped behaviour); its raw-row seat check needs the new KEYMAP rows.
- The folded 80×24 F-3 arm (TC-5959) and the out-of-kanban view-guard arms (AT-5617) are preservation pins on shipped behaviour.
- Windows key delivery is not exercised here; the requirements' key-delivery record remains the platform proof.
- Full raw pytest logs are in `/home/javierg/.hermes/cache/scratch/incT2-red-layer0-final.txt` and `incT2-red-app-final.txt` (scratch, not committed).
