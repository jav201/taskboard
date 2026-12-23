# Commission — batch 2026-12-23-batch-01 (batch 12: Gantt Tab toggle, zero-flake CI, and Plan/Postmortem speed)

**Status:** approved by the owner on 2026-12-23 (order explicitly requested: Gantt `Tab`
toggle first, then Block B CI determinism and Plan/Postmortem speed).
- **Branch:** `feat/ux-a-batch12-ci-perf-gantt-tab`, opened at `main` `588823e` (Batch 11
  merged, PR #17).
- **Scope:**
  1. **`inc12A` (FIRST — real manual-pass UX finding):** Gantt (`3`) `Tab` layout toggle
     (`Stages` ↔ `Tasks` all-projects view) so adding stages to one project never traps or
     hides unstaged projects in Gantt, with a subtle unstaged-project cue (`· N without
     stages (⇥ all)` / `· all projects (⇥ stages)`), sticky session posture, clean selection
     handoff, and updated `?` Help, `ctrl+p` Palette, keybar, and `README.md`.
  2. **`inc12B` — Zero-flake cross-platform CI & timer hygiene:** make `test_report_cli.py`
     immune to UTC-midnight rollover, cancel pending autosave timer in `CaptureView._flush`
     (`test_tc_6909`), eliminate timing races in `test_at_5842_the_bars_live` and
     `test_milestone_row_at.py::board_frame` (`test_AT_4602_folding`), and add deterministic
     operation-count verification for `B9-7` (`TC-7256`).
  3. **`inc12C` — Plan & Postmortem speed + small guards (`B8-4`, `B8-6`, `B8-7`, `B9-8`):**
     fast ordinal workday lookup inside `plan.schedule`/`_layout` (dropping Windows keystroke
     cost from ~55 ms to `<10 ms`, fixing `test_tc_6764`/`test_at_5829`), `B8-6` `date.min`
     solo slot guard, `B8-4` incremental/cached painting in `plan_view.py` + `B8-7` clip
     below 80 cols, and `B9-8` `stat`-keyed `(path, st_mtime_ns, st_size)` cache on
     `history.read` in `postmortem_view.py::compile_for`.

## Stories

- **US-6201, inc12A — Gantt (`3`) `Tab` toggle (`Stages` ↔ `Tasks` all-projects view).** As
  the owner, when any project on my board has stages, I can press `Tab` in Gantt (`3`) to
  flip between Stage Gantt (default) and the classic all-projects Task Gantt (showing every
  staged and unstaged project plus Inbox, with `F` cycling all projects), and see a subtle
  header cue telling me how many unstaged projects exist and that `⇥` switches modes.
- **US-6202, inc12B — Zero-flake cross-platform CI and clean autosave timer hygiene.** As
  the owner, both `ubuntu-latest` and `windows-latest` CI runs pass deterministically
  regardless of UTC midnight rollover or runner VM load, and explicit pad flushes cancel
  redundant autosave timers.
- **US-6203, inc12C — Fast Plan keystrokes and instant repeat Postmortem opens.** As the
  owner, `p` Plan schedules and repaints with large headroom below 50 ms even on loaded
  Windows machines, handles edge dates and sub-80-col widths safely, and `r` Postmortem
  reuses a `stat`-validated history cache when `history.jsonl` has not changed.

## Increments (`inc12A → inc12B → inc12C`)

| Inc | Scope | Source files (strictly ≤ 4) |
|---|---|---|
| **inc12A** | Gantt (`3`) `Tab` toggle (`Stages` ↔ `Tasks`), unstaged/stages header cues, selection/focus handoff, keybar/`?`/`ctrl+p`/`README.md` | `taskboard/keymap.py`, `taskboard/views.py`, `taskboard/app.py` *(+ `README.md`)* *(3 source files)* |
| **inc12B** | `CaptureView._flush` timer cancel + deterministic CI fixes (`test_report_cli.py`, `test_plan_view_app.py`, `test_milestone_row_at.py`, `B9-7` `test_postmortem_bounds.py`) | `taskboard/app.py` *(1 source file + 4 test files)* |
| **inc12C** | `plan.py` fast workday lookup + `B8-6`, `plan_view.py` `B8-4` + `B8-7`, `postmortem_view.py` `B9-8` stat-keyed cache | `taskboard/plan.py`, `taskboard/plan_view.py`, `taskboard/postmortem_view.py` *(3 source files)* |

## Rules carried from batches 5–11

- Full `dev-flow` per increment (`E1 → E2 → E3 where shared/I/O → E4 RED ∥ build → GREEN + mutants → E5 review + all 9 law guards + privacy sweep + trace_check`).
- Test only touched suites + the 9 law guards per increment; run the full suite once at batch end.
- `HOME` is always a fresh temp directory and `NO_COLOR` is unset; `~/.taskboard` and the OS clipboard are never touched.
- Strictly English in code, tests, commits, UI copy, and `.dev-flow` records; zero personal identity or local home paths in any file or commit.
- Neutral commit author/committer (`jav201 <46639531+jav201@users.noreply.github.com>`).

## ID allocation

- **inc12A:** `US-6201`, `HLR-6201..6204`, `LLR-6201.1..6204.x`, `TC-8001..8029`, `AT-6201..6204`.
- **inc12B:** `US-6202`, `HLR-6210..6214`, `LLR-6210.1..6214.x`, `TC-8030..8059`, `AT-6210..6214`.
- **inc12C:** `US-6203`, `HLR-6220..6224`, `LLR-6220.1..6224.x`, `TC-8060..8099`, `AT-6220..6224`.
