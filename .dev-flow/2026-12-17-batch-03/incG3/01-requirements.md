# Requirements — taskboard — incG3, the gantt with stages and the log band, variant A (batch 2026-12-17-batch-03)

Commission: `.dev-flow/2026-12-17-batch-03/COMMISSION.md` (incG3, US-5703). Interfaces:
`.dev-flow/2026-12-17-batch-03/interfaces.md` (I-G1-1, I-G2-1, I-G2-2, I-G3-1). Prototype:
`prototypes/stages/BRIEF.md`, `round.html`, `v_a_log.py`, `common.py`, and the captures of
`prototypes/stages/shots/v_a_log/` (`project-196x62`, `project-194x29`, `roadblock-196x62`,
`strip-196x62`, `logged-196x62`, `resolve-196x62`, `lens-196x62`, `lens-194x29`, `all-196x62`,
`all-194x29`, `retro-196x62`, `retro-194x29`, `notice-196x62`); verdict
`prototypes/stages/verdict-2026-12-17.json` (variant A, the log under the gantt, follow-up in the
view, the whole stage red while a roadblock is open, a roadblock without an owner accepted as
«sin responsable»).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5703, HLR-5721..5729, LLR-5721.n..5729.n, AT-5721..5729, TC-6381..6419.
> - Base: `b4c8f4b` (batch 6's tree with batch 5's `taskboard/` read-only in `ref-batch5/`; the
>   product merges both before this increment is built). Slice line numbers verified on this tree.
> - Every computed value — width, column, axis date and scale, fold level, row count, cut, header
>   count, roadblock line, LOG glyph run, AHEAD piece, THREAD line, retro fact — is read from
>   `incG3/examples/examples.json`, produced by `incG3/examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root under a throwaway
>   `HOME`; it imports the throwaway prototype `prototypes/stages/common.py` and `v_a_log.py`,
>   which build the fixture in a temporary `HOME` and freeze today to 2026-12-17). None is typed
>   by hand.
> - TODAY for every threshold is Thursday 2026-12-17 (`examples.json` `today`).

## 1. Scope

**In:**
- The gantt view (`3`) with stages when the scope holds at least one staged project: each
  project's span row, its stage rows (`┣━┫`) and the tasks under each stage, on a fitted axis
  with the shipped two-row ruler (`gantt_columns`, `gantt_axis`, `gantt_month_row`,
  `gantt_day_row`).
- The stage colour rule: rose while any roadblock is open, grey when done, the project's hue
  otherwise, and an amber dashed overrun (`┅` / `┫`) past a stage's planned end when it closed
  after it; the state glyph and chip.
- The LOG band on the same axis: one row per stage (single-project scope) or per project
  (multi-project scope), the entry marks (note, task, resolved roadblock life), and one lane per
  open roadblock (its life and silence).
- The OPEN ROADBLOCKS list: owner or `sin responsable`, open since and age, next follow-up or
  `NO FOLLOW-UP · <N>d` in reverse rose with the missed date, last note and stakeholders; the
  header count and the `all followed up` / `N without follow-up` suffix.
- The AHEAD line: next follow-ups, stage starts and ends, the project's main milestone, from
  today forward, fitted to the width.
- The THREAD of the selected roadblock (else the most urgent), on viewports at least 45 rows
  tall: opened, follow-ups, follow-up due / silence, next or resolution, stakeholders with
  email.
- The scope: the open board, the batch-5 lens (`#`, tag or `* every board`, board identity read
  through `lens.origin`), or one focused project (`F`), in the app's view state.
- A finished project in scope: a one-line finished row in a multi-project scope; the read-back
  (RETRO facts, resolved roadblock rows, and the chronological log at 45 rows or more) when it
  is the only project in scope.
- The fold rules at 196×62, 194×29, 118×30 and 80×24 (the five gantt fold levels, the lower
  half, the pinned legend, the exact-width frame).
- Selection of the drawn rows (project, stage, task, open roadblock), arrow keys `↑`/`↓` and
  `k`/`j`, and its hand-off to incG2's `E` strip through the app's view state.
- Markup safety and hostile stored stage/entry data.
- A board whose scope holds no staged project renders exactly as today (byte-identical), a
  requirement (LLR-5721.4).

**Not in (commission, brief):**
- Storing stages and their editor in the project form (incG1), task stage assignment (incG1).
- The `E` entry line, its cues and blanks, kinds, owner and follow-up, «sin responsable» as an
  entry outcome, stakeholders `+handle`, the people directory's `email` field, follow-up and
  resolve on a selected roadblock, undo (incG2). incG3 draws what incG2 stores and reads its
  selection target; it adds no entry UI and no strip kind.
- The "no follow-up" notice at start (`app.py`'s start notice), the `R` presentation's show/hide
  entries keys and its HTML export (incG4).
- The Plan view (`p`, PLAN-A A9/A10), templates, batch 9's metrics and every-action log.
- A stage select in the task editor (R-E1-2: it goes to the backlog).
- The kanban's stages, the report HTML, team sync, the mouse.
- Anything under `taskboard/models.py`, `taskboard/entries.py`, `taskboard/modals.py`,
  `taskboard/people.py` — the stage and entry shapes, the strip and the people directory are
  incG1/incG2's; this increment reads I-G1-1 and I-G2-1 only and adds only the two `<`/`>`
  stage-move rows to `keymap.py` (R-E1-2).
- The `?` help legend (`legend_entries`) for the stage gantt: the stage gantt's pinned one-line
  legend is required (LLR-5728.2); the `?` modal stays as shipped here (recorded in §10).

**Definitions.**
- *TODAY*: the day the view renders, 2026-12-17 for every example and threshold unless a row
  names another; `today_wmd` is `Thu Dec 17` (`examples.json`).
- *Frame*: the gantt view's rendered body. Its width is the terminal width; its height is the
  terminal rows minus the 3 docked rows (ribbon/status line, one blank row, key bar): 196×62 →
  196×59, 194×29 → 194×26, 118×30 → 118×27, 80×24 → 80×21 (`examples.json` `sizes`). Every
  frame line is exactly the width in cells and never wraps.
- *Columns*: `views.gantt_columns(width)` — (label, chip, field) cells: 30/7/157 at 196,
  30/7/155 at 194, 30/7/79 at 118, 20/6/52 at 80 (`examples.json` `columns`). A row is
  `label + gutter(1) + field + (space + chip)` exactly width cells; the task/project/stage label
  lives in `label`, the due/end chip in `chip`, the axis cells in `field`.
- *`<md d>`*: the locale-free three-letter month and the day without a leading zero (`Dec 9`,
  `Nov 6`); *`<wmd d>`*: three-letter weekday, space, `<md d>` (`Wed Dec 9`, `Fri Dec 18`),
  both from the shipped `views.GRID_MONTHS`/`_md` rules, never `strftime("%b")`.
- *Staged project*: a project whose `models.project_stages(project)` (I-G1-1) is non-empty.
- *Stage order*: a project's stages (`models.project_stages(project)`, I-G1-1) in ascending
  `start` date; a stage whose `start` is absent or unparsable sorts after the dated ones, ties
  keeping `project_stages` order.
- *Display state of a stage*: `blocked` when `entries.stage_blocked(project, stage.id, today)`
  is true; else `done` when `stage.state == "done"` (I-G1-1); else `upcoming` when its start
  parses and is after TODAY; else `late` when its end parses and is before TODAY; else
  `on track`. A stage's *plan end* is `stage.end`; its *closed* date is `stage.closed` (I-G1-1).
- *Stage glyphs and tones*: `done` ✓ in `done` (`#3f9c6d`); `blocked` and `late` ▲ in `over`
  (`#f43f5e`); `upcoming` ○ in `dim` (`#5b6675`); `on track` ● in the project's hue. Stage bar
  `━`/`┣`/`┫` tone: `over` while `blocked`, `reached` (`#7a828c`) when `done`, the project's
  hue otherwise; the overrun run `┅` and its closing `┫` are `soon` (`#fbbf24`). Stage name
  tone: `reached` when done, the project's hue otherwise, bold when blocked or on track.
  `examples.json` `stage_info`, `hex`.
- *Palette*: `views.HEX` as shipped (`over` `#f43f5e`, `reached` `#7a828c`, `soon` `#fbbf24`,
  `done` `#3f9c6d`, `mut` `#8b98a5`, `dim` `#5b6675`, `ink` `#e6edf3`, `bright` `#e6edf7`,
  `accent` `#2dd4bf`, `hd` `#c9d4e0`; `examples.json` `hex`).
- *Owner text*: `@<handle>` when the roadblock has an owner; `sin responsable` (exact, no
  guillemets) when `owner` is None. *Owner display*: the directory person's name followed by a
  space and the email in angle brackets — `María Torres <maria.torres@estudio.mx>` — when an
  email is held, the name alone when no email, `@<handle>` when the handle is not in the
  directory, `sin responsable` when None (`examples.json` `roadblock_fields.*.owner_display`).
- *Stakeholder line*: `+ <name> · <role> · <email>`, each part the directory's, omitting any
  empty part and its separator (`examples.json` `threads.*.*.sel_none` holds
  `+ Jorge López · Proveedor · PagosYa · jlopez@pagosya.mx` and `+ Laura Méndez · Product
  owner · Acme · laura.mendez@acme.com`).
- *Roadblock entry*: an open roadblock's `id`, `stage`, `text` and `stakeholders` are read from
  its `entry` (`Roadblock.entry`, I-G2-1); its follow-up and resolution entries are the project's
  entries whose `parent` is that id. The five derived fields (`opened`, `last_note`, `next`,
  `owner`, `silent_days`) stay on `Roadblock`.
- *Follow-up words* of an open roadblock (I-G2-1 `Roadblock`): when `silent_days` is not None:
  `NO FOLLOW-UP · <N>d` in bold reverse on `#f43f5e`, followed by ` was <md next>` in `over`
  (`<N>` = `silent_days`; the visible plain text is ` NO FOLLOW-UP · 2d  was Dec 15`); otherwise
  `next <wmd next>` (`mut`) when `next` is after TODAY, `follow-up today` (`soon`) when `next`
  is TODAY, `no follow-up date` (`soon`) when `next` is None, `followed · no next date` (`soon`)
  when `next` is before TODAY with nothing written since the date (`examples.json`
  `roadblock_fields.*.state/words/human`).
- *Goal*: the project's last non-archived milestone task in board task order (`examples.json`
  `axes.*.goal_cells`: `p-portal`'s goal due Fri Jan 15 sits at cell 122 of the 157-cell field
  at 196 and 194, 61 at 118, 30 at 80).
- *Finished project*: a project with at least one unarchived task, every unarchived task done
  (`board.is_done`), and no open roadblock (`entries.open_roadblocks(project, today)` empty).
  Its *finish date* is its latest stage end (plan end, or a stage's closed date when later).
- *Scope*: the projects the stage gantt draws, in composition order (the open board first, then
  the registry order; each board's own project order): the open board's unarchived staged
  projects when no lens and no focus; the batch-5 lens board's staged projects when a lens is
  on (the lens's own composition order); one project when `F` focuses a staged project; `* every
  board` is batch 5's lens with no tag. In a multi-project scope active projects are the
  non-finished ones and finished projects collapse to one line; in a single-project scope the
  one project is active even when finished (the read-back).
- *Origin*: `lens.origin(lens_board, project)` (I-T3-1) — board id, board name, board colour,
  own flag. The *board mark* is one cell `▌` in the origin board's colour before a project
  label: present when the scope is a lens (tag or every board) or the project's board is not
  the open board; absent for the open board's own projects outside a lens and for a focused
  project (`examples.json` `rows.lens_acme.*`, `rows.all.*` start `▌▾`, `rows.project.*` start
  `▾`).
- *Stage task order*: a stage's unarchived tasks in its project, ordered by (milestone last,
  start date or `date.max`, due date or `date.max`), stable in board order. A task whose
  `models.task_stage(project, task)` (I-G1-1, R-E1-3) is None or names no stage of its project is in no stage.
- *Fold levels* for the gantt body: 0 every task row; 1 no done stage's task rows (a done
  stage shows ` <N>▸`, N its task count); 2 only the selected stage's task rows (or, with no
  stage selected, the blocked stages' task rows; every other stage shows ` <N>▸`); 3 no task
  rows at all; 4 no done stage rows either (the project row counts them ` ✓<N>`).
- *Section rules*: a rule `── <title> <subtitle> ───…── <right> ──` filling the width with `─`
  in `frame`, title bold `bright`, subtitle and right `mut`/`dim`; the exact plain rules are in
  `examples.json` (`logs.*.rule`, `roadblocks.*.rule`, `retro.rule`).
- *Legend*: the pinned last row of the frame, fitted to the width with `…` as its last cell
  when cut: the fixture's width-196 plain legend is `examples.json` `legend_raw`; its 118 and
  80 cuts are `examples.json` `legend.118`, `legend.80`.
- *Retro facts*: `examples.json` `retro.facts` — `<N> roadblocks · <H> days blocked in total`
  (`H` the sum of held days of resolved roadblocks), `longest: «<text>» · <Nd> · @<owner>` when
  any roadblock, one line per stage closed after its plan
  `<name> ended <md closed>, <lat> days after its plan (<md plan end>)`, and each entry whose
  text starts (case-folded) with `lección`/`leccion` in `accent`.
- *AHEAD events*: open roadblocks with a next follow-up on or after TODAY
  (`<wmd next> ◇ follow-up «<text>» <owner text>`), non-done stages' future starts
  (`<wmd start> ┣ <name> starts`) and ends on or after TODAY
  (`<wmd end> ┫ <name> ends`, ` · blocked` appended when blocked), and every active project's
  goal due on or after TODAY (`<wmd due> ◆ <goal title> · <project name>`); dates in `accent`.
- *THREAD lines*: part header `<wmd date>` in an 11-cell column, three leading spaces, glyph,
  space, words (`opened · owner <owner display>`, follow-up `• <text>`, silent `◇ follow-up
  was due · nothing written since · <N> days` in `over`, resolved `✓ <text>` in `done`, next
  `◇ next follow-up` in `ink`), and stakeholder lines indented 15 cells with `+ ` in `accent`.
- *Roadblock order*: open roadblocks ordered silent first by descending `silent_days`, then the
  followed ones by ascending days from TODAY to their next follow-up (nearest follow-up first);
  ties keep entry order.
- *Selection key*: the app's selected row in the stage gantt, one of `("project", board id,
  project id)`, `("stage", board id, project id, stage id)`, `("task", board id, task id)` or
  `("entry", board id, project id, entry id)`; its plain visible meaning is the row drawn in
  reverse video.

## 2. Source user story

- **US-5703.** As the owner, I read the gantt with its stages and, under it, on the same axis,
  the log, the open roadblocks with their follow-up, and what is ahead, with today as the pivot.
  The scope is one project, a tag (`#`) or every board. I see when problems started and whether
  anyone follows them up.

## 3. High-level requirements

### HLR-5721 — the gantt with stages, and the shipped gantt without stages
- **Traceability:** US-5703 · I-G1-1 · I-G3-1 · prototype `v_a_log.py`.
- **Statement:** When the gantt view is drawn and the scope holds at least one staged project,
  the system shall draw the stage gantt — each project's span row, its stage rows and the tasks
  of each stage on a fitted axis with the shipped ruler — and shall draw the shipped gantt
  byte-identically otherwise.
- **Validation:** `test` — the frame at layer 2 through the pilot at the four sizes;
  `views.gantt_columns`/`gantt_axis` at layer 0; the shipped-gantt snapshot at layer 2.
- **Numeric pass threshold:** all LLR-5721.n thresholds.
- **Acceptance test(s):** AT-5721.
- **Negative control:** draw the stage gantt for a project with no stages (or keep the shipped
  frame for a staged project): the board-without-stages frame differs from the shipped
  `render_gantt` output, or the staged project has no stage row → TC-6384 RED.

### HLR-5722 — the stage colour rule and the overrun
- **Traceability:** US-5703 · I-G1-1 · I-G2-1 (`stage_blocked`) · owner verdict («toda la etapa
  en rojo mientras tenga un bloqueo abierto»).
- **Statement:** When a stage row is drawn, the system shall draw its state from the stage's
  stored state, its dates and its open roadblocks — rose while a roadblock is open, grey when
  done, the project's hue otherwise, and an amber dashed overrun past its planned end when it
  closed after it.
- **Validation:** `test` — layer 0 styles of `_stage_cells` and the pilot's painted frame at
  196×62 and 194×29.
- **Numeric pass threshold:** all LLR-5722.n thresholds.
- **Acceptance test(s):** AT-5722.
- **Negative control:** paint a blocked stage's bar with its project's hue: the stage's `━`
  spans are not `#f43f5e` → TC-6386 RED.

### HLR-5723 — the LOG band on the same axis
- **Traceability:** US-5703 · I-G2-1 · prototype variant A.
- **Statement:** When the stage gantt is drawn, the system shall draw under the gantt, on the
  same axis, the LOG band: one row per stage of a single project (stages with entries) or per
  project of several, an entry mark on each entry's date, and one lane per open roadblock.
- **Validation:** `test` — layer 0 `_log_cells` glyph cells; the painted LOG band at 196×62 and
  194×29.
- **Numeric pass threshold:** all LLR-5723.n thresholds.
- **Acceptance test(s):** AT-5723.
- **Negative control:** omit the open roadblocks' lanes: the silent days (`┄`) are covered or
  absent → TC-6390 RED.

### HLR-5724 — OPEN ROADBLOCKS with owner, age and follow-up
- **Traceability:** US-5703 · I-G2-1 · commission «sin responsable».
- **Statement:** When the stage gantt is drawn for active projects, the system shall list every
  open roadblock below the LOG band with its owner or `sin responsable`, its opening date and
  age, its follow-up state or `NO FOLLOW-UP · <N>d`, and its last note, fitted to the width.
- **Validation:** `test` — the list's plain rows and styles at 196×62, 194×29, 118×30, 80×24;
  an ownerless roadblock.
- **Numeric pass threshold:** all LLR-5724.n thresholds.
- **Acceptance test(s):** AT-5724.
- **Negative control:** skip a roadblock with no owner (or refuse it): the list misses it or
  reads no `sin responsable` → TC-6394 RED.

### HLR-5725 — the AHEAD line
- **Traceability:** US-5703 · brief «hacia dónde vamos … cuándo debe terminar esa fase … o el
  goal principal».
- **Statement:** When the stage gantt is drawn for active projects, the system shall draw one
  AHEAD line listing the dated events from today forward — open roadblocks' next follow-ups,
  non-done stages' starts and ends, and each project's goal — as many pieces as fit the width.
- **Validation:** `test` — the plain AHEAD line at the four widths.
- **Numeric pass threshold:** all LLR-5725.n thresholds.
- **Acceptance test(s):** AT-5725.
- **Negative control:** include a past event (a silent roadblock's missed date) in AHEAD: the
  line holds a date before today → TC-6396 RED.

### HLR-5726 — the THREAD of the selected roadblock
- **Traceability:** US-5703 · I-G2-1 · I-G2-2 (people directory gains email).
- **Statement:** While the frame is at least 45 rows tall, the system shall draw below the OPEN
  ROADBLOCKS list the thread of the selected roadblock — or of the most urgent open roadblock
  when none is selected — with its opening, follow-ups, follow-up due or silence, next date or
  resolution and stakeholders.
- **Validation:** `test` — the plain THREAD lines at 196×62; absent at 194×29.
- **Numeric pass threshold:** all LLR-5726.n thresholds.
- **Acceptance test(s):** AT-5726.
- **Negative control:** drop THREAD at 196×62 (or draw it at 194×29): the 196×62 frame has no
  THREAD rule → TC-6398 RED.

### HLR-5727 — the scope and the finished project
- **Traceability:** US-5703 · I-G3-1 · I-T3-1 (`lens.origin`) · brief «por proyecto o proyectos
  filtrados o por todos».
- **Statement:** When the stage gantt is drawn, the system shall take its scope from the app's
  view state — the open board, the batch-5 lens or one focused project, across every board —
  and shall draw a finished project as a one-line finished row in a multi-project scope or as a
  retro read-back when it is the only project in scope.
- **Validation:** `test` — the pilot with the open board, a tag lens, `* every board`, `F` and a
  finished project focused; layer 0 origin and finished rules.
- **Numeric pass threshold:** all LLR-5727.n thresholds.
- **Acceptance test(s):** AT-5727.
- **Negative control:** ignore the lens and focus and draw only the open board: the `# acme`
  scope misses Soporte Acme → TC-6401 RED.

### HLR-5728 — the folds, the lower half and the frame at four sizes
- **Traceability:** US-5703 · commission «the fold rules at 196x62, 194x29, 118x30, 80x24».
- **Statement:** When the stage gantt is drawn at 196×62, 194×29, 118×30 or 80×24, the system
  shall fold its gantt rows by the five fold levels, fill the frame with the LOG band and the
  lower half, pin the legend on the last row, and keep every frame line exactly the view width.
- **Validation:** `test` — the pilot's painted frame at the four sizes for the fixture scopes;
  the fold chosen and the row counts from `examples.json` `folds`.
- **Numeric pass threshold:** all LLR-5728.n thresholds.
- **Acceptance test(s):** AT-5728.
- **Negative control:** never fold (fold 0 always) or drop sections when the frame overflows: a
  frame line is not the width, or AHEAD is missing at 80×24 for `* every board` → TC-6407,
  TC-6409 RED.

### HLR-5729 — selection, keys and markup safety
- **Traceability:** US-5703 · commission Windows first, hostile input · I-G3-1 · R-E1-2.
- **Statement:** While the stage gantt is shown, the system shall move the selection over its
  drawn rows on `↑`/`↓` and `k`/`j`, move the selected task between its project's stages on
  `<`/`>`, add no other key binding, draw every stored name literally, and never raise on a
  hostile stage or entry.
- **Validation:** `test` — the pilot at the four sizes with brackets and controls in names;
  layer 0 hostile stage/entry values; the key seat at layer 0; the stage moves and their
  refusals at layer 0 and through the app.
- **Numeric pass threshold:** all LLR-5729.n thresholds.
- **Acceptance test(s):** AT-5729.
- **Negative control:** feed a bracketed title through a markup parser, or read a stage with no
  dates without a guard: the bracket text is consumed or the frame raises → TC-6413, TC-6414
  RED.

## 4. Low-level requirements

### 4.1 The stage gantt and its axis (HLR-5721)

- **LLR-5721.1 — Event.** When the gantt view is drawn and the scope holds at least one staged
  project, the system shall draw the stage gantt frame: the head `◆ GANTT · STAGES` (with
  ` (focused: <project name>)` when one project is focused) and the scope chip through the
  shipped header, the right summary `<blocked> blocked stage|stages · <N> open roadblock|roadblocks
  · <S> without follow-up` (each part omitted when its count is 0 except the open count), the
  two-row shipped ruler, the body, the LOG band, the lower half and the pinned legend.
  - Threshold: the fixture's headers equal `examples.json` `headers`: project focus has title
    `◆ GANTT · STAGES (focused: Portal Acme)` and right
    `▲1 blocked stage · 2 open roadblocks · 1 without follow-up`; the open board (Desarrollo)
    has title `◆ GANTT · STAGES` and the same right; `# acme` and `* every board` have
    `▲2 blocked stages · 3 open roadblocks · 2 without follow-up`; the retro scope has right
    `finished · read back`; 5/5; the lens head holds the lens chip text (`# acme · 2 boards · 2
    projects`, `every board · 3 boards · 4 projects`), 2/2.
  - *NC:* always draw `0 blocked stages`/`0 open roadblocks` or omit the focus suffix: the
    header differs from `headers.*.right`/`title` → RED. (TC-6381)
- **LLR-5721.2 — State.** While the stage gantt is drawn, the system shall fit its axis to the
  scope's stages (start to plan end or closed date), its entries' dates, its active projects'
  goals and TODAY with one day's margin either side — capped at 32 days before TODAY when the
  scope holds several projects — choosing the smallest shipped scale whose window holds the
  span, and shall draw the shipped two-row ruler with each active project's goal marked `◆` in
  its project hue at its due cell.
  - Threshold: the fixture's `examples.json` `axes`: project at 196/194 starts 2026-11-15, ends
    2027-01-16, k 0.5, today cell 64, goal cell 122; at 118 k 1, today cell 32, goal cell 61;
    at 80 k 2, today cell 16, goal cell 30; `* every board` at 196 ends 2027-01-30 and starts
    2026-11-15; 5/5 (`axes.project.*`, `axes.all.196`); the ruler's two plain lines at 196 are
    `examples.json` `ruler_project_196`, 2/2.
  - *NC:* fit the axis to the open tasks' due dates (the shipped gantt window) instead of the
    stages and entries: `axes.project.196.start` differs (a stage starting Nov 16 with a
    one-day margin is 2026-11-15, an open-task window without it is later) → RED. (TC-6382)
- **LLR-5721.3 — State.** While the stage gantt is drawn, the system shall draw one span row per
  active project (`▾` in the project hue, the project name bold fitted, ` ▲<B>` in `over` when
  B stages are blocked, ` ✓<D>` in `done` when D done stage rows are folded, the shipped project
  span on the field and the project's due chip or `✓` done), then each stage row under it
  (`<glyph> <name>`, chip `✓` done when done else the stage end `<md>` in `over` for blocked or
  late and `mut` otherwise, ` <N>▸` when its tasks are folded), then its tasks in stage task
  order with the shipped milestone/done/open reach cells and due chips; and shall draw no task
  in no stage and no project without stages.
  - Threshold: the fixture's gantt rows equal `examples.json` `rows`: project 196×62 equals
    `rows.project.196x62` (15 rows: 1 project, 4 stages, 10 tasks; chips `Jan 15`, `Dec 23`,
    `Dec 21`, `Dec 22`, `Dec 23`, `Jan 15`, `Jan 6`, `Jan 8`, `Jan 15`), 194×29 equals
    `rows.project.194x29` (11 rows: done stages `2▸` folded, Integración and Lanzamiento tasks
    drawn), 118×30 equals `rows.project.118x30` (11 rows), 80×24 equals `rows.project.80x24`
    (5 rows, no task rows: stage folds `2▸`, `2▸`, `3▸`, `3▸`), `* every board` 194×29 equals
    `rows.all.194x29` (8 rows, projects `▾ Portal Acme ▲1 ✓2`, `▾ App móvil`, `▾ Soporte Acme
    ▲1 ✓1` with `▌` marks), 5/5; the block of each task's stage matches
    `counts.project` (4 stages, 10 tasks, 7 entries), 3/3.
  - *NC:* draw a task under its project rather than its stage, or draw tasks without stages:
    the rows differ from `rows.project.196x62` → RED. (TC-6383)
- **LLR-5721.4 — If** the scope holds no staged project, **then the system shall draw the
  shipped gantt byte-for-byte as `views.render_gantt` does for the same board, selection,
  archive toggle, focus, search, size and TODAY, and the arrow keys, `F`, `E` and the task
  keys shall behave as shipped.**
  - Threshold: a fixture board with no stages at 196×62 and 118×30: the frame's plain text,
    styles and row map equal the shipped `render_gantt` output byte-for-byte (2/2); the
    stage-gantt legend and sections are absent (1/1); the arrow keys move the shipped task
    selection and `F` cycles the board's visible projects as shipped (2/2); 5/5. Two extra
    guards: a board with stages only in a non-focused project, focused on a stage-less
    project, falls back to the shipped frame (1/1); a scope that becomes staged renders the
    stage frame on the next refresh without restarting the view (1/1). (TC-6384, TC-6415)
  - *NC:* route every gantt through the stage frame: the no-stages board gains a `◆ GANTT ·
    STAGES` head and a LOG band → RED. (TC-6384)

### 4.2 The stage colour rule and the overrun (HLR-5722)

- **LLR-5722.1 — State.** While a stage row is drawn, the system shall draw its glyph and chip
  from its display state: `✓` in `done` and chip `✓` in `done` (done), `▲` in `over` (blocked or
  late), `○` in `dim` (upcoming), `●` in the project hue (on track); chip `<md end>` in `over`
  when blocked or late and `mut` otherwise; the stage name in `reached` when done else the
  project's hue, bold when blocked or on track.
  - Threshold: the fixture's stages equal `examples.json` `stage_info`: Portal Acme `s1`
    Descubrimiento and `s2` Diseño are done (`✓`, `done` `#3f9c6d`, bar tone `reached`
    `#7a828c`), `s3` Integración is blocked (`▲`, `#f43f5e`, bar `#f43f5e`, chip `Dec 23`),
    `s4` Lanzamiento is upcoming (`○`, `#5b6675`, bar `blue` `#60a5fa`, chip `Jan 15`), 4/4;
    App móvil's MVP is on track (`●` in `pink`) and Soporte Acme's Mesa de ayuda is blocked,
    2/2. (TC-6385)
  - *NC:* use `▲` in the project hue for a blocked stage, or colour a done stage's name in its
    project hue: the tone differs from `stage_info.*.tone` → RED. (TC-6385)
- **LLR-5722.2 — State.** While a stage row is drawn, the system shall draw its bar `┣` at its
  start cell, `━` through its plan-end cell and `┫` at its plan end, in `over` while blocked,
  `reached` when done, and the project's hue otherwise, clipped with `◂` or `▸` at a window
  edge and crossed by the today rule when TODAY lies in the span; and shall draw no bar for a
  stage whose start or end is absent or unparsable.
  - Threshold: Portal Acme `s3` blocked: its bar cells at 196×62 run from cell 44 to
    cell 77 with `┣`/`┫` (`examples.json` `stage_cells.project.196.s3`) in `over` `#f43f5e`
    (2/2); `s1` done: `reached` `#7a828c` (1/1); `s4` upcoming: `blue` `#60a5fa` (1/1); the
    bar is blank at TODAY's cell 64 (`axes.project.196.tc`, the today rule crosses it, 1/1);
    a stage starting before the window starts with `◂` and one ending after ends with `▸`
    (2/2); a stage with a missing or unparsable start/end draws no bar cells (2/2); 9/9.
    (TC-6386)
  - *NC:* keep the whole bar in the project hue for a blocked stage, or draw the today rule
    over the stage instead of a blank cell: a tone/cell assertion fails → RED. (TC-6386)
- **LLR-5722.3 — State.** While a done stage's closed date is after its plan end, the system
  shall draw after its plan-end `┫` the overrun run `┅` in `soon` (`#fbbf24`) from the next cell
  through the closed date's cell and a closing `┫` in `soon` there, clipped to the field with
  `▸` at the edge if the closed date leaves the window.
  - Threshold: Campaña Q4's stage Producción (`q2`) closed 2026-11-10 after its plan end
    2026-11-06 (`examples.json` `overrun.c-q4.q2`: 4 days late): at 194×29 its plan bar ends at
    cell 67 and the overrun occupies cells 68–74 in `soon` `#fbbf24` with its `┫` at cell 75
    (`stage_cells.retro.194.q2.overrun_cells` `[68, 75]`), the plan bar in `reached` `#7a828c`
    (2/2, `rows.retro.194x29` holds the row); a done stage closed on its plan end or earlier
    draws no `┅` (2/2); 4/4. (TC-6387, TC-6416)
  - *NC:* draw no overrun run, or draw it in the stage's grey: the Producción row lacks `┅` in
    `#fbbf24` → RED. (TC-6387)

### 4.3 The LOG band (HLR-5723)

- **LLR-5723.1 — State.** While the stage gantt is drawn for active projects, the system shall
  draw under the gantt the rule `── LOG · the entries on the same days ──…` and, for a
  single-project scope, one row per stage of the project that holds at least one entry of that
  stage (label `<name>` in the project hue, `reached` when the stage is done, fitted to the
  label column; right chip its entry count in `dim`); and for a multi-project scope one row per
  active project (board mark `▌` when required, project name in its hue, right chip the count
  of all the project's entries), plus one lane row per open roadblock directly under its
  stage/project row in entry order.
  - Threshold: Portal Acme at 196×62 has 5 LOG rows matching `logs.project.196x62.rows`
    (`Descubrimiento` with count 2, `Diseño` 2, `Integración` 3, lane e4 with chip `2d`, lane
    e6 with chip `open`), 5/5, and its rule equals `logs.project.196x62.rule`, 1/1;
    Lanzamiento has no entries and no LOG row, 1/1; `* every board` at 194×29 has 6 rows
    matching `logs.all.194x29.rows` with project rows `▌ Portal Acme` (7), `▌ App móvil` (3),
    `▌ Soporte Acme` (3) and lanes under Portal Acme and Soporte Acme, 6/6; 13/13. (TC-6388)
  - *NC:* draw a LOG row for every stage whether it has entries or not, or count only open
    entries: the row list differs from `logs.project.196x62.rows` → RED. (TC-6388)
- **LLR-5723.2 — State.** While a LOG row shows the non-open entries of a stage or project, the
  system shall mark each note with `●` in `hd` and each task entry with `+` in `sky` on its
  entry's date, and each resolved roadblock as its life: `△` in `mut` at its opening, `─` in
  `reached` through its resolution, `•` in `reached` at each follow-up, `✓` in `done` at its
  resolution; and shall draw notes and tasks over resolved roadblock marks on the same date.
  - Threshold: Portal Acme's `Diseño` row at 196×62 equals the plain glyph run of
    `logs.project.196x62.rows[1]` at its dates (e3 opened Dec 2, follow-up Dec 4, resolved
    Dec 8, note e5 Dec 11), 2/2; `Descubrimiento` shows `●` for e1 (Nov 16) and e2 (Nov 24)
    (1/1); `Integración` shows `+` for e7 (Dec 16) (1/1); a note and a resolved roadblock on
    one date show `●` (1/1); 5/5. (TC-6389)
  - *NC:* draw resolved roadblocks over notes, or use `●` for a task: the glyph differs from
    the example row → RED. (TC-6389)
- **LLR-5723.3 — State.** While a LOG lane shows an open roadblock, the system shall draw `▲`
  in `over` at its opening, `━` in `over` through the day before TODAY (or through the missed
  follow-up date while silent), `•` in `over` at each follow-up, `◇` in `soon` at a next
  follow-up on TODAY and in `ink` after it, and while silent `┄` in `over` from the missed date
  through the day before TODAY with `◇` in `over` at the missed date; the lane label reads
  `▲ <text>` in `over` fitted to the label column and its chip reads `Nd` in `over` bold
  (`N` = `silent_days`) when silent, else `open` in `mut`.
  - Threshold: Portal Acme's `Integración` lanes at 196×62 equal
    `logs.project.196x62.rows[3]` (silent e4: `▲━•━━━━━━━•━◇┄┄┄`, chip `2d`) and `rows[4]`
    (e6: `▲━•━`, next `◇` after TODAY, chip `open`), 2/2; the text cut at 118 and 80 equals
    `cuts.log_lane_fit_23` (`El proveedor no entreg…`) and `cuts.log_lane_fit_13` (`El
    proveedor…`), 2/2; 4/4. (TC-6390)
  - *NC:* put a silent roadblock's `◇` in `soon`/`ink` or hide the `┄` run: the lane row differs
    from the example → RED. (TC-6390)
- **LLR-5723.4 — If** an entry's date lies outside the axis window, **then the system shall draw
  no mark for it on the LOG band, clip a roadblock's run at the field edge, and still count
  the entry in its row's chip.**
  - Threshold: an entry dated 2026-10-01 in Portal Acme (before the window starting 2026-11-15)
    draws no glyph and the stage's chip still counts it (1/1); a resolved roadblock straddling
    the window edge clips its `─` run at cell 0 and draws no `△` (1/1); an open roadblock opened
    before the window draws its `━` from cell 0 and no `▲` (1/1); 3/3. (TC-6391)
  - *NC:* index the field with the out-of-range cell or raise: the frame raises or the glyph
    lands in the wrong cell → RED. (TC-6391)

### 4.4 OPEN ROADBLOCKS (HLR-5724)

- **LLR-5724.1 — State.** While the stage gantt is drawn for active projects, the system shall
  draw the OPEN ROADBLOCKS rule `── OPEN ROADBLOCKS <N> · <S> without follow-up ──…── owner ·
  open since · next follow-up · last note ──` (`N` the open count; `<S> without follow-up` when
  silent roadblocks exist, else `all followed up`), one row for every open roadblock in
  roadblock order, the line `   none open` in `dim` when none is open, and no rule/rows for
  finished projects.
  - Threshold: Portal Acme's rule equals `roadblocks.project.196x62.rule` (`── OPEN ROADBLOCKS
    2 · 1 without follow-up ──…── owner · open since · next follow-up · last note ──`) (1/1);
    its rows are in order `e4`, `e6` (`roadblocks.project.196x62.order`), 1/1; `* every board`
    has 3 rows in order `o-e2`, `e4`, `e6` (`roadblocks.all.*.order`, the two silent first by
    descending 3d then 2d, then the followed e6), 1/1; a scope with no open roadblock shows
    `   none open` in `dim` (1/1); 4/4. (TC-6392)
  - *NC:* sort by opening date or put the followed roadblock first: the order differs from
    `roadblocks.all.194x29.order` → RED. (TC-6392)
- **LLR-5724.2 — State.** While an OPEN ROADBLOCKS row is drawn at 180 columns or more, the
  system shall draw: space, `▲` in `over`, space, the title fitted to 40 cells in `bright`
  bold (reverse on the selected row), two spaces, `<stage name> · <project name>` in `mut`
  fitted to 28 cells, two spaces, the owner text fitted to 8 cells (`@<handle>` in `ink`),
  two spaces, `since <wmd opened> · <age>d` in `mut` fitted to 24 cells (`age` =
  `max(0, today - opened)`), two spaces, the follow-up cell fitted to 31 cells (silent: ` NO
  FOLLOW-UP · <N>d ` bold reverse on `#f43f5e` then ` was <md next>` in `over`; otherwise the
  follow-up words in their tone), and when more than 4 cells remain after a two-space separator
  the last note (`last <md date>: <text>` from the roadblock's latest follow-up, else `no
  follow-up yet`, then `  +` and the comma-separated stakeholder names when it holds
  stakeholders) fitted to those cells in `mut`, every line padded to the width.
  - Threshold: Portal Acme's rows at 196×62 equal `roadblocks.project.196x62.rows`: e4 reads
    `▲ El proveedor no entrega la API de pagos   Integración · Portal Acme     @maria    since
    Wed Dec 9 · 8d       NO FOLLOW-UP · 2d  was Dec 15   last Dec 14: Sin respuesta; escalado
    a Jorge López …`; e6 reads `▲ Ambiente de QA caído … @luis … since Tue Dec 15 · 2d     next
    Fri Dec 18                  last Dec 16: Luis reinstala el servidor de QA`, 2/2
    (`roadblock_fields.e4/e6`: `silent_days` 2, `age_days` 8, `state` ok with `next Fri Dec
    18`); `* every board` rows equal `roadblocks.all.196x62.rows` (3/3, including o-e2 `no
    follow-up yet  +Laura Méndez`); the cuts at the title's right edge equal
    `cuts.title_fit_40` (`El proveedor no entrega la API de pagos`) and its stakeholders equal
    `roadblock_fields.*.stakeholders` (2/2); 7/7. (TC-6393)
  - *NC:* omit `was <md next>` after `NO FOLLOW-UP`, or draw the last note without the
    two-space `+<names>` suffix: the row differs from the example → RED. (TC-6393)
- **LLR-5724.3 — State.** While an OPEN ROADBLOCKS row's roadblock has no owner, the system
  shall accept it and draw its owner cell as `sin responsable` whole in `over` bold, with the
  owner column widened to 15 cells for every row of that list (8 cells otherwise), keeping
  the roadblock counted, ordered and linked to its thread like any other.
  - Threshold: the fixture's e4 with `owner` None at 196/118/80 equals `examples.json`
    `ownerless.row_196`, `ownerless.row_118`, `ownerless.row_80`, each holding `sin
    responsable` whole (3/3); it stays counted in the header (`2 open roadblocks`) and in the
    list (1/1); 4/4. (TC-6394)
  - *NC:* render no row when the owner is None, or cut `sin responsable` in an 8-cell column:
    the row is absent or holds `sin re…` → RED. (TC-6394)
- **LLR-5724.4 — State.** While an OPEN ROADBLOCKS row is drawn below 180 columns, the system
  shall use the narrow column set — 100–179 columns: title 26 cells (shrunk as needed), where
  20, owner 8 (15 when the list has an ownerless roadblock), `since` 22, follow-up 31; below
  100 columns: no where column, no last note, `since` 22, follow-up 19 with a silent follow-up
  reading ` NO FOLLOW-UP · <N>d ` without its ` was` clause, title taking the cells left — and
  shall draw every row at most (and after padding exactly) the width with no wrap.
  - Threshold: Portal Acme's rows at 118×30 equal `roadblocks.project.118x30.rows` (e4 `▲ El
    proveedor no entrega l…  Integración · Porta…  @maria    since Wed Dec 9 · 8d     NO
    FOLLOW-UP · 2d  was Dec 15`; e6 `▲ Ambiente de QA caído … next Fri Dec 18`), 2/2; at 80×24
    equal `roadblocks.project.80x24.rows` (e4 `▲ El proveedor no entre…  @maria    since Wed
    Dec 9 · 8d     NO FOLLOW-UP · 2d`; e6 `▲ Ambiente de QA caído … next Fri Dec 18`), 2/2;
    the fixture's title cut at 118 equals `cuts.title_fit_26` (1/1) and the ownerless list's
    80 row equals `ownerless.row_80` (1/1); every padded row is exactly the width at 118 and
    80 (2/2); 8/8. (TC-6395, TC-6417)
  - *NC:* keep the 180-column layout below 180 columns: the row exceeds the width or loses
    `NO FOLLOW-UP` → RED. (TC-6395)

### 4.5 The AHEAD line (HLR-5725)

- **LLR-5725.1 — State.** While the stage gantt is drawn for active projects, the system shall
  draw the AHEAD line with, for each open roadblock whose next follow-up is on or after TODAY,
  `follow-up «<text>» <owner text>` after its `◇`; for each non-done stage whose start is after
  TODAY, `<name> starts` after its `┣`; for each non-done stage whose end (plan end or closed)
  is on or after TODAY, `<name> ends` (with ` · blocked` when the stage is blocked) after its
  `┫`; and for each active project's goal whose due is on or after TODAY, `<goal title> · <project
  name>` after its `◆`; ordered by date ascending, a goal before a non-goal event on the same
  date, each piece `<two spaces><wmd date> <glyph> <words>` with the date in `accent`.
  - Threshold: Portal Acme's AHEAD line at 196×62 equals `ahead.project.196x62` (` AHEAD   Fri
    Dec 18 ◇ follow-up «Ambiente de QA caído» @luis  Wed Dec 23 ┫ Integración ends · blocked
    Mon Dec 28 ┣ Lanzamiento starts  Fri Jan 15 ◆ Go-live · Portal Acme`), 1/1; `* every board`
    at 196×62 equals `ahead.all.196x62`, 1/1; the silent e4 (next Dec 15, before TODAY) appears
    in no AHEAD line (1/1); a finished project contributes no stage or goal event (1/1); 4/4.
    (TC-6396)
  - *NC:* include the silent roadblock's past follow-up date, or omit ` · blocked`: the line
    differs from the example → RED. (TC-6396)
- **LLR-5725.2 — State.** While the AHEAD line is drawn, the system shall begin it with
  ` AHEAD ` (title `AHEAD` bold `bright`), append each event piece in order while the line
  stays at most `width - 1` cells, stop at the first piece that does not fit, and pad the line
  to the width without a cut mark; with no event due on or after TODAY the line is ` AHEAD `
  padded to the width.
  - Threshold: Portal Acme's AHEAD line at 118×30 equals `ahead.project.118x30` (two events:
    e6's follow-up and `── Wed Dec 23 ┫ Integración ends · blocked`), 1/1; at 80×24 equals
    `ahead.project.80x24` (only the first event), 1/1; no piece starts beyond column `width - 1`
    at any of the four widths (4/4); a scope whose events are all in the past shows ` AHEAD `
    padded (1/1); 7/7. (TC-6397)
  - *NC:* cut the line with `…` or draw a partial piece: the 80×24 line differs from
    `ahead.project.80x24` → RED. (TC-6397)

### 4.6 The THREAD (HLR-5726)

- **LLR-5726.1 — State.** While the stage gantt's frame is at least 45 rows tall, the system
  shall draw after the AHEAD line one blank row and the THREAD of one roadblock: the selected
  roadblock when the selection is on an open or closed roadblock of the scope, else the first
  roadblock in roadblock order when any is open, else the block with the longest held days;
  the header reads `── THREAD · «<text>» · <stage name> · <project name> ──…` with `THREAD` bold
  `bright`. Below 45 rows the system shall draw no THREAD row.
  - Threshold: at 196×62 (59 rows) Portal Acme's THREAD header is
    `threads.project.196x62.sel_none[0]` (`── THREAD · «El proveedor no entrega la API de
    pagos» · Integración · Portal Acme ──…`, the selected none → most urgent silent e4), 1/1;
    selecting e6 switches it to `threads.project.196x62.sel_e6` (1/1); `* every board` selects
    o-e2 (3 silent days) and its lines equal `threads.all.196x62.sel_none` (1/1); at 194×29 and
    118×30 and 80×24 no THREAD row is drawn (3/3); 6/6. (TC-6398)
  - *NC:* draw THREAD at 194×29, or always pick the first entry by board order: the 194×29
    frame has a THREAD row or the 196×62 thread picks e3/e6 → RED. (TC-6398)
- **LLR-5726.2 — State.** While a THREAD is drawn, the system shall draw after its header one
  line per fact with three leading cells, `<wmd date>` fitted to 11 cells in `mut`, space,
  glyph, space, words: `▲` in `over` + `opened · owner <owner display>`;
  `•` in `over` + each follow-up's text in `ink` in follow-up order; then, while silent,
  `◇` in `over` + `follow-up was due · nothing written since · <N> days` in `over`; else when
  resolved, `✓` in `done` + the resolution text in `done`; else when a next follow-up exists,
  `◇` in `ink` + `next follow-up`.
  - Threshold: Portal Acme's selected-none THREAD lines 1–4 equal
    `threads.project.196x62.sel_none[1:5]` (`   Wed Dec 9   ▲ opened · owner María Torres
    <maria.torres@estudio.mx>`, `   Thu Dec 10  • María escribió al proveedor; promete el
    viernes`, `   Mon Dec 14  • Sin respuesta; escalado a Jorge López`, `   Tue Dec 15  ◇
    follow-up was due · nothing written since · 2 days`), 4/4; selecting e6 gives the next
    line `   Fri Dec 18  ◇ next follow-up` (`sel_e6[3]`, 1/1); a resolved roadblock's thread
    ends `✓ <text>` in `done` (1/1); 6/6. (TC-6399)
  - *NC:* print the silent line's days as the opening age (8 days) instead of the silent days
    (2 days): the line differs from the example → RED. (TC-6399)
- **LLR-5726.3 — State.** While a THREAD is drawn, the system shall draw under its fact lines
  one line per stakeholder of the roadblock that the people directory holds, indented 15 cells,
  `+ ` in `accent`, the person's name in `bright`, then ` · `, their role, ` · ` and their
  email in `mut` (each empty part omitted), and shall draw no line for a handle the directory
  does not hold.
  - Threshold: Portal Acme's e4 thread ends with `               + Jorge López · Proveedor ·
    PagosYa · jlopez@pagosya.mx` (`threads.project.196x62.sel_none[5]`), 1/1; o-e2's thread
    ends with `+ Laura Méndez · Product owner · Acme · laura.mendez@acme.com`
    (`threads.all.196x62.sel_none[3]`), 1/1; an ownerless roadblock reads `opened · owner sin
    responsable` (1/1); a stakeholder handle missing from the directory draws no line (1/1);
    4/4. (TC-6400)
  - *NC:* omit the email, or draw an unknown handle as `+ @ghost`: the stakeholder line differs
    or an extra line appears → RED. (TC-6400)

### 4.7 The scope and the finished project (HLR-5727)

- **LLR-5727.1 — State.** While the stage gantt is drawn, the system shall take its scope from
  the app's view state — the open board's unarchived staged projects when no lens and no focus
  is set; the batch-5 lens's staged projects when a lens is on, with each project's board and
  colour read through `lens.origin`; or the one focused staged project when `F` focuses one —
  in composition order (the open board first, then the registry order), drawing the `▌` board
  mark before every project row of a lens or of another board and no mark for the open board's
  own projects outside a lens.
  - Threshold: the fixture's scopes equal `examples.json` `scopes`: open board Desarrollo
    active `Portal Acme`, `App móvil` (2); `# acme` active `Portal Acme`, `Soporte Acme` (2,
    mark `▌` on both, `rows.lens_acme.194x29`); `* every board` active the three non-finished
    projects and finished `Campaña Q4` (o-e2, e4, e6 in the list); focus Portal Acme active
    only it (1, no `▌` mark, `rows.project.196x62`); 5/5; a focused stage-less project leaves
    the scope empty → the shipped frame (1/1); an archived project is never in scope (1/1);
    7/7. (TC-6401)
  - *NC:* compose the scope from the open board only, or omit the board mark: `# acme` misses
    Soporte Acme or `rows.lens_acme.194x29` lacks `▌` → RED. (TC-6401)
- **LLR-5727.2 — Event.** When `F` is pressed in the stage gantt, the system shall move the
  focused project to the next staged project of the current scope in composition order, then
  to none, cycling, and the head shall show ` (focused: <project name>)` for the focused
  project; `#` in the stage gantt shall open batch 5's tag picker and choosing a row shall
  compose the lens for that scope; `esc` shall clear an active search first, else the focus,
  else leave the lens as batch 5 defines; `E` shall open incG2's entry strip on this view; and
  the system shall add no new key binding for any of them.
  - Threshold: on Desarrollo with Portal Acme focused, `F` moves focus to App móvil, the next
    `F` clears it (2/2); on `# acme`, `F` cycles Portal Acme → Soporte Acme → none (2/2);
    `#` opens the batch-5 tag picker from the stage gantt and `↵` on `acme` draws the stage
    gantt of `Portal Acme` and `Soporte Acme` (1/1); `esc` clears search, then focus, then
    leaves the lens (3/3); `E` opens the entry strip (1/1); `keymap.KEYMAP` and
    `TaskboardApp.BINDINGS` hold no new entry for `F`, `#`, `esc` or `E` (2/2); 11/11.
    (TC-6402)
  - *NC:* cycle `F` over the board's projects whether staged or not, or drop the lens in the
    stage gantt: a stage-less project takes the focus or `# acme` loses Soporte Acme → RED.
    (TC-6402)
- **LLR-5727.3 — State.** While the stage gantt draws a multi-project scope, the system shall
  leave every finished project out of the gantt, the LOG band, OPEN ROADBLOCKS and AHEAD, and
  draw one finished line under the lower half:
  `✓ <project name> · <board name> · finished <md finish date> · F reads its log back` (the
  check in `done`, the name in its project hue bold, the rest `mut`).
  - Threshold: `* every board` at 194×29 draws the one line `✓ Campaña Q4 · Comercial ·
    finished Nov 27 · F reads its log back` with `Nov 27` = `retro.finished_md`
    (`retro.finished` 2026-11-27), 2/2; Campaña Q4 draws no gantt row, no LOG row and no
    roadblock row in that scope (3/3); a scope whose projects are all finished draws no active
    rows (1/1); 6/6. (TC-6403)
  - *NC:* treat a finished project as active in a multi-project scope, or omit the line: an
    extra gantt row appears or the finished line is gone → RED. (TC-6403)
- **LLR-5727.4 — State.** While the stage gantt draws a single finished project as its only
  scope, the system shall draw its head right as `finished · read back` in `done` and the RETRO
  block under the LOG band: the rule `── RETRO · <project name> finished <wmd finish date> ──…`
  and the retro facts (roadblock count and total held days; the longest roadblock with its
  text, held days and owner; each stage that closed after its plan with its late days and plan
  end; each lesson note in `accent`), and shall draw no OPEN ROADBLOCKS list or AHEAD line.
  - Threshold: Campaña Q4 focused at 196×62: the head right is `finished · read back`
    (`headers.retro.right`, 1/1); the RETRO rule equals `retro.rule` (`── RETRO · Campaña Q4
    finished Fri Nov 27 ──…`, 1/1); the facts equal `retro.facts` (4/4); at 194×29 the RETRO
    block is still drawn with fold 1 (`folds.retro.194x29.chosen` 1, 1/1); 7/7. (TC-6404)
  - *NC:* draw the RETRO block with the OPEN ROADBLOCKS list, or omit the late stage fact: the
    frame holds an OPEN ROADBLOCKS rule or `retro.facts` misses its third line → RED. (TC-6404)
- **LLR-5727.5 — State.** While the stage gantt draws a single finished project, the system
  shall draw after the RETRO facts one row per roadblock of the project with `✓` in `done`,
  the title (fitted to 40 cells at 180 columns or more, 26 at 100–179, the cells left below
  100), where `<stage> · <project>`, owner text, mid `<md opened> → <md resolved> · held <Nd>`,
  `<N> follow-up|follow-ups`, and the resolution `✓ <resolved text>` (fitted into the rest),
  and when the frame is at least 45 rows tall a blank row, the rule
  `── THE LOG, READ BACK ──…` and every entry in date order as
  `<wmd date> <glyph> <text>  · <stage name>` (`▲` in `over` block, `●` in `hd` note, `+` in
  `sky` task), its follow-ups as `    • <text>` and its resolution as `    ✓ <text>`.
  - Threshold: Campaña Q4 at 194×29 draws the rows of `retro.blocks` (3/3); at 196×62 the
    read-back lines equal `retro.log_back` (12 lines, `retro_log_back_count` 12, 12/12); below
    45 rows (194×29 and 118×30) no read-back rule or line is drawn (2/2); 17/17. (TC-6405)
  - *NC:* omit the held count (`· held 5d`) or draw the read-back at 194×29: a row differs or
    an extra rule appears → RED. (TC-6405)
- **LLR-5727.6 — Event.** When a `/` search query is active in the stage gantt, the system
  shall draw only the active projects that hold a task matching the query and, under each
  drawn stage, only that project's tasks matching the query; the stages, the LOG band, the
  lower half and the two-row search bar inserted above the frame keep their rows for the
  unfiltered stages and entries.
  - Threshold: Portal Acme's scope with query `sso`: only Integración's `Login con SSO` task
    row is drawn (1/1); a query matching no task in Portal Acme draws no active project row
    (1/1); the LOG band's 5 rows and OPEN ROADBLOCKS' 2 rows are unchanged (2/2); the frame
    height is the view height minus the search bar's 2 rows, matching the shipped bar rule
    (1/1); 5/5. (TC-6406)
  - *NC:* filter the entries or stages by the query, or drop the search bar: a LOG row or the
    bar disappears → RED. (TC-6406)

### 4.8 The folds, the lower half and the frame (HLR-5728)

- **LLR-5728.1 — State.** While the stage gantt is drawn, the system shall compute the rows
  for the gantt body at fold levels 0 to 4 in order — 0 every task row; 1 no done stage's task
  rows; 2 only the selected stage's task rows (else the blocked stages'); 3 no task rows; 4 no
  done stage rows either — choose the first level whose gantt rows fit the rows left after the
  3 header and ruler rows, the LOG rule, the LOG rows and the lower half, and when no level
  fits use level 4; a folded stage row shall show ` <N>▸` in `dim` with its task count and, at
  level 4, the project row shall show ` ✓<N>` in `done` with its done stage count.
  - Threshold: Portal Acme at 194×29 chooses fold 1 (rows 11 of room 12; fold 0 has 15)
    (`folds.project.194x29`), 1/1; at 80×24 chooses fold 3 (5 rows of room 7; fold 2 has 8)
    (`folds.project.80x24`), 1/1; `* every board` at 194×29 chooses fold 4 (8 rows of room 9)
    and its stage rows match `rows.all.194x29` (1/1); the project row `▾ Portal Acme ▲1 ✓2`
    shows the done count 2 at fold 4 (1/1); with stage s3 selected, fold 2's row count at
    80×24 is 8 (`rows_by_fold_sel_s3_80["2"]`, 1/1); 5/5. (TC-6407)
  - *NC:* pick fold 0 always or fold 2 by blocked stages when a stage is selected: the chosen
    fold or the row count differs from `folds.*` → RED. (TC-6407)
- **LLR-5728.2 — State.** While the stage gantt is drawn, the system shall draw the sections in
  order — head, two-row ruler, gantt rows, then the LOG rule and rows, then (active scopes) the
  OPEN ROADBLOCKS rule and rows and the AHEAD line, or (retro) the RETRO rule and rows, then
  the finished lines, then when the frame is at least 45 rows tall the THREAD after one blank
  row — put one blank row between the gantt and the LOG rule when at least one row is spare
  and one between the LOG rows and the lower half when at least two are spare, and pin the
  legend as the last row fitted to the width in `dim` with `…` as its last cell when cut.
  - Threshold: Portal Acme at 196×62: its legend equals `legend.196` (1/1); the width-196
    legend equals `legend_raw` (1/1); the 118 and 80 legend cuts equal `legend.118` and
    `legend.80` (2/2); at 194×29 the spare of 1 puts one blank row between the gantt and the
    LOG rule (`folds.project.194x29.spare` 1, 1/1); at 118×30 a spare of 2 puts both blank
    rows (1/1); the section order in the frame is head < ruler < gantt < LOG < lower < legend
    (1/1); 7/7. (TC-6408)
  - *NC:* pin the legend above the lower half, or omit the blank row at spare 1: the row order
    or the blank's presence differs from the example frame → RED. (TC-6408)
- **LLR-5728.3 — State.** While the stage gantt is drawn, the system shall keep every frame
  line exactly the width cells (padded, never wrapped, fields cut by `fit` with `…` as the
  last cell where a field's definition cuts), and when the assembled rows at the chosen fold
  exceed the frame height the system shall keep every row — no section and no row is dropped —
  and let the shipped viewport scroll.
  - Threshold: the assembled frame at 196×62, 194×29, 118×30 and 80×24 for Portal Acme, `*
    every board` and Campaña Q4 has every line exactly the width (12/12); `* every board` at
    80×24 needs 24 rows before its legend (`folds.all.80x24.frame_rows` 24 > height 21,
    `scrolls` true) and its 3 OPEN ROADBLOCKS rows, AHEAD line and finished line are all
    present in the delivered Text (5/5); Portal Acme at 80×24 fits exactly 20 rows plus its
    legend (`folds.project.80x24.frame_rows` 20, 1/1); 18/18. (TC-6409, TC-6418)
  - *NC:* slice the frame at `height - 1` rows as the prototype's `render` does: AHEAD and a
    roadblock row are missing at 80×24 for `* every board` → RED. (TC-6409)
- **LLR-5728.4 — State.** While the stage gantt is drawn at 196×62, 194×29, 118×30 and 80×24,
  the system shall apply the fold each example names for the fixture scopes and fit each frame
  to its view height: Portal Acme fold 0, 1, 1, 3; the open board fold 0, 2, 2, 3; `# acme` fold
  0, 3, 3, 4; `* every board` fold 0, 4, 4, 4; Campaña Q4 fold 0, 1, 0, 1.
  - Threshold: the chosen folds equal `examples.json` `folds.<scope>.<size>.chosen` for all
    five scopes at the four sizes (20/20); each scope's gantt rows at the chosen fold equal
    `rows.<scope>.<size>` (20/20); the frame's total rows and scroll flag equal
    `folds.<scope>.<size>.total_rows`/`scrolls` (20/20); 60/60. (TC-6410)
  - *NC:* use one fold for every size (e.g. fold 0 at 80×24): the chosen fold or the rows
    differ from `folds.project.80x24` → RED. (TC-6410)

### 4.9 Selection, keys and markup safety (HLR-5729)

- **LLR-5729.1 — State.** While the stage gantt is shown, the system shall hold one selection
  over its drawn selectable rows in draw order — project, its stages and drawn tasks in order,
  then the open roadblock rows in their list order — move it one row on `↓`/`j` and back one on
  `↑`/`k`, clamp at the first and last rows, draw the selected row in reverse video (a task
  row through its task title's selection cue), keep the selection on a drawn row by moving a
  folded-away selection to its nearest drawn ancestor (task → its stage → its project; a stage
  at fold 4 → its project), and when the selection is on a task row set the app's selected
  task to it and when on any other row set no selected task; on a scope change without any
  drawn row the selection is none.
  - Threshold: Portal Acme at 196×62, no selection: `↓` selects the project, the next `↓`
    Descubrimiento, then its first task, and after the last task the first open roadblock row
    (`examples.json` `key_counts.project.196x62` 17: 15 gantt rows plus the 2 open roadblock
    rows); `↑` at the first row stays; selecting e6 makes its row reverse and its thread the
    e6 thread (4/4); at 80×24 (fold 3, no task rows) choosing Descubrimiento as the
    selection moves the selection to Descubrimiento (no task row to land on) and a selected
    task t-pagos moves to Integración (2/2); selecting a task row sets `selected_task_id` and
    selecting a stage row clears it (2/2); a scope change with no staged project clears the
    selection (1/1); 9/9. (TC-6411)
  - *NC:* keep the selection on a task whose row the fold dropped, or wrap past the last row:
    the selected key is not a drawn row or ↓ past the end wraps → RED. (TC-6411)
- **LLR-5729.2 — Ubiquitous.** The system shall add exactly two entries to `keymap.KEYMAP` and
  their two generated bindings to `TaskboardApp.BINDINGS` for the stage move — `<` →
  `stage_move(-1)` and `>` → `stage_move(1)`, gantt-scoped — and no other entry or binding for
  the stage gantt, and every key the stage gantt uses — `3` (the view), `#` (batch 5's lens
  picker), `F` (one project), `E` (incG2's entry strip), `↑`/`↓`, `k`/`j`, `<`/`>`, `esc` and
  `↵` — shall reach the app on Windows Terminal as the shipped keys do, with the palette `;` as
  the fallback for `#`, `F`, `E`, `< Stage−` and `> Stage+` (R-E1-2).
  - Threshold: layer 0: the stage gantt adds exactly the two `Key` rows (`<`/`>`, actions
    `stage_move(-1)`/`stage_move(1)`, views `gantt`) and their two `Binding`s (2/2); `#` is
    `tag_lens`, `F` `focus_cycle`, `E` `entry_strip`, `3` `view('gantt')` in the seat and the
    app's bindings (4/4); the palette lists `# Tags`, `F Focus`, `E Entry`, `< Stage−` and
    `> Stage+` (5/5); the Windows driver evidence in §9: a `KEY_EVENT`'s `UnicodeChar` feeds
    `XTermParser`, and `_character_to_key` yields `number_sign` for `#`, `F` for `F`, `E` for
    `E`, `3` for `3`, `less_than_sign` for `<`, `greater_than_sign` for `>` (7/7); 20/20.
    (TC-6412, TC-6419)
  - *NC:* bind another letter/alt key for the stage gantt (e.g. `S` or `alt+s`), drop `F` from
    the gantt scope, or omit `<`/`>` from the seat: the seat assertions fail → RED. (TC-6412)
- **LLR-5729.3 — Ubiquitous.** The system shall draw every project name, stage name, task
  title, entry text, stakeholder name/role/email, person name and board name literally: fit on
  the plain text first, then escape or build explicit-style `Text` pieces through the shipped
  `views.to_text` (never a second markup parser), with C0/C1 control bytes and DEL removed and
  tab/newline read as one space before fitting, so `[`, `]`, a trailing `\` or a markup-like
  tag is painted as typed.
  - Threshold: a fixture project/stage/entry named `[Ops] «[b]x[/b]» \` paints literally in
    the head, the stage row, the LOG label, the OPEN ROADBLOCKS title and the AHEAD line
    (5/5); a name holding `\x07` or `\x1b[31m` loses the control bytes and paints the rest
    (2/2); a 400-character title is cut by `fit` with `…` as the last cell and never wraps
    (1/1); no `Text` piece is parsed as markup (the markup census accepts the frame) (1/1);
    9/9. (TC-6413)
  - *NC:* wrap an unescaped name in a style tag (or fit after escaping): the bracket name's
    painted plain text differs or is restyled → RED. (TC-6413)
- **LLR-5729.4 — If** a stored stage has an absent or unparsable start or end, or a stored
  entry has an absent or unparsable date or a stage id naming no stage of its project, **then
  the system shall draw the stage row without a bar (its label, chip and tasks kept), draw
  the entry with no mark (kept in its project's count, and in no stage row of a single-project
  scope), and never raise.**
  - Threshold: a stage with `start` missing draws no bar cells, keeps its label and chip and
    its tasks still draw (1/1); a stage with `end` `"2026-13-40"` draws no bar and a blank
    chip (1/1); an entry with `at` `"nope"` in a multi-project scope draws no mark and the
    project chip still counts it (1/1); an entry with `stage` `"ghost"` in a single-project
    scope has no LOG row and raises nothing (1/1); 4/4. (TC-6414)
  - *NC:* call `date.fromisoformat` on the stored value without a guard: the frame raises →
    RED. (TC-6414)
- **LLR-5729.5 — Event.** When `<` or `>` is pressed in the stage gantt with a task selected,
  the system shall move the selected task to the previous or next stage of its project, ordered
  by the stages' starts (from no stage, `>` puts it in the first stage and `<` refuses), refuse
  with the exact messages `This task is in no stage: < has no previous stage.` (no stage, `<`),
  `This task is already in the first stage.` (`<` at the first) and `This task is already in the
  last stage.` (`>` at the last), refuse in a lens on another board's row as batch 5's R-E3-2
  does with `<title> lives on <board name>. ↵ opens it there.`, write one undo entry restoring
  the task's previous stage (or no stage), and report each accepted move through `_outcome` to
  the status line as `<task title> moved to <stage name>`.
  - Threshold: Portal Acme's stage order is `stage_move.order_names` (`s1` Descubrimiento, `s2`
    Diseño, `s3` Integración, `s4` Lanzamiento), 1/1; `t-pagos` (`Pasarela de pagos`, in `s3`) on
    `<` lands in `stage_move.back_from_s3.to` (`s2` Diseño) with status
    `stage_move.back_from_s3.message` (`Pasarela de pagos moved to Diseño`) and on `>` lands in
    `stage_move.forward_from_s3.to` (`s4` Lanzamiento), 2/2; a task in no stage on `>` lands in
    `stage_move.from_none.forward.stage` (`s1`) and on `<` refuses with
    `stage_move.from_none.back.message` (`This task is in no stage: < has no previous stage.`),
    2/2; at the ends `t-entrev` on `<` and `t-golive` on `>` refuse with
    `stage_move.ends.first.message` (`This task is already in the first stage.`) and
    `stage_move.ends.last.message` (`This task is already in the last stage.`), 2/2; a `u`
    after a move restores the task's previous stage (or no stage), 1/1; in `# acme`, `t-mesa`
    (Soporte Acme, on another board) on `<` or `>` refuses with
    `stage_move.foreign.message` (`Mesa de ayuda Acme lives on Operación. ↵ opens it there.`)
    and writes nothing, 1/1; 9/9. (TC-6420)
  - *NC:* let `<` from no stage clamp to the first stage, wrap `>` past the last stage, or move
    a lens foreign row: the stage changes or no refusal message appears → RED. (TC-6420)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over the three-board fixture of
`prototypes/stages/common.py` (Desarrollo / Comercial / Operación with Portal Acme, App móvil,
Campaña Q4, Soporte Acme and the prototype's stages and entries) in `tmp_path`; the board files
carry the stages and entries in `project.extra` (or the incG1/incG2 fields) and each task its
stage; the clock is frozen to 2026-12-17T12:00 as incD3 freezes it, and the people directory
holds the fixture's seven people with their emails. Terminal sizes are the app's real sizes
196×62, 194×29, 118×30 and 80×24 (frame heights 59, 26, 27, 21); `#` is posted as
`number_sign` and `F`/`E` as their characters. Expected values are read from `examples.json`.

- **AT-5721** — the stage gantt and the shipped fallback. Open Desarrollo in the gantt (`3`):
  - the head, right summary and ruler equal `headers.board` and `ruler_project_196`; the gantt
    rows at 196×62 equal `rows.board.196x62` (22 rows: two projects, their stages and tasks);
  - `F` focuses Portal Acme: the head shows `headers.project.title` and the 196×62 rows equal
    `rows.project.196x62` (15 rows), the axis `axes.project.196`;
  - a board whose projects have no stages renders byte-identical to `views.render_gantt` at
    196×62 and 118×30, arrows and `F` as shipped.
  - Covers HLR-5721, LLR-5721.1–.4.
- **AT-5722** — stage colour and overrun. Portal Acme focused in the gantt:
  - `stage_info.p-portal`: Descubrimiento and Diseño done (`✓`, grey bar `#7a828c`), Integración
    blocked (`▲`, rose bar `#f43f5e`, chip `Dec 23`), Lanzamiento upcoming (`○`, blue bar);
  - at 194×29 the stage rows match `rows.project.194x29` and the today rule crosses Integración
    at cell 64;
  - Campaña Q4 focused: Producción (`q2`) shows the amber `┅` overrun from Nov 7 to Nov 10
    closing with `┫` (`overrun.c-q4.q2`, `rows.retro.194x29`).
  - Covers HLR-5722, LLR-5722.1–.3.
- **AT-5723** — the LOG band. Portal Acme focused at 196×62:
  - the LOG rule is `logs.project.196x62.rule` and its 5 rows equal `logs.project.196x62.rows`
    (Descubrimiento, Diseño with `△───•───────✓─····●`, Integración `+`, the two open roadblock
    lanes with `2d` and `open`);
  - `* every board` at 194×29 matches `logs.all.194x29.rows` (6 rows, `▌` on project rows).
  - Covers HLR-5723, LLR-5723.1–.4.
- **AT-5724** — OPEN ROADBLOCKS. Portal Acme focused:
  - the rule and rows at 196×62 equal `roadblocks.project.196x62` (e4 first with `NO FOLLOW-UP ·
    2d  was Dec 15`, e6 `next Fri Dec 18`);
  - at 118×30 and 80×24 the rows equal `roadblocks.project.118x30.rows` and
    `roadblocks.project.80x24.rows`, every padded line exactly the width;
  - `* every board` at 194×29 lists o-e2, e4, e6 in `roadblocks.all.194x29.order`.
  - Covers HLR-5724, LLR-5724.1–.4.
- **AT-5725** — the AHEAD line. Portal Acme focused:
  - at 196×62 the line equals `ahead.project.196x62`; at 118×30 `ahead.project.118x30`; at
    80×24 `ahead.project.80x24`;
  - `* every board` at 196×62 equals `ahead.all.196x62`; no silent roadblock's missed date
    appears in any AHEAD line.
  - Covers HLR-5725, LLR-5725.1–.2.
- **AT-5726** — the THREAD. Portal Acme focused:
  - at 196×62 the THREAD equals `threads.project.196x62.sel_none` (opened with María Torres'
    email, the two follow-ups, the silent line with 2 days, the `+ Jorge López` line);
  - select e6 (arrows to its open-roadblock row): the THREAD equals
    `threads.project.196x62.sel_e6`;
  - at 194×29 no THREAD rule is drawn.
  - Covers HLR-5726, LLR-5726.1–.3.
- **AT-5727** — the scope and the finished project. In the gantt:
  - `#` opens the tag picker, `↵` on `acme` draws Portal Acme and Soporte Acme with `▌` marks
    (`rows.lens_acme.194x29`, fold 3); `#` `↵` on `* every board` draws the three active
    projects and the finished line `✓ Campaña Q4 · Comercial · finished Nov 27 · F reads its
    log back` (fold 4 at 194×29);
  - `F` cycles the staged projects of the scope then off; `esc` clears search, focus, then
    the lens;
  - focus Campaña Q4: the head right reads `finished · read back`, the RETRO rule is
    `retro.rule`, the facts are `retro.facts`, the rows `retro.blocks`, and at 196×62 the
    read-back lines equal `retro.log_back` (absent at 194×29);
  - with a `/` query `sso` the stage gantt draws only Login con SSO and keeps the LOG and
    lower rows.
  - Covers HLR-5727, LLR-5727.1–.6.
- **AT-5728** — the folds and the frame at four sizes. For the fixture scopes:
  - at 196×62, 194×29, 118×30, 80×24 the chosen folds and rows equal `folds` and `rows`
    (Portal Acme 0/1/1/3; Desarrollo open board 0/2/2/3; `# acme` 0/3/3/4; `* every board`
    0/4/4/4; Campaña Q4 0/1/0/1);
  - every frame line is exactly the width; the legend is the last row (`legend.196`,
    `legend.118`, `legend.80`); at `* every board` 80×24 the 24 rows before the legend are kept
    and the view scrolls (`folds.all.80x24.scrolls` true); a spare row puts the blank row
    between gantt and LOG.
  - Covers HLR-5728, LLR-5728.1–.4.
- **AT-5729** — selection, keys and markup safety. Portal Acme focused at 196×62:
  - `↓` walks project → stages/tasks → open roadblocks and clamps; selecting e6 shows its
    thread; at 80×24 a folded-away task selection lands on its stage;
  - `F` and `#` work in the stage gantt; no key row or binding was added except the two `<`/`>`
    stage-move rows; the palette still lists `# Tags`, `F Focus`, `E Entry`, `< Stage−` and
    `> Stage+`;
  - `<` and `>` move the selected task to the previous/next stage of its project in start order
    (`t-pagos` `s3` → `s2` on `<`, → `s4` on `>`); `>` from no stage goes to `s1` while `<`
    refuses; the first and last stages refuse with their exact messages; `u` restores the
    previous stage; in `# acme` a Soporte Acme row refuses both keys and writes nothing; each
    accepted move reports through `_outcome` to the status line;
  - a fixture project/stage/entry named with brackets and a control byte paints literally, and
    a stage with no dates and an entry with an unparsable date raise nothing and draw no mark.
  - Covers HLR-5729, LLR-5729.1–.5.

## 6. Slice of functions to change (verified at file:line on `b4c8f4b`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | views.py | `render_gantt` (`3690`) | dispatch to the stage gantt when the scope holds a staged project (new keyword-only inputs: the stage selection and the scope metadata); otherwise the shipped body runs byte-identically | LLR-5721.1–.4, LLR-5728.1 |
| 2 | views.py | `render_view` (`8605`) | in the `gantt` branch pass the scope/selection to the stage path (including the `/` search branch: filtered board, `bar_h = height - 2`, the 2-row overlay shift); shipped path untouched when no staged project | LLR-5721.4, LLR-5727.6 |
| 3 | views.py | `stage_gantt(...)` (new, beside `render_gantt`) | new: the frame builder — head, ruler, gantt rows at the chosen fold, LOG band, lower half, retro block, finished lines, pinned legend, spare gaps, width-exact padding; returns the `Text` and the drawn selection keys | LLR-5721.1, LLR-5728.1–.4, LLR-5729.1 |
| 4 | views.py | `_stage_scope` (new) | new: read the app's scope (open board / lens board + `lens.origin` / focused project), active and finished staged projects, composition order | LLR-5727.1, LLR-5727.3 |
| 5 | views.py | `_stage_axis` (new) | new: window over stages, entries and goals with the one-day margin and the 32-day multi-project cap; `gantt_axis` call; ruler marks from goals | LLR-5721.2 |
| 6 | views.py | `_stage_gantt_rows` (new) | new: project span row, stage rows, task rows in stage task order, fold levels 0–4, task/stage/project labels and chips, selection reverse | LLR-5721.3, LLR-5722.1, LLR-5728.1, LLR-5729.1 |
| 7 | views.py | `_stage_cells` (new) | new: `┣━┫` bar, overrun `┅┫`, `◂`/`▸` clipping, the today-rule crossing, tone by display state | LLR-5722.2, LLR-5722.3, LLR-5729.4 |
| 8 | views.py | `_stage_state` / `_stage_chip` (new) | new: display state from `Stage.state`, dates and `entries.stage_blocked`; glyph, name tone and chip | LLR-5722.1, LLR-5729.4 |
| 9 | views.py | `_log_rows` / `_log_cells` / `_log_block_marks` / `_log_point_marks` (new) | new: LOG rule, per-stage/per-project rows with count chips, closed-entry marks, open-roadblock lanes and their labels/chips | LLR-5723.1–.4, LLR-5729.4 |
| 10 | views.py | `_roadblock_rows` / `_roadblock_row` (new) | new: OPEN ROADBLOCKS rule and counts, roadblock order, responsive row layout at ≥180 / 100–179 / <100 columns, owner column widening for `sin responsable`, follow-up cell, last note and stakeholders | LLR-5724.1–.4, LLR-5729.3 |
| 11 | views.py | `_ahead_line` (new) | new: AHEAD events, order, piece formats, fit to `width - 1` | LLR-5725.1–.2 |
| 12 | views.py | `_thread_lines` (new) | new: roadblock pick (selected else most urgent), THREAD rule, fact lines, stakeholder lines; absent below 45 rows | LLR-5726.1–.3 |
| 13 | views.py | `_is_finished` / `_goal_of` / `_retro_facts` / `_retro_rows` (new) | new: finished rule, project goal, RETRO rule/facts, resolved roadblock rows, `THE LOG, READ BACK`, the finished one-line | LLR-5727.3–.5 |
| 14 | views.py | `_stage_legend` / `_frame_rule` (new) | new: the pinned stage legend fitted to the width and the section rule helper | LLR-5728.2 |
| 15 | views.py | `_literal_cell` (new, beside `fit`/`escape` use) | new: strip C0/C1/DEL and read tab/newline as one space before plain-text fitting and escaping, shared by the new rows | LLR-5729.3 |
| 16 | app.py | `TaskboardApp.__init__` (`2819`) | add the stage-gantt selection state (`stage_sel`, the drawn keys cache) | LLR-5729.1, LLR-5727.2 |
| 17 | app.py | `TaskboardApp.refresh_view` (`4978`) | in the gantt view, when the scope holds a staged project, build the stage scope from the app's view state and paint `views.stage_gantt`, keeping its keys; shipped path untouched otherwise | LLR-5721.4, LLR-5727.1, LLR-5728.4, LLR-5729.1 |
| 18 | app.py | `TaskboardApp._stage_scope` (new) | new: the scope inputs (board or lens board, focus, selected row) handed to `views`; board provenance via `lens.origin` | LLR-5727.1, LLR-5727.2 |
| 19 | app.py | `TaskboardApp.action_cursor` (`3973`) | in the stage gantt move `stage_sel` over the drawn keys with clamp and repaint; shipped behaviour otherwise | LLR-5729.1 |
| 20 | app.py | `TaskboardApp._select_first` (`3877`) | in the stage gantt keep the selection on a drawn row (nearest ancestor when folded away) and mirror a task row to `selected_task_id`; shipped path untouched when no staged project | LLR-5729.1, LLR-5721.4 |
| 21 | app.py | `TaskboardApp.action_focus_cycle` (`5568`) | in the stage gantt cycle `F` over the scope's staged projects then off; shipped board projects otherwise | LLR-5727.2, LLR-5727.1 |
| 22 | app.py | `TaskboardApp.action_focus_exit` (`5586`) | in the stage gantt reset the stage selection when clearing search/focus; merge with incT3's lens-leave order (search → focus → lens) | LLR-5727.2, LLR-5729.1 |
| 23 | app.py | incT3's `enter_lens` / `leave_lens` / `set_scope` / `action_scope_pick` (not on base; arrive with batch 5) | reset the stage selection and keys when the scope changes; compose the lens board from the batch-5 sources | LLR-5727.1, LLR-5727.2 |
| 24 | app.py | `TaskboardApp._stage_sel_reset` (new) | new: clear/clamp the stage selection on a scope change or when its row leaves the scope | LLR-5729.1 |
| 25 | keymap.py | `KEYMAP` (beside the `[`/`]` rows) | add exactly `Key("less_than_sign", "<", "stage_move(-1)", "Stage−", views=("gantt",), group="task")` and `Key("greater_than_sign", ">", "stage_move(1)", "Stage+", views=("gantt",), group="task")` (R-E1-2); no other row | LLR-5729.2, LLR-5729.5 |
| 26 | app.py | `TaskboardApp.action_stage_move` (new) | new: move the selected task to the previous/next stage of its project ordered by the stages' starts (`>` from no stage to the first, `<` refuses), refuse at the ends and in a lens on another board's row with the exact messages, write one undo entry (`_snapshot`), report through `_outcome`, save; no-op with no task selected | LLR-5729.5 |

**Count:** 26 slice units in 3 source files (`views.py`, `app.py`, `keymap.py`), inside the
increment's budget of 4 (R-E1-1, R-E1-2). Unit 23 is batch 5's code, not on the base; its
scope-change hook lands with incG3 after the merge. `views.py` reads I-G1-1
(`models.project_stages`, `models.task_stage(project, task)`), I-G2-1
(`entries.project_entries`, `entries.open_roadblocks`, `entries.stage_blocked`,
`Roadblock.entry`) and `lens.origin` (I-T3-1) for board provenance; it writes nothing and
imports no strip/entry UI. `app.py` adds no key binding beyond the two generated from
`keymap.py`; `keymap.py` gains only the two `<`/`>` stage-move rows (R-E1-2). No change to
`models.py`, `entries.py` (incG2), `people.py`, `modals.py`, `strip.py`, `views.nav_model`,
`views.legend_entries` or `views.help_usage` (see §10). The stage-gantt selection is
`TaskboardApp.stage_sel` (the one selection, I-G3-1 view state); incG2's strip target reads it
on the stage gantt, and `selected_task_id` is set only on task rows (R-E1-4, G3 Q5).
`views.render_gantt`'s shipped body and `views._gantt_frame` are not rewritten: the stage
gantt is a new path beside them, and LLR-5721.4 pins the shipped frame's bytes on a scope with
no staged project.

## 7. Counts

9 HLR (HLR-5721..5729), 35 LLR (LLR-5721.1 … LLR-5729.5), 9 AT (AT-5721..5729), 40 TC
(TC-6381..TC-6420: one per LLR plus TC-6415 (LLR-5721.4), TC-6416 (LLR-5722.3), TC-6417
(LLR-5724.4), TC-6418 (LLR-5728.3), TC-6419 (LLR-5729.2)); 3 source files, 26 slice units.
Total requirements (HLR + LLR) = 44, inside the 25–45 range and below the 80 cap.

## 8. Amended or superseded canon requirements

| canon row | change | reason |
|---|---|---|
| **HLR-101 / LLR-101.1 / LLR-101.2** | In a scope holding a staged project, the gantt window is the stage window of LLR-5721.2 (stages, entries, goals, TODAY ±1 day; 32-day past cap when several projects); `gantt_axis` and `GANTT_SCALES` are still used. HLR-101/LLR-101.2 stand unchanged when the scope holds no staged project. | The stage gantt must show stage spans, past entries and the goal, which the open-task window does not hold (LLR-5721.2, LLR-5721.4). |
| **HLR-102 / HLR-207 / HLR-205 / LLR-101.3 / LLR-101.6 / LLR-207.1** | In the stage gantt, folding is the five fold levels of LLR-5728.1 (no group unfolding, no page/hint rows, no `+N not shown`); the project span row carries `▲n`/`✓n`. They stand unchanged when no staged project is in scope. | The gantt's drawn rows are projects → stages → tasks, not task groups; the prototype's fold 0–4 replaces group unfolding. |
| **HLR-103 / LLR-101.4** | Task and project rows keep the shipped due chip unchanged. A stage row's chip is its own: `✓` in `done` when done, else `<md end>` in `over` for blocked/late and `mut` otherwise (LLR-5722.1). | The stage row is new; its chip names the stage's end, not a task's due. |
| **HLR-104 / LLR-101.9 / LLR-101.6** | In the stage gantt the arrow-key order is the drawn selectable rows of LLR-5729.1 (projects, stages, tasks, open roadblock rows), and the selection heals to the nearest drawn ancestor when a fold hides it. HLR-104/LLR-101.9 stand unchanged when no staged project is in scope. | The stage gantt selects stages and roadblocks, which the task-only nav model does not hold. |
| **HLR-105 / LLR-101.10** | `gantt_columns` (the label/chip/field widths) stands unchanged. In the stage gantt the month row's label is `today <wmd today>` in `accent` and the day row's label is blank; the month row marks every active project's goal `◆` (not the selected task's project and milestones); the ruler cadence and `┃`/today rules are the shipped ones. | The prototype's ruler labels today and marks goals; the stage rows supply the selection. |
| **HLR-107 / LLR-102.4** | In the stage gantt there is no selection bracket echo on the day row and no selected-project label: the selection is the reverse-video row of LLR-5729.1. HLR-107 stands unchanged when no staged project is in scope. | The prototype draws no `⟦━⟧` echo over the stage rows; the task/stage row is the selection cue. |
| **HLR-108** | In the stage gantt `accent` also paints the AHEAD event dates and the THREAD's `+` stakeholder mark; the today labels, the focus role and every view title keep their roles; selection stays reverse video. HLR-108's other clauses stand. | The prototype's AHEAD dates and `+` are accent (LLR-5725.1, LLR-5726.3); naming the exception keeps HLR-108 true rather than silently broken. |
| **HLR-209 / LLR-209.1** | In the stage gantt the weekend background at k ≤ 1 is for Saturday/Sunday cells (`ax.weekends()`), with no calendar-holiday or per-country shading; the shipped gantt keeps HLR-209 as shipped. | The prototype's stage field uses the board-free `ax.weekends()`; per-task country shading has no slot in the stage rows and is not in this increment. |
| **HLR-602 / LLR-602.1 / HLR-4601** | In the stage gantt a milestone is a stage task row (mark, `gantt_milestone_cells`, chip), not the shared milestone lane row; there is no group milestone lane. They stand unchanged when no staged project is in scope. | Stage rows replace project groups; a project's goal is marked on the ruler and in AHEAD. |
| **HLR-006 / LLR-006.1** | A `/` query in the stage gantt applies to tasks and their projects only; stages, the LOG band, the lower half and the two search-bar rows keep the shipped bar rule (LLR-5727.6). | Keeps the shipped search contract on the new gantt. |
| **HLR-008 / LLR-008.1** | In the stage gantt `F` cycles the scope's staged projects then off (LLR-5727.2); the focus is still session state and a focus that leaves the scope drops. Kanban and the shipped gantt keep the shipped cycle. | The stage gantt's scope is projects with stages; cycling stage-less projects would empty the view. |
| **HLR-5628 / LLR-5628.3** (batch 5, `#` lens) | The lens stays on in the stage gantt as in the kanban and the shipped gantt; the stage gantt draws the lens's staged projects with `lens.origin` board provenance. A lens whose projects hold no stage falls to the shipped gantt (LLR-5721.4). | Batch 5's lens must reach the stage gantt's scope; the board mark and origin are read from I-T3-1. |
| **HLR-5624.5 / LLR-5624.5** (batch 5, board-wide refusals) | While a lens is on, a board-wide key (`a`, `p`, `P`, `f`, `X`, `O`, `L`, `I`, `K`/`J`) still refuses on any row of the stage gantt, with the lens's title; a selected stage/roadblock row has no task edit action. Row-edit key refusal applies when the selection is a task row (its origin decides own/foreign). | Stage and roadblock rows are selectable foreign rows; batch 5's refusal rule must cover them. |
| **LLR-5016.3** (no legend entry for an undrawn mark) | The stage gantt's pinned one-line legend is fixed by LLR-5728.2/Definitions; the `?` help's `legend_entries` stays the shipped gantt legend in this increment (open in §10). | Prevents the shipped `?` legend from being read as the stage gantt's legend; the pinned legend carries the stage vocabulary. |

## 9. Windows key delivery record (Windows first)

Interpreter read: `/home/javierg/github/taskboard/.venv/bin/python`; Textual 8.2.8 at
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`.

evidence read in the venv: `textual/drivers/win32.py:268-286` reads each `KEY_EVENT`'s
`uChar.UnicodeChar` and feeds the decoded characters to `XTermParser`; `textual/keys.py:341-355`
`_character_to_key` maps printable characters to key names; `KEY_TO_UNICODE_NAME` at `:219-224`.
Verified in the venv: `_character_to_key("#") == "number_sign"`, `("F") == "F"`, `("E") ==
"E"`, `("3") == "3"`, `("%") == "percent_sign"`, `("<") == "less_than_sign"`,
`(">") == "greater_than_sign"`.

| key | Textual binding | reaches the app on Windows Terminal? evidence | fallback |
|---|---|---|---|
| `3` | view('gantt') (`keymap.py:67`) | **Yes.** A plain digit through `uChar.UnicodeChar` → `XTermParser`; `_character_to_key("3") == "3"`. | palette `;` → `3 Gantt` (shipped) |
| `<` | `less_than_sign` → `stage_move(-1)` (`keymap.py`, R-E1-2) | **Yes.** On a Spanish/latam layout `<` is Shift+`,` and the console reports U+003C as the `UnicodeChar` of the comma key-down; the `dwControlKeyState and wVirtualKeyCode == 0` filter at `win32.py:273-276` drops modifier-only events, not the key event; `_character_to_key` yields `less_than_sign`. | palette `;` → `< Stage−` |
| `>` | `greater_than_sign` → `stage_move(1)` (`keymap.py`, R-E1-2) | **Yes.** On a Spanish/latam layout `>` is Shift+`.` and the console reports U+003E as the `UnicodeChar` of the period key-down; same path; `_character_to_key` yields `greater_than_sign`. | palette `;` → `> Stage+` |
| `#` | `number_sign` → `tag_lens` (batch 5, `ref-batch5/taskboard/keymap.py:146`) | **Yes.** On a Spanish/latam layout `#` is AltGr+3 and the console reports U+0023 as the `UnicodeChar` of the `3` key-down; the `dwControlKeyState and wVirtualKeyCode == 0` filter at `win32.py:273-276` drops modifier-only events, not the `3` event; `_character_to_key` yields `number_sign`. Same record as batch 5's §9. | palette `;` → `# Tags` |
| `F` | `F` → `focus_cycle` (`keymap.py:147`) | **Yes.** A plain letter through `uChar.UnicodeChar`; letters pass every terminal (commission rule). | palette `;` → `F Focus` |
| `E` | `E` → `entry_strip` (incG2, free today; added with incG2) | **Yes.** A plain letter; same `UnicodeChar` path. | palette `;` → `E Entry` |
| `↑`/`↓` | `up`/`down` (arrows, priority) | **Yes.** ANSI cursor sequences `ESC [ A`/`ESC [ B` parsed by `XTermParser`, the shipped arrows. | `k`/`j` |
| `k`/`j` | `k`/`j` (`up,k`/`down,j`) | **Yes.** Plain letters through `uChar.UnicodeChar`. | arrows `↑`/`↓` |
| `esc` | `escape` (`focus_exit`, lens leave) | **Yes.** `ESC` (U+001B) through `UnicodeChar`; shipped key on every screen. | none needed |
| `↵` | `enter` (shipped details / strip submit) | **Yes.** U+000D through `UnicodeChar`; `XTermParser` maps `enter`. | none needed |

On the Linux/kitty → herdr path with a latam layout the same printable characters arrive as
UTF-8 (`#`, `F`, `E`, `3`, `k`, `j`, `<`, `>`) and the kitty protocol reports the same key
names; arrows, `esc` and `↵` are unchanged. `<` and `>` depend on Shift on a latam layout (the
`,` and `.` keys); no other new key depends on Shift/Alt. The Windows CI job (`windows-latest`)
and the owner's manual checklist are the evidence for this record; a key that fails there
keeps its palette/letter fallback, never removed.

## 10. Questions for the conductor

1. **The old prototype's `_board_mark` condition in the merged lens.** The prototype draws `▌`
   when `scope_tag is not None` (any lens) or the project's board differs from the open
   board's. Proposed answer: keep that rule, reading board identity through `lens.origin`
   (I-T3-1): mark every project row of a lens (tag or `every board`), and in a non-lens scope
   only a project not on the open board; no mark for a focused project (LLR-5727.1).
2. **`?` help legend for the stage gantt.** `legend_entries("gantt")`/`help_usage("gantt")`
    still describe the shipped gantt (project span, echo, milestone lane), not the stage
    gantt's vocabulary; the stage gantt has its own pinned one-line legend (LLR-5728.2).
    Proposed answer: leave `?` help as shipped in incG3 (no views.legend_entries change) and
    hand the stage-gantt `?` legend to incG4 or the backlog; the pinned legend is the
    requirement's legend. Confirm whether the conductor wants it in incG3 instead (it would
    add slice unit `views.legend_entries`/`help_usage` and a stage-mode branch).
3. **A single-project scope with stage-less entries.** I-G2-1 allows `Entry.stage = None` and
    an unknown stage id; the prototype's single-project LOG band draws only entries whose
    stage is a stage of the project (they still count nowhere in the LOG; multi-project rows
    count all entries). Proposed answer: keep that — an entry with no/unknown stage is not in
    the single-project LOG rows (its open roadblock still appears in OPEN ROADBLOCKS, AHEAD
    and THREAD; a note/task entry with no stage is not in the LOG band). If incG2 guarantees
    every entry lands on a stage of its project, this is moot; otherwise an extra `(no stage)`
    LOG row could be added in a later increment. Confirm.
