# E3 review — incR3 (R3a the view, R3b the H section), batch 2026-12-18-batch-02

Reviewer: E3, design and security lens, one round. Worktree `taskboard-wt/b9` at `509715b`
(base for trace `d6d9681`). Read: `incR3/01-requirements.md`, `e1-notes.md`,
`graph-baseline-R3.cw.md`, `graph-R3.cw.md`, `02-test-cases-R3.md`, `examples/`; `incR2/
01-requirements.md` and `e3-corrections.md` «For R3»; `00-e1-rulings.md` R-E1-B9-7..9;
`00-e3-rulings.md` (the owner's verdict, R-E3-B9-11..16); `evidence/postmortem-round-verdict.json`;
the round `prototypes/postmortem/round.html`; the callers in `taskboard/app.py`, `keymap.py`,
`modals.py`, `report_html.py`, `report_workspace.py`, `views.py`, `models.py`, `history.py`,
`__main__.py`; the canon rows HLR-3103, LLR-3103.1–.3, LLR-3104.1.

**Counts:** 0 BLOCKER · 8 MAJOR · 11 MINOR. Every MAJOR is `design-gap`: its ruling changes a
requirement (and the graph or the cases where named).

**The R3a / R3b boundary:** it holds by file ownership, not by dependency. See E3-R3-8.

---

## MAJOR

### E3-R3-1 — MAJOR · design-gap — «Download this view» breaks HLR-3103's promise, and the closed rows vanish from unfiltered downloads

- **Where:** LLR-5987.3 (`01-requirements.md:965-972`), graph `[Interface: workspace page]`
  («`reduce()` keeps the part only for kept projects», `graph-R3.cw.md:486`), LLR-5987.1/.2.
- **Evidence:**
  - The canon promises that the downloaded file «holds only the tasks the current view keeps»
    and that «only this file leaves the hidden data out» (`REQUIREMENTS.md:390`, HLR-3103). With
    the notes section off it strips `notes_html`, `notes_text` and the dropped mentions
    (`REQUIREMENTS.md:401`, LLR-3103.1; `report_workspace.py:746-753`).
  - The project part is one server-built HTML string. It holds task titles (ADDED and DATE SLIPS
    tables), roadblock texts and owner handles of the whole project. LLR-5987.3 reduces it only by
    project. Under a status, people, classes, dates or search filter, or with the notes section
    off, the downloaded file carries the titles and roadblock texts of tasks the view dropped.
  - Archived tasks are hidden by the default status filter (`report_workspace.py:198`,
    `STATUS_DEFAULT`). The 20-day sweep archives every done task (`models.py:1796-1821`), so the
    postmortem of any project closed more than 20 days ago carries hidden task titles even in a
    "no filter" download.
  - The reverse defect: `reduce` keeps a project only when a kept task uses it
    (`report_workspace.py:755`, `wl.p`). Campaña Globex has 0 tasks (`examples.json`
    `picker.lines.p-globex`), and long-closed projects have only archived tasks. So their «Closed
    projects» rows leave every downloaded view, filtered or not. The downloaded file does not «open
    on the same view» (HLR-3103).
  - LLR-5987.3's threshold (project filter on Acme alone) cannot tell «dropped by the filter» from
    «always dropped». Globex's row is gone in both cases.
- **Proposed ruling:**
  1. The project part travels in a download only when the postmortem chip is pressed and no
     filter other than `projects` is active (`activeKinds(view)` ⊆ {`projects`}). Otherwise
     `postmortem` is `null` in the saved file. This follows the precedent of the notes section and
     of `momentum`, which «only the server can derive» (`report_workspace.py:732`).
  2. The «Closed projects» rows follow the project filter (`view.p`), not the kept tasks. That
     applies to the live page, print and download. The rows carry no task text. Amend HLR-3103 and
     LLR-3103.1 to say so, and amend LLR-3104.1's «every printed count … kept tasks only» for the
     section's tiles. Both canon amendments go to the owner's review page.
  3. New thresholds: a status filter, a search filter and the notes chip off each give
     `postmortem` null with no Acme task title in the file. With no filter, the saved file holds
     the same three closed rows the page shows, Globex's included.

### E3-R3-2 — MAJOR · design-gap — R3 counts working days itself (R-E3-B9-15), in two places

- **Where:** LLR-5975.3 (`01-requirements.md:600-609`, «through the working day its planned
  size ends»); graph `stage_cells` (`graph-R3.cw.md:97-103`: `in: … Calendar cal`, «(`dates.
  add_workdays`)»); graph `section_html` / `_chart_svg` (`graph-R3.cw.md:428-452`: `in: … Calendar
  cal`); LLR-5985.3 («the actual … through its planned size and in `--soon` past it»).
- **Evidence:**
  - `examples/compute_examples.py:366` reads
    `size_end = (models_add(r.start, max(0, size - 1)) if CAL.is_workday(r.start) else …)`.
    `:380-382` defines it as `dates.add_workdays(d, n, CAL)`.
  - R-E3-B9-15 (`00-e3-rulings.md:219`) and R2's «For R3» (`incR2/e3-corrections.md:271`) say
    «R3 counts no working day itself».
  - `01-requirements.md:80` and R-E1-R3-13 (`e1-notes.md:85`) claim no working day is counted.
    The claim is false.
  - Two implementations would be written: R3a's `stage_cells` and R3b's `_chart_svg`. If they
    disagree with each other, the `┅` boundary drifts from R2's `delta` chip.
- **Proposed ruling:** R2's `StageRow` gains `size_end: date | None`, the working day on which
  the stage's planned size ends, counted from its `start` on the board's calendar. It is `None`
  with no start or no planned size. This is a small additive field: R2 is in E4, and the conductor
  rules the interface change. R3a and R3b read it by name, and neither takes a `Calendar`.
  - Drop `cal` from `stage_cells`, `section_html` and `_chart_svg`.
  - Add a cross-check case: for every stage of the fixture, the working days in
    `(size_end, closed]` equal `delta` when `delta` is positive.
  - If the conductor prefers no R2 change, record an explicit exception to R-E3-B9-15 for this one
    count. Put the count in one function that R3b imports from R3a (E3-R3-8), never in two.

### E3-R3-3 — MAJOR · design-gap — R2's `end_basis` is ignored: an inferred end is printed as the closing day

- **Where:** LLR-5974.1 (`01-requirements.md:544-550`), LLR-5973.4 (`▼` at «a closed project's
  end day»), LLR-5975.1 (`closed <±d> wd`), LLR-5985.1 (`report_h2_closed`), LLR-5986.1 (the
  «closed» cell). The seams list (`01-requirements.md:1083-1096`) does not read `end_basis`.
- **Evidence:**
  - R2 gives `end_basis` ∈ {`closed`, `last activity`, `today`} (`incR2/e3-corrections.md:283`;
    LLR-5930.4/.5, `incR2/01-requirements.md:427-437`).
  - App móvil's end is `2026-09-07`, basis `last activity`: no status record exists.
  - R3 still paints `· completed Mon Sep 7` and the ruler's `▼ closed`, plus `closed +1 wd`
    (`frames.p-app.196x62.head` / `.body[1]`). The H heading reads `completed Mon Sep 7, 2026`,
    and the «Closed projects» row's closed cell reads `Sep 7`.
  - A closed project with no activity has basis `today` (`end_day.globex_no_activity`). It would
    read `cancelled Fri Dec 18`: a closing day that never happened.
- **Proposed ruling:** R3 reads `end_basis`.
  - Basis `closed`: as now.
  - Basis `last activity`: the head reads `· completed — last activity Mon Sep 7`, and the ruler
    mark is labelled `▼ last activity`. The H heading and the closed cell carry the same words,
    for example a `~` and a key line under the table.
  - Basis `today` on a closed project: `· cancelled — closing day unknown`, with no `▼`, and the
    delta written as «to today».
  - Add `end_basis` to I-R3-1. Add thresholds on `frames.p-app.*.head`, on a basis-`today`
    variant, and on the App móvil closed row.

### E3-R3-4 — MAJOR · design-gap — an open project with no started stage prints `None`

- **Where:** LLR-5975.1 (the project chip `<actual>/<planned>wd` and the right part `<actual> wd
  so far`), LLR-5985.2 (tile `past the plan · {p} → {a}`). LLR-5974.4 covers only the head.
- **Evidence:**
  - R2's `Summary.actual_days` is «start through end day», so it is `None` with no start
    (`incR2/e3-corrections.md` `Summary`; R2's note «no start day — no stage of this project has
    started»).
  - The examples' painter formats it raw: `compute_examples.py:589-597` gives
    `f"{f.actual_days}/{f.planned_days}wd"` and `f"{f.actual_days} wd so far"`.
  - The H tile does the same at `:918`: `COPY["tiles"][0].format(p=f.planned_days,
    a=f.actual_days)`.
  - Result: `None/29wd`, `None wd so far`, `past the plan · 29 → None`.
  - This is the first state of every project the owner plans with `p` and opens with `r` (the
    verdict's «an open project too»). No case covers it: Initech has started.
- **Proposed ruling:** one `None` rule for every R3 format: chips, right parts, tiles, closed
  cells and the head's percent. An unknown count is `—`. The open chip of an unstarted project
  reads `—/29wd`, and its right part reads `not started · plan end <Mon D>`.
  - Add a fixture variant: Initech with its stages' starts removed. Its view rows and H tiles
    hold no `None` (a case per surface).
  - Add an NC: format `None` with an f-string, and the text `None` appears: RED.

### E3-R3-5 — MAJOR · design-gap — LLR-5982.8 is false: five seat actions and their palette rows act over the postmortem

- **Where:** LLR-5982.8 (`01-requirements.md:816-822`), its nine arms (`02-test-cases-R3.md`
  LLR-5982.8/1–9), `e1-notes.md:151` («`ctrl+p` … refuses every row but `q`»), graph
  `TaskboardApp.check_action` (`graph-R3.cw.md:369-375`).
- **Evidence:**
  - `check_action` returns early for `agenda_all`, `people_directory`, `marks_manager`,
    `added_list` and `capture`. Any non-modal stack lets them act (`app.py:3223-3228`). That
    return comes before the screen tuple the graph extends (`app.py:3229-3239`).
  - `palette_run` runs exactly these over a non-text screen (`PALETTE_SCREEN_KEYS`,
    `app.py:2988-2989`, `:4448`).
  - The postmortem is a full `Screen` with no text field, unlike the Plan. So `A`, `@`, `%`, `N`
    and `n`, and their palette rows, open the agenda, the directory, the classes, the added list
    and the capture view over it. The nine arms test `s g F y p r 1 q ^p` and miss all five.
- **Run (stand-in `Screen` added to the tuple exactly as the graph changes it;
  `/tmp/r3probe/test_r3_probe.py`, the real app on `tests/plan_keep_fixture.py`'s board):**

  ```
  KEY 'A': ['Screen', 'Probe'] -> ['Screen', 'Probe', 'AllBoardsAgenda']
  KEY 'at': ['Screen', 'Probe'] -> ['Screen', 'Probe', 'PeopleDirectory']
  KEY 'percent_sign': ['Screen', 'Probe'] -> ['Screen', 'Probe', 'MarksManager']
  KEY 'N': ['Screen', 'Probe'] -> ['Screen', 'Probe', 'AddedList']
  KEY 'n': ['Screen', 'Probe'] -> ['Screen', 'Probe', 'CaptureView']
  KEY 's': ['Screen', 'Probe'] -> ['Screen', 'Probe']
  PALETTE agenda_all: stack ['Screen', 'Probe', 'AllBoardsAgenda'] notices []
  PALETTE capture: stack ['Screen', 'Probe', 'CaptureView'] notices []
  PALETTE kanban_sort: stack ['Screen', 'Probe'] notices ['Sort works on the board — esc leaves this screen first.']
  11 passed in 7.62s
  ```

  The agenda's `enter` is safe: `open_on_board` pops every pushed screen first (`app.py:1113`).
  So no stale-postmortem `H` crash follows.
- **Proposed ruling:** choose one.
  - **(a), recommended:** the postmortem behaves like the other full screens. Amend LLR-5982.8 to
    «but `quit`, `command_palette` and the five screens of `PALETTE_SCREEN_KEYS`». Add arms: `A`
    opens the agenda over the postmortem and `esc` returns to it, scroll kept; the palette's `n`
    opens the capture view. This adds nothing to guard.
  - **(b):** make `PostmortemView` a `ModalScreen`, as `PresentScreen` is (`app.py:262`), so the
    shipped rule refuses the five. Keep the nine arms and add the five.
  - Either way, correct e1-notes §5.

### E3-R3-6 — MAJOR · design-gap — the owner's standing rule: the postmortem's own keys have no `?` legend, lose their words at 80×24, and the palette contradicts them

- **Where:** LLR-5973.5 (`01-requirements.md:520-526`, «at 80×24 the words of `H` and `o`
  dropped»), `e1-notes.md:149-151` («`?` on the postmortem does nothing»), LLR-5972.2 /
  `seat.palette_help`, R-E1-R3-3.
- **Evidence:**
  - At 80×24 the key line is
    `esc Close   tab / ⇧tab Next / previous section   ↑↓ pgup pgdn Scroll   H   o`
    (`frames.p-acme.80x24.key_line`). `?` is the seat's `legend`, refused by the held seat, so
    the owner has no way to learn on screen what `H` and `o` do. `H` means something different
    here than on the board.
  - The closest precedent, the presentation, cited by R-E1-R3-3 for `x`/`o`, has `? these keys`
    (`keymap.py:312`, `PresentKeys`).
  - Over the postmortem, the palette's `H  Report` refuses with «Report works on the board — esc
    leaves this screen first.», and `o  URL` with «URL works on the board…»
    (`keymap.refuse_screen`, run below). Yet the postmortem's own `H` writes a report and its `o`
    opens one.
  - Over the `P` list, the palette's `r  Postmortem` refuses with «works on the board», while `r`
    acts there. `palette_help` reads «works in Gantt or Kanban» and omits the `P` list.
  - The owner's words: «revisa bien como escribirlos o manejarlos porque tenemos bindings que
    aplican según la vista» (COMMISSION).
- **Run:**

  ```
  o open_url | URL works on the board — esc leaves this screen first. |
  H report_export | Report works on the board — esc leaves this screen first. |
  as designed 78 76 'esc Close   tab / ⇧tab Next / previous section   ↑↓ pgup pgdn Scroll   H   o'
  shorter words 78 71 'esc Close   tab / ⇧tab Section   ↑↓ j k pgup pgdn Scroll   H Report   o'
  ```

- **Proposed ruling:**
  1. `?` on the postmortem opens its keys, as the presentation's `?` does. The keys are generated
     from the same pairs as the key line, so one list feeds both.
  2. Shorter words, so every key keeps its word at 80×24: `tab / ⇧tab Section`, `H Report`,
     `o Open`. List `j k` in the scroll pair, since they act too.
  3. Over the postmortem, the palette's `H` row runs the postmortem's report, or its refusal text
     names it («On the postmortem, H writes this project's report»). Over the `P` list, the `r`
     row runs the list's `r`. `palette_help` reads «works in Gantt, Kanban or the P list».
  4. Add a case per surface: `?` on the postmortem, the key line at 80×24, the palette's `H` and
     `r` over the postmortem and the `P` list.

### E3-R3-7 — MAJOR · design-gap — the XSS lens is untested: no HTML payload in any hostile input, a vacuous NC, no page run

- **Where:** HLR-5985's NC (`01-requirements.md:320-321`, «the hostile `<b>` becomes an
  element»), LLR-5985.6 (`:928-934`), LLR-5981.4, the P file's cases (`02-test-cases-R3.md`,
  TC-7483..7486).
- **Evidence:**
  - The hostile project's strings are Rich-markup and control-byte payloads only:
    `hostile.markup_payloads` = `['[b]Hostil[/b]', '[@click=quit]x', ':smile:', '\x1b[31m',
    '\x07']`. `compute_examples.py:887-911` puts no `<`, `&` or `"` in any name, stage, roadblock,
    owner or title.
  - So TC-7480's NC (insert a text unescaped) passes anyway. No `<b>` exists to become an element,
    so the NC is vacuous.
  - The hostile project is compiled with `records=[]` (`:907`): no hostile text ever reaches the
    DATE SLIPS or ADDED tables.
  - No P case opens a postmortem section, a closed row or a downloaded view of hostile data in
    Chromium. The shipped workspace tests do this for every other sink, counting `dialogs` and
    `window.__x` (`tests/report_fixture.py:32-40`, `tests/test_report_workspace.py:356-367`).
- **Server side, checked:** `esc` and `embed_json` hold against HTML payloads. This supports the
  design; it does not replace the page run.

  ```
  '&lt;img src=x onerror=window.__x=5&gt;'
  '&quot; onmouseover=&quot;window.__x=7'
  '&lt;/script&gt;&lt;script&gt;window.__x=6&lt;/script&gt;'
  '&lt;!--&lt;script&gt;'
  'a[31m2Jb'
  {"postmortem":{"kind":"project","project":"dev:p","html":"\u003csection id=\"s-postmortem\"\u003e\u003ch2\u003e\u0026lt;/script\u0026gt;\u0026lt;b\u0026gt;x\u003c/h2\u003e\u003c/section\u003e"}
  False False
  ```

- **Proposed ruling:**
  - Add HTML payloads to the hostile fixture: `<img src=x onerror=window.__x=5>`,
    `</script><script>window.__x=6</script>`, `" onmouseover="window.__x=7`, `<!--` and `&amp;`.
    Put them in the project name, a stage name, a task title (an added task and a slipped task, so
    the hostile board gets R1-written history), a roadblock text, an owner handle and the board
    name.
  - Re-point HLR-5985's NC at a payload that does become an element.
  - Add a P case on the hostile project's report, the all-projects report and its downloaded
    view, opened in Chromium:
    - `window.__x` is undefined and `dialogs` is 0;
    - `#s-postmortem` holds no `img`, `script` or `on*` attribute;
    - each payload is visible as text.

### E3-R3-8 — MAJOR · design-gap — the R3a / R3b split leaks both ways; the integration order cannot be «R3b first»

- **Where:** R-E1-B9-7, R-E1-R3-1 (`e1-notes.md:11-29`, «R3b integrated first or together»),
  §6 rows 1 and 15–16 (`01-requirements.md:1029`, `:1043-1044`), LLR-5985.3 («the axis span of
  LLR-5973.3»), LLR-5984.6 (`copy.refuse_failed`), LLR-5982.5 / TC-7460.
- **Evidence:** R3b needs R3a's code.
  - LLR-5985.3 draws «on one day scale from the axis span of LLR-5973.3»: `axis_span` lives in
    `postmortem_view.py`.
  - The `┅` boundary needs the size end (E3-R3-2), and the per-stage `▲`/slips/added tallies are
    R3a's `per_stage` rule.
  - LLR-5984.6 prints `copy.refuse_failed`, an R3a constant (§6 row 1). So do the kind labels and
    the scope words.
  - The graph draws no edge from `section_html` / `_chart_svg` to any of them. Each is either
    imported, which makes R3b wait on R3a, or duplicated, so the view and the H section can drift
    while US-5907 says «the same compilation».
  - The other direction: R3a's TC-7460 asserts `<section id="s-postmortem">` in the written file,
    so it is RED until R3b lands (`e1-notes.md:27`).
  - The `extract` change (R3b) also changes the cost of R3a-owned callers (`app.py:762`,
    `:4511`) and the CLI (`__main__.py:213`, owned by neither); see E3-R3-14.
- **Proposed ruling:** the split holds by files, and these seams are named.
  1. `postmortem_view.py` exports the pure names R3b imports: `axis_span`, the copy constants,
     the per-stage tally, and the size-end reader if E3-R3-2 keeps it in R3. R3b imports them and
     never re-implements them.
  2. The order is R3a, then R3b, never R3b first.
  3. TC-7460/1 asserts only the written file, its name and the toast in R3a. The `<section
     id="s-postmortem">` arm moves to R3b's H file as an integration case.
  4. Any edit to `app.py` or `__main__.py` that E3-R3-14 needs belongs to R3a. `__main__.py`
     would be a seventh file and needs the conductor.

---

## MINOR

### E3-R3-9 — MINOR · design-gap — sums of R2's rows where R2 gives the total; the scope contradicts LLR-5976.1

- §1 says R3 «sums R2's rows only where R2 gives no total (none today)» (`01-requirements.md:
  80-81`).
- LLR-5976.1 (`:621-626`) and R-E1-R3-13 (`e1-notes.md:85-88`) say the ROADBLOCKS rule sums the
  rows.
- The H tiles sum the rows too (`compute_examples.py:919-920`), though R-E1-R3-13 says «R3b reads
  the summary». The added count is `len(rows)`, not `Summary.unforeseen`.
- **Ruling:** read `Summary.roadblocks`, `days_open`, `days_silent` and `unforeseen` in the rule,
  the tiles and the ADDED tail. Delete the sums and keep §1 as written.

### E3-R3-10 — MINOR · design-gap — data R2 leaves out is never told; an unreadable file reads «1 history lines skipped»

- R2 counts `skipped_entries` (entries out of reach, `hostil` 2) and `Phases.left_out` (moves
  into a deleted phase). R3 shows neither (the seams at `01-requirements.md:1083-1096`).
- R2 asks R3 to show the reader's count **beside** `skipped_records`
  (`incR2/01-requirements.md:1071`). R-E1-R3-14 sums them instead.
- A file the reader cannot open gives `([], 1)` (LLR-5970.6). The foot then says `1 history lines
  skipped`: a wrong plural, and the wrong fact, since the whole file was unreadable.
- **Ruling:**
  - The foot names each count once, pluralised: `· 3 history lines skipped`, `· 2 entries out of
    the calendar's reach`, `· 1 phase move into a removed phase`.
  - With no record and skipped ≥ 1, it reads `· the history could not be read`.

### E3-R3-11 — MINOR · design-gap — per-stage tallies use today's board, not R2's reconstruction

- `stage_rows` attributes task slips and added tasks by the task's **current** stage
  (`graph-R3.cw.md:117`; `compute_examples.py` `task_stage`).
- A task moved to another project or deleted is counted on no stage. A stage's `+n added` and
  `n slips` then do not add up to the section totals, and nothing says so.
- These are counts R3 draws that R2 does not carry (R-E3-B9-15).
- **Ruling:** either R2 adds `StageRow.roadblocks / slips / added`, or the right part's rule
  states «by the task's stage today», with a case where a moved task drops out.

### E3-R3-12 — MINOR · design-gap — the axis cuts long projects and drops marks outside its span

- `views.gantt_axis` starts at `lo` when even 7 days a cell cannot hold the span
  (`views.py:2485-2493`). At 80×24 the field is about 51 cells, so a project longer than about
  357 days loses its **end**: the `┤`, the `▼` and the closing stages.
- `axis_span` ignores roadblock and added days (LLR-5973.3, `01-requirements.md:504-512`). A
  roadblock logged before the first stage starts, or a task added after the close, is drawn with
  no `▲` or `+`.
- A typo'd stage end (`2062`) that is later fixed is a slip value, and it stretches the axis for
  decades.
- **Ruling:** state the overflow behaviour (anchor on `hi` and mark the cut start with `◂`), and
  include the roadblock and added days. Clip slip values more than one axis-width past `hi` with
  `▸`. Add a case at 80×24 with a 2-year project.

### E3-R3-13 — MINOR · impl — three copy slips

- `copy.deleted` = `(deleted task)` is used for every `None` slip title (LLR-5979.2). A removed
  stage's end slip (scope `stage`) then reads `(deleted task)`. R2 asks R3 for words for «a
  deleted task or a removed stage» (`incR2/01-requirements.md` seams). Use `(removed stage)` for
  scope `stage`.
- `✓ r` marks every completed project (LLR-5971.5). On a completed project with no stage, `r`
  refuses. Mark only completed projects with a stage.
- `refuse_no_stages` ends «— p plans them». From the `P` list `p` refuses, because the Plan is
  kanban-only (`app.py:7639`). Over the list, say «focus it in the kanban and press p».

### E3-R3-14 — MINOR · design-gap — deck exports compile postmortems they never render

- `extract` gains the part for every caller: the presentation's `x` (`app.py:762`), `H` with
  only the deck chosen (`app.py:4511`) and `--report deck` (`__main__.py:213`). LLR-5987.5 proves
  the deck ignores it.
- The cost is up to 1 s a project, and 0.25 s per closed project for the all-projects deck.
- In a lens, `x`'s proxy lanes keep the open board's path. Origin-board projects are then
  compiled against the wrong history: the result is wasted, never shown.
- **Ruling:** build the part only when a workspace page is written. Use an `extract(…,
  postmortem=True)` flag that the deck-only callers turn off, or compute the part in
  `write_reports` for the `workspace` kind.
  - The two spies with a fixed `extract` signature need the new keyword:
    `tests/test_lens_app.py:1513`, `:2151`.
  - The callers are R3a's (`app.py`) and the CLI's (E3-R3-8 point 4).

### E3-R3-15 — MINOR · impl — only the compile is guarded

- LLR-5984.6 catches a raising **compilation**. A raise in `section_html` or `closed_row_html`
  still kills the `H` export of every project.
- `postmortem_report` calls `extract` outside `_write_report`'s `OSError` guard
  (`app.py:4517-4534`). Any other exception there reaches the app.
- **Ruling:** guard compile and build per project, with the same paragraph. The NC makes
  `closed_row_html` raise for `p-app`; the two other rows stay whole.

### E3-R3-16 — MINOR · design-gap — «Closed projects» against the round; a stageless closed project

- The round proposed «una fila y sus cuatro números» per closed project (`round.html`, the H
  section).
- R3b has five number columns plus the closed day (`copy.closed_head`). This deviation is not in
  R-E1-B9-8's list for the review page.
- A completed project with no stage gets a row of `—` (LLR-5984.4), while the view refuses it
  (LLR-5970.4).
- **Ruling:** list the columns on the review page. Exclude stageless projects from the table, as
  the view does (prefer removing). Otherwise pin their `—` row with a case.

### E3-R3-17 — MINOR · impl — the head's percent with a planned size of 0

- `round(100 × delta / planned)` is unguarded in LLR-5974.1. The examples' code writes `+0%`
  for planned 0 (`compute_examples.py` `head`).
- **Ruling:** write no percent with planned 0, under E3-R3-4's `None` rule.

### E3-R3-18 — MINOR · addendum for E4 — the all-projects `H` freezes the UI with no total ceiling

- R-E1-B9-9 accepted 0.25 s **per** closed project, archived included, on the UI thread
  (`_on_report_chosen`, `app.py:4505-4515`).
- The 20-day sweep makes closed projects accumulate. 40 of them on a 50,000-record board could
  take about 5–10 s with no feedback.
- Measured here: R1's every-kind read of 50,000 records (6.1 MB) takes **0.305 s** best of 6 on
  Linux. The 1 s open bound (LLR-5983.1) has about 2× headroom on Linux. windows-latest is
  unmeasured.
- **Ruling:** the TIMING lines of TC-7464 and TC-7489 are read on the Windows CI at E4. If a
  total passes 2 s, the shared pass (I-R3-4) goes back to the conductor.

### E3-R3-19 — MINOR · impl — test-case marks

Re-checked against the file's own definition:
- LLR-5981.4/5 (the markup census, a static scan) supports the requirement but does not show the
  painted screen. Mark it `partial`.
- LLR-5987.3/1 is `full`, but its threshold cannot fail for the right reason (E3-R3-1).
- LLR-5982.8/1–9 miss the five acting keys (E3-R3-5).
- TC-7460/1 is R3a's but depends on R3b (E3-R3-8).

The other 297 marks are consistent: V and P rows are `full`, U layer-0 rows are `partial`, and
the U seat and README rows are `full` because the seat and the README are the route.

---

## Checked, no finding

- **R2's field names.** Every name R3 reads exists in R2's final shape (`incR2/e3-corrections.md`
  «For R3»). R3 reads none that R2 lacks. The missing reads are `end_basis` (E3-R3-3),
  `skipped_entries` and `left_out` (E3-R3-10), and the `Summary` totals (E3-R3-9). The active
  stage's `so_far − planned` is a subtraction, not a working-day count: R2's `delta` is `None`
  there (`initech` `i2`).
- **`r` is free.** No `r` in `KEYMAP`, `BINDINGS` or any screen. `ProjectPicker`'s `OptionList`
  binds no `r`. With the entry strip open, `r` is typed (LLR-5972.1). The App's priority
  `cursor`/`tab` bindings are refused by the held seat and fall to the screen's own bindings
  (Textual 8.2.8 `run_action` → `check_action`). A subclass binding replaces Screen's `tab`
  (`dom._merge_bindings`).
- **Windows.** `r` and `⇧tab` reach the app, and Windows Terminal's palette is `ctrl+shift+p`.
  The report lands in `<board dir>/reports/`, and same-day files are overwritten, as shipped
  (`report_html.write_reports`).
  - The slug is alnum-or-dash and at most 40 characters. A hostile name gives
    `b-hostil--b----31mcon----xxxxxxxxxxxxxxx`, so no reserved name or separator can occur.
  - `o` uses `os.startfile`, and a failure is a notice.
  - Text-mode writes turn LF into CRLF only in the page shell. The data travels as escaped JSON.
- **Control bytes.** `_plain_line` uses `strip_controls`, which drops C0 except tab and LF, DEL
  and C1 (`models.py:530-540`). It covers ESC, BEL and CSI (U+009B).
- **The page shell.** `PRISTINE` is captured first (`report_workspace.py:161`). `embed_json` and
  the download's `scriptSafe` escape `< > &`. The section slot in `SHELL` is empty. LLR-3102.1's
  amendment is the right place.
- **The calendar.** The foot's codes are `staged_calendar`, which falls back to `MX, US` exactly
  as `board_calendar` does. The weekend is fixed at {5, 6}, so Monday to Friday week cells are
  right.

## Checks run (pasted above, plus these)

```
$ trace_check --req incR3/01-requirements.md --base d6d9681 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR3/01-requirements.md
trace_check: 2 US, 109 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 102 gap(s)
$ codewire_lint graph-baseline-R3.cw.md ; graph-R3.cw.md
not read=0 nodes=34 entities=7 edges=17
not read=0 nodes=52 entities=11 edges=63
$ every-kind read, 50,000 R1 lines (phase / date / stage_changed), best of 6, GC off
bytes 6103099
every-kind read 50k: records 50000 skipped 0 best of 6 0.305 s
```

Every Python run used `HOME=$(mktemp -d)` and `PYTHONDONTWRITEBYTECODE=1`. The probe lives in
`/tmp/r3probe/`, outside the repository, and `git status` is clean.

## Checks not run, and why

- **R2's real `taskboard/postmortem.py`:** it does not exist at `509715b`. The field reads were
  checked against R2's mirror and its «For R3» table only.
- **The postmortem view and the H section:** no code exists (E3). The seat-leak run used a
  stand-in `Screen`, and the escaping run used the shipped `esc` and `embed_json` on hand-built
  strings. Neither runs R3's painters.
- **Headless Chromium on a hostile postmortem page:** there is no section HTML to open yet. The
  page-level XSS check is E3-R3-7's new case.
- **windows-latest timings and a real Windows Terminal pass:** there is no Windows machine here.
  E3-R3-18 routes this to E4's CI and the batch-end pass.
- **R3's `compute_examples.py`:** not re-run. Its output was read only, and it writes
  `examples.json`, which this review must not change.
