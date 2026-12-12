Review complete. One pass, design+security lens, no files changed. Increment: incC2, the counters setting (US-5402, R-E1-8..13). No incC2 code exists; every line cited is the base tree `taskboard/` or the increment's own design docs.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-C2-1 | design-gap | MAJOR | The shared counter's signature is pinned two ways. I-C2-2 and R-E1-32 give `counter_days(a, b, board, task=None, *, project_id=None)` (the project-level counter counts in `project_calendar(board, project_id)`), but the proto graph pins `counter_days` as `date a; date b; Board board; Task task` (no default, no `project_id`), and the slice table row 14 writes `counter_days(a, b, board, task) -> int`. Worse, the proto's `_due_fact` node says `n = counter_days(today, d, board, task)` while its own `in` list is `date d; date today; Board board` — the `task` it references does not exist there (it is a project due, R-E1-32). An implementer following the graph/slice cannot implement R-E1-32. | interfaces.md:43-52 (I-C2-2); 00-e1-rulings.md:186-191 (R-E1-32); graph-proto-C2.cw.md:15-21 (counter_days), :47-53 (_due_fact); 01-requirements.md:322,332 | Align graph-proto `counter_days` and slice row 14 with I-C2-2/R-E1-32: `counter_days(a, b, board, task=None, *, project_id=None)`; `_due_fact` passes `project_id`, never a task. Update the graph node and the slice signature. |
| E3-C2-2 | design-gap | MAJOR | Two listed counter sites have project-scoped callers that "gains `board`/`task`" cannot serve. `gantt_due_chip` is called for a task (views.py:3812) AND for a project's due on the gantt span row (views.py:3757, `g.project.due_date` — no task); `_present_due` is called for a task (views.py:7556, 7710) AND for a project's due in the present header (views.py:7917, `p.due_date` — no task). R-E1-32 names only `_due_fact` as the project-level counter, and the proto gives both functions a bare `task` parameter. The project callers need `project_id`, which is not ruled for them. | views.py:3757, 3812 (gantt_due_chip); views.py:7556, 7710, 7917 (_present_due); 00-e1-rulings.md:186-191 (R-E1-32 names `_due_fact` only); graph-proto-C2.cw.md:79-85, 95-101 | Extend R-E1-32 to name the gantt span row and the present project header as project-level counters; give `gantt_due_chip` and `_present_due` the same `task=None, *, project_id=None` shape, and record it in interfaces.md and the graph. |
| E3-C2-3 | design-gap | MAJOR | The `↵` (enter) cycle is assigned to the wrong seat. Slice row 15 and the proto's `action_setup_toggle` node both say `space` AND `↵` cycle the counters row, but `↵` never reaches `action_setup_toggle`: enter routes `action_details` → `action_setup_edit` (app.py:4714-4718), while `action_setup_toggle` is `space`-only (keymap.py:196). I-C1-4 and the test cases both put the `↵` dispatch in incC1's `action_setup_edit` branch, so the requirement's own slice table contradicts its pinned interface. Following the slice, TC-5555 (LLR-5412.5) fails. | 01-requirements.md:333 (row 15 "space/`↵` cycle"); graph-proto-C2.cw.md:127-133; app.py:4714-4718, 4381; keymap.py:195-196; interfaces.md:37 (I-C1-4); 02-test-cases-C2.md:143-144 | Move LLR-5412.5's change to `action_setup_edit` (app.py:4381) and add it to the slice table; correct the proto `action_setup_toggle` to "space only" and add the `↵` case to `action_setup_edit`. |
| E3-C2-4 | design-gap | MAJOR | The 17-unit slice undercounts the callers that must change. `_present_due` and `_agenda_when` "gain `board`/`task`", but their callers hold neither: `_present_stack`/`_present_heading` (views.py:7588-7608) and `_present_brief` (7708-7717) take no `board`, `_all_label` (7913) takes a project not a task, `_PresentGeo` (7066-7075) carries no `board` field, and `_person_when` (9535) passes only `(d, today)` to `_agenda_when`. `_due_fact` (slice row 4, "count in the unit; wd") needs `board` AND `project_id` but the row mentions no signature change at all. None of these intermediate seats is in the slice. | 01-requirements.md:322,326-328; views.py:7066-7075, 7588-7608, 7708-7717, 7913, 9535, 5859 | List the threaded seats in the slice (or add `board` to `_PresentGeo` and thread `board` through `_present_stack`/`_present_heading`/`_present_brief`/`_all_label`/`_person_when`); state that `_due_fact` gains `board` + `project_id`. |
| E3-C2-5 | design-gap | MINOR | The age sites clamp the signed `counter_days` to ≥ 0 (LLR-5413.3 "never negative"), but the proto notes the clamp and the unknown-stamp→no-token rule only for `card_cell` ("never negative; an unknown stamp keeps no token"), not for `_rail_cells` ("done Nd ago → done Nwd ago via counter_days(stamp, today, board, t)"). On a hostile/forward `phase_changed` stamp, `counter_days` is negative, so a literal reading of the `_rail_cells` node paints `done -3wd ago` — whereas today `days_in_phase` clamps to 0 and an unknown stamp renders nothing. | graph-proto-C2.cw.md:39-45 vs 111-117; models.py:885-893 (days_in_phase `max(0, …)`); 01-requirements.md:219-222 (LLR-5413.3) | Rule that every age site (`card_cell` AND `_rail_cells`) clamps the count to ≥ 0 and keeps unknown-stamp→empty; state it on both graph nodes. |
| E3-C2-6 | design-gap | MINOR | HLR traceability is wrong on two counts. (a) HLR-5416 (the perf floor) lists "Acceptance test(s): AT-5412", but AT-5412's own coverage line is "LLR-5413.2, .3, LLR-5414.1, .3" — it exercises none of the cost requirement, which is validated only by layer-0 TC-5591 and perf-suite TC-5592 (neither is an AT). (b) The test-cases table marks HLR-5412/5413/5414/5415 "full" via ATs that cover only a subset of their LLRs (AT-5411 covers 5412.1/.2/.3 of 5; AT-5412 covers 5413.2/.3 of 4 and 5414.1/.3 of 5; AT-5413 covers 5415.2 of 2), while HLR-5411/5416 are marked "partial" for the same kind of partial coverage. | 01-requirements.md:140 vs :306; 02-test-cases-C2.md:27-32 | Drop the AT-5412 trace from HLR-5416 (its validation is TC-5591/TC-5592); re-mark HLR-5412/5413/5414/5415 "partial", or add a note defining "full" = the designated black-box AT and move the subset coverage to the LLR rows. |

## Runs

Run 1 — recompute the examples (project interpreter, `holidays` 0.110):

```
$ /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-11-batch-01/incC2/examples/compute_examples.py > /tmp/c2_recompute.json
$ python -c "import json; a=json.load(open('/tmp/c2_recompute.json')); b=json.load(open('.../incC2/examples/examples.json')); print(a==b)"
recompute == examples.json: True
far_range: {"a":"2026-12-11","b":"2028-12-11","n_workdays_holidays_linear":491,
           "n_workdays_holidays_arithmetic":491,"arithmetic_matches_linear":true}
arithmetic_verified: True  mismatches: []
holidays near: ['2026-12-25','2027-01-01','2027-01-18']
```

Run 2 — every due/age example recomputed with the REAL `taskboard.dates` primitives (`Calendar`, `workdays_between`, `last_workday_on_or_before`), not the script's re-implementation, all match examples.json:

```
== due counters: real taskboard.dates gap rule vs examples.json ==
due 2026-12-11: real workdays=0 holidays=0   | examples wd=0 wh=0   | OK
due 2026-12-12: real workdays=0 holidays=0   | examples wd=0 wh=0   | OK   (Sat due read Fri -> 0 -> today, R-E1-11)
due 2026-12-13: real workdays=0 holidays=0   | examples wd=0 wh=0   | OK
due 2026-12-14: real workdays=1 holidays=1   | examples wd=1 wh=1   | OK
due 2026-12-18: real workdays=5 holidays=5   | examples wd=5 wh=5   | OK
due 2026-12-25: real workdays=10 holidays=9  | examples wd=10 wh=9  | OK
due 2027-01-01: real workdays=15 holidays=13 | examples wd=15 wh=13 | OK
due 2026-12-04: real workdays=-5 holidays=-5 | examples wd=-5 wh=-5 | OK
due 2026-12-07: real workdays=-4 holidays=-4 | examples wd=-4 wh=-4 | OK
== age counters ==
age 2026-12-08: real workdays=3 holidays=3   | examples wd=3 wh=3   | OK
age 2026-12-05: real workdays=5 holidays=5   | examples wd=5 wh=5   | OK   (Sat stamp)
age 2026-12-04: real workdays=5 holidays=5   | examples wd=5 wh=5   | OK
== far range 2026-12-11 -> 2028-12-11, workdays_holidays ==
real linear gap = 491 (examples far_range linear = 491)
== back() boundary: Saturday due read on Friday -> today (R-E1-11) ==
due 12-12 (Sat) from 12-11 (Fri), workdays = 0 (0 -> today)
```

Every threshold in LLR-5413.2/.3, LLR-5415.1/.2 and the far-range claim of LLR-5416.1 reproduces the committed `examples.json` values, and the real primitives agree with the examples' re-implementation.

Code-read verifications (no run needed): the counter sites and their real signatures match the base `views.py` line numbers in R-E1-9 and the slice table — `reldue_token`/`date_chip` already carry `board`+`task` (536, 613); `card_cell` (381) and `_rail_cells` (6014) have `board`+`task`; `band_milestone_facts` (5928), `_chainmap_tile`/`_chainmap_open_tile` (6728/6777) and `gantt_milestone_chip` (2830) already carry `board`+`task`; `_due_fact` (5859) and `_present_due` (7230)/`_agenda_when` (8232) take a bare date and are the seats the proto changes. `project_calendar(board, project_id)` already exists (models.py:2245) as the board-scoped stub, so R-E1-32 is implementable in incC2 with no forward dependency on incC3.

Security: `counter_mode` is a lenient reader (missing/non-dict/non-string/unknown/control-char → `calendar`), so hostile board JSON cannot raise; the unit never reaches markup — it maps to fixed Setup labels and a fixed `d`/`wd` suffix, and the count is an int. The far-range perf bound (≤60 `is_workday` calls, LLR-5416.1) is achievable by the arithmetic form the examples already prove equals the linear reference. No security finding in scope beyond E3-C2-5's forward-stamp edge.

## verdict: 0 BLOCKER, 4 MAJOR, 2 MINOR

## checks not run

- Full pytest / build: no incC2 code exists, and its base (incC1's calendar section) is not merged in this tree — `render_setup` is still the team setup (views.py:8673) and `_stage_setup_state` has no `calendar` key (app.py:2986-2995). The base suite would not exercise the counters row or the `wd` tokens.
- Textual pilot / black-box AT-5411..5414 and TC-5551..5555 key paths: require the built increment and a live TUI; AT-5411/TC-5555 additionally depend on incC1's four-section cursor layout, which is not present here.
- The `≤60 day-check` white-box bound (TC-5591): it instruments an implementation's `Calendar.is_workday` call count; with no implementation there is nothing to instrument. I verified only the observable equality (arithmetic == linear == 491) that the bound protects.
- The byte-identical golden-frame assertion (LLR-5413.1, TC-5561): requires rendering the base frames and the increment's frames side by side; not runnable without the built counter sites.
- The perf-floor suite (`tests/test_perf_floor.py`) with `workdays_holidays` on (LLR-5416.2): exercises render cost on the built increment; the setting has no effect on base, so the run would be vacuous.
- Full-tree secret/credential scan: the increment touches no credential surfaces — the setting is a fixed three-value enum read leniently and the tokens are fixed literals — so a repo-wide sweep was not warranted.
