# E5 review: batch 9, R2 + R3a + R3b (the postmortem engine, the view on `r`, the H section and «Closed projects») and the FLOW view fix

**Verdict: OK to advance.** 0 BLOCKER · 0 MAJOR · 6 MINOR (E5-B9-6 … E5-B9-11). The six go to the
backlog under the stage rule. Two of them are pre-existing on `main` 6c7221d and are listed because
this diff opens a new door to them or fixes their sibling.

Each claim of safety below has a run pasted with it. What was not run is listed at the end.

**Reviewer:** E5, one pass, code and security together (`roles/reviewer.md`, E5 part).

**Scope read:**
- The whole diff: `git diff 3783606..HEAD -- taskboard` on `e5/review-r23` (98a76d0), 10 files:
  - `postmortem.py` (new, 763 lines) and `plan.py` (`stage_days`);
  - `postmortem_view.py` (new, 1,191 lines), `app.py`, `keymap.py` and `modals.py`;
  - `report_html.py`, `report_workspace.py` (CSS and JS) and `__main__.py`;
  - `views.py` (`_flow_heatmap`).
- Code outside the diff that the change calls:
  - `history._norm_kind`, `_read_file` and `read` (what R2 may assume of a record);
  - `entries.project_entries` and `_field`/`_opt` (owner, parent and stage coercion);
  - `Project.from_dict` (colour and status);
  - `report._e`, `embed_json`, `views._plain_line`, `_stage_cut`, `strip_controls` and `plan_view._piece`/`_pad`;
  - `App.check_action`, `palette_run`, `SeatCommands`, `_tick`, `_write_report`, `action_report_export` and `_board_wide_refusal`;
  - `views._flow_intervals` and `render_flow`.

**Requirements read:**
- `COMMISSION.md`, `00-e5-rulings.md`, `evidence/postmortem-round-verdict.json`;
- R2 §3 and §4 in full;
- R3a §3, §4.1–4.4 and §4.8–4.14;
- R3b §3 and §4.2–4.5;
- `incR3a/e3-corrections.md` (its addenda);
- `evidence/e4-integ-r2.md` and `e4-integ-r3.md`, including its TIMING lines.

**How the probes ran:**
- Location: `/tmp/e5r23probe/p1..p7*.py` and `pilot/test_probe_pm.py`, run with:
  - `HOME=$(mktemp -d)`, `PYTHONDONTWRITEBYTECODE=1`, Python 3.14.10 and the project's venv;
  - the worktree on `sys.path`;
  - the shipped test helpers (`tests/postmortem_fixture.py`, `postmortem_view_fixture.py`) imported, never edited.
- The `main` comparison ran on `git archive 6c7221d taskboard` extracted to `/tmp/e5r23probe/main`.
- No probe touched `~/.taskboard`, the clipboard or another worktree, and no git command that changes
  state was run.
- `git status --short --ignored` in the worktree is empty after the probes.

---

## Findings

### E5-B9-6: MINOR · impl · R3b. The H section's phase bars name «Backlog» by its text, so a renamed first phase skews every bar and loses its note

- **Where:** `report_html.py:492` (`top` leaves out the row whose phase is `"Backlog"`) and `:503`
  (the note `Backlog: the tasks the plan made wait…` only when `rows[0].phase == "Backlog"`).
- **What:**
  - R3a's rule, which the view keeps, works by position, not by name (`postmortem_view.phase_rows`, LLR-5980.2):
    - the scale's `top` is the largest p90 of every row but the first;
    - the note sits on the board's first phase.
  - The report hard-codes the default phase name instead (`models.DEFAULT_PHASES[0]`).
  - On a board whose first phase is renamed, the first phase's long wait sets the scale for every
    other bar, and the note is gone. `PhaseEditor` supports renaming, and the owner works
    Spanish-first, so «Pendiente» or «Por hacer» are likely names.
  - The opposite case also breaks: a phase named «Backlog» that is not first is dropped from the
    scale.
- **Evidence** (executed, `p6_backlog.py`): R2's fixture, Acme's project report, with the first
  phase as stored and then with it renamed in the board and the history lines. The bars are given
  as `p90 width % / median width %`:
  ```
  first phase 'Backlog':   ['Backlog:100/60', 'Doing:73/47', 'Revisión:33/27', 'Done:0/0', 'lead time:100/53']  first-phase note=True
  first phase 'Pendiente': ['Pendiente:100/17', 'Doing:20/13', 'Revisión:9/7', 'Done:0/0', 'lead time:28/15']    first-phase note=False
  ```
- **Why MINOR:**
  - Every number in the bars' text and the tables is unchanged; only the bar widths and one note
    are wrong.
  - The board's default phases are named `Backlog`, so this does not show until a board renames
    its first phase.
- **Test-case mark (card rule 4):**
  - LLR-5985.4 promises «then the owners' bars, the entries per week and the phase bars with the
    lead row».
  - Its five rows (`02-test-cases-R3b.md:69-73`) cover the four tables only, and are all marked
    `full`.
  - The bars clause has no case, so the LLR is `partial`.
- **Proposed fix (test first):**
  - Read the board's phases as the view does: `phases = list(board.phases)`.
  - `top` over `allp[1:] or allp`, the same expression as `phase_rows`.
  - The note when `pm.phases.rows and pm.phases.rows[0].phase == phases[0]`, with the phase's plain
    line in place of the word «Backlog».
  - **RED test:** the fixture with `Backlog` renamed to `Pendiente` gives Doing's p90 width 73 %
    and the note present, equal to the unrenamed run.

### E5-B9-7: MINOR · impl · R3a. The date-change recompile has no guard, so a compilation that raises at midnight ends the app

- **Where:**
  - `postmortem_view.py:1119-1124` (`on_date_change` → `_compile` → `compile_for`) and `:1100-1107`;
  - called from `app.py:4357-4360` inside `_tick`, a timer callback.
- **What:**
  - Opening the postmortem catches any exception from the compilation and refuses with
    `copy.refuse_failed` (`app.py:7705-7708`, LLR-5970.7).
  - The same compilation, run again by `_tick` when the date changes (LLR-5983.3), is not
    guarded.
  - An exception there leaves `_tick`, and Textual ends the app on an unhandled exception in a
    timer.
  - The defence is asymmetric: the failure the open path turns into a notice becomes a crash
    hours later.
- **Evidence** (executed, `pilot/test_probe_pm.py::test_date_change_compile_raises`, built with
  the shipped pilot helpers):
  1. Initech's postmortem is open.
  2. `postmortem_view.compile_postmortem` is patched to raise, as TC-7406 patches it for the
     open path.
  3. `_last_render_date` is moved back one day and `_tick()` is called.

  The run printed:
  ```
  PROBE date change with a raising compile: _tick raised ValueError compile failed
  ```
- **Why MINOR:**
  - R2 is total over every board and every reader output its tests throw at it (LLR-5941.3), so no
    input is known that raises.
  - The board is saved on each change, so nothing is lost.
- **Proposed fix (test first):**
  - In `PostmortemView.on_date_change`, wrap `_compile` as `open_postmortem` does.
  - On an exception, keep the held compilation and `self.today` and show `copy.refuse_failed` once
    (warning, `markup=False`), then repaint.
  - **RED test:** this probe, as a pilot node: `_tick` returns, the postmortem stays on top, and
    one notice is shown.

### E5-B9-8: MINOR · design-gap · R3a (R1, R2). Opening costs a read and a compile of the whole board's history, on the UI thread, and the history has no bound but the reader's 64 MiB

- **Where:** `app.open_postmortem` (`app.py:7705-7708`) → `postmortem_view.compile_for`
  (`postmortem_view.py:1005-1011`), synchronous; the same on `_tick` and on `H`.
- **What:**
  - Every `r` runs two steps over every line of `history.jsonl`, every project's included:
    - `history.read(…, every_kind=True)`, which never serves from `MEMO`;
    - a full pass of `read_records`.
  - R1 now logs every action, and nothing rotates or trims the file. R1's reader caps the read at
    64 MiB, about 580k records, so the open time grows with the board's age, not with the
    project's size.
  - The bound case passes. HLR-5942's note left the choice of a worker to R3, and R3 compiles
    inline; no ruling records that choice.
- **Evidence** (executed, `p1_perf.py`): R2's load board (`build_load`) on this machine, best of 5
  runs:
  ```
  file bytes 5470000 records 50000
  reader every_kind  0.243 s
  compile            0.130 s
  H project extract  0.486 s
  x5 file MB 27.4 records 250000 skipped 0
  x5 reader          1.249 s
  x5 compile         0.631 s
  ```
  - At 50k records, E4's TC-7464 opens in 655 ms against the 1 s bound (`e4-integ-r3-runs.txt:136`),
    a margin of 35 % on Linux.
  - At 5× the records, still a third of the reader's cap, the read and the compile alone take
    1.9 s before the first paint.
  - The windows-latest TIMING of TC-7464 has not run yet.
    - `02-test-cases-R3a.md:308` marks LLR-5983.1/2 `full`, but its state is `planned` until the
      CI runs (A-R3a-1).
    - A Windows runner 1.5× slower than this machine would pass 1 s.
- **Why MINOR:** the requirement's bound case holds on Linux. The growth past it is a design
  choice nobody recorded, not a defect today.
- **Proposed fix:** for the conductor, to rule on.
  - (a) Compile in a Textual worker. The screen opens at once with a «compiling…» row, and the
    refusal paths stay as they are.
  - (b) Or record the accepted growth as a ruling, with a trim or rotation of `history.jsonl` in
    the backlog.
  - Either way, read TC-7464's windows-latest TIMING before the merge (A-R3a-1).

### E5-B9-9: MINOR · impl · views (pre-existing, the sibling of R-E4-B9-16). A history line with a UTC offset beside a naive one still crashes the FLOW view

- **Where:**
  - `views.py:6188` (`recs.sort(key=lambda r: _flow_parse_at(r["at"]))`);
  - `_flow_parse_at` (`:6153-6158`) returns aware and naive datetimes alike;
  - the legacy reader (`history._legacy_ok`) accepts any `at` string.
- **What:**
  - E4 fixed `_flow_heatmap` for a `9999-12-31` line. The fix is right: it walks only the window's
    days, the same buckets, with no overflow.
  - The same view still sorts a task's records by a mix of aware and naive datetimes, and Python
    raises `TypeError` on that comparison. `render_flow` runs in the app's render, so view 7 ends
    the app.
  - R1's every-kind reader rejects an offset (`_norm_kind`); the legacy reader the FLOW view uses
    does not.
- **Evidence** (executed, `p3_flow.py`, the same board and lines on this tree and on `main`):
  ```
  e5/review-r23:  edge 9999 -> rendered 0.001s      aware+naive -> TypeError can't compare offset-naive and offset-aware datetimes
  main 6c7221d:   edge 9999 -> OverflowError ...     aware+naive -> TypeError can't compare offset-naive and offset-aware datetimes
  ```
- **Why MINOR:** it is pre-existing, and R1's writer always writes naive moments, so only a
  hand-edited or foreign line triggers it.
- **Proposed fix (test first):**
  - `_flow_parse_at` returns None for a datetime with `tzinfo`, R1's rule (LLR-5922.x).
  - **RED test:** the probe's two lines render the FLOW view, and the offset line is dropped.

### E5-B9-10: MINOR · impl · R3a/R3b (pre-existing). A lone surrogate in a board string makes the report write raise `UnicodeEncodeError`, which `_write_report` does not catch; the postmortem's `H` is a new door to it

- **Where:**
  - `report_html.write_reports` (`path.write_text(…, encoding="utf-8")`);
  - `app._write_report` catches `OSError` only (`app.py:4542-4547`);
  - `__main__.run_report` likewise.
- **What:**
  - `Board.load` keeps a JSON-escaped lone surrogate (`"\ud800"`), because `strip_controls` keeps
    every code point ≥ 0xA0.
  - `embed_json(ensure_ascii=False)` carries it into the page, and the UTF-8 write raises
    `UnicodeEncodeError`.
  - The error is a `ValueError`, not an `OSError`, so it escapes the shared toast. The action
    raises, and Textual ends the app.
  - R3a's `H` on the postmortem (LLR-5982.5) is a new path to this write.
- **Evidence** (executed, `p7_surrogate.py`, a project named `X\ud800Y`, a project report written):
  ```
  e5/review-r23:  loaded name: 'X\ud800Y'   NOT OSError -> escapes _write_report: UnicodeEncodeError
  main 6c7221d:   loaded name: 'X\ud800Y'   NOT OSError -> escapes _write_report: UnicodeEncodeError
  ```
- **Why MINOR:** it is pre-existing, and it needs a hand-written escape in `board.json`.
- **Proposed fix (test first):** one change at the source, not per surface. Either catch
  `(OSError, UnicodeError)` in `_write_report` and `run_report` with the same notice, or replace
  lone surrogates in `views._plain_line` and in `embed_json` (`errors="replace"` semantics).
  - **RED test:** the probe's board through `H` on the postmortem shows `Report not (fully)
    written: …`, and the app stays up.

### E5-B9-11: MINOR · impl · R2/R3a. Simplicity: dead code, unused parameters and a duplicated helper

- **Where and what:**
  - `postmortem.py:438`: `stage_section(project, …, today, …)` never reads `project` or `today`.
    - `:465` `count = wd.through` and `:474` `upto = end` are aliases used once.
  - `postmortem.py:601-605`: `fields[kind] is not None` is always true, because every value of
    `fields` is a string.
  - `postmortem_view.py:187-189`: `_lit` is a copy of `plan_view._lit` (`plan_view.py:192-194`),
    which the module already imports from (`_pad`, `_piece`, `_st`).
  - `postmortem_view.py:339`: `Ctx.today` is set and never read by a painter.
- **Evidence:** read; the grep for `x.today` in `postmortem_view.py` is empty.
- **Proposed fix:**
  - Drop the two parameters, the two aliases and the dead test.
  - Import `_lit` from `plan_view`.
  - Drop `Ctx.today`, or read it where `today` is passed beside the `Ctx`.
  - No behaviour change; the R2 and R3a suites stay green.

---

## Checked and clean (with the run)

- **HTML export: no injection from names.**
  - **Run** (`p2_html.py`):
    - 14 payloads (`<img onerror>`, `</script><script>`, `"><svg onload>`, `javascript:` href,
      `<!--`, `]]>`, `</style>`, `${…}`, `$&$'$\``, U+2028/9, `<textarea>`, a quoted
      `style=` break, `{name}`, `&amp;lt;`);
    - they were placed in the project, a second closed project, stage, task title, task notes,
      roadblock and follow-up text, owner handle, phase names, tag, a holiday code and the board
      name;
    - the board went through `Board.load`, the history through `history.append_records`, and the
      report through `report_html.extract` → `write_reports`, for a project report and for the
      all-projects report.
  - **Result:**
    - shell outside the data element: 0 payload ids;
    - data element: 0 raw `<`, `>` or `&`, and the inline JS holds no payload;
    - the parsed part: only the constant tags (`div span table thead tbody tr th td h2 h3 p svg
      text rect line circle path`), 0 `on*`/`href`/`src` attributes, 0 comments;
    - every painted payload appears as text.
  - `hue` and `fill` come from `HEX` keys only (`Project.from_dict` normalises the colour).
  - The JS sets the part with `innerHTML` from server-built HTML whose every board string passes
    through `esc(_plain_line(…))`.
- **«Download this view»** (read, not run: no browser here):
  - `keepPostmortem` keeps the project part only when four things hold: the postmortem and notes
    sections are on, `activeKinds` is `projects` alone, the project is in `view.p`, and every task
    of the project passes `keeps`;
  - for a closed part it keeps the rows `view.p` keeps, and `reduce` adds only those rows'
    projects and boards;
  - the projects' entries carry no task text: `momentum` is `Nd in phase`, and `worst` is an int.
  - This matches LLR-5987.3. The browser nodes (21) run on CI only.
- **The view paints stored text as text:**
  - every painter builds `Text` from `Text.assemble` pieces, and each `Static` is `markup=False`;
  - every stored string goes through `_stage_cut` → `_plain_line`;
  - every notice is `markup=False`;
  - the picker's chip is a `Text` append.
- **Key handling:**
  - `r` over the `?` help modal opens nothing (`pilot/…::test_r_behind_help_modal`:
    `['Screen', 'HelpModal'] -> ['Screen', 'HelpModal']`).
  - The postmortem's own keys are screen bindings, so `App.check_action` cannot hold them. Its
    clause holds every seat action but `quit`/`command_palette`, and the `when strip`, `tray` and
    `tag_lens` clauses come earlier with the same answer.
  - The P list refuses in a lens (`action_manage_projects`), so `open_postmortem(from_list=True)`
    cannot run behind a lens.
- **R2 against its requirements:** each LLR's rule was read against the code. The record fields R2
  reads by key are guaranteed by `_norm_kind`, and every working-day index stays inside the reach
  window. `plan.stage_days` is a line-for-line extraction of the old loop.
- **R3b's cost:** I ran the two tests (`-k "7488 or 7489"`):
  `TC-7488 H project extract 515.5 ms (bound 1000)` and `TC-7489 added cost of 20 projects
  1003.7 ms (bound 5000)`. These TIMING lines are missing from E4's evidence.
- **The FLOW fix** (`views.py:6229-6254`): clamping to the window's Monday through Sunday gives the
  same buckets as before, since days outside the window had no bucket, and walks at most 8 weeks
  a stay.

## Checks not run, and why

- **Browser behaviour** of the section, the chip and «Download this view»: Playwright and Chromium
  are not installed here. They are the CI's 21 R3b browser nodes.
- **windows-latest TIMING** of TC-7464, TC-7465, TC-7488 and TC-7489, and the owner's manual
  Windows pass: Linux only here.
- **The view in a real terminal** (kitty, Windows Terminal) for the glyphs `⇥ ⇧⇥ ◂ ▸ ▽ ▼`: only
  E4's census of cell widths was read.
- **Card rule 4**, re-checking every test case's `full`/`partial` mark: only the two cases my
  findings touch were re-checked, LLR-5985.4 (E5-B9-6) and LLR-5983.1/2 (E5-B9-8).
- **Textual's own palette commands** over the postmortem (`Keys`, `Screenshot`, `Theme`): they are
  not seat rows, and R0a's design keeps them on every screen, so they were not reviewed again.
- **The full suite:** only the two cost tests and the two pilot probes ran, by the
  segmented-tests rule.
