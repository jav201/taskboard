# Test cases — inc11D (batch 2026-12-22-batch-01)

Requirements: `inc11D/01-requirements.md` (they win). Examples: `inc11D/examples/examples.json`
(computed by `inc11D/examples/compute_examples.py` against `inc11C` `a766cd8`).

Test file: `D` = `tests/test_batch11_inc11d.py`.

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6130/1 | `schema, notes_oracle, url_validation` | D::test_at_6130_extract_project_info_and_readonly | full |
| HLR-6131/1 | `image_caps, image_security` | D::test_at_6131_offline_capped_raster_image_embedding | full |
| HLR-6132/1 | `workspace_sections, image_security` | D::test_at_6132_workspace_section_filters_download_and_xss | full |
| HLR-6133/1 | `deck_brief, image_security` | D::test_at_6133_deck_project_brief_and_xss_defense | full |
| HLR-6134/1 | `image_security` | D::test_at_6134_import_purity_determinism_and_no_path_leaks | full |
| LLR-6130.1/1 | `schema` | D::test_tc_7960_extract_adds_info_key_readonly | full |
| LLR-6130.2/1 | `notes_oracle, url_validation` | D::test_tc_7961_extract_notes_html_text_and_valid_urls | full |
| LLR-6131.1/1 | `image_caps` | D::test_tc_7962_embed_valid_raster_formats_and_budget | full |
| LLR-6131.2/1 | `image_caps` | D::test_tc_7963_embed_enforces_2mib_and_10mib_caps_before_read | full |
| LLR-6131.3/1 | `image_security` | D::test_tc_7964_embed_rejects_remote_unc_svg_spoofed_and_missing | full |
| LLR-6132.1/1 | `workspace_sections` | D::test_tc_7965_workspace_conditional_section_order_and_filtering | full |
| LLR-6132.2/1 | `workspace_sections` | D::test_tc_7966_workspace_download_view_reduce_parity | full |
| LLR-6132.3/1 | `image_security` | D::test_tc_7967_workspace_safe_data_img_and_text_content | full |
| LLR-6133.1/1 | `deck_brief` | D::test_tc_7968_deck_renders_brief_on_populated_only | full |
| LLR-6133.2/1 | `image_security` | D::test_tc_7969_deck_rejects_svg_js_and_attr_breakout | full |
| LLR-6134.1/1 | `schema` | D::test_tc_7970_import_purity_and_deterministic_bytes | full |
| LLR-6134.2/1 | `image_security` | D::test_tc_7971_zero_local_parent_path_leaks | full |

Rows: 17 (5 HLR, 12 LLR) covering all 17 active requirements of `inc11D/01-requirements.md`.
