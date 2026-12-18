# E4 integration — taskboard incT3 (lens across boards)

Worktree `/home/javierg/github/taskboard-wt/t3-integ`, branch `e4-incT3-integ`,
increment base `444cefe`. All runs used `HOME=$(mktemp -d)` and
`/home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider`;
no network, no real home, no clipboard. Git state untouched.

## First run (touched set, before fixes)

```
package __file__: /home/javierg/github/taskboard-wt/t3-integ/taskboard/__init__.py
22 failed, 310 passed in 405.34s (0:06:45)
```

Run with the worktree as cwd (package `__file__` printed above). Full transcript:
`/home/javierg/.hermes/cache/scratch/integ-run1.txt`.

## Failures → cause, side, requirement, fix

1. `tests/test_lens.py::test_TC_5989_prefixed_ids_project_id_and_dependency_remap`
   — cause: the test asserted every DEV project id is in the `acme` lens, but the
   `acme` lens holds only tagged projects (examples have `p-portal`, `com:c-acme`,
   `ops:o-acme`). Side: test. Requirement: LLR-5622.3. Fix: assert the open
   `p-portal` id is present and no `dev:` prefix appears anywhere
   (`tests/test_lens.py:201`).

2. `tests/test_lens.py::test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic`
   — cause: the layer-0 fixture writes all three boards in one temp folder, so the
   parent-folder snapshot changed when DEV itself was saved (no foreign file or
   sidecar was touched; COM/OPS bytes were equal). Side: test. Requirement:
   LLR-5625.2/.3. Fix: compare the folder entry names (nothing added/removed)
   instead of the shared parent's full snapshot (`tests/test_lens.py:365-366`,
   `:395-396`).

3. `tests/test_lens.py::test_TC_6013_permission_error_from_injected_reader_is_unreadable`
   — cause: the injected reader raised `FileNotFoundError` for every non-COM path,
   so OPS became `missing` and the notice list gained `Operación: file missing`; the
   seam is called for every non-open active board. Side: test. Requirement:
   LLR-5629.2. Fix: spy delegates to the real reader for other paths
   (`tests/test_lens.py:566`).

4. `tests/test_lens.py::test_TC_6015_reader_seam_receives_the_registry_path_verbatim`
   — cause: `Registry.load` on POSIX drops an entry whose stored path is
   `G:\boards\ops\board.json` (not `Path.is_absolute()` on POSIX), so `sources`
   never saw the `win` entry. Side: test (fixture); `boards.py` is not incT3's and
   on Windows the entry loads. Requirement: LLR-5629.4. Fix: append the
   `BoardEntry` with the stored string verbatim after load when absent
   (`tests/test_lens.py:602`).

5. `tests/test_lens_app.py::test_TC_5981_hash_opens_picker_in_kanban_and_gantt_and_guards`
   — cause: `app.check_action("tag_lens")` called without Textual 8.2.8's
   `parameters` argument. Side: test. Requirement: LLR-5621.1 / LLR-5627.1. Fix:
   `check_action("tag_lens", ())` (`tests/test_lens_app.py:230,235,238,243,250,258`).

6. `tests/test_lens_app.py::test_TC_5983_painted_picker_lines_dev_ops_and_no_tags`
   — cause: the no-tags fixture used `app_single` (registry name `Main`), while the
   committed example row says `▌No tags` / lime. Side: test. Requirement:
   LLR-5621.3. Fix: build the app with a registry entry named `No tags`, colour
   `lime`, via `app_custom` (`tests/test_lens_app.py:335-336`).

7. `tests/test_lens_app.py::test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows`
   — cause: 18 refusal toasts accumulated with `notifications=True` and overlay the
   picker rows when the test reopens `#`; painted rows are read from compositor
   strips. Side: test. Requirement: LLR-5624.5. Fix: `app.clear_notifications()`
   before reopening the picker (`tests/test_lens_app.py:824`).

8. `tests/test_lens_app.py::test_TC_6006_palette_opens_each_screen_and_help_lists_both`
   — cause: the palette opens over `HelpModal`; choosing an item dismissed the
   palette but left `HelpModal` on the screen stack, so `check_action` refused
   `tag_lens` (`len(stack) == 1`) and `marks_manager` (modal on stack). Side: code.
   Requirement: LLR-5627.4. Fix: `_on_palette_run` pops `HelpModal` before
   `run_action` (`taskboard/app.py:3729-3740`).

9. `tests/test_lens_app.py::test_TC_6010_home_open_card_reads_the_open_board_not_the_lens`
   — cause: `#card-0` queried on the app's default screen (the home is a Screen on
   the stack). Side: test. Requirement: LLR-5628.4. Fix: `home.query_one("#card-0")`
   (`tests/test_lens_app.py:1326`).

10. `tests/test_lens_app.py::test_AT_5622_the_composed_lens`
    — cause: identity was compared against `dev = _read_board(...)`, a fresh Board
    loaded from disk, not the app's own DEV objects. Side: test. Requirement:
    LLR-5622.2. Fix: compare against `app._lens_home_board` and the COM board in
    `app._lens_sources` (`tests/test_lens_app.py:1629-1636`).

11. `tests/test_lens_app.py::test_AT_5623_the_label_and_the_phases`
    — cause: after archiving another board in the same app, the `every` lens
    correctly had 2 boards / 7 projects, not the fixture's 3 / 10. Side: test.
    Requirement: LLR-5623.2/.3. Fix: check the `every` label on a fresh
    `app_three` (`tests/test_lens_app.py:1681-1685`).

12. `tests/test_lens_app.py::test_AT_5626_jump_and_leave`
    — cause: after the jump to OPS the test set focus `p-portal` on an OPS-open
    lens where that id is not a project, so `refresh_view` cleared it before `esc`.
    Side: test. Requirement: LLR-5626.2. Fix: return to DEV through the home (`B`,
    left, left, enter) before the search/focus/esc sequence
    (`tests/test_lens_app.py:1842-1846`).

13. `tests/test_lens_app.py::test_AT_5627_the_keys`
    — cause: same palette/`HelpModal` stack as #8. Side: code. Requirement:
    LLR-5627.4. Fix: `taskboard/app.py:3729-3740`.

14. `tests/test_lens_app.py::test_AT_5628_freshness_and_switching`
    — cause: two stale expectations after the fixture files were tagged on disk
    (the lens is now 5 projects, not 3) and the home cursor started on COM after
    the second `B` (needed `left` to choose DEV). Side: test. Requirement:
    LLR-5628.2/.5. Fix: use `after_second_change.lens_label` for the re-entered and
    rollback labels (`tests/test_lens_app.py:1951,1991,2032`) and press `left`
    before entering DEV from the home (`tests/test_lens_app.py:2013`).

15. `tests/test_lens_app.py::test_AT_5629_hostile_and_windows_reads`
    — cause: same POSIX registry drop of the Windows path as #4. Side: test.
    Requirement: LLR-5629.4. Fix: append the stored-string `BoardEntry` when
    `Registry.load` drops it (`tests/test_lens_app.py:2137`).

16. `tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives`
    (both sizes) — cause: pre-existing on base `444cefe` (reproduced there): the
    startup calendar/archived notices overlay the `MarkForm` key line under
    `notifications=True`, cutting it at the notice drawer. Side: test. Requirement:
    HLR-2606/AT-2601 (re-baselined key `%`). Fix: `app.clear_notifications()` before
    the painted assertion (`tests/test_marks_manager.py:491-494`).

17. `tests/test_project_tags_app.py::test_AT_5608_keys_geometry_and_typed_input`
    (both sizes) — cause: the old scope guard rejected any KEYMAP entry mentioning
    `tag`; R-E4-1 amended LLR-5607.3 to allow incT3's `tag_lens` only. Side: test.
    Requirement: LLR-5607.3 as amended by R-E4-1. Fix: `or k.action == "tag_lens"`
    (`tests/test_project_tags_app.py:683-685`).

18. `tests/test_project_order.py::test_TC_5963_the_bars_and_help_list_the_keys_only_in_the_kanban`
    — cause: stale incT2 example bar strings, computed before incT3 added `#` to the
    kanban/gantt bar. Side: test (example data). Requirement: LLR-5627.1. Fix:
    recomputed `keys.bar.widths` in
    `.dev-flow/2026-12-17-batch-01/incT2/examples/examples.json:854-877` (plain
    gains `#`; at 118 `J` overflows → `+11`, `shows_J` false; at 80 `+23`).

19. `tests/test_project_order_app.py::test_AT_5617_the_keys_and_the_maps`
    — cause: same stale incT2 example bar as #18. Side: test (example data).
    Requirement: LLR-5627.1. Fix: same `incT2/examples/examples.json:854-877`.

20. `tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words`
    — cause: frozen `KEYBAR_BASE` gantt 80-primary and 118-more strings lacked `#`
    (and the 118-more count was one short). Side: test. Requirement: LLR-5627.1.
    Fix: updated both strings with the incT3 comment
    (`tests/test_colour_budget_app.py:480-499`).

Amended-canon CASE rows were added to
`.dev-flow/2026-12-17-batch-01/incT3/02-test-cases-T3.md:252-273` (HLR-2606,
LLR-2606.1, HLR-2706, HLR-2203, LLR-2203.1, LLR-2607.2 → the existing tests that
verify each amended clause).

No requirement or assertion was weakened; no test was deleted or skipped. One
source change only (`taskboard/app.py`), one test fixture data re-baseline
(`incT2/examples/examples.json`), the rest test fixes for tester defects or
requirement-driven re-baselines.

## Final run (touched set, after fixes)

```
package __file__: /home/javierg/github/taskboard-wt/t3-integ/taskboard/__init__.py
........................................................................ [ 21%]
........................................................................ [ 43%]
........................................................................ [ 65%]
........................................................................ [ 86%]
............................................                             [100%]
332 passed in 426.97s (0:07:06)
```

Full transcript: `/home/javierg/.hermes/cache/scratch/integ-run4.txt`.

## trace_check.py

From the repository root:

```
$ /home/javierg/github/taskboard/.venv/bin/python \
    /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md \
    --base 444cefe --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md
trace_check: 1 US, 54 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
exit=1
```

Only the expected pre-E5 EVID line; no other gap line.

## Findings for the conductor

- **`Registry.load` on POSIX drops a stored Windows path** (`G:\boards\ops\board.json`)
  because `Registry._read` requires `Path(p).is_absolute()`, which is false on POSIX.
  `boards.py` is outside incT3's slice; the layer-0 tests that need an active entry
  with that stored string append the `BoardEntry` verbatim in memory (works on
  Windows through the normal load). Flagging in case the batch wants `boards.py`
  to keep a Windows-absolute path on POSIX for LLR-5629.4 (no requirement or source
  change made here).
- **incT3 §8 re-baseline list is incomplete for the key bar**: `tests/test_project_order.py`,
  `tests/test_project_order_app.py` (through `incT2/examples/examples.json`
  `keys.bar.widths`) and `tests/test_colour_budget_app.py::KEYBAR_BASE` pin the
  kanban/gantt bar before `#` (LLR-5627.1). Updated the data to the seat's own fit;
  a future bar change should include these pins in its re-baseline list.
- **`tests/test_marks_manager.py::test_AT_2601` is date-dependent and already RED on
  base `444cefe`** (startup archived/calendar toasts overlay `MarkForm`); fixed
  test-side with `clear_notifications()` before the painted assertion, not a code
  change.
- No requirement was changed; `02-test-cases-T3.md` gained the amended-canon rows.

## For the next workers

- The palette runs over `HelpModal`; pop the help before `run_action` or `#`/`%`
  stay blocked by `check_action` (LLR-5627.4).
- Tests asserting painted bars/rows must `app.clear_notifications()` first; toasts
  overlay the compositor strips.
- POSIX `Registry.load` drops `G:\...` paths; construct the `BoardEntry` verbatim in
  layer-0 fixtures, and expect `#` in the kanban/gantt bar (118 more: `+11`, 80: `+23`).
