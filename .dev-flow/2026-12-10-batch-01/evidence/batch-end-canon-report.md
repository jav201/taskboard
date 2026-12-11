# Batch-end canon fold — batch 2026-12-10-batch-01

The batch's HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the
batch amends are rewritten to their new truth.

## Counts

- Rows added: 80 (11 incB1, 19 incB2, 26 incB3, 24 incB4)
- Rows amended: 13

## Amended rows

| Id | Old | New | Why |
|---|---|---|---|
| LLR-5014.3 | The system shall clip each band rule at the view width (facts shed from the right), so at 118 columns on fixture F every band shows its ends fact whole and every band line is exactly the view width. | The system shall clip each band rule at the view width, omitting the band's ends fact first — before it omits or clips any of the band's other facts — and shall draw every band line exactly the view width. | R-OWN-1 / HLR-5101 — the `ends` fact is the first fact a band omits when it does not fit |
| HLR-801 | … per project a full-width band head — ─▌‹project› ends ‹Mon D› · ‹gap› · ‹n› linked · ‹m› open not linked ──── ○stay ●push ○together ─ (118: dates ○ stay ● push ○ together, spaced; 80: compact, no dates word) with · ━ critical chain in the counts where true (the ends fact leads the head and sheds · N open not linked at 118 — Mobile App, Data Warehouse — and at 80 — Website Redesign, API Platform — R-E5-8/R-E4-6); … | … (the ends fact leads the head and is the first fact the head sheds when it does not fit, so N open not linked survives at 118 — Mobile App, Data Warehouse — and at 80 — Website Redesign, API Platform — R-OWN-1/R-E5-8); … | R-OWN-1 / HLR-5101 — the chain-map band head sheds the `ends` fact first |
| LLR-801.1 | … per project the full-width band head (─▌ ends ‹Mon D› · ‹gap› …── ○stay ●push ○together ─; 118: dates ○ stay ● push ○ together with the set here marker on a deviating band), … | … per project the full-width band head (─▌ ends ‹Mon D› · ‹gap› …── ○stay ●push ○together ─, the ends fact the first fact shed when the head does not fit; 118: dates ○ stay ● push ○ together with the set here marker on a deviating band), … | R-OWN-1 / HLR-5101 — the chain-map band head sheds the `ends` fact first |
| LLR-5014.1 | The system shall state on the kanban project band's rule the text ends <date> with its gap, right after the band's count facts (N open / N high ↑ / at risk) and before the shipped project due … fact. | The system shall state on the kanban project band's rule the text ends <date> with its gap in working days (wd), right after the band's count facts (N open / N high ↑ / at risk) and before the shipped project due … fact, and shall omit the project due … fact when the drawn ends fact says on the due and the due is today or later. | HLR-5102 (the kanban band omits `project due …` when the drawn `ends` fact says `on the due` and the due is not past) / HLR-5124 (the gap counts working days) |
| LLR-001.3 | The TaskModal shall keep all 18 widget ids (#f-milestone added by 2026-10-04-batch-02, LLR-601.3), the _save payload keys and values, the escape / ctrl+v / ctrl+e bindings, the calendar buttons and paste-image, and the .modal-title label naming ctrl+e. | The TaskModal shall keep all 18 widget ids (#f-milestone added by 2026-10-04-batch-02, LLR-601.3), the _save payload keys and values — the date values read per HLR-5111 and HLR-5112 — the escape / ctrl+v / ctrl+e bindings, the calendar buttons and paste-image, and the .modal-title label naming ctrl+e. | R-E1-5 — the TaskModal _save date values are read per HLR-5111 / HLR-5112 |
| LLR-5012.4 | The system shall append to the field text, when the project has a committed due, the gap as · <Nd>d spare when the finish is before it, · ▲<Nd>d over when after it, or · on the due when equal. | The system shall append to the field text, when the project has a committed due, the gap as · <N> wd spare when the finish is before it, · ▲<N> wd over when after it, or · on the due when equal. | HLR-5124 — the plan-finish gap counts working days with the unit `wd` |
| LLR-5013.2 | While a project's plan finish is after its committed due, the system shall draw no dashed run: the ┤ cap stands right of the ◆, and the gap is carried by the gap clause ▲<N>d over. | While a project's plan finish is after its committed due, the system shall draw no dashed run: the ┤ cap stands right of the ◆, and the gap is carried by the gap clause ▲<N> wd over. | HLR-5124 — the gap clause carries the unit `wd` |
| LLR-5014.2 | The system shall state on the chain-map band's rule ends <date> with its gap, right after the band name and before the shipped N linked fact. | The system shall state on the chain-map band's rule ends <date> with its gap in working days (wd), right after the band name and before the shipped N linked fact. | HLR-5124 — the gap counts working days |
| LLR-604.2 | action_due_bump shall … toast the move on the toast ladder (§1.3): lead ‹title› due ‹Mon D› (‹+N›d); then the cascade clause naming WHO moved when the rung affords names (pushed Add push, Offline sync +1d each; mixed shifts pushed 2 dependents (Offline sync +3d, Beta release +6d)), else the count (pushed 2 +1d each); under flag, when the move adds or worsens overlaps, flagged ‹names› +‹N›d with the ADDED days …; then · ‹project› +‹N›d past ◆ … | action_due_bump shall … toast the move on the toast ladder (§1.3): lead ‹title› due ‹Mon D› (‹+N› wd); then the cascade clause naming WHO moved when the rung affords names (pushed Add push, Offline sync +1 wd each; mixed shifts pushed 2 dependents (Offline sync +3 wd, Beta release +6 wd)), else the count (pushed 2 +1 wd each); under flag, when the move adds or worsens overlaps, flagged ‹names› +‹N›d with the ADDED days …; then · ‹project› +‹N› wd past ◆ … | HLR-5125 / R-E3-7 — the moved and past-due amounts are written in working days `+<N> wd`; the flag overlap amounts stay `+<N>d` |
| HLR-604 | … under push_delta an open dependent moves later by only the overlap the move ADDED (slack absorbs the move, …); under together every open transitive dependent shifts by the due delta both directions (all gaps kept); … | … under push_delta an open dependent moves later by only the overlap the move ADDED, in working days (slack absorbs the move, …); under together every open transitive dependent shifts by the due's working-day delta both directions (all gaps kept); … | R-E1-6 / HLR-5123 — the cascade moves dependents by working days |
| LLR-604.1 | models.py shall provide plan_move(…) … computing moved (…), shift (days per task), new_conflicts (overlaps added or worsened, as (waiter, predecessor, ADDED days) …) and project_over (days past the project's own due, before and after); … The overlap measure is the shipped link_overlap applied to the planned dates — ONE measure, the same one the screen paints (D-633); … | models.py shall provide plan_move(…) … computing moved (…), shift (working days per task), new_conflicts (overlaps added or worsened, as (waiter, predecessor, ADDED days) …) and project_over (working days past the project's own due, before and after); … The push amount is measured in working days, while the overlap measure the screen paints (the shipped link_overlap applied to the planned dates, D-633) and the plan conflicts stay in calendar days; … | R-E1-6 / HLR-5123 — the shift and project_over counts are working days; on-screen overlap and plan conflicts stay calendar days |
| HLR-209 | While the gantt's scale is at most one day per cell, the system shall paint the background of every field cell whose days are all Saturday or Sunday in WEEKEND_BG on the day row and on every body row; WEEKEND_BG shall quantise to a 256-colour index different from the screen background's. | While the gantt's scale is at most one day per cell, the system shall paint the background of every field cell whose days are all non-working days of the board (weekends and holidays) in WEEKEND_BG on the day row and on every body row; WEEKEND_BG shall quantise to a 256-colour index different from the screen background's. | HLR-5134 — the gantt shades every non-working day of the board, weekends and holidays |
| LLR-209.1 | WEEKEND_BG (NEW, = HEX["weekend"], #1a1d22, a declared palette key) and GanttAxis.weekends() (NEW) shall give the field cells whose days are all Saturday or Sunday when ax.k ≤ 1 (empty otherwise); … | WEEKEND_BG (NEW, = HEX["weekend"], #1a1d22, a declared palette key) and GanttAxis.weekends() (NEW) shall give the field cells whose days are all non-working days of the board when ax.k ≤ 1 (empty otherwise); … | HLR-5134 — the weekend shading now covers every non-working day of the board |

## Listed but not amended

- LLR-009.1 (the `+`/`-` keys move the due one day) — no such row exists in the canon
  (the `+/-` bump is referenced inside HLR-604 and LLR-604.2 only; there is no row whose
  statement pins the one-day bump unit). The working-day bump is folded as the new
  HLR-5122 / LLR-5122.1–.4.
- LLR-5012.2 and LLR-5012.5 — checked and left unchanged: LLR-5012.2 pins the date form
  `ends <Mon> <D>` (no unit), and LLR-5012.5 pins the gap words `· no due` (no unit).
  Neither states the `d`-unit gap words the working-day change touches.

## trace_check output

```
trace_check: 4 US, 80 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Conductor's corrections (Opus 5.5)

- LLR-5126.1 and LLR-5126.2 (incB3's notice text and stored setting) were folded `active` in
  the draft. incB4 replaced both in the same batch (HLR-5135), so their status is now
  `superseded by LLR-5135.1` and `superseded by LLR-5135.2`.
- The draft's judgment calls were checked and accepted:
  - LLR-009.1 is not a canon row.
  - LLR-5012.2 and LLR-5012.5 carry no `d` unit.
  - LLR-5013.2 pins `▲<N>d over`.
  - HLR-2604 / LLR-2604.2's `+{over}d past ◆` names a code site, not the move-message
    rule.
- trace_check with `--canon`, after the corrections:

```
trace_check: 4 US, 80 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```
