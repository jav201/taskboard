# Alignment check in a real terminal (kitty) — batch 9 (2026-12-18-batch-02)

## Verdict

**Every glyph batch 9's screens draw sits in kitty's cell grid in the same column as in the app's
own frame.** The postmortem view, the palette and the other scenes below have no misalignment in
a real terminal.

- **Rows.** kitty 0.51.1 ran the real app over the captures' fixtures in 22 runs of 15 scenes:
  the four palette scenes, the `?` legend, the 80x24 Plan fix, the tray, the stage gantt, and
  seven postmortem scenes. Every row of kitty's own cell grid equals the app's frame row for row, after
  masking only clock times. That is **824 of 824 compared rows**.
- **Glyphs.** **25,319 watched glyphs** were compared: axis ticks, bar ends `┣ ┫ ╶ ╴`, the
  postmortem's `▲ • ┄ ✓ ◇ ◆ ╌ ┅ ┤ ▶ ▽ █ +` and the rest. All 25,319 are in the same cell column.
- **Widths.** kitty's own width function gives the app's width for all 65 distinct non-ASCII
  characters on those screens: 64 are 1 cell, and `🔎` (the palette's search icon) is 2 cells in
  both.
- **Controls.** The comparison can fail:
  - another scene's frame differs on 54 rows (pm-open against pm-top, 196x62) and on 4 rows
    (palette-avisos against palette-postmortem, 80x24: the query, the hit, its help line, and
    the palette's bottom edge one row lower);
  - a simulated terminal that drew `┣` two cells wide moves glyphs on 6 rows of pm-top-196x62.
- **Colours** (spot check, kitty's `--ansi` grid of pm-top-196x62 against the app's palette):
  the roadblocks' `▲` `#f43f5e` (`over`); the stage bars' `┣` `#a78bfa` (Portal Acme's violet);
  the slips' `◆` and the past-plan `┅` `#fbbf24` (`soon`), `◇` `#8b98a5` (`mut`); `✓` `#3f9c6d`
  (`done`). All as the app paints them.

## Method

Batch 8's method (`2026-12-18-batch-01/evidence/alignment-check.md`), on batch 9's scenes. One
change, explained under "The app" below: the app's day is pinned.

### The terminal

- kitty 0.51.1 on KDE Wayland.
- **One NEW OS window per run**, started with
  `kitty --start-as minimized -o allow_remote_control=socket-only --listen-on unix:/tmp/kcap9-<pid>-<scene>-<WxH> -o initial_window_width=<W>c -o initial_window_height=<H>c -o remember_window_size=no -o font_size=7 --directory <worktree> -e env HOME=<new temp HOME> PYTHONDONTWRITEBYTECODE=1 <venv python> capture_batch9.py --run-app`.
- At `font_size=7` every run reported exactly the requested grid (`kitty @ ls` columns/lines).
  `remember_window_size=no` keeps kitty from saving these sizes for the owner's next window.

### The app and the fixtures

- **The app.** The worktree `cap9` at its final code (09a2e4a).
  `capture_batch9.py --run-app` does what `python -m taskboard` does with no argument:
  `__main__.main` → `open_app(None).run()`, on the registry under HOME. It adds two things:
  - **The day is pinned to Friday 2026-12-18**, and the wall clock's time of day is kept. This
    is the one change from batch 8. Batch 8's runs fell on the captures' own day. This check ran
    on Saturday 2026-12-19, and an unpinned app would paint another today: the postmortem's
    `today` column, Sitio Initech's «numbers to» day, the open roadblocks' ages. No row of those
    could then be compared.
  - The clipboard is stubbed, as in the captures.

  The drawing path — Textual, its Linux driver and kitty — is the real one. Only `date.today()`
  and `datetime.now()` are replaced in the taskboard modules, as the captures replace them.
- **The fixtures.** Each run gets a fresh temporary HOME holding the captures' own fixture
  (`capture_batch9.py --write-home DIR plan|pm`): `plan` for the Plan, tray and stage gantt
  runs; `pm` for the palette, legend and postmortem runs (`captures/INDEX.md`).

### Driving and reading the grid

- **Keys.** `kitty @ send-text` sends text, with Enter as `\r`. `kitty @ send-key` sends
  `escape`, `ctrl+p`, `tab` and `enter`. These are the keys the headless scenes press: `esc`
  (leave the boards home), `4`, `2`, `3`, `F`…, `ctrl+p` and the Spanish query, `p` and the plan
  text, `r`, `⇥`, `j`, `?`, `y`. The script waits on what kitty's screen shows before each next
  key.
- **The start's toasts.** As in the captures, each run waits until the start's toast rows have
  ended before the scene's first key. So the clock row holds no toast in either grid.
- **Reading.** `kitty @ get-text --extent screen` reads kitty's own cell grid. One character is
  one cell, and `🔎` is one character over two cells. `get-text --ansi` is kept for the colours.
  Every written row comes back full width, in cells, except the last, whose blank tail kitty
  does not report.
- **Closing.** The app is quit as the owner quits it:
  - `esc` over the palette and the Plan, where letters are typed text;
  - `q` (twice where a modal is open);
  - `y` when the quit question asks (the Plan's waiting draft).

  Every window closed this way; no `close-window` or terminate was needed.
  - Each kitty process exited, and its socket and temporary HOME are gone.
  - Only the owner's own kitty (pid 1929) was running afterwards, untouched.
  - **No screenshot of the desktop was taken.**

### The comparison (`kitty_check.py`, results in `kitty/compare.json`)

1. **Rows.** Each kitty row is compared with the headless frame row of the same scene and size
   (`captures/<scene>-<W>x<H>.txt`), trailing blanks ignored. Only `HH:MM[:SS]` is masked. The
   headless clock is frozen at 09:05, while kitty's ran at about 16:05.
2. **Glyph columns.** For each watched glyph,
   `┆ ┊ ╎ ┃ ┣ ┫ ▲ ▼ ~ ↵ · ╍ ━ ┄ ● ▸ ◂ ◇ ◆ ✓ ! │ ─ ╌ ┅ ┤ ╶ ╴ ▶ ▽ + • █`, the cell column is
   computed two ways:
   - in the app's frame, with `rich.cells.cell_len`, which Textual lays out with;
   - in kitty's row, with kitty's OWN width function, `kitty.fast_data_types.wcswidth`, run
     through `kitty +runpy`.

   A glyph that kitty drew at a different width than the app counted would move every glyph after
   it in the row, even if the text matched.
3. **Widths.** Every distinct character of both grids is checked: its app width against its kitty
   width.
4. **Controls.** These prove the comparison can fail (`compare.json` `controls`).

## Per-run result

| Scene | Size | kitty grid | Rows equal (masked) | Rows equal (raw) | Watched glyphs, same column | Closed by |
|---|---|---|---|---|---|---|
| palette-nuevo-proyecto | 196x62 | 196x62 | 62/62 | 61 (clock row) | 523/523 | esc, q |
| palette-avisos | 194x29 | 194x29 | 29/29 | 28 (clock row) | 517/517 | esc, q |
| palette-postmortem | 196x62 | 196x62 | 62/62 | 61 (clock row) | 519/519 | esc, q |
| palette-postmortem | 80x24 | 80x24 | 24/24 | 23 (clock row) | 134/134 | esc, q |
| palette-refusal | 196x62 | 196x62 | 62/62 | 61 (clock row: the refusal's text itself matches) | 503/503 | q |
| palette-refusal | 80x24 | 80x24 | 24/24 | 23 (clock row) | 249/249 | q |
| help-legend | 80x24 | 80x24 | 22/22 (rows 23–24 blank in both) | 22 | 204/204 | q (closes help), q |
| plan-one-cell | 80x24 | 80x24 | 24/24 | 23 (clock row) | 564/564 | esc, q, y |
| tray-wd-silent | 80x24 | 80x24 | 24/24 | 22 (clock row + the start notice's time) | 197/197 | q |
| stage-gantt-wd | 196x62 | 196x62 | 62/62 | 61 (clock row) | 2795/2795 | q |
| stage-gantt-wd | 80x24 | 80x24 | 24/24 | 23 (clock row) | 705/705 | q |
| pm-top | 196x62 | 196x62 | 62/62 | 61 (clock row) | 4041/4041 | q |
| pm-top | 194x29 | 194x29 | 29/29 | 28 (clock row) | 1719/1719 | q |
| pm-top | 80x24 | 80x24 | 24/24 | 23 (clock row) | 630/630 | q |
| pm-roadblocks | 194x29 | 194x29 | 29/29 | 28 (clock row) | 1637/1637 | q |
| pm-slips | 80x24 | 80x24 | 24/24 | 23 (clock row) | 707/707 | q |
| pm-lead-times | 194x29 | 194x29 | 29/29 | 28 (clock row) | 1591/1591 | q |
| pm-open | 196x62 | 196x62 | 62/62 | 61 (clock row) | 1433/1433 | q |
| pm-open | 80x24 | 80x24 | 24/24 | 23 (clock row) | 339/339 | q |
| pm-row-cap | 196x62 | 196x62 | 62/62 | 61 (clock row) | 5604/5604 | q |
| pm-row-cap | 80x24 | 80x24 | 24/24 | 23 (clock row) | 550/550 | q |
| pm-keys | 196x62 | 196x62 | 36/36 (rows 37–62 blank in both) | 36 | 158/158 | q (closes the keys), q |
| **Total** (22 runs, 15 scenes) | | | **824/824** | | **25,319/25,319** | |

The postmortem runs cover the head, PLAN VS ACTUAL, each section reached with `⇥` (ROADBLOCKS,
DATE SLIPS, PHASE LEAD TIMES), the open project, the 50-row cap after `j` scrolling, and the
view's `?` window. The two `pm-row-cap` runs scroll with `j` until the `… 14 more roadblocks`
row shows, as the capture does, and reach the same offset: every body row matches.

**Not run in kitty:**
- `plan-deadline-chip`. Its `deadline` chip sits in the Plan's chip column, which
  `plan-one-cell` covers with the same glyphs;
- `history-full*`, whose 32 MiB log is staged before the app starts;
- `h-project-toast` and `h-all-toast`, which write files;
- the 196x62 and 194x29 sizes of some scenes above.

Their glyphs are the same set, already covered above.

## Glyph table (all 22 runs)

| Glyph | Code | App width (`cell_len`) | kitty width (`wcswidth`) | Occurrences | Same column |
|---|---|---|---|---|---|
| `┆` axis tick | U+2506 | 1 | 1 | 3144 | 3144 |
| `╎` today rule | U+254E | 1 | 1 | 48 | 48 |
| `┃` month rule | U+2503 | 1 | 1 | 88 | 88 |
| `┣` bar start | U+2523 | 1 | 1 | 46 | 46 |
| `┫` bar end | U+252B | 1 | 1 | 47 | 47 |
| `╶` task start | U+2576 | 1 | 1 | 17 | 17 |
| `╴` task end | U+2574 | 1 | 1 | 9 | 9 |
| `▲` roadblock | U+25B2 | 1 | 1 | 225 | 225 |
| `▼` closed / deadline | U+25BC | 1 | 1 | 14 | 14 |
| `▽` plan end | U+25BD | 1 | 1 | 16 | 16 |
| `▶` runs on | U+25B6 | 1 | 1 | 10 | 10 |
| `~` | U+007E | 1 | 1 | 6 | 6 |
| `↵` | U+21B5 | 1 | 1 | 11 | 11 |
| `·` | U+00B7 | 1 | 1 | 13009 | 13009 |
| `╍` ~ bar fill | U+254D | 1 | 1 | 14 | 14 |
| `━` bar fill | U+2501 | 1 | 1 | 842 | 842 |
| `╌` plan / slip walk | U+254C | 1 | 1 | 663 | 663 |
| `┅` past the plan | U+2505 | 1 | 1 | 76 | 76 |
| `┄` no follow-up | U+2504 | 1 | 1 | 314 | 314 |
| `┤` p90 end | U+2524 | 1 | 1 | 16 | 16 |
| `●` | U+25CF | 1 | 1 | 18 | 18 |
| `•` follow-up | U+2022 | 1 | 1 | 62 | 62 |
| `▸` | U+25B8 | 1 | 1 | 8 | 8 |
| `◂` | U+25C2 | 1 | 1 | 35 | 35 |
| `◇` first kept | U+25C7 | 1 | 1 | 47 | 47 |
| `◆` later date | U+25C6 | 1 | 1 | 65 | 65 |
| `✓` resolved | U+2713 | 1 | 1 | 139 | 139 |
| `█` entries | U+2588 | 1 | 1 | 208 | 208 |
| `+` added | U+002B | 1 | 1 | 102 | 102 |
| `!` solo | U+0021 | 1 | 1 | 9 | 9 |
| `│` | U+2502 | 1 | 1 | 149 | 149 |
| `─` | U+2500 | 1 | 1 | 5862 | 5862 |

**Width check.** All 65 distinct non-ASCII characters of the 22 kitty grids and their frames
have the same width in the app and in kitty (`compare.json` `widths`; `width_mismatches` is
empty). `🔎` U+1F50E is 2 in both.

**Sample cells** (0-based column, identical in both grids):

| Where | Headless | kitty |
|---|---|---|
| plan-one-cell-80x24, `Lanzamiento 2` | `┣┫` at the one-cell stage | same |
| plan-one-cell-80x24, `  - Aviso` | `╶╴` on the same two cells | same |
| pm-top-196x62, `Desarrollo 25→32wd +7` | `╶╌╌╌╌╌╌` plan, then `┣━…┅┅┫` | same |
| pm-row-cap-196x62 | 50 `▲` rows, then `… 14 more roadblocks — H writes them all` | same |
| stage-gantt-wd-80x24, OPEN ROADBLOCKS | `NO FOLLOW-UP · 2wd` | same |
| palette-postmortem-80x24 | `🔎 postmortem` (the icon over 2 cells), `r  Postmortem` | same |

## The PNGs

Batch 8's step, unchanged (`captures/INDEX.md`, "PNG fonts"). `font-family` is rewritten to
DejaVu Sans Mono, and every glyph is placed at its own cell with a `<tspan x=…>`.
`captures/glyphs.txt` lists the 73 non-ASCII glyphs of the 57 frames. `fc-match
"DejaVu Sans Mono[:bold]:charset=XXXX"` answers DejaVu Sans Mono for 72 of them. The exception
is `🔎`, which falls back to Noto Color Emoji inside its own 2 cells. I looked at the PNGs of
the palette, the Plan, the help, the stage gantt, the history notice and the postmortem (top,
row cap, keys window): every column lines up.

## Limits

- **Only kitty on Linux.** This is not Windows Terminal. The owner's Windows Terminal pass at the
  end of the batches stays the check there (COMMISSION, "Windows first").
- **The day was pinned** (see "The app"). The terminal, the driver and the drawing are real;
  `date.today()` / `datetime.now()` in the taskboard modules are not.
- **The grid shows positions, not pixels.** It proves which cell each glyph sits in. How a given
  font draws a glyph inside its cell is the terminal's business. kitty draws box-drawing
  characters itself.
- **15 of 20 scenes ran in kitty** (22 runs). The others ran only headless (listed above) and
  are covered here only through their shared glyph set.

## Files

- `kitty_check.py`: the driver and the comparison. `--compare-only` recomputes from the saved
  grids; `KCAP_ONLY=<scene>-<WxH>,…` restricts the runs.
- `kitty/<scene>-<W>x<H>.kitty.txt` and `.kitty.ansi`: kitty's own grids, 22 of each.
- `kitty/compare.json`: per-run results, the widths, the glyph tally and the controls. kitty
  printed nothing in any run, so no log is kept.
- `captures/`: the headless frames compared against (`INDEX.md`).
