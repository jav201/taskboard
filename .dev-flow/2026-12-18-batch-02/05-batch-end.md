# Batch end — 2026-12-18-batch-02 (variant A, batch 9: the action log and the project postmortem)

**Status: approved by the owner on 2026-12-21 (`evidence/owner-verdict.json`), pushed and merged
to `main`.**
- The branch was opened at `main` `6c7221d` (batch 8 merged). At the batch end, `main` `a58a7f5`
  (PR #14: Windows CI fixes after batch 8) was merged in (`d34ff3c`; conflict in
  `tests/test_tray_app.py` resolved with `main`'s import list and batch 9's `ex()`). The merged
  suites (tray, status line, link migration, postmortem view and law guards) ran GREEN: 829
  passed, 3 skipped.
- The batch base for the pre-merge trace is `6c7221d`; after merging `main` (`a58a7f5`), the
  batch-end trace uses `--base a58a7f5` with `--fixes` so `main`'s PR #14 `ribbon.py` fix is not
  flagged as a batch-9 file. R2's and R3's own traces use `d6d9681` (R0a, R0b and R1 integrated),
  by the conductor's rule in `00-e3-rulings.md`.
- One full battery, one corrective pass, one `trace_check` and one review page (`review.html`)
  cover the batch.
- **Approved for push and merge to `main` (2026-12-21).** CI on `ubuntu-latest` and
  `windows-latest` is compared against `main` `a58a7f5` after push.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incR0a | One palette on `ctrl+p` (R-OWN-9-1): every app command from `KEYMAP`, then Textual's own; searched in English and the listed Spanish words (`avisos`, `bandeja`, `plan`, `nuevo proyecto`, `postmortem`, the views' Spanish names), ignoring case and accents; a command chosen where it does not apply says where it works; over the capture pad and the Plan only `q` runs (R-E3-B9-2); `? ?` opens the same palette; `^p Palette` first on the `?` Global line and in README `## Keys`; `Q` reads New project | 3 M, 11 m (R0's review: 0 B, 8 M, 12 m) | 0 B, 0 M, 1 m (to backlog) | 34/34 applicable (first pass 33/35; 1 n/a) | `incR0a/04-validation.md` |
| incR0b | Batch 8's three 80×24 notes: a stage in one cell drawn `┣┫` (and the Plan's lone `╴`); the deadline chip whole under 100 columns; the help's Legend column whole, the columns stacked at 80×24. R-OWN-9-2: a roadblock's silence counted in working days on its own board's calendar, `<N>wd silent`, the same on the stage gantt (its follow-up cell 21 cells under 100 columns) and the LOG blocks | 6 M, 3 m (R0's review) | 0 B, 0 M, 2 m (to backlog) | 29/29 (first pass 27/29) | `incR0b/04-validation.md` |
| incR1 | The action log: 14 kinds recorded in the board's `history.jsonl` at the board write (dates, blocked, entries and follow-ups, reassignments of project/stage/board, stage changes, project status and dates, phase moves as today); phase lines keep their shape; ASCII JSON; the every-kind reader never raises; the 32 MiB cap stops the log and says so once; every refusal and failure counted and told; nothing leaves the machine | 0 B, 3 M, 9 m | 0 B, 0 M, 3 m (E5-B9-1 fixed test first; 2 to backlog) | 74/74 (first pass 69/74) | `incR1/04-validation.md` |
| incR2 | The metrics engine (`postmortem.py`, pure): one project's compilation from the board, R1's records, the calendar and TODAY; the eight metrics; `StageRow.size_end`; stage days equal to the Plan's ladder (`plan.stage_days` public); partial histories say so; hostile values never raise; 2,000 tasks / 50,000 records in about 0.13 s | 1 B, 7 M, 8 m | 0 B, 0 M, 2 m (E5-B9-11 fixed; E5-B9-8 to backlog) | 84/84 (first pass 81/84) | `incR2/04-validation.md` |
| incR3a | The postmortem view on `r` (variant A, «un informe, un eje»): from the kanban, the gantt and the `P` list; an open project to today; seven tab stops; 196×62, 194×29 and 80×24; lists capped at 50 rows; `H` writes the project's workspace report and `o` opens it; the seat, palette, `?` legend and README rows | 7 M, 8 m (R3's review: 0 B, 8 M, 11 m) | 0 B, 0 M, 4 m (3 fixed test first; E5-B9-8 to backlog) | 85/85 rows (battery 84/85; LLR-5973.6 killed by the E5 30-column case) | `incR3a/04-validation.md` |
| incR3b | The `H` section and the «Closed projects» table: the extraction's `postmortem` part, escaped section HTML with no tag from the data, the plan-against-actual chart and phase bars, one row per closed project, «Download this view» keeping no hidden text, 0.25 s per closed project at most | 6 M, 9 m (R3's review) | 0 B, 0 M, 2 m (both fixed test first) | 24/24 applicable (LLR-5988.1 recorded as killed by TC-7477); 3 n/a (browser, CI) | `incR3b/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR. R0's and R3's reviews were split by the corrector:
- E3-R0-1 (the split) counts in R0a and in R0b. E3-R0-11 and -18 are MINORs that also count in
  both.
- R3's findings count in each split increment whose `e3-corrections.md` rules them.

The E5 counts are those of `e5-review-r0r1.md` and `e5-review-r23.md`, by the increment each
finding names. E5-B9-5, -8, -10 and -11 name more than one. E5-B9-9 (the FLOW view) names no
increment.

**Mutants: 330 killed of 334 rows, after the mutfix pass and the E5 tests; the other 4 are n/a.**
- **The n/a:** LLR-5903.8 (Textual's own palette closes it) and LLR-5987.1..3 (browser-only
  killers that run on the CI).
- **R0a+R0b+R1** (`evidence/e4-mutants-b9.md`): 138 mutants.
  - First pass: 129 killed, 8 survived, 1 n/a.
  - The mutfix pass (`evidence/e4-mutfix-b9.md`) killed the 7 fixable survivors with 6 new tests.
  - LLR-5909.5 is killed under TC-7038 and AT-5909. It is not equivalent: R-E4-B9-12 withdraws
    R-E4-B9-11's word.
  - **Record discrepancy:** `steps.log` and `00-e3-rulings.md` say «124/138 killed, 8 survived,
    1 n/a». That does not add up to 138. The runner's JSON and its own totals table give 129.
- **R2** (`evidence/e4-mutants-r2.md`): 84/84. The first pass's 3 survivors were the runner's
  weak mutants, corrected.
- **R3a+R3b** (`evidence/e4-mutants-r3.md`): 112 rows (97 own mutants plus 15 HLR rows that copy
  an LLR's edit).
  - The battery killed 107, 2 survived, 3 n/a.
  - LLR-5973.6 is killed by the E5 30-column case (R-E4-B9-17).
  - LLR-5988.1 is recorded as killed by TC-7477, the cap.
- **Stale anchors**, checked on HEAD with each runner's own anchor rule. None of the batteries
  was re-run after E5.
  - LLR-5903.4 and LLR-5906.2 (R0a) each match twice: R3a's `PostmortemView` gate repeats them.
  - LLR-5911.7 (R1) matches 0 times, because of E5-B9-1.
  - LLR-5932.4 and LLR-5932.8 (R2) match 0 times, because of E5-B9-11.
  - LLR-5981.5 (R3a) matches 0 times, because of E5-B9-11.
  - Refresh these anchors before any re-run.

## Rulings

E1 (`00-e1-rulings.md`):
- **R-OWN-9-1:** one palette on `ctrl+p`, from any view, in English and Spanish, with Textual's
  commands after the app's. A command chosen where it does not apply says where it works. `? ?`
  opens it, and the `Keys` panel stays.
- **R-OWN-9-2:** working days everywhere the owner chose. The tray's silence counts in `wd`, and
  this amends batch 8's P0 rows.
- **R-E1-B9-1:** R0 split into R0a and R0b.
- **R-E1-B9-2:** R1 at 82 requirements (later 85); `boards.py` replaces `entries.py`.
- **R-E1-B9-3:** a project's start and due changes are logged.
- **R-E1-B9-4:** the log stops at 32 MiB, never rotates.
- **R-E1-B9-5:** R2's interfaces I-R2-1..5 (I-R2-4 later withdrawn).
- **R-E1-B9-6:** the FLOW view keeps its 0.5 median and calendar days (B9-1).
- **R-E1-B9-7:** R3 split into R3a and R3b.
- **R-E1-B9-8:** the author's deviations from the round, accepted.
- **R-E1-B9-9:** ADDED AFTER THE START; the owner's question below.

E3 (`00-e3-rulings.md`):
- **R0:**
  - R-E3-B9-1: the split in the records.
  - R-E3-B9-2: typed text never runs a command from the palette.
  - R-E3-B9-3: the tray's working days, the stage gantt's chips included.
  - R-E3-B9-4: the one-cell form only where one stage owns the row.
  - R-E3-B9-5: the Spanish search words, accent-blind.
  - Windows Terminal's `ctrl+shift+p` leaves `ctrl+p` to the app.
- **R1:** R-E3-B9-6 (`status`, `project_date`), R-E3-B9-7 (`ensure_ascii`), R-E3-B9-8 (the cap
  and failures always told), R-E3-B9-9 (I-R2-1 read as R1's reader returns), R-E3-B9-10 (phase
  lines keep their shape; R2 reconstructs the project per day).
- **The owner's R3 verdict** (`evidence/postmortem-round-verdict.json`): variant A, key `r`, the
  `H` section as shown, open projects too, a «Closed projects» table, all eight metrics.
- **R2:** R-E3-B9-11 (fixtures from R1's reader, the BLOCKER), R-E3-B9-12 (`plan.stage_days`
  public), R-E3-B9-13 (no `records=None`), R-E3-B9-14 (the round's definitions win), R-E3-B9-15
  (the result shape feeds R3), R-E3-B9-16 (a moved start is not a slip).
- **R3:** R-E3-B9-17 (R3a before R3b), R-E3-B9-18 («Download this view» keeps its promise),
  R-E3-B9-19 (`StageRow.size_end`), R-E3-B9-20 (nothing acts over the postmortem but its keys),
  R-E3-B9-21 (real hostile HTML), R-E3-B9-22 (R3b owns the `postmortem=False` call sites).

E4 (in `00-e3-rulings.md`; this batch has no `00-e4-rulings.md`):
- **R-E4-B9-1..3:** R1's tester findings: the `d` route's 3 records, one count per failing load,
  no `types` import.
- **R-E4-B9-4..10:** R0a's law-guard changes named exactly, the 11 `palette_commands` callers, the
  audit's off-by-one, R0b's tester findings.
- **R-E4-B9-11, -12:** the R0a+R0b+R1 survivors and the mutfix result.
- **R-E4-B9-13..16:** the R2, R3b and R3a testers' and implementers' findings. F2 is the FLOW
  view crash, on `main` too.
- **R-E4-B9-17:** LLR-5973.6's 30-column case.
- **The integrators' own rulings:**
  - R-E4-B9-I1..I4 (R0+R1);
  - R-E4-B9-I5 (`_Workdays`) and I6 (`size_end` out of reach) (R2);
  - I7 and I8, the record-only graph updates (§ E2 extraction).
- **Integration runs:**
  - R0a+R0b+R1: 2,924 passed, 7 skipped, 1 failed (AT-4656, pre-existing). Conductor re-run
    1,028 passed, 4 skipped.
  - R2: 106 + 142 + 94 passed. Conductor re-run 145 passed.
  - R3a+R3b: 3,566 passed, 60 skipped, 2 failed (AT-4656, TC-2409, both failing on `main`).
    Conductor re-run 755 passed, 25 skipped.

E5 (`00-e5-rulings.md`; fixes in `evidence/e5-fixes.md`, each RED then GREEN):
- **R0a+R0b+R1:** OK to advance, 5 MINOR.
  - E5-B9-1 was later fixed now.
  - E5-B9-2 goes to B9-5.
  - E5-B9-3..5 go to B9-6.
- **R2+R3a+R3b:** OK to advance, 6 MINOR.
  - Fixed now, test first:
    - E5-B9-6: the phase bars by position;
    - E5-B9-7: a raising recompile never ends the app;
    - E5-B9-9: the FLOW view reads mixed UTC offsets, on `main` too;
    - E5-B9-10: a lone surrogate never fails the report write unhandled, on `main` too;
    - E5-B9-1;
    - R-E4-B9-17;
    - E5-B9-11.
  - E5-B9-8 goes to B9-9.
- **R-E5-B9-1:** the FLOW view's requirement goes into the canon as an amendment of its rows.
- **R-E5-B9-2:** TC-6214 is re-baselined in the batch-end corrective pass.
- **The fix pass's runs:** history 222, engine 107, view 310, units and report 108 (21 browser
  skips), FLOW and R0 297 (1 skip), law guards 103, all passed.

## Models

- **Opus 5.5 (conductor):** E0, the E1 to E5 rulings, the owner questions, the conductor re-runs,
  the commits.
- **Claude subagents, Opus:**
  - E1+E2 (requirements, examples, graphs) and the R3 prototype round;
  - the E3 reviews and corrections;
  - the three integrations, the mutfix pass;
  - the two E5 reviews (`code-reviewer`) and the E5 fix pass.
- **Claude subagents, Sonnet:** the three mutant batteries.
- **Not named in `steps.log`:** the implementers and testers of R0a, R0b, R1, R2, R3a and R3b.
  Their commits carry the conductor's attribution line, and the worker's model is not recorded.
- **The batch-end workers** (these validations, the E2 extraction, the canon fold, the captures):
  Claude subagents.

## Full suite

The full battery ran once on the final batch-9 tree `09a2e4a` (worktree `full9`), as the owner
set: segmented runs during the batch, one full battery at its end (never re-run after fixes).
- **Setup:** Linux, 6 parallel groups, each with its own temp HOME.
- **Evidence:** `evidence/full-suite-batch9-first.txt`.
- **Result:** **7,299 passed, 18 failed, 64 skipped.**
- **Failures (18):**
  - **3 pre-existing on Linux** (fail on `main` on Linux too; not this batch's):
    - `test_boards_backlog_round.py::test_TC_2409_the_markers`;
    - `test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck` (passes on
      Windows CI);
    - `test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` (depends on
      the checkout's hook wiring).
  - **15 resolved in the corrective pass** (`evidence/batch-end-fixes.md`, R-BE-B9-1..4; **0
    product defects**): 13 `history.jsonl` fixture-setup failures (12 in R-BE-B9-1, 1 in
    R-BE-B9-4), 1 frozen seat snapshot (`TC-6214`, R-BE-B9-2), and 1 notify call-site census
    (`TC-6601`, R-BE-B9-3).
- Skips are Windows-only arms and browser tests that need Playwright (run on CI).

## Corrective passes

`evidence/batch-end-fixes.md` (commits `f35ce2a`, merged in `ad4ae9a`; R-BE-B9-4 applied in
`f3d8143` with the owner's OK). **All 15 non-pre-existing failures are GREEN; no product file
changed, no assertion was weakened, and no law guard was edited.**
- **R-BE-B9-1 (12 nodes, `test_milestone_offer.py` ×6 and `test_link_migration.py` ×6):**
  `tests/kg_board.py:shifted` shifted dates in memory after constructing `Board` and then called
  `save()`, so R1 logged the setup itself into `history.jsonl` before the run under test. Added
  `kg_board.fresh(b)` to rebuild the board at its setup state (`tests/kg_board.py`,
  `tests/test_milestone_offer.py`). All 17 `kg_board.shifted` consumers re-ran GREEN.
- **R-BE-B9-2 (1 node, `test_status_line.py` TC-6214; known item R-E5-B9-2):** frozen seat
  snapshot missed R3a's `r Postmortem` row. Re-baselined from `incR3a/examples/examples.json`
  (`+ 3` → `+ 4` rows); 46 passed.
- **R-BE-B9-3 (1 node, `test_tray_model.py` TC-6601):** notify call-site census counted R3a's two
  `PM_TITLE` refusal sites as shipped (155 vs 153). Separated `PM_TITLE` and pinned
  `assert postmortem == 2`; 27 passed.
- **R-BE-B9-4 (1 node, `test_milestone_offer.py` TC-615 none chosen):** test setup moved `to3` to
  `Done` in memory without saving, so the offer's marking save legitimately logged that move.
  Applied `b = kg_board.fresh(b)` after line 166 with the owner's OK (`f3d8143`); assertion
  unchanged, GREEN.
- **Record-only updates in the same pass:** R-E2X-B9-8's seven graph text fixes (all seven lint
  `not read=0`) and LLR-5921.3's two FLOW view case rows (`incR1/02-test-cases-R1.md`, pointing
  at `tests/test_flow_view.py`, 131 passed).
- **Real-terminal captures (`evidence/alignment-check.md`):** 0 alignment defects (824/824 rows,
  25,319/25,319 watched glyphs in kitty 0.51.1); two minor visual observations are brought to the
  owner on the review page (below).

## E2 extraction

`evidence/batch-end-e2-extraction.md` (the tool's report: `evidence/batch-end-e2-diff-report.md`):
- **How it ran:** on a throwaway clone of `09a2e4a`, deleted afterwards. The six baseline graphs
  were layered first, then graph-R0a, R0b, R1, R2, R3a and R3b. `incR0/` and `incR3/` were left
  out, because the splits superseded their graphs.
- **Result:** `marks=161 graph_nodes=195 calls=455 findings=269 parse_failures=0`. Its rulings
  are numbered R-E2X-B9-1..8, apart from the corrective passes.
- **The 269 findings:**
  - 4 removed by design: the retired palette's `palette_commands`, `_on_palette_run` and
    `CommandPalette`'s two handlers;
  - 11 not a function;
  - 148 pre-existing signatures: 78 as on base, 70 omitted annotations on new defs;
  - 42 notation;
  - 7 info: 35 nodes replaced by layering;
  - 57 E4/E5-era changes: 16 from R-E4-B9-I7, 40 from R-E4-B9-I8, and 1 from R-E4-B9-2
    (`Board.__init__`'s `_baseline`).
- **0 real drift.** The 9 behaviour deltas E-a to E-i each trace to a ruling and a RED-first test:
  - R-E4-B9-2;
  - E5-B9-1, -7, -10, -9 and -11;
  - I7 and I8;
  - the `P` list's one two-row label.
  - The 3 nodes that both R0a and R3a change (`check_action`, `works_in`, `palette_run`) keep R0a's
    promises.
- **R-E4-B9-I7 and I8 are applied** (R-E2X-B9-7), graph text only, with the node, entity and edge
  counts unchanged:
  - `incR2/graph-R2.cw.md`: 16 helper renames (`_read` → `read_records`, `_stages` →
    `stage_section`, …), plus `_Workdays`, which already matched: 17 nodes. Lint
    `not read=0 nodes=31 entities=13 edges=68`.
  - `incR3a/graph-R3a.cw.md`: the section builders take one `Ctx`, and `stage_right` takes
    `(stage, shift, slips, added, rbs)`. Lint `not read=0 nodes=57 entities=10 edges=82`.
  - The ruling said «five builders», but the code has seven (`stage_rows`, `roadblock_rows`,
    `owner_rows`, `entry_rows`, `added_rows`, `slip_rows`, `phase_rows`). All seven were fixed, as
    `e4-integ-r3.md` §8 proposed. The five are the five re-pointed tests.
  - The R3b graph has no builders and was not touched.
- **Check re-run with the fixed graphs:** `marks=176 graph_nodes=195 calls=490 findings=309
  parse_failures=0`, still 0 drift.
  - 56 findings are gone.
  - 96 are new, because the renamed R2 helpers are now marked: 68 omitted annotations,
    26 parameter renames, the `Days` class, and `stage_section`'s dropped `project` (E5-B9-11).
- **Proposed, not applied (R-E2X-B9-8):** graph text for:
  - `Board.__init__`/`load` (R-E4-B9-2), `append_records` (E5-B9-1) and `on_date_change`
    (E5-B9-7);
  - the renamed helpers' parameter names and the `ProjectPicker` label;
  - optional base-text and notation fixes.
  - For the conductor to rule.
- **Not in this pass:** R2's requirement slice rows 3–13 still carry the old private names. That
  is requirement text.

## Canon fold

`evidence/batch-end-canon-report.md`:
- **365 rows added** at the end of `REQUIREMENTS.md`, after LLR-5860.8: 8 US, 59 HLR and 298 LLR.
  Per increment (US, HLR, LLR):
  - incR0a: 1, 6, 35;
  - incR0b: 1, 5, 29 (US-5960);
  - incR1: 2, 16, 69;
  - incR2: 2, 13, 69, with LLR-5931.5 and LLR-5931.7 folded as `withdrawn`;
  - incR3a: 1, 14, 72;
  - incR3b: 1, 5, 24.
- **Each count matches** its file's Counts section, and R3a and R3b match their E5 notes. US-5901
  (one story, two halves) is folded once. `incR0/` and `incR3/` define no requirement, so nothing
  is folded twice.
- **29 rows amended in place, none superseded:**
  - incR0a, 7: LLR-1603.2, LLR-202.2, LLR-5627.4, LLR-5729.9, HLR-5851, LLR-5851.2, and
    LLR-5851.3, whose row reads `New project / Projects`;
  - incR0b, 11: LLR-5841.2, LLR-5722.2, LLR-5722.3, LLR-5810.3, LLR-5810.7 (working days),
    LLR-5723.3, HLR-5724, LLR-5724.2, LLR-5724.4, LLR-5726.2, LLR-5735.3;
  - incR1, 4: LLR-5719.4, LLR-5848.3, HLR-2206, LLR-2206.1;
  - incR3b, 7: LLR-3101.1, LLR-3102.1, HLR-3103, LLR-3103.1, LLR-3104.1, and HLR-3102 and
    LLR-3106.1, which are not in R3b's table. LLR-3106.1 holds the page's one innerHTML
    exception, which the postmortem part's server-built `html` joins.
  - LLR-5808.4 is unchanged: its statement holds no row count.
- **Composed statements:**
  - LLR-5903.7 is folded with R3a's amendment of it.
  - **R-E5-B9-1:** LLR-5921.3, the flow view over a history file, carries the UTC-offset clause
    and, by the fold worker's call, R-E4-B9-16 F2's calendar-edge clause (`0001-01-01`,
    `9999-12-31`). It names their `tests/test_flow_view.py` tests. It has no case row, because
    `views.py` is outside R1's files. A canon-only id is the alternative, if the conductor
    prefers.
- **The pending case rows are in the case tables:**
  - the six mutfix tests: LLR-5902.6/2 (R0a), LLR-5960.8/2 (R0b), and LLR-5914.2/2,
    LLR-5915.2/2, LLR-5920.5/4, LLR-5922.2/2 (R1);
  - R3b's six call-site tests: LLR-5984.7/4 to /9.
  - LLR-5911.2's «3 lines» is in its threshold in `incR1/01-requirements.md`, because its canon
    statement holds no count.
- **Batch 8's backlog item on LLR-1603.2's stale rows is closed** by R0a's amendment.
- **Fold check:** every added row is unique and new to the canon. No pre-existing row changed
  beyond the 29, and every row has 4 columns.

## trace_check

`evidence/batch-end-trace-check.txt`, re-run on `d34ff3c` (`main` `a58a7f5` merged in) with the
corrective pass as `--fixes` and the canon:
`--base a58a7f5 --src taskboard --canon REQUIREMENTS.md --fixes .dev-flow/2026-12-18-batch-02/evidence/batch-end-fixes.md`

```
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

- **Why `--base a58a7f5` after the merge:** before merging `main`, the trace ran against `6c7221d`
  with 0 gaps. Merging `main` `a58a7f5` brought in PR #14's `taskboard/ribbon.py` fix, so against
  `6c7221d` alone `SLICE` lists `taskboard/ribbon.py` (which is unchanged between `a58a7f5` and
  `HEAD`). Both runs are recorded in `evidence/batch-end-trace-check.txt`.
- **The six requirement files are listed by name.** Batch 8's glob
  `inc*/01-requirements.md` also matches `incR0/` and `incR3/`, the pointer files of the two E3
  splits. They define no requirement and have no `04-validation.md`, so the glob adds 2 EVID gaps
  and nothing else. The file records the glob comparison too.
- **The 355** are the 357 folded HLR and LLR, less the 2 withdrawn.
- **trace_check reads only the first id of an amended-canon row,** and misses rows opening
  `| **HLR-`. These batch-9 tables open with a backticked id, which it does not read at all. The
  fold read every id of those tables by eye.
- **Each `04-validation.md` holds its own run.** R0a, R0b and R1 run at `6c7221d`; R2, R3a and R3b
  at `d6d9681`. Their only gaps are SLICE lines naming sibling increments' files, each explained
  there.
- **The captures are committed (`3306646`)** in `evidence/captures/INDEX.md` and
  `evidence/alignment-check.md`.

## Windows

- **CI baseline (`main` `a58a7f5`, after PR #14):** `ubuntu-latest` fails only TC-2409 and
  AT-4656 (both pre-existing); `windows-latest` has **0 failures** (earlier baseline on `fca3a06`
  was AT-2601 ×2; PRs #11–#14 closed AT-2601 and batch 8's Windows failures). Compare this batch
  against `a58a7f5` after push.
- **This branch has not run on CI.** It is not pushed. The CI runs:
  - the 21 R3b browser nodes and one `test_report_html` node, with `TASKBOARD_REQUIRE_BROWSER=1`;
  - the two-process append test (R1);
  - Python 3.12, where TC-7149's deep line is only reasoned here;
  - the TIMING lines: AT-5942, TC-7256 (B9-7), TC-7464/TC-7465 (B9-8, B9-9) and TC-7488/TC-7489.
    For TC-7488/7489, a total past 2 s sends the shared pass back (A-R3b-3).
- **Not observed on Windows:**
  - `ctrl+p` in Windows Terminal: reasoned, because its own palette key is `ctrl+shift+p`;
  - the CRLF of a board move's text-mode writes: reasoned, because the reader strips `\r`;
  - a synced drive's latency on each write with changes.
- **Proposed checklist for the review page:**
  1. `ctrl+p` opens the app's palette in Windows Terminal from every view. `nuevo proyecto` and
     `avisos` find their commands, and a word typed with or without its accent finds the same one.
  2. `? ?` opens the same palette. A command chosen where it does not apply says where it works.
     Over the capture pad, typing `A` or `n` in the palette's place types the letter.
  3. At 80×24: a 2-day stage reads `┣┫`, the deadline chip is whole, and the help's Legend column
     stacks whole.
  4. The tray reads `<N>wd silent`, and the stage gantt's chip shows the same number.
  5. A due change, a block, an entry and a move between boards each add lines to the
     `history.jsonl` beside the board. A board on `G:\My Drive` still saves without a stall.
  6. `r` on a project in the kanban, the gantt and the `P` list opens the postmortem.
     - `⇥`/`⇧⇥` walk the seven stops.
     - The glyphs `⇥ ⇧⇥ ◂ ▸ ▽ ▼ ┣┫` take one cell each.
     - It opens within 1 s on his largest board.
  7. `H` on the postmortem writes the workspace report and `o` opens it. The section and the
     «Closed projects» table show in the browser, and «Download this view» keeps only the
     filtered view.
  8. `taskboard --report` from the command line writes the same section.

## What the owner must know

- **`ctrl+p` is the one palette.**
  - It lists every app command, then Textual's own; Textual's Quit, Maximize and Minimize are
    gone, since the app's `q` is listed.
  - It is searched in English and the listed Spanish words, without accents.
  - Over the capture pad and the Plan, only `q` runs from it.
  - `^p Palette` heads the `?` Global line, and `Q` reads New project.
- **Silence is counted in working days**, `3wd silent`, in the tray and on the stage gantt.
  - The open age `since…·Nd`, the strip's echo, the RETRO facts and the FLOW view still count
    calendar days (B9-1, B9-2).
  - The stage gantt's follow-up cell is 21 cells under 100 columns.
- **Every change is now logged** in the board's `history.jsonl`.
  - The log stops at 32 MiB (about 9.5 years at 100 changes per working day) and says so once.
    It never rotates.
  - Team-config changes are recorded at his next write.
  - Nothing leaves the machine.
- **The postmortem (`r`) follows the round's definitions** (R-E3-B9-14):
  - the plan is the plan as kept;
  - «over» is against the planned size;
  - silent days are working days;
  - a slip is any later end or due date, cascades included;
  - lead time runs Next → Done, with the median and p90.
  - A moved project start shows as «started N wd late», not as a slip.
- **Deviations from the round he approved** (R-E1-B9-8):
  - `r` also acts on the `P` list;
  - `H` writes the project's workspace report, and `o` opens it;
  - seven tab stops;
  - no teal outside today's marks;
  - lists stop at 50 rows («… n more — H writes them all»).
  - Also from E4: the ruler's `▽ ▼` are not bold, and the `P` list's title is one two-row label.
- **ADDED AFTER THE START** counts the tasks added after the project's start (question 1 below).
- **Two crashes on `main` are fixed with this batch:**
  - the FLOW view (`7`) on a `9999-12-31` history line, or a line with a UTC offset;
  - the report write on a lone surrogate in a board string.
- **Opening a postmortem reads and compiles the whole history on the UI thread:** 655 ms on the
  big fixture on Linux, against the 1 s bound, and 1.9 s at five times the records (B9-9). The
  Windows CI timing decides whether it moves to a worker.
- **The browser checks of the `H` section run only on the CI** (Playwright is not installed
  here).
- **Two visual nits found in the captures** (`evidence/captures/INDEX.md`, shown on `review.html`):
  - the `POSTMORTEM KEYS` window wraps `(the mouse wheel too)` onto the box's left edge at every
    size (`pm-keys-*.png`);
  - the `Transition log` full-log notice cuts its last sentence (`The board is saved.`) with `…`
    on the clock row at 196 columns, and earlier inside the tray panel (`history-full*.png`).
- **The public repo:** the `.dev-flow` records carry `/home/javierg/…` paths, like the earlier
  batches.

## Questions for the owner (review page)

1. **R-E1-B9-9:** should «ADDED AFTER THE START» count the unforeseen tasks from the project's
   start, as built, or from the day the plan was kept, as the round's title said? The second is a
   small R2 change.
2. **A-R0a-4:** should Spanish words beyond the listed ones (`buscar`, `deshacer`, `bloqueado`,
   `agregar`, …) also find commands? Today only the listed words do.
3. **B9-2:** should the open age `since…·Nd`, the strip's echo and the RETRO facts also count
   working days, for full consistency?
4. **A-R3b-4** (in the records, beyond this brief's list): should a search that leaves out no
   task keep the postmortem part in a download? The rule as written drops it.

## Records in this branch

- **Batch-end records** committed in `378bc44` and `2bb4f6e`: the six `04-validation.md`, E2
  extraction and record-only graph updates (R-E4-B9-I7, I8), canon fold (+365, 29 amended), and
  untracking stray bytecode files.
- **Captures and kitty alignment check** committed in `3306646`: 57 terminal captures, 4 Firefox
  `H` report shots, and 22 kitty runs (`alignment-check.md`).
- **Corrective pass** committed in `f35ce2a` (merged in `ad4ae9a`) and `f3d8143` (R-BE-B9-4,
  owner OK): R-BE-B9-1..4, R-E2X-B9-8 graph fixes, and LLR-5921.3 case rows.
- **`main` (`a58a7f5`) merged in** at `d34ff3c`.
- **Full-suite transcript, updated `05-batch-end.md`, post-merge `batch-end-trace-check.txt`, and
  the review page (`review.html`, built by `evidence/build_review.py`)** are committed together at
  batch end.

`incR3a/01-requirements.md:1039` was reworded at the batch end, record text only. It opened
`- **R-E4-B9-17:**`, which trace_check read as a requirement id without a case.

## Backlog

From the rulings:
- **B9-1 (R-E1-B9-6):** the FLOW view keeps its 0.5 median and calendar days, against the
  working-day rule.
- **B9-2 (R-E3-B9 R0 pass):** the open age `since…·Nd`, the `strip.py` echo and the RETRO facts
  stay in calendar days. Question 3.
- **B9-3:** in the lens, another board's roadblock is counted on the open board's calendar. The
  fix needs `lens.py`.
- **B9-4 (E5-B9-1): closed.** Fixed test first in the E5 fix pass (`09a2e4a`).
- **B9-5 (E5-B9-2):** `LensBoard` inherits `log_next` without draining it, and builds an unused
  baseline.
- **B9-6 (E5-B9-3/4/5):** a simplicity pass over duplicated literals and dead or defensive code.
- **B9-7:** TC-7256 kills its NC at 206 ms against 200 ms. An operation-count spy would make it
  independent of the CPU.
- **B9-8 (R-E4-B9-16 F8):** reading and compiling the big board take most of the 1 s open bound.
  If the Windows CI fails it, cache the read by size and modification time.
- **B9-9 (E5-B9-8):** each open reads and compiles the whole history on the UI thread. The design
  choice for the owner is a worker, or a cached read.

From the validations and the records:
- **Stale mutant anchors:** LLR-5903.4, 5906.2, 5911.7, 5932.4, 5932.8, 5981.5.
- **The mutant count discrepancy:** 124 in `steps.log` and `00-e3-rulings.md`, against 129 in the
  runner's JSON, for the R0a+R0b+R1 first pass.
- **Committed bytecode file: closed.** `evidence/__pycache__/e4_mutants_b9.cpython-314.pyc` was
  untracked in `378bc44` (and a compiled examples file in `2bb4f6e`); no `.pyc` is tracked on
  HEAD.
- **Gitignored `__pycache__/` folders** left by the E5 reviewers' and the E5 fix pass's probes in
  the `e5/review-b9` and `e5fix-b9` worktrees. Removing them needs `rm -rf`, which needs the
  owner's approval.
- **R-E4-B9-16 F6:** the examples' `glyphs` file was not regenerated with `—`.
- **R-E2X-B9-8: closed.** The seven graph record fixes were applied and linted (`not read=0`) in
  the corrective pass (`f35ce2a`, `evidence/batch-end-fixes.md`).
- **R2's slice rows 3–13** name the helpers by their old private names (R-E4-B9-I7 fixed the
  graph, not the requirement text).
- **R-E4-B9-9's note** in `incR0/e1-notes.md`'s audit table was not written
  (`evidence/e4-integ-r0r1.md` § 3).

## Owner decision (2026-12-21, `evidence/owner-verdict.json`, downloaded from `review.html`)

- **R0a, R0b, R1, R2, R3a, R3b:** all six approved (`Aprobado`).
- **Question 1 (R-E1-B9-9, `ADDED AFTER THE START`):** «desde el inicio del proyecto (como quedó)».
  Closed; no change to R2 or the section title.
- **Question 2 (A-R0a-4, Spanish palette words):** «dejar la lista actual», with note verbatim:
  «No, todo be estar en inglés». Closed; do not add further Spanish search words (and keep the
  English-only note in mind for the next batch).
- **Question 3 (B9-2, working days in open-age/strip/RETRO):** «sin decidir». Stays open in the
  backlog for the next batch.
- **Question 4 (A-R3b-4, `Download this view` on a non-excluding search):** «omitir al descargar
  con búsqueda (como quedó)». Closed; keeps the conservative rule as built.
- **Visual nits (`POSTMORTEM KEYS` wrapped line; `Transition log` full-log notice cut):**
  «corregir en el próximo lote». Added to the next batch's backlog; batch 9 ships as built.
- **Push and merge:** «push de la rama del lote 9 y merge a main». Approved.
- **Windows Terminal manual test:** «aún no (al final, lotes 4–9)». Stays pending until the joint
  pass over batches 4–9.
- **Next work:** «backlog B8/B9 y respuestas abiertas».
