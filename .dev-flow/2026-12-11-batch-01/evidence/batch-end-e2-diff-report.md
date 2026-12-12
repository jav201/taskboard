# Code-Wire extractor report

- Marks found: 58
- Graph nodes parsed: 60
- Real calls between marked nodes: 214
- Findings: 54 (53 drift, 1 info)
- Ambiguous call resolutions (a name matched several defs): 928
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 2 |
| Input in graph, not a parameter in code | 1 |
| Parameter in code, not an input in graph | 12 |
| Input type mismatch | 11 |
| Parameter unannotated in code (cannot compare) | 13 |
| Default value mismatch | 4 |
| Output type mismatch | 9 |
| Return unannotated in code (cannot compare) | 1 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `ProjectModal._save` | `country_code` | taskboard/modals.py:1560 |
| `ProjectModal.compose` | `country_code` | taskboard/modals.py:1478 |
| `ProjectPicker.action_edit` | `ProjectModal.__init__` | taskboard/modals.py:1652 |
| `ProjectPicker.action_edit` | `ProjectPicker._on_edited` | taskboard/modals.py:1653 |
| `ProjectPicker.action_edit` | `calendar_names` | taskboard/modals.py:1652 |
| `TaskModal._save` | `country_code` | taskboard/modals.py:1443 |
| `TaskModal.compose` | `country_code` | taskboard/modals.py:859, taskboard/modals.py:895 |
| `TaskModal.on_select_changed` | `country_code` | taskboard/modals.py:859 |
| `TaskboardApp._on_project_added` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp._on_project_added` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp._on_project_added` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp._on_project_added` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp._on_project_added` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp._on_project_added` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp._on_project_added` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp._on_project_added` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp._on_project_added` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp._on_project_added` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp._on_project_added` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp._on_project_added` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp._on_project_added` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp._on_project_added` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp._on_setup_date_added` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp._on_setup_date_added` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp._on_setup_date_added` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp._on_setup_date_added` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp._on_setup_date_added` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp._on_setup_date_added` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp._on_setup_date_added` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp._on_setup_date_added` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp._on_setup_date_added` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp._on_setup_date_added` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp._on_setup_date_added` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp._on_setup_date_added` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp._on_setup_date_added` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp._on_setup_date_added` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp._on_task_added` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp._on_task_added` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp._on_task_added` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp._on_task_added` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp._on_task_added` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp._on_task_added` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp._on_task_added` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp._on_task_added` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp._on_task_added` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp._on_task_added` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp._on_task_added` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp._on_task_added` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp._on_task_added` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp._on_task_added` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp._on_task_edited` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp._on_task_edited` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp._on_task_edited` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp._on_task_edited` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp._on_task_edited` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp._on_task_edited` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp._on_task_edited` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp._on_task_edited` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp._on_task_edited` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp._on_task_edited` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp._on_task_edited` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp._on_task_edited` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp._on_task_edited` | `project_calendar` | taskboard/models.py:2567, taskboard/views.py:6102 |
| `TaskboardApp._on_task_edited` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp._on_task_edited` | `task_calendar` | taskboard/models.py:2493, taskboard/models.py:2505, taskboard/models.py:2522 |
| `TaskboardApp._stage_setup_state` | `counter_mode` | taskboard/app.py:3001 |
| `TaskboardApp._stage_setup_state` | `staged_calendar` | taskboard/app.py:2987 |
| `TaskboardApp.action_add_project` | `ProjectModal.__init__` | taskboard/app.py:5128 |
| `TaskboardApp.action_add_project` | `calendar_names` | taskboard/app.py:5128 |
| `TaskboardApp.action_milestone_toggle` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp.action_milestone_toggle` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp.action_milestone_toggle` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp.action_milestone_toggle` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp.action_milestone_toggle` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp.action_milestone_toggle` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp.action_milestone_toggle` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp.action_milestone_toggle` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp.action_milestone_toggle` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp.action_milestone_toggle` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp.action_milestone_toggle` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp.action_milestone_toggle` | `milestone_mark` | taskboard/app.py:3619, taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp.action_milestone_toggle` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp.action_milestone_toggle` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp.action_setup_add` | `TaskboardApp._on_setup_date_added` | taskboard/app.py:4585 |
| `TaskboardApp.action_setup_add` | `TaskboardApp._setup_cursor_item` | taskboard/app.py:4572 |
| `TaskboardApp.action_setup_edit` | `TaskboardApp._setup_cursor_item` | taskboard/app.py:4449 |
| `TaskboardApp.action_setup_edit` | `TaskboardApp.action_setup_add` | taskboard/app.py:4479 |
| `TaskboardApp.action_setup_edit` | `TaskboardApp.action_setup_toggle` | taskboard/app.py:4477 |
| `TaskboardApp.action_setup_edit` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp.action_setup_edit` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp.action_setup_edit` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp.action_setup_edit` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp.action_setup_edit` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp.action_setup_edit` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp.action_setup_edit` | `milestone_mark` | taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp.action_setup_edit` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp.action_setup_edit` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp.action_setup_remove` | `TaskboardApp._setup_cursor_item` | taskboard/app.py:4659 |
| `TaskboardApp.action_setup_remove` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp.action_setup_remove` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp.action_setup_remove` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp.action_setup_remove` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp.action_setup_remove` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp.action_setup_remove` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp.action_setup_remove` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp.action_setup_remove` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp.action_setup_remove` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp.action_setup_remove` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp.action_setup_remove` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp.action_setup_remove` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp.action_setup_remove` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp.action_setup_remove` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp.action_setup_save` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp.action_setup_save` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp.action_setup_save` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp.action_setup_save` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp.action_setup_save` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp.action_setup_save` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp.action_setup_save` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp.action_setup_save` | `calendar_setting` | taskboard/app.py:4366 |
| `TaskboardApp.action_setup_save` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp.action_setup_save` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp.action_setup_save` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp.action_setup_save` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp.action_setup_save` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp.action_setup_save` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp.action_setup_save` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp.action_setup_section` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp.action_setup_section` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp.action_setup_section` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp.action_setup_section` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp.action_setup_section` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp.action_setup_section` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp.action_setup_section` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp.action_setup_section` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp.action_setup_section` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp.action_setup_section` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp.action_setup_section` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp.action_setup_section` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp.action_setup_section` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp.action_setup_section` | `render_setup` | taskboard/views.py:8696 |
| `TaskboardApp.action_setup_toggle` | `TaskboardApp._setup_cursor_item` | taskboard/app.py:4529 |
| `TaskboardApp.action_setup_toggle` | `_due_fact` | taskboard/views.py:6012 |
| `TaskboardApp.action_setup_toggle` | `_gantt_frame` | taskboard/views.py:3707 |
| `TaskboardApp.action_setup_toggle` | `_grid_c_hub` | taskboard/views.py:1102 |
| `TaskboardApp.action_setup_toggle` | `_present_brief` | prototypes/present_views/views_d.py:217, prototypes/present_views/views_proto.py:110, taskboard/views.py:7941 |
| `TaskboardApp.action_setup_toggle` | `_present_stack` | taskboard/views.py:7929 |
| `TaskboardApp.action_setup_toggle` | `_rail_cells` | taskboard/views.py:6216 |
| `TaskboardApp.action_setup_toggle` | `band_milestone_facts` | taskboard/views.py:6107 |
| `TaskboardApp.action_setup_toggle` | `card_cell` | taskboard/views.py:4590, taskboard/views.py:5478 |
| `TaskboardApp.action_setup_toggle` | `date_chip` | taskboard/views.py:4224, taskboard/views.py:4280, taskboard/views.py:4383, taskboard/views.py:4555, taskboard/views.py:4851, taskboard/views.py:4866 |
| `TaskboardApp.action_setup_toggle` | `lane_facts` | taskboard/views.py:1023, taskboard/views.py:1029 |
| `TaskboardApp.action_setup_toggle` | `lead_band` | taskboard/views.py:2001 |
| `TaskboardApp.action_setup_toggle` | `milestone_mark` | taskboard/views.py:1159, taskboard/views.py:1767, taskboard/views.py:2854, taskboard/views.py:4540 |
| `TaskboardApp.action_setup_toggle` | `project_calendar` | taskboard/views.py:6102 |
| `TaskboardApp.action_setup_toggle` | `render_setup` | taskboard/views.py:8696 |
| `_agenda_when` | `counter_days` | taskboard/views.py:8361 |
| `_agenda_when` | `counter_mode` | taskboard/views.py:386 |
| `_all_label` | `_present_due` | taskboard/views.py:8042 |
| `_chainmap_open_tile` | `counter_days` | taskboard/views.py:6898 |
| `_chainmap_open_tile` | `counter_mode` | taskboard/views.py:386 |
| `_chainmap_tile` | `counter_days` | taskboard/views.py:6861 |
| `_chainmap_tile` | `counter_mode` | taskboard/views.py:386 |
| `_due_fact` | `counter_days` | taskboard/views.py:5963 |
| `_due_fact` | `counter_mode` | taskboard/views.py:386 |
| `_gantt_frame` | `_gantt_field` | taskboard/views.py:3768 |
| `_gantt_frame` | `effective_country` | taskboard/views.py:3858, taskboard/views.py:3882 |
| `_gantt_frame` | `gantt_due_chip` | taskboard/views.py:3833, taskboard/views.py:3910 |
| `_gantt_frame` | `gantt_milestone_chip` | taskboard/views.py:3877, taskboard/views.py:3897 |
| `_gantt_frame` | `gantt_milestone_row` | taskboard/views.py:3880 |
| `_gantt_frame` | `milestone_mark` | taskboard/views.py:2871, taskboard/views.py:2958, taskboard/views.py:3119, taskboard/views.py:3126, taskboard/views.py:3241, taskboard/views.py:3381, taskboard/views.py:3802, taskboard/views.py:3890 |
| `_gantt_frame` | `project_calendar` | taskboard/views.py:3840 |
| `_gantt_frame` | `task_calendar` | taskboard/views.py:3883 |
| `_grid_c_hub` | `counter_days` | taskboard/views.py:1091 |
| `_grid_c_hub` | `counter_mode` | taskboard/views.py:386 |
| `_person_when` | `_agenda_when` | taskboard/views.py:9759 |
| `_present_brief` | `_present_due` | taskboard/views.py:7832 |
| `_present_due` | `counter_days` | taskboard/views.py:7349 |
| `_present_due` | `counter_mode` | taskboard/views.py:386 |
| `_present_heading` | `_present_due` | taskboard/views.py:7674 |
| `_present_stack` | `_present_heading` | taskboard/views.py:7722 |
| `_rail_cells` | `counter_days` | taskboard/views.py:396 |
| `_rail_cells` | `counter_mode` | taskboard/views.py:386 |
| `band_milestone_facts` | `counter_days` | taskboard/views.py:6045 |
| `band_milestone_facts` | `counter_mode` | taskboard/views.py:386 |
| `band_milestone_facts` | `milestone_mark` | taskboard/views.py:6054 |
| `card_cell` | `counter_days` | taskboard/views.py:396 |
| `card_cell` | `counter_mode` | taskboard/views.py:386 |
| `card_cell` | `reldue_token` | taskboard/views.py:502 |
| `counter_days` | `counter_mode` | taskboard/models.py:2403 |
| `counter_days` | `project_calendar` | taskboard/models.py:2408 |
| `counter_days` | `task_calendar` | taskboard/models.py:2407 |
| `date_chip` | `counter_days` | taskboard/views.py:652 |
| `date_chip` | `counter_mode` | taskboard/views.py:386 |
| `effective_country` | `country_code` | taskboard/models.py:2311, taskboard/models.py:2315 |
| `gantt_due_chip` | `counter_days` | taskboard/views.py:2687 |
| `gantt_due_chip` | `counter_mode` | taskboard/views.py:386 |
| `gantt_milestone_chip` | `counter_days` | taskboard/views.py:2910 |
| `gantt_milestone_chip` | `counter_mode` | taskboard/views.py:386 |
| `gantt_milestone_row` | `milestone_mark` | taskboard/views.py:2958, taskboard/views.py:3088 |
| `lead_band` | `counter_days` | taskboard/views.py:1910 |
| `lead_band` | `counter_mode` | taskboard/views.py:386 |
| `lead_band` | `milestone_mark` | taskboard/views.py:1858 |
| `lead_band` | `pressure_chip` | taskboard/views.py:1870 |
| `milestone_mark` | `counter_days` | taskboard/views.py:2750 |
| `milestone_mark` | `counter_mode` | taskboard/views.py:386 |
| `pressure_chip` | `counter_days` | taskboard/views.py:1399, taskboard/views.py:1401 |
| `pressure_chip` | `counter_mode` | taskboard/views.py:386 |
| `project_calendar` | `_country_calendar` | taskboard/models.py:2364 |
| `project_calendar` | `country_code` | taskboard/models.py:2362 |
| `reldue_token` | `counter_days` | taskboard/views.py:578 |
| `reldue_token` | `counter_mode` | taskboard/views.py:386 |
| `task_calendar` | `_country_calendar` | taskboard/models.py:2344, taskboard/models.py:2349 |
| `task_calendar` | `country_code` | taskboard/models.py:2342, taskboard/models.py:2347 |

Top-level sites (no marked node above them):

- `ProjectModal._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:1534, taskboard/modals.py:2919
- `ProjectModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `ProjectPicker.action_edit`: taskboard/modals.py:1645
- `TaskModal._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:1363, taskboard/modals.py:2919
- `TaskModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp._on_task_edited`: taskboard/app.py:4897
- `TaskboardApp._setup_cursor_item`: taskboard/app.py:3450
- `TaskboardApp._stage_setup_state`: taskboard/app.py:4293
- `TaskboardApp.action_setup_add`: taskboard/app.py:4860
- `TaskboardApp.action_setup_edit`: taskboard/app.py:4884
- `TaskboardApp.action_setup_remove`: taskboard/app.py:5038
- `TaskboardApp.action_setup_section`: taskboard/app.py:4711
- `_agenda_when`: prototypes/milestone_marks/proto.py:222, taskboard/views.py:8398
- `_all_label`: taskboard/views.py:8077
- `_chainmap_open_tile`: taskboard/views.py:7060
- `_chainmap_tile`: taskboard/views.py:7054
- `_gantt_field`: prototypes/milestone_marks/proto.py:328, prototypes/milestone_row/proto.py:323
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:9443, taskboard/views.py:9631
- `_person_when`: taskboard/views.py:9822
- `_present_brief`: prototypes/present_rulers/app_capture.py:150, prototypes/present_rulers/proto.py:156
- `_present_due`: prototypes/present_portfolio/portfolio_proto.py:117, prototypes/present_views/views_proto.py:86
- `_rail_cells`: taskboard/views.py:6328
- `card_cell`: prototypes/kanban_priority/proto.py:120, prototypes/next_level/proto.py:311, prototypes/next_level/proto.py:487
- `date_chip`: prototypes/kanban_priority/proto.py:141, prototypes/next_level/proto.py:449
- `gantt_due_chip`: prototypes/milestone_row/proto.py:345
- `gantt_milestone_chip`: prototypes/milestone_marks/proto.py:325, prototypes/milestone_row/proto.py:330
- `gantt_milestone_row`: taskboard/views.py:7774
- `lane_facts`: taskboard/report_html.py:118, taskboard/report_html.py:120
- `lead_band`: .fast-dev-flow/probes/_probe_cost.py:121, .fast-dev-flow/probes/_probe_cost.py:69, .fast-dev-flow/probes/_probe_identity.py:65
- `milestone_mark`: prototypes/milestone_row/proto.py:224, prototypes/milestone_row/proto.py:254, prototypes/milestone_row/proto.py:274, prototypes/milestone_row/proto.py:279, taskboard/app.py:3578, taskboard/views.py:10251, taskboard/views.py:2141, taskboard/views.py:8401, taskboard/views.py:9828
- `project_calendar`: taskboard/views.py:7025
- `reldue_token`: taskboard/views.py:2153, taskboard/views.py:5885
- `task_calendar`: taskboard/app.py:3883

## Graph node without mark (no code yet)

- `taskboard/dates.py` — `COUNTRY_NAMES`
- `taskboard/views.py` — `_PresentGeo`

## Input in graph, not a parameter in code

- `taskboard/modals.py:1464` — graph input `project?` not a parameter of `ProjectModal.__init__`

## Parameter in code, not an input in graph

- `taskboard/models.py:2263` — parameter `counters: None` not in graph
- `taskboard/app.py:4587` — parameter `group: str | None` not in graph
- `taskboard/views.py:8801` — parameter `team_state: TeamState | None` not in graph
- `taskboard/views.py:408` — parameter `prefix: str` not in graph
- `taskboard/views.py:408` — parameter `prefix_color: str` not in graph
- `taskboard/views.py:408` — parameter `allow_priority: bool` not in graph
- `taskboard/views.py:408` — parameter `marks: dict[str, tuple[int, int]] | None` not in graph
- `taskboard/views.py:408` — parameter `readonly: bool` not in graph
- `taskboard/views.py:408` — parameter `badge: bool` not in graph
- `taskboard/views.py:408` — parameter `title_floor: int` not in graph
- `taskboard/modals.py:864` — parameter `event: Select.Changed` not in graph
- `taskboard/modals.py:1464` — parameter `project: Project | None` not in graph

## Input type mismatch

- `taskboard/models.py:2394` — `task`: graph `Task` vs code `Task | None`
- `taskboard/models.py:2394` — `project_id`: graph `* str` vs code `str | None`
- `taskboard/views.py:5960` — `board`: graph `Board` vs code `Board | None`
- `taskboard/views.py:5960` — `project_id`: graph `str` vs code `str | None`
- `taskboard/views.py:2674` — `board`: graph `Board` vs code `Board | None`
- `taskboard/views.py:2674` — `task`: graph `Task` vs code `Task | None`
- `taskboard/views.py:2674` — `project_id`: graph `* str` vs code `str | None`
- `taskboard/views.py:7344` — `task`: graph `Task` vs code `Task | None`
- `taskboard/views.py:7344` — `project_id`: graph `* str` vs code `str | None`
- `taskboard/views.py:980` — `start_date`: graph `* Optional[str]` vs code `str | None`
- `taskboard/modals.py:1464` — `board_hint`: graph `str` vs code `str | None`

## Parameter unannotated in code (cannot compare)

- `taskboard/models.py:2263` — `old` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:8801` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6120` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6120` — `today` has no annotation (graph: `date`)
- `taskboard/models.py:2285` — `raw` has no annotation (graph: `Any`)
- `taskboard/views.py:3721` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:3721` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:3721` — `selected_id` has no annotation (graph: `str`)
- `taskboard/views.py:3721` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:3721` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:3721` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:3721` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:3721` — `tick` has no annotation (graph: `int`)

## Default value mismatch

- `taskboard/views.py:5960` — `board`: graph no default vs code default `None`
- `taskboard/views.py:5960` — `project_id`: graph no default vs code default `None`
- `taskboard/views.py:2674` — `board`: graph no default vs code default `None`
- `taskboard/modals.py:1464` — `board_hint`: graph no default vs code default `None`

## Output type mismatch

- `taskboard/views.py:564` — graph `tuple[str text, str` vs code `tuple[str, str]`
- `taskboard/views.py:643` — graph `tuple[str text, str` vs code `tuple[str, str]`
- `taskboard/views.py:5960` — graph `tuple[str text, str` vs code `tuple[str, str]`
- `taskboard/views.py:7344` — graph `tuple[str text, str` vs code `tuple[str, str]`
- `taskboard/views.py:8358` — graph `tuple[str text, str` vs code `tuple[str, str]`
- `taskboard/views.py:2734` — graph `tuple[str glyph, str style, str` vs code `tuple[str, str, str]`
- `taskboard/views.py:1386` — graph `tuple[str text, str` vs code `tuple[str, str]`
- `taskboard/views.py:1077` — graph `tuple[str hub, Optional[int]` vs code `tuple[str, int | None]`
- `taskboard/views.py:9757` — graph `tuple[str text, str` vs code `tuple[str, str]`

## Return unannotated in code (cannot compare)

- `taskboard/views.py:3721` — graph `tuple[list[str], set[str], list, GanttAxis]`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 6 replaced by a later graph: `render_setup`, `TaskboardApp.action_setup_toggle`, `TaskboardApp.action_setup_edit`, `TaskboardApp.action_setup_save`, `TaskboardApp._stage_setup_state`, `project_calendar`
