# E4 mutants hand-back — incT2 (kanban project order, batch 2026-12-17-batch-01)

No git state changed. The runner copied the tree to its scratch directory
`/home/javierg/.hermes/cache/scratch/e4-incT2-mut-yw62ax/tree` and never edited this worktree;
every pytest process ran with HOME and the XDG dirs in that scratch folder.

## Job 1 — mutant battery

Runner: `.dev-flow/2026-12-17-batch-01/incT2/evidence/mutant_runner.py`
Transcript: `.dev-flow/2026-12-17-batch-01/incT2/evidence/e4-incT2-mutants.txt`
All 44 anchors validated against the pristine files before the battery (0 ANCHOR-MISSING).
Baseline in scratch: `tests/test_project_order.py` 12 passed; `tests/test_project_order_app.py`
32 passed.

| mutant | target | verdict |
|---|---|---|
| HLR-5611 | TC-5941 | KILLED (exit 1) |
| LLR-5611.1 | TC-5941 | KILLED (exit 1) |
| LLR-5611.2 | TC-5942 | KILLED (exit 1) |
| LLR-5611.3 | TC-5943 | KILLED (exit 1) |
| HLR-5612 | TC-5944 | KILLED (exit 1) |
| LLR-5612.1 | TC-5944 | KILLED (exit 1) |
| LLR-5612.2 | TC-5945 | KILLED (exit 1) |
| LLR-5612.3 | TC-5946 | KILLED (exit 1) |
| LLR-5612.4 | TC-5947 | KILLED (exit 1) |
| HLR-5613 | TC-5948 | KILLED (exit 1) |
| LLR-5613.1 | TC-5948 | KILLED (exit 1) |
| LLR-5613.2 | TC-5949 | KILLED (exit 1) |
| LLR-5613.3 | TC-5950 | KILLED (exit 1) |
| LLR-5614.1 | TC-5951 | KILLED (exit 1) |
| LLR-5614.2 | TC-5952 | KILLED (exit 1) |
| LLR-5614.3 | TC-5953 | KILLED (exit 1) |
| HLR-5614 | TC-5954 | KILLED (exit 1) |
| LLR-5614.4 | TC-5954 | KILLED (exit 1) |
| HLR-5615 | TC-5955 | KILLED (exit 1) |
| LLR-5615.1 | TC-5955 | KILLED (exit 1) |
| LLR-5615.2 | TC-5956 | KILLED (exit 1) |
| LLR-5615.3 | TC-5957 | KILLED (exit 1) |
| LLR-5615.4 | TC-5958 | KILLED (exit 1) |
| HLR-5616 | TC-5959 | KILLED (exit 1) |
| LLR-5616.1 | TC-5959 | KILLED (exit 1) |
| LLR-5616.2 | TC-5960 | KILLED (exit 1) |
| LLR-5617.1 | TC-5961 | KILLED (exit 1) |
| LLR-5617.2 | TC-5962 | KILLED (exit 1) |
| LLR-5617.3 | TC-5963 | KILLED (exit 1) |
| LLR-5617.4 | TC-5964 | KILLED (exit 1) |
| HLR-5617 | TC-5965 | KILLED (exit 1) |
| LLR-5617.5 | TC-5965 | KILLED (exit 1) |
| LLR-5617.6 | TC-5966 | KILLED (exit 1) |
| HLR-5618 | TC-5967 | KILLED (exit 1) |
| LLR-5618.1 | TC-5967 | KILLED (exit 1) |
| LLR-5618.2 | TC-5968 | KILLED (exit 1) |
| LLR-5618.3 | TC-5969 | KILLED (exit 1) |
| LLR-5618.4 | TC-5970 | KILLED (exit 1) |
| LLR-5619.1 | TC-5971 | KILLED (exit 1) |
| HLR-5619 | TC-5972 | KILLED (exit 1) |
| LLR-5619.2 | TC-5972 | KILLED (exit 1) |
| LLR-5619.3 | TC-5973 | KILLED (exit 1) |
| LLR-5619.4 | TC-5974 | KILLED (exit 1) |
| LLR-5619.5 | TC-5975 | KILLED (exit 1) |

### Counts

- Mutants: 44 (9 HLR NCs + 35 LLR NCs; every NC naming a code change).
- KILLED: 44 / 44.
- SURVIVED: 0.
- TIMEOUT: 0.
- ANCHOR-MISSING: 0.

### Findings

- None in the final battery: every mutant was KILLED, none SURVIVED or TIMED OUT.
- Runner-side first-pass note (not a product finding): an initial scratch run had two `-k`
  expressions written with a hyphen (`TC-5959`/`TC-5960`, selecting zero tests — exit 5) and a
  stale scratch `__pycache__` made the `LLR-5617.2` mutant pass on a cached keymap. The runner
  was corrected (underscore `-k` expressions and `PYTHONDONTWRITEBYTECODE=1` for every pytest
  process) and the transcript was regenerated cleanly with the same mutations; the final
  transcript has no exit 5 and no SURVIVED.

## Job 2 — case rows for amended canon requirements

`02-test-cases-T2.md` gained a new section **Canon requirements referenced by §8** with 35 case
rows covering every active canon id reported by `trace_check` (including the amended
HLR-2102, HLR-1103 and HLR-109), each mapped to existing tests that verify the relevant clause.
No new test was needed: every amended clause is verified by existing tests (all mapped function
names were checked against `tests/`).

Rows added:

| requirement / alternative | example id | test name | full or partial |
|---|---|---|---|
| HLR-2102/1 | AT-5614 | test_AT_5614_the_order_propagates | full |
| HLR-2102/2 | TC-5954 | test_TC_5954_present_ranks_stay_and_unranked_follow_board_order | full |
| HLR-2102/3 | TC-2102 | test_TC_2102_the_presentation_order | full |
| HLR-1103/1 | TC-5958 | test_TC_5958_undo_shows_the_project_order_notice | full |
| HLR-1103/2 | TC-5955 | test_TC_5955_one_undo_entry_per_move | full |
| HLR-1103/3 | AT-1103 | test_AT_1103_undo_names_the_single_task | full |
| HLR-109/1 | TC-5964 | test_TC_5964_the_readme_documents_both_seat_spellings | full |
| HLR-109/2 | AT-5617 | test_AT_5617_the_keys_and_the_maps | full |
| HLR-109/3 | TC-120 | test_TC_120_every_key_the_readme_documents_is_bound | full |
| HLR-104/1 | TC-5952 | test_TC_5952_the_gantt_project_groups_follow_the_new_order | full |
| HLR-104/2 | AT-102 | test_AT_102_down_walks_the_drawn_open_work | full |
| HLR-104/3 | AT-113 | test_AT_113_finishing_a_task_keeps_it_drawn_and_an_extra_key_is_local | full |
| HLR-305/1 | TC-5951 | test_TC_5951_the_kanban_grouped_bands_follow_the_new_order | full |
| HLR-305/2 | TC-308 | test_TC_308_the_high_band_is_first_and_holds_exactly_the_open_highs | full |
| HLR-308/1 | TC-5963 | test_TC_5963_the_bars_and_help_list_the_keys_only_in_the_kanban | full |
| HLR-308/2 | TC-310 | test_TC_310_the_help_describes_the_new_board | full |
| HLR-603/1 | TC-612 | test_TC_612_no_card_count_or_nav_holds_a_milestone | full |
| HLR-603/2 | TC-612 | test_TC_612_a_milestone_selection_moves_to_a_drawn_card | full |
| HLR-603/3 | AT-603 | test_AT_603_the_columns_hold_only_work_and_the_band_says_what_is_coming | full |
| HLR-1603/1 | TC-5963 | test_TC_5963_the_bars_and_help_list_the_keys_only_in_the_kanban | full |
| HLR-1603/2 | AT-5617 | test_AT_5617_the_keys_and_the_maps | full |
| HLR-1603/3 | AT-1603 | test_AT_1603_the_help_shows_the_global_keys_without_scrolling | full |
| HLR-2105/1 | TC-5966 | test_TC_5966_presentation_K_reorders_without_moving_board | full |
| HLR-2105/2 | AT-5617 | test_AT_5617_the_keys_and_the_maps | full |
| HLR-2105/3 | AT-2105 | test_AT_2105_the_presenter_curates_view_3 | full |
| HLR-2202/1 | TC-2202 | test_TC_2202_switch_board_starts_the_other_board_over | full |
| HLR-2202/2 | AT-2202 | test_AT_2202_switching_boards_in_place | full |
| HLR-2304/1 | TC-2304 | test_TC_2304_the_unarchive_rank_rule | full |
| HLR-2304/2 | AT-2304 | test_AT_2304_an_unarchived_project_never_ties_a_rank | full |
| HLR-2304/3 | TC-5954 | test_TC_5954_present_ranks_stay_and_unranked_follow_board_order | full |
| HLR-3005/1 | TC-5950 | test_TC_5950_refusals_change_nothing | full |
| HLR-3005/2 | TC-5959 | test_TC_5959_selection_stays_on_the_same_task | full |
| HLR-3005/3 | AT-5617 | test_AT_5617_the_keys_and_the_maps | full |
| HLR-3105/1 | TC-3113 | test_TC_3113_one_slide_per_project | full |
| HLR-3105/2 | AT-3105 | test_AT_3105_H_c_writes_the_deck_with_one_slide_per_chosen_project | full |

Traceability text updates made to `01-requirements.md` (no requirement statement changed):
- §6 notes that `taskboard/modals.py` is incT1's tags slice and not edited by incT2 (clears the
  integrated SLICE line).
- §8 HLR-3005 reason records the verifying TC/AT references `TC-5950, TC-5959, AT-5617`
  (clears the TEST line; the case rows map to those tests).

### Final trace_check output

Command:
`/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md --base 806b9da --src taskboard`

```
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md
trace_check: 1 US, 57 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```
