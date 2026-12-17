# E5 rulings — batch 2026-12-17-batch-01 (conductor, Opus 5.5)

Four MiniMax-M4 reviewers ran in parallel on the integrated batch. The reviews are in
`inc*/e5-review.md`.

| inc | BLOCKER | MAJOR | MINOR |
|---|---|---|---|
| T1 | 0 | 0 | 8 |
| T2 | 0 | 0 | 5 |
| T3 | 1 | 1 | 3 |
| T4 | 0 | 1 | 6 |

## Mutants

| inc | killed | after |
|---|---|---|
| T1 | 44/44 | two strengthened tests (TC-5910, TC-5919) |
| T2 | 44/44 | |
| T3 | 54/54 | one strengthened test (TC-5983) |
| T4 | 50/50 | |

## R-E5-1. `L` in a lens, by any path (E5-T3-1, BLOCKER)

The lens refuses `L` at every entry, `TaskDetails`' own `L` included:
- the link picker,
- the gantt link mode,
- any other route to them.

The message is R-E3-2's.

**Defence in depth:** the link write refuses a predecessor id that is not a task of the OPEN board.
A foreign `<entry id>:` id can never reach the open board's file.

**Tests first:**
- `L` from the details modal in a lens: the board file is unchanged and the refusal is shown.
- The writer refuses a foreign id.

## R-E5-2. `I`, templates (E5-T3-2)

`I` joins R-E3-2's refused keys in a lens: `Templates works on one board — esc leaves the lens first.`
The fix is test first.

## R-E5-3. Presentation curation in a lens (E5-T4-1)

In a presentation opened on a lens, these keys refuse with the lens message:
- hide (`space`);
- show all (`a`);
- the hidden picker (`u`);
- reorder (`K`, `J`, `shift+↑↓`).

The presentation of a lens is read-only curation, so nothing writes `show_in_present` or
`present_rank` there. The views and `x` export still work.

**Why:** remove, don't guard. R-E3-2 holds again.

The fix is test first.

## R-E5-4. MINOR findings

Every MINOR goes to the backlog, listed in `05-batch-end.md`.

## Test scope (the owner, 2026-12-17)

- Only the touched suites and the law guards run.
- The full battery runs once, after batches 5 and 6 are done, on a merged tree.
