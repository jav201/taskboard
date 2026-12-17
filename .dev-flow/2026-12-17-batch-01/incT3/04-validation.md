# Validation — incT3, the lens across boards (batch 2026-12-17-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 4 BLOCKER and 11 MAJOR, accepted and fixed in the design (R-E3-1); the 7 MINORs went to E4
  as addenda. R-E3-2 refuses board-wide keys in a lens (`a`, `p`, `P`, `f`, `X`, `O`, `L`,
  `K`/`J`) with one exact message; R-E3-3 moves the `%` head text to incT4.
- E4: mutants 53/54 first; the survivor `LLR-5621.3_NC_every-board-last` [TC-5983] was ruled in
  `evidence/e4-survivors.md` and killed by a strengthened painted-order check → 54/54.
- E5: 1 BLOCKER (E5-T3-1, `L` in a lens by any path, `TaskDetails` included) and 1 MAJOR
  (E5-T3-2, `I` templates refused in a lens), both fixed test first under R-E5-1/R-E5-2;
  3 MINORs (E5-T3-3..5) to the backlog under R-E5-4, listed in `05-batch-end.md`.

## Runs

| run | tree / commit | result | evidence |
|---|---|---|---|
| E4 tester hand-back (RED on base) | worktree `t3-test`, `9a02d9a` (increment base `444cefe`) | 63 new nodes collect; 18 layer 0 + 45 app fail RED | `evidence/e4-test-handback.md` |
| E4 implementer hand-back | worktree `t3-impl`, `1a76939` (increment base `444cefe`) | checks and markup census GREEN (`test_markup_census` 6 passed); `#`/`%` seat checks held | `evidence/e4-impl-handback.md` |
| E4 GREEN, conductor re-run | worktree `t3-integ`, `bca2c3a` (increment base `444cefe`) | 332 passed | `evidence/e4-green-conductor.txt` |
| E4 mutants | worktree `t3-mut`, `2ef4d98` (scratch copies, 54 E1 negative controls) | 53 killed, 1 survived (`LLR-5621.3_NC_every-board-last`) | `evidence/e4-incT3-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E4 ruled re-run | worktree `t3-surv`, `dc85785` | survivor killed after strengthening TC-5983's painted-order check; 54/54 | `evidence/e4-survivors.md`, end of `evidence/e4-incT3-mutants.txt` |
| E5 fixes | worktree `b5-fix`, branch `e5-batch05-fix`, `c601bc8` (base `3e5cfa0`; merged `693a7e8`) | R-E5-1 (`L` by any path + link-writer foreign-id guard) and R-E5-2 (`I` refused in a lens) test first: shared RED 4 failed → GREEN 4 passed; touched suites + law guards 152 passed | `../evidence/e5-fixes.md` |
| E5 conductor touched suites + law guards | worktree `b5-val`, `693a7e8` | 152 passed in 278.36s (0:04:38) | [e5-green-conductor.txt](../evidence/e5-green-conductor.txt) |
| captures | real app, [capture_batch5.py](../evidence/capture_batch5.py), tree `693a7e8` | 9 scenes at 196×62 and 194×29: project form Tags + in-use label, `K` move up toast/outcome, `#` picker, kanban and gantt `# acme` board marks + tag chip, foreign-row refusal, `↵` opens the row on its board, `R` present view 3 + key line, `%` milestone classes | [captures](../evidence/captures/) (18 PNG + 18 SVG) |
| full battery | — | **pending** (not run) | — |

Mutant score: 54/54 (first pass 53/54; one survivor ruled and killed).

## Not run

The full battery is **pending**: per the owner's rule (2026-12-17) the whole suite never runs
increment by increment; **one combined run with batch 5 at the batch end**, on the merged tree.
Only the touched suites and law guards ran here.

## trace_check

Command:

```
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md --base 3e5cfa0 --src taskboard
```

Output:

```
trace_check: 1 US, 56 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
