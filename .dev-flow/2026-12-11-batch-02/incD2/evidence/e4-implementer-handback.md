E4 incD2 implementer hand-back — batch 2026-12-11-batch-02

Changed only the three owned files; no tests written; no git state touched.
  taskboard/suggest.py
  taskboard/inbox.py
  taskboard/app.py
Imports from this worktree: taskboard: /home/javierg/github/taskboard-wt/d2-impl/taskboard/__init__.py

DEVIATIONS FROM THE GRAPH (one line each)
1. inbox._same_entry widened from (task, board) to (kind, task, board, at, appended.block) — not in the §6 slice, but two appends into one task otherwise collapse to one record and the newest cannot be undone (R-E1-9, LLR-5514.1).
2. Inbox._entry also type-checks appended.images (image-name rule) and appended.urls (strings, valid URL, <=2000) beyond the g2 node's "lists" — LLR-5514.6's image-name rule and to stop undo naming a path outside images/<id>/.
3. append_note adds the dump's encode probe ("This note holds a character that cannot be saved — nothing filed."); the g2 failure list does not name it.
4. append_note's missing-board-file arm reads "<name>'s file is missing — nothing filed." (R-E1-29's dump text with "filed"; not named in g2).
5. undo_append now sets UndoOutcome.notice for changed/gone to the required texts; the app shows the same texts (g3 wording, g2 examples call them notices).
6. suggest.corpus tests "last phase" as board.phases[-1] instead of Board.is_done(t) — same rule; the example fixture's B has no is_done method.
7. suggest._score_half drops rows below LOW before the merge/sort and builds why only for kept hits — identical output; cuts the 12,000-task fixture from ~50 ms to ~38 ms.
8. app._append's store-write-failure notice is "<title> · <board> got the note, but inbox.json could not be saved: … — it is retried at the next save." (the graph names no wording; mirrors the dump's).
9. app.action_undo's dump gone notice changed to "<title> is gone — the note is back in the pad." (R-E3-5 requires incD2 to own every undo notice; this changes a shipped notice).
10. Perf finding for the tester: TC_4489b now measures 37.8 ms (its fixture has 300 projects but 12,000 tasks under incD2) against the shipped <20 ms bar. R-E3-8 makes the task corpus per-task; no incD2 threshold covers it.

EXAMPLES — held / did not hold / could not run

Command (all three probes; each sets HOME to a temp folder):
  cd /home/javierg/github/taskboard-wt/d2-impl
  HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/incd2_layer_probe.py
  HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/incd2_g2_tails.py
  HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/incd2_pilot_probe.py

G1 + layer G2 output (52 held, 0 did not hold):
HELD G1 Doc TC-5741 project kind/task seats
HELD G1 corpus TC-5741 standalone task document  [task Revisar el widget project='']
HELD G1 Doc TC-5746 six project documents, empty task seats  [6 docs]
HELD G1 corpus TC-5741 open_only documents  [['Old golden review', 'Review the contract']]
HELD G1 corpus TC-5741 archived/Done are no documents
HELD G1 corpus TC-5741 orphan project_id is standalone  [[('Revisar el widget', ''), ('Pintar el widget', '')]]
HELD G1 suggest TC-5741 orphan rows
HELD G1 corpus TC-5769 hostile ids skipped  [['Widget delta']]
HELD G1 suggest TC-5769 offered Inbox + Widget delta
HELD G1 corpus TC-5742 Coche weighted counts  [{'coche': 2, '@maria': 2, 'rueda': 1}]
HELD G1 corpus TC-5745 board None skipped
HELD G1 suggest TC-5743 tie rows  [[('project', 'The', 'The', 1.0), ('task', 'Reindexar el ingest', 'Ingest de datos', 1.0), ('task', 'Reindexar el ingest', 'The', 1.0)]]
HELD G1 suggest TC-5743 title tie (case-folded)
HELD G1 suggest TC-5743 id tie
HELD G1 suggest TC-5744 cap 3 of 4  [3 kept]
HELD G1 suggest TC-5746 task above project
HELD G2 append_note TC-5749 notes_after  ['el ingest indexa los chunks cada noche\n— Dec 11, from capture —\nchunks del ingest\nel pipeline nocturno dejó de indexar\npreguntar a @daniel']
HELD G2 append_note TC-5749 block four lines  ['— Dec 11, from capture —\nchunks del ingest\nel pipeline nocturno dejó de indexar\npreguntar a @daniel']
HELD G2 append_note TC-5749 phase/dates/project unchanged
HELD G2 append_note TC-5749 no task added
HELD G2 DUMPED/append_entry_for TC-5749 kind/block/urls
HELD G2 append_entry_for TC-5763 accepted by Inbox._entry
HELD G2 DUMPED/entry_for TC-4583 dump keys, kind dump, no appended  [['at', 'kind', 'text', 'task', 'title', 'board', 'project', 'new_project', 'images']]
HELD G2 Inbox._entry TC-5763 kind 7 rejected
HELD G2 Inbox._entry TC-5763 ../x.png rejected
HELD G2 Inbox._entry TC-5763 empty block rejected
HELD G2 Inbox._entry TC-5763 old eight keys accepted as dump
HELD G2 undo_append TC-5758 notes after undo  [undone 'el ingest indexa los chunks cada noche']
HELD G2 undo_append TC-5760 note_text restored
HELD G2 append_note/undo tail 'text\n'
HELD G2 append_note/undo tail '  \n'
HELD G2 append_note TC-5749 empty notes: block alone
HELD G2 append_note TC-5751 image copied to board  [['api.png']]
HELD G2 append_note TC-5751 pad copy dropped for the undo
HELD G2 undo_append TC-5767 image back in the pad, board copy gone
HELD G2 append_note TC-5751 existing folder (2)/(3), old bytes kept  [['api (2).png'] ['api (3).png']]
HELD G2 append_note TC-5752 both URLs in order
HELD G2 append_note TC-5752 URL sentence line kept
HELD G2 undo_append TC-5759 URLs exactly removed
HELD G2 append_note TC-5752 skip existing URL  [['https://api.example.com/swagger']]
HELD G2 append_note TC-5753 50 cap, doc-51 line stays  [50]
HELD G2 append_note TC-5755 portal block 2 lines, 1 URL
HELD G2 append_note TC-5756 controls removed  ['— Dec 11, from capture —\nReindexar el ingest\npreguntar a @daniel']
HELD G2 append_note TC-5770 missing image kept in block, no image  [['gone.png'] []]
HELD G2 append_note TC-5764 escaped id refused before lookup/folder
HELD G2 append_note TC-5764/LLR-5515.1 deleted refused as not open
HELD G2 append_note TC-5764/LLR-5515.1 archived refused as not open
HELD G2 append_note TC-5764/LLR-5515.1 done refused as not open
HELD G2 append_note TC-5765 save failure notice + rollback  [Trabajo could not be saved: disk full — nothing filed.]
HELD G2 append_note TC-5765 other-board save failure notice  [Casa could not be saved: disk full — nothing filed.]
HELD G2 append_note TC-5765 unreadable notice  [Casa's file cannot be read — nothing filed.]
HELD G2 append_note TC-5765 changed-while-filing notice  [Casa changed while filing — nothing filed.]
52 held, 0 did not hold

G2 undo/record tails output (12 held, 0 did not hold):
HELD G2 undo_append TC-5762 changed state + notice  [changed 'The task changed since — nothing undone.']
HELD G2 undo_append TC-5768 gone state + notice  [gone 'Pipeline nocturno is gone — the note is back in the pad.']
HELD G2 append_entry_for TC-5759 blocked_before stores the state
HELD G2 undo_append TC-5759 blocked restored
HELD G2 Inbox._shape TC-5761 append record survives a reopen
HELD G2 Inbox._shape TC-5761 last_dump reads it back
HELD G2 store: two appends into one task are two records  [2]
HELD G2 undo_append: the newest of two appends is the one undone
HELD G2 undo_append TC-5763 rejected record gives failed with no notice  [failed None]
HELD G2 append_note TC-5765 image failure notice  [An image could not be moved: disk full — nothing filed.]
HELD G2 append_note TC-5765 outer OSError keeps str(exc)  [disk full]
HELD G2 DUMPED TC-5752 the append record's urls in order  [['https://api.example.com/docs', 'https://api.example.com/swagger']]
12 held, 0 did not hold

G3 pilot output (23 held, 0 did not hold):
HELD G3 hit_text TC-5746 task row  [add to: Arreglar el login · Portal cliente ▰▰▰]
HELD G3 hit_text TC-5747 project row
HELD G3 hit_text TC-5741 standalone task row
HELD G3 hit_text TC-5747 + new project
HELD G3 _key TC-5748 two hits of one project differ  [('/x/board.json', 'pe', 't-arreglar-el-login') ('/x/board.json', 'pe', 't-login-con-sso')]
HELD G3 _key TC-5748 project key has no task
HELD G3 _key NEW_KEY
HELD G3 rail TC-5746 task row drawn  [▌  → add to: Question bank · Eval harness ▰▰▰]
HELD G3 _append TC-5749/5750 note appended, task count unchanged  ['on bank\n40 questions each needs a key from @username_subject']
HELD G3 _append TC-5750 note left the pad
HELD G3 _append TC-5755 toast  [['Added to Question bank · Eval harness — 2 lines, 0 links · alt+u undo']]
HELD G3 action_undo TC-5760 note back, task restored
HELD G3 action_undo TC-5762 changed refusal  [['The task changed since — nothing undone.']]
HELD G3 action_undo TC-5768 gone notice  [['Question bank is gone — the note is back in the pad.']]
HELD G3 _append TC-5770 missing-image notice beside the toast  [['Added to Judge rubric · Eval harness — 3 lines, 0 links · alt+u undo', '1 image(s) not found: gone.png']]
HELD G3 _append TC-5751 image copy on the board
HELD G3 action_undo TC-5767 image back in the pad, board copy gone
HELD G3 action_undo TC-5763 malformed record reads Nothing to undo  [Nothing to undo.]
HELD G3 dump_part TC-5757 project option still dumps a new task  [7->8]
HELD G3 ReviewList TC-5766 d appends the task rows  [['Dumped → Pilot rollout · Client A   ·   alt+u undo', 'Dumped 2 of 2 checked']]
HELD G3 ReviewList TC-5766 appends went through the append path  [['dump', 'append', 'append']]
HELD G3 ReviewList/action_undo both notes back  ['Judge rubric\nthe judge rubric needs a decision\n____\nQuestion bank\n40 questions each needs a key from @username_subject']
HELD G3 action_undo TC-5761 an append made before the reopen undoes  ['Judge rubric\nreopen test']
23 held, 0 did not hold

Could not run: the `1 board not read` half of the G1 TC-5745 example is `capture_head`, which incD2 does not own and did not change; the corpus half (a None board contributes nothing) held above. Nothing else in my nodes was skipped.

LAW-GUARD RUN
The literal command in the card cannot run: this tree has no `tests/test_clipboard*.py` (no match at all), so pytest exits before collecting. I ran the same list without that glob (and separately `tests/test_help_clip.py`, 2 passed, and `tests/test_capture_links.py`, 32 passed).
Command:
  PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_capture_view.py tests/test_inbox_store.py tests/test_suggest.py tests/test_app.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py
Tail:
  FAILED tests/test_suggest.py::test_TC_4488_a_note_is_scored_on_its_title_and_notes_without_image_lines
  FAILED tests/test_suggest.py::test_TC_4489_idf_vectors_and_norms_are_built_once_per_corpus
  FAILED tests/test_suggest.py::test_TC_4489b_one_suggest_call_over_300_documents_takes_under_20_ms
  62 failed, 487 passed, 3 skipped in 401.30s (0:06:41)
  GUARD_EXIT=1
Breakdown: 42 test_capture_view.py, 3 test_inbox_store.py, 17 test_suggest.py. test_app.py, test_english.py, test_markup_census.py, test_markup_sites.py and test_keymap.py all pass.

Why those 62 are shipped tests pinning pre-incD2 behaviour, not new defects:
- test_suggest: all expect the project-only ranked list/digest and one `_idf` call per build. R-E3-8 makes a second, per-task corpus and R-E1-7/R-E1-28 mix task hits into the one list, so exact hit lists, the digest, the `_idf` spy and the 20 ms bar move. TC_4489b is the 37.8 ms finding above.
- test_capture_view: they assert the old project destination/top option for notes that now hit tasks (TC_4408, TC_4483b, TC_4516, TC_4541, TC_4559b, TC_4568…), the old dump-only undo/gone wording (TC_4549, TC_4550b; R-E3-5 changes it), and old review targets (TC_4570's "nothing dumped" is now "nothing filed", R-E1-29).
- test_inbox_store: TC_4583 pins entry_for's eight keys; it now writes the ninth, `kind` (R-E3-3). TC_4679/TC_4680 assume the `Volume lab fails on WSL` note creates a task; under R-E1-7 it now appends to `Volume oracle script`.
