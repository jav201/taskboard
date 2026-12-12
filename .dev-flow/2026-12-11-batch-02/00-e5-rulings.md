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
