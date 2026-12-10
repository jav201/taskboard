# Requirements — taskboard — incA2, plan finish as a fact (batch 2026-12-08-batch-01)

E1 rulings: .dev-flow/2026-12-08-batch-01/00-e1-rulings.md
E3 rulings: .dev-flow/2026-12-08-batch-01/00-e3-rulings.md

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a numeric pass
> threshold and a negative control (*NC*). Ids: US-5001, HLR-5011..5016, LLR-5011.n..5016.n, AT-5011..5016,
> test cases TC-5131..5190.
> Base: `2050ec4` (branch `feat/ux-a-batch1`); snapshot `88d4549`. Commission:
> `.dev-flow/2026-12-08-batch-01/COMMISSION.md` (incA2, the second bullet); verdict
> `.dev-flow/2026-12-08-batch-01/VERDICT.md` (variant A, D1 "plan finish"); plan
> `PLAN-A.md` §2 A2 and the appendix issue table (A2 rows: #8, #13, #14, #15, #16, #17).
> **No owner ruling pending** (COMMISSION.md): the rulings ledger is untouched by this increment; the only
> deviation recorded against the prototype is the one the commission names — calendar days `d`, not `wd`,
> and no weekday word (date words are batch 2, A3).
> **TC numbering:** LLR-5011.n → TC-(5130+n); LLR-5012.n → TC-(5140+n); LLR-5013.n → TC-(5150+n);
> LLR-5014.n → TC-(5160+n); LLR-5015.n → TC-(5170+n); LLR-5016.n → TC-(5180+n).
> **Reuse.** The plan-finish date form is `<Mon> <D>` always (R-A2-6), also for a finish already past. The `_md` form (`models.py:2332-2333`,
> `<Mon> <day>`, no leading zero) is reused for the toast. The committed-due `◆` on the span row is the shipped
> `_gantt_span` mark (`views.py:3052-3053`) and stays put. No key, binding, renderer purity rule, or
> date-movement seat changes; `plan_move`/`_apply_cascade` remain the only writers of moved dates.

## 1. Scope

**In:** the plan finish of a project, in its four board surfaces. `project_end` in `models.py` (a pure
fact); the gantt project span-row field text (`views.py:3664`) and the two plan-finish marks drawn on that
span; the kanban project band rule (`views.py:5789-5802`); the chain-map band rule (`views.py:6770-6777`); the
date-move toast (`app.py:_cascade_toast`, `_apply_cascade`); and the legend entries for the new marks
(`views.py:legend_entries`, `_gantt_legend`).

**Not in:**
- Working-day arithmetic or the calendar (D2/A4): every day count in this batch is a calendar day.
- Date words (`fri`, `+2w`, `eom`) and weekday words (A3).
- Any key or binding change; `keymap.py` is the one seat of keys and is not touched.
- The mouse, the Plan view, the city clocks, the presentation views, the report/deck writers.
- The `critical_chain` algorithm (unchanged).
- The task-row chips (`views.py:3713`) and the milestone chips — they keep printing `gantt_due_chip` /
  `gantt_milestone_chip` exactly as at base.

**Definitions.**

| Term | Meaning |
|---|---|
| open dated work (of a project) | the project's tasks that are open (`is_open`, `models.py:1646-1648`: not in the board's last phase and not archived) and whose due date is readable (`parse_iso(t.due_date) is not None`, `models.py:737-744`) **and that have a due** (a task with only a start and no due contributes no due). Milestones are included (a milestone's one date is its due, `models.py:978`). A task with only a start and no due contributes no due. |
| plan finish (of a project) | the latest due date among the project's open dated work; no plan finish when it has none. Computed by `project_end`. Never named "forecast" or "predicted" (D1). |
| committed due (of a project) | the project's `due_date` when readable (`models.py:926`, `parse_iso`), else none. |
| gap | `(committed due − plan finish)` in **calendar days**, only when both exist: positive = spare, zero = on the due, negative = over. |
| chip date forms | `ends <Mon> <D>` (e.g. `Jan 8`) and `ends ▲<Nd>d`/`ends no due` per the rulings; the date form `<Mon> <D>` is used everywhere: gantt field text, bands and toast. |
| gap words | ` · <Nd>d spare`, ` · ▲<Nd>d over`, ` · on the due`, ` · no due` when the project has no committed due. |
| finish fixture F | TODAY = 2026-01-08. P1 "Portal" (lime, due 2026-01-15): t-design due 01-05, t-build due 01-08, t-qa due 01-10, t-ship **milestone** due 01-12, t-notes undated, t-closed Done due 01-25 → finish 01-12, gap +3. P2 "Signals" (violet, due 2026-01-08): t-record due 01-04, t-edit due 01-11, t-lab **milestone** due 01-11 → finish 01-11, gap −3. P3 "Refresh" (sky, no due): t-audit due 01-10 → finish 01-10, no gap. P4 "Empty" (pink, due 01-20, no dated open task) → no finish. A one-task project due TODAY → finish today. |

## 2. Source user story

**US-5001.** As the board's owner, I want the board to stop repainting while nothing changes and to state on
every view, as a fact and in my own words, when each project's open work ends — `ends <date>` with its gap to
the committed due, reflected in a date move's message — so that the board feels fast and I can estimate a
project's date at a glance without anyone's forecast. (Verdict: variant A; D1 names it "plan finish". This
increment is the A2 half; A1 is the same batch's performance floor and has its own requirements.)

## 3. High-level requirements

### HLR-5011 — the plan-finish fact
- **Traceability:** US-5001 · COMMISSION incA2 · PLAN-A A2 · D1.
- **Statement:** The system shall compute a project's plan finish as the latest due date of its open dated work, milestones included.
- **Validation:** `test` — layer 0 over `project_end(board, project[, moved])` + pilot.
- **Numeric pass threshold:** all LLR-5011.n thresholds.
- **Acceptance test(s):** AT-5011.
- **Negative control:** a mutant that drops milestones (max over non-milestone dues only): TC-5131 RED (Portal's finish reads 01-10 instead of 01-12).

### HLR-5012 — the gantt span-row text
- **Traceability:** US-5001 · COMMISSION incA2 · PLAN-A A2 ("the span field prints `ends <date>`").
- **Statement:** The system shall state a project's plan finish on the gantt project span-row field as `ends <date>` with its gap to the committed due.
- **Validation:** `test` — layer 0 over `render_gantt` / `_gantt_frame` at 118 and 80.
- **Numeric pass threshold:** all LLR-5012.n thresholds.
- **Acceptance test(s):** AT-5012.
- **Negative control:** keep the committed due in the chip (`gantt_due_chip(g.project.due_date, …)` unchanged): TC-5141 RED (Portal's chip reads `Jan 15`, not `ends Jan 12 · 3d spare`).

### HLR-5013 — the gantt span-row marks
- **Traceability:** US-5001 · PLAN-A A2 ("`┤` end cap standing right of the `◆`").
- **Statement:** The system shall draw on the gantt project span row a `┤` end cap at the plan-finish cell, distinct from the committed-due `◆` (no dashed overrun run, R-A2-4).
- **Validation:** `test` — layer 0 over `_gantt_span` / `_gantt_frame`.
- **Numeric pass threshold:** all LLR-5013.n thresholds.
- **Acceptance test(s):** AT-5012.
- **Negative control:** draw the solid span (`FIELD_REACH`, `─`) to the finish instead of a cap: TC-5151 RED (Signals' overrun reads as an on-due span, the `◆` vs `┤` distinction is lost).

### HLR-5014 — the kanban and chain-map band text
- **Traceability:** US-5001 · PLAN-A A2 ("kanban band rule (l.5789) and chain-map band (l.6770) carry `ends <date>`").
- **Statement:** The system shall state a project's plan finish on the kanban project band rule and on the chain-map band rule as `ends <date>` with its gap to the committed due.
- **Validation:** `test` — layer 0 over `_band_facts` / `band_rule_facts` and `render_chainmap`.
- **Numeric pass threshold:** all LLR-5014.n thresholds.
- **Acceptance test(s):** AT-5013.
- **Negative control:** leave the kanban band's `· project due +<N>d` fact in place and add nothing: TC-5161 RED (no `ends` text on any band).

### HLR-5015 — the date move states the finish before and after
- **Traceability:** US-5001 · COMMISSION incA2 ("a date move's message states the project's end before and after (`ends A → B`)") · PLAN-A appendix #13.
- **Statement:** When a date move is applied to a task, the system shall state in the move's message its project's plan finish before and after the move as `ends <before> → <after>`, omitting the segment when before == after.
- **Validation:** `test` — layer 0 over `plan_move` (the Plan fields) and `_cascade_toast`.
- **Numeric pass threshold:** all LLR-5015.n thresholds.
- **Acceptance test(s):** AT-5014.
- **Negative control:** read `project_over` (days past due) instead of the plan finish for the two dates: TC-5171 RED (the toast states a past-due count, not a date).

### HLR-5016 — the legend explains the marks, and the name is "plan finish"
- **Traceability:** US-5001 · PLAN-A A2 ("every new mark gets a `legend_entries` row") · D1 · the no-ghost law (`tests/test_legend.py:90-104`).
- **Statement:** The system shall explain each drawn plan-finish mark in the view's legend.
- **Validation:** `test` — `test_legend.py` ghost-mark and no-reader laws over fixture F.
- **Numeric pass threshold:** all LLR-5016.n thresholds.
- **Acceptance test(s):** AT-5015, AT-5016.
- **Negative control:** a new mark with no legend entry: TC-5181 RED (the `┤` swatch is absent while the frame draws `┤`).

## 4. Low-level requirements

### 4.1 The fact (HLR-5011)

- **LLR-5011.1 — Ubiquitous.** The system shall return, for a project, the latest due date among its open dated work.
  Threshold: F → Portal `2026-01-12`, Signals `2026-01-11`, Refresh `2026-01-10`; 3/3. *NC:* max over all tasks (done included) → Portal `2026-01-25`: RED. (TC-5131)
- **LLR-5011.2 — Ubiquitous.** The system shall count a milestone's due as part of its project's open dated work.
  Threshold: F → Portal's finish is `2026-01-12` (the milestone t-ship), Signals' is `2026-01-11` (milestone t-lab); 2/2. *NC:* skip `t.milestone` tasks → Portal `2026-01-10`: RED. (TC-5132)
- **LLR-5011.3 — Ubiquitous.** The system shall exclude a project's closed work — done or archived — from its open dated work.
  Threshold: F → t-closed (Done, due 01-25) and an archived task (due 01-30) do not become the finish; 2/2. *NC:* drop the `is_open` guard → Portal `2026-01-25` or `2026-01-30`: RED. (TC-5133)
- **LLR-5011.4 — Ubiquitous.** The system shall report no plan finish for a project with no open dated work.
  Threshold: F → P4 Empty returns None; a project whose only open tasks are undated returns None; 2/2. *NC:* return `today` when none → RED (a date where none exists). (TC-5134)
- **LLR-5011.5 — Unwanted.** If a task's stored due is unreadable (blank, non-text, or not ISO), then the system shall treat it as undated and not count it toward the finish.
  Threshold: dues `""`, `"not-a-date"`, `"2026-13-40"` each ignored, the finish read from the remaining readable dues; 3/3. *NC:* parse with `date.fromisoformat` unguarded → raises or misreads: RED. (TC-5135)
- **LLR-5011.6 — Ubiquitous.** The system shall exclude a task that has a start but no due from the plan finish (latest due only).
  Threshold: F + a start-only task (start 2027-01-01, no due) in Portal → finish unchanged `2026-01-12`; 1/1. *NC:* fall back to `due or start` → Portal `2027-01-01`: RED. (TC-5136)
- **LLR-5011.7 — Unwanted.** If `project_id` is `None` or names no project, then the system shall return `None` (never scanning the Inbox's tasks).
  Threshold: F → `project_end(board, None)` and `project_end(board, "no-such-project")` both return `None`; 2/2. *NC:* scan `t.project_id == project_id` (matching the Inbox when the id is `None`) → a whole-Inbox finish: RED. (TC-5137)
- **LLR-5011.8 — Unwanted.** If a `moved` entry's due is `None`, then the system shall count that task as undated after the move, contributing no due to the plan finish.
  Threshold: F → `project_end(board, "Portal", moved={"t-ship": (date(2026, 1, 19), None)})` returns `2026-01-10` (t-ship contributes no due); 1/1. *NC:* fall back to the stored due when the override due is `None` → `2026-01-12`: RED. (TC-5138)

### 4.2 The gantt text (HLR-5012)

- **LLR-5012.1 — Ubiquitous.** The system shall state on an open project's gantt span-row field the text `ends <date>`, leaving the span-row chip column unchanged (R-A2-1).
  Threshold: F at 118 → Portal field `ends Jan 12`, Signals `ends Jan 11`, Refresh `ends Jan 10`; 3/3. *NC:* keep `gantt_due_chip(g.project.due_date, …)` in the field → Portal `Jan 15`: RED. (TC-5141)
- **LLR-5012.2 — Ubiquitous.** The system shall render the plan-finish date in the exact date form `ends <Mon> <D>` (e.g. `ends Jan 8`).
  Threshold: finish 2026-01-03 → `ends Jan 3`; finish 2026-01-08 → `ends Jan 8`; finish 2026-01-12 → `ends Jan 12`; 3/3. *NC:* render `ends ▲5d` (the past form) for a future date → RED. (TC-5142)
- **LLR-5012.3 — State.** While a project has no plan finish, the system shall draw no `ends` text on the gantt span-row field (no cap and no `ends` text).
  Threshold: F → P4 Empty field has no `ends` text; 1/1. *NC:* draw `ends no due` → RED. (TC-5143)
- **LLR-5012.4 — Ubiquitous.** The system shall append to the field text, when the project has a committed due, the gap as ` · <Nd>d spare` when the finish is before it, ` · ▲<Nd>d over` when after it, or ` · on the due` when equal.
  Threshold: F → Portal `ends Jan 12 · 3d spare`; Signals `ends Jan 11 · ▲3d over`; a finish equal to its due → ` · on the due`; 3/3. *NC:* gap computed as finish − due → Portal `ends Jan 12 · ▲3d over`: RED. (TC-5144)
- **LLR-5012.5 — State.** While a project has no committed due, the system shall append the gap words ` · no due` to the field text.
  Threshold: F → Refresh `ends Jan 10 · no due`; 1/1. *NC:* append ` · no committed due` → RED (the exact words are ` · no due`). (TC-5145)
- **LLR-5012.6 — Ubiquitous.** The system shall place the field text `ends <Mon> <D>` plus its gap clause starting two cells right of the rightmost of the project's `┤` cap and `◆` cell, written one glyph per cell, dropping the gap clause when it would not end before the field's last cell or would cover the today-rule cell or any non-blank cell, and drawing no text when `ends <Mon> <D>` still would not fit (the cap stays) or when the plan-finish cell lies outside the drawn window.
  Threshold: F at 118 and 80 → Portal text at cells 28..49 (cap 20, ◆ 26, today 12), Signals from cell 20 (cap 18, ◆ 12 = today), Refresh from cell 18 (cap 16); no line exceeds the field; 2/2. *NC:* left-align at the field's first cell and never shed → the text covers the today-rule cell or the cap/`◆`: RED. (TC-5146)
- **LLR-5012.7 — Ubiquitous.** The system shall draw every gantt line exactly the view width, whatever the field text.
  Threshold: F at 118 and 80, `cell_len` of each line of `render_gantt(…).plain` == width; 2/2. *NC:* emit an unpadded over-wide field → a 119/81-cell line: RED. (TC-5147)

### 4.3 The gantt marks (HLR-5013)

- **LLR-5013.1 — Ubiquitous.** The system shall draw a `┤` cap on the span row at the plan-finish cell when the finish is within the drawn window.
  Threshold: F at 118 → `┤` at Portal's 01-12 cell and Signals' 01-11 cell; 2/2. *NC:* no cap → RED. (TC-5151)
- **LLR-5013.2 — State.** While a project's plan finish is after its committed due, the system shall draw no dashed run: the `┤` cap stands right of the `◆`, and the gap is carried by the gap clause `▲<N>d over`.
  Threshold: F → Signals draws no dashed cells (the `◆` at 01-08 stands left of the `┤` at 01-11, nothing between); Portal (finish before due) also draws none; 2/2. *NC:* draw the dashed run from the `◆` to the `┤` → RED (an overrun line the ruling forbids). (TC-5152)
- **LLR-5013.3 — Ubiquitous.** The system shall keep the committed-due `◆` at the committed-due cell, distinct from the `┤` cap.
  Threshold: F → `◆` at Portal's 01-15 and Signals' 01-08, `┤` at the finish cells; 2/2. *NC:* move the `◆` to the plan finish → RED (the committed due and the finish merge). (TC-5153)
- **LLR-5013.4 — Ubiquitous.** The system shall draw no `┤` cap or dashed run for a project with no plan finish, and no `┤` cap or field text when the plan-finish cell is outside the drawn window.
  Threshold: F → P4 draws no cap or run; a finish off-screen right draws no `┤` and no field text; 2/2. *NC:* draw `┤` at a negative or past-the-window cell → RED. (TC-5154)

### 4.4 The band text (HLR-5014)

- **LLR-5014.1 — Ubiquitous.** The system shall state on the kanban project band's rule the text `ends <date>` with its gap, right after the band's count facts (`N open` / `N high ↑` / `at risk`) and before the shipped `project due …` fact, in the exact forms and gap words.
  Threshold: kanban grouped by project, F → Portal band contains `ends Jan 12 · 3d spare`; Signals `ends Jan 11 · ▲3d over`; Refresh `ends Jan 10 · no due`; P4 has no `ends` fact; 4/4. *NC:* keep only `_band_facts` as at base → no `ends` text: RED. (TC-5161)
- **LLR-5014.2 — Ubiquitous.** The system shall state on the chain-map band's rule `ends <date>` with its gap, right after the band name and before the shipped `N linked` fact, in the exact forms and gap words.
  Threshold: chain map, F → Portal band contains `ends Jan 12 · 3d spare`; Refresh `ends Jan 10 · no due`; 2/2. *NC:* no finish fact added to `_chainmap_band_rule`'s facts → RED. (TC-5162)
- **LLR-5014.3 — Ubiquitous.** The system shall clip each band rule at the view width (facts shed from the right), so at 118 columns on fixture F every band shows its `ends` fact whole and every band line is exactly the view width.
  Threshold: F at 118 and 80, kanban and chain-map → each band-rule line `cell_len` == width, and at 118 every band shows its `ends` fact whole with the kanban `carries a ◆` legend flag staying true; 2/2. *NC:* append the finish fact after the shed loop → a 119/81-cell line: RED. (TC-5163)

### 4.5 The toast (HLR-5015)

- **LLR-5015.1 — Event.** When `plan_move` plans a date move for a task, the system shall record on the Plan the task's project's plan finish before the move (from stored dates) and after the move (from the planned dates), via the same `project_end` rule.
  Threshold: move Portal's t-ship by +7d → `plan.project_end_before == 2026-01-12`, `plan.project_end_after == 2026-01-19`; 2/2. *NC:* compute "after" by re-reading the not-yet-written board → after == before: RED. (appendix #13) (TC-5171)
- **LLR-5015.2 — Event.** When a date move's message is shown for a task in a project, the system shall state in it the project's plan finish before and after as `ends <before> → <after>`.
  Threshold: move Portal's t-ship +7d → the toast contains `ends Jan 12 → Jan 19`; 1/1. *NC:* omit the segment → RED. (TC-5172)
- **LLR-5015.3 — Ubiquitous.** The system shall render the before/after dates in the toast as `ends <Mon> <D>` (`_md`), or `no due` when there is none.
  Threshold: a project that gains a finish → `ends no due → Jan 12`; a move that removes the finish → `ends Jan 12 → no due`; 2/2. *NC:* render None as the empty string → `ends  → Jan 12`: RED. (TC-5173)
- **LLR-5015.4 — Unwanted.** If the moved task has no project (the Inbox), then the system shall state no `ends` segment in the message.
  Threshold: move an Inbox task → the toast contains no `ends`; 1/1. *NC:* state `ends …` for the Inbox → RED. (TC-5174)
- **LLR-5015.5 — Ubiquitous.** The system shall keep the message within the view width via the shipped `fit` (the toast row is never wider than its width), the `ends` segment may be cut by `fit` with `…`, and no new ladder rung is added.
  Threshold: the toast at a width that forces the ladder down → the returned row ≤ width; 1/1. *NC:* remove the final `fit` → a row wider than the width: RED. (TC-5175)
- **LLR-5015.6 — Event.** When a date move leaves its project's plan finish unchanged (the same date before and after, or none before and after), the system shall state no `ends` segment in the move's message (R-A2-3).
  Threshold: a move of a task in a project with no dated open work and a move of a task that is not the project's latest due → the toast contains no `ends`; 2/2. *NC:* always emit the segment → `ends Jan 12 → Jan 12`: RED. (TC-5176)

### 4.6 The legend and the name (HLR-5016)

- **LLR-5016.1 — Ubiquitous.** The system shall add to the gantt legend — the `?` list (`legend_entries`, `views.py:9014`) and the one-line legend (`_gantt_legend`, `views.py:3502`) — an entry for the `┤` cap: swatch `┤` in `hue` (the legend's single project hue, like the shipped committed-due entry) in `legend_entries`, and in `mut` (like its `◆`) in `_gantt_legend`; meaning `the plan finish: where the open dated work ends`, drawn only when a cap is drawn.
  Threshold: F gantt, `?` → the `┤` entry present; 1/1. *NC:* no `┤` entry → RED. (TC-5181)
- **LLR-5016.2 — withdrawn:** no dashed overrun run is drawn, so no legend entry describes one. (TC-5182 retired.)

- **LLR-5016.3 — Ubiquitous.** The system shall state no legend entry whose mark the frame does not draw, for the new marks as for the shipped ones.
  Threshold: `test_no_entry_describes_a_mark_the_view_is_not_drawing` over F and a bare board; 2/2. *NC:* emit the `┤` entry when no project has a finish → RED. (TC-5183)
- **LLR-5016.4 — Ubiquitous.** The system shall not put the words `forecast` or `predicted` in any text this increment adds or changes.
  Threshold: a grep over the changed render paths and toasts for `forecast|predicted` → 0 hits, excluding the pre-existing `report.py`/`report_deck.py`/`report_workspace.py` disclaimers (`nothing here is a forecast`), which are out of scope and are negations; 1/1. *NC:* name the chip `forecast <date>` → grep hits: RED. (TC-5184)

## 5. Acceptance tests (black-box, through keys where the view has them)

- **AT-5011** — the fact. Fixture F: `project_end` → Portal `2026-01-12` (milestone counted, done/archived excluded, start-only excluded), Signals `2026-01-11`, Refresh `2026-01-10`, P4 `None`; unreadable dues ignored. (LLR-5011.1–.6)
- **AT-5012** — the gantt row. Fixture F, `1` at 118x30 and 80x24: Portal's span field `ends Jan 12 · 3d spare` at cells 28..49, Signals' `ends Jan 11 · ▲3d over` from cell 20, Refresh's `ends Jan 10 · no due` from cell 18, P4's field with no `ends` text; `┤` at each finish (Portal 20, Signals 18, Refresh 16), `◆` still at each committed due (Portal 26, Signals 12), no dashed run anywhere; a finish off the window draws no `┤` and no field text; every line exactly the width. (LLR-5012.1–.7; LLR-5013.1–.4)
- **AT-5013** — the bands. `2` (kanban, grouped by project) and the chain-map view on F: Portal's band rule `ends Jan 12 · 3d spare`, Signals' `ends Jan 11 · ▲3d over`, Refresh's `ends Jan 10 · no due`, P4's no `ends` fact — on the kanban after the count facts, on the chain map after the band name; at 118 every band shows its `ends` fact whole with the kanban `carries a ◆` legend flag true; every band line exactly the width. (LLR-5014.1–.3)
- **AT-5014** — the toast. Move Portal's t-ship +7d: the Move toast holds `ends Jan 12 → Jan 19`; move an Inbox task: no `ends`; a move that gives a project its first finish: `ends no due → Jan 12`; a move that does not change the finish: no `ends` segment; at a narrow width the toast stays ≤ width via the shipped `fit` (the `ends` segment may be cut with `…`). (LLR-5015.1–.6)
- **AT-5015** — the legend. `?` on the gantt of F: the `┤` entry present; no dashed-run entry anywhere (the ruling draws no dashed run); no entry names an absent mark; the meanings address no reader. (LLR-5016.1–.3)
- **AT-5016** — the name. Grep the changed surfaces and toasts for `forecast`/`predicted`: 0 hits (report disclaimers excluded). (LLR-5016.4)

## 6. Slice of functions to change (named, counted, mapped to requirements; verified at file:line)

| # | File | Unit | Change | Requirements |
|---|---|---|---|---|
| 1 | models.py | `project_end(board, project, moved=None)` | new, pure: latest readable due among the project's open (not done, not archived) tasks having a due, milestones included, a start-only task contributes no due, `None` when none; `moved` overrides a task's due for the after-view (a `None` due makes the task undated after); `project_id` None or unknown → `None` (never scans Inbox tasks) | LLR-5011.1–.8, LLR-5015.1 |
| 2 | models.py | `Plan` (`models.py:2059-2070`) | changed: add `project_end_before: date \| None` and `project_end_after: date \| None` | LLR-5015.1 |
| 3 | models.py | `plan_move` (`models.py:2126-2218`) | changed: set `project_end_before` from stored dates and `project_end_after` from `plan.moved`, both via `project_end` (never `project_over`) | LLR-5015.1 |
| 4 | views.py | `plan_finish_text(end, due)` (new, pure, I-3) | new: the text contract — `''` when `end` is None, else `ends <Mon> <D>` plus the gap clause (R-A2-6); shared by the gantt field, the kanban band and the chain-map band | LLR-5012.2, .4, .5, LLR-5014.1, .2, LLR-5016.4 |
| 5 | views.py | `_place_finish(cells, text, cap_c, diamond_c, tc, field_w)` (new, pure, I-5) | new: place `text` one glyph per cell starting two cells right of the rightmost of the `┤` cap and `◆` cell, shedding the gap clause then the text when it would not end before the field's last cell or would cover the today-rule cell or a non-blank cell; no text when the finish is outside the window (and no cap); never a `run:` tone writer | LLR-5012.6 |
| 6 | views.py | `_gantt_frame.span_row` (`views.py:3656-3668`) | changed: the project field text is `plan_finish_text(project_end(…), parse_iso(g.project.due_date))` placed by `_place_finish(…)`; pass the finish into `_gantt_span`; mark `drawn` | LLR-5012.1, .3, .7 |
| 7 | views.py | `_gantt_span` (`views.py:3037-3066`) | changed: gain `finish: date \| None = None` (only `span_row` passes it; the presentation seats and the direct test call keep today's output); draw the `┤` cap at the finish cell written before the shipped `◆` line (NOT edited), so a `◆` on the same cell overwrites the cap; no dashed run | LLR-5013.1–.4 |
| 8 | views.py | `_band_facts` (`views.py:5789-5802`) | changed: insert the `ends <date>` (+ gap) fact after the count facts (`N open` / `N high ↑` / `at risk`) and before the shipped `project due …` fact | LLR-5014.1, .3 |
| 9 | views.py | `render_chainmap` band facts (`views.py:6770-6777`) | changed: insert the `ends <date>` (+ gap) fact right after the band name, before `N linked` | LLR-5014.2, .3 |
| 10 | views.py | `legend_entries` gantt branch (`views.py:9077-9127`) | changed: add the `┤` entry when a cap is drawn — swatch `┤` in `hue` (the legend's single project hue, like the shipped committed-due entry) | LLR-5016.1–.3 |
| 11 | views.py | `_gantt_legend` (`views.py:3502-3536`) | changed: add the terse `┤` entry in `mut` (like its `◆`) | LLR-5016.1–.3 |
| 12 | app.py | `_cascade_toast` (`app.py:3871-3945`) | changed: append `ends <before> → <after>` (from `plan.project_end_before/after`, `_md` form) inside the shipped width ladder, omitted when before == after or both absent; skip for the Inbox; no new ladder rung — the shipped `fit` may cut the segment with `…` | LLR-5015.2–.6 |

**Count: 12 units in 3 source files** (models.py 3, views.py 8, app.py 1) — within the PLAN-A "Files (3)" budget.
`_apply_cascade` (`app.py:3947-3969`) is **unchanged**: it already snapshots, applies, pushes one undo entry, saves and notifies; the toast it calls now carries the `ends` segment. `keymap.py`, `parse_iso`, `is_open`, `date_base`, `gantt_due_chip`'s date forms, `_due_fact`'s non-band callers and the task/milestone chips are **unchanged on purpose**.

**Tests.** New: `tests/test_project_finish.py` (the fact, the overrun wording, `ends A → B` on a move, no `forecast`/`predicted`). Changed: `tests/test_gantt_board.py` (30), `tests/test_legend.py` (29), `tests/test_chainmap.py` (11), `tests/test_cascade_app.py` (toast `ends` segment), `tests/test_kanban_milestones.py` (the pinned segment text/room), `tests/test_milestone_marks.py` (the `◆` source census), `tests/test_kanban_readable.py` (the contiguous band text), and the 30 `no due` assertions across 14 files (verified by grep: `test_gantt_board.py` 6, `test_app.py` 5, `test_link_picker.py` 4, `test_cascade_app.py` 2, `test_gantt.py` 2, `test_gantt_link.py` 2, `test_gantt_milestones.py` 2, `test_links.py` 1, `test_milestone_row.py` 1, `test_milestone_row_at.py` 1, `test_present_milestone.py` 1, `test_present_milestone_row.py` 1, `test_present_rulers.py` 1,
`test_present_views.py` 1). Only the project-span-field "no due"/date assertions in those files move to
`ends <date>` (or to "no `ends` text" where the project has no finish); task-row and milestone-chip
"no due" assertions are unaffected.

## 7. Counts

US 1 · HLR 6 · LLR 31 (5011: 8, 5012: 7, 5013: 4, 5014: 3, 5015: 6, 5016: 3) · AT 6 · source units 12 in 3 files.

## 8. Rulings applied

- Ruling R-A2-1 — the gantt plan-finish text moves from the span-row chip into the span-row field, right-aligned
  so its last cell is the cell just before the `┤` cap, the gap clause shed first and the whole text shed when it
  would cover the today-rule cell or not fit before the cap; off-window it sits against the field edge, before
  the shipped beyond-window mark. Rewrote HLR-5012, LLR-5012.1, LLR-5012.2; added LLR-5012.6 (placement and
  shedding); moved the width invariant to LLR-5012.7; updated AT-5012, slice units 4 and 5, and the HLR-5012
  negative control.
- Ruling R-A2-2 — no new `no due` text anywhere: a project with no plan finish draws no cap and no `ends` text on
  the gantt, and no `ends` fact on the kanban or chain-map bands. Rewrote LLR-5012.3, LLR-5014.1, LLR-5014.2;
  updated AT-5012 and AT-5013.
- Ruling R-A2-3 — the toast's `ends <before> → <after>` segment is omitted when before == after (both dates equal,
  or both absent). Added LLR-5015.6; rewrote the HLR-5015 statement; updated AT-5014.
- Ruling R-A2-4 — no dashed overrun run: an overrun is told by the `┤` cap standing right of the `◆` and the gap
  clause `▲<N>d over`; the legend gains one entry (`┤`), drawn only when a cap is drawn. Rewrote HLR-5013,
  LLR-5013.2; rewrote LLR-5016.2 so the dashed-run entry is never emitted (no dashed run is drawn); updated
  AT-5012, AT-5015, slice unit 6, and the HLR-5013 negative control.
- Ruling R-A2-5 — a task with a start and no due does not count toward the plan finish (latest DUE only). Added
  LLR-5011.6; updated the "open dated work" definition, AT-5011, and slice unit 1.
- Ruling R-A2-6 — gap words are ` · <Nd>d spare`, ` · ▲<Nd>d over`, ` · on the due`, ` · no due` (no committed
  due); the date form is `<Mon> <D>` (e.g. `Jan 8`) everywhere: gantt field text, bands and toast. Rewrote the
  "chip date forms"/"gap words" definitions and LLR-5012.2, LLR-5012.4, LLR-5012.5, LLR-5014.1, LLR-5014.2,
  LLR-5015.3.
- Ruling R-A2-7 — the bands ADD the fact `ends <Mon> <D> · <gap>` and do not replace the shipped `project due …`
  fact; it is placed before that fact so it is the last to be shed by the existing right-to-left shedding.
  Rewrote LLR-5014.1, LLR-5014.2, LLR-5014.3; updated slice units 7 and 8 and AT-5013.
