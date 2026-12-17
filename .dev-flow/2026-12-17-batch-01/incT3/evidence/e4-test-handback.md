# E4 tester hand-back — incT3 (the lens across boards)

Batch 2026-12-17-batch-01. Written:
`02-test-cases-T3.md`, `tests/lens_fixture.py`, `tests/test_lens.py` (layer 0),
`tests/test_lens_app.py` (the app, picker/lens, and ATs).
Re-baselined for the `#` → `%` rebinding and the new `#` `tag_lens` seat (only files
named by the requirements' re-baseline list or an accepted ruling):
`tests/test_marks_manager.py`, `tests/test_legend.py`, `tests/test_directory_refresh.py`,
`tests/test_modal_keys.py` (adds the keys-only `TagPicker` inventory row),
`tests/milestone_row_fixture.py`, `tests/test_keymap.py` (`spelled["percent_sign"]`),
`tests/test_readme.py` (`spelled["percent_sign"]`, plus line 204 under canon LLR-2607.2
since the README prose now says `` `%` opens the class manager ``), and `README.md`
(lines 183–184/227–234). E4 addenda applied: LLR-5622.6 + TC-6024 (unlisted `--open`
open board), LLR-5626.5 + TC-6025 (`↵` jump failure keeps the lens), definitions
*Source state* / *Safe reader* (`lens._read_board_path(path)`), and the proto graph
(`compose`, `TaskboardApp.action_details`, traceability), re-linted below.

Every expected value is loaded from
`.dev-flow/2026-12-17-batch-01/incT3/examples/examples.json`; nothing is retyped,
counted, or sliced by hand. Tests import `taskboard.lens`, `TagPicker`, and
`_read_board_path` lazily inside the test body, so all nodes collect on the base tree
and fail individually on assertions (never a collection error).

## trace_check

Command run from the repository root (`/home/javierg/github/taskboard-wt/t3-test`),
with the card's id patterns expanded to the wildcard form (the literal shorthand
`TC-59[89]` is not an fnmatch wildcard over bracket classes in the same way):

```
$ /home/javierg/github/taskboard/.venv/bin/python \
    /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md \
    --tests tests --ids "US-5603" "HLR-562*" "LLR-562*" "AT-562*" "TC-59[89]*" "TC-60[0-2]*"
trace_check: 54 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exited 0
```

The 54 active matched requirements are US-5603, HLR-5621..5629 (9), LLR-5621.1..5629.5
(45), AT-5621..5629 (9), TC-5981..6025 (45); every alternative row in
`02-test-cases-T3.md` carries a `<requirement id>/<n> | example id | test name | full | partial`
row, and every row says `full`.

Graph lint after the E4 edits:

```
$ /home/javierg/github/taskboard/.venv/bin/python \
    /home/javierg/github/code-wire/tools/codewire_lint.py \
    .dev-flow/2026-12-17-batch-01/incT3/graph-proto-T3.cw.md
not read=0 nodes=56 entities=9 edges=106
exited 0

$ /home/javierg/github/taskboard/.venv/bin/python \
    /home/javierg/github/code-wire/tools/codewire_lint.py \
    .dev-flow/2026-12-17-batch-01/incT3/graph-baseline-T3.cw.md
not read=0 nodes=35 entities=5 edges=14
exited 0
```

## RED transcript — base tree (package `__file__` printed at the top)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
taskboard.__file__ = /home/javierg/github/taskboard-wt/t3-test/taskboard/__init__.py

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line -rf tests/test_lens.py
FFFFFFFFFFFFFFFFFF                                                       [100%]
=================================== FAILURES ===================================
E   AssertionError: taskboard.lens is missing
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens.py:31: AssertionError: taskboard.lens is missing
E   AssertionError: taskboard.modals.TagPicker is missing
    assert None is not None
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens.py:38: AssertionError: taskboard.modals.TagPicker is missing
... (one line per node, all individual assertion failures) ...
E   AssertionError: kanban
    assert ('#', 'Tags', 'tag_lens') in [('?', 'Map', 'legend'), (';', 'More', 'layer_toggle'), ('q', 'Quit', 'quit'), ('B', 'Boards', 'boards'), ('1', 'Lanes', "view('swimlanes')"), ('2', 'Agenda', "view('agenda')"), ...]
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens.py:622: AssertionError: kanban
=========================== short test summary info ============================
FAILED tests/test_lens.py::test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile
FAILED tests/test_lens.py::test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise
FAILED tests/test_lens.py::test_TC_5987_compose_puts_the_open_board_first_and_keeps_orders
FAILED tests/test_lens.py::test_TC_5988_open_objects_are_real_foreign_objects_are_copies
FAILED tests/test_lens.py::test_TC_5989_prefixed_ids_project_id_and_dependency_remap
FAILED tests/test_lens.py::test_TC_5990_tasks_follow_projects_and_archived_state
FAILED tests/test_lens.py::test_TC_5992_merged_phases_and_last_phase_mapping
FAILED tests/test_lens.py::test_TC_6024_unlisted_open_board_is_prepended_and_unprefixed
FAILED tests/test_lens.py::test_TC_5993_lens_label_text_colour_and_singulars
FAILED tests/test_lens.py::test_TC_5998_origin_for_open_foreign_and_outside
FAILED tests/test_lens.py::test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic
FAILED tests/test_lens.py::test_TC_6003_keymap_seats_palette_strings_and_bars
FAILED tests/test_lens.py::test_TC_6005_tag_picker_binds_only_the_four_priority_keys_and_no_input
FAILED tests/test_lens.py::test_TC_6012_missing_board_state_rows_notice_and_lens
FAILED tests/test_lens.py::test_TC_6013_unreadable_forms_skip_name_and_add_no_file
FAILED tests/test_lens.py::test_TC_6013_permission_error_from_injected_reader_is_unreadable
FAILED tests/test_lens.py::test_TC_6015_reader_seam_receives_the_registry_path_verbatim
FAILED tests/test_lens.py::test_TC_6006_layer0_palette_commands_list_both_for_kanban_and_gantt
18 failed in 0.20s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
taskboard.__file__ = /home/javierg/github/taskboard-wt/t3-test/taskboard/__init__.py

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line -rf tests/test_lens_app.py
FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF                            [100%]
=================================== FAILURES ===================================
E   AssertionError: taskboard.modals.TagPicker is missing
    assert None is not None
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:50: AssertionError: taskboard.modals.TagPicker is missing
E   AssertionError: ('* every board', [' # Milestone classes  · every board · marks.json ...'])
    assert None is not None
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:117: AssertionError: ... (the old `#` MarksManager opened instead of the picker)
E   AssertionError: assert 'Filter by tag · every board, one view' in ' # Milestone classes  · every board · marks.json ...'
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:308: AssertionError: ...
E   AssertionError: taskboard.lens is missing
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:44: AssertionError: taskboard.lens is missing
E   AssertionError: assert ('percent_sign' in {'escape': 'back', 'number_sign': 'back', 'up': 'move(-1)', ...})
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:1128: AssertionError: ...
E   AssertionError: Global  o URL  i Images ... # Milestone classes ... (expected '% Milestone classes')
    assert '% Milestone classes' in 'Global  o URL ... # Milestone classes ...'
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:1189: AssertionError: ...
E   KeyError: 'tag_lens'
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:1882: KeyError: 'tag_lens'
E   AssertionError: assert 'Operación: file missing' in ' # Milestone classes  · every board · marks.json ...'
/home/javierg/github/taskboard-wt/t3-test/tests/test_lens_app.py:2072: AssertionError: ...
... (one line per node, all individual assertion failures) ...
=========================== short test summary info ============================
FAILED tests/test_lens_app.py::test_TC_5981_hash_opens_picker_in_kanban_and_gantt_and_guards
FAILED tests/test_lens_app.py::test_TC_5981_initial_cursor_follows_the_lens_and_rows
FAILED tests/test_lens_app.py::test_TC_5982_picker_head_and_key_line_are_painted
FAILED tests/test_lens_app.py::test_TC_5983_painted_picker_lines_dev_ops_and_no_tags
FAILED tests/test_lens_app.py::test_TC_5984_cursor_moves_clamps_and_marks_only_the_cursor_row
FAILED tests/test_lens_app.py::test_TC_5985_enter_returns_choice_and_composes_the_two_lenses
FAILED tests/test_lens_app.py::test_TC_5986_esc_cancels_and_writes_nothing
FAILED tests/test_lens_app.py::test_TC_6018_width_cases_clip_many_rows_and_scroll_body
FAILED tests/test_lens_app.py::test_TC_5991_edit_saved_in_lens_recomposes_and_moves_selection
FAILED tests/test_lens_app.py::test_TC_5996_editor_reads_open_board_projects_phases_people_marks
FAILED tests/test_lens_app.py::test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag
FAILED tests/test_lens_app.py::test_TC_6019_label_board_keeps_lens_label_and_directories
FAILED tests/test_lens_app.py::test_TC_5994_foreign_row_refuses_all_thirteen_keys_and_clips_title
FAILED tests/test_lens_app.py::test_TC_5995_own_row_edit_keys_apply_to_dev_only
FAILED tests/test_lens_app.py::test_TC_5997_link_refused_in_kanban_and_gantt
FAILED tests/test_lens_app.py::test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows
FAILED tests/test_lens_app.py::test_TC_6021_undo_restores_only_open_board_entry_in_lens
FAILED tests/test_lens_app.py::test_TC_5999_nothing_writes_another_boards_file_in_a_session
FAILED tests/test_lens_app.py::test_TC_6000_enter_on_a_foreign_row_opens_it_on_its_board
FAILED tests/test_lens_app.py::test_TC_6001_esc_clears_search_then_focus_then_the_lens
FAILED tests/test_lens_app.py::test_TC_6002_leaving_restores_open_board_and_previous_selection
FAILED tests/test_lens_app.py::test_TC_6022_reentry_keeps_home_and_prev_selection_empty_lens_none
FAILED tests/test_lens_app.py::test_TC_6025_jump_failure_keeps_lens_and_names_the_target
FAILED tests/test_lens_app.py::test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert
FAILED tests/test_lens_app.py::test_TC_6005_other_keys_in_the_picker_change_nothing
FAILED tests/test_lens_app.py::test_TC_6006_palette_opens_each_screen_and_help_lists_both
FAILED tests/test_lens_app.py::test_TC_6007_hash_reads_other_boards_again
FAILED tests/test_lens_app.py::test_TC_6008_enter_rereads_and_lens_is_a_snapshot
FAILED tests/test_lens_app.py::test_TC_6009_switch_views_leaves_lens_setup_stages_open_board
FAILED tests/test_lens_app.py::test_TC_6010_home_open_card_reads_the_open_board_not_the_lens
FAILED tests/test_lens_app.py::test_TC_6011_home_open_drops_lens_and_rollback_restores_it
FAILED tests/test_lens_app.py::test_TC_6023_team_sync_and_report_use_the_real_open_board
FAILED tests/test_lens_app.py::test_TC_6012_picker_paints_missing_notice_and_lens_skips_it
FAILED tests/test_lens_app.py::test_TC_6013_picker_paints_unreadable_and_enter_warns_when_it_changes
FAILED tests/test_lens_app.py::test_TC_6016_brackets_are_painted_and_notified_literally
FAILED tests/test_lens_app.py::test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps
FAILED tests/test_lens_app.py::test_AT_5621_the_tag_picker
FAILED tests/test_lens_app.py::test_AT_5622_the_composed_lens
FAILED tests/test_lens_app.py::test_AT_5623_the_label_and_the_phases
FAILED tests/test_lens_app.py::test_AT_5624_editing_in_a_lens
FAILED tests/test_lens_app.py::test_AT_5625_origin_and_no_foreign_writes
FAILED tests/test_lens_app.py::test_AT_5626_jump_and_leave
FAILED tests/test_lens_app.py::test_AT_5627_the_keys
FAILED tests/test_lens_app.py::test_AT_5628_freshness_and_switching
FAILED tests/test_lens_app.py::test_AT_5629_hostile_and_windows_reads
45 failed in 21.94s
```

Both files collect cleanly on base: `63 tests collected in 0.47s`
(18 layer 0 + 45 app). Full untruncated transcripts:
`/home/javierg/.hermes/cache/scratch/lens-layer0-red.txt` (61 lines, 18 failed in 0.20s) and
`/home/javierg/.hermes/cache/scratch/lens-app-red.txt` (214 lines, 45 failed in 21.94s).

## Re-baselined shipped oracles on base

```
$ HOME=$(mktemp -d) ... pytest -q -p no:cacheprovider tests/test_readme.py tests/test_keymap.py
.......F........................... [100%]
FAILED tests/test_readme.py::test_TC_120_every_key_the_readme_documents_is_bound -
  AssertionError: the README documents '%', which nothing binds
1 failed, 34 passed in 1.30s
```
Expected RED on base (README/map now name `%`; base keymap has no `percent_sign` seat).
The re-baselined modal inventory check is also expected RED on base until `TagPicker` exists:
`tests/test_modal_keys.py::test_TC_2407_every_modal_is_in_the_inventory`.

## Open gaps (one line each)

- GREEN was not run in this base worktree; all 63 new nodes collect on base and fail individually there (18 layer 0 + 45 app), pending the implementation tree's G1.
- `tests/test_project_tags.py::test_TC_5928_...` / `test_TC_5929_...` still pin the pre-incT3 keymap digest and assert no keymap entry mentions tags; not named in the incT3 §8 re-baseline list, so left untouched — the conductor/implementer must re-baseline them when `KEYMAP` gains `tag_lens` (and `#` moves `marks_manager` to `%`).
- Palette path (LLR-5627.4): on base, choosing `% Milestone classes` from the `?`-Help palette leaves HelpModal up and runs nothing because `HelpModal` is a `ModalScreen` and `check_action("marks_manager")` refuses behind a modal; our TC-6006/AT-5627 tests require the palette choice to actually open `TagPicker`/`MarksManager` (and per-view `# Tags` in kanban and gantt). Implementation must let the palette dismiss Help first (or equivalent) so `check_action`/`tag_lens` (`len(screen_stack) == 1`) permits it.
- E3-T3-19 wording fixed as `jump_failure.missing` = `<board>: file missing` / `jump_failure.unreadable` = `<board>: file unreadable`, verbatim from the source-state notice vocabulary, and pinned by LLR-5626.5/TC-6025; if the conductor wants a different noun for the jump notice it is a one-line change in requirements + examples + test.
- Unlisted `--open` board pinned as sentinel entry id `None`, colour `pink`, name `boards.name_for(path)`, unprefixed ids, origin board id `None` (LLR-5622.6/TC-6024); implementation and `lens.sources`/`compose` must honour that sentinel.
- `lens._read_board_path(path)` is the single read-only seam (LLR-5629.4): `sources` must call it with the registry path verbatim (no `Path(...)` normalisation on Windows-style stored strings), and it must not call `Board.load`/`peek_board` or quarantine/save; pinned by TC-6013/TC-6015.
- `tests/test_modal_keys.py::INVENTORY` now carries `"TagPicker": {}` (four priority keys, no Input); the inventory test is RED on base until the modal lands.
- `tests/test_readme.py:204` re-baselined to `` `%` opens the class manager `` under accepted ruling LLR-2607.2 (in addition to the listed line 142 spelling map); `README.md` lines 183–184/227–234 now document `%` for milestone classes and `#` for the tag picker.
- No real clipboard, real home, or board outside each test's `tmp_path` was touched; every pytest run used `HOME=$(mktemp -d)`, and all fixture boards/registries are written under `tmp_path`.
