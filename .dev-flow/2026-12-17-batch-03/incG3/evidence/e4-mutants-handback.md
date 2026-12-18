# E4 mutant battery + amended-canon case rows — incG3 (batch 2026-12-17-batch-03)

**Verdict: 56/59 KILLED, 3 SURVIVED, 0 TIMEOUT, 0 NO-TESTS, 0 MUTANT-BROKEN, 0 ANCHOR-MISSING.**
**Job 2:** added 80 case rows for the 32 ids of §8. Wrote 4 tests for amended clauses that no test checked.

- Agent: Claude (Opus 5.5) subagent.
- Worktree: `taskboard-wt/g3-mut`, HEAD `21bfde0` (incG3+incG4 integrated GREEN).
- No product file was changed. No git command that changes state was run.
- Every python that imports `taskboard` ran with `HOME=$(mktemp -d)`. The runner gives each pytest its own fresh HOME.
- Nothing touched `~/.taskboard`, the clipboard (the fixture's `no_clipboard` is autouse) or another worktree.
- No run took the whole suite.

## What ran

1. **Runner.** `evidence/mutant_runner.py` is filled from the dev-flow template, with incG2's harness extensions:
   - several files per mutant;
   - a fresh HOME per run;
   - a pristine baseline;
   - the extra verdicts NO-TESTS and MUTANT-BROKEN.
2. **Mutants.** There is one mutant per NC of `01-requirements.md`: 9 HLR NCs and 50 LLR NCs (LLR-5721.1–.7 … LLR-5729.1–.9).
   - Each targets the TC id(s) its NC names, in the test file that defines them.
3. **Anchors.** `--validate` passed on the first run: 59 mutants, every anchor unique in its pristine file, 0 ANCHOR-MISSING.
4. **Battery.** It ran in the scratch copy `/tmp/incG3-mut-rn59Rq/tree`. The worktree was never edited.
   - `taskboard` was imported from the scratch tree.
   - The pristine baseline was green for all three files: 18, 18 and 17 targeted tests.
   - Transcript: `evidence/e4-incG3-mutants.txt`, written by the runner.
5. **Cause check.** `evidence/mutant_causes.py` re-ran all 59 mutants with `--tb=line` in a second scratch tree (`/tmp/incG3-why-Aj1v3F`). Output: `evidence/e4-incG3-mutant-causes.txt`.
   - All 56 kills fail on the observable their NC names.
   - 54 of them fail on an assertion.
   - Two raise, which is the observable their NC predicts:
     - LLR-5729.4: `TypeError` in the frame;
     - LLR-5729.6: `PermissionError` out of the key.
   - None fails because the mutant itself is broken.
   - The same 3 mutants survived again: the result is stable.

**Variant rule.** It follows incG2's rule.
- An NC that names several alternatives gets its **first** alternative.
- Some HLR NCs restate a defect an LLR mutant already realises. Each of those goes to a different code site or mechanism:
  - HLR-5721: `_stage_scope` keeps projects with no stages. LLR-5721.4 is at `render_view`.
  - HLR-5722: the `_stage_cells` call. LLR-5722.2 is the tone table.
  - HLR-5724: `_roadblock_order`. LLR-5724.3 is the rows loop.
  - HLR-5725: AHEAD gets a reference day 3 days before TODAY. LLR-5725.1 drops the `>= today` filter.
  - HLR-5727: the `render_view` call. LLR-5727.1 is inside `views._stage_scope`, and LLR-5727.7 is at `enter_lens`.
  - HLR-5728: the row builder ignores the fold. LLR-5728.1 is the fold loop, and LLR-5728.4 sizes the room at 62 rows.
  - HLR-5729: `_literal_cell` returns the raw cut. LLR-5729.3 is `escape`.

**LLR-5729.7** ("run the stage move on the shipped gantt") removes **both** no-stages gates of `action_stage_move`.
- Removing only the stage-mode gate would be an equivalent mutant: the `if not order` gate refuses a project with no stages with the same words.

## Battery

| mutant (NC) | target · file | mutated | verdict | first failure (mutant_causes) |
|---|---|---|---|---|
| HLR-5721 stage gantt for a project with no stages | `TC_6384` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:144: AssertionError |
| HLR-5722 blocked stage's bar in its project hue (at the _stage_cells call) | `TC_6386` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:287: AssertionError |
| HLR-5723 omit the open roadblocks' lanes | `TC_6390` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:427: assert None is not None |
| HLR-5724 skip a roadblock with no owner (at the roadblock order) | `TC_6394` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:149: AssertionError |
| HLR-5725 include a past event in AHEAD (reference day before TODAY) | `TC_6396` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:219: AssertionError |
| HLR-5726 drop THREAD at 196x62 | `TC_6398` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:280: AssertionError |
| HLR-5727 ignore the lens and focus, draw only the open board (render_view) | `TC_6401` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:418: AssertionError |
| HLR-5728 never fold (the row builder draws fold 0 at every level) | `TC_6407 or TC_6409` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:510: AssertionError |
| HLR-5729 feed a bracketed title through the markup parser (raw cut) | `TC_6413 or TC_6414` · test_stage_gantt_keys.py | views.py | **KILLED** | test_stage_gantt_keys.py:515: AssertionError |
| LLR-5721.1 always draw the blocked-stages part (0 blocked stages) | `TC_6381` · test_stage_gantt_frame.py | views.py | **SURVIVED** | — (stays green) |
| LLR-5721.2 axis fitted to the open tasks' due dates, not stages and entries | `TC_6382` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:83: AssertionError |
| LLR-5721.3 draw a task under its project rather than its stage | `TC_6383` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:97: AssertionError |
| LLR-5721.4 route every gantt through the stage frame (render_view) | `TC_6384` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:144: AssertionError |
| LLR-5721.5 month row marks the selected task's project milestones as shipped | `TC_6480` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:210: AssertionError |
| LLR-5721.6 branch the actions on view_mode == gantt alone | `TC_6481` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:85: assert (None is not None) |
| LLR-5721.7 leave the unstaged tasks out of the body | `TC_6492` · test_stage_gantt_keys.py | views.py | **KILLED** | test_stage_gantt_keys.py:121: AssertionError |
| LLR-5722.1 blocked stage glyph in the project hue | `TC_6385` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:258: AssertionError |
| LLR-5722.2 whole bar in the project hue for a blocked stage (tone table) | `TC_6386` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:287: AssertionError |
| LLR-5722.3 draw no overrun run | `TC_6387` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:325: AssertionError |
| LLR-5723.1 a LOG row for every stage, entries or not | `TC_6388` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:379: AssertionError |
| LLR-5723.2 resolved roadblocks drawn over notes | `TC_6389` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:415: AssertionError |
| LLR-5723.3 silent roadblock's missed-date diamond in soon | `TC_6390` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:437: AssertionError |
| LLR-5723.4 index the field with the out-of-range cell | `TC_6391` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:481: AssertionError |
| LLR-5724.1 roadblocks sorted by opening date | `TC_6392` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:96: AssertionError |
| LLR-5724.2 omit `was <md next>` after NO FOLLOW-UP | `TC_6393` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:119: assert None is not None |
| LLR-5724.3 render no row when the owner is None (rows loop) | `TC_6394` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:149: AssertionError |
| LLR-5724.4 keep the 180-column layout below 180 columns | `TC_6395` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:171: AssertionError |
| LLR-5725.1 include the silent roadblock's past follow-up date | `TC_6396` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:219: AssertionError |
| LLR-5725.2 draw a partial piece cut with an ellipsis | `TC_6397` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:241: AssertionError |
| LLR-5726.1 always pick the first roadblock by board order | `TC_6398` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:280: AssertionError |
| LLR-5726.2 silent line's days as the opening age | `TC_6399` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:298: AssertionError |
| LLR-5726.3 omit the stakeholder's email | `TC_6400` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:332: AssertionError |
| LLR-5726.4 draw THREAD whenever a roadblock is open (no 45-row gate) | `TC_6482` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:357: AssertionError |
| LLR-5726.5 draw every follow-up | `TC_6483` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:380: AssertionError |
| LLR-5727.1 compose the scope from the open board only (views._stage_scope) | `TC_6401` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:418: AssertionError |
| LLR-5727.2 F cycles the board's projects whether staged or not | `TC_6402` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:176: AssertionError |
| LLR-5727.3 a finished project treated as active in a multi-project scope | `TC_6403` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:437: assert None is not None |
| LLR-5727.4 RETRO block drawn with the OPEN ROADBLOCKS list | `TC_6404` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:478: AssertionError |
| LLR-5727.5 omit the held count | `TC_6405` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:492: AssertionError |
| LLR-5727.6 filtered_board(board, query) as the stage scope | `TC_6406` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:534: AssertionError |
| LLR-5727.7 keep the open-board scope after the pick (enter_lens) | `TC_6484` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:204: AssertionError |
| LLR-5727.8 esc clears the focus before the search | `TC_6485` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:219: AssertionError |
| LLR-5727.9 hand incG2 selected_task_id instead of stage_sel | `TC_6486` · test_stage_gantt_keys.py | app.py | **SURVIVED** | — (stays green) |
| LLR-5727.10 draw every resolved roadblock and every read-back line | `TC_6487` · test_stage_gantt_lower.py | views.py | **KILLED** | test_stage_gantt_lower.py:564: AssertionError |
| LLR-5728.1 pick fold 0 always | `TC_6407` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:510: AssertionError |
| LLR-5728.2 legend pinned above the lower half | `TC_6408` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:539: AssertionError |
| LLR-5728.3 pad a row only to width - 1 | `TC_6418` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:569: AssertionError |
| LLR-5728.4 one fold for every size (room sized for 62 rows) | `TC_6410` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:595: AssertionError |
| LLR-5728.5 omit the folded count | `TC_6488` · test_stage_gantt_frame.py | views.py | **KILLED** | test_stage_gantt_frame.py:629: AssertionError |
| LLR-5728.6 slice the frame at height - 1 rows | `TC_6409` · test_stage_gantt_frame.py | views.py | **KILLED** | stage_gantt_fixture.py:656: AssertionError |
| LLR-5729.1 keep the selection on a task whose row the fold dropped | `TC_6411` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:321: AssertionError |
| LLR-5729.2 bind another key (alt+s) for the stage gantt | `TC_6412` · test_stage_gantt_keys.py | keymap.py | **KILLED** | test_stage_gantt_keys.py:423: AssertionError |
| LLR-5729.3 cut name painted through rich.markup.escape after rstrip | `TC_6413` · test_stage_gantt_keys.py | views.py | **SURVIVED** | — (stays green) |
| LLR-5729.4 date.fromisoformat on the stored stage dates without a guard | `TC_6414` · test_stage_gantt_keys.py | views.py | **KILLED** | views.py:4246: TypeError: fromisoformat: argument must be str |
| LLR-5729.5 `<` from no stage clamps to the first stage | `TC_6420` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:641: AssertionError |
| LLR-5729.6 save without the try/rollback | `TC_6489` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:680: PermissionError: [Errno 13] Permission denied |
| LLR-5729.7 run the stage move on the shipped gantt (both no-stages gates gone) | `TC_6490` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:707: AssertionError |
| LLR-5729.8 record the move with _snapshot(task) alone | `TC_6491` · test_stage_gantt_keys.py | app.py | **KILLED** | test_stage_gantt_keys.py:738: AssertionError |
| LLR-5729.9 stage move bound to shift+comma | `TC_6419` · test_stage_gantt_keys.py | keymap.py | **KILLED** | test_stage_gantt_keys.py:451: AssertionError |

## Findings: the SURVIVED mutants

### F-1 — LLR-5721.1: TC-6381 cannot see the "always draw `0 blocked stages`" alternative

- **Mutant:** in `_stage_summary`, `if blocked:` → `if True:`. This is the NC's first alternative.
- **Why it survives:** TC-6381 reads `headers.<scope>.right` for five scopes. None of them has 0 blocked stages:
  - project, board and `# acme`/`*` have ▲1 or ▲2;
  - retro shows `finished · read back`, so the summary is never drawn there.
- **What stays unchecked:** the LLR's clause "each part omitted when its count is 0".
- **Suggested fix:** add a scope with no blocked stage, for example App móvil focused, and assert that its right summary does not start with `▲`.
- The NC's second alternative (omit the focus suffix) would be caught. It was not run, per the variant rule.

### F-2 — LLR-5727.9: TC-6486 never reads the selection the strip receives

- **Mutant:** in `_entry_selection`, `sel = getattr(self, "stage_sel", None)` → `sel = ("task", self.selected_task_id)`. This is "hand incG2 `selected_task_id` instead of `stage_sel`".
- **Why it survives:** TC-6486 checks only two things: `app.stage_sel` is unchanged, and one strip opened.
- **What stays unchecked:** what incG2's strip is handed. With s3 selected, the mutant hands the strip a task or project target, never `["stage", "p-portal", "s3"]`, and the test stays green.
- **Suggested fix:** assert `app._entry_selection() == as_key(t[name])`, or assert on the strip's echo target, for `stage_s3` and `open_e4`.

### F-3 — LLR-5729.3: TC-6413 cannot see the prototype's `escape(fit(...).rstrip())` paint

- **Mutant:** `_literal_cell` returns `escape(cut.rstrip())`.
- **Why it survives (cause 1):** in the product, almost every `_literal_cell` result is followed straight away by a closing markup tag (`c(...)` appends `[/]`).
  - Rich reads `\\[/]` as one literal `\` plus the tag. So `escape` paints exactly what `_literal` paints on those surfaces.
  - Checked with rich: cell-then-tag gives `[Ops] «[b]x[/b]» \`.
- **Why it survives (cause 2):** the one surface where the doubled backslash shows is the head's focus suffix.
  - `c(" (focused: " + _literal_cell(...) + ")", "mut")` paints `(focused: [Ops] «[b]x[/b]» \\)`, with two backslashes.
  - TC-6413 misses it. `_literal_ok` checks only the **first** occurrence of the hostile name on a line, which is the board chip and is correct there.
  - `("(focused: " + H) in ls[0]` is a substring test, so it also holds with `\\`.
- **What stays unchecked:** the NC predicts 2 backslashes on the 12 surfaces. That does not hold in the product. The real exposure is the focus suffix only.
- **Suggested fix:** assert `("(focused: " + H + ")") in ls[0]`, or make `_literal_ok` check every occurrence.

No TIMEOUT. No other finding from the battery.

## Job 2 — amended-canon case rows

**trace_check reads none of incG3's §8 rows.**
- §8 rows open with `| **HLR-101 / …**`.
- trace_check's `DEF_RE` accepts `|\s*<id>` or `**<id>` at line start, but not `| **<id>`.
- Its parse lists none of the 32 amended ids. So it reported no CASE or TEST gap for them, even before any edit.
- incG2's §9 rows have no bold. That is why trace_check saw their first ids.
- **Flag for the conductor:** drop the `**` in §8, or teach `DEF_RE` to accept it, if the tool should see these rows.

**Rows added.** `02-test-cases-G3.md` has a new section, "Amended canon case rows (E4 mutant pass)".
- It holds 80 rows covering **every id of every §8 row**: 32 ids.
  - HLR-101, LLR-101.1, LLR-101.2;
  - HLR-102, HLR-207, HLR-205, LLR-101.3, LLR-101.6, LLR-207.1;
  - HLR-103, LLR-101.4;
  - HLR-104, LLR-101.9 (LLR-101.6 again: rows /5–/7);
  - HLR-105, LLR-101.10;
  - HLR-107, LLR-102.4;
  - HLR-108;
  - HLR-209, LLR-209.1;
  - HLR-602, LLR-602.1, HLR-4601;
  - HLR-006, LLR-006.1;
  - HLR-008, LLR-008.1;
  - HLR-5628, LLR-5628.3;
  - HLR-5624.5, LLR-5624.5;
  - LLR-5016.3.
- I read each cited test before citing it, and checked that all 26 cited test names exist.
- Three clauses are only **partly** covered:
  - HLR-103 /1: the tone of the shipped due chip is not asserted.
  - HLR-105 /2: the `accent` tone of the `today` label is not asserted.
  - HLR-5628 /4: for a lens with no stages, `stage_sel` None is asserted, but the shipped frame bytes are not.

**Tests written** for the clauses no test checked. They use lazy seam imports and the fixture's temp HOME. Each amendment only extends behaviour, so there was no RED-on-base run.

| test | file | clause |
|---|---|---|
| `test_HLR_107_LLR_102_4_a_selected_task_leaves_the_ruler_unechoed` | frame | With a task selected, the ruler is `ruler_project_196`: no `⟦━⟧` echo and no project label. The task row is reverse. |
| `test_HLR_209_LLR_209_1_weekend_ground_is_saturday_and_sunday_only` | frame | At 118×30 (k 1), with board calendar `MX` plus an added Monday, Sat/Sun cells are shaded and holiday weekdays are not. |
| `test_LLR_5016_3_the_help_legend_stays_the_shipped_gantt_legend` | frame | `legend_entries("gantt")` is identical with and without stages, and has no `roadblock`/`follow-up`/`LOG` entry. |
| `test_HLR_5624_5_LLR_5624_5_lens_refusals_on_every_stage_gantt_row` | keys | In `# acme`, `a` is refused on stage, task and roadblock rows under the lens title. `b` on a stage or roadblock row changes nothing. `b` on `ops:t-mesa` gives `stage_move.foreign`. No file is written. |

- All four pass on the worktree: 4 passed in 23.3 s, `-k "HLR_107 or HLR_209 or LLR_5016_3 or HLR_5624_5"`.
- Each one went RED when its clause was broken in a scratch copy (`/tmp/incG3-newtests-jOYn8z`), each on its own assertion:
  - an echo on the day row → `frame.py:699`;
  - `ax.weekends(board_calendar(board))` → `:742`, Nov 16 shaded;
  - a stage word in the gantt help → `:759`;
  - the stage gantt exempt from the board-wide refusal → `keys.py:811`.

## Final trace_check output

```
$ HOME=$(mktemp -d) .venv/bin/python trace_check.py --req .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md --base 597412a --src taskboard
SLICE  taskboard/report_deck.py changed since 597412a and no requirement file names it
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md
trace_check: 1 US, 59 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
exit=1
```

The SLICE line is incG4's file. This worktree merges incG3 and incG4, and `taskboard/report_deck.py` is named in `incG4/01-requirements.md`. With both requirement files, only the EVID lines remain:

```
$ HOME=$(mktemp -d) .venv/bin/python trace_check.py --req .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 597412a --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md
trace_check: 2 US, 120 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
exit=1
```

## Files

- New:
  - `evidence/mutant_runner.py`
  - `evidence/e4-incG3-mutants.txt`
  - `evidence/mutant_causes.py`
  - `evidence/e4-incG3-mutant-causes.txt`
  - `evidence/e4-mutants-handback.md`
- Changed:
  - `02-test-cases-G3.md`: +1 section, 80 rows.
  - `tests/test_stage_gantt_frame.py`: +3 tests.
  - `tests/test_stage_gantt_keys.py`: +1 test.
