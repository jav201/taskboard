# Mutant battery — inc11A (batch 2026-12-22-batch-01)

**Result: 15/15 killed, 0 survived.**

| Mutant | File | Killer test | Status | Summary |
|---|---|---|---|---|
| `M01-LLR-6101.1` | `models.py` | `test_tc_7801_project_fields_order_and_project_keys` | **KILLED** | `1 failed, 17 deselected in 0.49s` |
| `M02-LLR-6101.2` | `models.py` | `test_tc_7802_from_dict_valid_fields_excluded_from_extra` | **KILLED** | `1 failed, 17 deselected in 0.49s` |
| `M03-LLR-6101.3` | `models.py` | `test_tc_7803_from_dict_hostile_payloads_total` | **KILLED** | `1 failed, 17 deselected in 0.50s` |
| `M04-LLR-6102.1-notes` | `models.py` | `test_tc_7804_to_dict_omits_empty_and_whitespace_fields` | **KILLED** | `1 failed, 17 deselected in 0.48s` |
| `M05-LLR-6102.2-extra` | `models.py` | `test_tc_7805_to_dict_roundtrip_and_no_extra_resurrection` | **KILLED** | `1 failed, 17 deselected in 0.52s` |
| `M06-LLR-6103.1-ws` | `models.py` | `test_tc_7806_project_has_info_total` | **KILLED** | `1 failed, 17 deselected in 0.51s` |
| `M07-LLR-6103.2-regex` | `models.py` | `test_tc_7807_find_info_tasks_filtering_and_order` | **KILLED** | `1 failed, 17 deselected in 0.49s` |
| `M08-LLR-6103.2-archived` | `models.py` | `test_tc_7807_find_info_tasks_filtering_and_order` | **KILLED** | `1 failed, 17 deselected in 0.50s` |
| `M09-LLR-6104.1-archive` | `models.py` | `test_tc_7808_migrate_initial_fill_and_archive` | **KILLED** | `1 failed, 17 deselected in 0.49s` |
| `M10-LLR-6104.2-append` | `models.py` | `test_tc_7809_migrate_append_dedup_and_keep` | **KILLED** | `1 failed, 17 deselected in 0.48s` |
| `M11-LLR-6104.2-dedup` | `models.py` | `test_tc_7809_migrate_append_dedup_and_keep` | **KILLED** | `1 failed, 17 deselected in 0.50s` |
| `M12-LLR-6104.3-changed` | `models.py` | `test_tc_7810_migrate_noop_blank_or_duplicate` | **KILLED** | `1 failed, 17 deselected in 0.50s` |
| `M13-LLR-6105.1-refusal` | `boards.py` | `test_tc_7811_move_refuses_existing_target_project_images` | **KILLED** | `1 failed, 17 deselected in 0.50s` |
| `M14-LLR-6105.2-rewrite` | `boards.py` | `test_tc_7812_move_project_carries_owned_images_and_rewrites` | **KILLED** | `1 failed, 17 deselected in 0.52s` |
| `M15-LLR-6105.3-symlink` | `boards.py` | `test_tc_7813_move_project_refuses_external_image_symlink` | **KILLED** | `1 failed, 17 deselected in 0.50s` |
