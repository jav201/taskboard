# Requirements — taskboard — incD4, recent and the visual pass (batch 2026-12-11-batch-02)

E1 rulings: `.dev-flow/2026-12-11-batch-02/00-e1-rulings.md` (R-E1-16, R-E1-17, R-E1-18, the
settled points R-E1-40..R-E1-47, with R-E1-1, R-E1-6, R-E1-11, R-E1-13, R-E1-21..R-E1-23 and
R-E1-37 as the shipped behaviour this increment reads).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5504, HLR-5531..5538, LLR-553k.n, AT-5531..5536.
> - Test cases: one per LLR, in the order the LLRs are written, LLR-553k.n → TC-(5820 + the
>   LLR's ordinal), so LLR-5531.1 → TC-5821 … LLR-5538.5 → TC-5859 (the range 5821..5860, one
>   spare). Every TC id is printed beside its LLR.
>
> Base: `770eb64` (main `ae21177` plus the batch-3 CI record). Commission: `COMMISSION.md`
> (incD4). Builds on incD1 (URLs), incD2 (task destinations) and incD3 (waiting): every
> requirement below reads their state, none changes it.
> Rulings implemented here: R-E1-16 (the recent block), R-E1-17 (the pad's highlights),
> R-E1-18 (the rail's colours and the header); the settled points R-E1-40 (the stored project
> text), R-E1-41 (`alt+r` with nothing to point at), R-E1-42 (the block over an empty pad),
> R-E1-43 (counts follow the chosen destination), R-E1-44 (the unreadable-board suffix),
> R-E1-45 (newest first), R-E1-46 (the superseded shipped rows) and R-E1-47 (a pen on a first
> line).
>
> Every age, row text, rule width, header line and highlight row quoted in a threshold is read
> from `incD4/examples/examples.json`, produced by `examples/compute_examples.py` (run with the
> project interpreter from this folder; the script sets `HOME` to a temporary folder before it
> imports `taskboard`). None is typed by hand. The script's clock is the frozen now
> `2026-12-11T09:30:00` (a Friday); the tests run on the real clock and build their stamps from
> the same seconds-before-now offsets (`tests/capture_fixture.py:293`), so every quoted age comes
> out the same.

## 1. Scope

**In:**
- The `recent` block under the rail's notes: its dim rule, its `recent` heading, its five rows,
  their project names and ages, its hiding, and its taking the place of the shipped
  `✓ dumped <n>` line.
- `alt+r`, its seat in the pad's key row, and the cursor the Added list opens on.
- The pad's highlights through the pad's highlighter: each note's first line (bold, bright or in
  its pen's colour), a wait line, a URL, a divider line, and the pen colours `ink_highlights`
  keeps.
- The rail's colours: every destination, the `why` words, a loose note's line, and the dim
  `then → <destination>` line a waiting note shows (R-E1-37).
- The header's four counts and their tones, and the shipped unreadable-board suffix.
- Hostile stores and pads: an invalid `at`, a stamp past the seven-day keep, an unknown project
  id, a stamp later than now, a line over 2,000 characters, a character that cannot be UTF-8
  encoded.

**Not in (R-E1-1, commission):**
- URL detection, `↗ N links` and filing links (incD1, R-E1-6): reused, never re-implemented.
- The task destination's row text, appending to a task, its undo and its toast (incD2,
  R-E1-7..R-E1-10). The waiting line's text, `alt+w` and the store's first-seen date (incD3,
  R-E1-11..R-E1-15).
- The typed-date echo (incD5, R-E1-19..R-E1-20).
- Any re-layout: the pad's place and width, the rail's 50 cells, its narrow form, the hint row
  and the key bar's own degradation (R-E1-1).
- The Added list's body, order, keys and `enter` (shipped, Inc L); the mouse; tags across boards;
  the kanban project order.

**Definitions.**
- *Note*: a part of the pad between divider lines (`inbox.note_parts`). *Its first line*: the
  first line of the note that is neither blank nor an image line (`img: <name>`,
  `inbox.image_name`).
- *Wait line*, *waiting note*: R-E1-11 — a line starts with `wait` then a space or a colon, case
  ignored; the rest of the line is what it waits on.
- *Chosen destination*: the option the note would be filed to (incD2): `+ new project`, a project,
  or a task.
- *Loose note*: a note that does not wait and whose chosen destination is `+ new project`; the
  rail draws its `· loose — stays here` line (R-E1-18). Counts follow the chosen destination,
  never a weak hit, so `to file` + `waiting` + `loose` = the note count (R-E1-43).
- *To file*: a note that does not wait and whose chosen destination is a project or a task.
- *Filing*: one record of the store's `dumped` list (`inbox.DUMPED`, `inbox.py:60`). *Kept
  filing*: a filing whose `at` is a local stamp `YYYY-MM-DDTHH:MM:SS` no more than 604 800 s
  (7 days) before now — the same window `inbox.prune_dumped` (`inbox.py:330`) applies; a record
  later than now is kept, as that function keeps it.
- *Project of a filing*: the project on a readable board whose id is the filing's `project`; when
  no readable board has it, the project text the filing's record stored (`project`, `DUMPED`,
  `inbox.py:60`) stands in its place (R-E1-40). Such a name is drawn in the violet tone
  `#a78bfa`, the fallback colour the round-2 prototype uses (`v2_pad.py:315-317`).
- *`<age>`*: `just now`, `N min`, `N h`, `1 day` or `N days`, `N` a whole number (LLR-5533.*).
- *Tones* (`views.HEX`, `views.py:45-73`): bright `#e6edf7`, dim `#5b6675`, mut `#8b98a5`, ink
  `#e6edf3`, hd `#c9d4e0`, accent `#2dd4bf`, soon `#fbbf24`, sky `#38bdf8`, done `#3f9c6d`, and
  each project colour by name (`blue #60a5fa`, `green #4ade80`, `fuchsia #e879f9`, `indigo
  #818cf8`, `pink #f472b6`, `violet #a78bfa`).
- *Wide layout*: the capture view drawn at 100 cells or more; *narrow layout*: fewer
  (`CaptureView.on_mount`, `app.py:1637`). The rail's content is 48 cells wide in the wide
  layout (`#cap-rail-box { width: 50 }` + `padding: 0 1`, `app.py:1600-1601`).
- *Notices (exact):* none new. The recent block has no notice; a failure shows the shipped ones.

Every example below is computed at now `2026-12-11T09:30:00`; the frame quoted for the header's
eleven notes is the approved round-2 capture, `prototypes/capture_pad/shots/v2_pad/typical-196x62.txt`.

## 2. Source user story

- **US-5504.** As the board owner, I see what I filed recently and can jump to it to fix or
  reassign it, and the pad reads less flat.

## 3. High-level requirements

### HLR-5531 — the recent block under the rail's notes
- **Traceability:** US-5504 · COMMISSION incD4 · R-E1-16 · R-E1-42 · R-E1-46 · R-E1-1.
- **Statement:** The system shall draw a `recent` block under the rail's notes — a dim rule, the
  word `recent`, then its rows — only in the wide layout, in place of the shipped `✓ dumped <n>`
  line.
- **Validation:** `test` — the rail's text through the pilot.
- **Numeric pass threshold:** all LLR-5531.n thresholds.
- **Acceptance test(s):** AT-5531, AT-5532.
- **Negative control:** draw the shipped `✓ dumped 3` line and no block: TC-5824 RED.

### HLR-5532 — the last five filings, newest first
- **Traceability:** US-5504 · R-E1-16 · R-E1-40 · R-E1-45.
- **Statement:** The system shall list at most the five newest kept filings, newest first, each
  row as `✓ <task title> · <project> · <age>`, with the project in its project's colour.
- **Validation:** `test` — `recent_rows` at layer 0; the rail through the pilot.
- **Numeric pass threshold:** all LLR-5532.n thresholds.
- **Acceptance test(s):** AT-5531.
- **Negative control:** list the oldest kept filing first: TC-5826 RED.

### HLR-5533 — the age of each filing
- **Traceability:** US-5504 · R-E1-16 ("`just now`, `N min`, `N h` or `N days`").
- **Statement:** The system shall write each filing's age as `just now`, `N min`, `N h`, `1 day`
  or `N days`, from its stamp and now.
- **Validation:** `test` — `age_label` at layer 0; a row through the pilot.
- **Numeric pass threshold:** all LLR-5533.n thresholds.
- **Acceptance test(s):** AT-5531.
- **Negative control:** write `1 days` for one day: TC-5835 RED.

### HLR-5534 — the block hides when there is nothing to show
- **Traceability:** US-5504 · R-E1-16 ("The block is hidden when there are none").
- **Statement:** The system shall draw no `recent` block when the store holds no kept filing.
- **Validation:** `test` — `recent_rows` at layer 0; the rail through the pilot.
- **Numeric pass threshold:** all LLR-5534.n thresholds.
- **Acceptance test(s):** AT-5532.
- **Negative control:** draw the heading over an empty store: TC-5837 RED.

### HLR-5535 — `alt+r` opens the Added list on the newest filing
- **Traceability:** US-5504 · R-E1-16 ("`alt+r` opens the Added list view (`N`) with its cursor on
  the newest filed task") · R-E1-41.
- **Statement:** The system shall open the Added list on `alt+r` with its cursor on the newest
  kept filing's task, and show `alt+r recent` in the pad's key row.
- **Validation:** `test` — the keys through the pilot; the key row generated from the contract.
- **Numeric pass threshold:** all LLR-5535.n thresholds.
- **Acceptance test(s):** AT-5533.
- **Negative control:** open the list on its first row (the newest added task): TC-5839 RED.

### HLR-5536 — the pad's highlights
- **Traceability:** US-5504 · R-E1-17 · R-E1-47 · R-E1-6 (the URL token) · R-E1-11 (the wait
  line).
- **Statement:** The system shall draw each note's first line bold — in the bright tone, or in
  the pen's colour when a pen colour is on that line —, a wait line in the `soon` tone, a URL
  underlined and a divider line as the dim rule, keeping every pen colour `ink_highlights`
  computes.
- **Validation:** `test` — the pad's highlight map and its rendered lines; the view through the
  pilot.
- **Numeric pass threshold:** all LLR-5536.n thresholds.
- **Acceptance test(s):** AT-5534.
- **Negative control:** leave the first line in the ink tone and unbold: TC-5843 RED.

### HLR-5537 — the rail's colours and the loose line
- **Traceability:** US-5504 · R-E1-18 · R-E1-13 (a waiting note's line) · R-E1-37 (the
  `then →` line) · R-E1-43 (which notes are loose).
- **Statement:** The system shall draw each destination in its project's colour, the `why` words
  dim, and a loose note grey with `· loose — stays here`.
- **Validation:** `test` — the rail's painted tones through the pilot.
- **Numeric pass threshold:** all LLR-5537.n thresholds.
- **Acceptance test(s):** AT-5535.
- **Negative control:** keep the `why` words in the mut tone: TC-5852 RED.

### HLR-5538 — the header's state counts
- **Traceability:** US-5504 · R-E1-18 · R-E1-13 (the waiting count's place) · R-E1-33 (incD3's
  two-count head, replaced by these four counts) · R-E1-43 · R-E1-44 · LLR-4403.20.
- **Statement:** The system shall read the header `CAPTURE  <N> notes · <A> to file · <W>
  waiting · <L> loose`, each count in its state's tone, and end it with the unreadable-board
  suffix when a board cannot be read.
- **Validation:** `test` — `head_counts` at layer 0; the head row's painted cells through the
  pilot.
- **Numeric pass threshold:** all LLR-5538.n thresholds.
- **Acceptance test(s):** AT-5536.
- **Negative control:** keep `suggestions read every board` in the header: TC-5855 RED.

## 4. Low-level requirements

### 4.1 The block and its place (HLR-5531)

- **LLR-5531.1 — Ubiquitous.** The system shall start the recent block with a line of forty `─`
  cells, then a line holding `recent`.
  - Threshold: at 196x62 with one kept filing the rail's line after the notes is the forty-`─`
    rule (`examples.json` `rule.rule`) and the line after it reads `recent`
    (`examples.json` `recent_heading`); the same two lines at 100x30; 2/2.
  - *NC:* start at `recent` with no rule → the forty-`─` line is absent: RED. (TC-5821)
- **LLR-5531.2 — Ubiquitous.** The system shall draw the rule and the word `recent` in the dim
  tone `#5b6675`.
  - Threshold: every cell of the rule and of `recent` has the foreground `#5b6675`
    (`examples.json` `tones.dim`); 2/2.
  - *NC:* draw `recent` in the bright tone `#e6edf7` → those cells differ: RED. (TC-5822)
- **LLR-5531.3 — State.** While the capture view is narrower than 100 cells, the system shall
  draw no recent block.
  - Threshold: at 99x30 the rail's text holds no `recent` and no forty-`─` line; at 100x30 both
    appear; 2/2.
  - *NC:* draw the block in the narrow layout → `recent` appears at 99x30: RED. (TC-5823)
- **LLR-5531.4 — Ubiquitous.** The system shall draw no `✓ dumped` line in the rail, the recent
  block taking its place.
  - Threshold: with three kept filings the rail's text holds no `✓ dumped` and its last lines
    are the block's rows (R-E1-16 and R-E1-46 supersede LLR-4405.13, §8, whose test this
    increment re-baselines); 2/2.
  - *NC:* keep the shipped line → `✓ dumped 3` appears: RED. (TC-5824)
- **LLR-5531.5 — State.** While the pad holds no note and the store holds a kept filing, the
  system shall draw the recent block (R-E1-42: the block depends on the filings alone).
  - Threshold: an empty pad and one kept filing → the rail reads `no notes yet`, then the rule,
    `recent` and one row; 2/2.
  - *NC:* return after `no notes yet` (the prototype's early return, `v2_pad.py:345-347`) → no
    `recent`: RED. (TC-5825)

### 4.2 The five filings (HLR-5532)

- **LLR-5532.1 — Ubiquitous.** The system shall list at most the five newest kept filings,
  newest first.
  - Threshold: the example store's six kept filings (`examples.json` `recent.kept`) → five rows
    in the order of `recent.rows_text`, from `Arreglar el login · 3 min` to
    `Documentar la API · p-gone · 5 days`, and the sixth kept filing `Pintar las paredes`
    (`recent.omitted`) absent; 2/2. The store appends (`inbox.py:629`), so newest first is the
    pruned list read in reverse (R-E1-45).
  - *NC:* list oldest first → `Pintar las paredes` first and `Arreglar el login` absent: RED.
    (TC-5826)
- **LLR-5532.2 — Ubiquitous.** The system shall write each row as `✓ ` then the filing's task
  title, ` · `, the name of the filing's project, ` · ` and its age, cut to the rail's width and
  ending with `…` when longer.
  - Threshold: the six-filing store → the five texts of `recent.rows_text`; a row whose full text
    is 97 cells (`recent.long_full_len`) → `recent.long_row`, 48 cells
    (`recent.long_row_len`) ending with `…`; 6/6.
  - *NC:* separate the parts with ` | ` → no row matches: RED. (TC-5827)
- **LLR-5532.3 — If the filing's project id is on no readable board, then the system shall show
  the project text the filing's record stored, in the violet tone `#a78bfa` (R-E1-40).**
  - Threshold: `Documentar la API` with `p-gone` → `✓ Documentar la API · p-gone · 5 days`;
    `Regar los tomates` with `p-huerta` → `Huerta`; the two-record store `recent.unknown_text`,
    whose stored texts are `Huerta antigua` (no board holds it) and `p-huerta` → its two
    `rows_text` and the violet cells of `Huerta antigua` (`tones.violet`); 3/3.
  - *NC:* leave the project's place empty for an unknown id → the row reads
    `✓ Documentar la API ·  · 5 days`: RED. (TC-5828)
- **LLR-5532.4 — If a filing's `at` is not a valid local stamp, then the system shall leave it
  out of the block.**
  - Threshold: the six-filing store plus one record whose `at` is `yesterday` → the five example
    rows and no row for that record; 2/2.
  - *NC:* show the bad stamp with the age `?` → a `?` row appears: RED. (TC-5829)
- **LLR-5532.5 — If a filing's `at` is more than 604 800 s before now, then the system shall
  leave it out of the block.**
  - Threshold: the 8-day filing `Leer el libro` (`recent.dropped`) is absent, while a filing
    stamped 604 800 s before now (`ages.seven_days_604800s`) is kept and reads `7 days`; 2/2.
  - *NC:* keep the 8-day filing → six rows: RED. (TC-5830)
- **LLR-5532.6 — Ubiquitous.** The system shall draw each row's project name in that project's
  colour.
  - Threshold: `Portal cliente` cells `#60a5fa` (`tones.blue`), `Huerta` cells `#4ade80`
    (`tones.green`), `Coche` cells `#e879f9` (`tones.fuchsia`); 3/3.
  - *NC:* draw every project name in the ink tone `#e6edf3` → RED. (TC-5831)

### 4.3 The ages (HLR-5533)

- **LLR-5533.1 — Ubiquitous.** The system shall write `just now` for a filing stamped less than
  60 s before now.
  - Threshold: 30 s (`ages.now_30s`) → `just now`; 1/1.
  - *NC:* write `0 min` → RED. (TC-5832)
- **LLR-5533.2 — Ubiquitous.** The system shall write `N min` for a filing stamped from 60 s to
  less than 3 600 s before now, `N` the seconds rounded to the nearest minute.
  - Threshold: 60 s → `1 min`; 90 s → `2 min`; 180 s → `3 min`; 3 540 s → `59 min`
    (`ages.one_min_60s`, `ages.ninety_s_90s`, `ages.three_min_180s`,
    `ages.fiftynine_min_3540s`); 4/4.
  - *NC:* round the minutes down → 90 s reads `1 min`: RED. (TC-5833)
- **LLR-5533.3 — Ubiquitous.** The system shall write `N h` for a filing stamped from 3 600 s to
  less than 86 400 s before now, `N` the seconds rounded to the nearest hour.
  - Threshold: 3 600 s → `1 h`; 5 400 s → `2 h`; 82 800 s → `23 h` (`ages.one_hour_3600s`,
    `ages.ninety_min_5400s`, `ages.twentythree_h_82800s`); 3/3.
  - *NC:* round the hours down → 5 400 s reads `1 h`: RED. (TC-5834)
- **LLR-5533.4 — Ubiquitous.** The system shall write `1 day` for a filing one day old and
  `N days` for one older, `N` the seconds rounded to the nearest day.
  - Threshold: 86 400 s → `1 day`; 129 600 s → `2 days`; 172 800 s → `2 days`; 604 800 s →
    `7 days` (`ages.one_day_86400s`, `ages.thirty_six_h_129600s`,
    `ages.two_days_172800s`, `ages.seven_days_604800s`); 4/4.
  - *NC:* always write `N days` → one day reads `1 days`: RED. (TC-5835)
- **LLR-5533.5 — If a filing's stamp is later than now, then the system shall write `just now`.**
  - Threshold: a stamp 30 s after now (`ages.future_30s`) → `just now`; 1/1.
  - *NC:* write `-1 min` → RED. (TC-5836)

### 4.4 The hidden block (HLR-5534)

- **LLR-5534.1 — If the store holds no dumped record, then the system shall draw no rule, no
  `recent` and no row.**
  - Threshold: an empty store with three notes → the rail holds neither `recent` nor the
    forty-`─` rule, and its notes are unchanged; 2/2.
  - *NC:* draw the heading over an empty store → `recent` appears: RED. (TC-5837)
- **LLR-5534.2 — If every dumped record is more than 604 800 s before now, then the system shall
  draw no recent block.**
  - Threshold: one filing 8 days old (`recent.records[0]`, offset 691 200 s) → no `recent`; the
    same store with that filing's stamp moved to 604 800 s → the block; 2/2.
  - *NC:* decide on the unpruned list → `recent` appears over the stale store: RED. (TC-5838)

### 4.5 `alt+r` and the Added list (HLR-5535)

- **LLR-5535.1 — Event.** When `alt+r` is pressed in the capture view, the system shall open the
  Added list with its cursor on the row of the newest kept filing's task.
  - Threshold: a board whose task `Old one` (added 2026-01-01) is the newest filing while the
    task `Newer` (added 2026-02-01) is the list's first row → the Added list is the top screen
    and the painted cursor mark `▶` (`views.py:10135`) is on the line holding `Old one`, not on
    the line holding `Newer`; 2/2.
  - *NC:* open the list at its first row (`Newer`) → RED. (TC-5839)
- **LLR-5535.2 — Ubiquitous.** The system shall show `alt+r recent` in the pad's key row between
  `alt+o other` and `alt+n new project`.
  - Threshold: at 196x62 the key row holds `alt+d dump   alt+o other   alt+r recent   alt+n new
    project`; 1/1.
  - *NC:* leave `CAPTURE_KEYS` unchanged (`app.py:1352`) → `alt+r` absent: RED. (TC-5840)
- **LLR-5535.3 — If the store holds no kept filing, then the system shall open the Added list
  with its cursor on its first row, silently (R-E1-41: no notice).**
  - Threshold: an empty store and two added tasks → the Added list is the top screen, its cursor
    is on its first row, and no toast is raised; 1/1.
  - *NC:* do nothing when there is no filing → the capture view stays: RED. (TC-5841)
- **LLR-5535.4 — If the newest kept filing's task is not one of the list's rows, then the system
  shall open the list with its cursor on its first row, silently (R-E1-41).**
  - Threshold: a filing naming an archived task → cursor on the first row (the list hides
    archived tasks); a filing naming a deleted task → cursor on the first row; no toast either
    time; 2/2.
  - *NC:* raise on the missing row → the view does not open: RED. (TC-5842)

### 4.6 The pad's highlights (HLR-5536)

- **LLR-5536.1 — Ubiquitous.** The system shall draw each note's first line bold, in the bright
  tone `#e6edf7` when no pen colour is on that line and in the pen's colour otherwise (R-E1-47).
  - Threshold: the pad example's title rows 0, 3, 6 and 9 (`examples.json` `pad.titles`) → every
    cell of those rows is bold and `#e6edf7` (`tones.bright`), and the body rows 1, 4 and 8 are
    neither; the pen example's first line `::b:: Arreglar el login` (`pad.title_pen`) → the row
    is bold and no cell of it is `#e6edf7`; 5/5.
  - *NC:* leave the first line in the ink tone `#e6edf3` and unbold: RED. (TC-5843)
- **LLR-5536.2 — Ubiquitous.** The system shall draw a wait line in the `soon` tone `#fbbf24`
  across the whole line.
  - Threshold: the pad example's wait row 7 (`pad.waits`) → every cell `#fbbf24`
    (`tones.soon`), and the row, which also holds a URL, has no underlined cell (the wait tone
    wins over the URL span, `v2_pad.py:117-124`); the body row 4 (`sin fecha`) is not in
    `soon`; 2/2.
  - *NC:* draw the wait line in the ink tone → RED. (TC-5844)
- **LLR-5536.3 — Ubiquitous.** The system shall underline each URL token.
  - Threshold: the pad example's row 1 → the cells 4 to 35 inclusive (`pad.urls["1"]` is
    `[4, 36)`) are underlined and the row's other cells are not; 2/2.
  - *NC:* draw the URL without underline → RED. (TC-5845)
- **LLR-5536.4 — Ubiquitous.** The system shall draw a divider line the cursor is not on as the
  full-width `─` rule in the dim tone, and keep it out of the highlight map.
  - Threshold: the pad example's row 2 → `─` in every content cell, every cell `#5b6675`, and
    the pad's highlight map has no entry for row 2 (LLR-4402.6/.18); 2/2.
  - *NC:* put a pad span on the divider row → `_highlights[2]` is non-empty: RED. (TC-5846)
- **LLR-5536.5 — If a note's first line is also a wait line or holds a URL, then the system shall
  draw that line only as the first line.**
  - Threshold: row 3 (`wait @maria` as a note's first line) is bright and bold with no cell in
    `soon`; row 9 (a URL as a note's first line, which is the note's title, R-E1-23) is bright
    and bold with no cell underlined; 2/2. A pen on the first line is not suppressed: it keeps
    its hue and the line is bold (R-E1-47, LLR-5536.1 and LLR-5536.6).
  - *NC:* apply the URL underline to the first line too → row 9 has an underlined span: RED.
    (TC-5847)
- **LLR-5536.6 — Ubiquitous.** The system shall keep every pen colour `ink_highlights` computes,
  drawing the pad's spans beside them.
  - Threshold: the body line `nota ::b:: ask ::` (`pad.pen_line`) → the `ask` cells `#60a5fa`
    (`pad.pen_line.hex`) and the markers dim; a pen on a note's first line keeps its hue
    (R-E1-47): `::b:: Arreglar el login` (`pad.title_pen`) → its inner cells `#60a5fa`
    (`pad.title_pen.hex`), its marker cells `#5b6675` (`pad.title_pen.mark_hex`), the line bold
    and no cell bright; the pad example's title rows 6 and 9 still bright and bold; 3/3.
  - *NC:* compute the pad's spans without `ink_highlights` (`modals.py:588`) → no blue cells:
    RED. (TC-5848)
- **LLR-5536.7 — If a line is longer than 2 000 characters, then the system shall draw it
  without pad highlights.**
  - Threshold: a note whose body line is 2 001 characters and opens with a URL → no cell of that
    row is underlined, while the title row is still bright and bold; 2/2.
  - *NC:* highlight the long line → an underlined span appears: RED. (TC-5849)
- **LLR-5536.8 — If the pad's text holds a character that cannot be UTF-8 encoded, then the
  system shall draw the pad without highlights and keep it editable.**
  - Threshold: a pad holding `\ud800 x` → the capture view opens, no exception is raised, and a
    typed `y` still reaches the pad; 2/2.
  - *NC:* drop the guard `InkArea._build_highlight_map` keeps (`modals.py:627-631`) → the paint
    raises: RED. (TC-5850)

### 4.7 The rail's colours (HLR-5537)

- **LLR-5537.1 — Ubiquitous.** The system shall draw each destination in its project's colour:
  a project's name, and for a task destination the task's title with its project's name.
  - Threshold: a project destination `→ Huerta · Casa ▰▰▰` → the `Huerta` cells `#4ade80`
    (`tones.green`); a task destination `→ add to: Arreglar el login · Portal cliente ▰▰▰` → the
    task title's cells and the `Portal cliente` cells `#60a5fa` (`tones.blue`), and the `add to: `
    prefix `#2dd4bf` (`tones.accent`); 4/4. This is a note that does not wait: a waiting note's
    `then →` line is dim instead (R-E1-37, LLR-5537.4).
  - *NC:* draw the task title in the ink tone `#e6edf3` → RED. (TC-5851)
- **LLR-5537.2 — Ubiquitous.** The system shall draw the `why` words in the dim tone `#5b6675`.
  - Threshold: `why login · arreglar · portal` → every word's cells `#5b6675` (`tones.dim`),
    where the shipped rail draws them `#8b98a5` (`app.py:1466`); 2/2.
  - *NC:* keep the words in the mut tone → RED. (TC-5852)
- **LLR-5537.3 — Ubiquitous.** The system shall draw a loose note's entry as `· loose — stays
  here` in the dim tone, in place of its destination and `why` lines.
  - Threshold: `Comprar un regalo`, whose words no project shares → the entry's second line is
    `· loose — stays here` (`loose_line`) in `#5b6675`, with no `→` line and no `why` line; 2/2.
  - *NC:* draw `→ + new project` and `no project shares a word` → RED. (TC-5853)
- **LLR-5537.4 — State.** While a note waits, the system shall draw its wait line in place of
  both its destination and its loose line, with the dim `then → <destination>` line under it in
  the `why` line's place (R-E1-37).
  - Threshold: a waiting note whose words match nothing → one `⧗ waiting on @maria · since …` line
    in `soon` (R-E1-13), under it `then → + new project` in `#5b6675` (`tones.dim`), no
    `· loose — stays here` line and no `why` line; 3/3.
  - *NC:* draw both lines → RED. (TC-5854)

### 4.8 The header (HLR-5538)

- **LLR-5538.1 — Ubiquitous.** The system shall read the header `CAPTURE  <N> note(s) · <A> to
  file · <W> waiting · <L> loose`, `note` for one and `notes` otherwise.
  - Threshold: eleven notes → `header.eleven`; one note → `header.one`; no note →
    `header.empty` (`examples.json` `header`); 3/3.
  - *NC:* keep `suggestions read every board` (`app.py:1398`) → no header matches: RED.
    (TC-5855)
- **LLR-5538.2 — Ubiquitous.** The system shall draw each count in its state's tone: `<N> notes`
  in mut, `<A> to file` in accent, `<W> waiting` in soon, `<L> loose` in dim.
  - Threshold: `11 notes` cells `#8b98a5` (`tones.mut`), `6 to file` cells `#2dd4bf`
    (`tones.accent`), `1 waiting` cells `#fbbf24` (`tones.soon`), `4 loose` cells `#5b6675`
    (`tones.dim`); 4/4.
  - *NC:* draw `1 waiting` in mut → RED. (TC-5856)
- **LLR-5538.3 — Event.** When the pad's text changes, the system shall recount the pad's notes
  and their states on the repaint.
  - Threshold: four notes (two to file, one waiting, one loose) → press `alt+l` and type a fifth,
    loose note → the header reads `header.recount`
    (`CAPTURE  5 notes · 2 to file · 1 waiting · 2 loose`); 2/2.
  - *NC:* count once at mount → the header stays `4 notes`: RED. (TC-5857)
- **LLR-5538.4 — If a board's file is missing or unreadable, then the system shall end the
  header line with ` · <U> board not read`, `boards` for `U` greater than one, after the four
  counts (R-E1-44: the suffix stays after them and LLR-4403.20 keeps holding).**
  - Threshold: one board's file missing → `header.unread` (`… 1 loose · 1 board not read`); two
    missing → `header.unread_two` (`… · 2 boards not read`); 2/2.
  - *NC:* drop the suffix (as the prototype does, `v2_pad.py:252-264`) → RED. (TC-5858)
- **LLR-5538.5 — Ubiquitous.** The system shall count a note as waiting when it waits, as to
  file when it does not wait and its chosen destination is a project or a task, and as loose
  when it does not wait and its chosen destination is `+ new project` (R-E1-43).
  - Threshold: the round-2 frame's eleven-note pad → `header.eleven`
    (`11 notes · 6 to file · 1 waiting · 4 loose`); a note with a weak hit whose chosen
    destination is `+ new project` → loose; the three counts sum to the note count in both; 2/2.
  - *NC:* count any hit as to file (the prototype's rule, `v2_pad.py:246-249`) → that note adds
    one to `to file` and the loose count drops: RED. (TC-5859)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest over a board file in `tmp_path` (`app.run_test`), pressing
the real keys; `tests/conftest.py` already points `Path.home()` at a temporary folder
(`tests/conftest.py:26-35`), and `tests/capture_fixture.py` builds the boards and the store
there (`build_s` `:231`, `write_store` `:275`, `entry` `:268`, `ago` `:293`). The record stamps
are built from the offsets in `examples.json` (`recent.records[*].offset_s`), so every age comes
out as the example says. The fixtures' projects carry the colours the round-2 design gives
(`Portal cliente` blue, `Huerta` green, `Coche` fuchsia, `Ingest de datos` indigo, `Reforma`
pink; `prototypes/capture_pad/common.py:116-148`).

- **AT-5531** — the recent block. A board with the five example projects and tasks `t-0` … `t-6`,
  the store seeded with the seven example records (same titles, project ids and `task` ids), and
  a pad with two notes; press `n`:
  - the rail's lines after the notes are the forty-`─` rule, `recent`, then the five
    `recent.rows_text` in order;
  - `Pintar las paredes` and `Leer el libro` appear in no rail line, and no line holds
    `✓ dumped`;
  - the project names' cells carry their projects' colours (`Portal cliente` `#60a5fa`,
    `Huerta` `#4ade80`, `Coche` `#e879f9`).
  - Covers HLR-5531, HLR-5532, HLR-5533 (through the rows), LLR-5532.6.
- **AT-5532** — the block hides. Three runs over the same board:
  - an empty store → the rail holds no `recent` and no forty-`─` line;
  - a store whose only record is 8 days old → the same, no `recent`;
  - a pad with no note and one kept filing → `no notes yet`, the rule, `recent` and one row.
  - Covers HLR-5534, LLR-5531.5.
- **AT-5533** — `alt+r`. A board with task `Old one` added 2026-01-01 and task `Newer` added
  2026-02-01, and a store whose newest filing names `Old one`; press `n`, then `alt+r`:
  - the Added list is the top screen and its cursor row is `Old one`'s;
  - `↵` pops the list and the app is on the filing's board with `Old one` selected (the shipped
    `open_on_board`, `app.py:919`);
  - `esc` back, and the pad's text is unchanged.
  - Covers HLR-5535, LLR-5535.1.
- **AT-5534** — the pad's highlights. The pad seeded with `pad.lines`; press `n`:
  - rows 0, 3, 6, 9 bold and `#e6edf7`, rows 1, 4, 8 not bold;
  - row 7 every cell `#fbbf24`; row 1 cells 4 to 35 underlined; row 2 `─` only, `#5b6675`, and
    the pad's highlight map holds no entry for row 2;
  - a body line with a pen (`nota ::b:: ask ::`) shows `ask` in `#60a5fa`;
  - a pad whose first line is `::b:: Arreglar el login` (`pad.title_pen`) → the line is bold,
    `Arreglar el login` in `#60a5fa`, and no cell of it `#e6edf7` (R-E1-47).
  - Covers HLR-5536.
- **AT-5535** — the rail's colours. A board `Casa` with the projects `Huerta` and `Coche`, and a
  pad holding a note that names Huerta's words, a note that names the open task
  `Arreglar el login`, and a note that shares a word with nothing:
  - the project destination `Huerta`'s cells are `#4ade80`; the task destination's title and
    project cells `#60a5fa`;
  - the `why` words' cells are `#5b6675`;
  - the loose note's entry reads `· loose — stays here` in `#5b6675`, with no `→` line.
  - Covers HLR-5537.
- **AT-5536** — the header. A pad with four notes (two to file, one waiting, one loose):
  - the header reads `header.four` (`CAPTURE  4 notes · 2 to file · 1 waiting · 1 loose`) with
    the four tones;
  - `alt+l` and a fifth loose note typed → `header.recount`;
  - a run with one board's file missing → `header.unread`.
  - Covers HLR-5538.

## 6. Slice of functions to change (verified at file:line in this tree, base `770eb64`)

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | app.py | `pad_highlights(lines)` (new, beside `PadArea` `app.py:1548`) | new: the pad's span map — each note's first row (`note_parts` + `image_name`), a wait line (incD3's reading), a URL token (incD1's tokenisation); a first row that holds a pen gets the bold-only `pad.title_bold` span before the pen's spans, so its hue survives (R-E1-47); skips divider rows, lines over `INK_MAX_LINE` (2 000) and unencodable text | LLR-5536.1–.8 |
| 2 | G1 | app.py | `PadArea.__init__` (`1558`) | changed: register the pad's styles (`pad.title`, `pad.title_bold`, `pad.wait`, `pad.url`) beside the pen styles through the new `InkArea` parameter | LLR-5536.1–.3 |
| 3 | G1 | app.py | `PadArea._build_highlight_map` (new override) | new: `super()` (the pen map `ink_highlights` fills), then update with `pad_highlights`, guarded so a failure leaves no highlights | LLR-5536.5–.8 |
| 4 | G1 | app.py | `age_label(at, now)` (new) | new: the age ladder (`just now`, `N min`, `N h`, `1 day`/`N days`, half-even rounding, a future stamp `just now`) | LLR-5533.1–.5 |
| 5 | G1 | app.py | `recent_rows(entries, projects, now)` (new) | new: the pruned entries reversed, at most five, each title / project name or id / colour / age | LLR-5532.1, LLR-5532.3–.5, LLR-5534.1–.2 |
| 6 | G1 | app.py | `rail_rows` (`1425`) | changed: the recent block (rule, `recent`, rows) after the notes, wide only, in place of the `✓ dumped` line; the row text and its clipping; the loose line; the destination colours; the `why` words dim; the dim `then → <destination>` line in the `why` line's place for a waiting note (R-E1-37) | LLR-5531.1–.5, LLR-5532.2, LLR-5532.6, LLR-5537.1–.4 |
| 7 | G1 | app.py | `capture_head` (`1394`) | changed: the four counts and their tones, then the shipped unreadable-board suffix | LLR-5538.1, LLR-5538.2, LLR-5538.4 |
| 8 | G1 | app.py | `head_counts(rail_notes)` (new) | new: the pad's three states from the rail's notes as `_paint` builds them — waiting, to file (a project or a task), loose (`+ new project`) | LLR-5538.3, LLR-5538.5 |
| 9 | G1 | app.py | `CaptureView._paint` (`1761`) | changed: pass `head_counts` and the recent rows (from the lanes' projects and `inbox.dumped`) to `capture_head` and `rail_rows` | LLR-5531.1, LLR-5532.1, LLR-5538.3 |
| 10 | G1 | app.py | `CAPTURE_KEYS` (`1352`) | changed: `alt+r recent` between `alt+o other` and `alt+n new project` | LLR-5535.2 |
| 11 | G1 | app.py | `CaptureView.BINDINGS` (`1582`) | changed: `Binding("alt+r", "recent", "", priority=True)`; `alt+r` is free in `keymap.py` (no entry) and in every screen's bindings | LLR-5535.1 |
| 12 | G1 | app.py | `CaptureView.action_recent` (new) | new: open the Added list at the newest kept filing's task (`inbox.last_dump`), else at its first row | LLR-5535.1, LLR-5535.3, LLR-5535.4 |
| 13 | G1 | app.py | `AddedList.__init__` + `compose` (`1026`, `1037`) | changed: take an optional target (board path, task id) and place `sel` on its row after `added_rows`, else on row 0 | LLR-5535.1, LLR-5535.4 |
| 14 | G1 | modals.py | `InkArea.__init__` (`616`) | changed: an optional `extra_styles` map merged into the area's theme, so `PadArea` registers `pad.*` without a second tokeniser or a copied pen table | LLR-5536.1–.3 |

**Count:** 14 slice units in 2 source files (`app.py`, `modals.py`) — inside the increment's
budget of 4. One group: every unit is in the capture view's own screen or in the pad's area,
and `InkArea`'s new parameter is optional (its only caller is `PadArea`, plus the task form's
`InkArea` at `modals.py:965`, unchanged).

Reused unchanged: `ink_highlights` (`modals.py:588`) stays the one pen tokeniser; `prune_dumped`
(`inbox.py:330`), `last_dump` (`inbox.py:675`), `board_lanes` (`app.py:890`), `hit_text`
(`app.py:1377`), `PadArea.get_line` (`app.py:1562`), `note_parts`/`image_name`/`note_task`
(`inbox.py:173`, `145`, `275`), `AddedList._ordered` (`app.py:1058`), and the Added list's body
and keys.

The keys reach the action the way every capture key does: `CaptureView.BINDINGS` is the capture
view's own seat (the survey's §1: `alt+…` keys are not in `keymap.py`), and `CAPTURE_KEYS` is the
key row the view draws (`app.py:1352`, `:1782`). `alt+r` has no entry in `keymap.py:55-197`.

## 7. Counts

8 HLR (HLR-5531..5538), 39 LLR (LLR-5531.1..5538.5), 6 AT (AT-5531..5536), 39 TC
(TC-5821..5859); 2 source files, 14 slice units.

## 8. Rulings applied

R-E1-16 (the block, the rows, the ages, `alt+r`), R-E1-17 (the pad's highlights), R-E1-18 (the
rail's colours, the loose line, the header); the settled points R-E1-40 (the stored project text),
R-E1-41 (`alt+r` silently at the list's first row), R-E1-42 (the block over an empty pad), R-E1-43
(the counts follow the chosen destination), R-E1-44 (the suffix after the four counts), R-E1-45
(newest first), R-E1-46 (the superseded rows) and R-E1-47 (a pen on a first line keeps its hue);
R-E1-1 (no re-layout), R-E1-6 with R-E1-21..R-E1-23 (the URL token and the title rule, reused),
R-E1-11 (the wait line, reused), R-E1-13 (a waiting note's rail line, reused) and R-E1-37 (the
`then →` line, drawn here). R-E1-33 hands this increment the full four-count header. R-E1-2
(Windows first) has no branch here: this increment touches no platform path.

Where the rulings are silent, two decisions stand as the draft took them: an unreadable project's
row is drawn in the violet tone `#a78bfa` (the prototype, `v2_pad.py:315-317`) and a wait line
holding a URL keeps the `soon` tone, with no underlined cell (`v2_pad.py:117-124`).

**Supersessions (R-E1-46; re-baselined in THIS increment, the canon follows at the batch end):**
- LLR-4405.13 ("the wide rail shall end with `✓ dumped <n>  ·  alt+u undo  ·  kept 7 days`") —
  superseded by LLR-5531.4: the rail can end with only one of the two, and R-E1-16 puts the
  recent block there; the approved frame shows no `✓ dumped` line
  (`shots/v2_pad/typical-196x62.txt:38-46`). The undo key stays on the key row (`alt+u undo`) and
  `alt+u` is unchanged.
- LLR-4401.9 ("the head row shall read `CAPTURE  <n> notes · suggestions read every board`") —
  superseded by LLR-5538.1: R-E1-18 fixes the new header, and the frame carries it
  (`shots/v2_pad/typical-196x62.txt:1`). Its tests (`tests/test_capture_view.py:321-322`, `:2045`,
  `:2053`) are re-baselined in this increment, never weakened.
- LLR-4409.1 ("the pad shall colour the notes' colour spans live") is NOT superseded: R-E1-47 keeps
  a pen's hue on a first line, so TC-4631 (`tests/test_capture_view.py:1981-1992`) stays green.

## 9. Open questions and decisions

Nothing in R-E1-16..18 was impossible to implement, and the eight points the draft raised are now
settled by the conductor's rulings. None remains open. Each point, its ruling, and what the
requirement now says:

**Silent in the original ruling, settled since:**
1. **The project's name when its board cannot be read → R-E1-40.** The row shows the project text
   the filing's record stored, in the violet tone; LLR-5532.3 and the definition of *project of a
   filing* now say so, and `recent.unknown_text` proves the stored text is shown verbatim (never a
   lookup, never a blank).
2. **`alt+r` with nothing to point at → R-E1-41.** LLR-5535.3 and LLR-5535.4 open the Added list
   on its first row, silently; the thresholds now assert that no toast is raised.
3. **The recent block when the pad holds no note → R-E1-42.** The block depends on the filings
   alone; LLR-5531.5 draws it over an empty pad, and AT-5532's third run proves it.

**Where the ruling and the shipped law or the frame disagreed:**
4. **`to file` vs loose → R-E1-43.** Both are read from the chosen destination, so `A + W + L = N`
   always holds; LLR-5538.5 and the *loose note* definition carry it, and the frame's
   `6 to file · 1 waiting · 4 loose` comes out.
5. **The header's unreadable-board suffix → R-E1-44.** It stays after the four counts, so
   LLR-4403.20 (pinned by TC-4480) holds; LLR-5538.4 now cites the ruling.
6. **The frame's recent rows are oldest first → R-E1-45.** The real store appends (`inbox.py:629`),
   so reading it in reverse is newest first; LLR-5532.1 says so and the examples are computed that
   way. The prototype's fixture, not the frame's rule, was the outlier.
7. **The shipped `✓ dumped` line and the shipped head text → R-E1-46.** Both are superseded
   (LLR-5531.4, LLR-5538.1) and their tests are re-baselined in this increment; only the canon
   update waits for the batch end (§8).
8. **A pen colour on a note's first line → R-E1-47.** The pen keeps its hue and the line is bold;
   the bright tone is used only when no pen is on it. LLR-5536.1 states the tone rule, LLR-5536.5
   no longer claims the first line suppresses a pen, LLR-5536.6 keeps the hue, and TC-4631 needs
   no re-baselining.
