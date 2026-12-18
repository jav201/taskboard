# E4 mutant battery + case rows — incT1 (batch 2026-12-17-batch-01)

Worktree: `/home/javierg/github/taskboard-wt/t1-mut` (integrated GREEN increment).
Runner: `.dev-flow/2026-12-17-batch-01/incT1/evidence/mutant_runner.py`
Transcript: `.dev-flow/2026-12-17-batch-01/incT1/evidence/e4-incT1-mutants.txt`
Battery: 44 mutants (8 HLR NCs + 36 LLR NCs), one per NC naming a code change.
All anchors validated against the pristine files before the battery (`count == 1`, 0 missing).
Run in a scratch copy of the tree with a throwaway HOME; this worktree was not edited by the runner.

## Counts

- Total: 44
- KILLED: 42
- SURVIVED: 2 (findings below)
- TIMEOUT: 0
- Kill count: 42/44

## Battery table

| mutant | target | verdict |
|---|---|---|
| HLR-5601_NC_always-write-empty-tags | test_TC_5901 (tests/test_project_tags.py) | KILLED |
| HLR-5602_NC_keep-typed-case | test_TC_5903 (tests/test_project_tags.py) | KILLED |
| HLR-5603_NC_reader-raises-on-non-list | test_TC_5908 (tests/test_project_tags.py) | KILLED |
| HLR-5604_NC_count-archived-in-use | test_TC_5915 (tests/test_project_tags_app.py) | KILLED |
| HLR-5605_NC_append-tags | test_TC_5920 (tests/test_project_tags_app.py) | KILLED |
| HLR-5606_NC_drop-invalid-and-dismiss | test_TC_5922 (tests/test_project_tags_app.py) | KILLED |
| HLR-5607_NC_remap-p-key | test_TC_5926 (tests/test_project_tags_app.py) | KILLED |
| HLR-5608_NC_tags-inside-modal-grid | TC_5930 or TC_5931 (tests/test_project_tags_app.py) | KILLED |
| LLR-5601.1_NC_always-write-empty-tags | test_TC_5901 (tests/test_project_tags.py) | KILLED |
| LLR-5601.2_NC_resurrect-legacy-extra-tags | test_TC_5902 (tests/test_project_tags.py) | KILLED |
| LLR-5602.1_NC_keep-case | test_TC_5903 (tests/test_project_tags.py) | KILLED |
| LLR-5602.2_NC_split-commas-only | test_TC_5904 (tests/test_project_tags.py) | KILLED |
| LLR-5602.3_NC_allow-leading-hyphen | test_TC_5905 (tests/test_project_tags.py) | KILLED |
| LLR-5602.4_NC_keep-last-occurrence | test_TC_5906 (tests/test_project_tags.py) | KILLED |
| LLR-5602.5_NC_keep-every-entry | test_TC_5907 (tests/test_project_tags.py) | KILLED |
| LLR-5603.1_NC_iterate-non-list-as-list | test_TC_5908 (tests/test_project_tags.py) | KILLED |
| LLR-5603.2_NC_flatten-nested-list | test_TC_5909 (tests/test_project_tags.py) | KILLED |
| LLR-5603.3_NC_keep-control-in-stored-tag | test_TC_5910 (tests/test_project_tags.py) | SURVIVED |
| LLR-5603.4_NC_truncate-overlong | test_TC_5911 (tests/test_project_tags.py) | KILLED |
| LLR-5603.5_NC_no-cap-thousands | test_TC_5912 (tests/test_project_tags.py) | KILLED |
| LLR-5603.6_NC_team-sync-copies-tags-raw | test_TC_5913 (tests/test_project_tags.py) | KILLED |
| LLR-5603.7_NC_sync-overwrites-existing-tags | test_TC_5932 (tests/test_project_tags.py) | KILLED |
| LLR-5603.8_NC_reader-raises-on-hostile-sync | test_TC_5933 (tests/test_project_tags.py) | KILLED |
| LLR-5604.1_NC_prefill-raw-stored-strings | test_TC_5914 (tests/test_project_tags_app.py) | KILLED |
| LLR-5604.2_NC_count-archived-projects | test_TC_5915 (tests/test_project_tags_app.py) | KILLED |
| LLR-5604.3_NC_sidecar-in-peeked-folder | test_TC_5916 (tests/test_project_tags_app.py) | KILLED |
| LLR-5604.4_NC_board-load-without-catch | test_TC_5917 (tests/test_project_tags_app.py) | KILLED |
| LLR-5604.5_NC_label-default-width-auto | test_TC_5918 (tests/test_project_tags_app.py) | KILLED |
| LLR-5605.1_NC_save-typed-text-raw | test_TC_5919 (tests/test_project_tags_app.py) | SURVIVED |
| LLR-5605.2_NC_append-tags-to-old | test_TC_5920 (tests/test_project_tags_app.py) | KILLED |
| LLR-5605.3_NC_escape-saves | test_TC_5921 (tests/test_project_tags_app.py) | KILLED |
| LLR-5606.1_NC_drop-invalid-entry | test_TC_5922 (tests/test_project_tags_app.py) | KILLED |
| LLR-5606.2_NC_keep-first-eight-and-dismiss | test_TC_5923 (tests/test_project_tags_app.py) | KILLED |
| LLR-5606.3_NC_keep-control-bytes | test_TC_5924 (tests/test_project_tags_app.py) | KILLED |
| LLR-5606.4_NC_apply-tags-before-dates | test_TC_5925 (tests/test_project_tags_app.py) | KILLED |
| LLR-5606.5_NC_apply-date-before-tags | test_TC_5934 (tests/test_project_tags_app.py) | KILLED |
| LLR-5607.1_NC_remap-P-key | test_TC_5926 (tests/test_project_tags_app.py) | KILLED |
| LLR-5607.2_NC_reject-non-ascii | TC_5927 (tests/test_project_tags_app.py) | KILLED |
| LLR-5607.3_NC_add-tags-keymap-binding | test_TC_5928 (tests/test_project_tags.py) | KILLED |
| LLR-5607.4_NC_skip-tags-in-tab-order | test_TC_5935 (tests/test_project_tags_app.py) | KILLED |
| LLR-5607.5_NC_change-key-line-word | test_TC_5936 (tests/test_project_tags_app.py) | KILLED |
| LLR-5608.1_NC_paint-tag-on-kanban | test_TC_5929 (tests/test_project_tags.py) | KILLED |
| LLR-5608.2_NC_tags-inside-modal-grid | test_TC_5930 (tests/test_project_tags_app.py) | KILLED |
| LLR-5608.3_NC_rewrite-peeked-board | test_TC_5931 (tests/test_project_tags_app.py) | KILLED |

## Findings — SURVIVED / TIMEOUT

TIMEOUT: none.

### Finding 1 — LLR-5603.3_NC_keep-control-in-stored-tag: SURVIVED

Transcript line:

    LLR-5603.3_NC_keep-control-in-stored-tag: SURVIVED (exit 0) target -k test_TC_5910
        .                                                                        [100%]
        1 passed, 22 deselected in 0.20s

Mutant: removed `strip_controls` from `normalise_tag_entry` (models.py). TC-5910 stayed green
because `normalise_tags` strips control characters before it calls `normalise_tag_entry`
(`cleaned = unicodedata.normalize("NFC", strip_controls(entry))`), so the inner stripping is
redundant on the stored-tag path. The target test only goes RED when the control stripping is
removed at both layers (or at the outer `normalise_tags` plus `normalise_tag_entry`); the
single-site mutant is killed only by a simultaneous two-site change. Reported as a SURVIVED
finding per instructions, not altered.

### Finding 2 — LLR-5605.1_NC_save-typed-text-raw: SURVIVED

Transcript line:

    LLR-5605.1_NC_save-typed-text-raw: SURVIVED (exit 0) target -k test_TC_5919
        .                                                                        [100%]
        1 passed, 39 deselected in 3.66s

Mutant: made `ProjectModal._save` put the raw comma-split field text into the payload
(`[t.strip() for t in tags_field.value.split(",") if t.strip()]`) instead of the normalised
`list(tags)`. TC-5919 stayed green because the new-project path passes that payload to
`Project(**data)` and the saved file is normalised again by `Board._to_dict` through
`project_tags(item)` (`normalise_tags`), so the board file still contains
`["acme", "lanzamiento"]`. The raw-payload defect is masked by the save-time reader unless the
serialiser also writes the raw field; TC-5919 asserts the file, not the modal payload directly.
Reported as a SURVIVED finding per instructions, not altered.

## Case rows added for the amended canon requirements

Added to `.dev-flow/2026-12-17-batch-01/incT1/02-test-cases-T1.md` under
"Amended canon requirements — rows for the amended clause" (24 rows total):

- HLR-404/1..5 (5 rows): `test_TC_5913_team_json_new_project_takes_normalised_tags`,
  `test_TC_5933_team_json_hostile_tags_new_project_no_raise`,
  `test_TC_5932_team_json_existing_project_keeps_its_tags`,
  `test_AT_5604_team_json_project_tags`,
  `test_TC_413_a_synced_field_passes_the_loading_rule`.
- LLR-404.1/1..11 (11 rows): `test_TC_5908_non_list_stored_tags_read_empty`,
  `test_TC_5909_non_strings_and_nested_lists_are_ignored`,
  `test_TC_5910_controls_removed_from_stored_tags`,
  `test_TC_5911_overlong_stored_entry_ignored_not_truncated`,
  `test_TC_5912_thousands_of_stored_entries_read_totally`,
  `test_TC_5913_team_json_new_project_takes_normalised_tags`,
  `test_TC_5932_team_json_existing_project_keeps_its_tags`,
  `test_TC_5933_team_json_hostile_tags_new_project_no_raise`,
  `test_TC_413_a_synced_field_passes_the_loading_rule`,
  `test_TC_413_absent_keys_are_not_applied`,
  `test_TC_413_new_projects_and_duplicate_ids`.
- LLR-2102.1/1..8 (8 rows): `test_TC_5901_stored_shape_and_round_trip`,
  `test_TC_5902_project_tags_is_the_one_reader`,
  `test_TC_2102_show_in_present_is_false_only_for_the_json_false`,
  `test_TC_2102_present_rank_is_kept_only_as_an_integer`,
  `test_TC_2102_the_keys_are_written_only_off_their_default`,
  `test_TC_2102_the_oracle_board_keeps_its_bytes`,
  `test_TC_2102_the_presentation_order`,
  `test_TC_2102_a_team_pull_never_curates_this_presentation`.

All rows point at existing tests read in `tests/test_project_tags.py`,
`tests/test_project_tags_app.py`, `tests/test_sync_fields.py` and `tests/test_present_all.py`;
no new test was required.

## Final trace_check output

Command:

    /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md --base 806b9da --src taskboard

Output (exit 1, only the EVID line remains):

    EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md
    trace_check: 1 US, 47 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
