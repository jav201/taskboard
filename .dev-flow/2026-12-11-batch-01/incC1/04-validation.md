# Validation — incC1, the calendar section in Setup (batch 2026-12-11-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 3 MAJOR, fixed in the design (R-E3-1..5).
- E5: the review found no MAJOR. The conductor's captures found one, R-E5-5, fixed test first.
- Four E5 MINOR findings: one re-marked, three to the backlog.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `32062a1` + the incC1 tests | every new test RED for its reason (the tester's transcript) | `evidence/e4-tester-handback.md` |
| E4 GREEN, integrated | `ad5057d`: incC1 tests, Setup tests, law guards, the batch-2 calendar suites | 227 passed | `evidence/green-integrated.txt` |
| E4 mutants | scratch copies of `ad5057d`, 31 E1 negative controls | 30 killed, 1 survived (NC-5407.5, a substring check); TC-5535 strengthened; ruled re-run KILLED | `evidence/e4-incC1-mutants.txt` |
| E5 R-E5-5 RED | the final tests over `views.py` from `29cf18e^` | TC-5538 and AT-5406 RED | `evidence/e5-R-E5-5-red.txt` |
| E5 R-E5-5 GREEN | `487a836`: the Setup suites | 178 passed | `steps.log` |
| captures | real app, `../evidence/capture_batch3.py`, 196x62 and 118x30 | the calendar section; the 194x29 probe found R-E5-5 | `../evidence/captures/setup-calendar-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/batch-end-full-suite.txt` |

Mutant score: 31/31, after the ruled re-run.

## Reviews

- **E3** (DeepSeek v4 Pro, `e3-review.md`): 0 BLOCKER, 3 MAJOR, 6 MINOR.
  - The corrector's first pass reported these rulings as applied but wrote nothing. The conductor
    found it from the diff, and a second pass applied them with a pasted diff (`steps.log`).
  - Rulings in `../00-e3-rulings.md` (R-E3-1..5).
- **E4 integration** (`e4-deviations.md`):
  - three implementer deviations were accepted;
  - one was reverted to the graph (`_on_setup_date_added(value, group=None)`);
  - five test defects were fixed without weakening an assertion.
- **E5** (DeepSeek v4 Pro, `e5-review.md`): 0 BLOCKER, 0 MAJOR, 4 MINOR.
  - E5-C1-2: TC-5520 re-marked `partial`.
  - E5-C1-1, E5-C1-3, E5-C1-4: backlog. These are a date that is both added and dropped in a
    hand-edited file, the dropped dates' holiday window, and the 10-entry bound on `countries`.
- **R-E5-5** (the conductor, from the captures, MAJOR): at the owner's half-split size, 194x29,
  Setup cut off the calendar section's lower rows. The view now follows its cursor
  (HLR-5409, LLR-5409.1).
  - TC-5538 and AT-5406 were RED before the fix and GREEN after.
  - AT-5406 first passed on the pre-fix code, because its board fitted the screen. Its fixture
    was made taller until it could fail.

## Not run

- A PNG of a real terminal window. The captures are the headless app's SVG through rsvg-convert,
  at the owner's sizes. No kitty or Windows Terminal window was shot.
- A manual walk with a person at the keyboard.

## trace_check

Run jointly with incC2 and incC3, which are merged into the same tree:

```
trace_check: 3 US, 102 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
```

The gaps were the three missing `04-validation.md` files and `taskboard.tcss` (R-E5-6, incC3). The
final run is pasted in `../05-batch-end.md`.
