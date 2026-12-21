# Validation — incR3b, the H section and the «Closed projects» table (batch 2026-12-18-batch-02, US-5907)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. The 21 browser nodes and the Windows TIMING lines run on the CI, the owner's manual
Windows pass and the batch-end full battery are pending (below).
- **Scope:** HLR-5984..HLR-5988, 5 HLR + 24 LLR + 5 AT = 29 requirements after E5 (LLR-5985.7 and
  LLR-5985.8 added).
  - The `H` extraction carries a `postmortem` part; it is null when a caller passes
    `postmortem=False` (LLR-5984.7: two `app.py` call sites and `__main__.py`, R-E3-B9-22).
  - The section's HTML is escaped, and no tag or attribute comes from the data (R-E3-B9-21). It
    has the plan-against-actual chart, the phase bars and the «no data» notes.
  - The all-projects report gets a «Closed projects» table, one row per closed project in the
    board's history, numbers and name only.
  - The workspace page shows the part. «Download this view» keeps no hidden text (R-E3-B9-18).
  - `H` costs at most 0.25 s per closed project.
  - Files: `report_html.py`, `report_workspace.py`, `app.py` (the two call sites), `__main__.py`.
- **E3:** R3's review (`../incR3/e3-review.md`) held 0 BLOCKER, 8 MAJOR, 11 MINOR. R3b's share is
  6 MAJOR (E3-R3-1, -2, -3, -4, -7, -8) and 9 MINOR, all applied (`e3-corrections.md`). Rulings:
  R-E3-B9-17 (R3a lands first), R-E3-B9-18, R-E3-B9-21, R-E3-B9-22.
- **E4:** GREEN at the R3a+R3b integration.
  - R-E4-B9-14, the tester's findings, ruled before the code: no `b`, `em` or `i` tag; the
    chart's form; one paragraph per «no data» note; the failed row's place not pinned.
  - R-E4-B9-15, the implementer's finding: R2 stores the hostile stage name at 80 of its 112
    characters, so TC-7480/4 compares against the engine's stored, escaped name.
  - The integration's R3b fixes were all test-side: TC-7473/1's two boards, TC-7493's CLI lane
    key, TC-7480/4.
- **E5:** `../e5-review-r23.md`: OK to advance, 0 BLOCKER, 0 MAJOR. Fixed test first in the E5
  fix pass:
  - E5-B9-6: the phase bars find the board's first phase by position, never by the name
    «Backlog» (LLR-5985.4's clause stated, case row /6);
  - E5-B9-10, R3b's half: `write_reports` encodes every page before it touches the folder, and
    the CLI exits 1 with its line on a lone surrogate (new LLR-5985.7, LLR-5985.8).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 tester RED on base | `5af6595` + R3b's tests, worktree `r3b-test` (committed `e63a858`) | 63 failed, 21 skipped (the browser nodes); touched shipped suites and law guards 1 failed (TC-3101, the `TOP_KEYS` re-baseline), the rest passed; the lens spies TC-6023 and AT-5628 RED (`TypeError`) until they take `**kw` (R-E3-B9-22); the shipped report tests 2 failed (TC-3101 and `test_keymap`'s README table check), 132 passed, 32 skipped | `evidence/e4-tester-red-base.txt`, `evidence/e4-tester-touched-and-guards.txt`, `evidence/lens-spies.txt`, `evidence/shipped-tests.txt` |
| E4 tester trace | the same | 27 active requirements, CASE and TEST, 0 gaps | `evidence/e4-tester-trace-check.txt` |
| E4 implementation | `report_html.py`, `report_workspace.py`, the call sites (committed `0847494`) | 48/48 oracle checks held; 23 closed rows at 0.003 s per closed project (bound 0.25 s); the hostile extract 0.05 s. The hostile check's two `stage_name` lines did not hold, because R2 stores 80 characters; R-E4-B9-15 rules them | `evidence/check_r3b.out`, `evidence/check_r3b.py`, `evidence/check_hostile_perf.out`, `evidence/check_hostile_perf.py` |
| E4 GREEN, R3a+R3b integrated | `fde9c8e` + the integrator's edits (committed `98a76d0`) | 90 files: final 3,566 passed, 60 skipped, 2 failed (AT-4656 and TC-2409, both failing on `main` 6c7221d); conductor re-run 755 passed, 25 skipped | `../evidence/e4-integ-r3.md`, `../evidence/e4-integ-r3-runs.txt`, `../evidence/e4-integ-r3-red.txt`, `../evidence/e4-conductor-rerun-r3.txt` |
| E4 mutants | scratch copies of `98a76d0` | R3b: 27 rows (22 own mutants, 5 HLR rows that copy an LLR's edit), 23 killed, 1 survived (LLR-5988.1), 3 n/a (LLR-5987.1, .2, .3) | `../evidence/e4-mutants-r3.md`, `../evidence/e4-mutants-r3.json`, `../evidence/e4-mutants-r3-green.txt` |
| E5 review | `98a76d0` (branch `e5/review-r23`) | 0 BLOCKER, 0 MAJOR, 6 MINOR (E5-B9-6 and E5-B9-10 touch R3b); OK to advance | `../e5-review-r23.md`, `../00-e5-rulings.md` |
| E5 fix pass | worktree `e5fix-b9` at `3fa1ed4` (committed `09a2e4a`) | each test RED, then GREEN; g4 (view units, `test_postmortem_report`, `test_postmortem_report_page`) 108 passed, 21 skipped; g5 (`test_report_html`, FLOW, R0) 297 passed, 1 skipped; the shipped report suites 225 passed, 31 skipped, 2 failed (TC-2409, pre-existing; TC-6214, R3a's) | `../evidence/e5-fixes.md` |
| captures | the written report pages, at this batch end, by another worker | the H section and the «Closed projects» table | evidence/captures/INDEX.md (written at the batch end; named outside backticks, so trace_check's EVID does not count it until committed) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

**Mutant score: 23/24 applicable killed by their own selection; 24/24 with LLR-5988.1 recorded as
killed by TC-7477.** LLR-5988.1's timing node does not guard the roadblock cap: with the cap
removed, the extraction took 520.6 ms against a 1,000 ms bound. The cap itself is killed by TC-7477
and the TC-7478 family. LLR-5987.1, .2 and .3 are n/a here: their only killers are browser
nodes, and their mutants are JS edits in `report_workspace.py` that run on the CI. All of R3b's
anchors match on HEAD; the battery was not re-run after the E5 fixes.

## Not run

- **The browser.** Playwright is not installed here. The 21 R3b browser nodes and one
  `test_report_html` node skip, and run on the CI with `TASKBOARD_REQUIRE_BROWSER=1`. That covers
  the section toggle, the chip and «Download this view» in a real page.
- **Windows.**
  - The TIMING of TC-7488 and TC-7489 is read on `windows-latest` (A-R3b-3). A total past 2 s
    sends the shared pass (I-R3-4, declined) back to the conductor.
  - The Windows newline bytes of `write_reports` are kept (`write_text`), reasoned.
- **The full battery.** Only the touched suites and the law guards ran. One full battery runs at
  the batch end.

## Open for the batch end

- **A-R3b-4, the owner's question:** should a search that leaves out no task keep the postmortem
  part in a download? The rule as written drops it.
- **Canon fold, done at the batch end** (evidence/batch-end-canon-report.md):
  - R3b's 30 rows are added.
  - 7 canon rows are amended in place: LLR-3101.1 (`postmortem` joins TC-3101's `TOP_KEYS`),
    LLR-3102.1, HLR-3103, LLR-3103.1, LLR-3104.1, HLR-3102 and LLR-3106.1.
  - The six extra call-site tests under LLR-5984.7 have their case rows, LLR-5984.7/4 to /9
    (R-E4-B9-14).
- **The browser's mutant score** is the CI's: LLR-5987.1..3 stay n/a until the browser nodes
  have run there.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/incR3b/01-requirements.md" --base d6d9681 --src taskboard
SLICE  taskboard/keymap.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/modals.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/views.py changed since d6d9681 and no requirement file names it
trace_check: 1 US, 29 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 3 gap(s)
```

The 3 SLICE lines name files of sibling increments, changed since `d6d9681` and named by their own requirement files. They are not incR3b gaps:
- `keymap.py`: R3a (the `r` row);
- `modals.py`: R3a (`r` on the `P` list);
- `views.py`: no increment: the FLOW view fixes R-E4-B9-16 F2 and E5-B9-9, folded into the canon (R-E5-B9-1); R0b's `views.py` change predates `d6d9681`.

`--base d6d9681` is the conductor's rule for R2 and R3 (`00-e3-rulings.md`): R0a, R0b and R1 were integrated there.

The run over the six increments' requirement files together, at the batch base:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-02/inc{R0a,R0b,R1,R2,R3a,R3b}/01-requirements.md --base 6c7221d --src taskboard
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

The glob `inc*/01-requirements.md` also matches `incR0/` and `incR3/`, the pointer files of the two E3 splits, which define no requirement and have no `04-validation.md`; so the six files are listed.
