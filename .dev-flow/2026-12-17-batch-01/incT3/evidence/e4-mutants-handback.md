# E4 mutants hand-back — incT3 (the lens across boards, batch 2026-12-17-batch-01)

Worktree: `/home/javierg/github/taskboard-wt/t3-mut` (integrated GREEN increment).
No git state changed. The runner copied the tree to its scratch directory
`/home/javierg/.hermes/cache/scratch/e4-incT3-mut-YRLsi2/tree` and never edited this
worktree; every pytest process ran with HOME and the XDG dirs in that scratch folder.

## Job 1 — mutant battery

Runner: `.dev-flow/2026-12-17-batch-01/incT3/evidence/mutant_runner.py`
Transcript: `.dev-flow/2026-12-17-batch-01/incT3/evidence/e4-incT3-mutants.txt`
All 54 anchors validated against the pristine files before the battery (0 ANCHOR-MISSING).

| mutant | target | verdict |
|---|---|---|
| HLR-5621_NC_ignore-hash | TC-5981 | KILLED (exit 1) |
| HLR-5622_NC_no-prefix-on-copies | TC-5989 | KILLED (exit 1) |
| HLR-5623_NC_open-phases-only | TC-5992 | KILLED (exit 1) |
| HLR-5624_NC_foreign-phase-moves | TC-5994 | KILLED (exit 1) |
| HLR-5625_NC_serialized-lens | TC-6017 | KILLED (exit 1) |
| HLR-5626_NC_keep-lens-on-jump | TC-6000 | KILLED (exit 1) |
| HLR-5627_NC_marks-stays-number-sign | TC-6003 | KILLED (exit 1) |
| HLR-5628_NC_cache-picker-rows | TC-6007 | KILLED (exit 1) |
| HLR-5629_NC_permission-propagates | TC-6013 | KILLED (exit 1) |
| LLR-5621.1_NC_initial-cursor-zero | TC-5981 | KILLED (exit 1) |
| LLR-5621.2_NC_drop-head-subtitle | TC-5982 | KILLED (exit 1) |
| LLR-5621.3_NC_every-board-last | TC-5983 | SURVIVED (exit 0) |
| LLR-5621.4_NC_wrap-past-last | TC-5984 | KILLED (exit 1) |
| LLR-5621.5_NC_enter-returns-none | TC-5985 | KILLED (exit 1) |
| LLR-5621.6_NC_esc-chooses | TC-5986 | KILLED (exit 1) |
| LLR-5621.7_NC_no-clip-row | TC-6018 | KILLED (exit 1) |
| LLR-5622.1_NC_registry-order | TC-5987 | KILLED (exit 1) |
| LLR-5622.2_NC_copy-open-board | TC-5988 | KILLED (exit 1) |
| LLR-5622.3_NC_unprefixed-copy-ids | TC-5989 | KILLED (exit 1) |
| LLR-5622.4_NC_every-task-in-star | TC-5990 | KILLED (exit 1) |
| LLR-5622.5_NC_no-recompose | TC-5991 | KILLED (exit 1) |
| LLR-5622.6_NC_drop-unlisted | TC-6024 | KILLED (exit 1) |
| LLR-5623.1_NC_open-phases-only | TC-5992 | KILLED (exit 1) |
| LLR-5623.2_NC_label-not-lens-tuple | TC-5993 | KILLED (exit 1) |
| LLR-5623.3_NC_label-overwritten | TC-6019 | KILLED (exit 1) |
| LLR-5624.1_NC_foreign-phase-moves | TC-5994 | KILLED (exit 1) |
| LLR-5624.2_NC_phase-to-sentinel | TC-5995 | KILLED (exit 1) |
| LLR-5624.3_NC_editor-reads-lens | TC-5996 | KILLED (exit 1) |
| LLR-5624.4_NC_link-picker-opens | TC-5997 | KILLED (exit 1) |
| LLR-5624.5_NC_move-flow-opens | TC-6020 | KILLED (exit 1) |
| LLR-5624.6_NC_undo-not-saved | TC-6021 | KILLED (exit 1) |
| LLR-5625.1_NC_prefixed-original-id | TC-5998 | KILLED (exit 1) |
| LLR-5625.2_NC_save-each-source | TC-5999 | KILLED (exit 1) |
| LLR-5625.3_NC_serialized-lens | TC-6017 | KILLED (exit 1) |
| LLR-5626.1_NC_keep-lens-on-jump | TC-6000 | KILLED (exit 1) |
| LLR-5626.2_NC_esc-leaves-lens-first | TC-6001 | KILLED (exit 1) |
| LLR-5626.3_NC_foreign-selection-kept | TC-6002 | KILLED (exit 1) |
| LLR-5626.4_NC_prev-selection-overwritten | TC-6022 | KILLED (exit 1) |
| LLR-5626.5_NC_leave-before-check | TC-6025 | KILLED (exit 1) |
| LLR-5627.1_NC_marks-stays-number-sign | TC-6003 | KILLED (exit 1) |
| LLR-5627.2_NC_close-on-hash-only | TC-6004 | KILLED (exit 1) |
| LLR-5627.3_NC_mount-input | TC-6005 | KILLED (exit 1) |
| LLR-5627.4_NC_palette-hides-tag-lens | TC-6006 | KILLED (exit 1) |
| LLR-5628.1_NC_cache-picker-rows | TC-6007 | KILLED (exit 1) |
| LLR-5628.2_NC_compose-cached-sources | TC-6008 | KILLED (exit 1) |
| LLR-5628.3_NC_drop-lens-on-switch | TC-6009 | KILLED (exit 1) |
| LLR-5628.4_NC_home-card-reads-lens | TC-6010 | KILLED (exit 1) |
| LLR-5628.5_NC_same-board-keeps-lens | TC-6011 | KILLED (exit 1) |
| LLR-5628.6_NC_sync-reads-lens | TC-6023 | KILLED (exit 1) |
| LLR-5629.1_NC_no-notice-producer | TC-6012 | KILLED (exit 1) |
| LLR-5629.2_NC_permission-propagates | TC-6013 | KILLED (exit 1) |
| LLR-5629.3_NC_direct-tags | TC-6014 | KILLED (exit 1) |
| LLR-5629.4_NC_resolve-path | TC-6015 | KILLED (exit 1) |
| LLR-5629.5_NC_markup-notice | TC-6016 | KILLED (exit 1) |

### Counts

- Mutants: 54 (9 HLR NCs + 45 LLR NCs; every NC naming a code change).
- KILLED: 53 / 54.
- SURVIVED: 1 (finding below).
- TIMEOUT: 0.
- ANCHOR-MISSING: 0.

### Findings — SURVIVED / TIMEOUT

TIMEOUT: none.

#### Finding 1 — LLR-5621.3_NC_every-board-last: SURVIVED

Transcript line:

    LLR-5621.3_NC_every-board-last [TC-5983]: SURVIVED (exit 0) target -k TC_5983 tests/test_lens_app.py
        .                                                                        [100%]
        1 passed, 44 deselected in 2.31s

Mutant: `lens.tag_rows` returned the rows with `* every board` last
(`order = sorted(k for k in rows if k is not None) + [None]`). The targeted painted test
`tests/test_lens_app.py::test_TC_5983_painted_picker_lines_dev_ops_and_no_tags` stayed green
because its `_row_entries` helper looks each probe up by text anywhere in the painted frame
and compares each line's content, never the vertical order of the rows; the picker still paints
the same four lines, only in the wrong order. The layer-0 test
`tests/test_lens.py::test_TC_5983_tag_row_shapes_for_dev_ops_archived_and_no_tags` compares
`TagRow` shapes in list order against `picker.rows_open_dev`, so it would reject the mutant,
but the NC's painted/`lines_open_dev` target chosen here (`test_lens_app.py`) does not. Reported
as a SURVIVED finding per instructions; the mutant and test were not altered.

Runner-side first-pass note (not a product finding): an initial scratch run had five `-k`
expressions written with a hyphen (selecting zero tests, exit 5), one mutant anchor in the
default reader instead of the composed source read, and two mutants whose edits missed the
exercised save/editor path. The runner was corrected (underscore `-k` expressions; mutate the
path the NC names — `sources` resolve before the seam, `LensBoard.save` reached through the
lens save, and the editor handed the lens board) and the transcript was regenerated cleanly;
the final transcript has no exit 5 and the one SURVIVED above.

## Job 2 — case rows for the amended canon requirements

No rows needed to be added: `.dev-flow/2026-12-17-batch-01/incT3/02-test-cases-T3.md` already
carries the "Amended canon requirements — rows for the amended clause" section (lines 260–274)
with rows for every id in the requirements' "Amended or superseded canon requirements" table:

- HLR-2606/1..3 -> `test_TC_2606_hash_opens_from_the_main_screen_and_the_home_and_hash_esc_close`,
  `test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert`,
  `test_TC_2606_the_manager_lists_every_class_with_counts_and_the_key_row`,
  `test_TC_2606_space_hides_a_class_persisted_and_the_frame_redraws`,
  `test_TC_2606_e_edits_the_class_and_keeps_its_id`,
  `test_AT_2601_a_class_is_created_and_survives`
- LLR-2606.1/1..3 -> `test_TC_2606_keymap_percent_is_global_off_the_bar_and_listed`,
  `test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert`,
  `test_AT_2604_the_marks_manager_and_its_form_obey_the_modal_key_law`,
  `test_TC_2607_help_names_the_classes_the_manager_and_the_class_filter`
- HLR-2706/1 -> `test_AT_2706_the_directories_stay_fresh`
- HLR-2203/1..3 -> `test_TC_5993_lens_label_text_colour_and_singulars`,
  `test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag`, `test_TC_2203_board_chip`
- LLR-2203.1/1..2 -> `test_TC_5993_lens_label_text_colour_and_singulars`,
  `test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag`, `test_TC_2203_board_chip`
- LLR-2607.2/1 -> `test_TC_120_every_key_the_readme_documents_is_bound`,
  `test_TC_2607_readme_documents_the_classes_end_to_end`,
  `test_the_readme_keybinding_table_matches_the_seat`

All mapped test function names were checked against `tests/` (present). No new test was
needed: every amended clause is verified by existing tests and the rows were already present.

### Final trace_check output

Command:
`/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md --base 444cefe --src taskboard`

```
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md
trace_check: 1 US, 54 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```
