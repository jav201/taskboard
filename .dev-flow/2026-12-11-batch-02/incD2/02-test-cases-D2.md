# Test cases — incD2, send to an existing task (batch 2026-12-11-batch-02)

Requirements: `01-requirements.md` (US-5502 · HLR-5511..5515 · LLR-5511.1–5515.1 · AT-5511..5516).

Tests: `tests/test_capture_send.py` (every TC — layer 0 over `taskboard.suggest`, `taskboard.app`'s
`rail_rows`/`hit_text` and `taskboard.inbox`'s `append_note`/`undo_append`/`Inbox._entry`, plus the
key-driven TCs through Textual's pilot) and `tests/test_capture_send_app.py` (the six black-box
ATs, real keys on `TaskboardApp`).

Every score, row, notice, count and date is read from `incD2/examples/examples.json` (produced by
`examples/compute_examples.py`); none is retyped and none is counted by hand. TODAY is the
requirements' fixed Friday 2026-12-11, a key of `examples.json`.

The fixtures the cases build are the two boards of `examples.json` `fixture` (`Trabajo`, `Casa`,
six projects, thirteen tasks) plus the three small one-board fixtures of `weights_case`,
`tie_case` and `open_only`. The pilot cases write the two-board fixture under `tmp_path` through a
`build_d2(home)` helper modelled on `tests/capture_fixture.build_f` (registry, `inbox.json`,
`inbox-images/`, `people.json`, `marks.json`), so a score quoted here is the one the same boards
produce at layer 0.

Layer split: `suggest.corpus`/`suggest.suggest`/`options`, `app.rail_rows`/`app.hit_text`,
`inbox.append_note`/`undo_append`, `Inbox._entry` and `Inbox.last_dump` are tested at layer 0; the
keys (`alt+o`, `alt+d`, `alt+u`, `esc`, `n`), the toasts and the board files are app behaviour
driven through the pilot. Both layers of TCs live in `tests/test_capture_send.py`; the six ATs
live in `tests/test_capture_send_app.py`. The seams are reached LAZILY inside each test body
(`importlib.import_module` + `getattr`), so both files collect on the base tree: a test of a name
the base does not have (`append_note`, `undo_append`, `Doc.task_id`) SKIPs with a message there,
and every test whose behaviour exists on base fails RED (base builds no task document, so the task
rows are absent and no `alt+d` appends).

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5511/1 | AT-5511 | test_AT_5511_the_task_destination_and_the_append | partial |
| HLR-5512/1 | AT-5512 | test_AT_5512_the_mixed_list_and_alt_o | partial |
| HLR-5513/1 | AT-5511 | test_AT_5511_the_task_destination_and_the_append | full |
| HLR-5513/2 | AT-5516 | test_AT_5516_the_review_list_appends | partial |
| HLR-5514/1 | AT-5513 | test_AT_5513_the_undo | full |
| HLR-5515/1 | AT-5514 | test_AT_5514_the_gone_target | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5511.1/1 | open_only.rows[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/2 | open_only.excluded[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/3 | open_only.excluded[1] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/4 | standalone_case.rows[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.2/1 | weights_case.hits[0] | test_TC_5742_the_weights_title_notes_people | full |
| LLR-5511.2/2 | weights_case.hits[1] | test_TC_5742_the_weights_title_notes_people | full |
| LLR-5511.2/3 | weights_case.coche_tf | test_TC_5742_the_weights_title_notes_people | full |
| LLR-5511.3/1 | tie_case.rows[0] | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/2 | tie_case.rows[1] | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/3 | tie_case.all_scores[3] | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/4 | task_tie_case.title_tie.rows | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/5 | task_tie_case.id_tie.ids | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.4/1 | cap_case.at_or_above_low | test_TC_5744_at_most_three_hits | full |
| LLR-5511.4/2 | cap_case.kept | test_TC_5744_at_most_three_hits | full |
| LLR-5511.5/1 | — | test_TC_5745_an_unreadable_board_is_left_out | full |
| LLR-5511.5/2 | — | test_TC_5745_an_unreadable_board_is_left_out | full |
| LLR-5512.1/1 | task_beats_project.destination_row | test_TC_5746_a_task_hit_reads_add_to | full |
| LLR-5512.1/2 | task_beats_project.or_row | test_TC_5746_a_task_hit_reads_add_to | full |
| LLR-5512.1/3 | standalone_case.rows[0] | test_TC_5746_a_task_hit_reads_add_to | full |
| LLR-5512.2/1 | task_beats_project.hits[1].row | test_TC_5747_a_project_hit_reads_as_today | full |
| LLR-5512.2/2 | tie_case.rows[0] | test_TC_5747_a_project_hit_reads_as_today | full |
| LLR-5512.3/1 | two_tasks_same_project.destination_rows[0] | test_TC_5748_alt_o_walks_every_hit | full |
| LLR-5512.3/2 | two_tasks_same_project.destination_rows[1] | test_TC_5748_alt_o_walks_every_hit | full |
| LLR-5512.3/3 | two_tasks_same_project.destination_rows[2] | test_TC_5748_alt_o_walks_every_hit | full |
| LLR-5512.3/4 | two_tasks_same_project.destination_rows[0] | test_TC_5748_alt_o_walks_every_hit | full |
| LLR-5513.1/1 | append.notes_after | test_TC_5749_the_separator_and_the_lines_are_appended | full |
| LLR-5513.1/2 | append.block | test_TC_5749_the_separator_and_the_lines_are_appended | full |
| LLR-5513.2/1 | — | test_TC_5750_the_note_leaves_the_pad | full |
| LLR-5513.2/2 | — | test_TC_5750_the_note_leaves_the_pad | full |
| LLR-5513.3/1 | append_images.image_after_suffix | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.3/2 | append_images.image_names | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.3/3 | append_images.lines | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.4/1 | append_urls.urls | test_TC_5752_urls_go_to_the_links | full |
| LLR-5513.4/2 | append_urls.lines_kept | test_TC_5752_urls_go_to_the_links | full |
| LLR-5513.4/3 | skip_existing.urls_appended | test_TC_5752_urls_go_to_the_links | full |
| LLR-5513.5/1 | url_cap.added | test_TC_5753_at_most_fifty_urls | full |
| LLR-5513.5/2 | url_cap.fifty_first_added | test_TC_5753_at_most_fifty_urls | full |
| LLR-5513.6/1 | append.phase | test_TC_5754_the_task_keeps_its_own_fields | full |
| LLR-5513.6/2 | append.tasks_in_board | test_TC_5754_the_task_keeps_its_own_fields | full |
| LLR-5513.7/1 | append.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/2 | append_urls.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/3 | portal_append.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/4 | single_counts.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.8/1 | append_controls.block | test_TC_5756_control_characters_leave_the_lines | full |
| LLR-5513.8/2 | append_controls.has_control | test_TC_5756_control_characters_leave_the_lines | full |
| LLR-5513.9/1 | huerta.rows[0] | test_TC_5757_a_project_option_still_dumps | full |
| LLR-5513.9/2 | — | test_TC_5757_a_project_option_still_dumps | full |
| LLR-5513.9/3 | — | test_TC_5757_a_project_option_still_dumps | full |
| LLR-5513.10/1 | notices.save_failed | test_TC_5765_the_failure_notices | full |
| LLR-5513.10/2 | notices.image_failed | test_TC_5765_the_failure_notices | full |
| LLR-5513.10/3 | notices.unreadable | test_TC_5765_the_failure_notices | full |
| LLR-5513.11/1 | append.notes_after | test_TC_5766_the_review_list_appends | full |
| LLR-5513.11/2 | append.tasks_in_board | test_TC_5766_the_review_list_appends | full |
| LLR-5514.1/1 | undo.notes_after_undo | test_TC_5758_undo_removes_the_block | full |
| LLR-5514.1/2 | undo.intact_ends_with_block | test_TC_5758_undo_removes_the_block | full |
| LLR-5514.2/1 | skip_existing.task_urls_before | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.2/2 | append_images.images_before | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.2/3 | append_images.images_before | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.3/1 | append.note | test_TC_5760_undo_returns_the_note | full |
| LLR-5514.3/2 | append.block | test_TC_5760_undo_returns_the_note | full |
| LLR-5514.4/1 | undo.notes_after_undo | test_TC_5761_undo_survives_a_reopen | full |
| LLR-5514.5/1 | undo.edited_notes | test_TC_5762_an_edited_task_refuses | full |
| LLR-5514.5/2 | undo.edited_ends_with_block | test_TC_5762_an_edited_task_refuses | full |
| LLR-5514.5/3 | notices.changed | test_TC_5762_an_edited_task_refuses | full |
| LLR-5514.6/1 | notices.nothing_to_undo | test_TC_5763_a_malformed_record_undoes_nothing | full |
| LLR-5514.6/2 | notices.nothing_to_undo | test_TC_5763_a_malformed_record_undoes_nothing | full |
| LLR-5514.7/1 | undo_images.renames | test_TC_5767_undo_moves_the_images_back | full |
| LLR-5514.7/2 | undo_images.pad_copy_present | test_TC_5767_undo_moves_the_images_back | full |
| LLR-5514.7/3 | undo_images.board_copy_present | test_TC_5767_undo_moves_the_images_back | full |
| LLR-5514.8/1 | notices.undo_gone | test_TC_5768_undo_when_the_task_is_gone | full |
| LLR-5514.8/2 | append.note | test_TC_5768_undo_when_the_task_is_gone | full |
| LLR-5514.8/3 | — | test_TC_5768_undo_when_the_task_is_gone | full |
| LLR-5515.1/1 | notices.gone | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/2 | notices.gone | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/3 | — | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/4 | — | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/5 | other_board.done_notice | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/6 | — | test_TC_5764_a_gone_target_refuses | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5511/1 | append.notes_after, append.toast | test_AT_5511_the_task_destination_and_the_append | full |
| AT-5512/1 | two_tasks_same_project.destination_rows | test_AT_5512_the_mixed_list_and_alt_o | full |
| AT-5513/1 | undo.notes_after_undo, notices.changed, undo_images, notices.undo_gone | test_AT_5513_the_undo | full |
| AT-5514/1 | notices.gone, other_board.done_notice | test_AT_5514_the_gone_target | full |
| AT-5515/1 | huerta.rows, loose.loose_rail | test_AT_5515_the_project_destination_and_the_loose_note | full |
| AT-5516/1 | append.notes_after, append_urls.urls | test_AT_5516_the_review_list_appends | full |

## Notes on how the tests reach the behaviour

- **The hits (TC-5741 … TC-5747) are layer 0.** Each builds the fixture's boards as stand-ins that
  carry only the attributes `suggest.corpus` reads (`board.projects`, `board.tasks`,
  `board.phases`, `board.path`; `project.archived/id/name/color`; `task.project_id/archived/phase/
  title/notes/milestone/mark`), calls `corpus(lanes, {})` and `suggest(note, corpus)`, and asserts
  the hits' `kind`/`title`/`project`/`score`/`why` against `examples.json`. The rows are asserted
  by passing those hits to `taskboard.app.rail_rows` as `RailNote`s, at the rail's width (48,
  `app.py:1779`) — the plain text a reader sees.
- **The task row is asserted whole.** R-E1-26 rules the confidence cue after `<project>`, so
  `"  → add to: Arreglar el login · Portal cliente ▰▰▰"` is the expected row, not a prefix; a
  project row (`Portal cliente · Trabajo ▰▰▰`) is unchanged. The cue comes from `bars` of the
  hit's rounded score, read from `examples.json`.
- **The standalone task (TC-5741, TC-5746)** is the one-board fixture of `standalone_case`: a
  project `Taller` and one task whose `project_id` is None. Its document carries an empty project
  name, so the row's `<project>` is the text `no project`. The board's project scores 0 and the
  task 0.9428.
- **The transport of a task hit (TC-5748, TC-5750, TC-5757, TC-5760, TC-5761, TC-5764) is the
  pilot**: the app is started on the fixture's registry (`build_d2`), `n` opens the capture view,
  the pad text is set as a paste would (`tests/capture_fixture.set_pad`), the cursor moved into the
  note, then the real keys are pressed. `alt+o` is posted with its character (`post_key(pilot,
  "alt+o", "o")`, `tests/capture_fixture.py:331-341`) because a priority binding of a printable
  key cannot be shown by the pilot's `press` alone.
- **The appended text (TC-5749, TC-5756) is asserted as the task's `notes` after the call**, read
  from the open in-memory board and from the board file (`examples.json` `append.notes_after`,
  `append_controls.block`). The block leaves a URL-only line out and keeps a URL that sits inside
  a sentence (R-E1-6, which R-E1-8 imports); `append_urls.lines_kept` is the same fact.
- **The images (TC-5751, TC-5759) are asserted by name and by parent folder**, never by an
  absolute path: the entry's `Path(...).name` is `api.png` and its parent is the board's
  `images/<task id>/` (`append_images.image_after_suffix`). The pad's file is written by the test
  into `inbox-images/` before the append.
- **The URL cap (TC-5753)** builds a 51-line note in the test (not by 51 keypresses) and asserts
  the task's `urls` length (`url_cap.added` = 50) and that the 51st is absent.
- **The undo (TC-5758 … TC-5763)** is driven at layer 0 over `inbox.undo_append` for the removal
  itself (the notes, the urls, the images), and through the pilot for the notice's text and the
  note's return to the pad. TC-5762 edits the task's notes out of band (`undo.edited_notes`)
  before `alt+u`; TC-5763 writes a store whose newest entry is malformed and asserts
  `Inbox.last_dump` skips it and `alt+u` reads `Nothing to undo.`.
- **The gone target (TC-5764)** is a task on the other board (`Casa`): the test rewrites Casa's
  board file without `Ruedas de invierno` (then with it archived, then in `Done`) and asserts the
  toast (`notices.gone`, `other_board.done_notice`), the note still in the pad, and the file's
  bytes unchanged. A task on the OPEN board cannot be deleted out of band — the app holds that
  board in memory (`app.board`) — so the case is built on the other board, where the append reads
  the file (`_dump_other`'s shape, `inbox.py:915-978`).
- **The task tie (TC-5743)** builds two one-board fixtures in `task_tie_case`, each with one
  filler task whose 400 distinct words swell the project's document so the task documents are the
  hits: in the first the titles `Widget Zulu` and `widget Alfa` tie at 0.3146 and the case-folded
  title puts `widget Alfa` first (the raw titles sort the other way); in the second the two
  `Widget gamma` tasks tie at 0.3536 and the ids decide, `t-g1` before `t-g2`, while their board
  positions are 1 and 0.
- **The singular counters (TC-5755)** are layer 0 over the toast text only: `single_counts` is the
  note `Revisar el DNS` with a URL-only second line (one line, one link), `portal_append` the
  three-line note whose third line is URL-only (two lines, one link).
- **The undo's images (TC-5767)** are checked twice: at layer 0 the case calls
  `inbox._images_back` over a `tmp_path` tree with a real `api.png` and asserts the pad copy and
  the board copy's absence (`undo_images`), and the pilot case (AT-5513) asserts the same through
  `alt+u`.
- **The undo of a gone task (TC-5768)** deletes the task from the other board's file after the
  append and presses `alt+u`: the toast is `notices.undo_gone`, the note is back in the pad and
  the file's bytes are unchanged.
- **The append's failure notices (TC-5765)** are layer 0: the test patches the board's
  `save_atomic` (the image copy, the file read) to raise `OSError("disk full")` and asserts the
  three texts of `notices.save_failed`/`image_failed`/`unreadable`, the note still in the pad and
  no board write.
- **The review list's `d` (TC-5766)** is the pilot: `alt+a`, `space` on both rows, `d`; the
  notes and the `urls` are asserted against `append.notes_after` and `append_urls.urls`, and the
  board still holds seven tasks.
- **The clock** is frozen to 2026-12-11 at the modules the append reads (`app_module.datetime`), so
  the separator's `<Mon D>` is `Dec 11` (`examples.json` `separator`); `suggest` reads no clock.
- **The example ids with `—`** are facts the script does not compute because they involve a board
  write the case makes itself (the task count 7 → 8, the new task's title, the shipped dump's
  toast, the head's `1 board not read`, the note count 11 → 10, the note back in the pad); each is
  asserted from the file the case writes, not typed as an expectation table.

## Open gaps

- GREEN was not run here: this tree is the batch's base and the slice lands in other worktrees
  (G1 `suggest.py`, G2 `inbox.py`, G3 `app.py`). The layer-0 expectations were checked against the
  shipped scorer through `compute_examples.py`'s self-check (its project half equals
  `taskboard.suggest` row for row), never against the real append.
- The existing tests that pin a project-only document set are re-baselined by the implementers, not
  amended requirements: `tests/test_suggest.py:193` (`len(corpus.docs) == 3`) and `:478`
  (`== 4`), `:439-449` (the documents' project names), `tests/test_capture_view.py:731-743`
  (`hit_text`'s paint of a project hit). `tests/capture_fixture.py`'s fixture F holds six open
  tasks that belong to a project (a1–a6; a7 is standalone, a8 archived) and three on `Course`, so
  every `corpus.docs` count taken over F changes.
- `tests/test_suggest.py`'s tokeniser tests (`fold`, `stem`, `words`) are untouched by this
  increment and stay GREEN.
