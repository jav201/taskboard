# Commission — batch 2026-12-17-batch-02 (variant A, batch 6: when strip, quick add, one status line)

**Status: approved by the owner on 2026-12-17.**
- His answer: «Sí, en paralelo». This batch runs at the same time as batch 5 (`2026-12-17-batch-01`).
- Windows first: «CI Windows + checklist». His note, verbatim: «Recuerda que la prioridad por
  ahora es windows.»

## Sources

- **PLAN-A**, batch 3: A5, A6 and A8 (`.dev-flow/2026-12-08-batch-01/PLAN-A.md` §2).
  - A7 (capture without a bucket) is left out. The capture-pad batch (2026-12-11-batch-02) rebuilt
    the pad; what A7 still lacks goes to the backlog once checked.
  - PLAN-A §2 is the corrected plan and is the authority. Its appendix table was raised against an
    earlier draft and uses that draft's numbering.
- **The variant-A verdict** (`.dev-flow/2026-12-08-batch-01/VERDICT.md`):
  - P3: small edits happen in one-line strips at the bottom (`d` plus a date word, with a live
    read-back);
  - D6: Enter commits the line, and y / n stays the rule for confirmations.
- **The prototype:** `prototypes/ux_revamp/variant_a.py`, which holds the strips, plus its
  captures and `prototypes/ux_revamp/ux-revamp.html`. It is throwaway and untracked.
- **The calendar batches** (2026-12-10-batch-01, 2026-12-11-batch-01): date words
  (`dates.read_date_word`, `dates.refusal_notice`), working days and the typed-date echo. The strip
  reads dates through these and never through a second parser.

## Branch and base

- **Branch:** `feat/ux-a-batch6-strips`.
- **Base:** `3e5cfa0`, which is `main` with batch 4 merged.
- **Shared files.** Batch 5 also changes `app.py` and `keymap.py`. Builds merge one after the other,
  and whichever batch merges second rebases on the first.

## Stories

- **US-5651.** As the owner, I change a task's due (and start) from a one-line strip with a date
  word (`d`, then `fri`, `+3d`, `jan 11`…). I read the result before Enter, linked tasks follow,
  and `w`/`W` move it a week later or earlier. A small date change no longer needs the full form.
  `Delete` still deletes.
- **US-5652.** As the owner, I add a task from a one-line strip (`a`, then the title and an optional
  trailing date word). `⇥` opens the full form with what I typed, so a quick task takes one line.
- **US-5653.** As the owner, I read the outcome of a move and its `u undo` on one status line under
  the clock, and refusals and warnings stay as notices, so outcomes stop piling up as toasts.

## Increments (approved order)

| inc | story | what (PLAN-A §2) | source files (≤ 4) |
|---|---|---|---|
| incS1 | US-5651 | **A5, the when strip on `d` and the week shift on `w`/`W`.** `d` opens the due strip; `Delete` keeps deleting. The strip echoes the parsed date, the pushes and `ends A → B` before Enter. An empty Enter leaves the task unchanged; `none` clears the date. The commit goes through `_apply_cascade`. A refusal is shown in place. One undo entry. `models.apply_plan` writes a start on a task that had none (the FIXED 7 amendment, with its own test). | new `strip.py`, `app.py`, `keymap.py`, `models.py` |
| incS2 | US-5652 | **A6, quick add on `a`.** `a` opens the add strip. Only a trailing date word is read; there is no size word, since a task has no duration. `⇥` falls through to `TaskModal`, prefilled. | `strip.py`, `app.py`, `modals.py` |
| incS3 | US-5653 | **A8, one status line.** Move outcomes and their `u undo` go to one line under the clock. Refusals and warnings stay on `notify`. | `ribbon.py`, `app.py` |

## Rules every increment carries

- **Windows first.**
  - Every key is checked for delivery on Windows Terminal through Textual 8.2.8 and recorded:
    `d`, `w`, `W`, `a`, `⇥` and `esc` in a one-line input.
  - The strip's typed text and the status line handle what Windows input can carry: an IME
    composition, a paste with CRLF, and a long paste.
- **Hostile input.** The typed strip text gets `If` requirements: size, control characters, a paste
  with newlines, a date word out of range.
- **One parser.** Dates go through `dates.read_date_word` and `dates.refusal_notice` only.

## Interfaces

See `interfaces.md`.
