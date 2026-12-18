# E3 rulings — batch 2026-12-17-batch-02 (conductor, Opus 5.5)

Three MiniMax-M4 reviewers ran in parallel, one per increment. The reviews are in
`inc*/e3-review.md`.

| inc | BLOCKER | MAJOR | MINOR |
|---|---|---|---|
| S1 | 2 | 7 | 5 |
| S2 | 1 | 7 | 9 |
| S3 | 1 | 5 | 8 |

The counts are `grep` counts of the severity words.

## R-E3-1. Blanket ruling

- **Every BLOCKER and MAJOR is accepted with the reviewer's proposed fix,** except where a ruling
  below says otherwise.
- **A `design-gap` fix updates both the requirements and the graph.** The proto graph is
  re-linted to `not read=0`.
- **Each MINOR goes to E4 as an addendum.** The correction pass applies a MINOR only when it is a
  text fix to a requirement. The rest are listed in `inc*/e3-corrections.md` § Addenda for E4.

## R-E3-2. One strip widget (E3-S2-1, E3-S2-2)

- incS2 extends incS1's strip widget and input (`WhenStrip`/`WhenStripInput`, under whatever name
  incS1's graph pins). It never defines a second widget.
- The cleaning (`clean_line`, `STRIP_MAX_CHARS`) lives in the input subclass. It covers typed
  text, `ctrl+v` and `events.Paste`.
- incS1 owns that input, so the paste override is incS1's (E3-S1-1 and R-E2-1). incS2 only relies
  on it.

## R-E3-3. Order and seats (E3-S3-1, E3-S1-5, E3-S3-5)

- **Build order:** incS1 first. Then incS2 and incS3 build in parallel, each rebased on incS1.
- **The outcome seat:**
  - incS1's one seat, `_outcome(text, undo=True)`, receives the message WITHOUT ` · u undo`;
    `undo` adds it.
  - incS3 replaces `_outcome`'s body with `say_outcome`.
  - incS2 calls `_outcome` only.
- **Key-bar snapshots** in incS3 (and incS2) are taken on the tree after incS1, not on the
  batch's base.

## R-E3-4. The other batch (batch 5, `2026-12-17-batch-01`)

- Batch 5's lens refuses edit keys on another board's row.
- Whichever batch merges second adds `d`, `w` and `W` to the lens refusals on another board's
  row, and refuses `a` in a lens. This is an integration item at the second merge, with its own TC.
