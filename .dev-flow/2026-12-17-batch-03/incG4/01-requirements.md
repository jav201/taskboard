# Requirements — taskboard — incG4, follow-up at start and the presentation (batch 2026-12-17-batch-03)

Commission: `.dev-flow/2026-12-17-batch-03/COMMISSION.md` (incG4, US-5704). Shared interfaces:
`.dev-flow/2026-12-17-batch-03/interfaces.md` (I-G1-1, I-G2-1, I-G2-2, I-G3-1). Prototype:
`prototypes/stages/v_a_log.py`, `prototypes/stages/common.py`, `prototypes/stages/verdict-2026-12-17.json`.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5704, HLR-5731..5739, LLR-5731.n..5739.n, AT-5731..5739,
>   TC-6421..6459; E3 added LLR-5735.6 and TC-6460..6465 (incG4 holds TC-6460..6479 in
>   the batch's split). The E3 corrections are listed in `e3-corrections.md`.
> - Base: `b4c8f4b` (the commission's base). Slice line numbers verified on this snapshot.
> - Every computed notice width, notice line, cut, elision, entry row, LOG block, deck row,
>   hint row, key set and hostile/wide example is read from `incG4/examples/examples.json`,
>   produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root; the script
>   forces HOME to a throwaway folder before any import, reads the installed Textual
>   `Toast` stylesheet, the shipped `views.vis`/`views.clip`/`views.GRID_MONTHS`/
>   `views.PRESENT_SCREEN_VIEWS`, `models.strip_controls`, `report._e` and
>   `keymap.PRESENT_KEYS`, and mirrors the I-G1-1/I-G2-1 readers and the incG4 rules). None is
>   typed by hand. TODAY for every threshold is Thursday 2026-12-17 (`examples.json` `today`).
>   The script's two fixtures are *Fixture G* (boards Desarrollo, Comercial, Operación, plus
>   unreadable Calidad and missing Legal; projects Portal Acme, App móvil, Campaña Q4,
>   Soporte Acme) and *Fixture P* (the small two-project board for view 3: Portal Acme and
>   App móvil).

## 1. Scope

**In:**
- The notice shown once at application start when at least one active board holds a roadblock
  without follow-up: when it shows and does not show, its title, its exact body lines, its
  owner/`no owner` text, its order across every active board, its footer, its row and
  line cuts and its elision, its read-only read of every active board, and its naming of
  unreadable and missing boards (`examples.json` `notice`, `toast`).
- It is shown after the first board starts — never while the boards home is on the screen
  stack — once per application start, as a warning toast with markup off, never as a modal and
  never writing a board file.
- Presentation `R`: a new entries-showing key row in `keymap.PRESENT_KEYS` — `e` and `E` —
  toggling the entries shown/hidden, session-only per presentation; the default (shown);
  repaint across views 1/2/3, the `?` window row and the amended hint rows.
- What entries look like in each presentation view: the `LOG` block in views 1/2 under the
  frame's `─` separator (the presented project's entries, order and cap), the per-project
  entries block in view 3 (every shown project in presentation order, no rail, reserved rows),
  the row format, kind glyphs, stage/project/owner/follow-up tails, `NO FOLLOW-UP · <N>d`,
  `no owner`, the 5-row cap and `… +<K> more entries` elision, and no block when entries
  are hidden or the scope holds none (`examples.json` `entries`).
- The HTML deck `x` writes follows the presentation's shown/hidden state: with entries shown
  each project slide lists its entries under `Entries` (`<h3>Entries</h3>`, one
  `<li class="entry">` per entry, every entry in scope, no cap); with entries hidden no entry
  data and no heading reach the deck; a project the deck leaves out contributes no entries
  (`examples.json` `deck`).
- Markup, control and wide-glyph safety of every entry-derived string in the presentation frame
  and the deck: `report._e` escaping in HTML, literal markup (`views._literal` after a plain
  clip) in the views seat, control
  stripping and whitespace flattening, display-cell measurement with `views.vis`/`views.clip`,
  `…` as the last cell on a glyph boundary (`examples.json` `markup`, `control`, `wide`).
- Windows first: `e`/`E` chosen from the free keys of `PRESENT_KEYS`, delivery on Windows
  Terminal recorded from Textual 8.2.8's Windows driver, `e` as the letter fallback.
- `H`'s deck path, the workspace, the start-up modals, the status line and the main-screen key
  map are unchanged; `PermissionError`/`OSError` on the deck write stays `x`'s shipped error
  notice.

**Not in:**
- The stages and entry model, the `E` entry line, storage, undo, stakeholders and the people
  email field (incG1, incG2; I-G1-1, I-G2-1).
- The main gantt's stages, stage colour rule, LOG band, OPEN ROADBLOCKS, AHEAD line and THREAD
  (incG3) — incG4 only presents their entries in `R` and exports them; it does not build the
  gantt band.
- The Plan view, stage editor, templates and retrospective (later batches).
- Persisting an entry's shown/hidden state or a per-entry hidden flag in the board file: the
  toggle is presentation state only; no board field, no save, no undo entry.
- Any new main-screen key, key-bar entry, `H` deck change, workspace change, or modification to
  `report_html.py`/`report_workspace.py`/`modals.py`/`models.py`/`entries.py`/`lens.py`/
  `boards.py` (the shipped `peek_board` keeps its sidecar write for the agenda, the list and
  the lens; R-E3-4).
- The mouse, and any re-layout of the shipped presentation views beyond the entries block.

**Definitions.**
- *Active board*: every unarchived registry entry, in registry order, plus the open unlisted
  board (`--open`) last — the order `app.board_lanes` uses; the notice's lanes come from
  `notice_lanes(app)` in that order. The open board is the app's object; every other active
  board is read once through the *no-write read*, and a missing or unreadable one is a state,
  not a crash.
- *No-write read* (`read_board_quiet(path) -> (Board | None, state)`, `app.py`; R-E3-4): one
  `Path.read_text`, the load door's `models.clean_strings(json.loads(...))`, and each stored
  project object through `Project.from_dict` into an unsaved `Board(projects, [], path)`;
  never `Board.load` or `peek_board`, so it seeds, saves, quarantines and creates nothing.
  `FileNotFoundError` is `file missing`; any other `OSError` (`PermissionError` included), a
  decode, type or recursion error, or a value that is not a JSON object is `file unreadable`
  (`examples.json` `notice.readonly.states`). The shipped `peek_board`, which the agenda `A`,
  the list `N` and batch 5's lens keep, writes a `<board>.corrupt` sidecar beside a valid-JSON
  board nested deeper than `clean_strings` follows (`notice.readonly.shipped_peek_board.
  new_files`); that pre-existing write is recorded for the batch end and the backlog
  (R-E3-4) and is not changed by this increment.
- *Roadblock entry*: a `Roadblock` read through `entries.open_roadblocks(project, today)`
  (I-G2-1 as amended by R-E1-3): its `entry` is the roadblock `Entry` (id, stage, text, owner,
  stakeholders) and its five derived fields are `opened` (ISO date string), `last_note` (ISO
  date string), `next` (ISO date string or None), as I-G2-1 is amended under R-E3-1 for
  E3-G2-7 (`examples.json` `entries.tails.roadblock_next_type`, `roadblock_opened_type`,
  `roadblock_last_note_type`: `str`), `owner` and `silent_days`; follow-up and resolution entries are read by their `parent` equal to
  `entry.id`. It is *open* while no entry of kind `resolved` has that `parent`; it is *without
  follow-up* when it is open and `silent_days` is not None (its `next` date is before TODAY and
  its last write is before `next`); *`<N>d`* is `silent_days`, the days since `next` with
  nothing written since.
- *Owner text*: `@<handle>` for a roadblock whose `owner` is a handle, else `no owner` (the
  English of the owner's «sin responsable» for a roadblock with no owner, which is accepted). *(Amended at the batch end by R-BE-5: the painted copy is English, HLR-204/TC-206; it read `sin responsable`.)*
- *Flatten*: `models.strip_controls` (C0/C1/DEL removed except tab and newline), then every
  run of whitespace (including tab and newline) replaced by one space and outer whitespace
  stripped. Every board-derived string is flattened before a notice line, presentation row or
  deck row is composed.
- *<Mon D>*: `views.GRID_MONTHS[month - 1]` and the day without a leading zero — `Dec 9`,
  `Nov 16` — built from the app's locale-free table (`views.GRID_MONTHS`, the shipped chips'
  source), never `strftime("%b")`.
- *Notice line width*: the content width of the warning `Toast` as Textual PAINTS it at
  terminal width `W`, measured, never typed (`app.toast_content_width`: the app's stylesheet
  with Textual 8.2.8's own `ToastRack`/`Toast` rules, laid out by Textual's box model):
  `max(1, min(60, (W - rack_bar) * 50 // 100) - 2 - border_left)` — `width: 60`,
  `max-width: 50%` of the rack less its vertical scrollbar (`overflow-y: scroll`, `rack_bar`
  2), `padding: 1 1` and the warning toast's `border-left: outer` (`border_left` 1); values
  `examples.json` `toast.content_width` (57 at 196 and 194, 55 at 118, 36 at 80), measured
  on a bare Textual app's painted `Toast.content_size`. *(Amended at the batch end by R-BE-2,
  F-CAP-2: the first rule, `min(60, W // 2) - 2` (58, 58, 57, 38), left out the rack's
  scrollbar and the left border, so every cut line wrapped in the paint.)*
- *Notice row cap*: at most 8 roadblock lines (`examples.json` `notice.max_rows`), then one
  elision line `… +<K> more` (`examples.json` `notice.many.elision`).
- *Notice title*: `<N> roadblock without follow-up` for `N = 1`, `<N> roadblocks without
  follow-up` otherwise (`examples.json` `notice.title_one`, `notice.title_two`).
- *Notice line*: `«<text>» · <owner text> · <N>d · <project>`, all fields flattened; the
  *unreadable line* is `<name>: file unreadable` and the *missing line* is `<name>: file
  missing` (the batch-5 `lens.tag_notices` wording), `<name>` flattened; the *footer* is
  `3 opens the gantt · # every board shows them all` (`examples.json` `notice.footer`).
- *Entry glyph*: `▲` for an open roadblock, `✓` for a resolved roadblock or a `resolved`
  entry, `●` for a note, `+` for a task, `•` for a follow-up (`examples.json`
  `entries.glyphs`).
- *Entry tail*: for a roadblock entry only, ` · <owner text>`; then, when open and without
  follow-up, ` · NO FOLLOW-UP · <N>d` (drawn with reverse-video `over` in the frame when the
  whole token survives the clip, unstyled when the clip cuts it), else when open and
  `Roadblock.next` parses through the shipped total `parse_iso`, ` · next <Mon D>` formatted
  from that date through `views.GRID_MONTHS`; a `next` that is None or unparsable draws only
  the owner part and never raises; non-roadblock entries have no tail. The roadblock
  `NO FOLLOW-UP · <N>d` token is the prototype's (`prototypes/stages/v_a_log.py:238`).
- *Entry row (views 1/2)*: `  <Mon D>  <glyph> <text> · <stage><tail>` (two leading spaces,
  two spaces after the date, one space after the glyph), `<text>` flattened, `<stage>` the
  stage's name flattened or `no stage`; clipped to the frame width with `views.clip` (a `…`
  last cell on a glyph boundary), then made literal markup with `views._literal` (never bare
  `rich.markup.escape`) and padded with `views._pad` to exactly the frame width. *Entry row
  (view 3)*: the same with ` · <project>` inserted after `<stage>` and before `<tail>`, clipped
  and padded to the timeline width. *Deck entry row*:
  `<Mon D> · <glyph> <text> · <stage><tail>` (no leading spaces, no project suffix; the slide
  already names the project), never capped.
- *LOG rule*: the literal `── LOG · the entries on the same days ` followed by enough `─` to
  fill the width (`examples.json` `entries.rule` at 118); clipped to width when narrower than
  the literal. *LOG block*: the rule, up to `PRESENT_ENTRY_MAX = 5` entry rows, then when more
  entries are in scope one line `  … +<K> more entries` (K the entries left out), every line
  clipped to the width and padded with `views._pad` to exactly the width (`_present_finish`
  asserts every frame line's cells equal the width; `examples.json`
  `entries.views.<w>.block_cells`); no block at all when the scope has no entries.
- *Entries shown*: presentation state, `True` when a presentation opens; toggled by `e` or `E`
  (`examples.json` `entries`, `keys`); session-only, never saved in the board file.
- *Deck entry section*: on a project slide that has entries in scope and entries are shown,
  `<h3>Entries</h3>` followed by one `<li class="entry">` per entry holding the deck entry row
  escaped through `report._e` (`examples.json` `deck`).
- *Notices (exact):* none new for the key toggle; the presentation keeps its shipped notices
  and `x`'s shipped write/failure notices (`Report written: …`, `Report not (fully) written:
  <error>`).

## 2. Source user story

- **US-5704.** As the owner, I am told at start which roadblocks have no follow-up. In the
  presentation (`R`) I show or hide the entries, and its HTML follows, so I can present with or
  without the log.

## 3. High-level requirements

### HLR-5731 — the notice at start: when it shows, once per start, never under the home
- **Traceability:** US-5704 · COMMISSION incG4 · HLR-2204 · HLR-2701 · HLR-2708 ·
  prototype `ProtoApp.start_notice` (`prototypes/stages/common.py:1290`).
- **Statement:** The system shall show one follow-up warning notice at the start of the
  application — after the first active board is started, while the boards home is not on the
  screen stack, when at least one active board holds a roadblock without follow-up — and never
  again for the rest of that start.
- **Validation:** `test` — `TaskboardApp` through `app.run_test` at start with one board, with
  several boards and the home, after a switch, and with and without silent roadblocks; toasts
  and board bytes.
- **Numeric pass threshold:** all LLR-5731.n thresholds.
- **Acceptance test(s):** AT-5731.
- **Negative control:** evaluate the notice in `on_mount` while the home is pushed → a toast
  appears under/behind the home before any board is opened → TC-6422 RED.

### HLR-5732 — the notice's exact text, owner text and order
- **Traceability:** US-5704 · COMMISSION incG4 · prototype `start_notice`
  (`prototypes/stages/common.py:1290-1299`) · owner's «sin responsable» ruling.
- **Statement:** The system shall title the notice with the plural-aware count, list each
  roadblock without follow-up on one line `«<text>» · <owner text> · <N>d · <project>` in
  active-board order, project order and stored entry order, and end its message with the fixed
  footer.
- **Validation:** `test` — the pure notice formatter at layer 0 and the wake toast through the
  pilot; exact title and message lines.
- **Numeric pass threshold:** all LLR-5732.n thresholds.
- **Acceptance test(s):** AT-5732.
- **Negative control:** omit the owner part or print `@None` for a roadblock without owner → the
  line differs from `examples.json` `notice.196.lines` and `notice.sources.silent` → TC-6425
  RED.

### HLR-5733 — reading every active board, unreadable boards named, cut and elision
- **Traceability:** US-5704 · COMMISSION incG4 · I-G2-1 · batch-5 `lens.tag_notices`
  (`ref-batch5/taskboard/lens.py:195`).
- **Statement:** The system shall read every active board read-only, name each missing or
  unreadable board (a path that is not a regular file included, never opened) in the notice, cap the listed roadblocks at 8 with an elision line, and cut
  every notice line to the toast content width with `…` on a glyph boundary.
- **Validation:** `test` — pure notice formatter with good, missing, unreadable and hostile
  boards; the running app over `tmp_path` boards; board bytes unchanged.
- **Numeric pass threshold:** all LLR-5733.n thresholds.
- **Acceptance test(s):** AT-5732, AT-5733.
- **Negative control:** call `Board.load` on another board's missing file (which seeds and
  saves it), read another board through `peek_board` (which quarantines a deep-nesting board),
  or raise on unreadable JSON → a file is created or the start crashes → TC-6427/TC-6428/
  TC-6460 RED.

### HLR-5734 — keys to show and hide the entries in the presentation
- **Traceability:** US-5704 · COMMISSION incG4 · HLR-2403 / LLR-2403.1 · verdict
  «keys para mostrar y ocultar los entries».
- **Statement:** The system shall bind `e` and `E` in `keymap.PRESENT_KEYS` to one entries
  toggle that starts shown, toggles the entries shown/hidden in every presentation view without
  touching the board, and is listed in the `?` window and the amended hint rows.
- **Validation:** `test` — `PRESENT_KEYS` / `PresentScreen.BINDINGS` at layer 0 and the pilot
  pressing `e` / `E` in views 1/2/3 at 196, 118 and 80 columns.
- **Numeric pass threshold:** all LLR-5734.n thresholds.
- **Acceptance test(s):** AT-5734.
- **Negative control:** bind `e` but do not repaint on the press → the LOG block remains after
  the toggle → TC-6432 RED.

### HLR-5735 — what entries look like in each presentation view
- **Traceability:** US-5704 · COMMISSION incG4 · I-G1-1 · I-G2-1 · I-G3-1 · prototype
  `_log_rows` (`prototypes/stages/v_a_log.py:147`).
- **Statement:** The system shall draw, while entries are shown and the scope has entries, the
  LOG block in views 1/2 under the `─` separator (the presented project's entries) and in view 3
  under the last project row inside the timeline width (every shown project's entries in
  presentation order), with the defined glyphs, stage/project/owner/follow-up tails, row
  order, 5-row cap and elision.
- **Validation:** `test` — `views.render_present` and `views.render_present_all` at layer 0
  on Fixture G and Fixture P at 196, 194, 118 and 80 columns; the pilot in AT-5735.
- **Numeric pass threshold:** all LLR-5735.n thresholds.
- **Acceptance test(s):** AT-5735.
- **Negative control:** draw the project's entries in view 3 in board order with no project
  suffix, or draw the hidden project's entries → rows differ from `examples.json` `entries.
  view3` / absent contract → TC-6439/TC-6440 RED.

### HLR-5736 — hidden entries leave the frame unchanged
- **Traceability:** US-5704 · COMMISSION incG4 · HLR-1001 · HLR-2103.
- **Statement:** The system shall draw no LOG block and reserve no row for entries while
  entries are hidden or the scope has none, keeping the frame byte-identical to the shipped
  view for the same board, view, size, cursor and scroll, and treat entries as no cursor stops.
- **Validation:** `test` — hidden vs shipped frame at layer 0 and through the pilot; cursor
  stops and toggles.
- **Numeric pass threshold:** all LLR-5736.n thresholds.
- **Acceptance test(s):** AT-5736.
- **Negative control:** leave a blank LOG rule or a reserved blank row when entries are
  hidden → the frame differs from the shipped frame and the row count changes → TC-6442 RED.

### HLR-5737 — the HTML deck follows the shown/hidden state
- **Traceability:** US-5704 · COMMISSION incG4 · HLR-4501 · HLR-4502 · LLR-3105.1 ·
  `views.present_deck_boards` (`taskboard/views.py:7927`).
- **Statement:** The system shall include the scope's entries in the HTML deck `x` writes if
  and only if entries are shown at that press — views 1/2 the presented project's entries,
  view 3 the shown projects' entries in presentation order — rendering each project slide's
  entries under `Entries` with every entry in scope, and omitting all entry data and the
  heading while entries are hidden or the project is outside the deck.
- **Validation:** `test` — `PresentScreen.action_export` through the pilot and the
  `report_html.extract` → `report_deck.render` path at layer 0; the written file bytes with
  entries shown and hidden.
- **Numeric pass threshold:** all LLR-5737.n thresholds.
- **Acceptance test(s):** AT-5737.
- **Negative control:** always include entries in the deck regardless of the toggle → with
  entries hidden the deck still holds entry text and the `Entries` heading → TC-6445 RED; or
  never include them → shown deck lacks the heading → TC-6444 RED.

### HLR-5738 — markup, control and wide-glyph safety of board text
- **Traceability:** US-5704 · COMMISSION «Hostile input» · S1 (`tests/test_markup_census.py`)
  · HLR-3106 / LLR-3106.1 · LLR-401.1.
- **Statement:** The system shall escape every entry-derived string in the HTML deck, paint it
  literally in the presentation seat (no markup parser on board text), remove control
  characters and flatten whitespace before composing any line, measure and cut rows in display
  cells with `…` as the last cell, and never raise on a hostile stored board.
- **Validation:** `test` — pure hostile/control/wide examples; the rendered frame and deck
  bytes; the markup census; hostile board files through the pilot.
- **Numeric pass threshold:** all LLR-5738.n thresholds.
- **Acceptance test(s):** AT-5738.
- **Negative control:** place an entry's raw text into the deck HTML without `report._e` → a
  raw `<script>` reaches the file → TC-6448 RED; hand a bracket-bearing row to a parser →
  TC-6449 RED.

### HLR-5739 — Windows Terminal delivery and unchanged shipped behaviour
- **Traceability:** US-5704 · COMMISSION Windows-first rules · keymap `PRESENT_KEYS`
  (`taskboard/keymap.py:253`) · Textual 8.2.8 Windows driver.
- **Statement:** The system shall deliver `e` and `E` on Windows Terminal as printable letters
  and add no other key, binding or key-bar change, keeping every existing presentation key,
  the `?` window's existing rows and the shipped narrow behaviour unchanged.
- **Validation:** `test` — keymap/key binding snapshots at layer 0; the Windows evidence in §5;
  the pilot at 80 and 118 columns.
- **Numeric pass threshold:** all LLR-5739.n thresholds.
- **Acceptance test(s):** AT-5739.
- **Negative control:** bind only a shifted or alt key (for example `alt+e`) with no letter
  fallback, or add an app-level key → the key snapshot or the Windows delivery check fails →
  TC-6453/TC-6454 RED.

## 4. Low-level requirements

### 4.1 The notice at start (HLR-5731)

- **LLR-5731.1 — Event.** When the first active board is started (at mount with a single
  active board or `--open`, or when the boards home is left onto a board) and at least one
  active board holds a roadblock without follow-up as of today, the system shall show one
  warning toast with the notice of HLR-5732, `severity="warning"`, `markup=False`, timeout 60
  seconds, and with no silent roadblock anywhere show none.
  - Threshold: on Fixture G at 196×62 the toast is titled
    `2 roadblocks without follow-up` with the message of `examples.json` `notice.196.message`;
    after removing the silent roadblocks, no follow-up toast appears; 2/2.
  - *NC:* mark the app started before reading the lanes and show a notice only if a roadblock
    is silent later (or never show it) → the Fixture G start has no follow-up toast: RED.
    (TC-6421)
- **LLR-5731.2 — State.** While the boards home is on the screen stack at start, the system
  shall show no follow-up notice and read no other active board's file for it.
  - Threshold: a start with 3 active boards pushes the home; until `enter`,
    `_notify_followups` and `notice_lanes` are not called and no Toast titled roadblocks
    without follow-up exists (the home's own card reads through `peek_board` are shipped
    behaviour, not the notice's); after `enter` the notice shows once; `B` later does not show
    it again; 3/3.
  - *NC:* call the notice in `on_mount` before pushing the home → a follow-up toast exists
    under the home: RED. (TC-6422)
- **LLR-5731.3 — State.** While the application session has already evaluated the follow-up
  notice at its start, the system shall not show it again — not on a board switch, not on `B`,
    and not on opening another board.
  - Threshold: Fixture G with 3 boards; leave the home, see the notice once, switch to
    Comercial (`B` then `enter`), switch to Operación, return to Desarrollo → exactly one
    follow-up Toast in the session; 3/3.
  - *NC:* evaluate the notice in `_open_board` with no session flag → each board switch shows
    another follow-up toast: RED. (TC-6423)

### 4.2 The notice's exact text, owner text and order (HLR-5732)

- **LLR-5732.1 — Event.** When the notice is shown for `N` roadblocks without follow-up, the
  system shall title it `<N> roadblock without follow-up` for `N = 1` and `<N> roadblocks
  without follow-up` otherwise, and draw `3 opens the gantt · # every board shows them all` as
  its last message line.
  - Threshold: Fixture G (N = 2) title equals `examples.json` `notice.title_two`; one silent
    roadblock title equals `notice.title_one` (`examples.json` `notice.one.title`); the last
    line equals `notice.footer` in every width set; 3/3.
  - *NC:* always write `roadblocks` (singular wrong) or omit the footer → the title or last
    line differs from `examples.json` `notice.title_one`/`notice.footer`: RED. (TC-6424)
- **LLR-5732.2 — State.** While the notice lists a roadblock without follow-up, the system
  shall draw its line as `«<text>» · <owner text> · <N>d · <project>`, with `<owner text>`
  `@<handle>` when the roadblock has an owner and `no owner` otherwise, `<N>` its silent
  days and `<project>` its project's name.
  - Threshold: Fixture G at 118 columns gives the two roadblock lines of
    `examples.json` `notice.118.lines` (truncated to the content width 57) and the full source
    rows in `notice.sources.silent`: one `@maria · 2d · Portal Acme`, one
    `no owner · 3d · Soporte Acme`; 2/2.
  - *NC:* print `@None` or drop `no owner` → the line differs from
    `notice.sources.silent`/trimmed layout: RED. (TC-6425)
- **LLR-5732.3 — State.** While the notice lists roadblocks without follow-up, the system
  shall list them in the order of active boards (registry order, an unlisted open board last),
  each board's projects in board order, each project's entries in stored order.
  - Threshold: Fixture G produces the two rows in the order
    `examples.json` `notice.sources.silent` (`Portal Acme` before `Soporte Acme`, `e4` before
    `o-e2`), even though the Soporte one is 3d and the Portal one 2d; 1/1.
  - *NC:* sort by descending silent days → `Soporte Acme` comes first: RED. (TC-6426)

### 4.3 Active boards, unreadable boards, cap and cut (HLR-5733)

- **LLR-5733.1 — Event.** When the notice is built at start, the system shall read every
  active board read-only — the open board as the app holds it, each other unarchived registry
  board from its file through the no-write read (`read_board_quiet`, never `Board.load` or
  `peek_board`) — and never write, seed, quarantine or create a file beside another board for
  it. *(Amended by R-E5-8, E5-G4-2: the guarantee is the notice's own read. A start through
  the boards home can still write the shipped `peek_board`'s `.corrupt` backup beside a board
  that is already corrupt, before the notice runs — R-E3-4, backlog.)*
  - Threshold: Fixture G on disk with a missing Legal board: after the notice's read, every
    board file's bytes and mtime and every `boards.json` byte are unchanged (no file created
    for Legal); Portal Acme and Soporte Acme roadblocks are listed; a valid-JSON board nested
    1,000 objects deep is named `file unreadable` (`examples.json`
    `notice.readonly.states["deep1000.json"]`) and, on an `--open` start (no home), no folder
    gains a file, `*.corrupt` included (`notice.readonly.new_files` is `[]`); on a registry
    start through the home with that deep board, every file is byte- and mtime-identical
    after `↵` to the moment the home was up, and the only file the whole start added is the
    home's backup beside the deep board (`notice.readonly.shipped_peek_board`'s `.corrupt`
    suffix); 4/4. (TC-6427, TC-6460)
  - *NC:* call `Board.load` on the missing board (which seeds and saves demo data), or read
    the deep board through `peek_board` (which writes the sidecar of
    `notice.readonly.shipped_peek_board.new_files`) → a new Legal board file or a `.corrupt`
    file exists / bytes changed after `↵`: RED. (TC-6427, TC-6460)
- **LLR-5733.2 — Unwanted.** If an active board's file is missing (the no-write read meets
  `FileNotFoundError`) when the notice of HLR-5731 is shown, then the system shall name it
  `<name>: file missing` on its own message line after the roadblock lines and before the
  footer, and continue listing the other boards without raising.
  - Threshold: Fixture G's Legal board yields `examples.json` `notice.unreadable.missing`
    (`Legal: file missing`) at 196 columns after the roadblock lines and before the footer;
    with only the missing Legal and unreadable Calidad boards and no silent roadblock, no
    follow-up Toast is shown and no file is written (`notice.only_bad` count `0`, `shows`
    false); 2/2. (TC-6428, TC-6464)
  - *NC:* skip the missing board silently or raise `FileNotFoundError` → the line is absent or
    the start crashes; or show a notice for bad boards alone → a Toast appears on the
    `notice.only_bad` fixture: RED. (TC-6428, TC-6464)
- **LLR-5733.3 — Unwanted.** If an active board's file is unreadable (any `OSError` other than
  `FileNotFoundError`, a permission-denied or locked path included; not JSON; not an object; a
  decode or recursion error) when the notice of HLR-5731 is shown, then the system shall name
  it `<name>: file unreadable` on its own message line after the roadblock lines and before
  the footer, and continue without raising.
  - Threshold: Fixture G's Calidad board (invalid JSON) yields
    `examples.json` `notice.unreadable.unreadable` (`Calidad: file unreadable`) beside the
    Legal line, and the roadblocks from the readable boards are still listed; a board in a
    folder with mode 000 is `file unreadable` (`notice.readonly.locked_state`) although
    `Path.exists()` reports it absent (`notice.readonly.locked_path_exists_says` false); 2/2.
    (TC-6429, TC-6465)
  - *NC:* propagate the parse error or skip Calidad → the line is absent or the start crashes;
    or classify by `Path.exists()` first → the locked board is named `file missing`: RED.
    (TC-6429, TC-6465)
- **LLR-5733.4 — Unwanted.** If more than 8 roadblocks without follow-up exist across the
  active boards, then the system shall list the first 8 in the order of LLR-5732.3 followed by
  one line `… +<K> more` with `<K>` the number left out.
  - Threshold: 10 roadblocks at 196 columns gives the 8 lines and `… +2 more` of
    `examples.json` `notice.many` (`notice.many.elision` = `… +2 more`); 1/1.
  - *NC:* list all 10 (no elision) → the message has 10 roadblock lines and no `… +` line: RED.
    (TC-6430)
- **LLR-5733.5 — Unwanted.** If a notice line is wider than the toast's content width at the
  terminal width, then the system shall cut it to that width with `…` as its last cell on a
  glyph boundary.
  - Threshold: the toast content widths are `examples.json` `toast.content_width` (57, 57, 55,
    36 at 196, 194, 118, 80 — the PAINTED toast's, *Notice line width*); Fixture G lines equal
    `notice.<w>.lines` and the long example equals `notice.long.<w>.lines` at all four widths;
    every line's `views.vis` width is at most its content width and a cut line ends `…`; and
    in the running app on Fixture G at 196×62, 194×29, 118×30 and 80×24 the painted notice
    Toast's `content_size.width` equals `toast.content_width`, every cut line fills it exactly
    (`views.vis` = content width, `…` last) and the Toast paints one row per line under its
    title (`content_size.height` = 1 + lines: no line wraps); 4/4 + 4/4. *(Threshold amended
    at the batch end by R-BE-2, F-CAP-2: 58/38 left each cut line 1-2 cells wider than the
    paint, so it wrapped and its `…` landed alone on a second row.)*
  - *NC:* cut with Python `len()` or do not cut → a line exceeds the content width or the
    last cell is not `…`: RED; cut to the unpainted `min(60, W // 2) - 2` → each cut line is
    wider than the painted toast and wraps: RED. (TC-6431)
- **LLR-5733.6 — Unwanted.** If an active board's registry path exists but is not a regular
  file (a FIFO, a folder, a device), then the system shall name it `<name>: file unreadable`
  as LLR-5733.3 does without ever opening it, so the start can never block or read without
  end on it. *(Added by R-E5-7, E5-G4-1.)*
  - Threshold: `read_board_quiet` on a folder, on `/dev/null` and (where the OS has FIFOs) on
    a FIFO each returns no board and `notice.readonly.locked_state` (`file unreadable`)
    within 2 s, and none of the three paths is opened (`Path.read_text` never called on it);
    a regular board still reads with state `""` and an absent path still reads `file
    missing`; 5/5. (TC-6466)
  - *NC:* open the path before checking what it is → the FIFO read blocks past 2 s and each
    path shows in the opened list: RED. (TC-6466)

### 4.4 The entries toggle in the presentation (HLR-5734)

- **LLR-5734.1 — Event.** When `e` or `E` is pressed in the presentation at 36 columns or more,
  the system shall toggle the presentation's entries shown/hidden, repaint the frame, reset the
  split view's scroll to 0, and change no board file (below 36 columns it changes nothing).
  - Threshold: at 118×30 on Fixture G, `e` hides the LOG block, `e` shows it again, `E` hides
    and `E` shows again, the board file bytes are unchanged, and at 30 columns `e` leaves the
    narrow frame equal to `PRESENT_NARROW`'s chosen rung; in view 2 with the notes scrolled
    down (`_scroll` > 0), `e` sets `_scroll` to 0 and the painted frame starts at the notes'
    top; 4/4.
  - *NC:* ignore `e`/`E` or write a board change on toggle → the block does not change or the
    board bytes differ: RED. (TC-6432)
- **LLR-5734.2 — State.** While one presentation is open, the system shall start with entries
  shown, keep the shown/hidden state across view switches (`1`, `2`, `3`, `tab`, `shift+tab`)
  and reset it to shown when a new presentation is opened.
  - Threshold: open `R`, see the LOG block, press `e` (hidden), switch to `2`, `3`, `1` → no
    LOG block in any view; leave (`esc`) and open `R` again → the LOG block is shown again;
    2/2.
  - *NC:* reset the state on every view switch or persist it on the board → toggling in view 1
    shows the block again in view 2, or a board field appears: RED. (TC-6433)
- **LLR-5734.3 — Event.** When `?` is pressed in the presentation at 36 columns or more, the
  system shall list the entries row from `PRESENT_KEYS` — keys `e E`, words `show / hide the
  entries`, group `CURATE`, live in every view — and keep every existing row.
  - Threshold: `PresentKeys(view).lines()` for each of `gantt`, `split`, `all` holds
    `  e E       show / hide the entries` once, in the bright key style in every view, and
    every pre-existing `PRESENT_KEYS` row of `examples.json`
    `keys.present_key_rows_before` still appears; 3/3.
  - *NC:* omit the row from `PRESENT_KEYS` (or mark it only in one view) → the `?` window lacks
    it or dims it in a view: RED. (TC-6434)
- **LLR-5734.4 — Event.** When the presentation renders its hint row at 36 columns or more,
  the system shall include the entries key in every wording, keeping the shipped first-fits
  rule, the `  ? keys` tail and the shipped `esc leave` wording below 36 columns.
  - Threshold: the hint plain texts equal `examples.json` `hints.<view>.<w>.plain` for views
    `gantt`, `split`, `all` at 196, 194, 118 and 80 columns — all `ends_keys` true; at 118
    gantt is the long wording with `e entries`, split the middle wording with `e entries`, all
    the rail middle wording with `e entries`; at 80 the compact wording has `e`; 12/12.
  - *NC:* leave the wordings unchanged (no `e entries` / `e` token) → each hint differs from
    `examples.json` `hints.*.plain`: RED. (TC-6435)
- **LLR-5734.5 — Ubiquitous.** The system shall bind `e` and `E` to the entries toggle in
  `keymap.PRESENT_KEYS` as one priority row (`show` `e E`, label `show / hide the entries`,
  group `CURATE`, view `None`), binding no key already bound in `PRESENT_KEYS`.
  - Threshold: `examples.json` `keys.new` (`["e","E"]`) do not occur in
    `keys.bound_before` (`keys.free` equals `["e","E"]`); `present_bindings()` equals the
    seat's pairs with `("e","entries")` and `("E","entries")` added, all priority; 2/2.
  - *NC:* bind `e` only in `PresentScreen.BINDINGS` without the seat, or reuse an occupied key
    (for example `l`) → the binding snapshot differs or `PresentScreen.BINDINGS` has a pair
    outside the seat: RED. (TC-6436)

### 4.5 What entries look like in the presentation views (HLR-5735)

- **LLR-5735.1 — State.** While entries are shown and the presented project has at least one
  entry, views 1 and 2 shall draw directly under their `─` separator and before the briefs or
  notes a LOG block: the LOG rule padded to the frame width, up to five entry rows in the
  order of LLR-5735.4, then `  … +<K> more entries` when more than five entries are in scope.
  - Threshold: on Fixture G at 118 columns the block lines equal `examples.json`
    `entries.views.118.block` (rule, five rows, `  … +6 more entries`, each padded to 118
    cells), at 80 the same with the clipped rows of `entries.views.80.block`, and the rule
    equals `entries.views.<w>.rule`; 3/3. (TC-6437, TC-6456)
  - *NC:* show more than five entry rows or omit the elision line → the block has more than
    seven lines / differs from `entries.views.118.block`: RED. (TC-6437)
- **LLR-5735.2 — State.** While entries are shown in view 3, the timeline shall draw the LOG
  block inside its timeline width, without the rail column, after the last project's row, over
  the entries of every shown project in presentation order, and leave room for the block in
  project folding so the `+N more rows not shown` overflow row never covers it; when the rows
  left under the projects cannot hold the whole block, the block shortens first — its rule,
  then as many of its rows as fit, then one `  … +<K> more entries` line (K the entries not
  drawn) — before any project row is cut, and with fewer than 2 rows left it is not drawn
  (E3-G4-9, R-E4-2).
  - Threshold: on Fixture P at 118 columns the timeline width is
    `examples.json` `entries.view3.118.timeline_width` (93) and the block lines equal
    `entries.view3.118.block` (two projects' entries with the project suffix), at 80 the same
    at width 80 (`entries.view3.80`); at 118×30 the frame holds every block line and no
    `+N more rows not shown` line overwrites one; 3/3. Small heights on Fixture G's
    Desarrollo (two projects): at 80×11 the block is its rule, its first row and `  … +<K>
    more entries` with K the entries less one, at 80×10 its rule and `  … +<K> more entries`
    with K every entry, at 80×9 and 118×8 no `── LOG` rule, and both project heads are drawn
    at each of the four sizes; 4/4; 7/7. (TC-6438, TC-6457)
  - *Amended at E4 integration (R-E4-2, E3-G4-9):* the small-height rule — the block
    shortens before projects are cut, and below 2 rows it is not drawn.
  - *NC:* draw the view 3 block across the full screen width (over the rail) or hide it under
    the overflow row → rows differ from `entries.view3.118.block` or a block row is missing:
    RED. (TC-6438)
- **LLR-5735.3 — State.** While the LOG block draws an entry, the system shall draw its glyph
  by kind and state, and for a roadblock entry its owner and follow-up tail — `@<handle>`, or
  `no owner` when owner is None, then `NO FOLLOW-UP · <N>d` when open and without
  follow-up, else `next <Mon D>` from `Roadblock.next` (an ISO string read through
  `parse_iso`) when open with a readable next date — with no tail for other kinds.
  - Threshold: Fixture G's `entries.portal_rows` show `●` note, `✓` resolved roadblock, `•`
    follow-up, `✓` resolved entry, `▲` open silent roadblock with `@maria · NO FOLLOW-UP · 2d`
    (the row at `entries.views.196.block[5]`), and `▲` open followed on Dec 15 with
    `@luis · next Dec 18` (`entries.tails.next_date`, from the ISO text `next`); Fixture G's
    Soporte roadblock line in `notice.sources.silent` shows `no owner`; an open
    roadblock whose `next` is None has only ` · @luis` (`entries.tails.next_none`), and one
    whose `next` is unparsable (`entries.tails.next_bad`) has only ` · @luis` with nothing
    raised (`raised` null); in the rendered `Text` the uncut token `NO FOLLOW-UP · 2d` at 118
    lies in one span styled reverse `over`, and the 80-column row cut inside the token
    (`entries.views.80.block[5]`) holds no reverse span; 10/10. (TC-6439, TC-6463)
  - *NC:* use `✓` for an open roadblock or omit `NO FOLLOW-UP` / `no owner`, treat
    `Roadblock.next` as a `date` (`.month` on the ISO string raises
    `entries.tails.nc_as_date_raises`), or print the raw ISO text instead of `<Mon D>` → a
    row differs from `entries.portal_rows` / `entries.sample_rows` / `entries.tails` or the
    tail raises: RED. (TC-6439, TC-6463)
- **LLR-5735.4 — State.** While the LOG block lists entries, the system shall order them by
  their `at` date ascending (stored order for equal dates) and include only the view's scope:
  the presented project's entries in views 1/2 (the project `render_present` resolves,
  including its first-visible fallback), and every shown project's entries in `present_order`
  in view 3, excluding hidden projects and projects outside the lens/open board.
  - Threshold: Fixture G's Portal Acme order equals `examples.json`
    `entries.views.118.block[1:6]` (Nov 16, Dec 2, Dec 4, Dec 8, Dec 9; the two Dec 16 entries
    keep stored order in `entries.portal_rows`); Fixture P view 3 order equals
    `entries.view3.118.block[1:]` (Portal Acme rows then App móvil rows); hiding App móvil
    removes its rows; 3/3.
  - *NC:* sort by text or store order alone (Dec 10 before Dec 8) or include a hidden project's
    entries → rows differ from the expected order: RED. (TC-6440)
- **LLR-5735.5 — State.** While the LOG block draws an entry row wider than its width, the
  system shall clip the row to that width with `…` as its last cell on a glyph boundary and
  never split a wide glyph.
  - Threshold: the Dec 9 silent roadblock row at 80 columns equals
    `examples.json` `entries.views.80.block[5]` (ends `…`), the CJK row at 80 equals
    `examples.json` `wide.80.row` (80 cells, `ends_ellipsis` true, 48 codepoints) and at 118
    the CJK row is 89 cells with no cut; each row's `views.vis` width at most the width; 3/3.
  - *NC:* measure with `len()` or emit a half wide glyph → the 80-column row exceeds 80 cells
    or its cells/codepoints differ from `wide.80`: RED. (TC-6441)
- **LLR-5735.6 — Ubiquitous.** The system shall pad every LOG block line — the rule, each
  entry row and the elision line — with `views._pad` to exactly the frame width in views 1/2
  and the timeline width in view 3, in display cells.
  - Threshold: `examples.json` `entries.views.<w>.block_cells` all equal `<w>` and
    `every_line_is_width` is true at 196, 194, 118 and 80; `entries.view3.<w>.block_cells`
    all equal `entries.view3.<w>.timeline_width` with `every_line_is_width` true at the four
    widths; `render_present` (views 1, 2) on Fixture G and `render_present_all` (view 3) on
    Fixture P with entries shown pass `_present_finish`'s width assertion at the four widths;
    3/3. (TC-6461)
  - *NC:* return the unpadded rows of `entries.views.<w>.rows` → a block line's cells differ
    from the width and `_present_finish` raises `AssertionError`: RED. (TC-6461)

### 4.6 Hidden entries and unchanged frames (HLR-5736)

- **LLR-5736.1 — State.** While entries are hidden or the scope has no entries, the system
  shall draw no LOG rule, no entry row and no elision row in any view, reserve no rows for
  them, and produce a frame byte-identical to the shipped frame for the same board, view,
  size, cursor and scroll.
  - Threshold: Fixture G with entries toggled hidden at 118×30 in views 1, 2 and 3 equals the
    shipped frame of the same view/board/cursor/scroll (no `── LOG` line, no entry text);
    a project with no entries with entries shown also equals the shipped frame; 2/2.
  - *NC:* leave an empty LOG rule or a blank reserved row → the frame has an extra row and
    differs from the shipped frame: RED. (TC-6442)
- **LLR-5736.2 — State.** While entries are shown or hidden, the system shall add no cursor
  stop for an entry and keep the cursor on the same task or project across a toggle (view 3
  cursor fallback only when the layout fold moves it), writing no board field.
  - Threshold: toggle `e` on Fixture G in view 1 with the cursor on `Pasarela de pagos` and in
    view 3 on `Portal Acme`: the cursor IDs are unchanged, `↑`/`↓` move to the next/previous
    task/project stop (never to an entry), and the board file bytes are unchanged; 2/2.
  - *NC:* make entry rows cursor stops or write a `hidden`/`show_in_present` field for an
    entry → a cursor stop is an entry or board bytes change: RED. (TC-6443)

### 4.7 The HTML deck follows the shown/hidden state (HLR-5737)

- **LLR-5737.1 — Event.** When `x` is pressed with entries shown, the system shall put the
  deck's scope entries on each project slide that has at least one entry: `<h3>Entries</h3>`
  and one `<li class="entry">` per entry in the order of LLR-5735.4, the item text the deck
  entry row escaped through `report._e`, with no 5-row cap.
  - Threshold: Fixture G view 1 at 118×30 with entries shown, `x` writes a deck whose
    `Entries` heading equals `examples.json` `deck.heading` and whose items equal
    `examples.json` `deck.items` (all 11 Portal Acme entries, `Nov 16 · ● …` through
    `Dec 16 · + …`); view 3 on Fixture P lists Portal Acme's slide rows `deck.small_rows`;
    2/2. (TC-6444, TC-6457)
  - *NC:* render only the five rows the frame shows → the deck misses the sixth entry row:
    RED. (TC-6444)
- **LLR-5737.2 — State.** While entries are hidden at the press of `x`, the deck's bytes shall
  hold no entry record, no entry text, no owner handle, no stakeholder handle, no entry stage
  name and no `Entries` heading beyond strings the same board's projects, tasks, people or
  classes already carry independently.
  - Threshold: Fixture G view 1 with `e` pressed then `x`: the deck bytes hold no
    `examples.json` `deck.heading`/`deck.rows` text (`El proveedor no entrega la API de pagos`,
    `Kickoff con Acme`, `NO FOLLOW-UP`, `Integración`, `María escribió`) and no `Entries`;
    the same with entries shown holds them; 2/2.
  - *NC:* pass the entries list to the renderer regardless of the toggle → the hidden deck
    holds `Entries` and an entry text: RED. (TC-6445)
- **LLR-5737.3 — State.** While `x` writes the deck, the system shall read entries from the
  same proxy board scope `present_deck_boards` returns at that press — views 1/2 only the
  presented project (fallback first visible project), view 3 only the shown projects of
  `present_order` in that order — and attach them to the extracted dict only when entries are
  shown, so a project the deck leaves out (hidden, archived or without a slide) contributes no
  entry.
  - Threshold: Fixture G view 1 excludes App móvil's entries; view 3 with a hidden App móvil
    excludes its entries and its project slide; an archived project's entries are absent; the
    deck path reads the proxy board and leaves the board file and `history.jsonl` unchanged;
    3/3.
  - *NC:* iterate the source board's projects instead of the deck's projects → a hidden
    project's entries or an excluded project's entries appear: RED. (TC-6446)
- **LLR-5737.4 — Event.** When `x` writes a deck with entries shown, the system shall emit the
  `Entries` section only on project slides with at least one entry in scope, and on a write
  `OSError` (`PermissionError` included) keep the shipped error notice `Report not (fully)
  written: <error>` with no offer and no board change.
  - Threshold: Portal Acme's slide section equals `examples.json` `deck.section` (heading and
    `deck.items`), a project slide with no entries in scope yields the empty section
    `deck.empty_section` (no heading); with `Path.write_text` raising `PermissionError(13,
    "Permission denied")` the toast is `Report not (fully) written: [Errno 13] Permission
    denied`, no offer is live and the board bytes are unchanged; 3/3.
  - *NC:* emit `<h3>Entries</h3>` on an empty slide or swallow the write error → an extra
    heading or no error toast: RED. (TC-6447)

### 4.8 Markup, control and wide-glyph safety (HLR-5738)

- **LLR-5738.1 — Unwanted.** If an entry's text, owner, stakeholder handle or name, stage name
  or project name holds HTML, script, quotes or `&`, then the system shall render every such
  field as literal text in the deck, passed through `report._e` (`html.escape(...,
  quote=True)`), with no raw tag, no attribute injection and no script in the deck.
  - Threshold: the hostile row of `examples.json` `markup.deck_row_plain` is rendered as
    `markup.deck_row_escaped` (`&lt;script&gt;`, `&amp;`, `&quot;`), its list item equals
    `markup.deck_item`, and `markup.raw_script_in_escaped`/`raw_bracket_in_escaped` are
    false; the deck still has 0 external requests; 3/3. (TC-6448, TC-6458)
  - *NC:* insert the row raw into the `<li>` → the deck holds `<script>alert("x")</script>`:
    RED. (TC-6448)
- **LLR-5738.2 — Unwanted.** If an entry's text or another board-derived field holds Rich
  markup-like brackets (`[b]`, `[/b]`, `[@click=…]`, `[LINK=…]`) or backslashes (`\[`, `\\`,
  a trailing `\`), then the presentation frame shall paint the characters literally with no
  style, action or MarkupError, in the views seat with plain clipping first and
  `views._literal` after it (never bare `rich.markup.escape`), no board string reaching a
  Textual markup sink unescaped.
  - Threshold: `examples.json` `markup.row_plain` is painted with the literal brackets of
    `markup.row_plain` (the clipped text equals `markup.row_clipped_118` and the painted line
    `markup.row_painted_118` is it padded to 118 cells,
    `markup.row_painted_118_equals_padded_clip` true), no click/action is created, and
    `tests/test_markup_census.py` passes with no new sink or EXEMPT row; the backslash row
    `markup.backslash.row_plain` (text `markup.backslash.text`, stage `markup.backslash.stage`)
    paints exactly, padded, at every width of `markup.backslash.widths`
    (`literal_exact_count` equals `widths_count`); 3/3. (TC-6449, TC-6462)
  - *NC:* hand the entry string to a markup parser or `Static.update` as `str` → tags are
    parsed, an action exists or the census lists an unsafe site; or make the clipped row
    literal with bare `escape` → it misprints at `markup.backslash.escape_misprinted_widths`
    (at its own width it paints `escape_painted_at_row_cells`, a doubled trailing backslash):
    RED. (TC-6449, TC-6462)
- **LLR-5738.3 — Unwanted.** If any board-derived field in a notice line, entry row or deck
  row holds a control character or a tab/newline, then the system shall remove every C0/C1
  byte and DEL except tab and newline (the load rule) and replace every whitespace run with
  one space before composing the line, so no line holds a control byte or a second line.
  - Threshold: `examples.json` `control.flattened` (`Fix bug now`), `control.row_plain`
    (`  Dec 9  ● Fix bug now · Integración`), and `control.has_control_after` false; the
    same text in a notice line and a deck row is one line with no control byte; 2/2.
  - *NC:* compose before stripping/flattening → the row holds a newline or BEL and two lines:
    RED. (TC-6450)
- **LLR-5738.4 — Ubiquitous.** The system shall measure every notice line, entry row, rule and
  deck row in display cells with `views.vis` (Rich `cell_len`) and cut with `…` (U+2026) as the
  last cell on a glyph boundary, never with Python `len()` and never splitting a wide glyph.
  - Threshold: `examples.json` `wide.80` has 80 cells, 48 codepoints and `ends_ellipsis` true
    while `wide.118` has 89 cells and no ellipsis; the 80-column notice long lines equal
    `notice.long.80.lines`; every tested row's `views.vis` width is at most its width and a
    cut row ends `…`; 3/3.
  - *NC:* measure with `len()` or emit a half wide glyph → the 80-column CJK row exceeds 80
    cells or differs from `wide.80.row`: RED. (TC-6451)
- **LLR-5738.5 — Unwanted.** If a stored board's entries or stages are hostile (entries not a
  list/object, entries or stages holding non-string fields, unknown kinds or stage ids, missing
  ids, huge strings, deep nesting), then the system shall read them through the total readers
  I-G1-1/I-G2-1, draw only the valid entries, clip huge strings to the row width, and never
  raise or hang; the notice still lists the readable boards.
  - Threshold: a board whose `extra["entries"]` is `7`, `[None, {"text": 12}]`, a list nested
    40 deep beside a valid entry (below the depth `clean_strings` follows: the no-write read
    keeps that project and its entry, `examples.json` `notice.readonly.states["deep40.json"]`
    `""`, `deep40_entries_kept` 1) and an entry with a 100,000-character text: the start
    notice shows the other boards' silent roadblocks, no traceback, and the presentation draws
    the valid entries clipped to width; 3/3. (A board nested 1,000 deep is LLR-5733.1's
    unreadable board.)
  - *NC:* index the stored entries list without the reader's type checks → the start or the
    presentation raises `TypeError`/`AttributeError`: RED. (TC-6452)

### 4.9 Windows Terminal delivery and unchanged keys (HLR-5739)

- **LLR-5739.1 — Ubiquitous.** The system shall keep every pre-existing `PRESENT_KEYS` binding
  and its priority flag, add only the entries row of LLR-5734.5, add no binding to
  `TaskboardApp.BINDINGS` or `KEYMAP`, and leave the main-screen key bar text as the merged
  incG1–incG3 tree draws it.
  - Threshold: the `PRESENT_KEYS` bound key set equals `examples.json` `keys.bound_before` plus
    `keys.new`; every row of `keys.present_key_rows_before` remains; `app_bindings()` and the
    key bar equal those of the merged incG1–incG3 tree (incG2's `E` row and incG3's `<`/`>`
    rows are theirs; incG4 adds no `TaskboardApp.BINDINGS`/`KEYMAP` row and no key-bar
    token); 2/2.
  - *NC:* add `e`/`E` as a main-screen key or remove an existing presentation key → the
    binding/key-bar snapshot differs: RED. (TC-6453)
- **LLR-5739.2 — Ubiquitous.** The system shall deliver `e` and `E` on Windows Terminal as
  printable letters: Textual 8.2.8's Windows driver reads each key's `UnicodeChar` and feeds
  it to `XTermParser`, which keeps a single alphanumeric character as its own key name with
  case preserved, and the binding is case-sensitive; `e` (lowercase) is the letter fallback
  for layouts or states producing it.
  - Threshold: on the Windows path (recorded in §5), `e` produces `events.Key("e", "e")` and
    `E` produces `events.Key("E", "E")`, both matching the seat's binds `("e", "entries")` and
    `("E", "entries")`, with no modifier required; a synthetic press of each toggles entries in
    the pilot; 2/2. (TC-6454, TC-6459)
  - *NC:* bind only `alt+e` or rely on `shift+e` normalising to `e` → the Windows key is not
    produced or the binding does not match: RED. (TC-6454)
- **LLR-5739.3 — State.** While the application starts or runs without a roadblock without
  follow-up, the system shall show no follow-up notice and keep the shipped start behaviour
  (home first, start-up modals, status line, main views, `H` reports) unchanged.
  - Threshold: a start on a board with no silent roadblocks shows no follow-up Toast; the
    `H` deck, the home flow, the start-up modals and the status line match the shipped tree;
    the presentation hint rows equal `examples.json` `hints.*.plain` (the only new token is
    `e entries`/`e`); 2/2.
  - *NC:* show a `0 roadblocks without follow-up` toast or alter an unrelated start notice →
    a new Toast appears or a shipped notice/text differs: RED. (TC-6455)

## 5. Keys used, Windows Terminal delivery and fallbacks

Windows first (COMMISSION); Textual 8.2.8 in `/home/javierg/github/taskboard/.venv`
(`.../python3.14/site-packages/textual`). Evidence from the installed source:

- `textual/drivers/windows_driver.py:90-106` starts the Windows `win32.EventMonitor`.
- `textual/drivers/win32.py:268-289` reads each `KEY_EVENT_RECORD` while `bKeyDown`, takes
  `key_event.uChar.UnicodeChar` (the UTF-16 character Windows Terminal produces, already
  shifted: `Shift+E` is `U+0045` `E`, `e` is `U+0065` `e`), and feeds it to `XTermParser`.
- `textual/_xterm_parser.py:449-464` (`events.Key`): a single alphanumeric character is kept
  as its own name (`name = sequence`), preserving case; the `shift+lower` conversion runs only
  inside `if alt:` and never for a plain letter. `textual/keys.py:341-356`
  (`_character_to_key`) returns alphanumeric characters unchanged, and `textual/binding.py`
  normalises a one-letter binding through it, so `e` binds lowercase `e` and `E` binds `E`.
- Both keys are free in `PRESENT_KEYS` (`examples.json` `keys.free` = `["e","E"]`); no
  modifier is needed.

| key | action (seat) | reaches app on Windows Terminal? | evidence | fallback |
|---|---|---|---|---|
| `e` | `entries` — `keymap.PRESENT_KEYS` new row (`keymap.py:253`) | yes | `win32.py:268-289` reads `UnicodeChar` `e` → `_xterm_parser.py:449-464` yields key `e`; `keys.py:341-356` keeps it | `E` (same action) |
| `E` | `entries` — same row | yes | `Shift+E` produces `UnicodeChar` `U+0045` `E`; parser keeps case-preserved `E`; binding key `E` | `e` (lowercase letter fallback) |

No other key is added or changed: `R`, `1`/`2`/`3`, `tab`/`shift+tab`, `x`, `o`, `?` and the
rest of `PRESENT_KEYS` keep their shipped bindings and Windows delivery (`§5` records only the
one new row; `e` is a plain printable letter, so no shifted-symbol fallback is required).

## 6. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing the
real keys; `tests/conftest.py` already points `Path.home()` at a temporary folder. Dates are
frozen to 2026-12-17 where a notice line, entry row or `silent_days` depends on today (the way
existing tests freeze `date`). Fixture G has the three readable boards plus the unreadable
Calidad and missing Legal boards of `examples.json`; the presentation ATs use Fixture G's
Portal Acme and Fixture P's two projects. Entries are stored in the project's `extra` (the
prototype's shape) and read through the shipped I-G1-1/I-G2-1 readers once those land.

- **AT-5731 — the notice's timing and lifetime.** Single-board start with a silent roadblock:
  the warning Toast is shown at mount; with 3 active boards the home opens first, no
  follow-up Toast exists and the notice path (`_notify_followups`, `notice_lanes`) is not
  called until `enter`; after leaving the home the Toast appears once; `B` and
  switching boards show no second follow-up Toast; a start with no silent roadblock shows none.
  Covers HLR-5731, LLR-5731.1–.3.
- **AT-5732 — the notice's exact text, cuts and elision.** Fixture G at 196, 194, 118 and
  80 columns: title `notice.title_two`, the message lines equal `notice.<w>.lines` (the two
  roadblock lines with `@maria` and `no owner`, `Calidad: file unreadable`,
  `Legal: file missing`, the footer), the long example equals `notice.long.<w>.lines`; a
  10-silent-roadblock fixture equals `notice.many` (`… +2 more`); a single one equals
  `notice.one`; every line fits its `toast.content_width` with `…` last when cut; a start with
  only bad boards and no silent roadblock shows no follow-up Toast (`notice.only_bad`). Covers
  HLR-5732, HLR-5733, LLR-5732.1–.3, LLR-5733.2, LLR-5733.4–.5.
- **AT-5733 — read-only and hostile boards.** After the notice on Fixture G, every board file
  and `boards.json` is byte-identical and no Legal file was created; an unreadable JSON board
  is named `Calidad: file unreadable`; a valid-JSON board nested 1,000 deep and a board in a
  mode-000 folder are named `file unreadable` and, on an `--open` start, no `.corrupt` or
  other file appears (`notice.readonly`); on a start through the home the notice's read adds
  or changes no file, the home's shipped `.corrupt` backup beside the deep board being the
  start's only write (amended by R-E5-8); a board with hostile `extra["entries"]` (`7`, `[None, {"text": 12}]`,
  a list nested 40 deep, 100,000-character text) does not crash the start and its valid
  entries are clipped in the frame. Covers HLR-5733, LLR-5733.1–.3, LLR-5738.5.
- **AT-5734 — the entries toggle and its keys.** Open `R` on Fixture G at 118×30: the LOG
  block is shown; `e` hides it, `e` shows it, `E` toggles it; switching `1`/`2`/`3` keeps the
  state; leaving and reopening resets it to shown; `?` lists `e E show / hide the entries`;
  the hint rows equal `hints.<view>.118.plain`; at 80 the compact hint has `e`; at 30 columns
  the frame is `PRESENT_NARROW` and `e` changes nothing; in view 2 with the notes scrolled, `e`
  resets the scroll to 0; the board file bytes stay unchanged. Covers HLR-5734,
  LLR-5734.1–.5.
- **AT-5735 — entries in views 1, 2 and 3.** Fixture G at 196/194/118/80 in view 1 and view 2:
  the LOG block lines under the rule equal `entries.views.<w>.block` (rule, five rows of
  `entries.views.196.block`/clipped, `  … +6 more entries`, every line padded to the width);
  view 3 on Fixture P at 118 and 80 equals `entries.view3.<w>.block` inside the timeline
  width `timeline_width`, with the project suffix and no rail overlap; every frame line is
  exactly the width in views 1, 2 and 3; the glyphs and tails of `entries.sample_rows` show
  `▲`, `✓`, `●`, `•`, `+`, `@maria · NO FOLLOW-UP · 2d` (reverse `over` when uncut),
  `@luis · next Dec 18` and `no owner`, and a roadblock with no or an unparsable next
  date ends ` · @luis`; hiding App móvil removes its rows. Covers HLR-5735, LLR-5735.1–.6.
- **AT-5736 — hidden entries leave the frame unchanged.** Toggle entries hidden in views 1,
  2 and 3 at 118×30: no `── LOG`, no entry row, no reserved row, and the frame equals the
  shipped frame for the same board/view/size/cursor/scroll; the cursor stays on its task in
  view 1 and on its project in view 3; `↑`/`↓` never stop on an entry; the board file bytes
  are unchanged. Covers HLR-5736, LLR-5736.1–.2.
- **AT-5737 — the HTML deck follows the state.** Press `x` on Fixture G view 1 with entries
  shown → the file holds `<h3>Entries</h3>` and `deck.items` (all 11 rows); press `e` then `x`
  → the file holds no `Entries` heading and no entry text (`El proveedor no entrega la API de
  pagos`, `Kickoff con Acme`, `NO FOLLOW-UP`, `María escribió`); view 3 on Fixture P includes
  only its shown projects' entries; hiding App móvil removes its entries; a slide with no
  entries has no heading; a forced `PermissionError` on write shows `Report not (fully)
  written: …`, no offer and no board change; the board file/history are unchanged by a
  successful write. Covers HLR-5737, LLR-5737.1–.4.
- **AT-5738 — hostile, control and wide text.** A board carrying `markup.text`,
  `control.text` and `wide` entry texts: the rendered frame paints brackets literally and
  equals `markup.row_clipped_118` at 118 (no action, no MarkupError); the deck item equals
  `markup.deck_item` with no raw `<script>`/`<b>`; control text becomes `control.row_plain`
  with no control byte; the backslash row `markup.backslash.row_plain` paints exactly at every
  width of `markup.backslash.widths`; the CJK row at 80 equals `wide.80.row` (80 cells, `…`
  last) and at 118 `wide.118`; the markup census passes with no new sink/EXEMPT row. Covers
  HLR-5738, LLR-5738.1–.4.
- **AT-5739 — Windows keys and unchanged shipped behaviour.** `e` and `E` are in the
  `PRESENT_KEYS` row and reach the toggle through the pilot (the Windows evidence in §5);
  `PresentScreen.BINDINGS` equals the seat pairs (old pairs plus `e`/`E`, all priority);
  `app_bindings()` and the key bar equal the merged incG1–incG3 tree's; the `?` window keeps every old row; a start
  with no silent roadblock shows no follow-up Toast; the `H` deck and the shipped start flow
  are unchanged. Covers HLR-5739, LLR-5739.1–.3.

## 7. Slice of functions to change (verified at file:line on `b4c8f4b`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | app.py | `TaskboardApp.__init__` (`2860`, near `_started_board` `2878`) | add `self._followup_noticed = False` (session flag, not saved) | LLR-5731.1–.3 |
| 2 | app.py | `followup_notice_lines(lanes, today, width)` (new pure, near `board_lanes` `894`) | new: read I-G2-1 (`open_roadblocks` and each `Roadblock.entry`, R-E1-3), build the title and message of LLR-5732/5733 with `strip_controls`, `views.GRID_MONTHS`, `views.vis`/`views.clip`, the 8-row cap and the footer | LLR-5732.1–.3, LLR-5733.4–.5, LLR-5738.3–.4 |
| 3 | app.py | `TaskboardApp._notify_followups` (new, near `_warn_registry` `3144`) | new: return if `_followup_noticed`; mark it; build lanes with `notice_lanes(self)` (unit 20: read-only active boards, never `board_lanes`/`peek_board`), call `followup_notice_lines` with `self.size.width`, and `notify(title, message, severity="warning", timeout=60, markup=False)` only when the title count > 0 | LLR-5731.1–.3, LLR-5733.1–.3 |
| 4 | app.py | `TaskboardApp._open_board` (`3120`; call after `_offer_milestones()` `3140`, before `_started_board =` `3141`) | call `_notify_followups()` once when this start begins and the home is not on the stack; never while the home is pushed | LLR-5731.1–.2 |
| 5 | app.py | `PresentScreen.__init__` (`270`) | add `self._entries = True` (session-only presentation state) | LLR-5734.1–.2, LLR-5736.1–.2 |
| 6 | app.py | `PresentScreen._frame_text` (`310`) / `_render_all` (`305`) | pass `entries=self._entries` to `render_present` and `render_present_all` | LLR-5735.1–.2, LLR-5736.1 |
| 7 | app.py | `PresentScreen.action_entries` (new, near `action_hide` `515`) | toggle `_entries`, reset `_scroll = 0`, repaint through the shipped `_paint()` (`319`; it updates `#present-frame` and `#present-hint`); no-op below `PRESENT_MIN_WIDTH`; write nothing | LLR-5734.1–.2, LLR-5736.2 |
| 8 | app.py | `PresentScreen._keys_hint` (`364`) | amended wordings for views 1/2 and view 3 with/without rail: insert `· e entries` after `a show all`/`a all`, compact `␣ e x`, keep the first-fits rule and `  ? keys` | LLR-5734.4, LLR-5739.3 |
| 9 | app.py | `PresentScreen.action_export` (`653`) | when `self._entries` is true, build the deck entries data from the returned proxy lanes and the same project keys `report_html.extract` uses, attach it as `d["entries"]` before `report_deck.render`; when hidden attach nothing; keep the shipped write/error path | LLR-5737.1–.4 |
| 10 | keymap.py | `PRESENT_KEYS` (`253`) | add one `PresentKey` row after `a`/`u`: `binds=(("e","entries"),("E","entries"))`, `show="e E"`, `label="show / hide the entries"`, `group="CURATE"`, `view=None` | LLR-5734.3–.5, LLR-5739.1–.2 |
| 11 | views.py | `present_entry_glyph` / `present_entry_tail` / `present_entry_row` (new, near `present_hidden` `7236`) | new pure row helpers over I-G1-1/I-G2-1: flatten, `<Mon D>` via `GRID_MONTHS` (the tail's from `Roadblock.next`, an ISO string read through the total `parse_iso`; unparsable → no date), glyphs, owner/`no owner`, `NO FOLLOW-UP · Nd`/`next <Mon D>`, stage/project suffix, clip via `vis`/`clip`, then `views._literal` (never bare `escape`), the whole token styled reverse `over` only when uncut, `_pad` to width | LLR-5735.3–.6, LLR-5738.2–.4 |
| 12 | views.py | `present_entries_block(board, project_ids, today, width, *, project_suffix)` (new) | new: sort entries by date (stored order ties), cap at 5, build the LOG rule + rows + `  … +<K> more entries`, every line padded to `width`; returns [] for no entries | LLR-5735.1–.6 |
| 13 | views.py | `render_present` (`7840`) | add `entries: bool = True`; after the `─` separator and before briefs/notes, insert `present_entries_block` for the resolved project when `entries` and it has entries; hidden/no entries leaves the frame byte-identical | LLR-5735.1, LLR-5735.4, LLR-5736.1 |
| 14 | views.py | `_all_layout` (`8089`) / `_all_timeline` (`8154`) / `render_present_all` (`8223`) | add `entries: bool = True`; reserve the block's rows in the layout's room, draw the block in the timeline width after the last project row (no rail) over every shown project in `present_order` with the project suffix; hidden/no entries unchanged | LLR-5735.2, LLR-5735.4, LLR-5736.1 |
| 15 | views.py | `present_entries_data(board, project_ids, today)` (new) | new: deck rows per project in the deck's scope, same order/format as the frame without leading spaces or project suffix (no cap), plain fields for the dict | LLR-5737.1, LLR-5737.3 |
| 16 | report_deck.py | `_entries(entries, project_key)` (new, near `_notes` `338`) | new: `<h3>Entries</h3>` + `<ul>` of `<li class="entry">{esc(row)}</li>` for the project's rows, empty string when none; every row escaped through `report._e` | LLR-5737.1, LLR-5737.4, LLR-5738.1 |
| 17 | report_deck.py | `_project_slide` (`355`) | take the dict's entries for `p["key"]` (absent when hidden) and insert `_entries(...)` on the slide (after the notes, before the footer); no heading when none | LLR-5737.1, LLR-5737.4 |
| 18 | report_deck.py | `render` (`505`) | pass `d.get("entries", [])` to the slide renderer; no other change (the cover, overview and `H`'s path stay) | LLR-5737.1–.3 |
| 19 | app.py | `read_board_quiet(path)` (new pure, near `board_lanes` `894`) | new: the no-write read of the Definitions — one `read_text`, `clean_strings(json.loads(...))`, `Project.from_dict` per stored project object into an unsaved `Board(projects, [], path)`; `FileNotFoundError` → `file missing`, other `OSError`/decode/type/recursion/non-object → `file unreadable`; never `Board.load`/`peek_board` | LLR-5733.1–.3, LLR-5738.5 |
| 20 | app.py | `notice_lanes(app)` (new, beside `board_lanes` `894`) | new: the lanes `(name, colour, board \| None, state)` in `board_lanes`' order (registry order, the open board as held, an unlisted `--open` board last), every other board through `read_board_quiet`; `board_lanes` and `peek_board` stay as shipped for the agenda, the list and the lens (R-E3-4) | LLR-5733.1–.3 |

**Count:** 20 slice units in 4 source files (`app.py`, `keymap.py`, `views.py`,
`report_deck.py`), inside the increment's cap of 4. `report_html.py`, `report_workspace.py`,
`modals.py`, `models.py`, `entries.py`, `lens.py`, `people.py`, `strip.py`, `board files` and
the tests' fixtures are unchanged by this increment's code (tests are named below for
re-baseline only). `report_deck.py` is the presentation-export module: `x` calls
`report_html.extract` → `report_deck.render` (`app.py:653-680`), and `d["entries"]` is attached
only on that path so `H`'s workspace/deck and `report_html.extract` stay unchanged.
`boards.py` (`peek_board`) and `models.py` (`Board.load`) stay unchanged: the notice's no-write
read lives in `app.py` (R-E3-4). Key baseline across the batch: `KEYMAP`, `app_bindings()` and
the main-screen key bar are compared with the merged incG1–incG3 tree (incG2 adds `E`, incG3
adds `<`/`>`); incG4 adds rows only to `PRESENT_KEYS`.

## 8. Counts

9 HLR (HLR-5731..5739), 37 LLR (LLR-5731.1..LLR-5739.3, LLR-5735.6 added at E3, LLR-5733.6
added at E5 by R-E5-7), 9 AT (AT-5731..5739), 46 TC (TC-6421..TC-6466, with TC-6456..TC-6466 as
extra thresholds); 4 source files, 20 slice units. Total 46 requirements (HLR + LLR). E5 also
amended LLR-5733.1 and AT-5733 (R-E5-8).

## Amended or superseded canon requirements

Rows of `REQUIREMENTS.md` touched by this increment (the statement changes, or the row's
observable channel/output changes while its text stays):

| canon row | change | reason |
|---|---|---|
| HLR-2403 / LLR-2403.1 | `PRESENT_KEYS` gains the entries row (`e E` → `entries`, `show / hide the entries`, `CURATE`, every view); the generated bindings and `PresentKeys` window include it; every existing row stays | incG4 `e`/`E` keys, LLR-5734.3–.5, LLR-5739.1 |
| LLR-2403.2 / `PresentKeys` | unchanged code, but its window now lists the `e E show / hide the entries` row; `_hint` wordings are amended below | incG4 LLR-5734.3 |
| LLR-1803.2 / LLR-1904.1 / LLR-2002.1 / LLR-2405.1 / HLR-1904 / HLR-2002 / HLR-2405 | the hint wordings insert `· e entries` after `a show all`/`a all` and `e` in the compact wording (`⇥ ←→ ␣ e x esc`, view 3's `… a e x esc`); the first-fits rule, the chip precedence, the hidden count and `  ? keys` tail stand; the exact plain rows are `examples.json` `hints` | incG4 LLR-5734.4, LLR-5739.3 |
| HLR-4501 / LLR-4501.3 / LLR-4501.4 | the `x` deck holds the project slides' `Entries` section when entries are shown; the byte-identity clauses to `H`'s deck hold while entries are hidden or the scope has no entries (H's deck carries no entries) | incG4 HLR-5737, LLR-5737.1–.3 |
| HLR-4502 / LLR-4502.1–.6 | extended: the deck holds no entry of a hidden project/task or an entry outside the deck's scope, and no entry data at all while entries are hidden; the shipped `show_in_present` clauses stand | incG4 LLR-5737.2–.3 |
| HLR-4506 / LLR-4506.3 / LLR-4506.4 | `PresentScreen` now binds the base keys plus `o` plus `e`/`E` (`PRESENT_KEYS` row); the hint row reads the amended wordings with `e entries` | incG4 LLR-5734.3–.5, LLR-4506.3/.4 amendment |
| HLR-4503 / LLR-4503.4 | unchanged text, reconfirmed for the entries path: an `OSError`/`PermissionError` writing the deck keeps `Report not (fully) written: <error>`, no offer and no board change | incG4 LLR-5737.4, COMMISSION Windows-first rule |
| HLR-3105 / LLR-3105.1 | the deck's per-project slide now optionally carries `<h3>Entries</h3>` and `<li class="entry">` rows when the presentation `x` path attached them; `H`'s deck keeps its shipped slides (no `Entries` key in its dict) | incG4 LLR-5737.1–.4 |
| HLR-3106 / LLR-3106.1 | extended to the deck entries: every entry row's board-derived text is escaped through `report._e` (`html.escape(..., quote=True)`), no raw tag/script; the rest of the escaping rules stand | incG4 LLR-5738.1 |
| HLR-3101 / LLR-3101.3 | unchanged for `H`: both reports still build from one `report_html.extract` dict; `x`'s dict is the same extract plus `entries` attached in `app.py` at the press (the deck still reads only the dict) | incG4 LLR-5737.3, §7 note |
| HLR-2204 / HLR-2701 / HLR-2708 / LLR-2708.1 | the start-up behavior gains the one follow-up toast when silent roadblocks exist; HLR-2701's "no board started / no start-up modal until leaving the home" stands and the notice is not shown under the home; single-board/`--open` starts show it at mount once | incG4 HLR-5731, LLR-5731.1–.3 |
| HLR-2202 / LLR-2202.1 | `switch_board`'s start re-runs per board as shipped, but the follow-up notice is once per application start (session flag); no board field/data added | incG4 LLR-5731.3 |
| HLR-1001 / LLR-1001.1 / HLR-2103 / LLR-2103.1 | the presentation frames gain the entries LOG block only when entries are shown and the scope has entries; boards with no entries and hidden entries stay byte-identical to the shipped frames; view 3's project header/tasks structure stands | incG4 HLR-5735–5736 |
| HLR-401 / LLR-401.1–.3 / markup census | unchanged: the notice uses `notify(..., markup=False)`; the presentation LOG block stays in the views seat (plain clip first, then `views._literal`); no new Textual sink or EXEMPT row | incG4 LLR-5738.2, LLR-5739.1 |
| HLR-2402 / LLR-2402.1 | unchanged algorithm: a chip still comes first and the shortened hint still fits the remaining cells, now with the amended `e entries` token | incG4 LLR-5734.4 |
| HLR-4504 / HLR-4506.1, .2, .5 | unchanged: the presentation exports only the HTML deck, `?` names `x` `export this view · HTML deck` and `o` `open the last export (10 s)`, and README keeps naming HTML only | incG4 (no format change); pinned by the shipped TC-4741, TC-4742, TC-4743 (E4 integration) |

Tests that must be re-baselined or added (named for the later test-case increment): the hint
assertions in `tests/test_present_views_app.py` (TC-1808), `tests/test_present_polish.py`
(TC-2002), `tests/test_present_backlog_round.py` (TC-2403/AT-2403/TC-2405, the `?` window and
hint rows), `tests/test_present_hide.py`, `tests/test_present_all.py` (view 3 layout with the
entries block), `tests/test_present_html_export.py` (new `Entries` section / hidden
entries), `tests/test_present_narrow.py` (TC-1904: its `WORDINGS` and `THRESHOLDS` tables
become `examples.json` `hints.narrow_rebaseline.wordings`/`thresholds`, measured over widths
1–140 the way the shipped table was — the script's self-check reproduces the shipped literal
from the shipped `_keys_hint`, `self_check_shipped_equals_test_literal` true) and
`tests/test_present_milestone_row.py` TC-4926 with `tests/milestone_row_present_base.json`
(`bindings` gains the `e`/`E` pairs and `keys_lines` the `e E show / hide the entries` row);
new tests for `read_board_quiet`, `followup_notice_lines`, `present_entries_block`, the
presentation toggle and the deck entry rendering in `tests/test_status_line.py`-style new
modules. The shipped no-entry FRAME and DECK byte oracles (`tests/test_present_views.py`, the
frames in `tests/milestone_row_present_fixtures` and `tests/band_shed_*.json`) stay untouched
because no entry exists in their fixtures; the keys/bindings oracles above do change.

## Questions for the conductor

10. **Windows evidence.** The snapshot has no Windows runtime; §5 records the source-level
    Windows path (`win32.py`/`_xterm_parser.py`/`keys.py`) for the printable letters `e`/`E`
    and proposes the same Windows CI checklist item as incS3/incT4 (press `e` and `E` in the
    presentation on Windows Terminal at 80 and 118 columns). Proposed answer: accept the
    source evidence now and add the Windows run when CI is available.
11. **The fourth source file (`keymap.py`) and the presentation-export module.** The commission
    names `app.py`, `views.py` and the presentation-export module (`report_deck.py`, found at
    `x`'s `report_html.extract` → `report_deck.render` path) and allows a cap of 4; canon
    HLR-2403 generates the presentation bindings and `?` window from `keymap.PRESENT_KEYS`
    (`keymap.py:253`), so adding the `e`/`E` row needs `keymap.py` as the fourth file.
    `report_html.py` stays unchanged (the presentation path attaches `d["entries"]` in
    `app.py`). Proposed answer: accept `keymap.py` as the 4th file; if the conductor prefers
    only the three named files, the alternative is to keep `e`/`E` in `PresentScreen.BINDINGS`
    outside `PRESENT_KEYS`, which would violate HLR-2403/LLR-2403.1 and leave `?` without the
    row, so this draft rejects it.
