# Validation — incG1, stages in the model, the project form's stage editor and the people email (batch 2026-12-17-batch-03, US-5701)

**Verdict: validated at every planned level.** No BLOCKER or MAJOR from E3 or E5 is open.
**One new finding from the real-app captures is open for a ruling (F-CAP-1, below).**
- E3: 1 BLOCKER and 7 MAJOR, all applied in the design (R-E3-1; the stage is the `Task.stage`
  field, R-E3-2); 3 MINOR to E4 addenda. TC-6341..6353 renumbered to TC-6501..6513 (R-E3-6).
- E4: first mutant pass 56/63. Two survivors were equivalent mutants, rebuilt and KILLED (the
  `ruled` section). The five real survivors (HLR-5702, HLR-5703, HLR-5705, HLR-5710,
  LLR-5701.3) were killed after TC-6507 and TC-6303 were strengthened and three HLR NC lines
  retargeted (the `ruled re-run` section).
- E5: 0 BLOCKER, 2 MAJOR, both done test first: R-E5-1 (TC-6338 and AT-5709 re-baselined to
  the amended HLR-5709/LLR-5709.1: every view but the gantt unchanged, the gantt draws the stage
  gantt for a staged project) and R-E5-2 (an empty stage list disables the four stage fields
  and shows `alt+n adds a stage`; new LLR-5708.5, TC-6514). 5 MINOR go to the backlog (R-E5-9,
  among them the stage editor below the fold at 118×30).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `5f49908` (batch base) + incG1 tests, worktree `g1-test` | 73 failed, 0 passed, 0 collection errors (73 nodes) | `evidence/e4-test-handback.md` |
| E4 implementation | `5f49908` + `models.py`, `modals.py`, `app.py`, `people.py`, worktree `g1-impl` | examples: layer 0 140/140 + 3/3, pilot 111/111 + 15/15 + 2/2; law guards 73 passed; named regressions 166 passed | `evidence/e4-impl-handback.md` |
| E4 GREEN, integrated | `d398544` (worktree `g1-integ`; committed `1eda747`, merged `c7e725e`) | 356 passed (conductor, first run) | `evidence/e4-green-conductor.txt` |
| E4 mutants | scratch copies of `c7e725e` (`g1-mut`), 63 NCs; ruled re-run on `25a757f` + the strengthened tests | first pass 56/63; `ruled` 2/2 (the equivalents rebuilt); `ruled re-run` 5/5 | `evidence/e4-incG1-mutants.txt`, `evidence/e4-mutants-handback.md`, `evidence/e4-survivors.md` |
| E5 review | commit `031421d` (branch `e5-incG1-rev`; the review file is not merged into this tree) | 0 BLOCKER, 2 MAJOR, 5 MINOR | read with `git show 031421d` |
| E5 fixes | worktree `b7-fix`, branch `e5-batch07-fix` (HEAD `774e125` + fixes; committed `d83bcdd`, merged `576981d`) | RED first on the pre-fix tree; the final tests over a copy of HEAD's `taskboard/`: 19 failed, 4 passed (the 4 by design); touched set and law guards 487 passed | `../evidence/e5-fixes.md` |
| captures | real app, `capture_batch7.py`, worktree `b7-val` at `85d68c4` | `P` → `e` on Portal Acme: the stage list (Descubrimiento, Diseño, Integración, Lanzamiento) and Integración's name, dates and `active` state; `p`: the empty list's disabled fields and `alt+n adds a stage`; 196×62 and 194×29 | ../evidence/captures/stage-editor-*.png, stage-editor-empty-*.png (written at this batch end, not yet committed: named outside backticks so trace_check's EVID counts them once they are) |
| batch-end full suite | the batch tree | pending — one run at the batch end | — |

Mutant score: 63/63 (first pass 56/63).

## F-CAP-1 — the stage editor squashes the shipped Team and Linked dates rows (open, for a ruling)

- **What the capture shows.** In the edit form of a project with stages, at 196×62, the Team
  and Linked dates selects show only their top border. Their values (`Board`, `push`) cannot be
  read.
- **Cause.** Both rows are plain `Horizontal`s, which default to `height: 1fr`. The editor's
  rows (label, list of up to 6 rows, name, dates and state) make the form overflow its
  `max-height: 90%`, so the `1fr` rows shrink to 1 cell.
- **Measured, base against HEAD** (the row heights, the same fixture, `git archive` copies under
  `/tmp`, no git state changed):

  | tree | 196×62 edit (4 stages) | 196×62 new | 194×29 edit | 194×29 new |
  |---|---|---|---|---|
  | `5f49908` (base) | 8 | 8 | 1 | 1 |
  | `85d68c4` (HEAD) | **1** | 3 | 1 | 1 |

- **Reading.** At 196×62 it is a regression of this increment. At 194×29 the base squashes
  these rows already.
- **Proposed severity:** MAJOR (two shipped fields become unreadable at the owner's main size).
  Not fixed here: this pass writes evidence only.
- **The capture script prints it on every run** (`FINDING stage-editor …`) and does not
  assert it, so the script keeps passing once it is fixed:
  ```
  FINDING stage-editor 196x62: #f-team's row is 1 cell(s) high, its select shows only its top border
  FINDING stage-editor 196x62: #f-date-links's row is 1 cell(s) high, its select shows only its top border
  FINDING stage-editor 194x29: #f-team's row is 1 cell(s) high, its select shows only its top border
  FINDING stage-editor 194x29: #f-date-links's row is 1 cell(s) high, its select shows only its top border
  ```
- The E4 tester flagged the risk as gap G-5 ("the stage editor's height could disturb shipped
  tests"). No test pins these row heights.

## Not run

- **The full battery is pending.** Per the owner's rule, the segmented runs took only the
  touched suites and the law guards. ONE full battery runs on the batch tree and is recorded at
  the batch end.
- **Windows Terminal:** not run on this Linux host. The delivery of `alt+n`/`alt+x` (sent as
  `ESC n` / `ESC x`) and of the plain `n`/`x` in the list is covered by the pilot tests
  (TC-6335). The real terminal is on the owner's manual checklist.

## Open for the batch end

- F-CAP-1 above.
- From `../evidence/e5-fixes.md`: incG1's graph does not carry LLR-5708.5 (a re-lint is owed),
  and R-E5-2's hint is a literal from the ruling, not an `examples.json` key.
- The E5 review file (`031421d`) is not merged into this tree.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md --base 5f49908 --src taskboard
SLICE  taskboard/entries.py changed since 5f49908 and no requirement file names it
SLICE  taskboard/report_deck.py changed since 5f49908 and no requirement file names it
SLICE  taskboard/report_html.py changed since 5f49908 and no requirement file names it
SLICE  taskboard/strip.py changed since 5f49908 and no requirement file names it
trace_check: 1 US, 72 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
```

The SLICE lines name files of sibling increments: `entries.py` and `strip.py` (incG2),
`report_deck.py` and `report_html.py` (incG4). The run over the four requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 5f49908 --src taskboard
trace_check: 4 US, 249 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
