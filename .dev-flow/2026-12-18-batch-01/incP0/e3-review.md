# E3 review — incP0, the notice tray (batch 2026-12-18-batch-01)

Reviewer: E3 (Claude, Opus 5.5), design and security lens, one round. Inputs read:
`COMMISSION.md`, `interfaces.md`, `00-e1-rulings.md`, `incP0/{01-requirements.md, e1-notes.md,
graph-baseline-P0.cw.md, graph-P0.cw.md, 02-test-cases-P0.md, evidence/*}`, `incP2/{01-requirements.md,
e1-notes.md}` (the seam), the round (`prototypes/plan/round.html`, `common.py`, `v_tray_a.py`),
the canon `REQUIREMENTS.md`, and the callers in `taskboard/` (worktree `b8`, HEAD 5ad0f21).

**Verdict:** the core choices hold. The `notify` override keeps Textual's list. One app rule hides
every toolkit toast on every screen (run 2). The sized right dock gives the panel geometry the
round showed at 196×62, 194×29 and 80×24. Seven MAJOR findings change requirements or the graph.

**Counts:** 0 BLOCKER, 7 MAJOR, 12 MINOR.

The owner answers R-OWN-8-1..3 name no P0 requirement; checked, nothing to apply. The conductor
rulings R-E1-B8-1 and R-E1-B8-2 are carried by LLR-5805.2 and LLR-5803.3. Interfaces I-P0-1, .3
and .4 are carried. I-P0-2 is carried with a field-order conflict (E3-P0-15).

---

## MAJOR

### E3-P0-1 — the toast row covers working content on every screen without a clock row · design-gap
- **Where:** LLR-5803.1 (`01-requirements.md:387`, "row `H − 3` of the screen on top");
  graph `NoticeLine.show_row` (`graph-P0.cw.md:120`); TC-6613 `on_the_screen_on_top[modal,home]`.
- **Evidence:** run 3 below. Row `H − 3` is the clock row only on the main screen. On the 18
  pushed screens probed, it is:
  - **content on 7 full screens at every size:** the home cards, the agenda `A`, `N`, `@`, `%`,
    the capture pad `#cap-pad` (where the owner types) and the presentation frame;
  - **inside the `e` task form at all three sizes:** `TextArea#f-urls`, `TextArea#f-images` and
    `Button#cancel`;
  - **inside the dialog at 80×24 and 194×29** for `ProjectModal`, `TaskDetails`, `HelpModal`
    and `LinkPicker`.

  The approved promise was «Nada tapa el trabajo: el aviso es una sola línea en una zona que hoy
  está vacía» (round, Bandeja A). Run 4 shows that row `H − 1` is a key or hint line, or a
  modal's empty zone, on every one of those screens. That includes `#task-keys`,
  `#present-hint`, and `MarksManager`, whose last body row names its keys (`app.py:1500`).
- **Proposed ruling:**
  - The toast row goes on row `H − 3` only on a screen that holds a `Ribbon`: the main screen,
    and P2's Plan (I-P0-3).
  - On every other screen it goes on the screen's last row (`H − 1`), with the same room
    `R(W)`, right-aligned.
  - Amend LLR-5803.1, its threshold (ProjectModal, the home, `e` at 80×24 and 196×62: the row
    ends row `H − 1`, and no form field cell changes) and the `NoticeLine` node.
  - The review page says so, because the owner was never shown a modal.

### E3-P0-2 — two toast rows paint at once across the screen stack · design-gap
- **Where:** LLR-5803.5 ("never two toast rows"); graph `NoticeLine.show_row` ("the one toast
  row of its screen"); TC-6617 `one_row` ("one `NoticeLine` per screen").
- **Evidence:** E1's own probe, `evidence/e1-overlay-probe.txt:3`:
  `80 modal row21: ' 12:34:56 · Fri 18 Dec 2026 · W51 · Mexico City 12▌ ! Links: ▌ ! Task: a refusal'`.
  - The main screen's row stays visible through the modal's tint.
  - The modal's row partly covers it.
  - TC-6617/3 as written passes on this frame, so it cannot fail.
- **Proposed ruling:**
  - There is one toast row for the whole app. Showing a row on any screen first ends the row on
    every other screen in the stack.
  - Amend LLR-5803.5 ("on any screen of the stack").
  - Re-scope TC-6617/3: a notice on the main screen, then `ProjectModal` and a refusal on it,
    must leave exactly one `▌` row painted.

### E3-P0-3 — below 120 columns the full-width panel hides the board, but board keys still act · design-gap
- **Where:** LLR-5811.6 (`:683`, "every key other than … as it runs with the panel closed"),
  LLR-5812.1 (`:691`, "keep the panel open"), LLR-5809.2 (`:601`).
- **Evidence:** run 5.
  - The panel is docked right at `width: 1fr` with `#viewport` hidden.
  - A one-line strip mounted `after="#viewport"` lands at `Region(0,0,6,2)`, under the panel
    (`get_widget_at(1,0)` is `tray`). It takes the focus and the typed `hi` at 80×24 and
    118×30. The strips are mounted at `app.py:5029`, `6482` and `6553`.
  - So `a`, `d`, `E`, `/` with the panel open at 80×24 open an invisible strip that swallows
    the keys.
  - `↵`'s jump at 80×24 changes a board the owner cannot see. The round showed jumps only at
    196×62 and 194×29 (`v_tray_a.py:98-101`).
  - TC-6666 tests the board keys only at the side width.
- **Proposed ruling:**
  - Below 120 columns, any action other than the tray's (`↑ ↓ k j y esc`) closes the panel
    first and then runs. `↵` jumps and closes it.
  - At 120 columns and up, nothing changes.
  - Amend LLR-5811.6 and LLR-5812.1, with an 80×24 threshold: `E` with the panel open leaves the
    panel hidden and the strip visible at `W`; `↵` on row 0 leaves the panel hidden and the
    gantt focused. Add the graph edges.
  - This differs from «el panel no se cierra» only below 120, which the round did not show.
    State it on the review page.

### E3-P0-4 — the counter in `#statusline` breaks about 66 shipped exact reads outside the re-baseline list · design-gap
- **Where:** LLR-5804.3; graph `StatusLine._paint` (`:162`); `00-e1-rulings.md:68-78`, which
  re-baselines only `test_status_line.py` among the status-line readers.
- **Evidence:** the status line text is read as an exact string, outside the two re-baselined
  files, about 66 times in 17 files:

  | file | reads |
  |---|---|
  | `test_cascade_app` | 11 |
  | `test_milestone_offer` | 8 |
  | `test_gantt_polish` | 7 |
  | `test_quick_add` | 7 |
  | `test_stage_gantt_keys` | 6 |
  | `test_link_migration` | 4 |
  | `test_milestones` | 4 |
  | 10 more files | 19 |

  For example, `tests/test_gantt_polish.py:628` reads `== "Build component library done · kept on
  the gantt · u undo"` and `:649` reads `== ""`. Run 6 shows that fixture's app holds 3
  `notify` notices right after start: the calendar notice, the renumber notice and the sweep.
  So the counter reads `3 new  y notices` and every one of those reads goes RED.
- **Proposed ruling:**
  - **Preferred (a):** paint the counter in its own one-row widget `#counter`. It sits beside
    `#statusline` in the statusbar's middle row: `StatusLine` at `1fr`, `Counter` at `auto`, the
    gap of LLR-5804.3 kept. `#statusline.render()` then stays the outcome. This is the same
    reasoning R-E1-P0-2 used to keep `_notifications`.
  - **Otherwise (b):** list the 17 files as re-baselines with this reason.
  - Under (a), I-P0-3 names both widgets for P2.

### E3-P0-5 — the cascade outcome's ladder still measures `screen width − 11`, so the counter makes the formatter cut it · impl + design-gap
- **Where:** canon LLR-5677.1 (`REQUIREMENTS.md:1731`, "status-line outcome room (screen
  width − 11, i.e. content width − 9) so it degrades before the formatter cuts");
  `TaskboardApp._cascade_toast` (`app.py:5202`, `width = self.screen.size.width - 11`). It is in
  neither the slice nor the amendment table.
- **Evidence:** `examples.json` `status_line.<w>.outcome_room` is 152, 92 and 67 at 196, 118
  and 80. The ladder sizes the text to 185, 107 and 69. The formatter leaves 143, 83 and 58
  cells (the room less the 9-cell suffix). So the most frequent outcome (`+`, `-`, `m`) is cut
  with `…` by up to 42, 24 and 11 cells, where the ladder would have dropped a segment instead.
- **Proposed ruling:**
  - Add one outcome-room function (`ribbon.outcome_room(content_width, counter_cells)`), read by
    both `StatusLine._paint` and `_cascade_toast`.
  - Add `_cascade_toast` to the slice (app.py, P0's file).
  - Amend LLR-5677.1 to "the outcome room of LLR-5804.3, less 9".
  - Threshold: at 118×30 and 80×24 with the fixture counter, a `+` cascade is a whole ladder
    rung with no formatter `…`.

### E3-P0-6 — active canon rows the counter and `y` contradict are missing from the amendment table · design-gap
- **Where:** `01-requirements.md:838-873`. The rows below, quoted from `REQUIREMENTS.md`, are
  neither amended nor listed as checked:

  | canon row | line | what it says | what P0 does |
  |---|---|---|---|
  | `HLR-5674` | 1700 | "leaving the status line untouched" | the counter's `new` changes it |
  | `LLR-5674.1`, `LLR-5674.2` | 1719-1720 | "drawing nothing on the status line for it" | the counter's `new` changes it |
  | `LLR-5674.3` | 1721 | "leaving the main status line unchanged" (capture view) | the counter's `new` changes it |
  | `LLR-5675.1`, `LLR-5675.3` | 1723, 1725 | fit or cut "to the content width" | the room is now content less the counter |
  | `LLR-5677.1` | 1731 | the ladder room | see E3-P0-5 |
  | `HLR-5679`, `LLR-5679.1` | 1705, 1741 | "no row to `KEYMAP`" | `y` adds one |
  | `HLR-5739`, `LLR-5739.1` | 1921, 1956 | "add no binding to … `KEYMAP`" | `y` adds one |

- **Proposed ruling:**
  - Amend the 5674 and 5675 rows: "…nothing on the status line's outcome; the counter of
    HLR-5804 counts it", and "the outcome room of LLR-5804.3".
  - List 5679.1 and 5739.1 under "Checked and left unchanged" with the reason: they are scoped to
    their own increment's tree. Batch 7's `E` row left them active too. The alternative is to
    amend them.
  - The batch end folds these into the canon.

### E3-P0-7 — the Plan seat (I-P0-3 / IP-6) has no P0 requirement and no case · design-gap
- **Where:** graph `[Interface: I-P0-3]` (`:346`, an edge only); LLR-5804.5 (`:472`), whose
  threshold covers `ProjectModal` only.
- **Why it matters:**
  - P2's approved shots show the counter on the Plan (`common.py:1376-1380`, `PlanBase.bottom`).
  - P2 composes the widgets and "what P0 paints there is P0's" (`incP2/01-requirements.md:64`).
  - App queries resolve on the default screen (`textual/app.py:941`, `_get_dom_base`). So only
    `_repaint_counter`'s walk of the stack and the per-paint read reach the Plan, and nothing
    verifies either.
- **Proposed ruling:**
  - LLR-5804.5 and LLR-5803.1 each gain a threshold on a stand-in pushed `Screen` that yields
    `Ribbon` and `StatusLine` (and `Counter` under E3-P0-4a):
    - the counter paints at mount;
    - it repaints when a notice arrives while that screen is on top;
    - the toast row paints on that screen's row `H − 3`.
  - Mark these cases partial (stand-in) until P2's E5 runs them on `PlanView`.

---

## MINOR (addenda for E4)

- **E3-P0-8 — call `super().notify` first · impl.** `TaskboardApp.notify` (`graph:187`) records,
  toasts, then calls super. Shipped `notify` never raised (`textual/app.py:4680`, it only posts a
  message). Now a raise in `kept_text`, mount or query would lose the toolkit entry and raise at
  the call site.
  - *Ruling:* call `super().notify(...)` first, then the tray part. No guard. LLR-5801.4 is
    unchanged.
- **E3-P0-9 — the toast row on resize · design-gap.** The left margin is set once, at
  `show_row`, and `R(W)` is width-dependent. Nothing says what a resize does during the 6 s, so
  the row drifts off the last column.
  - *Ruling:* a resize ends the toast row; the notice stays in the tray. Add one threshold
    (196→80 while it shows: row `H − 3` equals the plain clock row).
- **E3-P0-10 — `Tray.clear_undo` has no node and no caller · design-gap.** It is in slice row 3
  (`01-requirements.md:786`) but has no graph node or edge. Nothing clears the ` · u undo` mark on
  `_clear_outcome` (`app.py:3961`, a board switch), on `u`, or on a later outcome (LLR-5810.6).
  - *Ruling:* remove `clear_undo`. Derive `undo_notice` at paint time from
    `StatusLine.outcome`: the newest outcome notice, if and only if the status line holds its text
    with `undo`.
- **E3-P0-11 — `y` hints where `y` is not the tray's, and a wrong census entry · design-gap.**
  - The toast row's `· y …` shows on modals, and the counter's `y notices` shows on the Plan,
    where `y` types into the field.
  - `y` means "yes" on `MoveConfirm` (`modals.py:4465`) and on `ConfirmModal` (`modals.py:3122`:
    Delete task, Delete phase, Archive board).
  - `examples.json` `keys.modal_y_bindings` names `TeamIdentityPicker` for the second binding; it
    is `ConfirmModal`, which binds only `escape` itself.
  - *Ruling:* draw the `y` hints only on the main screen. This is a deviation from the Plan shot,
    stated on the review page. Fix the census. Add `ConfirmModal` to LLR-5808.3's threshold: `y`
    confirms and never opens the panel.
- **E3-P0-12 — test-case marks re-checked (card item 4).**
  - TC-6613 `six_seconds` and TC-6617 `[4s]`, `[restart]` are marked `full`, but they run on "a
    patched clock" (`02-test-cases-P0.md:27`). The graph's `NoticeLine` uses a 6-s timer with no
    product clock seam.
    - *Ruling:* name the seam in the graph, a `tray` monotonic clock read like `_report_clock`
      (`app.py:3036`), and keep `full`. Otherwise mark the three `partial`.
  - TC-6636 `[locked]` (mode-000) is skipped on windows-latest, which is the check.
    - *Ruling:* add a patched `Path.stat` → `PermissionError` arm, as TC-6670/2 does, marked
      `partial`.
  - TC-6617 `one_row` is re-scoped by E3-P0-2.
  - The other 144 `full` marks were spot-checked block by block and match the definition.
- **E3-P0-13 — no glyph-width requirement · design-gap.** P2 has LLR-5841.7; P0 has none. Run 7:
  all 13 P0 glyphs (`▌ • ! ✗ ✓ ▲ ◇ ↑ ↓ ↵ … · ─`) are `cell_len` 1 with East Asian Width A, N or Na.
  - *Ruling:* add the same threshold to LLR-5802.6 (Capture honesty).
- **E3-P0-14 — the `Target` path match on Windows; the `--open` wording · impl.**
  - `_tray_jump` matches the registry by path string. Windows paths compare without regard to
    case.
  - An unlisted `--open` board, once left, would be refused with "is no longer one of your
    boards", which is untrue.
  - *Ruling:* compare `Path(a) == Path(b)`, or the registry id when one exists. For an unlisted
    board say `<name> is not open and not one of your boards. Nothing was opened.`
- **E3-P0-15 — the `Target` field order conflicts.** `00-e1-rulings.md:46` pins
  `(board_path, project_id, kind, id)`. `01-requirements.md:70` and `graph:327` pin
  `(board path, kind, project id, id)`.
  - *Ruling:* one order, the conductor's (rule 7), and fix the other record.
- **E3-P0-16 — every `y` re-reads every board on the UI thread (LLR-5806.4).** On Windows synced
  drives (Files On-Demand placeholders) a read can block. The shipped exposure was once per run.
  - *Ruling:* accept. `B` home already reads every board each time it opens. State it as a risk.
- **E3-P0-17 — the source (title) is not capped.** Only the text is cut to 1,000 cells
  (LLR-5802.5).
  - *Ruling:* cut the source with the same rule. Every title is a literal today.
- **E3-P0-18 — `?` legend width with the side panel open.** `action_legend` reads `self.size` for
  every view but the gantt (`app.py:3973`). With the panel open, the legend explains a 196-column
  kanban while the board draws 140, against K2-1's own rule.
  - *Ruling:* read the `#board` width for every view (one line in app.py), or accept and list it.
- **E3-P0-19 — the `?` global line on the merged P0+P2 seat.** Neither increment computes it.
  Run 8: widths 36, 56, 96 and 192 change with P0 alone; width 60 goes from 4 rows to 5 only when
  both merge.
  - *Ruling:* the integrator recomputes `help_global` on the merged seat and re-baselines
    `test_help_keys.py` once.

---

## Checks run (pasted)

All checks used the project interpreter with `-I` and `HOME=$(mktemp -d)` (`Path.home`
patched), with throwaway scripts in `/tmp/e3p0/`. Nothing under the worktree changed except this
file.

**1. The override's contract with the toolkit list, read in Textual 8.2.8.**
- `App.notify` only posts `Notify`, and `_on_notify` fills `_notifications`
  (`textual/app.py:4680-4685`).
- `Widget.notify` calls `self.app.notify` (`widget.py:4930-4945`), so modals reach the override.
- The census is confirmed: `.notify(` appears 154 times in `app.py`, 37 in `modals.py`, and in
  no other module.
- `Screen.dismiss` runs its callback through `call_next` after `pop_screen` has already popped
  the stack (`screen.py:2064-2067`, `:143`). A notice from a dismiss callback lands on the screen
  beneath.

**2. The app rule `Toast { visibility: hidden; }` on every screen.** Two runs used a subclass of
the shipped `TaskboardApp` with only that rule added.

`probe_rows.py`: 18 pushed screens × 3 sizes, 30-s warning. Excerpt; every row reads the same:
```
80x24 'p': ProjectModal (modal) toolkit toast painted rows=[] visible=[False, False, False] ...
196x62 'e': TaskModal (modal) toolkit toast painted rows=[] visible=[False, False, False] ...
194x29 'B': BoardsHome (full) toolkit toast painted rows=[] visible=[False, False, False] ...
```

`probe_diff.py`: 12 long warnings, a rack taller than the screen, every cell and style compared
before and after:
```
(80, 24) main Screen: notifications=12 rack displayed=[True] rows differing=[]
(80, 24) c ClockModal: ... rows differing=[]   (80, 24) question_mark HelpModal: ... rows differing=[]
(80, 24) B BoardsHome: ... rows differing=[]   (80, 24) A AllBoardsAgenda: ... rows differing=[]
(194, 29) ×5 and (196, 62) ×5: rows differing=[] on every screen
```
No toolkit box, border, rack scrollbar or colour paints on any screen tried. R-E1-P0-2 holds.

**3. What lies on row `H − 3` of each pushed screen** (`probe_rows.py`, E3-P0-1). Excerpt:
```
80x24 'p': ProjectModal | row 21: ProjectModal[0..8], VerticalScroll#modal-box[9..70], ProjectModal[71..79]
196x62 'e': TaskModal | row 59: Vertical#task-box[0..0], TextArea#f-urls[1..88], Horizontal#task-foot[89..89], TextArea#f-images[90..177], Horizontal#task-foot[178..178], Button#cancel[179..194], ...
194x29 'n': CaptureView | row 26: PadArea#cap-pad[0..143], Static#cap-rail[144..193]
196x62 'B': BoardsHome | row 59: VerticalScroll#home-scroll[0..195]
196x62 'R': PresentScreen | row 59: Static#present-frame[0..195]
80x24 'enter': TaskDetails | row 21: TaskDetails[0..1], VerticalScroll#details-box[2..77], TaskDetails[78..79]
```

**4. What lies on row `H − 1`** (`probe_lastrow.py`, E3-P0-1's ruling):
```
'e' TaskModal: Static#task-keys · 'R' PresentScreen: Static#present-hint · 'A': #ag-keys · 'N': #al-keys
'at': #pd-keys · 'n': #cap-keys · 'B': #home-keys · 'percent_sign': #mm-body (its last row names the keys)
'p','enter','question_mark','L' (modals): the modal screen itself (empty zone) — at 80x24, 194x29, 196x62
```

**5. A strip under the full-width panel** (`probe_fullstrip.py`, E1's sized dock plus an
`Input` mounted `after="#viewport"`, E3-P0-3):
```
80x24: widget painted at (1,0)='tray' strip region=Region(x=0, y=0, width=6, height=2) focused=True value='hi' tray=Region(x=0, y=0, width=80, height=21)
118x30: widget painted at (1,0)='tray' strip region=Region(x=0, y=0, width=6, height=2) focused=True value='hi' tray=Region(x=0, y=0, width=118, height=27)
196x62: widget painted at (1,0)='board' strip region=Region(x=0, y=57, width=140, height=2) focused=True value='hi' tray=Region(x=140, y=0, width=56, height=59)
```
The 196×62 row also confirms the side-panel geometry of `panel_geometry.196x62`: panel 56×59 at
x 140, board 140 wide, the strip below the board at 140.

**6. Notices held at start by a shipped fixture** (`probe_start_notices.py`, E3-P0-4):
```
test_gantt_polish._app: 3 notices at start: [('Calendar', 'This board now counts working days (Mon–'), ('View keys renumbered', 'The columns view was retired — kanban do'), ('Archived old work', '3 task(s) finished more than 20 days ago')]
```

**7. Glyph widths** (E3-P0-13):
```
'▌' A 1 · '•' A 1 · '!' Na 1 · '✗' N 1 · '✓' N 1 · '▲' A 1 · '◇' A 1 · '↑' A 1 · '↓' A 1 · '↵' N 1 · '…' A 1 · '·' A 1 · '─' A 1
```

**8. The `?` pinned global line rows** (`modals.global_lines`, E3-P0-19):
```
width  shipped  P0  P2  P0+P2
   36        8   9   8      9
   56        4   5   4      5
   60        4   4   4      5
   96        2   3   3      3
  192        1   2   1      2
```

**9. Robustness of markup-on messages** (`probe_markup.py`). 19 hostile inputs went through
`Content.from_markup`, including `[/]`, `[/b]x`, `[@click="]x[/]`, `[link='…`, `[b]x[/i]` and
`[rgb(1,2)]x[/]`. Every failure raised `textual.markup.MarkupError`, never another type. So
`kept_text`'s fallback covers them. Two inputs parse to an empty string (`"[b]"*2000` and a
100,000-character tag); that is acceptable because LLR-5802.4 already handles an empty kept text.

**10. A toast row mounted on a just-pushed screen** (`probe_pushmount.py`). This is the home
path: `push_screen(BoardsHome())` and then `_warn_registry` notifies.
```
mount on the just-pushed screen: accepted, is_attached = True
toast row on Home : True
```
No `MountError` at start.

## Checks not run, and why

- **No implementation exists (E3 is code-free).** Every finding about the future code (E3-P0-2,
  -4, -5) comes from the graph, the shipped callers and the probes above, not from running P0.
- **No real terminal.** Neither kitty nor Windows Terminal was used, so `y` delivery and how the
  toast row and panel glyphs render on a real grid are unchecked. The parser probe is E1's. The
  owner's Windows pass and E5's kitty capture are the checks.
- **No shipped test suite was run.** No code changed. The ~66 reads in E3-P0-4 are a grep count
  plus one fixture probe. I did not confirm each of the 17 files' fixtures holds a start notice.
- **`examples.json` was not re-run** (E1 recorded the sha twice). I read only the
  `status_line.*` values used in E3-P0-5.
- **The cost of `panel_lines` was not measured** over 1,000 notices × 1,000 cells, which happens
  on every board repaint while the panel is open.
- **The graph was not linted**, because I changed no graph.
- **P1 was not reviewed.** P0 and P1 share no interface.
