# Requirements — taskboard — incR3b, the H section and the «Closed projects» table (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R3, US-5907); pinned interfaces:
`interfaces.md` §R2→R3 and the shared-file table (changes proposed in `incR3/e1-notes.md` as
I-R3-1..I-R3-4, never made here). The owner's verdict (binding): `00-e3-rulings.md` «The owner's
verdict on the R3 round» and `evidence/postmortem-round-verdict.json` — the `H` section «as shown»,
the all-projects `H` report gets a «Closed projects» table, one row per project. The approved
round: `prototypes/postmortem/round.html`, `html_section.py`, `html/h-section.png` (main checkout,
throwaway). Base: `d6d9681` (`6c7221d` + R0a, R0b and R1 integrated), branch
`feat/ux-a-batch9-postmortem`; R2 integrated at `713f033`; **R3a lands before R3b**.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - **The split (R-E1-B9-7, R-E3-B9-17).** R3 was split at E3. This file is **R3b, the H
>   section**: US-5907, HLR-5984..HLR-5988, their LLRs, AT-5984..AT-5988, TC-7469..TC-7489, the
>   integration case TC-7460 (moved here from R3a) and the E3 addition TC-7493. Files:
>   `taskboard/report_html.py`, `taskboard/report_workspace.py`. The page law (LLR-3102.1) keeps
>   board text out of the shell. **R3a, the view** (`incR3a/01-requirements.md`) holds
>   HLR-5970..HLR-5983.
> - **R3b uses R3a's names** (E3-R3-8): the axis span, the per-stage tallies, the None rule, the
>   owner label, the slip names, the plan's source words and the shared copy are imported from
>   `taskboard/postmortem_view.py` (R3a's «R3a exports»), never re-implemented, so the view and
>   the section cannot drift. R3b counts no working day: the end of a stage's planned size is R2's
>   `StageRow.size_end` (R-E3-B9-19).
> - Every computed value — headings, tiles, table cells, closed rows, file names, the download
>   rule's cases, the hostile payloads' escaped forms — is read from
>   `incR3b/examples/examples.json`, produced by `examples/compute_examples.py`, which runs R3a's
>   script in memory (so the fixture, the painter and the copy are R3a's) and writes only
>   `examples.json`. Each threshold names its key; none is typed by hand.
> - **The engine.** R2's integrated `taskboard/postmortem.py` (`provenance.engine`), on R2's
>   fixture (the board «Desarrollo»: Portal Acme completed Fri Dec 11 with its status recorded,
>   App móvil completed before the log began — end basis `last activity` — Campaña Globex
>   cancelled, Sitio Initech open, Hostil) and R3a's hostile project, whose names, stage, roadblock,
>   owner and two task titles carry HTML and script payloads, its history written by R1's writer
>   (R-E3-B9-21).

## 1. Scope

**In:**
- `report_html.extract` carries a `postmortem` part: for a project report, the project's
  postmortem section as inert HTML built from one compilation; for the all-projects report, the
  «Closed projects» rows, one per completed or cancelled project with a stage of every loaded
  board; `null` otherwise, or when the caller asks for no part (`postmortem=False`, E3-R3-14).
- The section's HTML: the heading by the end basis, the six tiles from R2's `Summary`, one chart on
  R3a's axis span, the tables, the owners' bars, the entries per week, the phase bars, R2's notes;
  every board string escaped inside constant tags; hostile HTML and script payloads stay text.
- The workspace page shows the part as `<section id="s-postmortem">` before «The gantt», with its
  chip in the `sections` filter; the «Closed projects» rows follow the project filter on the page,
  in print and in «Download this view»; the project part travels in a download only under the
  conditions of R-E3-B9-18.
- `H` on the postmortem (R3a's key) writes a workspace file that carries the section (TC-7460).
- The CLI `--report` gets the same section with no change of its own (it calls `extract`).

**Not in:**
- The view, its keys and `H` on the postmortem's write and toast: R3a (`incR3a/`).
- The metrics and every working-day count: R2's.
- The deck (`H`'s `c`, the presentation's `x`): unchanged, no section.
- The deck-only callers' `postmortem=False` (`app.py:762`, `app.py:4511` with no workspace kind,
  `__main__.py:213` for `--report deck`): files outside R3b's list; the conductor's to assign
  (Addendum A-R3b-1). Until then they keep the default and the deck ignores the part
  (LLR-5987.5).
- A browser run on this machine: Playwright is not installed here; the P file's nodes skip unless
  `TASKBOARD_REQUIRE_BROWSER` is set, and they run on the CI (R-E3-B9-21).

**Definitions.**
- *The section*: the inner HTML of `<section id="s-postmortem">` for one project, starting with
  its `<h2>`. *The part*: the extraction's `postmortem` value.
- *The compilation*, *closed*, *end basis*, *not started*, *unknown*: as `incR3a/01-requirements.md`
  defines them.
- *A board string*: any text read from a board, its history, a lane name or the people directory.
  *Constant*: a tag, attribute or text the code writes from its own literals.
- *Kept*: as the workspace page's LLR-3102.2 defines it (the tasks the current view's filters
  keep). *Active filter kinds*: `activeKinds(view)` (LLR-3102.1).
- *Messages and labels (exact; plain text):* `copy` in `examples.json` (R3b's: the headings, the
  sub-line, the tiles, the table heads, the closed cells) and `imported_copy` (R3a's).

## 2. Source user stories

- **US-5907 (R3).** The `H` report carries the same compilation as a section. (Verdict: as shown;
  the all-projects report gets a «Closed projects» table, one row per project.)

## 3. High-level requirements

### HLR-5984 — the extraction carries the postmortem
- **Traceability:** US-5907 · verdict («H» as shown; «Closed projects») · LLR-3101.1 (amended,
  F-2) · E3-R2-16 · E3-R3-14 · E3-R3-15 · E3-R3-16.
- **Statement:** The system shall add to every extraction a `postmortem` part: the project's
  section for a project report whose project has a stage, the «Closed projects» rows for an
  all-projects report with a closed project that has a stage, and `null` otherwise or when the
  caller asks for none, each built from one read of each board's history and one compilation per
  project, a failing project giving its own paragraph.
- **Validation:** `test` — `report_html.extract` on R2's fixture written to a temp board folder
  with its `history.jsonl`; a read spy.
- **Numeric pass threshold:** all LLR-5984.n thresholds.
- **Acceptance test(s):** AT-5984.
- **Negative control:** emit the key only when there is a part: TC-3101's frozen top keys fail on
  a board with no closed project → TC-7469 RED.

### HLR-5985 — the section's HTML
- **Traceability:** US-5907 · `prototypes/postmortem/html_section.py` · `html/h-section.png` ·
  LLR-3106.2 (inline, offline, light and dark) · HLR-401 · E3-R3-3 · E3-R3-4 · E3-R3-9 ·
  R-E3-B9-19 · R-E3-B9-21.
- **Statement:** The system shall build the project's section as inert HTML — its heading by the
  end basis, its six tiles, the plan-against-actual and roadblocks chart on R3a's day span, the
  tables of stages, roadblocks, slips and added tasks, the owners' bars, the entries per week and
  the phase bars, and R2's gap notes — with every board string escaped inside constant tags.
- **Validation:** `test` — the written file parsed by `html.parser`; the hostile payloads; the
  page in headless Chromium where a browser is available.
- **Numeric pass threshold:** all LLR-5985.n thresholds.
- **Acceptance test(s):** AT-5985.
- **Negative control:** insert a stage name unescaped: the hostile `<img src=x onerror=…>` in
  stage 0's name becomes an `img` element with an `onerror` attribute → TC-7480 RED.

### HLR-5986 — the «Closed projects» rows
- **Traceability:** US-5907 · verdict question 5 («una fila por proyecto») · R-E3-B9-15 (the
  summary row) · E3-R3-3 · E3-R3-16.
- **Statement:** The system shall build one table row per closed project with a stage of every
  loaded board, newest end day first, with its project, board, closed day by its end basis, plan
  against actual, delta, roadblocks, days without follow-up and dates moved later from the
  compilation's summary.
- **Validation:** `test` — the rows' cells on R2's fixture (three closed projects).
- **Numeric pass threshold:** all LLR-5986.n thresholds.
- **Acceptance test(s):** AT-5986.
- **Negative control:** take the delta from the stage rows' sum: Acme's reads `+19` → TC-7481
  RED.

### HLR-5987 — the workspace page shows the part
- **Traceability:** US-5907 · LLR-3102.1 (amended, F-3) · HLR-3103, LLR-3103.1, LLR-3104.1
  (amended, R-E3-B9-18) · AT-3103 (download this view) · `html_section.py` (the chip in
  `sections`).
- **Statement:** The system shall show the postmortem part as a section before «The gantt» with
  its own chip in the `sections` filter, show the «Closed projects» rows the project filter keeps,
  carry in a downloaded view the project part only when the view leaves out nothing of its project,
  and carry no board text outside the data element.
- **Validation:** `test` — headless Chromium (`report_browser`), as the workspace's tests.
- **Numeric pass threshold:** all LLR-5987.n thresholds.
- **Acceptance test(s):** AT-5987.
- **Negative control:** build the section into the shell: «Portal Acme» appears outside the data
  element → TC-7486 RED.

### HLR-5988 — the cost of the `H` report
- **Traceability:** E3-R2-11 · E3-R2-16 (one compilation per closed project, accepted with a
  bound) · R-E1-B9-9 (I-R3-4 declined) · E3-R3-18.
- **Statement:** The system shall write a project report with its section within 1 s, and add at
  most 0.25 s per closed project to an all-projects report, on a 50,000-record history.
- **Validation:** `test` — `plan_fixture.timed` / `assert_within`, Linux and windows-latest.
- **Numeric pass threshold:** all LLR-5988.n thresholds.
- **Acceptance test(s):** AT-5988.
- **Negative control:** read the history once per project: 20 closed projects take 20 reads →
  TC-7489 RED.

## 4. Low-level requirements

### 4.1 The extraction (HLR-5984)

- **LLR-5984.1 — Ubiquitous.** The system shall hold the key `postmortem` in every dictionary
  `report_html.extract` returns, `null` when the scope has no part.
  - Threshold: the shipped report fixture (`tests/report_fixture.py`, no closed project with a
    history) → `postmortem` is `None` and the top keys are TC-3101's plus `top_keys_added`; 1/1.
  - *NC:* emit the key only with a part: TC-3101's frozen keys miss it: RED. (TC-7469)
- **LLR-5984.2 — Event.** When the extraction's scope is one project with at least one stage, the
  system shall set `postmortem` to `{"kind": "project", "project": <the project key>, "html":
  <the section, HLR-5985>}`, the `html` being the section's inner HTML starting with its `<h2>`.
  - Threshold: R2's fixture written to a temp board with its `history.jsonl`, project
    `dev:p-acme` → the kind, the key and an `html` starting `tc_7460.html_starts` whose `<h2>`
    text is `html.p-acme.h2`; `dev:p-initech` → `html.p-initech.h2`; integration with R3a: `H` on
    Acme's postmortem writes `tc_7460.file`, whose data element's `postmortem` is that project
    part (TC-7460); 3/3.
  - *NC:* compile against today for a closed project's heading: Acme's heading reads the open
    form: RED. (TC-7470)
- **LLR-5984.3 — If the extraction's scope is one project with no stage, or the Inbox, then the
  system shall set `postmortem` to `null`.**
  - Threshold: a stageless project; the `<board>:inbox` key; 2/2.
  - *NC:* an empty section: `postmortem` is a dict: RED. (TC-7471)
- **LLR-5984.4 — Event.** When the extraction's scope is every project, the system shall set
  `postmortem` to `{"kind": "closed", "rows": [{"project": <key>, "html": <one row>} …]}`, one
  row per completed or cancelled project **with a stage** of every loaded board, archived
  included, or `null` when there is none (E3-R3-16: the view refuses a stageless project).
  - Threshold: R2's fixture → three rows, keys `closed_projects[*].project` in that order; a
    completed stageless project added → the same three keys (`variants.stageless_completed_rows`);
    a board with no closed project → `null`; an archived completed project → its row; 4/4.
  - *NC:* skip the archived ones: an archived completed project has no row: RED. (TC-7472)
- **LLR-5984.5 — Ubiquitous.** The system shall read each loaded board's history at most once per
  extraction, with `history.read(<board path>, every_kind=True)`, compile with
  `models.board_calendar(<board>)` and the extraction's `today`, and write no file.
  - Threshold: an all-projects extraction over two boards with three closed projects → 2 reads,
    3 compiles, 0 writes (spies); `today` passed through; 3/3.
  - *NC:* read per project: 3 reads: RED. (TC-7473)
- **LLR-5984.6 — If a project's compilation, or the building of its section or its row, raises,
  then the system shall build that project's part as one paragraph `imported_copy.refuse_failed`
  with the exception's class name and go on with the others.** (E3-R3-15.)
  - Threshold: the engine patched to raise `ValueError` for `p-app` only → its closed row reads
    `copy_examples.refuse_failed_value` in its first cell, the other two rows whole; the row
    builder patched to raise for `p-app` only → the same; a project report whose section builder
    raises → the part's `html` is the paragraph; 3/3.
  - *NC:* guard the compile only: the raising row builder kills the `H` export of every project:
    RED. (TC-7474)
- **LLR-5984.7 — Where the caller passes `postmortem=False`, the system shall set the part to
  `null` and read no history file.** (E3-R3-14: build the part only when a workspace page is
  written; the default is `True`, so every shipped caller keeps its behaviour.)
  - Threshold: R2's fixture, all scope and `dev:p-acme`, with `postmortem=False` → `postmortem`
    `None`, read spy 0, compile spy 0; with the default → the parts above; 3/3.
  - *NC:* read the histories before looking at the flag: the read spy counts 1: RED. (TC-7493)

### 4.2 The section's HTML (HLR-5985)

- **LLR-5985.1 — Ubiquitous.** The system shall open the section with `<h2>` by the end basis
  (`copy.report_h2_closed`, `copy.report_h2_closed_last`, `copy.report_h2_closed_unknown`) or
  `copy.report_h2_open`, and the paragraph `copy.report_sub`.
  - Threshold: `html.p-acme.h2`, `html.p-acme.sub`, `html.p-initech.h2`, `html.p-app.h2`
    (`completed — last activity Mon Sep 7, 2026`), `variants.basis_today_h2` (`cancelled —
    closing day unknown`); 5/5.
  - *NC:* ignore the end basis: App móvil's heading reads `completed Mon Sep 7, 2026`: RED.
    (TC-7475)
- **LLR-5985.2 — Ubiquitous.** The system shall draw six tiles, values and labels `html.<p>.tiles`
  in order, from R2's `Summary` (`delta`, `planned_days`, `actual_days`, `roadblocks`,
  `days_open`, `days_silent`, `slips`, `unforeseen`, `tasks`, `lead_median`), an unknown value
  as `imported_copy.unknown`, and a not-started project's first tile as `copy.tile_not_started`.
  - Threshold: Acme's six tiles; Initech's; App móvil's; Initech with no started stage →
    `variants.unstarted_initech_tiles` (`not started` · `plan 29 wd`) and no tile holds `None`
    (`variants.unstarted_holds_none` false); 4/4.
  - *NC:* format R2's values with f-strings (the E1 rule): the unstarted tile reads `past the plan
    · 29 → None`: RED. (TC-7476)
- **LLR-5985.3 — Ubiquitous.** The system shall draw one inline SVG chart with a row per stage —
  the plan as a dashed outline, the actual in the project's colour through R2's `size_end` and in
  `--soon` past it — and a row per roadblock (at most `copy.chart_cap`, 50) with its open line,
  silent spans, follow-up dots and resolved mark, on one day scale from R3a's `axis_span`, with no
  calendar of its own.
  - Threshold: Acme → `html.p-acme.chart` (5 stage rows and 4 roadblock rows by their `<rect>` /
    `<line>` counts; the first stage's actual `<rect>` starting at the x of Sep 7; each stage's
    past-the-size part starting after the x of its `chart.size_end`); the hostile project → 50
    roadblock rows (`hostile.chart_roadblock_rows`); 3/3.
  - *NC:* every roadblock: 1,000 rows in the SVG: RED. (TC-7477)
- **LLR-5985.4 — Ubiquitous.** The system shall draw the tables of stages (`copy.stage_head`),
  roadblocks (`copy.rb_head`), slips (`copy.slip_head`) and added tasks (`copy.added_head`), every
  row of each, cells `html.<p>.stage_rows`, `rb_rows`, `slip_rows`, `added_rows` (the per-stage
  tallies and stages by R3a's `per_stage`, by the task's stage today; a slip with no title by
  R3a's `slip_name`), then the owners' bars, the entries per week and the phase bars with the lead
  row — the phase bars by R3a's rule (LLR-5980.2), by position and never by a phase's name: the
  scale the largest p90 of every row but the first, the first phase's note on the board's first
  phase, named by it (E5-B9-6).
  - Threshold: Acme's four tables' cells equal the examples; the hostile project's roadblocks
    table has 1,000 rows; 5/5. E5 fix pass (E5-B9-6): Acme's p90 bar widths are R3a's rule on
    R2's compilation (the first row left out of the scale), and with the board's first phase
    renamed `Pendiente` in the board and its history lines → every bar's widths equal the
    unrenamed board's, the first bar named `Pendiente`, and the first phase's note names it;
    1/1 more.
  - *NC:* cap the tables at 50: the hostile table has 50 rows: RED. (TC-7478). E5: leave out the
    row named «Backlog» and gate the note on that name: on the renamed board the first phase's
    long wait sets the scale (Doing's p90 width 20 %, not 73 %) and the note is gone: RED.
- **LLR-5985.5 — Ubiquitous.** The system shall write each of R2's gap notes as
  `<p class="pm-missing">` with the note's text.
  - Threshold: App móvil's section → one `pm-missing` paragraph `no data before 2026-09-01` under
    its slips heading; Acme → `1 task has no known added day`; 2/2.
  - *NC:* drop them: App móvil shows an empty slips table: RED. (TC-7479)
- **LLR-5985.6 — Ubiquitous.** The system shall build the section from constant tags and
  attributes, every board string through `report_html.esc` (its plain line first), colours from
  `views.HEX` by key, and no `<script>`, event attribute, URL or external resource, so that no
  element, attribute or comment of the written file comes from the data (R-E3-B9-21).
  - Threshold: the hostile project's report and the all-projects report of the hostile board
    (`hostile.fields`: project, stage, roadblock, owner, added task, slipped task and board names,
    each with a payload of `hostile.payloads`), written to disk and parsed with `html.parser` →
    the section's tags a subset of `hostile.constant_tags`, no `on*` attribute, no `href`/`src`,
    no comment, and every field's plain line present as text (`hostile.escaped` forms in the
    source); the data element's JSON holds no raw `<`, `>` or `&`; where a browser is available
    (`report_browser.require_browser`, CI), the two pages and a downloaded view opened in Chromium
    → `window.__x` undefined, `dialogs` 0, `#s-postmortem` holding no `img`, `script` or `on*`
    attribute, each payload visible as text; 6/6.
  - *NC:* a stage name unescaped: an `img` element with `onerror` appears in the parse: RED.
    (TC-7480)
- **LLR-5985.7 — Unwanted.** If a page of the report cannot be encoded as UTF-8 — a board string
  holding a lone surrogate, which `Board.load` keeps (`\ud800` JSON-escaped in `board.json`) —
  then the system shall write no file of that report and leave every file already in the
  `reports/` folder as it was. (E5 fix pass, E5-B9-10, `00-e5-rulings.md`; pre-existing on
  `main` 6c7221d.)
  - Threshold: Acme's workspace report written once from the clean board; then workspace and
    deck from the board whose Acme task note holds `\ud800` → `write_reports` raises
    `UnicodeEncodeError`, and the folder holds the same one file with the same bytes; 1/1.
  - *NC:* write each page as it renders (`path.write_text` opens the file before encoding): the
    same-day workspace file is left empty: RED. (TC-E5-B9-10)
- **LLR-5985.8 — Unwanted.** If `taskboard --report` cannot write the report because a page
  cannot be encoded as UTF-8, then the system shall exit with status 1 and the line
  `taskboard: report not written: <error>`, as it does for an `OSError`. (E5 fix pass,
  E5-B9-10.)
  - Threshold: `taskboard --report "Portal Acme" --report-kind workspace` on that board → exit 1,
    stderr starting `taskboard: report not written: ` and naming the surrogate, no file in
    `reports/`; 1/1.
  - *NC:* catch `OSError` only: the `UnicodeEncodeError` leaves `main()` as a traceback: RED.
    (TC-E5-B9-10)

### 4.3 The «Closed projects» rows (HLR-5986)

- **LLR-5986.1 — Ubiquitous.** The system shall build each closed project's row as one `<tr>` of
  the cells `closed_projects[*]` — name, board, closed day by its end basis (`<Mon D>`,
  `copy.closed_cell_last`, `copy.closed_cell_unknown`), `<planned> → <actual>`, delta,
  `<roadblocks> · <days open> wd open`, days without follow-up, dates moved later — read from the
  compilation's summary, an unknown value as `imported_copy.unknown`, and no task text.
  - Threshold: R2's fixture → the three rows' cells equal `closed_projects` (App móvil's closed
    cell `last activity Sep 7`); `variants.basis_today_closed_cell` (`unknown`); 4/4.
  - *NC:* the delta from the stage rows' sum: Acme's reads `+19`: RED. (TC-7481)
- **LLR-5986.2 — Ubiquitous.** The system shall order the rows by end day, newest first, ties in
  board order then project order.
  - Threshold: Acme (Dec 11), Campaña Globex (Nov 27), App móvil (Sep 7); two projects closed the
    same day on two boards → board order; 2/2.
  - *NC:* project order: App móvil first: RED. (TC-7482)

### 4.4 The workspace page (HLR-5987)

- **LLR-5987.1 — Ubiquitous.** The system shall place `<section id="s-postmortem">` before
  `<section id="s-gantt">` in the workspace page and list `postmortem` first in the `sections`
  filter only when the data's `postmortem` is not `null`.
  - Threshold: a project report of Acme → the section is shown and its chip pressed by default,
    toggled off it hides the section and the hash carries it; the shipped fixture report → no
    chip and the section hidden; 3/3.
  - *NC:* a chip with no part: an empty section toggles: RED. (TC-7483)
- **LLR-5987.2 — Ubiquitous.** The system shall fill the section from the data — a project part's
  `html` as the section's content; a closed part as the constant heading `copy.closed_h2`, a table
  with the constant head `copy.closed_head` and the `html` of each row whose project the project
  filter (`view.p`) keeps — on the live page and in print (R-E3-B9-18).
  - Threshold: Acme's report → the section's text holds `html.p-acme.h2`; the all-projects report
    of R2's fixture → `Closed projects`, the head, the rows `download.all_report_closed_rows.
    no_filter` (Campaña Globex's, with 0 tasks, included); the project filter on Acme alone →
    `download.all_report_closed_rows.project_filter_acme`; a status filter → all three; printed →
    the same rows; 5/5.
  - *NC:* keep the rows of the projects that have a kept task: Campaña Globex's row is gone with
    no filter: RED. (TC-7484)
- **LLR-5987.3 — Event.** When «Download this view» is pressed, the system shall write into the
  new file the project part only when the postmortem and notes sections are on, no filter kind but
  `projects` is active, its project is in the project filter and the view keeps every task of that
  project — else `postmortem` `null` — and, for a closed part, the rows the project filter keeps
  with their projects in the file's project list, or `null` when it keeps none (R-E3-B9-18,
  E3-R3-1).
  - Threshold: Acme's project report under each case of `download.project_report_acme` (no
    filter; a status filter; a search filter, dropping a task or keeping all; notes off; the
    postmortem chip off; an archived Acme task with the default view; the project filtered out) →
    the saved file's `postmortem` equals the case's (`project` only with no filter), and where it
    is `null` no Acme task title, roadblock text or owner handle is in the file; the all-projects
    report: no filter → the three closed rows (`download.all_report_closed_rows.no_filter`),
    `Campaña Globex` among the file's projects, and the file opens with the same rows; the project
    filter on Acme alone → one row, neither `Campaña Globex` nor `App móvil` in any form
    (AT-3103's `absent`); the project filter on Initech alone → `null`; 11/11.
  - *NC:* reduce the part by project only (the E1 rule): under the status filter the saved file
    holds Acme's task titles in the section: RED. (TC-7485)
- **LLR-5987.4 — Ubiquitous.** The system shall keep the page's shell free of board text: the
  postmortem's HTML travels only in the data element and is set by the page's script, as each
  task's `notes_html` (LLR-3102.1 as amended, F-3).
  - Threshold: `test_the_page_shell_holds_no_board_text` extended with Acme's project report and
    the all-projects report of R2's fixture → `Portal Acme`, `Desarrollo` (stage), `@maria` not in
    the shell; 2/2.
  - *NC:* render the section into `SHELL`: `Portal Acme` is in the shell: RED. (TC-7486)
- **LLR-5987.5 — Ubiquitous.** The system shall render the deck from an extraction with a
  `postmortem` part exactly as from the same extraction without it.
  - Threshold: `report_deck.render(d)` equals `report_deck.render(d without postmortem)` for Acme's
    project extraction; 1/1.
  - *NC:* the deck lists the part's HTML: the bytes differ: RED. (TC-7487)

### 4.5 The cost of `H` (HLR-5988)

- **LLR-5988.1 — Ubiquitous.** The system shall build a project extraction with its section within
  `perf.h_project_seconds` (1 s) for the 2,000-task, 1,000-roadblock project on a 50,000-record
  history.
  - Threshold: `plan_fixture.timed`, Linux and windows-latest; 2/2.
  - *NC:* the SVG with every roadblock: over the bound: RED. (TC-7488)
- **LLR-5988.2 — Ubiquitous.** The system shall add at most `perf.h_closed_seconds_per_project`
  (0.25 s) per closed project to an all-projects extraction on a 50,000-record history.
  - Threshold: 20 closed projects of 100 tasks each on one board with 50,000 records → the
    extraction's time less the same extraction's with `postmortem=False` is under 20 × 0.25 s;
    the TIMING lines read on the Windows CI at E4 (E3-R3-18: a total past
    `perf.windows_total_ceiling_seconds` goes to the conductor); 2/2 platforms.
  - *NC:* read the history per project: 20 reads: over the bound and the read spy at 20: RED.
    (TC-7489)

## 5. Acceptance tests (black-box, through keys and the written files)

- **AT-5984..AT-5988** — `H` from the app (project scope from the postmortem and from the main
  screen; all scope from the main screen) and `taskboard --report` on R2's fixture board and the
  hostile board; the files parsed with `html.parser`, and opened in headless Chromium where a
  browser is available. Cover HLR-5984..HLR-5988 and their LLRs.

## 6. Slice of functions to change (verified at file:line on `d6d9681`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/report_html.py` | `extract` (`report_html.py:99`): the `postmortem` key and the keyword `postmortem: bool = True`; new `postmortem_part`, `section_html`, `closed_row_html`, `_chart_svg`, `_weeks_svg`, `_table` | new | LLR-5984.1–.7, LLR-5985.1–.6, LLR-5986.1–.2 |
| 2 | `taskboard/report_workspace.py` | `SHELL` (`:936`, the section slot), `JS` `SECTIONS` (`:167`), `render()` (`:831`), `reduce` (`:746`), `downloadView` (`:779`), the new `renderPostmortem` and `closedKept`; `CSS` (the `pm-` classes); the docstring's exception | the part shown, filtered and downloaded | LLR-5987.1–.4 |
| — | `taskboard/postmortem_view.py` (R3a) | `axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`, `stage_names`, `task_stage`, `COPY`, `SCOPE_WORDS`, `KIND_LABEL`, `ROW_CAP` | imported, unchanged | LLR-5985.2–.4, LLR-5986.1 |
| — | `taskboard/postmortem.py`, `taskboard/plan.py` | R2's (integrated at `713f033`, after this file's base `d6d9681`): `compile_postmortem` | reused, unchanged here (R2's slice) | LLR-5984.5 |
| — | `taskboard/history.py`, `models.py`, `report.py`, `report_deck.py` | `history.read` (`:529`), `models.board_calendar` (`:2705`), `models.staged_calendar` (`:2728`), `report._e` (= `report_html.esc`), `report_deck.render` | reused, unchanged | LLR-5984.5, LLR-5985.6, LLR-5987.5 |

**Count:** 2 slice units in 2 source files (`report_html.py`, `report_workspace.py`).

## 7. Counts

5 HLR (HLR-5984..HLR-5988), 22 LLR, 5 AT (AT-5984..AT-5988): **27 requirements** (R-E1-B9-7's 26
and LLR-5984.7). TCs: TC-7469..TC-7489, TC-7460 (the integration case, from R3a) and TC-7493.
Every LLR has one exact negative control.

## Amended canon requirements (E1 findings and E3 rulings)

| canon id | finding | fixed text |
|---|---|---|
| `LLR-3101.1` | F-2: the extraction's top keys are frozen (`set(d) == TOP_KEYS`, TC-3101) | «… people …; marks …; `postmortem` (`null`, or the postmortem part of LLR-5984.2 / .4; `null` when the caller passes `postmortem=False`, LLR-5984.7). It shall read the boards and their history files and never write them.» TC-3101's `TOP_KEYS` gains `postmortem` (a re-baseline named in R-E1-R3-6). |
| `LLR-3102.1` | F-3: «every control carrying board text … built client-side from the data element»; «Section toggles gantt table notes milestones» | «… Section toggles gantt table notes milestones, and postmortem first when the data holds a postmortem part (LLR-5987.1) …». The module's docstring exception «the one exception being each task's server-built `notes_html`» gains «and the postmortem part's server-built `html`» (LLR-5987.4). |
| `HLR-3103` | E3-R3-1, R-E3-B9-18: the postmortem part carried text of tasks the view leaves out, and the closed rows left every downloaded view | «… whose embedded data holds only the tasks the current view keeps, with projects, boards, people and classes reduced to those kept tasks use — and the projects of the «Closed projects» rows the project filter keeps; the postmortem project part only when the postmortem and notes sections are on, no filter kind but projects is active and the view keeps every task of its project (LLR-5987.3) …» — for the owner's review page. |
| `LLR-3103.1` | E3-R3-1, R-E3-B9-18 | «"Download this view" shall build its embedded JSON from the kept tasks only (…); `postmortem` reduced as LLR-5987.3 requires: a project part kept only under its conditions, else null; a closed part's rows those the project filter keeps (their projects added to the file's projects with counts over kept tasks, i.e. 0), null with none; … » — for the owner's review page. |
| `LLR-3104.1` | E3-R3-1: «every printed count … shall count kept tasks only» | «… every printed count (tiles, "showing x of N") shall count kept tasks only, except the postmortem section's tiles and the «Closed projects» table, which count the project's whole history (HLR-5985, HLR-5986) …» — for the owner's review page. |

## Cross-increment seams

- **R3a (`postmortem_view.py`, landed first).** R3b imports its exports (`incR3a/01-requirements.md`
  «Cross-increment seams»; graph entity `[Interface: R3a exports]`) and re-implements none. R3a's
  `postmortem_report` calls `extract` with no new argument; R3b's default `postmortem=True` gives
  that file its section (TC-7460).
- **R2 (`postmortem.py`, integrated).** R3b reads the fields R3a lists, `Summary` for the tiles
  and the closed rows, `end_basis` for the heading and the closed cell, `StageRow.size_end` for
  the chart (R-E3-B9-19). One compile per closed project, at most 0.25 s each (R-E1-B9-9).
- **R1 (`history.py`).** `history.read(path, every_kind=True)` once per board per extraction; its
  records passed as they are (R-E3-B9-13).
- **The deck-only callers** (`app.py:762`, `app.py:4511`, `__main__.py:213`): A-R3b-1.
- **Shipped tests with a fixed `extract` signature** (`tests/test_lens_app.py:1513`, `:2151`):
  spies that take `extract`'s arguments by name; they take the new keyword only once a caller
  passes it (A-R3b-1).

## E5 fix pass (`00-e5-rulings.md`, R2/R3 «Fixed now»)

- **E5-B9-6:** LLR-5985.4's phase-bars clause is stated (R3a's rule by position) and gets its case
  row; the fix is `section_html` (`report_html.py`, slice unit 1).
- **E5-B9-10:** LLR-5985.7 and LLR-5985.8 added (HLR-5985; 24 LLR, 29 requirements); the fixes are
  `report_html.write_reports` (every page rendered and encoded before the folder or a file is
  touched) and `__main__.run_report` (`UnicodeError` caught as `OSError` is), both in R3b's files
  (R-E3-B9-22). The app's notice is R3a's LLR-5982.7.
