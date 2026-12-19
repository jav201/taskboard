# E3 corrections — incR3a, the postmortem view (batch 2026-12-18-batch-02)

Corrector: one agent, targeted edits on the split records (R-E1-B9-7, R-E3-B9-17). Inputs:
`incR3/e3-review.md` (0 BLOCKER, 8 MAJOR, 11 MINOR), `00-e1-rulings.md` R-E1-B9-7..9,
`00-e3-rulings.md` R-E3-B9-17..21 and its E3-R3-3/-4/-6 rulings (binding; the conductor's rulings
override the reviewer's proposals where they differ; every other finding takes the reviewer's
proposal). R2's real `taskboard/postmortem.py` was read in `taskboard-wt/r2-impl` (`31f5e0f`,
read-only) to pin the field names; during this pass R2 was integrated in this worktree
(`713f033`, with `StageRow.size_end`), so the examples now run the integrated engine.
incR3b's findings are ruled in `incR3b/e3-corrections.md`.

Records written: `01-requirements.md`, `graph-baseline-R3a.cw.md`, `graph-R3a.cw.md`,
`02-test-cases-R3a.md`, `examples/compute_examples.py` (re-run: `examples.json` regenerated, never
typed), this file. `incR3/01-requirements.md` is now a pointer to incR3a and incR3b;
`incR3/e1-notes.md` got targeted edits (§1 R-E1-R3-1's order, §5's `?` line, a new §7 «E3
status»).

**Counts:** 14 HLR, 71 LLR, 14 AT — **85 requirements**; 4 source files and the README.

## Findings and the ruling applied

| finding | sev. | ruling applied | where |
|---|---|---|---|
| E3-R3-2 | MAJOR | R-E3-B9-19: R3a reads R2's `StageRow.size_end` and never calls `dates.add_workdays`; `stage_cells` takes no `Calendar`; with no size end every actual cell is `━`; the cross-check (working days in `(size_end, closed]` = R2's `delta`) added, 8 stages, 0 mismatches; `size_end` added to I-R3-1 | §1 Not in; header «The engine»; LLR-5975.3 (statement, threshold `formats.stage_past_no_size_end`, `r2_seam.size_end_check`, new NC); HLR-5975; Cross-increment seams (R2); graph `stage_cells` (no `cal`), header; script `stage_cells`, `size_end_check` (the E1 `models_add` / `add_workdays` removed); cases LLR-5975.3/3, /9 |
| E3-R3-3 | MAJOR | the end basis is read: `completed — last activity <day>` and `▼ last activity` for `last activity`; `<status> — closing day unknown`, no `▼`, end chip `—` and «to today» for `today`; the legend's `▼` words follow the basis (none for an open project) | Definitions *End basis*; HLR-5974; LLR-5973.4, LLR-5974.1, LLR-5974.6 (amended), new **LLR-5974.7** (TC-7491), LLR-5975.1; graph `end_mark` (new), `head_text`, `legend_text`, `ruler_texts`, `project_row_parts` (new); examples `frames.p-app.*` (basis `last activity`), `variants.basis_today_196x62`; cases LLR-5973.4/7, LLR-5974.6/4–6, LLR-5974.7/1–4 |
| E3-R3-4 | MAJOR | one None rule: an unknown count is `—`; an open project with no started stage shows «not started» in its chip (`—` under 11 cells), its right part and the head; no `None` is drawn; the NC formats `None` with an f-string | Definitions *Not started*, *Unknown*; LLR-5974.4 (rewritten as the cross-surface rule), LLR-5975.1, LLR-5975.2 (`—→<a>wd`); graph `num` (new, exported), `head_text`, `project_row_parts`, `project_cells`; examples `variants.unstarted.{initech_start_kept,initech_no_start}` (3 sizes, `holds_none` false), `formats.chips.actual_only`; cases LLR-5974.4/1–7 (the H tile is R3b's LLR-5985.2) |
| E3-R3-5 | MAJOR | R-E3-B9-20: over the postmortem no seat action but `quit` and `command_palette` runs, `A` `@` `%` `N` `n` included — a `PostmortemView` clause in `check_action` before the five-action early return; the palette runs only `q` there; the test arms cover every seat letter (`seat.held_keys`, 68, parametrized, plus the five by name); e1-notes §5 corrected | HLR-5982 (statement, NC), LLR-5982.8 (rewritten: keys and palette rows, 75 arms; NC = the E1 graph's change); §6 rows 10–11; graph `TaskboardApp.check_action`, `TaskboardApp.palette_run` (CHANGED); baseline `check_action` (the early return and the gap), `palette_run`; examples `seat.held_keys`, `seat.held_named`, `seat.pm_own_keys`; cases LLR-5982.8/1–9; `incR3/e1-notes.md` §5 |
| E3-R3-6 | MAJOR | the standing rule: (1) `?` on the postmortem opens its keys window, generated with the bindings and the key line from one tuple `PM_KEYS`; (2) shorter words — `⇥ ⇧⇥ Section`, `↑↓ j k pgup pgdn Scroll`, `H Report`, `o Open`, `? Keys`: at 80×24 `H` and `o` keep their words (only `?`'s word drops, its key stays; C-R3a-5); (3) the palette is accurate: `r`'s help reads «works in Gantt, Kanban or the P list» (new `Key.also`, `works_in` joins it; LLR-5903.7 amended), over `P`'s list the `r` row runs the list's `r`, over the postmortem the `H`, `o`, `?` rows name its own keys (`seat.palette_own`); (4) a case per surface | HLR-5972, HLR-5982; LLR-5972.1–.4 (amended), LLR-5973.5 (amended, NC = the E1 words), new **LLR-5982.9** (TC-7492), LLR-5982.8; Definitions *The postmortem's keys*; §6 rows 1, 8, 11, 13; Amended canon `LLR-5903.7`; README row (`o`, `?`); graph `PostmortemView.action_keys`, `PostmortemKeys.compose`, `works_in`, `[Interface: postmortem key line]`, `[Interface: KEYMAP seat]`; examples `constants.pm_keys`, `keys_window`, `key_line_80_keeps`, `seat.palette_help`, `seat.palette_refuse_view`, `seat.palette_own`, `seat.also`; cases LLR-5972.2/11, LLR-5972.3/3, LLR-5973.5/4, LLR-5982.8/9, LLR-5982.9/1–4 |
| E3-R3-7 | MAJOR | R-E3-B9-21 (R3a's part): the shared hostile fixture carries HTML and script payloads in the project name, a stage name, a roadblock text, an owner handle and the titles of an added and a slipped task, whose history R1's writer writes and R1's reader reads back (both titles reach the compilation); the view paints them literally | header (fixture); LLR-5981.4 (threshold, 6/6); examples `hostile.html_payloads`, `hostile.html_payload_fields`, `added_titles_seen`, `slipped_titles_seen`; script `hostile_project`; case LLR-5981.4/5. The page check (`html.parser`, Chromium) is R3b's |
| E3-R3-8 | MAJOR | R-E3-B9-17: the split holds by files; the order is R3a, then R3b; `postmortem_view.py` exports the pure names R3b imports (`axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`, `stage_names`, `task_stage`, the shared copy, `SCOPE_WORDS`, `KIND_LABEL`, `ROW_CAP`); TC-7460 moves to R3b (its integration case); R3a's LLR-5982.5 asserts only the file, its name, the toast and the offer, under the new id TC-7490 | header (the split); §1 Not in; LLR-5982.5; §6 (rows 2–6 «exported»); §8; Cross-increment seams (R3b); graph `[Interface: R3a exports]` and its edges; cases LLR-5982.5/1–3 (TC-7490); `incR3/01-requirements.md` (pointer), `incR3/e1-notes.md` §1 |
| E3-R3-9 | MINOR | fixed in place: the ROADBLOCKS rule reads `Summary.roadblocks`, `days_open`, `days_silent`; the ADDED tail `Summary.unforeseen` of `Summary.tasks`; the head's task count `Summary.tasks`; §1 states the one sum left (the per-stage tallies) | §1 Not in; LLR-5974.1, LLR-5976.1, LLR-5978.1; graph `roadblock_rows`, `added_rows`, `head_text`; script `sec_roadblocks`, `sec_added`, `head` |
| E3-R3-10 | MINOR | fixed in place: the foot names each count once, pluralised, on its own row: the reader's skipped lines (or «the history could not be read» with no record and skipped ≥ 1), R2's `skipped_records`, `skipped_entries`, `Phases.left_out` | HLR-5981; LLR-5981.3 (rewritten; NC = the E1 sum); LLR-5970.6 threshold; graph `foot_rows`; examples `variants.foot.*`, `skipped_foot`, `constants.foot_nouns`; cases LLR-5981.3/1–4 |
| E3-R3-11 | MINOR | the reviewer's second option: the right part's rule states «by the task's stage today» (`models.task_stage`), with a case where a task that left its stage drops out while the section's total stays 4 | LLR-5975.4 (statement, threshold); graph `per_stage` (new, exported), `added_rows`; baseline `task_stage`; examples `variants.tally_today`; cases LLR-5975.4/7–8 |
| E3-R3-12 | MINOR | fixed in place: the span holds the roadblocks' and the added tasks' days; a slip value farther than one span-width is left out and drawn `▸`/`◂` on its edge cell; a span that does not fit even at 7 days a cell is anchored on `hi`, the axis marked `◂`; a case at 80×24 with a two-year span | HLR-5973; LLR-5973.2 (overflow, NC), LLR-5973.3 (span, clip, NC), LLR-5973.4 (`◂`), LLR-5973.7, LLR-5979.2; graph `cols_for`, `axis_span`, `ruler_texts`, `slip_cells`; examples `variants.long_80x24`, `variants.slip_far_196x62`, `formats.slip_far`; cases LLR-5973.2/7, LLR-5973.3/11, LLR-5973.4/8, LLR-5979.2/3–4 |
| E3-R3-13 | MINOR | fixed in place: `(removed stage)` for a stage end with no title; `✓ r` only on a completed project that has a stage; over `P`'s list the refusal says «focus it in the kanban and press p» (`copy.refuse_no_stages_list`) | LLR-5971.2, LLR-5971.5, LLR-5979.2, HLR-5971; graph `slip_name` (new, exported), `ProjectPicker._project_line`, `TaskboardApp.open_postmortem`; examples `copy.removed_stage`, `copy.refuse_no_stages_list`, `copy_examples.refuse_no_stages_list_globex`, `picker.stageless_completed_line`; cases LLR-5971.2/1, LLR-5971.5/6, LLR-5979.2/5 |
| E3-R3-17 | MINOR | fixed in place under E3-R3-4's rule: no percent with planned 0 (`copy.right_closed_nopct`) | LLR-5974.4; graph `head_text`; script `head` |
| E3-R3-18 | MINOR | addendum for E4 (A-R3a-1) | Addenda |
| E3-R3-19 | MINOR | fixed in place: the markup census row is `partial` (a static scan); LLR-5982.8's arms cover the five acting keys and every seat key; TC-7460 left R3a | `02-test-cases-R3a.md` (LLR-5981.4/6, LLR-5982.8/1–9, LLR-5982.5/1–3) |
| E3-R3-1, -14, -15, -16 | — | R3b's (the page, the extraction) | `incR3b/e3-corrections.md` |

### Corrector's notes (no new ruling)

- **C-R3a-1, the engine.** R2 was integrated in this worktree during this pass (`713f033`). The
  first runs used R2's mirror with a declared stand-in for `size_end`; the stand-in was then
  removed and the script re-run on the integrated engine. Both runs gave the same values (the
  only differences: `provenance.engine` and `provenance.standin`, now empty). `trace_check`'s
  SLICE named `taskboard/plan.py` (R2's change since `d6d9681`): the slice table names R2's
  `postmortem.py` and `plan.py` as reused, unchanged here.
- **C-R3a-2, the per-stage tallies.** E1's script read `getattr(task, "stage_id")`, a field no
  `Task` has (the field is `stage`), so every task tally was 0. The script now reads the shipped
  `models.task_stage` (E3-R3-11). The slips tally sums R2's `SlipRow.slips` (dates moved later),
  the DATE SLIPS rule's unit, instead of counting rows: Desarrollo's right part reads `2 slips`
  (its end moved twice), not `1 slip`.
- **C-R3a-3, the foot row.** E1's foot took about 185 of 195 cells, so four named counts would be
  cut; they sit on their own row, `   ◌ …`, cut with `…`.
- **C-R3a-4, the hostile rows' stage names.** E1's script named the hostile roadblocks' stages
  from R2's board, not the hostile board (`—` in every row); fixed.
- **C-R3a-5, `?` on the key line.** With `? Keys` the line needs 79 cells; at 80×24 it has 78, so
  `?`'s word drops and its key stays. `H` and `o` keep their words, as ruled.
- **C-R3a-6, «not started».** The trigger is the ruling's «no started stage» (every
  `StageRow.start` None), even when R2 counts from the project's stored start
  (`initech_start_kept`: R2's start Oct 26, actual 39). The view then draws no actual for the
  project row and writes «not started».
- **C-R3a-7, `Key.also`.** The accurate scope needs the `P` list named beside the views; one
  defaulted field (`""`) read by `works_in` does it for every row, with no special case.

## Addenda for E4

- **A-R3a-1 (E3-R3-18).** TC-7464's TIMING line is read on the Windows CI. If the open passes the
  bound there, or the all-projects `H` total passes 2 s (R3b), the shared pass (I-R3-4) goes back
  to the conductor.
- **A-R3a-2, for the owner's review page.** The deviations from the round and from E1 this pass
  adds: the key line's words and `? Keys`; the `?` window; `✓ r` only with a stage; the end-basis
  words (`— last activity`, `— closing day unknown`, `▼ last activity`); «not started»; the
  tallies by each task's stage today and `n slips` as dates moved later; the foot's counts row;
  the two-year axis anchored on its last day with `◂`; the README row's new words (`o`, `?`).
- **A-R3a-3.** The R3a implementer lists every shipped test that compares `Key` by position or
  reads `Key._fields`, re-baselined with a comment naming LLR-5972.1, or states that none exists.
- **A-R3a-4.** A clipped slip value is written `<Mon D>` in the right part's chain, so a typo of
  another year (`2062-11-13`) reads as this year's `Nov 13` (`variants.slip_far_196x62.row`).
  Proposed for E4 or the owner: write a value outside the axis span with its year.
- **A-R3a-5.** The integration order: R3a lands first; TC-7460 (R3b) is RED until R3b lands.

## Checks run (pasted)

**Examples** — run twice from the worktree root, compared byte for byte:

```
wrote /home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR3a/examples/examples.json
engine: taskboard.postmortem
stand-in fields: none
size_end cross-check rows: 8 mismatches: []
key line at 80x24 keeps: {'Close': True, 'Section': True, 'Scroll': True, 'Report': True, 'Open': True, 'Keys': False}
reference compile of the hostile project (not stored): 0.021 s
R3A DETERMINISTIC
```

**Quoted keys** — every backticked `examples.json` key in `01-requirements.md`, both graphs and
the cases (placeholders `<size>`, `<p>`, `<view>`, `<width>` expanded): `checked 330, missing []`;
the cases' example-id column: `checked 198`, the 3 «missing» are wildcard paths
(`hostile.frames.*.owner_rows`, `.roadblock_rows`, `variants.unstarted.*.holds_none`) whose every
expansion resolves.

**Code-Wire lint** (`/home/javierg/github/taskboard/.venv/bin/python
/home/javierg/github/code-wire/tools/codewire_lint.py <graph>`):

```
$ codewire_lint incR3a/graph-baseline-R3a.cw.md
not read=0 nodes=37 entities=6 edges=18
$ codewire_lint incR3a/graph-R3a.cw.md
not read=0 nodes=57 entities=10 edges=82
```

**trace_check** (`/home/javierg/github/taskboard/.venv/bin/python
/home/javierg/.claude/skills/dev-flow/trace_check.py --req
".dev-flow/2026-12-18-batch-02/incR3a/01-requirements.md" --base d6d9681 --src taskboard`):

```
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR3a/01-requirements.md
trace_check: 1 US, 85 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 83 gap(s)
(TEST lines: 82)
```

Only TEST (the tests do not exist yet; 3 requirements are covered by shipped test ids they
cite) and EVID gaps remain; US, CASE and SLICE: 0. `incR3/01-requirements.md` defines no
requirement (`trace_check` exit 2, by design).

Every Python run used `HOME=$(mktemp -d)` and `PYTHONDONTWRITEBYTECODE=1`; no git command that
changes state was run; only `incR3/`, `incR3a/` and `incR3b/` were written.
