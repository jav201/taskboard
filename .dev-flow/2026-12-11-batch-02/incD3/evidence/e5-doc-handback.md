Done. Documentation-only pass; `taskboard/` and `tests/` untouched (0 changed paths), no git state touched beyond reading.

Proof

    $ git diff --stat
     .dev-flow/2026-12-11-batch-02/00-e5-rulings.md     |  21 ++++
     .../2026-12-11-batch-02/incD3/01-requirements.md   | 123 ++++++++++++++-------
     .../2026-12-11-batch-02/incD3/02-test-cases-D3.md  |  83 ++++++++++----
     .../incD3/examples/compute_examples.py             |  59 +++++++---
     .../incD3/examples/examples.json                   |  48 ++++++--
     .../2026-12-11-batch-02/incD3/graph-proto-D3.cw.md |  30 ++---
     .../2026-12-11-batch-02/interfaces.md              |  29 +++--
     7 files changed, 286 insertions(+), 107 deletions(-)

(`00-e5-rulings.md` was already modified by the conductor before this pass — the incD3 ruling section; I did not edit it. New, untracked: `incD3/evidence/e5-incD3-examples-rerun.txt`. `incD3/e5-review.md` was already untracked.)

Findings

- E5-D3-1 (R-E5-5): `compute_examples.py` now scores fixture F through `suggest_all`; `then_row` carries `count`, `kinds`, `options`, `hit`, `cursor`, `other`, `next`, `wrap` and `scores.n1_wait` the same three destinations; LLR-5523.3/.6/.7, AT-5521 and the graph's `rail_rows` examples were rewritten to the rows the pad draws at 48 cells (`   then → add to: Question bank · Eval harness …`, `▌  then → add to: Question bank · Eval harness …`, `   then → Eval harness · Client A ▰▰▰`, `   then → add to: Steering Committee…` — `   then → add to: Steering committee · Pilot ro…` for `next`), re-run from the repo root and saved.
- E5-D3-2: LLR-5524.7 now states the real rule (`isinstance(value, str)` then `date.fromisoformat`, which also takes `20261128` and `2026-W48-6`), threshold 4/4 dropped + 3/3 kept from the new `date_forms`, plus two `partial` LLR rows and a test-doc gap saying no test drives those two forms (strict form left as backlog).
- E5-D3-3: AT-5524's "no project was added" clause dropped (all three `filing` notes score `+ new project`); AT-5524/1 re-marked `partial` with the reason named.
- E5-D3-4: AT-5521/1, AT-5522/1, AT-5523/1 and AT-5525/1 re-marked `partial`, each with the missed alternative and its owning TC; HLR-5523/1 set to `partial` so the two tables agree.
- E5-D3-5: §6 unit 14 is now the conditional (`blocked_before` only when `wait_of(note)` is not None, in `DUMPED` order); the test doc replaces the TC-4583 claim with the fact that incD2 re-baselined it at `c7ecc56` for `kind` (nine keys, verified by `git show`), and states the written order.
- E5-D3-6: `interfaces.md` I-D3-1 amended — `wait_of` returns the cleaned line, `wait_key(text) -> str | None` is the one builder, `wait_since_label(first_seen, today) -> str`; requirements §8 no longer calls them a proposal.
- E5-D3-7: `examples.json` regenerated (idempotent — same sha256 on two runs), `undo_entry` now includes incD2's `"kind": "dump"`; test doc records that the file predated `kind` and that TC-5813 does not pin it.
- E5-D3-8: the cap is documented as read-side only in LLR-5524.8, I-D3-2, the graph (`_parse`, `write_pad`, `Inbox.wait_seen`), with the writer's bounds recorded as backlog in requirements §9 and the test doc.

Verified: the examples script exits 0 with its mixed-list assertions; `pytest tests/test_capture_wait.py tests/test_capture_wait_app.py -q` → 51 passed (30.62s, HOME a throwaway folder) against the regenerated `examples.json`, and every quoted row matches the file byte-for-byte.
