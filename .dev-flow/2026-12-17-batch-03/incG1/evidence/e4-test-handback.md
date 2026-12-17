# E4 hand-back — incG1 tester (batch 2026-12-17-batch-03)

Tester: Claude (Opus 5.5), BASE worktree `taskboard-wt/g1-test` (no implementation seen). No git
state changed; nothing under `taskboard/` written; every python run with `HOME=$(mktemp -d)`; no
clipboard or network touched (recorders in `tests/stages_fixture.py`, `nothing_sent` in P).

## Written

- `.dev-flow/2026-12-17-batch-03/incG1/02-test-cases-G1.md` — 205 case rows (63 requirements,
  every alternative), gaps G-1..G-5.
- `tests/stages_fixture.py` (shared seams), `tests/test_stages_model.py` (27 nodes, layer 0),
  `tests/test_stage_editor_app.py` (21 nodes, pilot), `tests/test_stage_save_app.py` (15 nodes,
  pilot + frames), `tests/test_people_email.py` (10 nodes) — 73 nodes. No existing test changed.

## trace_check (run from the repository root)

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md --tests tests --ids "HLR-570*" "HLR-5710" "LLR-570*" "LLR-5710.*"
trace_check: 63 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exit=0

$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md --tests tests --ids US-5701 HLR-570 HLR-5710 LLR-570 LLR-5710 AT-570 AT-5710 "TC-63[0-3]" TC-650 TC-651
trace_check: 1 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exit=0
```

The brief's literal patterns are prefixes; fnmatch matches only `HLR-5710` with them, so the
first run (wildcards) is the one that covers the increment: 63/63 requirements, 0 gaps.

## RED on base — every file written (73 failed, 0 passed, 0 errors at collection)

```
$ cd /home/javierg/github/taskboard-wt/g1-test   # BASE tree (no implementation)
$ HOME=$(mktemp -d) .venv/bin/python -c 'import taskboard; print(taskboard.__file__)'
/home/javierg/github/taskboard-wt/g1-test/taskboard/__init__.py
$ HOME=$(mktemp -d) .venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_stages_model.py tests/test_stage_editor_app.py tests/test_stage_save_app.py tests/test_people_email.py
FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF [ 98%]
F                                                                        [100%]
=================================== FAILURES ===================================
E   TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:57: TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
E   TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:57: TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
E   TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:57: TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
E   TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:57: TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:57: TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
E   AssertionError: assert ['extra', 'id'] == ['id', 'stage']
      
      At index 0 diff: 'extra' != 'id'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:270: AssertionError: assert ['extra', 'id'] == ['id', 'stage']
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   AssertionError: taskboard.models.task_stage does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.task_stage does not exist
E   AssertionError: taskboard.models.task_stage does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.task_stage does not exist
E   TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
/home/javierg/github/taskboard-wt/g1-test/tests/test_stages_model.py:57: TypeError: Project.__init__() got an unexpected keyword argument 'stages'. Did you mean 'status'?
E   AssertionError: taskboard.models.apply_project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.apply_project_stages does not exist
E   AssertionError: taskboard.models.apply_project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.apply_project_stages does not exist
E   textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   AssertionError: assert 'save' == 'f-stages'
      
      - f-stages
      + save
/home/javierg/github/taskboard-wt/g1-test/tests/test_stage_editor_app.py:179: AssertionError: assert 'save' == 'f-stages'
E   AssertionError: assert 'Portaln' == 'Portal'
      
      - Portal
      + Portaln
      ?       +
/home/javierg/github/taskboard-wt/g1-test/tests/test_stage_editor_app.py:218: AssertionError: assert 'Portaln' == 'Portal'
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-start' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-start' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   AssertionError: ['save']
    assert 'save' == 'f-stages'
      
      - f-stages
      + save
/home/javierg/github/taskboard-wt/g1-test/tests/test_stage_editor_app.py:584: AssertionError: ['save']
E   AssertionError: ['save']
    assert 'save' == 'f-stages'
      
      - f-stages
      + save
/home/javierg/github/taskboard-wt/g1-test/tests/test_stage_editor_app.py:584: AssertionError: ['save']
E   AssertionError: assert None == ('stage_add', True)
     +  where None = <built-in method get of dict object at 0x7f56a64feb40>('alt+n')
     +    where <built-in method get of dict object at 0x7f56a64feb40> = {'escape': ('cancel', False), 'ctrl+v': ('paste_text', True), 'ctrl+c': ('copy_text', True), 'ctrl+e': ('pick_emoji', True), ...}.get
/home/javierg/github/taskboard-wt/g1-test/tests/test_stage_editor_app.py:617: AssertionError: assert None == ('stage_add', True)
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stages' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   AssertionError: taskboard.models.task_stage does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.task_stage does not exist
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-stage-name' on ProjectModal()
E   AssertionError: taskboard.models.project_stages does not exist
/home/javierg/github/taskboard-wt/g1-test/tests/stages_fixture.py:50: AssertionError: taskboard.models.project_stages does not exist
E   TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:81: TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
E   AssertionError: people.Person has no email field
    assert False
     +  where False = hasattr(Person(id='ana.ruiz', name='Ana Ruiz', role='', note=''), 'email')
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:47: AssertionError: people.Person has no email field
E   AssertionError: people.Person has no email field
    assert False
     +  where False = hasattr(Person(id='ana.ruiz', name='Ana Ruiz', role='', note=''), 'email')
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:47: AssertionError: people.Person has no email field
E   AssertionError: people.Person has no email field
    assert False
     +  where False = hasattr(Person(id='ana.ruiz', name='Ana Ruiz', role='', note=''), 'email')
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:47: AssertionError: people.Person has no email field
E   TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:115: TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
E   TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:127: TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
E   AssertionError: assert 'Email' in ['Edit person @ana.ruiz', 'Name', 'Role', 'Note', '↵ / alt+s save   ⇥ next field   esc cancel']
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:176: AssertionError: assert 'Email' in ['Edit person @ana.ruiz', 'Name', 'Role', 'Note', '↵ / alt+s save   ⇥ next field   esc cancel']
E   textual.css.query.NoMatches: No nodes match '#f-email' on PersonForm()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-email' on PersonForm()
E   TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:253: TypeError: Directory.add() takes from 2 to 4 positional arguments but 5 were given
E   AssertionError: people.Person has no email field
    assert False
     +  where False = hasattr(Person(id='ana.ruiz', name='Ana Ruiz', role='PM', note=''), 'email')
/home/javierg/github/taskboard-wt/g1-test/tests/test_people_email.py:47: AssertionError: people.Person has no email field
=========================== short test summary info ============================
FAILED tests/test_stages_model.py::test_tc_6301_stages_are_written_only_when_non_empty
FAILED tests/test_stages_model.py::test_tc_6302_a_task_stage_is_written_only_when_set
FAILED tests/test_stages_model.py::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects
FAILED tests/test_stages_model.py::test_tc_6304_task_stage_reads_the_field_against_the_project
FAILED tests/test_stages_model.py::test_tc_6305_a_synced_new_project_reads_its_stages_through_the_loading_rule
FAILED tests/test_stages_model.py::test_tc_6306_an_existing_project_keeps_its_stages_against_team_json
FAILED tests/test_stages_model.py::test_tc_6340_closed_is_kept_only_while_the_stage_is_done
FAILED tests/test_stages_model.py::test_tc_6508_the_field_is_the_one_store_and_extra_is_never_written
FAILED tests/test_stages_model.py::test_tc_6509_the_new_fields_are_appended_after_id
FAILED tests/test_stages_model.py::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty['s1']
FAILED tests/test_stages_model.py::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[{'id': 's1', 'name': 'A'}]
FAILED tests/test_stages_model.py::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[7]
FAILED tests/test_stages_model.py::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[True]
FAILED tests/test_stages_model.py::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[None]
FAILED tests/test_stages_model.py::test_tc_6308_non_object_entries_are_ignored
FAILED tests/test_stages_model.py::test_tc_6309_an_unusable_stage_id_drops_its_stage
FAILED tests/test_stages_model.py::test_tc_6310_duplicate_ids_keep_the_first
FAILED tests/test_stages_model.py::test_tc_6311_a_long_list_keeps_the_first_stages_max
FAILED tests/test_stages_model.py::test_tc_6312_stage_names_are_cleaned - Ass...
FAILED tests/test_stages_model.py::test_tc_6313_stage_dates_read_canonical_or_null
FAILED tests/test_stages_model.py::test_tc_6314_an_end_before_the_start_reads_null
FAILED tests/test_stages_model.py::test_tc_6315_an_unknown_state_reads_planned
FAILED tests/test_stages_model.py::test_tc_6316_a_task_stage_is_read_totally
FAILED tests/test_stages_model.py::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id
FAILED tests/test_stages_model.py::test_tc_6318_an_unknown_stage_id_reads_none_and_the_file_keeps_it
FAILED tests/test_stages_model.py::test_tc_6330_layer0_apply_project_stages_clears_only_this_projects_orphans
FAILED tests/test_stages_model.py::test_tc_6511_layer0_an_empty_list_clears_every_stage_of_the_project
FAILED tests/test_stage_editor_app.py::test_tc_6319_the_stage_editor_shows_in_the_new_and_the_edit_form
FAILED tests/test_stage_editor_app.py::test_tc_6320_the_list_and_the_fields_are_prefilled
FAILED tests/test_stage_editor_app.py::test_tc_6321_the_highlight_shows_the_draft_and_typing_updates_it
FAILED tests/test_stage_editor_app.py::test_tc_6322_alt_n_and_n_in_the_list_add_a_draft
FAILED tests/test_stage_editor_app.py::test_tc_6323_a_full_draft_adds_nothing_and_says_so
FAILED tests/test_stage_editor_app.py::test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft
FAILED tests/test_stage_editor_app.py::test_tc_6510_a_stage_name_holding_markup_is_shown_literally
FAILED tests/test_stage_editor_app.py::test_tc_6325_stage_dates_are_read_through_the_date_words
FAILED tests/test_stage_editor_app.py::test_tc_6326_an_unreadable_stage_date_is_refused_in_place
FAILED tests/test_stage_editor_app.py::test_tc_6327_an_end_before_the_start_is_refused_and_the_same_day_saves
FAILED tests/test_stage_editor_app.py::test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned
FAILED tests/test_stage_editor_app.py::test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text
FAILED tests/test_stage_editor_app.py::test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand[size0]
FAILED tests/test_stage_editor_app.py::test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand[size1]
FAILED tests/test_stage_editor_app.py::test_tc_6337_the_stage_keys_are_bound_only_on_the_form
FAILED tests/test_stage_editor_app.py::test_tc_6512_the_date_echo_runs_once_and_stage_typing_leaves_it
FAILED tests/test_stage_editor_app.py::test_at_5702_a_hostile_board_opens_the_form_with_safe_stages
FAILED tests/test_stage_editor_app.py::test_at_5704_the_stage_editor - textua...
FAILED tests/test_stage_editor_app.py::test_at_5705_date_words_state_and_refusals
FAILED tests/test_stage_editor_app.py::test_at_5708_keys_windows_first_and_the_modal_geometry[size0]
FAILED tests/test_stage_editor_app.py::test_at_5708_keys_windows_first_and_the_modal_geometry[size1]
FAILED tests/test_stage_save_app.py::test_tc_6329_a_new_project_saves_its_stages
FAILED tests/test_stage_save_app.py::test_tc_6330_an_edit_saves_the_stages_and_clears_orphaned_tasks
FAILED tests/test_stage_save_app.py::test_tc_6331_cancel_discards_every_stage_edit
FAILED tests/test_stage_save_app.py::test_tc_6332_existing_ids_are_kept_and_new_ones_minted
FAILED tests/test_stage_save_app.py::test_tc_6501_closed_is_stamped_kept_and_cleared
FAILED tests/test_stage_save_app.py::test_tc_6511_clearing_every_stage_sends_an_empty_list
FAILED tests/test_stage_save_app.py::test_tc_6333_a_failed_new_project_save_rolls_back
FAILED tests/test_stage_save_app.py::test_tc_6334_a_failed_edit_save_rolls_back
FAILED tests/test_stage_save_app.py::test_tc_6338_every_view_renders_the_same_with_and_without_stages
FAILED tests/test_stage_save_app.py::test_tc_6339_the_box_the_grid_and_only_the_open_board_written
FAILED tests/test_stage_save_app.py::test_at_5701_stored_shape_round_trip_and_readers
FAILED tests/test_stage_save_app.py::test_at_5703_a_tasks_stage_and_unknown_ids
FAILED tests/test_stage_save_app.py::test_at_5706_saving_new_and_edit_orphans_and_cancel
FAILED tests/test_stage_save_app.py::test_at_5707_a_failed_save_rolls_back - ...
FAILED tests/test_stage_save_app.py::test_at_5709_no_other_surface_changed - ...
FAILED tests/test_people_email.py::test_tc_6502_the_email_is_stored_and_a_legacy_record_reads_empty
FAILED tests/test_people_email.py::test_tc_6503_an_email_is_cleaned[control]
FAILED tests/test_people_email.py::test_tc_6503_an_email_is_cleaned[spaces]
FAILED tests/test_people_email.py::test_tc_6503_an_email_is_cleaned[empty] - ...
FAILED tests/test_people_email.py::test_tc_6504_a_long_email_is_cut_to_email_max
FAILED tests/test_people_email.py::test_tc_6505_an_email_that_is_not_an_address_is_kept_as_text
FAILED tests/test_people_email.py::test_tc_6506_the_people_form_shows_and_saves_the_email
FAILED tests/test_people_email.py::test_tc_6507_the_email_never_leaves_people_json
FAILED tests/test_people_email.py::test_tc_6513_a_record_writes_email_only_when_set
FAILED tests/test_people_email.py::test_at_5710_the_people_directory_email - ...
73 failed in 21.68s
```

## Law guards on base with the new files present

`tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py
tests/test_colour_budget_app.py tests/test_hygiene.py` → 73 passed (package
`/home/javierg/github/taskboard-wt/g1-test/taskboard/__init__.py`).

## Oracle check (tester-side, outside the repo)

To show the tests can go GREEN and can fail, the tester wrote a throwaway stand-in of the slice
in a copy at `/tmp/g1ref` (never in any worktree; not the implementation): 73/73 passed twice
(package `/tmp/g1ref/taskboard/__init__.py`). Seeded faults (negative controls) each turned the
named tests RED: always writing `"stages": []` (TC-6301, TC-6329); membership ignored (TC-6304,
TC-6318); last duplicate kept (TC-6310); legacy `extra` resurrected (TC-6303); non-`Task`
rejected (TC-6304, TC-6316); `stage` after `phase` (TC-6509); raw `extra["stage"]` written
(TC-6508); `super().on_input_changed` (TC-6512); plain `n` unguarded (TC-6335); `alt+n` not
priority (TC-6322, TC-6335, TC-6337); `Option(str)` rows (TC-6510); no edit rollback (TC-6334,
AT-5707); project left appended (TC-6333, AT-5707); `closed` kept off done / restamped
(TC-6501); `"stages"` omitted when empty (TC-6329, TC-6511, AT-5706); `asdict` records
(TC-6513, AT-5710); id minted on rename (TC-6330, TC-6332).

## Open gaps (one line each)

- G-1: `form.saved_payload.stages[0].closed` (`2026-11-27`) contradicts LLR-5706.5 for a NEW project; tests expect `stage_closed.editor.new_done` there (requirements win) — examples/LLR-5706.1 text need a fix.
- G-2: LLR-5708.3's "no KEYMAP row whose action names stages" collides with incG3's `<`/`>` stage-move row; tests assert no `alt+n`/`alt+x`/`stage_add`/`stage_delete` row instead.
- G-3: the brief's trace_check id patterns are prefixes, not fnmatch globs; wildcards used (above).
- G-4: the R-E5-1 failure is injected through `Board.save` (the requirement's seam); a save path through `save_atomic` would bypass it.
- G-5: `PersonForm`'s four-field result and the stage editor's height could disturb shipped tests the requirements do not re-baseline; on the tester's stand-in `test_people_view.py`, `test_people_directory.py`, `test_people_picker.py`, `test_date_echo.py` stayed green (120 passed) — rerun them on the real implementation at E5.
