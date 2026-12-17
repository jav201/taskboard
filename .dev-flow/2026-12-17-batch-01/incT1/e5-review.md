# E5 review — incT1, tags on projects (batch 2026-12-17-batch-01)

Reviewer: E5 · code and security, one pass · integrated tree at `4b08cb4` (worktree
`/home/javierg/github/taskboard-wt/t1-rev`, branch `e5-incT1-review`, base `3e5cfa0`).
Every process importing `taskboard` ran with `HOME=$(mktemp -d)`, `-p no:cacheprovider`, no
clipboard, no network, and no git state change. Only this file was written in the repository.

Findings: **BLOCKER 0 · MAJOR 0 · MINOR 8** (tag: impl 7, design-gap 1).

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-T1-1 | impl | MINOR | Stale R-E4-1 remnants in the test-case sheet, test docstrings and requirement text. `02-test-cases-T1.md` still has row `LLR-5608.1/2` with example “keymap key list unchanged” mapped to `test_TC_5929_tags_draw_nowhere_else`, marked `full`; after R-E4-1 the keymap digest was deleted, the keymap clause moved to LLR-5607.3, and `test_TC_5929` compares only rendered frames. Both test docstrings still claim “the keymap's key list is unchanged”. LLR-5608.1’s statement still lists “keymap render byte-identically” although its threshold says the keymap clause moved (R-E4-1). | `02-test-cases-T1.md:123-124`; `tests/test_project_tags.py:327-329` (docstring of TC-5928), `:355-357` (TC-5929); `00-e3-rulings.md:69-83`; `01-requirements.md:477-483`; `tests/test_project_tags.py:347-372` (no keymap assertion). | Remove `LLR-5608.1/2` or replace it with the gantt/presentation frame arms the threshold pins (3/3); delete the stale “keymap key list unchanged” clauses from both test docstrings and from LLR-5608.1’s statement. |
| E5-T1-2 | design-gap | MINOR | `project_tags`’ contract contradicts itself across requirement, interface and graph: they say it returns `()` for a “non-`Project`”, while the same threshold and example `project_tags.legacy_absent_field` require reading legacy `extra["tags"]` from a non-`Project` `SimpleNamespace` (`("acme",)`). The code and test follow the example (`SimpleNamespace(extra={"tags": ["Acme"]})` → `("acme",)`), so the prose is wrong, not the code. | `01-requirements.md:64-67` (definition), `:213-224` (LLR-5601.2); `interfaces.md:5-7`; `graph-proto-T1.cw.md:90-102`; `tests/test_project_tags.py:118-130`; probe: `legacy NonProject -> ('acme',)`. | Reword the requirement, I-T1-1, `[Data: Project.extra]` and graph node: `()` for `None`, for a value with no `tags` attribute and no readable legacy `extra["tags"]` (e.g. `{}`, `7`); legacy `extra["tags"]` read only when the `tags` attribute is absent, never when present and empty. |
| E5-T1-3 | impl | MINOR | Requirement arm count is wrong: LLR-5601.2’s threshold lists eight arms (`stored[0]`, `stored[1]`, `stored[2]`, `project_tags.none`, `.non_project_dict`, `.non_project_int`, `.empty_field_with_legacy_extra`, `.legacy_absent_field`) but ends “7/7”; the case sheet correctly has rows `/1`–`/8`. | `01-requirements.md:218-224`; `02-test-cases-T1.md:33-40` (eight rows); `tests/test_project_tags.py:112-130` (eight assertions). | Change “7/7” to “8/8” (or drop one arm explicitly). |
| E5-T1-4 | impl | MINOR | The save-time legacy `extra["tags"]` guard is not pinned by any committed test. No incT1 test saves a project carrying `extra["tags"]` and asserts `Board._to_dict` omits `"tags"` without mutating `item.extra`; a regression removing `extra.pop("tags", None)` in `_to_dict` would resurrect the old tags on save while all 128 incT1/law tests stay green (`project_tags` still returns `()`). Current code holds: probe `legacy save keys: <absent> | item.extra: {'tags': ['Old']} | project_tags: ()`. | `taskboard/models.py:1360-1368`; `tests/test_project_tags.py:125-130` only checks `project_tags(SimpleNamespace(...))`, never `_to_dict`/save; `tests/test_project_tags_app.py` has no legacy-extra save arm; probe output below. | Add a layer-0 TC (or arm of TC-5901/5920) that serialises `Project(name="X", tags=[], extra={"tags": ["Old"]})` through `Board._to_dict`/`Board.save`, asserts no `"tags"` key in the dict/file and `item.extra == {"tags": ["Old"]}`. |
| E5-T1-5 | impl | MINOR | The unlisted open-board (`--open`, `board_id is None`) counting path in `TaskboardApp.tags_in_use` is required by the *Active board* definition and LLR-5604.3 but is not tested in the committed incT1 suite; the only evidence is the implementer’s scratch check `check_t1_keys.py`. Current code works: probe with `Stub.board_id=None`, one registered board `regtag` and open unlisted board `opentag` → `[('opentag', 1), ('regtag', 1)]`. | `01-requirements.md:69-71` (definition), `:337-349` (LLR-5604.3); `taskboard/app.py:6079-6091`; `grep` of `tests/test_project_tags*.py` shows no `board_id is None`/`unlisted` arm; probe below. | Add a committed test with `board_id None` + an active registry entry, asserting the open unlisted board is counted once alongside the registry board (and not double-counted). |
| E5-T1-6 | impl | MINOR | The two callers still pass `self.board` to `tags_in_use`, not the real open board. The contract and graph say `open_board` is “the real open board, never a composed lens board”, but `action_add_project` and `ProjectPicker.action_edit` pass `self.board`; under a lens `self.board` is the composed `LensBoard`. Today this is unreachable because R-E3-2 refuses `p` and `P` in a lens (verified in the lens runs below), so it is latent, not a live defect. | `taskboard/app.py:6094-6100`, `:6115-6118`; `taskboard/modals.py:1815-1822`; guards `taskboard/app.py:3255-3261`; `graph-proto-T1.cw.md:180-190`, `:192-199`; `01-requirements.md:597-599`; lens tests pass below. | Pass `self._real_board()` / `self.app._real_board()` at both call sites (or have `tags_in_use` resolve the real board from the app), keeping the R-E3-2 refusals as the user-facing rule. |
| E5-T1-7 | impl | MINOR | Case mark overclaims `full` on `LLR-5604.4/2`: TC-5917 passes a `BoardEntry` with `G:\work\board.json` and asserts the form opens with the open-board label and the folder snapshot is unchanged, but never asserts the path was attempted as given/no rebase; the test would also pass if the code rebased the path to cwd/home and got `FileNotFoundError`. The probe shows the current code does pass the exact string to `Path.read_text` (`['G:\\work\\board.json']`). | `01-requirements.md:350-356`; `02-test-cases-T1.md:92`; `tests/test_project_tags_app.py:833-855`; probe output below. | Strengthen TC-5917 to record `Path.read_text`/`read_bytes` arguments and assert the exact `G:\work\board.json` string (and no rebased path) is used and skipped; otherwise mark LLR-5604.4/2 `partial`. |
| E5-T1-8 | impl | MINOR | Case mark/statement overclaim on LLR-5608.1 and HLR-5608. TC-5929 renders only `BOARDS_DATA[0][3]` projects (one board), not the “three-board fixture” named in the threshold; no test pins the lanes or report frames named in the LLR-5608.1 / HLR-5608 statement (the threshold names kanban/gantt/presentation 3/3); HLR-5608/1 is marked `full` with AT-5608 as the test, though AT-5608 covers only geometry, keys, typed input and keymap text — the frame and write-scope arms are in TC-5929/TC-5931/AT-5605, not in AT-5608. | `01-requirements.md:189-197` (HLR-5608), `:477-483` (LLR-5608.1); `02-test-cases-T1.md:23-24`, `:123-124`; `tests/test_project_tags.py:355-372` (uses only `BOARDS_DATA[0][3]`); `tests/test_project_tags_app.py:619-686` (AT-5608 scope). | Add lanes/report frame equality arms and run TC-5929 over the three-board fixture (or narrow the statement to the three views pinned); mark HLR-5608/1 (and LLR-5608.1/1 if the fixture arm is not added) `partial`; cite TC-5929/TC-5931/AT-5605 alongside AT-5608. |

Known, documented backlog (not re-filed): HLR-5605 `01-requirements.md:159-162` explicitly records
that the project form keeps the shipped unguarded `board.save()` (`ProjectPicker._on_edited`,
`TaskboardApp._on_project_added`), with no rollback on `OSError`/`PermissionError`. Probe confirms
the documented behaviour: with `Board.save` monkeypatched to raise `PermissionError(13)`,
`_on_project_added` lets it escape, memory holds `[('Alpha', ['old']), ('New', ['new'])]`, disk
still holds `[('Alpha', ['old'])]`, bytes unchanged. This is E3-T1-10’s accepted backlog decision,
not a new finding.

## Pasted runs

All commands were run from `/home/javierg/github/taskboard-wt/t1-rev` with
`HOME=$(mktemp -d)` and `/home/javierg/github/taskboard/.venv/bin/python`.

1. Touched incT1 suites + markup/keymap/law guards (includes TC-5916 one-read/no-sidecar,
   TC-5931 open-board-only, AT-5605 hostile/missing boards, TC-5929 frame equality, census):

```
$ ... python -c "import taskboard; print('taskboard', taskboard.__file__)"
taskboard /home/javierg/github/taskboard-wt/t1-rev/taskboard/__init__.py
$ ... python -m pytest -q -p no:cacheprovider tests/test_project_tags.py \
    tests/test_project_tags_app.py tests/test_markup_census.py tests/test_markup_sites.py \
    tests/test_keymap.py tests/test_team_sync.py tests/test_readme.py tests/test_hygiene.py
........................................................................ [ 56%]
........................................................                 [100%]
128 passed in 182.56s (0:03:02)
```

2. Law guards / sync-field suites:

```
$ ... python -m pytest -q -p no:cacheprovider tests/test_privacy_sweep.py \
    tests/test_no_live_board.py tests/test_scratch_cannot_be_committed.py \
    tests/test_precommit_gate.py tests/test_sync_fields.py
................................F....................................... [ 84%]
.............                                                            [100%]
FAILED tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script
AssertionError: core.hooksPath is ''; run: git config core.hooksPath .githooks
84 passed, 1 failed in 1.31s
```

(The one failure is this review worktree’s unset `core.hooksPath`; unrelated to incT1 and git state
was not changed.)

3. Lens refusals (R-E3-2), no foreign writes and R-E1-8 delegation (TC-6020 board-wide refusals on
   own/foreign rows, TC-5997 link refusal, TC-5994 foreign-row keys, TC-5999 no other-board writes
   in a session, AT-5624/AT-5625, TC-5996 editor reads open board, TC-5991 recompose):

```
$ ... python -m pytest -q -p no:cacheprovider tests/test_lens_app.py \
    -k "TC_6020 or TC_5997 or TC_5994 or TC_5999 or AT_5624 or AT_5625 or TC_5996 or TC_5991"
........                                                                 [100%]
8 passed, 37 deselected in 29.24s

$ ... python -m pytest -q -p no:cacheprovider tests/test_lens.py \
    -k "TC_6017 or TC_6024 or TC_5988"
...                                                                      [100%]
3 passed, 15 deselected in 0.28s
```

4. Safety probes (legacy extra save, unlisted open board, Windows path as given):

```
legacy save keys: <absent> | item.extra: {'tags': ['Old']} | project_tags: ()
unlisted tags_in_use: [('opentag', 1), ('regtag', 1)]
pairs: [('acme', 1)]
read_text calls: ['G:\\work\\board.json']
```

5. Markup-inert tag label and refusal, and Textual key names for `#` / `%`:

```
parse hostile: ((), 'Not a tag: "[@click=app.pwn]X" — use letters, digits, hyphen or underscore (1-24 characters).')
refusal hostile: Not a tag: "[@click=app.pwn]X" — use letters, digits, hyphen or underscore (1-24 characters).
label plain: Tags  · in use: [@click=app.pwn]X 1 spans: []
'#' -> number_sign reverse: '#'
'%' -> percent_sign reverse: '%'
'ñ' -> ñ reverse: 'ñ'
'K' -> K reverse: 'K'
'J' -> J reverse: 'J'
'#' [Key(key='number_sign', character='#', name='number_sign', is_printable=True)]
'%' [Key(key='percent_sign', character='%', name='percent_sign', is_printable=True)]
```

6. Save-failure probe (documented HLR-5605 backlog path):

```
escaped: PermissionError 13 Access is denied
memory projects: [('Alpha', ['old']), ('New', ['new'])]
disk projects  : [('Alpha', ['old'])]
disk bytes unchanged: True
```

## Full/partial re-check result

Re-checked all **140 rows** of `02-test-cases-T1.md` (8 HLR + 99 LLR + 9 AT + 24 amended-canon
rows) against the named test bodies and the requirement thresholds. The sheet currently has
**138 `full` and 2 `partial`** (`HLR-5602/1`, `HLR-5605/1`).

- **135 rows stand as marked** (including the 2 existing `partial` marks; the tests named exist and
  produce what is asserted).
- **3 rows marked `full` should be `partial`:**
  - `LLR-5604.4/2` — TC-5917 does not assert the Windows path is read as given / not rebased
    (E5-T1-7).
  - `LLR-5608.1/1` — TC-5929 uses one board’s projects (`BOARDS_DATA[0][3]`), not the three-board
    fixture named by the threshold, and no lanes/report frame arm exists (E5-T1-8).
  - `HLR-5608/1` — AT-5608 covers only geometry/keys/typed input; the frames and write-scope arms
    are TC-5929/TC-5931/AT-5605, not AT-5608 (same convention as the two existing HLR `partial`
    marks) (E5-T1-8).
- **1 row is spurious/mis-mapped:** `LLR-5608.1/2` (“keymap key list unchanged” → TC-5929) —
  R-E4-1 deleted that assertion and moved the keymap clause to LLR-5607.3; the test asserts only
  frames. Remove it or re-map the row to the gantt/presentation frame arms (E5-T1-1).
- **1 row’s example passes but contradicts its requirements prose:** `LLR-5601.2/8`
  (`project_tags.legacy_absent_field`) (E5-T1-2).
- **1 threshold arm count is wrong:** LLR-5601.2 says `7/7` for 8 listed arms (E5-T1-3).

## Checks not run, and why

- **Real Windows Terminal / Windows CI job / manual owner checklist / AltGr `#` and `%` delivery
  / IME composition:** this host is Linux. The Textual 8.2.8 source record was spot-read
  (`drivers/win32.py:268-277`, `keys.py:341-355`) and the installed key/parser mapping was probed
  (`#` → `number_sign`, `%` → `percent_sign`, `ñ`/`K`/`J` pass through); the runtime Windows
  delivery remains the Windows CI job and owner checklist per R-E1-12.
- **Real Windows file lock / `PermissionError` on a real filesystem / save-failure rollback:** no
  Windows filesystem or OneDrive/AV lock available. `tags_in_use`’s `PermissionError` path was
  exercised by monkeypatching `Path.read_text` in TC-5917 (passed). The project-form save failure
  is the documented HLR-5605 backlog and was only probed with monkeypatched `Board.save`, not on
  Windows.
- **Full pytest suite:** not run, per the owner’s test-scope rule. Ran the touched incT1 suites,
  the markup/keymap/law guards (128 passed), the targeted lens refusal/no-write/R-E1-8 tests (11
  passed), and the sync-field/privacy/law suites (84 passed, 1 unrelated worktree hook failure).
- **Clipboard, real home, network:** forbidden. No clipboard key was pressed; every process used
  a throwaway `HOME` and scratch temp directories.
- **`compute_examples.py` / `examples.json` regeneration:** not rerun because this review may write
  only `e5-review.md` and the script rewrites `examples.json`; the shipped values were read and
  spot-probed.
- **`trace_check.py` / `codewire_lint.py` / mutation battery:** not rerun; the E4 evidence in
  `incT1/evidence/` (44/44 mutants ruled, lint `not read=0`, trace_check EVID-only gap) was read,
  not reproduced.
- **Live terminal rendering at 196/194 columns:** incT1’s surface is the fixed 62-column modal;
  its geometry was exercised through the pilot at 118×30 and 80×24 in the passing suites above.
- **Undo of tag edits:** no requirement asks for an undo entry on project tags; the picker/new
  project paths save immediately as shipped and no undo behaviour was tested or claimed.
