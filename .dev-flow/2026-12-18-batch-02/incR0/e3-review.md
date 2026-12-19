# E3 review — incR0, palette, legends and 80×24 (batch 2026-12-18-batch-02)

Reviewer: the E3 reviewer (design and security lens), one round, no code written. Worktree
`/home/javierg/github/taskboard-wt/b9`, HEAD `0aac90c` (the E3 brief on `54f3928`). Read:
`COMMISSION.md`, `interfaces.md`, `00-e1-rulings.md` (binding: R-OWN-9-1, R-OWN-9-2,
R-E1-B9-1..6), `incR0/01-requirements.md`, `e1-notes.md`, `graph-baseline-R0.cw.md`,
`graph-R0.cw.md`, `02-test-cases-R0.md`, `examples/compute_examples.py`, the sibling R1/R2
requirements (shared files and the roadblock count), the callers in `taskboard/`, the tests named
below, the canon `REQUIREMENTS.md`, the R3 round `prototypes/postmortem/round.html`, and Textual
8.2.8's `command.py`, `system_commands.py`, `app.py` and `drivers/win32.py` in the venv.

**Counts: 0 BLOCKER, 8 MAJOR, 12 MINOR.** Each finding is tagged `design-gap` (the fix also
changes the requirement and the graph) or `impl` (an E4 addendum).

The three that matter most:
1. **E3-R0-6.** The palette opens a new route that bypasses the capture pad's guarded close.
2. **E3-R0-3 and E3-R0-2.** The owner's working-day rule for the tray (R-OWN-9-2) is not in the
   requirements. The obvious way to count it hangs on a garbage date.
3. **E3-R0-7.** In the Plan's BOARD rows, the two-cell form brings back a lone glyph.

## Findings

### E3-R0-1 — MAJOR · design-gap · the split R-E1-B9-1 is not carried
- **Where:** the whole of `01-requirements.md`; `graph-R0.cw.md` (header, every node);
  `02-test-cases-R0.md` (file table).
- **Evidence:**
  - The requirements still describe one increment of 5 source files and 52 requirements
    (`01-requirements.md` §6 "Count", §8).
  - No HLR, LLR, AT or TC is labelled R0a or R0b.
  - R0b's new rows (HLR-5960+) do not exist.
  - The graph covers 5 files and has no `tray.py` node.
  - The test file `U` (`tests/test_palette_seat_units.py`, R0a's) holds R0b's TC-7036
    (`plan_widths`) and TC-7042 (the help's Example width).
- **Proposed ruling:**
  - Label every requirement and test case R0a or R0b. Give each sub-increment its own counts and
    file list:
    - R0a: `keymap.py`, `app.py`, `modals.py`, plus the README;
    - R0b: `views.py`, `plan_view.py`, `modals.py`, `tray.py`.
  - Move TC-7036 and TC-7042 to `W`, and add R0b's tray cases to a new R0b file.
  - See §"The R0a / R0b boundary" for the shared oracle (TC-7043) and the fixture.
  - Show the split in the graph: one node group per sub-increment, plus the tray node of E3-R0-2.

### E3-R0-2 — MAJOR · design-gap · R-OWN-9-2, the tray's working days, has no requirement
- **Where:** none yet. R0b, new HLR-5960+.
- **Evidence:**
  - `tray.py:309` paints `f"{x.silent_days}d silent"`.
  - `silent_days` is calendar days: `(today - due).days`, `entries.py:189`, canon LLR-5712.2.
  - The tray's lanes carry each board's own `Board` object (`app.py:1071-1087` `notice_lanes`,
    `tray.py:155-180` `live_groups`).
  - R2 counts a roadblock's days without follow-up on `models.board_calendar(board)` with "working
    days from a to b" = `dates.workdays_between(a, b, cal)` (`incR2/01-requirements.md:57`,
    `:75`). R2's last interval is "the tray's current silence" (LLR-5934.4's NC).
- **Proposed ruling:** new R0b rows that pin the following.
  - **The count:** `<N>` = working days strictly after the roadblock's `next` and not after
    TODAY, on `models.board_calendar(<the lane's board>)`. That is the board that holds the
    entry, never the open board when the entry is on another board.
    - This is R2's calendar and R2's rule, so the tray and the postmortem agree on an open
      roadblock.
    - A project's `country` is ignored, as in R2. State that this differs from HLR-5413's
      `workdays_holidays` counters.
  - **Who is silent:** unchanged (LLR-5712.2: `next` before TODAY and no note since). The start
    toast and the `▲ N without follow-up` counter keep their numbers.
    - So a roadblock due Friday reads `0wd silent` on Saturday (run below:
      `Fri 2026-12-11 -> Sat 2026-12-12: 0`). Pin this case with an example.
  - **The text:** `<N>wd silent`, as HLR-103's `wd` convention.
  - **Amended canon rows:** batch 8's LLR-5810.3 (`<N>d silent` → `<N>wd silent`) and LLR-5810.7
    (the same span painted `over`). No other P0 row counts days.
    - LLR-5806.1/.2's "canon order" is board, project and stored order, not days.
    - LLR-5810.5's day labels are dates, not counts.
  - **Missing or unreadable boards:** a bad board stays a `BadBoard` row with no count
    (LLR-5806.3, LLR-2202.2).
  - **A broken calendar setting:** a calendar setting that does not read gives the default
    calendar (`models.py:2642-2655`, lenient).
  - **Recount:** a Setup calendar save bumps `board.writes`, which `_held_stamp` holds
    (`app.py:1090-1099`), so the open board recounts. Another board's calendar change shows at
    the next full read (LLR-5806.4).
  - **Re-baselines:** `tests/test_tray_app.py:2710-2861` (TC-6655 and the LLR-5810.7 colour
    check) and `tests/test_tray_model.py:643`.

### E3-R0-3 — MAJOR · design-gap (security) · the working-day count must not walk day by day
- **Where:** the new R0b count row (E3-R0-2).
- **Evidence:**
  - `models.parse_iso` accepts year 1 (`models.py:782-789`), and a roadblock's `next` is read
    through it (`entries.py:112-117`).
  - `dates.workdays_between` walks one day at a time (`dates.py:173-179`).
  - Run: a `next` of `0001-01-02` costs **0.356 s per roadblock per recount**.
    `models._workdays_between`, the incC2 arithmetic seat, returns the same 528,548 in **2e-05 s**
    (`models.py:2837-2848`, LLR-5416.1).
  - `ENTRIES_MAX` is 1,000 per project (`entries.py:28`). A garbage or hostile board file can
    freeze each tray recount for minutes: at the start moment, on `y`, on a board switch, and on
    every open-board change.
- **Proposed ruling:**
  - Count with the arithmetic path (`models._workdays_between`, or R2's equal-valued arithmetic).
  - Threshold: under 1 ms per roadblock for a `next` of `0001-01-02`, on windows-latest and Linux.
  - NC: the per-day `dates.workdays_between`. RED.
  - Alternatively, R2's reach rule (a day beyond `dates.LIMIT_DAYS` reads as no day), stated the
    same way in both increments.

### E3-R0-4 — MAJOR · design-gap · the same roadblock would show two different day counts (rule 7)
- **Where:** R-OWN-9-2 against canon HLR-5411/HLR-5413 and the stage gantt's roadblock counts.
- **Evidence:**
  - The board already has a counter unit, `settings.calendar.counters`. Every listed counter uses
    it: calendar `d` by default, `wd` in a working-day mode (HLR-5411, HLR-5413, LLR-5413.1-.4).
  - After R0b the tray shows `<N>wd silent`. The same roadblock stays in calendar days in:
    - the LOG chip `Nd` (LLR-5723.3, `views.py:4627`);
    - `NO FOLLOW-UP · <N>d` (LLR-5735.3, `views.py:4749`);
    - the detail's `<N> days` (`views.py:4912`).
  - Example: the tray says `5wd`, and the gantt says `7d` on the same screen.
- **Proposed ruling (the conductor picks one and writes it in the R0b rows):**
  - **(a) Recommended.** Fold the three `views.py` seats into R0b. `views.py` is already R0b's, so
    the file count stays 4. Use the same count as the tray and amend LLR-5723.3 and LLR-5735.3.
    State that these roadblock counts ignore the board's `counters` unit, which follows the
    owner's «hábiles».
  - **(b)** Keep the change in the tray only. Log the disagreement as B9-2 for the owner's verdict
    page.

### E3-R0-5 — MAJOR · design-gap · the Spanish search (R-OWN-9-1, R-E1-B9-1) is not carried
- **Where:** LLR-5902.1, LLR-5902.3, the Definitions' *Folded*, `palette_tier`, the `KEYMAP` seat
  entity, LLR-5905.5 (README row).
- **Evidence:**
  - The only Spanish word is `avisos` on `y` (LLR-5902.3).
  - R-E1-B9-1 requires these words, listed in the requirement: `avisos`, `bandeja`, `plan`,
    `nuevo proyecto`, `postmortem`, and the Spanish names of each view.
  - *Folded* is `str.casefold` only (`01-requirements.md:80`; mirror `compute_examples.py:181`).
    So `configuracion` would not find `configuración`, nor `reunion` find `reunión`.
  - The app already has the accent-blind rule for cities: `models._fold`, NFKD with combining marks
    dropped (`models.py:448-454`: «the accent is how the city is SPELLED, not how it is searched
    for»).
  - The substring rule does not find `proyecto nuevo` (the e1-notes' own Q-R0-3 example) in
    `nuevo proyecto`.
- **Proposed ruling:**
  - Add the words, as `Key.words` data, never painted:
    - `bandeja` on `y`;
    - `nuevo proyecto` on `Q`;
    - one or two Spanish words on each of the 10 view rows, for the owner's review.
  - The fold drops accents: `models._fold`'s rule, then `casefold`.
  - A query of several words matches when each word is found in the row's text, in any order.
  - `postmortem` comes with R3's row: I-R0-1 says R3 supplies its `words`.
  - The README row says «by its key, its name or a Spanish word».
  - **Surfaced:** R-OWN-9-1 reads «every app command, searchable in English and Spanish». The
    ruling's list covers about 16 of 75 rows. `buscar`, `deshacer`, `bloqueado` and `agregar`
    still find nothing. The conductor either confirms the short list with the owner, or every row
    gets one Spanish word (data only).

### E3-R0-6 — MAJOR · design-gap (robustness) · over the capture pad and the Plan the palette runs keys that are typed text there
- **Where:** LLR-5903.4 (`gate_screens.capture.runs`, `gate_screens.plan.runs`: `%`, `@`, `A`,
  `N`, `n`, `q`); HLR-5903 ("where its key would act"); graph `TaskboardApp.palette_run`.
- **Evidence:**
  - On the capture pad and the Plan, these letters are typed into the field. The audit §D says
    so, and they are not priority bindings (`keymap.py:188-205`). Running them from the palette
    is a new route, and it contradicts HLR-5903.
  - `check_action` lets them through, because neither screen is a `ModalScreen`
    (`app.py:3158-3163`).
  - The route: capture pad → palette `A All boards` (`app.py:3433-3443`, `_bring`) → agenda → `↵`.
    Then `open_on_board` pops every screen (`app.py:1102-1108`, called at `:1185`; also from
    `N` `:1298` and `@` `:1390`).
  - So `CaptureView.on_unmount` writes and swallows `OSError` (`app.py:2356-2365`). This skips
    `esc`'s write, warn and arm (`app.py:2392`, LLR-4407.24/25).
  - The Plan loses nothing on the same route: it holds its draft on every change
    (`plan_view.py:860-874`).
- **Proposed ruling (remove, don't guard):**
  - Over the capture pad and the Plan, only `q` runs. `action_quit` guards both
    (`app.py:3455-3488`).
  - Every other seat row there gets `refuse_screen`. `gate_screens.capture` and `.plan` become
    74 refused, and `runs` = `q`.
  - The home keeps its runs, because those keys act there.
  - Rewrite HLR-5903's threshold to match, and update the graph's `palette_run` node.

### E3-R0-7 — MAJOR · design-gap · the two-cell form is overwritten in the Plan's BOARD rows
- **Where:** HLR-5907 (names `board_rows`), LLR-5907.5, graph `_stage_cells`.
- **Evidence:** `plan_view.board_rows` lays every stage of a project on one row. A later stage
  overwrites any cell that is not blank (`plan_view.py:678-681`). The run below composes the R0
  mirror exactly like that:
  ```
  one-cell stage, next stage starts in the following cell
     shipped: ...┣━━━┫┫┣━━┫.......
     r0     : ...┣━━━┫┣┣━━┫.......      <- the one-cell stage reads as a lone ┣
  one-cell stage in the last cell after a stage ending one cell before
     shipped: ..............┣━━━┫┫
     r0     : ..............┣━━━┣┫      <- the previous stage loses its ┫
  two consecutive one-cell stages
     shipped: ........┫┫..........
     r0     : ........┣┣┫.........
  ```
  LLR-5907.5's 4,000-span sweep draws one stage per axis, so it cannot see this.
- **Proposed ruling:**
  - Draw the form only where one stage owns the row: the stage gantt row (`views.py:4522`),
    `line_row` and `slot_rows`.
  - `board_rows` keeps the shipped drawing, or spills only into a cell that is still blank after
    every stage of the row is laid.
  - Add an LLR with the three composed cases above as its threshold.

### E3-R0-8 — MAJOR · design-gap · the Plan's lone `╴` (F-R0-4), folded in by R-E1-B9-1, has no requirement
- **Where:** none yet. R0b, `plan_view.line_row` task branch.
- **Evidence:**
  - `plan_view.py:431-439` draws `╶` and then `╴` into the same cell for a task under a one-cell
    stage.
  - Once the stage reads `┣┫` on (a, a+1), the task row under it no longer lines up with its
    stage.
  - R-E1-B9-1 folds this into R0b.
- **Proposed ruling:**
  - One LLR: a task whose span falls in one cell draws `╶╴` on the same two cells as its stage's
    form ((a−1, a) at the last cell).
  - Give it an example in `examples.json` and a TC from the free range TC-7053+.
  - Add a graph node for `line_row`'s task branch.

### E3-R0-9 — MINOR · design-gap · Textual reads the palette's help line as markup
- **Where:** Definitions *Messages* ("painted with markup off"), LLR-5901.3,
  `SeatCommands.discover`.
- **Evidence:**
  - Textual reads the help line as markup: `Content.from_markup(hit.help)`
    (`textual/command.py:1129`). A string prompt is read as markup too (`:1122`), so the `Text`
    prompt is right.
  - Run: `help="works in [b]Kanban[/b]"` paints `works in Kanban`.
  - Today every help line is built from fixed seat labels. R3 adds rows (I-R0-1).
- **Proposed ruling:** escape the help string (`textual.markup.escape`), or state it is built from
  seat constants only, with a guard that no view label holds `[`.

### E3-R0-10 — MINOR · design-gap · LLR-202.2 / HLR-202 not amended for the retired `#palette-input`
- **Where:** §"Amended canon requirements"; the 02-test-cases question "E3 rules which".
- **Evidence:**
  - Canon LLR-202.2 says `#palette-input:focus keep #2dd4bf` (`REQUIREMENTS.md:70`). HLR-202
    says «a focused input's border shall keep the accent».
  - The rule lives in `modals.py:4210-4211` and goes with the class.
  - Textual's `CommandInput:focus` draws `border: blank` (`textual/command.py:518-529`).
  - `tests/test_colour_budget_app.py:571` asserts the old rule.
- **Proposed ruling (retire, don't restyle):**
  - Amend LLR-202.2: drop `#palette-input:focus`.
  - Note that Textual's own palette input is outside HLR-202's clause.
  - Retire the assertion at `test_colour_budget_app.py:571`.

### E3-R0-11 — MINOR · impl · re-baselines missing from `02-test-cases-R0.md`
- **Where:** the "Re-baselines E4 must make" section.
- **Evidence:** these tests change with R0 and are not listed:
  - `tests/test_quick_add.py:1619` (`assert len(KEYMAP) == 75`);
  - `tests/test_stage_gantt_keys.py:468` (`MERGED_KEYMAP_LEN + 2 + 1 + 1`);
  - `tests/test_modal_keys.py:269-287`: INVENTORY's `"CommandPalette": {}` and TC-2407's
    both-ways law (`:329`) fail when the class is removed;
  - for R0b, `tests/test_tray_app.py:2710-2861` and `tests/test_tray_model.py:643`.
- **Proposed ruling:** add them, each with its reason.

### E3-R0-12 — MINOR · design-gap · Textual's commands under search have no requirement; `Quit` is listed twice
- **Where:** LLR-5901.5 (discovery only); graph `SeatCommands.search` ("matched by the same rule
  on their titles"); graph `TaskboardApp.COMMANDS` example.
- **Evidence:**
  - How Textual's commands are found once text is typed is stated only in the graph.
  - `q  Quit` and Textual's `Quit` both call `action_quit` (`textual/app.py:1346-1349`;
    `app.py:3455`). Typing `quit` shows both.
  - Separately, `Maximize` over the Plan cannot be left with `esc`: the Plan's priority `escape`
    closes the Plan (`plan_view.py:763-765`).
- **Proposed ruling:**
  - One LLR: Textual's commands by the same tiers on their titles, after the seat rows within a
    tier.
  - Do not re-list Textual's `Quit` (remove rather than guard).
  - Optional: do not re-list `Maximize`/`Minimize` over the Plan and the capture pad.

### E3-R0-13 — MINOR · design-gap · keys named as words are not found
- **Where:** LLR-5902.2's tier 3 ("the key is `show`").
- **Evidence:** `show` is a glyph for `⇥`, `↵`, `␣`, `^s` and `del` (`keymap.py:57-227`). So
  `tab`, `enter`, `space`, `ctrl+s` and `delete` find nothing. The owner said «revisa bien como
  escribirlos».
- **Proposed ruling:** also match the readable names in `Key.keys` (`tab`, `enter`, `space`,
  `ctrl+s`, `escape`, `delete`), left out of the tiers' key-case rule, or add them as `words`.

### E3-R0-14 — MINOR · design-gap · `^p` acts on the held screens and every modal, and shows on none of them
- **Where:** §1 "Not in" (the home's, capture pad's and Plan's key lines: «no `p`, `Q` or `y`
  acts there»).
- **Evidence:**
  - `^p` acts on the home, the agenda, the people directory, the marks manager, the added list,
    the capture pad, the Plan and every modal (LLR-5906.2).
  - The key-bar law says «EVERY KEY THAT WORKS IS SHOWN» (`keymap.py:1-5`).
  - The stated reason leaves `^p` out.
- **Proposed ruling:**
  - Name the precedent: `ctrl+q` is shown only in the full map (`app.py:170-177`, the
    `HelpScreen` docstring). `^p` is shown in every view's `?` Global line and in the map, and
    that is enough. No key-line change, and no file crosses into R0b's `plan_view.py`.
  - Otherwise, list `^p palette` on those key lines, checked at 80 columns.

### E3-R0-15 — MINOR · impl · LLR-5906.2's contexts miss the screens whose gate branches differ
- **Where:** LLR-5906.2, threshold 16/16; AT-5906.
- **Evidence:** `check_action` branches on these screens (`app.py:3125-3182`), and none is in the
  16 contexts:
  - held non-modal screens: `AllBoardsAgenda`, `PeopleDirectory`, `MarksManager`, `AddedList`;
  - `ModalScreen`s: `PresentScreen`, the pickers.
- **Proposed ruling:** add the agenda, the people directory, the marks manager, the added list,
  the presentation and one picker to the threshold. Each opens one palette, and its refusals use
  `refuse_screen`.

### E3-R0-16 — MINOR · design-gap · interface with R3: the round promises a different palette row
- **Where:** I-R0-1; LLR-5901.2/.3; `prototypes/postmortem/round.html`.
- **Evidence:**
  - The round, whose verdict is pending, tells the owner the palette shows «Postmortem (r)» with
    the help «the closing numbers of the focused project — plan vs actual, roadblocks, slips,
    lead times».
  - Under R0 that row reads `r  Postmortem` with no help line: the help is only for view-scoped
    rows, and `Key` has no description field.
- **Proposed ruling:** fix the round's text to R0's row before the verdict (preferred). Otherwise
  R0a adds an optional `Key.help`, painted as the palette's help line, and I-R0-1 says so.

### E3-R0-17 — MINOR · design-gap · the help's stacked/side-by-side choice depends on user text
- **Where:** LLR-5909.1, LLR-5909.6; graph `HelpModal._fit_keys`.
- **Evidence:**
  - A Legend line can carry a milestone class's name (`views.py:10936`:
    `f"{m.name} · a milestone class"`).
  - The gantt's margin is 1 cell: widest Legend line 54 against a right column of 55 at 118×30 and
    194×29 (`examples.json` `help.*`).
  - So one long class name stacks the help at 196×62.
- **Proposed ruling:** decide using only the view's fixed Legend lines and its Example. A line with
  user text clips by LLR-1104.1, as it does today.

### E3-R0-18 — MINOR · impl · `full`/`partial` marks (card rule 4)
- **Where:** `02-test-cases-R0.md`.
- **Evidence and proposed ruling:**
  - LLR-5902.2/1 and /2: layer 0 beside the pilot LLR-5902.2/3, and the requirement names no
    function. Mark them **partial**.
  - LLR-5902.4/2: layer 0 only. ESC reaches the input by paste alone. Mark it **partial**.
  - LLR-5903.7/1: `join_or` at layer 0, while the text is a refusal the pilot drives. Mark it
    **partial**.
  - LLR-5906.1/1 and /2: a parser feed, not Windows Terminal or kitty. Mark them **partial**, and
    add a manual case to the owner's Windows pass: `ctrl+p` opens the app's palette in Windows
    Terminal, and WT Settings → Actions holds no `ctrl+p`.
  - The other 79 marks stand.

### E3-R0-19 — MINOR · design-gap · §7's Windows record overstates the fallback
- **Where:** `01-requirements.md` §7.
- **Evidence:**
  - The app side holds. Textual's Windows driver feeds `uChar.UnicodeChar` to the parser
    (`textual/drivers/win32.py:268-291`), so `ctrl+p` is 0x10 → `ctrl+p` (E1's parser probe).
  - The fallback `?` then `?` works only on the main screen. On the home, the capture pad and the
    Plan, `?` opens no help (audit §D).
- **Proposed ruling:** §7 says the fallback covers views only. With E3-R0-6, the palette over those
  screens offers `q` and Textual's commands, which have their own keys there.

### E3-R0-20 — MINOR · design-gap · a refusal that is wrong where it lands
- **Where:** LLR-5903.3 (`refuse_screen`).
- **Evidence:** on the boards home, choosing `B  Boards` says «Boards works on the board — esc
  leaves this screen first.», but the owner is already on the boards home.
- **Proposed ruling:** on the home, `B` runs nothing and says nothing (`boards` is the home
  itself). Or drop the `^p`/`B` rows from the home's list. Pin the choice in the gate's threshold.

## The R0a / R0b boundary (R-E1-B9-1): holds for source, leaks in tests

- **Source holds.** `modals.py` is the only shared file, and the two sides touch different parts
  of it:
  - R0a: `HelpModal.action_palette` (`:4130-4132`), the removal of `CommandPalette`
    (`:4191-4277`) and the `palette_commands` import (`:59`);
  - R0b: `HelpModal.DEFAULT_CSS`, `compose` and `_fit_keys` (`:4025-4121`).
  - Built one after the other, they do not collide. Built in parallel, they are adjacent hunks in
    one class. The conductor merges R0a first.
  - Nothing in R0b reads R0a's `palette_rows`, `palette_tier` or `palette_run`. Nothing in R0a reads
    `_stage_cells`, `plan_widths` or the tray.
- **Tests leak at three points:**
  1. `U` holds R0b's TC-7036 and TC-7042 (E3-R0-1).
  2. `F` (`tests/palette_fixture.py`) is one fixture for both. R0a owns it, and R0b imports it
     read-only, or R0b gets its own.
  3. LLR-5909.6 / TC-7043 compares the shipped `help.*.frame`, which holds the pinned Global line.
     R0a changes that line (`^p Palette` first, `Q New project`), so R0b's frame test fails once
     R0a lands. Mask the two pinned foot rows (the Global line's rows and the hint), or rebuild the
     frames with R0a's seat.
- **The canon touches both:** LLR-1603.2 (R0a's Global line) and LLR-1603.1 (R0b's stacked order)
  are in the same help. Each amendment names its sub-increment.
- **The cap holds after the split:** R0a has 3 files and R0b has 4. E3-R0-4 (a) stays in
  `views.py`. Moving the count into `entries.py` instead would make R0b 5 files.

## The focus items, answered

- **The provider is generated from `KEYMAP`** (I-R0-1). It holds for rows, refusals and search.
  It does not hold for R3's promised description (E3-R0-16) or for its Spanish word (E3-R0-5).
  Textual adds no binding of its own: run below, `bindings on command_palette: ['ctrl+p']`.
- **The gate.** The two refusal texts are exact and built from seat constants, with notices
  `markup=False` (LLR-5903.6).
  - At callback time the palette is already off the stack (run: `('ran', 'q', 1, 'Screen')`).
    So the `screen_stack` checks in `palette_run` and `check_action` see the calling stack.
  - `run_action` goes through `check_action` (`textual/app.py:4245`) and through the narrow
    tray's close (`app.py:3768-3775`). So a palette command acts as its key would, except for
    E3-R0-6 and E3-R0-20.
- **English and Spanish search:** E3-R0-5 and E3-R0-13. Textual strips the query before the
  provider sees it (`textual/command.py:1187`), so LLR-5902.6 holds as written.
- **Order against Textual's commands.** Textual sorts by score with a stable sort
  (`textual/command.py:1034`), and discovery keeps the yield order (run below). So the seat comes
  first and Textual's commands follow. A tie in a search keeps the seat first, provided Textual's
  commands are yielded last (E3-R0-12).
- **Inside modals.** `ctrl+p` is a priority App binding and fires over any focused Input. The
  palette's `esc` is the palette's own: the screen under it is not in the binding chain.
  - Run: a screen with a priority `escape` like `PlanView` keeps its field text and its focus, and
    its `close` never fires.
  - Over the quit question, `q` is silent (`app.py:3470-3471`, one question at a time).
- **The Plan.** `ctrl+p` beats the TextArea (priority), and `esc` returns to the field with the
  text kept (run below). The only real issue there is E3-R0-6's contradiction. The draft is never
  lost.
- **The capture pad:** E3-R0-6.
- **`?` then `?`** opens the same palette (LLR-5904.1). `?` and `q` become typed text in the
  palette (Q-R0-1, answered by R-OWN-9-1).
- **Windows Terminal:** E3-R0-18 and E3-R0-19. Whether WT intercepts `ctrl+p` is not verified
  here (see below).
- **80×24:** E3-R0-7, E3-R0-8 and E3-R0-17. The chip at 8 cells holds: 24+1+8+1+39+1+6 = 80
  (`widths_tiers`).
- **The tray's working days:**
  - New rows: E3-R0-2. They amend LLR-5810.3 and LLR-5810.7.
  - Cost on a garbage date: E3-R0-3.
  - Conflict with the board's counter unit and the stage gantt's counts: E3-R0-4.
  - The calendar of an entry on another board is that board's own, through `notice_lanes`'
    `Board` (E3-R0-2).

## Checks run (pasted)

All runs used `HOME=$(mktemp -d)` and `/home/javierg/github/taskboard/.venv/bin/python -I`.
Scratch scripts are in `/tmp/e3r0/`, outside the repository. None of them wrote to the worktree.

`palette_probe.py` (a minimal Textual 8.2.8 app: one provider, a seat-like priority `ctrl+p`,
no taskboard import):
```
bindings on command_palette: ['ctrl+p']
discovery rows: ['[  Phase−', 's  Sort\nworks in Kanban', 'q  Quit', 'Q  New project', 'y  Notices', 'Keys\n…', 'Quit\n…', "Screenshot\n…", 'Theme\n…']
palettes on stack after 2nd ctrl+p: 1
after enter: ('ran', 'q', 1, 'Screen') stack: ['Screen']
over Other: ('ran', 's', 2, 'Other')
esc ran anything: False stack: ['Screen', 'Other']
spaces rows: 10
zzz rows: ["Align(<text 'No matches found' …>, 'center')"]
zzz enter ran: [] stack: ['Screen', 'Other', 'CommandPalette']
```
(The help was given as `works in [b]Kanban[/b]` and painted `works in Kanban`: E3-R0-9.)

`esc_probe.py` (a screen with a priority `escape` and a focused TextArea, like `PlanView`):
```
palette open over PlanLike: True
after esc: top = PlanLike | PlanLike.close fired: [] | field text: 'draft text' | focused: TextArea
```

`board_rows_probe.py` (R0's own mirror `compute_examples.r0_stage_cells`, composed as
`plan_view.board_rows` composes a row): pasted in E3-R0-7.

`far_probe.py` and `hol_probe.py`:
```
parse_iso('0001-01-01') -> 0001-01-01
silent_days (calendar): 739966
dates.workdays_between per-day walk: 528548 wd in 0.356 s
models._workdays_between arithmetic: 528548 wd in 2e-05 s
cold national_holidays MX+US 2025..2034: 0.022 s 176
1000 x workdays_between over ~7 years: 1.216 s
Fri 2026-12-11 -> Sat 2026-12-12: 0
```

## Checks not run, and why

- **Windows Terminal's default bindings (does WT bind `ctrl+p`?).** Not checked. The brief forbids
  the network, and this host is Linux. Only the app side was read (`win32.py`). The owner's
  Windows pass carries it (E3-R0-18).
- **herdr's handling of `ctrl+p`.** Not run: there is no herdr here. The owner's memory note says
  herdr swallows only `ctrl+b`.
- **The real app driven through the new palette.** Not run, because there is no R0 code. The gate
  behaviour in E3-R0-6 comes from reading the callers. Its pilot is the reworded LLR-5903.4 test
  at E4.
- **The capture pad's write failure on `on_unmount`.** Not run: inducing an `OSError` on
  `inbox.json` needs code. The risk stands on `app.py:2356-2365` as read, and it is removed rather
  than proven.
- **`examples/compute_examples.py` re-run.** Not run. The JSON was read and its mirror was reused
  (above), but the 13.6-s generator was not re-run to check `examples.json` byte for byte.
- **The full test battery and `trace_check`.** Not run: they are not E3's job (segmented tests,
  run once at the batch end).
