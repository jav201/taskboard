# Validation — inc11B (batch 2026-12-22-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: key seat `D` (`Project info`) in `keymap.py` and `README.md`, subtle dim
`· info` indicators across Kanban (`band_rule_facts`), Gantt (`_gantt_group_label`), and Stage
Gantt (`_stage_gantt_rows`), `ProjectPicker` (`P`) `D` binding / two-line title / `· info`
and `· INFO↑` row badges, and `TaskboardApp` `action_project_info` / `open_project_info` seat
seam and `ctrl+p` forwarding over `ProjectPicker` (`US-6102`, `I-11-4`).

- **Source files changed (4, ≤ 4 cap):** `taskboard/keymap.py`, `taskboard/views.py`,
  `taskboard/modals.py`, `taskboard/app.py` (+ `README.md`).
- **Requirements:** 1 US (`US-6102`), 4 HLR (`HLR-6110`–`HLR-6113`), 9 LLR
  (`LLR-6110.1`–`LLR-6113.2`); 13 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-11B.md` (13 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-11B.cw.md` (`not read=0 nodes=7 entities=2 edges=3`)
  and `graph-11B.cw.md` (`not read=0 nodes=10 entities=2 edges=8`).

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `b3478f1` (before any source edit):** `evidence/e4-red.txt` (temp paths
   redacted) — **13 failed, 0 passed** in 1.45 s on `tests/test_batch11_inc11b.py`.
2. **GREEN inc11B + 11 touched/re-baselined suites:** `evidence/e4-green.txt` — **233 passed,
   0 failed** across 4 isolated chunks (`test_batch11_inc11b` 13/13, `test_batch11_inc11a`
   18/18, `test_palette_seat_units` 23/23, `test_tray_keys`, `test_tray_model`,
   `test_present_entries_keys` 14/14, `test_palette_seat_app` 79/79, `test_stage_gantt_frame`
   28/28, plus re-baselined cases in `test_tray_app`, `test_status_line`, `test_quick_add`,
   `test_postmortem_view_app` 13/13).
3. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_11b.py`) —
   **17/17 killed** (0 survived, 0 timeout) in 16 s across every LLR negative control.
4. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed,
   0 failed** in 132.91 s (`test_markup_census`, `test_markup_sites`, `test_keymap`,
   `test_readme`, `test_colour_budget_app`, `test_hygiene`, `test_english`,
   `test_prism_laws`, `test_help_keys`, `test_privacy_sweep`).

## E5 review

- Diff audited line by line across all 4 source files + `README.md`:
  - `taskboard/keymap.py`: single `Key("D", "D", "project_info", "Project info", ...)` row
    right after `r Postmortem`, `bar=False`, `views=("kanban", "gantt")`, `also="the P list"`,
    English search words.
  - `taskboard/views.py`: `band_rule_facts` preserves milestone runs and `<= w` width (zero
    changes when `project_has_info(p)` is `False`); `_gantt_group_label` appends dim `"info"`
    at lowest retention priority when `label_w >= 26`; `_stage_gantt_rows` appends dim
    `" · info"` only when `vis(p.name) + 7 <= room`.
  - `taskboard/modals.py`: `ProjectPicker` binds `D`, updates two-line `.modal-title` with
    `D info`, appends `· info` (accent) / `· INFO↑` (amber `soon`) via `Text.append` (zero
    markup parser calls), and delegates to `self.app.open_project_info(proj.id, from_list=True)`.
  - `taskboard/app.py`: `PINFO_TITLE = "Project info"`, single `def refuse(text)` notify site
    (`markup=False`), `action_project_info`, `open_project_info` seam, and `palette_run`
    forwarding over `ProjectPicker`.
- Re-baselined 9 existing seat/census tests strictly for the canon amendments declared in
  `inc11B/01-requirements.md` (`LLR-1603.2`, `LLR-5971.4`, `LLR-5972.1`), pinning `D` and
  `PINFO_TITLE` explicitly without weakening any invariant.

## What was not run

- The full ~7,450-test suite (runs once at Batch 11 end per dev-flow policy).
- Windows / Python 3.12 CI (runs when Batch 11 is pushed).
- `~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Verified post-commit with `--req .dev-flow/2026-12-22-batch-01/inc11A/01-requirements.md .dev-flow/2026-12-22-batch-01/inc11B/01-requirements.md --base 1bf4ae8 --src taskboard`: **0 gap(s)**.
