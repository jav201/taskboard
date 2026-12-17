Hand-back — incD2 E5 fix pass (branch e5-incD2-fix, no git state changed).

RED (five new tests, before the source fix; HOME on a scratch folder):

  FFFFF                                                                    [100%]
  __________ test_TC_5771_a_colliding_image_is_filed_under_its_new_name __________
  >       assert "img:" not in out.block, out.block
  E       AssertionError: — Dec 11, from capture —
  E         Pipeline nocturno
  E         img: api.png
  E       assert 'img:' not in '— Dec 11, f...img: api.png'

  _________________ test_TC_5772_a_linked_images_folder_refuses __________________
  >       assert out.ok is False, out
  E       AssertionError: AppendOutcome(ok=True, ... images=['api.png'], ... notice=None)
  E       assert True is False

  _________________ test_TC_5773_the_open_board_saves_atomically _________________
  >       assert calls["atomic"] == 1, f"the append did not use save_atomic: {calls}"
  E       AssertionError: the append did not use save_atomic: {'save': 1, 'atomic': 0}
  E       assert 0 == 1

  ________________ test_TC_5774_undo_removes_the_exact_image_path ________________
  >       assert reload_board(s).task_by_id(tid).images == [elsewhere]
  E       AssertionError: the undo removed a same-named entry in another folder
  E       assert [] == ['/somewhere/else/api.png']

  ________________ test_TC_5775_a_lone_surrogate_title_is_dropped ________________
  >       assert all("\ud800" not in (getattr(d, "task_title", "") or "") for d in docs)
  E       assert False

  =========================== short test summary info ============================
  FAILED ...::test_TC_5771_a_colliding_image_is_filed_under_its_new_name
  FAILED ...::test_TC_5772_a_linked_images_folder_refuses
  FAILED ...::test_TC_5773_the_open_board_saves_atomically
  FAILED ...::test_TC_5774_undo_removes_the_exact_image_path
  FAILED ...::test_TC_5775_a_lone_surrogate_title_is_dropped
  5 failed in 1.46s

(full log: /home/javierg/.hermes/cache/scratch/red-e5fix.txt)

GREEN tail (the six required suites):

  tests/test_suggest.py ............................                       [ 92%]
  tests/test_capture_links.py .................................            [100%]

  ================== 412 passed, 1 skipped in 294.80s (0:04:54) ==================

(full log: /home/javierg/.hermes/cache/scratch/green-e5fix-final.txt)

Files changed:
  tests/test_capture_append.py              — TC-5771..TC-5775 added; TC-5765/1b seam → save_atomic; TC-5751 second filing re-writes its pad copy; TC-5755 uses single_counts.note; os imported
  taskboard/inbox.py                        — R-E5-2/3/4 and E5-D2-3
  taskboard/suggest.py                      — E5-D2-7 surrogate/control drop
  .dev-flow/.../incD2/01-requirements.md    — LLR-5511.7, LLR-5513.13–.15, LLR-5514.9, thresholds/NCs, §6/§7/§8
  .dev-flow/.../incD2/02-test-cases-D2.md   — rows for the five new TCs; six rows re-marked partial; notes
  .dev-flow/.../incD2/examples/compute_examples.py, examples.json — single_counts.note now hits Reindexado; notices.link_refused
  .dev-flow/.../incD2/graph-proto-D2-G1.cw.md, graph-proto-D2-G2.cw.md — R-E5 nodes/examples
  .dev-flow/2026-12-11-batch-02/interfaces.md — I-D2-1 sources, I-D2-2 falsy task_id, twin ID_RE note

Lint:
  G1: not read=0 nodes=3 entities=4 edges=2
  G2: not read=0 nodes=7 entities=6 edges=9

Sites fixed (one line each):
  inbox.py:_merge_images — returns (moved, sources, missing, paths); sources are the pad names.
  inbox.py:_append_open — _links_ok before the merge, sources drive _task_fields/_drop_pad_copies, live.save_atomic(), sources in the outcome.
  inbox.py:_append_other — same link check before the merge, sources in the block/drop/outcome.
  inbox.py:append_entry_for — records appended.images (destinations) and appended.sources (pad names).
  inbox.py:Inbox._entry — validates an optional appended.sources list leniently; older records still load with sources = images.
  inbox.py:_links_ok — rejects a linked/junction pad folder, images/ and images/<task id>/, and a folder resolving outside the board's folder.
  inbox.py:_drop_appended — removes the filing's images by exact path under images/<task id>/ (basename fallback only when no image_dir is given).
  inbox.py:_images_back — restores each board copy under its sources name (dump undo unchanged by the default).
  inbox.py:_undo_append_open / _undo_append_other — save_atomic(), sources-aware restore, exact-path removal.
  suggest.py:_doc_text + corpus — strips controls and lone surrogates from title/project name/notes/mark at document build.

Note on the link notice: the shipped code had no literal link-refusal string (the dump only skipped unlinking through links). Ruling R-E5-3's notice is therefore worded in the shipped image-moved family, R-E1-29: "An image could not be moved: a linked images folder — nothing filed.", and is recorded in LLR-5513.14 / examples.json notices.link_refused.

Note on test re-baselines caused by the rulings: TC-5751's second filing now re-creates its pad copy (R-E5-2 removes it after a success), and TC-5755 now uses the fixed single_counts.note instead of a substituted one (E5-D2-4).
