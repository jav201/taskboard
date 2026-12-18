# E3 corrections — incP0, the notice tray (batch 2026-12-18-batch-01)

Corrector: E3 (Claude, Opus 5.5), one pass of targeted edits, no rewrite. Inputs:
`00-e1-rulings.md`, `00-e3-rulings.md` (binding; the conductor's R-E3-B8-n override the reviewer
where they differ), `incP0/e3-review.md` (0 BLOCKER, 7 MAJOR, 12 MINOR), the increment's records,
`git show origin/docs/readme-reference:README.md` (PR #12's `## Keys` table), and the shipped code
at worktree `b8` HEAD `e3367dc`. Nothing outside `incP0/` was written, and no git command changed
state.

**Outcome:** 19 of 19 findings ruled and applied. Every MAJOR is visible in the requirements
diff and in the graph diff. 10 MINORs were fixed in place. 2 go to E4 below: E3-P0-16, accepted
as a risk, and E3-P0-19, for the integrator. The review-page notes are also listed for E4. There are now 81 requirements (13 HLR + 68 LLR, was 79): LLR-5804.6 and
LLR-5811.7 are new, and every other correction was folded into an existing requirement. The
lint gives `not read=0`. The trace shows only TEST (76) and EVID (1) gaps.

## Rulings applied, per finding

### MAJOR

| finding | ruling applied | where |
|---|---|---|
| **E3-P0-1** the toast row covers content off the main screen | **R-E3-B8-4.** The new *toast seat* is the clock row on a screen that holds a `Ribbon` (the main screen and P2's Plan) and the screen's last row everywhere else. It is never over content. The room `R(W)` is unchanged. | Requirements: § 1 Scope; § Definitions (*Toast seat*); HLR-5803 statement and validation; LLR-5803.1, whose threshold now covers `ProjectModal`, the home and the `e` form at 80×24 and 196×62 (no field cell changes) and whose NC is "covers `TextArea#f-urls`"; AT-5803; slice rows 7 and 14. Graph: the design-decisions bullet, `NoticeLine.show_row` (`clock_seat`), new `TaskboardApp._show_toast`. Cases: LLR-5803.1/3 re-scoped. Examples: `toast_seat`, `toasts.*.rows_off_main`. |
| **E3-P0-2** two toast rows across the stack | One toast row for the whole app. Showing a row first ends the row on every other screen. | Requirements: LLR-5803.5 ("on any screen of the stack", a new threshold, an NC quoting `e1-overlay-probe.txt:3`); HLR-5803. Graph: `_show_toast` and the edge `_show_toast ──▶ NoticeLine.expire` (when a row shows on another screen); `NoticeLine.expire`. Cases: LLR-5803.5/3 re-scoped to "main notice, then `ProjectModal` + refusal: exactly one `▌` row", so it can now fail. |
| **E3-P0-3** below 120 columns the board keys act under the full-width panel | The reviewer's ruling is accepted. Below 120 columns, any action other than `tray`, `cursor` and `focus_exit` closes the panel first and then runs. `↵` (`details`) jumps and then closes it, and a refusal leaves it open. From 120 columns nothing changes. | Requirements: new **LLR-5811.7** (TC-6676; 80×24 and 118×30: `E` gives a strip `W` wide, `a`, `↵` closes after the jump, a refusal keeps the panel open); LLR-5811.6 scoped to ≥120; LLR-5812.1 and .2 ("staying open from 120 columns"); HLR-5811 and HLR-5812; AT-5811 and AT-5812; § 1 Scope; slice rows 19 and 21. Graph: new `TaskboardApp.run_action` override (the door every binding, the palette and the key bar use), the edge `run_action ──▶ action_tray` with its `when:`, the edge `_tray_jump ──▶ action_tray` (below 120, the jump reached its target), and `_tray_jump`'s func. Cases: LLR-5811.6/1–3 and LLR-5811.7/1–4. `e1-notes.md` R-E1-P0-12 is annotated. |
| **E3-P0-4** the counter inside `#statusline` breaks ~66 exact reads | **R-E3-B8-3.** The counter is its own cell span `Counter#counter` on the status line's own row, in P0's `StatusRow(Horizontal)` beside `StatusLine#statusline`. `#statusline` keeps its id and renders only the outcome, and the statusbar stays 3 rows. The E1 change to `StatusLine._paint` is withdrawn. | Requirements: § Definitions (*Counter span*, *Outcome room*); HLR-5804; LLR-5804.3 (new thresholds `statusline_render`, `statusline_width`, `counter_span`, and "the shipped exact reads pass unchanged"; the NC is `test_gantt_polish.py:628`); LLR-5804.5 ("every screen"); slice rows 9 and 12. Graph: the `StatusLine._paint` node is removed (now baseline), new `Counter._paint`, `StatusRow.compose`, `outcome_room`; `compose` yields `StatusRow`; `_repaint_counter` walks the `Counter`s. Examples: `status_line.<w>.statusline_render/statusline_width/counter_span`. |
| **E3-P0-5** the cascade ladder still measures `W − 11` | The reviewer's ruling: one outcome-room function, `ribbon.outcome_room(content_width, counter_cells)`. Under R-E3-B8-3 it equals the `#statusline`'s own content width; `_cascade_toast` reads it, less 9. | Requirements: new **LLR-5804.6** (TC-6675; `ladder_room` 143 / 83 / 58 at 196 / 118 / 80 with the fixture counter, `W − 11` with none); amendment rows `LLR-5677.1`, **`LLR-701.3` and `LLR-5015.5`** (the corrector found that these two state the same room rule; the reviewer's table did not list them); slice row 24. Graph: new `outcome_room` and `TaskboardApp._cascade_toast`, and the edge `outcome_room ──▶ _cascade_toast`. Examples: `status_line.<w>.ladder_room`, `no_counter_ladder_room`, `shipped_ladder_room`. |
| **E3-P0-6** canon rows contradicted by the counter and `y` are missing from the table | The rows are amended as the reviewer proposed, plus batch 6's `LLR-5671.2` (the content width is now shared by the two spans). `HLR-5679`, `LLR-5679.1`, `HLR-5739` and `LLR-5739.1` are listed under "checked and left unchanged" with the reason (each is scoped to its own increment's tree). `HLR-5675`, `LLR-5675.2/.4/.5` and `LLR-5674.4` are listed as checked. | Requirements: § "Amended or superseded canon requirements". New rows: `LLR-5671.2`, `HLR-5674`, `LLR-5674.1/.2`, `LLR-5674.3`, `LLR-5675.1/.3`, `LLR-5677.1`, `LLR-701.3`/`LLR-5015.5`. The row `HLR-5671`/`LLR-5671.3` is re-worded for the span. A new paragraph "Checked by E3 and left unchanged". |
| **E3-P0-7** the Plan seat has no requirement and no case | Thresholds were added on a stand-in pushed `Screen` that yields `Ribbon` + `StatusRow`: the counter paints at mount and repaints on a notice, and the toast lands on that screen's clock row. These cases are marked partial until P2's E5 runs them on `PlanView`. I-P0-3 is amended so that P2 yields `Ribbon` + `StatusRow`. | Requirements: LLR-5803.1 (stand-in arm), LLR-5804.5 (2 stand-in arms), LLR-5804.2 (stand-in, `off_main`); § amendments, "Interface amended by E3". Graph: `[Interface: I-P0-3]` desc, the edge `[Interface: I-P0-3] ──▶ StatusRow.compose`, examples on `_show_toast`, `_repaint_counter`, `Counter._paint`. Cases: LLR-5803.1/6, LLR-5804.2/3, LLR-5804.5/2 (partial). Examples: `counter_fixture.<w>.off_main`, `off_main_one_more`. `e1-notes.md` I-P0-3. |

### MINOR

| finding | ruling applied | where |
|---|---|---|
| E3-P0-8 call `super().notify` first | Fixed in place: `super().notify(...)` first, then the tray part, with no guard. LLR-5801.4 is unchanged. | Graph `TaskboardApp.notify` func and edge order; slice row 13. |
| E3-P0-9 the toast row on resize | Fixed in place: a resize ends the toast row, and the notice stays in the tray. Folded into LLR-5803.1 ("or until the screen is resized") rather than a new requirement. | Requirements LLR-5803.1 (a 196→80 threshold and an NC); graph `TaskboardApp.on_resize` and the edge `on_resize ──▶ NoticeLine.expire`; case LLR-5803.1/7; slice row 23. |
| E3-P0-10 `Tray.clear_undo` has no node and no caller | Fixed in place: `clear_undo` is removed. `undo_notice` is derived at paint time from `#statusline`'s outcome, and `say_outcome` stores no mark. | Slice rows 3, 8 and 15; graph `TrayPanel.render`, `say_outcome` and the new entity `[Data: StatusLine outcome]`; LLR-5810.6 gains a "board switch" threshold; case LLR-5810.6/4. |
| E3-P0-11 `y` hints where `y` is not the tray's, and the census | Fixed in place. The `· y` hint and the counter's `y` part are drawn only on the main screen (on the Plan this deviates from the shot; it goes to the review page, see addenda). The census now names `ConfirmModal`. `ConfirmModal` was added to LLR-5808.3. | Requirements: § Definitions (toast row suffix, counter `P3`), LLR-5803.2, LLR-5804.2, LLR-5808.3. Graph: `toast_row`/`start_toast_row` (`main`), `format_counter` (`y_part`), `Counter._paint`, and the example on `check_action`. Examples: `keys.modal_y_bindings` corrected; `rows_off_main`, `row_196_off_main`, `off_main`. Cases: LLR-5803.2/3, LLR-5804.2/3, LLR-5808.3/4. |
| E3-P0-12 test-case marks | Fixed in place: the seam is named. `TaskboardApp._tray_clock = time.monotonic` sits beside `_report_clock`, and the 6 s cases stay `full`. A patched `Path.stat` → `PermissionError` arm was added (partial). | Requirements § Definitions (*Toast clock*), LLR-5806.3; graph `NoticeLine.show_row`/`expire`, `_tick`, entity `[Outside: toast clock]`; slice rows 10 and 22; cases LLR-5803.1/4, LLR-5803.5/2, LLR-5806.3/4; test-cases "Rules kept". |
| E3-P0-13 no glyph-width requirement | Fixed in place: added to LLR-5802.6. All 13 glyphs are 1 cell, with East Asian Width `A`, `N` or `Na`, computed and asserted by the script. | LLR-5802.6; `examples.json` `glyph_widths`; case LLR-5802.6/4. |
| E3-P0-14 `Target` path match on Windows; the `--open` wording | Fixed in place: the registry is matched by `Path` equality, and the unlisted `--open` board's refusal reads `<name> is not open and not one of your boards. Nothing was opened.` | § Definitions (exact texts), LLR-5813.2 (statement, 3 thresholds, NC); graph `_tray_jump`; slice row 21; `examples.json` `jump.refusals.unlisted_template`; cases LLR-5813.2/2–3 (the case arm is partial: it runs on windows-latest). |
| E3-P0-15 `Target` field order | Fixed in place: the conductor's order, `(board_path, project_id, kind, id)`. | § Definitions; graph `[Data: Target]`; `e1-notes.md` I-P0-2; slice row 1; the session targets in `compute_examples.py` (key order only, the values are unchanged). |
| E3-P0-16 every `y` re-reads every board on the UI thread | Accepted as a risk; no change. The cost is bounded by R-E3-B8-8: each board is read once per event. | Addenda (risk); LLR-5806.4 gains the read-once threshold (case LLR-5806.4/3). |
| E3-P0-17 the source is not capped | Fixed in place: the source is cut by the same 1,000-cell rule. | § Definitions (*Kept text*), LLR-5802.5 (statement and threshold); new pure node `source_of`; slice row 2; `examples.json` `hostile.long_title`; case LLR-5802.5/2. The script's source mirror now uses `one_line`, as the definition says; every existing value is unchanged. |
| E3-P0-18 the `?` legend width with the panel open | Fixed in place (the reviewer's first option): `action_legend` reads `#board`'s width for every view. | LLR-5809.1 threshold; slice row 25; graph `TaskboardApp.action_legend` and entity `[Data: board width]`; case LLR-5809.1/4. |
| E3-P0-19 the `?` global line on the merged seat | To E4 (integrator). | Addenda; test-cases "Re-baselined". |

### Other rulings that bind P0

- **R-E1-B8-1 / R-E1-B8-2**: already carried by LLR-5805.2 and LLR-5803.3. The § Questions
  section now records them as answered.
- **R-E3-B8-2** (README): LLR-5808.4 now reads "in the README's `## Keys` table". Its threshold
  is `keys.readme_row` (a 3-column row in the restored table's form) plus the `H` row fix
  `keys.readme_h_row_fix`, with the shipped README guard passing as it stands. `test_readme.py`
  and `test_keymap.py` left the re-baseline list. Changed: slice row 27, § 1 Scope, case
  LLR-5808.4/4.
- **R-E3-B8-8** (other boards via `read_board_quiet`): P0 already reads them through
  `notice_lanes` → `read_board_quiet`. The threshold "at most once per event" was added
  (LLR-5806.4), along with slice row 4 and graph `_tray_read`. The FIFO rule is LLR-5806.3's.

## Addenda for E4

1. **Review page (conductor):** say what the owner never saw.
   - The toast sits on the last row of a modal or full screen (E3-P0-1).
   - Below 120 columns, the panel closes for board keys and after a jump (E3-P0-3).
   - No `y` hints appear off the main screen. This includes the Plan, whose shot showed
     `y notices` (E3-P0-11).
2. **I-P0-3 amended (conductor and P2):**
   - `interfaces.md` should record that P2's Plan yields `Ribbon` + P0's `StatusRow`, not a bare
     `StatusLine`.
   - P2's records should note the off-main rules: no `y` part, no `· y` hint.
   - P2's E5 runs the three stand-in cases (LLR-5803.1/6, LLR-5804.2/3, LLR-5804.5/2) on
     `PlanView`.
3. **Status-line readers (R-E3-B8-3 residual):** the narrower outcome room can shorten a cascade
   ladder rung at 118 and 80 columns when a fixture holds start notices (LLR-5804.6, intended).
   - E4 runs the 17 reader files whole.
   - Each read that changes is re-baselined with reason E3-P0-5 and listed.
   - The corrector's scan of literal reads found none longer than 61 cells. That fits every
     fixture counter's room at 80 and up, so the literal reads should hold.
   - Substring reads of ladder rungs (e.g. `test_cascade_app.py:106-122`) are the ones at risk.
4. **E3-P0-19:** the integrator recomputes `help_global` on the merged P0+P2 seat and re-baselines
   `test_help_keys.py` once.
5. **E3-P0-16, a risk to state in the review packet:** `y` re-reads every active board on the UI
   thread, and on Windows synced drives (Files On-Demand) a read can block. `B` home has the same
   exposure.
6. **Not measured, at E3 or E1:** `panel_lines` over 1,000 notices × 1,000 cells on every board
   repaint while the panel is open. E4 should time it once, at 196×62 and 80×24.
7. **Canon fold at batch end:** add `LLR-701.3` and `LLR-5015.5` to the room amendment (beyond
   the reviewer's table). The E1 rulings' re-baseline list drops `test_readme.py` and
   `test_keymap.py` for P0.
8. **E3-P0-14:** the case arm LLR-5813.2/3 runs only on windows-latest, where paths compare
   without regard to case. On POSIX the same comparison is case-sensitive, as its file system is.

## Checks

| check | result |
|---|---|
| examples, twice | both `d5685f97b470a554548fed1e671cf4dd995b232a08be8b9a5ca326b7141732e8` (`evidence/e3-examples-run.txt`). A JSON diff against E1's `fddac6a5…` shows only additions, plus the corrected `keys.modal_y_bindings`. No E1 value changed. |
| lint, prototype and baseline | `not read=0 nodes=41 entities=15 edges=70`; `not read=0 nodes=24 entities=7 edges=24` (`evidence/e3-lint.txt`) |
| trace | `3 US, 81 active requirements (0 withdrawn)`, 77 gaps = TEST 76 + EVID 1; no US, CASE or SLICE gap (`evidence/e3-trace-check.txt`) |
| case coverage (script) | 189 rows (13 HLR + 176 LLR); 81/81 requirements have at least one case; TC-6601..6676 are all used in both records; 163 full, 26 partial |
| `#statusline` literal reads (scan) | 8 literal reads of 50 cells or more in the tests; the longest is 61 (`test_milestone_offer.py:398,644`) |

### Lint output (pasted)

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP0/graph-P0.cw.md
not read=0 nodes=41 entities=15 edges=70
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP0/graph-baseline-P0.cw.md
not read=0 nodes=24 entities=7 edges=24
```

### Trace output (pasted, full)

```
TEST   HLR-5801 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5803 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5804 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5805 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5809 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5811 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5812 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5813 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5801.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5801.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5801.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5801.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5801.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5801.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5802.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5802.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5802.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5802.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5802.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5802.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5803.9 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5804.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5804.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5804.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5804.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5804.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5804.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5805.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5805.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5805.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5805.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5806.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5806.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5806.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5806.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5806.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5807.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5807.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5807.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5808.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5808.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5808.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5808.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5808.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5809.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5809.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5809.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5810.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5811.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5812.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5812.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5813.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5813.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5813.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5813.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5813.5 is named by no file under tests, and neither is a TC/AT id it lists
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP0/01-requirements.md
trace_check: 3 US, 81 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 77 gap(s)
```
