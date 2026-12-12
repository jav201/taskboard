# Requirements — taskboard — incC3, a country per step (batch 2026-12-11-batch-01)

E1 rulings: `.dev-flow/2026-12-11-batch-01/00-e1-rulings.md` (R-E1-14..R-E1-20; names and
codes from R-E1-1).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5403, HLR-5421..5426, LLR-5421.1–5426.2, AT-5421..5424.
> - Test cases: LLR-542k.n → TC-(5600 + 10·(k−1) + n), so LLR-5421.n → TC-560n,
>   LLR-5422.n → TC-561n, …, LLR-5426.n → TC-565n.
>
> Base: the batch branch after incC1 (the Setup calendar section, R-E1-3..7) and incC2 (the
> counters setting, R-E1-8..13) are merged; both own the country-name table of R-E1-1 and the
> board's `settings["calendar"]` that this increment reads. Commission: `COMMISSION.md`
> (incC3, US-5403). Design: `00-e1-rulings.md` R-E1-14..R-E1-20, mocks `MOCK_B6_DIALOG`
> (P2-A's dialog) and `MOCK_B6_A` (P2-A's gantt row).

TODAY for every threshold is Friday 2026-12-11. Every expected date is in
`incC3/examples/examples.json`, computed by `examples/compute_examples.py` (the `holidays`
package at national level, observed days included, version recorded in the file); none is
retyped by hand.

## 1. Scope

**In:**
- Where a step's country and a project's default country live, and how they are read leniently.
- Which calendar `task_calendar` / `project_calendar` resolve, and how a country calendar is built.
- The `Team` select and its hint in the task and project dialogs, and how saving applies the choice.
- The gantt's per-row country code slot and per-row holiday shading.
- The moves (`+`/`-` and the cascade) that already read `task_calendar` — proven, not changed.

**Not in (R-E1-19, and the commission's out-of-scope):**
- Showing a step's country in any view other than the gantt and the two dialogs.
- The Setup calendar section (incC1) and the counters setting (incC2).
- The typed-date echo and hints (incC4).
- Holiday subdivisions (national only), time zones, the mouse.

**Definitions.**
- *Offered code*: one of `HOLIDAY_CODES` = `MX`, `US`, `DE`, `IN`, `CZ`, in that order.
- *Country name* (R-E1-1): `MX` Mexico, `US` United States, `DE` Germany, `IN` India,
  `CZ` Czech Republic.
- *A step's country*: `task.extra["country"]` when its value is exactly one of the offered
  codes; otherwise none. *A project's default country*: `project.extra["country"]`, read the
  same way.
- *Effective country of a task* (`effective_country(board, task) -> str | None`, R-E3-8): the
  task's own country, else its project's default country, else none — never the board's on
  codes. The gantt slot and the per-row shading read it.
- *Board's on countries*: the board's calendar countries (incC1: `settings["calendar"]`
  `countries`, default `MX`, `US`), in `HOLIDAY_CODES` order.
- *Country calendar*: the fixed weekend {Saturday, Sunday} plus that one country's national
  holidays (the `holidays` package, national level, observed days included) over the app's
  year window.
- *Board calendar*: as in incC1/incB4 — the board's on countries' national holidays plus its
  `add` dates, minus its `drop` dates, over the weekend.
- *A drawn task row*: a body row of the gantt that represents one task (open, done, or
  milestone), excluding the project span rows, the ruler and the shared milestone lane row
  (R-E1-29: the lane is not a step, and its member title shows only when selected). "Drawn"
  spans every task row the gantt lists BEFORE folding and before the window is cut to the
  screen, so neither scrolling nor the fold, the selection or the terminal height ever
  toggles the slot (R-E3-10, R-E5-4).

## 2. Source user story

- **US-5403.** As a planner whose phases depend on teams in other countries, I give a step a
  country, or a project a default country. Its working days, its moves and the cascade into it
  follow that country's holidays, and the gantt shows its code and its holidays on its own row.

## 3. High-level requirements

### HLR-5421 — a step's country and a project's default live in `extra`, read leniently
- **Traceability:** US-5403 · COMMISSION incC3 · R-E1-14.
- **Statement:** The system shall keep a step's country and a project's default country in
  `extra["country"]` as an offered code, and read anything else as none, leniently, never
  raising.
- **Validation:** `test` — `models` at layer 0 (the country reader), plus the dialog save.
- **Numeric pass threshold:** all LLR-5421.n thresholds.
- **Acceptance test(s):** AT-5421 (the saved code round-trips through `extra`); TC-5601..5604
  at layer 0.
- **Negative control:** read a `country` dataclass field instead of `extra` → a file with the
  code inside `extra` reads none: TC-5601 RED.

### HLR-5422 — the calendars resolve a country, then fall back to the board
- **Traceability:** US-5403 · R-E1-15.
- **Statement:** The system shall resolve a task's calendar and a project's calendar to the
  country's own calendar when one is set, else to the board's.
- **Validation:** `test` — `models` at layer 0 (`task_calendar`, `project_calendar`).
- **Numeric pass threshold:** all LLR-5422.n thresholds.
- **Acceptance test(s):** TC-5611..5614 at layer 0; exercised by AT-5423 and AT-5424.
- **Negative control:** always return the board calendar (base) → an India step reads
  2027-01-26 as working: TC-5611 RED.

### HLR-5423 — the task dialog carries the `Team` select
- **Traceability:** US-5403 · R-E1-16 · `MOCK_B6_DIALOG`.
- **Statement:** The system shall offer a task's country in the task dialog's `Team` select,
  with the exact option label naming what `Default` resolves to (R-E5-3), and store the saved
  choice in `extra["country"]`.
- **Validation:** `test` — the dialog through the pilot.
- **Numeric pass threshold:** all LLR-5423.n thresholds.
- **Acceptance test(s):** AT-5421.
- **Negative control:** store the display name instead of the code → `extra["country"]` reads
  `"India"`: TC-5624 RED.

### HLR-5424 — the project dialog carries the `Team` select
- **Traceability:** US-5403 · R-E1-17 · `MOCK_B6_DIALOG`.
- **Statement:** The system shall offer a project's default country in the project dialog's
  `Team` select, with the exact hint naming what `Board` resolves to, and store the saved
  choice in `extra["country"]`.
- **Validation:** `test` — the dialog through the pilot.
- **Numeric pass threshold:** all LLR-5424.n thresholds.
- **Acceptance test(s):** AT-5422.
- **Negative control:** first option reads `Default` (the task dialog's wording) → the project
  dialog's first option is wrong: TC-5631 RED.

### HLR-5425 — the gantt shows the code and shades the row's own holidays
- **Traceability:** US-5403 · R-E1-18 · R-E1-19 · `MOCK_B6_A`.
- **Statement:** The system shall draw, only when some drawn task has an effective country, a
  3-cell slot on every task row's title and shade each such row by its own country's
  non-working days, leaving every other view unchanged.
- **Validation:** `test` — `_gantt_frame` at layer 0, and the gantt through the pilot.
- **Numeric pass threshold:** all LLR-5425.n thresholds.
- **Acceptance test(s):** AT-5423.
- **Negative control:** shade the board's set on every row (base) → an India row shades
  2027-01-18 and misses 2027-01-26: TC-5643 RED.

### HLR-5426 — the moves follow each step's own calendar
- **Traceability:** US-5403 · R-E1-20 · R-E3-9 (batch 2).
- **Statement:** The system shall move a task and each dependent a cascade moves by working
  days in that step's own calendar, so a step in India skips Republic Day.
- **Validation:** `test` — `action_due_bump` and `plan_move` through the pilot.
- **Numeric pass threshold:** all LLR-5426.n thresholds.
- **Acceptance test(s):** AT-5424.
- **Negative control:** move every step by the board calendar (base) → an India dependent
  lands on 2027-01-26: TC-5652 RED.

## 4. Low-level requirements

### 4.1 The country reader (HLR-5421)

- **LLR-5421.1 — Ubiquitous.** The system shall read a task's country as
  `task.extra["country"]` and a project's default as `project.extra["country"]`, the value
  kept only when it is exactly one of the offered codes, and as none otherwise.
  - Threshold: `extra["country"]` `"IN"` → IN; `"DE"` → DE; `"JP"` → none; 3/3.
  - *NC:* raise on an unknown code → a board with `"country": "JP"` fails to load: RED.
    (TC-5601)
- **LLR-5421.2 — Unwanted.** If `extra["country"]` is not a string, then the system shall read
  it as none and never raise.
  - Threshold: `7`, `["IN"]`, `{"k": 1}`, `true`, `null` → none, the board loads; 5/5.
  - *NC:* raise on a non-string → `"country": 7` fails to load: RED. (TC-5602)
- **LLR-5421.3 — Unwanted.** If `extra["country"]` is a string that is not exactly one of the
  offered codes — wrong case, a control character, empty, or of any length — then the system
  shall read it as none and never raise.
  - Threshold: `"in"`, `"IN\x00"`, `""`, `"I" * 1_000_000` → none, no crash; 4/4.
  - *NC:* match case-insensitively → `"in"` reads as IN: RED. (TC-5603)
- **LLR-5421.4 — Ubiquitous.** The system shall hold a step's or project's country in `extra`
  only, so a saved board file carries the code under `country` and a reload reads it back
  unchanged.
  - Threshold: save a task whose country is IN → the task's JSON object holds
    `"country": "IN"`; reload → `extra["country"] == "IN"`; 2/2.
  - *NC:* add a `country` dataclass field and read that → `extra["country"]` stays empty and
    the reader returns none: RED. (TC-5604)

### 4.2 The resolution (HLR-5422)

- **LLR-5422.1 — Ubiquitous.** The system shall resolve a task's calendar as its own country's
  calendar when the task holds a country, else its project's when the project holds one, else
  the board's.
  - Threshold: is 2027-01-26 (Republic Day) a holiday for — a task IN in a project without a
    country: yes; a task without a country in a project DE: no; a task without a country in a
    project without a country on a board (MX+US): no; 3/3.
  - Threshold (E5-C3-4): a task with NO own country in a project that holds one — on the
    project-country holiday that is neither a weekend nor a board (MX+US) holiday, computed
    by `examples/compute_examples.py` (`project_only_holiday`: IN 2027-01-26, CZ 2026-12-24)
    → the task's calendar reads it off, the board's calendar works it, and
    `effective_country` is the project's code; 2/2 codes. (TC-5615)
  - *NC:* always the board calendar (base) → the IN task treats 01-26 as working: RED.
    (TC-5611)
- **LLR-5422.2 — Ubiquitous.** The system shall resolve a project's calendar as its own
  country's calendar when the project holds one, else the board's.
  - Threshold: is 2026-12-26 (DE's Second Day of Christmas) a holiday for — a project DE: yes;
    a project without a country on a board (MX+US): no; 2/2.
  - *NC:* ignore the project's country → the DE project's 12-26 reads working: RED. (TC-5612)
- **LLR-5422.3 — Ubiquitous.** The system shall build a country calendar as the fixed weekend
  plus that one country's national holidays only.
  - Threshold: an IN task's calendar holds 2027-01-26 (Republic Day) and 2026-12-25
    (Christmas) off, and 2027-01-18 (US MLK Day) working; 3/3.
  - *NC:* use the board's country set for a country calendar → the IN task treats 01-18 as
    off: RED. (TC-5613)
- **LLR-5422.4 — Ubiquitous.** The system shall apply the board's own `add` and `drop` dates
  to the board's calendar only, never to a country's.
  - Threshold: a board whose `add` holds 2027-01-28 (a Thursday) → the board's calendar has
    01-28 off, an IN task's calendar has 01-28 working; 2/2.
  - *NC:* apply the board's `add` to a country calendar → the IN task treats 01-28 as off:
    RED. (TC-5614)

### 4.3 The task dialog (HLR-5423)

- **LLR-5423.1 — Ubiquitous.** The system shall list the task dialog's `Team` select as
  `Default` first, then the five country names in `HOLIDAY_CODES` order.
  - Threshold: `Default, Mexico, United States, Germany, India, Czech Republic`, exactly, in
    order; 1/1. R-E5-3: the `Default` option's LABEL carries what it resolves to
    (`Default (board)` / `Default (<Name>)` — LLR-5423.2, .3), the order and the five names
    are unchanged.
  - *NC:* show a code or reorder the names → the option list differs: RED. (TC-5621)
- **LLR-5423.2 — State.** While the task dialog is open for a task whose project holds a
  country, the system shall read the `Team` select's first option as `Default (<Name>)`,
  `<Name>` that country's name — the option carries what `Default` resolves to, and the task
  dialog composes no hint label (R-E5-3; the ruling amends the hint of the approved mock).
  - Threshold: a task in a project with `extra["country"] == "IN"` → `Default (India)`,
    and no `#team-hint` label in the dialog; 1/1.
  - *NC:* show the code → `Default (IN)`: RED. (TC-5622)
- **LLR-5423.3 — State.** While the task dialog is open for a task whose project holds no
  country or that has no project, the system shall read the `Team` select's first option as
  `Default (board)` (R-E5-3; the board's on-country names, once shown by the hint, are no
  longer in the task dialog — the project dialog keeps its `(board: …)` hint).
  - Threshold: a board with MX and US on → `Default (board)`, no `#team-hint`; a board with
    no country on → `Default (board)`, no `#team-hint`; 2/2.
  - *NC:* the option carries the board's names → `Default (Board — Mexico + United States)`:
    RED. (TC-5623)
- **LLR-5423.4 — Event.** When the task dialog saves with a country chosen, the system shall
  store that country's code in the task's `extra["country"]`.
  - Threshold: choose India, save → `task.extra["country"] == "IN"`; 1/1.
  - *NC:* store the name → `extra["country"] == "India"`: RED. (TC-5624)
- **LLR-5423.5 — Event.** When the task dialog saves with `Default`, the system shall remove
  the task's `extra["country"]`.
  - Threshold: a task holding `extra["country"] == "IN"`, choose `Default`, save → the key
    `country` is absent from `task.extra`; 1/1.
  - *NC:* store `"Default"` → `extra["country"] == "Default"`: RED. (TC-5625)
- **LLR-5423.6 — Event.** When the task dialog opens, the system shall select the option for
  the task's stored country, and `Default` when it holds none or an unknown value.
  - Threshold: a task with IN → India selected; a task with `extra["country"] == "JP"` →
    `Default` selected; 2/2.
  - *NC:* crash on an unknown stored code → the dialog fails to open: RED. (TC-5626)
- **LLR-5423.7 — Event.** When the user changes the task dialog's `#f-project` select, the
  system shall rewrite the `Team` select's first option at once to the new project's default
  (its country's name, else `board`), keeping the country the user chose (R-E1-27, R-E5-3).
  - Threshold: a task dialog whose first option reads `Default (board)`; change `#f-project`
    to a project with `extra["country"] == "IN"` → the option reads `Default (India)` at
    once, before any save; 1/1.
  - *NC:* keep the option fixed at open → after changing `#f-project` it still reads
    `Default (board)`: RED. (TC-5627)

### 4.4 The project dialog (HLR-5424)

- **LLR-5424.1 — Ubiquitous.** The system shall list the project dialog's `Team` select as
  `Board` first, then the five country names in `HOLIDAY_CODES` order.
  - Threshold: `Board, Mexico, United States, Germany, India, Czech Republic`, exactly, in
    order; 1/1.
  - *NC:* first option reads `Default` → the list differs: RED. (TC-5631)
- **LLR-5424.2 — State.** While the project dialog is open, the system shall show the hint
  `(board: <names>)` after the `Team` select, `<names>` the caller-computed
  `calendar_names(board)` — the board's on country names joined by ` + ` in `HOLIDAY_CODES`
  order, or `no national holidays` when the board has none on — passed to `ProjectModal` as
  `board_hint` (R-E3-7).
  - Threshold: a board with MX and US on → `(board: Mexico + United States)`; a board with no
    country on → `(board: no national holidays)`; 2/2.
  - *NC:* reuse the task dialog's wording → `(board: Board — Mexico + United States)`: RED.
    (TC-5632)
- **LLR-5424.3 — Event.** When the project dialog saves with a country chosen, the system
  shall store that country's code in the project's `extra["country"]`.
  - Threshold: choose Germany, save → `project.extra["country"] == "DE"`; 1/1.
  - *NC:* store the name → `extra["country"] == "Germany"`: RED. (TC-5633)
- **LLR-5424.4 — Event.** When the project dialog saves with `Board`, the system shall remove
  the project's `extra["country"]`.
  - Threshold: a project holding `extra["country"] == "DE"`, choose `Board`, save → the key
    `country` is absent from `project.extra`; 1/1.
  - *NC:* store `"Board"` → `extra["country"] == "Board"`: RED. (TC-5634)
- **LLR-5424.5 — Event.** When the project dialog opens, the system shall select the option
  for the project's stored country, and `Board` when it holds none or an unknown value.
  - Threshold: a project with DE → Germany selected; `extra["country"] == "ZZ"` → `Board`
    selected; 2/2.
  - *NC:* crash on an unknown stored code → the dialog fails to open: RED. (TC-5635)

### 4.5 The gantt (HLR-5425)

- **LLR-5425.1 — State.** While at least one drawn task row has an effective country
  (`effective_country`, never the board's codes — R-E3-8; "drawn" spans every task row the
  gantt lists before folding and before the window is cut to the screen, so scrolling, the
  fold, the selection and the terminal height never toggle the slot — R-E3-10, R-E5-4), the
  system shall draw a 3-cell slot at the start of every drawn task row's title:
  the task's effective country's code then a space, or `·` then two spaces when the task has
  none. The slot is prepended and the title's `fit` width is reduced by 3 at each of
  `task_row`'s three title sites (milestone, normal, done), so the label column stays `label_w`
  and no column shifts (R-E3-4).
  - Threshold: a board with task A (IN) and task B (no country) → A's title slot is `IN `
    (code then a space, 3 cells) and B's is `·` then two spaces; 2/2.
  - Threshold (R-E5-4): a 5-project board whose only country task sits in the last project →
    every drawn task row carries its slot at height 10 and 40, with the selection in the
    country task's group and elsewhere (the country task's group folded); 4/4 configurations.
  - *NC:* draw no slot → A's title starts with its own text: RED. (TC-5641)
- **LLR-5425.2 — State.** While no drawn task row has an effective country, the system shall
  draw the gantt exactly as before the feature, with no 3-cell slot.
  - Threshold: a board with no per-step or per-project country → the gantt text equals the
    base rendering, no `·  ` slot; 1/1. E5-C3-5: TC-5642 asserts that equality as a digest
    of the plain text, every style span and the line map, recorded from tree `bb3a9e5`.
  - *NC:* always draw the slot → a plain board shows `·`: RED. (TC-5642)
- **LLR-5425.3 — State.** While a drawn task row has an effective country, the system shall
  shade that country's non-working days on that row and keep the board's shading on the ruler
  and on every row without a country.
  - Threshold: daily window 2027-01-18..01-29 (12 cells, `examples.json` `gantt_window`) →
    an IN task's row shades columns 5, 6, 8 (01-23, 01-24, 01-26) and a board-default row and
    the ruler shade 0, 5, 6 (01-18 MLK, 01-23, 01-24); 2/2.
  - *NC:* shade the board's set on the IN row (base) → 01-26 is not shaded and 01-18 is:
    RED. (TC-5643)
- **LLR-5425.4 — Ubiquitous.** The system shall show a step's country in no view other than
  the gantt and the two dialogs.
  - Threshold: over the lanes, agenda, kanban, focus and chain-map views of a board with a
    task whose country is IN (and a title that holds neither the code nor the name), the text
    shows neither `IN` nor `India`; 5/5 views.
  - *NC:* paint the code on a kanban card → `IN` appears there: RED. (TC-5644)
- **LLR-5425.5 — Ubiquitous.** The system shall draw no 3-cell country slot on the shared
  milestone lane row, whose member title shows only when a member is selected.
  - Threshold: a board whose one task A (IN) and one milestone lane has a selected member,
    the lane member itself carrying a country → A's title slot reads `IN ` and the lane row's
    label column is the one the same board draws with no country anywhere; 2/2. (E5-C3-3)
  - *NC:* draw the slot on the lane row → the lane label starts with `IN `: RED. (TC-5645)

### 4.6 The moves (HLR-5426)

- **LLR-5426.1 — Event.** When `+` moves a task, the system shall move its due to the first
  working day after it in the task's own calendar.
  - Threshold: an IN task due 2027-01-25 (a Monday), `+` → 2027-01-27 (Republic Day 01-26 is
    skipped); a task without a country due 01-25, `+` → 01-26; 2/2.
  - *NC:* move by the board calendar → the IN task lands on 01-26: RED. (TC-5651)
- **LLR-5426.2 — Event.** When a cascade moves a dependent, the system shall move it by
  working days in the dependent's own calendar.
  - Threshold: A (no country) due 2027-01-22, `together` mode, `+` → A due 01-25; its
    dependent B (IN) due 01-25 moves to 01-27, skipping Republic Day; 2/2.
  - *NC:* shift the dependent by the board calendar → B lands on 01-26: RED. (TC-5652)

## 5. Acceptance tests (black-box, through keys)

- **AT-5421** — the task dialog. A board with MX and US on, a project P1 (no country) and a
  project P2 (`extra["country"] == "IN"`):
  - `a`, the `Team` select lists `Default (board), Mexico, United States, Germany, India,
    Czech Republic` and the dialog composes no hint label (R-E5-3);
  - change `#f-project` to P2 → the first option reads `Default (India)` at once;
  - choose India, `alt+s` → the saved task's `extra["country"] == "IN"`;
  - `e` again → India is selected; choose `Default`, `alt+s` → the key `country` is gone.
  - Covers LLR-5423.1, .3, .4, .5, .6, .7 and LLR-5421.4.
- **AT-5422** — the project dialog. A board with MX and US on:
  - `p` (new project), the `Team` select lists `Board, Mexico, United States, Germany, India,
    Czech Republic` and the hint reads `(board: Mexico + United States)`;
  - choose Germany, `alt+s` → the saved project's `extra["country"] == "DE"`;
  - `P` → the project, `e` → Germany selected; choose `Board`, `alt+s` → the key `country` is
    gone.
  - Covers LLR-5424.1–.5 and LLR-5421.4.
- **AT-5423** — the gantt. A board with task A (IN, dated 2027-01-18..01-29) and task B (no
  country), window 2027-01-18..01-29 at daily scale:
  - `3` → A's title slot reads `IN ` and B's reads `·` + two spaces;
  - A's row shades columns 5, 6, 8; B's row and the ruler shade 0, 5, 6 (per `examples.json`
    `gantt_shading`).
  - Covers LLR-5425.1, .3.
- **AT-5424** — the moves. A board with A (no country, due 2027-01-22) and B (IN, due
  2027-01-25, depends on A):
  - `m` to `together`, select A, `+` → A due 2027-01-25 and B due 2027-01-27 (Republic Day
    01-26 skipped); one `u` restores both to 01-22 and 01-25;
  - select B, `+` → B due 2027-01-27 (its own calendar; `examples.json` `cascade_in` and
    `plus_from_2027_01_25`).
  - Covers LLR-5426.1, .2 (and LLR-5422.1 by way of the two dates).

## 6. Slice of functions to change (verified at file:line on this tree)

How the dialogs' results reach the model, verified today (this drives what app.py must do):
`TaskModal._save` (`modals.py:1376`) and `ProjectModal._save` (`modals.py:1487`) return a dict
of known keys only. `_on_task_added` (`app.py:4704`) builds `Task(**data)` — an unknown
`country` key would raise `TypeError`, not reach `extra`. `_on_task_edited` (`app.py:4733`)
does `setattr(task, k, v)` for each key — a `country` key would set a non-field attribute that
`asdict` drops on save, so it would be lost. `_on_project_added` (`app.py:4957`) builds
`Project(**data)` after popping `date_links` — `country` would raise. `ProjectPicker._on_edited`
(`modals.py:1593`) routes only `date_links` to `extra` and `setattr`s the rest — `country`
would be lost. So `country` reaches `extra` in NO existing path; the app must pop it and write
`extra["country"]` itself (R-E1-14).

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | models.py | `country_code(raw) -> str \| None` | new: the lenient reader — a code only when the value is exactly one of `HOLIDAY_CODES`, else `None`, never raising | LLR-5421.1–.3 |
| 2 | G1 | models.py | `_country_calendar(code, year) -> Calendar` | new: weekend {5,6} + `national_holidays((code,), year-1, year+8)`; `year` is read once from the `models.date` seam and threaded by the resolver (R-E3-9) | LLR-5422.3 |
| 3 | G1 | models.py | `task_calendar` (`2238-2242`) | changed: the task's own country → `_country_calendar`, else its project's → `_country_calendar`, else `board_calendar`; one `date.today()` read from the `models.date` seam, its year threaded (R-E3-9) | LLR-5422.1, .4 |
| 4 | G1 | models.py | `project_calendar` (`2245-2248`) | changed: the project's country → `_country_calendar`, else `board_calendar`; the same single-year read (R-E3-9) | LLR-5422.2 |
| 5 | G1 | models.py | `effective_country(board, task) -> str \| None` | new: the task's own country, else its project's, else `None` — never the board's codes (R-E3-8); the gantt slot and the per-row shading read it | LLR-5425.1, .3 |
| 6 | G1 | models.py | `calendar_names(board) -> str` | new: the board's on country names joined by ` + `, or `no national holidays` (R-E3-7); both dialogs' hints use it | LLR-5423.3, LLR-5424.2 |
| 7 | G2 | modals.py | `TaskModal.compose` (`851-943`) + `_save` (`1376-1408`) | changed: the `Team` select (`#f-team`) sits in the TITLE ROW after `#f-present` — its first option reads `Default (<Name>)` / `Default (board)` and the separate hint Label is dropped (R-E5-3) — `_save` adds `country` (code or `None`) to the returned dict | LLR-5423.1–.6 |
| 8 | G2 | modals.py | `ProjectModal.__init__` (`1421`) + `compose` (`1425-1470`) + `_save` (`1487-1501`) | changed: `__init__` gains `board_hint: str`; `compose` shows `(board: <board_hint>)` (the caller-computed `calendar_names(board)`); `_save` adds `country` | LLR-5424.1, .2, .5 |
| 9 | G2 | modals.py | `ProjectPicker.action_edit` (`1586-1591`) + `_on_edited` (`1593-1603`) | changed: `action_edit` computes `calendar_names(self.board)` and passes `board_hint` to `ProjectModal`; `_on_edited` routes the `country` key to `proj.extra["country"]` (remove on `None`), like `date_links` | LLR-5424.2, .3, .4 |
| 10 | G2 | app.py | `_on_task_added` (`4704-4712`), `_on_task_edited` (`4733-4803`) | changed: pop `country`, write `task.extra["country"]` or remove it on `None`, before `Task(**data)` / `setattr` | LLR-5423.4, .5, LLR-5421.4 |
| 11 | G2 | app.py | `action_add_project` (`4954-4955`) + `_on_project_added` (`4957-4965`) | changed: `action_add_project` computes `calendar_names(self.board)` and passes `board_hint` to `ProjectModal()`; `_on_project_added` pops `country`, writes `proj.extra["country"]` or removes on `None` | LLR-5424.2, .3, .4, LLR-5421.4 |
| 12 | G3 | views.py | `_gantt_frame` (`3647-3901`) | changed: the slot condition reads every task row the gantt lists BEFORE folding and before the window is cut to the screen (R-E3-10, R-E5-4 — the lane stops are read board-wide too); prepend the 3-cell slot and reduce the title `fit` by 3 at `task_row`'s three title sites (R-E3-4); pass a per-row `weekends` (`ax.weekends(task_calendar(board, t))`) for rows with an `effective_country` | LLR-5425.1–.3 |
| 13 | G3 | views.py | `_gantt_field` (`3228-3258`) / the `row` helper (`3689-3695`) | changed: accept a per-row weekend set so a country row shades its own non-working days | LLR-5425.3 |

**Count:** 13 slice units in 4 source files, three groups by file ownership:
- G1: `models.py`.
- G2: `modals.py`, `app.py`.
- G3: `views.py`.

The country-name table of R-E1-1 is a shared seam owned by incC1 (Setup shows names); incC3's
dialogs and gantt import it. The interface G2/G3 depend on — `country_code`, `task_calendar`,
`project_calendar`, `effective_country`, `calendar_names` — is pinned in `interfaces.md`.

## 7. Counts

6 HLR, 27 LLR, 4 AT; 4 source files.

## 8. Rulings applied

R-E1-14, R-E1-15, R-E1-16, R-E1-17, R-E1-18, R-E1-19, R-E1-20 and the open-questions
rulings R-E1-27 (live hint), R-E1-28 (no country on, in a hint), R-E1-29 (the lane row),
R-E1-31 (EARS form fixes) — see `00-e1-rulings.md`; R-E1-1 (names and codes); R-E3-9 of
batch 2 (each dependent moves by its own calendar). E3 rulings (see `00-e3-rulings.md`):
R-E3-7 (`calendar_names` + `ProjectModal(board_hint)`, the hint from the caller),
R-E3-8 (`effective_country`), R-E3-9 (the year from the `models.date` seam), R-E3-10 (the
slot scope), and the accepted R-E3-4 (the slot arithmetic). E5 rulings (see
`00-e5-rulings.md`): **R-E5-3** (E5-C3-1, BLOCKER — the `Team` select in the title row, the
hint folded into the first option, `TAB_ORDER` after `f-present`; this deviates from the
approved mock and the owner sees it at the batch end), **R-E5-4** (E5-C3-2, MAJOR — the slot
decision reads the gantt's task list before folding and windowing), and the accepted
**E5-C3-3** (TC-5645 asserts the lane label equals the no-country lane label, its fixture
carrying a country on a lane member), **E5-C3-4** (TC-5615, the project-only holiday of
`examples.json` `project_only_holiday`) and **E5-C3-5** (TC-5642's byte-identity digest).

## 9. Open questions

1. **Live hint (R-E1-16)** — answered by **R-E1-27**: the `(project default: …)` hint updates
   at once when the user changes `#f-project` in the task dialog (LLR-5423.7). **R-E5-3**
   then folds that hint into the `Team` select's first option and drops the label: the option
   is rewritten at once, and the country the user chose is kept.
2. **No country on (R-E1-6, R-E1-16/17)** — answered by **R-E1-28**: when the board has no
   country on, the names part reads `no national holidays` (`(project default: Board — no
   national holidays)` / `(board: no national holidays)`; LLR-5423.3, LLR-5424.2). **R-E5-3**
   leaves the project dialog's `(board: no national holidays)` as it is; the task dialog's
   first option reads `Default (board)` whatever the board's on countries.
3. **The shared milestone lane (R-E1-18)** — answered by **R-E1-29**: the lane row draws no
   code slot — the lane is not a step, and its member title shows only when selected
   (LLR-5425.5, and the `drawn task row` definition).

### Added at E5 (R-E5-6)

- **LLR-5423.8 — State.** While the task dialog is narrower than 96 columns, the system shall not
  display the `Team` select and shall keep the task's country unchanged when the dialog saves.
  - Threshold: at 80x24 the select is not displayed, the title input is at least 20 cells wide,
    and saving a task whose country is IN keeps IN; at 120x36 the select is displayed in the title
    row (TC-5628); 2/2.
  - *NC:* keep the select displayed at 80 columns → the title is 13 cells and TC-1605 and TC-5629
    are RED. (TC-5629)
