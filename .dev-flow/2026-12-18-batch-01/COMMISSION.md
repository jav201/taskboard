# Commission — batch 2026-12-18-batch-01 (variant A, batch 8: the notice tray and the Plan)

**Status:** approved by the owner on 2026-12-18.
- The increments: «Aprobado: P0 → P1 → P2».
- The round's verdict: «sí, lote 8 con lo elegido».
- Batch 9 (postmortem metrics and the every-action log) comes after this batch.

## Sources

- **The prototype round:** `prototypes/plan/round.html` and its shots. It is throwaway and
  untracked.
  - Modules: `prototypes/plan/common.py`, `v_plan_a.py` and `v_tray_a.py`. The grammar engine of
    the 2026-12-08 round is `prototypes/ux_revamp/engine.py`.
  - Verdict: `prototypes/plan/verdict-2026-12-18.json`, round `2026-12-18-plan-tray-round-1`.
    1. Plan: **A, lines and gantt**.
    2. The `~` source as shown.
    3. Deadline: **laid back from the date; if the plan does not fit, planned from today, saying how
       many working days are missing**.
    4. Tray: **A, a panel on the right**.
    5. Tray key: **`y`**.
    6. Toasts: **one line on the clock row**.
    7. Build: **batch 8 with these choices**.
  - The owner's note: «Vi que algunos screenshots aparecen desalineados los caracteres y mapas...
    esto espero sea sólo de la terminal utilizada para los screenshots y no un problema de la
    aplicación en sí misma.» See "Capture honesty" below.
- **Batch 7's objection.** incG4's start-notice toast, the owner verbatim: «sobre los avisos pueden
  acumularse muy rápido y la dimensión del recuadro es amplia... debe haber otra manera de avisar
  sin quitar el espacio en la aplicación y de consulta rápida pues se desvanecen». His choice was
  «Bandeja de avisos».
- **The estimate job, from the 2026-12-08 intake:** «los pasos siempre los tengo, pero las fechas
  nunca, ni estimaciones... a veces una fecha límite. Y siempre proyectos existentes y algunas fases
  no siempre pueden traslaparse.»
- **PLAN-A:** A9/A10, §6, and the sections added on 2026-12-17 and 2026-12-18.

## Stories

- **US-P0-1 — No notice is lost.** As the owner, I see that notices are waiting from a short counter
  on the status line. The counter takes no row.
- **US-P0-2 — Notices can be consulted.** As the owner, I press `y` and a panel on the right lists
  the session's notices. Roadblocks without follow-up come first, then follow-ups due today, then
  the other outcomes and warnings, newest first. `↵` takes me to the roadblock or task, on any
  board, and the panel stays open.
- **US-P0-3 — A toast takes no space.** As the owner, a notice shows as one line on the clock row
  for a few seconds, never as a box over my work. The start notice of batch 7 becomes the counter
  and the tray's first group.
- **US-P1-1 — Steps become stages.** As the owner, I type a project's steps, one per line, and each
  becomes a stage.
  - A size is optional: `3`, `3d` or `2w`.
  - `- task` adds a task to the stage above.
  - `! step` marks a solo stage.
  - `| step` runs alongside the stage above.
  - `by <day>` sets a deadline.
- **US-P1-2 — Sizes come from my history.** A step without a size takes one, always marked `~` with
  its source, from the first rung that applies:
  1. the median real working days of finished stages that share a word with it, on any board;
  2. else the board's median;
  3. else 3 working days.
- **US-P1-3 — Solo stages never overlap.** A solo stage never overlaps another solo stage, in this
  plan or in another project on the same board. It waits for the slot and shows the wait.
- **US-P1-4 — The deadline.** The plan is laid back from the deadline and states the latest start.
  If it does not fit, it is planned from today and states how many working days are missing and
  when it should have started.
- **US-P2-1 — The Plan view.** As the owner, `p` on a project without stages, from the kanban,
  opens the Plan:
  - the typed lines on the left, each line's stage bar on the same row, live;
  - below them, where each `~` comes from;
  - below that, the board's other projects in those weeks.
- **US-P2-2 — Keep.** `ctrl+s` creates the stages and their tasks with one undo. `esc` closes the
  Plan, and the draft waits for the rest of the session.
- **US-P2-3 — The keys move.** `p` is Plan, and New project moves to `Q` (the owner: «p para Plan,
  nuevo proyecto en Q»).

## Increments (order P0 → P1 → P2; P0 and P1 are independent, P2 uses P1's interface)

| Inc | Scope | Source files (≤ 4) |
|---|---|---|
| **P0 — notice tray** | `App.notify` recorded into a session tray; the one-line toast on the clock row; the counter on the status line; the `y` panel and `↵` jump; batch 7's start notice folded into the tray | `taskboard/tray.py` (new), `app.py`, `strip.py` (status line), `keymap.py` |
| **P1 — the Plan engine** | the step grammar, the sizing ladder with its source, scheduling (sequence, alongside, solo slot across the board, deadline back or forward), and `Stage.solo` stored and kept by the loader | `taskboard/plan.py` (new, pure), `models.py`, `dates.py` if a working-day helper is missing |
| **P2 — the Plan view** | the screen (A, lines and gantt), the live preview, "where each `~` comes from", the board in those weeks, `ctrl+s` keep with one undo, the draft kept for the session, `p` → Plan and `Q` → New project | `taskboard/plan_view.py` (new), `app.py`, `keymap.py`, `views.py` (shared gantt drawing) |

If an increment's E1 passes about 80 requirements, it is split along a boundary the owner can see,
for example P2 into the view and keep. The owner is told.

## Not in this batch (the round did not show them; they are backlog)

- Re-planning a project that already has stages. The Plan opens only on a stageless project.
- `from <day>`, three-point sizes (`8/10/15`), `<` predecessors, and a mis-typed line's correction
  beyond the echo.
- The Plan inside the `#` lens.
- Keeping the tray and the draft across sessions.
- The mouse on the Plan view. The tray rows take a click, as lists do today.

## Capture honesty (the owner's note on misaligned captures)

- **The round's PNGs** are Textual SVG exports rasterised with `rsvg-convert`. The SVG asks for
  Fira Code, which is not installed. The rasteriser falls back to Noto Sans Mono, and to DejaVu
  Sans Mono for `✓` and `↵`. Each text run is placed at its cell, but the glyphs inside a run use
  the fallback font's advance. That can drift against the axis.
- **Every glyph** the round draws measures one cell (`rich.cell_len`) and is narrow or ambiguous
  under East Asian Width. Windows Terminal and kitty draw ambiguous glyphs narrow.
- **E5 and the batch end must capture the Plan view and the tray in the real terminal** (kitty on
  Linux), next to the SVG. The review page shows both, so the owner can judge alignment on a real
  grid. His Windows Terminal pass at the end of the batches confirms it.

## Branch and base

- **Branch:** `feat/ux-a-batch8-plan`, opened at `fix/ci-b567` (5b329ce, PR #11). That is `main`
  132d8fd with the CI fixes and LLR-2202.2.
- `main` is merged in after PR #11 lands.

## Rules carried from batches 5–7

- Test only the touched suites and the law guards. The full battery runs once, when the in-flight
  batches are done.
- Windows first: CI `windows-latest` is the check. The owner's manual Windows pass happens at the
  end.
- `HOME` is a temp folder for every process that imports `taskboard`.
- The real `~/.taskboard` and the clipboard are never touched.
- Workers are Claude subagents. Workers never commit; the conductor commits each stage.
