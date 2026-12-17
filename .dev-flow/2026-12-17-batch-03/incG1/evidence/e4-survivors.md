# E4 survivors — incG1 (batch 2026-12-17-batch-03): conductor ruling applied

Worktree `taskboard-wt/g1-mut` (base HEAD `25a757f`). No git state was changed. Each python
that imported `taskboard` got a fresh temporary HOME. The mutants ran in scratch copies under
`/tmp/incG1-sec-*` and `/tmp/incG1-red-*`. Only the targeted tests ran.

**Final count: KILLED 63 / 63, with 0 survivors left.** The first pass stays 56/63 as the
battery's verdict. Two of its survivors were equivalent mutants, rebuilt and KILLED in the
earlier `ruled` section (ruling item 4, accepted). The five real survivors are KILLED in the
appended `== ruled re-run (conductor ruling, Claude subagent)` section below (5/5).

## What changed

| file | change |
|---|---|
| `tests/test_people_email.py` | TC-6507 now scans `team.json` too: the `p.name != TEAM_FILENAME` filter is gone, and the test asserts that `team.json` is among the scanned files. Docstring updated. |
| `tests/test_stages_model.py` | TC-6303 now feeds unnormalised stored dicts (`hostile.controls`, `hostile.duplicates` from `examples.json`) straight into `project_stages` through its three seats: the `Project.stages` field, an object's `stages` attribute and the legacy `extra["stages"]`. Each read must give the normalised `stage`/`stages` from the examples. Docstring updated. Nothing was removed. |
| `incG1/01-requirements.md` | The NC lines of HLR-5702, HLR-5703 and HLR-5705 were retargeted. That was a text fix only; everything else stays. |
| `evidence/mutant_runner.py` | Added `--section ruled-rerun`, with the 5 first-pass mutants unchanged and the tests their NCs now name. The section gets its own `== ruled re-run …` header, a pristine baseline that prints where `taskboard` was imported from, and a section count. The first-pass code is untouched. |
| `evidence/e4-incG1-mutants.txt` | 38 lines appended. The first 376 lines are byte-identical; `cmp` against a snapshot taken before the run matched. |

### The NC text fix (ruling item 3)

I named the test that kills each alternative of the NC, so no alternative is left without a
test that sees it:

- **HLR-5702:** `→ TC-6307 RED (a non-list iterated) / TC-6308, TC-6305, AT-5702 RED (a raise on a bad entry; …)`
- **HLR-5703:** `→ TC-6317 RED ("7") / TC-6318 RED ("ghost") (E4 ruling: TC-6316 holds neither)`
- **HLR-5705:** `→ TC-6326 RED (a refused date) / TC-6328, AT-5705 RED (a refused name; …)`

**This differs from the ruling's literal list, which only replaced the tests.** I kept TC-6307
and TC-6326 because each one sees the NC's first alternative. In the first pass, LLR-5702.1
("a non-list stages value iterated as a list") was KILLED by tc_6307, and LLR-5705.2 ("the stage
saved with the bad date dropped") was KILLED by tc_6326. I added TC-6318 for HLR-5703's `"ghost"`
alternative. TC-6317 holds no unknown id, and LLR-5703.3 ("the stored id returned regardless of
the project's stages") was KILLED by tc_6318. If the conductor wants the literal replacement,
deleting those words is the only change needed.

## 1. HLR-5710 → TC-6507 (was SURVIVED)

- **Cause:** TC-6507 scanned the board file and every file of the shared folder *except*
  `team.json`. LLR-5710.6 says "every board file's bytes and `team.json` (team sync push output)
  hold none of its text". The mutant writes the directory's emails into `team.json` during the
  push, so the test stayed green.
- **Fix:** TC-6507 now scans every file of the shared folder, `team.json` included, against the
  same rule: neither `email.valid.clean` nor `email.control.clean` may appear in it. It also
  asserts that `team.json` is among the scanned files.

RED: the first-pass mutant, unchanged, in a scratch copy. `taskboard.__file__` is printed by the
process that runs pytest:
```
mutant: HLR-5710 the email written into team.json by the push [mutated: taskboard/team_sync.py] in /tmp/incG1-red-gDOZmB/tree
taskboard.__file__ = /tmp/incG1-red-gDOZmB/tree/taskboard/__init__.py
.F                                                                       [100%]
tests/test_people_email.py:239: in test_tc_6507_the_email_never_leaves_people_json
    assert E["valid"]["clean"] not in text and E["control"]["clean"] not in text
E   assert ('Ana.Ruiz@example.com' not in '{\n  "versi...com"\n  ]\n}'
E     'Ana.Ruiz@example.com' is contained here:
E           "Ana.Ruiz@example.com"
FAILED tests/test_people_email.py::test_tc_6507_the_email_never_leaves_people_json
1 failed, 1 passed, 8 deselected in 2.48s
exit 1
```
GREEN: the product, in the worktree:
```
taskboard.__file__ = /home/javierg/github/taskboard-wt/g1-mut/taskboard/__init__.py
..                                                                       [100%]
2 passed, 8 deselected in 2.39s
```
(target `-k "tc_6507 or tc_6505"` in `tests/test_people_email.py`)

## 2. LLR-5701.3 → TC-6303 (was SURVIVED)

- **Cause:** TC-6303 only ever gave `project_stages` stages that were already normalised:
  `_portal()`, the outputs of `from_dict`/`Board.load`, and `duck.stages = PORTAL`. A reader that
  returned the stored dicts as they are therefore matched every expected value.
- **Fix:** the stored dicts `hostile.controls.raw` (control bytes, no state) and
  `hostile.duplicates.raw` (a duplicate `s1`) now go into `project_stages` with no
  `from_dict`/`Board.load` in between. They go in through the `Project.stages` field, through an
  object's `stages` attribute, and through the legacy `extra["stages"]` (no attribute). Each read
  must equal `hostile.controls.stage` / `hostile.duplicates.stages` from `examples.json`. Every
  value comes from the examples; none is typed in the test.

RED: the first-pass mutant, unchanged, in a scratch copy:
```
mutant: LLR-5701.3 project_stages returns the stored dicts as-is (unnormalised) [mutated: taskboard/models.py] in /tmp/incG1-red-qWRvUN/tree
taskboard.__file__ = /tmp/incG1-red-qWRvUN/tree/taskboard/__init__.py
F                                                                        [100%]
tests/test_stages_model.py:150: in test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects
    assert stages_of(Project(name="P", id="p9", stages=raw)) == clean     # the field
E   At index 0 diff: {'id': 's3', 'name': 'Diseño\x07  r\x00apido\n', 'start': '2026-12-01\x07', 'end': '2026-12-11', 'state': None, 'closed': None} != {'id': 's3', 'name': 'Diseño rapido', 'start': '2026-12-01', 'end': '2026-12-11', 'state': 'planned', 'closed': None}
FAILED tests/test_stages_model.py::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects
1 failed, 27 deselected in 0.51s
exit 1
```
GREEN: the product, in the worktree:
```
taskboard.__file__ = /home/javierg/github/taskboard-wt/g1-mut/taskboard/__init__.py
.                                                                        [100%]
1 passed, 27 deselected in 0.24s
```
(target `-k tc_6303` in `tests/test_stages_model.py`)

## 3–5. HLR-5702 / HLR-5703 / HLR-5705: the NC named the wrong test (now retargeted)

- **Cause:** the named test holds no input that reaches the mutant's defect. TC-6307 holds only
  non-list values. TC-6316 holds no non-string stored stage and no unknown id. TC-6326 holds only
  date refusals.
- **Fix:** the NC lines were retargeted (see above), with no test or product change. The re-run
  confirms the newly named tests kill each first-pass mutant. For HLR-5702, the runner's `-k`
  tail keeps only the last 3 lines, so the transcript shows 2 of its 3 FAILED nodes. A separate
  scratch run listed all three: `test_tc_6305_…`, `test_tc_6308_…` and `test_at_5702_…`, with
  `taskboard.__file__ = /tmp/incG1-red-Mvzy2w/tree/taskboard/__init__.py`, `3 failed, 5 passed`.

## The appended transcript lines (`e4-incG1-mutants.txt`, lines 378–415)

Command: `HOME=$(mktemp -d) <venv python> evidence/mutant_runner.py $(mktemp -d /tmp/incG1-sec-XXXXXX) --section ruled-rerun`
```
== ruled re-run (conductor ruling, Claude subagent): the five real survivors (HLR-5702, HLR-5703, HLR-5705, HLR-5710, LLR-5701.3) after TC-6507/TC-6303 were strengthened and three HLR NC lines retargeted (5 runs; scratch /tmp/incG1-sec-DjJI06/tree; the first-pass verdicts above stand) ==
baseline: taskboard imported from /tmp/incG1-sec-DjJI06/tree/taskboard/__init__.py
baseline (pristine) -k tc_6307 or tc_6308 or tc_6305 or at_5702 in tests/test_stages_model.py tests/test_stage_editor_app.py: exit 0
    ........                                                                 [100%]
    8 passed, 41 deselected in 9.37s
baseline (pristine) -k tc_6317 or tc_6318 in tests/test_stages_model.py: exit 0
    ..                                                                       [100%]
    2 passed, 26 deselected in 0.20s
baseline (pristine) -k tc_6326 or tc_6328 or at_5705 in tests/test_stage_editor_app.py: exit 0
    ...                                                                      [100%]
    3 passed, 18 deselected in 20.37s
baseline (pristine) -k tc_6507 or tc_6505 in tests/test_people_email.py: exit 0
    ..                                                                       [100%]
    2 passed, 8 deselected in 2.22s
baseline (pristine) -k tc_6303 in tests/test_stages_model.py: exit 0
    .                                                                        [100%]
    1 passed, 27 deselected in 0.20s
HLR-5702 raise on a bad (non-object) entry (ruled re-run): KILLED (exit 1) target -k tc_6307 or tc_6308 or tc_6305 or at_5702 in tests/test_stages_model.py tests/test_stage_editor_app.py [mutated: taskboard/models.py]
    FAILED tests/test_stages_model.py::test_tc_6308_non_object_entries_are_ignored
    FAILED tests/test_stage_editor_app.py::test_at_5702_a_hostile_board_opens_the_form_with_safe_stages
    3 failed, 5 passed, 41 deselected in 1.55s
HLR-5703 a non-string stored stage returned as text (ruled re-run): KILLED (exit 1) target -k tc_6317 or tc_6318 in tests/test_stages_model.py [mutated: taskboard/models.py]
    =========================== short test summary info ============================
    FAILED tests/test_stages_model.py::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id
    1 failed, 1 passed, 26 deselected in 0.25s
HLR-5705 a refused (blank) stage name silently dropped, the rest saved (ruled re-run): KILLED (exit 1) target -k tc_6326 or tc_6328 or at_5705 in tests/test_stage_editor_app.py [mutated: taskboard/modals.py]
    FAILED tests/test_stage_editor_app.py::test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned
    FAILED tests/test_stage_editor_app.py::test_at_5705_date_words_state_and_refusals
    2 failed, 1 passed, 18 deselected in 19.19s
HLR-5710 the email written into team.json by the push (ruled re-run): KILLED (exit 1) target -k tc_6507 or tc_6505 in tests/test_people_email.py [mutated: taskboard/team_sync.py]
    =========================== short test summary info ============================
    FAILED tests/test_people_email.py::test_tc_6507_the_email_never_leaves_people_json
    1 failed, 1 passed, 8 deselected in 2.25s
LLR-5701.3 project_stages returns the stored dicts as-is (unnormalised) (ruled re-run): KILLED (exit 1) target -k tc_6303 in tests/test_stages_model.py [mutated: taskboard/models.py]
    =========================== short test summary info ============================
    FAILED tests/test_stages_model.py::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects
    1 failed, 27 deselected in 0.24s
section counts: KILLED 5 — total 5
```

## Final count

| pass | KILLED | SURVIVED | note |
|---|---|---|---|
| first pass (the battery's verdict, unchanged) | 56 | 7 | 63 mutants |
| `ruled` section (equivalent mutants rebuilt; ruling item 4) | +2 | −2 | LLR-5704.6, LLR-5710.2 |
| `ruled re-run` section (this ruling) | +5 | −5 | HLR-5702, HLR-5703, HLR-5705, HLR-5710, LLR-5701.3 |
| **ruled total** | **63 / 63** | **0** | |

## Pending

- `02-test-cases-G1.md` rows LLR-5701.3/1–6 do not list the new TC-6303 inputs
  (`hostile.controls`, `hostile.duplicates`). That file was outside this ruling's scope, so it
  is left for the conductor.
- Only the targeted nodes ran. The whole suite was not re-run after the two test edits.
