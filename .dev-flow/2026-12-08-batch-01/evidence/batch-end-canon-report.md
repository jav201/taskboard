# Canon fold report — 2026-12-08-batch-01 (dev-flow batch end)

Folded the batch into REQUIREMENTS.md. Only REQUIREMENTS.md was edited; REQUIREMENTS.orig.md is the pristine copy.

## Amended existing rows (7)

| Id | Old clause | New clause | Justification |
|---|---|---|---|
| LLR-401.1 | "the seven sites the census declares … and the two board repaints TaskboardApp._repaint_flow / refresh_view" | "the six sites the census declares … and the one board repaint refresh_view" | R-E5-3: _repaint_flow was deleted (its only caller was the tick); refresh_view is now the sole board render site. |
| LLR-101.7 | "the flow packet (▬, bright) crossing an in-progress task's reach one cell per tick, and the progress dot breathing (PULSE_PHASES)" | unchanged statement; status notes the motion clause is superseded — the packet and dot rest on their tick-0 glyph | R-A1-6 / HLR-5003 / HLR-5004: the 1 s tick no longer repaints the board, so the two shipped motions freeze. |
| LLR-303.1 | "· at risk (over), · project + Nd late (over) / due today (soon) / due +Nd …" | "· at risk (over), · ends ‹Mon D› · ‹gap› (spare / ▲over / on the due / no due), · project + Nd late (over) / due today (soon) / due +Nd …" | R-A2-7 / LLR-5014.1: the kanban band rule gains the plan-finish fact before the project due fact. |
| LLR-604.2 | "… · project +Nd past ◆ …; then · u undo · m change for this move" | "… · project +Nd past ◆ …; then ends ‹before› → ‹after› when the project's plan finish changed (omitted when unchanged or for the Inbox); then · u undo · m change for this move" | R-A2-3 / LLR-5015.2: the move toast gains the plan-finish segment before the u/m keys. |
| HLR-801 | band head "─▌‹project› ‹n› linked · ‹m› open not linked ──── ○stay ●push ○together ─"; "an 80 head sheds its trailing · N open not linked …" | band head "─▌‹project› ends ‹Mon D› · ‹gap› · ‹n› linked · ‹m› open not linked ──── ○stay ●push ○together ─"; "the ends fact leads the head and sheds · N open not linked at 118 (Mobile App, Data Warehouse) and at 80 (Website Redesign, API Platform); at 80 Retail RAG keeps only its ends fact" | R-E5-8 / R-E4-6 / LLR-5014.2: the chain-map band head begins with the plan-finish fact and sheds N open not linked at 118 and 80. |
| LLR-801.1 | band head "(─▌…── ○stay ●push ○together ─" | band head "(─▌ ends ‹Mon D› · ‹gap› …── ○stay ●push ○together ─" | R-E5-8 / R-E4-6 / LLR-5014.2: same band-head change recorded at the renderer requirement. |
| LLR-102.5 | "the span, progress dot, committed ◆, today, week guide, …" | "the span, progress dot, committed ◆, the plan finish ┤, today, week guide, …" | LLR-5016.1: the gantt legend gains the plan-finish ┤ entry, drawn only when a cap is drawn. |

## Appended rows

60 rows appended (each on one line, after LLR-4654.1), owning batch 2026-12-08-batch-01:
- incA1: 8 HLR (HLR-5001..5008) + 14 LLR (LLR-5001.1..5008.2) = 22, all active.
- incA2: 6 HLR (HLR-5011..5016) + 32 LLR (LLR-5011.1..5016.4) = 38, of which LLR-5016.2 is withdrawn and the rest active.

## Rows considered and left unchanged

- LLR-301.2 — "linked to its first valid URL" is explicit [link=url] markup (views.py:323), not auto_links; setting auto_links=False does not touch it. No canon row requires link hover highlight or text selection on the board, so HLR-5005/5006 amend nothing.
- HLR-203 / LLR-203.1 — the flow packet "in mut" is a tone, not a per-tick animation; unaffected by the freeze.
- HLR-101 / LLR-101.3 / LLR-101.4 / LLR-101.11 — the gantt project span row: the ends text and ┤ cap are a pure addition fully specified by the new LLR-5012.x/5013.x; these rows pin the span row's existence, clipping and chip, none of which change.
- LLR-4606.1 (and HLR-4606.1) — pins milestones on their own row in the link frame; incA2 changes only the link frame's project span rows (┤ cap + ends field, R-E5-6), not milestone rows.
- LLR-502.3 — GanttLinkMode's "one new EXEMPT entry" is the link-mode overlay frame repaint, not _repaint_flow; unaffected by R-E5-3.
- HLR-603 / LLR-603.2 — the kanban band milestone segment: the ends fact takes room from it (R-E3-8) but does not change the segment's pinned text; the "carries a ◆" flag stays true on fixture F at 118.
- LLR-602.3 / LLR-4603.10 — the milestone legend entries (◆ milestone, ◆✓ reached): the new ┤ is not a milestone mark, so these rows are untouched.
- HLR-604 / LLR-604.3 — the move toast generally / the editor cascade toast: HLR-604 pins no exact text; LLR-604.3 pins when-to-toast, and the ends segment is covered by the LLR-604.2 amendment.
- LLR-1001.1 — the presentation's "flowing ▬ pulse": render_present takes no tick, so it is not a board per-tick animation and is not frozen by R-A1-6.
