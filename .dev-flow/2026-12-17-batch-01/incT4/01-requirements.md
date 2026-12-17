# Requirements — taskboard — incT4, the lens drawn and presented (batch 2026-12-17-batch-01)

Commission: `.dev-flow/2026-12-17-batch-01/COMMISSION.md` (incT4). Pinned interfaces:
`.dev-flow/2026-12-17-batch-01/interfaces.md` (I-T1-1, I-T3-1, I-T4-1; I-T3-2 keys read only).
Prototype evidence: `prototypes/tags/common.py`, `prototypes/tags/v_lens.py`, captures in
`prototypes/tags/shots/v_lens/` (kanban, every, gantt, present at 196x62 and 194x29).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5603, US-5604, HLR-5631..5639, LLR-5631.n..5639.n, AT-5631..5639,
>   TC-6031..6066.
> - Base: `dc9f7ed` (the increment brief; the snapshot tree). Slice line numbers verified on
>   this tree.
> - Every width, cut, chip, label, header, hint, deck scope and golden count quoted here is
>   read from `incT4/examples/examples.json`, produced by `examples/compute_examples.py`
>   (run from the snapshot root with `/home/javierg/github/taskboard/.venv/bin/python
>   .dev-flow/2026-12-17-batch-01/incT4/examples/compute_examples.py`; HOME is forced to a
>   throwaway folder before any `taskboard` import). The script rebuilds the prototype's
>   three-board fixture (`prototypes/tags/common.py`, `BOARDS` / `PROJECTS`) in memory with
>   TODAY = 2026-12-17, mirrors the prototype's wrapper rules over the shipped `views`
>   functions, and reads the shipped golden files. Nothing under `taskboard/` or `tests/` is
>   edited.

## 1. Scope

**In:**
- The kanban band of a lens: each project band opens with its board's chip — the board's name
  cut to 14 cells, in bold ink on the board's colour — at 196, 194, 118 and 80 columns; the
  high band keeps its shipped rule with no board chip. Every other kanban presentation and
  grouping marks each project row or card with its board: the matrix project rows and the
  lanes' project lane labels carry a one-cell `▌` board mark, and every card in a
  priority/horizon grouping carries a `▌` board mark on its first row.
- The gantt and the presentation's view 3 project labels: a `▌` in the board's colour before
  the shipped project label; the label runs in one fewer cell and keeps its shipped facts and
  shed order. Views 1/2 keep their shipped header and span row, with no board mark.
- The lens chip wherever the open board's chip sits in the kanban and gantt head rows (the
  only main-screen views a lens can be in; any `board_chip`/`board_chip_text` caller handed
  the lens label draws the lens chip), the presentation's key line (HLR-2402), and the modals
  that use the chip (`board_chip_text`: HLR-2408): `# <tag>` (or `every board`) followed by
  `<B> boards · <P> projects`.
- `R` in a lens presents the lens in every view of the presentation (views 1/2 the selected
  task's project of the lens; view 3 every shown project of the lens).
- `x` on a lens's presentation writes its HTML deck, one board lane per origin board read
  through `lens.origin`, so every project slide, the overview and the cover name each
  project's board; only the lens's projects reach the deck; every board string is escaped.
  The deck is written under the open board's `reports/` folder through `LensBoard.path`
  (`Path(LensBoard.path).parent / "reports"`), never beside a synthetic file and never in
  another board's folder.
- `lens.origin(lens, item)` is the only source of a row's board (I-T3-1, I-T4-1); with no lens
  every shipped golden band, gantt and presentation frame, hint and deck stays byte-identical
  (the milestone-class manager's `%` head is LLR-5639.4).
- Hostile and wide text on every lens mark: markup/HTML escaped or painted literally, cell
  widths measured with `views.vis`, control bytes removed by the load rule, tab/newline in a
  board name flattened to one space before any chip or row, unknown board colours drawn in
  violet.
- Windows Terminal first: the keys used (`R`, `1`/`2`/`3`, `tab`/`shift+tab`, `x`) are checked
  against Textual 8.2.8's Windows driver and recorded with fallbacks (§5).

**Not in (brief, commission, interfaces):**
- Composing the lens, the `#` tag picker, the picker rows and counts, refusals on another
  board's rows, jumping to another board, and the keys (`#` picker, `%` milestone classes,
  `esc` leaving a lens): incT3 (I-T3-1, I-T3-2). incT4 only draws the lens and presents it.
- Tags on projects, their normalisation and the project form (`incT1`); the one project order
  and its keys (`incT2`).
- Any change to `models.py`, `lens.py`, `keymap.py`, `modals.py`, `report_html.py` or
  `report_deck.py` unless a question in §10 changes this; the present export's existing
  multi-board rendering and escaping are reused.
- The presentation's views 1/2 header and span row, the rail, the `?` key window, and the
  presentation's existing keys and hint wordings beyond the chip they open with, except the
  lens curation refusal (R-E5-3, LLR-5635.5).
- Moving tasks, editing another board's rows, or writing another board's file (incT3 and the
  batch rule: the open board only). The deck is read-only over the lens, like today's `x`.
- Markup-census changes: `tests/test_markup_census.py` stays as it is (views.py is the board
  seat, out of its reach; the presentation frame exemption key `self._frame_text()` is
  unchanged).

**Definitions.**
- *Lens*: the composed board incT3 builds (I-T3-1), a `LensBoard(Board)`. Its `label` is
  exactly the two-tuple `("<word> · <B> boards · <P> projects", "lens")`, where `<word>` is
  `# <tag>` for a tag row or `every board` for `* every board`, `<B>` is the number of distinct
  origin boards holding at least one project of the lens, and `<P>` is the number of projects
  in the lens. The second element is the fixed marker `"lens"`, never a board colour (it never
  reaches `board_hex`/`HEX`); `board_chip` / `board_chip_text` key on `label[1] == "lens"` and
  split the first element on the first ` · ` into `<word>` and `<B> boards · <P> projects`.
  In the prototype fixture: `# acme · 3 boards · 3 projects` and
  `every board · 3 boards · 10 projects` (`examples.json` `lens_labels`, `lens_label_tuple`,
  `lens_counts`).
- *Origin*: what `lens.origin(lens, item)` returns for a project or task of a lens:
  `(board_id, board_name, board_colour, own, original_id)` (I-T3-1), else `None` outside a
  lens.
- *Board chip (kanban band)*: the first fact of a lens project band's rule, exactly
  ` <name> ` where `<name>` is the board name flattened to one line (`views._board_name`,
  runs of space/tab/newline/CR to one space and stripped), then `views.fit(name, 14).rstrip()`
  — padded to 14 cells and right-stripped, or cut to 14 cells with `…` as its last cell on a
  glyph boundary — in bold `#0d1117` on `board_hex(board_colour)` (violet `#a78bfa` for an
  unknown colour), followed by one space in `mut` (`#8b98a5`), before the shipped `▐ <project>`
  facts.
- *Board mark*: the one-cell `▌` in the origin board's colour (`board_hex`, violet for an
  unknown colour, not bold) placed before a project label in the gantt and in presentation
  view 3, before a matrix project row or lane lane label, or at the start of a card row in a
  priority/horizon grouping.
- *Lens chip*: where the open board's chip sits, ` <word> ` in bold `#0d1117` on the accent
  `#2dd4bf`, followed by ` <B> boards · <P> projects ` in `mut` (`#8b98a5`) — as markup
  `board_chip` and as `Text` `board_chip_text` (`examples.json` `head.*.board_chip_markup`,
  `head.*.chip_text_plain`, cells `head.*.chip_text_cells`: 31 for `# acme`, 37 for
  `every board`). The single trailing space of `board_chip` separates the title as today;
  `board_chip_text`'s trailing space separates the hint as today. `views.HEX` chip entries
  hold `#0d1117 on <hex>` without `bold`; callers add `b`/`bold` (`[b {HEX[...]}]`,
  `style=f"bold {HEX[...]}"`, or the fact's bold flag).
- *Examples and right-stripping*: every rendered line stored in `examples.json` is
  right-stripped (`.rstrip()`); every threshold that compares a rendered line to an example
  compares `line.rstrip() == stored`, while width assertions measure the full unpadded line
  (e.g. `band_plain_lengths` equal the panel width).
- *The shipped band rule*: the HLR-303/LLR-303.1 rule, `▐`, project name in its hue, `N open`,
  ` · K high ↑`, at-risk, `ends …`, ` · project …` (LLR-5101.1, LLR-5102.1), then the tail `─`
  with `┼` at the column separators; at 80 columns the whole finish fact is dropped before
  the bare facts are clipped, per `band_rule_facts` (LLR-5101.1).
- *The shipped gantt project label*: LLR-101.11's span-row label, `▾`/`▸` in the project
  colour, the name bold in it, then `N open`/`N`, `▲n`, `✓n` at a label ≥ 26 cells, shedding
  `✓n`, then `▲n`, then `N`.
- *The shipped presentation project label*: view 3's `_all_label` (LLR-2103.1),
  `⟨caret⟩ ■ <name>` in the project colour and the facts `N open` / `N`, `▲n`, due word, with
  the due word shed first, then the open count, the late count kept longest.
- *The shipped goldens* (no-lens threshold): `tests/band_shed_base_frames.json` and
  `tests/band_shed_app_frames.json` (17 band/chain-map lines each),
  `tests/milestone_row_present_base.json` (22 presentation rows in 6 frames, 6 hint rows, 6
  deck SHA-256 hashes) — counts and hashes in `examples.json` `goldens`.
- *The open board's reports folder*: `Path(LensBoard.path).parent / "reports"` — `LensBoard.path`
  is the open board's own path (I-T3-1, R-E1-8), so this is always the open board's folder,
  never beside a synthetic file (`lens-never-written.json`) and never in another board's
  folder (`present_name` unchanged: `present-<slug>-<date>.html`, `present-<date>.html` in
  view 3).
- *Notices (exact):* `No project to present.` (the shipped refusal of `R`,
  `app.py:3582`).
- *Presentation curation refusal message (exact)*: `<Verb> works on one board — esc leaves the
  lens first.` — `<Verb>` is `Hide` for `space`, `Show all` for `a`, `Hidden list` for `u` and
  `Presentation order` for `K`/`J`/`shift+↑`/`shift+↓`, shown with markup off and title the
  lens title (`# <tag>` or `every board`); a presentation opened on a lens is read-only
  curation, so nothing writes `show_in_present` or `present_rank` there (R-E5-3, LLR-5635.5).

TODAY for every threshold is Thursday 2026-12-17 (`examples.json` `today`).

## 2. Source user stories

- **US-5603.** As the owner, I filter the kanban or the gantt by one tag and see that tag's
  projects from every board, each marked with its board, so that related work on separate
  boards is seen in one view. I can still open any task on its own board in one key.
- **US-5604.** As the owner, I present (`R`) what the tag shows and export it to HTML, so that
  I can present related work from several boards together.

## 3. High-level requirements

### HLR-5631 — every kanban presentation and grouping names the project's board
- **Traceability:** US-5603 · COMMISSION incT4 · I-T3-1, I-T4-1 · prototype `_band_facts`,
  `_kanban_matrix`, `_kanban_lanes`.
- **Statement:** The system shall mark each project of a lens's kanban with its board in every
  presentation and grouping — each grouped project band opening with its board's chip (the
  board's name cut to 14 cells and right-stripped, in bold ink on the board's colour, before
  the shipped band facts), each matrix project row and each lanes project lane label beginning
  with a one-cell `▌` board mark, and every card of a priority/horizon grouping carrying a
  `▌` board mark at the start of its first row — keeping each band rule exactly the panel
  width at 196, 194, 118 and 80 columns and keeping the high band's shipped rule without a
  board chip.
- **Validation:** `test` — `views.render_kanban` at layer 0 on the lens board in grouped,
  matrix and lanes presentations and project/priority/horizon groupings; the pilot in
  AT-5631.
- **Numeric pass threshold:** all LLR-5631.n thresholds.
- **Acceptance test(s):** AT-5631.
- **Negative control:** omit the board chip fact from `_band_facts` → the band line starts
  `▐ Portal Acme` instead of ` Desarrollo  ▐ Portal Acme`: TC-6031 RED.

### HLR-5632 — the gantt marks each project's board
- **Traceability:** US-5603 · COMMISSION incT4 · I-T3-1, I-T4-1 · prototype
  `_gantt_group_label`.
- **Statement:** The system shall place a `▌` in each project's board colour before its gantt
  span-row label and draw the shipped label in the label column's remaining cells, keeping
  its facts and shed order.
- **Validation:** `test` — `views.render_gantt` at layer 0; the pilot in AT-5632.
- **Numeric pass threshold:** all LLR-5632.n thresholds.
- **Acceptance test(s):** AT-5632.
- **Negative control:** omit the marker → the span row starts `▾ Portal Acme` instead of
  `▌▾ Portal Acme`: TC-6036 RED.

### HLR-5633 — the presentation's project labels mark their boards
- **Traceability:** US-5604 · COMMISSION incT4 · I-T3-1, I-T4-1 · prototype `_all_label`.
- **Statement:** The system shall place a `▌` in each project's board colour before its
  presentation view 3 project label and draw the shipped label in one fewer cell, keeping its
  facts and shed order.
- **Validation:** `test` — `views.render_present_all` at layer 0; the pilot in AT-5633.
- **Numeric pass threshold:** all LLR-5633.n thresholds.
- **Acceptance test(s):** AT-5633.
- **Negative control:** omit the marker → the label starts `⟦ ■ Portal Acme` instead of
  `▌⟦ ■ Portal Acme`: TC-6038 RED.

### HLR-5634 — the lens chip where a board chip sits
- **Traceability:** US-5603, US-5604 · COMMISSION incT4 · HLR-2203, HLR-2402, HLR-2408 ·
  prototype `board_chip` / `board_chip_text`.
- **Statement:** The system shall draw the lens's tag chip — `# <tag>` (or `every board`)
  followed by `<B> boards · <P> projects` — where the open board's chip sits in the kanban
  and gantt head rows (the only main-screen views a lens can be in; any `board_chip` /
  `board_chip_text` caller handed the lens label renders the same chip) and the
  presentation's key line, keeping the shipped width rules and the shipped too-narrow title
  fallback, and never in the presentation's frame or export.
- **Validation:** `test` — `views.header`, `views.board_chip`, `views.board_chip_text` and
  `PresentScreen._hint` at layer 0; the pilot in AT-5634.
- **Numeric pass threshold:** all LLR-5634.n thresholds.
- **Acceptance test(s):** AT-5634.
- **Negative control:** draw the open board's name chip (`Desarrollo`) instead of the tag
  chip → the head row starts ` Desarrollo ` instead of ` # acme `: TC-6040 RED.

### HLR-5635 — `R` presents the lens in every view
- **Traceability:** US-5604 · COMMISSION incT4 · HLR-1001.2, HLR-2103, I-T3-2.
- **Statement:** The system shall open the presentation on the lens when `R` is pressed
  while a lens is open, presenting the selected task's project of the lens in views 1/2 and
  every shown project of the lens in view 3, and in that presentation refuse its curation
  keys (`space`, `a`, `u`, `K`/`J`/`shift+↑↓`) with the lens message while the views and `x`
  export still work (R-E5-3).
- **Validation:** `test` — the pilot through keys in AT-5635; the view headers at layer 0.
- **Numeric pass threshold:** all LLR-5635.n thresholds.
- **Acceptance test(s):** AT-5635.
- **Negative control:** present the open board's single project instead of the lens in view
  3 → the header reads `1 project` and one label is drawn: TC-6043 RED.

### HLR-5636 — the lens's HTML deck names each project's board
- **Traceability:** US-5604 · COMMISSION incT4 · HLR-4501, HLR-4502, LLR-3106.1, I-T3-1,
  I-T4-1.
- **Statement:** The system shall write the lens's presentation deck as one board lane per
  origin board of the lens's projects in scope — read through `lens.origin` only — to the open
  board's reports folder, naming each project's board on its slide, its overview heading and
  its cover row, holding only the lens's shown projects and tasks, and escaping every
  board-derived string.
- **Validation:** `test` — `views.present_deck_boards` → `report_html.extract` →
  `report_deck.render` at layer 0; the pilot through `x` in AT-5636.
- **Numeric pass threshold:** all LLR-5636.n thresholds.
- **Acceptance test(s):** AT-5636.
- **Negative control:** give the deck one lane named for the open board → all three project
  slides name `Desarrollo` and the cover lists one board: TC-6047 RED.

### HLR-5637 — one origin seat, and no-lens goldens unchanged
- **Traceability:** US-5603, US-5604 · COMMISSION incT4 · I-T4-1 · HLR-4501 · shipped
  goldens.
- **Statement:** The system shall read a lens row's board name, colour and identity only
  through `lens.origin(lens_board, item)`, leaving every shipped golden band, gantt and
  presentation frame, hint and deck byte-identical to its recorded values while no lens is
  open.
- **Validation:** `test` — the shipped golden files; the layer-0 renders on the fixtures in
  AT-5637.
- **Numeric pass threshold:** all LLR-5637.n thresholds.
- **Acceptance test(s):** AT-5637.
- **Negative control:** draw a board chip or marker for every board holding more than one
  project (ignoring `origin`'s `None`) → the shipped golden band/gantt/presentation frames
  change: TC-6054 RED.

### HLR-5638 — hostile and wide text on every lens mark
- **Traceability:** US-5603, US-5604 · COMMISSION "Hostile input" · S1
  (`tests/test_markup_census.py`), LLR-3106.1, HLR-2203's literal-painting clause.
- **Statement:** The system shall paint every board, project and tag string on a lens mark
  literally and escaped where it enters markup or HTML, measure its width in cells with
  `views.vis`, strip control characters by the load rule, flatten any tab or newline in a
  board name to a single space before drawing, and draw an unknown board colour in violet.
- **Validation:** `test` — layer-0 renders of a hostile board; the deck bytes; AT-5638.
- **Numeric pass threshold:** all LLR-5638.n thresholds.
- **Acceptance test(s):** AT-5638.
- **Negative control:** pass the board name raw into the band chip markup (no `_literal` /
  `escape`) → `[bold]` in the project name is parsed as a style and the plain text differs:
  TC-6055 RED.

### HLR-5639 — the keys that present, export and open the milestone classes reach the app
- **Traceability:** US-5604 · COMMISSION "Windows first" · I-T3-2 · keymap `PRESENT_KEYS` ·
  R-E3-3 (moved from incT3, E3-T3-6; amends the head text of canon HLR-2606/LLR-2606.3).
- **Statement:** The system shall keep `R` bound to `present`, `1`/`2`/`3` to the three
  presentation views with `tab`/`shift+tab` cycling them, and `x` alone to the presentation's
  export — `R`, `1`/`2`/`3` and `x` printable `UnicodeChar`s arriving by name, `tab` a
  `UnicodeChar` `\t`, and `shift+tab` a console key event/VT `CSI Z` where received with the
  digits as its guaranteed fallback — and draw the milestone-class manager's head with
  `% Milestone classes` (the `%` key incT3 binds to `marks_manager`), never `#`.
- **Validation:** `test` — keymap/seat checks and `views.render_marks` at layer 0 and the
  Windows checklist recorded in §5; the pilot in AT-5639.
- **Numeric pass threshold:** all LLR-5639.n thresholds.
- **Acceptance test(s):** AT-5639.
- **Negative control:** bind `present` to lowercase `r` only → pressing `R` delivers key `R`
  on Windows and no screen opens: TC-6059 RED. Leave the manager's head as `# Milestone
  classes` → `render_marks` opens with `#`: TC-6063 RED.

## 4. Low-level requirements

### 4.1 The kanban band of a lens (HLR-5631)

- **LLR-5631.1 — State.** While a lens is shown in the kanban, the system shall open the rule
  of each project band with ` <name> ` — the board name flattened to one line and fitted to
  14 cells — in bold `#0d1117` on the board's colour (`board_hex`, violet for an unknown
  colour) and one space in `mut` before the shipped `▐ <project>` facts.
  - Threshold: at 196 columns the three band lines equal `examples.json` `kanban["196"].bands`
    after right-stripping (3/3), the first reading ` Desarrollo  ▐ Portal Acme  4 open · 1 high
    ↑ · ends Jan 6 · no due …`; the three chip styles equal `band_chip_styles` (3/3); 6/6.
  - *NC:* omit the chip fact → the band starts `▐ Portal Acme`, not ` Desarrollo  ▐ …`: RED.
    (TC-6031)
- **LLR-5631.2 — State.** While a board name drawn in a lens kanban chip is wider than 14
  cells, the system shall cut it to 14 cells with `…` as its last cell on a glyph boundary
  measured by `views.vis`, the chip's name field being the padded 14-cell name
  right-stripped.
  - Threshold: `examples.json` `board_chip_cut` (4/4): `Desarrollo` (10 cells) → `Desarrollo`
    (fact 12 cells); `Plataforma de operaciones del equipo` (36) → `Plataforma de…` (14, fact
    16); `開発チーム東京本社` (18) → `開発チーム東 …` (14, fact 16); `A😀B` (4) → `A😀B` (fact
    6).
  - *NC:* measure with `len()` instead of `views.vis` → `開発チーム東京本社` is not cut (16
    cells) and `A😀B` counts 5 cells: RED. (TC-6032)
- **LLR-5631.3 — State.** While a lens is shown in the kanban at 196, 194, 118 or 80 columns,
  the system shall draw every project band rule exactly that many cells wide with the chip,
  the shipped facts, `┼` separators and `─` tail.
  - Threshold: all 12 band lines equal `examples.json` `kanban[<width>].bands` (12/12) and
    their plain lengths equal `kanban[<width>].band_plain_lengths` (12/12, each the panel
    width); e.g. at 80 the first is ` Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends
    Jan 6 · no due ────┼───────` (80 cells).
  - *NC:* drop the chip's trailing space fact → every band line is one cell short or its
    facts shift: RED. (TC-6033)
- **LLR-5631.4 — State.** While a lens band's whole rule with its chip does not fit the panel
  width, the system shall keep the board chip first and let the shipped facts drop in their
  shipped order before the chip, keeping the line exactly the panel width.
  - Threshold: `examples.json` `kanban_long` at 196, 194, 118 and 80 (4/4): at 118 the finish
    fact is drawn (` Plataforma de…  ▐ Portal Acme — migración completa de la plataforma  1
    open · ends Dec 27 · no due ─┼────────────────`), at 80 it is dropped whole before the
    bare facts (` …  1 open ───`, 80 cells).
  - *NC:* clip from the left or drop the chip when the rule overflows → the 80-cell line
    loses ` Plataforma de… ` and differs: RED. (TC-6034)
- **LLR-5631.5 — State.** While a lens is shown in the kanban, the system shall keep the high
  band's rule without a board chip, exactly as shipped.
  - Threshold: `examples.json` `kanban[<width>].high_band` at 196, 194, 118 and 80 (4/4),
    e.g. at 80: `── high  2 open · 2 projects ──────────┼─────────────────┼──────────────┼───────`.
  - *NC:* prepend a board chip to the high band → the line differs from the JSON: RED.
    (TC-6035)
- **LLR-5631.6 — State.** While a lens is shown in the kanban's matrix presentation, the system
  shall begin each project row with `▌` in that project's origin board colour (`board_hex`,
  violet for an unknown colour), not bold, before the shipped `▐ ` and project name, fitting
  the name to `label_w - 3` cells so the row keeps its width.
  - Threshold: `examples.json` `kanban_modes.matrix[<width>].rows` at 196, 194, 118 and 80
    equal the three project rows after right-stripping (12/12, e.g. at 196 `▌▐ Portal Acme│ …`,
    `▌▐ Contrato A…│ …`, `▌▐ Soporte Ac…│ …`), and the marker colours equal
    `kanban_modes.matrix[<width>].marker_hex` (`#38bdf8`, `#a3e635`, `#a78bfa`, 12/12); 24/24.
  - *NC:* omit the board mark → the matrix row starts `▐ Portal Acme`: RED. (TC-6064)
- **LLR-5631.7 — State.** While a lens is shown in the kanban's lanes presentation with
  grouping `project`, the system shall begin each project lane label with `▌` in that
  project's origin board colour (`board_hex`, violet for an unknown colour), not bold, before
  the shipped `▐ ` and upper-case project name, fitting the name to `label_w - 3` cells so the
  label keeps its 18-cell width.
  - Threshold: `examples.json` `kanban_modes.lanes[<width>].rows` at 196, 194, 118 and 80
    equal the three lane label rows after right-stripping (12/12, e.g. at 196
    `▌▐ PORTAL ACME    │ …`, `▌▐ CONTRATO ACME  │ …`, `▌▐ SOPORTE ACME   │ …`), and the marker
    colours equal `kanban_modes.lanes[<width>].marker_hex` (`#38bdf8`, `#a3e635`, `#a78bfa`,
    12/12); 24/24.
  - *NC:* omit the board mark → the lane label starts `▐ PORTAL ACME`: RED. (TC-6065)
- **LLR-5631.8 — State.** While a lens is shown in the kanban with grouping `priority` or
  `horizon` (in the grouped or lanes presentation), the system shall begin every card's first
  row with `▌` in the card's project's origin board colour (`board_hex`, violet for an
  unknown colour), not bold, spending one content cell (`wc - 1`) and leaving the group band
  or lane label unchanged.
  - Threshold: `examples.json` `kanban_modes.priority` and `kanban_modes.horizon` at 196,
    194, 118 and 80: the grouped and lanes `marked_cards` counts equal the examples (16/16,
    e.g. priority at 196 is 10 in grouped and 11 in lanes), `all_marked` is true (16/16), the
    marker colours equal `gantt["196"].marker_hex` (16/16), and the 196 samples equal
    `kanban_modes.<mode>["196"].sample` and `kanban_modes.<mode>["196-lanes"].sample` (4/4);
    36/36.
  - *NC:* omit the card mark → `marked_cards` is 0 and the sample differs: RED. (TC-6066)

### 4.2 The gantt project label (HLR-5632)

- **LLR-5632.1 — State.** While a lens is shown in the gantt, the system shall begin each
  project's span-row label with `▌` in that project's board colour (`board_hex`, violet for an
  unknown colour) immediately before the shipped `▾`/`▸` glyph, not bold and one cell wide.
  - Threshold: `examples.json` `gantt[<width>].labels` at 196, 118 and 80 (9/9), e.g. at 196
    `▌▾ Portal Acme             ✓1`, `▌▾ Contrato Acme`, `▌▾ Soporte Acme`; the marker colours
    equal `gantt["196"].marker_hex` (`#38bdf8`, `#a3e635`, `#a78bfa`) (3/3); 12/12.
  - *NC:* draw the marker in the project's own colour (`p.color`) → Portal's marker is
    `#60a5fa`, not `#38bdf8`: RED. (TC-6036)
- **LLR-5632.2 — State.** While a lens is shown in the gantt, the system shall draw the
  shipped project label in the label column's cells after the marker (`label_w - 1`),
  keeping the shipped facts and their shed order.
  - Threshold: `examples.json` `gantt_long` at 196, 118 and 80 (3/3): `▌▾ Portal Acme —
    migración c…` at 196 and 118 (label 30), `▌▾ Portal Acme — m…` at 80 (label 20); and the
    fixture labels at 80 (`gantt["80"].labels`, 3/3) lose `✓1` (`▌▾ Portal Acme`); 6/6.
  - *NC:* run the shipped label in the full `label_w` cells after the marker → the long name
    keeps one more cell and the 80-column label differs: RED. (TC-6037)

### 4.3 The presentation view 3 project label (HLR-5633)

- **LLR-5633.1 — State.** While a lens is presented in view 3 (`all`), the system shall begin
  each project's header label with `▌` in the project's board colour (`board_hex`, violet for
  an unknown colour) immediately before the cursor caret (`⟦`/`▾`/`▸`) and the `■` chip.
  - Threshold: `examples.json` `present_labels[<width>].labels` at 196, 194, 118 and 80
    (12/12), e.g. at 196 `▌⟦ ■ Portal Acme       4 open`, `▌▾ ■ Contrato Acme     3 open`,
    `▌▾ ■ Soporte Acme      3 open`; the marker colours equal `gantt["196"].marker_hex`
    (3/3); 15/15.
  - *NC:* omit the marker or paint it in the project colour → the 196 label starts `⟦ ■
    Portal Acme` or the style is `#60a5fa`: RED. (TC-6038)
- **LLR-5633.2 — State.** While a lens is presented in view 3, the system shall lay the
  shipped project label out in one fewer cell (`label_w - 1`) after the marker, keeping its
  facts and shed order — the due word first, then the open count, the late count kept
  longest.
  - Threshold: `examples.json` `present_label_shed`: without the marker the 30-cell label
    reads `⟦ ■ Acme Web 1 open ▲1 no due`, with the marker (29 cells) it reads
    `▌⟦ ■ Acme Web       1 open ▲1` (the due word shed); the long labels
    `present_labels["long-118"].label` and `present_labels["long-80"].label` equal
    `▌⟦ ■ Portal Acme —…`; 4/4.
  - *NC:* do not spend the marker's cell (run `_all_label` with the full `label_w`) → the
    with-marker label still carries `no due`: RED. (TC-6039)

### 4.4 The lens chip in the head row and the key line (HLR-5634)

- **LLR-5634.1 — State.** While a lens is open, the system shall draw the lens chip where the
  open board's chip sits, from `Board.label == ("<word> · <B> boards · <P> projects", "lens")`:
  ` <word> ` in bold `#0d1117` on `#2dd4bf` with `<word>` = `# <tag>` or `every board` drawn
  whole (within incT1's 24-character tag bound; the tag word is not cut to 24 cells, and
  `"lens"` never enters the board-colour lookup), followed by ` <B> boards · <P> projects `
  in `#8b98a5`.
  - Threshold: `examples.json` `head.acme` and `head.every` (6/6): markup
    `board_chip_markup`, plain `board_chip_plain` (` # acme  3 boards · 3 projects  ` and
    ` every board  3 boards · 10 projects  `) and `chip_text_plain` (` # acme  3 boards · 3
    projects ` and ` every board  3 boards · 10 projects `), with cells 31 and 37
    (`chip_text_cells`) and counts `lens_counts` (3 boards/3 projects, 3 boards/10 projects);
    `lens_label_tuple.acme` = `["# acme · 3 boards · 3 projects", "lens"]` and
    `lens_label_tuple.every` = `["every board · 3 boards · 10 projects", "lens"]`,
    `marker_is_board_colour` false (3/3); 9/9.
  - *NC:* draw the open board's name chip instead → the head begins ` Desarrollo `: RED.
    (TC-6040)
- **LLR-5634.2 — State.** While a lens is open, the system shall open every kanban and gantt
  head row — the only main-screen views a lens can be in — with the lens chip in place of the
  board chip, keeping the shipped width rules and the too-narrow fallback (the title, chip
  included, cut in bright literal); any `board_chip`/`board_chip_text` caller handed the lens
  label draws the same chip.
  - Threshold: the kanban and gantt head lines at 196, 118 and 80 for `# acme` and
    `every board` equal `examples.json` `head.<key>.kanban_head_<w>` and
    `head.<key>.gantt_head_<w>` (12/12), e.g. ` # acme  3 boards · 3 projects  KANBAN · grouped
    … 11 tasks` and ` # acme  3 boards · 3 projects  ◆ GANTT … nothing past due`; the
    20-column fallback equals `head.fallback.plain` (` # acme  3 boards ·…`) (1/1); 13/13.
  - *NC:* draw the lens chip in the kanban head only, leaving the gantt head on the board
    chip → the gantt head begins ` Desarrollo `: RED. (TC-6041)
  - *NC:* keep the lens when switching to setup → setup's head shows the lens chip instead of
    the open board's name (incT3 leaves the lens first): RED.
- **LLR-5634.3 — State.** While a lens is open, the system shall open the presentation's key
  line with the lens chip and fit the keys to the remaining cells.
  - Threshold: `examples.json` `present_hint` at 196, 118 and 80 for both chips (6/6), e.g.
    at 118 ` # acme  3 boards · 3 projects 1 gantt 2 split 3 all ⇥ · ←→ · ␣ hide · a all · x
    export · esc  ? keys`; the truncated chip at 36 columns equals `chip_cut_36` (2/2); 8/8.
  - *NC:* drop the chip from the key line → the hint does not start with the chip: RED.
    (TC-6042)
- **LLR-5634.4 — State.** While a lens is open, the system shall draw no lens chip in the
  presentation's frame or its exported files.
  - Threshold: `examples.json` `present_frame_no_chip` is false for both chips (2/2), and the
    118×30 frame headers in `present_labels` carry no `# acme` / `every board`; 2/2.
  - *NC:* paint the lens chip in the frame too → the frame holds `# acme` or `every board`:
    RED. (TC-6062)

### 4.5 `R` presents the lens (HLR-5635)

- **LLR-5635.1 — Event.** When `R` is pressed while a lens is open in the kanban or the
  gantt, the system shall open the presentation on the lens in its first view (`gantt`).
  - Threshold: at 118×30 the view 1 header equals `examples.json`
    `present_headers.gantt` (`◆ PRESENT · Portal Acme  gantt … 4 open · 1 done`) and the
    view 3 header equals `present_headers.all` (`◆ PRESENT · 3 projects  all … 10 open ·
    nothing past due`); 2/2.
  - *NC:* open the presentation on the open board alone → view 3 reads `1 project`: RED.
    (TC-6043)
- **LLR-5635.2 — State.** While a lens is presented in view 1 or view 2, the system shall
  present the selected task's project of the lens (else the focused project, else the lens's
  first visible project) and name it in the header as shipped; views 1/2's shipped header and
  span row carry no board mark. A foreign board's project and task are selected by their
  lens ids (`<entry id>:<original id>`, I-T3-1).
  - Threshold: `examples.json` `present_headers.gantt` and `present_headers.split` (2/2),
    `present_project_id` = `p-portal` and `present_project_id_foreign` = `com:c-acme` (2/2),
    and the header of a foreign-board selection (`com:c-acme`/`com:t-renov`) equals
    `present_headers.foreign_gantt` (`◆ PRESENT · Contrato Acme  gantt … 3 open · 0 done`)
    (1/1); 5/5.
  - *NC:* resolve the project from the open board's first project instead of the lens
    selection → a `Contrato Acme` selection presents `Portal Acme`: RED. (TC-6044)
- **LLR-5635.3 — State.** While a lens is presented in view 3 (`all`), the system shall
  present every shown project of the lens in presentation order and count them in the header.
  - Threshold: `examples.json` `present_headers.all` and `present_headers.projects_in_all` =
    3 (2/2); the three project labels at 118 equal `present_labels["118"].labels` (3/3);
    5/5.
  - *NC:* present only the open board's project in view 3 → header reads `1 project` and one
    `■` label is drawn: RED. (TC-6045)
- **LLR-5635.4 — If a lens has no visible project, then the system shall show
  `No project to present.` and open no presentation.**
  - Threshold: a lens board with no visible project, `R` → one notice with exactly
    `No project to present.`, title `Present`, `markup=False`, and no `PresentScreen` pushed;
    `examples.json` `empty_present.present_project_id` is `None` (2/2).
  - *NC:* push an empty presentation frame instead of refusing → a `PresentScreen` is on the
    stack: RED. (TC-6046)
- **LLR-5635.5 — State.** While a lens is presented in any view, the system shall refuse
  presentation curation on any row — hide (`space`) with `Hide works on one board — esc leaves
  the lens first.`, show all (`a`) with `Show all works on one board — esc leaves the lens
  first.`, the hidden picker (`u`) with `Hidden list works on one board — esc leaves the lens
  first.`, and reorder (`K`/`J`/`shift+↑`/`shift+↓`) with `Presentation order works on one
  board — esc leaves the lens first.` (markup off, title `# <tag>` or `every board`) — opening
  no hidden picker, changing no `show_in_present` or `present_rank`, writing no file and
  keeping the presentation; the three views, view cycling and `x` export still work (R-E5-3).
  - Threshold: `acme` lens open, `R`: in views 1/2 `space`, `a` and `u` each show their exact
    message (title `# acme`, markup off) with no hidden picker pushed; in view 3 the same
    three plus `K`, `J`, `shift+up` and `shift+down` show theirs; after every press the lens
    project ids/`show_in_present`/`present_rank` and task ids/`show_in_present`, the snapshot
    of all three board files is unchanged and `PresentScreen` stays; `1`/`2`/`3`/`tab`/
    `shift+tab` switch views and `x` writes `present-2026-12-17.html` equal to
    `deck.sha256_view3`; 17/17. (TC-6067)
  - *NC:* let `space` hide the own task `t-sso` and save through `LensBoard` → the flag
    changes and DEV's file changes: RED.

### 4.6 The lens's HTML deck (HLR-5636)

- **LLR-5636.1 — Event.** When `x` is pressed while a lens is presented in any view, the
  system shall write the HTML deck to the open board's reports folder — `Path(LensBoard.path)
  .parent / "reports"`, the open board's own folder (I-T3-1, R-E1-8); never beside a synthetic
  file and never in another board's folder — under the shipped name
  — `present-<project slug>-<date>.html` in views 1/2, `present-<date>.html` in view 3 — with
  one lane per origin board of the lens's projects in scope, in the lens's presentation order
  (`present_order(lens)`, the order view 3 draws; first appearance of each origin board),
  read through `lens.origin`.
  - Threshold: `examples.json` `present_headers.file_view12` =
    `present-portal-acme-2026-12-17.html` and `file_view3` = `present-2026-12-17.html`
    (2/2); `deck.lanes` = `dev/Desarrollo/sky`, `com/Comercial/lime`,
    `ops/Operación/violet` in that order (3/3); `deck.reports_folder_relative` = `dev/reports`,
    `reports_folder_is_open_board` true, `reports_folder_beside_synthetic` false,
    `reports_folder_in_other_board` false (4/4); 9/9.
  - *NC:* build one lane named for the open board (`Desarrollo`) → `deck.lanes` has one
    entry and every slide names `Desarrollo`: RED. (TC-6047)
  - *NC:* write beside a synthetic `lens-never-written.json` or in another board's folder →
    `reports_folder_beside_synthetic` or `reports_folder_in_other_board` is true: RED.
    (TC-6047)
- **LLR-5636.2 — State.** While a lens's deck is written, the system shall name each project's
  board as the first field of its project slide's sub line (`<board> · open <N> …`).
  - Threshold: `examples.json` `deck.slides` (3/3): `Portal Acme` → `Desarrollo`, `Contrato
    Acme` → `Comercial`, `Soporte Acme` → `Operación`, each `sub` line exact (e.g.
    `Desarrollo · open 4 · done 1 · high 1 · 0 overdue · due no date · momentum: unaged`).
  - *NC:* write the open board's name on every slide → the second slide's sub line starts
    `Desarrollo ·`: RED. (TC-6048)
- **LLR-5636.3 — State.** While a lens's deck is written, the system shall group the overview
  under each origin board's heading and list one cover-table row per origin board.
  - Threshold: `examples.json` `deck.overview_boards` and `deck.cover_rows` both equal
    `["Desarrollo", "Comercial", "Operación"]` (6/6).
  - *NC:* place every project under the open board's heading and one cover row → both lists
    hold one name: RED. (TC-6049)
- **LLR-5636.4 — State.** While a lens is presented in view 1 or view 2, the system shall
  export a deck holding only the presented project and only its origin board's lane.
  - Threshold: `examples.json` `deck.view1_lanes` = one lane `dev/Desarrollo` (1/1) and
    `deck.view1_slide_boards` = `["Desarrollo"]` (1/1); the deck holds one project slide
    (1/1); 3/3.
  - *NC:* export every lens project and board in views 1/2 → three slides and three lanes:
    RED. (TC-6050)
- **LLR-5636.5 — State.** While a lens's deck is written, the system shall hold only the
  lens's shown projects and their shown tasks, never another project of an origin board
  outside the lens.
  - Threshold: the documented deck's slide names are exactly `Portal Acme`, `Contrato Acme`,
    `Soporte Acme` (3/3); `examples.json` `deck.excluded_projects_absent` is true (no `App
    móvil`, `Propuesta Globex` or `Guardias` in the page) (3/3); 6/6.
  - *NC:* fill each origin lane with every project of that board → the page holds `App
    móvil`, `Propuesta Globex` and `Guardias`: RED. (TC-6051)
- **LLR-5636.6 — If a board name, tag, project name or task title in a lens's deck carries
  HTML or markup metacharacters, then the system shall escape every board-derived string
  with the report's HTML escape so no raw tag or unescaped quote reaches the deck's HTML or
  SVG.**
  - Threshold: `examples.json` `hostile` — with board `<script>&"x"` and project `Portal
    [bold]Acme[/bold]\` the page has `deck_raw_script` false, `deck_escaped_board` true
    (`&lt;script&gt;&amp;&quot;x&quot;`) and `deck_escaped_project` true (3/3); no
    unescaped board text in the cover, overview or slide text; 3/3.
  - *NC:* write the board name raw into the slide sub line → `<script>&` appears unescaped:
    RED. (TC-6052)

### 4.7 Origin only, and the no-lens goldens (HLR-5637)

- **LLR-5637.1 — Ubiquitous.** The system shall determine a lens row's board name, colour,
  identity and whether a board mark is drawn only through `lens.origin(lens_board, item)`
  (imported from `lens`; the parameter named `lens_board` so it never shadows the module),
  with `views` the only module that knows board chips or origins; the project seats and the
  deck lanes call `lens.origin(lens_board, project)` and never invent an origin from an id
  prefix (a task's origin is read only if incT3 returns it).
  - Threshold: `examples.json` `origin_probe`: 3 lens projects and 11 lens tasks have an
    origin, a project outside a lens has none, the three boards are `dev`, `com`, `ops` and
    the names map to `Desarrollo`, `Comercial`, `Operación` (5/5); `views` calls `origin` at
    every mark seat (AST check: `_band_facts`, `_gantt_group_label`, `_all_label`,
    `_kanban_matrix`, `_kanban_lanes`, `_kanban_cell`/`_kanban_grouped`, `present_deck_boards`;
    I-T4-1) (1/1); 6/6.
  - *NC:* draw the open board's origin for every row instead of calling `origin` → the
    `Comercial` band reads `Desarrollo`: RED. (TC-6053)
- **LLR-5637.2 — State.** While no lens is open, the system shall leave every shipped golden
  band, gantt and presentation frame, hint and deck byte-identical to the shipped goldens.
  - Threshold: `examples.json` `goldens`: 17 band lines in
    `tests/band_shed_base_frames.json`, 17 in `tests/band_shed_app_frames.json`, 22
    presentation rows, 6 hint rows and 6 deck SHA-256 hashes in
    `tests/milestone_row_present_base.json` all unchanged (68/68), against the recorded file
    SHA-256 values.
  - *NC:* draw a board chip or `▌` whenever a board has more than one project (ignoring that
    `origin` is `None`) → the golden band, gantt and presentation frames differ: RED.
    (TC-6054)

### 4.8 Hostile and wide text (HLR-5638)

- **LLR-5638.1 — If a board name, project name or tag drawn by a lens mark contains
  rich-markup brackets, a trailing backslash, a tab or a newline, then the system shall
  flatten tab/newline runs in a board name to one space and paint the text literally on one
  line after measuring and cutting its plain text.**
  - Threshold: `examples.json` `hostile` (7/7): the band line, gantt label, head line and
    chip plain equal the recorded strings (the band chip reads `<script>&"x"`, the gantt
    label `▌▾ Portal [bold]Acme[/bold]\`, the head ` [red]acme[/red]  1 board · 1 project
    …`); `band_chip_literal`, `gantt_project_literal` and `head_tag_literal` are true (3/3);
    and both `whitespace_board_name` cases (`A\nB\tC` and `Desarrollo\ncomercial`) render on
    one line with `band_one_line`, `head_one_line`, `non_lens_head_one_line` and
    `chip_one_line` true (8/8); 15/15.
  - *NC:* pass the project name raw into the gantt label markup (no `escape`/`_literal`) →
    `[bold]` styles the text and the plain label differs or raises: RED. (TC-6055)
  - *NC:* pass a board name with newline or tab unflattened into the band chip or head chip →
    the line breaks in the middle: RED.
- **LLR-5638.2 — State.** While a lens mark cuts or pads a board name, project name or tag,
  the system shall measure it in cells with `views.vis`, counting an East-Asian or emoji
  glyph as two cells.
  - Threshold: `examples.json` `board_chip_cut` (4/4) exact vis/fitted/fact cells, including
    `開発チーム東京本社` vis 18 → `開発チーム東 …` 14 cells (fact 16) and `A😀B` vis 4 (fact 6).
  - *NC:* use `len()` → the East-Asian name is not cut and the emoji chip is counted five
    cells: RED. (TC-6056)
- **LLR-5638.3 — If a board file, registry entry or tag carries a control character, then the
  system shall remove every C0/C1 control byte other than tab and newline by the load rule
  (`models.strip_controls` / `boards.clean_name`), and flatten any tab or newline in a board
  name to one space before it can reach any chip, row, mark or export.**
  - Threshold: `examples.json` `control_example`: the file name `\x07Portal` loads as `Portal`
    (`stripped_by_load` true) and the registry name `\x07Board` cleans to `Board` (2/2); and
    `whitespace_board_name` flattens `A\nB\tC` → `A B C` and `Desarrollo\ncomercial` →
    `Desarrollo comercial` with one-line chip and band rows (4/4); 6/6.
  - *NC:* skip the load cleaning → the chip/export would carry the BEL byte: RED. (TC-6057)
  - *NC:* skip the flattening of tab/newline → the band rule or head renders as more than one
    row: RED.
- **LLR-5638.4 — If a board's colour is not a known project colour, then the system shall
  draw its chip and `▌` marker in violet (`#a78bfa`), using the `chip-violet` palette key so
  no untrusted colour string is looked up in `views.HEX`.**
  - Threshold: `examples.json` `board_hex_unknown` equals `board_hex_unknown_fallback` =
    `#a78bfa` (1/1); the chip style is `bold #0d1117 on #a78bfa` (1/1); `unknown_colour_band`
    for `not-a-colour` and the hostile colour `not-a-colour] [bold red` equals its recorded
    band line with tone `chip-violet` and chip style `bold #0d1117 on #a78bfa` (4/4); 6/6.
  - *NC:* index `HEX[colour]` directly → an unknown colour raises `KeyError` or paints the
    wrong hue: RED. (TC-6058)

### 4.9 Keys on Windows Terminal (HLR-5639)

- **LLR-5639.1 — State.** While the main screen is in a lens, the system shall keep `R`
  bound to `present` and reachable on Windows Terminal as Textual 8.2.8's Windows driver
  delivers it, with the palette from `?` then `?` as its fallback.
  - Threshold: `examples.json` `keys.present` = `R` (1/1); the binding `R` normalises to `R`
    and the Windows path delivers `R` (see §5) (1/1); the HelpModal → palette path lists
    `Present` and runs `action_present` (1/1); 3/3.
  - *NC:* bind `present` to lowercase `r` only → pressing `R` on Windows delivers key `R` and
    nothing opens: RED. (TC-6059)
- **LLR-5639.2 — State.** While the presentation is open, the system shall keep `1`, `2` and
  `3` bound to the three views and `tab` / `shift+tab` bound to cycling them as the fallback
  key.
  - Threshold: `examples.json` `keys.present_views` = `1 2 3`; `keys.present_bindings`
    contains `1`, `2`, `3`, `tab`, `shift+tab` (5/5); 6/6.
  - *NC:* remove `tab` and `shift+tab` from `PRESENT_KEYS` → tab cycles no view: RED.
    (TC-6060)
- **LLR-5639.3 — State.** While the presentation is open, the system shall bind `x` alone to
  the presentation's export, reachable on Windows Terminal as a printable `x` key.
  - Threshold: `examples.json` `keys.export` = `x`; `keys.present_bindings` binds `x` to
    `export` and no other key list to `export` (2/2); 3/3.
  - *NC:* move the export to `ctrl+x` only → pressing `x` does nothing: RED. (TC-6061)
- **LLR-5639.4 — State.** While the milestone-class manager is drawn, the system shall render
  its head row as `% Milestone classes  · every board · marks.json` — the opening token
  `% Milestone classes` in bold accent, the rest in dim — never `# Milestone classes`.
  (Moved from incT3, E3-T3-6; amends the head text of canon LLR-2606.3 under HLR-2606.)
  - Threshold: `examples.json` `marks_head[<width>]` at 196, 118 and 80 equals
    `views.render_marks(directory, 0, <width>, 8)`'s first row after right-stripping (3/3);
    the head starts `% Milestone classes` and holds no `# Milestone classes` (3/3); 6/6.
  - *NC:* leave the hard-coded `# Milestone classes` → the first row starts `#`: RED.
    (TC-6063)

## 5. Keys used, Windows Terminal delivery and fallbacks

Windows first (COMMISSION); Textual 8.2.8 in `/home/javierg/github/taskboard/.venv`.
Evidence from the venv's Textual source:

- `textual/drivers/windows_driver.py:90-106` starts `win32.EventMonitor`; on Windows Textual
  does **not** read raw VT input. `textual/drivers/win32.py:268-289` reads each
  `KEY_EVENT_RECORD` on `bKeyDown`, takes `key_event.uChar.UnicodeChar` (the UTF-16 character
  Windows Terminal produces, already shifted: Shift+R is `U+0052` `R`), and feeds it to
  `XTermParser.feed` (line 289).
- `textual/_xterm_parser.py:449-461` maps a single alphanumeric character to a key named by
  the character itself (`name = sequence`), preserving case; `events.Key("R", "R")`,
  `events.Key("x", "x")`, `events.Key("1", "1")` are produced. The `shift+<lower>`
  conversion at lines 463-465 runs only in the `alt=True` branch, never for a plain letter.
- `textual/keys.py:341-356` (`_character_to_key`) returns alphanumeric characters unchanged,
  and `textual/binding.py:155-156` normalises a one-letter binding key through it, so
  `Key("R", …)` binds key `R`, not `r`; the same holds for `x` and the digits
  (`textual/app.py:4005-4008` is `_normalize_keymap`, which only maps keymap key names).
- `tab` is a `UnicodeChar` `\t` (`_xterm_parser` maps it to key `tab`); `shift+tab` is a
  console key event / VT `CSI Z` where received, and the digits `1`/`2`/`3` are the guaranteed
  fallback (R-E1-12).

| key | action (seat) | reaches app on Windows Terminal? | evidence | fallback |
|---|---|---|---|---|
| `R` (Shift+R) | `present` — `keymap.KEYMAP` `Key("R", "R", "present", …)` (`keymap.py:154`) | yes | `win32.py:268-289` `UnicodeChar` `R` → `_xterm_parser.py:449-461` key `R`; binding normalised to `R` (`keys.py:341-356`, `binding.py`) | `?` (HelpModal) then `?` (CommandPalette, `modals.py:3559-3569`) lists `Present` and runs `action_present`; `R Present` is pinned in the `?` help (`global_keys`) |
| `1`, `2`, `3` | `view(0)`, `view(1)`, `view(2)` — `keymap.PRESENT_KEYS` (`keymap.py:242-246`; `1`/`2`/`3` at `:243`) | yes | same Windows path; digits are alphanumeric `UnicodeChar`s, key `1`/`2`/`3` | `tab` / `shift+tab` — `cycle(1)` / `cycle(-1)` on `PresentScreen` (`keymap.PRESENT_KEYS`, `present_bindings`) |
| `tab`, `shift+tab` | `cycle(1)`, `cycle(-1)` — `PresentScreen` priority bindings | `tab`: yes (UnicodeChar `\t` → `tab` in `_xterm_parser`/`xterm` keys); `shift+tab`: yes on Windows console (`Shift+Tab` is a key event, VT sequence `CSI Z` parsed by `XTermParser` as `shift+tab` if received; the `1`/`2`/`3` digits are the guaranteed fallback) | Windows driver feeds `UnicodeChar`/console key events to `XTermParser`; digits cover the same views | `1`/`2`/`3` |
| `x` | `export` — `keymap.PRESENT_KEYS` (`keymap.py:259`) | yes | same Windows path: printable `UnicodeChar` `x` → key `x`; bound as `x` | none (no alternate key exports; the same key is the only binding, as shipped) |

## 6. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over the prototype's three-board
fixture saved in `tmp_path` (boards Desarrollo `sky`, Comercial `lime`, Operación `violet`;
projects with `tags` in `extra`, as `prototypes/tags/common.py`), the calendar frozen on
2026-12-17, pressing the keys a terminal delivers; `tests/conftest.py` already points
`Path.home()` at a temporary folder. `#` (incT3) composes the lens: `acme` → the three
projects (Portal Acme, Contrato Acme, Soporte Acme), `every board` → the ten projects.

- **AT-5631 — the kanban band of a lens.** Compose `# acme`, view `4`; at 196×62, 194×29,
  118×30 and 80×24 the three band lines equal `examples.json` `kanban[<w>].bands` after
  right-stripping, each the panel width; the high band equals `high_band`; with a long board
  and project name (`Plataforma de…`), the 80-column band equals `kanban_long["80"]`; tab to
  the matrix and lanes presentations and cycle `g` to `priority`/`horizon` grouped and lanes:
  the matrix and project-lane rows equal `kanban_modes.matrix`/`lanes[<w>].rows`, and every
  card in the priority/horizon groupings carries its `▌` board mark with the recorded
  `marked_cards` counts and samples.
  - Covers HLR-5631, LLR-5631.1, LLR-5631.2, LLR-5631.3, LLR-5631.4, LLR-5631.5,
    LLR-5631.6, LLR-5631.7, LLR-5631.8.
- **AT-5632 — the gantt's board marks.** Compose `# acme`, view `3`; at 196, 118 and 80 the
  three span labels equal `gantt[<w>].labels`, each `▌` painted in `marker_hex`; the long
  name labels equal `gantt_long`.
  - Covers HLR-5632, LLR-5632.1, LLR-5632.2.
- **AT-5633 — the presentation view 3 board marks.** Compose `# acme`, `R`, `3`; at
  196×62, 194×29, 118×30 and 80×24 the three project header labels equal
  `present_labels[<w>].labels`; the shed boundary reads `present_label_shed.with_marker`
  (without the marker it would keep `no due`).
  - Covers HLR-5633, LLR-5633.1, LLR-5633.2.
- **AT-5634 — the lens chip in the head row and the key line.** With `# acme` and with
  `every board`: the kanban and gantt head rows equal `head.<key>.kanban_head_<w>` and
  `head.<key>.gantt_head_<w>` at 196, 118, 80; any `board_chip`/`board_chip_text` caller
  handed the lens label draws the same chip; switching to setup leaves the lens first
  (incT3) and setup draws the open board's own head, not the lens chip; at 20 columns the
  fallback equals `head.fallback.plain`; `R`'s key line starts with
  `present_hint.<key>["196"]` and equals the 118/80 rows; the frame carries no tag
  (`present_frame_no_chip`).
  - Covers HLR-5634, LLR-5634.1, LLR-5634.2, LLR-5634.3, LLR-5634.4.
- **AT-5635 — `R` presents the lens.** Compose `# acme` with `Login con SSO` selected; `R` →
  view 1 header `present_headers.gantt`; `2` → `present_headers.split`; `3` →
  `present_headers.all` with the three labels; select `com:t-renov` and `R` → header
  `present_headers.foreign_gantt`; a lens with no visible project and `R` → the notice
  `No project to present.` and no presentation; in the lens presentation `space`/`a`/`u`
  and (view 3) `K`/`J`/`shift+↑↓` refuse with the exact lens messages and change/write
  nothing while the views and `x` export still work.
  - Covers HLR-5635, LLR-5635.1–.5.
- **AT-5636 — `x` exports the lens deck naming each board.** Compose `# acme`, `R`, `3`, `x`
  → `reports/present-2026-12-17.html` exists with boards `Desarrollo`, `Comercial`,
  `Operación` as `deck.lanes`, each slide's sub line and overview heading/cover row naming
  its board (`deck.slides`, `overview_boards`, `cover_rows`), and no project outside the lens
  (`deck.excluded_projects_absent`); `R` then `x` in view 1 writes
  `present-portal-acme-2026-12-17.html` with only the `Desarrollo` lane; with hostile board
  and project strings (`hostile.board`, `hostile.project`) the deck holds no raw `<script>&`
  and the escaped board name (`hostile.*`).
  - Covers HLR-5636, LLR-5636.1, LLR-5636.2, LLR-5636.3, LLR-5636.4, LLR-5636.5,
    LLR-5636.6.
- **AT-5637 — no lens, every golden frame unchanged.** With no lens open, the shipped golden
  files' 17 + 17 band/chain-map lines, 22 presentation rows, 6 hints and 6 deck hashes equal
  the recorded values (`goldens`, 68/68); on the lens board, `lens.origin` returns the three
  origins (`origin_probe`) and none for a project outside a lens.
  - Covers HLR-5637, LLR-5637.1, LLR-5637.2.
- **AT-5638 — hostile and wide text.** With a board named `<script>&"x"`, a project
  `Portal [bold]Acme[/bold]\` and tag `[red]acme[/red]`: the band, gantt label and head equal
  `hostile.band`, `hostile.gantt_label`, `hostile.head` and paint the text literally; the
  East-Asian/emoji cuts equal `board_chip_cut`; a board file holding `\x07Portal` loads as
  `Portal` (`control_example`); a board named `A\nB\tC` or `Desarrollo\ncomercial` renders on
  one line (`whitespace_board_name`); boards with colour `not-a-colour` and a hostile colour
  string draw their chips/markers in `#a78bfa` (`unknown_colour_band`).
  - Covers HLR-5638, LLR-5638.1, LLR-5638.2, LLR-5638.3, LLR-5638.4.
- **AT-5639 — keys on Windows Terminal.** In a lens, `R` opens the presentation (`keys.present`
  = `R`), `1`/`2`/`3` pick the views and `tab`/`shift+tab` cycle them, and `x` alone writes
  the deck; `views.render_marks` opens with `% Milestone classes` at 196, 118 and 80
  (`marks_head`); the Windows checklist records the evidence of §5 and the palette fallback
  (`?`, `?`, choose `Present`).
  - Covers HLR-5639, LLR-5639.1, LLR-5639.2, LLR-5639.3, LLR-5639.4.

## 7. Slice of functions to change (verified at file:line on this tree)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | views.py | `board_chip(label)` (`709`) | lens label (`label[1] == "lens"`): `[b #0d1117 on #2dd4bf] <word> [/][#8b98a5] <rest> [/] ` with `<word>` escaped (`# <tag>` / `every board`); non-lens: flatten the board name with `_board_name` before the shipped 24-cell fit | LLR-5634.1, LLR-5634.2, LLR-5638.1, LLR-5638.3 |
| 2 | views.py | `board_chip_text(label)` (`719`) | lens label: `Text(" <word> ", style="bold #0d1117 on #2dd4bf")` + `Text(" <rest> ", style=HEX["mut"])`; non-lens: flatten the board name with `_board_name` before the shipped fit | LLR-5634.1, LLR-5634.3, LLR-5638.1, LLR-5638.3 |
| 3 | views.py | `_origin_mark(origin)` (new, beside `_gantt_group_label` `3547`) | new: `▌` in `board_hex(origin.board_colour)` (violet fallback), not bold | LLR-5632.1, LLR-5633.1, LLR-5631.6–.8, LLR-5638.4 |
| 4 | views.py | `_gantt_group_label(g, label_w, paged=False, *, lens_board=None)` (`3547`) | accept the lens board (parameter `lens_board`, never shadowing the `lens` module), prefix `_origin_mark(origin(board, g.project))` only when `g.project is not None` and `origin` is not None, run the shipped label in `label_w - 1` cells | LLR-5632.1, LLR-5632.2, LLR-5637.1 |
| 5 | views.py | `_gantt_frame` span-row call (`3831`, `span_row`) | pass the board/lens into `_gantt_group_label` | LLR-5632.1, LLR-5632.2 |
| 6 | views.py | `_band_facts(band, today, board, finish="")` (`5978`) | for a project band whose `origin(board, band.project)` is not None, prepend `(f" {fit(_board_name(origin.board_name), 14).rstrip()} ", tone, True)` and `(" ", "mut")`, `tone = "chip-violet"` unless `origin.board_colour` is in `PROJECT_COLORS`; high band and Inbox unchanged | LLR-5631.1–.5, LLR-5637.1, LLR-5638.1, LLR-5638.2, LLR-5638.3, LLR-5638.4 |
| 7 | views.py | `_all_label(p, ts, g, on, caret, *, lens_board=None)` (`8015`) | accept the lens board/origin, prefix `_origin_mark(origin)` when present, call the shipped label with `g._replace(label_w=g.label_w - 1)` | LLR-5633.1, LLR-5633.2, LLR-5637.1 |
| 8 | views.py | `_all_head_row` (`8050`) | pass the board/lens to `_all_label` | LLR-5633.1, LLR-5633.2 |
| 9 | views.py | `present_deck_boards(lane, project_id)` (`7927`) | while `origin(board, p)` is not None for a lens's projects: return one `(board_id, board_name, board_colour, proxy)` lane per origin board in `present_order` first-appearance order, each proxy holding only the scope's projects and their shown tasks (existing proxy task-copy rules); non-lens path unchanged | LLR-5636.1–.5, LLR-5637.1 |
| 10 | app.py | `PresentScreen.action_export` (`653`, key build `661-670`) | derive the view 1/2 `project` key from the returned lane's own id (the origin lane), `f"{lane_id if lane_id is not None else '#0'}:{project.id}"`, matching `report_html.extract`'s `f"{bkey}:{p.id}"` even when `p.id` is the prefixed copy id (`com:com:c-acme`), so a lens project on another board exports; `folder` stays `Path(self._board.path).parent / "reports"` — with `LensBoard.path` the open board's path (I-T3-1, R-E1-8) it is the open board's folder (LLR-5636.1); view 3 unchanged | LLR-5636.1, LLR-5636.2, LLR-5636.4 |
| 11 | views.py | `_board_name(name)` (new, near `fit` `98`) | new: flatten runs of space/tab/newline/CR in a board name to one space and strip | LLR-5638.1, LLR-5638.3 |
| 12 | views.py | `HEX` (`45`) | add `lens-chip` = `#0d1117 on #2dd4bf` and `chip-<colour>` = `#0d1117 on board_hex(<colour>)` for every colour of `PROJECT_COLORS` (violet included), all without `bold`; callers add `b`/`bold` | LLR-5631.1, LLR-5634.1, LLR-5638.4 |
| 13 | views.py | `_kanban_matrix` (`6338`) | in a lens, begin each project row with `_origin_mark(origin)` before `▐ `, fit the name to `label_w - 3` cells | LLR-5631.6, LLR-5637.1, LLR-5638.4 |
| 14 | views.py | `_kanban_lanes` (`6420`) | in a lens: with group `project`, begin each project lane label with `_origin_mark(origin)` before `▐ `, fit the upper-case name to `label_w - 3`; with group `priority`/`horizon`, pass the per-card board mark to `card_cell` | LLR-5631.7, LLR-5631.8, LLR-5637.1, LLR-5638.4 |
| 15 | views.py | `_kanban_grouped` (`6128`) | in a lens with group `priority`/`horizon`, pass the per-card board mark flag to `_kanban_cell` for the high band and every band | LLR-5631.8 |
| 16 | views.py | `_kanban_cell` (`5930`) | accept the lens/per-card mark flag and pass it to `kanban_card` | LLR-5631.8 |
| 17 | views.py | `kanban_card` (`5878`) | in a priority/horizon lens card, prefix `_origin_mark(origin)` to row 1 (and a space to row 2), laying the card out in `wc - 1` cells | LLR-5631.8, LLR-5637.1, LLR-5638.4 |
| 18 | views.py | `card_cell` (`408`) | accept an optional board mark and prefix it to the card, laying the card out in `wc - 1` cells | LLR-5631.8, LLR-5637.1, LLR-5638.4 |
| 19 | views.py | `render_marks` (`2746`, head at `2773`) | change the head text from `# Milestone classes` to `% Milestone classes` (R-E3-3, moved from incT3 E3-T3-6) | LLR-5639.4 |
| 20 | app.py | `PresentScreen._lens_refusal` (new), `action_hide` / `_hide_all` / `action_show_all` / `action_hidden_picker` / `action_reorder` (`542`–`673`) | while the board is a `LensBoard`, refuse presentation curation (`space`/`a`/`u`/`K`/`J`/`shift+↑↓`) with the exact lens message (title the lens title, markup off), opening no picker and writing `show_in_present`/`present_rank` nowhere; outside a lens unchanged (R-E5-3) | LLR-5635.5 |

**Count:** 20 slice units in 2 source files (`views.py`, `app.py`), inside the increment's
budget of 4. `report_deck.py`, `report_html.py` and `report_workspace.py` need **no** change:
`report_html.extract` already takes a list of lanes and keys each board as `<key>:<id>`, and
`report_deck` already escapes every board string with `report._e` (`esc`) and groups the
overview/cover by board; `report_workspace.py` is not on this path. `origin` is read only in
`views.py` (I-T4-1), imported from `lens` and called as `origin(lens_board, item)`; `app.py`
reads only the lanes `views` returns. No change to `keymap.py` (`R`, `1`/`2`/`3`, `tab`,
`shift+tab`, `x` are already bound), to `modals.py` (uses `board_chip_text`, the updated seat),
to `models.py`, to `boards.py` (the flattening lives in `views.py`), or to `lens.py` (incT3).

`tests/test_markup_census.py` stays unchanged: `views.py` is the declared board-render seat
(markup built with `escape`/`_literal`), and `PresentScreen._paint`'s exempt key
(`self._frame_text()`) is untouched. New code in `views.py` must keep fitting plain text
first, then `escape`/`_literal`; the deck path escapes through `report._e`. Existing
`tests/band_shed_*.json` and `tests/milestone_row_present_base.json` are never re-baselined
(LLR-5637.2).

## 8. Amended or superseded canon requirements

Each existing canon requirement this increment touches, with the reason:

- **HLR-2203 / LLR-2203.1** (*the head row's board chip*, active) — amended: when `Board.label`
  is the lens label (`("…", "lens")`), `board_chip` draws the lens chip (`# <tag>` or `every
  board` plus `<B> boards · <P> projects`) in place of the board's name in the kanban and
  gantt head rows (the only main-screen views a lens can be in, R-E1-5); the placement, width
  rules and too-narrow literal fallback stand. Reason: incT4 HLR-5634 / LLR-5634.1-.2. The
  chip's 24-cell name cut applies to a board name (flattened to one line first,
  LLR-5638.1/.3); the lens tag word is not cut to 24 cells (its `<tag>` is normalised by
  incT1; the header fallback clips the whole title).
- **HLR-2402 / LLR-2402.1** (*the presentation's key line chip*, active) — amended:
  `board_chip_text` returns the lens chip when the label is a lens label; the key line opens
  with it and fits the keys to the remaining cells; the frame and exports still never carry
  it. Reason: incT4 HLR-5634 / LLR-5634.3.
- **HLR-2408 / LLR-2408.1** (*the milestone offer / team identity picker title chip*, active)
  — amended in consequence: those titles call `board_chip_text`, so with a lens open they
  show the lens chip; their wrapping and key line are unchanged. Reason: incT4 HLR-5634.
- **HLR-303 / LLR-303.1** (*the kanban band rule*, active) — amended: in a lens, a project
  band's rule opens with the board chip (` <name> `, flattened to one line and cut to 14
  cells, in bold ink on the board's colour, then one space in `mut`) before the shipped `▐ …`
  facts; the high band's separate rule (`── high …`) and the Inbox band keep no board chip;
  the width/tail/`┼` rules stand. The matrix and lanes presentations and the priority/horizon
  groupings carry the `▌` board mark on their project rows/lane labels/cards (LLR-5631.6-.8).
  Reason: incT4 HLR-5631 / LLR-5631.1-.8.
- **LLR-101.11** (*the gantt's group span label*, active; with **HLR-102**/LLR-101.3's facts
  unchanged) — amended: in a lens, the span label begins with `▌` in the board's colour
  before `▾`/`▸` and the shipped label runs in `label_w - 1` cells; its facts and shed order
  (`✓n`, `▲n`, `N`) stand. Reason: incT4 HLR-5632 / LLR-5632.1-.2.
- **HLR-2103 / LLR-2103.1** (*presentation view 3's project header row*, active) — amended:
  in a lens, the project header label begins with `▌` in the board's colour before the caret
  and `■`, and the shipped label runs with `label_w - 1`; its facts/shed order (due word
  first, then open count, late kept longest) stand. Its header count (`<n> projects`) and the
  three-view structure stand. Reason: incT4 HLR-5633 / LLR-5633.1-.2.
- **HLR-1001 / LLR-1001.2** (*`R` opens the presentation of the selected task's project*,
  active) — amended: while a lens is open, `R` opens the presentation on the lens — views 1/2
  present the selected task's project of the lens (else focused, else the lens's first
  visible project), view 3 presents every shown project of the lens; `R` still opens on view 1
  (`gantt`), refuses with `No project to present.` when no project is visible, and writes
  nothing. Reason: incT4 HLR-5635 / LLR-5635.1-.5 and the R-E5-3 lens curation refusal.
- **HLR-4501 / LLR-4501.1, LLR-4501.2, LLR-4501.7** (*`x` writes the presentation deck*,
  active) — LLR-4501.1/.2 (file names and location) stand; LLR-4501.7 ("the deck `x` writes
  shall hold the presented board as its only board") is amended: in a lens, the deck holds one
  board lane per origin board of the lens's projects in scope (their own registry id, name
  and colour), still all inside the open board's `reports/` folder; in views 1/2 only the
  presented project's origin board lane is held. Reason: incT4 HLR-5636 / LLR-5636.1-.4.
- **LLR-4501.3, LLR-4501.4** (*byte-identical to `H`'s deck*, active) — amended: the
  byte-identity clauses hold only while **no lens is open**; in a lens the deck adds the origin
  board lanes and board names (HLR-5636), so it is not byte-identical to `H`'s single-board
  deck. Reason: incT4 HLR-5636.
- **HLR-4654 / LLR-4654.1** (*`x` writes the same deck as at base*, active) — amended:
  byte-identity to base holds while **no lens is open**; a lens's deck is incT4's new output.
  Reason: incT4 HLR-5636.
- **HLR-4502 / LLR-4502.1-.5** (*the deck holds nothing the presentation does not draw*,
  active) — confirmed and tightened for lenses by LLR-5636.5: each origin lane holds only the
  lens's shown projects/tasks, never the origin board's other projects; the existing clauses
  (hidden tasks/projects, archived, hidden-class milestones, legend) stand unchanged.
- **HLR-3106.1 / LLR-3106.1** (*HTML escaping*, active; `tests/test_markup_census.py`) —
  unchanged, reaffirmed by LLR-5636.6: board names, tag text, project/task titles from a lens
  reach the deck only through `report._e`; no lens text reaches a Textual markup sink (the
  views seat escapes with `_literal`/`escape` and fits plain text first; LLR-5638.1-.2).
- **HLR-2606 / LLR-2606.3** (*the marks manager's frame*, active) — amended: `render_marks`'s
  head text is `% Milestone classes` (not `# Milestone classes`), naming the `%` key that
  incT3 binds to `marks_manager`; the rest of the frame stands. Moved from incT3 (E3-T3-6,
  R-E3-3) to incT4 because incT4 owns `views.py`. Reason: incT4 HLR-5639 / LLR-5639.4.
- **HLR-2607 / HLR-2608** (*legend strip and hidden classes in presentation and export*,
  active) — unchanged; the lens board carries the open board's marks/people and the same
  `present_tasks_m` path, so the deck's legend and hidden-class rules are unaffected.
- **No amendment needed:** HLR-2204/LLR-2204.1 (home), HLR-2201/2202 (registry), HLR-2404
  (superseded by HLR-4504), HLR-4504 (HTML only), HLR-3101/LLR-3101.3 (`extract` takes the
  lane list unchanged), HLR-3105/LLR-3105.1 (deck slides read the extract dict; multiple
  boards already supported), `tests/test_present_html_export.py`'s single-board cases
  (LLR-4501.7's test remains valid when no lens is open).

## 9. Counts

9 HLR (5631..5639), 37 LLR, 9 AT (5631..5639), 37 TC (6031..6067); 2 source files
(`views.py`, `app.py`), 20 slice units. 46 requirements in total. The E1
rulings R-E1-7, R-E1-10 and R-E1-11 amend thresholds and wording only; the E3 corrections
add four LLRs (LLR-5631.6–.8, LLR-5639.4) and four TCs (TC-6063–TC-6066), and R-E3-3 moves
the `%` head requirement from incT3 (E3-T3-6; canon LLR-2606.3) to LLR-5639.4. The E5
ruling R-E5-3 adds LLR-5635.5 / TC-6067 and slice unit 20.

## 10. Questions for the conductor

None. All eight draft questions are closed by `00-e1-rulings.md`: R-E1-7 (Q1, the lens label
tuple), R-E1-11 (Q1 and Q5, the reports folder through `LensBoard.path`) and R-E1-10 (Q2,
Q3, Q4, Q6, Q7, Q8 accepted as proposed). Their answers are applied above; no new question
stands open.
