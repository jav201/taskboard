# Validation — incT4, the lens drawn and presented (batch 2026-12-17-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 0 BLOCKER and 4 MAJOR, accepted and fixed in the design (R-E3-1); the 7 MINORs went to E4
  as addenda. R-E3-3 gives incT4 the `% Milestone classes` head (LLR-5639.4).
- E4: no survivor. Mutants 50/50. AT-4656's oracle change was reverted (passes on Windows CI).
- E5: 0 BLOCKER, 1 MAJOR (E5-T4-1, presentation curation writes on a lens), fixed test first
  under R-E5-3: in a presentation opened on a lens `space`, `a`, `u` and `K`/`J`/`shift+↑↓`
  refuse with the lens message; 6 MINORs (E5-T4-2..7) to the backlog under R-E5-4, listed in
  `05-batch-end.md`.

## Runs

| run | tree / commit | result | evidence |
|---|---|---|---|
| E4 tester hand-back (RED on base) | worktree `t4-test`, `cb354e4` (increment base `91bf6b4`) | 46 nodes collect; 27/35 layer 0 and 8/11 app RED; 11 shipped behaviour pins pass | `evidence/e4-test-handback.md` |
| E4 implementer hand-back | worktree `t4-impl`, `eb381d8` (increment base `91bf6b4`) | checks GREEN (238 checks, 0 fails); 297 + 117 + 45 passed on the touched/regression suites; stale TC-2606 `#` expectation flagged for the test owner | `evidence/e4-impl-handback.md` |
| E4 GREEN, conductor re-run | worktree `t4-integ`, `ae7eb25` (increment base `91bf6b4`) | 509 passed; AT-4656 oracle change reverted (passes on Windows CI) | `evidence/e4-green-conductor.txt` |
| E4 mutants | worktree `t4-mut`, `b2d3fcf` (scratch copies, 50 E4 negative controls) | 50 killed, 0 survived | `evidence/e4-incT4-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E5 fixes | worktree `b5-fix`, branch `e5-batch05-fix`, `c601bc8` (base `3e5cfa0`; merged `693a7e8`) | R-E5-3 presentation curation read-only in a lens test first: shared RED 4 failed → GREEN 4 passed; touched suites + law guards 152 passed | `../evidence/e5-fixes.md` |
| E5 conductor touched suites + law guards | worktree `b5-val`, `693a7e8` | 152 passed in 278.36s (0:04:38) | [e5-green-conductor.txt](../evidence/e5-green-conductor.txt) |
| captures | real app, [capture_batch5.py](../evidence/capture_batch5.py), tree `693a7e8` | 9 scenes at 196×62 and 194×29: project form Tags + in-use label, `K` move up toast/outcome, `#` picker, kanban and gantt `# acme` board marks + tag chip, foreign-row refusal, `↵` opens the row on its board, `R` present view 3 + key line, `%` milestone classes | [captures](../evidence/captures/) (18 PNG + 18 SVG) |
| full battery | — | **pending** (not run) | — |

Mutant score: 50/50.

## Not run

The full battery is **pending**: per the owner's rule (2026-12-17) the whole suite never runs
increment by increment; **one combined run with batch 5 at the batch end**, on the merged tree.
Only the touched suites and law guards ran here.

## trace_check

Command:

```
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT4/01-requirements.md --base 3e5cfa0 --src taskboard
```

Output:

```
trace_check: 2 US, 60 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
