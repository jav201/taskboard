# E4 integration — incG2 (the entry log on `E`), batch 2026-12-17-batch-03

Integrator: Claude (Opus 5.5). Worktree `/home/javierg/github/taskboard-wt/g2-integ`, branch
`e4-incG2-integ`, HEAD `46ea488` (the implementer's and the tester's work merged on batch 7 with
incG1). Increment base for trace_check: `c7e725e`. No source file under `taskboard/` changed at
integration. No git command that changes state was run. Every python run had `HOME=$(mktemp -d)`.

## First run (before any integration fix)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/g2-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line <the 20 files of the brief>
FAILED tests/test_quick_add.py::test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged
FAILED tests/test_quick_add.py::test_AT_5669_key_reach_and_routing - Assertio...
FAILED tests/test_status_line.py::test_TC_6185_LLR_5671_5_clock_and_keybar_unchanged_at_118
FAILED tests/test_status_line.py::test_TC_6214_LLR_5679_1_no_key_changes_and_bindings
FAILED tests/test_project_order_app.py::test_AT_5617_the_keys_and_the_maps - ...
FAILED tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words
6 failed, 674 passed, 2 skipped in 744.47s (0:12:24)
```

A seventh failure was seen in a law-guard pre-run on the same tree, before the README edit (the
long run read the README after the edit had landed, so it shows only six):

```
FAILED tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat
E   AssertionError: E (Entry) is bound but the README never mentions it
```

All 105 new incG2 nodes (`test_entries.py`, `test_entries_app.py`) passed on the first run. Every
failure is the planned ripple of the new primary `E` row (LLR-5713.1) into older snapshots. No
code defect was found.

## Failures: cause, side, requirement, fix

1. `tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat`
   - Cause: `E` is bound but the README key table had no row for it.
   - Side: documentation (the README is the seat law's data).
   - Requirement: §9 / E3-G2-20 (the README row is mandatory), HLR-5651.
   - Fix: the implementer's proposed row, `README.md:159`.
2. `tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words`
   - Cause: the frozen `KEYBAR_BASE` predates `E`. At 80 columns the gantt primary bar now sheds
     `↓ ↑` and counts them (`+2`); the gantt 118 more bar sheds `C` (`+10`).
   - Side: test (snapshot data).
   - Requirement: LLR-5713.1; conductor ruling (the 80-column shed is the shipped fit rule).
   - Fix: both strings recomputed with `key_bar_plain` on the merged tree,
     `tests/test_colour_budget_app.py:486` and `:506-507`, with a dated comment.
3. `tests/test_quick_add.py::test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged`
   - Cause: `len(KEYMAP) == 70`; the merged seat has 71 rows.
   - Side: test (snapshot count).
   - Requirement: LLR-5713.1; conductor ruling.
   - Fix: `tests/test_quick_add.py:1615` reads 71 (computed `len(KEYMAP)`), with a comment.
4. `tests/test_quick_add.py::test_AT_5669_key_reach_and_routing` (and TC-6175's snapshot loop)
   - Cause: stale `key_bar` snapshots in incS2's examples.
   - Side: test (example data).
   - Requirement: LLR-5713.1; conductor ruling.
   - Fix: incS2's generator was re-run whole on the merged tree. Only `key_bar` changed,
     `.dev-flow/2026-12-17-batch-02/incS2/examples/examples.json:1083-1140` (8 `plain` strings).
     Every `a_key`/`a_add` is unchanged.
5. `tests/test_status_line.py::test_TC_6185_…` and `::test_TC_6214_…`
   - Cause: stale incS3 `keybar.primary`/`keybar.more` and `bindings` (no `E`).
   - Side: test (example data).
   - Requirement: §9 (named re-baseline), LLR-5713.1.
   - Fix: `.dev-flow/2026-12-17-batch-02/incS3/examples/examples.json:164-169` and the new `E`
     binding at `:267-272`.
6. `tests/test_project_order_app.py::test_AT_5617_the_keys_and_the_maps`
   - Cause: stale incT2 `keys.bar.widths` (kanban more at 196/194/118/80).
   - Side: test (example data).
   - Requirement: LLR-5713.1; conductor ruling.
   - Fix: `.dev-flow/2026-12-17-batch-01/incT2/examples/examples.json:853-878`. The values are
     `plain` and `dropped` at 118 (15) and at 80 (28); `shows_K`/`shows_J` are unchanged.
   - `tests/test_project_order.py` reads the same data: 12 passed.

### How the incS3 and incT2 examples were computed

Neither generator runs whole on the merged tree, for reasons that predate this increment:
- incT2's generator asserts that `K`/`J` are absent from `KEYMAP`;
- incS3's generator trips on a later batch's `_real_board` in `_cascade_toast`.

So a throwaway script recomputed only their
key-bar fields:
- it uses each generator's own formula (incT2 `compute_examples.py:584-604`, incS3 `:350-354`)
  on the REAL merged `KEYMAP`, which already carries the rows those generators model in memory;
- it first asserts that the JSON round-trips byte-identically through
  `json.dumps(indent=1, ensure_ascii=False)`.

No value was typed, and `git diff` shows only those fields changed. The script was run from
`/tmp/g2integ` with `-I` and the worktree as its argument; a copy is kept at
`evidence/e4-integ-rebase_keybar.py`.

## Rulings applied

- **E3-G2-10 (G-10).** The examples' mirror `open_roadblocks` now takes `next` from the
  follow-up with the latest `at`, ties by stored order (the later stored wins). This is the
  implementer's rule (`taskboard/entries.py:179-185`), now at `compute_examples.py:280-288`.
  - Two new inputs, `followups_out_of_order` and `followups_same_day`, give the new example
    `latest_followup` (`compute_examples.py:815-836`, `examples.json:328-339`).
  - The regenerated `examples.json` changed only by the new key.
  - The tester's addendum test now reads both cases from the examples instead of computing them
    in the body (`tests/test_entries.py:164`, inputs registered at
    `tests/entries_fixture.py:67`). The assertion is stronger: it adds the tie case.
  - Two negative controls (probes outside the repo) each turn it RED: "last stored" and "first
    stored on a tie".
  - The case row is `02-test-cases-G2.md` LLR-5712.1/5. The LLR-5712.1 text is untouched (see
    the notes for the next workers).
- **G-2:** `E` opens in the setup view. Kept; no change.
- **G-11:** accepted as written; no change.

## trace_check

At first the §9 amended-canon table rows read as 10 active requirements with no case. Following
the incS3/incT3 precedent, `02-test-cases-G2.md` gains "Amended canon case rows" (`:249`). Each
of HLR-5651, 5652, 5657, 5659, 5661, 5672, 5675, 5678, LLR-4301.2 and LLR-5674.1 is mapped to
the incG2 test that verifies its amendment.

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md --base c7e725e --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md
trace_check: 1 US, 55 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

Only the expected pre-E5 EVID line remains.

## Final GREEN run

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/g2-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=short -rs tests/test_entries.py tests/test_entries_app.py tests/test_stages_model.py tests/test_stage_editor_app.py tests/test_stage_save_app.py tests/test_people_email.py tests/test_when_strip.py tests/test_when_strip_app.py tests/test_quick_add.py tests/test_status_line.py tests/test_project_order_app.py tests/test_lens_app.py tests/test_modal_keys.py tests/test_app.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
=========================== short test summary info ============================
SKIPPED [1] tests/test_app.py:1283: windows clipboard path only
SKIPPED [1] tests/test_app.py:1372: windows clipboard path only
680 passed, 2 skipped in 733.14s (0:12:13)
```

The two skips are platform guards that predate this increment (they skip on Linux); they also
skipped on the first run. No assertion was weakened, no test deleted or skipped.

## For the next workers

- The LLR-5712.1 text still says only "the latest follow-up carrying one". The canon pass
  should pin "latest `at`, ties by stored order" and add the `latest_followup` threshold
  (E3-G2-10).
- incT2's and incS3's generators no longer run whole on the merged tree. Re-baseline their
  key-bar fields with the generators' formulas on the real `KEYMAP`, as `evidence/e4-integ-rebase_keybar.py`
  did, or repair the generators at the batch end.
- Each new primary key sheds more of the 80-column gantt bar. `↓ ↑` are now counted (`+2`), not
  shown; the owner's 194/196 terminals are unaffected.
