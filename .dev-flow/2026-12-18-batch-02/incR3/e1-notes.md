# E1 notes — incR3, the postmortem view and the H section (batch 2026-12-18-batch-02)

Records: `01-requirements.md`, `examples/compute_examples.py` + `examples/examples.json`,
`graph-baseline-R3.cw.md`, `graph-R3.cw.md`, `02-test-cases-R3.md`. Base `d6d9681`. Binding
inputs: the owner's verdict on the R3 round (`00-e3-rulings.md`, `evidence/postmortem-round-
verdict.json`), R-E3-B9-11..15, R2's corrections (`incR2/e3-corrections.md` «For R3», read
2026-12-19 12:12, and R2's mirror of the same hour).

## 1. Proposed rulings

- **R-E1-R3-1, R3 is split into R3a (the view) and R3b (the H section).** Reasons:
  - *Files.* The commission gives R3 four files: `postmortem_view.py`, `app.py`, `keymap.py`,
    `report_html.py`. Two more are needed. The `P` list's `r` lives in `modals.ProjectPicker`
    (its `BINDINGS`, its title, its lines): `modals.py`. The section can only reach the page
    through `report_workspace.py`: the page's law LLR-3102.1 keeps every board string out of
    the shell (`test_the_page_shell_holds_no_board_text`), and «Download this view» must drop
    a dropped project's text (AT-3103). A section pasted into the rendered page from
    `report_html.py` breaks both (F-3). Six files.
  - *Size.* 109 requirements, over the ~80 bound.
  - *The split, by file ownership:*
    - **R3a**: HLR-5970..HLR-5983, 69 LLR (83 requirements); `postmortem_view.py` (new),
      `app.py`, `keymap.py`, `modals.py`; the README row; TC-7400..TC-7468; tests V, U, F.
    - **R3b**: HLR-5984..HLR-5988, 21 LLR (26 requirements); `report_html.py`,
      `report_workspace.py`; TC-7469..TC-7489; tests H, P, F.
  - R3b needs R3a only for `H` on the postmortem (LLR-5982.5), which calls `report_html`'s
    unchanged `extract`/`write_reports` and gets the section once R3b lands; R3a's test of
    `H` asserts the file and `<section id="s-postmortem">`, so it is RED until R3b. Order:
    R3a and R3b in parallel, R3b integrated first or together. **E3: superseded** — the order is
    R3a, then R3b (R-E3-B9-17); TC-7460 moved to R3b as the integration case; R3b imports R3a's
    pure names (E3-R3-8).
  - In-budget fallback, if the split is refused: the `P` list's `r` as a subclass of
    `ProjectPicker` in `postmortem_view.py`, pushed by `app.action_manage_projects` (no
    `modals.py`); the H section cannot be done without `report_workspace.py` and would wait.
- **R-E1-R3-2, `r` is scoped to the kanban and the gantt** (`views=("kanban", "gantt")`,
  palette-only). The `?` Global line lists it in those two views only (the owner's rule:
  «tenemos bindings que aplican según la vista»); the palette says `works in Gantt or Kanban`
  and refuses elsewhere with R0a's generic text (`seat.palette_refuse_view`), while the key
  itself refuses with the round's approved line (`copy.refuse_view`). The two refusal texts
  differ by seat, as every scoped row's do since R0a.
- **R-E1-R3-3, `H` on the postmortem writes the project's workspace report directly**, as the
  presentation's `x` writes the deck: no `ReportExport` chooser (its deck and all-boards
  choices do not carry this section; the verdict's words: «`H` writes the report with this
  section»). The shared toast promises «o opens it (10 s)», so the postmortem binds `o` and
  its key line gains `o Open it (10 s)` — one pair more than the round's key line.
- **R-E1-R3-4, seven tab stops.** `BY OWNER` is its own stop, as the brief lists the seven
  headings; the round's prototype had six (BY OWNER inside ROADBLOCKS), so «tab ×4 → DATE
  SLIPS» of its capture caption becomes `tab` ×5. A heading that `tab` skipped would surprise.
- **R-E1-R3-5, the colour budget wins over three teal marks of the round.** HLR-202 and the
  Plan's LLR-5852.1: the accent paints focus roles only. The round painted the added `+`, the
  lead-time row and the `P` list's `✓ r` in the accent. Here: `+` bold bright, the lead row bold
  bright, `✓ r` in `done` (a completed project). Only the ruler's `today` label and the shipped
  today marks keep the accent (LLR-5983.4). For the owner's review page.
- **R-E1-R3-6, shipped tests changed, named exactly** (R-OWN-9-1's practice):
  - `len(KEYMAP)` 76 → 77: `tests/test_tray_keys.py` TC-6646 (`EX["keys"]["keymap_len_after"]
    + 2` → `+ 3`), `tests/test_quick_add.py:1620`, `tests/test_stage_gantt_keys.py:485` (one
    more term); each with a comment naming this ruling and LLR-5972.1.
  - `tests/test_report_html.py` TC-3101: `TOP_KEYS` gains `postmortem` (LLR-5984.1, F-2).
  - `tests/test_report_workspace.py` `test_the_page_shell_holds_no_board_text`: unchanged;
    TC-7486 extends the law to the postmortem's reports in a new file.
  - No law guard changes: the markup census needs no exemption (every painter returns `Text`
    from pieces); `test_english` sees only English paint (the Spanish words are `Key.words`,
    exempt by R-E4-B9-4); `test_keymap`'s README law is met by the README row.
- **R-E1-R3-7, «ADDED AFTER THE START», not «ADDED AFTER THE PLAN».** R2 counts the tasks added
  after the project's start day (US-5904's words; E3-R2-7's unforeseen row, accepted by the
  default ruling of `00-e3-rulings.md` §R2). A title that names the plan's keep day would
  mislabel R2's number. The tail names the cut day (`after Mon Sep 7`), and the tile reads
  `tasks added after the start`. Q-R3-1 asks the owner which cut he wants; changing it is R2's
  rule, then this title follows.
- **R-E1-R3-8, long lists.** The view paints at most 50 rows per list section (roadblocks,
  owners, added tasks, slips) and then `… <n> more <what> — H writes them all`; the `H`
  section's tables hold every row, its chart at most 50 roadblocks. A project holds at most
  1,000 entries (`ENTRIES_MAX`) and 32 stages (`STAGES_MAX`), so the view's body is at most
  about 280 rows.
- **R-E1-R3-9, «Closed projects» compiles once per closed project, with a stated bound**
  (E3-R2-16): at most 0.25 s a project on a 50,000-record history (R2 measured 0.13 s), one
  history read per board. No shared-pass interface is asked of R2 now; if a real board passes
  the bound, it comes back as a proposal.
- **R-E1-R3-10, the section travels as inert HTML in the data element.** `report_html` builds it
  from escaped pieces in constant tags, like each task's `notes_html`; the page's script sets
  it. LLR-3102.1's one exception (`notes_html`) gains a second (F-3). A closed part is per-row
  HTML keyed by project, so «Download this view» keeps only the kept projects' rows.
- **R-E1-R3-11, compile before the push.** `open_postmortem` reads and compiles first; a
  compilation that raises, or R2's `None` for an unknown project, refuses with
  `copy.refuse_failed` and pushes nothing (LLR-5970.7). The mount reads nothing.
- **R-E1-R3-12, the round's added work days are gone.** E3-R2-8 row 6 dropped them (default
  ruling): no `+10wd` chip on an added row and no «23 wd of work the plan did not have» tail.
- **R-E1-R3-13, two sums and one difference of R2's counts are R3's.** An active stage's chip
  shows `so_far − planned_days`; the view's ROADBLOCKS rule sums the rows' days open and silent
  (equal to `Summary.days_open` / `days_silent`, R3b reads the summary). No working day is
  counted by R3 (R-E3-B9-15).
- **R-E1-R3-14, the foot counts both skips.** `history.read`'s skipped count plus R2's
  `skipped_records`, one number (`5 history lines skipped`), as E3-R2-6 asked.
- **R-E1-R3-15, owners are `@handle`.** R2's `OwnerRow.label` (`@maria`, `no owner`) on the
  rows and the BY OWNER bars, not the round's first names from the people directory: one label
  for one owner across the view, the `H` tables and the tray.

## 2. Interface changes proposed (interfaces.md)

- **I-R3-1, §R2→R3 gains the field list R3 reads** (`01-requirements.md` «Cross-increment
  seams»), which is R2's corrected shape («For R3» of `incR2/e3-corrections.md`): `summary`,
  `start_shift`, `so_far`, `followups`, `silent` (`SilentSpan`), `scope`/`ref_id`/`values`,
  `p90`, `lead` (`LeadRow`). Nothing beyond R2's correction is asked. R3 handles R2's `None`
  (unknown project).
- **I-R3-2, the shared-file table gains R3's rows:** `app.py` (R3a: `action_postmortem`,
  `open_postmortem`, `postmortem_report`, the `check_action` screen tuple, the `_tick` date
  loop); `keymap.py` (R3a: the `r` row); `modals.py` (R3a: `ProjectPicker`'s `r`, title,
  `✓ r`); `report_html.py` and `report_workspace.py` (R3b). README's Keys row: R3a.
- **I-R3-3, `report_html.extract`'s shape gains the top key `postmortem`:** `null`,
  `{"kind": "project", "project": <key>, "html": <str>}` or `{"kind": "closed", "rows":
  [{"project": <key>, "html": <str>}]}`. `SHAPE_VERSION` stays 1 (an added key; an older page
  ignores it, a newer page reads its absence as `null`).
- **I-R3-4 (declined, recorded):** a shared-pass `compile_postmortems(board, records, ids, cal,
  today)` for the «Closed projects» table. Not needed under R-E1-R3-9's bound.

## 3. Findings on existing canon (fixed in `01-requirements.md` «Amended canon requirements»)

- **F-1** — the commission's file list cannot hold the `P` list's `r` nor the page section
  (R-E1-R3-1).
- **F-2** — `LLR-3101.1` freezes the extraction's top keys; it gains `postmortem` and the read of
  the history files («read the boards and their history files and never write them»).
- **F-3** — `LLR-3102.1`: the section toggles list gains `postmortem` (when the data has a part);
  the shell's one server-built exception gains the postmortem's `html`.
- **F-4** — `LLR-5808.4`'s re-baselined count (76 rows) becomes 77.
- **F-5 (shipped defect, fixed by LLR-5971.4)** — the `P` list's one-row title is cut at its box
  today («… m move to b»), so `esc close` never shows (the round's «Lo que vi de paso»). The
  two-row title shows both.
- **Checked, unchanged:** `LLR-1603.2` (the Global line keeps 3 rows at content 103 and 4 at 69
  in the kanban and the gantt with `r Postmortem`, `seat.global_lines`); `LLR-5845.6` (the
  postmortem holds the seat as the Plan does); `LLR-5903.2`/`.3` (R0a's palette refusals
  reused).

## 4. Open questions for the owner (only what code and the verdict cannot answer)

- **Q-R3-1 — the unforeseen tasks' cut day.** The round counted the tasks created after the plan
  was kept; R2 counts those added after the project's start (US-5904: «tasks added after the
  start»), and the view says so («ADDED AFTER THE START · 4 of 12 tasks (33%) · after Mon
  Sep 7»). Keep the start, or count from the day the plan was kept (an R2 change)?
- **Q-R3-2 — the split** (R-E1-R3-1) is the conductor's to rule; it is listed here only because
  it moves two files the commission did not name.

## 5. Notes for E3 and E4

- The open cost (LLR-5983.1, 1 s) covers the history read too. R2's compile is 0.13 s at
  50,000 records; R1's every-kind read of a 5.5 MB file is the rest. windows-latest is not
  measured (no Windows machine here); the bound prints a `TIMING` line there.
- `_tick`'s date loop gets `PostmortemView` beside `PlanView`; the clock row needs no change (the
  top screen's `Ribbon` is already updated).
- The view is not a text screen: `PALETTE_TEXT_SCREENS` stays `(CaptureView, PlanView)`.
- The mouse: the wheel scrolls the body (`VerticalScroll`); no click target is added (the round
  showed none). The memory note «wants full mouse» is the owner's general wish; a click on a
  section rule to jump is a later item, not in the verdict.
- **Corrected at E3 (E3-R3-5, E3-R3-6, R-E3-B9-20).** The E1 text said «`?` on the postmortem
  does nothing; `ctrl+p` refuses every row but `q`» — false as designed: `check_action`'s early
  return let `A`, `@`, `%`, `N`, `n` and their palette rows act over a non-modal screen. Now
  `?` on the postmortem shows its own keys window (incR3a LLR-5982.9); no seat key acts over it
  but `q` and `ctrl+p` (a clause before that early return); the palette runs only `q` there, and
  its `H`, `o` and `?` rows name the postmortem's own keys (incR3a LLR-5982.8).

## 6. Checks run (pasted)

**Examples** — run twice from the worktree root
(`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python
.dev-flow/2026-12-18-batch-02/incR3/examples/compute_examples.py`), compared without the one
timing line, which is printed, not stored:

```
wrote /home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR3/examples/examples.json
engine: incR2/examples/compute_examples.py (mirror, in memory)
stand-in fields: none
reference compile of the hostile project (not stored): 0.023 s
DETERMINISTIC
```

**Quoted keys** — every backticked `examples.json` key in `01-requirements.md`, the graph and the
cases resolves (placeholders `<size>`, `<p>`, `<view>`, `<width>` expanded, over the five records): `checked 174, missing [html.parser]`
(the Python module, not a key).

**The glyph table** — every glyph of `glyphs` has `cell_len` 1 and East Asian Width N, Na or A
(`{}` off the rule).

**The seat** — `seat.free_before` true (no shipped row on `r`); palette tiers `r` 3, `post` 2,
`Postmortem` 3, `retro` 2, `metricas` 2, `MÉTRICAS` 2, `cierre` 2, `lecciones` 2,
`retrospectiva` 2, `plan` 0; `palette_help` «works in Gantt or Kanban»; the Global line rows
unchanged (kanban/gantt 3 at 103, 4 at 69); `r Postmortem` on no other view's line.

**Code-Wire lint** (`/home/javierg/github/taskboard/.venv/bin/python
/home/javierg/github/code-wire/tools/codewire_lint.py <graph>`):

```
graph-baseline-R3.cw.md: not read=0 nodes=34 entities=7 edges=17
graph-R3.cw.md:          not read=0 nodes=52 entities=11 edges=63
```

**Extraction (E2 step, not a gate)** — a throwaway copy of `taskboard/` in `/tmp` (its own
`git init`, never this repository), marked and extracted with `--layered` over incR0a's, incR0b's
and incR1's prototype graphs and this baseline, `--path` app.py, keymap.py, modals.py,
report_html.py, report_workspace.py, history.py, views.py, models.py:

```
83 marks written, 2 nodes without code, 8 nodes replaced by a later graph: global_keys, palette_rows, palette_tier, refuse_view, refuse_screen, TaskboardApp.check_action, TaskboardApp.palette_run, read
  missing: Key (taskboard/keymap.py): no def
  missing: TaskboardApp.COMMANDS (taskboard/app.py): no def
marks=75 graph_nodes=85 calls=151 findings=82 parse_failures=0
```

Rulings on the drift that touches this baseline:
- `models.py:2741` `staged_calendar` out: graph `tuple[tuple[str, ...], tuple, tuple]` vs code
  `tuple[tuple[str, ...], tuple[date, ...], tuple[date, ...]]` → **fixed** in the baseline.
- `history.py:537` `board_path`, `app.py:4527` `write`, `views.py:4160` / `:4179` `text`:
  unannotated in the code → info, the graph's types stand.
- The rest of the drift (views.py renderers, `history.py` writers, R0a's `Key`/`COMMANDS`,
  plan_view/tray/boards nodes) belongs to R0a's, R0b's and R1's graphs: reported to the
  conductor, not ruled here.

**trace_check** (`.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req
.dev-flow/2026-12-18-batch-02/incR3/01-requirements.md --base d6d9681 --src taskboard`):

```
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR3/01-requirements.md
trace_check: 2 US, 109 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 102 gap(s)
```

The other 101 gaps are TEST (the tests do not exist yet; 8 requirements are covered by shipped
ids they cite). US, CASE and SLICE: 0. With `--base 6c7221d` the SLICE check adds
`boards.py`, `plan_view.py`, `tray.py` — R0b's and R1's files, already integrated at `d6d9681`.

**R2's shape** — the field names R3 reads are those of R2's mirror and of «For R3» in
`incR2/e3-corrections.md` (2026-12-19 12:12); `provenance.standin` is empty (no field filled by
this script).

## 7. E3 status (2026-12-19, the corrector; `incR3a/e3-corrections.md`, `incR3b/e3-corrections.md`)

- **R-E1-R3-1:** applied as R-E1-B9-7 rules it, in the order R-E3-B9-17 sets (above).
- **R-E1-R3-3:** `H` writes the workspace report and `o` opens it, as proposed; the key line's
  words are shorter so `H` and `o` keep theirs at 80×24 (`H Report`, `o Open`, `⇥ ⇧⇥ Section`,
  `↑↓ j k pgup pgdn Scroll`, and `? Keys`, whose word alone drops at 80×24; E3-R3-6).
- **R-E1-R3-13:** made true. R3 counts no working day: the size end is R2's
  `StageRow.size_end` (R-E3-B9-19, integrated at `713f033`); the ROADBLOCKS rule, the ADDED tail
  and the H tiles read R2's `Summary` (E3-R3-9). The one sum left is the per-stage tallies,
  counted by each task's stage today (E3-R3-11).
- **R-E1-R3-14:** superseded by E3-R3-10: the foot names the reader's skipped lines, R2's
  `skipped_records`, `skipped_entries` and `Phases.left_out` once each, never one sum.
- **I-R3-1:** amended by the corrector's seams — R3 also reads `end_basis` (E3-R3-3),
  `StageRow.size_end`, `skipped_entries`, `Phases.left_out` and the `Summary` totals
  `roadblocks`, `days_open`, `days_silent`, `unforeseen`, `tasks`.
- **I-R3-3:** amended: `extract` gains the keyword `postmortem: bool = True` (E3-R3-14), and a
  project part's `html` is the section's inner HTML, starting with its `<h2>` (C-R3b-1).
