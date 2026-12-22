# Batch end — 2026-12-22-batch-01 (batch 11: Project Info)

**Status: ready for owner push/PR approval (not yet pushed or merged).**
- Branch `feat/ux-a-batch11-project-info` opened at `main` `1bf4ae8` (PR #16 merged).
- All 4 increments (`inc11A`, `inc11B`, `inc11C`, `inc11D`) completed full `dev-flow`,
  verified GREEN with **67/67 mutants killed** (0 survived, 0 timeout) and **111/111 law
  guards + privacy sweep** (0 new markup exemptions, `PINFO_TITLE` `.notify` count = `1`).
- Total source footprint across `taskboard/` and `README.md`: **12 files, +1,742 / -46 lines**
  (including new `taskboard/project_info_view.py`).
- One full-suite battery ran at batch end (`7,444 passed, 64 skipped, 21 failed`, **0 real
  product defects**), followed by one corrective pass (`R-BE-B11-1..7`: conditional
  `PI_DECK_CSS` restoring all 9 deck SHA-256 goldens without modifying any golden hash + 6
  pre-existing `KEYMAP` seat test re-baselines with 0 weakened assertions), Code-Wire E2
  extraction (**0 real behavioral drift**), canon fold (**+77 new rows, 14 amended**), and
  `trace_check --canon` (**0 gap(s)**).

## Increments

| Inc | Commit | Scope | Source files (≤ 4) | E3 | E5 | Mutants | Validation |
|---|---|---|---|---|---|---|---|
| `inc11A` | `f67260d` | `Project` `notes`/`urls`/`images` fields & total `Project.from_dict`, omit-when-empty JSON persistence (byte-identical for empty projects), `project_has_info`, `find_info_tasks`, `migrate_task_to_project_info` (`MigrateResult`), and cross-board `images/<project_id>/` carry with collision refusal & symlink boundary | `models.py`, `boards.py` | 0 B, 0 M, 0 m (`03-e3-review.md`) | 0 B, 0 M, 0 m | **15/15 killed** | `inc11A/04-validation.md` |
| `inc11B` | `ba50fc6` | `D Project info` key seat after `r Postmortem` (`bar=False`, `views=("kanban", "gantt")`, `also="the P list"`, English search words) + `README.md`, subtle dim `· info` indicators in Kanban/Gantt/Stage Gantt, `P` list `D` binding + `· info` / `· INFO↑` badges, and `TaskboardApp` seat/palette wiring | `keymap.py`, `views.py`, `modals.py`, `app.py` *(+ `README.md`)* | n/a | 0 B, 0 M, 0 m | **17/17 killed** | `inc11B/04-validation.md` |
| `inc11C` | `a766cd8` | Variant A right-docked `ProjectInfoDrawer` (`68`/`56`/`-full`, mutual exclusion with `TrayPanel`, `esc` order), Pillow truecolor half-block (`▀`) image previews (zero `textual_image`), in-drawer quick-open (`1..9`, `o`, `O`, `e`, `M`, `↑/↓/j/k`, `D`), split `InkArea` `ProjectInfoEditModal` (`alt+1..6`, `@mentions`, `alt+i` paste, `alt+s` save), `MigrateInfoModal` (`a`/`k`/`esc`), `ctrl+p` `"Move task into Project info"`, atomic save/rollback, single `_pinfo_refuse`, and single-step `u` undo | `project_info_view.py` *(new)*, `app.py`, `taskboard.tcss` | 0 B, 0 M, 0 m (`03-e3-review.md`) | 0 B, 0 M, 0 m | **20/20 killed** | `inc11C/04-validation.md` |
| `inc11D` | `642f1a1` | `report_html.extract` `"info"` field + offline size-capped inline raster image embedding (`2 MiB`/image, `10 MiB`/report, magic-byte validation, zero local parent path leaks, zero network fetches), `H` workspace conditional `#s-project-info` section + *"Download this view"* parity + `safeDataImg`, and `x` deck compact `.pi-deck` Project Brief + `safe_data_image` | `report_html.py`, `report_workspace.py`, `report_deck.py` | 0 B, 0 M, 0 m (`03-e3-review.md`) | 0 B, 0 M, 0 m | **15/15 killed** | `inc11D/04-validation.md` |

- **Total mutants:** **67/67 killed** (0 survived, 0 timeout, 0 n/a).
  - `inc11A`: **15/15 killed**.
  - `inc11B`: **17/17 killed**.
  - `inc11C`: **20/20 killed** (strengthened `test_tc_7907` with an existing POSIX `//` path for
    `M11-LLR-6122.2-img-gate`).
  - `inc11D`: **15/15 killed** (strengthened `test_tc_7963` pre-read spy for
    `M06-LLR-6131.2-totalcap`; re-verified **15/15 killed** after `R-BE-B11-1`).
- **Total active requirements:** 4 US (`US-6101`–`US-6104`), 21 HLR (`HLR-6101`–`HLR-6105`,
  `HLR-6110`–`HLR-6113`, `HLR-6120`–`HLR-6126`, `HLR-6130`–`HLR-6134`), 52 LLR; **73 active
  HLR+LLR (0 withdrawn)**.

## Full suite

Ran once on `642f1a1` across 6 balanced parallel chunks covering all 221 test files (`HOME`
isolated per group, `NO_COLOR` unset, Linux x86_64, Python 3.14.10, Textual 8.2.8).
- **Evidence:** `evidence/full-suite-batch11.txt`.
- **Result:** **7,444 passed, 64 skipped, 21 failed.**
  - G1 (37 files): 1,112 passed, 0 skipped, 6 failed.
  - G2 (37 files): 1,051 passed, 1 skipped, 2 failed.
  - G3 (37 files): 1,158 passed, 4 skipped, 0 failed.
  - G4 (37 files): 1,601 passed, 26 skipped, 3 failed.
  - G5 (37 files): 1,516 passed, 7 skipped, 2 failed.
  - G6 (36 files): 1,006 passed, 26 skipped, 8 failed.
- **0 real product defects.**
  - Skips are Windows-only arms and Playwright browser tests (run on CI with
    `TASKBOARD_REQUIRE_BROWSER=1`).
  - `test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` is the
    pre-existing local-clone check (`git config core.hooksPath` is unset locally; CI sets
    `git config core.hooksPath .githooks` in `.github/workflows/ci.yml`).

## Corrective pass (`R-BE-B11-1..7`)

`evidence/batch-end-fixes.md` — **1 scoped CSS refinement in `report_deck.py`, 0 golden
hashes modified, 6 pre-existing `KEYMAP` seat test files re-baselined, 0 weakened assertions,
0 law guards modified.**
1. **`R-BE-B11-1` (`taskboard/report_deck.py`, `inc11D` / `LLR-3105.1` / `LLR-6133.1`):**
   moved `.pi-deck` rules (and its mobile `@media (max-width:700px)` rule) out of
   unconditional `CSS` into `PI_DECK_CSS`, appending `PI_DECK_CSS` in `render(d)` only when
   `any(p.get("info") for p, _ in entries)`. Decks without Project Info remain 100%
   byte-for-byte identical to `main` `1bf4ae8`, restoring all 9 deck golden SHA-256 tests
   (`AT-4656`, `TC-4931[1,2,3]`, `TC-7708`, `TC-6048`, `TC-6054`, `AT-5636`, `TC-6067`).
2. **`R-BE-B11-2` (`tests/test_added_list.py::test_TC_4321`, `inc11B`):** added `"D"` after
   `"r"` in `global_keys("gantt")`.
3. **`R-BE-B11-3` (`tests/test_batch10_inc10a.py::test_tc_7501` & `test_at_6001`, `inc11B`):**
   pinned `inc11B`'s English `D` extra words (`+ 1` row) read from `inc11B/examples/examples.json`.
4. **`R-BE-B11-4` (`tests/test_plan_keep_units.py::test_tc_6861[seat, help-76]`, `inc11B`):**
   pinned `D Project info` between `r Postmortem` and `Q New project`, and excluded `D` beside
   `^p` and `r` when isolating P3's width-76 packing.
5. **`R-BE-B11-5` (`tests/test_plan_keep_app.py::_help_entries`, fixing 4 tests, `inc11B`):**
   inserted `D Project info` right after `r Postmortem`.
6. **`R-BE-B11-6` (`tests/test_postmortem_view_units.py::test_tc_7413`, `inc11B`):** updated
   seat count (`+ 1` = 78) and pinned the exact `also` map (`postmortem` + `project_info` →
   `"the P list"`).
7. **`R-BE-B11-7` (`tests/test_stage_gantt_keys.py::test_TC_6412`, `inc11B`):** updated seat
   count (`+ 1` = 78) and pinned `[k.keys for k in KEYMAP].count("D") == 1`.

- **Verification re-runs:**
  - All 20 fixed tests + `test_batch11_inc11d.py` + `test_report_deck.py`: **47 passed,
    4 skipped (Playwright), 0 failed** in 15.53 s.
  - `inc11D` mutant battery (`e4_mutants_11d.py`) after `R-BE-B11-1`: **15/15 killed**.
  - All 9 law guards + privacy sweep + `test_requirements.py` + all 4 Batch 11 suites
    (`inc11A`–`inc11D`): **188 passed, 0 failed** (`164` + `24` colour budget; **0 new
    markup exemptions**).

## E2 extraction (`R-E2X-B11-1`)

`evidence/batch-end-e2-extraction.md` (raw report: `evidence/batch-end-e2-diff-report.md`):
- Ran `codewire_marks.py --layered` + `codewire_extract.py --layered` across all 8 Batch 11
  graphs (`inc11A`–`inc11D`) in a throwaway git clone (deleted immediately).
- **Result:** `marks=57`, `graph_nodes=60`, `calls=100`, `findings=57`, `parse_failures=0`,
  **0 real behavioral drift** (3 Textual widget/modal `class` nodes, 2 pre-existing
  `boards._refusal` team parameters, 1 `events.Resize` alias, 15 unannotated params + 2
  unannotated returns matching repo style, 29 extractor `out:` shorthand artifacts, 5 info
  entries).

## Canon fold & `trace_check`

- **Canon (`REQUIREMENTS.md`):** appended **77 new rows** (4 US, 21 HLR, 52 LLR) and marked
  **14 pre-existing canon rows** with `(amended by 2026-12-22-batch-01, ...)` (`HLR-404`,
  `LLR-1603.2`, `LLR-2206.1` [actual canon id for `boards.move_plan`/`move_project`],
  `LLR-3101.1`, `LLR-3102.1`, `LLR-3103.1`, `LLR-3105.1`, `LLR-5101.1`, `LLR-5701.9`,
  `LLR-5808.2`, `LLR-5901.5`, `LLR-5971.4`, `LLR-5972.1`, `LLR-6001.1`).
- **`trace_check --canon`** run across `inc11A`, `inc11B`, `inc11C`, and `inc11D` against
  `--base 1bf4ae8 --src taskboard --fixes .dev-flow/2026-12-22-batch-01/evidence/batch-end-fixes.md --canon REQUIREMENTS.md`:

```
trace_check: 4 US, 73 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## What awaits CI (not yet observed locally)

This branch has **not been pushed** yet. Local verification ran on Linux x86_64, Python
3.14.10, without Playwright (and with local `git config core.hooksPath` unset). Pushing and
opening PR #17 will run CI on:
1. **`ubuntu-latest` (Python 3.12 + Playwright):** confirm **0 failed** across the entire
   suite including `test_precommit_gate`, `test_report_workspace.py`,
   `test_postmortem_report_page.py`, and all Playwright browser tests under
   `TASKBOARD_REQUIRE_BROWSER=1`.
2. **`windows-latest` (Python 3.12 + Playwright):** confirm **0 failed** across the entire
   suite, including cross-platform deck SHA-256 parity (`AT-4656`, `TC-7708`), `os.startfile`
   image-open path (`inc11C`), and Windows clipboard/path gates.

## Deferred items

- **Windows Terminal manual checklist (batches 4–11):** deferred to the joint manual pass
  after Batch 11 merges (includes testing `D` drawer layout at wide/mid/narrow widths,
  `alt+i` clipboard image paste, truecolor half-block previews, `O` raw open via
  `os.startfile`, and opening offline `H`/`x` reports in a browser).
