# Validation — incT1, tags on projects (batch 2026-12-17-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 2 BLOCKER and 6 MAJOR, accepted and fixed in the design (R-E3-1); the 6 MINORs went to E4
  as addenda.
- E4: R-E4-1 — incT1's scope guards stop pinning the whole keymap (incT2 adds `K`/`J`, incT3 adds
  `#` → `tag_lens`). Mutants 42/44 first; the two survivors were ruled and killed by strengthened
  TC-5910 and TC-5919 → 44/44.
- E5: 0 BLOCKER, 0 MAJOR, 8 MINOR (R-E5-4: all MINORs to the backlog, listed in
  `05-batch-end.md`). No code changed.

## Runs

| run | tree / commit | result | evidence |
|---|---|---|---|
| E4 tester hand-back (RED on base) | worktree `t1-test`, `622c390` (base `806b9da`) | 63 nodes collect; 55 fail RED (19 layer 0, 36 app), 8 shipped pins pass | `evidence/e4-test-handback.md` |
| E4 implementer hand-back | worktree `t1-impl`, `af40a8a` (base `806b9da`) | examples and checks GREEN; 90 selected regression tests passed | `evidence/e4-impl-handback.md` |
| E4 GREEN, conductor re-run | worktree `t1-integ`, `2f57381` (increment base `806b9da`) | 224 passed | `evidence/e4-green-conductor.txt` |
| E4 mutants | worktree `t1-mut`, `6a9e838` (scratch copies, 44 E1 negative controls) | 42 killed, 2 survived (`LLR-5603.3`, `LLR-5605.1`) | `evidence/e4-incT1-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E4 ruled re-run | worktree `t1-surv`, `d25586d` | the 2 survivors killed after strengthened TC-5910/TC-5919; 44/44 | `evidence/e4-survivors.md`, end of `evidence/e4-incT1-mutants.txt` |
| E5 fixes | worktree `b5-fix`, branch `e5-batch05-fix`, `c601bc8` (base `3e5cfa0`; merged `693a7e8`) | R-E5-1..3 test first: shared RED 4 failed → GREEN 4 passed; touched suites + law guards 152 passed | `../evidence/e5-fixes.md` |
| E5 conductor touched suites + law guards | worktree `b5-val`, `693a7e8` | 152 passed in 278.36s (0:04:38) | [e5-green-conductor.txt](../evidence/e5-green-conductor.txt) |
| captures | real app, [capture_batch5.py](../evidence/capture_batch5.py), tree `693a7e8` | 9 scenes at 196×62 and 194×29: project form Tags + in-use label, `K` move up toast/outcome, `#` picker, kanban and gantt `# acme` board marks + tag chip, foreign-row refusal, `↵` opens the row on its board, `R` present view 3 + key line, `%` milestone classes | [captures](../evidence/captures/) (18 PNG + 18 SVG) |
| full battery | — | **pending** (not run) | — |

Mutant score: 44/44 (first pass 42/44; two survivors ruled and killed, no equivalent mutants).

## Not run

The full battery is **pending**: per the owner's rule (2026-12-17) the whole suite never runs
increment by increment; **one combined run with batch 5 at the batch end**, on the merged tree.
Only the touched suites and law guards ran here.

## trace_check

Command:

```
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md --base 3e5cfa0 --src taskboard
```

Output:

```
SLICE  taskboard/lens.py changed since 3e5cfa0 and no requirement file names it
trace_check: 1 US, 47 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

The EVID gap is gone. The one SLICE line is the sibling incT3 file `taskboard/lens.py` on the
batch base `3e5cfa0`; incT1 names only its own slice and does not own that file.

