# Validation — incG2, the entry log on `E` (batch 2026-12-17-batch-03, US-5702)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 2 BLOCKER and 6 MAJOR, all applied in the design (R-E3-1). The stage is the `Task.stage`
  field, which `t:` also writes (R-E3-2). The entry lands on incG3's one selection `stage_sel`
  (R-E3-3). 13 MINOR to E4 addenda.
- E4: first mutant pass 43/45, both survivors ruled (R-E4-1):
  - **F-1 (HLR-5713).** The one-strip guard is killed by the new TC-6349 node, which calls
    `action_entry_strip()` twice and asserts one strip.
  - **F-2 (LLR-5711.3).** The first-pass mutant is EQUIVALENT: the reader's catch-all already
    turns a non-list into `()`. Its NC was rewritten to the observable change (the list check
    and the catch-all dropped), and that mutant is KILLED.
- E5: 0 BLOCKER, 1 MAJOR, done test first, plus one MINOR raised to a fix:
  - **R-E5-3 (E5-G2-1).** A new entry is appended and never replaces the stored log. A log at
    the 1,000-entry cap refuses the line and writes nothing. `u` restores the exact stored value.
  - **R-E5-4.** Kind words are exact: `Re: llamada` stays a note.
  - The other MINORs go to the backlog (R-E5-9: a `t:` with a past date; `E`'s key-bar shed).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `c7e725e` (incG1 merged) + incG2 tests, worktree `g2-test` | 102 failed, 3 passed (the 3 are guards base already meets: TC-6341, TC-6352, TC-6349's "opens nothing" rows) | `evidence/e4-test-handback.md` |
| E4 implementation | `c7e725e` + `entries.py` (new), `strip.py`, `app.py`, `keymap.py`, worktree `g2-impl` | examples: layer 0 179/179, pilot 119/119, decisions 2/2; law guards 2 failed, 71 passed (the README row and the key-bar snapshot, outside the implementer's files) | `evidence/e4-impl-handback.md` |
| E4 GREEN, integrated | `46ea488` + integration fixes (worktree `g2-integ`; committed `31ae27b`, merged `597412a`) | integrator: first run 6 failed, 674 passed; after the README row and the recomputed key-bar snapshots 680 passed, 2 skipped (the Windows-clipboard tests); conductor re-run 258 passed | `evidence/e4-integration.md`, `evidence/e4-green-conductor.txt` |
| E4 mutants | scratch copies of `597412a` (`g2-mut`), 45 NCs | first pass 43/45 | `evidence/e4-incG2-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E4 ruled re-run | scratch copy of `g34-integ` (incG1..incG4 merged), driver `evidence/e4-ruled-rerun.py` (the runner unchanged, its output to a scratch file) | HLR-5713 KILLED by TC-6349; LLR-5711.3's first-pass mutant SURVIVES as ruled EQUIVALENT, its rewritten NC KILLED; the probe (catch-all alone) SURVIVES and is not an NC | `evidence/e4-incG2-mutants.txt` (section `ruled re-run`) |
| E5 review | commit `06a9d67` (the review file is not merged into this tree) | 0 BLOCKER, 1 MAJOR, 5 MINOR | read with `git show 06a9d67` |
| E5 fixes | worktree `b7-fix`, branch `e5-batch07-fix` (HEAD `774e125` + fixes; committed `d83bcdd`, merged `576981d`) | R-E5-3: 4 RED on the pre-fix tree, then GREEN; R-E5-4: 2 RED, then GREEN; `test_entries.py` + `test_entries_app.py` 121 passed; touched set and law guards 487 passed | `../evidence/e5-fixes.md` |
| captures | real app, `capture_batch7.py`, worktree `b7-val` at `85d68c4` | `E` on the Integración stage row: the empty line's placeholder, the cue echo and the key line; a typed `b: … @ana +laura next fri` echoes the roadblock, its stage, owner, follow-up date and stakeholder with the e-mail, and writes nothing; `↵` logs it (one save), closes the strip, says `Logged roadblock … · u undo` on the status line, and OPEN ROADBLOCKS holds 3; 196×62, 194×29 and 80×24 (the echo cut with `…`) | ../evidence/captures/entry-cues-*.png, entry-roadblock-*.png, entry-logged-*.png (written at this batch end, not yet committed: named outside backticks so trace_check's EVID counts them once they are) |
| batch-end full suite | the batch tree | pending — one run at the batch end | — |

Mutant score: 45/45 (first pass 43/45; LLR-5711.3 counted by its rewritten NC).

## Not run

- **The full battery is pending.** Per the owner's rule, the segmented runs took only the
  touched suites and the law guards. ONE full battery runs on the batch tree and is recorded at
  the batch end.
- **Windows Terminal:** not run on this Linux host. A pasted line with CRLF, control bytes,
  tabs and Unicode is cleaned in the pilot (TC-6352). The delivery of `E` on Windows Terminal
  is on the owner's manual checklist.

## Open for the batch end

- From `../evidence/e5-fixes.md`: `incG2/graph-proto-G2.cw.md` still names
  `commit_hostile.over_max`, which R-E5-3 removed. A re-lint is owed.
- R-E4-1's tool note: trace_check reads only the FIRST id of a §9 amended-canon row. Every id
  in such a row gets its case row at the batch end.
- The E5 review file (`06a9d67`) is not merged into this tree.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md --base 5f49908 --src taskboard
SLICE  taskboard/report_deck.py changed since 5f49908 and no requirement file names it
SLICE  taskboard/report_html.py changed since 5f49908 and no requirement file names it
trace_check: 1 US, 55 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
```

The SLICE lines name incG4's files (`report_deck.py`, `report_html.py`). The run over the four
requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 5f49908 --src taskboard
trace_check: 4 US, 249 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
