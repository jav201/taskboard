# Batch-end captures — batch 8 (2026-12-18-batch-01)

**39 captures: 13 scenes × 3 sizes (196x62, 194x29, 80x24).** Each one has a `.txt` (the screen
as composited, one row per line), an `.svg` and a `.png`. They come from the final code: worktree
`taskboard-wt/cap8`, branch `be/cap8` = `feat/ux-a-batch8-plan` 5ed8b40.

- **Script:** `../capture_batch8.py`. Re-run it with
  `HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 python .dev-flow/2026-12-18-batch-01/evidence/capture_batch8.py`.
  Every scene asserts what its caption below claims. All 39 passed.
- **Real-terminal check:** `../alignment-check.md`. kitty's own cell grid is compared with these
  `.txt` frames.

## How they were made (capture honesty)

- **The app.** The real `TaskboardApp`, opened as `taskboard` opens it (`__main__.open_app`) and
  driven by real keys through `run_test`. Toasts are painted. HOME is a temporary folder, never
  the operator's home. The clipboard is stubbed.
- **The fixture.** P2's committed round, written by `tests/plan_view_fixture.py`:
  - three boards: Desarrollo, Comercial and Operación;
  - finished stages on Desarrollo and Comercial, so the `~` sources show;
  - App móvil's solo QA, which holds the slot that the plan's `! QA` waits for;
  - Mexico's holidays.

  On Portal Acme it adds three tasks and two roadblocks:
  - «El proveedor no entrega la API de pagos». Its follow-up day, Dec 16, passed and nothing was
    written since, so it counts **without follow-up**.
  - «Ambiente de QA caído». Its follow-up is **due today**.

  It also adds two cards finished in November. The start sweep archives them and says so, which is
  a real notice.
- **Dates.** Today is frozen at Friday 2026-12-18. The clock starts at 09:05 and moves a few
  minutes per step, so the tray's times read like a session. The clock row repaints on the real
  1-second tick, so a frame can show an older time than the last notice.
- **The notices are real.** They come from keys (`accumulate` in the script):
  1. the start sweep;
  2. `F` to Portal Acme, then `p`, which is refused because the project has stages;
  3. the Plan on Portal Globex, kept with `ctrl+s`;
  4. `u` to undo it (steps 3 and 4 are two outcomes, already seen);
  5. `p` on the gantt, which is refused.

  **One scene injects a notice: `toast-modal-row`.** It calls the product's own `app.notify`, the
  route every call site uses, because no key raises a notice from inside a modal.
- **PNG fonts (the owner's misalignment note).**
  - **The cause.** Textual's SVG asks for `Fira Code, monospace`. Fira Code is not installed, so
    rsvg used Noto Sans Mono, whose 12.0 px advance does not match the export's 12.2 px cell.
    Some glyphs also came from DejaVu. rsvg ignores `textLength` and per-run `x` lists, both
    verified with a probe. A text run is up to 196 cells long, so its tail drifted by up to about
    39 px (about 3 cells).
  - **The fix.** The SVGs here have `font-family` rewritten to **DejaVu Sans Mono**. Every glyph
    is also placed at its own cell with a `<tspan x=…>`, which is how a terminal grid places it.
  - **Font coverage.** `glyphs.txt` lists the 55 non-ASCII glyphs the frames use. Each is 1 cell
    wide under `rich.cells.cell_len`. DejaVu Sans Mono covers all of them in Book and Bold. This
    was checked two ways: `fc-match "DejaVu Sans Mono[:bold]:charset=XXXX"`, and the fonts' own
    charsets through `fc-query`. A negative control, U+4E00, does fall back to another family.
    **No glyph is missing.**
  - **Before and after.** `../png-font/batch7-stage-gantt-196x62-{before,after}.png` show one of
    batch 7's own SVGs rasterised both ways.

## Scenes

| Scene | Sizes | What it shows |
|---|---|---|
| `plan-empty` | 196x62 · 194x29 · 80x24 | `F` to Portal Globex (3 cards, no stages), then `p`. The Plan opens with an empty field. The title is `◆ PLAN · Portal Globex · 3 tasks, no stages`. The hint `← type the project's stages…` shows, and HOW TO WRITE IT lists the cues when the window has the rows. |
| `plan-typed` | 196x62 · 194x29 · 80x24 | P2's `typed` text, typed key by key. Each line's chip and bar sit on its row: `~9d`, `~11d`, `15d`, `~13d`, `~5d !`, `~10d`, `2d`. Tasks show as `task`. The solo QA waits `┄┄┄` 3 working days for App móvil's QA. Below come PLAN, **WHERE EACH ~ COMES FROM** (the medians and the stages they came from) and **THE BOARD IN THOSE WEEKS**. At 194x29 and 80x24 the foot ends in `… N more rows: a taller window shows every source`. |
| `plan-deadline` | all three | `by mar 26`. The plan is laid back from the deadline. The `▼` column and the deadline row show, with `deadline Fri Mar 26 · fits` and `start by Tue Jan 12 (15 wd from today)`. |
| `plan-late` | all three | `by feb 26`. The plan does not fit, so it is planned from today. It reads `▲ 7 wd short · it needed to start Wed Dec 9 · from today it ends Tue Mar 9`, and the header says `▲ 7 wd past the deadline`. |
| `plan-problem` | all three | `Diseño` / `by banana`. Line 2 gets a `? Not a date: deadline "banana" — …` problem row on its own row, and the readback says `line 2 is not read: …`. The rest is planned. |
| `keep-outcome` | all three | The typed plan, then `ctrl+s`. The Plan closes onto the stage gantt focused on Portal Globex, which now has 7 stages and 2 tasks. The status line reads `Portal Globex: 7 stages and 2 tasks planned · plan finish Tue Mar 9 · u undo`. |
| `undo-outcome` | all three | Then `u`. The stages and tasks are removed in one step, and the status line reads `Plan undone — 7 stages and 2 tasks removed from Portal Globex`. |
| `quit-question` | all three | The typed plan, then `esc` (the draft waits), then `q`. The question reads `A plan draft waits for Portal Globex — quit anyway?`, with `y quit  n / esc cancel  ⇥ the buttons`. |
| `status-counter` | all three | After the session's notices, the kanban. The status line ends with the counter `▲ 1 without follow-up · 3 new  y notices`, which is `▲1 · 3  y` at 80 columns. It takes no row: the last outcome `Plan undone — …` keeps the rest of the line. |
| `toast-clock-row` | all three | `F` to Portal Acme, then `p`. The refusal is ONE line on the clock row: `▌ ! Plan: Portal Acme already has stages: … · y`. No box covers the board. |
| `toast-modal-row` | all three | `?` (a modal with no clock row), then a notice (**injected**, see above). The toast takes the modal screen's last row. |
| `tray-panel` | all three (asked: 196x62 and 80x24) | After the session, `y`. The NOTICES panel lists, in order: WITHOUT FOLLOW-UP 1 (`▲ El proveedor no entrega la API de pagos  2d silent`, its owner, stage, project and board, and `follow-up was due Wed Dec 16`), FOLLOW-UP DUE TODAY 1 (`◇ Ambiente de QA caído`), and THIS SESSION 5, newest first. It sits on the right at 196 and 194 columns and takes the whole width at 80. The counter's `new` part is gone (the notices are seen). |
| `help-keys` | all three | `?` on the kanban. The Global line lists `p Plan`, `Q New proj` and `y Notices`. |

## Observations for the owner's eye (not asserted, not judged against the requirements)

- At 80x24 the Plan's 2-day `Lanzamiento 2` stage is one cell wide, and that cell draws only its
  end `┫`. At 196 and 194 columns it draws `┣┫`.
- At 80x24 the deadline chip is cut to `deadli…`. The help modal's Legend column is cut with `…`.
- The counter on the Plan (`▲ 1 without follow-up · 1 new`) has no `y notices` part, as E3
  ruled: on the Plan, `y` is typed text.
