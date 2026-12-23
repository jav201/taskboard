# Test cases — inc11B (batch 2026-12-22-batch-01)

Requirements: `inc11B/01-requirements.md` (they win). Examples: `inc11B/examples/examples.json`
(computed by `inc11B/examples/compute_examples.py` against `inc11A` `f67260d`).

Test file: `B` = `tests/test_batch11_inc11b.py`.

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6110/1 | `seat` | B::test_at_6110_seat_help_palette_and_readme | full |
| HLR-6111/1 | `indicators` | B::test_at_6111_subtle_info_indicators_without_clutter | full |
| HLR-6112/1 | `picker_rows, picker_title_snippet` | B::test_at_6112_project_picker_d_binding_and_badges | full |
| HLR-6113/1 | `seat` | B::test_at_6113_app_dispatch_refusal_and_palette_forwarding | full |
| LLR-6110.1/1 | `seat` | B::test_tc_7850_keymap_d_seat_position_and_scoping | full |
| LLR-6110.2/1 | `seat` | B::test_tc_7851_readme_documents_d_after_r | full |
| LLR-6111.1/1 | `indicators.kanban_token, indicators.empty_band_plain_194` | B::test_tc_7852_kanban_band_info_indicator_and_milestone_priority | full |
| LLR-6111.2/1 | `indicators.gantt_token, indicators.gantt_wide_min` | B::test_tc_7853_gantt_group_label_info_bit_and_shedding | full |
| LLR-6111.3/1 | `indicators.stage_gantt_token` | B::test_tc_7854_stage_gantt_info_indicator_no_truncation | full |
| LLR-6112.1/1 | `picker_title_snippet` | B::test_tc_7855_project_picker_d_binding_title_and_action | full |
| LLR-6112.2/1 | `picker_rows` | B::test_tc_7856_project_picker_row_badges | full |
| LLR-6113.1/1 | `seat` | B::test_tc_7857_app_action_project_info_dispatch_and_refusals | full |
| LLR-6113.2/1 | `seat` | B::test_tc_7858_palette_run_project_info_over_project_picker | full |

Rows: 13 (4 HLR, 9 LLR) covering all 13 active requirements of `inc11B/01-requirements.md`.
