# Batch-end captures — batch 9 (2026-12-18-batch-02)

**57 terminal captures — 20 scenes, 17 at three sizes (196x62, 194x29, 80x24) and 3 at two — plus 4
page shots of the two `H` reports.** Each terminal capture has a `.txt` (the screen as
composited, one row per line), an `.svg` and a `.png`. They come from the final code: worktree
`taskboard-wt/cap9`, branch `be/cap9` = `feat/ux-a-batch9-postmortem` 09a2e4a.

- **Script:** `../capture_batch9.py`. Re-run it with
  `HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 python .dev-flow/2026-12-18-batch-02/evidence/capture_batch9.py`.
  Every scene asserts what its caption below claims. All 57 passed.
- **Real-terminal check:** `../alignment-check.md`. kitty's own cell grid is compared with these
  `.txt` frames.

## How they were made (capture honesty)

- **The app.** The real `TaskboardApp`, opened as `taskboard` opens it (`__main__.open_app`) and
  driven by real keys through `run_test`. Toasts are painted. HOME is a temporary folder, never
  the operator's home. The clipboard is stubbed. `o` (open a report) is never pressed.
- **Dates.** Today is frozen at Friday 2026-12-18. The clock starts at 09:05. Each scene starts
  once the start's toast rows have ended (6 s each), so every frame's clock row is the one kitty
  shows when the kitty check reads it; the start notices stay listed in `y`.
- **Two fixtures, each the committed one of the increment it shows.**
  - `plan` — batch 8's capture fixture: P2's three boards (Desarrollo, Comercial, Operación;
    Portal Globex with no stages for the Plan; finished stages for the `~` sizes; Mexico's
    holidays) and, on Portal Acme, two roadblocks: «El proveedor no entrega la API de pagos»
    (its follow-up day, Wed Dec 16, passed with nothing written since) and «Ambiente de QA
    caído» (follow-up due today). Used by `plan-*`, `tray-wd-silent`, `stage-gantt-wd` and
    `history-full*`.
  - `pm` — R3a's view fixture (`tests/postmortem_view_fixture.py` `build`): R2's board, its
    history written by R1's own writer, as «Desarrollo», beside «Comercial». Portal Acme
    (completed, full history), App móvil (completed), Campaña Globex (cancelled), Sitio Initech
    (open). Two changes for a realistic board, both outside the projects R3a's frames show:
    - R2's `Hostil` test project (markup in names, year-1 dates, by design) and its three cards
      are left out;
    - a closed **«Migración ERP»** is added for the 50-row cap: five done stages Feb–Aug 2026, 64
      roadblocks (8 ERP modules × 8 causes) held by six owners, each followed up and resolved,
      nine cards. It has no history, so its plan is «the stages' dates as they are now».

    **Every `pm-*` scene of Portal Acme and Sitio Initech asserts its painted head, legend,
    ruler and body window against R3a's committed frames** (`incR3a/examples/examples.json`
    `frames`), row for row. Used by `palette-*`, `help-legend`, `pm-*` and `h-*`.
- **One notice is staged:** `history-full*` makes Desarrollo's `history.jsonl` a 32 MiB sparse
  file (the log's cap) before the app starts. The move that follows is a real key (`]`), and
  the refusal and its notice are the app's own.
- **PNG fonts.** Batch 8's step, unchanged: `font-family` rewritten to **DejaVu Sans Mono**, and
  every glyph placed at its own cell with a `<tspan x=…>`, as a terminal grid places it.
  `glyphs.txt` lists the non-ASCII glyphs of the frames. DejaVu Sans Mono covers all of them
  but one: `🔎` (U+1F50E), the search icon Textual's own palette draws. It is 2 cells wide in
  the app and in kitty; in the PNG Noto Color Emoji draws it inside those 2 cells, so nothing
  after it moves.
- **The `H` pages.** The two reports were written by the app's own keys into the board's
  `reports/` folder (inside the temporary HOME): `h-project-toast` (`H` on Portal Acme's
  postmortem) and `h-all-toast` (`H`, then `b`, all boards). Copies are in `html/`. Each was shot
  by a headless Firefox 162 in a fresh user and network namespace (`unshare -rn`: no network
  at all), with a throwaway profile, 1400 px wide, then cut below the page's last painted row:
  - `h-project-page.png`, `h-all-page.png`: the page as it opens;
  - `h-project-postmortem.png`, `h-all-closed.png`: the page's own sections filter
    (`#v=1&sec=postmortem`, its `postmortem` chip alone).

## Scenes

### R0a — the palette and the `?` legend

| Scene | Sizes | What it shows |
|---|---|---|
| `palette-nuevo-proyecto` | all three | The kanban, `ctrl+p`, «nuevo proyecto». The one hit is `Q  New project`: the Spanish words are matched, never painted. |
| `palette-avisos` | all three | «avisos»: `y  Notices`. |
| `palette-postmortem` | all three | «postmortem»: `r  Postmortem`, with its help line `works in Gantt, Kanban or the P list`. |
| `palette-refusal` | all three | The agenda (`2`), `ctrl+p`, «postmortem», enter. The row is refused with one line on the clock row: `! Palette: Postmortem works in Gantt, Kanban or the P list — press 3 or 4 first.` Nothing opens. The counter reads `· 1 new`. |
| `help-legend` | all three | `?` on the kanban. The Global line opens with `^p Palette` and lists `p Plan  r Postmortem  Q New project … y Notices`. At 80x24 the help's columns are stacked: Legend, then Example, each line whole (batch 8: the Legend column beside Usage, its lines cut with `…`). |

### R0b — the 80x24 fixes and working days

| Scene | Sizes | What it shows |
|---|---|---|
| `plan-one-cell` | all three | P2's typed plan plus `  - Aviso` under `Lanzamiento 2`. At 80x24 the 2-day stage falls in one cell and is drawn `┣┫` (batch 8: a lone `┫`), and its task `╶╴` (a lone `╴`). |
| `plan-deadline-chip` | all three | `by mar 26`: the deadline row's chip reads `deadline` whole at 80x24 (batch 8: `deadli…`). |
| `tray-wd-silent` | all three | `y`: WITHOUT FOLLOW-UP reads `▲ El proveedor no entrega la API de pagos  2wd silent` (working days; batch 8: `2d silent`). |
| `stage-gantt-wd` | all three | `3`, `F` to Portal Acme: the stage gantt. The LOG lane's chip reads `2wd`, the OPEN ROADBLOCKS row `NO FOLLOW-UP · 2wd  was Dec 16`, and at 196x62 the THREAD `◇ follow-up was due · nothing written since · 2wd`. |

### R1 — the history refuses a write

| Scene | Sizes | What it shows |
|---|---|---|
| `history-full` | all three | Desarrollo's log at its 32 MiB cap. `F` to Portal Acme, `]`: the card moves one phase on (the board is saved), the log refuses the line, and the clock row says so once: `! Transition log: history.jsonl is full (32 MiB): this change was not logged — rename the file to start a new log.…` |
| `history-full-tray` | all three | …then `y`: THIS SESSION lists it first, cut to the panel: `09:09 ! Transition log  history.jsonl is full (32 Mi…` with the panel on the right (196 and 194 columns), `… this change was not …` across the whole width at 80. |

### R3a — the postmortem view (`r`)

| Scene | Sizes | What it shows |
|---|---|---|
| `pm-top` | all three | `F` to Portal Acme (completed), `r`. The head reads `◆ POSTMORTEM · Portal Acme · completed Fri Dec 11 · 12 tasks · 5 stages … plan 51 wd → actual 68 wd · +17 wd (+33%)`. PLAN VS ACTUAL per stage (`╌` plan, `┣━┫` actual, `┅` past it, `▽` plan end, `▼` closed). **At 196x62 the whole body fits, so this one frame shows every section**: ROADBLOCKS, BY OWNER, ENTRIES BY KIND, ADDED AFTER THE START, DATE SLIPS, PHASE LEAD TIMES and the foot. |
| `pm-roadblocks` | 194x29 · 80x24 | `⇥` once: ROADBLOCKS at the top. `4 · 26 wd open · 14 wd without follow-up · 1 still open`; each row has `▲ • ┄ ✓` on the days, its owner and its silent working days. |
| `pm-slips` | 194x29 · 80x24 | `⇥` five times: DATE SLIPS. `14 dates moved later, 11 items · the project's due 2× (+8 wd)`; each walk `◇╌◆`. |
| `pm-lead-times` | 194x29 · 80x24 | `⇥` six times: PHASE LEAD TIMES (`━` median, `╌┤` p90, `lead time  Doing → Done 8wd`) and the foot naming the sources. |
| `pm-open` | all three | `F` to Sitio Initech (on track), `r`. The head reads `OPEN — numbers to Fri Dec 18 … plan 29 wd to Dec 11 · 34 wd so far`; the active stage runs to today `▶`. At 80 columns the head keeps `34 of 29 wd` only (R3a's own frame). |
| `pm-row-cap` | all three | `F` to Migración ERP, `r`, `⇥`, `j` down to the end of ROADBLOCKS: 50 rows, then `… 14 more roadblocks — H writes them all`. The head reads `completed — last activity Thu Aug 20`. |
| `pm-keys` | all three | `?` on the postmortem: POSTMORTEM KEYS, generated from the view's own bindings. |

The section scenes are not shot at 196x62. There, Portal Acme's 54 body rows fit the 55-row
window, `⇥` scrolls nothing, and the frame would equal `pm-top-196x62`.

### R3b — `H` writes the reports

| Scene / file | What it shows |
|---|---|
| `h-project-toast` (all three) | `H` on Portal Acme's postmortem: the clock row reads `• Report: Report written: workspace-desarrollo-portal-acme-2026-12-18.html · <the board's reports folder>` (the folder is the temporary HOME's). |
| `h-all-toast` (all three) | The kanban, `H`, `b` (scope `all boards (2)`): `Report written: workspace-2026-12-18.html · …`. |
| `h-project-postmortem.png` | The project report, its `postmortem` section alone: `Postmortem · Portal Acme · completed Fri Dec 11, 2026`, six tiles (`+17 wd`, `4` roadblocks, `14 wd` without follow-up, `14` dates moved later, `4/12` added, `8 wd` median lead time), plan against actual with the roadblocks on the same days, the stage table, by owner, entries by kind, the roadblocks, date slips, added after the start, phase lead times. |
| `h-project-page.png` | The same page as it opens (every section). |
| `h-all-closed.png` | The all-boards report, its `postmortem` section alone: the **«Closed projects»** table. Portal Acme `Dec 11 · 51 → 68 · +17`, Campaña Globex `Nov 27`, App móvil `last activity Sep 7`, Migración ERP `last activity Aug 20 · 64 · 321 wd open`. |
| `h-all-page.png` | The same page as it opens. |

## Observations for the owner's eye (not asserted, not judged against the requirements)

- **The POSTMORTEM KEYS window wraps one line, at every size.** The Scroll line's text,
  `scrolls the body a row or a page (the mouse wheel too)`, does not fit the 72-cell box, so
  `wheel too)` goes to the box's left edge. R3a's committed `keys_window` example holds it on
  one line. See `pm-keys-*.png`.
- **The transition-log notice is never seen whole.** Its last sentence, `The board is saved.`,
  is cut with `…` on the clock row at 196 columns, and the tray's row cuts it earlier.
- At 80x24 the stage gantt draws Diseño, which ended one cell past its planned end, as
  `┣━━━━━┫┫`: the second `┫` is the amber "past it" cell. At 196 columns it reads
  `┣━━━━┫┅┅┅┅┅┫`.
- The OPEN ROADBLOCKS row mixes units: `since Wed Dec 9 · 9d` (calendar days) beside
  `NO FOLLOW-UP · 2wd`. R0b kept the open age in calendar days on purpose (C-R0b-2).
- The kanban's band says `Migración ERP  0 open · project 140d late` for a completed project
  whose due day passed. This is the kanban's existing band text, not batch 9's change; it was
  not investigated.
- The postmortem foot reads `◌ 2 history records out of the calendar's reach`. These are R2's
  fixture lines, kept so the frames equal R3a's committed ones.
