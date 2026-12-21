# Validation — incR0a, the palette and the legends (batch 2026-12-18-batch-02, US-5901)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI, the owner's manual Windows pass and the batch-end full battery are pending
(below).
- **Scope:** HLR-5901..HLR-5906, 6 HLR + 35 LLR + 6 AT = 47 requirements (41 HLR/LLR for the
  trace). `ctrl+p` is one palette (R-OWN-9-1): every app command from `KEYMAP`, searchable in
  English and the listed Spanish words, accent-blind (R-E3-B9-5); a command chosen where it does
  not apply says where it works; over the capture pad and the Plan only `q` runs (R-E3-B9-2);
  `? ?` opens the same palette; `^p Palette` leads the `?` Global line; `Q` reads New project.
  Files: `keymap.py`, `app.py`, `modals.py`, README `## Keys`.
- **E3:** R0's review (`../incR0/e3-review.md`) held 0 BLOCKER, 8 MAJOR, 12 MINOR. R0a's share is
  3 MAJOR (E3-R0-1 the split, shared with R0b; E3-R0-5; E3-R0-6) and 11 MINOR, all applied
  (`e3-corrections.md`). Rulings: R-E1-B9-1, R-E3-B9-1, R-E3-B9-2, R-E3-B9-5.
- **E4:** GREEN at the R0a+R0b+R1 integration. The law-guard changes were named exactly before
  the code (R-E4-B9-4 `test_english` `words=` exemption, R-E4-B9-5 `test_keymap`, R-E4-B9-6
  `test_markup_census` drops `OptionList`, R-E4-B9-7 the re-baselines); the 11 callers of the
  removed `palette_commands` moved to `palette_rows` (R-E4-B9-8); the E1 audit's off-by-one is
  ruled (R-E4-B9-9). Integrator findings R-E4-B9-I1 (LLR-5851.3's row reads `New project /
  Projects`), I2 (frozen seat snapshots meet `^p`) and I4 (3 new `notify` refusal sites) were
  test-side and accepted. At the R3 integration R0a's palette oracle was re-baselined once for
  `r` in `tests/palette_fixture.py` by R0a's own rules (`../evidence/e4-integ-r3.md` §5).
- **E5:** `../e5-review-r0r1.md`: OK to advance, 0 BLOCKER, 0 MAJOR. R0a's one MINOR, E5-B9-3
  (the palette's screen-key list duplicates `check_action`'s), goes to backlog B9-6. No E5 fix
  touched R0a's files; its suites re-ran GREEN after the E5 fix pass (group g5).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 tester RED on base | `b59f502` + R0a's tests, worktree `r0a-test` (committed `8128290`) | 101 failed (every new test); re-baselined tests 19 failed, 4 passed; law guards on base 6 failed, 53 passed (the guard changes R-E4-B9-4..6 name) | `evidence/e4-tester-red-base.txt`, `evidence/e4-tester-rebaselines.txt`, `evidence/law-guards.txt` |
| E4 tester dry run and unlisted suites | a throwaway mirror of R0a in `/tmp` (not the implementation) | the tests GREEN on the mirror; the unlisted re-baselines found (R-E4-B9-8) | `evidence/e4-tester-dryrun-mirror.txt`, `evidence/e4-tester-unlisted.txt`, `evidence/existing-a-tail.txt`, `evidence/existing-b.txt` |
| E4 tester trace | the same | 41 active requirements, CASE and TEST, 0 gaps | `evidence/e4-tester-trace.txt` |
| E4 implementation | `b59f502` + `keymap.py`, `app.py`, `modals.py` (committed `34e5984`) | the implementer checked the examples and drove the pilot with these scripts; their output is not committed, so the run is read from the integration below | `evidence/check.py`, `evidence/pilot.py`, `evidence/pilot2.py` |
| E4 GREEN, R0a+R0b+R1 integrated | `80296f3` + the integrator's edits (committed `3783606`) | 73 files: 2,924 passed, 7 skipped, 1 failed (AT-4656, pre-existing: same deck sha on base, passes on Windows CI); conductor re-run 1,028 passed, 4 skipped | `../evidence/e4-integ-r0r1.md`, `../evidence/e4-integ-r0r1-runs.txt`, `../evidence/e4-conductor-rerun-r0r1.txt` |
| E4 mutants, first pass | scratch copies of `3783606` | R0a: 35 mutants, 33 killed, 1 survived (LLR-5902.6#q3), 1 n/a (LLR-5903.8) | `../evidence/e4-mutants-b9.md`, `../evidence/e4-mutants-b9.json` |
| E4 mutfix (R-E4-B9-11/12) | branch `e4/mutfix-b9` from `3b80702` (committed `dbcfb91`) | `test_tc_7011_spaces_search_direct` RED with the mutant, GREEN without; re-run KILLED | `../evidence/e4-mutfix-b9.md`, `../evidence/e4-mutants-b9-rerun.json` |
| E5 review | `dbcfb91` (branch `e5/review-b9`) | 0 BLOCKER, 0 MAJOR, 5 MINOR (1 is R0a's); OK to advance | `../e5-review-r0r1.md`, `../00-e5-rulings.md` |
| E5 fix pass (other increments) | worktree `e5fix-b9` at `3fa1ed4` (committed `09a2e4a`) | g5 (`test_palette_seat_*`, the R0b files, FLOW, report): 297 passed, 1 skipped; law guards 103 passed | `../evidence/e5-fixes.md` |
| captures | real app in kitty and SVG, written at this batch end by another worker | the palette at 196×62 and 80×24, the `?` Global line with `^p` | evidence/captures/INDEX.md (written at the batch end; named outside backticks, so trace_check's EVID does not count it until committed) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

**Mutant score: 34/34 applicable killed** (first pass 33/35). LLR-5903.8 is n/a: closing the
palette with `esc` or a click outside is Textual's own `CommandPalette`, so the NC would be an edit
to the library. The ruling's direct `search('   ')` arm alone could not kill LLR-5902.6#q3
(`models._fold` strips the query); the kill is the committed `'  NEW   Project '` arm. **Stale
anchors:** R3a's `PostmortemView` gate (`d744261`) repeats two of R0a's lines in `app.py`, so
LLR-5903.4's and LLR-5906.2's anchors match twice on HEAD (checked with the runner's own anchor
rule). The mutants were not re-run after R3a and E5. Make those anchors unique before any re-run.

## Not run

- **Windows.** CI (`windows-latest`) has not run this branch. Windows Terminal's own palette key
  is `ctrl+shift+p`, so `ctrl+p` should reach the app: reasoned, not observed; it is a row of the
  owner's Windows pass (`00-e3-rulings.md`). Whether herdr (the owner's Linux multiplexer) passes
  `ctrl+p` through was not observed either.
- **The full battery.** Only the touched suites and the law guards ran. One full battery runs at
  the batch end.

## Open for the batch end

- **A-R0a-4, the owner's question:** should a Spanish word not in R-E1-B9-1's list (`buscar`,
  `deshacer`, `bloqueado`, `agregar`, …) also find a command? Until he answers, only the listed
  words do.
- **R-E5-B9-2:** `test_status_line.py` TC-6214, a frozen seat snapshot re-baselined here for `^p`
  (R-E4-B9-I2), misses R3a's `r` row. It is re-baselined in the batch-end corrective pass.
- **Canon fold, done at the batch end** (evidence/batch-end-canon-report.md):
  - R0a's 42 rows are added, and its 7 amended canon rows are rewritten in place: LLR-1603.2,
    LLR-202.2, LLR-5627.4, LLR-5729.9, HLR-5851, LLR-5851.2, and LLR-5851.3, whose README row
    reads `New project / Projects` (R-E4-B9-I1).
  - The mutfix test has its case row, LLR-5902.6/2.
- **Backlog:** B9-6 (E5-B9-3, a simplicity pass).

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/incR0a/01-requirements.md" --base 6c7221d --src taskboard
SLICE  taskboard/__main__.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/boards.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/plan.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/postmortem.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/postmortem_view.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/report_workspace.py changed since 6c7221d and no requirement file names it
trace_check: 1 US, 41 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 6 gap(s)
```

The 6 SLICE lines name files of sibling increments, changed since `6c7221d` and named by their own requirement files. They are not incR0a gaps:
- `__main__.py`: R3b (`postmortem=False` at the CLI, R-E3-B9-22; E5-B9-10);
- `boards.py`: R1 (moves between boards);
- `plan.py`: R2 (`plan.stage_days` public);
- `postmortem.py`: R2;
- `postmortem_view.py`: R3a;
- `report_workspace.py`: R3b.

The run over the six increments' requirement files together, at the batch base:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-02/inc{R0a,R0b,R1,R2,R3a,R3b}/01-requirements.md --base 6c7221d --src taskboard
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

The glob `inc*/01-requirements.md` also matches `incR0/` and `incR3/`, the pointer files of the two E3 splits, which define no requirement and have no `04-validation.md`; so the six files are listed.
