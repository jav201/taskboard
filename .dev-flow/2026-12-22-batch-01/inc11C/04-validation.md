# Validation — inc11C (batch 2026-12-22-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: Variant A right-docked `ProjectInfoDrawer`, split `InkArea` editor
(`ProjectInfoEditModal` with `alt+1..6`, `alt+0`, `alt+c` `ColourPalette`, `@mentions`
`MentionDrop`, live `notes_preview`, URLs, Images, `alt+i` clipboard paste under
`board.image_dir(project.id)`), `MigrateInfoModal` (`a` archive / `k` keep / `esc` cancel),
in-drawer shortcuts (`1..9`, `o`, `O`, `e`, `M`, `↑/↓/j/k`, `esc`, `D`), on-demand `ctrl+p`
command (`"Move task into Project info"`), atomic persistence with rollback, single
`PINFO_TITLE` notify helper, and single-step `u` undo (`US-6103`).

- **Source files changed (3, ≤ 4 cap):** `taskboard/project_info_view.py` *(new)*,
  `taskboard/app.py`, `taskboard/taskboard.tcss`.
- **Requirements:** 1 US (`US-6103`), 7 HLR (`HLR-6120`–`HLR-6126`), 18 LLR
  (`LLR-6120.1`–`LLR-6126.2`); 25 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-11C.md` (25 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-11C.cw.md` (`not read=0 nodes=8 entities=2 edges=4`)
  and `graph-11C.cw.md` (`not read=0 nodes=36 entities=4 edges=39`).
- **E3 design & security review:** `03-e3-review.md` — 0 BLOCKER, 0 MAJOR, 0 MINOR.

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `c4896e3` (before any source edit):** `evidence/e4-red.txt` —
   **25 failed, 0 passed** in 1.09 s on `tests/test_batch11_inc11c.py`.
2. **GREEN inc11C + 7 touched/related suites:** `evidence/e4-green.txt` — **205 passed,
   0 failed** across 3 isolated chunks (`test_batch11_inc11c` 25/25, `test_batch11_inc11b`
   13/13, `test_batch11_inc11a` 18/18, `test_palette_seat_units` 23/23, `test_tray_keys`
   18/18, `test_tray_model` 27/27, `test_palette_seat_app` 79/79, `test_tray_app`
   `AT_5801`/`5808`/`5809` 2/2).
3. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_11c.py`) —
   **20/20 killed** (0 survived, 0 timeout) in 27 s across every LLR negative control.
   Note: `M11-LLR-6122.2-img-gate` initially survived on Linux because mock `//server/...`
   paths did not exist on disk; strengthened `test_tc_7907` with a `//` prefix pointing to
   the existing temp PNG (`os.path.isfile == True`) so the UNC prefix guard is independently
   verified on POSIX as well as Windows.
4. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed,
   0 failed** in 134.96 s (`test_markup_census` with zero new exemptions, `test_markup_sites`,
   `test_keymap`, `test_readme`, `test_colour_budget_app`, `test_hygiene`, `test_english`,
   `test_prism_laws`, `test_help_keys`, `test_privacy_sweep`).

## E5 review

- Diff audited line by line across all 3 source files:
  - `taskboard/project_info_view.py`: one-way imports only, zero `textual_image` imports,
    deterministic Pillow truecolor half-block renderer with safe fallbacks, synchronous
    single-`Static` image section (zero async `remove_children()`/`mount()` races), full
    `InkArea` + `MentionDrop` + `ColourPalette` parity, basename-only image list in
    `MigrateInfoModal`, every Rich builder annotated `-> Text` with zero markup-parser calls.
  - `taskboard/app.py`: responsive `_pinfo_place` (`68`/`56`/`.-full` matching
    `PANEL_SIDE_MIN=120`), mutual exclusion with `TrayPanel`, board-switch and narrow
    `run_action` cleanup, single `_pinfo_refuse` (`PINFO_TITLE` notify AST count = `1`),
    cross-platform safe raw image open, atomic save + rollback, single-step `"project_info"`
    undo (restoring both project fields and `task.archived`), and `get_system_commands`
    yielding `"Move task into Project info"` on the main screen and its help overlay
    (`HelpModal`/`HelpScreen` so `? -> ?` matches `ctrl+p` row for row per `AT-5904`).
  - `taskboard/taskboard.tcss`: strictly scoped rules under `ProjectInfoDrawer`,
    `ProjectInfoEditModal`, `MigrateInfoModal`, and `#pinfo-*` (accent `#2dd4bf` on focus
    borders only).
- `tests/palette_fixture.py` re-baselined strictly for the declared `LLR-5901.5` amendment
  (reading `"Move task into Project info"` from `inc11C/examples/examples.json`).

## What was not run

- The full ~7,480-test suite (runs once at Batch 11 end per dev-flow policy).
- Windows / Python 3.12 CI (runs when Batch 11 is pushed).
- `~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Verified post-commit with `--req .dev-flow/2026-12-22-batch-01/inc11A/01-requirements.md .dev-flow/2026-12-22-batch-01/inc11B/01-requirements.md .dev-flow/2026-12-22-batch-01/inc11C/01-requirements.md --base 1bf4ae8 --src taskboard`: **0 gap(s)**.
