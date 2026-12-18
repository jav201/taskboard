# Test cases — incP3, keep (batch 2026-12-18-batch-01)

Requirements: `incP3/01-requirements.md` (they win). Examples: `incP3/examples/examples.json`
(`P2:` keys from `incP2/examples/examples.json`). Every expected value is read from them or
computed in the test from P1's real reading through the formats the requirements pin; none is
retyped, no id is expected (ids are fresh: they are read off the board). Format:
`roles/tester.md` — one row per alternative of a requirement: `<requirement id>/<n> | example id
| test name | full or partial`.

The rows of HLR-5848..5851 moved here from `incP2/02-test-cases-P2.md` at E3 (R-E3-B8-1) with
their test names; the E3 corrections renamed or added arms.

Test files (all new; P2's `tests/plan_fixture.py` is shared):

| key | file | layer |
|---|---|---|
| K | `tests/test_plan_keep_app.py` | pilot: `ctrl+s`, the refusals, the due date, `u`, `Q`; the board file's bytes, write spies, `save_atomic` raising `PermissionError`, the project changed behind the Plan |
| Q | `tests/test_plan_quit_app.py` | pilot: `q` / `ctrl+q` with drafts typed, kept, undone, on two boards; the capture view's guard; `App.exit` spied |
| L | `tests/test_plan_keep_units.py` | layer 0: the seat's `Q` row, the help's pinned line, the key delivery of `Q`, the README rows (on the merged README), the product-string scan, `quit_question`, the waiting-draft cases |

Seams are lazy (`need()` inside the test body), so the files collect on base. The RED-on-base
rule (E3-P2-19.3): on base every node FAILS — none is skipped. `p` opening the new-project form
and `Q` being unbound make TC-6860/6861 fail on base; the README rows TC-6862; the three
strings TC-6903; the shipped quit exiting at once TC-6905/6909's first arm. A node that needs
`taskboard.plan_view` or `taskboard.plan` fails at its `need()` seam; that RED proves only
absence, so its real RED control is its mutant (the requirement's *NC*), run by E4.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5848/1 | `keep.deadline.*`, `keep.due.*` | K::test_at_5848_keep | full |
| HLR-5849/1 | `copy.keep_*`, `copy_examples.*` | K::test_at_5849_refusals | full |
| HLR-5850/1 | `keep.deadline.undo`, `undo_entry` | K::test_at_5850_one_undo | full |
| HLR-5851/1 | `seat`, `help_global`, `readme`, `law` | K::test_at_5851_q_is_new_project | full |
| HLR-5860/1 | `waiting`, `quit` | Q::test_at_5860_quit_asks_while_a_draft_waits | full |
| LLR-5848.1/1 | `keep.deadline.stages`, `stage_keys` | K::test_tc_6847_keep_adds_the_records[stages] | full |
| LLR-5848.1/2 | `keep.deadline.tasks`, `phase.first` | K::test_tc_6847_keep_adds_the_records[tasks] | full |
| LLR-5848.1/3 | `P2:fixture.projects` | K::test_tc_6847_keep_adds_the_records[originals-unchanged] | full |
| LLR-5848.2/1 | one `created` | K::test_tc_6848_one_stamp | full |
| LLR-5848.3/1 | the write spy | K::test_tc_6849_one_atomic_write[one-save-atomic-no-history] | full |
| LLR-5848.3/2 | the write spy | K::test_tc_6849_one_atomic_write[other-boards-untouched] | full |
| LLR-5848.4/1 | `keep.deadline.outcome` | K::test_tc_6850_the_outcome_line[deadline-due-set] | full |
| LLR-5848.4/2 | `keep.default.outcome` | K::test_tc_6850_the_outcome_line[default-no-deadline] | full |
| LLR-5848.4/3 | `keep.due.has_one.suffix` | K::test_tc_6850_the_outcome_line[due-kept] | full |
| LLR-5848.4/4 | `keep.due.unreadable.suffix` | K::test_tc_6850_the_outcome_line[due-unreadable-kept] | full |
| LLR-5848.5/1 | shot `kept` | K::test_tc_6851_the_gantt_focused[state] | full |
| LLR-5848.5/2 | shot `kept` | K::test_tc_6851_the_gantt_focused[head] | full |
| LLR-5848.6/1 | a project `Externo` written meanwhile | K::test_tc_6852_the_last_save_wins | full |
| LLR-5848.7/1 | `keep.due.none` | K::test_tc_6900_the_deadline_becomes_the_due_date[none] | full |
| LLR-5848.7/2 | `keep.due.blank` | K::test_tc_6900_the_deadline_becomes_the_due_date[blank] | full |
| LLR-5848.7/3 | `keep.due.has_one` | K::test_tc_6900_the_deadline_becomes_the_due_date[has-one] | full |
| LLR-5848.7/4 | `keep.due.unreadable` | K::test_tc_6900_the_deadline_becomes_the_due_date[unreadable] | full |
| LLR-5848.7/5 | `keep.due.no_deadline` | K::test_tc_6900_the_deadline_becomes_the_due_date[no-deadline] | full |
| LLR-5849.1/1 | `copy_examples.keep_problem` | K::test_tc_6853_problems_refuse[one] | full |
| LLR-5849.1/2 | `copy_examples.keep_problem_more` | K::test_tc_6853_problems_refuse[three] | full |
| LLR-5849.1/3 | `copy_examples.keep_33` | K::test_tc_6855_a_33rd_stage_is_a_problem[33] | full |
| LLR-5849.1/4 | `copy_examples.keep_32_problems` | K::test_tc_6855_a_33rd_stage_is_a_problem[32-kept] | full |
| LLR-5849.2/1 | `copy.keep_empty` | K::test_tc_6854_no_stage_refuses[empty] | full |
| LLR-5849.2/2 | `copy.keep_empty` | K::test_tc_6854_no_stage_refuses[by-only] | full |
| LLR-5849.4/1 | `copy_examples.save_failed` | K::test_tc_6856_a_failed_write_rolls_back | full |
| LLR-5849.5/1 | `copy_examples.keep_project_changed` | K::test_tc_6901_the_project_changed_behind_the_plan[deleted] | full |
| LLR-5849.5/2 | `copy_examples.keep_project_changed` | K::test_tc_6901_the_project_changed_behind_the_plan[archived] | full |
| LLR-5849.5/3 | `copy_examples.keep_project_changed` | K::test_tc_6901_the_project_changed_behind_the_plan[staged-by-team-sync] | full |
| LLR-5850.1/1 | `undo_entry` | K::test_tc_6857_one_entry_per_keep | full |
| LLR-5850.2/1 | the file bytes before the keep | K::test_tc_6858_undo_removes_exactly_what_keep_added[plain] | full |
| LLR-5850.2/2 | a form edit adding `Extra` | K::test_tc_6858_undo_removes_exactly_what_keep_added[form-edit] | full |
| LLR-5850.2/3 | `keep.due.form_changed_after_keep` | K::test_tc_6858_undo_removes_exactly_what_keep_added[form-due-survives] | full |
| LLR-5850.2/4 | the `#` lens | K::test_tc_6858_undo_removes_exactly_what_keep_added[in-a-lens] | full |
| LLR-5850.3/1 | a deleted project | K::test_tc_6859_a_missing_project_skips | full |
| LLR-5850.4/1 | `keep.deadline.undo` | K::test_tc_6866_the_undo_outcome[plain] | full |
| LLR-5850.4/2 | `keep.deadline.undo_after_form_delete` | K::test_tc_6866_the_undo_outcome[stage-deleted-by-form] | full |
| LLR-5850.5/1 | every kept id gone | K::test_tc_6902_a_stale_plan_entry_skips | full |
| LLR-5851.1/1 | the new-project form | K::test_tc_6860_q_opens_the_new_project_form[Q-opens] | full |
| LLR-5851.1/2 | the new-project form | K::test_tc_6860_q_opens_the_new_project_form[p-never] | full |
| LLR-5851.2/1 | `seat.Q`, `seat.Q_free_before` | L::test_tc_6861_the_seat_q_row_and_the_help[seat] | full |
| LLR-5851.2/2 | `help_global.after_p3_76` | L::test_tc_6861_the_seat_q_row_and_the_help[help-76] | full |
| LLR-5851.2/3 | `help_global.rows`, `grows` | K::test_tc_6861_the_help_pinned_line_is_visible[80x24-110x24-118x30] | full |
| LLR-5851.2/4 | `key_delivery.Q` | L::test_tc_6861_the_seat_q_row_and_the_help[q-delivery] | full |
| LLR-5851.3/1 | `readme.rows`, `row_replaced` | L::test_tc_6862_the_readme_rows[keys-table] | full |
| LLR-5851.3/2 | `readme.key_reference_cell`, `projects_prose` | L::test_tc_6862_the_readme_rows[no-p-for-new-project] | full |
| LLR-5851.3/3 | the shipped README guards | L::test_tc_6862_the_readme_rows[shipped-guards-unchanged] | full |
| LLR-5851.4/1 | `copy.refuse_lens_new` | K::test_tc_6863_q_in_a_lens_refuses | full |
| LLR-5851.5/1 | `law.pattern`, `law.hits_on_base` | L::test_tc_6903_no_product_string_names_p_for_a_new_project | full |
| LLR-5851.5/2 | `law.modals_string.after` | K::test_tc_6903_the_empty_project_list_names_q | full |
| LLR-5860.1/1 | `waiting` (8 cases) | L::test_tc_6904_which_drafts_wait[cases] | partial |
| LLR-5860.1/2 | `waiting` through the pilot | Q::test_tc_6904_which_drafts_wait[typed-kept-edited-undone-cleared] | full |
| LLR-5860.1/3 | one key and `ctrl+q` at once | Q::test_tc_6904_which_drafts_wait[the-open-plan-counts] | full |
| LLR-5860.2/1 | `quit.one` | Q::test_tc_6905_q_asks[q-from-the-kanban] | full |
| LLR-5860.2/2 | `quit.one` | Q::test_tc_6905_q_asks[ctrl-q-from-the-plan] | full |
| LLR-5860.3/1 | `quit.one`, `quit.two`, `quit.four` | L::test_tc_6906_the_question_names_the_drafts[text] | partial |
| LLR-5860.3/2 | `quit.hostile_name` | Q::test_tc_6906_the_question_names_the_drafts[hostile-name] | full |
| LLR-5860.3/3 | a draft on another board | Q::test_tc_6906_the_question_names_the_drafts[other-board] | full |
| LLR-5860.4/1 | `y` | Q::test_tc_6907_the_answer[y-quits] | full |
| LLR-5860.4/2 | `n` | Q::test_tc_6907_the_answer[n-back-to-the-plan] | full |
| LLR-5860.4/3 | `esc` | Q::test_tc_6907_the_answer[esc-back-to-the-plan] | full |
| LLR-5860.5/1 | `q`, `ctrl+q`, `Q` under the question | Q::test_tc_6908_no_second_question | full |
| LLR-5860.6/1 | no draft | Q::test_tc_6909_no_waiting_draft_quits_as_today[none] | full |
| LLR-5860.6/2 | `waiting.kept_unchanged` | Q::test_tc_6909_no_waiting_draft_quits_as_today[kept] | full |
| LLR-5860.6/3 | the capture view's unsaved pad, then the question (R-E4-B8-21) | Q::test_tc_6909_no_waiting_draft_quits_as_today[capture-guard-first] | full |
| LLR-5860.6/4 | the pad's write fails: warn and arm, then the question (R-E4-B8-21, E4) | Q::test_tc_6909_no_waiting_draft_quits_as_today[capture-armed] | full |
| LLR-5860.7/1 | `P2:scenarios.deadline.text` | K::test_tc_6910_the_kept_text_stays_the_draft[kept] | full |
| LLR-5860.7/2 | `u`, `4`, `p` | K::test_tc_6910_the_kept_text_stays_the_draft[after-undo-p-reopens] | full |
| LLR-5860.8/1 | `waiting.kept_then_undone` | Q::test_tc_6911_the_undo_makes_the_text_wait[entry] | full |
| LLR-5860.8/2 | `q` after `u` | Q::test_tc_6911_the_undo_makes_the_text_wait[q-asks] | full |

## Amended canon requirements (E4 edits the shipped tests: `p` → `Q`)

| case | example id | test | full / partial |
|---|---|---|---|
| LLR-5604.1/1 | the new form on `Q` | `tests/test_project_tags_app.py` (the `p` press at line 157 → `Q`) | full |
| LLR-5607.1/1 | the new form on `Q` | `tests/test_project_tags_app.py` + K::test_tc_6860_q_opens_the_new_project_form | full |
| LLR-5607.3/1 | `seat.Q`, `P2:seat.p` | `tests/test_project_tags.py` (lines 329-334: `Q` → `add_project`, `p` → `plan`) + L::test_tc_6861_the_seat_q_row_and_the_help[seat] | full |
| LLR-5624.5/2 | `copy.refuse_lens_new` | K::test_tc_6863_q_in_a_lens_refuses + `tests/test_lens_app.py` (the board-wide key list gains `Q`) | full |
| LLR-5704.1/1 | the stage editor on `Q` | `tests/test_stage_editor_app.py` via `tests/stages_fixture.py:232` (`p` → `Q`) | full |
| LLR-5704.8/1 | the stage editor on `Q` | `tests/test_stage_editor_app.py` | full |
| LLR-5708.2/1 | `Q` opens the new form | `tests/test_stage_editor_app.py` (AT-5708's key list) | full |

## Coverage

- 5 HLR rows (one AT each), 68 LLR alternative rows over 29 active LLR, 2 of them partial
  beside a full row (the waiting cases and the question's text at layer 0). Every active LLR
  has at least one full row; every TC id of the requirements (TC-6847..6863, TC-6866,
  TC-6900..6911) names one test. LLR-5849.3 is withdrawn and has no row; its TC-6855 is
  LLR-5849.1's arm.
- E3-P2-19.1: HLR-1603's visibility (LLR-5851.2/3) is a pilot on the painted modal, not layer
  0; E3-P2-19.2: the 118×30 arm is the one where the line grows (`help_global.grows`; 110×24 before P0's `y` row, R-E4-B8-23).
- Negative controls: the *NC* of each LLR in `01-requirements.md`, run by E4 as a mutant on the
  implementation (one per TC).
