# Requirements — taskboard — incD3, waiting (`alt+w`) on the capture pad (batch 2026-12-11-batch-02)

E1 rulings: `.dev-flow/2026-12-11-batch-02/00-e1-rulings.md` (R-E1-11 … R-E1-15, then the rulings
on the drafts' questions R-E1-31 and R-E1-33 … R-E1-39; R-E1-1 and R-E1-2 hold for the whole
batch). Commission: `COMMISSION.md` (incD3).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5503, HLR-5521..5526, LLR-5521.n..5526.n, AT-5521..5527,
>   TC-5781..5799, TC-5801..5815.
> - Base: `770eb64` (the commission's base). Slice line numbers verified on this tree.
> - Every computed date, day count, rail label, `then →` row and cut row is read from
>   `incD3/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root; the script imports
>   the shipped `suggest.WORD_RE`, `suggest.corpus`/`suggest_all`/`options` (the pad's mixed list,
>   I-D2-1, R-E5-5), `models.strip_controls`, `inbox.note_task`, `inbox.entry_for`,
>   `views.GRID_MONTHS`, `app.capture_head` and `app.hit_text`, and Fixture F from
>   `tests/capture_fixture.py`, and mirrors the ruling's wait-line reading, the rail's
>   `Text.truncate(…, overflow="ellipsis")` and the header's waiting token). None is typed by
>   hand. TODAY for every threshold is Friday 2026-12-11 unless a row names another.

## 1. Scope

**In:**
- The wait state as plain text in a note: what counts as a wait line (leading spaces ignored,
  R-E1-35) and what it waits on (R-E1-11).
- `alt+w`: append the line, place the cursor, refuse on a note that already waits (R-E1-12).
- The rail's waiting line in the `soon` tone in place of the note's destination, the dim
  `then → <destination>` line in place of the `why` line (R-E1-37), the `alt+o` cycle of a waiting
  note's chosen option (R-E1-39), and the header's waiting count (R-E1-13, R-E1-33).
- The first-seen date in the inbox store, its drop when the note leaves the pad, the lenient
  reading of a hostile store, and a date after today read as today (R-E1-14, R-E1-38).
- Filing a waiting note: the task is created (or updated) `blocked` with the wait line in its
  notes, save when the wait line is the note's title line (R-E1-15, R-E1-36).
- Undo of that filing, with the pre-filing `blocked` state in the record and the gone-task
  wording (R-E1-34 as amended by R-E3-4, R-E1-31). The undo paths themselves are incD2's
  (R-E3-5): incD3 requires the record, the comparison and the text.

**Not in (commission, rulings):**
- The clipboard, image paste, and URLs/links (incD1).
- The append-to-an-existing-task mechanics, the mixed ranked list and the undo of an append
  (incD2); incD3 only requires the `blocked` flag on that path (LLR-5525.2) and its restore when
  that append is undone (LLR-5525.4) — incD2 carries both.
- The undo's code, its notices and the re-baseline of the shipped test that pins the old
  wording (`tests/test_capture_view.py:1696-1705`): incD2's (R-E3-5).
- The `recent` block, the pad's highlights, the rail's colours and `loose`, and the header's
  `to file` / `loose` counts (incD4).
- The typed-date echo (incD5).
- The mouse, and any re-layout of the pad (R-E1-1).

**Definitions.**
- *Note*: a part of the pad's text between divider lines, as the shipped `inbox.note_parts` reads
  it; its *title line* is the visible text of its first line that is not an `img:` line and is
  not blank (`inbox.note_task(note).title`).
- *Wait line*: a line which, with its leading spaces removed, has `wait` as its first four
  characters in any case, followed immediately by one space or one colon (R-E1-35). `<rest>` is
  what follows that one separator, with control characters removed (the pad's own rule,
  `models.strip_controls`: C0 and C1 bytes and DEL, except tab and newline) and outer whitespace
  stripped.
- `<who>`: the first `@handle` of `<rest>` (`@` then the shipped `suggest.WORD_RE` segments),
  when `<rest>` holds one; else `<rest>` itself. `<who>` may be empty.
- *A note waits* when at least one of its lines is a wait line; a note with several uses the first
  in line order.
- *The cursor's note*: the note the pad's own rule returns for the cursor's row
  (`inbox.note_at`, `inbox.py:203`) — a row on a divider line belongs to the note directly above
  it; there is none when no note lies above.
- *The note's destination*: the note's chosen option as `CaptureView.chosen` (`app.py:1738`) yields
  it — a `suggest.Hit` (a project) or `None` (`+ new project`).
- `<Mon D>`: the three-letter month name and the day without a leading zero — `Dec 9`, `Nov 28`.
  It is built from the app's locale-free table, `views.GRID_MONTHS[month - 1]` and `str(day)`
  (`views.py:1033`, the one source the shipped date chips read, `views.py:1056`); never
  `strftime("%b")`, which follows the process locale (E3-incD3-8).
- `<N> day|days`: `<N> day` when N is 1, `<N> days` otherwise (the round-2 prototype's
  `_wait_label`, `prototypes/capture_pad/v2_pad.py:276`); `<N>` is the whole days from the
  first-seen date to TODAY, `0` when they are the same day and `0` for a first-seen date after
  TODAY, which reads as TODAY (R-E1-38).
- *The since label*: `since <Mon D> (<N> day|days)`, what the pure
  `inbox.wait_since_label(first_seen, today) -> str` returns (`inbox.py`, new; `_paint` calls it
  and hands the label to the rail, so the arithmetic has one home and is tested at layer 0,
  E3-incD3-3).
- `<wait key>`: the note's title line, a newline, then its wait line with its leading spaces
  removed and its control characters stripped (both as the pad holds them after the control
  rule) — e.g. `Confirmar el presupuesto\nwait @maria`. One builder, `inbox.wait_key(text) -> str |
  None` (`inbox.py`, new), is what both the rail's lookup and `write_pad` call (E3-incD3-6). Two
  notes whose title line and wait line are the same share one key; this is accepted — a note whose
  title line is itself a wait line keys as `wait @maria\nwait @maria` whatever its body,
  `wait @maria\nmañana` and `wait @maria\nluego` included (E3-incD3-10, `examples.json`
  `wait_keys`).
- *Store wait entry*: the inbox store's `wait_seen` object, mapping each `<wait key>` to its
  first-seen `<ISO date>` (`YYYY-MM-DD`). It is absent when it holds no entry, like
  `divider_notice`. The store's other keys (`version`, `pad`, `dumped`, `divider_notice`) keep
  their shipped shape.
- *The rail's width*: 48 cells when the view is at least 100 columns wide, else the view's width
  minus 2 (`app.py:1779`).
- `<soon tone>`: the palette's `soon` hue, `#fbbf24` (`views.HEX["soon"]`, `views.py:69`).
  *`<dim>`* is the palette's `dim` hue, `#5b6675` (`views.HEX["dim"]`, `views.py:48`).
- *Notices (exact):* `This note already waits.`, `No note under the cursor.` (the pad's shipped
  refusal for an action with no note under the cursor, `app.py:1934`) and, for the undo of a
  filing whose task is gone, `<task title> is gone — the note is back in the pad.` (R-E1-31;
  every undo path and that notice are incD2's, R-E3-5 — incD3 requires the text and changes no
  undo code).

TODAY for every threshold is Friday 2026-12-11 (`examples.json` `today`).

## 2. Source user story

- **US-5503.** As the board owner, I let a note wait on someone or something — a `wait` line I type,
  or `alt+w` — and I see who it waits on, since when, and where it will go; filing it later creates
  the task blocked, with the wait line kept, and `alt+u` puts it back.

## 3. High-level requirements

### HLR-5521 — the wait state is plain text in the note
- **Traceability:** US-5503 · R-E1-11 · R-E1-35.
- **Statement:** The system shall read a note as waiting when one of its lines, with leading
  spaces ignored, starts with `wait` (case ignored) followed by one space or one colon, and take
  what it waits on from that line's rest.
- **Validation:** `test` — the note-reading helpers at layer 0; the rail through the pilot.
- **Numeric pass threshold:** all LLR-5521.n thresholds.
- **Acceptance test(s):** AT-5522.
- **Negative control:** require `wait` at the line's start in lower case only: `Wait: the quote
  from the vendor` is not waiting → TC-5781 RED.

### HLR-5522 — `alt+w` writes the wait line
- **Traceability:** US-5503 · R-E1-12 · R-E1-1 · R-E1-2.
- **Statement:** The system shall append the line `wait ` at the end of the cursor's note and move
  the cursor after it on `alt+w`, change nothing and say `This note already waits.` on a note that
  already waits, and leave the pad's key row as it is.
- **Validation:** `test` — the key through the pilot (`alt+w` as a real terminal delivers it).
- **Numeric pass threshold:** all LLR-5522.n thresholds.
- **Acceptance test(s):** AT-5522.
- **Negative control:** ignore `alt+w` in the pad: no line is appended → TC-5786 RED.

### HLR-5523 — the rail's waiting line, its destination line and the header's count
- **Traceability:** US-5503 · R-E1-13 · R-E1-33 · R-E1-37 · R-E1-39 · R-E1-1.
- **Statement:** The system shall draw a waiting note's rail line as `⧗ waiting on <who> · since
  <Mon D> (<N> day|days)` in the `soon` tone in place of its destination, draw a dim
  `then → <destination>` line under it in place of its `why` line, move its chosen option on
  `alt+o` with that line following, and count the pad's waiting notes in the capture header as
  ` · <W> waiting`.
- **Validation:** `test` — the rail's rows and styles, and the header, through the pilot.
- **Numeric pass threshold:** all LLR-5523.n thresholds.
- **Acceptance test(s):** AT-5521.
- **Negative control:** draw the suggestion's `→ …` line for a waiting note: the `⧗` line is absent
  → TC-5793 RED.

### HLR-5524 — the first-seen date in the inbox store
- **Traceability:** US-5503 · R-E1-14 · R-E1-38.
- **Statement:** The system shall keep the first date each `<wait key>` was seen in the store,
  count the days since it, drop an entry when its note leaves the pad, read a missing or hostile
  store leniently as "seen today", and read a stored date after today as today.
- **Validation:** `test` — `Inbox.load` / `Inbox.write_pad` at layer 0; the pad and the rail through
  the pilot.
- **Numeric pass threshold:** all LLR-5524.n thresholds.
- **Acceptance test(s):** AT-5523, AT-5525.
- **Negative control:** rewrite the stored date on every pad write: a note seen Dec 9 reads
  `(0 days)` after a write → TC-5797 RED.

### HLR-5525 — filing a waiting note blocks its task
- **Traceability:** US-5503 · R-E1-15 · R-E1-36.
- **Statement:** The system shall write the task a waiting note is filed into with `blocked` on,
  and keep the wait line among the task's notes when the task is created for it and that line is
  not the note's title line.
- **Validation:** `test` — `dump_note` at layer 0; the keys and the board file through the pilot.
- **Numeric pass threshold:** all LLR-5525.n thresholds.
- **Acceptance test(s):** AT-5524, AT-5526.
- **Negative control:** create the task with `blocked` off: the board's new task reads
  `"blocked": false` → TC-5806 RED.

### HLR-5526 — undo of a waiting note's filing
- **Traceability:** US-5503 · R-E1-34 · R-E3-4 · R-E3-5 · R-E1-31.
- **Statement:** The system shall let the undo of a waiting note's filing (the undo path incD2
  owns) carry the pre-filing `blocked` state in the record, compare the created task with the
  state the filing wrote, and put the note back in the pad with
  `<task title> is gone — the note is back in the pad.` when the task has gone.
- **Validation:** `test` — `inbox._unchanged` and `inbox.undo_dump` at layer 0; `alt+u` through the
  pilot.
- **Numeric pass threshold:** all LLR-5526.n thresholds.
- **Acceptance test(s):** AT-5527.
- **Negative control:** compare the task with the shipped expected one, `blocked` off (the shipped
  `_unchanged`, `inbox.py:983-995`): the undo answers `changed` and the task stays → TC-5813 RED.

## 4. Low-level requirements

### 4.1 The wait state (HLR-5521)

- **LLR-5521.1 — Ubiquitous.** The system shall treat a note as waiting when one of its lines,
  with its leading spaces removed, starts with `wait` (any case) followed immediately by one
  space or one colon.
  - Threshold: `wait @maria`, `Wait: the quote from the vendor`, `wait:the quote` and
    `  wait @maria` (two leading spaces, R-E1-35) each make the note wait; 4/4
    (`examples.json` `who_examples`).
  - *NC:* recognise `wait` in lower case only → `Wait: the quote from the vendor` does not wait:
    RED. (TC-5781)
- **LLR-5521.2 — State.** While the capture pad holds a waiting note whose wait line's `<rest>`
  holds an `@handle`, the system shall take that handle as `<who>`.
  - Threshold: `wait @maria` → `@maria`; `wait ask @maria, now` → `@maria` (the trailing comma is
    not part of the handle); 2/2.
  - *NC:* take the whole rest → `<who>` is `ask @maria, now`: RED. (TC-5782)
- **LLR-5521.3 — State.** While the capture pad holds a waiting note whose wait line's `<rest>`
  holds no `@handle`, the system shall take `<rest>` itself as `<who>`.
  - Threshold: `Wait: the quote from the vendor` → `the quote from the vendor`;
    `wait:the quote` → `the quote`; `WAIT: pay now` → `pay now`; `wait ` → `` (empty); 4/4.
  - *NC:* keep the `wait`/colon prefix in `<who>` → `<who>` reads `wait: the quote…`: RED.
    (TC-5783)
- **LLR-5521.4 — State.** While the capture pad holds a note with more than one wait line, the
  system shall read the first one in line order.
  - Threshold: `a\nwait @maria\nwait @dan` → `<who>` `@maria`; the second line alone → `@dan`;
    2/2.
  - *NC:* read the last wait line → `<who>` is `@dan`: RED. (TC-5784)
- **LLR-5521.5 — If a wait line holds a control character other than a tab, then the system shall
  read its `<wait key>` and its `<who>` with that character removed.**
  - Threshold: `wait: pay\x07 now` → the line reads `wait: pay now` and `<who>` `pay now`
    (`examples.json` `control_example`); a note `Pagar\nimg: recibo.png\nwait: pay\x07 now` gives
    the key `Pagar\nwait: pay now`; 2/2.
  - *NC:* keep the BEL in the key → the key holds `pay\x07 now`: RED. (TC-5785)
- **LLR-5521.6 — If no line of a note starts with `wait` (any case) followed immediately by one
  space or one colon, then the system shall treat the note as not waiting.**
  - Threshold: `waiting @maria`, `wait,@maria`, `wait\t@maria` (a tab after `wait`) and a bare
    `wait` each leave the note not waiting; 4/4 (`examples.json` `who_examples`, where a `null`
    `who` is "does not wait"). A line with leading spaces before `wait` does wait (LLR-5521.1,
    R-E1-35).
  - *NC:* match `wait` as a bare prefix → `waiting @maria` waits: RED. (TC-5809)

### 4.2 `alt+w` (HLR-5522)

- **LLR-5522.1 — Event.** When `alt+w` is pressed while the cursor's note does not wait, the system
  shall append a line `wait ` after that note's last non-blank line and move the cursor to the end
  of the new line.
  - Threshold: pad `Pintar las paredes\nantes del viernes`, cursor in the note → the pad reads
    `Pintar las paredes\nantes del viernes\nwait ` and the cursor is at row 2, column 5 (after
    `wait `); a note whose last line is `img: recibo.png` gains the line after the image line;
    2/2.
  - *NC:* append the line without its trailing space → the pad ends `\nwait` and the cursor column
    is 4: RED. (TC-5786)
- **LLR-5522.2 — Event.** When `alt+w` is pressed while the cursor's note already waits, the
  system shall change no text and show the notice `This note already waits.`
  - Threshold: pad `Confirmar el presupuesto\nwait @maria`, `alt+w` → the pad is byte-identical and
    one notice reads `This note already waits.`; `wait ` alone (just typed) is a wait line, so a
    second `alt+w` also refuses; 2/2.
  - *NC:* append a second `wait ` → the pad holds two `wait` lines: RED. (TC-5787)
- **LLR-5522.3 — State.** While the project-name field is open, the system shall change nothing
  for `alt+w`.
  - Threshold: `alt+n` on a note (the field open), `alt+w` → no line is appended, no notice, and
    the field stays open; 1/1.
  - *NC:* act on the pad while the field has the focus → a `wait ` line appears: RED. (TC-5788)
- **LLR-5522.4 — If no note is under the cursor, then the system shall change nothing and show
  `No note under the cursor.`**
  - Threshold: an empty pad → the notice, the pad unchanged; the pad `____\nb` with the cursor on
    the divider row 0 (no note above it) → the notice, the text unchanged; 2/2.
  - *NC:* write the line into the pad at an empty pad's only row → the pad gains `wait `: RED.
    (TC-5789)
- **LLR-5522.5 — State.** While the capture pad is open, the system shall keep its key row at the
  shipped nine entries, without an `alt+w` entry.
  - Threshold: at 118×30 the key row equals `keymap.key_line(CAPTURE_KEYS, 116).plain` with the
    shipped `CAPTURE_KEYS` (`app.py:1352`) and holds no `alt+w`; 1/1.
  - *NC:* add `("alt+w", "wait")` to `CAPTURE_KEYS` → the row changes: RED. (TC-5790)

### 4.3 The rail and the header (HLR-5523)

- **LLR-5523.1 — State.** While the rail shows a waiting note, the system shall draw, where that
  note's destination line would be, the cursor marker (`▌` on the cursor's note, a space
  otherwise), two spaces, then `⧗ waiting on <who> · since <Mon D> (<N> day|days)`.
  - Threshold: `Confirmar el presupuesto\nwait @maria`, first seen 2026-12-09, rail width 48, the
    cursor on another note → the row reads
    `   ⧗ waiting on @maria · since Dec 9 (2 days)` (`examples.json` `wait_row.plain`); with the
    cursor on it, `▌  ⧗ waiting on @maria · since Dec 9 (2 days)` (`wait_row.cursor`); 2/2.
  - *NC:* use `→` instead of `⧗` → the row reads `   → waiting on …`: RED. (TC-5791)
- **LLR-5523.2 — State.** While the rail shows a waiting note, the system shall draw the waiting
  line's text in the `soon` tone.
  - Threshold: on the row of LLR-5523.1 every span from `⧗` to the closing `)` has the colour
    `#fbbf24`; the cursor marker keeps the accent `#2dd4bf`; 2/2.
  - *NC:* draw the line in the `mut` hue (`#8b98a5`) → the spans' hex differs: RED. (TC-5792)
- **LLR-5523.3 — State.** While a note waits, the system shall not draw its destination line.
  - Threshold: fixture F's `N1` + `\nwait @maria` — a waiting note the pad offers three options
    for (the open task `Question bank` in the project `Eval harness`, the project `Eval harness`
    of board `Client A`, the open task `Pilot rollout` in `Steering committee`; `examples.json`
    `scores.n1_wait`) — shows the waiting line and no `→ ` line; fixture F's `N2` (it scores
    `Module 4 · Volumes` and does not wait) still shows its `→ ` line (`scores.plain`); 2/2.
  - *NC:* draw both lines → the rail holds a `→ ` line for the waiting note: RED. (TC-5793)
- **LLR-5523.4 — State.** While the pad holds at least one waiting note, the system shall show
  ` · <W> waiting` in the capture header directly after the note count, `<W>` the number of
  waiting notes, and with no waiting note it shall show no `waiting` token (R-E1-33).
  - Threshold: one waiting note at 118×30 → the header reads
    `CAPTURE  1 note · 1 waiting · suggestions read every board` (`examples.json` `head.one`);
    two → `head.two`; no waiting note → `head.none`, which holds no `waiting`; 3/3. The unread
    suffix (` · <N> board not read`) keeps its shipped place after them (`capture_head`,
    `app.py:1400-1401`).
  - *NC:* show the token at zero waiting notes (`0 waiting`) → the header holds `waiting` where
    `head.none` has none: RED. (TC-5794)
- **LLR-5523.5 — If the waiting line is wider than the rail's width, then the system shall cut it
  to that width with `…` as its last cell.**
  - Threshold: `<who>` = `the signed quote from the vendor, with the taxes already included`, first
    seen 2026-12-11, rail width 48 → the row reads
    `   ⧗ waiting on the signed quote from the vendo…` (`examples.json` `truncated_row.row`, 48
    cells); 1/1.
  - *NC:* draw the whole line → the row is 105 cells and ends with `)`: RED. (TC-5795)
- **LLR-5523.6 — State.** While the rail shows a waiting note, the system shall draw under its
  waiting line, where its `why` line would be, the cursor marker, two spaces, `then → `, then the
  note's destination as `hit_text` draws it, cut to the rail's width, every cell of the line in
  the `<dim>` tone `#5b6675`, and shall draw no `why` line for that note (R-E1-37).
  - Threshold: fixture F's `N1` + `\nwait @maria` — the waiting note the pad offers three options
    for (LLR-5523.7), its chosen (top) one the open task `Question bank` in the project
    `Eval harness` (I-D2-1's mixed list, R-E5-5) — → the row reads
    `   then → add to: Question bank · Eval harness …` (`examples.json` `then_row.hit`, 48 cells:
    the rail's width cuts the destination, `…` its last cell); with the cursor on it,
    `then_row.cursor`; a waiting note that scores no project, `Confirmar el presupuesto\nwait
    @maria`, → `then_row.new`; 3/3.
  - *NC:* keep the destination's `why` line → the row reads `    why …` and no `then →` line is
    drawn: RED. (TC-5810)
- **LLR-5523.7 — Event.** When `alt+o` is pressed while the cursor's note waits, the system shall
  move that note's chosen option to the next one and draw the `then →` line for the new
  destination (R-E1-39).
  - Threshold: fixture F's `N1` + `\nwait @maria`, whose options are three (R-E5-5, `examples.json`
    `then_row.options`): the open task `Question bank` (`hit`, chosen), the project `Eval harness`
    of board `Client A` (`other`), then the open task `Pilot rollout` (`next`); `alt+o` → the
    pad's text is byte-identical and the `then →` row reads
    `   then → Eval harness · Client A ▰▰▰` (`then_row.other`); pressing once per option passes
    through `   then → add to: Steering committee · Pilot ro…` (`then_row.next`) and wraps back to
    `then_row.hit` (`then_row.wrap`); 2/2.
  - *NC:* return early from `alt+o` on a waiting note → the row still names `Eval harness`: RED.
    (TC-5811)

### 4.4 The first-seen date (HLR-5524)

- **LLR-5524.1 — State.** While the store holds a wait entry for a waiting note's `<wait key>`,
  the system shall show that entry's date and the age of it as
  `inbox.wait_since_label(first_seen, today)` — `since <Mon D> (<N> day|days)`.
  - Threshold: an entry `2026-12-09` → `wait_since_label(2026-12-09, TODAY)` is
    `since Dec 9 (2 days)`; `2026-12-10` → `since Dec 10 (1 day)`; `2026-11-28` →
    `since Nov 28 (13 days)`; `2026-12-11` → `since Dec 11 (0 days)`; 4/4 (`examples.json`
    `wait_since`, `days_since`, `mon_d`).
  - *NC:* count the days inclusive of both ends → Dec 9 reads `(3 days)`: RED. (TC-5796)
- **LLR-5524.2 — Event.** When the pad is written and holds a waiting note whose
  `inbox.wait_key(pad text)` has no store entry, the system shall record today's date for that
  key.
  - Threshold: a store with no `wait_seen` and the pad `Confirmar el presupuesto\nwait @maria` →
    after the pad write the store holds `{"wait_seen": {"Confirmar el presupuesto\nwait @maria":
    "2026-12-11"}}` (`examples.json` `store_example`); a key that already has `2026-12-09` keeps
    it; the two notes `wait @maria\nmañana` and `wait @maria\nluego` (a title line that is a wait
    line) share the one key `wait @maria\nwait @maria` (`examples.json` `wait_keys`), so one entry
    covers both — the collision is accepted and the older date wins (E3-incD3-10); 3/3.
  - *NC:* overwrite the stored date with today on every write → the entry reads `2026-12-11`: RED.
    (TC-5797)
- **LLR-5524.3 — State.** While the store holds no entry for a waiting note's `<wait key>`, the
  system shall show today as its date and `0 days`.
  - Threshold: no `wait_seen` in the store → `wait_since_label(TODAY, TODAY)` is
    `since Dec 11 (0 days)` (`examples.json` `wait_since["2026-12-11"]`), for any `<who>` (the
    label is who-independent; the whole row for `wait @maria` is `wait_label["@maria|2026-12-11"]`);
    2/2.
  - *NC:* read a missing entry as the pad's age (a made-up date) → the row shows another date:
    RED. (TC-5798)
- **LLR-5524.4 — Event.** When the pad is written, the system shall drop every store entry whose
  `<wait key>` is not the `inbox.wait_key` of a waiting note in the written pad.
  - Threshold: two waiting notes, the first then dumped from the pad → after the pad write the
    store holds only the second's key; a non-waiting note's text never keeps an entry; 2/2.
  - *NC:* keep every entry → the dumped note's key stays: RED. (TC-5799)
- **LLR-5524.5 — If the store holds no `wait_seen` entry, then the system shall read it as holding
  no entry.**
  - Threshold: a store of `{"version": 1, "pad": …, "dumped": []}` → `Inbox.load` succeeds and
    every waiting note reads today; 1/1.
  - *NC:* read a missing map as an error → the load fails or the pad is lost: RED. (TC-5801)
- **LLR-5524.6 — If the store's `wait_seen` entry is not an object, then the system shall read it
  as holding no entry.**
  - Threshold: `"wait_seen": 7`, `"wait_seen": []`, `"wait_seen": "x"` → the pad loads and its
    waiting note reads `since Dec 11 (0 days)`; 3/3.
  - *NC:* iterate a non-object as a mapping → `Inbox.load` raises: RED. (TC-5802)
- **LLR-5524.7 — If a `wait_seen` entry's value is not a string that reads as a date, then the
  system shall read that entry as seen today.** The read tests `isinstance(value, str)` first and
  only then `date.fromisoformat`: `date.fromisoformat(12)` raises `TypeError`, which
  `Inbox._parse`'s `except ValueError` does not catch, and a JSON number survives
  `clean_strings` as a number (E3-incD3-7). The parser accepts more than the `YYYY-MM-DD`
  spelling — the basic `20261128` and the ISO-week `2026-W48-6` both parse on Python 3.14 — so
  those entries are kept as written and the rail labels the date they name (E5-D3-2:
  `examples.json` `date_forms`).
  - Threshold: `"2026-13-40"`, `"9 Dec"`, `12` (a JSON number), `"2026-12-11T09:00"` → each reads
    `since Dec 11 (0 days)` (`examples.json` `wait_since["2026-12-11"]`), 4/4; a well-formed
    `"2026-11-28"` beside them still reads `since Nov 28 (13 days)`, and so do its basic and
    ISO-week spellings (`date_forms`), 3/3.
  - *NC:* drop the whole map on one bad value → the good entry reads today: RED. (TC-5803)
- **LLR-5524.8 — If `wait_seen` holds more than 1,000 entries, then the system shall read it as
  holding no entry.**
  - Threshold: 1,001 entries, the note's key among them with `2026-12-09` → the note reads
    `since Dec 11 (0 days)`; the same map with 1,000 entries → `since Dec 9 (2 days)`; 2/2
    (`examples.json` `wait_seen_max` = 1000).
  - The cap is the reader's: `write_pad` records one entry per waiting note and caps nothing
    (E5-D3-8), so a pad of over 1,000 waiting notes writes a map the next load reads as empty.
    The writer's bounds are backlog (§9); this LLR requires only the read.
  - *NC:* accept the 1,001st → the note reads `(2 days)`: RED. (TC-5804)
- **LLR-5524.9 — Event.** When the system writes the store's `wait_seen`, it shall keep the
  store's `version`, `pad`, `dumped` and `divider_notice` as they were.
  - Threshold: a store holding a pad, one dumped entry and `"divider_notice": true`, plus a
    waiting note → after the pad write all four round-trip unchanged and `wait_seen` is added;
    2/2.
  - *NC:* rewrite the store from memory without the dumped entry → the entry is lost: RED.
    (TC-5805)
- **LLR-5524.10 — If a wait entry's date is later than today, then the system shall read it as
  today and show it as `<Mon D>` of today with `0 days` (R-E1-38).**
  - Threshold: the entries `2026-12-12` and `2026-12-20` each read as today,
    `wait_since_label(...)` = `since Dec 11 (0 days)` (`examples.json` `wait_since["2026-12-12"]`
    and `wait_since["2026-12-20"]`); `2026-12-09` beside them still reads `since Dec 9 (2 days)`
    (`wait_since["2026-12-09"]`); 3/3.
  - *NC:* subtract the dates without clamping → the count goes below zero instead of `0`: RED.
    (TC-5812)

### 4.5 Filing (HLR-5525)

- **LLR-5525.1 — Event.** When a waiting note is filed into a project, the system shall create the
  task with `blocked` on, with its wait line among the task's notes and, when that line is the
  note's title line, with the title carrying it and the notes not repeating it (R-E1-36).
  - Threshold: `Confirmar el presupuesto\nwait @maria` filed into fixture S's `Eval harness` → the
    board's new task has `"blocked": true`, `title` `Confirmar el presupuesto` and notes
    `wait @maria` (`examples.json` `filing[0]`); `Revisar el contrato\nwait: the quote\nask @dan`
    → notes `wait: the quote\nask @dan` (`filing[1]`); `wait @maria\nmañana` → `title`
    `wait @maria` and notes `mañana`, once (`filing[2]`); 3/3.
  - *NC:* create the task with the default `blocked` → the board reads `"blocked": false`: RED.
    (TC-5806)
- **LLR-5525.2 — Event.** When a waiting note is filed into an existing task, the system shall set
  that task `blocked` on, and the append record incD2 keeps shall hold the task's pre-filing state
  as `blocked_before` (R-E3-4; I-D2-1's optional key).
  - Threshold: the incD2 append path on an open task (fixture F's `Question bank`) → the task's
    `blocked` reads true, its notes end with the appended block, no task is added, and the store's
    newest record holds `"blocked_before": false` (`examples.json` `append`); 1/1.
  - *NC:* append without the flag → `blocked` stays false: RED. (TC-5807)
- **LLR-5525.3 — Event.** When a note that does not wait is filed into a project, the system shall
  create the task with `blocked` off.
  - Threshold: `Pintar las paredes\nantes del viernes` filed into `Eval harness` → the new task
    reads `"blocked": false` and its notes hold no `wait` line; 1/1.
  - *NC:* set `blocked` on every filed note → the board reads `"blocked": true`: RED. (TC-5808)
- **LLR-5525.4 — Event.** When the undo of a waiting note's append runs, the system shall restore
  the target task's pre-filing `blocked` state from the record's `blocked_before` (R-E3-4). The
  restore is incD2's `undo_append` code (its LLR-5514.1 gains the clause); incD3 requires it, as
  the filing that set the flag is this increment's.
  - Threshold: at layer 0, fixture F's open board and its open task `Question bank` (`blocked`
    off), a waiting note appended through `append_note` → the task reads `blocked` true and the
    record `"blocked_before": false`; `undo_append` → the task reads `blocked` false again, its
    notes are back to the text before the append and none of the appended lines is left; 1/1.
  - *NC:* leave the flag set (clear nothing on undo) → the task still reads `blocked` true after
    the undo, with no wait line and no dependency: RED. (TC-5815)

### 4.6 Undo of the filing (HLR-5526)

- **LLR-5526.1 — Event.** When `alt+u` is pressed over the record of a waiting note's filing whose
  task is still what the filing wrote, the system shall remove that task from its board and put
  the note back in the pad; the record carries the pre-filing state as `blocked_before`
  (R-E3-4, I-D2-1's optional key), and the unchanged check compares the created task with the
  state the filing wrote — `blocked` on when the record holds `blocked_before` and the note waits,
  off for a record written before the field (R-E3-3), i.e. the expected task's `blocked` is
  `entry.get("blocked_before") is False and wait_of(entry["text"]) is not None`.
  - Threshold: the filing of `filing[0]` into fixture S's `Eval harness`, then `alt+u` → the task
    leaves the board, the pad holds the note again, and the store's newest record holds
    `"blocked_before": false` (`examples.json` `undo_entry`); the comparison of the filed task with
    the expected one built from the record equals (`unchanged.ruled_equal` true, the expected task
    `blocked` on) while the shipped expected task, `blocked` off, does not
    (`unchanged.ship_equal` false); a record written before the field, holding no `blocked_before`,
    compares with `blocked` off and undoes the same way (`unchanged.prefield_equal` true, R-E3-3);
    3/3.
  - *NC:* compare with the shipped `_unchanged` (`inbox.py:983-995`, expected task `blocked` off)
    → the undo answers `changed` and the task stays: RED. (TC-5813)
- **LLR-5526.2 — If the task of a waiting note's filing is gone (deleted or archived after the
  filing), then the system shall put the note back in the pad and show `<task title> is gone — the
  note is back in the pad.` (R-E1-31).** The path and the wording are incD2's (R-E3-5): incD3
  requires the text and changes nothing in `action_undo`.
  - Threshold: filed, then the task deleted from the board's file, `alt+u` → the notice reads
    `Confirmar el presupuesto is gone — the note is back in the pad.`, the note is in the pad and
    the store holds no record for it; the same with the task archived; 2/2.
  - *NC:* drop the record when the task is missing → the note is lost: RED. (TC-5814)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing the
real keys; `tests/conftest.py` already points `Path.home()` at a temporary folder. `alt+w` is
posted as a terminal delivers it (`fx.post_key(pilot, "alt+w", "w")`, `tests/capture_fixture.py`
— the pilot's own `press("alt+…")` sends char `None` and cannot reach a non-priority path). The
clock is frozen to 2026-12-11T12:00 by replacing `datetime` in `taskboard.app` and
`taskboard.inbox` (the two modules that read `now()`), the way the suite freezes `date` elsewhere.

- **AT-5521** — the waiting note in the rail and the header. Fixture F on disk; a store whose pad
  holds fixture F's `N1` + `\nwait @maria` (a note the pad offers three options for: the open task
  `Question bank`, the project `Eval harness` of board `Client A`, the open task `Pilot rollout`)
  and `Reindexar el ingest\npreguntar a @daniel` (it does not wait), and whose
  `wait_seen` maps the first note's key (`examples.json` `wait_keys`) to `2026-12-09`; press `n`:
  - note 1's rail block reads `   ⧗ waiting on @maria · since Dec 9 (2 days)` in `#fbbf24`, then
    `   then → add to: Question bank · Eval harness …` (`then_row.hit`) in `#5b6675`, and has no
    `→ ` line and no `why` line;
  - the header reads `CAPTURE  2 notes · 1 waiting · suggestions read every board`
    (`examples.json` `head.two_one`);
  - `alt+o` on note 1 leaves the pad's text byte-identical and the `then →` row reads
    `   then → Eval harness · Client A ▰▰▰` (`then_row.other`, the project; the third option
    `then_row.next` and the wrap after the last are TC-5811's — I-D2-1's mixed list, R-E5-5).
  - Covers HLR-5523, LLR-5523.1, LLR-5523.2, LLR-5523.3, LLR-5523.4, LLR-5523.6, LLR-5523.7.
- **AT-5522** — `alt+w`. A pad with `Pintar las paredes\nantes del viernes`, the cursor in the
  note; `alt+w` → the pad reads `Pintar las paredes\nantes del viernes\nwait ` with the cursor at
  (2, 5) and the rail reads `⧗ waiting on  · since Dec 11 (0 days)`; `alt+w` again → the pad
  unchanged and one notice `This note already waits.`
  - Covers HLR-5522, LLR-5521.1, LLR-5522.1, LLR-5522.2, LLR-5524.3.
- **AT-5523** — the first date, and the drop when the note leaves. A fresh store; type
  `Confirmar el presupuesto\nwait @maria` and let the 1.0 s debounce write:
  - the store holds `"wait_seen": {"Confirmar el presupuesto\nwait @maria": "2026-12-11"}`;
  - `alt+d` files it → the note leaves the pad and the store holds no `wait_seen` entry.
  - Covers HLR-5524, LLR-5524.2, LLR-5524.4.
- **AT-5524** — filing creates the task blocked. A pad with `Confirmar el presupuesto\nwait
  @maria`; `alt+d` to the suggested project → the board file's new task has `"blocked": true` and
  its `notes` holds `wait @maria`; with `wait @maria\nmañana` in the pad, the new task's `title`
  reads `wait @maria` and its `notes` `mañana`, once (`examples.json` `filing[2]`). All three
  `filing` notes score `+ new project`, so the pad opens its name field and the AT names the
  project (`file_current`); the AT therefore does not assert "no project was added" (E5-D3-3).
  - Covers HLR-5525, LLR-5525.1.
- **AT-5525** — a hostile store reads leniently. A raw `inbox.json` whose pad holds `Confirmar el
  presupuesto\nwait @maria`, with `wait_seen` as `7`, then `{"<key>": "nope"}`, then 1,001
  entries → each time `n` opens the pad with no traceback and the rail reads
  `since Dec 11 (0 days)`.
  - Covers LLR-5524.6, LLR-5524.7, LLR-5524.8.
- **AT-5526** — filing into an existing task sets it blocked (incD2's append path). A pad with a
  waiting note that suggests an open task; `alt+o` to the task if needed, `alt+d` → that task's
  `blocked` reads true, its notes end with the appended block, and the board holds no new task;
  `alt+u` → the task reads `blocked` false again and the appended block is gone (LLR-5525.4).
  - Covers LLR-5525.2, LLR-5525.4.
- **AT-5527** — the undo of a waiting note's filing. A pad with `Confirmar el presupuesto\nwait
  @maria`, `alt+d` to the suggested project, then `alt+u`:
  - the new task leaves the board (the file is back to its earlier bytes), the note is in the pad
    again, and the store holds no record for it;
  - filed again, then the task deleted from the board's file (a second run: archived), `alt+u` →
    `Confirmar el presupuesto is gone — the note is back in the pad.`, the note in the pad.
  - Covers HLR-5526, LLR-5526.1, LLR-5526.2.

## 6. Slice of functions to change (verified at file:line on `770eb64`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | inbox.py | `wait_target(line)` (new, beside `image_name` `inbox.py:145`) | new: a wait line's `<rest>` or None (leading spaces ignored, case ignored, one space or one colon, controls removed) | LLR-5521.1, LLR-5521.5 |
| 2 | inbox.py | `wait_of(text)` (new, near `note_task` `inbox.py:275`) | new: the note's first wait line — cleaned as `<wait key>` holds it (controls and leading spaces removed) — and its `<who>` (handle via `suggest.WORD_RE`) in one pair, or None (E3-incD3-6) | LLR-5521.1–.6 |
| 3 | inbox.py | `wait_key(text)` (new, beside `wait_of`) | new: the note's `<wait key>` — `note_task(text).title`, a newline, then `wait_of`'s cleaned line — or None; the one builder both `_paint` and `write_pad` call (E3-incD3-6) | LLR-5524.2, LLR-5524.4 |
| 4 | inbox.py | `wait_since_label(first_seen, today)` (new) | new: the pure `since <Mon D> (<N> day\|days)` label, `<Mon D>` from `views.GRID_MONTHS`, a date after `today` read as `today`; `_paint` calls it (E3-incD3-3, E3-incD3-8) | LLR-5524.1, LLR-5524.3, LLR-5524.10 |
| 5 | inbox.py | `Inbox.__init__` (`389`) | add `self.wait_seen = {}` | LLR-5524.1–.10 |
| 6 | inbox.py | `Inbox._hold` (`399`) | hold `state["wait_seen"]` | LLR-5524.1 |
| 7 | inbox.py | `Inbox._parse` (`446`) | read `wait_seen` leniently: absent, not an object, a bad date (dropped — `isinstance(value, str)` before `date.fromisoformat`, E3-incD3-7), over 1,000 (no entry) | LLR-5524.5, LLR-5524.6, LLR-5524.7, LLR-5524.8 |
| 8 | inbox.py | `Inbox._shape` (`552`) | write `wait_seen` after `pad`/`dumped`/`divider_notice`, only when non-empty; read a state with no map as none | LLR-5524.9 |
| 9 | inbox.py | `Inbox.write_pad` (`605`, its `change` closure) | against the WRITTEN pad (after the union): record today for each waiting note's `wait_key` (`setdefault`), then drop every entry whose key no waiting note in the written pad holds | LLR-5524.2, LLR-5524.4, LLR-5524.9 |
| 10 | inbox.py | `dump_note` (`835`) | read `wait_of(note)` once and pass `bool waits` into the task build on both paths (E3-incD3-11) | LLR-5525.1, LLR-5525.3 |
| 11 | inbox.py | `_dump_open` (`867`) | `bool waits` in its signature; `Task(..., blocked=waits)` | LLR-5525.1, LLR-5525.3 |
| 12 | inbox.py | `_dump_other` (`915`) | `bool waits` in its signature; `Task(..., blocked=waits)` | LLR-5525.1, LLR-5525.3 |
| 13 | inbox.py | incD2's append branch in `dump_note` (not on the base; incD2 lands first) | set the target task `blocked` when the note waits, and the append record keeps its prior state as `blocked_before` | LLR-5525.2 |
| 14 | inbox.py | `entry_for` (`348`) | the record keeps the filed task's pre-filing `blocked` state as `"blocked_before": bool` only when `wait_of(note)` is not None — a plain dump's record is the nine keys (E5-D3-5) — in `DUMPED`'s written order, after `images`/`urls` (R-E3-4) | LLR-5526.1 |
| 15 | inbox.py | `DUMPED` (`60`) + `Inbox._entry` (`406`) | read the optional `blocked_before` (I-D2-1; `kind`, `appended` and `urls` are incD2's): absent reads off, a value that is not a boolean makes the entry not well formed (R-E3-3) | LLR-5526.1 |
| 16 | inbox.py | `_unchanged` (`983`) | build the expected task with `blocked=entry.get("blocked_before") is False and wait_of(entry["text"]) is not None` (R-E3-4, R-E3-3) | LLR-5526.1 |
| 17 | app.py | `CaptureView.BINDINGS` (`1582`) | add `Binding("alt+w", "wait", "", priority=True)` | LLR-5522.1–.4 |
| 18 | app.py | `CaptureView.action_wait` (new, beside `action_divider` `app.py:1912`) | new: the field guard, `note_at`, the already-waits refusal, the insert of `\nwait ` and the cursor | LLR-5522.1–.4 |
| 19 | app.py | `RailNote` (`1361`) | a `wait` field (defaulted, so existing callers keep) carrying `<who>` and `wait_since_label`'s label | LLR-5523.1 |
| 20 | app.py | `capture_head` (`1394`) | a waiting count parameter and its ` · <W> waiting` token after the note count, only when it is above 0 | LLR-5523.4 |
| 21 | app.py | `rail_rows` (`1425`) | in `emit`, a waiting note draws the `⧗ …` line (soon tone, truncated) where the `→ …` line would be, no destination line, and the dim `then → …` line where the `why` line would be | LLR-5521.2, LLR-5521.3, LLR-5523.1, LLR-5523.2, LLR-5523.3, LLR-5523.5, LLR-5523.6 |
| 22 | app.py | `CaptureView._paint` (`1761`; head call `1777`, rail call `1779`) | pass each note's wait pair (`wait_of`, `wait_key`, `wait_since_label`) and the waiting count; read `inbox.wait_seen` for the key, a later date read as today | LLR-5523.1, LLR-5523.4, LLR-5524.1, LLR-5524.3, LLR-5524.10 |

**Count:** 22 slice units in 2 source files (`inbox.py`, `app.py`), inside the increment's budget
of 4. Unit 13 is incD2's code, not on the base; its requirement (LLR-5525.2) is the flag alone.
Unit 9 sits in `write_pad`, not in `_commit`, because the keys are read from the pad the write
leaves (the union included, SEC-1) and because `mark_notice` must not write the map; `_commit`'s
fallback state (`inbox.py:583-585`) gains `wait_seen` so `_shape` always reads a map.

No change is needed to `CAPTURE_KEYS` (`app.py:1352`, pinned by LLR-5522.5 and the existing
TC-4410), to `note_task`/`_task_fields` (the wait line is an ordinary note line, and the shipped
title rule already keeps a first-line wait line out of the notes — R-E1-36 needs no code), or to
`taskboard/keymap.py` (`alt+w` joins the pad's own `BINDINGS`, the seat the pad's other alt-keys
use; `VIEWS` at `keymap.py:30` has no `capture`, and no `KEYMAP` entry claims `w` or `alt+w` —
checked across `taskboard/`). The Setup actions (`app.py:4296-4645`) claim no `w`.
`CaptureView.action_other` (`2022-2036`) is unchanged: it already moves the choice and repaints,
so the `then →` row follows a waiting note's `alt+o` (R-E1-39).
`models.Task` already carries `blocked` (`models.py:976`) and `from_dict`/`_to_dict` round-trip it
(`models.py:1024`, `models.py:1176`), and `migrate_links` keeps a `blocked` task with no
`depends_on` ("blocked kept — no task to wait on", `models.py:1743-1745`), so the flag persists.
`CaptureView.action_undo` (`2127-2188`) is incD2's unit (R-E3-5): every undo path — the dump's and
the append's — and R-E1-31's one wording `<task title> is gone — the note is back in the pad.` are
incD2's, and the shipped test that pins the old wording (`tests/test_capture_view.py:1696-1705`)
is re-baselined there. incD3 requires the text (LLR-5526.2) and changes nothing in `action_undo`.

## 7. Counts

6 HLR, 34 LLR, 7 AT, 34 TC (TC-5781..5799, TC-5801..5814, TC-5815); 2 source files, 22 slice
units.

## 8. Rulings applied

R-E1-11, R-E1-12, R-E1-13, R-E1-14, R-E1-15 (the original design), then the rulings on the drafts'
open questions that touch incD3: R-E1-33 (the header's token, LLR-5523.4), R-E1-34 (the undo's
`blocked` state, LLR-5526.1, amended by R-E3-4), R-E1-35 (leading spaces, LLR-5521.1/.6), R-E1-36
(a first-line wait line, LLR-5525.1), R-E1-37 (the `then →` line, LLR-5523.6), R-E1-38 (a future
first-seen date, LLR-5524.10), R-E1-39 (`alt+o` on a waiting note, LLR-5523.7) and R-E1-31 (the
gone task's wording, LLR-5526.2). R-E1-1 (the layout stays) and R-E1-2 (Windows first: `alt+w` is a
Textual key on every platform, and the ATs post it the way a terminal delivers it) hold throughout.

The E3 corrections: **R-E3-3** (the record is read leniently — the eight required keys, then the
batch's optional keys in `DUMPED`'s order, `urls`, `appended`, `blocked_before`; and incD2's
`kind`, written by both kinds; LLR-5526.1, units 14–16, test_TC_4583's re-baseline), **R-E3-4** (the
pre-filing `blocked` state is recorded and restored — LLR-5525.2/.4, LLR-5526.1, the append's
undo) and **R-E3-5** (the undo notices are incD2's; incD3 references them, LLR-5526.2, §6's
note). Of the review's own findings: E3-incD3-2 (the `then →` rows now come from Fixture F, LLR-5523.6/.7,
`then_row`), E3-incD3-3 (the pure `wait_since_label`, LLR-5524.1/.3/.10), E3-incD3-6
(`wait_of`'s line is cleaned; `wait_key` is the one builder), E3-incD3-7 (`isinstance` before
`fromisoformat`, LLR-5524.7), E3-incD3-8 (`<Mon D>` from `views.GRID_MONTHS`), E3-incD3-9
(HLR-5522/1 is `partial`; TC-5790 is a guard TC), E3-incD3-10 (the shared `<wait key>` is accepted
and named, LLR-5524.2) and E3-incD3-11 (`bool waits` in both dump signatures). E3-incD3-1 and
E3-incD3-5 land through R-E3-5 and R-E3-3; E3-incD3-12 (`head_counts`' count) is the interface's
and incD4's, and is returned to the conductor (§9).

`inbox.wait_key` and `inbox.wait_since_label` extend I-D3-1's seat in `inbox.py`; I-D3-1 now pins
them (`wait_of`'s returned line is the cleaned one, `wait_key(text) -> str | None` the one builder,
`wait_since_label(first_seen, today) -> str`), as E5-D3-6 required (this increment changes no pinned
signature).

The E5 corrections (`.dev-flow/2026-12-11-batch-02/00-e5-rulings.md`, incD3): **R-E5-5** — the
`then →` rows are written back as the pad draws them, on incD2's mixed list (LLR-5523.3/.6/.7,
AT-5521, `then_row`, `scores.n1_wait`; the examples script now scores through `suggest_all`), and
the accepted MINORs E5-D3-2 (LLR-5524.7's rule is `isinstance` + `date.fromisoformat`, basic and
ISO-week forms included, `date_forms`), E5-D3-3 (AT-5524's "no project was added" clause dropped),
E5-D3-4 (four AT rows re-marked `partial`, `02-test-cases-D3.md`), E5-D3-5 (§6 unit 14 is the
conditional; the TC-4583 re-baseline and the record's written order are corrected there), E5-D3-6
(I-D3-1), E5-D3-7 (`examples.json` regenerated, `undo_entry` with incD2's `kind`) and E5-D3-8 (the
`wait_seen` cap is read-side only; the writer's bounds are backlog, §9).

## 9. Open questions

All seven questions this draft raised are closed by the rulings; none stands open.

- The header position of R-E1-13 → **R-E1-33**: the token is ` · <W> waiting` directly after the
  note count and only when W > 0, and incD4's full four-count header (R-E1-18) comes later. LLR-
  5523.4 now reads that way; `0 waiting` is never shown. Residual, not a question: incD4 will move
  the token between `to file` and `loose` when those labels exist.
- **Undo of a waiting note's filing** → **R-E1-34**: undo works; the record keeps the `blocked`
  state the filing set and the unchanged check compares it (LLR-5526.1, `entry_for`, `DUMPED` +
  `Inbox._entry`, `_unchanged`).
- **A leading space before `wait`** → **R-E1-35**: leading spaces are ignored, as in the
  prototype; LLR-5521.1 waits on `  wait @maria` and LLR-5521.6 no longer lists it as not
  waiting. The `<wait key>` uses the line with its leading spaces removed.
- **A wait line that is the title line** → **R-E1-36**: the note waits, the title carries the
  line, and the notes do not repeat it (LLR-5525.1, `examples.json` `filing[2]`). No code change:
  the shipped title rule already drops it from the notes.
- **The `why …` line under a waiting note** → **R-E1-37**: it goes, replaced by the dim
  `then → <destination>` line (LLR-5523.6).
- **A first-seen date later than today** → **R-E1-38**: it reads as today, `(0 days)`
  (LLR-5524.10).
- **`alt+o` and the hidden suggestion** → **R-E1-39**: `alt+o` still cycles the destination and
  the `then →` line shows the change (LLR-5523.7); `action_other` needs no change.

Five points recorded here rather than asked:

- **The gone-task wording (E3-incD3-1 → R-E3-5).** R-E1-31's text is the batch's one wording for
  every undo path, and it is incD2's: the notice lives in `CaptureView.action_undo`
  (`app.py:2178-2181`), incD2 changes that unit, and incD2 re-baselines
  `tests/test_capture_view.py:1696-1705`. incD3 requires the text (LLR-5526.2) and changes nothing
  there; §6's unit list has no `action_undo` row.
- **`blocked_before`'s meaning (R-E3-4).** The record holds the state *before* the filing set the
  flag: `False` for a task the filing creates (nothing was blocked yet) and the target's state for
  the append. Undoing a created task removes it, so there is nothing to restore; undoing an append
  restores the flag (LLR-5525.4). The unchanged check therefore compares the task with the state
  the filing wrote, recomputed through `wait_of` from the record's own text (LLR-5526.1), which
  also keeps shipped eight-key records undoing as they did (R-E3-3).
- **E3-incD3-12 (`head_counts` and the header's N).** Not applied in incD3: I-D4-1 is pinned in
  `interfaces.md`, the fix is incD4's, and this increment changes no pinned signature. Returned to
  the conductor: either `head_counts(rail_notes, total)` or "the note being started counts as the
  loose `L`".
- **The `wait_seen` writer's bounds (E5-D3-8) — backlog.** `Inbox._parse` reads a map of more than
  1,000 entries as `{}` (LLR-5524.8), but `write_pad` writes one entry per waiting note and caps
  nothing: a pad of 1,001 waiting notes writes 1,001 entries and the next load reads none, so every
  first-seen date resets to today. The key is the title line + the wait line, so a waiting note's
  text is stored twice — a 4.3 MB waiting pad needs 8,600,116 bytes and every write is refused
  (`inbox.json` over the 8,388,608-byte limit), while the same pad without a wait line writes
  4,300,061. Neither is a security hole (the store is the user's own, the pad stays in memory, the
  app notifies), so this pass states the read-side cap in LLR-5524.8 and I-D3-2 and leaves the
  writer to the backlog: cap it at `WAIT_SEEN_MAX` and bound the stored key (a hash, or the wait
  line cut to the rail's width).
- **The other date spellings `date.fromisoformat` takes (E5-D3-2) — residual.** `20261128` and
  `2026-W48-6` are kept as written and read as the date they name (LLR-5524.7, `date_forms`), as
  the code has it; if the rule is to be `YYYY-MM-DD` only, the fix is `date.fromisoformat(value)
  .isoformat() == value` (or a `\d{4}-\d{2}-\d{2}` match first), and TC-5803 should carry both
  forms. This pass documents the code and asserts neither.
