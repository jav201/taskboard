# Alignment check in a real terminal (kitty) — batch 8 (2026-12-18-batch-01)

## Verdict

**The misalignment the owner saw is in the screenshots, not in the app.** In a real terminal, every
glyph the app draws sits in the same cell column as in the app's own frame.

- **Rows.** kitty 0.51.1 ran the real app (`python -m taskboard`) over the capture fixture in 11
  runs: 7 scenes at 196x62, plus the Plan and the tray at 194x29 and at 80x24. Every row of
  kitty's own cell grid equals the app's frame row for row, after masking only clock times. That
  is 536 of 536 compared rows.
- **Glyphs.** 13,043 watched glyphs were compared: axis ticks, bar ends, `▲ ▼ ~ ↵ ·` and the rest.
  All 13,043 are in the same cell column.
- **Widths.** kitty's own width function gives the app's width (1 cell) for all 52 distinct
  non-ASCII characters on those screens.
- **Controls.** The comparison can fail. Another scene's frame differs on 60 rows. A simulated
  terminal that drew `┣` two cells wide moves glyphs on 11 rows.

**The cause in the PNGs, and the fix.**

- **Cause.** Textual's SVG asks for Fira Code, which is not installed. rsvg-convert drew it with
  Noto Sans Mono (12.0 px advance, measured) against the export's 12.2 px cells. It drew some glyphs with
  other fonts, and it ignores `textLength`. So a long text run drifted up to about 39 px, about
  3 cells, by its end.
- **Fix.** The new captures use DejaVu Sans Mono and place every glyph at its own cell
  (`captures/INDEX.md`). DejaVu Sans Mono, in Book and Bold, covers all 55 glyphs the captures
  use. **No glyph is missing.**

## Method

### The terminal

- kitty 0.51.1 on KDE Wayland.
- **One NEW OS window per run**, started with
  `kitty --start-as minimized -o allow_remote_control=socket-only --listen-on unix:/tmp/kcap-<pid>-<scene>-<WxH> -o initial_window_width=<W>c -o initial_window_height=<H>c -o remember_window_size=no -o font_size=7 --directory <worktree> -e env HOME=<new temp HOME> PYTHONDONTWRITEBYTECODE=1 <venv python> -m taskboard`.
- **Why `font_size=7`.** At kitty's default font size the compositor clamped the window to
  188x53 cells. That was measured with `kitty @ ls` on a probe window, which was closed right
  after with `kitty @ close-window`. At size 7 every run reported exactly the requested grid (`kitty @ ls` columns/lines).
  The font size changes the pixels, not the cell grid.
- **`remember_window_size=no`** keeps kitty from saving these sizes for the owner's next window.

### The app and the fixture

- **The app.** `taskboard/__main__.py`, from the worktree (`cap8`, final code 5ed8b40), not
  frozen. Its date is the real Friday 2026-12-18, the same as the captures' frozen today. Its
  clock is the wall clock.
- **The fixture.** Each run gets a fresh temporary HOME holding the captures' own fixture
  (`capture_batch8.py --write-home`): P2's three boards, plus Portal Acme's roadblocks and tasks.

### Driving and reading the grid

- **Keys.** `kitty @ send-text` sends text, with Enter as `\r`. `kitty @ send-key` sends `escape`
  and `ctrl+s`. These are the same keys the headless scene presses: `esc` (leave the boards home),
  `4`, `F`…, `p`, the plan text, `ctrl+s`, `u`, `y`, `?`. The script waits on what kitty's screen
  shows before each next key.
- **Reading.** `kitty @ get-text --extent screen` reads kitty's own cell grid. kitty keeps every
  written cell, so 61 of 62 rows come back exactly 196 characters long. The exception is the last
  row, whose blank tail kitty does not report. One character is one cell.
  `get-text --ansi` is kept for the colours.
- **Closing.** The app is quit as the owner quits it: `esc` on the Plan, `q`, and `y` when the
  quit question asks. Every window closed this way; no `close-window` or terminate was needed.
  - Each kitty process exited, and its socket and temp HOME are gone.
  - Only the owner's own kitty (pid 1929) was running afterwards, untouched.
  - **No screenshot of the desktop was taken.** KDE was asked to start each window minimized.
    Whether it honoured that was not observed, by design. The probe window reported
    `is_focused: false`.

### The comparison (`kitty_check.py`, results in `kitty/compare.json`)

1. **Rows.** Each kitty row is compared with the headless frame row of the same scene and size
   (`captures/<scene>-<W>x<H>.txt`), trailing blanks ignored. Only `HH:MM[:SS]` is masked: the
   headless clock is frozen at 09:05 plus the session's minutes, while kitty's runs at about
   14:05. The unmasked differences are listed under "Rows masked" below.
2. **Glyph columns.** For each watched glyph, `┆ ┊ ╎ ┃ ┣ ┫ ▲ ▼ ~ ↵ · ╍ ━ ┄ ● ▸ ◂ ◇ ✓ ! │ ─`, the
   cell column is computed two ways:
   - in the app's frame, with `rich.cells.cell_len`, which Textual lays out with;
   - in kitty's row, with kitty's OWN width function, `kitty.fast_data_types.wcswidth` run through
     `kitty +runpy`.

   A glyph that kitty drew at a different width than the app counted would move every glyph after
   it in the row, even if the text matched.
3. **Widths.** Every distinct character of both grids is checked: its app width against its kitty
   width.
4. **Controls.** These prove the comparison can fail:
   - kitty's `tray-panel-196x62` grid against the headless `status-counter-196x62` frame gives
     **60 differing rows**;
   - the same `plan-typed-196x62` grids, with kitty's `┣` set to 2 cells, give
     **11 rows with moved glyphs**.

## Per-scene result

| Scene | Size | kitty grid | Rows equal (masked) | Rows equal (raw) | Watched glyphs, same column | Closed by |
|---|---|---|---|---|---|---|
| plan-typed | 196x62 | 196x62 | 62/62 | 61 (clock row) | 2527/2527 | esc, q, y |
| plan-late | 196x62 | 196x62 | 62/62 | 61 (clock row) | 2674/2674 | esc, q, y |
| keep-outcome | 196x62 | 196x62 | 62/62 | 61 (clock row) | 2477/2477 | q |
| toast-clock-row | 196x62 | 196x62 | 62/62 | 61 (clock row: the toast text itself matches) | 370/370 | q |
| status-counter | 196x62 | 196x62 | 62/62 | 61 (clock row) | 731/731 | q, y |
| tray-panel | 196x62 | 196x62 | 62/62 | 56 (clock row + 5 notice times) | 665/665 | q, y |
| help-keys | 196x62 | 196x62 | 58/58 (rows 59–62 blank in both) | 58 | 360/360 | q (closes help), q |
| plan-typed | 194x29 | 194x29 | 29/29 | 28 (clock row) | 1888/1888 | esc, q, y |
| tray-panel | 194x29 | 194x29 | 29/29 | 23 (clock row + 5 notice times) | 624/624 | q, y |
| plan-typed | 80x24 | 80x24 | 24/24 | 23 (clock row) | 527/527 | esc, q, y |
| tray-panel | 80x24 | 80x24 | 24/24 | 18 (clock row + 5 notice times) | 200/200 | q, y |
| **Total** (11 runs, 7 scenes) | | | **536/536** | | **13,043/13,043** | |

**Rows masked** (`tray-panel-80x24`, all six): the notice times and the clock.

```
headless  │ 10:27 ! Plan  The Plan opens from the kanban: press 4, sel…
kitty     │ 14:08 ! Plan  The Plan opens from the kanban: press 4, sel…
headless    10:30:00 · Fri 18 Dec 2026 · W51 · Mexico City 10:30 · New…
kitty       14:08:38 · Fri 18 Dec 2026 · W51 · Mexico City 14:08 · New…
```

**Not run in kitty:**
- `toast-modal-row`, whose notice is injected through `app.notify` and cannot be raised by a key;
- the other Plan and P3 scenes (`plan-empty`, `plan-deadline`, `plan-problem`, `undo-outcome`,
  `quit-question`).

Their glyphs are the same set, already covered above.

## Glyph table (all 11 runs)

| Glyph | Code | App width (`cell_len`) | kitty width (`wcswidth`) | Occurrences | Same column |
|---|---|---|---|---|---|
| `┆` axis tick | U+2506 | 1 | 1 | 959 | 959 |
| `┊` deadline column | U+250A | 1 | 1 | 8 | 8 |
| `╎` today rule | U+254E | 1 | 1 | 59 | 59 |
| `┃` month rule | U+2503 | 1 | 1 | 24 | 24 |
| `┣` bar start | U+2523 | 1 | 1 | 54 | 54 |
| `┫` bar end | U+252B | 1 | 1 | 60 | 60 |
| `▲` | U+25B2 | 1 | 1 | 19 | 19 |
| `▼` deadline | U+25BC | 1 | 1 | 7 | 7 |
| `~` | U+007E | 1 | 1 | 51 | 51 |
| `↵` | U+21B5 | 1 | 1 | 15 | 15 |
| `·` | U+00B7 | 1 | 1 | 6175 | 6175 |
| `╍` ~ bar fill | U+254D | 1 | 1 | 179 | 179 |
| `━` typed bar fill | U+2501 | 1 | 1 | 319 | 319 |
| `┄` solo wait | U+2504 | 1 | 1 | 25 | 25 |
| `●` | U+25CF | 1 | 1 | 7 | 7 |
| `▸` | U+25B8 | 1 | 1 | 7 | 7 |
| `◂` | U+25C2 | 1 | 1 | 7 | 7 |
| `◇` follow-up | U+25C7 | 1 | 1 | 4 | 4 |
| `✓` | U+2713 | 1 | 1 | 14 | 14 |
| `!` solo | U+0021 | 1 | 1 | 30 | 30 |
| `│` | U+2502 | 1 | 1 | 318 | 318 |
| `─` | U+2500 | 1 | 1 | 4702 | 4702 |

**Width check.** All 52 distinct non-ASCII characters of the 11 kitty grids and their frames have
the same width in the app and in kitty (`compare.json` `widths`; `width_mismatches` is empty).

**Sample cells** (0-based column, identical in both grids):

| Where | Headless | kitty |
|---|---|---|
| plan-typed-196x62, `Descubrimiento ~9d` | `~` 42, `┣` 47, `┫` 60 | same |
| plan-typed-196x62, `! QA ~5d !` (solo wait) | `!` 1, `~` 40, `!` 44, `┄` 101–105, `┣` 106, `┫` 110 | same |
| plan-typed-196x62, day row | `╎` 47 (today) | same |
| plan-typed-196x62, `Diseño` row | `┆` 50, 57, 85, 92 | same |
| plan-late-196x62, `by feb 26` / readback | `▼` 117 / `▲` 25 | same |
| plan-typed-196x62, key line | `↵` 101 | same |
| plan-typed-80x24, `! QA` | `┄` 51–52, `┣` 53, `┫` 54 | same |
| keep-outcome-196x62, `● Descubrimiento` | `●` 2, `┣` 32, `┫` 45 | same |
| tray-panel-80x24 | `▲` 2 (no follow-up), `◇` 2 (due today) | same |

**Colour spot check** (kitty's `--ansi` grid against the app's export styles): `▲` and `▼`
`#f43f5e`; `◇` and `┄` `#fbbf24`; the bar ends `┣` `#60a5fa`. All the same.

## The PNGs (why the old ones drifted)

- **Cause.**
  - `rsvg-convert` (librsvg 2.63.4) honours neither `textLength` nor a per-run `x` list. A 100-cell
    probe run ended at 1203 px in both cases, against 1220 px expected.
  - `font-family: Fira Code, monospace` resolved to Noto Sans Mono, with a 12.0 px advance against
    the 12.2 px cell. Measured: a 100-cell run ends at 1200 px, against 1220 px expected.
  - Batch 7's SVGs hold text runs up to 196 cells long, so a run's tail drifted up to about 39 px.
- **The fix in `capture_batch8.py`.**
  - It strips `@font-face`.
  - It rewrites `font-family` to `DejaVu Sans Mono, monospace`.
  - It places every non-blank glyph at `run x + cells before it × 12.2` with a `<tspan x=…>`,
    as a terminal grid does. The probe confirmed per-glyph `<tspan>` placement: the run ended at
    1219 px.
- **Demonstration.** `png-font/batch7-stage-gantt-196x62-before.png` and `-after.png` show the
  same batch 7 SVG rasterised the old way and the new way.
- **Coverage.** `captures/glyphs.txt` lists the 55 non-ASCII glyphs, checked two ways:
  - `fc-match "DejaVu Sans Mono[:bold]:charset=XXXX"` answers DejaVu Sans Mono for all 55, in
    regular and in bold;
  - the font files' own charsets (`fc-query`) contain all 55 in both `DejaVuSansMono.ttf` and
    `DejaVuSansMono-Bold.ttf`.

  The negative control U+4E00 falls back to Noto Sans Mono CJK, so the check can fail.

## Limits

- **Only kitty on Linux.** This is not Windows Terminal. The owner's Windows Terminal pass at the
  end of the batches stays the check there (COMMISSION, "Capture honesty"). All 52 characters are
  narrow or ambiguous width, and Windows Terminal, like kitty, draws ambiguous-width characters
  narrow. That last point is from the COMMISSION and was not re-verified here.
- **The grid shows positions, not pixels.** It proves which cell each glyph sits in. How a given
  font draws a glyph inside its cell is the terminal's business. kitty draws box-drawing
  characters itself.
- **7 of 13 scenes ran in kitty.** The other 6 ran only headless and are not covered by this
  check beyond their shared glyph set.

## Files

- `kitty_check.py`: the driver and the comparison. `--compare-only` recomputes from the saved
  grids.
- `kitty/<scene>-<W>x<H>.kitty.txt` and `.kitty.ansi`: kitty's own grids, 11 of each.
- `kitty/compare.json`: per-run results, the widths, the glyph tally and the controls. kitty
  printed nothing in any run, so no log is kept.
- `captures/`: the headless frames compared against (`INDEX.md`).
- `png-font/`: the before and after rasterisation.
