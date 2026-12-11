# Requirements — taskboard — incB3, working days (batch 2026-12-10-batch-01)

E1 rulings: `.dev-flow/2026-12-10-batch-01/00-e1-rulings.md` (R-E1-6..9)

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5121, HLR-5121..5126, LLR-5121.n..5126.n, AT-5121..5124.
> - Test cases: LLR-512k.n → TC-(5250 + 10·(k−1) + n), so LLR-5121.n → TC-525n,
>   LLR-5126.n → TC-530n.
>
> Base: the batch branch after incB1 and incB2 are merged (both change files this increment
> reads). Commission: `COMMISSION.md` (incB3). Plan: `PLAN-A.md` §2 A4. Verdict D2, «on by
> default»; the design page's bullets for D2: «+ y - mueven días hábiles», «Los tamaños son en
> días hábiles (wd)», «Cada tablero puede tener su calendario»; variant A: «ends Fri Jan 8 · 5
> wd spare», «Ningún movimiento deja trabajo en sábado». Owner, batch-1 form: «dias habiles:
> encendidos (lunes a viernes)».

## 1. Scope

**In:**
- What a working day is.
- The `+` and `-` keys.
- The cascade that moves dependent tasks.
- The plan-finish gap words.
- The move message's past-due amount.
- A notice that a board now counts working days.

**Not in (R-E1-6):**
- Countdown and age chips: `due +Nd`, `Nd late`, `in Nd`, `done Nd ago`, `·Nd`. They tell
  elapsed time and stay in calendar days.
- Link-overlap amounts shown on screen (`overlaps Nd`, `Nd before this starts`). They stay in
  calendar days.
- Holidays (incB4).
- A board-chosen weekend (incB5).
- Sizes (PLAN-A batch 4).
- Drag (batch 5).
- The gantt's weekend shading, which already exists.
- Reports, the flow view and the standup window.
- The task and project dialogs: a typed date is stored as typed, a Saturday included
  (R-E1-8).

**Definitions.**
- *Working day:* Monday to Friday. *Non-working day:* Saturday or Sunday.
- *First working day after D:* the earliest working day later than D.
- *Last working day on or before D:* D when D is a working day, else the latest working day
  before it.
- *Working days between A and B:* the count of working days later than A and not later than B,
  for B ≥ A. For B < A it is the same count from B to A, negated.
- *Moving D by N working days:*
  - for N > 0, the date reached by stepping forward from D a day at a time until N working
    days have been passed;
  - for N < 0, the same stepping backward;
  - for N = 0, D itself.
- *Push amount of a dependent for a predecessor due P:* the working days between the
  dependent's start S and the first working day after P, when S ≤ P; 0 when S > P. For a
  dependent with no start, it is the working days between its due and the first working day
  on or after P, when its due is earlier than P; 0 otherwise (R-E3-11).
- *Notice* (exact): `This board now counts working days (Mon–Fri)`.

TODAY for every threshold is Wednesday 2026-12-09 unless stated. Every expected date is in
`incB3/examples/examples.json`, computed by `examples/compute_examples.py`.

## 2. Source user story

- **US-5121.** As the owner, I want moves and the plan finish to count Monday to Friday, so
  that `+` never leaves a due on a Saturday, a cascade never pushes work onto a weekend, and
  `N wd spare` says how many days of work I really have left.

## 3. High-level requirements

### HLR-5121 — a working day is Monday to Friday
- **Traceability:** US-5121 · COMMISSION incB3 · PLAN-A A4 · VERDICT D2 · R-E1-7.
- **Statement:** The system shall count Monday to Friday as working days on every board.
- **Validation:** `test` — `dates` at layer 0.
- **Numeric pass threshold:** all LLR-5121.n thresholds.
- **Acceptance test(s):** AT-5121.
- **Negative control:** treat Saturday as a working day: TC-5251 RED.

### HLR-5122 — `+` and `-` move by working days
- **Traceability:** US-5121 · VERDICT D2 («+ y - mueven días hábiles»).
- **Statement:** The system shall move a task's due by one working day for each `+` or `-`.
- **Validation:** `test` — the key through the pilot, and the plan.
- **Numeric pass threshold:** all LLR-5122.n thresholds.
- **Acceptance test(s):** AT-5121.
- **Negative control:** move one calendar day (base): TC-5261 RED.

### HLR-5123 — the cascade moves dependents by working days
- **Traceability:** US-5121 · variant A («Ningún movimiento deja trabajo en sábado») · R-E1-8.
- **Statement:** The system shall move each dependent a cascade moves by a whole number of
  working days, and only onto working days.
- **Validation:** `test` — `plan_move` at layer 0, and the key through the pilot.
- **Numeric pass threshold:** all LLR-5123.n thresholds.
- **Acceptance test(s):** AT-5122.
- **Negative control:** shift by calendar days (base): TC-5271 RED.

### HLR-5124 — the plan-finish gap counts working days
- **Traceability:** US-5121 · variant A («ends Fri Jan 8 · 5 wd spare») · R-E1-9. Amends
  LLR-5012.2, LLR-5012.4, LLR-5012.5, LLR-5014.1, LLR-5014.2 (the `d` unit).
- **Statement:** The system shall state the plan-finish gap in working days, with the unit
  `wd`.
- **Validation:** `test` — `plan_finish_text` at layer 0; the three surfaces through keys.
- **Numeric pass threshold:** all LLR-5124.n thresholds.
- **Acceptance test(s):** AT-5123.
- **Negative control:** count calendar days (base): TC-5281 RED.

### HLR-5125 — the move message's past-due amount counts working days
- **Traceability:** US-5121 · R-E1-9. Amends LLR-604.2 (the `+Nd past ◆` segment).
- **Statement:** The system shall state in the move message how far a project's latest due
  goes past the project's due in working days.
- **Validation:** `test` — `plan_move` and `_cascade_toast`.
- **Numeric pass threshold:** all LLR-5125.n thresholds.
- **Acceptance test(s):** AT-5122.
- **Negative control:** calendar days (base): TC-5291 RED.

### HLR-5126 — a board says once that it now counts working days
- **Traceability:** US-5121 · PLAN-A A4 («a one-time notice for boards without
  settings.calendar») · R-E1-7.
- **Statement:** The system shall tell the owner once per board that the board now counts
  working days.
- **Validation:** `test` — the app opened on a board with and without the setting (pilot).
- **Numeric pass threshold:** all LLR-5126.n thresholds.
- **Acceptance test(s):** AT-5124.
- **Negative control:** never show it: TC-5301 RED.

## 4. Low-level requirements

### 4.1 The working day (HLR-5121)

- **LLR-5121.1 — Ubiquitous.** The system shall treat Saturday and Sunday as non-working days
  and Monday to Friday as working days.
  - Threshold: 2026-12-11 working, 12-12 not, 12-13 not, 12-14 working; 4/4.
  - *NC:* weekend = Sunday only → 12-12 working: RED. (TC-5251)
- **LLR-5121.2 — Ubiquitous.** The system shall move a date by N working days as defined, for
  N positive, negative and zero.
  - Threshold: 12-11 +1 → 12-14; 12-12 +1 → 12-14; 12-13 −1 → 12-11; 12-12 +0 → 12-12;
    4/4.
  - *NC:* add N calendar days and roll forward → 12-11 +1 gives 12-14 but 12-13 −1 gives
    12-12: RED. (TC-5252)
- **LLR-5121.3 — Ubiquitous.** The system shall count the working days between two dates as
  defined, negative when the second is earlier.
  - Threshold: (12-11, 12-14) → 1; (12-14, 12-11) → −1; (12-09, 12-16) → 5; (12-12, 12-13)
    → 0; 4/4.
  - *NC:* count calendar days → (12-11, 12-14) gives 3: RED. (TC-5253)

### 4.2 The keys (HLR-5122)

- **LLR-5122.1 — Event.** When `+` is pressed on a selected task with a readable due, the
  system shall move its due to the first working day after that due.
  - Threshold: due 12-11 → 12-14; 12-09 → 12-10; 12-12 → 12-14; 3/3.
  - *NC:* one calendar day (base) → 12-11 gives 12-12: RED. (TC-5261)
- **LLR-5122.2 — Event.** When `-` is pressed on a selected task with a readable due, the
  system shall move its due to the last working day before that due.
  - Threshold: due 12-11 → 12-10; 12-14 → 12-11; 12-13 → 12-11; 3/3.
  - *NC:* one calendar day (base) → 12-14 gives 12-13: RED. (TC-5262)
- **LLR-5122.3 — Event.** When `+` or `-` is pressed on a selected task with no readable due,
  the system shall move from today as in LLR-5122.1 and LLR-5122.2.
  - Threshold: `+` → 2026-12-10; TODAY Saturday 2026-12-12, `+` → 2026-12-14; 2/2.
  - *NC:* base on today + 1 calendar day → TODAY 12-12 gives 12-13: RED. (TC-5263)
- **LLR-5122.4 — Event.** When `+` or `-` moves a milestone, the system shall move its start
  and due together, as on the base, to the same working day.
  - Threshold: a milestone on 12-11, `+` → start and due 12-14; 1/1.
  - *NC:* move the due only → start 12-11: RED. (TC-5264)

### 4.3 The cascade (HLR-5123)

- **LLR-5123.1 — Event.** When a move under `push` or `push_delta` raises a dependent's push
  amount above the amount it had before the move, the system shall move the dependent's
  start and due each by the difference, in working days. (`push` counts the earlier amount
  as 0, as on the base.)
  - Threshold:
    - predecessor due 12-10, `+` → 12-11; dependent 12-11..12-14 → 12-14..12-15 (calendar
      days would give a Saturday start, 12-12);
    - predecessor due 12-11 → 12-14; dependent 12-14..12-16 → 12-15..12-17;
    - 2/2.
  - *NC:* shift by calendar-day overlap (base) → start 12-12: RED. (TC-5271)
- **LLR-5123.2 — Event.** When a move under `push` or `push_delta` raises the push amount of a
  dependent that has no start, the system shall move the dependent's due by the difference,
  in working days.
  - Threshold: a dependent with no start, due 12-11:
    - its predecessor's due moved to 12-14 → due 12-14;
    - its predecessor's due typed as 12-12, a Saturday → due 12-14 (base: 12-12);
    - 2/2.
  - *NC:* calendar overlap (base) → 12-12: RED. (TC-5272)
- **LLR-5123.3 — Event.** When a move under `together` moves a task's due by N working days
  and N is not 0, the system shall move each open downstream task's start and due by N
  working days (R-E3-12).
  - Threshold: due 12-11 `+` → 12-14 (N = 1); downstream 12-14..12-15 → 12-15..12-16; a
    downstream due 12-18 → 12-21; 2/2.
  - *NC:* shift by the calendar delta (base, 3) → 12-17..12-18: RED. (TC-5273)
- **LLR-5123.4 — Ubiquitous.** The system shall place every date a cascade moves on a working
  day.
  - Threshold: over the AT-5122 board, every dependent date in `plan.moved` other than the
    moved task's own is a weekday, for `+` on each task of the chain; 1/1 board.
  - *NC:* calendar shift (base) → a Saturday appears: RED. (TC-5274)
- **LLR-5123.5 — Event.** When the task dialog saves a moved date, the system shall store the
  moved task's typed dates as typed and move its dependents per LLR-5123.1 to LLR-5123.3.
  - Threshold: a task due 12-10 edited to due 12-12 (Saturday) → it stores 12-12; its
    dependent starting 12-11 moves to 12-14; 2/2.
  - *NC:* convert the editor's delta into working days → the task's due becomes another
    day: RED. (TC-5275)

### 4.4 The plan-finish gap (HLR-5124)

- **LLR-5124.1 — Ubiquitous.** The system shall measure the plan-finish gap as the working
  days between the finish and the committed due, each first taken back to the last working
  day on or before it.
  - Threshold: (finish, due):
    - (12-11, 12-14) → `1 wd spare`;
    - (12-14, 12-11) → `▲1 wd over`;
    - (12-11, 12-13) → `on the due`;
    - (12-09, 12-16) → `5 wd spare`;
    - (12-12, 12-11) → `on the due`;
    - 5/5.
  - *NC:* calendar days (base) → (12-11, 12-14) gives `3d spare`: RED. (TC-5281)
- **LLR-5124.2 — Ubiquitous.** The system shall write the gap clause as ` · <N> wd spare`,
  ` · ▲<N> wd over`, ` · on the due` or ` · no due`.
  - Threshold: fixture F of incA2 at 196 → the three surfaces show `wd` forms and no `<N>d
    spare` or `<N>d over` text; 3/3 surfaces.
  - *NC:* keep the `d` unit → `3d spare` found: RED. (TC-5282)

### 4.5 The move message (HLR-5125)

- **LLR-5125.1 — Event.** When a move takes a task's due past its project's due, the system
  shall measure the amount past as the working days between the project's due and the task's
  new due, each first taken back to the last working day on or before it.
  - Threshold: project due 12-11, task due 12-11 `+` → amount 1 (base: 3); 1/1.
  - *NC:* calendar days (base) → 3: RED. (TC-5291)
- **LLR-5125.2 — Event.** When the move message states that amount, the system shall write it
  as `<project> +<N> wd past ◆`.
  - Threshold: the `+` move above → the message holds `+1 wd past ◆`; 1/1.
  - *NC:* keep `+<N>d past ◆` → RED. (TC-5292)

- **LLR-5125.3 — Event.** When the move message states how far the moved task or its
  dependents moved, the system shall write each amount in working days as `+<N> wd`
  (R-E3-7); an overlap amount in `flag` mode stays `+<N>d` (R-E1-6).
  - Threshold: due 12-11 `+` with one dependent pushed → `(+1 wd)` and `+1 wd each`, no
    `(+3d)`; 2/2.
  - *NC:* keep `(+<N>d)` from the calendar delta → `(+3d)`: RED. (TC-5293)

### 4.6 The notice (HLR-5126)

- **LLR-5126.1 — Event.** When a board whose settings hold no `calendar` entry is opened, the
  system shall show the notice, as plain text.
  - Threshold: such a board opened → one notice with the exact text; 1/1.
  - *NC:* never notify → RED. (TC-5301)
- **LLR-5126.2 — Event.** When the notice is shown, the system shall set the board's settings
  `calendar` entry to `{"weekend": [5, 6]}` in memory, so the board's next save stores it.
  - Threshold:
    - after opening, `board.settings["calendar"] == {"weekend": [5, 6]}`;
    - the board file is byte-identical until the first save;
    - after one `+` the file holds the entry;
    - 3/3.
  - *NC:* write the file on open → the bytes change before any save: RED. (TC-5302)
- **LLR-5126.3 — State.** While a board's settings hold a `calendar` entry, the system shall
  show no working-day notice for that board.
  - Threshold: the board saved after LLR-5126.2 reopened → no notice; 1/1.
  - *NC:* notify on every open → RED. (TC-5303)

## 5. Acceptance tests (black-box, through keys)

- **AT-5121** — the keys. A board with a task due 12-11 and an undated task, TODAY 12-09:
  - select the first task, `+` → due 12-14; `-` → 12-11;
  - select the undated task, `+` → due 12-10.
  - Covers LLR-5122.1–.3.
- **AT-5122** — the cascade. A project due 12-11 with a chain A (due 12-10) → B
  (12-11..12-14) → C (12-15..12-16), default mode:
  - select A and press `+`;
  - A is due 12-11, B is 12-14..12-15, C is 12-16..12-17;
  - every moved date is a weekday;
  - the message holds `(+1 wd)`, `+1 wd each` and `+4 wd past ◆` (`examples.json`
    `at_5122_chain`: over 3 before, 4 after; R-E3-8);
  - one `u` restores all three.
  - Covers LLR-5123.1, .4 and LLR-5125.1–.3.
- **AT-5123** — the gap. Fixture F of incA2 at 196x62, keys `3`, `4` and `6` (E5-B3-4: `1` is the lanes view, which draws no `ends` fact): every `ends`
  text carries `wd`; Portal reads `ends Jan 12 · 3 wd spare` (Jan 12 Monday to Jan 15
  Thursday). Covers LLR-5124.1, .2.
- **AT-5124** — the notice. A board without `calendar` opened:
  - the notice shows once;
  - `+` saves it;
  - the board reopened shows no notice.
  - Covers LLR-5126.1–.3.

## 6. Slice of functions to change (verified at file:line on `f3d2c0c`)

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | dates.py | `Calendar` (new frozen dataclass: `weekend: frozenset[int] = {5, 6}`, `holidays: frozenset[date] = ∅`), `is_workday` | new | LLR-5121.1 |
| 2 | G1 | dates.py | `add_workdays(d, n, cal)` | new | LLR-5121.2 |
| 3 | G1 | dates.py | `workdays_between(a, b, cal)`, `last_workday_on_or_before(d, cal)`, `first_workday_after(d, cal)` | new | LLR-5121.3 |
| 4 | G1 | models.py | `board_calendar(board) -> Calendar` | new: Monday to Friday in incB3 (incB4 adds holidays) | HLR-5121 |
| 5 | G1 | models.py | `plan_move` (`2156-2252`) | changed: `put` moves by working days; the push amount in working days; `together` by the due's working-day move; `over` in working days | LLR-5123.1–.5, LLR-5125.1 |
| 6 | G2 | app.py | `action_due_bump` (`3829-3840`) | changed: the target is the first working day after (or the last before) the due or today; it passes the calendar-day delta to `_apply_cascade` | LLR-5122.1–.4 |
| 7 | G2 | app.py | `_cascade_toast` (`3858-3945`) | changed: `+<N> wd past ◆` | LLR-5125.2 |
| 8 | G2 | app.py | the board-open path | changed: the notice and the in-memory setting | LLR-5126.1–.3 |
| 9 | G2 | views.py | `plan_finish_text` (`3096-3113`) | changed: gains `cal`; working-day gap; `wd` unit | LLR-5124.1, .2 |
| 10 | G2 | views.py | the three callers (`span_row`, `band_rule_facts`, `render_chainmap`) | changed: pass `board_calendar(board)` | LLR-5124.2 |

**Count:** 10 slice units in 4 source files, split into two groups by file ownership:
- G1: `dates.py`, `models.py`.
- G2: `app.py`, `views.py`.

The shared interface (`Calendar`, the four functions and `board_calendar`) is pinned in
`interfaces.md`.

## 7. Counts

6 HLR, 20 LLR, 4 AT; 4 source files.

## 8. Rulings applied

R-E1-6, R-E1-7, R-E1-8, R-E1-9 (see `00-e1-rulings.md`); R-E3-7..14 (see `00-e3-rulings.md`).
