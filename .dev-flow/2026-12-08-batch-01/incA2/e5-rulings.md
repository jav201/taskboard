# E5 rulings — incA2 (plan finish as a fact)

Review: `e5-review.md` (MiniMax-M4, 2 BLOCKER, 2 MAJOR, 3 MINOR). Ruled by the integrator
on 2026-12-10 after reproducing the failures on the real worktree.

- Ruling R-E5-5 (R5-A2-1, BLOCKER, accepted). Integration miss: E4 regenerated
  `.dev-flow/2026-10-07-batch-06/evidence/frames/C-2b-118x30.txt` and `C-2b-80x24.txt`
  from the product, but the commit did not stage them. They are committed with E5, and the
  E5 GREEN run starts from a clean `git status`.
- Ruling R-E5-6 (R5-A2-2, BLOCKER, accepted). Reproduced: TC-4851 [118x30] and [80x24],
  AT-4606 and TC-2203 fail on `f06ca4e`. The gantt link frame is the gantt with a linking
  overlay, so it shows the same project rows: the ┤ cap and the `ends` text belong there.
  `tests/milestone_row_link_golden.json` is regenerated from the product; the diff may
  touch only project rows, and only by the cap and the `ends` field. TC-2203 extends the
  MR-a exemption it already gives the gantt to `kanban` and `chainmap`: the frame equals
  the shipped painter, and the head row and its spans still equal the `783397e` capture
  (probe: head rows unchanged at 40/80/118/160). Lesson: the E4 GREEN run covered 16
  suites; the E5 run covers every suite that renders a view, and the batch end runs the
  whole tree.
  Not caused by this batch: `test_TC_2409_the_markers`, `test_AT_2601_…` ×2,
  `test_the_hook_wired_in_this_repo_points_at_the_script` and
  `test_AT_4656_the_x_deck_is_the_base_deck` fail identically on `ae43f24` (the batch base)
  and on `e7b2b82`, on this Linux machine. They are recorded and left alone.
- Ruling R-E5-7 (R5-A2-3, MAJOR, accepted, records only). When the committed due and the
  progress dot share a cell, the dot wins (base precedence, unchanged; R-E4-5).
  LLR-5013.3, AT-5012 and `graph-proto-A2v.cw.md:47` state that precedence; the rows
  LLR-5013.3/1, /2 and AT-5012/1 are re-marked `partial`.
- Ruling R-E5-8 (R5-A2-4, MAJOR, accepted, records only, owner review item). With the
  `ends` fact first, the chain-map band head sheds `N open not linked` at 118 (Mobile App,
  Data Warehouse) and at 80 (Website Redesign, API Platform), and at 80 Retail RAG keeps
  only `ends Nov 1 · on the due`. At the owner's widths, 196 and 194, every band keeps
  every fact (probe on the kg board). No product change; `REQUIREMENTS.md` HLR-801 and the
  LLR-801.1 band-head prose are amended in the batch-end canon fold, and `e4-deviations.md`
  records the shed points. Related integrator finding: at 80 and 118 the kanban band shows
  `ends Nov 1 · on the due · project due +12d` and sheds the milestone fact
  `◆ Nov 1 Pilot sign-off`; at 160 it fits. Also an owner review item.
- Ruling R-E5-9 (R5-A2-5, MINOR, fixed). TC-5184 and AT-5016 add the `_cascade_toast` text
  of a real `plan_move` to their forbidden-word corpora.
- Ruling R-E5-10 (R5-A2-6, MINOR, accepted, records only). `plan_move` never turns a
  readable due into none, so `ends A → no due` is a renderer contract, not an event the
  product can produce. LLR-5015.3 says so; row LLR-5015.3/2 is re-marked `partial`.
- Ruling R-E5-11 (R5-A2-7, MINOR, accepted). `01-requirements.md` §6 lists the test files
  the increment actually changed: the four of R-E4-6, `tests/test_project_finish.py`, and
  the E5 re-baselines (`tests/milestone_row_link_golden.json`, `tests/test_boards_home.py`,
  `tests/test_milestone_row.py`, `tests/test_milestone_row_at.py` where their docstrings
  change).
