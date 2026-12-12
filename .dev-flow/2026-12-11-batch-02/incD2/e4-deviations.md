# incD2 — E4 deviations and integration rulings

The implementer, tester and integration pass are MiniMax-M4 (Hermes), and the integrator is Opus 5.5.
The merges are `d9dd69f` (the implementer, with a conflict in `inbox.py` with incD1's R-E5-1),
`687110c` (the tester) and `0e0d9eb` (the integration pass).

## The implementer's deviations (`evidence/e4-implementer-handback.md`)

All are accepted, because each serves a ruling:
- `_same_entry` keys on (kind, task, board, at, block), so two appends into one task stay two
  records;
- the record's optional keys are type-checked;
- the dump's encode probe and its missing-file notice, worded with `nothing filed`;
- `undo_append`'s notices;
- the last-phase test.

**One deviation was not accepted:** the open tasks were merged into the shipped `suggest()`. The
project scores were unchanged, but `suggest()` returned task hits, so 17 shipped suggester tests
failed.
- **R-E4-1:** `suggest()` stays the shipped project-only function (R-E3-8).
- The new `suggest_all()` is the pad's mixed list, and `CaptureView` calls it. Both share `_ranked`
  and `_score_half` (`af28a04`).

## The `inbox.py` merge conflict (incD1's R-E5-1 against incD2's record)

incD2 extended `DUMPED` to twelve keys in order (eight required, four optional), and `_shape` writes
the keys a record holds. incD1's E5 fix had added `OPTIONAL_KEYS` for the same purpose.
- The resolution keeps incD2's structure and drops `OPTIONAL_KEYS`.
- It keeps incD1's stricter `_urls_ok` (control characters, `valid_url`) for both `urls` and
  `appended.urls`.

## The integration pass (`evidence/e4-integration-handback.md`)

After R-E4-1, 62 tests failed, and none showed a product defect:
- **14 incD2 tests:** 6 now call `suggest_all` (the split), and 8 had defects (the block is a string,
  the tie fixture, a premature unlink).
- **44 shipped capture tests:** their notes now rank an existing task first, which is incD2's
  approved design (option A).
  - Where a test's purpose is project behaviour, it now gets a note that matches only projects,
    with the same exact assertions.
  - Where its purpose is the suggestion, it was re-baselined to the mixed list.
- **3 store tests and 1 suggester test:** TC-4583 now checks the eight keys plus `kind` (R-E3-3),
  and TC-4489 checks one idf per corpus.

The conductor checked the diff for weakened assertions: 11 exact comparisons removed, 11 added. One
`in` check had lost its project and bars, and it was restored to
`add to: Question bank · Eval harness ▰▰▰`.

**What the owner will notice:** a note that matches an existing task now offers `add to: <task>`
first. `alt+d` then appends to that task instead of creating a new one, and `alt+o` reaches the
project. This is the approved option A; the batch end restates it.

## Result

The capture suites give 374 passed and 1 skipped. The full suite is in
`evidence/full-suite-integrated.txt`.

**A conductor's error, corrected.** The "restored" assertion lives in the review list, whose row is
cut to its width (`Eval harn…`). The full string can never appear there, and TC-4517 failed in the
full suite (`evidence/full-suite-integrated.txt`: 4750 passed, 6 failed = 5 pre-existing + TC-4517).
The conductor had re-run only four of the touched tests. The assertion now checks the painted cut
text exactly, `row.rstrip().endswith("add to: Question bank · Eval harn…")`, and
`tests/test_capture_view.py` gives 155 passed.
