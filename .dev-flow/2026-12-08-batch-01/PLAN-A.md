# Variant A — implementation plan (proposal, awaiting approval)

> Provenance: drafted by DeepSeek v4 Pro and adversarially reviewed by MiniMax-M4 (52 issues, 9 blockers, each with file:line evidence), both run through Hermes on a read-only snapshot of the repo at `2050ec4`. Claude spot-checked nine of the review's claims against the real tree (all confirmed: `critical_chain` feeds `chain {len(chain)}`; `apply_plan` writes a start only where one exists; `d` = Delete and `P` = Projects in `keymap.py`; `test_keymap.py` pins bindings == KEYMAP; `ribbon.py` is 63 lines of clock; the capture rail is a `Static`; 25 test files and 319 lines mention toasts; `test_keymap.py` has 24 tests). Test counts are from `grep` over `tests/`, not from running the suite. Nothing here is implemented. Decisions come from `VERDICT.md`.

Working read-only; every path and symbol below was read in this snapshot. Numbering is renumbered (A1–A14) because two increments were split.

## 1. Decisions and where each lands

- **P1** typed lines + engine + one key per size → `plan.py` (A9), Plan screen on `p` (A10).
- **P2** worded verb bar + `space` lists every key, clickable → A11 (+ click targets in A12).
- **P3** one-line strips, **`d` + date word**, live read-back → `strip.py` (A5, A6).
- **P4** capture pad as its own view + Loose + `y` files to the suggestion → A7 (Loose = no dump; `alt+y` in the pad).
- **P5** one view at a time → no structural change; no increment adds a permanent second pane.
- **D1** "plan finish" / "ends", never "forecast" → one helper in `models.py` + `views.py` (A2); `report.py`'s test only reads `build_report`, so it stays green.
- **D2** working days on by default, holiday list per board → A4 (after A1–A3).
- **D3** sizing ladder with `~` and source → A9, from stored spans only.
- **D4** drafts kept apart → per-board sidecar, never through `Board.load` (A10).
- **D5** rarely used views stay on digits → A11 rewords the bar only.
- **D6** Enter commits one-line edits; `y`/`n` for confirmations → A5/A6.
- **D7** per-step `solo` → A9 grammar.

## 2. Ordered increments

### Batch 1 — performance floor, plan finish (no owner ruling pending)

**A1 — Performance floor (no product change)**
- Files (2): `taskboard/app.py`, `taskboard/views.py`.
- `app.py`: `_tick` (`l.2956`) keeps the ribbon clock and the presence renewal but stops calling `_repaint_flow`; `render_view` gets a frozen tick so the flow packet cannot jump on the next key (`l.2960, 4178`); `BoardView` (`l.87`) sets `auto_links = False`, `ALLOW_SELECT = False`.
- `views.py`: bounded memo on `_strip` (`l.630`) and `_pad` (`l.1633`); `collapse_runs`/`to_text` (`l.789/857`) untouched.
- Tests: new `tests/test_perf_floor.py` (render-count probe: `_tick` calls no `render_view`; one call per key; memo bound). Changed: `tests/test_flow.py` (6 — the packet no longer drifts), `tests/test_tick_label.py` (16), `tests/test_motion.py` (13).
- Success: idle board repaint 52–122 ms/s → ~0 (measured ceiling 0.4); pointer-move cost measured and reported, not predicted.
- Risks: the flow animation stops; named in the increment's notes.
- depends_on: none.

**A2 — Plan finish as a fact (calendar-day units)**
- Files (3): `taskboard/models.py`, `taskboard/views.py`, `taskboard/app.py`.
- `models.py`: `project_end(board, project)` = latest due of open dated work, milestones included, `None` when nothing is dated; `Plan.project_end_before/after` computed inside `plan_move` from old/new dates (not from `project_over`, which is days past due).
- `views.py`: project span-row chip (`l.3664`) prints `ends <date>`; `┤` end cap and dashed run past `◆`; kanban band rule (`l.5876`) **and chain-map band** (`l.6668`) carry `ends <date>`; every new mark gets a `legend_entries` row (`l.9014`).
- `app.py`: `_cascade_toast` (`l.3871`) appends `ends A → B`.
- Tests: new `tests/test_project_finish.py` (finish = latest open due; overrun wording; `ends A → B` on a move; no "forecast/predicted"). Changed: `tests/test_gantt_board.py` (30), `tests/test_legend.py` (29), `tests/test_chainmap.py` (11), the 30 `no due` lines in 14 files.
- Success: every project row and band states its finish; a move states the new end.
- Risks: the chip he read as "due" changes meaning; the verdict page already says so.
- depends_on: none.

### Batch 2 — the calendar (highest risk; needs the owner's nod on migration)

**A3 — Date words with refusal (no arithmetic change)**
- Files (2): new `taskboard/dates.py`, `taskboard/modals.py`.
- `dates.py`: `parse_date_word` (`fri`, `+3d`, `+2w`, `jan 11`, `eom`), pure.
- `modals.py`: `TaskModal`/`ProjectModal` `_save` (`l.1369-1370`, `1466-1467`) resolve words to ISO and refuse junk in place.
- Tests: new `tests/test_dates.py`. Changed: `tests/test_edit_window.py` (14), `tests/test_modal_keys.py` (alt+t/alt+d).
- Success: no junk date reaches disk; no golden frame moves.
- depends_on: none.

**A4 — Working-day calendar and `wd` units**
- Files (4): `taskboard/dates.py`, `taskboard/models.py`, `taskboard/app.py`, `taskboard/views.py`.
- `dates.py`: `Calendar(weekend, holidays)`, `add_workdays`, `next_workday`.
- `models.py`: `settings.calendar` read helper (lenient; `settings` round-trips unknown keys); CAL-aware `plan_move`, `date_base`, `_cascade_overlap`, `link_overlap`, `link_conflicts`.
- `app.py`: `+`/`-` (`l.3842`) and cascade toasts speak `wd`; a one-time notice for boards without `settings.calendar`.
- `views.py`: chips print `wd`.
- Tests: new `tests/test_calendar.py`. Changed: `tests/test_cascade.py` (13) + `tests/test_cascade_app.py` (15), `tests/test_gantt_board.py`, `tests/test_undo_toast.py` (2), frames that assumed calendar days.
- Risks: the largest re-baseline in the plan; the default for existing boards is the owner's call (D2 says on).
- depends_on: A3.

### Batch 3 — small edits, quick add, capture, status line

**A5 — When strip on `d` + week shift on `w`/`W`**
- Files (4): new `taskboard/strip.py`, `taskboard/app.py`, `taskboard/keymap.py`, `taskboard/models.py`.
- `keymap.py`: `d` = due strip (Delete keeps the `delete` key, `l.80`); `w`/`W` = a week later/earlier (free, unshifted).
- `models.py`: `apply_plan` (`l.2228`) writes a start on a task that had none — the one-line FIXED 7 amendment, with its own test.
- `app.py`: commit through `_apply_cascade`; echo states pushes and `ends A → B` before Enter; empty Enter = unchanged, `none` clears.
- Tests: new `tests/test_when_strip.py` (one undo entry; refused in place). Changed: `tests/test_keymap.py` (24), `tests/test_app.py` (delete-by-`d` tests), `tests/test_cascade_app.py` (15), `tests/test_undo_toast.py` (2).
- depends_on: A3, A2.

**A6 — Quick add on `a`**
- Files (3): `taskboard/strip.py`, `taskboard/app.py`, `taskboard/modals.py`.
- `action_add_task` (`l.4660`) opens the strip; `⇥` falls through to `TaskModal` prefilled; trailing **date** word only (no size word: Task has no duration).
- Tests: new `tests/test_quick_add.py`. Changed: `tests/test_modal_keys.py` (`a` no longer opens the form), `tests/test_app.py` (18 `press("a")` sites), `tests/test_edit_window.py` (14).
- depends_on: A5.

**A7 — Capture without a bucket**
- Files (2): `taskboard/app.py`, `taskboard/suggest.py`.
- `suggest.py`: `options` (`l.247`) keeps `+ new project` but stops leading with it; a `LOOSE` sentinel when nothing matches.
- `app.py`: `_key`/`chosen` learn `LOOSE` (`l.1707-1734`); Loose = "no dump, the note stays in the pad"; `alt+y` files the cursor's note to its suggestion (the pad is a text field, FIXED 2), digits pick another project.
- Tests: new `tests/test_capture_loose.py`. Changed: `tests/test_suggest.py` (28), `tests/test_capture_view.py` (136).
- depends_on: none.

**A8 — One status line**
- Files (2): `taskboard/ribbon.py`, `taskboard/app.py`.
- Move outcomes and their `u undo` go to one status line under the clock; refusals and warnings stay on `notify` (severity).
- Tests: new `tests/test_status_line.py`. Changed: `tests/test_cascade_app.py` (15), `tests/test_undo_toast.py` (2), `tests/test_markup_census.py` (new sink).
- depends_on: A2, A1.

### Batch 4 — the estimate job

**A9 — Plan engine (pure)**
- Files (3): new `taskboard/plan.py`, `taskboard/models.py`, `taskboard/suggest.py`.
- `plan.py`: `parse`, `schedule`, `backward`, `what_if`, sizing ladder (similar finished **spans** → board median of dated spans → 3 wd, each marked `~` with its source), `solo`, busy intervals of chosen projects.
- `models.py`: `apply_draft` returns the created project/task ids (the undo entry is pushed by `app.py` in A10).
- `suggest.py`: the deterministic word match for "similar finished".
- Not included: `history.jsonl` phase lengths (a rate from history — FIXED 8 / rejected G-B), and dated templates (HLR-1301/1401/1501 stay closed).
- Tests: new `tests/test_plan_engine.py` (scenario S; what-if; deadline both ways; sources named; `<2 ms` parse measured, not asserted on faith).
- depends_on: A4.

**A10 — Plan view on `p`**
- Files (4): `taskboard/app.py`, `taskboard/keymap.py`, `taskboard/views.py`, `taskboard/models.py`.
- `keymap.py`: `p` = Plan; New project moves to a free key (`Q`) — an owner question; Plan is also on the capture rail and on `alt+p` in the pad.
- `models.py`: `plan_sidecar_path(board)` + read/write for the draft (never through `Board.load`).
- `views.py`: `render_gantt` (`l.3539`) over a draft `Board` of **copies**; a counted row for projects that do not fit (FIXED 5).
- `app.py`: the screen, the readout, `alt+1…9`/`alt+0` sizes, keep = one undo entry, discard = nothing left; the Plan gantt never arms a drag.
- Tests: new `tests/test_plan_view.py`. Changed: `tests/test_keymap.py`, `tests/test_app.py` (`p` = New project), `tests/test_readme.py` (11).
- depends_on: A9, A2, A1.

**A11 — Worded verb-first bar + `space` = All keys**
- Files (3 source + README): `taskboard/keymap.py`, `taskboard/modals.py`, `taskboard/app.py`, `README.md`.
- One `space` row whose action dispatches (setup keeps its toggle); words-before-keys and universals-last stay; a rank makes view digits shed words first; `n` and `p` join the bar (reopens batch-12, amended deliberately).
- `modals.py`: the grouped list generated from `KEYMAP`, clickable, added to the modal inventory.
- Tests: new `tests/test_whichkey.py`. Changed: `tests/test_keymap.py` (24), `tests/test_colour_budget_app.py` (18, `KEYBAR_BASE` byte pins), `tests/test_readme.py` (11), `tests/test_modal_keys.py`.
- Success: measured with `fit_bar` after the change, not predicted.
- depends_on: A5, A10.

### Batch 5 — mouse

**A12 — Mouse I: select and open**
- Files (2): `taskboard/views.py`, `taskboard/app.py`.
- The renderer returns geometry (it already returns `ax`, `groups`); `app.py` builds the hit map from `_line_map` (`l.4174`) and handles click / double click / wheel; bar items are click targets built from `KEYMAP` only (S-1). No `style.meta` on board spans, no `[@click]` inside `views.py`.
- Tests: new `tests/test_mouse_select.py`. Changed: `tests/test_span_economy.py` (10), `tests/test_markup_census.py` (6), `tests/test_cells.py` (12).
- depends_on: A1, A11.

**A13 — Mouse II: menu, hover, chips**
- Files (3): `taskboard/app.py`, `taskboard/modals.py`, `taskboard/views.py`.
- Context menu = A11's "this task" group, also on `↵` (herdr eats right click); hover echo on the status line; chips and `CalendarModal` days clickable.
- Tests: new `tests/test_mouse_menu.py`.
- depends_on: A12, A11, A8.

**A14 — Mouse III: drag**
- Files (2): `taskboard/views.py`, `taskboard/app.py`.
- Geometry returned, never stored in the renderer; preview through pure `plan_move`, commit through `_apply_cascade` / `set_task_phase`; esc cancels; the outcome survives the `Selected` that follows a drop.
- Tests: new `tests/test_mouse_drag.py` (exact days for the axis, linked tasks follow, one undo entry, both prototype defects as regressions).
- depends_on: A12, A5, A2, A8.

## 3. Dev-flow batches

1. A1, A2 — performance floor, plan finish (both ruling-free, both answer his first two complaints).
2. A3, A4 — date words, then the calendar (owner confirms the migration).
3. A5, A6, A7, A8 — strips, quick add, capture, status line.
4. A9, A10, A11 — engine, Plan view, worded bar.
5. A12, A13, A14 — mouse.

## 4. Do not port from the prototype

Unchanged from the draft, plus: no built-in national holiday table; no `history.jsonl`-derived sizes; no dated templates; no `[@click]` or span meta inside `views.py`; no geometry or drag state stored in a renderer; no clock retirement.

## 5. Phase 2 readiness for C

- Split gantt-over-kanban → A12's hit map is built in `app.py` from geometry, not from gantt-only spans.
- Project rail → `project_end` is a `models.py` fact.
- Inspector → A5/A6's strip opens over a task id.
- Inbox tray → A7's Loose leaves notes in the capture store, which is what a tray renders.
- `:` command line → A11's list and A5's echo are separable from their bindings.

## 6. Open questions for the owner

- Working-day default for boards without `settings.calendar` (flip or keep calendar days until set).
- The Plan key: `p` for Plan and New project on `Q`, or another free key.
  - **Answered 2026-12-17 by the owner:** «p para Plan, nuevo proyecto en Q».
- Keyboard layout: confirm `w`/`W` and `d` are unshifted on his layout (they are on US and latam).
- Is a national holiday default wanted, or only a per-board list?
- The sizing ladder from **stored spans** of his own finished tasks — does that satisfy his standard (FIXED 8), or does he want it behind an option card?
- A bare `y` in capture needs a notes-rail focus; `alt+y` in the pad is the shipped form unless he says otherwise.


---

## Appendix — the review's issue table (against the first draft)

| # | Inc | Sev | Problem | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | A1 | blocker | "per project" contradicts "keeping the list-of-ids return shape": `critical_chain` returns one whole-board list and is consumed as a set at four render sites; the gantt header prints `chain {len(chain)}` | `models.py:1596-1642`; `views.py:3595, 3618, 6454, 7634, 7920` | Split: linear-time longest-by-**count** DP in A1 (pure perf, no golden re-baseline); day-weighted/per-project is a separate ruled product change after the calendar |
| 2 | A1 | major | Retiring the two city clocks is unrequested scope creep **and** leaves a dead key + modal: only `ribbon.py` is in the file list | `ribbon.py:57-59`; `keymap.py:153` (`c` Clocks); `modals.py:2394`; `models.py:1205-1218`; `app.py:3000`; tests `test_cities.py` (14), `test_modal_keys.py:204,274,407`, `test_colour_budget_app.py:524-535`, `test_palette_ration.py:313`, `test_details_grid.py:98`, `test_markup_census.py:74` | Drop it. The 1 Hz ribbon `update()` is not the 52–122 ms/s board repaint (`app.py:2956-2967`) |
| 3 | A1 | major | Chain test impact under-counted: only 3 of 6 pinned files listed | `tests/test_dependencies.py:159-274` (3 chain tests, `"chain 3"` header, `CRITICAL_REACH` marks); `test_chainmap.py:94`; `test_colour_budget.py:139`; `test_gantt_board.py:791` | Price all six; keep the count-based result so most stay green |
| 4 | A1 | major | Stopping the tick repaint without freezing the `tick` input makes the flow packet jump on the next key press | `app.py:2960` (`_tick_n += 1`), `4178` and `2982` pass `tick=self._tick_n`; `views.py:2200` | Pass a frozen tick to `render_view`; keep `_tick_n % 30` presence renewal (`app.py:2961`) |
| 5 | A1 | minor | "~30 lines referencing `_tick`" is wrong (5 lines, 4 files); the real population is `tick=`/`render_view` (147 lines, 29 files) | search `tests/` | Re-price; state it as a render-count probe, not a line count |
| 6 | A1 | minor | Unmeasured claims: "hover 7–59 ms → ~3 ms" (no measured ceiling in BRIEF §3), "510 ms → <5 ms", and "the 36-task fan-in fixture" does not exist | `BRIEF.md:63-69`; no 36-task fixture in `tests/` (only `test_chainmap.py:94`, `test_template_save.py:47`) | Report measured baselines only; write the fixture as a new test |
| 7 | A1 | minor | Memo on `_strip`/`_pad` has no bound; `_pad` also calls unmemoized `vis` | `views.py:630, 1633, 84` | Bounded LRU; measure before/after |
| 8 | A2 | major | File count wrong and hides a gap: "Files (3 + 1 new)" lists 3; "units print wd" needs `views.py` + `app.py`, neither listed | `views.py:2591, 3664`; `app.py:3842, 3896-3933` | Split words from calendar; add the files that print units |
| 9 | A2 | major | Flipping the default to working days is the **riskiest** increment and sits in "Batch 1 — lowest risk"; its migration for boards without `settings.calendar` is the plan's own open question | plan §6; `VERDICT.md` D2; cascade tests `test_cascade.py` 13 + `test_cascade_app.py` 15; "no due" 30 lines in 14 files | Move out of batch 1; ship with a one-time notice (`RENUMBER_NOTICE_KEY` precedent, `app.py:75`) |
| 10 | A2 | major | The calendar must also convert the day-counting measures, not just `plan_move` | `models.py:2104-2111` (`_cascade_overlap`), `2043` (`link_overlap`), `2047` (`link_conflicts`) | Price the overlap measures explicitly |
| 11 | A2 | minor | `mexico_holidays` is a built-in national table; D2 asks for a per-board list | `VERDICT.md` D2 | `Calendar` reads `settings.calendar`; a national default is an owner question |
| 12 | A2 | minor | Cited line does not exist | `tests/test_edit_window.py` has 483 lines; plan cites l.848 | Drop the citation |
| 13 | A3 | major | "ends A → B" is said to use `project_over_before/project_over`, which hold **days past due**, not end dates; and the toast runs after `apply_plan` | `models.py:2069-2070, 2205-2217`; `app.py:3882-3883, 3931, 3958-3969` | Add `Plan.project_end_before/after` inside `plan_move` |
| 14 | A3 | major | Coverage: finish added to gantt row + kanban band only; the chain map (one of his four views) gets nothing — exactly verifier defect 5 | `views.py:6668` (chain-map band), `5876` (kanban band seat); `variant_a_build.json` defect 5; `SYNTHESIS.md` core #1 "in every view" | Add the chain-map band in the same increment |
| 15 | A3 | major | New drawn marks (`┤` cap, dashed run) need a `legend_entries` row and a `drawn` mark, or the legend law fails | `views.py:9014`; `tests/test_legend.py` (29 tests) | Add the entries; price `test_legend.py` |
| 16 | A3 | minor | "latest due of open, **non-milestone** tasks" drops committed milestone dates; nothing said for undated open work (today "no due") | `views.py:2598` | Include milestones; keep "no due" when nothing is dated |
| 17 | A3 | minor | "spare/over is in working days" ties A3 to A2's unresolved default; the finish date itself does not | plan A3 `depends_on` | Ship A3 in calendar days; units follow the calendar |
| 18 | A4 | blocker | "apply_plan may now write a start on a task that had none" is a `models.py` change and `models.py` is not in the list → 5 files, over the cap | `models.py:2221-2231` (`if t.start_date is not None and s`) | Put `models.py` in A4 and drop `modals.py` (the strip is not a modal) |
| 19 | A4 | major | The verdict's P3 is "`d` + date word"; the plan ships `.` and keeps `d`=Delete, contradicting its own §1 | `VERDICT.md` P3; `keymap.py:80` (`d,delete`) | `d` = due strip; Delete keeps the `delete` key |
| 20 | A4 | major | `<`/`>` need shift on US **and** latam while `w`/`W` are free | devflow free-key census (r w y; D E G J K Q U V W Y Z); `judge-surgery.json` fixes | Use `w`/`W` |
| 21 | A5 | major | "trailing date/**size** word" needs a duration field that does not exist and a size concept that arrives in A8 | `models.py:958-996` (Task has start/due only) | Date word only; no size word |
| 22 | A5 | minor | Test impact: `a` is pressed at 31 sites in 7 files, and `test_modal_keys.py:369-378` asserts `a` opens `TaskModal`; "~35 functions" overstates `test_app.py` (18 sites) | search `tests/` | Price `test_modal_keys.py` |
| 23 | A6 | blocker | There is no notes-list focus: `CaptureView` is one screen with a pad `TextArea`, so `y` is text (FIXED 2), and `tab` is already `board` | `app.py:1563-1581` | Bind `alt+y` in the pad; a bare `y` needs a rail focus, which is its own increment |
| 24 | A6 | major | "Inbox/Loose target" is undefined: `dump_note` requires exactly one of project/new-name and there is no Inbox project; creating one re-creates the bucket | `inbox.py:835-841` | Loose = "no dump, the note stays in the pad" → no `inbox.py` change |
| 25 | A6 | major | `+ new project` must stay reachable (`alt+n`) while not leading; a Loose option needs its own identity because `chosen()` falls back to `opts[0]` and `_key(None)` is the new-project sentinel | `suggest.py:247-256`; `app.py:1707-1734, 1576` | New sentinel + `_key` branch; keep `NEW_PROJECT` in the list |
| 26 | A6 | minor | Trailing date word in capture is scope creep; "~15–25 of 177" — the file has 112 test functions | `tests/test_inbox_store.py` | Drop the word parse; correct the count |
| 27 | A7 | major | "notify → status line" priced as ~10 ribbon tests; "toast" appears on 303 lines in 25 files | `test_cascade_app.py` (47), `test_markup_sites.py` (28), `test_undo_toast.py` (15), `test_report_export_app.py` (24) | Move only the move outcome + undo; keep refusals/warnings on `notify` (severity) |
| 28 | A7 | minor | `views.py` listed for a no-op | plan A7 | Drop it |
| 29 | A8 | blocker | "`apply_draft` = one undo entry" cannot be built in `models.py`: undo entries are pushed and dispatched in `app.py`, which is not in the list | `app.py:3959, 3184, 4061-4125` | `apply_draft` returns ids; `app.py` pushes the entry (A9) |
| 30 | A8 | major | `TemplateTask.days` + "dated template insert" reopens HLR-1301/1401/1501 ("NO dates"), which must be renegotiated with the owner by id — unmentioned | `models.py:2440-2511`; devflow §8 | Drop from A8 |
| 31 | A8 | major | The ladder's first rung is said to read `history.jsonl` phase-entry lengths — a rate from history, the thing FIXED 8 and the rejected variant G-B forbid without an explicit yes | `history.py:1-45`; `BRIEF.md` FIXED 8; devflow §6.1 | Use stored start/due spans of finished tasks + median of dated spans; history behind an owner decision |
| 32 | A8 | minor | "<2 ms per keystroke parse" unmeasured (prototype measured a 21.6 ms reread) | `variant_a_build.json` measured[] | State as a target with a measurement test |
| 33 | A9 | blocker | `p` is re-pointed without `keymap.py` in the list | `keymap.py:52, 150`; `tests/test_keymap.py:39-44` | Add `keymap.py`; drop `inbox.py` |
| 34 | A9 | blocker | "New project moves to `P`/Do": `P` is already `manage_projects` and no "Do" surface exists | `keymap.py:151`; search `WhichKey|Do` = 0 hits in `taskboard/` | Free key (e.g. `Q`) + owner question |
| 35 | A9 | major | The draft store drops unknown keys and is global, not per board | `inbox.py:400-402, 462-465` | Per-board sidecar written from `models.py` |
| 36 | A9 | major | Verifier defects 5–6 not carried: Plan gantt must count projects it cannot draw (FIXED 5) | `variant_a_build.json` defects 5, 6 | Counted fold row in the Plan gantt |
| 37 | A9 | minor | New modals must join the inventory law | `tests/test_modal_keys.py:328-338` | Keep the readout in the Plan screen; no new modal |
| 38 | A10 | blocker | "app.py: bind `space`" breaks the seat law (bindings must equal KEYMAP) | `tests/test_keymap.py:39-44` | `space` is one KEYMAP row; `app.py` only adds the action method |
| 39 | A10 | blocker | A second `space` row breaks unique `keys`/`show` | `tests/test_keymap.py:116-119`; `keymap.py:196` | One row whose action dispatches on view |
| 40 | A10 | major | "New degradation order" reverses pinned behaviour laws and the byte-exact bar strings; none of those files are listed, and "~90 of 144" is wrong (24 test functions) | `tests/test_keymap.py:139-151, 154-165, 191-248`; `tests/test_colour_budget_app.py:467-521` (`KEYBAR_BASE`) | Keep words-before-keys and universals-last; add a rank so view digits shed words first; amend the laws with a ledger note |
| 41 | A10 | major | Putting `p` on the bar reopens batch-12 and the palette-only test | `tests/test_keymap.py:66-80` | Say so; amend deliberately |
| 42 | A10 | minor | "16 verb words at 160 cols, 9 at 118" unmeasured against the real seat plus the new keys | `keymap.py:324-339` | Measure with `fit_bar` after the change |
| 43 | A11 | major | `check_action` lives in `app.py`, not `keymap.py` | `app.py:2387`; `modals.py:1145` | Assign the change to `app.py` |
| 44 | A11 | major | Per-task `style.meta` on board spans fights span economy and A1's floor: `Style.__hash__` includes `_meta`, so segments never merge | `tests/test_span_economy.py:1-19` | No meta on board spans; hit map from `_line_map` + the geometry `_gantt_frame` already returns |
| 45 | A11 | major | `[@click=…]` cannot work in the board renderer (rich `Text.from_markup`, census-exempt) and S-1 forbids click targets built from user text | `views.py:857-870`; `tests/test_markup_census.py:23-25` | Click targets only in the key bar and app rows |
| 46 | A12 | blocker | "ribbon.py: chips (filter, focus, 'u undo') clickable" — `ribbon.py` is 63 lines and draws only the clock | `ribbon.py:33-63` | Chips live in `views.py`/the A7 status line |
| 47 | A13 | major | "views.py: keep geometry after render; drag state as a render input" puts state in the renderer, against the owner's purity rule | owner's rules; `views.py:3539-3555` (returns `Text`) | Renderer returns geometry; `app.py` holds drag state |
| 48 | A13 | major | The outcome-lost defect needs a named fix, not only a regression test | `variant_a_build.json` defect 2 | Suppress `say_selection` for the `Selected` that follows `Moved`/`PhaseMoved` |
| 49 | order | major | A1's chain and A2's calendar re-baseline the same frames; A3 depends on A2's unresolved default, so "Batch 1" cannot ship as a unit | plan §3, A3 `depends_on` | Batch 1 = perf floor + plan finish (both ruling-free) |
| 50 | batch 1 | major | The first batch is not the lowest-risk/highest-value start: it contains the riskiest increment and an open owner question | plan §3 vs §6 | Reorder (see corrected plan) |
| 51 | coverage | minor | P1's "sizes with one key" is never bound | `VERDICT.md` P1 | Bind `alt+1…9`/`alt+0` in the Plan screen |
| 52 | §5 | minor | "capture store must expose an unsorted-task list" — the store holds notes, not tasks | `inbox.py:1-18` | Reword |

## Added by the owner on 2026-12-17: project stages, the entry log, and the plan merged

- **Stages.** Each project has stages: date ranges in which a series of tasks completes, with a
  state and a colour. Each task belongs to a stage. In the app they are called "etapas", so they
  never clash with the kanban's phase columns.
- **The entry log.** Entries are dated records attached to a stage:
  - a **roadblock** colours the stage while it is open, and has an owner and a next follow-up date;
  - an **informative note** is kept for the retrospective;
  - a **task** is created inside the stage.
- **Stakeholders** (people with email and description) attach to tasks or entries. They are not an
  entry kind.
- **The view.** It sits under the gantt, or beside it, on the same axis, with today as the pivot:
  backward to when problems started, forward to stage ends and milestones. It works per project,
  through the tag lens, or for every board.
- **Merged with A9/A10** (the Plan view). The plan estimates the stages.
- **Next after that:** templates grouped by stage per project type, and a retrospective of a
  finished project's log to improve the next estimate.
- **Brief:** `prototypes/stages/BRIEF.md`. A prototype round comes first.

### Verdict of the stages round (2026-12-17, `prototypes/stages/round.html`)

- **Variant A**, the log under the gantt: stages with their tasks; under them, on the same axis, the
  log band, the open roadblocks with their follow-up, and the AHEAD line.
- **The entry line on `E` as shown, with cues.** The owner, verbatim: «Si a la linea de entrada pero
  con queues para poder llenarla o dejar espacios sin llenar (no siempre se tiene toda la
  información)».
  - The conductor reads "queues" as **cues**: the line shows what each field takes, and any field
    may stay empty. To confirm at E0.
- **Follow-up** shows in the view and as a notice at start.
- **Colour:** the whole stage is drawn red while a roadblock is open.
- **Build together with the Plan** (A9/A10).
- **New, verbatim:** «En el report (binding R) valdría la pena tener keys para mostrar y ocultar los
  entries».

## Added by the owner on 2026-12-17: project postmortem metrics, as batch 9 (after the Plan)

The owner, verbatim: «también podrías perfilar un compilado de métricas al final de cada proyecto,
cada acción cuenta así cada postmortem tiene datos para revisarse.» His choice: «Todo junto en un
lote 9». The extended action log and the report go in one batch, after batch 8 (the Plan). Until
then, `history.jsonl` keeps recording phase moves only.

- **Every action is logged.** `history.jsonl` grows beyond phase moves:
  - date changes;
  - blocked on and off;
  - log entries and their follow-ups;
  - reassignments (project, stage, board);
  - stage changes.
- **When a project closes, a metrics compilation is built (screen + HTML):**
  - planned against actual, per stage;
  - roadblocks: count, days open, days without follow-up, by owner;
  - entries by kind over time;
  - tasks added after the start (the unforeseen);
  - date slips (how many times, how many days);
  - phase lead times.
- **It feeds the Plan's sizing ladder:** the sizes come from finished stages.

## Verdict of the plan and tray round (2026-12-18, `prototypes/plan/round.html`)

- **Plan:** variant A, lines and gantt. The `~` source as shown.
- **Deadline:** the plan is laid back from the date. If it does not fit, it is planned from today
  and says how many working days are missing.
- **Tray:** A, a panel on the right, on key `y`. A toast is one line on the clock row.
- **Build:** batch 8 (`.dev-flow/2026-12-18-batch-01/COMMISSION.md`). P0 is the tray, which
  replaces batch 7's start-notice toast. P1 is the engine. P2 is the view.
- **Owner's note** on misaligned captures: E5 must show real-terminal captures next to the SVG ones.
