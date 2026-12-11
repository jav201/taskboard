# Requirements — taskboard — incB4, national holidays per board (batch 2026-12-10-batch-01)

E1 rulings: `.dev-flow/2026-12-10-batch-01/00-e1-rulings.md` (R-E1-10..14)

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5131, HLR-5131..5135, LLR-5131.n..5135.n, AT-5131..5133.
> - Test cases: LLR-513k.n → TC-(5310 + 10·(k−1) + n).
>
> Base: the batch branch after incB3 is merged (incB4 fills incB3's `Calendar.holidays`).
> Commission: `COMMISSION.md` (incB4, and the owner's decisions: the `holidays` package,
> national holidays only). Owner, batch-1 form: «feriados: solo lista por tablero»; note:
> «Dias festivos -> Por tablero, mexico y US por defecto... agrega alemania, india y republica
> checa como opcionales».

## 1. Scope

**In:**
- The holiday set of a board: which national holidays, plus the board's own added and
  dropped dates.
- Working-day counts and moves skipping holidays. This follows from incB3's `Calendar`.
- The gantt shading a holiday like a weekend.
- The notice and the stored setting naming the default countries.
- The `holidays` package as a runtime dependency.

**Not in:**
- A dialog to choose countries or dates (incB5). Until then the board file is edited by
  hand.
- A per-step or per-project calendar (incB6).
- Subdivisions: states and regions (owner: national only).
- Holiday names on screen.
- Any country beyond MX, US, DE, IN and CZ.
- Reports and the presentation views.

**Definitions.**
- *Country codes:* `MX`, `US`, `DE`, `IN`, `CZ`.
- *A country's national holidays:* the dates the `holidays` package (≥ 0.110) lists for
  `country_holidays(<code>, years=…)`, with no subdivision and observed days included.
- *The year window:* today's year − 1 to today's year + 8 (R-E1-11). Outside it only
  weekends are non-working.
- *Today* is the local date the `models` module reads. Every test freezes it
  (`models.date`, the house seam) at the TODAY its threshold names, so the window follows
  that TODAY and never the wall clock (R-E3-15).
- *The board's calendar setting:* `settings["calendar"]`, shape I-B3-4 extended by I-B4-1:

  ```json
  {"weekend": [5, 6], "countries": ["MX", "US"], "add": ["2027-01-28"], "drop": ["2027-02-01"]}
  ```

- *The board's holiday set:* the union of the national holidays of its countries, plus its
  `add` dates, minus its `drop` dates.
- *Notice* (exact, replaces incB3's): `This board now counts working days (Mon–Fri, Mexico
  and United States holidays off)` (R-E4-13: the house law against second person reads the
  literal `US` as "us", so the countries are named in full).

TODAY is Wednesday 2026-12-09. Every expected date is in `incB4/examples/examples.json`,
computed by `examples/compute_examples.py` with `holidays` 0.110.

## 2. Source user story

- **US-5131.** As the owner, I want each board to skip Mexico's and the US's national
  holidays by default, and to let a board also skip Germany's, India's or the Czech
  Republic's and my own dates, so that working-day counts and moves skip the days my
  teams do not work.

## 3. High-level requirements

### HLR-5131 — a board's holidays are non-working days
- **Traceability:** US-5131 · COMMISSION incB4 · owner note · R-E1-10, R-E1-11.
- **Statement:** The system shall treat every date in the board's holiday set as a
  non-working day.
- **Validation:** `test` — `board_calendar` at layer 0.
- **Numeric pass threshold:** all LLR-5131.n thresholds.
- **Acceptance test(s):** AT-5131.
- **Negative control:** `board_calendar` with no holidays (incB3): TC-5311 RED.

### HLR-5132 — the countries are the board's choice, MX and US by default
- **Traceability:** US-5131 · owner note («mexico y US por defecto», «alemania, india y
  republica checa como opcionales») · R-E1-12.
- **Statement:** The system shall build the board's holiday set from the countries its
  calendar setting names, and from MX and US when it names none.
- **Validation:** `test` — `board_calendar` over setting variants.
- **Numeric pass threshold:** all LLR-5132.n thresholds.
- **Acceptance test(s):** AT-5132.
- **Negative control:** always MX and US: TC-5322 RED.

### HLR-5133 — an unreadable setting never breaks the board
- **Traceability:** US-5131 · the lenient-model law (a setting arrives from a file) ·
  R-E1-12.
- **Statement:** The system shall read the calendar setting leniently, ignoring any part it
  cannot read.
- **Validation:** `test` — `board_calendar` over hostile settings.
- **Numeric pass threshold:** all LLR-5133.n thresholds.
- **Acceptance test(s):** AT-5132.
- **Negative control:** read strictly → an exception: TC-5331 RED.

### HLR-5134 — the gantt shades a holiday like a weekend
- **Traceability:** US-5131 · COMMISSION incB4 ("The gantt shades a holiday like a
  weekend").
- **Statement:** The system shall shade on the board gantt every day cell whose days are all
  non-working days of the board.
- **Validation:** `test` — `render_gantt` styles.
- **Numeric pass threshold:** all LLR-5134.n thresholds.
- **Acceptance test(s):** AT-5133.
- **Negative control:** weekends only (base): TC-5341 RED.

### HLR-5135 — the notice and the stored setting name the default countries
- **Traceability:** US-5131 · R-E1-13. Amends LLR-5126.1 and LLR-5126.2 (incB3).
- **Statement:** The system shall name the default holiday countries in the working-day
  notice and store them in the setting it creates.
- **Validation:** `test` — the app opened on a board with no calendar setting.
- **Numeric pass threshold:** all LLR-5135.n thresholds.
- **Acceptance test(s):** AT-5131.
- **Negative control:** incB3's text and setting: TC-5351 RED.

## 4. Low-level requirements

### 4.1 The holiday set (HLR-5131)

- **LLR-5131.1 — Ubiquitous.** The system shall treat each national holiday of each of the
  board's countries within the year window as a non-working day.
  - Threshold, with the default MX and US:
    - 2027-02-01 (MX) and 2027-11-25 (US) are non-working;
    - 2027-10-04 and 2027-03-29 are working;
    - 4/4.
  - *NC:* no holidays (incB3) → 2027-02-01 working: RED. (TC-5311)
- **LLR-5131.2 — Ubiquitous.** The system shall skip a holiday when it moves a date by working
  days and when it counts working days.
  - Threshold:
    - `+` from 2027-01-29 → 2027-02-02;
    - `+` from 2027-11-24 → 2027-11-26;
    - the working days from 2027-01-29 to 2027-02-03 → 2;
    - 3/3.
  - *NC:* weekends only → 2027-02-01: RED. (TC-5312)
- **LLR-5131.3 — Ubiquitous.** The system shall add the setting's `add` dates to the holiday
  set and remove its `drop` dates from it.
  - Threshold: add 2027-01-28, drop 2027-02-01 → `+` from 2027-01-27 gives 2027-01-29, and
    from 2027-01-29 gives 2027-02-01; 2/2.
  - *NC:* ignore `drop` → 2027-02-02: RED. (TC-5313)
- **LLR-5131.4 — Ubiquitous.** The system shall treat a date outside the year window as a
  holiday only when the setting's `add` names it.
  - Threshold: 2036-01-01 (a Tuesday) is a working day by default, and non-working with
    `add` ["2036-01-01"]; 2/2.
  - *NC:* compute holidays for every year asked → 2036-01-01 non-working: RED. (TC-5314)

### 4.2 The countries (HLR-5132)

- **LLR-5132.1 — State.** While the board's calendar setting has no `countries` entry, the
  system shall use the national holidays of MX and US.
  - Threshold: no setting, and `{"weekend": [5, 6]}` → 2027-02-01 and 2027-11-25
    non-working; 2/2.
  - *NC:* no countries by default → 2027-02-01 working: RED. (TC-5321)
- **LLR-5132.2 — State.** While the setting's `countries` lists country codes, the system
  shall use the national holidays of exactly those countries.
  - Threshold:
    - `["MX", "US", "DE"]` → 2027-03-29 (DE Easter Monday) non-working, and `+` from
      2027-03-25 → 2027-03-30;
    - `["IN"]` → 2027-10-29 (Diwali) non-working and 2027-11-25 working;
    - `["CZ"]` → 2027-07-06 non-working;
    - 3/3.
  - *NC:* always MX and US → 2027-03-29 working: RED. (TC-5322)
- **LLR-5132.3 — State.** While the setting's `countries` is an empty list, the system shall
  use no national holidays.
  - Threshold: `[]` → 2027-02-01 and 2027-11-25 working; 1/1.
  - *NC:* treat `[]` as absent → 2027-02-01 non-working: RED. (TC-5323)

### 4.3 Hostile settings (HLR-5133)

- **LLR-5133.1 — Unwanted.** If the calendar setting is not a mapping, then the system shall
  use the default holiday set (MX and US, nothing added or dropped).
  - Threshold: `"junk"`, `[1, 2]`, `null` → as no setting; 3/3.
  - *NC:* `settings["calendar"].get(...)` → AttributeError: RED. (TC-5331)
- **LLR-5133.2 — Unwanted.** If the setting's `countries` is not a list, then the system shall
  use MX and US.
  - Threshold: `"MX"`, `{"MX": 1}`, `5` → MX and US; 3/3.
  - *NC:* iterate a string → codes `M`, `X`: RED. (TC-5332)
- **LLR-5133.3 — Unwanted.** If an entry of `countries` is not one of the five country codes,
  then the system shall ignore that entry.
  - Threshold:
    - `["DE", "FR", 7, "mx", "US"]` → DE and US only (codes are upper-case, exact);
    - `["XX"]` → no national holidays;
    - 2/2.
  - *NC:* pass every code to the package → `FR` adds 2027-07-14 (Bastille Day, a working
    Wednesday by default) and `XX` raises: RED. (TC-5333; R-E3-16)
- **LLR-5133.4 — Unwanted.** If an entry of `add` or `drop` is not an ISO date string naming a
  real day, then the system shall ignore that entry.
  - Threshold: `add` `["2027-02-30", "fri", 5, "2027-01-28"]` → only 2027-01-28 added; 1/1.
  - *NC:* `date.fromisoformat` unguarded → ValueError: RED. (TC-5334)
- **LLR-5133.5 — Unwanted.** If `countries` has more than 10 entries, or `add` or `drop` more
  than 366, then the system shall read only the first 10, or the first 366.
  - Threshold: `add` of 400 dates, the 367th being 2027-02-03 → 2027-02-03 working; 1/1.
  - *NC:* read every entry → 2027-02-03 non-working: RED. (TC-5335)
- **LLR-5133.6 — Unwanted.** If `add` or `drop` is not a list, then the system shall treat it
  as empty.
  - Threshold: `"add": "2027-01-28"` → 2027-01-28 working; 1/1.
  - *NC:* iterate a string → RED. (TC-5336)
- **LLR-5133.7 — Unwanted.** If an entry of `add` or `drop` is a string that is not exactly the ten characters `YYYY-MM-DD`, then the system shall ignore that entry without reading it as a date. Threshold: "20270128", "2027-01-28T00:00", "2027-01-28 " and 366 one-megabyte strings → nothing added, board_calendar under 1.0 s; 2/2. *NC:* read any string with date.fromisoformat → "20270128" added: RED. (TC-5337)
- **LLR-5133.8 — Unwanted.** If the `holidays` package cannot be loaded, then the system shall count weekends only as non-working days. Threshold: the package forced missing → 2027-02-01 working, no error; and countries [] never loads it; 2/2. *NC:* import unguarded → ImportError on the first render: RED. (TC-5338)
- **LLR-5133.9 — Unwanted.** If the `holidays` package cannot be loaded, then the system shall show once per session, as plain text, the notice `Holidays are off: the holidays package could not be loaded`. Threshold: the app opened on a default board with the package forced missing → the warning once; 1/1. *NC:* no notice → RED. (TC-5339)

### 4.4 The gantt (HLR-5134)

- **LLR-5134.1 — State.** While a gantt day cell is at most one day wide, the system shall
  draw with the weekend background every cell whose days are all non-working days of the
  board.
  - Threshold: a board gantt with TODAY 2027-01-27 at 196 columns → the cell of 2027-02-01
    has the weekend background, and the cell of 2027-02-02 does not; 2/2.
  - *NC:* shade weekdays ≥ 5 only (base) → 2027-02-01 unshaded: RED. (TC-5341)

### 4.5 The notice and the setting (HLR-5135)

- **LLR-5135.1 — Event.** When a board whose settings hold no `calendar` entry is opened, the
  system shall show the notice of this increment, as plain text.
  - Threshold: the exact text; 1/1.
  - *NC:* incB3's text → RED. (TC-5351)
- **LLR-5135.2 — Event.** When that notice is shown, the system shall set the board's
  `calendar` setting to `{"weekend": [5, 6], "countries": ["MX", "US"]}` in memory.
  - Threshold: after opening, the setting equals that mapping, and the file is unchanged
    until the next save; 2/2.
  - *NC:* incB3's `{"weekend": [5, 6]}` → RED. (TC-5352)

## 5. Acceptance tests (black-box, through keys)

- **AT-5131** — the default board. A board with no calendar setting, TODAY 2027-01-27, a task
  due 2027-01-29:
  - the notice of LLR-5135.1 shows once;
  - `+` moves the due to 2027-02-02;
  - after that save the file holds the LLR-5135.2 setting.
  - Covers LLR-5131.1, .2 and LLR-5135.1, .2.
- **AT-5132** — the board's choice. The same board with `countries` `["MX", "US", "DE"]`, a
  task due 2027-03-25 and TODAY 2027-03-22: `+` → 2027-03-30. With a hostile setting
  (`countries` `"MX"`, `add` `[5]`), `+` from 2027-01-29 → 2027-02-02 and no error. Covers
  LLR-5132.2, LLR-5133.2, .4.
- **AT-5133** — the shading. Key `1` on a board with TODAY 2027-01-27 at 196x62: the
  2027-02-01 column has the weekend background. Covers LLR-5134.1.

## 6. Slice of functions to change (verified on the batch branch after incB3)

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | pyproject.toml, requirements.txt | dependencies | add `holidays>=0.110` | HLR-5131 |
| 2 | G1 | dates.py | `national_holidays(codes, first_year, last_year) -> frozenset[date]` | new: the one seat that imports `holidays`; cached | LLR-5131.1, LLR-5132.2 |
| 3 | G1 | models.py | `board_calendar(board)` (incB3) | changed: reads the setting leniently; holidays = the national ones of its countries in the window, plus `add`, minus `drop`; cached by its normalized setting and today's year | LLR-5131.1–.4, LLR-5132.1–.3, LLR-5133.1–.6 |
| 4 | G2 | views.py | `GanttAxis.weekends` and its two callers (`gantt_day_row`, `_gantt_frame`) | changed: gains `cal`; a cell is shaded when all its days are non-working | LLR-5134.1 |
| 5 | G2 | app.py | `_announce_working_days` (incB3) | changed: the notice text and the stored setting | LLR-5135.1, .2 |

**Count:** 5 slice units.
- Source files (4): `dates.py`, `models.py`, `views.py`, `app.py`.
- Config: `pyproject.toml`, `requirements.txt`.

## 7. Counts

5 HLR, 16 LLR, 3 AT; 4 source files.

## 8. Rulings applied

R-E1-10, R-E1-11, R-E1-12, R-E1-13, R-E1-14 (see `00-e1-rulings.md`).
