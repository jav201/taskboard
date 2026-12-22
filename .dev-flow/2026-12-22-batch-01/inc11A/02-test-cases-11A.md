# Test cases — inc11A (batch 2026-12-22-batch-01)

Requirements: `inc11A/01-requirements.md` (they win). Examples: `inc11A/examples/examples.json`
(computed by `inc11A/examples/compute_examples.py` against `main` `1bf4ae8`).

Test file: `A` = `tests/test_batch11_inc11a.py`.

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6101/1 | `target_project_fields, hostile_from_dict` | A::test_at_6101_project_info_fields_and_total_from_dict | full |
| HLR-6102/1 | `empty_roundtrip_sha256` | A::test_at_6102_omit_when_empty_and_lossless_roundtrip | full |
| HLR-6103/1 | `detection.has_info, detection.find_info_tasks` | A::test_at_6103_project_info_detection_helpers | full |
| HLR-6104/1 | `migration.initial_archive, migration.append_keep, migration.noop_keep` | A::test_at_6104_migrate_task_to_project_info | full |
| HLR-6105/1 | `move_project` | A::test_at_6105_cross_board_move_project_images | full |
| LLR-6101.1/1 | `baseline_project_fields, target_project_fields` | A::test_tc_7801_project_fields_order_and_project_keys | full |
| LLR-6101.2/1 | `hostile_from_dict[valid_full]` | A::test_tc_7802_from_dict_valid_fields_excluded_from_extra | full |
| LLR-6101.3/1 | `hostile_from_dict` | A::test_tc_7803_from_dict_hostile_payloads_total | full |
| LLR-6102.1/1 | `empty_roundtrip_sha256` | A::test_tc_7804_to_dict_omits_empty_and_whitespace_fields | full |
| LLR-6102.2/1 | `hostile_from_dict[valid_full]` | A::test_tc_7805_to_dict_roundtrip_and_no_extra_resurrection | full |
| LLR-6103.1/1 | `detection.has_info` | A::test_tc_7806_project_has_info_total | full |
| LLR-6103.2/1 | `detection.find_info_tasks` | A::test_tc_7807_find_info_tasks_filtering_and_order | full |
| LLR-6104.1/1 | `migration.initial_archive` | A::test_tc_7808_migrate_initial_fill_and_archive | full |
| LLR-6104.2/1 | `migration.append_keep` | A::test_tc_7809_migrate_append_dedup_and_keep | full |
| LLR-6104.3/1 | `migration.noop_keep` | A::test_tc_7810_migrate_noop_blank_or_duplicate | full |
| LLR-6105.1/1 | `move_project.refusal_template` | A::test_tc_7811_move_refuses_existing_target_project_images | full |
| LLR-6105.2/1 | `move_project.step_template, move_project.external_url` | A::test_tc_7812_move_project_carries_owned_images_and_rewrites | full |
| LLR-6105.3/1 | `move_project.step_template` | A::test_tc_7813_move_project_refuses_external_image_symlink | full |

Rows: 18 (5 HLR, 13 LLR) covering all 18 active requirements of `inc11A/01-requirements.md`.
