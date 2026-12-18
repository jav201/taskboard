# E4 integration — incG3 + incG4 (batch 2026-12-17-batch-03)

Integrator (Claude subagent) · worktree `taskboard-wt/g34-integ`, branch `e4-incG3G4-integ`, from
HEAD 80e1b17 (both implementers' and both testers' work merged) · increment base `597412a` ·
every python run under `HOME=$(mktemp -d)`, `taskboard.__file__` printed first · no git command
that changes state · `~/.taskboard`, the clipboard and the other worktrees untouched (the
untracked `prototypes/stages/` was COPIED read-only to `/tmp` to run incG3's examples script).

**Verdict: NOT fully GREEN — 6 nodes RED, none of them a code defect of incG3 or incG4. 5 are incG2 pilot cases whose premise incG3 can no longer draw: BLOCKED, ruling needed (item 9). The 6th, AT-4656, is outside the brief's list and already RED on base and on 7b39eb8 (item 10). Every incG3/incG4 file, every re-baselined presentation suite and every law guard is GREEN. Two code fixes: keymap.py (the ruled `e E` row) and views.py (THREAD in the retro read-back).**

## First run (HEAD 80e1b17, nothing changed)

```
$ HOME=$(mktemp -d) python -c 'import taskboard; print(taskboard.__file__)'   # cwd taskboard-wt/g34-integ
/home/javierg/github/taskboard-wt/g34-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider -rfE <the 30 files of the brief>
47 failed, 1038 passed, 2 skipped in 814.04s (0:13:34)
```

The 47: incG4 keys (16 nodes: `test_present_entries_keys` 11, `test_present_entries_views` 2,
`test_present_entries_deck` 1, TC-4763, TC-4926) · incG3 stage gantt 9 · incG2 pilot
(`test_entries_app`) 9 · lens goldens 4 (TC-6042, TC-6054, AT-5634, AT-5637) · TC-4752 ×2 ·
law guards 7 (TC-6175, TC-6203, TC-6214, TC-401, TC-402, README seat, TC-203). The 2 skips are
the shipped Windows-clipboard tests of `test_app.py` (platform).

## Each failure: cause, side, requirement, fix

1. **incG4 `e`/`E` do nothing in `R` (16 nodes).**
   - Cause: the `PRESENT_KEYS` row was not built (the implementer's brief left out `keymap.py`).
   - Side: code. Requirement: LLR-5734.3/.5, LLR-5739.1/.2; R-E4-2. RED: the first run.
   - Fix: the ruled row, `taskboard/keymap.py:288`.
2. **Lens goldens (TC-6042, TC-6054, TC-6060, AT-5634, AT-5637) — the G4 tester's G-1.**
   - Cause: incG4's hint wording (`e entries`) and `e E` row reach incT4's `present_hint`,
     `keys.present_bindings` and the `milestone_row_present_base.json` oracle (its `hint` and
     `keys_window` too — the G4 tester re-baselined only `bindings`/`keys_lines`).
   - Side: test data. Requirement: LLR-5734.3/.4/.5; incG4 §9 rows HLR-2402, HLR-2403,
     LLR-2403.2, LLR-1803.2, HLR-4506.
   - Fix (computed, each formula first proven on the base 597412a: 3/3 and 2/2 SAME):
     `incG3/evidence/e4-integ-rebase_inct4.py` → `.dev-flow/2026-12-17-batch-01/incT4/examples/examples.json`;
     `incG3/evidence/e4-integ-rebase_mr_golden.py` → `tests/milestone_row_present_base.json`
     (`hint` ×6, `keys_window` ×3: only the `e E` line added). Also re-run: incG2's
     `e4-integ-rebase_keybar.py` (incS3 `bindings` gains `<`/`>`; incT2 unchanged).
3. **TC-4752 [80-gantt, 80-kanban] — the G4 tester's G-7.**
   - Cause, bisected on `git archive` copies: green at 7b39eb8, 693a7e8 (batch 5), 0dfbce5 and
     5f49908 (the 5+6 merge), c7e725e (incG1); red at 597412a (incG2). incG2's primary
     `E Entry` (LLR-5713.1) fills the 80-column bar: with `H` the 27 keys need 81 cells, so the
     fit rule sheds `↓ ↑` and counts them (`+2`).
   - Side: requirement. LLR-4505.2 (canon, v3-incX) and LLR-5713.1 cannot both hold there;
     incG2's §9 did not list LLR-4505.2. The conductor already ruled the same shed at incG2's
     integration ("the 80-column shed is the shipped fit rule", TC-203's KEYBAR_BASE).
   - Fix: `tests/test_present_html_export.py:705` — `SHED_AT_80` pins exactly those two cells:
     the shed keys are the rightmost base keys, every other base key is drawn in order, and the
     shed is counted. Every other cell keeps the base law unchanged.
   - Open: LLR-4505.2 needs its amended canon text at the batch end.
4. **incG3 law guards (README seat law, TC-6412's README clause, TC-203, TC-6175, TC-401/402, TC-6203, TC-6214).**
   - Cause: incG3's two `KEYMAP` rows `<`/`>` and the new `render_view(...)` keywords.
   - Side: test data / README. Requirement: LLR-5729.2/.3, slice units 27–29, R-E4-3.
   - Fix (computed from the merged seat and the live census): `README.md:166-167`;
     the README spellings `tests/test_keymap.py:426` and `tests/test_readme.py:145` (TC-120,
     the other direction of the law, went RED once the rows were added — caught by the final run); `KEYBAR_BASE` gantt 118 more
     `tests/test_colour_budget_app.py:506` (`+12`); `len(KEYMAP) == 73` `tests/test_quick_add.py:1616`;
     the census key `tests/test_markup_census.py:78`; incS3 `bindings` (item 2).
5. **`* every board` at 80×24 (TC-6418, TC-6410, TC-6409, AT-5728, TC-6417, TC-6482).**
   - Cause: that frame scrolls (LLR-5728.6) and the shipped `#viewport` shows its 1-cell
     scrollbar, so the board is 79 cells wide and the frame is drawn at 79. The prototype had
     no viewport, so the examples were computed at 80.
   - Side: examples + tests, by the integrator's reading of LLR-5728.3 ("the width" = the width
     the board is drawn at) with LLR-5728.6 (R-E4-3: at 80 columns / small heights the
     requirement wins and the examples are recomputed). **For the conductor to confirm**; the
     other choice is a code change hiding the scrollbar in the stage gantt.
   - Fix: incG3's script records `folds.<scope>.<size>.content_w` (the scrollbar size read
     from `taskboard.tcss`) and computes that cell's rows, LOG, roadblocks, AHEAD and row map
     at it; the tests read the width from it (`tests/test_stage_gantt_frame.py:564,590,670,676`,
     `tests/test_stage_gantt_lower.py:183`). Note added under LLR-5728.3.
6. **TC-6399 — no THREAD in the retro read-back.**
   - Cause: `stage_gantt` skipped `_thread_lines` when `scope.retro`, as the prototype did.
   - Side: code. Requirement: LLR-5728.2 (retro: RETRO, finished lines, then THREAD at 45+
     rows), LLR-5726.1 (the longest-held fallback), LLR-5726.2 (`✓` resolution line).
     RED: the first run (`th == []`).
   - Fix: `taskboard/views.py:5061`. The examples follow: `folds.retro.196x62` frame 42 → 48
     rows (script `retro_thread_rows`).
7. **TC-6394 — `2 open roadblocks` absent from the 80-column head.** R-E4-3 (the shipped header
   drops its summary at 80). Side: test. Fix: `tests/test_stage_gantt_lower.py:157` — the count
   is read in the list at every width and in the head except at 80×24; note under LLR-5724.3.
8. **TC-6482 — the 80/118/194 THREAD example lines.** R-E4-3 (no THREAD below 45 rows). Side:
   examples. Fix: `threads.*.<small>.sel_none/sel_e6` are `[]`, and the prototype's lines move to
   `suppressed`, the test's negative oracle (`tests/test_stage_gantt_lower.py:361`).
9. **incG2's pilot tests (`test_entries_app`, 9 nodes).**
   - Cause: they set `stage_sel` directly in the swimlanes view ("until incG3 lands", R-E3-3).
     With incG3, `stage_sel` is None outside the stage mode (LLR-5721.6) and healed to the
     drawn rows inside it (LLR-5729.1), so `E` read the fallback selection.
   - Side: test. Fix: `tests/entries_fixture.py:464` — `select()` shows the gantt (the `3`
     key's action) before it sets a stage selection.
   - That fixes 7 nodes. **5 nodes stay RED — BLOCKED, conductor ruling needed:** TC-6363
     [e3, e5], TC-6364, TC-6365 [unknown_stage], TC-6373 (its `note` case). Their premise is a
     `stage_sel` that incG3 never draws (`e3` resolved, `e5` a note, stage `nope`). Before
     item 9's fix, three of them passed only because a repaint had cleared the selection.
   - Proposal: keep these premises at layer 0 (`test_entries.py` already covers them).
     Re-express each pilot half with a drawn row that has the same target. Example: TC-6373's
     note on the `s2` stage row gives the same `Noted «…» · Diseño`. Or rule that incG3 draws
     LOG entries as selectable rows (a code change).

10. **Outside the brief's list, run because its oracle moved:** `tests/test_present_milestone_row_at.py`.
    AT-4655 ×2 (the hint oracle) were RED on HEAD 80e1b17 because of incG4; they are fixed by item 2.
    AT-4656 (the `x` deck sha) is RED already on 7b39eb8, 693a7e8, 0dfbce5, 5f49908, c7e725e
    and 597412a. That is an earlier batch, not this one, and it is not fixed here — a finding
    for the backlog.

Not failures, but changed as the rulings ask: TC-6406 also reads
`search.project.first_selectable_row`, which is now the index 6 (conflict 7, LLR-5727.6; script
fixed). TC-6486 asserts that no strip opens in a lens (LLR-5727.9 amended). TC-6414 asserts the
whole LOG row, chip included (LLR-5729.4 amended). A new node,
`test_TC_6438_LLR_5735_2_E3_G4_9_the_block_shortens_first_then_is_not_drawn`, covers LLR-5735.2
as amended.

## Requirement text, graph and examples changed

- incG3 `01-requirements.md`: LLR-5729.4 (F1), LLR-5727.9 (F2), note under LLR-5724.3 (80
  columns), note under LLR-5728.3 (content width, to confirm).
- incG4 `01-requirements.md`: LLR-5735.2 (E3-G4-9 small-height rule + thresholds, R-E4-2); the
  HLR-4504 §9 row names TC-4741..4743. `graph-proto-G4.cw.md`: `present_entries_block`
  (`max_lines`) and `_all_timeline` (lint `not read=0 nodes=26 entities=9 edges=45`).
- incG4 `02-test-cases-G4.md`: case rows for the 16 amended canon ids trace_check reads.
- incG3 `examples/compute_examples.py` + `examples.json`: rerun on the tree the examples were
  made on (7b39eb8; unchanged script reproduced the committed file byte-identically first). The
  diff is: the 80-column OPEN ROADBLOCKS rule (80 cells), THREAD empty below 45 rows
  (+`suppressed`), `first_selectable_row` = 6, `content_w` + the 79-cell cell, the retro THREAD
  rows, `legend.79`.

## Final run

```
$ HOME=$(mktemp -d) python -c 'import taskboard; print(taskboard.__file__)'   # cwd /home/javierg/github/taskboard-wt/g34-integ
/home/javierg/github/taskboard-wt/g34-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider -rfE <the brief's 30 files> tests/test_present_milestone_row_at.py
...
FAILED tests/test_entries_app.py::test_tc_6363_r_without_a_selected_open_roadblock_writes_nothing[resolve_no_roadblock_e3-main]
FAILED tests/test_entries_app.py::test_tc_6363_r_without_a_selected_open_roadblock_writes_nothing[resolve_no_roadblock_e5-main]
FAILED tests/test_entries_app.py::test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage
FAILED tests/test_entries_app.py::test_tc_6365_no_target_writes_nothing[unknown_stage]
FAILED tests/test_entries_app.py::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo
FAILED tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck
6 failed, 1099 passed, 2 skipped in 852.91s (0:14:12)
$ HOME=$(mktemp -d) python -c 'import taskboard; print(taskboard.__file__)'
/home/javierg/github/taskboard-wt/g34-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider tests/test_stage_gantt_frame.py   # TC-6418's cross-check reworded after the run above collected it
24 passed in 71.98s (0:01:11)
```

## trace_check (repository root)

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md --base 597412a --src taskboard
SLICE  taskboard/report_deck.py changed since 597412a and no requirement file names it
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md
trace_check: 1 US, 59 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 597412a --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md
trace_check: 1 US, 61 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 597412a --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md
trace_check: 2 US, 120 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
```

incG3 alone reports `SLICE taskboard/report_deck.py` because the worktree holds both
increments: that file is incG4's (named in incG4's requirements). The combined run is clean but
for EVID.

## For the next workers

- A pilot test that sets `stage_sel` must hold the stage mode and pick a row the stage gantt draws, or the next repaint changes the selection.
- A new primary key costs the 80-column gantt/kanban bar a key now: TC-203 and TC-4752 pin the shed. The canon must amend LLR-4505.2 at the batch end.
- incG3's examples script runs only on 7b39eb8 with `prototypes/stages` (untracked): copy both to `/tmp` and never run it on the merged tree.

## Conductor follow-up: incG2 premises and survivors

Claude subagent, same worktree. Rulings: the integrator's item-9 proposal (accepted by the
conductor) and R-E4-1 (`00-e3-rulings.md`). No assertion was weakened, and no test was deleted
or skipped. Every node id from the first run still exists.

- **The 5 BLOCKED pilot nodes (item 9).** The impossible premises stay at layer 0 only
  (`tests/test_entries.py`, pure calls with that selection):
  - `e3`/`e5`: `test_tc_6363_...` (already there);
  - `nope`: `test_tc_6364_...` and `test_tc_6365_...` (already there);
  - `e5` target and plan: `test_tc_6364_...` and `test_tc_6366_...` (already there);
  - NEW `test_tc_6373_the_note_outcome_on_the_selected_note_e5`, which checks
    `strip.entry_outcome` on `e5` against `outcomes.note`.

  Each pilot node now runs on a row the gantt draws, with the same target, selected with the
  real keys (`3`, then `down`/`up`; new helpers `_rows`, `_on_row`, `_on_twin_row` in
  `tests/test_entries_app.py`). `_on_twin_row` asserts three things: the entry is NOT drawn,
  the row IS drawn, and `entry_target` gives both the same project and stage.
  - TC-6363 [e3], [e5]: `r: listo` on the `s2` stage row.
  - TC-6364/6366: the `s2` row with `p-portal` focused. The test also asserts that the focused
    project's current stage is not `s2`, so the landing proves `stage_sel` wins.
  - TC-6365 [unknown_stage]: the drawn `t-ghost` task row. Its stage `s9` is an unknown stage
    id, so it has no target either; both targets are asserted to be None.
  - TC-6373 note: committed from the `s2` row.
  - `02-test-cases-G2.md`: a ruling paragraph, plus the rows LLR-5716.3/2-3, 5717.1/3,
    5717.2/2, 5717.8/1 and 5719.2/3.
  - Every threshold is still covered: LLR-5716.3 5/5 and LLR-5717.2 6/6 at both layers;
    LLR-5717.1 13/13 at L; LLR-5717.3 3/3 and LLR-5719.2 10/10 at the pilot.
  - **Open for the conductor:**
    - The precedence «`stage_sel` over a *selected task*» cannot be reached at the pilot. In
      the gantt the selected task only mirrors a task row (LLR-5729.1). It stays covered by
      TC-6380's direct `_entry_selection` call (LLR-5717.8/2, partial).
    - The `unknown_stage` pilot twin shares `task_ghost_stage`'s data (`t-ghost`). It differs
      only in its route: the gantt's `stage_sel` instead of the swimlanes' selected task.
- **R-E4-1 F-1 (HLR-5713).** NEW `test_tc_6349_a_second_entry_strip_action_mounts_no_second_strip`
  calls `app.action_entry_strip()` twice and asserts ONE strip of kind `entry` (row
  LLR-5713.2/5).
  - The runner has no per-mutant selector, and a whole run would overwrite the first-pass
    transcript. So `incG2/evidence/e4-ruled-rerun.py` drives `mutant_runner.py` unchanged,
    with REPO = this worktree, OUT = scratch and the ruled subset.
  - Result: HLR-5713 KILLED.
- **R-E4-1 F-2 (LLR-5711.3).** The first-pass mutant, re-run unchanged, SURVIVES.
  - The probe shows every JSON non-list reads `()` under it, exactly as under the pristine
    reader. A number, float or bool raises at `len()`, and the catch-all turns that into `()`.
    A string or object yields only non-dict items, which are skipped. null stops at
    `raw is None`.
  - The NC was rewritten in `incG2/01-requirements.md`: the list check AND the catch-all
    dropped → `7` raises `TypeError` → TC-6343 RED. That mutant is KILLED.
  - Dropping the catch-all alone also SURVIVES, so the NC needs both halves.
  - The ruled section `== ruled re-run (conductor ruling R-E4-1, Claude subagent)` is appended
    to `incG2/evidence/e4-incG2-mutants.txt`. Its first 213 lines were checked unchanged by
    sha256.
- `trace_check --req incG2/01-requirements.md`: only `EVID` (no `04-validation.md` yet).

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c 'import taskboard; print(taskboard.__file__)'   # cwd /home/javierg/github/taskboard-wt/g34-integ
/home/javierg/github/taskboard-wt/g34-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider -rfE tests/test_entries.py tests/test_entries_app.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
........................................................................ [ 40%]
........................................................................ [ 80%]
....................................                                     [100%]
180 passed in 166.30s (0:02:46)
```
