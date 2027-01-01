# Cases, inc14a

| Case | Example | Test | Full or partial |
|---|---|---|---|
| LLR-6401.1/1 | pure hit-map spans across Kanban grouped/lanes/matrix, grid/waves swimlanes, agenda, Gantt + milestone lanes, Stage Gantt, all 6 Focus presentations, chainmap, windowed setup, and search overlay shift | tests/test_batch14_inc14a.py::test_tc_8201_llr_6401_1_pure_hit_map_across_all_views | full |
| LLR-6401.2/1 | hit_at rejects bools, negative and out-of-bounds coordinates, and malformed hit_map containers | tests/test_batch14_inc14a.py::test_tc_8202_llr_6401_2_hit_at_rejects_malformed_and_oob | full |
| LLR-6401.3/1 | left click selects right-column grid task, Kanban column-1 card, Stage Gantt stage/entry/task with stage_sel sync, and ignores empty/right-click | tests/test_batch14_inc14a.py::test_tc_8203_llr_6401_3_left_click_selects_across_views | full |
| LLR-6401.4/1 | double-click opens TaskDetails on tasks, ignores non-task stages, and preserves windowed Setup target across recentering | tests/test_batch14_inc14a.py::test_tc_8204_llr_6401_4_double_click_opens_details_and_setup_without_drift | full |
| LLR-6401.5/1 | mouse wheel moves selection cursor in selectable views and preserves native scrolling in flow | tests/test_batch14_inc14a.py::test_tc_8205_llr_6401_5_wheel_navigates_selectable_views_only | full |
| LLR-6401.6/1 | board click and wheel are ignored behind notice tray, project info drawer, when-strip, and modal screens | tests/test_batch14_inc14a.py::test_tc_8206_llr_6401_6_board_mouse_blocked_behind_overlays | full |
| LLR-6402.1/1 | bar_hit_map matches key_bar_plain display-cell slices exactly across widths, views, and layers | tests/test_batch14_inc14a.py::test_tc_8207_llr_6402_1_bar_hit_map_exact_alignment | full |
| LLR-6402.2/1 | KeyBar left click adjusts padding, runs action, ignores padding/gaps/right-click, and blocks actions behind modals | tests/test_batch14_inc14a.py::test_tc_8208_llr_6402_2_keybar_click_dispatches_and_isolates_modals | full |
