# Requirements — taskboard — incR0, palette, legends and 80×24 (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R0, US-5901; the owner's standing rule
on the `?` legends and the `ctrl+p` palette; batch 8's three 80×24 notes); pinned interfaces:
`interfaces.md` (changes proposed in `e1-notes.md` as I-R0-1..3, never made here); the audit:
`incR0/audit/audit-table.md` from `audit/audit.json` (`audit/probe_r0.py`, the real
`TaskboardApp` through `run_test`, 14 contexts, 647 choices). Base `489c32c` (`taskboard/`
identical to `main` `6c7221d`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5901, HLR-5901..HLR-5909, LLR-5901.1..LLR-5909.6, AT-5901..AT-5909,
>   TC-7001..TC-7052.
> - Every computed value, row, message, width and frame row below is read from
>   `incR0/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python`; it forces a throwaway HOME before importing
>   `taskboard`, freezes TODAY through `tests/plan_view_fixture.freeze`, stubs the clipboard,
>   reads the shipped seat, views and Plan, and runs the real app through `run_test`). R0's rules
>   are mirrored in that script (`r0_seat`, `palette_rows`, `tier`, `search`, `refuse_view`,
>   `refuse_screen`, `r0_global`, `r0_stage_cells`, `r0_plan_widths`, `r0_help`); the "after"
>   frames are the real app with the two drawing mirrors patched in. Each threshold names its key.
> - TODAY is Friday 2026-12-18 (`today`, `today_weekday`); Textual 8.2.8 (`textual`).
> - The rulings this file applies are proposed in `e1-notes.md` as R-E1-R0-1..R-E1-R0-9.

## 1. Scope

**In:**
- **The `ctrl+p` palette** (Textual's command palette, the one the owner names): it lists every
  command of the key seat (`keymap.KEYMAP`), from every screen, with Textual's own commands after
  them; finds a command by its key, its name and its extra words; runs it where its key would
  act, and refuses with one exact notice where it would not. The audit found that today it lists
  only Textual's four or five system commands (`audit-table.md` §C) and finds none of the
  owner's words (§B).
- **One palette.** `?` in the help opens the same palette; the help's own list
  (`modals.CommandPalette`, reached by `?` then `?`) retires (R-E1-R0-2; the owner is asked,
  `e1-notes.md` Q-R0-1).
- **The seat.** `ctrl+p` becomes a seat key (`^p Palette`, off the bar, first on the `?` Global
  line); `Q`'s word becomes `New project`; `y` gains the extra words `tray` and `avisos`.
- **The `?` legends.** Each view's Global line and Keys band, as the audit read them, plus `^p`.
  The README's `## Keys` table gains the `ctrl+p` row.
- **80×24:** a stage whose plan span falls in one cell (the Plan's `Lanzamiento 2`: a lone `┫`);
  the Plan's deadline chip (`deadli…`); the help's Legend column (cut with `…`).
- Hostile input: the palette's query — size (10,000 characters), control characters, markup,
  spaces only, no match.

**Not in:**
- Textual's own `Keys` panel (`ctrl+p` → `Keys`): it lists every app binding in every view,
  view-scoped keys included (`audit/probe-keys-panel.txt`). It stays as it is; whether it should
  follow the view is the owner's call (`e1-notes.md` Q-R0-2).
- Keys whose action does nothing with no task selected, or at the setup cursor's row (the audit's
  `S` cells: 79 choices, `audit-table.md` §E — e.g. view 5 has no task selected when nothing is
  pinned). They depend on the state, not the view; finding F-R0-3 proposes them for a later batch.
- The home's, the capture pad's and the Plan's own key lines (no `p`, `Q` or `y` acts there, so
  none is listed there; `?` opens no help there, `audit-table.md` §D).
- A task row under a one-cell stage in the Plan (`╶╴` draws a lone `╴`; finding F-R0-4).
- An inaccessible board: no R0 path reads a board file (the palette's rows are seat constants; the
  Plan's readable boards are P2's, unchanged).
- Any change to `history.py`, `entries.py`, `models.py`, `report_html.py`, the key bar, a key's
  action, or the tests (E4 writes R0's tests and the re-baselines listed in `e1-notes.md` §4).

**Definitions.**
- *Seat row*: one `keymap.Key` of `KEYMAP`. Its *key* is `show`, its *name* is `label`, its
  *extra words* are the new `Key.words` (default none). R0's seat: `seat_r0` (76 rows; the shipped seat has 75).
- *View-scoped row*: a seat row whose `views` is not `None`. It is *live* in view V when V is in
  its `views`; any other row is live in every view. The 22 view-scoped rows:
  `seat_shipped.view_scoped`.
- *View name*: the name of the view's own seat row (`1 Lanes` … `0 Setup`, `seat_shipped.views`).
- *Join*: one item `A`; two `A or B`; more `A, B or C` (`join_or`). A row's views and their keys
  are joined in the view keys' order 1, 2, … 9, 0.
- *Palette row*: every seat row but `^p Palette` (75, `seat_r0.palette_rows`), then Textual's own
  commands (`App.get_system_commands`: `Keys`, `Quit`, `Screenshot`, `Theme`, and `Maximize` or
  `Minimize` where Textual offers them). A seat row reads `<key>  <name>` (two spaces).
- *Context*: the screen the palette was opened over, once the help screens are closed
  (LLR-5903.5): the *main screen* (any view, a lens included) or *another screen* (the home, the
  capture pad, the Plan, the agenda of every board, the people directory, the milestone classes,
  the added list, the presentation, any modal or picker).
- *Current view*: the main screen's `view_mode`, whatever screen is on top.
- *Query*: the palette's typed text. *Cleaned*: control characters removed by the shipped
  `models.strip_controls`, outer whitespace trimmed, inner runs of whitespace one space.
  *Folded*: cleaned, then `str.casefold`.
- *Screen keys*: `quit`, `agenda_all`, `people_directory`, `marks_manager`, `added_list`,
  `capture` — the seat actions the shipped `check_action` lets act while another screen is on the
  stack.
- *Messages (exact):* the view refusal `<name> works in <views> — press <keys> first.`; the screen
  refusal `<name> works on the board — esc leaves this screen first.`; a row's help
  `works in <views>`; notice title `Palette`. Every value is built from seat constants (no stored
  or typed text), painted with markup off.
- *Help box* (`modals.HelpModal`): width `min(110, ⌊0.95 × terminal width⌋)`; its *content width*
  `W` is the box width less 7 (border 2, padding 4, the scrollbar's cell 1): 69 at 80 columns, 103
  at 118 and up (`help.*.inner`). The Usage column is 48 cells; the *right column* is `W − 48`.
  A *Legend line* is its swatch's text, two spaces and its meaning; the *Example line* is the
  view's example as painted; the *meaning* is the dim line under it.
- *Form*: the two cells `┣┫` that draw a stage whose plan span falls in one cell (HLR-5907).

## 2. Source user stories

- **US-5901 (R0 — commands I can find).** As the owner, every key batch 8 added or moved (`p`
  Plan, `Q` New project, `y` Notices) shows in the `?` legend of each view where it acts, and in
  the `ctrl+p` palette under a name I can search. Invoking it from the palette works in the views
  where it applies; in other views it says plainly why it does not apply. The three 80×24 flaws
  are fixed.

## 3. High-level requirements

### HLR-5901 — the `ctrl+p` palette lists the seat
- **Traceability:** US-5901 · the owner's standing rule («la paleta que aparecen con control+p»)
  · the audit (`audit-table.md` §C: today 4–5 Textual rows, no app command) · conductor's note.
- **Statement:** The system shall list in the `ctrl+p` palette, over every screen, every seat
  command but its own — its key, its name and, for a view-scoped one, where it works — followed by
  Textual's own commands.
- **Validation:** `test` — pilot (`ctrl+p` in each context) and layer 0 (the provider's rows).
- **Numeric pass threshold:** all LLR-5901.n thresholds.
- **Acceptance test(s):** AT-5901.
- **Negative control:** the shipped `App.COMMANDS`: the kanban's palette lists `Keys`, `Quit`,
  `Screenshot`, `Theme` only → TC-7001, AT-5901 RED.

### HLR-5902 — finding a command
- **Traceability:** US-5901 «under a name I can search» · the owner's «revisa bien como
  escribirlos» · the audit (§B: `new project`, `tray`, `avisos` find nothing in either palette).
- **Statement:** The system shall find a palette row by its key, its name and its extra words,
  case and spacing ignored, the best match first.
- **Validation:** `test` — layer 0 (the provider's `search`) and pilot (typing in the palette).
- **Numeric pass threshold:** all LLR-5902.n thresholds.
- **Acceptance test(s):** AT-5902.
- **Negative control:** the shipped help palette's filter (substring of the label or key):
  `new project`, `tray`, `avisos` list nothing → TC-7006, AT-5902 RED.

### HLR-5903 — choosing a command
- **Traceability:** US-5901 «works in the views where it applies … says plainly why» · the owner's
  «bindings que aplican según la vista» · the audit (view-scoped keys absent from the palette where
  not live; over the home, the capture pad and the Plan the help palette is unreachable).
- **Statement:** The system shall run a chosen command where its key would act, and otherwise
  refuse it with one exact notice naming where it works, running nothing.
- **Validation:** `test` — pilot.
- **Numeric pass threshold:** all LLR-5903.n thresholds.
- **Acceptance test(s):** AT-5903.
- **Negative control:** run every chosen action as the shipped `_on_palette_run` does: `s Sort`
  chosen in the gantt changes nothing and says nothing → TC-7015, AT-5903 RED.

### HLR-5904 — one palette
- **Traceability:** US-5901 · R-E1-R0-2 (two palettes with two lists and two search rules is the
  drift the owner warned of) · Q-R0-1.
- **Statement:** The system shall open the same palette from `?` in the help as from `ctrl+p`.
- **Validation:** `test` — pilot.
- **Numeric pass threshold:** LLR-5904.1.
- **Acceptance test(s):** AT-5904.
- **Negative control:** the shipped `HelpModal.action_palette`: `?` then `?` opens
  `modals.CommandPalette` → TC-7022, AT-5904 RED.

### HLR-5905 — the seat and the `?` legends
- **Traceability:** US-5901 «shows in the `?` legend of each view where it acts» · the key-bar law
  (`keymap.py` docstring: every key that works is shown) — `ctrl+p` works and is shown nowhere
  today · the audit (§A: `p`, `Q`, `y` on the Global line of every main view; each view-scoped
  key in the Keys band exactly where live).
- **Statement:** The system shall declare `ctrl+p` in the key seat and list, in each view's `?`
  help, every key that acts there — the view's keys in its Keys band and the palette-only keys on
  its Global line, `^p Palette` first — in the names the palette uses.
- **Validation:** `test` — layer 0 (the seat, `global_keys`, `bar_keys`, the README) and pilot (`?`).
- **Numeric pass threshold:** all LLR-5905.n thresholds.
- **Acceptance test(s):** AT-5905.
- **Negative control:** the shipped seat: the kanban's Global line has no `^p` and reads
  `Q New proj` → TC-7024, AT-5905 RED.

### HLR-5906 — `ctrl+p` reaches the app and opens the palette
- **Traceability:** E1 card (check the key reaches the app) · Windows first · the audit
  (`ctrl+p` opens Textual's palette in all 14 contexts today) · LLR-5659.1–.5 (the strip holds
  the keys).
- **Statement:** The system shall open one palette on `ctrl+p` over every screen, as Windows
  Terminal and kitty deliver the key, except while the one-line strip is open.
- **Validation:** `test` — pilot and the parser probe.
- **Numeric pass threshold:** all LLR-5906.n thresholds.
- **Acceptance test(s):** AT-5906.
- **Negative control:** declare the seat row without the `check_action` allowance: `ctrl+p` on the
  home, the capture pad and the Plan opens nothing → TC-7029, AT-5906 RED.

### HLR-5907 — a stage in one cell
- **Traceability:** batch 8's verdict «corrígelo en el lote 9» (a 2-day stage draws a lone `┫`) ·
  R-E1-R0-6 (the two-cell form) · LLR-5722.2 (the one bar drawing, amended).
- **Statement:** The system shall draw a stage whose plan span falls in one cell of the field as
  the two-cell form `┣┫`, wherever a stage bar is drawn from two dates (the stage gantt; the
  Plan's stage rows, its solo slots and THE BOARD IN THOSE WEEKS — `views.stage_cells`' callers
  `line_row`, `slot_rows`, `board_rows`, `audit/e1-extract-diff-report.md`), and every other span as
  shipped.
- **Validation:** `test` — layer 0 (`views._stage_cells` on synthetic axes) and pilot (the Plan at
  80×24).
- **Numeric pass threshold:** all LLR-5907.n thresholds.
- **Acceptance test(s):** AT-5907.
- **Negative control:** the shipped drawing: at 80×24 `Lanzamiento 2` reads
  `plan_80x24.typed.lanzamiento_before` (a lone `┫`) → TC-7031, AT-5907 RED.

### HLR-5908 — the deadline chip whole under 100 columns
- **Traceability:** batch 8's verdict (`deadli…`) · LLR-5841.2 (the width tiers, amended) ·
  R-E1-R0-7.
- **Statement:** The system shall give the Plan's size chip 8 cells under 100 columns, the gantt
  field one cell less, so the deadline row's chip reads `deadline` whole.
- **Validation:** `test` — layer 0 (`plan_view.plan_widths`) and pilot (the Plan at 80×24).
- **Numeric pass threshold:** all LLR-5908.n thresholds.
- **Acceptance test(s):** AT-5908.
- **Negative control:** the shipped tiers: the 80-column chip is 7 cells and reads `deadli…` →
  TC-7037, AT-5908 RED.

### HLR-5909 — the help's Legend column whole at 80×24
- **Traceability:** batch 8's verdict (the help's Legend column cut) · LLR-1104.1 (the help's line
  clip) · R-E1-R0-8.
- **Statement:** The system shall draw the help's Legend and Example above its Usage at the box's
  content width whenever the right column cannot hold them, and wrap the Example's meaning at
  spaces, so no Legend line, Example line or meaning is cut at 80×24.
- **Validation:** `test` — pilot (`?` at 80×24, 118×30, 194×29, 196×62) and layer 0.
- **Numeric pass threshold:** all LLR-5909.n thresholds.
- **Acceptance test(s):** AT-5909.
- **Negative control:** the shipped help at 80×24: `help.kanban@80x24.legend_cut` (3 lines end
  in `…`) → TC-7040, AT-5909 RED.

## 4. Low-level requirements

### 4.1 The palette lists the seat (HLR-5901)

- **LLR-5901.1 — Ubiquitous.** The system shall list in the `ctrl+p` palette one row per seat row
  but `^p Palette`, in every context.
  - Threshold: with no text typed, 75 seat rows (`seat_r0.palette_rows`) in each of the 10 views,
    the lens, the home, the capture pad, the Plan and the New project form (`gate_screens.*`);
    15/15.
  - *NC:* list only the rows live in the view (the shipped `palette_commands`) → the gantt lists
    66: RED. (TC-7001)
- **LLR-5901.2 — Ubiquitous.** The system shall paint each seat row as `<key>  <name>` in plain
  text, parsing no markup.
  - Threshold: the kanban's rows equal `palette.kanban.rows` (75 strings) as plain text; 75/75.
  - *NC:* one space between key and name → `?  Map` reads `? Map`: RED. (TC-7002)
- **LLR-5901.3 — Ubiquitous.** The system shall give each view-scoped row the help line
  `works in <views>` and every other seat row none.
  - Threshold: `palette.kanban.help` (22 rows: `s  Sort` → `works in Kanban`, `F  Focus` →
    `works in Gantt or Kanban`, `esc  Focus off` → `works in Gantt, Kanban or Setup`); the other
    53 seat rows carry no help; 75/75.
  - *NC:* keep the `views` tuple's own order → `F  Focus` reads `works in Kanban or Gantt`: RED.
    (TC-7003)
- **LLR-5901.4 — Event.** When the palette opens with no text typed, the system shall order its
  seat rows with those live in the current view first — universal rows first, then seat order —
  and then the others in seat order.
  - Threshold: the 10 views' rows equal `palette.<view>.rows` (`palette.kanban.first` `?  Map`;
    the gantt ends `… s  Sort, g  Group, z  Collapse, K  Proj↑, J  Proj↓, ⇥  Layout,
    ,  Save chain tpl, ␣  Toggle, ^s  Save`); over the Plan the order is the current view's; 11/11.
  - *NC:* seat order alone → the gantt's `s  Sort` comes before `F  Focus`: RED. (TC-7004)
- **LLR-5901.5 — Ubiquitous.** The system shall list Textual's own commands after the seat rows,
  sorted by title, as Textual offers them for the context.
  - Threshold: after the 75 seat rows, the kanban lists `Keys`, `Quit`, `Screenshot`, `Theme`
    and the Plan and the capture pad add `Maximize` (`audit.json` `surveys.*.ctrlp_discovery`);
    3/3 contexts.
  - *NC:* replace Textual's provider without re-listing its commands → `Theme` is gone: RED.
    (TC-7005)

### 4.2 Finding a command (HLR-5902)

- **LLR-5902.1 — Event.** When text is typed, the system shall list the rows whose key, name or an
  extra word holds the folded query.
  - Threshold: in each of the 10 views `plan` → first `p  Plan`, `new project` → `Q  New project`,
    `notices`, `tray` and `avisos` → `y  Notices` (`search.<view>.<word>`); 50/50.
  - *NC:* match the label and key only (the shipped filter) → `tray` and `avisos` list nothing:
    RED. (TC-7006)
- **LLR-5902.2 — Event.** When rows match, the system shall order them by tier — 3 when the cleaned
  query is the key (case kept) or the folded name, 2 when the name or one of its words or extra
  words starts with the folded query, 1 for any other match — and within a tier as with no text.
  - Threshold: `search_more` `'Q'` → `Q  New project`, `q  Quit`; `'q'` → `q  Quit`,
    `Q  New project`; `'focus'` → `5  Focus`, `F  Focus`, `esc  Focus off`; `'proj'` → `T  Pin proj`,
    `K  Proj↑`, `J  Proj↓`, `Q  New project`, `P  Projects`; 4/4.
  - *NC:* compare the key case-folded → `'Q'` lists `q  Quit` first: RED. (TC-7007)
- **LLR-5902.3 — Ubiquitous.** The system shall name `Q` `New project` (was `New proj`) and give
  `y` the extra words `tray` and `avisos`, which match and are never painted.
  - Threshold: `seat_r0.q_label`, `seat_r0.y_words`; the row found by `avisos` reads
    `y  Notices` and holds neither extra word; `'AVISOS'` finds it; 3/3.
  - *NC:* paint the extra words → the row reads `y  Notices (tray, avisos)`: RED. (TC-7008)
- **LLR-5902.4 — Unwanted.** If the query holds control characters, then the system shall remove
  them before matching.
  - Threshold: `'pl\x00an'` → `p  Plan`; `'pl\x1b[31man'` → no row (the escape byte removed, the
    rest literal); 2/2.
  - *NC:* match the raw query → `'pl\x00an'` lists nothing: RED. (TC-7009)
- **LLR-5902.5 — Unwanted.** If the query holds markup, then the system shall match it as literal
  text and paint no style from it.
  - Threshold: `'[b]plan[/b]'` → no row, Textual's `No matches found`, no exception; 1/1.
  - *NC:* read the query through `Text.from_markup` → it finds `p  Plan`: RED. (TC-7010)
- **LLR-5902.6 — Unwanted.** If the cleaned query is empty, then the system shall list every row as
  with no text.
  - Threshold: `'   '` → `palette.kanban.rows` (75); 1/1.
  - *NC:* match the spaces as text → no row: RED. (TC-7011)
- **LLR-5902.7 — Unwanted.** If no row matches, then the system shall show Textual's
  `No matches found` and run nothing on `↵`.
  - Threshold: `'zzz'` → no row; `↵` leaves the screen stack, the board and the notices as they
    were; 3/3.
  - *NC:* run the last highlighted row → a command runs: RED. (TC-7012)
- **LLR-5902.8 — Unwanted.** If the query is 10,000 characters, then the system shall answer within
  100 ms with no row.
  - Threshold: the provider's search of `'x' × 10,000` in the kanban → no row, best of 3 under
    0.1 s on the CI's windows-latest and on Linux (the mirror: `search_timing_mirror_s`); 2/2.
  - *NC:* Textual's fuzzy `Matcher` over every substring of the query → over 0.1 s: RED.
    (TC-7013)

### 4.3 Choosing a command (HLR-5903)

- **LLR-5903.1 — Event.** When a row is chosen on the main screen and its command is live in the
  current view, the system shall run its action as its key would there.
  - Threshold: the 524 audit choices that acted (`acts`, `acts unseen`) and the 44 that refused
    with the action's own notice (`m1`–`m10`, e.g. `p` in the gantt →
    `The Plan opens from the kanban: press 4, select a card of the project, then p.`; `Q` in the
    lens → `New project works on one board — esc leaves the lens first.`) give the same outcome
    from the new palette, sampled: `p`, `Q`, `y` in the 10 views and the lens (33), and every
    view-scoped row in one view where it is live (22); 55/55.
  - *NC:* treat a row with no `views` as not live → `y  Notices` is refused: RED. (TC-7014)
- **LLR-5903.2 — Unwanted.** If a row is chosen on the main screen and its command is not live in
  the current view, then the system shall notify `<name> works in <views> — press <keys> first.`
  and run nothing.
  - Threshold: `gate_main` (per view, the 22 texts of `refuse_view`: the gantt's `s` →
    `Sort works in Kanban — press 4 first.`, the flow's `d` →
    `Due works in Lanes, Agenda, Gantt, Kanban, Focus or Chains — press 1, 2, 3, 4, 5 or 6 first.`,
    the kanban's `C` → `Chain works in Gantt or Chains — press 3 or 6 first.`); per view the
    refusal count `gate_main_counts`; the board, the view and the screen stack unchanged; 10/10
    views.
  - *NC:* run the action (the shipped path) → the gantt's `s` changes nothing and says nothing:
    RED. (TC-7015)
- **LLR-5903.3 — Unwanted.** If a row is chosen over another screen and its action is not a screen
  key the shipped `check_action` allows there, then the system shall notify
  `<name> works on the board — esc leaves this screen first.` and run nothing.
  - Threshold: `gate_screens.<ctx>.gate`: the home refuses 70 rows, the capture pad and the Plan 69,
    the New project form 74 (e.g. `y` on the Plan → `Notices works on the board — esc leaves this
    screen first.`, `n` on the home → `Capture works on the board — esc leaves this screen
    first.`); the stack unchanged; 4/4.
  - *NC:* use the shipped `check_action` alone → `p` over the New project form opens the Plan over
    the form: RED. (TC-7016)
- **LLR-5903.4 — Event.** When a row is chosen over another screen and its action is a screen key
  the shipped `check_action` allows there, the system shall run it.
  - Threshold: `gate_screens.<ctx>.runs`: the home `%`, `@`, `A`, `N`, `q`; the capture pad and
    the Plan those and `n`; the form `q`; 4/4 (the Plan's `q` asks the shipped quit question while
    a draft waits).
  - *NC:* refuse every row over another screen → `A  All boards` over the Plan is refused: RED.
    (TC-7017)
- **LLR-5903.5 — Event.** When the palette was opened over the `?` help or its full map (`m`), the
  system shall close those screens before it decides and runs.
  - Threshold: the kanban, `?`, `?`, `s  Sort` → the stack is the main screen alone and the sort
    changed; the gantt, `?`, `m`, `ctrl+p`, `s  Sort` → the help and the map closed and
    `refuse_view.s`; 2/2.
  - *NC:* decide with the help on top → the kanban's `s` gets the screen refusal: RED. (TC-7018)
- **LLR-5903.6 — Ubiquitous.** The system shall give each palette refusal severity `warning`,
  title `Palette` and markup off, through the shipped `notify` (so the tray keeps it).
  - Threshold: the gantt's `s` and the Plan's `y` → `(warning, Palette, <text>)` with
    `markup=False`, each kept in the tray's THIS SESSION group; 2/2.
  - *NC:* title `Commands` → RED. (TC-7019)
- **LLR-5903.7 — Ubiquitous.** The system shall build `<views>` and `<keys>` by the join of the
  row's views in the view keys' order.
  - Threshold: `join_or` (`Kanban`; `Gantt or Kanban`; `Lanes, Agenda, Gantt, Kanban, Focus or
    Chains`) and `refuse_view.esc` → `Focus off works in Gantt, Kanban or Setup — press 3, 4 or 0
    first.`; 4/4.
  - *NC:* join with `and` → `Gantt and Kanban`: RED. (TC-7020)
- **LLR-5903.8 — Unwanted.** If the palette closes with no row chosen (`esc`, a click outside),
  then the system shall run nothing and notify nothing.
  - Threshold: `ctrl+p`, `esc` in the kanban and on the Plan → stack, board and notices
    unchanged, the Plan's field holds its text; 2/2.
  - *NC:* run the highlighted row on close → a command runs: RED. (TC-7021)

### 4.4 One palette (HLR-5904)

- **LLR-5904.1 — Event.** When `?` is pressed in the help, the system shall open the `ctrl+p`
  palette over it.
  - Threshold: the kanban, `?`, `?` → Textual's `CommandPalette` on top with
    `palette.kanban.rows`; `taskboard.modals` has no `CommandPalette`; the help's hint row stays
    `m full map · ? palette · esc/q closes`; 3/3.
  - *NC:* the shipped `action_palette` → `modals.CommandPalette` with its 69 live rows: RED.
    (TC-7022)

### 4.5 The seat and the `?` legends (HLR-5905)

- **LLR-5905.1 — Ubiquitous.** The system shall declare `ctrl+p` in the seat as
  `Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True,
  group="system", bar=False)` right after `B Boards`, so Textual adds no binding of its own.
  - Threshold: `seat_r0.ctrl_p_row`, `seat_r0.ctrl_p_index` (4); the app's bindings hold exactly
    one `command_palette` binding, a priority one on `ctrl+p`; 2/2.
  - *NC:* no seat row → Textual's own binding, and `^p` on no Global line: RED. (TC-7023)
- **LLR-5905.2 — Ubiquitous.** The system shall paint each view's `?` Global line as the seat rows
  off the bar and live in the view, in seat order, `<key> <name>` each.
  - Threshold: `global.<view>.r0` for the 10 views (17 entries: `^p Palette` first, then
    `o URL` … `Q New project` … `y Notices`), laid out as `global.<view>.rows_r0` (4 rows at
    content width 69, 3 at 103); 10/10.
  - *NC:* the shipped seat → `global.<view>.shipped` (no `^p`, `Q New proj`): RED. (TC-7024)
- **LLR-5905.3 — Ubiquitous.** The system shall list each view-scoped key in the `?` Keys band of
  exactly the views where it is live.
  - Threshold: `audit-table.md` §A legend cells: each of the 22 view-scoped keys `B` in its views
    and `–` elsewhere, the lens as the kanban; `p`, `Q`, `y` `G` in the 10 views and the lens;
    11/11 contexts.
  - *NC:* list every key in every band → `s Sort` in the gantt's band: RED. (TC-7025)
- **LLR-5905.4 — Ubiquitous.** The system shall keep the key bar as shipped in every view, layer
  and width, `^p` never on it.
  - Threshold: `keymap.key_bar_plain(w, view, layer)` equal to the shipped for w ∈ {80, 118, 194,
    196}, the 10 views and both layers; 80/80.
  - *NC:* `bar=True` on the `^p` row → `^p Palette` on every bar: RED. (TC-7026)
- **LLR-5905.5 — Ubiquitous.** The system shall document `ctrl+p` in the README's `## Keys` table
  with the row `| \`ctrl+p\` | Palette | Find any command by its key or its name and run it; in a
  view where it does not work it says where it does. \`?\` in the help opens it too, and Textual's
  own commands (Keys, Theme, Screenshot) follow the app's |`.
  - Threshold: the README holds that row once, after the `B` row; the law guard
    `test_the_readme_keybinding_table_matches_the_seat` passes with the new seat row; 2/2.
  - *NC:* no README row → the law guard fails on `^p`: RED. (TC-7027)

### 4.6 `ctrl+p` reaches the app (HLR-5906)

- **LLR-5906.1 — Ubiquitous.** The system shall receive `ctrl+p` as the key `ctrl+p` from Windows
  Terminal's byte 0x10 and from kitty's `CSI 112;5 u`.
  - Threshold: `audit/probe-ctrl-p.txt` → `('ctrl+p', '\x10')` and `('ctrl+p', None)`; 2/2.
  - *NC:* bind `ctrl+shift+p` → neither form triggers it: RED. (TC-7028)
- **LLR-5906.2 — Event.** When `ctrl+p` is pressed over any screen, the system shall open one
  palette.
  - Threshold: the 10 views, the lens, the home, the capture pad, the Plan (its field focused),
    the help and the New project form each open it; `ctrl+p` inside the open palette opens no
    second; 16/16.
  - *NC:* the seat row without `command_palette` in `check_action`'s allowance over the held
    screens → nothing opens on the home, the capture pad and the Plan: RED. (TC-7029)
- **LLR-5906.3 — State.** While the one-line strip is open, the system shall open no palette on
  `ctrl+p`.
  - Threshold: the kanban, `d` (the when strip), `ctrl+p` → no palette, the strip open with its
    text; `E` (the entry strip) the same; 2/2.
  - *NC:* allow `command_palette` before the strip's check → the palette opens over the strip:
    RED. (TC-7030)

### 4.7 A stage in one cell (HLR-5907)

- **LLR-5907.1 — Event.** When a stage's plan start and end fall in one cell inside a field of at
  least 2 cells, the system shall draw `┣` in that cell and `┫` in the next, in the stage's tone.
  - Threshold: `bar_units.mid` (`........┣┫..........`), `first_cell`, `today_in_cell`; the Plan at
  80×24: `plan_80x24.typed.lanzamiento_after` and `plan_80x24.deadline.lanzamiento_after`
  (`┣┫`); 5/5.
  - *NC:* the shipped drawing → `bar_units.mid.shipped` (`........┫...........`): RED. (TC-7031)
- **LLR-5907.2 — Unwanted.** If that cell is the field's last, then the system shall draw `┣` in
  the cell before it and `┫` in it.
  - Threshold: `bar_units.last_cell` (`..................┣┫`); 1/1.
  - *NC:* always draw into the next cell → the `┫` is lost past the edge: RED. (TC-7032)
- **LLR-5907.3 — Event.** When such a stage closed after its plan end, the system shall draw the
  overrun `┅` in `soon` from the cell after the form's `┫` through the closed day's cell, closing
  `┫` in `soon` there, or the form's `┫` in `soon` when the closed day's cell is not past it.
  - Threshold: `bar_units.overrun_far` (`........┣┫┅┅┫.......`, tones `r0_tones`),
    `overrun_next` and `overrun_same` (`┣┫`, the `┫` in `soon`); 3/3.
  - *NC:* start the overrun after the stage's own cell → `overrun_far` reads `┣┅┅┅┫`: RED.
    (TC-7033)
- **LLR-5907.4 — Ubiquitous.** The system shall blank the today column on a form only where TODAY
  lies in the stage's own span.
  - Threshold: `bar_units.today_next_cell` (the form's `┫` on the today column stays drawn:
    `.........┣┫.........`); 1/1.
  - *NC:* read the form's cells as the span → the `┫` on the today column is blanked: RED.
    (TC-7034)
- **LLR-5907.5 — Ubiquitous.** The system shall draw every span that is not one cell, and a stage
  in a one-cell field, as shipped.
  - Threshold: `bar_units.sweep` (4,000 seeded spans, 3,891 not one cell, 0 differ),
    `bar_units.one_cell_field` (`┫`), `bar_units.two_cells`; 3/3.
  - *NC:* widen every span by one cell → the sweep differs: RED. (TC-7035)

### 4.8 The deadline chip (HLR-5908)

- **LLR-5908.1 — Ubiquitous.** The system shall size the Plan's columns under 100 columns as
  field 24, chip 8, end 6 and the gantt field the rest after three gutters (at least
  `GANTT_MIN`), and from 100 columns as shipped.
  - Threshold: `plan_80x24.widths_tiers` (9 widths: 80 → `[24, 8, 6, 39]`, 99 → `[24, 8, 6, 58]`,
    100 → `[30, 9, 7, 51]` unchanged); every chip word fits 8 cells (`task`, `deadline`,
    `~260d !`); 10/10.
  - *NC:* the shipped tier → 80 gives chip 7: RED. (TC-7036)
- **LLR-5908.2 — Ubiquitous.** The system shall draw the Plan at 80×24 as
  `plan_80x24.*.frame_after` — the deadline row's chip `deadline` and `Lanzamiento 2`'s `┣┫`.
  - Threshold: `plan_80x24.deadline.deadline_row_after`; the typed and deadline frames row by row
    against `frame_after` (the clock row masked); 3/3.
  - *NC:* the shipped Plan → `deadline_row_before` (`deadli…`): RED. (TC-7037)

### 4.9 The help's Legend column (HLR-5909)

- **LLR-5909.1 — State.** While the help's right column is narrower than its widest Legend line or
  its Example line, the system shall draw the Legend and the Example above the Usage at the
  content width.
  - Threshold: `help.*.r0.stacked`: the kanban, gantt, lanes and chains at 80×24 stacked (right
    21 < the widest Legend or Example line; the chains' by its Example, 46); the kanban and gantt at 196×62 and 194×29 and the gantt at 118×30 side by side;
    8/8.
  - *NC:* the shipped layout → side by side at 80×24: RED. (TC-7038)
- **LLR-5909.2 — State.** While the help is stacked, the system shall draw, top to bottom, the
  Legend, the Example, the Usage and the Keys band.
  - Threshold: at 80×24 in the kanban the `Legend` heading's row is above the `Example` heading's,
    which is above `Usage`'s, and the Keys band's heading below all three; 1/1.
  - *NC:* keep the DOM order → `Usage` above `Legend`: RED. (TC-7039)
- **LLR-5909.3 — Ubiquitous.** The system shall show each Legend line whole when the width it is
  given holds it, and clip it by LLR-1104.1 otherwise.
  - Threshold: at 80×24 the kanban's, gantt's, lanes' and chains' Legend lines equal
    `help.*@80x24.r0.legend` (no `…`; shipped `legend_cut` 3, 4, 6 and 0 lines); 4/4.
  - *NC:* clip at the side-by-side right column → `▐  project band, by…`: RED. (TC-7040)
- **LLR-5909.4 — Ubiquitous.** The system shall wrap the Example's meaning at spaces into rows no
  wider than its column.
  - Threshold: `help.kanban@80x24.r0.meaning_rows` (2 rows at 69), `help.kanban@196x62.r0.
    meaning_rows` (2 rows at 56), `help.gantt@80x24.r0.meaning_rows` (1 row); 3/3.
  - *NC:* the shipped `Label` → the 196 meaning ends `· 2 wa`: RED. (TC-7041)
- **LLR-5909.5 — Ubiquitous.** The system shall keep every view's Example line at most 69 cells,
  the content width at 80 columns.
  - Threshold: `help_examples_all` (10 views), `help_examples_widest` 46; 10/10.
  - *NC:* an Example line of 70 cells → it is cut at 80 columns: RED. (TC-7042)
- **LLR-5909.6 — State.** While the right column holds its widest Legend line and its Example line,
  the system shall keep the help side by side as shipped but the meaning's wrap.
  - Threshold: at 196×62 and 194×29 (kanban, gantt) and 118×30 (gantt) the frames equal the
    shipped `help.*.frame` but for the meaning's rows; 5/5.
  - *NC:* always stack → the 196 kanban draws Legend above Usage: RED. (TC-7043)

## 5. Acceptance tests (black-box, through keys)

Every AT pilots the real `TaskboardApp` (`tests/plan_view_fixture.py`'s three boards, TODAY
frozen, `Path.home()` faked by `tests/conftest.py`, clipboard stubbed) and reads every expected
value from `incR0/examples/examples.json`.

- **AT-5901** — the palette everywhere. `ctrl+p` in the kanban, the gantt, the flow, the lens, the
  home, the capture pad, the Plan → 75 seat rows in `palette.<view>.rows` order, help lines as
  `palette.<view>.help`, then Textual's commands. Covers HLR-5901, LLR-5901.1–.5.
- **AT-5902** — the owner's words. In each of the 10 views type `plan`, `new project`, `notices`,
  `tray`, `avisos` → the first row `search.<view>.<word>[0]`; `'Q'`, `'[b]plan[/b]'`, `'   '`,
  `'zzz'` and 10,000 `x` as `search_more`. Covers HLR-5902, LLR-5902.1–.8.
- **AT-5903** — choosing. The gantt: `s  Sort` → `refuse_view.s`; the kanban: `y  Notices` → the
  panel opens; the flow: `p  Plan` → the Plan's own refusal `m1`; the Plan: `y  Notices` →
  `refuse_screen.y`; the home: `A  All boards` → the agenda; `?`, `?`, `s  Sort` in the kanban →
  sorted, help closed; `esc` → nothing. Covers HLR-5903, LLR-5903.1–.8.
- **AT-5904** — one palette. `?`, `?` in the kanban → the `ctrl+p` palette with the same rows.
  Covers HLR-5904, LLR-5904.1.
- **AT-5905** — the legends. `?` in each of the 10 views → the Global line `global.<view>.rows_r0`
  for its content width; the Keys band per `audit-table.md` §A; the key bar as shipped; the
  README row. Covers HLR-5905, LLR-5905.1–.5.
- **AT-5906** — the key. `ctrl+p` over each screen opens one palette; under the `d` and `E`
  strips none; the parser forms. Covers HLR-5906, LLR-5906.1–.3.
- **AT-5907** — the one-cell stage. The Plan at 80×24 with `pf.scn("typed")` → the `Lanzamiento 2`
  row `plan_80x24.typed.lanzamiento_after`; the unit axes `bar_units.*`. Covers HLR-5907,
  LLR-5907.1–.5.
- **AT-5908** — the chip. The Plan at 80×24 with `pf.scn("deadline")` → the frame
  `plan_80x24.deadline.frame_after` (clock row masked). Covers HLR-5908, LLR-5908.1–.2.
- **AT-5909** — the help. `?` at 80×24 in the kanban, gantt, lanes and chains → stacked, Legend
  first, no line cut; at 196×62, 194×29 and 118×30 side by side. Covers HLR-5909,
  LLR-5909.1–.6.

## 6. Slice of functions to change (verified at file:line on `489c32c`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/keymap.py` | `Key` (`:39-49`) | append `words: tuple[str, ...] = ()` | LLR-5902.3 |
| 2 | `taskboard/keymap.py` | `KEYMAP` (`:55-233`) | the `^p Palette` row after `B` (`:62`); `Q`'s label `New project` (`:181`); `y`'s `words=("tray", "avisos")` (`:219`) | LLR-5902.3, LLR-5905.1, LLR-5905.2 |
| 3 | `taskboard/keymap.py` | `palette_commands` (`:344-350`) → `palette_rows(view)` | replaced: every seat row but `^p`, live first (universal first), then the rest, in seat order | LLR-5901.1, LLR-5901.4 |
| 4 | `taskboard/keymap.py` | `palette_tier(key, query)` (new) | the cleaned/folded query against key, name and words; tiers 3/2/1/0 | LLR-5902.1, .2, .4, .5, .6 |
| 5 | `taskboard/keymap.py` | `works_in(key)`, `refuse_view(key)`, `refuse_screen(key)` (new) | the join of views and keys; the two refusal texts; the help line | LLR-5901.3, LLR-5903.2, .3, .7 |
| 6 | `taskboard/app.py` | `SeatCommands(Provider)` (new; `discover`, `search`) | the seat rows (plain `Text`, help line), then `App.get_system_commands(screen)` rows; search by `palette_tier`, scores = tiers | LLR-5901.1–.5, LLR-5902.1–.8 |
| 7 | `taskboard/app.py` | `TaskboardApp.COMMANDS` (new, `:2978`) | `{SeatCommands}` (Textual's system provider replaced; its commands re-listed by row 6) | LLR-5901.5 |
| 8 | `taskboard/app.py` | `TaskboardApp._on_palette_run` (`:4362-4372`) → `palette_run(action)` | the gate: close help screens; main screen → `refuse_view` or `run_action`; another screen → a screen key `check_action` allows runs, else `refuse_screen`; notices `warning`, `Palette`, markup off | LLR-5903.1–.8 |
| 9 | `taskboard/app.py` | `TaskboardApp.check_action` (`:3125-3182`) | `command_palette` allowed where the held screens allow `quit` (the strip still holds it) | LLR-5906.2, LLR-5906.3 |
| 10 | `taskboard/modals.py` | `HelpModal.action_palette` (`:4130-4132`) | opens `self.app.action_command_palette()` | LLR-5904.1 |
| 11 | `taskboard/modals.py` | `CommandPalette` (`:4191-4277`) and its imports (`app.py:53`, `modals.py:59` `palette_commands`) | removed | LLR-5904.1 |
| 12 | `taskboard/modals.py` | `HelpModal.DEFAULT_CSS`, `compose` (`:4063-4103`), `_fit_keys` (`:4111-4120`) | stacked when the right column cannot hold the widest Legend or Example line (Legend, Example, Usage, Keys); the meaning wraps (`width: 1fr`) | LLR-5909.1–.6 |
| 13 | `taskboard/views.py` | `_stage_cells` (`:4294-4327`) | the two-cell form, the overrun after it, the today rule on the stage's own span | LLR-5907.1–.5 |
| 14 | `taskboard/plan_view.py` | `plan_widths` (`:101-113`) | chip 8 under 100 columns, the gantt one less | LLR-5908.1, .2 |
| — | `README.md` | `## Keys` table | the `ctrl+p` row (docs, not a source file) | LLR-5905.5 |

**Count:** 14 slice units in **5 source files** (`keymap.py`, `app.py`, `modals.py`, `views.py`,
`plan_view.py`) — one over the increment's cap of 4. The deadline chip is drawn by
`plan_view.plan_widths` and `plan_view.line_row` (`plan_view.py:444`), not by `views.py` as the
commission assumed; no change in `views.py` alone can widen it (`views.fit` serves every view).
`e1-notes.md` §Split asks the conductor to approve 5 files or split R0 into R0a (HLR-5901..5906:
`keymap.py`, `app.py`, `modals.py`) and R0b (HLR-5907..5909: `views.py`, `plan_view.py`,
`modals.py` — `HelpModal`'s layout only).

Unchanged and reused: `keymap.global_keys`, `bar_keys`, `fit_bar`, `key_bar_plain`,
`modals.global_lines`, `keys_grid`, `_clip_words`, `_HelpLine`, `views.legend_entries`,
`views.help_example`, `views.stage_cells`, `plan_view.line_row`, every action of the seat.

## 7. Windows-first key record

Textual 8.2.8. Windows: the driver feeds each key-down's `uChar.UnicodeChar` to `XTermParser`;
ctrl+p is 0x10 → key `ctrl+p`. Linux: the driver asks kitty for flags 25; kitty sends
`CSI 112;5 u` → `ctrl+p` (herdr forwards the protocol; it swallows only `ctrl+b`). Windows
Terminal binds `ctrl+shift+p` to its own palette by default, not `ctrl+p` (an assumption from its
defaults, checked on the owner's Windows pass: `e1-notes.md` §5).

| key | reaches the app? | evidence | fallback |
|---|---|---|---|
| `ctrl+p` | yes: 0x10 and `CSI 112;5 u` → `ctrl+p` | `audit/probe-ctrl-p.txt` | `?` then `?` (the help) opens the same palette |
| `?` then `?` | yes: shipped seat key and the help's binding | shipped | — |

## 8. Counts

9 HLR (HLR-5901..HLR-5909), 43 LLR, 9 AT (AT-5901..AT-5909), 52 requirements; TC-7001..TC-7052
(`02-test-cases-R0.md`). 5 source files, 14 slice units. Every LLR has one exact negative
control. Under the ~80 bound; a split is asked only for the file cap (§6).

## Amended canon requirements

| canon id | status | amended text |
|---|---|---|
| `LLR-1603.2` | amended (fixed: stale counts) | keymap shall provide global_keys(view) — the live KEYMAP entries with bar=False, in declaration order, `^p Palette` first (LLR-5905.2); HelpModal shall paint them as Global <show> <label> <show> <label> … (entries joined by two spaces) docked at the bottom of the box, outside the scrolled content, wrapped only at an entry boundary when the content width cannot hold one line, with the m full map · ? palette · esc/q closes hint on its own pinned row below it: 4 pinned rows at 118×30 (content width 103, the global line in 3 rows), 5 at 80×24 (content width 69, the global line in 4 rows) (`global.*.rows_r0`). |
| `LLR-5627.4` | amended (extended) | The system shall list `# Tags` and `% Milestone classes` in the palette (choosing each in the kanban or the gantt opening its screen; in any other view `# Tags` refused with `Tags works in Gantt or Kanban — press 3 or 4 first.`, LLR-5903.2) and in the `?` help — `% Milestone classes` on the global line and `# Tags` in the per-view Keys band of the kanban and the gantt. |
| `LLR-5729.9` | amended (fixed: `;` is the key bar's layer toggle, not the palette) | The system shall receive every key the stage gantt uses — `3` (the view), `#` (batch 5's lens picker), `F` (one project), `E` (incG2's entry strip), `↑`/`↓`, `k`/`j`, `<`/`>`, `esc` and `↵` — through Textual's Windows Terminal path as the shipped keys are received, with the palette (`ctrl+p`, or `?` then `?`) listing `# Tags`, `F Focus`, `E Entry`, `< Stage−` and `> Stage+` as their fallback (R-E1-2; E3-G3-13, split from LLR-5729.2). |
| `HLR-5851` | amended (words) | The system shall open the shipped new-project form on `Q` instead of `p`, with the seat, the `?` help, every in-app string and the README naming `Q` New project. |
| `LLR-5851.2` | amended (words) | The system shall declare `Q` as the seat row `seat.Q`, right after P2's `seat.p`, palette-only, so the `?` help pins `Q New project` after `p Plan`. |
| `LLR-5841.2` | amended (extended) | The system shall size the Plan's columns by the width tiers: the field, a one-cell gutter, the size chip, a gutter, the gantt field, a gutter and the end chip — field 34, chip 10, end 7 from 150 columns; 30, 9, 7 from 100; 24, 8, 6 below (LLR-5908.1); the gantt field the rest, at least `GANTT_MIN`. |
| `LLR-5722.2` | amended (extended) | While a stage row is drawn, the system shall draw its bar `┣` at its start cell, `━` through its plan-end cell and `┫` at its plan end — a span whose start and end fall in one cell drawn as `┣┫` in that cell and the next, or the cell before and it at the field's last cell (LLR-5907.1–.2) — in `over` while blocked, `reached` when done, and the project's hue otherwise, clipped with `◂` or `▸` at a window edge and crossed by the today rule when TODAY lies in the span — no bar cell for a stage whose start or end is absent or unparsable; the one bar drawing takes a fill — `━` on the stage gantt (unchanged), `╍` for the Plan's estimated size (LLR-5842.1, LLR-5842.9). |
| `LLR-5722.3` | amended (extended) | While a done stage's closed date is after its plan end, the system shall draw after its plan-end `┫` (the form's `┫` for a one-cell span, LLR-5907.3) the overrun run `┅` in `soon` (`#fbbf24`) from the next cell through the closed date's cell and a closing `┫` in `soon` there, clipped to the field with `▸` at the edge if the closed date leaves the window. |

Checked and left unchanged: `HLR-1603`, `LLR-1603.1` (the Keys band stays under the columns, last
when stacked), `LLR-1104.1` (the help's word-boundary clip, applied by LLR-5909.3), `LLR-5808.4`
(`y Notices` in `?`, the palette and the README), `LLR-5840.6`, `LLR-5639.1` (`?` then `?` is
still the fallback; it opens the same palette), `HLR-2204`, `HLR-2401`, `HLR-2504`, `HLR-2606`,
`LLR-2606.1`, `LLR-1001.2`, `LLR-1301.2`, `LLR-3107.1` (each "listed by `?` and the palette":
still true, the palette now lists every seat row), `LLR-5659.1–.5` (the strip holds `ctrl+p`
too, LLR-5906.3). No canon requirement is superseded.

## Cross-increment seams

- **R3** adds the postmortem key to `KEYMAP` only: its palette row, help line, search and refusal
  texts come from rows 3–5 and 8 of §6 with no further code (I-R0-1). Its `?` listing follows
  LLR-5905.2/.3 by the same generation.
- **R1** and **R2** do not touch R0's slice. R1's recording calls in `app.py` sit in the actions;
  R0's `palette_run` calls `run_action`, so a command chosen from the palette records exactly as
  its key would.
