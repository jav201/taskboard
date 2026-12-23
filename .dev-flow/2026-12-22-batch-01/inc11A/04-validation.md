# Validation — inc11A (batch 2026-12-22-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: `Project` first-class `notes`, `urls`, `images` fields (appended after
`stages`), total `Project.from_dict`, omit-when-empty `Board._to_dict` serialization
(byte-identical JSON on empty-info projects), pure detection & `"INFO"` task migration
helpers (`INFO_TASK_TITLE_RE`, `MigrateResult`, `project_has_info`, `find_info_tasks`,
`migrate_task_to_project_info`), and cross-board `move_project` project-image collision
refusal, symlink boundary, reference rewrite, and atomic move (`US-6101`, `I-11-1`–`I-11-3`).

- **Source files changed (2, ≤ 4 cap):** `taskboard/models.py`, `taskboard/boards.py`.
- **Requirements:** 1 US (`US-6101`), 5 HLR (`HLR-6101`–`HLR-6105`), 13 LLR
  (`LLR-6101.1`–`LLR-6105.3`); 18 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-11A.md` (18 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-11A.cw.md` (`not read=0 nodes=4 entities=4 edges=5`)
  and `graph-11A.cw.md` (`not read=0 nodes=7 entities=5 edges=12`).
- **E3 design & security review:** `03-e3-review.md` — 0 BLOCKER, 0 MAJOR, 0 MINOR
  (`R-E3-11A-1` applied inline).

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `700aa61` (before any source edit):** `evidence/e4-red.txt` (temp user
   paths redacted) — **18 failed, 0 passed** in 0.73 s on `tests/test_batch11_inc11a.py`.
2. **GREEN inc11A + 6 touched/related suites:** `evidence/e4-green.txt` — **212 passed,
   0 failed** in 25.35 s (`test_batch11_inc11a`, `test_boards_move`, `test_boards`,
   `test_boards_backlog_round`, `test_stages_model` with `test_tc_6509` updated for
   `LLR-5701.9` amendment, `test_team_sync`, `test_history_log`).
3. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_11a.py`) —
   **15/15 killed** (0 survived, 0 timeout) in 11 s across every LLR negative control.
4. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed,
   0 failed** in 131.69 s (`test_markup_census`, `test_markup_sites`, `test_keymap`,
   `test_readme`, `test_colour_budget_app`, `test_hygiene`, `test_english`,
   `test_prism_laws`, `test_help_keys`, `test_privacy_sweep`).

## E5 review

- Diff audited line by line (`+134/-18` across `models.py` and `boards.py`): zero dead code,
  zero markup-unsafe strings, zero privacy leaks, shared `_rewrite_image_refs` helper in
  `boards.py` avoiding task/project duplication, `TeamState.push` verified never to serialize
  `Project` records.
- `tests/test_stages_model.py::test_tc_6509_the_new_fields_are_appended_after_id` updated
  strictly for the `LLR-5701.9` amendment (`project_fields[-5:] == ["id", "stages", "notes",
  "urls", "images"]`), keeping all positional guarantees intact.

## What was not run

- The full ~7,450-test suite (runs once at Batch 11 end per dev-flow policy).
- Windows / Python 3.12 CI (runs when Batch 11 is pushed).
- `~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Run with `--req .dev-flow/2026-12-22-batch-01/inc11A/01-requirements.md --base 1bf4ae8 --src taskboard`:

```
trace_check: 1 US, 18 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
