# Test cases — inc12A (batch 2026-12-23-batch-01)

Full traceability table mapping every `inc12A` HLR (`HLR-6201`–`HLR-6204`) and LLR
(`LLR-6201.1`–`LLR-6204.2`) to executable tests in `tests/test_batch12_inc12a.py`.

| Req/Case | Test ID | Test function (`tests/test_batch12_inc12a.py`) | Oracle / Assertion |
|---|---|---|---|
| `HLR-6201/1` | `AT-6201` | `test_at_6201_tab_seat_keymap_palette_and_readme` | `Tab` scoped to `("kanban", "focus", "swimlanes", "gantt")`, `len(KEYMAP) == 78`, `README.md` updated |
| `LLR-6201.1/1` | `TC-8001` | `test_tc_8001_tab_keymap_views_bar_and_palette` | `tab.views == ("kanban", "focus", "swimlanes", "gantt")`, `⇥` in `bar_keys("gantt")`, live in `palette_rows("gantt")`, `works_in(tab)` & `refuse_view(tab)` match `examples.json` |
| `LLR-6201.2/1` | `TC-8002` | `test_tc_8002_readme_tab_row_names_gantt` | `README.md` `## Keys` `Tab` row names `gantt`, `kanban`, `focus`, `lanes` |
| `HLR-6202/1` | `AT-6202` | `test_at_6202_tab_toggles_gantt_modes_and_preserves_posture` | End-to-end `Tab` cycling `"stages" ↔ "tasks"`, sticky across `Esc`, stageless outcome, unstaged focus clear |
| `LLR-6202.1/1` | `TC-8003` | `test_tc_8003_tab_cycles_stages_and_tasks_sticky_across_esc` | Mixed board: `Tab` shows staged + unstaged + Inbox (`"tasks"`), `Esc` keeps `"tasks"`, second `Tab` returns to Stage Gantt (`"stages"`) |
| `LLR-6202.2/1` | `TC-8004` | `test_tc_8004_tab_on_stageless_board_keeps_stages_and_reports_outcome` | Stageless board: `Tab` keeps `gantt_presentation == "stages"`, emits `empty_stages_outcome` on `#statusline`, 0 `notify` calls |
| `LLR-6202.3/1` | `TC-8005` | `test_tc_8005_tab_preserves_selection_and_clears_unstaged_focus` | Stage row → `Tab` selects task of same project; unstaged `focused_project_id` in `"tasks"` → `Tab` clears focus and paints Stage Gantt |
| `HLR-6203/1` | `AT-6203` | `test_at_6203_gantt_render_dispatch_and_header_cues` | `render_view` dispatch + subtle header cues + zero clipping + stageless byte-identity |
| `LLR-6203.1/1` | `TC-8006` | `test_tc_8006_render_view_gantt_presentation_dispatch` | `render_view(..., gantt_presentation="tasks")` renders all projects + Inbox; `"stages"` renders Stage Gantt; stageless board byte-identical |
| `LLR-6203.2/1` | `TC-8007` | `test_tc_8007_stage_gantt_unstaged_cue_and_narrow_shed` | Mixed board unfocused paints `· 2 without stages (⇥ all)` while keeping right suffix; sheds cleanly when narrow; omitted when `N == 0` or focused |
| `LLR-6203.3/1` | `TC-8008` | `test_tc_8008_render_gantt_staged_hint_and_baseline_identity` | `staged_hint=True` shows `· all projects (⇥ stages)` (unfocused) / `· ⇥ stages` (focused); `staged_hint=False` matches `stageless_gantt_sha256` |
| `HLR-6204/1` | `AT-6204` | `test_at_6204_tasks_mode_actions_palette_and_lens_coexistence` | `F`, cursor, `stage_move`, `ctrl+p` `Layout`, and `#` tag lens coexistence in `"tasks"` mode |
| `LLR-6204.1/1` | `TC-8009` | `test_tc_8009_tasks_mode_focus_cursor_stage_move_and_palette` | In `"tasks"` mode: `_stage_scope() is None`, `F` reaches unstaged project, `↓`/`↑` moves across tasks, `>` refuses cleanly, `palette_run("toggle_presentation")` toggles modes |
| `LLR-6204.2/1` | `TC-8010` | `test_tc_8010_tab_works_inside_cross_board_tag_lens` | In `#` tag lens spanning 1 staged board + 1 unstaged board, `Tab` switches to `"tasks"` showing both projects while preserving `lens_tag`, and second `Tab` returns to Stage Gantt |
