# Requirements — taskboard — incD5, the typed-date echo (batch 2026-12-11-batch-02)

E1 rulings: `.dev-flow/2026-12-11-batch-02/00-e1-rulings.md` (R-E1-19, R-E1-20, and the
round-2 rulings R-E1-48, R-E1-49, R-E1-50 that amend them).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5505, HLR-5541..5546, LLR-5541.n..5546.n, AT-5541..5544, TC-5861..TC-5884
>   (one TC per LLR, one row per alternative; the first 18 LLRs keep TC-5861..TC-5878 in their
>   stated order, and the six LLRs the round-2 rulings added take TC-5879..TC-5884 in the order
>   they are stated below).
> - Base: `770eb64`. Commission: `COMMISSION.md` (batch 2026-12-11-batch-02, incD5). Rulings
>   implemented here: R-E1-19, R-E1-20, R-E1-48, R-E1-49, R-E1-50. The calendar batch's incC4 was
>   never ruled in `2026-12-11-batch-01` (`00-e1-rulings.md` § incC4: "Waits for the owner's
>   verdict… Not ruled here"); its mock A is approved and its build moved into this batch.
> - Every computed date in a threshold is read from `incD5/examples/examples.json`, produced by
>   `examples/compute_examples.py` (run with the project interpreter, `holidays` 0.110, national
>   level, observed days included — the set `project_calendar`/`board_calendar`/`_country_calendar`
>   resolve; the words are read with the shipped `dates.read_date_word`). None is typed by hand.
>   TODAY is Friday 2026-12-11.
> - R-E1-48 amends R-E1-19's surface. A date field of the task dialog is one row with no border, so
>   it cannot paint a border subtitle, and a row of its own under the fields would take one of the
>   10 note rows HLR-001 keeps at 80x24 (§9 question 1, measured). The echo therefore lives in
>   **the dialog's key line while a date field has focus**, in the task dialog and the project
>   dialog (one behaviour in both, R-E1-48 bullets 1–5), and the placeholders are the fields' names
>   (`start`, `due`). Every requirement below is stated on that surface.

## 1. Scope

**In:**
- The echo in a dialog's key line, while one of its date fields has focus: the task dialog's
  `#task-keys` and the project dialog's `.modal-keys`, for the fields `#f-start` and `#f-due`.
- The three echo forms — `<field> → <Day Mon D>`, `<field> → <Day Mon D> · off`,
  `<field> → not a date` — and their tones (R-E1-50: `mut`, `soon`, `over`).
- The keys coming back when the date field loses focus.
- An empty focused field: the examples `<field>: fri · +3d · jan 11 · eom · YYYY-MM-DD`.
- The date fields' placeholders: `start` and `due`, in both dialogs (R-E1-48, last bullet).
- The save path as incB2 shipped it: the shipped refusal, and the resolved date (never the echo)
  written to the task or the project.

**Not in:**
- Any border subtitle, and any change to a field's look, height, width, the dialogs' layout or
  `taskboard/taskboard.tcss` (the increment's file budget is `taskboard/modals.py`; the echo is
  text in a key line that already exists).
- Any change to `read_date_word`, `refusal_notice`, the calendars, the holiday set, or the saved
  formats.
- A live echo in the Setup screen's date prompt, or in any other text field.
- The mouse.

**Definitions.**
- *The key line:* the dialog's one line of keys — the task dialog's `#task-keys` Static
  (`modals.py:985`, filled by `_fit_width`, `modals.py:1005`) and the project dialog's
  `.modal-keys` Label (`modals.py:1529`; `.modal > .modal-keys` docks it, `taskboard.tcss:65-68`).
  The echo replaces that line's text while a date field has focus; the line's place, style and
  height do not change.
- *The echo:* `<field> → <Day Mon D>`, `<field>` being the field's name (`start`, `due`) and the
  arrow ` → ` (`examples.json` `arrow`); ` · off` is appended on a day the dialog's calendar does
  not work, and `<field> → not a date` stands for an unreadable text (`examples.json`
  `line.start.fri.board`, `line.due.sat.board`, `line.due.banana.board`). It never enters the
  field's text.
- *The examples line:* `<field>: fri · +3d · jan 11 · eom · YYYY-MM-DD` (`examples.json`
  `line.start..board`, `date_examples`), shown while the focused field is empty.
- `<Day Mon D>`: the three-letter English weekday, the three-letter English month and the day
  without a leading zero — `Fri Dec 18` (`examples.json` `echo.fri.board.text`), built from a fixed
  table of the three-letter English names (never `strftime`/`LC_TIME`), so the text does not depend
  on the process locale or the platform.
- *The dialog's calendar* (R-E1-49): the task dialog's `#f-team` country when one is chosen, else
  the calendar of the project its `#f-project` select holds, else the board's; the project
  dialog's `#f-team` country when one is chosen, else the board's. A chosen country reads
  `_country_calendar(code, today.year)` (`models.py:2291`, the seat `task_calendar` uses); a
  project reads `project_calendar(board, project_id)` (`models.py:2346` — the project's own
  country's calendar when its `extra["country"]` is one of the five codes, else the board's); the
  board reads `board_calendar` (`models.py:2222`: the fixed weekend `{5, 6}` plus the national
  holidays of the board's kept countries, its own `add` dates minus its `drop` dates).
- *A working day:* `Calendar.is_workday` (`dates.py:153`) — not a weekend day and not in the
  calendar's holiday set.
- *The tones* (R-E1-50): the echo is `mut` `#8b98a5`, ` · off` is `soon` `#fbbf24`, `not a date` is
  `over` `#f43f5e` (`views.py:39-64`; `examples.json` `mut_tone`, `soon_tone`, `over_tone`).
- *Empty:* a text that is empty or holds spaces only — what `read_date_word` reads as `None`
  (`dates.py:67-69`).
- *The notices (exact, incB2, unchanged):* `refusal_notice("start"|"due", text)`
  (`dates.py:114`) — full form `Not a date: start "<text>" — use fri, +3d, +2w, jan 11, eom or
  YYYY-MM-DD` when the stripped text is ≤32 characters with no control character, else the short
  form `Not a date: start — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`. The tests read them
  from `examples.json` `notices`.

TODAY for every threshold is Friday 2026-12-11. A *default board* keeps MX and US on (the
`settings["calendar"]` absent default, `models.py:2229`).

## 2. Source user story

- **US-5505.** As someone typing a date word in a dialog, I see the date it resolves to while I
  type, and examples when the field is empty.

## 3. High-level requirements

### HLR-5541 — the echo shows the resolved date, in the dialog's key line, on every change
- **Traceability:** US-5505 · COMMISSION incD5 · R-E1-19 (bullets 1–2) · R-E1-48 (bullets 1–5) ·
  R-E1-50 (the `mut` tone).
- **Statement:** While a date field of a dialog has focus, the system shall show in that dialog's
  key line, in the `mut` tone, `<field> → <Day Mon D>` for the day the field's text resolves to,
  rewritten from the field's whole text each time that text changes.
- **Validation:** `test` — the echo builder at layer 0 (`modals.date_echo`); both dialogs through
  the pilot, the key line's painted row read with `app.screen._compositor.render_strips`.
- **Numeric pass threshold:** all LLR-5541.n thresholds.
- **Acceptance test(s):** AT-5541.
- **Negative control:** keep the keys while the date field has focus, or echo the typed text: the
  key-line row never holds `start → Fri Dec 18` — TC-5861 and TC-5863 RED.

### HLR-5542 — ` · off` on a day the dialog's calendar does not work
- **Traceability:** US-5505 · R-E1-19 (bullet 1) · R-E1-49 (which calendar) · R-E1-50 (the `soon`
  tone) · R-E1-15, R-E1-16 of batch 2026-12-11-batch-01.
- **Statement:** The system shall append ` · off`, in the `soon` tone, to the echo when the resolved
  day is not a working day of the dialog's calendar, and nothing when it is.
- **Validation:** `test` — the echo builder with the shipped `board_calendar`, `project_calendar`
  and `_country_calendar` at layer 0; both dialogs through the pilot, their `#f-team` and
  `#f-project` selects driven.
- **Numeric pass threshold:** all LLR-5542.n thresholds.
- **Acceptance test(s):** AT-5542.
- **Negative control:** never append the suffix: TC-5865 RED.

### HLR-5543 — `not a date`, in the `over` tone, and never the typed text
- **Traceability:** US-5505 · R-E1-19 (bullet 2) · R-E1-48 (bullets 2–3) · R-E1-50 (the `over`
  tone) · the E1 rule "hostile input".
- **Statement:** The system shall write `<field> → not a date`, in the `over` tone, when a date
  field's text is not a date word, and never any part of the typed text.
- **Validation:** `test` — the echo builder at layer 0; both dialogs through the pilot, the painted
  key line's segment colour read off the row.
- **Numeric pass threshold:** all LLR-5543.n thresholds.
- **Acceptance test(s):** AT-5541, AT-5544.
- **Negative control:** hand the typed text to the key line: TC-5872 RED.

### HLR-5544 — an empty date field has no date echo
- **Traceability:** US-5505 · R-E1-19 (bullet 3) · R-E1-48 (bullet 4).
- **Statement:** While a date field with focus is empty, the system shall write no date echo for it.
- **Validation:** `test` — the echo builder at layer 0; both dialogs through the pilot.
- **Numeric pass threshold:** all LLR-5544.n thresholds.
- **Acceptance test(s):** AT-5541.
- **Negative control:** keep the last echo when the field empties: TC-5873 RED.

### HLR-5545 — the examples for an empty field
- **Traceability:** US-5505 · R-E1-20 (a lasting condition: the EARS State form) · R-E1-48
  (bullets 4–5).
- **Statement:** While a date field with focus is empty, the system shall show
  `<field>: fri · +3d · jan 11 · eom · YYYY-MM-DD` in the dialog's key line.
- **Validation:** `test` — both dialogs through the pilot, the painted key line and the fields'
  own placeholders.
- **Numeric pass threshold:** all LLR-5545.n thresholds.
- **Acceptance test(s):** AT-5543.
- **Negative control:** show `not a date` or nothing for an empty field: TC-5874 RED.

### HLR-5546 — the echo never changes the save
- **Traceability:** US-5505 · R-E1-19 (last sentence: "The echo never saves anything") · incB2
  (R-E1-2 of batch 2026-12-11-batch-01).
- **Statement:** The system shall save the dialog on `alt+s` alone, store the dates the date fields
  resolve to rather than the echo, and refuse an unreadable date with the shipped notice, exactly
  as incB2 shipped.
- **Validation:** `test` — both dialogs through the pilot; the board file's bytes and the saved
  `start_date`/`due_date`; the toast.
- **Numeric pass threshold:** all LLR-5546.n thresholds.
- **Acceptance test(s):** AT-5543, AT-5544.
- **Negative control:** store the echo's `<Day Mon D>` text as the date: TC-5878 RED.

## 4. Low-level requirements

### 4.1 The key line's echo (HLR-5541)

- **LLR-5541.1 — Ubiquitous.** The system shall write the echo on the dialog's key line and nowhere
  else in the dialog, and only while `#f-start` or `#f-due` has focus.
  - Threshold: in the task dialog, `fri` typed in `#f-start` → the painted key-line row reads
    `start → Fri Dec 18` (`examples.json` `line.start.fri.board`) and no other row of the dialog
    holds it; `#f-title` focused (not a date field) → the row holds `alt+s save` and `alt+t start`
    and not `start →`; the same two arms in the project dialog's `.modal-keys` row (`#f-name` for
    the non-date field); 4/4.
  - *NC:* keep the key line's own text while the date field has focus → the row holds `alt+s save`,
    never `start → Fri Dec 18`: RED. (TC-5861)
- **LLR-5541.2 — Event.** When the text of a date field changes, the system shall rewrite that
  field's echo from the field's whole text.
  - Threshold: typed one key at a time, `f` → `start → not a date`, `fr` → `start → not a date`,
    `fri` → `start → Fri Dec 18`, `frix` → `start → not a date`, then one backspace →
    `start → Fri Dec 18`; 5/5.
  - *NC:* compute the echo once when the dialog opens, never on a change → no echo appears as `fri`
    is typed: RED. (TC-5862)
- **LLR-5541.3 — Event.** When the text of a date field reads as a date word, the system shall write
  the day it resolves to as `<Day Mon D>` after the field's name.
  - Threshold: `fri` → `start → Fri Dec 18`, `+3d` → `start → Mon Dec 14`, `jan 11` →
    `start → Mon Jan 11`, `eom` → `start → Thu Dec 31`, `today` → `start → Fri Dec 11`,
    `2026-12-28` → `start → Mon Dec 28` (`examples.json` `line.start.<word>.board`); 6/6.
  - *NC:* echo the text as typed → `+3d` shows `start → +3d`: RED. (TC-5863)
- **LLR-5541.4 — Event.** When a date field's text changes, the system shall write the key line for
  the date field that has focus, and never for the other one.
  - Threshold: focus `#f-start`, type `fri` → `start → Fri Dec 18`; focus `#f-due`, type `banana` →
    `due → not a date` (the row holds no `Fri Dec 18`); back to `#f-start` → `start → Fri Dec 18`;
    `#f-due` holding `fri` in the project dialog, focus `#f-name` and type `x` → the row still reads
    `due → Fri Dec 18`; 4/4.
  - *NC:* write both date fields' echoes on the one line → the row holds two arrows
    (`start → Fri Dec 18   due → not a date`): RED. (TC-5864)
- **LLR-5541.5 — Ubiquitous.** The system shall paint the echo's own text in the `mut` tone.
  - Threshold: the painted segment of the key-line row holding `Fri Dec 18` has the colour
    `#8b98a5` (`examples.json` `mut_tone`); the `start → ` prefix is `#8b98a5` too; a
    `not a date` row's segment is `#f43f5e`, not `#8b98a5`; 3/3.
  - *NC:* paint the echo in the key line's own tones (`KEY_STYLE` bright and `mut` words of
    `key_line`, `keymap.py:201-222`) → the row's `Fri Dec 18` segment is not `#8b98a5`: RED.
    (TC-5879)
- **LLR-5541.6 — Event.** When no date field of the dialog has focus, the system shall put the
  dialog's own keys back on the key line.
  - Threshold: task dialog, focus `#f-start`, `fri` → `start → Fri Dec 18`; focus `#f-title` (a
    blur, not a field step) → the row holds `alt+s save` and `alt+t start` and not `start →`;
    project dialog, focus `#f-due`, `sat` → `due → Sat Dec 12 · off`, focus `#f-name` → the row
    holds `alt+s save`; 4/4.
  - *NC:* leave the echo in place on blur → the row still holds `start → Fri Dec 18` after the
    focus leaves `#f-start`: RED. (TC-5880)

### 4.2 The ` · off` suffix (HLR-5542)

- **LLR-5542.1 — Event.** When the day a date field resolves to is not a working day of the
  dialog's calendar, the system shall append ` · off` to that field's echo.
  - Threshold: the project dialog on the default board, project without a country: `+2w` →
    `start → Fri Dec 25 · off`, `jan 18` → `start → Mon Jan 18 · off`, `2026-12-25` →
    `start → Fri Dec 25 · off`; on a board with no country on, `sat` → `start → Sat Dec 12 · off`
    (the weekend); 4/4 (`examples.json` `line.start.<word>.<ctx>`).
  - *NC:* never append the suffix → `start → Fri Dec 25`: RED. (TC-5865)
- **LLR-5542.2 — Event.** When the day a date field resolves to is a working day of the dialog's
  calendar, the system shall append nothing to that field's echo.
  - Threshold: `+3d` → `start → Mon Dec 14`, `eom` → `start → Thu Dec 31`, `2026-12-28` →
    `start → Mon Dec 28`; 3/3.
  - *NC:* always append the suffix → `start → Mon Dec 14 · off`: RED. (TC-5866)
- **LLR-5542.3 — Ubiquitous.** The system shall take the calendar from the board's saved
  `settings["calendar"]` countries when the dialog's `#f-team` reads `Board`, so a board that keeps
  another set of countries marks other days.
  - Threshold: `jan 18` → `start → Mon Jan 18 · off` on the default board (MX + US) and
    `start → Mon Jan 18` on a board with MX only on; `+2w` → `start → Fri Dec 25 · off` on the
    default board and `start → Fri Dec 25` on a board with no country on; 4/4 (`examples.json`
    `line.start.jan 18.mx`, `line.start.+2w.none`).
  - *NC:* hard-code the MX + US holiday set → the MX-only board still reads ` · off`: RED.
    (TC-5867)
- **LLR-5542.4 — Ubiquitous.** The system shall take the task dialog's calendar from the project its
  `#f-project` select holds when `#f-team` reads `Default`.
  - Threshold: a task in a project whose country is IN on the default board: `jan 26` →
    `start → Tue Jan 26 · off` (Republic Day), `jan 18` → `start → Mon Jan 18`; the same task in a
    project with no country: `jan 26` → `start → Tue Jan 26`, `jan 18` → `start → Mon Jan 18 · off`;
    4/4 (`examples.json` `task_chain.team_board_project_in`, `task_chain.team_board_no_project`).
  - *NC:* read the board's calendar for every project → the IN project's `jan 26` reads
    `start → Tue Jan 26`: RED. (TC-5868)
- **LLR-5542.5 — Event.** When `#f-team` holds one of the five countries, the system shall take the
  dialog's calendar from that country, in the project dialog and the task dialog alike.
  - Threshold: the default board with `#f-team` on MX: `jan 18` → `start → Mon Jan 18` (the board
    alone reads ` · off`) and `jan 1` → `start → Fri Jan 1 · off`; the same two in the project
    dialog; 4/4 (`examples.json` `task_chain.team_mx`, `line.start.jan 18.mxcountry`,
    `line.start.jan 1.mxcountry`).
  - *NC:* ignore the select and keep the board's calendar → the Team MX line reads
    `start → Mon Jan 18 · off`: RED. (TC-5881)
- **LLR-5542.6 — Event.** When a date field gains focus, the system shall rewrite the echo from the
  dialog's calendar as its `#f-team` and `#f-project` selects currently read, with no keystroke in
  the date field.
  - Threshold: a task in the IN project, `jan 26` typed with `#f-team` on `Default` →
    `start → Tue Jan 26 · off`; `#f-team` set to MX, then `#f-start` focused again →
    `start → Tue Jan 26`; `#f-team` back to `Default`, `#f-start` focused again →
    `start → Tue Jan 26 · off`; 3/3 (`examples.json` `task_chain.*`).
  - *NC:* fix the calendar when the echo is first written → focusing after a select change keeps
    ` · off`: RED. (TC-5882)
- **LLR-5542.7 — Ubiquitous.** The system shall paint the ` · off` suffix in the `soon` tone.
  - Threshold: the painted segment holding ` · off` has the colour `#fbbf24` (`examples.json`
    `soon_tone`), and the day's segment beside it `#8b98a5`; 2/2.
  - *NC:* paint the suffix in the echo's `mut` → the row holds no `#fbbf24`: RED. (TC-5883)

### 4.3 `not a date` (HLR-5543)

- **LLR-5543.1 — Unwanted.** If the text of a date field is not a date word, then the system shall
  write `<field> → not a date` on the dialog's key line.
  - Threshold: `banana`, `f`, `fr`, `frix` → `start → not a date` each; 4/4 (`examples.json`
    `line.start.banana.board`; the others are `line.start.<word>.board`).
  - *NC:* leave the last echo on an unreadable text → the line keeps `start → Fri Dec 18` after
    `frix`: RED. (TC-5869)
- **LLR-5543.2 — Ubiquitous.** The system shall paint the `not a date` echo in the `over` tone.
  - Threshold: the painted segment of the key-line row holding `not a date` has the colour
    `#f43f5e`; a valid echo's segment (`Fri Dec 18`) is not `#f43f5e`; 2/2 (`examples.json`
    `over_tone`).
  - *NC:* paint the whole line in the key line's own tones → no `#f43f5e` on the row: RED.
    (TC-5870)
- **LLR-5543.3 — Unwanted.** If the text of a date field holds a character outside printable ASCII
  or is longer than a date-word form accepts, then the system shall write `start → not a date`.
  - Threshold: `"\x07banana"` → `start → not a date`; `"dreißig"` → `start → not a date`; a
    4,000-character text → `start → not a date`; 3/3 (`examples.json` `line.start."\x07banana".board`,
    `line.start."dreißig".board`, `line.start.<4000 x's>.board`).
  - *NC:* fall through to the field's own reading and echo the text → the row holds the typed text:
    RED. (TC-5871)
- **LLR-5543.4 — Ubiquitous.** The system shall write only the three fixed echo forms and no part of
  the typed text.
  - Threshold: `[LINK=http://e]x` and `[red]x[/red]` → `start → not a date`, the dialog still open,
    no `MarkupError`; `"\x07banana"` → `start → not a date`; 3/3 (`examples.json`
    `hostile.markup`, `line.start.[red]x[/red].board`).
  - *NC:* hand the typed text to the key line as a markup string (Textual parses it) → the app
    raises on `[LINK=…`: RED. (TC-5872)

### 4.4 The empty field (HLR-5544)

- **LLR-5544.1 — Event.** When the text of the focused date field becomes empty, the system shall
  write no date echo for that field.
  - Threshold: `fri` → `start → Fri Dec 18`; the text cleared → the key-line row holds neither
    `start →` nor `Fri Dec 18`; the text set to three spaces → the same; 3/3.
  - *NC:* keep the last echo when the field empties → the row still holds `Fri Dec 18`: RED.
    (TC-5873)

### 4.5 The examples (HLR-5545)

- **LLR-5545.1 — State.** While a date field with focus is empty, the system shall show
  `<field>: fri · +3d · jan 11 · eom · YYYY-MM-DD` on the dialog's key line.
  - Threshold: a new project dialog, `#f-start` empty and focused → `start: fri · +3d · jan 11 ·
    eom · YYYY-MM-DD`; `#f-due` empty and focused → the `due:` form; a new task dialog's two
    fields → the same two; 4/4 (`examples.json` `line.start..board`, `line.due..board`).
  - *NC:* write `not a date` for an empty field → the row holds it: RED. (TC-5874)
- **LLR-5545.2 — State.** While the focused date field holds text, the system shall show no
  examples on the key line.
  - Threshold: with `fri` typed the row holds `start → Fri Dec 18` and not `fri · +3d · jan 11`;
    the field's value is `fri`; 2/2.
  - *NC:* keep the examples beside the echo → the row holds both: RED. (TC-5875)
- **LLR-5545.3 — Ubiquitous.** The system shall name the date fields in their placeholders —
  `start` and `due` — in the task dialog and the project dialog, and never put the examples there.
  - Threshold: a new project dialog → `#f-start.placeholder == "start"` and
    `#f-due.placeholder == "due"`; a new task dialog → the same two; 4/4 (`examples.json`
    `placeholders`).
  - *NC:* keep the project dialog's shipped `optional` → its placeholder is not `start`: RED.
    (TC-5884)

### 4.6 The save (HLR-5546)

- **LLR-5546.1 — State.** While a dialog is open, the system shall leave the date fields' text, the
  dialog's data and the board file unchanged for an echo.
  - Threshold: the project dialog, `fri` in start and `banana` in due, no save → the board file's
    bytes are unchanged, `#f-start.value == "fri"` and `#f-due.value == "banana"`; the task dialog,
    `fri` in start, no save → the board file's bytes are unchanged; 4/4.
  - *NC:* write the board on each echo → the bytes change: RED. (TC-5876)
- **LLR-5546.2 — Event.** When `alt+s` is pressed with an unreadable date field, the system shall
  refuse with the shipped notice and save nothing.
  - Threshold: `banana` in start, `alt+s` → the toast `Not a date: start "banana" — use fri, +3d,
    +2w, jan 11, eom or YYYY-MM-DD` (`examples.json` `notices.start.banana`), sent with
    `markup=False`, the dialog stays open, the file's bytes unchanged, the row still
    `start → not a date`; 4/4.
  - *NC:* take the echo as the save's reading → the dialog closes and `banana` is stored: RED.
    (TC-5877)
- **LLR-5546.3 — Event.** When `alt+s` is pressed with readable date fields, the system shall save
  the dates those fields resolve to.
  - Threshold: the project dialog, `fri` in start and `+3d` in due, `alt+s` → the project's
    `start_date` is `2026-12-18` and its `due_date` is `2026-12-14` (`examples.json`
    `echo.fri.board.iso`, `echo.+3d.board.iso`); the task dialog, `fri` in start, `alt+s` → the
    task's `start_date` is `2026-12-18`; 2/2.
  - *NC:* store the echo's text as the date → `start_date` is `Fri Dec 18`: RED. (TC-5878)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest over a board file in `tmp_path` (`app.run_test`), pressing the
real keys; `tests/conftest.py` points `Path.home()` at a temporary folder, and the `date` the app,
the views and the dialogs read is frozen to 2026-12-11 (the `_Today` seam
`tests/test_date_words_dialogs.py` already uses: `app_module`, `models`, `views`, `modals`). A
project dialog is opened with `P` then `e` (the picker's first row) or with `p` (a new project); a
task dialog with `a` (a new task) or `e` on the selected task. A date field is focused and typed
into as the shipped date-word tests do.

The echo is read off the painted screen (`app.screen._compositor.render_strips`), on the key line's
own row: `#task-keys` in the task dialog (`region.y`), `.modal-keys` in the project dialog
(`region.y`) — never off the widget's attribute, so a line that is set but not painted is a
failure. Size 140x40 (the project dialog's date rows are painted there; at 80x24 its box scrolls
and they are below the fold). The longest echo line is 24 cells and the longest examples line 44
(`examples.json` `widths.max_echo`, `widths.examples_start`), against the task dialog's `width - 2`
(78 at 80 columns) and the project dialog's `MODAL_KEYS_W` (54): both fit at every size the ATs use.

A date field is focused by id (`#f-due.focus()` then typed into), as `tests/test_date_words_dialogs.py`
`_fill` already does: the 📅 Button is the next tab stop after each date field, so `tab` where an AT
means "away from both date fields" is a blur, never a field step.

- **AT-5541** — the echo while typing, in one task dialog (`a`, the default board) and one project
  dialog (`p`, the default board):
  - task dialog: type `fri` in `#f-start` → its key line reads `start → Fri Dec 18`, and
    `#f-start.value` is `fri`; focus `#f-due`, type `sat` → `due → Sat Dec 12 · off`;
    focus `#f-title` → the line holds the keys again (`alt+s save`);
  - project dialog: type `fri` in `#f-start` → `start → Fri Dec 18`; focus `#f-due`, type `sat` →
    `due → Sat Dec 12 · off` (start's echo is not on the line);
  - focus `#f-start` and clear it → the line reads `start: fri · +3d · jan 11 · eom · YYYY-MM-DD`;
  - type `banana` in `#f-start` → `start → not a date`, its segment colour `#f43f5e`.
  - Covers HLR-5541, HLR-5543 (the plain refusal and its tone), HLR-5544.
- **AT-5542** — the calendar is the dialog's current choices. Four runs, each typing `jan 18` then
  `jan 26`:
  - the default board (MX + US), project dialog, project without a country → `start → Mon Jan 18 ·
    off`, `start → Tue Jan 26`;
  - a board with MX only on → `start → Mon Jan 18`, `start → Tue Jan 26`;
  - the default board, a task in a project whose country is IN, `#f-team` on `Default` →
    `start → Mon Jan 18`, `start → Tue Jan 26 · off`;
  - the same task with `#f-team` set to Mexico, then `#f-start` focused again → `start → Mon Jan 18`,
    `start → Tue Jan 26` — the line shows the new calendar once the field regains focus (R-E3-12).
  - Covers HLR-5542.
- **AT-5543** — the examples and the save untouched:
  - `p` opens the new-project dialog → focus `#f-start` → `start: fri · +3d · jan 11 · eom ·
    YYYY-MM-DD`; focus `#f-due` → the `due:` form; both fields' placeholders are `start` and `due`;
  - type `banana` in `#f-start`, `alt+s` → the shipped refusal notice, the dialog stays, the board
    file's bytes are unchanged, the line still reads `start → not a date`;
  - clear the field, type `fri`, `alt+s` → the dialog closes and the saved project's `start_date`
    is `2026-12-18`;
  - `a` opens the task dialog → its two empty, focused fields show the same two example lines.
  - Covers HLR-5545, HLR-5546.
- **AT-5544** — a hostile paste into a date field (`ctrl+v`, the clipboard stubbed with
  `taskboard.modals.grab_clipboard_text`), in one run:
  - a text holding a control character (`"\x07banana"`) → the line reads `start → not a date`, the
    app is alive, the dialog stays;
  - a 4,000-character text → `start → not a date`;
  - `[LINK=http://e]x` → `start → not a date`, no crash;
  - the board file's bytes are unchanged throughout.
  - Covers HLR-5543 (the hostile texts), HLR-5546 (nothing saved).

## 6. Slice of functions to change (verified at file:line on `770eb64`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | modals.py | `DATE_EXAMPLES` (new constant, beside `DATE_KEYS` `modals.py:452`) | new: `"fri · +3d · jan 11 · eom · YYYY-MM-DD"`, the one spelling of the examples line | LLR-5545.1 |
| 2 | modals.py | `date_echo(text, today, cal)` (new, beside `DatePickerMixin` `modals.py:385`) | new: the one echo builder — `None` for an empty text, `Text("not a date", HEX["over"])` on `DateWordError`, else `<Day Mon D>` in `HEX["mut"]` with ` · off` in `HEX["soon"]` when `not cal.is_workday(day)`; `<Day Mon D>` is built from the fixed `DAY3`/`MON3` tables beside `DATE_EXAMPLES` (the shipped `dates._WEEKDAYS`/`_MONTHS` shortened, never `strftime`), so the names do not follow `LC_TIME` (E3-incD5-4) | LLR-5541.3, LLR-5541.5, LLR-5542.1, LLR-5542.2, LLR-5542.7, LLR-5543.1–.4, LLR-5544.1 |
| 3 | modals.py | `DatePickerMixin.echo_calendar()` (new) | new: the board's calendar in the base (`board_calendar(self.board)`) | LLR-5542.3 |
| 4 | modals.py | `TaskModal.echo_calendar()` (new, override) | new: `#f-team`'s code → `_country_calendar(code, date.today().year)`; else `project_calendar(self.board, <#f-project's id>)`; else `board_calendar(self.board)` (R-E1-49) | LLR-5542.4, LLR-5542.5, LLR-5542.6 |
| 5 | modals.py | `ProjectModal.echo_calendar()` (new, override) | new: `#f-team`'s code → `_country_calendar(...)`; else `board_calendar(self.app.board)` — `ProjectModal` holds no board of its own (`modals.py:1468-1473`) | LLR-5542.3, LLR-5542.5 |
| 6 | modals.py | `DatePickerMixin.date_field()` (new) | new: `"f-start"` or `"f-due"` while that Input has focus, else `None` | LLR-5541.1, LLR-5541.4, LLR-5541.6 |
| 7 | modals.py | `DatePickerMixin.echo_line(field_id, width)` (new) | new: the key line's `Text` — `<name> → ` prefix in `HEX["mut"]` then `date_echo`'s pieces, or `<name>: <DATE_EXAMPLES>` for an empty field (that whole line also `HEX["mut"]`); `today` is `date.today()` (the patched `modals.date` seam), `width` is the key widget's own content width (`#task-keys` = `self.app.size.width - 2`, `.modal-keys` = `MODAL_KEYS_W`); built from `Text` pieces, never a markup string, fitted to `width` (E3-incD5-5) | LLR-5541.1, LLR-5541.3, LLR-5541.5, LLR-5543.4, LLR-5545.1 |
| 8 | modals.py | `DatePickerMixin.show_echo()` (new) | new: remember the key line's own content (`.date-keys`) only when nothing is remembered (`_keys_under_echo is None`), then write `echo_line` for the date field that has focus on every call; `today` is `date.today()` (the `modals.date` seam) and `width` the key widget's content width (R-E3-11, E3-incD5-5) | LLR-5541.2, LLR-5541.4 |
| 9 | modals.py | `DatePickerMixin.hide_echo()` (new) | new: put the remembered key line back, forget it, and re-fit the task dialog's keys (`_fit_width(self.app.size.width)`) for the width they return to (R-E3-11, E3-incD5-5) | LLR-5541.6 |
| 10 | modals.py | `DatePickerMixin.on_input_changed(event)` (new) | new: `#f-start`/`#f-due` → `show_echo`; every other `Input.Changed` (`#f-name`, `#f-title`, `#f-team`, `#f-project`, `#md-name`, `#md-role`) returns at once — a `Select` posts `Select.Changed`, never `Input.Changed` (R-E3-12) | LLR-5541.2, LLR-5541.4 |
| 11 | modals.py | `DatePickerMixin.on_descendant_focus(event)` / `on_descendant_blur(event)` (new) | new: a date field taking focus → `show_echo`; no date field focused any more → `hide_echo`; Textual's dispatcher walks the classes and runs these handlers itself, so no dialog handler calls `super()` (R-E3-11) | LLR-5541.1, LLR-5541.6, LLR-5545.1 |
| 12 | modals.py | `TaskModal._fit_width` (`992`) | changed: while a date field has focus it leaves `#task-keys` to the echo; otherwise it rewrites the keys as today | LLR-5541.6 |
| 13 | modals.py | `TaskModal.compose` (`882`) | changed: `#task-keys` gains `classes="date-keys"` (`985`) | LLR-5541.1 |
| 14 | modals.py | `ProjectModal.compose` (`1475`) | changed: the two date `Input`s' placeholder becomes `start`/`due` (`1500`, `1505`); the key Label gains `classes="modal-keys date-keys"` (`1529`) | LLR-5541.1, LLR-5545.3 |
| 15 | modals.py | the `from .models import (…)` list (`41-48`) | changed: add `board_calendar`, `project_calendar`, `_country_calendar` | LLR-5542.3, LLR-5542.4, LLR-5542.5 |

**Count:** 15 slice units in 1 source file (`modals.py`), one group.

`read_date_word`, `DateWordError` and `refusal_notice` (`dates.py:55`, `44`, `114`) are reused
unchanged, as are `board_calendar` (`models.py:2222`), `project_calendar` (`models.py:2346`),
`_country_calendar` (`models.py:2291`, the seat `task_calendar` already imports privately),
`country_code` and `key_line` (`keymap.py:201`), and `_read_dates` (`modals.py:399-419`) — the save
path LLR-5546.2/.3 pin. `Text` and `HEX` are already imported (`modals.py:26`, `55`). No key
changes: `alt+s` (`FORM_KEYS`, `modals.py:451`), `a` (`keymap.py:78`), `p` and `P`
(`keymap.py:150-151`), `e` (`modals.py:1579`) and `ctrl+v` (`modals.py:1463`) already reach these
dialogs; the echo is a message handler, not a key, and `taskboard.tcss` is untouched (the key lines
keep their place, height and style).

## 7. Counts

6 HLR, 24 LLR, 4 AT, 24 TC (TC-5861..TC-5884); 1 source file.

## 8. Rulings applied

- R-E1-19, R-E1-20 (the echo, its three forms, the examples) — surface amended by R-E1-48.
- R-E1-48 — the key line of both dialogs while a date field has focus, the keys back on blur, the
  `start`/`due` placeholders (a deviation from mock A, for the owner at the batch end: §9).
- R-E1-49 — the dialog's calendar follows its own current choices (`#f-team`, else the project /
  the board).
- R-E1-50 — the tones: `mut` for the echo, `soon` for ` · off`, `over` for `not a date`.
- R-E3-11 (E3-incD5-1, E3-incD5-3) — the key line is remembered once, from mount; the echo is
  computed fresh on each focus or change, and blur restores the remembered keys. The focus handler
  does not call `super()`: Textual's dispatcher already walks the classes.
- R-E3-12 (E3-incD5-2) — no `Select.Changed` trigger: the echo is recomputed when a date field gains
  focus and on each change in it, so a `Team`/`Project` change shows on the next focus; LLR-5542.6 is
  re-based on that focus and AT-5542's fourth run ends with the field focused again.
- E3-incD5-4/5/7/8 (MINOR, as proposed) — the `<Day Mon D>` names from a fixed table, the echo
  nodes' `today`/`width`/prefix pinned, the `tab` arms re-based on a focus by id, and the three
  hostile texts added to the oracle's `line.start`.
- The section's other rulings (R-E1-21..R-E1-47) belong to incD1–incD4; none names this
  increment's code, and R-E1-31 (incD2's undo of an append) has no surface here — the echo adds no
  undo path and no dump.

## 9. Open questions

Everything the draft asked is answered; what stays open is the owner's, and it is named where.

1. **The task dialog's `#f-start`/`#f-due` could not carry a border subtitle (the draft's Q1).**
   **Answered by R-E1-48.** Measured on this tree with Textual 8.2.8, `TaskboardApp` at 118x40 and
   140x45, the task dialog open: the field is 13 cells wide and 1 row tall and its only border edge
   is the left one — `#task-box Input, … { height: 1; min-height: 1; border: none; border-left: tall
   #0d1219 }` (`taskboard.tcss:197-202`), `#task-box .date-input { width: 13; padding: 0 0 0 1 }`
   (`taskboard.tcss:239-242`) — and Textual paints a border label only on a top or bottom edge
   (`_styles_cache.render_line`), so a subtitle set there is never painted. Giving the fields a
   bordered 3-row look would be a `taskboard.tcss` change and would re-lay out the chip row. R-E1-48
   moves the echo to the dialog's key line, which exists in both dialogs, needs no CSS and costs no
   note row. **Still open: the owner's verdict on that deviation from mock A**, which R-E1-48 itself
   defers to the batch end; nothing in this increment needs it to land.
2. **Which calendar while the dialog is open, and does a mid-edit `Team` change move the suffix (the
   draft's Q2)?** **Answered by R-E1-49.** The task dialog's `#f-team` country, else the selected
   project's calendar, else the board's; the project dialog's `#f-team`, else the board's; the
   select's change rewrites the line at once (LLR-5542.6), so a change made while the dialog is open
   moves the suffix.
3. **The tone of a valid echo (the draft's Q3).** **Answered by R-E1-50.** The echo is `mut`
   `#8b98a5`, ` · off` is `soon` `#fbbf24`, `not a date` is `over` `#f43f5e` — three LLRs, each with
   its painted-segment threshold (LLR-5541.5, LLR-5542.7, LLR-5543.2).
4. **Nothing else open.** The examples line fits both key lines (44 cells against 54 and 78), and
   the widest echo is 24 cells (`examples.json` `widths`); both are thresholds, not open questions.
