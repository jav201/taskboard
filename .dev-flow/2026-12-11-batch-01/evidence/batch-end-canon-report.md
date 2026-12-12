# Batch-end canon fold — batch 2026-12-11-batch-01

The batch's HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the
batch amends are rewritten to their new truth. The batch's three increments are folded in
the order they ran (incC1, incC2, incC3), each with its HLRs in id order and then its LLRs
in id order, after the rows of `2026-12-10-batch-01`.

## Counts

- Rows added: 101 (41 incC1, 27 incC2, 33 incC3)
- Rows amended: 29
- Rows superseded: 0 (no row of an earlier batch is replaced; the batch-2 rows the calendar and the counters touch stay live and are amended in place)

## Amended rows

Old and new text are the changed clause with its surrounding words; the whole statement of
each row is in `REQUIREMENTS.md`.

| Id | Old | New | Why |
|---|---|---|---|
| HLR-5131 | The system shall treat every date in the board's holiday set as a non-working day. | The system shall treat every date in the board's holiday set as a non-w… | HLR-5422 / LLR-5422.1 — `task_calendar` and `project_calendar` resolve a step's own country, then its project's, then the board's, so the board's holiday set governs only what resolves to the board's calendar |
| LLR-5131.1 | The system shall treat each national holiday of each of the board's countries within the year window as a non-working day. | The system shall treat each national holiday of each of the board's cou… | LLR-5422.1, LLR-5422.3 — a country calendar is the fixed weekend plus that one country's national holidays only |
| LLR-5131.2 | The system shall skip a holiday when it moves a date by working days and when it counts working days. | The system shall skip a holiday of the calendar the measure uses — the … | LLR-5422.1, LLR-5426.1 — the `+`/`-` move and the cascade move by the step's own calendar |
| LLR-5131.3 | The system shall add the setting's `add` dates to the holiday set and remove its `drop` dates from it. | The system shall add the setting's `add` dates to the board's holiday s… | LLR-5422.4 — the board's `add` and `drop` dates never enter a country's calendar |
| LLR-5131.4 | The system shall treat a date outside the year window as a holiday only when the setting's `add` names it. | The system shall treat a date outside the year window as a holiday only… | LLR-5422.4 — the board's `add` never enters a country's calendar, so no out-of-window date is a holiday there |
| HLR-5134 | The system shall shade on the board gantt every day cell whose days are all non-working days of the board. | The system shall shade on the board gantt every day cell whose days are… | LLR-5425.3 — a drawn task row with an effective country shades its own country's non-working days |
| LLR-5134.1 | While a gantt day cell is at most one day wide, the system shall draw with the weekend background every cell whose days are all non-working days of the board. | While a gantt day cell is at most one day wide, the system shall draw with the wee… | LLR-5425.3 — same, and the ruler and every row without a country keep the board's shading |
| HLR-209 | …y per cell, the system shall paint the background of every field cell whose days are all non-working days of the board (weekends and holidays) in WEEKEND_BG on the day row and on every body row; WEEKEND_BG shall quantise to a … | …y per cell, the system shall paint the background of every field cell whose days are all non-working days of the board (weekends and holidays… | LLR-5425.3 — the gantt's shading is per row when the row's step has a country |
| LLR-209.1 | …nd"], #1a1d22, a declared palette key) and GanttAxis.weekends() (NEW) shall give the field cells whose days are all non-working days of the board when ax.k ≤ 1 (empty otherwise); _gantt_field and gantt_day_row shall give those cells the background … | … (NEW, = HEX["weekend"], #1a1d22, a declared palette key) and GanttAxis.weekends() (NEW) shall give the field cells whose days are all non-wo… | LLR-5425.3 — `_gantt_frame` passes a per-row weekend set (`ax.weekends(task_calendar(board, t))`) to `_gantt_field` |
| HLR-001 | …in the notes every control stays fully on screen at 120×36 and 80×24; tab shall walk title → chips (left to right, row by row) → notes → URLs → images → paste-image → Save → Cancel and never stop on the p… | When a task is opened for editing, the editor shall fill the screen with a one… | R-E5-3 / HLR-5423 — the `Team` select sits in the title row after `f-present` and is a tab stop (`tests/test_edit_window.py` `TAB_ORDER`) |
| LLR-1602.3 | …ay unchanged), checked from the task's flag (checked for a new task); it is the tab stop after the title (a consequence of the placement, accepted), and its result shall carry show_in_present; the edit and add paths s… | TaskModal shall carry a Checkbox labelled Show in presentation (id f-present) in the title row (#task-head, after the … | R-E5-3 — `f-present` is now the first of two title-row tab stops |
| LLR-001.3 | The TaskModal shall keep all 18 widget ids (#f-milestone added by 2026-10-04-batch-02, LLR-601.3), the _save payload keys and values — the date values read per HLR-5111 and HLR-5112 — the escape / ctrl+v / ctrl+e bindings, the calendar buttons and paste… | The TaskModal shall keep all 18 widget ids (#f-milestone added by 2026-10-04-batch-02, LLR-601.3; #f-present… | HLR-5423, LLR-5423.4/.5 — the dialog gains `#f-team` and `_save` returns a `country` key (the code, or `None` for `Default`) |
| LLR-201.3 | …ces fitted on their plain text (label 24, control 30, check 4 cells), never from str() of a styled Text, so the cursor, the chosen chip and the check marks keep their tones. | render_setup's rows shall be assembled from styled Text pieces fitted on … | HLR-5402 / LLR-5402.5 (incC1 E4 deviation 2) — the calendar section's rows are drawn by a local `cal_row` that does not cap the label at 24 columns |
| HLR-103 | …row is drawn, the system shall end it in one right-aligned due chip — ▲Nd in over for late work, today in soon, the month and day (Oct 6) in mut otherwise, no due in dim — and shall draw a task's dependency mark ↳ in a one-cell gutter column… | …row is drawn, the system shall end it in one right-aligned due chip — ▲Nd in over for late work, today in soon, the month and day (Oct 6) in … | HLR-5413 / HLR-5414 (LLR-5414.2) — the gantt due chip counts in the board's counter unit |
| LLR-101.4 | …y), today / soon, <Mon> <day> (Oct 6, no zero-padding) / mut (later), no due / dim (none or unparsable); a project's chip shows its committed due the same way while it holds open work and is blank otherwise. | gantt_due_chip (NEW) shall return exactly width cells, right-aligned: ▲Nd… | LLR-5414.2 — `gantt_due_chip`'s `▲Nd` counts in the board's counter unit |
| HLR-304 | … 100, 7 cells holding the band's ✓N and the most recent one's Nd ago; with the last phase collapsed (z), the narrow form at every width. A done task shall be selectable exactly when its title is drawn. | The grouped kanban shall draw the board's last phase as a rail right of the open columns: at a pane… | LLR-5414.3 — the kanban rail's `done Nd ago` counts in the board's counter unit |
| LLR-304.1 | …en rows, 3) the rail draws (cap − 1) // 2 of them and  +N more (mut); narrow or collapsed: ✓N (done) over Nd ago (dim) of the most recent. | The rail's width shall be 16 when the panel width ≥ 100 and the last phase is not collapsed, else 7 (KA… | LLR-5414.3 — same, for both rail ages |
| LLR-301.2 | …), ⛓N mut, the reldue_token(include_done=True) token unless archived, ARCHIVED_MARK ash when archived; title text escaped, linked to its first valid URL, reverse when selected. | A function kanban_card (NEW) shall return (row1, row2) markup of exactl… | LLR-5414.1, LLR-5414.3 — the card's `·Nd` age and its `reldue_token` count in the board's counter unit |
| LLR-303.1 | … the due / no due),  · project  + Nd late (over) / due today (soon) / due +Nd (soon when N ≤ 7, else dim); then one space and ─ (frame) to the width with ┼ at every column separator past the … | The band rule shall be laid left to right and clipped at the panel width: ▐  a… | LLR-5414.1 — the band rule's project due fact counts in the board's counter unit |
| LLR-5102.2 | …ith the gap words `on the due` and the committed due is before today, the system shall omit the band's `project <N>d late` fact. | While a kanban band draws its `ends` fact with the gap words `on the due` and the committed due is… | LLR-5414.1 — the `project <N>d late` fact it omits counts in the board's counter unit |
| HLR-603 | …th ✓ in ash — each as ◆ ‹Mon D› ‹title› · ‹in Nd \\| today \\| Nd late› (the reached one ◆ ‹Mon D› ‹title› ✓), separated by ──, cutting titles before dropping them, dropping titles before dates, a… | …th ✓ in ash — each as ◆ ‹Mon D› ‹title› · ‹in Nd \\| today \\| Nd late› (the reached one ◆ ‹Mon D› ‹title› ✓), that Nd counting in the board's … | LLR-5414.2 — `band_milestone_facts` writes `in Nd` / `Nd late` in the board's counter unit |
| HLR-801 | …done · ▷ ready · ○ open chain head (no predecessors — dated or not) · ◂N waits on N open · Mon D · ▲Nd late); the CRITICAL chain in heavy structure — ┃ task cells, ━━▸┃ connectors… | …done · ▷ ready · ○ open chain head (no predecessors — dated or not) · ◂N waits on N open · Mon D · ▲Nd late, that ▲Nd counting in the board's… | LLR-5414.2 — both chain-map tiles write `▲Nd` in the board's counter unit |
| HLR-2401 | … and its tasks (the board's bar and name, from 100 cells the project, the title, and ▲Nd / today / Wed 21), ordered by due date then lane, and a key row in the key bar's style (←→ day ↑↓ task ↵ open on its b… | When the operator presses A on the main screen or on the home, the system sh… | LLR-5414.2 — the all-boards agenda's due chip (`_agenda_when`) counts in the board's counter unit |
| HLR-2504 | … NO DATE, each task a row (the cursor ▶, the board's chip, the title, the project from a 78-cell pane, the due ▲Nd/today/Wed 21/—) with, under it, the first note line that mentions the person between … | When the operator presses @ on the main screen or on the home, the system sh… | LLR-5414.2 — the people view's due chip (`_person_when` → `_agenda_when`) counts in the board's counter unit |
| HLR-2604 | … id the directory does not hold) keeps `◆` in the neutral `mut` tone; when late, the date beside the mark turns `over` and an `▲Nd` chip follows; when reached, the mark is drawn hollow (`HOLLOW`, proto.py:83) plus `… | The system shall draw every milestone mark in every view and notice through one seat, `view… | LLR-5414.2 / R-E5-1 — `milestone_mark`'s late chip counts in the board's counter unit, on the gantt milestone lane and in the milestone-toggle toast |
| LLR-2604.1 | …es `("◆", "mut")`; when the task is open and its due is past `today`, the date's style is `over` and `late_chip` is `▲Nd` (`N` the days); when `board.is_done(task)`, the glyph is `HOLLOW.get(glyph, glyph)` (… | `taskboard/views.py` shall provide `milestone_mark(task, board, today) -… | LLR-5414.2 / R-E5-1 — the seat's `late_chip` counts in the board's counter unit |
| LLR-4603.4 | The milestone row shall draw, beside a mark whose lead is late, the lead's `▲Nd` in the over style in place of its date. | The milestone row shall draw, beside a mark whose lead is late, the lead's `▲Nd`… | LLR-5414.2 / R-E5-1 — the milestone row's lead chip comes from `milestone_mark` |
| HLR-602 | …xed by ◆, a ◆ on its date with the date written beside it and no bar, and a chip in Nd, today, ▲Nd or ✓ done; a late milestone in the over tone, an upcoming one in its project's h… | In the gantt, the system shall draw a milestone's row as its label prefixed by … | LLR-5414.2 — `gantt_milestone_chip`'s `in Nd` / `▲Nd` counts in the board's counter unit |
| LLR-602.2 | …e draws nothing — and gantt_milestone_chip(task, board, today, width) — ✓ done ash, ▲Nd over, today soon, in Nd mut, no due dim — and _gantt_frame shall label a milestone row  ◆ ‹title› (the ◆ in its… | views.py shall provide (NEW) milestone_tone(task, board, today) — ash reached, over late, else the project's hue (dim with no project) … | LLR-5414.2 — same, on the row that defines the chip |

### Status notes

| Id | Status before | Status after |
|---|---|---|
| HLR-5131 | active | active (amended by 2026-12-11-batch-01, HLR-5422/LLR-5422.1) |
| LLR-5131.1 | active | active (amended by 2026-12-11-batch-01, LLR-5422.1/LLR-5422.3) |
| LLR-5131.2 | active | active (amended by 2026-12-11-batch-01, LLR-5422.1/LLR-5426.1) |
| LLR-5131.3 | active | active (amended by 2026-12-11-batch-01, LLR-5422.4) |
| LLR-5131.4 | active | active (amended by 2026-12-11-batch-01, LLR-5422.4) |
| HLR-5134 | active | active (amended by 2026-12-11-batch-01, HLR-5425/LLR-5425.3) |
| LLR-5134.1 | active | active (amended by 2026-12-11-batch-01, LLR-5425.3) |
| HLR-209 | active (amended by 2026-12-10-batch-01, HLR-5134) | active (amended by 2026-12-10-batch-01, HLR-5134; amended by 2026-12-11-batch-01, HLR-5425/LLR-5425.3) |
| LLR-209.1 | active (amended by 2026-12-10-batch-01, HLR-5134) | active (amended by 2026-12-10-batch-01, HLR-5134; amended by 2026-12-11-batch-01, LLR-5425.3) |
| HLR-001 | active | active (amended by 2026-12-11-batch-01, HLR-5423/LLR-5423.1) |
| LLR-1602.3 | active | active (amended by 2026-12-11-batch-01, HLR-5423/R-E5-3) |
| LLR-001.3 | active (amended by 2026-12-10-batch-01, R-E1-5) | active (amended by 2026-12-10-batch-01, R-E1-5; amended by 2026-12-11-batch-01, HLR-5423/LLR-5423.4) |
| LLR-201.3 | active | active (amended by 2026-12-11-batch-01, HLR-5402/LLR-5402.5) |
| HLR-103 | active | active (amended by 2026-12-11-batch-01, HLR-5413/HLR-5414) |
| LLR-101.4 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) |
| HLR-304 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.3) |
| LLR-304.1 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.3) |
| LLR-301.2 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.1/LLR-5414.3) |
| LLR-303.1 | active — amended 2026-12-08-batch-01, R-A2-7/LLR-5014.1: the band rule gains the plan-finish fact ends ‹Mon D› · ‹gap› before the project due fact | active — amended 2026-12-08-batch-01, R-A2-7/LLR-5014.1: the band rule gains the plan-finish fact ends ‹Mon D› · ‹gap› before the project due fact (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.1) |
| LLR-5102.2 | active (amended at the batch end by R-OWN-3) | active (amended at the batch end by R-OWN-3; amended by 2026-12-11-batch-01, LLR-5414.1) |
| HLR-603 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) |
| HLR-801 | active — amended 2026-12-08-batch-01, R-E5-8/R-E4-6: the chain-map band head now begins with the plan-finish fact ends ‹Mon D› · ‹gap› (LLR-5014.2) (amended by 2026-12-10-batch-01, R-OWN-1/HLR-5101) | active — amended 2026-12-08-batch-01, R-E5-8/R-E4-6: the chain-map band head now begins with the plan-finish fact ends ‹Mon D› · ‹gap› (LLR-5014.2) (amended by 2026-12-10-batch-01, R-OWN-1/HLR-5101) (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) |
| HLR-2401 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) |
| HLR-2504 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) |
| HLR-2604 | active | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) |
| LLR-2604.1 | active | active (amended by 2026-12-11-batch-01, LLR-5414.2) |
| LLR-4603.4 | active | active (amended by 2026-12-11-batch-01, LLR-5414.2) |
| HLR-602 | superseded by HLR-4601 (milestone-row clause only) | superseded by HLR-4601 (milestone-row clause only); its chip clause amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2 |
| LLR-602.2 | superseded by HLR-4601 (milestone-row clause only) | superseded by HLR-4601 (milestone-row clause only); its chip clause amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2 |

## Listed but not amended

- **The Setup view's sections and header (`team · projects · roster`)** — no canon row pins them: no row holds `team · projects`, `projects · roster`, "three sections", `action_setup_section` or `render_setup`'s header text. The new HLR-5401 and LLR-5401.1–.3 carry the fourth section, the four-section `tab` cycle and the header.
- **The Setup save writing `settings["calendar"]`** — no canon row pins what Setup's `ctrl+s` writes (no row holds `ctrl+s` or `action_setup_save`). LLR-5126.2 and LLR-5135.2 (the working-day notice setting the entry in memory when a board with no `calendar` opens) are unchanged: the notice still fires and still stores the default in memory; incC1's save is a second writer, not a replacement. The new LLR-5406.4 and LLR-5412.3 carry the writer.
- **Batch 2's move and count rows that say "working days" without naming the board's holiday set** — HLR-5122, LLR-5122.1–.4, HLR-5123, LLR-5123.1–.5, LLR-5124.1, LLR-5125.1, HLR-604, LLR-604.1, LLR-604.2. Checked and left unchanged: "working days" now means the days of the calendar the step resolves to (LLR-5422.1), so each statement stays true.
- **HLR-5132, HLR-5133, LLR-5132.1–.3, LLR-5133.1–.9** — checked and left unchanged: they build and read the BOARD's holiday set, which still exists and still governs every step and project without a country of its own (LLR-5422.4).
- **LLR-203.1 and HLR-307** — they pin the `soon` tone for one to seven days, not the counter's unit. The value feeding the threshold is now the counter-unit count (`reldue_token` counts through `counter_days`), which HLR-5413 states, while `urgency` itself stays in calendar days (LLR-5414.5). Left unchanged; see the judgment calls below.
- **Rows that name a listed counter without pinning its unit** — HLR-1601 ("the brief rows keeping the relative days"), HLR-1801 ("days late or left"), HLR-2103 ("countdown"), LLR-1801.2 (`_present_due` in its tone), LLR-801.1 ("the meta row"), LLR-501.2 (the meta-token shed order), LLR-603.2 (the band-milestone tones), LLR-4603.8 (the milestone row's chip seat) and LLR-2506.1 (`_card_meta`'s mention token). Checked and left unchanged, as batch 2 left LLR-5012.2 and LLR-5012.5.
- **HLR-3002 and LLR-3002.3** — the done row's ✓ chip instead of the due chip; no counter.
- **LLR-903.1's `· ▲N ◆` fold-row suffix** — a count of late milestones (`views.py:6299`), not a day counter.
- **HLR-2204 and LLR-2204.1 (`opened <d>d ago`)** — the home screen's age, excluded by LLR-5414.5.
- **LLR-5125.3's flag overlap `+<N>d`** — the `flag` overlap amount still stays in calendar days, as batch 2 ruled.
- **The focus view's `date_chip` and the swimlanes seats** (`pressure_chip`, `_grid_c_hub`, the lead tail) — no canon row pins their tokens; the new LLR-5414.1 and LLR-5414.2 carry them.

## Ambiguous / judgment calls

1. **HLR-602 and LLR-602.2 are partly superseded** (`superseded by HLR-4601 (milestone-row clause only)`), but their chip clause is live and pinned `in Nd` / `▲Nd`. Their statements are amended and the status keeps the supersession with the amendment appended, instead of being flipped to `active`.
2. **LLR-001.3's "18 widget ids" was already stale before this batch** (`#f-present` was added by 2026-10-16-batch-01 without being folded). The amendment names `#f-present` and the new `#f-team` rather than asserting a new total, which would need a recount of every id (`tests/test_edit_window.py`'s contract list holds 19 and `f-mark` is conditional).
3. **HLR-5131 and LLR-5131.1–.4 read as board-universal before this batch.** They are amended, not superseded: the board's holiday set still governs every step and every project without a country of its own.
4. **LLR-5102.4's gap words `<N>d spare` / `▲<N>d over`** are stale against batch 2's own HLR-5124 / LLR-5124.2 (`<N> wd`), but batch 3 did not touch the plan-finish gap wording, so the row is left alone and recorded here.
5. **The tone thresholds now read the counter-unit count.** LLR-303.1 was amended because it also pins the `Nd` token; LLR-203.1 and HLR-307, which pin only the threshold, were not. Whether incC2 intended the `soon` threshold to follow the unit is not stated in its requirements (`LLR-5414.5` keeps the urgency thresholds in calendar days; `urgency` is unchanged, the token's own `n <= 7` rule is not).
6. **LLR-5133.5's ten-country cap against incC1's LLR-5406.3** ("only valid codes … kept"): E5-C1-4 records the inherited `_MAX_COUNTRIES` cap as backlog; no canon row changed.
7. **R-E4-4 (the country slot goes after the row's indent, before the title)** — no canon row pins the start of a gantt task row's title, so nothing was amended; LLR-5425.1 and LLR-5425.2 carry it, and LLR-5425.5 keeps the shared milestone lane row without a slot.
8. **E5 amendments folded verbatim**: HLR-5409 / LLR-5409.1 (R-E5-5), LLR-5423.2/.3/.7 (R-E5-3) and LLR-5413.1 / LLR-5414.2's R-E5-1/R-E5-2 seats are taken as the increment files hold them now. No LLR-5414.x was added at E5; the E5 fix pass amended LLR-5414.2's text.

## Fold check

`trace_check` is not in this snapshot, so the fold was checked structurally:

```
canon lines: 1110 -> 1211
HLR/LLR rows: 1082 -> 1183
rows added: 101 (ids 101, all new to the canon)
rows amended: 29; every amended status names 2026-12-11-batch-01: True
rows whose text changed and are not in the amended list: 0
added statements equal the increment files' statements verbatim: True
rows not ending in `|`: 0; duplicate HLR/LLR ids: 0
```



## The conductor's review of this draft (Opus 5.5)

- The draft is MiniMax-M4's, from `f127d2c`. Its 101 added rows match the increment files of that
  commit, one for one (checked by id).
- Added after the draft: **LLR-5423.8** (R-E5-6, `acaeca9`). Rows added: **102**.
- Amended by the conductor: **HLR-001**'s tab clause now reads "Team from 96 columns on; below 96 the
  Team select is hidden" (R-E5-6). The draft predates that ruling.
- The 29 amendments were read against the batch's rulings. The counter rows follow R-E1-9, R-E4-1 and
  R-E5-1/2, the dialog rows R-E5-3/6, and the gantt shading rows LLR-5425.3. None is unsupported.
