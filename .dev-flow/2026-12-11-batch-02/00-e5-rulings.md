# E5 rulings — batch 2026-12-11-batch-02

The conductor's (Opus 5.5) rulings on the E5 reviews (MiniMax-M4 via Hermes, one pass each, code and
security lens).

## incD1 (`incD1/e5-review.md`: 0 BLOCKER, 1 MAJOR, 5 MINOR)

- **E5-D1-1 (MAJOR) and the MINOR "a pre-incD1 eight-key undo refuses" → R-E5-1: the kept record's
  URLs.**
  - A record's optional `urls` must be a list of URL strings: each a `valid_url` token, within
    2,000 characters and free of control characters. Anything else drops the record (R-E3-3). An
    unhashable element used to raise in `alt+u`.
  - An eight-key record wrote no URLs. It is a pre-incD1 dump or a filing without a URL, so its
    undo expects no links and keeps the URL lines. The old recompute made every pre-incD1 dump
    unundoable after the upgrade.
  - **Fixing it found a real defect:** the store's `_shape` wrote only the eight keys, so a
    filing's `urls` never reached the disk. The recompute had hidden it. `_shape` now writes the
    optional keys after the eight (`OPTIONAL_KEYS`).
  - Test first: TC-5733 (hostile `urls`) was added, and TC-5727's second half now models a real
    pre-incD1 record. Both were RED before and GREEN after, and so is TC-5727's first half (the
    store).
- **NC-LLR-5505.1 survived the battery** (TC-5722 cannot reach `_paint`). The ruled re-run with
  AT-5501 KILLED it, and the NC line now cites AT-5501.
- **MINOR (the other four):** LLR-5504.2's bracket clause, LLR-5503.3's `img:` lines,
  `entry_for`'s optional key, and the TC-4583 re-baseline. They are accepted as the reviewer
  proposed them, as documentation and backlog. TC-4583 passes as is, because `entry_for` writes
  `urls` only when there is one.

## incD2 (`incD2/e5-review.md`: 0 BLOCKER, 3 MAJOR, 6 MINOR)

- **E5-D2-1 (MAJOR) → R-E5-2: an image that collides in the task's folder is moved under its new
  name.**
  - When `images/<task id>/` already holds the note's image name, the copy takes ` (2)`, ` (3)`…
    (R-E3-7). The pad's copy is removed once the board save succeeds, as the dump moves its images.
  - The appended block keeps no `img:` line for a moved image, as the dump leaves image lines out.
  - The record's `appended.images` holds the destination names, and undo moves each one back to
    the pad's folder under its pad name.
- **E5-D2-2 (MAJOR, security) → R-E5-3: the append obeys the shipped link rule before any write.**
  - If `images/` or `images/<task id>/` is a symlink or a junction, or resolves outside the board's
    folder, the append refuses with the shipped link-refusal notice ending `— nothing filed.`
  - Nothing is created or copied.
- **E5-D2-9 (MAJOR) → R-E5-4: the open-board append saves atomically.** It saves through the same
  atomic path the dump uses. On a failed save the in-memory task is put back as it was, no record
  is written, the copied images are removed, and the shipped write-failure notice shows.
- **MINOR E5-D2-3..8 → accepted as the reviewer proposed (blanket ruling):**
  - undo removes image entries by full path, not by basename;
  - the `single_counts` example is fixed;
  - six rows are re-marked `partial`;
  - I-D2-2 now reads "`task_id` falsy (`""`) for a project option", as the code has it;
  - a lone surrogate in a task title is dropped like a control character;
  - the twin `ID_RE` is kept on purpose (`suggest` imports no taskboard module) and documented.

## incD3 (`incD3/e5-review.md`: 0 BLOCKER, 1 MAJOR, 7 MINOR); mutants all killed

- **E5-D3-1 (MAJOR, a documentation gap) → R-E5-5: the `then →` rows are written back as the pad
  draws them.**
  - With incD2's mixed list, fixture F's waiting note chooses the task first:
    `then → add to: Question bank · Eval harness ▰▰▰`. After `alt+o` it shows the project
    `Eval harness · Client A ▰▰▰`.
  - The requirements, the examples script (now through `suggest_all`) and AT-5521's rows are
    corrected to that. No code changes, and the tests already assert the built rows.
- **MINOR → accepted as the reviewer proposed:**
  - the `YYYY-MM-DD` wording;
  - AT-5524's "no project added" claim;
  - four AT rows re-marked `partial`;
  - the `blocked_before`/TC-4583 notes;
  - I-D3-1 amended for `wait_key`/`wait_since_label`;
  - `examples.json` reproducing `kind`.

  These are documentation. **Backlog:** the first-seen store's writer does not cap at 1,000 keys,
  nor bound a huge waiting pad (`wait_seen`); the reader already reads an over-cap store as empty,
  leniently.

## incD4 (`incD4/e5-review.md`: 0 BLOCKER, 1 MAJOR, 7 MINOR); mutants 38/39, then 39/39

- **E5-D4-1 (MAJOR) → R-E5-6: a project id that is not a string never reaches the paint's project map.**
  - Before the fix, a readable board whose project `id` was a JSON object made `_paint` raise
    `unhashable type` on mount, and the app exited.
  - The fix guards the map with `isinstance(project.id, str)`.
  - Test first: TC-5860 opens the capture view on such a board. RED before the fix, GREEN after.
- **NC-5536.8 survived (a finding) → TC-5850b.** TC-5850's pad held no pen colour, so the guard
  it removes had nothing to blank. TC-5850b puts `!!red!!` on the unencodable pad. The ruled
  re-run kills NC-5536.8; the transcript is appended.
- **E5-D4-2 (MINOR, fixed because it spoofs a filing line) → R-E5-7: the cut applies to the
  project name actually drawn, and the lookup uses the stored text whole.**
  - A board project name holding a newline no longer adds a fake `✓` line.
  - An append naming a project longer than 48 characters keeps that project's colour.
  - Test first: TC-5827c, RED before the fix.
  - LLR-5532.2 reads "the title and the project name drawn".
- **E5-D4-4 (MINOR, fixed):** TC-5827b puts the newline inside the first 48 characters. The
  mutant `_one_line → value[:48]` turns it RED (checked by hand on the tree, restored after).
- **E5-D4-3 (MINOR, fixed):** `examples.json` was recomputed. The only change is
  `upper_colon` `" pay"` → `"pay"`, and the tests stay GREEN.
- **E5-D4-8 (MINOR, fixed):** the E4 record is now present. `e4-deviations.md` and the three
  hand-backs are under `evidence/`.
- **E5-D4-5, E5-D4-6 (coverage marks) → accepted as documentation for the canon fold.**
- **E5-D4-7 → backlog:** a blank stored `title`/`project` draws an empty middle. Only a
  hand-edited store reaches it; the product's own writers never produce one.

## incD5 (`incD5/e5-review.md`: 0 BLOCKER, 1 MAJOR, 3 MINOR); mutants 21/24, then 24/24

- **E5-D5-1 (MAJOR) → R-E5-8: the echo helpers fail on a stray ` · off`.**
  - Both `_assert_echo` helpers tested `expected in row`, so a wrong calendar that added
    ` · off` passed. That is why the three calendar controls survived: NC-5542.3 (countries
    hard-coded), NC-5542.5 (`Team` ignored) and NC-5542.6 (the calendar fixed at the first echo).
  - When the expected line has no ` · off`, the helpers now assert the key line has none either.
  - The ruled re-run kills all three; the transcript is appended. The product was already right.
- **E5-D5-2 (tone sampled on one cell), E5-D5-3 (a non-string project id stringified),
  E5-D5-4 (`interfaces.md` names `task_calendar`) → backlog / documentation.** None changes
  what the owner sees on a board the app writes.
