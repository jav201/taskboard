# Validation — incT2, kanban project order (batch 2026-12-17-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 1 BLOCKER and 5 MAJOR, accepted and fixed in the design (R-E3-1); the 7 MINORs went to E4
  as addenda.
- E4: no survivor. Mutants 44/44. incT2's `K`/`J` seats landed under the amended keymap clause
  (R-E4-1); the presentation keeps its own `present_rank`.
- E5: 0 BLOCKER, 0 MAJOR, 5 MINOR (R-E5-4: all MINORs to the backlog, listed in
  `05-batch-end.md`). No code changed.

## Runs

| run | tree / commit | result | evidence |
|---|---|---|---|
| E4 tester hand-back (RED on base) | worktree `t2-test`, `68d2f5a` (base `806b9da`) | layer 0: 12 failed RED; app: 31 failed, 1 passed; README spellings RED (TC-5964) | `evidence/e4-test-handback.md` |
| E4 implementer hand-back | worktree `t2-impl`, `a0441f8` (base `806b9da`) | implementation checks GREEN; `test_keymap` 24 passed; README oracle RED pending the test re-baseline | `evidence/e4-impl-handback.md` |
| E4 GREEN, conductor re-run | worktree `t2-integ`, `b36e96c` (increment base `806b9da`) | 485 passed | `evidence/e4-green-conductor.txt` |
| E4 mutants | worktree `t2-mut`, `4d820c7` (scratch copies, 44 E1 negative controls) | 44 killed, 0 survived | `evidence/e4-incT2-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E5 fixes | worktree `b5-fix`, branch `e5-batch05-fix`, `c601bc8` (base `3e5cfa0`; merged `693a7e8`) | shared E5 fix batch (R-E5-1..3; incT2 had no E5 finding): RED 4 failed → GREEN 4 passed; touched suites + law guards 152 passed | `../evidence/e5-fixes.md` |
| E5 conductor touched suites + law guards | worktree `b5-val`, `693a7e8` | 152 passed in 278.36s (0:04:38) | [e5-green-conductor.txt](../evidence/e5-green-conductor.txt) |
| captures | real app, [capture_batch5.py](../evidence/capture_batch5.py), tree `693a7e8` | 9 scenes at 196×62 and 194×29: project form Tags + in-use label, `K` move up toast/outcome, `#` picker, kanban and gantt `# acme` board marks + tag chip, foreign-row refusal, `↵` opens the row on its board, `R` present view 3 + key line, `%` milestone classes | [captures](../evidence/captures/) (18 PNG + 18 SVG) |
| full battery | — | **pending** (not run) | — |

Mutant score: 44/44.

## Not run

The full battery is **pending**: per the owner's rule (2026-12-17) the whole suite never runs
increment by increment; **one combined run with batch 5 at the batch end**, on the merged tree.
Only the touched suites and law guards ran here.

## trace_check

Command:

```
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md --base 3e5cfa0 --src taskboard
```

Output:

```
SLICE  taskboard/lens.py changed since 3e5cfa0 and no requirement file names it
trace_check: 1 US, 57 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

The EVID gap is gone. The one SLICE line is the sibling incT3 file `taskboard/lens.py` on the
batch base `3e5cfa0`; incT2 names only its own slice and does not own that file.

