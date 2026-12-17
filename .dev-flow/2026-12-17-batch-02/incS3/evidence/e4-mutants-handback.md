# E4 mutant battery + canon case rows — incS3 (batch 2026-12-17-batch-02)

Runner: `.dev-flow/2026-12-17-batch-02/incS3/evidence/mutant_runner.py` (filled from
`/home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py`).
Transcript: `.dev-flow/2026-12-17-batch-02/incS3/evidence/e4-incS3-mutants.txt`.
Pristine scratch tree at `/home/javierg/.hermes/cache/scratch/tmp.CLaLd1MMtb` (never this worktree);
interpreter `/home/javierg/github/taskboard/.venv/bin/python`; every pytest process ran with HOME and
XDG dirs pointed at the scratch folder; per-mutant timeout 300 s.
All 45 anchors validated against the pristine files before the battery (count == 1 each, 0
ANCHOR-MISSING). Baseline on the pristine scratch tree: `tests/test_status_line.py` GREEN
(45 passed in 27.46s).

## Battery table

| mutant | target | test file | verdict |
|---|---|---|---|
| NC-HLR-5671 | TC_6181 or TC_6183 | tests/test_status_line.py | KILLED |
| NC-HLR-5672 | TC_6188 | tests/test_status_line.py | KILLED |
| NC-HLR-5673 | TC_6190 | tests/test_status_line.py | KILLED |
| NC-HLR-5674 | TC_6194 | tests/test_status_line.py | KILLED |
| NC-HLR-5675 | TC_6198 or TC_6201 | tests/test_status_line.py | KILLED |
| NC-HLR-5676 | TC_6202 or TC_6203 | tests/test_status_line.py | KILLED |
| NC-HLR-5677 | TC_6210 | tests/test_status_line.py | KILLED |
| NC-HLR-5678 | TC_6211 | tests/test_status_line.py | KILLED |
| NC-HLR-5679 | TC_6214 or TC_6215 | tests/test_status_line.py | KILLED |
| NC-LLR-5671.1 | TC_6181 | tests/test_status_line.py | KILLED |
| NC-LLR-5671.2 | TC_6182 | tests/test_status_line.py | KILLED |
| NC-LLR-5671.3 | TC_6183 | tests/test_status_line.py | KILLED |
| NC-LLR-5671.4 | TC_6184 | tests/test_status_line.py | KILLED |
| NC-LLR-5671.5 | TC_6185 | tests/test_status_line.py | KILLED |
| NC-LLR-5672.1 | TC_6186 | tests/test_status_line.py | KILLED |
| NC-LLR-5672.2 | TC_6187 | tests/test_status_line.py | KILLED |
| NC-LLR-5672.3 | TC_6188 | tests/test_status_line.py | KILLED |
| NC-LLR-5672.4 | TC_6189 | tests/test_status_line.py | KILLED |
| NC-LLR-5672.5 | TC_6216 | tests/test_status_line.py | KILLED |
| NC-LLR-5673.1 | TC_6190 | tests/test_status_line.py | KILLED |
| NC-LLR-5673.2 | TC_6191 or TC_6217 | tests/test_status_line.py | KILLED |
| NC-LLR-5673.3 | TC_6192 | tests/test_status_line.py | KILLED |
| NC-LLR-5674.1 | TC_6193 | tests/test_status_line.py | KILLED |
| NC-LLR-5674.2 | TC_6194 | tests/test_status_line.py | KILLED |
| NC-LLR-5674.3 | TC_6195 | tests/test_status_line.py | KILLED |
| NC-LLR-5674.4 | TC_6196 | tests/test_status_line.py | KILLED |
| NC-LLR-5675.1 | TC_6197 | tests/test_status_line.py | KILLED |
| NC-LLR-5675.2 | TC_6198 | tests/test_status_line.py | KILLED |
| NC-LLR-5675.3 | TC_6199 | tests/test_status_line.py | KILLED |
| NC-LLR-5675.4 | TC_6200 or TC_6219 | tests/test_status_line.py | KILLED |
| NC-LLR-5675.5 | TC_6201 | tests/test_status_line.py | KILLED |
| NC-LLR-5676.1 | TC_6202 | tests/test_status_line.py | KILLED |
| NC-LLR-5676.2 | TC_6203 | tests/test_status_line.py | KILLED |
| NC-LLR-5676.3 | TC_6204 | tests/test_status_line.py | KILLED |
| NC-LLR-5677.1 | TC_6205 or TC_6218 | tests/test_status_line.py | KILLED |
| NC-LLR-5677.2 | TC_6206 | tests/test_status_line.py | KILLED |
| NC-LLR-5677.3 | TC_6207 | tests/test_status_line.py | KILLED |
| NC-LLR-5677.4 | TC_6208 | tests/test_status_line.py | KILLED |
| NC-LLR-5677.5 | TC_6209 | tests/test_status_line.py | KILLED |
| NC-LLR-5677.6 | TC_6210 | tests/test_status_line.py | KILLED |
| NC-LLR-5678.1 | TC_6211 | tests/test_status_line.py | KILLED |
| NC-LLR-5678.2 | TC_6212 | tests/test_status_line.py | KILLED |
| NC-LLR-5678.3 | TC_6213 | tests/test_status_line.py | KILLED |
| NC-LLR-5679.1 | TC_6214 | tests/test_status_line.py | KILLED |
| NC-LLR-5679.2 | TC_6215 | tests/test_status_line.py | KILLED |

Counts: `KILLED=45  SURVIVED=0  TIMEOUT=0  NO-TESTS=0  mutants=45`
(kill count 45/45).

## Findings

- No SURVIVED, no TIMEOUT, no NO-TESTS, no ANCHOR-MISSING.

## Case rows added for the amended canon requirements

Trace check initially showed no CASE/TEST gaps for the 17 amended canon ids already parsed as
defined (their rows were present), plus two SLICE lines for the earlier increments' files carried
in this merged tree (`taskboard/strip.py`, `taskboard/modals.py`) and the expected EVID line. Added
a merged-tree note to `incS3/01-requirements.md` naming those two inherited files (incS3 does not
change them), and added the following rows to `incS3/02-test-cases-S3.md` mapping the remaining
ids named by the "Amended or superseded canon requirements" table to existing tests that verify
them (read before mapping):

| case | example id | test name | full or partial |
|---|---|---|---|
| LLR-202.2/1 | `colors.outcome`, `colors.suffix` | `test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue` | full |
| LLR-206.1/1 | `outcomes.phase_kept` | `test_AT_206_a_finished_task_says_it_keeps_its_row` | full |
| LLR-206.1/2 | `outcomes.phase_kept` | `test_TC_208_only_the_move_that_finishes_notifies` | full |
| LLR-310.1/1 | `outcomes.phase_counted` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| HLR-602/1 | `outcomes.phase_kept`, `outcomes.phase_reached` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| LLR-604.2/1 | `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| LLR-604.2/2 | `outcomes.cascade_band.118.line`, `outcomes.cascade_band.80.line` | `test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80` | full |
| HLR-605/1 | `outcomes.milestones_converted` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| HLR-605/2 | `outcomes.undo_milestones` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-1103.1/1 | `outcomes.undo_single` | `test_AT_1103_undo_names_the_single_task` | full |
| LLR-5015.3/1 | `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| LLR-5015.5/1 | `long.lines.80` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| LLR-5015.5/2 | `long_no_undo.lines.80` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| HLR-2202/1 | `short.lines.118` | `test_TC_6191_LLR_5673_2_board_switch_clears_outcome` | full |
| HLR-2202/2 | `short.lines.118` | `test_TC_6217_LLR_5673_2_failed_switch_restores_outcome` | full |
| LLR-5655.1/1 | incS1 `toasts.due_fri_118` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-5655.1/2 | incS1 `toasts.start_fri_118` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-5655.2/1 | incS1 `toasts.direct_due_today` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | full |
| LLR-5655.3/1 | incS1 `toasts.clear_due` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | full |
| LLR-5656.1/1 | incS1 `week.week_later.toast_118` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| LLR-5656.2/1 | incS1 `week.week_earlier.toast_118` | `test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade` | full |
| LLR-5656.3/1 | incS1 `week.refusal` | `test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing` | full |
| LLR-202.1/1 | `keybar.primary`, `keybar.more` | `test_TC_6214_LLR_5679_1_no_key_changes_and_bindings` | full |
| LLR-5651.1/1 | incS1 `keymap.delete_row` | `test_TC_6101_LLR_5651_1_delete_row_has_no_d_alias` | full |
| LLR-5651.2/1 | incS1 `keymap.d_w_W_rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | full |
| LLR-401.2/1 | `markup.text` | `test_TC_405_a_markup_off_notify_shows_the_raw_text` | full |
| LLR-5513.7/1 | `TC_5755` | `test_TC_5755_the_toast_text` | full |
| LLR-4405.7/1 | `TC_4547` | `test_TC_4547_nothing_to_undo` | full |
| LLR-4405.15/1 | `TC_4555` | `test_TC_4555_a_successful_undo_says_so` | full |
| LLR-5514.8/1 | `TC_5768` | `test_TC_5768_undo_when_the_task_is_gone` | full |

No new tests were needed: every amended clause maps to an existing test.

## Final trace_check output

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md --base 0b09a31 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md
trace_check: 1 US, 62 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

Only the expected EVID line remains.
