# Commission — batch 2026-12-21-batch-01 (batch 10: B8/B9 polish, 100% English palette, working-days consistency, and green CI)

**Status:** approved by the owner on 2026-12-21.
- Order approved: Track 0 (git worktree & merged branch cleanup — completed) → Batch 10 (this commission: `inc10A → inc10B → inc10C`) → Batch 11 (Project Info with TUI prototype round).
- B9-1 choice approved: integer working-day median in FLOW (`7`, matching Postmortem, e.g. `4wd`) while keeping the 8-week heatmap in calendar days.
- A-R0a-4 choice approved: remove Spanish aliases from `ctrl+p` so the palette and codebase are 100% English.

## Sources

- **Batch 9 owner verdict** (`.dev-flow/2026-12-18-batch-02/evidence/owner-verdict.json`):
  - Visual nits («corregir en el próximo lote»): `POSTMORTEM KEYS` Scroll line wraps `wheel too)`; `Transition log` `FULL_MESSAGE` cuts `The board is saved.`.
  - `A-R0a-4`: «No, todo be estar en inglés».
  - `B9-2`: working days consistency for open age, strip echo, and RETRO facts.
  - Next work: «backlog B8/B9 y respuestas abiertas».
- **Batch 8 & Batch 9 backlogs** (`2026-12-18-batch-01/05-batch-end.md`, `2026-12-18-batch-02/05-batch-end.md`, `e5-review-r0r1.md`):
  - `B8-2` (first-outcome cascade ladder width), `B8-5` (atomic Plan keep undo),
  - `B9-1` (FLOW working days + integer median), `B9-2` (open age, strip echo, RETRO in `wd`),
  - `B9-3` (`LensBoard` per-origin calendar for `silent_wd`), `B9-5` (`LensBoard` `_baseline=False` & `log_next`),
  - `B9-6` (`E5-B9-3/4/5` simplicity cleanup).
- **CI hygiene** (run `50867169696` on `main` `488facf`):
  - `ubuntu-latest` pre-existing failures: `TC-2409` (POSIX case-sensitive path vs `Path(str(p).upper())`) and `AT-4656` (LF vs Windows CRLF golden hash on `x` deck export).
  - `windows-latest` thin margin: `TC-518` (`migrate_links` rotating 800×400 arm ~1.28 s local / ~2.05 s Win CI against 2.0 s D-526 bound).

## Stories

- **US-6001, inc10A — 100% English palette and unclipped Batch 9 copy.** As the owner, `ctrl+p` searches only in English (and key names) with no Spanish exemption in the English law guard, the `POSTMORTEM KEYS` modal shows every binding on one unwrapped line at every terminal size, and the 32 MiB `Transition log` warning fits on the clock row with `The board is saved.` intact.
- **US-6002, inc10A — Accurate first cascade outcome and atomic Plan undo.** As the owner, the first cascade outcome of a session degrades cleanly on the status line without being clipped when `y notices` appears (`B8-2`), and undoing a kept Plan writes the board atomically (`B8-5`).
- **US-6003, inc10B — Consistent working days across roadblocks, strip, RETRO, and FLOW.** As the owner, roadblock open ages, resolution echoes, RETRO facts/rows, and FLOW cycle times/medians (integer `wd`, keeping the 8-week calendar heatmap) all count working days on the board's calendar (`B9-2`, `B9-1`).
- **US-6004, inc10B — Accurate, lean multi-board Lens.** As the owner, in the `#` lens each foreign board's roadblock silence counts on its own board's calendar (`B9-3`), and composing a `LensBoard` builds no unused history baseline and leaves no stranded `log_next` queue (`B9-5`).
- **US-6005, inc10C — Clean internals and 100% green CI on Linux and Windows.** As the owner, the `E5-B9-3/4/5` duplications and dead guards are removed (`B9-6`), `migrate_links` stays comfortably inside D-526's 2.0 s bound on Windows CI (`TC-518`), and both `ubuntu-latest` and `windows-latest` pass with 0 failures (`TC-2409`, `AT-4656`).

## Increments (`inc10A → inc10B → inc10C`)

| Inc | Scope | Source files (≤ 4) |
|---|---|---|
| **inc10A** | English-only palette (`A-R0a-4`), 2 visual nits (`POSTMORTEM KEYS`, `FULL_MESSAGE`), `B8-2`, `B8-5` | `keymap.py`, `postmortem_view.py`, `history.py`, `app.py` *(+ `README.md`)* |
| **inc10B** | Working days consistency (`B9-2`, `B9-1`), `LensBoard` per-board calendar & lean init (`B9-3`, `B9-5`), `views.py` dead-code part of `B9-6` | `views.py`, `strip.py`, `lens.py`, `models.py` |
| **inc10C** | Remaining simplicity cleanup (`B9-6`: `app.py`, `modals.py`, `history.py`) + CI 100% green (`TC-518` `migrate_links` optimization, `TC-2409`, `AT-4656`) | `models.py`, `app.py`, `modals.py`, `history.py` |

No new TUI layout/view is added in Batch 10, so no prototype round is needed here (Batch 11 — Project Info — opens with a full truecolor TUI prototype round).

## Rules carried from batches 5–9

- Full `dev-flow` per increment (`E1 → E2 → E3 where shared/I/O → E4 build ∥ tests + mutants → E5 review + law guards + trace_check`).
- Test only touched suites + the 9 law guards per increment; run the full suite once at batch end.
- `HOME` is always a fresh temp directory and `NO_COLOR` is unset; `~/.taskboard` and the OS clipboard are never touched.
- Strictly English in code, tests, commits, UI copy, and `.dev-flow` records; zero personal identity or local home paths in any new file or commit.
- Neutral commit author/committer (`jav201 <46639531+jav201@users.noreply.github.com>`).

## Branch, base, and IDs

- Branch: `feat/ux-a-batch10-polish-ci`, opened at `main` `488facf`.
- **inc10A:** `US-6001..6002`, `HLR-6001..6005`, `LLR-6001.1..6005.2`, `TC-7501..7599` (`AT-6001..6005`).
- **inc10B:** `US-6003..6004`, `HLR-6010..6019`, `TC-7600..7699` (`AT-6010..6019`).
- **inc10C:** `US-6005`, `HLR-6020..6029`, `TC-7700..7799` (`AT-6020..6029`).
