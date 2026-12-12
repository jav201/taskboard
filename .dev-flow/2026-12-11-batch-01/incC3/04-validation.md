# Validation — incC3, a country per step (batch 2026-12-11-batch-01)

**Verdict: validated, with one deviation from the approved mock for the owner to rule.** No
BLOCKER or MAJOR is open.
- E3: 1 MAJOR, fixed in the design.
- E5: 1 BLOCKER and 3 MAJOR, fixed test first.
- The full suite then showed that the BLOCKER's first fix broke another shipped rule at 80x24.
  R-E5-6 settled it.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `bb3a9e5` + the incC3 tests | 24 failed for their reason, 2 passed, 5 skipped | `evidence/e4-tester-handback.md` |
| E4 GREEN, integrated | `f022d5e`: incC3, incC1, incC2, cascade, gantt, dialogs, law guards | 660 passed, 2 skipped | `evidence/green-integrated.txt` |
| E4 mutants | scratch copies of `f022d5e`, 27 E1 negative controls | 26 killed, 1 survived (NC-5425.5 = E5-C3-3); after the E5 fix, ruled re-run KILLED | `evidence/e4-incC3-mutants.txt` |
| E5 fix RED → GREEN | the pre-fix `modals.py`/`views.py` in a scratch copy, then `b091107` | RED 27; GREEN 563 passed, 2 pre-existing (AT-2601) | the fix hand-back, `steps.log` |
| full suite after the E5 fix | `121fbac` | 4670 passed, 7 failed: 5 pre-existing, plus TC-1605 and TC-4290 (the title was 13 cells at 80x24) | `evidence/full-suite-after-e5.txt` |
| R-E5-6 RED → GREEN | `acaeca9` | TC-5629 and the 80x24 tab walk RED, then the dialog suites 230 passed, 2 pre-existing | `steps.log` |
| captures | real app, `../evidence/capture_batch3.py` | the gantt with the code slot (`DE QA pass`, `IN Build API`; the project default IN on Data platform); the task dialog with `Team` in the title row at 196x62 and hidden at 80x24 | `../evidence/captures/gantt-countries-*.png`, `task-dialog-team-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/batch-end-full-suite.txt` |

Mutant score: 27/27, after the ruled re-run.

## Reviews

- **E3** (DeepSeek v4 Pro, `e3-review.md`): 0 BLOCKER, 1 MAJOR, 5 MINOR.
  - R-E3-7: `ProjectModal` gets its hint from its caller (`calendar_names`).
  - R-E3-8..10: `effective_country`, the calendar year seam, and "drawn" before windowing.
- **E4 integration** (`e4-deviations.md`):
  - R-E4-4: the slot goes after the row's indent (`  IN Alpha`), as in P2-A.
  - AT-5423's background helper could never match (`rgb(…)` against a hex), and it was fixed to
    compare the painted colour.
- **E5** (MiniMax-M4 after DeepSeek ran out of credit, `e5-review.md`): 1 BLOCKER, 3 MAJOR,
  5 MINOR.
  - **E5-C3-1 (BLOCKER), confirmed:** the `Team` select and its hint broke the task dialog's chip
    row and tab order. 18 tests that pass on `bb3a9e5` failed. The conductor's integration run
    had left `test_edit_window.py` out.
    - R-E5-3 moved `Team` to the title row and its hint into the first option (`Default (India)`,
      `Default (board)`).
    - R-E5-6 hides it below 96 columns, where the title row cannot hold it and keep the title's
      20 cells (TC-1605).
  - **E5-C3-2 (MAJOR) → R-E5-4:** the slot decision reads every task, folded or not.
  - **E5-C3-3 (MAJOR):** TC-5645 can now fail (NC-5425.5 killed).
  - **E5-C3-4 (MAJOR):** TC-5615 tells the project branch from the board.
  - MINOR: E5-C3-5 and E5-C3-8/9 were fixed in the tests and documents; E5-C3-6 (undo does not
    restore a country) went to the backlog; E5-C3-7 was accepted at E4.
- **Deviation from the approved mock (`MOCK_B6_DIALOG`), for the owner.** The mock drew `Team` on
  a row of its own with a hint label. The shipped 80x24 rules (10 note rows, a 20-cell title) leave
  no room for that.
  - `Team` sits in the title row from 96 columns on, and is hidden below.
  - The hint lives in its first option.
  - The project dialog keeps the mock's row and hint.

## Not run

- A PNG of a real terminal window. The captures are headless SVG through rsvg-convert.
- A Windows run. The owner asked for Windows first on the capture pad's clipboard path. This
  increment has no platform-specific code.

## Incident during E5

The incC3 E5 reviewer (MiniMax-M4) ran app checks outside pytest. The conductor's E5 brief had not
required a temporary HOME. The operator's `~/.taskboard/open` presence folder changed at 16:07; it
is empty, and nothing else in `~/.taskboard` changed. Every later brief requires the temporary HOME
(`steps.log`).

## trace_check

Run jointly with incC1 and incC2. The final run is pasted in `../05-batch-end.md`.
