# Test cases — incD2, send to an existing task (batch 2026-12-11-batch-02)

Requirements: `01-requirements.md` (US-5502 · HLR-5511..5515 · LLR-5511.1–5515.1 · AT-5511..5516).

Tests: `tests/test_capture_append.py` (every TC — layer 0 over `taskboard.suggest`'s
`corpus`/`suggest`, `taskboard.app`'s `hit_text`/`rail_rows`/`capture_head` and
`taskboard.inbox`'s `append_note`/`append_entry_for`/`undo_append`/`Inbox._entry`, plus the
key-driven TCs through Textual's pilot) and `tests/test_capture_append_app.py` (the six black-box
ATs, real keys on `TaskboardApp`).

Every score, row, notice, count, notes text, image name and date is read from
`incD2/examples/examples.json` (produced by `examples/compute_examples.py`); none is retyped and
none is counted by hand. TODAY is the requirements' fixed Friday 2026-12-11, a key of
`examples.json`, frozen through the `models.date` / `inbox.datetime` / `app.datetime` seams.

The fixtures the cases build are the two boards of `examples.json` `fixture` (`Trabajo`, `Casa`,
six projects, thirteen tasks) plus the one-board fixtures of `weights_case`, `tie_case`,
`open_only`, `task_tie_case`, `standalone_case`, `orphan_case` and `hostile_id`. Both files build
the two boards **from `examples.json`'s own `fixture` key** (projects, tasks, ids, phases, paths),
and the pilot writes them as the app's registry under `tmp_path` with `inbox.json`,
`inbox-images/`, `people.json`, `marks.json` and `boards.json`, so a score quoted here is the one
the same boards produce at layer 0. The self-check that each fixture reproduces the examples'
rows (through `compute_examples.py`'s own mirror over the same boards) was run before the
hand-back; it does.

Layer split: `suggest.corpus`/`suggest.suggest`, `app.hit_text`/`app.rail_rows`,
`inbox.append_note`/`append_entry_for`/`undo_append`, `Inbox._entry` and `Inbox.last_dump` are
tested at layer 0; the keys (`alt+o`, `alt+d`, `alt+u`, `esc`, `n`, `alt+a`, `space`, `d`), the
toasts and the board files are app behaviour driven through the pilot. Both layers of TCs live in
`tests/test_capture_append.py`; the six ATs live in `tests/test_capture_append_app.py`. The seams
are reached LAZILY inside each test body (`importlib.import_module` + `getattr`), so both files
collect on the base tree and each test fails RED on its own there — with a message naming the
missing name (`append_note`, `append_entry_for`, `undo_append`, `Doc.kind`, `Doc.task_title`) or
with an assertion where the base behaves differently.

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5511/1 | AT-5511 | test_AT_5511_the_task_destination_and_the_append | partial |
| HLR-5512/1 | AT-5512 | test_AT_5512_the_mixed_list_and_alt_o | partial |
| HLR-5513/1 | AT-5511 | test_AT_5511_the_task_destination_and_the_append | partial |
| HLR-5513/2 | AT-5516 | test_AT_5516_the_review_list_appends | partial |
| HLR-5514/1 | AT-5513 | test_AT_5513_the_undo | partial |
| HLR-5515/1 | AT-5514 | test_AT_5514_the_gone_target | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5511.1/1 | open_only.rows[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/2 | open_only.excluded[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/3 | open_only.excluded[1] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/4 | standalone_case.rows[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/5 | orphan_case.hits[0] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.1/6 | orphan_case.hits[1] | test_TC_5741_only_open_tasks_are_offered | full |
| LLR-5511.2/1 | weights_case.hits[0] | test_TC_5742_the_weights_title_notes_people | full |
| LLR-5511.2/2 | weights_case.hits[1] | test_TC_5742_the_weights_title_notes_people | full |
| LLR-5511.2/3 | weights_case.coche_tf | test_TC_5742_the_weights_title_notes_people | full |
| LLR-5511.3/1 | tie_case.rows[0] | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/2 | tie_case.rows[1] | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/3 | tie_case.all_scores[3] | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/4 | task_tie_case.title_tie.rows | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/5 | task_tie_case.id_tie.ids | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.3/6 | task_tie_case.id_tie.positions | test_TC_5743_one_list_ties_project_first | full |
| LLR-5511.4/1 | cap_case.at_or_above_low | test_TC_5744_at_most_three_hits | full |
| LLR-5511.4/2 | cap_case.kept | test_TC_5744_at_most_three_hits | full |
| LLR-5511.5/1 | — | test_TC_5745_an_unreadable_board_is_left_out | full |
| LLR-5511.5/2 | — | test_TC_5745_an_unreadable_board_is_left_out | full |
| LLR-5511.6/1 | hostile_id.task_titles | test_TC_5769_a_hostile_task_id_is_no_target | full |
| LLR-5511.6/2 | hostile_id.offered | test_TC_5769_a_hostile_task_id_is_no_target | full |
| LLR-5511.6/3 | hostile_id.id_ok_escaped | test_TC_5769_a_hostile_task_id_is_no_target | full |
| LLR-5511.7/1 | — | test_TC_5775_a_lone_surrogate_title_is_dropped | full |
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
| LLR-5513.1/2 | append_empty.block | test_TC_5749_the_separator_and_the_lines_are_appended | full |
| LLR-5513.1/3 | tail_case.notes_after | test_TC_5749_the_separator_and_the_lines_are_appended | full |
| LLR-5513.2/1 | — | test_TC_5750_the_note_leaves_the_pad | full |
| LLR-5513.2/2 | — | test_TC_5750_the_note_leaves_the_pad | full |
| LLR-5513.3/1 | append_images.image_after_suffix | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.3/2 | append_images.image_names | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.3/3 | append_images.file_exists | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.3/4 | existing_folder.second | test_TC_5751_images_go_to_the_task | full |
| LLR-5513.4/1 | append_urls.urls | test_TC_5752_urls_go_to_the_links | full |
| LLR-5513.4/2 | append_urls.lines_kept | test_TC_5752_urls_go_to_the_links | full |
| LLR-5513.4/3 | skip_existing.urls_appended | test_TC_5752_urls_go_to_the_links | full |
| LLR-5513.5/1 | url_cap.added | test_TC_5753_at_most_fifty_urls | full |
| LLR-5513.5/2 | url_cap.fifty_first_added | test_TC_5753_at_most_fifty_urls | full |
| LLR-5513.5/3 | url_cap.block_keeps_fifty_first_line | test_TC_5753_at_most_fifty_urls | full |
| LLR-5513.6/1 | append.phase | test_TC_5754_the_task_keeps_its_own_fields | full |
| LLR-5513.6/2 | append.tasks_in_board | test_TC_5754_the_task_keeps_its_own_fields | full |
| LLR-5513.7/1 | append.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/2 | append_urls.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/3 | portal_append.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/4 | single_counts.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.7/5 | standalone_append.toast | test_TC_5755_the_toast_text | full |
| LLR-5513.8/1 | append_controls.block | test_TC_5756_control_characters_leave_the_lines | full |
| LLR-5513.8/2 | append_controls.has_control | test_TC_5756_control_characters_leave_the_lines | full |
| LLR-5513.9/1 | huerta.rows[0] | test_TC_5757_a_project_option_still_dumps | full |
| LLR-5513.9/2 | huerta.dump_toast | test_TC_5757_a_project_option_still_dumps | full |
| LLR-5513.9/3 | huerta.tasks_in_board | test_TC_5757_a_project_option_still_dumps | full |
| LLR-5513.10/1 | notices.save_failed | test_TC_5765_the_failure_notices | full |
| LLR-5513.10/2 | notices.image_failed | test_TC_5765_the_failure_notices | full |
| LLR-5513.10/3 | notices.unreadable | test_TC_5765_the_failure_notices | full |
| LLR-5513.10/4 | notices.changed_while_filing | test_TC_5765_the_failure_notices | full |
| LLR-5513.10/5 | notices.outer_os_error | test_TC_5765_the_failure_notices | full |
| LLR-5513.11/1 | append.notes_after | test_TC_5766_the_review_list_appends | full |
| LLR-5513.11/2 | append.tasks_in_board | test_TC_5766_the_review_list_appends | full |
| LLR-5513.12/1 | missing_image.block | test_TC_5770_a_missing_image_is_reported | full |
| LLR-5513.12/2 | missing_image.images_after | test_TC_5770_a_missing_image_is_reported | full |
| LLR-5513.12/3 | missing_image.notice | test_TC_5770_a_missing_image_is_reported | full |
| LLR-5513.13/1 | existing_folder.second | test_TC_5771_a_colliding_image_is_filed_under_its_new_name | full |
| LLR-5513.13/2 | — (the block) | test_TC_5771_a_colliding_image_is_filed_under_its_new_name | full |
| LLR-5513.13/3 | — (the pad copy) | test_TC_5771_a_colliding_image_is_filed_under_its_new_name | full |
| LLR-5513.13/4 | — (appended.sources) | test_TC_5771_a_colliding_image_is_filed_under_its_new_name | full |
| LLR-5513.14/1 | notices.link_refused | test_TC_5772_a_linked_images_folder_refuses | full |
| LLR-5513.14/2 | notices.link_refused | test_TC_5772_a_linked_images_folder_refuses | full |
| LLR-5513.15/1 | notices.save_failed | test_TC_5773_the_open_board_saves_atomically | full |
| LLR-5513.15/2 | — (the in-memory task) | test_TC_5773_the_open_board_saves_atomically | full |
| LLR-5513.15/3 | — (the board file) | test_TC_5773_the_open_board_saves_atomically | full |
| LLR-5513.15/4 | — (the copied image) | test_TC_5773_the_open_board_saves_atomically | full |
| LLR-5513.15/5 | — (the record) | test_TC_5773_the_open_board_saves_atomically | full |
| LLR-5514.1/1 | undo.notes_after_undo | test_TC_5758_undo_removes_the_block | full |
| LLR-5514.1/2 | undo.intact_ends_with_block | test_TC_5758_undo_removes_the_block | full |
| LLR-5514.1/3 | tail_case.notes_after_undo | test_TC_5758_undo_removes_the_block | full |
| LLR-5514.2/1 | undo.urls_undo_of_append_urls | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.2/2 | undo.images_undo_of_append_images | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.2/3 | undo.blocked_before | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.2/4 | undo.blocked_restored | test_TC_5759_undo_removes_images_and_urls | full |
| LLR-5514.3/1 | undo.restored_note | test_TC_5760_undo_returns_the_note | full |
| LLR-5514.3/2 | append.note | test_TC_5760_undo_returns_the_note | full |
| LLR-5514.4/1 | undo.notes_after_undo | test_TC_5761_undo_survives_a_reopen | full |
| LLR-5514.5/1 | undo.edited_notes | test_TC_5762_an_edited_task_refuses | full |
| LLR-5514.5/2 | undo.edited_ends_with_block | test_TC_5762_an_edited_task_refuses | full |
| LLR-5514.5/3 | notices.changed | test_TC_5762_an_edited_task_refuses | full |
| LLR-5514.6/1 | notices.nothing_to_undo | test_TC_5763_a_malformed_record_undoes_nothing | full |
| LLR-5514.6/2 | notices.nothing_to_undo | test_TC_5763_a_malformed_record_undoes_nothing | partial |
| LLR-5514.6/3 | record.empty_block_rejected | test_TC_5763_a_malformed_record_undoes_nothing | full |
| LLR-5514.6/4 | record.old_eight_key_accepted_by_lenient | test_TC_5763_a_malformed_record_undoes_nothing | full |
| LLR-5514.7/1 | undo_images.renames | test_TC_5767_undo_moves_the_images_back | partial |
| LLR-5514.7/2 | undo_images.pad_copy_present | test_TC_5767_undo_moves_the_images_back | full |
| LLR-5514.7/3 | undo_images.board_copy_present | test_TC_5767_undo_moves_the_images_back | full |
| LLR-5514.8/1 | notices.undo_gone | test_TC_5768_undo_when_the_task_is_gone | full |
| LLR-5514.8/2 | append.note | test_TC_5768_undo_when_the_task_is_gone | full |
| LLR-5514.8/3 | — | test_TC_5768_undo_when_the_task_is_gone | full |
| LLR-5514.9/1 | — (the exact path) | test_TC_5774_undo_removes_the_exact_image_path | full |
| LLR-5514.9/2 | existing_folder.second | test_TC_5771_a_colliding_image_is_filed_under_its_new_name | full |
| LLR-5515.1/1 | notices.gone | test_TC_5764_a_gone_target_refuses | partial |
| LLR-5515.1/2 | notices.gone | test_TC_5764_a_gone_target_refuses | partial |
| LLR-5515.1/3 | — | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/4 | — | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/5 | other_board.done_notice | test_TC_5764_a_gone_target_refuses | partial |
| LLR-5515.1/6 | — | test_TC_5764_a_gone_target_refuses | full |
| LLR-5515.1/7 | hostile_id.refused_notice | test_TC_5764_a_gone_target_refuses | partial |
| LLR-5515.1/8 | hostile_id.would_escape_images | test_TC_5764_a_gone_target_refuses | full |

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

- **The hits (TC-5741 … TC-5747, TC-5769)** are layer 0. Each builds the fixture's board from
  `examples.json` `fixture` (or, for the small cases, from the same plain records the example
  script built), calls `suggest.corpus(lanes, {})` and `suggest(note, corpus)`, and asserts the
  hits' `kind`/`task_title`/`project_name`/`score` against `examples.json`. A task's row is
  asserted through `app.hit_text(hit).plain` — the whole row, cue included (R-E1-26).
- **Two corpora (R-E3-8).** The project half keeps the shipped rules and its own idf; the task
  half is scored against the task corpus alone. Every row asserted here comes from the one merged
  list, and the project rows the cases assert (`task_beats_project.hits[1].row`,
  `tie_case.rows[0]`, the `or` row) are the shipped project rows, unmoved.
- **The uncut list (`tie_case.all_scores`, `cap_case.at_or_above_low`).** `suggest` keeps
  `MAX_HITS` hits; the cases that need the list *before* the cut set the module's `MAX_HITS` to
  the example's own row count for that call (a test seam, not a product edit) and compare the
  full list, then restore it and compare the capped list. That is how the examples' `all_scores`
  was computed by the script too.
- **The rail rows.** The rail paints a row inside its 48 cells and cuts what does not fit with the
  shipped truncation; `painted()` applies the shipped cursor mark (`▌`) and that truncation to the
  example's row with Rich itself — never by counting cells here. So
  `  → add to: Pipeline nocturno · Ingest de datos ▰▰▰`, longer than the rail, is asserted as the
  rail actually paints it, while `hit_text` asserts the whole row with no truncation.
- **The appended text (TC-5749, TC-5756, AT-5511)** is asserted as the task's `notes` read back
  from the board file after the call. `append_empty` is the empty-notes case (the block alone) and
  `tail_case` the notes' tail, which the append never strips and the undo puts back.
- **The images (TC-5751, TC-5759, TC-5767, TC-5771, TC-5772)** are asserted by name and by parent
  folder relative to the board's own folder, never by an absolute path: the entry's path relative
  to the board's parent is `append_images.image_after_suffix` (`images/t-pipeline-nocturne/api.png`),
  the file holds the pad copy's bytes, and a folder already holding `api.png` gives `api (2).png`
  then `api (3).png` with the old file's bytes untouched (R-E3-7). The pad's file is written by the
  test into the pad's images folder before the append. R-E5-2 removes the pad copy once the filing
  succeeds, so TC-5751 writes the second filing's copy again; TC-5771 asserts the collision's block
  (no `img:` line), the pad copy's removal, the record's `images`/`sources` pairing and the undo's
  `api.png` restore; TC-5772 asserts both link arms refuse before any write.
- **The URL cap (TC-5753)** builds the 51-line note from the example's own block lines and its
  `fifty_first` URL (the other 50 are the same URL with the number substituted), then asserts
  `note_urls`' 51, the task's 50, the 51st absent and its line still in the block.
- **The undo (TC-5758 … TC-5763)** is driven at layer 0 over `inbox.undo_append` for the removal
  itself (the notes, the urls, the images, `blocked_before`), and through the pilot for the
  notice's text and the note's return to the pad. TC-5762 edits the task's notes out of band
  (`undo.edited_notes`) before `alt+u`; TC-5763 reads a malformed store (`"kind": 7`, an image
  name that fails the rule, an empty `appended.block`) and asserts `Inbox.last_dump` returns
  nothing, `alt+u` reads `Nothing to undo.` and the boards are byte-identical, while a shipped
  eight-key record and a real append record are accepted.
- **The gone target (TC-5764)** builds the three variants on the `Casa` board's file (deleted,
  archived, moved to `Done`), after the rail was built, and asserts the refusal, the note still in
  the pad and the file's bytes unchanged; its last arm is the id outside the rule, refused before
  any `images/<task id>/` use. A task on the OPEN board cannot be deleted out of band — the app
  holds that board in memory — so the file variants are built on the other board.
- **The failure notices (TC-5765)** are layer 0 with the shipped seams: the other board's
  `Board.save_atomic` raising `OSError("disk full")`, `shutil.copy2`/`copyfile` raising, an
  unreadable file, a racing `peek_board` that changes the file right after the fresh read, and a
  `file_lock` that raises (the escaped `OSError`). Each asserts the example's text, the target's
  notes/urls/images and the file's bytes unchanged, no copied image left behind; the open-board
  arm fails `Board.save` and asserts the in-memory task is rolled back too.
- **The review list's `d` (TC-5766, AT-5516)** is the pilot: `alt+a`, both rows checked (`space`
  only where a row opened unchecked), `d`; the notes and the `urls` are asserted against
  `append.notes_after` and `append_urls.urls`, the board still holds seven tasks, and the notice
  is the shipped `Dumped <k> of <n> checked`.
- **The singular counters (TC-5755)** are app-side (the toast is `_append`'s): the append (3
  lines, 0 links), the URL note (2, 2), the URL-only third line (2, 1), a 1/1 block and a
  standalone target (`no project`). The 1/1 block is `single_counts.note` (`Reindexado` plus one
  URL-only line), which hits `Reindexado` (E5-D2-4); the example is no longer substituted.
- **The E5 rows (TC-5771 … TC-5775)** were added test-first: TC-5771 (the collision's block,
  pad copy, record pairing and undo), TC-5772 (both link arms), TC-5773 (the open board's atomic
  save), TC-5774 (the undo's full-path removal) and TC-5775 (the lone surrogate). Each was RED at
  `f993f0f` and GREEN after the fix; TC-5751's second filing re-writes its pad copy because
  R-E5-2 removes it after a success. E5-D2-5 re-marks `LLR-5514.6/2`, `LLR-5514.7/1` and
  `LLR-5515.1/1,/2,/5,/7` `partial`: their tests do not assert every example the row names.
- **The ATs' clock** is frozen at both modules an append reads — `inbox.datetime` (the
  separator's `<Mon D>`) and `app.datetime` (the record's `at`) — so the separator is `Dec 11`
  (`examples.json` `separator`).
- **The app-side "edited since" arm (AT-5513/1, third arm)** edits the OPEN board's in-memory
  task: the app holds that board as its own object, so the file is not what an undo sees. The
  deleted-task arm edits both the file and the app's copy, then asserts the file's bytes are
  unchanged by the undo.

## Open gaps

- **RED on the base tree, and why.** Every TC in `tests/test_capture_append.py` is RED on the base
  tree: the base builds no task document (`Doc` has no `kind`/`task_id`/`task_title`, so no `→`
  row names a task) and `inbox.append_note`, `inbox.append_entry_for` and `inbox.undo_append` do
  not exist. The RED of `test_TC_5745_an_unreadable_board_is_left_out` is the task half (the base
  skips the missing board, but offers no task); its unreadable-board rule itself is the shipped
  one. In `tests/test_capture_append_app.py`, AT-5511, AT-5512, AT-5513 and AT-5514 are RED for
  the same reason (the base dumps a new task where this increment appends) and so is AT-5516;
  **AT-5515 passes on the base tree by design** — its project arm is the shipped dump path
  (`Dumped → Huerta · Casa`, six tasks to seven) and its loose arm the shipped `+ new project`
  name field, which this increment must leave byte for byte; its RED is the *NC*, not the base.
- **A pin inside TC-5763.** The `images: ["../x.png"]` arm is the shipped image-name rule and
  passes on the base; it is kept because LLR-5514.6's threshold names it beside the arms the base
  fails (`"kind": 7`, an empty `appended.block`).
- **TC-5757 passes on the base tree by design**: a project option keeps the shipped dump path
  (`Dumped → Huerta · Casa`, six tasks to seven), which this increment must leave alone; its RED is
  the *NC* (branching a project hit into the append). AT-5515's first arm is the same pin.
- **GREEN was not run here**: this tree is the batch's base and the slice lands in other
  worktrees (G1 `suggest.py`, G2 `inbox.py`, G3 `app.py`). No expected value was taken from an
  implementation; each is from `examples.json`, whose fixtures these tests rebuild and whose rows
  the example script's own mirror reproduces on them.
- **Seams an implementation must keep for TC-5765.** The failure arms drive the shipped seams
  (`Board.save_atomic`/`Board.save`, `shutil.copy2`/`copyfile`, `boards.peek_board` /
  `inbox.peek_board`, `inbox.file_lock`). If the append closes its read through a different name,
  the "changed while filing" arm fails with `state["done"]` false — a seam gap for the
  implementer, not a wrong expected value.
- **Re-baselined shipped tests** (implementers', not amended requirements): `tests/test_suggest.py`
  `corpus.docs` counts and the documents' project names, `tests/test_capture_view.py`'s `hit_text`
  paint and the gone-task undo wording (TC-4549 → `<title> is gone — the note is back in the
  pad.`), `tests/test_inbox_store.py`'s eight-key record shape (TC-4583, TC-4590) and
  `tests/capture_fixture.py`'s `fx.entry`. R-E3-8 keeps every shipped project SCORE where it was,
  but each test that counts documents must be re-read against the merged list.
