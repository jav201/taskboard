# Batch end — 2026-12-11-batch-02 (variant A, batch 4: the capture pad, round 2)

**Status: closed; the owner approved push and merge to main (2026-12-17).** Branch
`feat/ux-a-batch4-pad`.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incD1 | images and URLs in the pad, Windows first | 1 B, 5 M, 7 m | 0 B, 1 M (fixed test first), 5 m; batch end R-BE-5 | 32/32 | `incD1/04-validation.md` |
| incD2 | send a note to an existing task (mixed list, option A) | 1 B, 11 M, 10 m | 0 B, 3 M (fixed test first), 6 m | 30/30 | `incD2/04-validation.md` |
| incD3 | waiting notes with `alt+w` (option B) | 1 B, 4 M, 7 m | 0 B, 1 M (documentation), 7 m | 34/34 | `incD3/04-validation.md` |
| incD4 | the recent block and the visual pass | 0 B, 8 M, 11 m | 0 B, 1 M (fixed test first), 7 m (2 fixed) | 39/39 | `incD4/04-validation.md` |
| incD5 | the typed-date echo in the dialogs' key line (calendar incC4) | 2 B, 1 M, 5 m | 0 B, 1 M (fixed test first), 3 m | 24/24 | `incD5/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR. Mutants: 159/159 after the ruled re-runs (incD1 NC-5505.1,
incD2 NC-5513.8, incD4 NC-5536.8, incD5 NC-5542.3/.5/.6). Each first pass is kept in its transcript.

Models:
- Opus 5.5 ruled E1, E3 and E5, integrated, wrote the E5 fixes of incD4/incD5 and R-BE-5, and
  reviewed every draft.
- MiniMax-M4 (Hermes) drafted the requirements and graphs, built, tested, reviewed, ran mutants,
  corrected documentation, classified the incD2/incD4 integration failures, and drafted the canon.
  DeepSeek has no credit and was not recharged.

## Full suite

- `evidence/full-suite-batch-end.txt`, on `b659e30` (all five increments with their E5 fixes):
  4899 passed, 5 failed, 39 skipped.
- `evidence/full-suite-final.txt`, on `dafbe42` (adds the canon and R-BE-5): **4900 passed, 5 failed,
  39 skipped**.

The five failures are the pre-existing ones: TC-2409, AT-2601 ×2, `test_precommit_gate` (the git
hook is unset locally) and AT-4656.

## Corrective pass

**R-BE-5 (`evidence/batch-end-fixes.md`):** the batch-end captures showed that a long note title
pushed `↗ N links` and `▣ N` past the rail's cut. The title is now cut instead.
- Requirement: LLR-5505.5.
- Test: TC-5734, RED on `b659e30`, then GREEN.

## E2 extraction

`evidence/batch-end-e2-extraction.md`: `marks=67 graph_nodes=76 findings=52 parse_failures=0`.
- R-BE-1: nine nodes have no mark. Five are not functions; four sit in the wrong container in
  incD1 G3's graph.
- R-BE-2: signatures that predate the batch.
- R-BE-3: notation differences.

No behaviour drift.

## Canon fold

`evidence/batch-end-canon-report.md` (drafted by MiniMax-M4, reviewed by the conductor):
- 197 rows added, including LLR-5505.5.
- 24 rows amended, among them the pad's suggestions, filing, undo, store keys, key rows and the
  dialogs' key line (HLR-2407).
- 4 superseded: LLR-4401.9 (the head text), LLR-4405.13 (`✓ dumped`), and LLR-4403.18/.19 (the
  loose note's reason lines).

## What the owner must know

- **`add to: <task>` comes first** when a note matches an existing task. `alt+d` appends; `alt+o`
  reaches the project.
- **The echo sits in the dialog's key line** (R-E1-48), not under the field as in the round-2 mock.
  The task dialog's date fields have no border to hold it at 80x24.
- **Windows:** tests fake each platform, as the owner chose. The review page carries a five-step
  manual checklist.
- **Incidents:** none touched the operator's home this batch. Every brief required a temporary
  HOME, and the real `~/.taskboard` was checked after the review and mutant runs (no file newer
  than the commission).

## Backlog

- E5-D3: the first-seen store's writer has no 1,000-key cap.
- E5-D4-7: a blank stored title or project.
- E5-D5-2/3/4: test sampling, a stringified id, an interface note.
- The owner's next batch (in PLAN-A): tags across boards to filter the kanban, gantt and report;
  the kanban's project order.

## trace_check

`evidence/batch-end-trace-check.txt`:

```
trace_check: 5 US, 197 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Owner decision

`evidence/owner-verdict.json`. The owner did not export `review.html`'s form. He gave this batch's
decision in item 6 of the next round's form (`prototypes/tags/round.html`, round
`2026-12-17-tags-round-1`), after the message «continue with the next batch»:
- **Push and merge: push the branch and merge to main.**
- **Owner note, verbatim:** «Recuerda que la prioridad por ahora es windows.»
- **Not answered one by one:** incD1-incD5, `add to:` first, and the echo in the key line. They
  are taken as accepted with the batch, because the push and merge were approved.
- **Windows manual checklist** (`review.html`, 6 steps): **not run yet.** It is still owed on his
  Windows machine.
