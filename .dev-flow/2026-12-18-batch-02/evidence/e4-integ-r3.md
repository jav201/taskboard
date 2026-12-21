# E4 integration — R3a (the postmortem view on `r`) and R3b (the H section, «Closed projects»)

Worktree `taskboard-wt/r3-integ`, branch `integ/r3` = `feat/ux-a-batch9-postmortem` (R0a, R0b, R1,
R2 integrated) + `e4/r3b-impl` (holding `e4/r3a-impl`) + `e4/r3a-test` + `e4/r3b-test` (fde9c8e; git
merged them with no conflicts). Every python ran with `HOME=$(mktemp -d)` and
`/home/javierg/github/taskboard/.venv/bin/python`, cwd the worktree, `taskboard.__file__` printed at
the top of every transcript. No git command that changes state was run (the base and `main` trees
were read with `git archive` into `/tmp`). Nothing outside the worktree was touched; no clipboard,
no network. The whole suite was not run: 90 files (below), in 16 parallel processes.

**Result: GREEN.** Final run (pass 2, `e4-integ-r3-runs.txt`): **3,566 passed, 2 failed, 60
skipped** (as merged: 85 failed, 3,479 passed, 60 skipped). The 2 failures are
pre-existing on `main` 6c7221d and not R3's (§1, row 14). trace_check: 112 active requirements,
2 gaps, both the expected `EVID` before E5 (§9). Skips: 60 before and after; R3's own 21 are
R3b's browser nodes (Playwright is not installed here; the CI runs them, R-E4-B9-14), the other
39 are in shipped files and unchanged. TIMING on the final run: TC-7464 open 655 ms (bound 1 s),
TC-7465 repaint 45 / 64 ms (bound 150 ms).

**The 90 files run.** R3a's and R3b's new files (`test_postmortem_view_units`, `_view_app`,
`test_postmortem_report`, `_report_page`); every re-baselined file (`test_tray_keys`,
`test_quick_add`, `test_stage_gantt_keys`, `test_lens_app`, `test_report_html`,
`test_palette_seat_units`, `test_palette_seat_app`, `test_added_list`, `test_present_entries_keys`,
`test_tray_app`, `test_plan_keep_app`, `test_plan_keep_units`, `test_flow_view`); the law guards
(`test_markup_census`, `test_markup_sites`, `test_keymap`, `test_readme`, `test_colour_budget_app`,
`test_hygiene`, `test_english`, `test_prism_laws`, `test_help_keys`); and every file that greps to
the palette, the help, the report extraction / HTML / workspace / deck / CLI, the flow view, a
`ProjectPicker`, or presses `r` / `P` (the list is `/tmp/r3integ/files.txt`, pasted at the head of
`e4-integ-r3-runs.txt`).

## 1. The integrated tree as merged: 85 failed, 3,479 passed, 60 skipped

| # | tests | cause | side | requirement | fix |
|---|---|---|---|---|---|
| 1 | `test_keymap::test_the_readme_keybinding_table_matches_the_seat`, TC-7418, TC-7027 (law), TC-6862 [shipped-guards-unchanged], AT-5972 | no README row for `r` (the E4 brief leaves it to the integrator) | record | LLR-5972.6 | `README.md`: `seat.readme_row` inserted once, right after the row starting `seat.readme_after` (`| \`p\` | Plan |`), by a script reading `incR3a/examples/examples.json`, never typed. It names `H` (report), `o` (open it) and `?` (keys) on the postmortem, so no other row is needed |
| 2 | 42 in `test_palette_seat_app`, 6 in `test_palette_seat_units` (TC-7002, 7004, 7055, 7008 [seat], 7011, 7023) and TC-7020 (red in pass 1, `KeyError: 'r'`) | R0a's oracle has no `r` row: every row list, count, help dict, search result and Global line is one row short | test (re-baseline) | LLR-5972.1, .2, .4, .5; LLR-5903.7 as amended (E3-R3-6) | §5: one re-baseline in the shared `tests/palette_fixture.py` (`_with_r3a`) |
| 3 | TC-4321 (`test_added_list`), TC-6861 ×3 and AT-5851 (`test_plan_keep_app`), TC-6861 [seat], [help-76] (`test_plan_keep_units`) | `r Postmortem` sits after `p Plan` on the kanban's and gantt's Global line, and `Q` now follows `r` in the seat | test (re-baseline) | LLR-5972.1, LLR-5972.5 | each assertion keeps its form; `r` placed after `p` (read from `R3A_SEAT`), and taken back where P3's own entries are compared; a comment names R-E1-B9-8 / R-E1-R3-6 at each |
| 4 | TC-6453 (`test_present_entries_keys`) | `('r', 'postmortem')` is a new app binding | test (re-baseline) | LLR-5972.1 | `INCR3A_KEYS = {"r"}` set apart as `INCR0A_KEYS` is (R-E4-B9-I2's pattern), plus an assertion that `r` binds exactly `postmortem` |
| 5 | AT-5801 (`test_tray_app`) | the `notify` census: R3a adds 3 call sites in `app.py` (`action_postmortem`, `open_postmortem`, `palette_run` over the postmortem), each `markup=False` | test (re-baseline, R-E4-B8-6's rule) | LLR-5970.2–.5, LLR-5972.3, LLR-5982.8 | app.py 161 → 164, total 198 → 201 |
| 6 | TC-7421 ×9 (`test_postmortem_view_units`) | `axis.today_cell` 104 ≠ 103: the layer-0 `ref` fixture did not freeze the clock, and `cols_for(bw, pm)` (the slice table's signature) reads today's cell off it; run on any day but TODAY (Fri Dec 18) the cell moves | test | LLR-5973.3 | `ref` freezes the clock at TODAY with `fx.freeze`, as the pilot arms do. No assertion changed |
| 7 | TC-7435, 7442, 7447, 7450, 7451 (`test_postmortem_view_units`) | `TypeError`: the tester called the graph's signatures (`stage_rows(pm, board, cols, ax, bw)`, `entry_rows(pm, cols, ax, bw)`, `slip_rows(…)`, `phase_rows(pm, phases, …)`, `stage_right(stage, rbs, slips, added)`); the code bundles them in one `Ctx` (with hue, calendar and day the graph omits) and orders `stage_right(stage, shift, slips, added, rbs)` | test (interface drift, no ruling) | LLR-5975.4, 5977.2, 5979.2, 5980.3, 5981.1 | the tests build the code's `Ctx` as `body_rows` builds it (`_x`), `stage_right` called with the stage's own `start_shift`. Every expected value unchanged. **R-E4-B9-I8, proposed** (§8) |
| 8 | TC-7411 ×2 (`test_postmortem_view_app`) | the list's second title row painted one row lower: two `modal-title` labels, and `.modal Label { margin-top: 1 }` puts a blank row between them | code | LLR-5971.4 («title `P`'s list in two rows») | `modals.py:2012-2014`: one `Label` holding both rows (`\n`), same markup and class |
| 9 | TC-7422 (cut mark) | `◂` painted bold: the shipped `gantt_month_row` bolds every mark; `tones.axis_cut` is `mut` (not `bold mut`) | code | LLR-5973.4 (`◂` in `mut`; `▽` in `mut`, `▼` in `bright`, same sentence) | `postmortem_view.ruler_texts`: the marks it passes (`▽`, `▼`, `◂`) are restyled `not bold` in the month row. `views.py` untouched |
| 10 | TC-7465 (repaint, big board) | 298–301 ms against the 150 ms bound, alone and under load: `GanttAxis.guides()` recomputed for each of ~190 rows a paint (42 % of the paint), and `Board.task_by_id` scanned 2,002 tasks per added or slipped task (101,225 scans a run, 29 %) | code | LLR-5983.2 | `postmortem_view.py`: the guides and weekends once per paint (`Ctx.ground`, set by `body_rows`), the board's tasks indexed once per section (`task_index`, first id kept as `task_by_id`). **44 ms / 63 ms** (80×24 / 196×62); TC-7464's open **966 → 611 ms** of the 1 s bound (F8's margin) |
| 11 | TC-7473/1 (`test_postmortem_report`) | 1 read, not 2: the tester's second board held only the open Sitio Initech, so all three closed projects were on one board; the code reads a board's history only when it holds a closed project in scope | test | LLR-5984.5 («at most once per extraction»; threshold «two boards with three closed projects → 2 reads») | the fixture spreads the three closed projects over the two boards (App móvil with Initech on the second): 2 reads, 3 compiles, rows `dev:p-acme`, `dev:p-globex`, `b:p-app`. NC (read per project) still RED |
| 12 | TC-7493 [cli workspace] | `#0:p-acme` ≠ `dev:p-acme`: the CLI opens the board by its path, so its lane key is `#0` (`__main__.run_report`) | test | LLR-5984.7 (the call site keeps the part) | rows compared by project, in order, exactly as AT-5984's CLI arm in the same file does |
| 13 | TC-7480/4 (hostile payloads) | the stage name is stored at 80 of its 112 characters | test | LLR-5985.6, **R-E4-B9-15** | §3 |
| 14 | AT-4656 (`test_present_milestone_row_at`, a deck's sha), TC-2409 (`test_boards_backlog_round`, an upper-cased path on Linux) | pre-existing: both fail on the R3 base 5af6595 and on `main` 6c7221d (`/tmp/r3integ/out/base-preexist.txt`, `main-preexist.txt` in `e4-integ-r3-red.txt`) | — | — | not R3's; left as they are |

R3b's lens spies (A-R3b-1, R-E3-B9-22): `test_lens_app.py:1513` and `:2151` already take `**kw` in
`e4/r3b-test` (comment naming R-E3-B9-22); green here (TC-6023, AT-5628). The two `app.py` call
sites and `__main__.py:213` pass `postmortem=` as R-E3-B9-22 rules (R3b's impl; TC-7493 arms green).

## 2. R-E4-B9-16 F2 — the FLOW view (7) on a `9999-12-31` history line (test first)

- **Cause:** `views._flow_heatmap` walked every day of each stored interval,
  `d += timedelta(days=1)` up to its end. A legacy phase line at `9999-12-31T23:59:59` (R1's
  reader keeps it) closes the interval before it there: ~2.9 million days walked, then
  `OverflowError` at `date.max`. A line at `0001-01-01` walks ~740,000 days (no raise, 1.7 s).
- **On `main` 6c7221d: yes, the crash is there.** `_flow_heatmap` is byte-identical on `main`;
  the probe (`/tmp/r3integ/main-flow.txt`, pasted in `e4-integ-r3-red.txt`) on `git archive
  6c7221d taskboard`: `RAISED OverflowError date value out of range 6.203 s`; the `0001` line
  `no raise 1.692 s`. Pre-existing, not R3's; R3a's tester found it through R2's fixture.
- **Tests first** (`tests/test_flow_view.py`, 4 nodes, comments naming R-E4-B9-16 and
  LLR-5729.4):
  - `test_R_E4_B9_16_F2_flow_never_raises_on_an_edge_history_day[9999…, 0001…]`: `render_flow`
    paints HEATMAP and THROUGHPUT; a spy on `_flow_week_key` counts under 200 calls (the walk is
    the window's, not the stored span's — a mere overflow guard would still walk 2.9 M days);
  - `test_R_E4_B9_16_F2_edge_days_keep_the_in_window_counts`: `0001-01-01 → Dec 15` and
    `Dec 10 → 9999-12-31` count exactly their days inside W44–W51 (`[7]*7 + [2]`, `[0]*6 + [4, 7]`);
  - `test_R_E4_B9_16_F2_key_7_opens_the_flow_over_an_edge_history_day`: the app, `7`, HEATMAP.
- **RED before** (`e4-integ-r3-red.txt`): 4 failed — 3 `OverflowError` at `views.py:6246`, 1 the
  walk count `739978 < 200`.
- **Fix** (`views.py:6229-6255`, 7 lines added): the walk is clamped to the eight weeks' first Monday and
  last Sunday (`date.fromisocalendar`). Every counted day was inside those weeks already, so no
  value changes for a stored day in range; an edge day is clamped like every other hostile
  stored date (LLR-5729.4) and nothing raises.
- **GREEN after:** `test_flow_view.py` 129 passed; probe on the integrated tree `no raise 0.001 s`
  for both lines.

## 3. R-E4-B9-15 — the hostile stage name

TC-7480/4 (`test_postmortem_report.py:785`) now takes the stage name from the engine: it compiles
the hostile board (`compile_postmortem(board, history.read(…, every_kind=True), p-big, calendar,
TODAY)`), takes stage `h00`'s stored name (80 characters, a prefix of the 112-character input,
asserted), and checks its plain line in the parsed text and its escaped form
(`report_html.esc(views._plain_line(…))`, `hostile.escaped`'s own recipe) in the source. Every
other field is the examples' value, as before. The payload `" onmouseover="window.__x=7` is inside
the first 80 characters, so it is still checked.

## 4. R-E4-B9-16 F1, F3–F6 (test side)

- F1 (`?` content 104 at 196×62), F3 (gantt arm on an open card, `GANTT_CARD = "a12"`), F4 (names
  never painted), F5 (`*` lens title): already in R3a's tests as the tester's D9, D5, D11, D8; green.
- F6: TC-7425/2 (`test_postmortem_view_app.py:1174`) adds `copy.unknown` (`—`) to the glyph table it
  checks (one cell, EAW A), comment naming R-E4-B9-16 F6. The examples' `glyphs` file is not
  regenerated (a record change left to the batch-end fold if wanted).
- F8 (backlog B9-8): §1 row 10 brings the big board's open to 611 ms here; the Windows reading is
  still the CI's.

## 5. The palette re-baseline (`tests/palette_fixture.py`, `_with_r3a`)

Where: the shared R0a loader both palette files read through (`ex`, `more`, `gs`, `rows_for`), so
`test_palette_seat_units.py` and `test_palette_seat_app.py` keep every assertion as written. One
comment block names R-E1-B9-8 / R-E1-R3-6 and LLR-5972.1, .2, .4, .5 and LLR-5903.7 as amended.
(The brief asked for the comments in the two test files; 49 nodes read ~30 oracle keys through
these helpers, so one placement rule in one place was chosen over 49 local edits — a deviation of
place, not of rule.)

How: R0a's committed `examples.json` stays as written. The one row is placed in it by R0a's own
rules, mirrored as incR0a's script mirrors them: LLR-5901.4's order (live rows first, universal
first, then seat order — live in the kanban and the gantt: right after `p  Plan`; elsewhere among
the rows not live, by the shipped seat order of the other rows), LLR-5902.2's tiers and
LLR-5902.6's empty query for the searches, LLR-5905.2 for the Global line. The row's fields
(`seat.row`, `palette_display`, `palette_help`, `palette_refuse_view`, `palette_refuse_screen`,
`index_in_seat`, `global_lines`) are read from `incR3a/examples/examples.json`. A width neither
file holds (104) is laid out by the shipped `global_lines` at the measured width (F1's rule,
TC-7024's fallback).

The whole delta, checked by a diff of the two dicts: `seat_r0a.rows/palette_rows/
palette_rows_home` +1; `seat_r0a.words.r`; `palette.<10 views>.rows` +`r`, `.help.r`, `.live` +1 in
the kanban and the gantt; `palette.home.rows`; `gate_screens.<10 ctx>.listed` +1;
`refuse_view.r`, `refuse_screen.r`; `search_more['   ']` and `['s']` (+`search_s_tiers.r`);
`global.kanban|gantt.r0a` (+`r Postmortem` after `p Plan`) and `.rows_r0a` (R3a's 103 and 69,
104 dropped). Nothing else changed. Cross-check (not the oracle): the placed rows equal the
product's `keymap.palette_rows(view)` in all 10 views and the home. Not extended: `gate_main`
(TC-7015 walks R0a's rows; `r`'s refusals are R3a's TC-7416).

## 6. Product changes (3 source files)

`taskboard/views.py` (F2), `taskboard/modals.py` (row 8), `taskboard/postmortem_view.py` (rows 9,
10). `git diff --stat` on `taskboard/`: views 13, modals 7, postmortem_view 28 lines. Plus
`README.md` (row 1).

## 7. Other test files changed

`test_postmortem_report.py` (rows 11–13), `test_postmortem_view_units.py` (rows 6, 7),
`test_postmortem_view_app.py` (F6), `test_added_list.py`, `test_plan_keep_app.py`,
`test_plan_keep_units.py`, `test_present_entries_keys.py`, `test_tray_app.py` (rows 3–5),
`test_flow_view.py` (F2), `palette_fixture.py` (row 2). No law guard edited; no test deleted; no
assertion weakened.

## 8. For the conductor

- **R-E4-B9-I8 (proposed): R3a's section builders drift from the graph.** `stage_rows`,
  `roadblock_rows`, `owner_rows`, `entry_rows`, `added_rows`, `slip_rows`, `phase_rows` take one
  `Ctx` (pm, board, cols, ax, bw, hue, cal, today, ground); the graph lists separate inputs and no
  hue, calendar or day, which the paint needs (weekend shading, the project's hue). `stage_right`
  is `(stage, shift, slips, added, rbs)` against the graph's `(stage, rbs, slips, added)`. Proposed
  as R-E4-B9-I7: the batch-end extraction updates the graph to the code; the tests now call the
  code's form. (The alternative, the code to the graph's signatures, would drop inputs the paint
  uses.)
- **Owner-visible:** the ruler's `▽` and `▼` lose their bold with `◂` (one sentence of LLR-5973.4
  names the three tones); the `P` list's title is one two-row label.
- **A-R3b-4** (a search that leaves out no task drops the part in a download) is still the owner's.
- The F2 crash is on `main` today (§2): a `9999-12-31` history line takes the FLOW view down there.

## 9. Runs

- RED as merged and the RED of each fix: `e4-integ-r3-red.txt` (pass 0's 85 failures, the F2 RED
  transcript, TC-7465 alone at 301 ms, the `main` probe, the pre-existing checks on 5af6595 and
  6c7221d).
- GREEN: `e4-integ-r3-runs.txt` (pass 2, 16 transcripts, each with `taskboard.__file__`).
- trace_check, from the worktree root:

```
$ cd /home/javierg/github/taskboard-wt/r3-integ
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/incR3a/01-requirements.md" ".dev-flow/2026-12-18-batch-02/incR3b/01-requirements.md" --base d6d9681 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR3a/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR3b/01-requirements.md
trace_check: 2 US, 112 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
exit 1
```

For the next workers:
- A layer-0 test that compares a today cell freezes the clock even when it passes `today` to the
  compile: the painter may read the clock on its own.
- Re-baselines of a shared oracle (R0a's palette) go in its loader once, by the oracle's own rule.
