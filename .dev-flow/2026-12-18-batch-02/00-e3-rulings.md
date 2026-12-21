# E3 rulings — batch 2026-12-18-batch-02 (conductor, 2026-12-18)

Reviews, one round each:
- `incR0/e3-review.md`: 0 BLOCKER, 8 MAJOR, 12 MINOR.
- `incR1/e3-review.md`: 0 BLOCKER, 3 MAJOR, 9 MINOR.
- `incR2/e3-review.md`: 1 BLOCKER, 7 MAJOR, 8 MINOR. R2's rulings wait for the owner's verdict on
  the R3 round, because E3-R2-7 and E3-R2-8 depend on it. Its section is added then.

**Default ruling:** every finding of R0 and R1 is accepted with the reviewer's proposed ruling,
except where a ruling below changes it. MAJOR findings are corrected in the requirements, the
graph, the cases and the examples. MINOR findings are fixed in place when small, otherwise they go
to E4 as addenda.

## R0 (split into R0a / R0b by R-E1-B9-1)

- **R-E3-B9-1, the split in the records (E3-R0-1).**
  - The corrector creates `incR0a/` and `incR0b/`. Ids are kept, and new R0b ids start at
    HLR-5960 / TC-7060.
  - Each test case moves to its own increment's test file: TC-7036 and TC-7042 go to R0b.
  - TC-7043 compares only the line its own increment changes.
- **R-E3-B9-2, letters typed as text are never run from the palette (E3-R0-6).** Over the capture
  pad and the Plan screen, the palette runs no command whose key is typed text there. Of the
  board's commands, only `q` runs, and it keeps its quit question. The others refuse with the
  copy the reviewer proposed. The commands are removed, not guarded.
- **R-E3-B9-3, the tray's working days (E3-R0-2/3/4, R-OWN-9-2).**
  - A roadblock's days without follow-up count working days on its own board's calendar, written
    `<N>wd silent`. `0wd silent` is valid.
  - This amends LLR-5810.3 and LLR-5810.7.
  - The count is arithmetic, at most 1 ms per roadblock on the far-past case.
  - The same roadblock's chips on the stage gantt move to `wd` too. They belong to R0b, so the owner
    sees one unit everywhere, as he chose.
- **R-E3-B9-4, the one-cell stage form (E3-R0-7).** It is used only where a single stage owns the
  row. The Plan's lone `╴` (E3-R0-8) gets its requirement in R0b.
- **R-E3-B9-5, Spanish search words, accent-blind (E3-R0-5).** Each command is found by its
  English name and its listed Spanish words, ignoring case and accents.
  - The list is R-E1-B9-1's: `avisos`, `bandeja`, `plan`, `nuevo proyecto`, `postmortem` and the
    Spanish names of each view.
  - R3 adds its own words.
- **Windows Terminal's own `ctrl+p`.** Windows Terminal's default command-palette key is
  `ctrl+shift+p`, so `ctrl+p` reaches the app. The owner's Windows pass confirms it, and it is a
  row of the batch-end checklist.

## R1

- **R-E3-B9-6, the `status` and `project_date` kinds (E3-R1-1).** They implement I-R2-2 and
  R-E1-B9-3. R1 grows to 84 requirements, which is accepted (R-E1-B9-2 amended). R2 reads both.
- **R-E3-B9-7, `ensure_ascii=True` in both writers (E3-R1-2).** A lone surrogate never drops a
  record. The privacy test decodes each line before it searches.
- **R-E3-B9-8, the cap and failures are always told (E3-R1-3).**
  - Every refusal and every failure is counted.
  - A last-failure text is kept, and a success never clears it.
  - The notice shows at the next repaint.
- **R-E3-B9-9, how I-R2-1 is read.** R2 reads exactly what R1's every-kind reader returns, in the
  shapes `incR1/01-requirements.md` defines. No other record shape is a fixture input
  (E3-R2-1).
- **R1's MINORs:**
  - **Accepted as stated:** team-config changes are recorded at the owner's next write, and the
    record says so.
  - **Fixed:** the flow view reads the history once per paint, not twice, and reuses an unchanged
    file by its size and modification time.
  - **Fixed:** a two-process append test is added and runs on windows-latest.

## R1 correction pass (`incR1/e3-corrections.md`)

- All 12 findings are applied. R1 has 85 requirements, which is accepted: LLR-5925.4 carries the
  MINOR that was ruled fixed.
- **R-E3-B9-10, phase lines keep their shape (E3-R1-10, also E3-R2-2).**
  - Phase-move lines never carry `project`, old or new: they keep today's shape (R-E1-B9-5,
    R-E3-B9-9).
  - R2 attributes each phase move to the project the task belonged to on that day. It
    reconstructs that from R1's reassignment records (the `project` kind's `from`/`to` per task).
    When there is no reassignment record, it uses the task's current project.
  - This settles E3-R2-2 without a new field.

## R0 correction pass (`incR0a/`, `incR0b/`)

- All 20 findings are applied. R0a has 47 requirements and R0b has 39.
- **Accepted:**
  - the stage gantt's follow-up cell grows from 19 to 21 cells under 100 columns, so `5wd` is never
    cut (LLR-5961.3). The review page shows it.
  - Textual's `Quit`/`Maximize`/`Minimize` leave the palette, because the app's own `q` is listed.
  - `B Boards` is not listed over the boards home.
- **Backlog:**
  - **B9-2:** the open-age `since…·Nd`, the `strip.py` echo and the RETRO facts stay in calendar
    days. The owner's choice («Hábiles en ambos») named the tray and the postmortem. Full
    consistency is offered to him at the batch end.
  - **B9-3:** in the lens, another board's roadblock is counted on the open board's calendar. The
    fix needs `lens.py`, a fifth file.
- **E3-R0-16:** the R3 round promises a help line the palette will not show. R3's E1 writes the real
  rows (the round is throwaway).

## E4 findings of R1 (for the R1 integrator)

- **R-E4-B9-1, the `d` route writes 3 records.** The default cascade moves Checkout too, so the
  real route writes 3 records. The examples' `routes.when_strip` and `due_undo` are regenerated
  on the integrated tree, never retyped.
- **R-E4-B9-2, a failing snapshot is counted once per load (LLR-5917.3).** The Board guards its
  own baseline call. The implementer's `_take_baseline` already does this, as recorded in the R1
  implementer's deviations.
- **R-E4-B9-3, `types` is allowed.** `history.py` may import `types`. LLR-5924.1's allowed set
  gains it, or the code avoids it; the integrator picks one and records it.

## E4 findings of R0a: law-guard changes named exactly (R-OWN-9-1 requires them)

- **R-E4-B9-4, `test_english` TC-206.** `Key.words` values are search words, which are data and not
  copy, like the existing `KIND_WORDS` exemption. The guard exempts the `words=` field of `Key`
  rows in `keymap.py`, and nothing else.
- **R-E4-B9-5, `test_keymap`.** `^p` is universal but not on the bar (LLR-5905.1).
  - `test_the_universal_keys_are_first_and_last_to_go` and
    `test_at_a_normal_width_nothing_is_dropped_at_all` read a `RAW_UNIVERSAL` that excludes
    `bar=False` rows.
  - `test_the_palette_includes_palette_only_globals` reads `palette_rows`.
  - No other assertion in these tests changes.
- **R-E4-B9-6, `test_markup_census` TC-404.** `OptionList` leaves the required sink list, because
  the retired `CommandPalette` was its last user. If an `OptionList` comes back, the sink returns
  with it.
- **R-E4-B9-7, the integrator's re-baselines with a comment naming this ruling.**
  - `test_tray_keys.py:303` changes to 76.
  - `test_added_list.py` TC-4321's Global line starts with `^p`.
  - The integrator reads `test_colour_budget_app.py` TC-204's reason and rules it.
  - README `## Keys` gains the `ctrl+p` row (LLR-5905.5).
- **A-R0a-4,** whether a Spanish word not listed should still find a command, goes to the owner at
  the batch end. Until then, only the listed words find commands.
- **R-E4-B9-8, `palette_commands` callers and unlisted re-baselines (R0a tester's
  `e4-tester-unlisted.txt`).** The integrator moves the 11 callers of the removed
  `palette_commands` to `palette_rows`, with their assertions unchanged in meaning. It re-baselines
  the following, each with a comment naming this ruling:
  - `test_added_list` TC-4321;
  - `test_tray_keys:303`;
  - `test_plan_keep_app` TC-6861 ×3 and AT-5851, where the label is `New project`.
- **R-E4-B9-9, the E1 audit's off-by-one.** The audit (`probe_r0.invoke`) recorded the row above
  for 38 choices. The tests compare against each key's own press, never against the audit's
  outcome column. The audit table in `incR0/e1-notes.md` gets a note.
- **R-E4-B9-10, the R0b tester's findings.**
  - **LLR-5961.3, confirmed:** under 100 columns the 21-cell follow-up cell applies to every OPEN
    ROADBLOCKS row, followed or silent, so the column stays aligned.
  - **AT-5961:** accepted on a board whose log starts at the roadblock. Views 1/2 show the first
    `PRESENT_ENTRY_MAX` entries, which is the shipped rule.
  - **`wd.board_holiday`:** read from the script's source. The integrator adds it to
    `examples.json` on the next regeneration.
- **The R0+R1 integration** (`evidence/e4-integ-r0r1.md`) is GREEN: 2,924 passed. The only failure
  is AT-4656, which fails on base too and passes on the Windows CI.
  - The conductor's re-run gave 1,028 passed and 4 skipped.
  - The integrator's own rulings R-E4-B9-I1..I4 are accepted.
  - The `load` baseline fix (R-E4-B9-2) is accepted.
  - R-E4-B9-3 is decided: no `types` import.
- **For the canon fold:**
  - LLR-5911.2's `when_strip` writes 3 lines.
  - LLR-5851.3's README row reads `New project / Projects`.

## Mutant battery R0a+R0b+R1 (first pass, `evidence/e4-mutants-b9.md`)

- **Result:** 138 mutants, 124 killed, 8 survived, 1 n/a; every anchor matched exactly once.
  - The n/a is 5903.8: Textual's own `CommandPalette` closes the palette.
- **R-E4-B9-11, the survivors go to the mutfix pass.** Each gets a test that is RED with its mutant
  and GREEN without:
  - **5902.6:** call `search('   ')` directly, because Textual strips the input first.
  - **5960.8:** a recount that must come from the write stamp, not from reopening with `y`.
  - **5914.2:** one entry leaves and another arrives in the same write.
  - **5915.2:** a task moves between two real projects.
  - **5920.5:** a deep-nesting line under `LINE_MAX` reaches `json.loads`.
  - **5922.2:** an unknown kind whose fields pass the checks.
  - **5909.5 is equivalent on today's data:** the widest Legend line already forces the stack.
    TC-7042's data guard stays, and the mutant is recorded as equivalent.
- **R-E4-B9-12, mutfix result** (`evidence/e4-mutfix-b9.md`, re-run appended).
  - 7 survivors are now killed by new tests, which change test files only.
  - **5909.5 is not equivalent:** at 80×24 in the chainmap, the Example line forces the stack. It
    is recorded as killed by TC-7038 and AT-5909. The first pass ran it only under `-k tc_7042`,
    and R-E4-B9-11's "equivalent" is withdrawn.
  - **Re-run:** 136 killed, 1 n/a (5903.8), and 5909.5 killed under TC-7038.
  - **5920.5's deep line runs on a fixed 4 MiB thread stack.** Its Python 3.12 behaviour is
    reasoned, and the CI (3.12) confirms it.
  - The six new tests get their case-table rows at the canon fold.

## The owner's verdict on the R3 round (2026-12-19, `evidence/postmortem-round-verdict.json`)

- **The view:** variant A, «un informe, un eje».
- **The key:** `r`. It gets its palette row and its `?` legend row (the standing rule).
- **The `H` section:** as shown.
- **An open project** also opens its postmortem, as numbers to today.
- **The all-projects `H` report** gets a «Closed projects» table, one row per project.
- **All eight metrics:**
  - plan against actual per stage;
  - roadblocks, with count and days open;
  - days without follow-up;
  - roadblocks by owner;
  - entries by kind over time;
  - unforeseen tasks;
  - date changes;
  - phase times and lead time.
- **R3 is built with these choices.**

## R2 (`incR2/e3-review.md`: 1 BLOCKER, 7 MAJOR, 8 MINOR), ruled with the verdict

- **Default ruling:** every finding is accepted with the reviewer's proposal, except where a ruling
  below changes it.
- **R-E3-B9-11, the fixtures come from R1's reader (E3-R2-1, BLOCKER).**
  - An R1-era record is any record whose shape R1's every-kind reader returns as `kind`-ful, or a
    `phase` record with `undo: true` (R-E3-B9-9).
  - Every fixture is built through `history.read(every_kind=True)` on lines R1 writes. A test case
    reads through it.
  - The "no data before <date>" notes appear in the app.
- **E3-R2-2:** settled by R-E3-B9-10, which reconstructs a task's project per day.
- **R-E3-B9-12, `plan.stage_days` is public (E3-R2-3).** `finished_stages` calls it, and TC-7223/1
  (a `git diff` that fails in CI's shallow checkout) is withdrawn.
- **E3-R2-4:** the project's own start and due slips are computed from R1's `project_date` kind.
- **E3-R2-5:** an undone phase move (`undo: true`) cancels the move it undoes. A stay is never
  split by an undo.
- **R-E3-B9-13, the `records=None` branch is removed (E3-R2-6).** R1's reader never raises. A file
  it cannot read gives empty records plus its own notice, and the postmortem shows "no data".
  I-R2-4 is withdrawn.
- **R-E3-B9-14, the round's definitions win (E3-R2-7).** The owner approved variant A with its
  definitions list:
  - the plan is the plan as kept, not the last edited dates;
  - "over" is measured against the planned size;
  - silent days use the tray's rule, in working days (R-OWN-9-2);
  - a slip is any later end or due date, cascaded moves included;
  - lead time runs from Next to Done, with the median and p90 per phase.
- **R-E3-B9-15, the result shape feeds variant A, the `H` section and the «Closed projects» table
  (E3-R2-8).** R2's `Postmortem` carries every count R3 draws, so R3 counts no working day
  itself:
  - project plan against actual;
  - «started N wd late»;
  - an active stage's running days;
  - per roadblock: its follow-up days and its silent spans;
  - the chain of due-date values;
  - the summary row for «Closed projects».
  - For an open project, today is the end (owner: «sí» to an open project).
- **The MINORs** are fixed in place, or go to E4 as addenda.
- **R2's correction pass** (`incR2/e3-corrections.md`): all 16 findings applied, 79 requirements.
  - **R-E3-B9-16, a project's start change is not a slip.** R-E3-B9-14 wins over E3-R2-4's wording.
    A slip is a later end or due date, as the round shows. A moved project start shows as
    «started N wd late».
  - The pinned rules are accepted:
    - p90 is the nearest rank;
    - lead time starts at the first move into a middle phase.
  - The divergences R2 listed outside R-E3-B9-14 (stage actual, the unforeseen cut, owner order,
    silence end) stay as R2 has them. The review page shows them.
  - From now on, `trace_check` for R2 and R3 runs with `--base d6d9681`.

## R3 (`incR3/e3-review.md`: 0 BLOCKER, 8 MAJOR, 11 MINOR)

- **Default ruling:** every finding is accepted with the reviewer's proposal, except where a ruling
  below changes it. The corrector applies the split R-E1-B9-7 (`incR3a/`, `incR3b/`).
- **R-E3-B9-17, the order is R3a, then R3b (E3-R3-8).** R3b uses R3a's axis span, its copy texts and
  its per-stage tallies. TC-7460 moves to R3b.
- **R-E3-B9-18, «Download this view» keeps its promise (E3-R3-1, HLR-3103).**
  - Under any filter, or with notes off, the saved file holds no task title, roadblock text or
    owner handle of a task the view leaves out.
  - The «Closed projects» table lists every closed project in the board's history, including those
    with no kept task, but carries only their numbers and name.
- **R-E3-B9-19, R2 gains `StageRow.size_end` (E3-R3-2, R-E3-B9-15).** It is the day a stage's
  planned size ends, in working days on the board's calendar. R3 never calls `dates.add_workdays`.
  This is an R2 addendum, owned by R2 and added at the R2 integration with its test.
- **E3-R3-3, `end_basis`.** The view and the H report state how the end day was found: «completed
  <day>» only when the status change is recorded, else «last activity <day>».
- **E3-R3-4, no stage started.** An open project with no started stage shows «not started» in its
  chip, its right part and the H tile. `None` is never drawn.
- **R-E3-B9-20, nothing acts over the postmortem but its own keys (E3-R3-5).** Over the postmortem,
  `A`, `@`, `%`, `N`, `n` and their palette rows refuse, as over the pad and the Plan
  (R-E3-B9-2). The test arms cover every seat letter.
- **E3-R3-6, the standing rule on legends.**
  - `?` on the postmortem shows its legend.
  - `H` and `o` keep their words at 80×24.
  - The palette says where `H`, `o` and `r` act, accurately.
- **R-E3-B9-21, real hostile HTML (E3-R3-7).**
  - The hostile fixture holds HTML and script payloads in project, stage, task and owner names.
  - The test parses the written file with `html.parser` and asserts that no element or attribute
    comes from the data.
  - A browser check runs where a browser is available. Playwright is not installed here, so the
    review page states that.
- **R-E4-B9-13, the R2 tester's findings.**
  - LLR-5942.5's negative control becomes «scan every entry for each week» (713 ms against the
    0.2 s bound).
  - LLR-5942.1's «or the environment» gains a sealed-environment arm in its test: `os.environ`
    is replaced, and the compile output is the same.
  - The integrator adds the `after_end` stage (g9 «Tarde») to `examples.json` by re-running the
    script.
- **The R2 integration** (`evidence/e4-integ-r2.md`) is GREEN: 106 R2 tests, 142 in the ladder
  suite, 94 law guards. The conductor's re-run gave 145 passed.
  - `size_end` is in (LLR-5932.9, TC-7270), test first.
  - **R-E4-B9-I6 is accepted:** `size_end` is None when the end is out of reach.
  - **R-E4-B9-I7:** 17 helpers carry public names, unlike the graph. The batch-end extraction
    updates the graph to the code's names, a record-only fix, so no test churns.
- **Mutant battery R2** (`evidence/e4-mutants-r2.md`): 84 of 84 killed in the final run. The first
  pass is kept: its 3 survivors were weak mutants, corrected.
  - **B9-7, backlog:** TC-7256 kills the day-by-day NC at 206 ms against the 200 ms bound, which
    is a thin margin. A deterministic operation-count spy would make that control independent of
    the CPU.
- **R3's correction pass** (`incR3a/`, `incR3b/`): all 19 findings applied. R3a has 85 requirements
  and R3b has 27.
  - **R-E3-B9-22, the `postmortem=False` call sites (A-R3b-1).** R3b owns them:
    - `app.py:762` and `app.py:4511`, as a shared file;
    - `__main__.py:213`.
    - R3b's files are `report_html.py`, `report_workspace.py`, `app.py` (those two call sites only)
      and `__main__.py`.
  - The corrector's extra fixes are accepted:
    - the section's `html` starts at its `<h2>`;
    - tasks are counted per stage through `models.task_stage`;
    - the foot's counts get their own row.
- **R-E4-B9-14, the R3b tester's findings, for the R3b implementer.**
  - **Hostile HTML:** the section uses no `b`, `em` or `i` tag (they are outside
    `hostile.constant_tags`). Emphasis comes from classes on the allowed tags.
  - **LLR-5985.3, the chart:**
    - stage rows are dashed plan rectangles with the actual drawn over them;
    - roadblock rows are solid `--over` lines;
    - `--soon` starts at `size_end + 1` day on the plan's day scale;
    - a project row above the stages is allowed.
  - **LLR-5985.5:** one paragraph per «no data» note, where R2 gives one. App móvil has two.
  - **LLR-5984.6:** a failed row's place in the table is not pinned; the test checks the set of
    rows, not their order.
  - **The six extra call-site tests** under LLR-5984.7 get case rows at the canon fold.
  - **The 21 browser nodes** run on the CI (`TASKBOARD_REQUIRE_BROWSER=1`).
- **R-E4-B9-15, the R3b implementer's finding.** The hostile stage name is stored by R2 at 80
  characters, so the test compares the section against the engine's stored, escaped name and not
  the 112-character input. LLR-5987.3 is followed as written: the closed part's download ignores
  the postmortem and notes chips.
- **R-E4-B9-16, the R3a tester's findings.**
  - **F2, a product crash:** the FLOW view (7) raises OverflowError on a `9999-12-31` history line.
    The R3 integrator fixes it test first: the line is skipped or clamped and nothing raises,
    like every other hostile stored date (LLR-5729.4). The integrator checks whether the crash is
    on `main` too and records it.
  - **F1:** the `?` help content is 104 cells wide at 196×62. The test lays the Global line out at
    the measured width, as TC-7024 does.
  - **F3/F4/F5/F6:** accepted as the tester read them.
    - F3: the stage gantt hides done cards, so the gantt arm uses an open card.
    - F4: names that are never painted are checked for "nothing runs".
    - F5: the `*` lens title.
    - F6: `—` is added to the glyph table.
  - **F8, backlog B9-8:** on the big board, reading and compiling take 474 ms of the 1 s open bound
    on Linux. The Windows CI timing is read at the push. If it fails, the read is cached by size
    and modification time, as the flow view already does.
- **The R3 integration** (`evidence/e4-integ-r3.md`) is GREEN: 3,566 passed. The only failures,
  AT-4656 and TC-2409, fail on base and on `main` too. The conductor's re-run gave 755 passed and
  25 skipped, the browser nodes included.
  - **F2 is fixed test first.** The FLOW view's heatmap walks only its 8-week window. `main` has the
    crash: OverflowError after 6.2 s on `9999-12-31`, and a 1.7 s freeze on `0001-01-01`. The fix
    reaches `main` with this batch.
  - **Accepted:**
    - the `P` list title as one two-line label;
    - the ruler's `◂ ▽ ▼` not bold (LLR-5973.4);
    - the repaint now 45/64 ms, and the big-board open 655 ms.
    - The palette re-baseline is made once in `palette_fixture.py` by R0a's own rules.
  - **R-E4-B9-I8:** five section builders take one `Ctx`. The batch-end extraction updates the
    graph to match, a record-only fix as with I7.
- **Mutant battery R3a+R3b** (`evidence/e4-mutants-r3.md`): 112 rows, 107 killed, 2 survived,
  3 n/a.
  - **LLR-5988.1** survives its timing test but is killed by TC-7477 (the cap). It is recorded as
    killed by TC-7477.
  - **R-E4-B9-17, LLR-5973.6.** The `max(10, …)` clamp acts only under 36 columns. The E5 fix pass
    adds a 30-column case and corrects the NC text.
  - **LLR-5987.1/.2/.3 are n/a here:** their only killers are browser nodes, which run on the CI.
- **Batch-end records** (`05-batch-end.md`, the six `04-validation.md`, E2, canon):
  - **Count corrected:** the first R0a+R0b+R1 mutant pass killed 129 of 138, per the runner's JSON.
    124 came from the hand-back text.
  - **Six mutant anchors are stale after E5** (LLR-5903.4, 5906.2, 5911.7, 5932.4, 5932.8,
    5981.5). The scores stand for the code they ran on. Any re-run refreshes those anchors first.
  - **R-E2X-B9-8's graph fixes** (record only) are accepted and applied in the corrective pass.
  - **LLR-5921.3** carries the FLOW view clauses (R-E5-B9-1, F2) and gets its case row pointing at
    `tests/test_flow_view.py` in the corrective pass.
