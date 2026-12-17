# E5 review — incS3, one status line (batch 2026-12-17-batch-02)

Base reviewed: `3e5cfa0..HEAD` for `taskboard/ribbon.py` and `taskboard/app.py` on
`/home/javierg/github/taskboard-wt/s3-rev`. Every Python process that imported `taskboard`
ran with `HOME=$(mktemp -d)` and `-p no:cacheprovider`; no network, no clipboard, no git
state changed. Only this file was written in the repository.

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-S3-1 | impl | MAJOR | `action_undo`'s quick-add `created` branch (and the sibling undo branches' saves) mutates the board and then saves with no `OSError`/`PermissionError` handling. On a read-only or locked board (the normal Windows save-failure shape) `u` after a quick-add raises out of the action, leaves memory without the task while the disk still has it, and never reaches the status-line confirmation. `_commit_when` already handles this failure class with rollback + warning notice (`app.py:4508-4519`); `action_undo` does not. | `taskboard/app.py:4788-4802` (`delete_task` then `_outcome`), `taskboard/models.py:1460-1462` (`delete_task` calls `save()`), `models.py:1238-1240` (`write_text`). Pasted run below: `PermissionError: [Errno 13] Permission denied: '.../b.json'`; `memory tasks after u: ['Existing']`; `disk still has New task: True`; `status after u: 'Added New task · in Web · u undo'`. | Wrap the mutating save in `try/except (OSError, PermissionError)`; on failure restore the removed task / snapshot in memory, re-push the undo entry, keep or restore the prior status-line outcome, and post a warning notice (same pattern as `_commit_when`). Add a test that injects a save failure and asserts memory == disk, undo entry retained, and status line unchanged; apply the same guard to the other `action_undo` branches. |
| E5-S3-2 | impl | MINOR | `_cascade_toast` measures `vis`/`fit` on the raw title (and dependent titles) before `format_outcome` cleans the string. `views.vis`/`cell_len` count `\n` and `\t` as 0 cells, while `format_outcome` turns each into one space, so a board title containing newline/tab is measured too narrow: the ladder accepts a rung that fits raw but is longer once clean, and `format_outcome` then cuts it mid-word, losing the full `m change for this move · u undo` tail that LLR-5677.1 says the ladder must preserve by degrading first. `strip_controls` keeps `\n`/`\t`, so a board file can carry such a title. | `taskboard/app.py:4577,4635-4650` (raw `fit`/`vis`), `taskboard/ribbon.py:36-47` (clean after), `taskboard/models.py:530-540` (`strip_controls` keeps tab/newline). Pasted run below: title `AA\nAA...` loaded as 28 visible raw cells (14 `\n` = 0), then at 118 columns `+` produces `line cells: 116`, `ends full tail: False`, line `'▌AA ... · m change for this m… · u undo'`. | Apply the same clean rule (`strip_controls(...).replace("\t"," ").replace("\n"," ")`) to titles/segments before `fit` and `vis` in `_cascade_toast` (or measure the final clean line), add a TC with a newline/tab title asserting the full `m change · u undo`, and state in the graph/LLR-5677.1 that the ladder measures the clean text. |
| E5-S3-3 | design-gap | MINOR | `format_outcome(text, undo=True, width)` for content widths 1..8 returns a 9-cell line (empty outcome plus the whole 9-cell suffix), wider than the status line's content width. The requirements/graph only pin `width <= 0` as blank (`LLR-5675.4`, graph `format_outcome`), leaving 1..8 undefined while HLR-5675 requires the line to stay within its content width and never wrap. | `taskboard/ribbon.py:39-44` (`room > 0 else ""`, then appends `SUFFIX` unconditionally); `01-requirements.md:434-453`; `graph-proto-S3.cw.md:18`. Pasted run below: widths `1,5,8` all return `' · u undo'` (9 cells); width `9` fits exactly; width `10` returns `'… · u undo'` (10 cells). | Define `width < vis(SUFFIX)` with `undo=True` as a blank `Text` (no suffix) in `format_outcome`, pin it in LLR-5675.4 and graph node `format_outcome`, and add a TC for widths 1..8. |
| E5-S3-4 | impl | MINOR | Case mark overclaims: `TC-6196` (`HLR-5674/4`, `LLR-5674.4/1`, `LLR-5674.4/2`) only checks that `_notifications` holds a Ready-titled entry and a warning entry and that the status line text is unchanged; it never asserts the Ready notice's or warning refusal's shipped text, nor that they are Toasts, although LLR-5674.4's threshold requires "both are Toasts with their shipped text and the status line's plain text is byte-identical before and after". The three rows are marked `full`. | `tests/test_status_line.py:585-605` (`assert ready`, `assert warnings`, status-line equality only); `01-requirements.md:400-406`; `02-test-cases-S3.md:58,67-68`. | Add assertions on `fx.toast_texts(app)` (or rendered Toast text) for the Ready line and the archive-refusal message; otherwise mark HLR-5674/4 and LLR-5674.4/1, /2 as `partial`. |
| E5-S3-5 | impl | MINOR | Case mark overclaims: `TC-6210` (`HLR-5677/7`, `LLR-5677.6/1`) drives only cascade, phase_kept, milestone set/clear, link add/remove and the 6-task start-up migration. It omits the reached and counted phase outcomes, milestone_set_moved/late, links_migrated_one and the milestone-offer conversion arms of LLR-5677.1–.5, so "driving each moved action" is not met by this test; the individual arms are covered by other tests (TC-6206/6207/6209). | `tests/test_status_line.py:969-1043` (checks list); `01-requirements.md:539-544`; `02-test-cases-S3.md:107,123` both marked `full`. | Add the missing arms to TC-6210 (at 118×30 with no Toast carrying each outcome text) or mark HLR-5677/7 and LLR-5677.6/1 `partial`. |
| E5-S3-6 | impl | MINOR | `TC-6211`'s quick-add arm (`LLR-5678.1/5`) does not perform a quick-add or press `u`: it calls `_outcome("Undone — Call the bank left the board.", undo=False)` directly and does not assert absence of an Undo-titled Toast after that call. It therefore does not exercise the incS2 `created` undo branch that is now in the merged tree (`app.py:4788-4802`), whose shipped confirmation is `Undone — <title> left the board.`; the row is marked `full`. | `tests/test_status_line.py:1071-1079`; `taskboard/app.py:4788-4802`; `02-test-cases-S3.md:134`. | Exercise the real flow (`a`, type a title, Enter, then `u`) and assert the status-line text plus no Undo Toast; otherwise mark LLR-5678.1/5 `partial`. |
| E5-S3-7 | impl | MINOR | Case-sheet mapping error: row `HLR-5678/5` names example `outcomes.undo_single` and maps it to `test_TC_6212_LLR_5678_2_cascade_undo_clears_silently`, which tests the silent cascade undo (the expected example is `outcomes.cascade.line`/`short.lines.118`), and the HLR-5678 rows have no separate quick-add confirmation alternative although HLR-5678 names it (LLR-5678.1/5 does). The row is marked `full` and misstates what the test checks. | `02-test-cases-S3.md:128`; `01-requirements.md:231-243,548-560`; `tests/test_status_line.py:1124-1143` (cascade clear) and `:1050-1121` (confirmations). | Change HLR-5678/5's example to the cascade line and add a quick-add confirmation row mapped to TC-6211 (or renumber); align HLR alternatives with LLR-5678.1–.3. |

## Pasted runs

1. New tests, markup census and keymap (all green):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
    -m pytest -q -p no:cacheprovider tests/test_status_line.py \
    tests/test_markup_census.py tests/test_keymap.py
........................................................................ [ 96%]
...                                                                      [100%]
75 passed in 32.35s
```

2. Re-baselined and touched shipped suites (all green):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
    -m pytest -q -p no:cacheprovider tests/test_cascade_app.py tests/test_undo_toast.py \
    tests/test_counters.py tests/test_milestone_offer.py tests/test_link_migration.py \
    tests/test_gantt_polish.py tests/test_when_strip_app.py tests/test_week_shift_app.py \
    tests/test_milestones.py tests/test_link_picker.py tests/test_gantt_link.py \
    tests/test_gantt_milestones.py tests/test_milestone_marks.py tests/test_kanban_readable.py \
    tests/test_project_finish.py tests/test_working_days_app.py
...
520 passed, 1 skipped in 160.56s (0:02:40)
```

3. Key bar / bindings against `examples.json` (no key change; `more` order matches the
   post-incS1 tree):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python - <<'EOF'
... keymap.key_bar_plain(116,'swimlanes','primary'/'more') == ex['keybar'][...] ...
EOF
primary match: True
more match: True
```

4. Save-failure run for E5-S3-1 (throwaway `HOME`, temp board):

```
# quick-add via `a`, type "New task", Enter; then chmod board file 0444 and its dir 0555;
# press `u`
PermissionError: [Errno 13] Permission denied:
'/home/javierg/.hermes/cache/scratch/tmpi3relaak/b.json'
# stack top: taskboard/app.py:4796 action_undo -> self.board.delete_task(tid)
#            taskboard/models.py:1462 delete_task -> self.save()
#            taskboard/models.py:1240 save -> self.path.write_text(...)
after add tasks: ['Existing', 'New task'] status: 'Added New task · in Web · u undo'
exception: None
memory tasks after u: ['Existing']
disk still has New task: True
status after u: 'Added New task · in Web · u undo'
# run_test then re-raised the PermissionError out of the action
```

5. Hostile newline-title cascade run for E5-S3-2 (board file title
   `'AA\nAA\n...'`, 14 newlines; `+` at 118×30):

```
loaded title cells: 28 repr: 'AA\nAA\nAA\nAA\nAA\nAA\nAA\nAA\nAA\nAA\nAA\nAA\nAA\nAA'
line cells: 116 ends full tail: False
line: '▌AA AA AA AA AA AA AA AA AA AA AA AA AA AA due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this m… · u undo'
```

6. Narrow-width formatter run for E5-S3-3:

```
width 1 plain ' · u undo' cells 9
width 5 plain ' · u undo' cells 9
width 8 plain ' · u undo' cells 9
width 9 plain ' · u undo' cells 9
width 10 plain '… · u undo' cells 10
```

## Full/partial re-check result

Re-checked all **177 case rows** of `02-test-cases-S3.md` (main table plus amended-canon
table) against the tests they name. All 177 are currently marked `full`.

- **170 rows stand as `full`.**
- **6 rows should be `partial`:** `HLR-5674/4`, `LLR-5674.4/1`, `LLR-5674.4/2` (TC-6196,
  E5-S3-4); `HLR-5677/7`, `LLR-5677.6/1` (TC-6210, E5-S3-5); `LLR-5678.1/5` (TC-6211
  quick-add arm, E5-S3-6).
- **1 row is mis-mapped:** `HLR-5678/5` (E5-S3-7) pairs `outcomes.undo_single` with the
  cascade-clear test TC-6212 and omits the quick-add alternative at HLR level.
- The 45 new tests (`TC-6181..TC-6219` / `AT-5671..AT-5679`) all pass, as do the
  re-baselined outcome suites above.

## Checks not run, and why

- **Windows Terminal runtime (AT-5679 / TC-6215 / Windows key delivery / IME or CRLF paste):**
  this host is Linux; the platform-independent parts (`views.vis`/`cell_len`, `…` U+2026,
  stripped controls, no key changes, CJK 80-column cut) were run through TC-6201/TC-6215
  and the keymap tests, but the Windows CI leg and manual Windows Terminal checklist were
  not executed here.
- **Full `pytest` suite:** not rerun end-to-end; ran the 45 new tests + census + keymap (75
  passed) and 16 shipped/re-baselined suites (520 passed, 1 skipped). The conductor's
  GREEN transcript in `evidence/e4-green-conductor.txt` (638 passed, 1 skipped) was read,
  not reproduced.
- **`compute_examples.py`:** not rerun because it rewrites `examples.json` and this review
  may write only this file; the shipped `examples.json` values were read and the key bar
  was re-derived with `keymap.key_bar_plain` (run 3).
- **`trace_check.py` / `codewire_lint.py`:** not rerun (no requirement, test-case or graph
  file was edited by this review); the E4 outputs in `evidence/` were read.
- **Capture clipboard / real capture notes:** no clipboard access was used (forbidden); the
  capture-view notices were exercised only through the in-memory pilot in TC-6195.
- **Windows sharing-violation variant of the E5-S3-1 save failure:** the POSIX
  `PermissionError` path was reproduced (`chmod` read-only file/dir); the Windows-specific
  sharing/lock path was not.
- **Android/macOS/other terminal widths below 9 cells in a live app:** only the pure
  `format_outcome` formatter was probed for widths 1..8 (run 6); no live app at those
  terminal sizes was launched.
