# E4 mutant battery + amended-canon case rows — incG1 (batch 2026-12-17-batch-03)

Worktree `taskboard-wt/g1-mut` (integrated, GREEN, HEAD `c7e725e`). No git state changed. The battery ran
in scratch copies under `/tmp/incG1-mut-*` / `/tmp/incG1-sec-*`. Each pytest run got a fresh temporary
HOME. The worktree's product files were never edited, and the whole suite was never run.

**Result: KILLED 56 / 63 on the first pass. 7 SURVIVED, 0 TIMEOUT, 0 ANCHOR-MISSING, 0 NO-TESTS,
0 MUTANT-BROKEN.** Two of the 7 are equivalent mutants (my mutation did not produce the defect the
NC names). Their re-built mutants are KILLED in the appended `ruled` section. That leaves **5 real
findings**. Two of them are holes in the increment's test set, and three name the wrong test.

## Files
- `evidence/mutant_runner.py`: the dev-flow template, filled in. One mutant per NC: the 10 HLR NCs
  and the 53 LLR NCs. It can edit several files per mutant, and every anchor must occur exactly once in
  its pristine file (`--validate`). A pristine baseline runs before the battery. pytest exit 5 is
  NO-TESTS, and a mutant that does not compile is MUTANT-BROKEN; neither counts as a kill. After the
  first pass I added `--section ruled|diagnose|probe-2102`. Those sections only APPEND to the
  transcript; the first-pass lines are never rewritten. The added `-rf` changes nothing for a `-k`
  run, because that run keeps the same last 3 lines.
- `evidence/e4-incG1-mutants.txt`: the transcript the runner generated. It holds the baseline, the
  first pass and the appended sections.
- `02-test-cases-G1.md`: 45 rows added under "Amended canon requirements (E4 mutant pass, rows added)".
- `tests/test_stages_model.py`: one test added,
  `test_llr_2102_1_stages_and_stage_are_known_keys_never_kept_in_extra`.

**Variant rule.** When an NC names several alternatives it still gets ONE mutant. I took the
first-named alternative, unless that would be the same code change as another NC's mutant; then I
took the next one. An HLR NC that restates its LLR's NC takes the alternative the LLR did not use,
or a different code change that produces the same named defect.

**Baseline (pristine scratch tree).** `taskboard` was imported from the scratch tree. Every target
was green: P 9 passed, E 16 passed, S 10 passed, M 27 passed.

## Battery (first pass)

| NC | mutant | file | target | verdict |
|---|---|---|---|---|
| HLR-5701 | always write stages: [] (the asdict seat kept) | models.py | `-k tc_6301` in test_stages_model.py | KILLED (exit 1) |
| HLR-5702 | raise on a bad (non-object) entry | models.py | `-k tc_6307` in test_stages_model.py | SURVIVED |
| HLR-5703 | a non-string stored stage returned as text | models.py | `-k tc_6316` in test_stages_model.py | SURVIVED |
| HLR-5704 | the form opens with no stage widgets | modals.py | `-k tc_6319` in test_stage_editor_app.py | KILLED (exit 1) |
| HLR-5705 | a refused (blank) stage name silently dropped, the rest saved | modals.py | `-k tc_6326` in test_stage_editor_app.py | SURVIVED |
| HLR-5706 | a new id minted on rename (editor) | modals.py | `-k tc_6330` in test_stages_model.py test_stage_save_app.py | KILLED (exit 1) |
| HLR-5707 | the edit path's rollback of the tasks' stages dropped | modals.py | `-k tc_6334` in test_stage_save_app.py | KILLED (exit 1) |
| HLR-5708 | the stage key put on the project key line | modals.py | `-k tc_6336 or tc_6337` in test_stage_editor_app.py | KILLED (exit 1) |
| HLR-5709 | every stage widget mounted inside .modal-grid | modals.py | `-k tc_6338 or tc_6339` in test_stage_save_app.py | KILLED (exit 1) |
| HLR-5710 | the email written into team.json by the push | team_sync.py | `-k tc_6507 or tc_6505` in test_people_email.py | SURVIVED |
| LLR-5701.1 | always write stages: [] | models.py | `-k tc_6301` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.2 | always write stage: null | models.py | `-k tc_6302` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.3 | project_stages returns the stored dicts as-is (unnormalised) | models.py | `-k tc_6303` in test_stages_model.py | SURVIVED |
| LLR-5701.4 | task_stage rejects every object that is not a Task | models.py | `-k tc_6304` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.5 | a synced new project's stages copied raw | team_sync.py | `-k tc_6305` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.6 | the synced stages overwrite an existing project's | team_sync.py | `-k tc_6306` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.7 | closed kept on a non-done stage | models.py | `-k tc_6340` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.8 | the raw extra['stage'] serialised | models.py | `-k tc_6508` in test_stages_model.py | KILLED (exit 1) |
| LLR-5701.9 | Task.stage placed right after phase | models.py | `-k tc_6509` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.1 | a non-list stages value iterated as a list | models.py | `-k tc_6307` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.2 | a scalar entry read as a stage | models.py | `-k tc_6308` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.3 | a 65-character stage id accepted | models.py | `-k tc_6309` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.4 | a duplicate id keeps the last occurrence | models.py | `-k tc_6310` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.5 | every valid entry kept (no STAGES_MAX cut) | models.py | `-k tc_6311` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.6 | control bytes kept in a stage name | models.py | `-k tc_6312` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.7 | a stage date keeps its stored spelling | models.py | `-k tc_6313` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.8 | the reversed end kept | models.py | `-k tc_6314` in test_stages_model.py | KILLED (exit 1) |
| LLR-5702.9 | an unknown state kept | models.py | `-k tc_6315` in test_stages_model.py | KILLED (exit 1) |
| LLR-5703.1 | the legacy extra read while the field is present and None | models.py | `-k tc_6316` in test_stages_model.py | KILLED (exit 1) |
| LLR-5703.2 | the control byte kept in a stored stage id | models.py | `-k tc_6317` in test_stages_model.py | KILLED (exit 1) |
| LLR-5703.3 | the stored id returned regardless of the project's stages | models.py | `-k tc_6318` in test_stages_model.py | KILLED (exit 1) |
| LLR-5704.1 | a stage widget (#f-stage-name) mounted inside .modal-grid | modals.py | `-k tc_6319` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5704.2 | the stages listed in reverse order | modals.py | `-k tc_6320` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5704.3 | the fields reloaded from the board on every change | modals.py | `-k tc_6321` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5704.4 | alt+n left unbound | modals.py | `-k tc_6322` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5704.5 | a 33rd stage allowed | modals.py | `-k tc_6323` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5704.6 | a plain x typed in an input deletes a stage | modals.py | `-k tc_6324` in test_stage_editor_app.py | SURVIVED |
| LLR-5704.7 | the row text handed to Option(str) | modals.py | `-k tc_6510` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5705.1 | only ISO strings parsed (a date word refused) | modals.py | `-k tc_6325` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5705.2 | the stage saved with the bad date dropped | modals.py | `-k tc_6326` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5705.3 | the reversed pair accepted | modals.py | `-k tc_6327` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5705.4 | a blank stage name saved | modals.py | `-k tc_6328` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5706.1 | stages dropped from the form result | modals.py | `-k tc_6329` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5706.2 | the removed stage's id left on its tasks | models.py | `-k tc_6330` in test_stages_model.py test_stage_save_app.py | KILLED (exit 1) |
| LLR-5706.3 | the stage draft applied on cancel | modals.py | `-k tc_6331` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5706.4 | a new id minted on every save of an existing stage | modals.py | `-k tc_6332` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5706.5 | closed kept after the state leaves done | modals.py | `-k tc_6501` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5706.6 | the stages key omitted when empty and applied only when present | modals.py | `-k tc_6511` in test_stages_model.py test_stage_save_app.py | KILLED (exit 1) |
| LLR-5707.1 | the project left appended when the save raises | app.py | `-k tc_6333` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5707.2 | the edit applied without rollback | modals.py | `-k tc_6334` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5708.1 | a plain n binding fires while an input has focus | modals.py | `-k tc_6335` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5708.2 | a word of the project key line changed | modals.py | `-k tc_6336` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5708.3 | a stage row added to KEYMAP | keymap.py | `-k tc_6337` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5708.4 | ProjectModal.on_input_changed shadows the mixin's echo handler | modals.py | `-k tc_6512` in test_stage_editor_app.py | KILLED (exit 1) |
| LLR-5709.1 | a stage name painted on the gantt | views.py | `-k tc_6338` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5709.2 | another board of the registry written on save | modals.py | `-k tc_6339` in test_stage_save_app.py | KILLED (exit 1) |
| LLR-5710.1 | the email dropped on write | people.py | `-k tc_6502` in test_people_email.py | KILLED (exit 1) |
| LLR-5710.2 | the control byte kept in a stored email | people.py | `-k tc_6503` in test_people_email.py | SURVIVED |
| LLR-5710.3 | the full 130 characters kept | people.py | `-k tc_6504` in test_people_email.py | KILLED (exit 1) |
| LLR-5710.4 | the form refuses a non-address email | modals.py | `-k tc_6505` in test_people_email.py | KILLED (exit 1) |
| LLR-5710.5 | #f-email omitted from the people form | modals.py | `-k tc_6506` in test_people_email.py | KILLED (exit 1) |
| LLR-5710.6 | the email carried into the board file | app.py | `-k tc_6507` in test_people_email.py | KILLED (exit 1) |
| LLR-5710.7 | people.json records serialised with asdict(p) | people.py | `-k tc_6513` in test_people_email.py | KILLED (exit 1) |

**Counts:** 63 mutants. KILLED 56, SURVIVED 7. Kill rate 56/63 on the first pass.

## Findings: every SURVIVED (none fixed)

The `diagnose` section ran each survivor, unchanged, against the four incG1 test files in full (73
tests). That shows which test, if any, sees the defect.

1. **HLR-5710 → TC-6507 / TC-6505: a real gap.** The mutant makes the team push write the
   directory's emails into `team.json`. I checked that it takes effect: `--basetemp` probe,
   `shared/team.json` holds `Ana.Ruiz@example.com` while TC-6507 passes. The cause is the test's scan:
   TC-6507 reads the board and the shared folder's files *except* `team.json`
   (`p.name != TEAM_FILENAME`). LLR-5710.6 says "`team.json` … hold none of its text". All 73 incG1
   tests are green under this mutant.
2. **LLR-5701.3 → TC-6303: a real gap.** The mutant makes `project_stages` return the
   stored/attribute dicts as they are, without normalising them. TC-6303 only ever feeds the reader
   stages that are already normalised: `_portal()`, `from_dict`/`Board.load` outputs, and
   `duck.stages = PORTAL`. So "unnormalised" is never seen, and all 73 incG1 tests are green. A raw
   `Project(stages=[…])` or a raw legacy `extra["stages"]` would go through.
3. **HLR-5702 → TC-6307: the NC names the wrong test.** The mutant raises on a non-object entry.
   TC-6307 holds only non-list values, so it never iterates an entry. TC-6308, TC-6305 and AT-5702
   kill the mutant.
4. **HLR-5703 → TC-6316: the NC names the wrong test.** The mutant returns a non-string stored stage
   as text (`7` → `"7"`). TC-6316 holds no non-string stored stage, and no `ghost` id either, which is
   the NC's other alternative. TC-6317 kills it.
5. **HLR-5705 → TC-6326: the NC names the wrong test.** The mutant silently drops a blank-name stage
   and saves the rest. TC-6326 holds only date refusals. TC-6328 and AT-5705 kill it. (The NC's other
   alternative, dropping a refused date, is the same code change as LLR-5705.2, which TC-6326 kills.)
6. **LLR-5704.6 → TC-6324: an equivalent mutant (my error), ruled KILLED.** The first-pass mutant
   bound plain `x` with `priority=True` to `stage_delete`. In Textual 8.2.8, `screen.py:426-436`
   removes every key the focused Input consumes from every ancestor binding map, priority bindings
   included. So no binding can make a typed `x` delete a stage. What the mutant really did was let
   `x` on `#f-color`/`#save` delete a stage, and TC-6335 kills that (diagnose). The ruled mutant
   makes a typed `x` in a stage input delete the highlighted stage, through the input's change
   handler. TC-6324 kills it.
7. **LLR-5710.2 → TC-6503: an equivalent mutant (my error), ruled KILLED.** The first-pass mutant
   changed only the email's own cleaning on the read path. `Directory._read` already strips control
   bytes from the whole file first, with `models.clean_strings`, so nothing changed. The ruled mutant
   drops the email's own cleaning on read, add and edit, and TC-6503[control] kills it on the add
   path.

The first-pass count stays 56/63. If the two equivalent mutants are ruled as the corrected re-runs,
the count is 58/63 with 5 survivors (findings 1–5).

Notes on kills:
- LLR-5708.1, a plain `n` with priority bound to `stage_add`: same Textual rule, so `n` typed in an
  input cannot fire. TC-6335 kills it through `n` on `#f-color`/`#save`, which falls under that
  test's own NC ("or another widget has focus").
- LLR-5704.4 (an unbound `alt+n`) is killed as expected.

## Job 2: case rows for the amended canon requirements

Before, `trace_check` reported CASE gaps for HLR-404, LLR-404.1, LLR-2102.1, HLR-5546, LLR-5545.3,
HLR-2501, HLR-2504 and R-E3-2, plus the EVID line.

Rows added (45). I read the tests, and each row maps the amended clause:
- HLR-404/1-3 → TC-6305, TC-6306, AT-5701 (`apply_config_to_board` route).
- LLR-404.1/1-10 → TC-6307…TC-6315 and TC-6305 (`Project.from_dict`).
- LLR-404.1/11 → the shipped `test_AT_407` (the existing fields' rules are unchanged).
- LLR-2102.1/1-3 → TC-6301, TC-6302, TC-6509.
- LLR-2102.1/4 → **new test** (see below).
- LLR-2102.1/5 → the shipped `test_TC_2102_the_keys_are_written_only_off_their_default`.
- HLR-5546/1-3, LLR-5546.2/1-2 and LLR-5546.3/1-2 → TC-6325, TC-6326, and the shipped
  `test_TC_5877` / `test_TC_5878`.
- LLR-5545.3/1-2 → TC-6319 (placeholders `start`/`end`) and the shipped `test_TC_5884`.
- HLR-2501/1-4 and LLR-2501.1/1-6 → TC-6502, 6503, 6504, 6505, 6513, and the shipped `test_TC_2501`.
- HLR-2504/1-2 and LLR-2504.3/1-3 → TC-6506, TC-6505, and the shipped `test_TC_2407_*[PersonForm]`.
- R-E3-2/1 → TC-6508.

The rows' second ids (LLR-5546.2/.3, LLR-2501.1, LLR-2504.3) are listed too. `trace_check` reads
only the first id of a table row, so it does not flag them.

R-E3-2 is not in the amended table. It is an E3 ruling, and `trace_check` reads it as a requirement
because of its bold lead in § "Cross-increment seams". I mapped it to TC-6508, the test that
verifies "Task.stage is the one store".

The 8 shipped tests cited in the rows were rerun as single nodes in the worktree with a temp HOME:
**8 passed**.

**The new test.** `probe-2102` drops `stages`/`stage` from `_PROJECT_KEYS`/`_TASK_KEYS`. Before the
test existed, the probe SURVIVED all 73 incG1 tests, so no test verified that amended clause. I wrote
`test_llr_2102_1_stages_and_stage_are_known_keys_never_kept_in_extra`: a loaded or synced
project/task never keeps the raw `stages`/`stage` in `extra`. It imports its seams lazily and uses a
temp HOME. It is green in the worktree, and the probe re-run with it present is KILLED (that test is
the only failure).

Final `trace_check --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md --base 5f49908 --src taskboard`:

```
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md
trace_check: 1 US, 71 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

## Still open (for the conductor)

- **Findings 1 and 2** need a test change, a ruling, or both. Finding 1 means scanning `team.json` in
  TC-6507. Finding 2 means giving TC-6303 an unnormalised `stages` attribute.
- **Findings 3–5** need the HLR NC's named test corrected: TC-6308, TC-6317 and TC-6328 respectively.
- **The two equivalent-mutant rulings** (findings 6 and 7) are yours to accept.
- **EVID** (`04-validation.md`) is still missing. That belongs to E5, not this pass.
