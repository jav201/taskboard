# Test cases — inc11C (batch 2026-12-22-batch-01)

Requirements: `inc11C/01-requirements.md` (they win). Examples: `inc11C/examples/examples.json`
(computed by `inc11C/examples/compute_examples.py` against `inc11B` `ba50fc6`).

Test file: `C` = `tests/test_batch11_inc11c.py`.

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6120/1 | `geometry` | C::test_at_6120_responsive_drawer_lifecycle_and_coexistence | full |
| HLR-6121/1 | `hostile_markup` | C::test_at_6121_drawer_content_markup_safety_images_and_banner | full |
| HLR-6122/1 | `url_validation, image_gate` | C::test_at_6122_in_drawer_shortcuts_and_safety_gates | full |
| HLR-6123/1 | `url_validation` | C::test_at_6123_split_ink_editor_and_clipboard_paste | full |
| HLR-6124/1 | `palette_command, migration_oracle` | C::test_at_6124_migrate_modal_and_palette_task_migration | full |
| HLR-6125/1 | `migration_oracle` | C::test_at_6125_atomic_persistence_rollback_and_single_notify | full |
| HLR-6126/1 | `migration_oracle` | C::test_at_6126_single_step_undo_for_edit_and_migration | full |
| LLR-6120.1/1 | `geometry` | C::test_tc_7900_drawer_geometry_and_resize | full |
| LLR-6120.2/1 | `geometry` | C::test_tc_7901_drawer_open_toggle_switch_and_esc_priority | full |
| LLR-6120.3/1 | `geometry` | C::test_tc_7902_drawer_tray_board_switch_and_narrow_close | full |
| LLR-6121.1/1 | `hostile_markup` | C::test_tc_7903_pure_formatters_markup_inert | full |
| LLR-6121.2/1 | `image_gate` | C::test_tc_7904_halfblock_image_renderer_and_fallbacks | full |
| LLR-6121.3/1 | `migration_oracle` | C::test_tc_7905_drawer_mig_banner_and_empty_state | full |
| LLR-6122.1/1 | `url_validation` | C::test_tc_7906_drawer_digits_and_o_open_urls | full |
| LLR-6122.2/1 | `image_gate` | C::test_tc_7907_drawer_O_opens_images_raw_safely | full |
| LLR-6122.3/1 | `migration_oracle` | C::test_tc_7908_drawer_scroll_edit_and_migrate_keys | full |
| LLR-6123.1/1 | `url_validation` | C::test_tc_7909_edit_modal_ink_mentions_preview_and_validation | full |
| LLR-6123.2/1 | `image_gate` | C::test_tc_7910_edit_modal_clipboard_paste_image | full |
| LLR-6124.1/1 | `migration_oracle` | C::test_tc_7911_migrate_modal_preview_basenames_and_choices | full |
| LLR-6124.2/1 | `palette_command` | C::test_tc_7912_palette_system_command_main_screen_only | full |
| LLR-6124.3/1 | `migration_oracle` | C::test_tc_7913_palette_migrate_any_project_task_and_refusals | full |
| LLR-6125.1/1 | `migration_oracle` | C::test_tc_7914_atomic_save_and_rollback_on_oserror | full |
| LLR-6125.2/1 | `palette_command` | C::test_tc_7915_single_pinfo_notify_site_in_app | full |
| LLR-6126.1/1 | `migration_oracle` | C::test_tc_7916_undo_project_info_edit_and_error_rollback | full |
| LLR-6126.2/1 | `migration_oracle` | C::test_tc_7917_undo_project_info_migration_and_stale_skip | full |

Rows: 25 (7 HLR, 18 LLR) covering all 25 active requirements of `inc11C/01-requirements.md`.
