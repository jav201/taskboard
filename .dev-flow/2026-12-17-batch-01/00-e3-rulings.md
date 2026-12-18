# E3 rulings — batch 2026-12-17-batch-01 (conductor, Opus 5.5)

Seven MiniMax-M4 reviewers ran in parallel, one per increment. The reviews are in
`inc*/e3-review.md`.

| inc | BLOCKER | MAJOR | MINOR |
|---|---|---|---|
| T1 | 2 | 6 | 6 |
| T2 | 1 | 5 | 7 |
| T3 | 4 | 11 | 7 |
| T4 | 0 | 4 | 7 |

The counts are `grep` counts of the severity words, so a finding that names another one counts
twice.

## R-E3-1. Blanket ruling

- **Every BLOCKER and MAJOR is accepted with the reviewer's proposed fix,** except where a ruling
  below says otherwise.
- **A `design-gap` fix updates both the requirements and the graph.** The proto graph is
  re-linted to `not read=0`.
- **Each MINOR goes to E4 as an addendum.** The correction pass applies a MINOR only when it is a
  text fix to a requirement. The rest are listed in `inc*/e3-corrections.md` § Addenda for E4.

## R-E3-2. incT3, the lens: remove, don't guard (E3-T3-1, -2, -3, -4, -11)

- **Refused in a lens.** These keys refuse in a lens with one exact message. They name a
  board-wide command, or one that mixes boards:
  - `a` (add task), `p` (new project), `P` (projects), `f` (phases), `X` (purge done);
  - `O` (move to another board) and `L` (link, including the gantt link mode), on any row;
  - `K`/`J` (project order), on any row.
- **The message:**
  - `<Verb> works on one board — esc leaves the lens first.`, where `<Verb>` is one fixed word
    per action, listed in the requirement;
  - markup off, title `# <tag>`.
- **Still working on an open-board row:**
  - `e`. The editor's project list, phase list, people and marks come from the OPEN board, never
    from the lens.
  - `[`, `]`, `!`, `b`, `+`, `-`, `m`, `M`, `x`, `t`, `T`.
  - Delete.
  - `u`, which undoes only entries of the open board.
- **After any saved edit in a lens, the lens is composed again.** A row whose project no longer
  carries the tag leaves the lens. The selection moves to the nearest row in the same band, or to
  the first row. A TC pins this.
- **Why:** each of these commands either writes several boards or opens a flow built for one board
  (the board picker, the link picker, the phase editor). Guarding every path multiplies risk, and
  the owner can press `esc` first.

## R-E3-3. incT3/incT4, the `%` head text (E3-T3-6)

- `views.render_marks` hard-codes the `#` in the manager's head. `views.py` is not one of incT3's
  four files.
  - incT3 rebinds the keys (`keymap.py`, `app.py`).
  - incT4 owns `views.py` and changes the head text to `%`. The requirement moves from incT3 to
    incT4, with its old id named.
- The mismatch between the two increments lives inside the batch and is never shipped.

## R-E3-4. Merge order and the other batch

- **incT1 and incT2 build in parallel.** Then incT3 rebases on both, and then incT4 rebases on
  incT3.
- **Cross-batch (batch 6, `2026-12-17-batch-02`):**
  - Batch 6 turns `d` into the when strip, adds `w`/`W`, and makes `a` open the add strip.
  - Whichever batch merges second adds the other batch's new edit keys to the lens refusals.
    `d`, `w` and `W` are allowed on an open-board row, and refused on another board's row.
    `a` is refused in a lens.
  - This is an integration item at the second merge, with its own TC.

## R-E4-1 (integration of incT1 with incT2) — the keymap is not pinned by a scope guard

TC-5928 and TC-5929 asserted a digest of the whole base keymap ("the key list is unchanged").
incT2 adds `K`/`J` legitimately, and incT3 adds `#` → `tag_lens` (I-T3-2), so the digest fails on
the integrated batch.

The requirements over-specified incT1's scope, and the conductor amended them:
- **LLR-5607.3:** no key whose action names tags, except incT3's `tag_lens`.
- **LLR-5608.1:** the frames with tags equal the frames without tags. The keymap clause moved to
  LLR-5607.3.

What changed in the tests:
- The digest assertions and their helper are removed.
- The precise check, that no tags action other than `tag_lens` exists, replaces them.
- The frame-equality assertions are unchanged.
