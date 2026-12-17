# Integrator hand-back — batch 5 (tags/lens) × batch 6 (strips/status line)

Worktree: `/home/javierg/github/taskboard-wt/integ56`
In-progress merge: `feat/ux-a-batch5-tags` (`693a7e8`) into `feat/ux-a-batch6-strips` (`7b39eb8`), merge base `3e5cfa0`.
No `git add`/`commit`/`checkout`/`reset`/`stash`/`merge --abort` was run; the index remains unmerged for the conductor.

## Conflict hunks → resolution

`taskboard/app.py` (10 hunks):

1. `__init__` (2905-2917): kept both `_when_strip`/`_when_task_id` (incS1, I-S1-1) and the lens state
   (`lens_tag`, `_lens_home_board`, `_lens_prev_selection`, `_lens_sources`; I-T3-1/I-T3-2).
2. `check_action` (2982-2998): kept both guards, in order: the when-strip seat guard
   (LLR-5659.1-.5, E3-S1-6) and the `tag_lens` main-screen guard (LLR-5627.1, LLR-5621.1).
3. `_apply_cascade` (4945-4991): kept batch 6's save-failure rollback/return-False (LLR-5655.6)
   and batch 5's `board = self._real_board()` + `recompose_lens()`/`refresh_view()` lens path
   (LLR-5624.6, LLR-5625.3); outcome stays on `_outcome` (I-S3-1).
4. `action_undo` header (5099-5120): combined both docstrings; `board = self._real_board()`,
   `done()` recomposes in a lens or refreshes; `fail_save` restores the entry, rolls back, calls
   `done()` and warns plain (LLR-5667.4, LLR-5678.4, LLR-5624.6).
5. milestone undo (5159-5176): `board.save()` with save-failure rollback + `done()` + status-line
   `say_outcome(..., undo=False)` (LLR-5678.1, I-S3-1).
6. migration undo (5189-5206): same combination for `board.save()` (LLR-5678.1, I-S3-1).
7. cascade undo (5213-5242): kept batch 6's `current` capture and `fail_save` rollback and batch 5's
   `board`/`done()`; clears the outcome silently as before (`_clear_outcome`; LLR-5678.2).
8. templates + project_order (5248-5315): templates keeps batch 6's save rollback and status-line
   confirmation; project_order branch operates on `board`/`done()` and its undo notice goes through
   `_outcome("Project order undone — …", undo=False, title="Undo")` (HLR-5615, R-E3-4, I-S3-1).
9. single-task undo (5328-5349): `board.save()` with batch 6's rollback, `selected_task_id`,
   `done()`, then status-line `say_outcome(..., undo=False)` (LLR-5678.1, I-S3-1).
10. `_open_task_modal_from_strip` (6176-6185): batch 5's `self._real_board()` with batch 6's
    add-strip prefill (`initial_title`, `initial_due`, `initial_project`; I-S2-1/R-E2-2, R-E3-4).

`tests/test_colour_budget_app.py` (2 hunks, `KEYBAR_BASE`): both snapshot strings for
`("gantt", 80, "primary")` and `("gantt", 118, "more")` were **computed** from the merged `KEYMAP`
via `keymap.key_bar_plain` (both batches' keys present); no typed guess.

No conflict marker remains.

## Cross-batch items (R-E3-4 of both batches)

- `d` (when strip) in a lens: added `_foreign_refusal()` at the top of `action_due`; the strip
  callbacks (`_on_when_changed`, `_on_when_submitted`, `_commit_when`) now operate on
  `self._real_board()` and a committed edit recomposes the lens. On a foreign row it emits the
  exact row refusal; on an open-board row it opens/commits on the open board.
  Test: `tests/test_lens_app.py::test_TC_6030_d_when_strip_refused_on_foreign_row_works_on_open_row`.
- `w`/`W` (week shift) in a lens: added `_foreign_refusal()` at the top of `_week_shift`; foreign row
  refused with the row message, open row shifts the date through `_apply_cascade` on the real board
  and recomposes. Test:
  `tests/test_lens_app.py::test_TC_6031_w_W_week_shift_refused_on_foreign_row_works_on_open_row`.
- `a` (add strip) in a lens: preserved `_board_wide_refusal("Add task")` at the top of
  `action_add_task` (`Add task works on one board — esc leaves the lens first.`). Test:
  `tests/test_lens_app.py::test_TC_6032_a_add_strip_refused_in_a_lens`.
- Batch 5 project-order move and its undo notice now use batch 6's ONE outcome seat:
  `action_project_move` calls `_outcome(text_without_suffix, undo=True, title="Order")` and the
  project-order undo branch calls `_outcome("Project order undone — …", undo=False, title="Undo")`.
  Re-baselined `tests/test_project_order_app.py` to read `#statusline` (helper `_assert_outcome`
  asserts the stored `StatusLine.outcome`, the rendered plain line, and that no toast was posted).
- Mutation check for the new lens tests: with the three guards (`action_due`, `_week_shift`,
  `action_add_task`) temporarily removed, TC-6030/6031/6032 all failed (transcript
  `/home/javierg/.hermes/cache/scratch/mut_guards.txt`: 3 failed); guards restored, they pass
  (5 passed together with TC-5994/TC-6020).

## Re-baselines (old → new, why)

- `test_colour_budget_app.py` gantt 80 primary: `? Map … d L … C H ↓ ↑` /
  `… d L … C # H ↓ ↑` → `?  ;  q … del d L O C # H ↓ ↑`; gantt 118 more: `… del d … w W m C +8` /
  `… d … m C F esc / +6` → `… del d … w W m C +9`. Computed from merged `KEYMAP` (incS1 keys
  `del`/`d`/`w`/`W` + incT3 `#`).
- `incT2/examples/examples.json`: `keys.bar.widths` 196/194/118/80 recomputed from merged `KEYMAP`
  (adds `del`, `d`, `w`, `W`, `#`; e.g. 118 more `+11` → `+14`, `shows_K` true → false;
  80 `+23` → `+27`). Layout re-baseline from incS3's reserved status-line row:
  `selection.folded_80.viewport_height` 22 → 21; `tall_80.viewport_height` 22 → 21;
  `tall_80.top_before`/`top_after` 7 → 8 (row 28 scrolled into a 21-row viewport).
- `incS2/examples/examples.json` `key_bar`: all `plain` recomputed from merged `KEYMAP`
  (`kanban` 196/194/118 primary gains `#`; 118 more `+11` → `+14`; 80 more etc.);
  `a_key`/`a_add` recomputed from `fit_bar` entries.
- `incS3/examples/examples.json`: `keybar` primary/more recomputed at width 116 from merged
  `KEYMAP`; `bindings` recomputed from `keymap.app_bindings()` — added `K,shift+up`,
  `J,shift+down`, `number_sign` (`tag_lens`), and `marks_manager` moved `number_sign` → `percent_sign`
  (67 → 70 rows).
- `incT3/examples/examples.json` (+ `compute_examples.py`): delete row `keys`/`show`
  `"d,delete"`/`"d"` → `"delete"`/`"del"` (batch 6 renamed Delete to `delete`/`del` and made `d`
  the due strip). `row_edit_keys` now lists `"delete"`.
- `tests/test_lens_app.py`: TC-5995 own-row branch `key == "d"` → `key == "delete"`; TC-6002 and
  AT-5624 press `"delete"` for delete; TC-5981 opens the modal guard via `e` (select `t-sso`)
  instead of `a`, because `a` now opens the docked add strip.
- `tests/test_quick_add.py` TC-6175: `len(KEYMAP) == 67` → `70` (merged base 64 + incS1 three keys
  + incT2 K/J + incT3 `tag_lens`; `percent_sign` replaces `number_sign` for the existing manager row).

## Failure notes (cause, side, requirement)

- `test_lens_app` TC-5981/TC-5995/TC-6002/AT-5624: old batch-5 tests pressed `d` for Delete and
  `a` for the add modal. Cause: batch 6 keymap/UX change (`d` = when strip, `delete` = delete,
  `a` = add strip). Side: test. Requirement: R-E3-4 / incS1 HLR-5651, incS2 HLR-5661.
- `test_project_order_app` outcome failures: tests read move/undo outcomes from notifications.
  Cause: incS3 moved outcomes to the status line through the one seat. Side: test. Requirement:
  R-E3-4, I-S3-1 / LLR-5674.x, LLR-5615.4.
- `test_project_order_app` height/top and keybar snapshots: old T2 example data predates the
  status-line row and the merged keymap. Cause: integration of two batches. Side: test data
  (examples.json). Requirement: incS3 HLR-5671, incS1/incT3 keymap (I-T3-2, HLR-5627.1).
- `test_quick_add` / `test_status_line` keymap failures: examples/key-count pinned the post-incS1
  seat before batch 5 keys. Cause: merged `KEYMAP`. Side: test data. Requirement: I-T3-2,
  HLR-5617/5679.1.
- `test_colour_budget_app` conflict: both branches had newer snapshots. Side: test data; computed
  from merged `KEYMAP`. Requirements: incS1 keymap/HLR-5651, incT3 HLR-5627.1.

## Final suite (touched suites + law guards)

```
package __file__: /home/javierg/github/taskboard-wt/integ56/taskboard/__init__.py
........................................................................ [ 10%]
........................................................................ [ 21%]
........................................................................ [ 31%]
........................................................................ [ 42%]
........................................................................ [ 52%]
........................................................................ [ 63%]
.......................................................s.......s........ [ 73%]
........................................................................ [ 84%]
........................................................................ [ 94%]
....................................                                     [100%]
682 passed, 2 skipped in 724.39s (0:12:04)
```

## trace_check.py

From the repository root:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req ".dev-flow/2026-12-17-batch-01/inc*/01-requirements.md" \
          ".dev-flow/2026-12-17-batch-02/inc*/01-requirements.md" \
    --base 3e5cfa0 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT4/01-requirements.md
trace_check: 7 US, 390 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
```

Only the expected pre-E5 EVID lines; no other gap line.

For the next workers:
- Batch-5 lens examples still spell the old `d,delete` Delete key; re-check them before re-running compute scripts.
- The merged keymap has 70 rows; any new snapshot should be computed from `KEYMAP`, never typed.
- In a lens, `d`/`w`/`W` need row refusal first and `_real_board()` for the real save; `a` stays board-wide refused.
