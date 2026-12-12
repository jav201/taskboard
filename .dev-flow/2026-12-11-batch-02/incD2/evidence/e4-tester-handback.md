Hand-back — E4 tester, incD2 (send a note to an existing task).

What I wrote

    tests/test_capture_append.py       30 TCs (5741..5770), layer 0 + pilot where the case needs keys
    tests/test_capture_append_app.py   6 black-box ATs (5511..5516), real keys on TaskboardApp
    .dev-flow/2026-12-11-batch-02/incD2/02-test-cases-D2.md   refined, ids kept, file names and findings updated

Every expected score, row, notice, count, notes text, image name and date comes from
incD2/examples/examples.json; the two-board fixture is built from that file's own `fixture` key, and
each small fixture was verified to reproduce the examples' rows through compute_examples.py's own
mirror before the hand-back. Nothing under taskboard/ was touched, no git state changed, no
clipboard read or written, no app run outside pytest.

RED transcript (base tree)

    $ /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
    /home/javierg/github/taskboard-wt/d2-test/taskboard/__init__.py

    $ PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q \
        -p no:cacheprovider tests/test_capture_append.py tests/test_capture_append_app.py
    FFFFFFFFFFFFFFFF.FFFFFFFFFFFFFFFFFFF.F                                   [100%]
    ...
    FAILED tests/test_capture_append.py::test_TC_5741_only_open_tasks_are_offered
    FAILED tests/test_capture_append.py::test_TC_5742_the_weights_title_notes_people
    FAILED tests/test_capture_append.py::test_TC_5743_one_list_ties_project_first
    FAILED tests/test_capture_append.py::test_TC_5744_at_most_three_hits
    FAILED tests/test_capture_append.py::test_TC_5745_an_unreadable_board_is_left_out
    FAILED tests/test_capture_append.py::test_TC_5746_a_task_hit_reads_add_to
    FAILED tests/test_capture_append.py::test_TC_5747_a_project_hit_reads_as_today
    FAILED tests/test_capture_append.py::test_TC_5748_alt_o_walks_every_hit
    FAILED tests/test_capture_append.py::test_TC_5749_the_separator_and_the_lines_are_appended
    FAILED tests/test_capture_append.py::test_TC_5750_the_note_leaves_the_pad
    FAILED tests/test_capture_append.py::test_TC_5751_images_go_to_the_task
    FAILED tests/test_capture_append.py::test_TC_5752_urls_go_to_the_links
    FAILED tests/test_capture_append.py::test_TC_5753_at_most_fifty_urls
    FAILED tests/test_capture_append.py::test_TC_5754_the_task_keeps_its_own_fields
    FAILED tests/test_capture_append.py::test_TC_5755_the_toast_text
    FAILED tests/test_capture_append.py::test_TC_5756_control_characters_leave_the_lines
    FAILED tests/test_capture_append.py::test_TC_5765_the_failure_notices
    FAILED tests/test_capture_append.py::test_TC_5766_the_review_list_appends
    FAILED tests/test_capture_append.py::test_TC_5770_a_missing_image_is_reported
    FAILED tests/test_capture_append.py::test_TC_5758_undo_removes_the_block
    FAILED tests/test_capture_append.py::test_TC_5759_undo_removes_images_and_urls
    FAILED tests/test_capture_append.py::test_TC_5760_undo_returns_the_note
    FAILED tests/test_capture_append.py::test_TC_5761_undo_survives_a_reopen
    FAILED tests/test_capture_append.py::test_TC_5762_an_edited_task_refuses
    FAILED tests/test_capture_append.py::test_TC_5763_a_malformed_record_undoes_nothing
    FAILED tests/test_capture_append.py::test_TC_5767_undo_moves_the_images_back
    FAILED tests/test_capture_append.py::test_TC_5768_undo_when_the_task_is_gone
    FAILED tests/test_capture_append.py::test_TC_5764_a_gone_target_refuses
    FAILED tests/test_capture_append.py::test_TC_5769_a_hostile_task_id_is_no_target
    FAILED tests/test_capture_append_app.py::test_AT_5511_the_task_destination_and_the_append
    FAILED tests/test_capture_append_app.py::test_AT_5512_the_mixed_list_and_alt_o
    FAILED tests/test_capture_append_app.py::test_AT_5513_the_undo
    FAILED tests/test_capture_append_app.py::test_AT_5514_the_gone_target[deleted]
    FAILED tests/test_capture_append_app.py::test_AT_5514_the_gone_target[archived]
    FAILED tests/test_capture_append_app.py::test_AT_5514_the_gone_target[done]
    FAILED tests/test_capture_append_app.py::test_AT_5516_the_review_list_appends
    36 failed, 2 passed in 19.16s

(Full output, 1187 lines with every assertion: /home/javierg/.hermes/cache/scratch/red_final.txt)

Why each RED

RED because the behaviour does not exist on base
- 5741..5747, 5769 — no task document: `Doc has no 'kind'` (the base rail holds projects only).
- 5749..5756, 5758..5760, 5762, 5763, 5765, 5767, 5770 — `inbox.append_note` /
  `append_entry_for` / `undo_append` missing (the RED is a named failure, not an import error).

RED because the base behaves differently
- 5748 — the base's option list has one project option, so `alt+o` cannot walk two tasks of it.
- 5750, AT-5511, AT-5512, AT-5513, AT-5516 — `alt+d` dumps a new task; the target's notes never
  grow, and the toast is `Dumped → Ingest de datos · Trabajo   ·   alt+u undo`.
- 5755 — the toast is the dump's, not `Added to … — N lines, K links · alt+u undo`.
- 5761, 5768 — the base undo says `Undone: … left Trabajo; the note is back in the pad.`
  (incD2 owns `<title> is gone — the note is back in the pad.`, R-E3-5).
- 5763 — the base `Inbox._entry` ignores `"kind"`, so it reads the malformed record the case must
  refuse.
- AT-5514 (all three) — the rail names the project `Coche`, so the base dumps instead of refusing.

Base-PASS pins (their RED is the NC, not the base)
- 5757 — a project option keeps the shipped dump (`Dumped → Huerta · Casa`, six tasks to seven).
- AT-5515 — the same project arm plus the shipped `+ new project` name field for a loose note.

trace_check

    $ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
        --req .dev-flow/2026-12-11-batch-02/incD2/01-requirements.md --tests tests \
        --ids 'HLR-551*' 'LLR-551*'
    trace_check: 35 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)

Gaps left open

- GREEN was not run: the slice lands in other worktrees; no expected value comes from an implementation.
- TC-5765 drives the shipped failure seams (Board.save_atomic/save, shutil.copy2/copyfile, boards/inbox.peek_board, inbox.file_lock); an append that reads through another name loses the "changed while filing" trigger.
- TC-5743/5744 lift `suggest.MAX_HITS` to read the list before the cut; an implementation that freezes the cut elsewhere fails those two arms on the seam, not on the value.
- AT-5513's edited-task arm edits the open board's in-memory task (the app holds that board; its file is invisible to the undo) — stated in the case file.
- The rail truncates at 48 cells, so a destination row longer than that is asserted as painted (cursor mark + shipped truncation, applied by Rich); the whole row is asserted through `hit_text` at layer 0.
- AT-5516 was written beyond the stated AT-5511..5515 range because the case table traces HLR-5513/2 to it.
- TC-5763's `images: ["../x.png"]` arm is a base pin, kept because LLR-5514.6's threshold names it.
- A note that names no task cannot exercise the 1/1 toast or the standalone `<project>`, so those two arms build their notes from the examples' own lines (documented in the file).
- Implementers own these re-baselines, not amended here: test_suggest.py's `corpus.docs` counts, test_capture_view.py's `hit_text` paint and TC-4549's gone-task wording, test_inbox_store.py's eight-key shape (TC-4583/TC-4590) and capture_fixture's `fx.entry`.
