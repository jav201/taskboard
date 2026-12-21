# Requirements — taskboard — incR0a, palette and legends (batch 2026-12-18-batch-02)

Split from incR0 at E3 (R-E1-B9-1, R-E3-B9-1, finding E3-R0-1). incR0a holds HLR-5901..HLR-5906:
the `ctrl+p` palette, the key seat and the `?` legends. incR0b holds HLR-5907..HLR-5909 (80×24)
and HLR-5960..HLR-5961 (a roadblock's days without follow-up in working days). The E1 text is
`incR0/01-requirements.md` at commit `54f3928`; every id moved here keeps its number. The E3
corrections, finding by finding, are in `incR0a/e3-corrections.md`; a requirement an E3 finding
changed carries its tag, e.g. *(E3-R0-6)*.

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R0, US-5901; the owner's standing rule
on the `?` legends and the `ctrl+p` palette); rulings: `00-e1-rulings.md` (R-OWN-9-1, R-E1-B9-1),
`00-e3-rulings.md` (R-E3-B9-1, -2, -5); pinned interfaces: `interfaces.md`; the audit:
`incR0/audit/audit-table.md` from `incR0/audit/audit.json` (the real `TaskboardApp` through
`run_test`, 14 contexts, 647 choices). Base `489c32c` (`taskboard/` identical to `main`
`6c7221d`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5901, HLR-5901..HLR-5906, LLR-5901.1..LLR-5906.3, AT-5901..AT-5906,
>   TC-7001..TC-7030, TC-7044..TC-7049, TC-7053..TC-7059.
> - Every computed value, row, message and width below is read from
>   `incR0a/examples/examples.json`, produced by `incR0a/examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python`; it forces a throwaway HOME before importing
>   `taskboard`, freezes TODAY through `tests/plan_view_fixture.freeze`, stubs the clipboard,
>   reads the shipped seat, and runs the real app through `run_test` over the 11 contexts of
>   `gate_screens`). R0a's rules are mirrored in that script (`r0a_seat`, `palette_rows`, `tier`,
>   `search`, `textual_rows`, `refuse_view`, `refuse_screen`, `gate_rule`, `r0a_global`). Each
>   threshold names its key.
> - TODAY is Friday 2026-12-18 (`today`, `today_weekday`); Textual 8.2.8 (`textual`).
> - The rulings applied are R-E1-R0-1..R-E1-R0-5, R-E1-R0-9 (`incR0/e1-notes.md`, accepted by
>   `00-e1-rulings.md`) and the E3 rulings above.

## 1. Scope

**In:**
- **The `ctrl+p` palette** (Textual's command palette, the one the owner names): it lists every
  command of the key seat (`keymap.KEYMAP`), from every screen, with Textual's own commands after
  them; finds a command by its key, its name and its extra words, English and Spanish; runs it
  where its key would act, and refuses with one exact notice where it would not. The audit found
  that today it lists only Textual's four or five system commands (`audit-table.md` §C) and finds
  none of the owner's words (§B).
- **One palette (R-OWN-9-1).** `?` in the help opens the same palette; the help's own list
  (`modals.CommandPalette`, reached by `?` then `?`) retires. Textual's `Keys` panel stays.
- **The seat.** `ctrl+p` becomes a seat key (`^p Palette`, off the bar, first on the `?` Global
  line); `Q`'s word becomes `New project`; the extra search words of LLR-5902.3.
- **The `?` legends.** Each view's Global line and Keys band, as the audit read them, plus `^p`.
  The README's `## Keys` table gains the `ctrl+p` row.
- Hostile input: the palette's query — size (10,000 characters), control characters, markup,
  spaces only, no match, accents.

**Not in:**
- The three 80×24 flaws and the tray's working days: incR0b.
- Textual's own `Keys` panel (`ctrl+p` → `Keys`): it stays as it is (R-OWN-9-1).
- Keys whose action does nothing with no task selected, or at the setup cursor's row (the audit's
  `S` cells: 79 choices, `audit-table.md` §E). They depend on the state, not the view; finding
  F-R0-3 proposes them for a later batch.
- The home's, the capture pad's and the Plan's own key lines *(E3-R0-14)*. `^p` acts there and
  is not listed on them: the precedent is `ctrl+q`, shown only in the full map (`app.py:170-177`,
  the `HelpScreen` docstring). `^p` is shown on every view's `?` Global line and in the full map.
  No key line changes, and no R0a file crosses into incR0b's `plan_view.py`.
- Spanish words beyond R-E1-B9-1's list (e.g. `buscar`, `deshacer`, `bloqueado`, `agregar`):
  R-E3-B9-5 fixes the list; a longer one is for the owner's review (`e3-corrections.md`,
  addendum A-R0a-4). `postmortem` comes with R3's own row (I-R0-1).
- An inaccessible board: no R0a path reads a board file (the palette's rows are seat constants).
- Any change to `history.py`, `entries.py`, `models.py`, `views.py`, `plan_view.py`, `tray.py`,
  `report_html.py`, the key bar, a key's action, or the tests (E4 writes R0a's tests and the
  re-baselines of `02-test-cases-R0a.md`).

**Definitions.**
- *Seat row*: one `keymap.Key` of `KEYMAP`. Its *key* is `show`, its *name* is `label`, its
  *extra words* are the new `Key.words` (default none). R0a's seat: `seat_r0a` (76 rows; the
  shipped seat has 75).
- *View-scoped row*: a seat row whose `views` is not `None`. It is *live* in view V when V is in
  its `views`; any other row is live in every view. The 22 view-scoped rows:
  `seat_shipped.view_scoped`.
- *View name*: the name of the view's own seat row (`1 Lanes` … `0 Setup`, `seat_shipped.views`).
- *Join*: one item `A`; two `A or B`; more `A, B or C` (`join_or`). A row's views and their keys
  are joined in the view keys' order 1, 2, … 9, 0.
- *Palette row*: every seat row but `^p Palette` (75, `seat_r0a.palette_rows`; 74 over the boards
  home, LLR-5901.7), then Textual's own commands but `Quit`, `Maximize` and `Minimize`
  (`textual_listed`: `Keys`, `Screenshot`, `Theme`) *(E3-R0-12)*. A seat row reads
  `<key>  <name>` (two spaces); a Textual row reads its title.
- *Context*: the screen the palette was opened over, once the help screens are closed
  (LLR-5903.5): the *main screen* (any view, a lens included) or *another screen* — the boards
  home, the capture pad, the Plan, the agenda of every board, the people directory, the milestone
  classes, the added list, the presentation, any modal or picker (`gate_screens.<ctx>.screen`).
- *Text screens* *(E3-R0-6, R-E3-B9-2)*: the capture pad (`CaptureView`) and the Plan
  (`PlanView`). Letters typed there are text, so the palette runs no board command over them
  but `q`.
- *Current view*: the main screen's `view_mode`, whatever screen is on top.
- *Query*: the palette's typed text. *Cleaned*: control characters removed by the shipped
  `models.strip_controls`, outer whitespace trimmed, inner runs of whitespace one space.
  *Folded* *(E3-R0-5, R-E3-B9-5)*: cleaned, its accents dropped by the shipped `models._fold`
  rule (NFKD, combining marks removed, lower-cased), then `str.casefold`. The same fold applies to
  a row's key, name and extra words.
- *Screen keys*: `quit`, `agenda_all`, `people_directory`, `marks_manager`, `added_list`,
  `capture` — the seat actions the shipped `check_action` lets act while another screen is on the
  stack.
- *Messages (exact):* the view refusal `<name> works in <views> — press <keys> first.`; the screen
  refusal `<name> works on the board — esc leaves this screen first.`; a row's help
  `works in <views>`; notice title `Palette`. Every value is built from seat constants (no stored
  or typed text). A notice is painted with markup off; a help line is escaped before Textual reads
  it as markup (LLR-5901.8) *(E3-R0-9)*.

## 2. Source user stories

- **US-5901 (R0 — commands I can find).** As the owner, every key batch 8 added or moved (`p`
  Plan, `Q` New project, `y` Notices) shows in the `?` legend of each view where it acts, and in
  the `ctrl+p` palette under a name I can search. Invoking it from the palette works in the views
  where it applies; in other views it says plainly why it does not apply. (R0a's part; the three
  80×24 flaws are incR0b's.)

## 3. High-level requirements

### HLR-5901 — the `ctrl+p` palette lists the seat
- **Traceability:** US-5901 · the owner's standing rule («la paleta que aparecen con control+p»)
  · R-OWN-9-1 · the audit (`audit-table.md` §C: today 4–5 Textual rows, no app command).
- **Statement:** The system shall list in the `ctrl+p` palette, over every screen, every seat
  command but its own and, over the boards home, `B Boards` — its key, its name and, for a
  view-scoped one, where it works — followed by Textual's own commands but `Quit`, `Maximize` and
  `Minimize`.
- **Validation:** `test` — pilot (`ctrl+p` in each context) and layer 0 (the provider's rows).
- **Numeric pass threshold:** all LLR-5901.n thresholds.
- **Acceptance test(s):** AT-5901.
- **Negative control:** the shipped `App.COMMANDS`: the kanban's palette lists `Keys`, `Quit`,
  `Screenshot`, `Theme` only → TC-7001, AT-5901 RED.

### HLR-5902 — finding a command
- **Traceability:** US-5901 «under a name I can search» · the owner's «revisa bien como
  escribirlos» · R-OWN-9-1 («searchable in English and Spanish») · R-E1-B9-1, R-E3-B9-5 · the
  audit (§B: `new project`, `tray`, `avisos` find nothing in either palette).
- **Statement:** The system shall find a palette row by its key, its name and its extra words —
  English and the listed Spanish words — case, accents, spacing and word order ignored, the best
  match first.
- **Validation:** `test` — layer 0 (the provider's `search`) and pilot (typing in the palette).
- **Numeric pass threshold:** all LLR-5902.n thresholds.
- **Acceptance test(s):** AT-5902.
- **Negative control:** the shipped help palette's filter (substring of the label or key):
  `new project`, `tray`, `avisos` list nothing → TC-7006, AT-5902 RED.

### HLR-5903 — choosing a command *(E3-R0-6, R-E3-B9-2)*
- **Traceability:** US-5901 «works in the views where it applies … says plainly why» · the owner's
  «bindings que aplican según la vista» · the audit (view-scoped keys absent from the palette where
  not live) · R-E3-B9-2 (over the capture pad and the Plan the letters are typed text).
- **Statement:** The system shall run a chosen command where its key would act — over the capture
  pad and the Plan, `q` alone — and otherwise refuse it with one exact notice naming where it
  works, running nothing.
- **Validation:** `test` — pilot.
- **Numeric pass threshold:** all LLR-5903.n thresholds.
- **Acceptance test(s):** AT-5903.
- **Negative control:** run every chosen action as the shipped `_on_palette_run` does: `s Sort`
  chosen in the gantt changes nothing and says nothing → TC-7015, AT-5903 RED.

### HLR-5904 — one palette
- **Traceability:** US-5901 · R-OWN-9-1 («`? ?` opens the same palette») · R-E1-R0-2.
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
- **Validation:** `test` — pilot and the parser probe; the owner's Windows pass (manual).
- **Numeric pass threshold:** all LLR-5906.n thresholds.
- **Acceptance test(s):** AT-5906.
- **Negative control:** declare the seat row without the `check_action` allowance: `ctrl+p` on the
  home, the capture pad and the Plan opens nothing → TC-7029, AT-5906 RED.

## 4. Low-level requirements

### 4.1 The palette lists the seat (HLR-5901)

- **LLR-5901.1 — Ubiquitous.** The system shall list in the `ctrl+p` palette one row per seat row
  but `^p Palette`, in every context but the boards home.
  - Threshold: with no text typed, 75 seat rows (`seat_r0a.palette_rows`) in each of the 10
    views, the lens, and the 9 other screens of `gate_screens` but the home
    (`gate_screens.<ctx>.listed`: the capture pad, the Plan, the New project form, the agenda, the
    people directory, the milestone classes, the added list, the presentation, the tag picker);
    20/20 *(E3-R0-15)*.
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
- **LLR-5901.5 — Ubiquitous.** The system shall list Textual's own commands but `Quit`,
  `Maximize` and `Minimize` after the seat rows, sorted by title *(E3-R0-12)*.
  - Threshold: after the seat rows, `textual_listed` (`Keys`, `Screenshot`, `Theme`) in the
    kanban and in each of the 10 other contexts (`gate_screens.<ctx>.textual_listed`), the capture
    pad and the Plan included, where Textual offers `Maximize` too
    (`gate_screens.capture.textual_offered`); 11/11.
  - *NC:* re-list every command Textual offers → `quit` lists `q  Quit` and `Quit`, and over the
    Plan `Maximize` is listed, whose `esc` closes the Plan instead (`plan_view.py:763-765`): RED.
    (TC-7005)
- **LLR-5901.6 — Event.** When text is typed, the system shall rank Textual's listed commands by
  the tiers of LLR-5902.2 on their titles, after every seat row of the same tier *(E3-R0-12)*.
  - Threshold: `search_more['theme']` → `Theme`; `['keys']` → `Keys`; `['quit']` → `q  Quit`
    alone; `['s']` → `Screenshot` at index `search_s_screenshot_index` (10), right after the last
    tier-2 seat row (`search_s_seat_tier2_last`, 9; `search_s_tiers`); `search_max_over_plan`
    → no row; 5/5.
  - *NC:* yield Textual's commands before the seat's → `['s']` lists `Screenshot` before
    `8  Standup`: RED. (TC-7053)
- **LLR-5901.7 — State.** While the palette is open over the boards home, the system shall not
  list `B Boards` *(E3-R0-20)*.
  - Threshold: `palette.home.rows` and `gate_screens.home.listed` (74 rows, no `B  Boards`;
    `seat_r0a.palette_rows_home`); 2/2.
  - *NC:* list it → chosen on the boards home it says `Boards works on the board — esc leaves this
    screen first.` (`refuse_screen.B`), on the boards home itself: RED. (TC-7054)
- **LLR-5901.8 — Ubiquitous.** The system shall escape each help line before Textual reads it as
  markup *(E3-R0-9)*.
  - Threshold: a help line holding `[b]Kanban[/b]` paints as written
    (`help_markup.painted_escaped`); every help line of `palette.kanban.help` paints as written;
    2/2.
  - *NC:* hand the help line to Textual unescaped → `works in Kanban` (`help_markup.
    painted_unescaped`): RED. (TC-7055)

### 4.2 Finding a command (HLR-5902)

- **LLR-5902.1 — Event.** When text is typed, the system shall list the rows whose key, name or an
  extra word holds the folded query.
  - Threshold: in each of the 10 views `plan` → first `p  Plan`; `new project`, `nuevo proyecto`
    and `proyecto nuevo` → `Q  New project`; `notices`, `tray`, `avisos` and `bandeja` →
    `y  Notices` (`search.<view>.<word>`); 80/80.
  - *NC:* match the label and key only (the shipped filter) → `tray`, `avisos`, `bandeja` and
    `nuevo proyecto` list nothing: RED. (TC-7006)
- **LLR-5902.2 — Event.** When rows match, the system shall order them by tier — 3 when the cleaned
  query is the key (case kept) or the folded query is the folded name, 2 when the folded name, one
  of its words, an extra word or one of its words starts with the folded query, 1 when every word
  of the folded query is held by the key, the name or an extra word — and within a tier as with no
  text.
  - Threshold: `search_more` `'Q'` → `Q  New project`, `q  Quit`, `5  Focus`; `'q'` → `q  Quit`,
    `5  Focus`, `Q  New project` (`5  Focus` by its word `enfoque`); `'focus'` → `5  Focus`,
    `F  Focus`, `esc  Focus off`; `'proj'` → `T  Pin proj`, `K  Proj↑`, `J  Proj↓`,
    `Q  New project`, `P  Projects`; 4/4.
  - *NC:* compare the key case-folded → `'Q'` lists `q  Quit` first: RED. (TC-7007)
- **LLR-5902.3 — Ubiquitous.** The system shall name `Q` `New project` (was `New proj`) and give
  the seat rows the extra words of `seat_r0a.words`, which match and are never painted
  *(E3-R0-5, E3-R0-13, R-E1-B9-1, R-E3-B9-5)*.
  - The words (data, for the owner's review): `y` `tray`, `avisos`, `bandeja`; `Q`
    `nuevo proyecto`; the views `1` `carriles`, `3` `cronograma`, `4` `tarjetas`, `5` `enfoque`,
    `6` `cadenas`, `7` `flujo`, `8` `reunión`, `9` `personas`, `0` `configuración`, `ajustes`;
    the keys named as words `⇥` `tab`, `↵` `enter`, `␣` `space`, `^s` `ctrl+s`, `esc` `escape`,
    `del` `delete`. `plan` finds `p  Plan` and `agenda` finds `2  Agenda` by their own names;
    `postmortem` is R3's row's (I-R0-1).
  - Threshold: `seat_r0a.q_label`, `seat_r0a.words` (17 rows); `search_es_first` (each Spanish
    word → its row, e.g. `carriles` → `1  Lanes`, `ajustes` → `0  Setup`) and
    `search_keynames_first` (`tab` → `⇥  Layout`, `enter` → `↵  Details`, `delete` →
    `del  Del`); the row found by `avisos` reads `y  Notices` and holds none of its words; 4/4.
  - *NC:* paint the extra words → the row reads `y  Notices (tray, avisos, bandeja)`: RED.
    (TC-7008)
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
  - Threshold: `'   '` → `search_more["'   '"]` (78 rows: the 75 seat rows of
    `palette.kanban.rows`, then `Keys`, `Screenshot`, `Theme`); 1/1.
  - *NC:* match the spaces as text → no row: RED. (TC-7011)
- **LLR-5902.7 — Unwanted.** If no row matches, then the system shall show Textual's
  `No matches found` and run nothing on `↵`.
  - Threshold: `'zzz'` → no row; `↵` leaves the screen stack, the board and the notices as they
    were; 3/3.
  - *NC:* run the last highlighted row → a command runs: RED. (TC-7012)
- **LLR-5902.8 — Unwanted.** If the query is 10,000 characters, then the system shall answer within
  100 ms with no row.
  - Threshold: the provider's search of `'x' × 10,000` in the kanban → no row, best of 3 under
    0.1 s on the CI's windows-latest and on Linux (the mirror, the query folded once:
    `search_timing_mirror_s`); 2/2.
  - *NC:* Textual's fuzzy `Matcher` over every substring of the query → over 0.1 s: RED.
    (TC-7013)
- **LLR-5902.9 — Ubiquitous.** The system shall match the query against every key, name and extra
  word with accents and case ignored *(E3-R0-5, R-E3-B9-5)*.
  - Threshold: `search_es_first`: `reunion`, `reunión`, `REUNIÓN` → `8  Standup`;
    `configuracion`, `configuración` → `0  Setup`; 5/5.
  - *NC:* fold by `str.casefold` alone (E1's rule) → `reunion` and `configuracion` find nothing
    (`search_es_casefold_only`): RED. (TC-7056)
- **LLR-5902.10 — Event.** When the folded query holds several words, the system shall match a row
  that holds each of them, in any order *(E3-R0-5)*.
  - Threshold: `search.<view>['proyecto nuevo']` → `Q  New project` in the 10 views; 10/10.
  - *NC:* match the whole query as one substring → `proyecto nuevo` finds nothing: RED.
    (TC-7057)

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
- **LLR-5903.3 — Unwanted.** If a row is chosen over another screen and the gate does not run it
  there (LLR-5903.4), then the system shall notify
  `<name> works on the board — esc leaves this screen first.` and run nothing *(E3-R0-6,
  E3-R0-15)*.
  - Threshold: `gate_screens.<ctx>.gate` and `.refused`: the home refuses 69 of its 74 rows; the
    capture pad, the Plan, the New project form, the presentation and the tag picker 74 of 75;
    the agenda, the people directory, the milestone classes and the added list 69 of 75 (e.g. `y`
    on the Plan → `Notices works on the board — esc leaves this screen first.`, `A` on the capture
    pad → `All boards works on the board — esc leaves this screen first.`); the stack unchanged;
    10/10.
  - *NC:* use the shipped `check_action` alone → `p` over the New project form opens the Plan over
    the form: RED. (TC-7016)
- **LLR-5903.4 — Event.** When a row is chosen over another screen and the gate runs it there —
  `q  Quit` alone over a text screen (R-E3-B9-2), a screen key the shipped `check_action` allows
  over any other screen — the system shall run its action *(E3-R0-6)*.
  - Threshold: `gate_screens.<ctx>.runs`: the home `%`, `@`, `A`, `N`, `q`; the agenda, the people
    directory, the milestone classes and the added list `%`, `@`, `A`, `N`, `n`, `q`; the capture
    pad, the Plan, the New project form, the presentation and the tag picker `q` alone (over the
    pad and the Plan it asks the shipped quit question while a draft waits, `app.py:3455-3488`);
    10/10.
  - *NC:* E1's rule over a text screen (a screen key `check_action` allows,
    `gate_screens.capture.runs_e1_rule`) → `A  All boards` runs over the capture pad, and `↵` in
    the agenda pops the pad past its guarded `esc` close (`app.py:1102-1108`, `:2356-2365`): RED.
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
  - Threshold: `seat_r0a.ctrl_p_row`, `seat_r0a.ctrl_p_index` (4); the app's bindings hold exactly
    one `command_palette` binding, a priority one on `ctrl+p`; 2/2.
  - *NC:* no seat row → Textual's own binding, and `^p` on no Global line: RED. (TC-7023)
- **LLR-5905.2 — Ubiquitous.** The system shall paint each view's `?` Global line as the seat rows
  off the bar and live in the view, in seat order, `<key> <name>` each.
  - Threshold: `global.<view>.r0a` for the 10 views (17 entries: `^p Palette` first, then
    `o URL` … `Q New project` … `y Notices`), laid out as `global.<view>.rows_r0a` (4 rows at
    content width 69, 3 at 103); 10/10.
  - *NC:* the shipped seat → `global.<view>.shipped` (no `^p`, `Q New proj`): RED. (TC-7024)
- **LLR-5905.3 — Ubiquitous.** The system shall list each view-scoped key in the `?` Keys band of
  exactly the views where it is live.
  - Threshold: `incR0/audit/audit-table.md` §A legend cells: each of the 22 view-scoped keys `B`
    in its views and `–` elsewhere, the lens as the kanban; `p`, `Q`, `y` `G` in the 10 views and
    the lens; 11/11 contexts.
  - *NC:* list every key in every band → `s Sort` in the gantt's band: RED. (TC-7025)
- **LLR-5905.4 — Ubiquitous.** The system shall keep the key bar as shipped in every view, layer
  and width, `^p` never on it.
  - Threshold: `keymap.key_bar_plain(w, view, layer)` equal to the shipped for w ∈ {80, 118, 194,
    196}, the 10 views and both layers; 80/80.
  - *NC:* `bar=True` on the `^p` row → `^p Palette` on every bar: RED. (TC-7026)
- **LLR-5905.5 — Ubiquitous.** The system shall document `ctrl+p` in the README's `## Keys` table
  with the row `| \`ctrl+p\` | Palette | Find any command by its key, its name or a Spanish word
  and run it; in a view where it does not work it says where it does. \`?\` in the help opens it
  too, and Textual's own commands (Keys, Theme, Screenshot) follow the app's |` *(E3-R0-5)*.
  - Threshold: the README holds that row once, after the `B` row; the law guard
    `test_the_readme_keybinding_table_matches_the_seat` passes with the new seat row; 2/2.
  - *NC:* no README row → the law guard fails on `^p`: RED. (TC-7027)

### 4.6 `ctrl+p` reaches the app (HLR-5906)

- **LLR-5906.1 — Ubiquitous.** The system shall receive `ctrl+p` as the key `ctrl+p` from Windows
  Terminal's byte 0x10 and from kitty's `CSI 112;5 u`.
  - Threshold: `incR0/audit/probe-ctrl-p.txt` → `('ctrl+p', '\x10')` and `('ctrl+p', None)`;
    2/2; plus the owner's Windows pass (manual, TC-7058): `ctrl+p` opens the app's palette in
    Windows Terminal, and WT's Settings → Actions holds no `ctrl+p` *(E3-R0-18)*.
  - *NC:* bind `ctrl+shift+p` → neither form triggers it: RED. (TC-7028)
- **LLR-5906.2 — Event.** When `ctrl+p` is pressed over any screen, the system shall open one
  palette.
  - Threshold: the 10 views, the lens, the home, the capture pad, the Plan (its field focused),
    the help, the New project form, the agenda, the people directory, the milestone classes, the
    added list, the presentation and the tag picker each open it; `ctrl+p` inside the open palette
    opens no second; 22/22 *(E3-R0-15)*.
  - *NC:* the seat row without `command_palette` in `check_action`'s allowance over the held
    screens → nothing opens on the home, the capture pad and the Plan: RED. (TC-7029)
- **LLR-5906.3 — State.** While the one-line strip is open, the system shall open no palette on
  `ctrl+p`.
  - Threshold: the kanban, `d` (the when strip), `ctrl+p` → no palette, the strip open with its
    text; `E` (the entry strip) the same; 2/2.
  - *NC:* allow `command_palette` before the strip's check → the palette opens over the strip:
    RED. (TC-7030)

## 5. Acceptance tests (black-box, through keys)

Every AT pilots the real `TaskboardApp` (`tests/plan_view_fixture.py`'s three boards, TODAY
frozen, `Path.home()` faked by `tests/conftest.py`, clipboard stubbed) and reads every expected
value from `incR0a/examples/examples.json`.

- **AT-5901** — the palette everywhere. `ctrl+p` in the kanban, the gantt, the flow, the lens, the
  home, the capture pad, the Plan, the agenda → the seat rows in `palette.<view>.rows` order (74
  over the home, no `B  Boards`), help lines as `palette.<view>.help`, then `Keys`, `Screenshot`,
  `Theme`. Covers HLR-5901, LLR-5901.1–.8.
- **AT-5902** — the owner's words. In each of the 10 views type `plan`, `new project`,
  `nuevo proyecto`, `proyecto nuevo`, `notices`, `tray`, `avisos`, `bandeja` → the first row
  `search.<view>.<word>[0]`; `reunion` and `configuracion` as `search_es_first`; `'Q'`,
  `'[b]plan[/b]'`, `'   '`, `'zzz'` and 10,000 `x` as `search_more`. Covers HLR-5902,
  LLR-5902.1–.10.
- **AT-5903** — choosing. The gantt: `s  Sort` → `refuse_view.s`; the kanban: `y  Notices` → the
  panel opens; the flow: `p  Plan` → the Plan's own refusal `m1`; the Plan: `y  Notices` →
  `refuse_screen.y`; the capture pad: `A  All boards` → `refuse_screen.A`, the pad stays; the
  home: `A  All boards` → the agenda; `?`, `?`, `s  Sort` in the kanban → sorted, help closed;
  `esc` → nothing. Covers HLR-5903, LLR-5903.1–.8.
- **AT-5904** — one palette. `?`, `?` in the kanban → the `ctrl+p` palette with the same rows.
  Covers HLR-5904, LLR-5904.1.
- **AT-5905** — the legends. `?` in each of the 10 views → the Global line `global.<view>.rows_r0a`
  for its content width; the Keys band per `audit-table.md` §A; the key bar as shipped; the
  README row. Covers HLR-5905, LLR-5905.1–.5.
- **AT-5906** — the key. `ctrl+p` over each screen opens one palette; under the `d` and `E`
  strips none; the parser forms. Covers HLR-5906, LLR-5906.1–.3.

## 6. Slice of functions to change (verified at file:line on `489c32c`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/keymap.py` | `Key` (`:39-49`) | append `words: tuple[str, ...] = ()` | LLR-5902.3 |
| 2 | `taskboard/keymap.py` | `KEYMAP` (`:55-233`) | the `^p Palette` row after `B` (`:62`); `Q`'s label `New project` (`:181`); the 17 rows' `words` of `seat_r0a.words` | LLR-5902.3, LLR-5905.1, LLR-5905.2 |
| 3 | `taskboard/keymap.py` | `palette_commands` (`:344-350`) → `palette_rows(view, home=False)` | replaced: every seat row but `^p` (and `B` over the home), live first (universal first), then the rest, in seat order | LLR-5901.1, LLR-5901.4, LLR-5901.7 |
| 4 | `taskboard/keymap.py` | `palette_tier(key, cleaned, folded)` (new) | the query cleaned and folded once by the caller (`models.strip_controls`, `models._fold`'s rule, `casefold`), matched against the folded key, name and words; tiers 3/2/1/0; several words in any order | LLR-5902.1, .2, .4, .5, .6, .9, .10 |
| 5 | `taskboard/keymap.py` | `works_in(key)`, `refuse_view(key)`, `refuse_screen(key)` (new) | the join of views and keys; the two refusal texts; the help line | LLR-5901.3, LLR-5903.2, .3, .7 |
| 6 | `taskboard/app.py` | `SeatCommands(Provider)` (new; `discover`, `search`) | the seat rows (plain `Text`, the help line escaped), then `App.get_system_commands(screen)` rows but `Quit`, `Maximize`, `Minimize`; search by `palette_tier`, the query folded once, scores = tiers, seat rows yielded first | LLR-5901.1–.8, LLR-5902.1–.10 |
| 7 | `taskboard/app.py` | `TaskboardApp.COMMANDS` (new, `:2978`) | `{SeatCommands}` (Textual's system provider replaced; its commands re-listed by row 6) | LLR-5901.5 |
| 8 | `taskboard/app.py` | `TaskboardApp._on_palette_run` (`:4362-4372`) → `palette_run(action)` | the gate: close help screens; main screen → `refuse_view` or `run_action`; a text screen on the stack → `quit` runs, else `refuse_screen`; another screen → a screen key `check_action` allows runs, else `refuse_screen`; notices `warning`, `Palette`, markup off | LLR-5903.1–.8 |
| 9 | `taskboard/app.py` | `TaskboardApp.check_action` (`:3125-3182`) | `command_palette` allowed where the held screens allow `quit` (the strip still holds it) | LLR-5906.2, LLR-5906.3 |
| 10 | `taskboard/modals.py` | `HelpModal.action_palette` (`:4130-4132`) | opens `self.app.action_command_palette()` | LLR-5904.1 |
| 11 | `taskboard/modals.py` | `CommandPalette` (`:4191-4277`) and its imports (`app.py:53`, `modals.py:59` `palette_commands`) | removed, with its `#palette-input` rules | LLR-5904.1 |
| — | `README.md` | `## Keys` table | the `ctrl+p` row (docs, not a source file) | LLR-5905.5 |

**Count:** 11 slice units in **3 source files** (`keymap.py`, `app.py`, `modals.py`), under the
cap of 4. `modals.py` is shared with incR0b, one owner per function: R0a owns
`HelpModal.action_palette`, the `CommandPalette` class and the `palette_commands` import; R0b owns
`HelpModal.DEFAULT_CSS`, `compose` and `_fit_keys`. The conductor merges R0a first.

Unchanged and reused: `keymap.global_keys`, `bar_keys`, `fit_bar`, `key_bar_plain`,
`modals.global_lines`, `keys_grid`, `_clip_words`, `_HelpLine`, `models.strip_controls`,
`models._fold`, `action_quit`, every action of the seat.

## 7. Windows-first key record *(E3-R0-19)*

Textual 8.2.8. Windows: the driver feeds each key-down's `uChar.UnicodeChar` to `XTermParser`
(`textual/drivers/win32.py:268-291`); ctrl+p is 0x10 → key `ctrl+p`. Linux: the driver asks kitty
for flags 25; kitty sends `CSI 112;5 u` → `ctrl+p` (herdr forwards the protocol; it swallows only
`ctrl+b`). Windows Terminal binds `ctrl+shift+p` to its own palette by default, not `ctrl+p` — an
assumption from its defaults, checked on the owner's Windows pass (TC-7058, a row of the
batch-end checklist).

| key | reaches the app? | evidence | fallback |
|---|---|---|---|
| `ctrl+p` | yes: 0x10 and `CSI 112;5 u` → `ctrl+p` | `incR0/audit/probe-ctrl-p.txt` | in the views only: `?` then `?` (the help) opens the same palette. On the home, the capture pad and the Plan `?` opens no help (audit §D); there the palette offers `q` and Textual's commands, which have their own keys there |
| `?` then `?` | yes: shipped seat key and the help's binding | shipped | — |

## 8. Counts

6 HLR (HLR-5901..HLR-5906), 35 LLR, 6 AT (AT-5901..AT-5906), 47 requirements; TC-7001..TC-7030,
TC-7044..TC-7049 and TC-7053..TC-7059 (`02-test-cases-R0a.md`). 3 source files, 11 slice units.
Every LLR has one exact negative control. Under the ~80 bound.

## Amended canon requirements

| canon id | status | amended text |
|---|---|---|
| `LLR-1603.2` | amended (fixed: stale counts) | keymap shall provide global_keys(view) — the live KEYMAP entries with bar=False, in declaration order, `^p Palette` first (LLR-5905.2); HelpModal shall paint them as Global <show> <label> <show> <label> … (entries joined by two spaces) docked at the bottom of the box, outside the scrolled content, wrapped only at an entry boundary when the content width cannot hold one line, with the m full map · ? palette · esc/q closes hint on its own pinned row below it: 4 pinned rows at 118×30 (content width 103, the global line in 3 rows), 5 at 80×24 (content width 69, the global line in 4 rows) (`global.*.rows_r0a`). |
| `LLR-202.2` | amended (E3-R0-10: the retired class takes its rule with it) | Ribbon.update_clock shall draw the local time bold bright, each city's name mut and its time hd; the status line shall draw its outcome in `ink` (#e6edf3) and its ` · u undo` suffix in `mut` (#8b98a5), with no `#2dd4bf` accent on the `#0b0f17` statusbar, and no `#f43f5e` over or `#fbbf24` soon span on it but the counter's `▲ <N> without follow-up` (over, LLR-5804.4) and the toast row's severity `▌`/glyph (LLR-5803.6); .modal-title in taskboard.tcss shall be #e6edf7 bold; HelpScreen shall draw its KEYS heading #e6edf7 bold and each key bold #e6edf7; .modal Input:focus keeps #2dd4bf. (`#palette-input:focus` retires with `modals.CommandPalette`, LLR-5904.1; Textual's own palette input, `CommandInput`, is outside HLR-202's clause.) |
| `LLR-5627.4` | amended (extended) | The system shall list `# Tags` and `% Milestone classes` in the palette (choosing each in the kanban or the gantt opening its screen; in any other view `# Tags` refused with `Tags works in Gantt or Kanban — press 3 or 4 first.`, LLR-5903.2) and in the `?` help — `% Milestone classes` on the global line and `# Tags` in the per-view Keys band of the kanban and the gantt. |
| `LLR-5729.9` | amended (fixed: `;` is the key bar's layer toggle, not the palette) | The system shall receive every key the stage gantt uses — `3` (the view), `#` (batch 5's lens picker), `F` (one project), `E` (incG2's entry strip), `↑`/`↓`, `k`/`j`, `<`/`>`, `esc` and `↵` — through Textual's Windows Terminal path as the shipped keys are received, with the palette (`ctrl+p`, or `?` then `?`) listing `# Tags`, `F Focus`, `E Entry`, `< Stage−` and `> Stage+` as their fallback (R-E1-2; E3-G3-13, split from LLR-5729.2). |
| `HLR-5851` | amended (words) | The system shall open the shipped new-project form on `Q` instead of `p`, with the seat, the `?` help, every in-app string and the README naming `Q` New project. |
| `LLR-5851.2` | amended (words) | The system shall declare `Q` as the seat row `seat.Q`, right after P2's `seat.p`, palette-only, so the `?` help pins `Q New project` after `p Plan`. |

Checked and left unchanged: `HLR-1603`, `LLR-1603.1` (R0b's), `LLR-1104.1`, `LLR-5808.4`
(`y Notices` in `?`, the palette and the README), `LLR-5840.6`, `LLR-5639.1` (`?` then `?` is
still the fallback; it opens the same palette), `HLR-202` (a focused input of the app keeps the
accent; Textual's palette input is Textual's), `HLR-2204`, `HLR-2401`, `HLR-2504`, `HLR-2606`,
`LLR-2606.1`, `LLR-1001.2`, `LLR-1301.2`, `LLR-3107.1` (each "listed by `?` and the palette":
still true, the palette now lists every seat row), `LLR-5659.1–.5` (the strip holds `ctrl+p`
too, LLR-5906.3), `LLR-4407.24/25` (the capture pad's `esc` write, warn and arm: unreachable from
the palette now, LLR-5903.4). No canon requirement is superseded.

## Cross-increment seams

- **R3** adds the postmortem key to `KEYMAP` only: its palette row, help line, search (its own
  `words`, `postmortem` among them, R-E3-B9-5) and refusal texts come from rows 3–6 and 8 of §6
  with no further code (I-R0-1). Its row reads `r  Postmortem` (no help line unless it is
  view-scoped): `Key` has no description field. The R3 round's text, which promises the help
  «the closing numbers of the focused project …» (`prototypes/postmortem/round.html`), is fixed
  by its owner before the verdict (E3-R0-16; outside R0a's folder, addendum A-R0a-1). Its `?`
  listing follows LLR-5905.2/.3 by the same generation.
- **R1** and **R2** do not touch R0a's slice. R1's recording calls in `app.py` sit in the actions;
  R0a's `palette_run` calls `run_action`, so a command chosen from the palette records exactly as
  its key would.
- **R0b** shares `modals.py` (one owner per function, §6) and the help's pinned foot: R0a changes
  the Global line (`^p Palette` first, `Q New project`), so R0b's TC-7043 masks the pinned foot
  rows and compares only the rows R0b changes (R-E3-B9-1). R0b's tests do not import R0a's
  `tests/palette_fixture.py`.
