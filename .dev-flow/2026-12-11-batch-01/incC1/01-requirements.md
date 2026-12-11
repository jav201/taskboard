# Requirements — taskboard — incC1, the calendar section in Setup (batch 2026-12-11-batch-01)

E1 rulings: `.dev-flow/2026-12-11-batch-01/00-e1-rulings.md` (R-E1-1 … R-E1-7, R-E1-22 … R-E1-26,
R-E1-31, R-E1-33). E3 rulings: `.dev-flow/2026-12-11-batch-01/00-e3-rulings.md` (R-E3-1 … R-E3-5).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5401, HLR-5401..5408, LLR-5401.n..5408.n, AT-5401..5405.
> - Test cases: LLR-540k.n → TC-(5500 + 5·(k−1) + n), so LLR-5401.n → TC-550n,
>   LLR-5402.n → TC-550(5+n), LLR-5403.n → TC-551(0+n), LLR-5404.n → TC-551(5+n),
>   LLR-5405.n → TC-552(0+n), LLR-5406.n → TC-552(5+n), LLR-5407.n → TC-553(0+n),
>   LLR-5408.n → TC-553(5+n).
>
> Base: `d8126ff` (main `c58f5bc` + the batch-2 CI record). Commission: `COMMISSION.md` (incC1).
> Rulings implemented here: R-E1-1 … R-E1-7 (R-E1-2 for the typed dates), from the
> drafts' open questions R-E1-22 … R-E1-26 and R-E1-31, and the E3 rulings R-E3-1 … R-E3-5
> (`00-e3-rulings.md`). The `counters` row is incC2's; this file fixes only its place in the row
> order (R-E1-3 row 5) and its inert text `counters   calendar days` (R-E1-33), never its content
> or behaviour.
>
> Every computed date and holiday in a threshold is read from `incC1/examples/examples.json`,
> produced by `examples/compute_examples.py` (run with the project interpreter, `holidays` 0.110,
> national level, observed days included — the same set `board_calendar` resolves). None is typed
> by hand. TODAY for every threshold is Friday 2026-12-11 unless a row names another.

## 1. Scope

**In:**
- The calendar as the fourth section of Setup, after roster, and the `tab` cycle over four sections.
- The rows of the section, in the ruling's order: `working days` (read-only), one row per offered
  country, the `own days off` group, the `not a day off` group, the `counters` row (place only) and
  the `next off:` preview.
- `space` on a country row and `↵` as its alias; `a` (and `↵` on a group) and `x` on the two date
  groups; the typed-date prompt and its refusal; the limits on a date list; staging and
  `ctrl+s`/`esc`.
- The save format of `settings["calendar"]`.

**Not in (R-E1-3, commission):**
- The `counters` row's content and behaviour (incC2).
- The gantt's per-row country slot and shading (incC3).
- The task and project country fields and their dialogs (incC3).
- The typed-date live echo and empty-field examples (incC4).
- Holiday subdivisions (owner: national only), time zones, mouse.

**Definitions.**
- `HOLIDAY_CODES` = `("MX", "US", "DE", "IN", "CZ")` (`models.py:2172`, `dates.py:203`). The
  country-name table (R-E1-1) maps: MX → Mexico, US → United States, DE → Germany, IN → India,
  CZ → Czech Republic.
- *On / off:* a country is *on* when its code is in the staged `countries`, else *off*.
- *Day off* of the staged calendar: a national holiday of an on country, or an own added date, that
  is not a dropped date; a Saturday or Sunday is always off (weekend `{5, 6}`, R-E1-7 of batch 2).
- `<Mon D YYYY>`: the three-letter month name, the day without a leading zero, and the four-digit
  year — e.g. `Jan 28 2027`, `Feb 1 2027`.
- `<Mon D>`: the three-letter month name and the day without a leading zero — e.g. `Dec 25`,
  `Jan 1`.
- *Notices (exact):*
  - full list: `Calendar: at most 366 dates in a list`
  - already listed: `Calendar: <Mon D YYYY> is already listed`
  - typed-date refusal: `refusal_notice("date", text)` (incB2, `dates.py:114`): full form
    `Not a date: date "<text>" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` when the stripped
    text is ≤32 characters with no control character, else the short form
    `Not a date: date — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`.
- *Preview:* the `next off:` line lists, in ascending order, up to the next five dates strictly
  after today that the staged calendar takes off and that are not weekend days, within the next
  366 days; fewer when there are fewer, and `next off: none` when there are none (R-E1-22,
  R-E3-2). The line reads today through the `models.date` seam (`date.today()`), as
  `board_calendar` does (R-E3-4); the tests freeze it to 2026-12-11.

TODAY for every threshold is Friday 2026-12-11. The country rows of a default board read, in
order, `Mexico on`, `United States on`, `Germany off`, `India off`, `Czech Republic off`.

## 2. Source user story

- **US-5401.** As the board owner, I choose in Setup which countries' national holidays the board
  keeps, and I add or drop the board's own dates, without editing the board file.

## 3. High-level requirements

### HLR-5401 — the calendar is the fourth section of Setup
- **Traceability:** US-5401 · COMMISSION incC1 · R-E1-3.
- **Statement:** The system shall add the calendar as a fourth Setup section, after roster, named
  `calendar`, and cycle the cursor over four sections with `tab`.
- **Validation:** `test` — `render_setup` at layer 0; the keys through the pilot.
- **Numeric pass threshold:** all LLR-5401.n thresholds.
- **Acceptance test(s):** AT-5401.
- **Negative control:** keep three sections (base): TC-5501 RED.

### HLR-5402 — the section shows the working-day, country and date rows
- **Traceability:** US-5401 · R-E1-1 · R-E1-3 (rows 1–4).
- **Statement:** The system shall show the section's rows in the ruling's order, each country by
  name, and each date as `<Mon D YYYY>` with the country tag on a dropped holiday.
- **Validation:** `test` — `render_setup` at layer 0; the keys through the pilot.
- **Numeric pass threshold:** all LLR-5402.n thresholds.
- **Acceptance test(s):** AT-5401.
- **Negative control:** show a country's code instead of its name: TC-5507 RED.

### HLR-5403 — `space` toggles a country and is inert elsewhere in the section
- **Traceability:** US-5401 · R-E1-3 (row 2, row 1 read-only) · R-E1-24.
- **Statement:** The system shall flip a country between `on` and `off` for each `space` on its
  row, change nothing for `space` on any other row of the section, and let `↵` stand for
  `space` on a country row and for `a` on a date-group row.
- **Validation:** `test` — `action_setup_toggle` through the pilot.
- **Numeric pass threshold:** all LLR-5403.n thresholds.
- **Acceptance test(s):** AT-5402.
- **Negative control:** toggle the `working days` row: TC-5512 RED.

### HLR-5404 — `a` and `x` edit the date lists, and a typed date reuses incB2
- **Traceability:** US-5401 · R-E1-2 · R-E1-3 (rows 3–4).
- **Statement:** The system shall add a date on `a`, remove one on `x`, read every typed date with
  `read_date_word`, and refuse a non-date word with `refusal_notice("date", text)`.
- **Validation:** `test` — the setup actions and the prompt through the pilot.
- **Numeric pass threshold:** all LLR-5404.n thresholds.
- **Acceptance test(s):** AT-5402, AT-5403.
- **Negative control:** store the typed text unparsed: TC-5517 RED.

### HLR-5405 — a date list is bounded and a date is never in both lists
- **Traceability:** US-5401 · R-E1-5 · R-E3-5.
- **Statement:** The system shall keep at most 366 dates in a list, refuse a full list and a
  duplicate in place, and move a date added to one list out of the other.
- **Validation:** `test` — the staging mutation at layer 0 (the `a`-date handler); the
  key-reachable parts through the pilot.
- **Numeric pass threshold:** all LLR-5405.n thresholds.
- **Acceptance test(s):** AT-5403 (duplicate); the full-list and move cases at layer 0.
- **Negative control:** allow the 367th date: TC-5521 RED.

### HLR-5406 — edits stage, `ctrl+s` writes and `esc` discards
- **Traceability:** US-5401 · R-E1-4 · R-E3-1 · R-E3-3.
- **Statement:** The system shall stage calendar edits in Setup, write `settings["calendar"]` only
  on `ctrl+s` (weekend `[5, 6]`, on codes in `HOLIDAY_CODES` order, sorted de-duplicated ISO dates,
  other keys kept, a non-dict old entry read as `{}`), stage the default on a board with no
  `calendar`, and discard on `esc`.
- **Validation:** `test` — the setting writer at layer 0; the save/exit path through the pilot.
- **Numeric pass threshold:** all LLR-5406.n thresholds.
- **Acceptance test(s):** AT-5401, AT-5402, AT-5403.
- **Negative control:** write the file on `esc`: TC-5530 RED.

### HLR-5407 — the `next off:` preview reads the staged calendar
- **Traceability:** US-5401 · R-E1-3 (row 6) · R-E1-22 · R-E1-23 · R-E3-2 · R-E3-4.
- **Statement:** The system shall show a `next off:` preview of up to the next five non-weekend
  days off after today (within the next 366 days, fewer when there are fewer, R-E3-2), read from
  the staged state so a toggle or an add shows its effect before saving, and read
  `next off: none` when there is none; the line is drawn, not selectable.
- **Validation:** `test` — `render_setup` at layer 0; the keys through the pilot.
- **Numeric pass threshold:** all LLR-5407.n thresholds.
- **Acceptance test(s):** AT-5401, AT-5404, AT-5405.
- **Negative control:** include weekend days in the preview: TC-5531 RED.

### HLR-5408 — every country off is allowed, names on screen and codes in the file
- **Traceability:** US-5401 · R-E1-6 · R-E1-7.
- **Statement:** The system shall allow all countries off (weekend plus the own days off only,
  nothing else warns), show names on screen, and keep codes in the file.
- **Validation:** `test` — `render_setup` and the save path through the pilot.
- **Numeric pass threshold:** all LLR-5408.n thresholds.
- **Acceptance test(s):** AT-5405, AT-5402.
- **Negative control:** write the names into `countries`: TC-5537 RED.


### HLR-5409 — the Setup view follows its cursor when taller than the screen

- **Traceability:** US-5401 · R-E5-5 (E5, the conductor's capture at the owner's half-split size).
- **Statement:** The system shall keep the Setup cursor's row on screen when the Setup view is taller than the screen.
- **Validation:** `test` — `render_setup` with a height, and real keys at 194x29.
- **Numeric pass threshold:** all LLR-5409.n thresholds.
- **Acceptance test(s):** AT-5406.
- **Negative control:** draw every line (the incC1 E4 code) → at 194x29 the counters row is off screen: RED.

## 4. Low-level requirements

### 4.1 The section and its cycle (HLR-5401)

- **LLR-5401.1 — Ubiquitous.** The system shall show the Setup header naming four sections in the
  order `team · projects · roster · calendar`.
  - Threshold: the rendered header text holds `SETUP` and `· team · projects · roster · calendar`;
    1/1.
  - *NC:* keep the three-section header (base) → `calendar` missing: RED. (TC-5501)
- **LLR-5401.2 — Ubiquitous.** The system shall draw the calendar section after the roster section,
  headed `calendar` in the same style as the other section headings.
  - Threshold: the rendered text holds a `roster` heading before a `calendar` heading, and a line
    `  calendar`; 2/2.
  - *NC:* draw calendar before roster → the order flips: RED. (TC-5502)
- **LLR-5401.3 — Event.** When `tab` is pressed in Setup, the system shall move the cursor to the
  next of the four sections in the order team → projects → roster → calendar → team.
  - Threshold: from team, `tab`×3 selects calendar; `tab`×4 selects team again; 4/4.
  - *NC:* cycle three sections (base) → calendar is never reached: RED. (TC-5503)

### 4.2 The rows (HLR-5402)

- **LLR-5402.1 — Ubiquitous.** The system shall show the first calendar row as `working days` with
  the control `Mon–Fri`.
  - Threshold: one rendered row holds both `working days` and `Mon–Fri`; 1/1.
  - *NC:* render the weekend as `Mon–Sun` → the row reads `Mon–Sun`: RED. (TC-5506)
- **LLR-5402.2 — Ubiquitous.** The system shall show one row per offered country, in
  `HOLIDAY_CODES` order, each with its name and `on` or `off`.
  - Threshold: the default board shows, in order, `Mexico` … `on`, `United States` … `on`,
    `Germany` … `off`, `India` … `off`, `Czech Republic` … `off`; 5/5.
  - *NC:* print the code as the row label → `MX` appears where `Mexico` should: RED. (TC-5507)
- **LLR-5402.3 — Ubiquitous.** The system shall show the `own days off` group heading, then one row
  per added date written `<Mon D YYYY>`, in ascending order.
  - Threshold: with no added date, the heading alone; with `2027-01-28` added, a row
    `Jan 28 2027` (`examples.json` `fmt_jan_28_2027`); 2/2.
  - *NC:* write the ISO string `2027-01-28` as the row → the `<Mon D YYYY>` form is absent: RED.
    (TC-5508)
- **LLR-5402.4 — Ubiquitous.** The system shall show the `not a day off` group heading, then one
  row per dropped date written `<Mon D YYYY>`.
  - Threshold: with `2027-02-01` dropped, a row `Feb 1 2027` (`examples.json` `fmt_feb_1_2027`);
    1/1.
  - *NC:* omit the dropped row → the date is not shown: RED. (TC-5509)
- **LLR-5402.5 — Ubiquitous.** The system shall append ` (<Country>)` to a dropped-date row when
  the date is a national holiday of at least one on country, naming the first such country in
  `HOLIDAY_CODES` order, and append nothing otherwise.
  - Threshold (MX + US on): dropped `2027-02-01` reads `Feb 1 2027 (Mexico)`; `2027-11-25` reads
    `Nov 25 2027 (United States)`; `2027-10-04` reads `Oct 4 2027`; `2027-12-25` (both) reads
    `Dec 25 2027 (Mexico)` (`examples.json` `tag_2027-*`); 4/4.
  - *NC:* name the last on country for a shared holiday → `Dec 25 2027 (United States)`: RED.
    (TC-5510)

### 4.3 `space` (HLR-5403)

- **LLR-5403.1 — Event.** When `space` is pressed while the cursor is on a country row, the system
  shall flip that country between `on` and `off` in the staged state.
  - Threshold: MX `on` → `off` → `on`; DE `off` → `on`; 3/3.
  - *NC:* ignore the key → the row never flips: RED. (TC-5511)
- **LLR-5403.2 — Event.** When `space` is pressed while the cursor is on any other row of the
  calendar section (the `working days` row, a group heading, a date row, the `counters` row), the
  system shall change nothing.
  - Threshold: `space` on `working days` keeps `Mon–Fri`; `space` on a date row keeps the date;
    2/2.
  - *NC:* toggle the `working days` row → `Mon–Fri` changes: RED. (TC-5512)
- **LLR-5403.3 — Event.** When `↵` (enter) is pressed while the cursor is in the calendar
  section, the system shall act as `space` on a country row and as `a` on the `own days off` or
  `not a day off` group row, and do nothing on the `working days` row or a date row. (The
  `counters` row's `↵` is incC2's.)
  - Threshold: `↵` on the MX row flips it `on`→`off`; `↵` on the `own days off` group opens the
    date prompt; `↵` on the `working days` row changes nothing; `↵` on a date row changes
    nothing; 4/4.
  - *NC:* ignore `↵` on a country row → the row never flips: RED. (TC-5513)

### 4.4 `a` and `x`, and the typed date (HLR-5404)

- **LLR-5404.1 — Event.** When `a` is pressed while the cursor is on the `own days off` group or
  the `not a day off` group, the system shall open a date prompt to type a date.
  - Threshold: `a` on the `own days off` group opens a prompt; `a` on the `not a day off` group
    opens a prompt; 2/2.
  - *NC:* do nothing → no prompt opens: RED. (TC-5516)
- **LLR-5404.2 — Event.** When a valid date word is typed into the date prompt, the system shall
  read it with `read_date_word` and stage the resolved date in that group's list.
  - Threshold: typing `2027-01-28` on the `own days off` group stages `Jan 28 2027`; typing
    `2027-02-01` on the `not a day off` group stages `Feb 1 2027` (shown `Feb 1 2027 (Mexico)`);
    2/2.
  - *NC:* store the typed text verbatim → the row reads `2027-01-28`: RED. (TC-5517)
- **LLR-5404.3 — Event.** When the date prompt is cancelled or its text is empty, the system shall
  stage nothing.
  - Threshold: cancel the prompt → no row; submit an empty prompt → no row; 2/2.
  - *NC:* stage an empty date row → a blank row appears: RED. (TC-5518)
- **LLR-5404.4 — Event.** When `x` is pressed while the cursor is on a date row (added or dropped),
  the system shall remove that date from its list.
  - Threshold: `x` on the added `Jan 28 2027` removes it; `x` on the dropped `Feb 1 2027` removes
    it; 2/2.
  - *NC:* ignore the key → the row stays: RED. (TC-5519)
- **LLR-5404.5 — If the typed text is not a date word, then the system shall show
  `refusal_notice("date", text)` and stage nothing.
  - Threshold: typing `banana` shows `Not a date: date "banana" — use fri, +3d, +2w, jan 11, eom or
    YYYY-MM-DD` and adds no row; a text with a control character or longer than 32 characters shows
    the short notice `Not a date: date — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` and adds no
    row; 4/4 (`examples.json` `refusal_full`/`refusal_short`).
  - *NC:* stage the raw text → a row for `banana` appears: RED. (TC-5520)

### 4.5 The limits (HLR-5405)

- **LLR-5405.1 — If a date list holds 366 dates and `a` stages one more into it, then the system
  shall refuse in place with the notice `Calendar: at most 366 dates in a list` and add nothing.
  - Threshold: a full `own days off` list + `2027-01-01` → the notice, the list stays 366; the same
    for a full `not a day off` list; 4/4 (two lists × notice + unchanged).
  - *NC:* allow the 367th date → the list grows: RED. (TC-5521)
- **LLR-5405.2 — If a date added is already in that same list, then the system shall change nothing
  and show `Calendar: <Mon D YYYY> is already listed`.
  - Threshold: the `own days off` list holds `2027-01-28`; `a` `2027-01-28` again → the notice
    `Calendar: Jan 28 2027 is already listed` (`examples.json` `already_listed_notice`), the list
    unchanged; 2/2.
  - *NC:* add the duplicate → the date appears twice: RED. (TC-5522)
- **LLR-5405.3 — If a date added is already in the other list, then the system shall move it out of
  the other list into this one, so a date is never both added and dropped; the full-list refusal
  comes first (R-E3-5), so a date that would move into a full list is refused and both lists stay
  unchanged.
  - Threshold: `2027-02-01` is dropped; `a` `2027-02-01` on the `own days off` group → it appears
    under `own days off` and leaves the `not a day off` list; the `own days off` list holds 366
    dates and `2027-02-01` is dropped; `a` `2027-02-01` on the `own days off` group → the notice
    `Calendar: at most 366 dates in a list` and both lists unchanged; 4/4.
  - *NC:* keep it in both lists → the date shows in both groups: RED. (TC-5523)

### 4.6 Staging and save (HLR-5406)

- **LLR-5406.1 — State.** While the Setup view is open, the system shall apply calendar edits to
  the staged copy only, leaving `board.settings["calendar"]` unchanged until `ctrl+s`.
  - Threshold: toggle MX off and add a date → `board.settings` unchanged; after `ctrl+s` it
    changes; 2/2.
  - *NC:* mutate `board.settings` on the toggle → the setting changes before save: RED. (TC-5526)
- **LLR-5406.2 — Event.** When Setup is opened on a board whose settings hold no `calendar` entry,
  the system shall stage the default: MX and US on, nothing added or dropped.
  - Threshold: such a board → the rows show MX `on`, US `on`, DE/IN/CZ `off`, and no date rows; 3/3.
  - *NC:* stage all countries off → the rows show MX `off`, US `off`: RED. (TC-5527)
- **LLR-5406.3 — If the board's `calendar` entry is not a dict, or its `countries`/`add`/`drop`
  hold wrong-typed or unknown entries, then the system shall stage it leniently: a non-dict entry
  reads as the default, and only valid codes and valid ISO dates are kept, at most 366 dates, the
  kept codes in `HOLIDAY_CODES` order whatever the file's order (R-E3-1).
  - Threshold: `{"calendar": 7}` → the default; `countries` not a list → the default;
    `countries: ["XX","US","MX","US"]` → MX and US, de-duplicated in `HOLIDAY_CODES` order;
    `countries: ["US","MX"]` → `("MX","US")`; `add: ["banana","2027-01-28", 123]` → only
    `2027-01-28`; 5/5.
  - *NC:* raise on a wrong type → Setup fails to open: RED. (TC-5528)
- **LLR-5406.4 — Event.** When `ctrl+s` is pressed, the system shall write `settings["calendar"]`
  with `weekend` as `[5, 6]`, `countries` as the on codes in `HOLIDAY_CODES` order whatever the
  staged order (R-E3-1), and `add` and `drop` as sorted ISO strings without duplicates, each
  written as `[]` when empty, keeping every other key of the existing entry (including `counters`)
  unchanged, and reading a non-dict existing entry as `{}` (R-E1-25, R-E3-3).
  - Threshold: MX off, DE on, `2027-01-28` then `2027-01-27` added, `2027-02-01` dropped → the file
    holds `{"weekend": [5, 6], "countries": ["US", "DE"], "add": ["2027-01-27", "2027-01-28"],
    "drop": ["2027-02-01"]}` (`examples.json` `save_example`); the on codes staged
    `("US","CZ","DE")` (CZ then DE toggled on) → the file holds `"countries": ["US","DE","CZ"]`;
    with nothing added or dropped, the file holds `"add": []` and `"drop": []`
    (`save_example_empty`); an entry holding `{"weekend": [5, 6], "countries": ["MX"], "note":
    "x"}` keeps `"note": "x"`; an entry holding a `"counters"` key keeps it unchanged; a non-dict
    entry (`{"calendar": 7}`) is read as `{}` and written as the default; 10/10.
  - *NC:* keep the insertion order of `add` → `["2027-01-28", "2027-01-27"]`: RED. (TC-5529)
- **LLR-5406.5 — Event.** When `esc` is pressed, the system shall discard the staged calendar edits
  and leave the board file byte-identical.
  - Threshold: toggle a country and add a date, then `esc` → `board.settings` unchanged and the file
    bytes unchanged; 2/2.
  - *NC:* write the file on `esc` → the bytes change: RED. (TC-5530)

### 4.7 The preview (HLR-5407)

- **LLR-5407.1 — Ubiquitous.** The system shall show a preview line `next off: ` followed by up to
  the next five dates after today that the staged calendar takes off and that are not weekend days,
  within the next 366 days (fewer when there are fewer, R-E3-2), each written `<Mon D>` and joined
  by ` · `.
  - Threshold: the default board (MX + US) from 2026-12-11 shows
    `next off: Dec 25 · Jan 1 · Jan 18 · Feb 1 · Feb 15` (`examples.json` `next_off_default`); 1/1.
  - *NC:* include weekend days → the preview starts `Dec 12 · Dec 13 …`: RED. (TC-5531)
- **LLR-5407.2 — State.** While the calendar section is shown, the system shall read the preview
  from the staged state, so a toggle or a staged date changes it before save (R-E1-31).
  - Threshold: with US toggled off (MX only) the line reads
    `next off: Dec 25 · Jan 1 · Feb 1 · Mar 15 · Sep 16` (`examples.json` `next_off_mx`); 1/1.
  - *NC:* read the saved calendar → the line is unchanged after the toggle: RED. (TC-5532)
- **LLR-5407.3 — State.** While the staged calendar takes off no non-weekend day in the next 366
  days, the system shall show the preview line `next off: none` (R-E1-22).
  - Threshold: with every country off and nothing added or dropped (TODAY 2026-12-11), the line
    reads `next off: none` (`examples.json` `next_off_none`); 1/1.
  - *NC:* show `none` when a day is off → the default board reads `next off: Dec 25 · Jan 1 · Jan
    18 · Feb 1 · Feb 15`, not `none`: RED. (TC-5533)
- **LLR-5407.4 — State.** While the calendar section is shown, the system shall draw the `next off:`
  preview as a plain, non-selectable line: the Setup cursor lands only on the section's
  `9 + len(add) + len(drop)` rows and never on the preview (R-E1-23).
  - Threshold: with the default board (nothing added or dropped), the calendar section holds 9
    cursor rows and the preview is not one of them; the cursor cycles over exactly those 9 rows and
    never selects the preview; 2/2.
  - *NC:* make the preview a cursor row → the cursor lands on it: RED. (TC-5534)
- **LLR-5407.5 — State.** While the staged calendar takes off fewer than five non-weekend days in
  the next 366 days, the system shall list exactly those dates, however few (R-E3-2).
  - Threshold: every country off and `2027-03-04` added → the line reads `next off: Mar 4`
    (`examples.json` `next_off_fewer`); 1/1.
  - *NC:* pad to five → the line lists extra dates: RED. (TC-5535)

### 4.8 No country on; names vs codes (HLR-5408)

- **LLR-5408.1 — Event.** When every country is toggled off, the system shall allow it: all country
  rows show `off` and nothing else warns.
  - Threshold: toggle MX and US off → all five rows `off`, and no warning notice; 2/2.
  - *NC:* refuse the last toggle → the final row stays `on`: RED. (TC-5536)
- **LLR-5408.2 — Ubiquitous.** The system shall keep the country codes in the file and the names on
  screen.
  - Threshold: after `ctrl+s`, the file holds codes (`["MX", "US"]`, `save` path), and no rendered
    row shows a code as its label; 2/2.
  - *NC:* write the names into `countries` → the file holds `"Mexico"`: RED. (TC-5537)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest over a board file in `tmp_path` (`app.run_test`), pressing
the real keys; `tests/conftest.py` already points `Path.home()` at a temporary folder, and the
`date` seam is frozen to 2026-12-11. The cursor is placed by setting `app._setup_state` fields, as
the existing setup tests do (`tests/test_setup_help.py`).

- **AT-5401** — the section, its rows and the preview. A board with no `calendar` setting, press
  `0` to open Setup, then `tab` three times:
  - the header reads `SETUP · team · projects · roster · calendar`;
  - the section shows `calendar`, `working days` `Mon–Fri`, the five country rows in order with MX
    and US `on`, the `own days off` and `not a day off` headings with no date rows, and the preview
    `next off: Dec 25 · Jan 1 · Jan 18 · Feb 1 · Feb 15`.
  - Covers HLR-5401, HLR-5402, LLR-5406.2, LLR-5407.1.
- **AT-5402** — edit and save. A board with no `calendar` setting:
  - toggle MX off and DE on; on the `own days off` group press `a`, type `2027-01-28`;
  - press `esc` → the board file is byte-identical (LLR-5406.5);
  - reopen Setup, repeat the edits, press `ctrl+s` → the file's `settings.calendar` equals
    `{"weekend": [5, 6], "countries": ["US", "DE"], "add": ["2027-01-28"], "drop": []}` and the
    saved countries are codes, not names (LLR-5408.2); the app returned to the previous view.
  - Covers HLR-5403, LLR-5404.1/.2, HLR-5406, LLR-5408.2.
- **AT-5403** — the refusals. A board with no `calendar` setting:
  - on the `own days off` group press `a`, type `banana` → the full refusal notice and no row;
  - add `2027-01-28`, then `a` and type `2027-01-28` again → `Calendar: Jan 28 2027 is already
    listed` and one row remains.
  - Covers LLR-5404.5, LLR-5405.2.
- **AT-5404** — the preview follows a toggle. A board with no `calendar` setting, in Setup on the
  calendar section:
  - the preview reads `next off: Dec 25 · Jan 1 · Jan 18 · Feb 1 · Feb 15`;
  - toggle US off → the preview reads `next off: Dec 25 · Jan 1 · Feb 1 · Mar 15 · Sep 16`.
  - Covers LLR-5407.2.
- **AT-5405** — every country off is allowed. A board with no `calendar` setting:
  - toggle MX off and US off → all five country rows read `off`, no warning notice appears, and the
    preview reads `next off: none` (`examples.json` `next_off_none`).
  - Covers LLR-5408.1, LLR-5407.3.

## 6. Slice of functions to change (verified at file:line on `d8126ff`)

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | dates.py | `COUNTRY_NAMES` (new table, beside `HOLIDAY_CODES` `dates.py:203`) | new: the five code→name pairs of R-E1-1 | LLR-5402.2, LLR-5402.5, LLR-5408.2 |
| 2 | G1 | models.py | `calendar_setting(old, countries, add, drop)` (new, near `_calendar_codes` `models.py:2177`) | new: the setting writer — weekend `[5, 6]`, on codes in `HOLIDAY_CODES` order whatever the staged order (R-E3-1), sorted de-duplicated ISO dates, every other key of `old` kept, a non-dict `old` read as `{}` (R-E3-3) | LLR-5406.4 |
| 3 | G1 | models.py | `staged_calendar(board)` (new) | new: the lenient read of `settings["calendar"]` into the staged shape (on codes, added dates, dropped dates), the default MX + US; reuses `_calendar_codes`/`_calendar_dates`, then re-sorts the codes by the `HOLIDAY_CODES` index (R-E3-1) | LLR-5406.2, LLR-5406.3 |
| 4 | G2 | app.py | `_stage_setup_state` (`2947`) | changed: also stage the calendar via `staged_calendar` into the I-C1-4 dict shape `state["calendar"]` (`countries`/`add`/`drop` lists, R-E3-3) | LLR-5406.2, LLR-5406.3 |
| 5 | G2 | app.py | `_setup_cursor_item` (`4358`) | changed: a fourth `calendar` section whose row count is `9 + len(add) + len(drop)` | HLR-5401, LLR-5403.1/.2 |
| 6 | G2 | app.py | `action_setup_section` (`4373`) | changed: cycle `% 4` | LLR-5401.3 |
| 7 | G2 | app.py | `action_setup_toggle` (`4448`) | changed: `space` on a country row flips it; a no-op on every other calendar row | LLR-5403.1, LLR-5403.2 |
| 8 | G2 | app.py | `action_setup_add` (`4471`) + new `_on_setup_date_added` (the prompt handler) | changed + new: `a` on a date group opens a date `TextPrompt`; the handler runs `read_date_word`, the limits (full-list first, R-E3-5) and the refusal | LLR-5404.1–.3, LLR-5404.5, LLR-5405.1–.3 |
| 9 | G2 | app.py | `action_setup_remove` (`4509`) | changed: `x` on a date row removes it | LLR-5404.4 |
| 10 | G2 | app.py | `action_setup_save` (`4294`) | changed: write `settings["calendar"]` via `calendar_setting` | LLR-5406.1, LLR-5406.4 |
| 11 | G2 | views.py | `render_setup` (`8673`) | changed: the fourth section, its rows in order (with the `counters` place drawn inert as `counters   calendar days`, R-E1-33), and the `next off:` preview from the staged state — up to five within the next 366 days, `next off: none` when none, today read through the `models.date` seam, drawn but not selectable (R-E3-2, R-E3-4) | HLR-5401, HLR-5402, HLR-5407 |
| 12 | G2 | app.py | `action_setup_edit` (`4381`) | changed: in the `calendar` section, `↵` on a country row runs the toggle, on a date-group row opens the date prompt, and on the `working days`/date rows does nothing | LLR-5403.3 |

**Count:** 12 slice units in 4 source files (`views.py`, `app.py`, `models.py`, `dates.py`), split
into two groups by file ownership:
- G1: `dates.py`, `models.py` (units 1–3).
- G2: `app.py`, `views.py` (units 4–12).

`action_setup_exit` (`app.py:4287`) needs no change: it already drops the staged state and writes
nothing, which is exactly LLR-5406.5. `read_date_word`/`refusal_notice` (`dates.py:55`, `114`) and
`national_holidays` (`dates.py:215`) are reused unchanged. The keys (`space` → `setup_toggle`,
`ctrl+s` → `setup_save`, `tab` → `toggle_presentation`, `a`/`x`/`enter`/`escape` dispatching on
`view_mode`) already reach these actions (`keymap.py:196-197`, `142-143`; `app.py:4548`, `4697`,
`4717`, `4660`, `4862`); the only key-surface changes are the `% 4` cycle, the `calendar` branch
inside the existing actions, and the `↵` branch in `action_setup_edit` (R-E1-24).

## 7. Counts

8 HLR, 31 LLR, 5 AT, 31 TC (TC-5501..5503, 5506..5513, 5516..5523, 5526..5535, 5536..5537); 4
source files.

## 8. Rulings applied

R-E1-1, R-E1-2, R-E1-3, R-E1-4, R-E1-5, R-E1-6, R-E1-7, R-E1-22, R-E1-23, R-E1-24, R-E1-25,
R-E1-26, R-E1-31, R-E1-33 (see `00-e1-rulings.md`), and the E3 rulings R-E3-1, R-E3-2, R-E3-3,
R-E3-4, R-E3-5 (see `00-e3-rulings.md`).

## 9. Open questions — resolved by the rulings

Each question the draft left open is now answered by its ruling id:

- **The preview when nothing is off** → answered by R-E1-22: the line reads `next off: none`
  (LLR-5407.3).
- **Selectability of the preview line** → answered by R-E1-23: the preview is drawn, not
  selectable; the cursor never lands on it (LLR-5407.4).
- **`↵ edit` on a calendar row** → answered by R-E1-24: the footer keeps `↵ edit`; `↵` acts as
  `space` on a country row and as `a` on a date-group row, and does nothing on the `working days`
  row or a date row (LLR-5403.3).
- **Empty `add`/`drop` on save** → answered by R-E1-25: both are written as `[]` when empty
  (LLR-5406.4).
- **`counters` key on save** → answered by R-E1-25: incC1's save keeps an existing `counters` key
  unchanged (LLR-5406.4); incC2 writes it always.
- **The Setup header vs the section heading** → answered by R-E1-26: both are kept — the Setup
  header gains `· calendar` (LLR-5401.1) and the section keeps its own `calendar` heading
  (LLR-5401.2).

Nothing remains open.

### 4.9 The view follows the cursor (HLR-5409, added at E5)

- **LLR-5409.1 — State.** While the Setup view has more lines than the screen's height, the system
  shall draw the header, the key line and a window of rows that holds the cursor's row, with a
  `↑ more` / `↓ more` marker on each cut side.
  - Threshold: the calendar section with one added and one dropped date and the cursor on the counters row,
    drawn at width 194 and height 20, gives at most 20 lines, the header first, the key line last, the
    `> counters` row, and a `more` marker in the first body rows; at 194x29 with real keys the
    counters row and the `next off:` preview are painted on screen; 2/2.
  - *NC:* draw every line → 25+ lines and, at 194x29, the counters row is not painted: RED. (TC-5538, AT-5406)
