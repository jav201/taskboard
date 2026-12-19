# E4 mutant battery, P0 (notice tray) and P1 (Plan engine), batch 2026-12-18-batch-01

Worktree `mut-p01` (branch e4/mut-p01, feat/ux-a-batch8-plan 2f76bed, GREEN). Runner: `e4_mutants_p0p1.py` beside this file (adapted from `mutant_runner_template.py`; raw results in `e4-mutants-p0p1.json`).

## Totals

156 mutants over the 139 negative controls (a control with alternatives in the NC text has one mutant per alternative, `a`/`b`/`c`/`d`).

| result | count |
|---|---|
| KILLED | 145 |
| SURVIVED | 9 |
| TIMEOUT | 0 |
| NOT-APPLICABLE | 2 |

Method: all 155 anchors validated against the pristine files before the run (each matches exactly once; one anchor of the first draft was fixed and one mutant per 5802.1/5804.3b was rewritten after a first pass, both before any verdict counted). Each mutant is applied in one of 8 scratch trees under `/tmp/e4mut` (one mutant per tree at a time, `HOME` a fresh temp dir, `/home/javierg/github/taskboard/.venv/bin/python`), the mutated file is compiled first, then only the tests named by the requirement's TC id run (`-x -k TC_<n>`, 300 s timeout), then the file is restored. The three timing mutants (5821.15, 5829.2a/b, 5829.3) ran alone, after the parallel phase. Control: the unmutated scratch tree passes 264 P0 (1 skipped) and 141 P1 tests. First pass: the five LLR-5828 mutants errored at collection (a missing fixture folder in the scratch tree), the tree was fixed and the whole battery re-run from a fresh start; this table is the second run.

## Survivors (findings)

- **LLR-5826.1**: probable equivalent by analysis: the fit test and `short` compare working-day ends and `workdays_between`, and the bisection settles the start, so a non-working limit changes nothing observable
- **LLR-5803.7**: no test sees a lost board row; the removed `layer` line changes nothing the tests measure
- **LLR-5803.1d**: the 17 TC-6613 tests pass with the resize expiry disabled: another path ends the row on resize, or the case does not resize far enough
- **LLR-5806.2**: fixture gap: the fixture holds no roadblock whose follow-up is due tomorrow, so the NC cannot show
- **LLR-5807.1**: probable dead guard: the start routine does not run while the home is up, so removing the guard changes nothing
- **LLR-5804.3c**: the 2-row `StatusRow` is absorbed by its fixed-height container (`#statusbar`), the board keeps its rows
- **LLR-5806.4b**: the switch's live-group read is reached by another call as well, so skipping this one is not seen
- **LLR-5808.3**: probable equivalent: `check_action` returns False for `tray` with a screen pushed, so a priority binding passes the key on all the same
- **LLR-5813.2a**: test gap: the fixture's registry names equal the rows' board names, so a lookup by name finds the same entry; no case renames a board

## Not applicable

- LLR-5804.3a: structural variant (merging two widgets), no minimal edit; the two other variants of this NC are run (5804.3b, 5804.3c)
- LLR-5813.2c: n-a on Linux: the only killer, `test_TC_6671_LLR_5813_2_windows_path_case`, is a windows-latest test and is skipped here

## The table

`result` KILLED = the named tests went RED; SURVIVED = they stayed green; seconds = wall time of the pytest run.

| requirement | negative control (mutation) | anchor | tests run | result | seconds | note |
|---|---|---|---|---|---|---|
| LLR-5820.4 | any Unicode digit as a size | plan.py:48 | test_plan_grammar.py -k 'TC_6703' | KILLED | 1.4 |  |
| LLR-5820.6 | read only a leading | | plan.py:112 | test_plan_grammar.py -k 'TC_6705' | KILLED | 1.4 |  |
| LLR-5820.3 | w as 7 days | plan.py:34 | test_plan_grammar.py -k 'TC_6702' | KILLED | 1.4 |  |
| LLR-5820.2 | fold accents in the name | plan.py:196 | test_plan_grammar.py -k 'TC_6701' | KILLED | 1.4 |  |
| LLR-5820.5 | require '! ' with a space | plan.py:111 | test_plan_grammar.py -k 'TC_6704' | KILLED | 1.4 |  |
| LLR-5820.1 | split on \n only | plan.py:147 | test_plan_grammar.py -k 'TC_6700' | KILLED | 1.4 |  |
| LLR-5820.7 | read a size off a task title | plan.py:152 | test_plan_grammar.py -k 'TC_6706' | KILLED | 1.5 |  |
| LLR-5820.8 | record a problem for an empty task | plan.py:153 | test_plan_grammar.py -k 'TC_6707' | KILLED | 1.5 |  |
| LLR-5820.10 | a blank line ends the stage | plan.py:149 | test_plan_grammar.py -k 'TC_6709' | KILLED | 1.2 |  |
| LLR-5820.9 | match `by` case-sensitively | plan.py:171 | test_plan_grammar.py -k 'TC_6708' | KILLED | 1.2 |  |
| LLR-5821.1 | read 3 as a stage named 3 | plan.py:196 | test_plan_grammar.py -k 'TC_6711' | KILLED | 1.2 |  |
| LLR-5820.14 | with_solo removes only a leading '! ' | plan.py:250 | test_plan_grammar.py -k 'TC_6768' | KILLED | 1.2 |  |
| LLR-5820.11 | merge steps by name | plan.py:209 | test_plan_grammar.py -k 'TC_6710' | KILLED | 1.3 |  |
| LLR-5820.13 | with_size drops the size and writes no ~ | plan.py:235 | test_plan_grammar.py -k 'TC_6767' | KILLED | 1.3 |  |
| LLR-5820.12 | read ~ as a word of the name | plan.py:116 | test_plan_grammar.py -k 'TC_6766' | KILLED | 1.3 |  |
| LLR-5821.2 | cut the name to 80 | plan.py:200 | test_plan_grammar.py -k 'TC_6712' | KILLED | 1.4 |  |
| LLR-5821.5 | a bar with no stage above is a plain step | plan.py:201 | test_plan_grammar.py -k 'TC_6715' | KILLED | 1.2 |  |
| LLR-5821.3 | keep a size attempt in the name | plan.py:194 | test_plan_grammar.py -k 'TC_6713' | KILLED | 1.3 |  |
| LLR-5821.4 | clamp to 1..260 | plan.py:192 | test_plan_grammar.py -k 'TC_6714' | KILLED | 1.3 |  |
| LLR-5821.7 | give an early task to the next stage | plan.py:155 | test_plan_grammar.py -k 'TC_6717' | KILLED | 1.2 |  |
| LLR-5821.9 | cut the task title to 200 | plan.py:161 | test_plan_grammar.py -k 'TC_6719' | KILLED | 1.2 |  |
| LLR-5821.8 | tasks of a refused stage go to the last read step | plan.py:158 | test_plan_grammar.py -k 'TC_6718' | KILLED | 1.3 |  |
| LLR-5821.10 | no task cap | plan.py:163 | test_plan_grammar.py -k 'TC_6720' | KILLED | 1.2 |  |
| LLR-5821.6 | keep the 33rd stage | plan.py:203 | test_plan_grammar.py -k 'TC_6716' | KILLED | 1.5 |  |
| LLR-5821.11 | `by` alone reads as no line (no problem) | plan.py:181 | test_plan_grammar.py -k 'TC_6721' | KILLED | 1.2 |  |
| LLR-5821.14 | record every rule that fails (two entries per line) | plan.py:206 | test_plan_grammar.py -k 'TC_6724' | KILLED | 1.3 |  |
| LLR-5822.1 | one calendar for every board | plan.py:293 | test_plan_ladder.py -k 'TC_6726' | KILLED | 1.2 |  |
| LLR-5822.3 | use the end when there is no closed day | plan.py:299 | test_plan_ladder.py -k 'TC_6728' | KILLED | 1.2 | ruling R-E4-B8-11 records this NC as an equivalent mutant; the mutant written here (`closed or end`) is nevertheless killed by TC-6728, so nothing is left to rule |
| LLR-5822.2 | keep 0 working days | plan.py:285 | test_plan_ladder.py -k 'TC_6727' | KILLED | 1.3 |  |
| LLR-5821.12 | the later deadline wins | plan.py:173 | test_plan_grammar.py -k 'TC_6722' | KILLED | 1.5 |  |
| LLR-5822.4 | no 260 bound | plan.py:305 | test_plan_ladder.py -k 'TC_6729' | KILLED | 1.2 |  |
| LLR-5821.13 | keep the control characters | plan.py:148 | test_plan_grammar.py -k 'TC_6723' | KILLED | 1.5 |  |
| LLR-5822.5 | skip archived projects | plan.py:295 | test_plan_ladder.py -k 'TC_6730' | KILLED | 1.2 |  |
| LLR-5822.6 | list edge-day stages, counted from start - 1 day | plan.py:302 | test_plan_ladder.py -k 'TC_6769' | KILLED | 1.2 |  |
| LLR-5823.1 | run the ladder though a size is typed | plan.py:331 | test_plan_ladder.py -k 'TC_6731' | KILLED | 1.2 |  |
| LLR-5823.3b | drop 2-letter words | plan.py:39 | test_plan_ladder.py -k 'TC_6733' | KILLED | 1.2 |  |
| LLR-5823.4 | match the board by its name | plan.py:338 | test_plan_ladder.py -k 'TC_6734' | KILLED | 1.2 |  |
| LLR-5823.5 | default of 5 | plan.py:35 | test_plan_ladder.py -k 'TC_6735' | KILLED | 1.2 |  |
| LLR-5823.2 | match names exactly instead of words | plan.py:335 | test_plan_ladder.py -k 'TC_6732' | KILLED | 1.5 |  |
| LLR-5823.3a | keep `con` as a word | plan.py:44 | test_plan_ladder.py -k 'TC_6733' | KILLED | 1.5 |  |
| LLR-5823.6 | round half to even | plan.py:325 | test_plan_ladder.py -k 'TC_6736' | KILLED | 1.1 |  |
| LLR-5824.1 | first working day after TODAY | plan.py:478 | test_plan_schedule.py -k 'TC_6737' | KILLED | 1.2 |  |
| LLR-5824.2 | count calendar days in a span | plan.py:423 | test_plan_schedule.py -k 'TC_6738' | KILLED | 1.3 |  |
| LLR-5824.3 | follow only the group's first step | plan.py:435 | test_plan_schedule.py -k 'TC_6739' | KILLED | 1.3 |  |
| LLR-5824.6 | report fits true for no step | plan.py:476 | test_plan_schedule.py -k 'TC_6742' | KILLED | 1.2 |  |
| LLR-5825.1 | check busy intervals only (not earlier solo lines) | plan.py:426 | test_plan_schedule.py -k 'TC_6743' | KILLED | 1.3 |  |
| LLR-5824.4 | start an alongside step after the step above | plan.py:420 | test_plan_schedule.py -k 'TC_6740' | KILLED | 1.5 |  |
| LLR-5824.5 | report fits false with no deadline | plan.py:481 | test_plan_schedule.py -k 'TC_6741' | KILLED | 1.6 |  |
| LLR-5825.2 | wait counted in calendar days | plan.py:434 | test_plan_schedule.py -k 'TC_6744' | KILLED | 1.3 |  |
| LLR-5825.3 | apply the slot rule to every step | plan.py:424 | test_plan_schedule.py -k 'TC_6745' | KILLED | 1.4 |  |
| LLR-5825.5 | keep done stages as slots | plan.py:359 | test_plan_schedule.py -k 'TC_6747' | KILLED | 1.3 |  |
| LLR-5825.4 | compare calendar days (no working-day blocks) | plan.py:404 | test_plan_schedule.py -k 'TC_6746' | KILLED | 1.5 |  |
| LLR-5825.6 | keep out-of-reach slots | plan.py:364 | test_plan_schedule.py -k 'TC_6770' | KILLED | 1.3 |  |
| LLR-5826.1 | use the deadline as it is | plan.py:482 | test_plan_schedule.py -k 'TC_6748' | SURVIVED | 1.3 | probable equivalent by analysis: the fit test and `short` compare working-day ends and `workdays_between`, and the bisection settles the start, so a non-working limit changes nothing observable |
| LLR-5826.2 | keep the forward layout when it fits | plan.py:498 | test_plan_schedule.py -k 'TC_6749' | KILLED | 1.3 |  |
| LLR-5826.3 | end the plan on the limit, ignoring slots | plan.py:492 | test_plan_schedule.py -k 'TC_6750' | KILLED | 1.4 |  |
| LLR-5826.4 | short counted in calendar days | plan.py:499 | test_plan_schedule.py -k 'TC_6751' | KILLED | 1.3 |  |
| LLR-5826.5 | ignore busy intervals in the search | plan.py:487 | test_plan_schedule.py -k 'TC_6752' | KILLED | 1.2 |  |
| LLR-5826.6 | refuse a past deadline as a problem | plan.py:183 | test_plan_schedule.py -k 'TC_6753' | KILLED | 1.3 |  |
| LLR-5827.1 | return models.Stage values | plan.py:533 | test_plan_schedule.py -k 'TC_6754' | KILLED | 1.3 |  |
| LLR-5827.2 | use the step's index as its id | plan.py:528 | test_plan_schedule.py -k 'TC_6755' | KILLED | 1.3 |  |
| LLR-5827.3 | date tasks with the plan's finish | plan.py:538 | test_plan_schedule.py -k 'TC_6756' | KILLED | 1.3 |  |
| LLR-5828.1 | put solo before closed | models.py:1170 | test_stage_solo.py -k 'TC_6758' | KILLED | 1.4 |  |
| LLR-5828.2 | always write solo: false | models.py:1236 | test_stage_solo.py -k 'TC_6759' | KILLED | 1.2 |  |
| LLR-5827.4 | store closed as an empty string | plan.py:539 | test_plan_schedule.py -k 'TC_6757' | KILLED | 1.7 |  |
| LLR-5828.3 | read truthiness as solo | models.py:1236 | test_stage_solo.py -k 'TC_6760' | KILLED | 1.1 |  |
| LLR-5829.1 | read date.today() for the first day | plan.py:478 | test_plan_schedule.py -k 'TC_6763' | KILLED | 1.2 |  |
| LLR-5828.4 | the shipped loader drops solo | models.py:1274 | test_stage_solo.py -k 'TC_6761' | KILLED | 1.5 |  |
| LLR-5828.5 | normalise the payload alone (the shipped save) | models.py:1318 | test_stage_solo.py -k 'TC_6762' | KILLED | 1.6 |  |
| LLR-5801.5 | keep every notice | tray.py:140 | test_tray_model.py test_tray_app.py -k 'TC_6605' | KILLED | 1.6 |  |
| LLR-5801.1 | record only warnings | app.py:3518 | test_tray_model.py test_tray_app.py -k 'TC_6601' | KILLED | 2.7 |  |
| LLR-5801.4 | stop calling the toolkit | app.py:3510 | test_tray_app.py -k 'TC_6604' | KILLED | 2.4 |  |
| LLR-5802.1 | parse a markup-off message with the toolkit's markup, errors propagating | tray.py:118 | test_tray_model.py test_tray_app.py -k 'TC_6607' | KILLED | 1.7 |  |
| LLR-5801.2 | record outcomes through notify (a toast) | app.py:4236 | test_tray_app.py -k 'TC_6602' | KILLED | 2.7 |  |
| LLR-5802.2 | keep the raw message | tray.py:120 | test_tray_model.py test_tray_app.py -k 'TC_6608' | KILLED | 1.7 |  |
| LLR-5801.6 | persist the tray to ~/.taskboard/tray.json | tray.py:139 | test_tray_app.py -k 'TC_6606' | KILLED | 3.0 |  |
| LLR-5802.3 | let MarkupError propagate | tray.py:121 | test_tray_app.py -k 'TC_6609' | KILLED | 2.0 |  |
| LLR-5802.4 | keep the newlines | tray.py:110 | test_tray_model.py test_tray_app.py -k 'TC_6610' | KILLED | 1.9 |  |
| LLR-5802.6a | cut with len() (slice) instead of cells | tray.py:221 | test_tray_model.py test_tray_app.py -k 'TC_6612' | KILLED | 1.5 |  |
| LLR-5802.6b | paint a 2-cell warning glyph | tray.py:41 | test_tray_model.py test_tray_app.py -k 'TC_6612' | KILLED | 1.6 |  |
| LLR-5802.5a | keep 5000 cells (raise the cap) | tray.py:30 | test_tray_app.py -k 'TC_6611' | KILLED | 2.0 |  |
| LLR-5801.3 | take selected_task_id inside a lens | app.py:3735 | test_tray_app.py -k 'TC_6603' | KILLED | 5.0 |  |
| LLR-5802.5b | cut only the text, not the source | tray.py:128 | test_tray_app.py -k 'TC_6611' | KILLED | 2.5 |  |
| LLR-5803.1a | toast row at the last row (not H-3 on the clock seat) | tray.py:448 | test_tray_app.py -k 'TC_6613' | KILLED | 2.2 |  |
| LLR-5803.2a | drop the `  · y ` hint on the main screen | tray.py:44 | test_tray_model.py test_tray_app.py -k 'TC_6614' | KILLED | 1.6 |  |
| LLR-5803.3a | old toast width min(60, W // 2) | tray.py:187 | test_tray_model.py test_tray_app.py -k 'TC_6615' | KILLED | 1.5 |  |
| LLR-5803.3b | let the toast reach column 0 at 80 | tray.py:187 | test_tray_model.py test_tray_app.py -k 'TC_6615' | KILLED | 1.7 |  |
| LLR-5803.4 | cut the whole row (lose the hint) | tray.py:218 | test_tray_model.py test_tray_app.py -k 'TC_6616' | KILLED | 1.5 |  |
| LLR-5803.2b | draw the hint on a modal | app.py:3547 | test_tray_model.py test_tray_app.py -k 'TC_6614' | KILLED | 3.4 |  |
| LLR-5803.5a | queue B after A | app.py:3555 | test_tray_app.py -k 'TC_6617' | KILLED | 2.2 |  |
| LLR-5803.6 | paint y in the accent | tray.py:230 | test_tray_app.py -k 'TC_6618' | KILLED | 2.0 |  |
| LLR-5803.8 | query the screen unguarded | app.py:3537 | test_tray_app.py -k 'TC_6620' | KILLED | 1.4 |  |
| LLR-5803.7 | mount the toast docked in the default layer | tray.py:429 | test_tray_app.py -k 'TC_6619' | SURVIVED | 2.5 | no test sees a lost board row; the removed `layer` line changes nothing the tests measure |
| LLR-5804.1 | one form at every width | ribbon.py:159 | test_tray_model.py test_tray_app.py -k 'TC_6623' | KILLED | 1.4 |  |
| LLR-5804.3a | paint the counter inside #statusline (TC-6625) | - | - | NOT-APPLICABLE | 0 | structural variant (merging two widgets), no minimal edit; the two other variants of this NC are run (5804.3b, 5804.3c) |
| LLR-5803.9 | drop the rule that hides the toolkit toast | app.py:2966 | test_tray_app.py -k 'TC_6621 or TC_6622' | KILLED | 2.1 |  |
| LLR-5804.2a | draw `▲ 0 without follow-up` | ribbon.py:166 | test_tray_model.py test_tray_app.py -k 'TC_6624' | KILLED | 1.5 |  |
| LLR-5803.5b | one row per screen (do not end the other screens' rows) | app.py:3543 | test_tray_app.py -k 'TC_6617' | KILLED | 4.9 |  |
| LLR-5804.3b | give the outcome the whole row | ribbon.py:109 | test_tray_app.py -k 'TC_6625 or TC_6627' | KILLED | 2.3 |  |
| LLR-5804.4 | the `new` part in the accent | ribbon.py:173 | test_tray_app.py -k 'TC_6626' | KILLED | 2.3 |  |
| LLR-5804.2b | draw `y notices` on the stand-in | app.py:3569 | test_tray_model.py test_tray_app.py -k 'TC_6624' | KILLED | 3.2 |  |
| LLR-5804.5a | repaint only at the next outcome | app.py:3577 | test_tray_app.py -k 'TC_6628' | KILLED | 2.8 |  |
| LLR-5805.1 | count every notice as new | tray.py:143 | test_tray_app.py -k 'TC_6629' | KILLED | 2.2 |  |
| LLR-5804.6 | keep screen width - 11 | app.py:5492 | test_tray_model.py test_tray_app.py -k 'TC_6675' | KILLED | 3.1 |  |
| LLR-5803.1c | keep the toast 5 s | tray.py:31 | test_tray_app.py -k 'TC_6613' | KILLED | 13.0 |  |
| LLR-5804.5b | repaint only the main screen's counter | app.py:3561 | test_tray_app.py -k 'TC_6628' | KILLED | 4.9 |  |
| LLR-5805.3 | mark seen on close only | app.py:3691 | test_tray_app.py -k 'TC_6631' | KILLED | 2.5 |  |
| LLR-5803.1b | toast outcomes too | app.py:4236 | test_tray_app.py -k 'TC_6613' | KILLED | 14.3 |  |
| LLR-5805.4 | record a notice unseen while the panel is open | app.py:3517 | test_tray_app.py -k 'TC_6632' | KILLED | 2.8 |  |
| LLR-5805.2 | record outcomes unseen | app.py:4238 | test_tray_app.py -k 'TC_6630' | KILLED | 5.1 |  |
| LLR-5806.3 | skip bad boards silently | tray.py:162 | test_tray_model.py test_tray_app.py -k 'TC_6636' | KILLED | 1.6 |  |
| LLR-5806.1 | read only the open board | app.py:1075 | test_tray_model.py test_tray_app.py -k 'TC_6633 or TC_6634' | KILLED | 2.5 |  |
| LLR-5803.1d | keep the toast across a resize | tray.py:470 | test_tray_app.py -k 'TC_6613' | SURVIVED | 15.4 | the 17 TC-6613 tests pass with the resize expiry disabled: another path ends the row on resize, or the case does not resize far enough |
| LLR-5806.4a | read other boards through Board.load | app.py:1075 | test_tray_app.py -k 'TC_6637' | KILLED | 2.1 |  |
| LLR-5806.2 | list a roadblock due tomorrow | tray.py:169 | test_tray_app.py -k 'TC_6635' | SURVIVED | 3.5 | fixture gap: the fixture holds no roadblock whose follow-up is due tomorrow, so the NC cannot show |
| LLR-5807.3 | start toast for bad boards alone | app.py:3500 | test_tray_app.py -k 'TC_6642' | KILLED | 1.9 |  |
| LLR-5807.1 | show the start toast under the home | app.py:3485 | test_tray_app.py -k 'TC_6639' | SURVIVED | 2.5 | probable dead guard: the start routine does not run while the home is up, so removing the guard changes nothing |
| LLR-5807.2 | keep incG4's toolkit notify(timeout=60) | app.py:3501 | test_tray_app.py -k 'TC_6640 or TC_6641' | KILLED | 2.4 |  |
| LLR-5808.1 | leave y unbound | keymap.py:218 | test_tray_keys.py -k 'TC_6643' | KILLED | 2.0 |  |
| LLR-5808.4 | bar=True | keymap.py:218 | test_tray_keys.py -k 'TC_6646' | KILLED | 1.0 |  |
| LLR-5808.5 | bind Y | keymap.py:218 | test_tray_keys.py -k 'TC_6648' | KILLED | 1.0 |  |
| LLR-5808.2 | esc reaches the board first | app.py:6718 | test_tray_keys.py -k 'TC_6644' | KILLED | 3.0 |  |
| LLR-5809.1 | dock at full height | app.py:3672 | test_tray_app.py -k 'TC_6649 or TC_6650' | KILLED | 2.1 |  |
| LLR-5806.5 | recount only on `y` | app.py:6065 | test_tray_app.py -k 'TC_6638' | KILLED | 5.2 |  |
| LLR-5804.3c | give the counter its own row | ribbon.py:224 | test_tray_app.py -k 'TC_6625 or TC_6627' | SURVIVED | 14.3 | the 2-row `StatusRow` is absorbed by its fixed-height container (`#statusbar`), the board keeps its rows |
| LLR-5809.2 | keep the 56-column side panel at 80 | app.py:3668 | test_tray_app.py -k 'TC_6651' | KILLED | 2.1 |  |
| LLR-5809.3 | decide side or full only at open | app.py:3719 | test_tray_app.py -k 'TC_6652' | KILLED | 2.4 |  |
| LLR-5810.1 | omit esc from the title | tray.py:289 | test_tray_model.py test_tray_app.py -k 'TC_6653' | KILLED | 1.6 |  |
| LLR-5810.2 | list notices oldest first | tray.py:398 | test_tray_model.py test_tray_app.py -k 'TC_6654' | KILLED | 1.5 |  |
| LLR-5810.3 | print @ for no owner | tray.py:175 | test_tray_model.py test_tray_app.py -k 'TC_6655' | KILLED | 1.7 |  |
| LLR-5810.4 | always HH:MM | tray.py:337 | test_tray_model.py test_tray_app.py -k 'TC_6656' | KILLED | 1.7 |  |
| LLR-5810.5 | never expand the cursor notice | tray.py:348 | test_tray_model.py test_tray_app.py -k 'TC_6657' | KILLED | 1.6 |  |
| LLR-5806.4b | read only at start (no read after a board switch) | app.py:3904 | test_tray_app.py -k 'TC_6637' | SURVIVED | 8.7 | the switch's live-group read is reached by another call as well, so skipping this one is not seen |
| LLR-5810.7 | cursor on the accent | tray.py:284 | test_tray_app.py -k 'TC_6659' | KILLED | 2.7 |  |
| LLR-5810.6 | ` · u undo` on every outcome | tray.py:346 | test_tray_app.py -k 'TC_6658' | KILLED | 3.7 |  |
| LLR-5811.2 | keep the last cursor on open | app.py:3693 | test_tray_app.py -k 'TC_6661' | KILLED | 3.1 |  |
| LLR-5811.4 | keep the index, not the row | app.py:3583 | test_tray_app.py -k 'TC_6664' | KILLED | 3.3 |  |
| LLR-5811.3 | scroll the title away | tray.py:418 | test_tray_app.py -k 'TC_6663' | KILLED | 4.0 |  |
| LLR-5811.5 | select on click without the jump | app.py:3728 | test_tray_app.py -k 'TC_6665' | KILLED | 2.7 |  |
| LLR-5811.1 | wrap the cursor around | app.py:3724 | test_tray_app.py -k 'TC_6660 or TC_6662' | KILLED | 4.8 |  |
| LLR-5808.3 | bind y with priority | keymap.py:218 | test_tray_keys.py -k 'TC_6645 or TC_6647' | SURVIVED | 9.4 | probable equivalent: `check_action` returns False for `tray` with a screen pushed, so a priority binding passes the key on all the same |
| LLR-5811.6 | swallow every key while the panel is open | app.py:3126 | test_tray_app.py -k 'TC_6666' | KILLED | 2.7 |  |
| LLR-5813.1 | open the board through Board.load | app.py:3765 | test_tray_app.py -k 'TC_6670' | KILLED | 3.1 |  |
| LLR-5812.2 | skip the board switch | app.py:3775 | test_tray_app.py -k 'TC_6669' | KILLED | 4.3 |  |
| LLR-5813.3 | call the shipped task jump unguarded | app.py:3780 | test_tray_app.py -k 'TC_6672' | KILLED | 4.3 |  |
| LLR-5813.2a | look the board up by name | app.py:3767 | test_tray_app.py -k 'TC_6671' | SURVIVED | 5.0 | test gap: the fixture's registry names equal the rows' board names, so a lookup by name finds the same entry; no case renames a board |
| LLR-5813.2b | say 'no longer one of your boards' for the --open board | app.py:3769 | test_tray_app.py -k 'TC_6671' | KILLED | 4.9 |  |
| LLR-5813.2c | compare path strings | app.py:3767 | test_tray_app.py -k 'TC_6671' | NOT-APPLICABLE | 5.0 | n-a on Linux: the only killer, `test_TC_6671_LLR_5813_2_windows_path_case`, is a windows-latest test and is skipped here |
| LLR-5813.4 | say nothing on a refusal | app.py:3761 | test_tray_app.py -k 'TC_6673' | KILLED | 2.7 |  |
| LLR-5811.7 | close before details (enter opens details, not the jump) | app.py:7005 | test_tray_app.py -k 'TC_6676' | KILLED | 7.3 | only the second half of the NC; the first half (action run with the panel open) is covered by the same test |
| LLR-5812.1 | close the panel after any jump | app.py:3802 | test_tray_app.py -k 'TC_6667 or TC_6668' | KILLED | 7.0 |  |
| LLR-5813.5 | say `Nothing to go to` | app.py:3753 | test_tray_app.py -k 'TC_6674' | KILLED | 2.8 |  |
| LLR-5821.15 | rescan lines for each task line (quadratic) | plan.py:151 | test_plan_grammar.py -k 'TC_6725' | KILLED | 36.9 |  |
| LLR-5829.2a | search the window day by day (no bisection) | plan.py:454 | test_plan_schedule.py -k 'TC_6764' | KILLED | 5.0 |  |
| LLR-5829.2b | fold every history name on each call | plan.py:335 | test_plan_schedule.py -k 'TC_6764' | KILLED | 3.2 |  |
| LLR-5829.3 | count every day of every span before the bound | plan.py:282 | test_plan_ladder.py -k 'TC_6765' | KILLED | 21.1 |  |

## Re-run (mutfix pass, R-E4-B8-20)

The 9 survivors only, plus LLR-5804.3a from the n/a re-check. The first pass above is kept
unchanged. Runner: `e4_mutfix_p0p1.py rerun`, which uses this runner's own anchors and
`run_one`; raw results are in `e4-mutfix-p0p1.json`. The run is on the mutfix tree, and the
details are in `e4-mutfix-p0p1.md`. Totals of the 156:
- 153 killed: the first pass's 145, the 7 survivors closed with a test, and LLR-5804.3a, an
  earlier n/a;
- 1 equivalent (LLR-5808.3);
- 1 removed as dead code (LLR-5807.1);
- 1 n/a (LLR-5813.2c, which runs on windows-latest).

| requirement | negative control (mutation) | anchor | tests run | result | seconds | fix |
|---|---|---|---|---|---|---|
| LLR-5826.1 | use the deadline as it is | plan.py:482 | test_plan_schedule.py -k 'TC_6748' | KILLED | 0.8 | (a) `test_tc_6748_the_search_window_counts_back_from_the_limit`: the window's cap shows the limit |
| LLR-5803.7 | mount the toast docked in the default layer | tray.py:429 | test_tray_app.py -k 'TC_6619' | KILLED | 3.1 | (a) `test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[…]`: the dialog moves on the modal and the task form |
| LLR-5803.1d | keep the toast across a resize | tray.py:470 | test_tray_app.py -k 'TC_6613' | KILLED | 14.5 | (a) `test_TC_6613_LLR_5803_1_any_resize_ends_the_row[wider, shorter]` |
| LLR-5806.2 | list a roadblock due tomorrow | tray.py:169 | test_tray_model.py test_tray_app.py -k 'TC_6635' | KILLED | 1.2 | (a) `test_TC_6635_LLR_5806_2_only_today_is_due` (the fixture gap closed) |
| LLR-5807.1 | show the start toast under the home | - | - | ANCHOR-MISSING | 0 | (c) dead guard removed from `app.py` `_open_board`; the requirement's tests are GREEN |
| LLR-5804.3c | give the counter its own row | ribbon.py:224 | test_tray_app.py -k 'TC_6625 or TC_6627' | KILLED | 9.8 | (a) `test_TC_6627_LLR_5804_3_each_row_its_own[…]`: the key bar is pushed out |
| LLR-5806.4b | read only at start (no read after a board switch) | app.py:3905 | test_tray_app.py -k 'TC_6637' | KILLED | 5.8 | (a) `test_TC_6637_LLR_5806_4_switch_rereads` |
| LLR-5808.3 | bind y with priority | keymap.py:218 | test_tray_keys.py -k 'TC_6645 or TC_6647' | SURVIVED | 8.0 | (b) equivalent: `check_action` gates priority and plain alike; probe identical; also pinned in structure by TC-6646 |
| LLR-5813.2a | look the board up by name | app.py:3768 | test_tray_app.py -k 'TC_6671' | KILLED | 6.9 | (a) `test_TC_6671_LLR_5813_2_board_found_by_path_not_name[renamed, name_taken]` |
| LLR-5804.3a | paint the counter inside #statusline, approximated (`#statusline` paints the counter after the outcome) | ribbon.py:132 | test_tray_app.py -k 'TC_6625' | KILLED | 1.9 | n/a re-checked: a minimal edit exists; the shipped TC-6625 kills it |
| LLR-5813.2c | compare path strings | app.py:3768 | test_tray_app.py -k 'TC_6671' | NOT-APPLICABLE | - | re-checked: its killer runs on windows-latest (no skip but `os.name != "nt"`, CI runs the whole suite there) |
