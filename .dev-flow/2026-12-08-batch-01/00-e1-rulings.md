# E1 rulings — batch 2026-12-08-batch-01 (conductor: Claude Opus 5.5)

Drafts: DeepSeek v4 Pro via Hermes (incA1 19 calls, incA2 26 calls, $0.39 together), on a read-only snapshot
at 88d4549. Each ruling below is applied in place in the increment's `01-requirements.md`.

## incA1 — performance floor
- **R-A1-1** Frozen tick value = 0 (`_RENDER_TICK = 0`); `refresh_view` is the only render site. Accepted.
- **R-A1-2** Memo bound `_STRIP_CACHE_MAX = 1024`, a named constant. Accepted.
- **R-A1-3** `_repaint_flow` is deleted (its only caller was `_tick`). Accepted.
- **R-A1-4** The tick is frozen at the app's call site; the renderers keep their `tick` parameter, so the
  renderer-level tests (`test_flow.py`, `test_tick_label.py`, `test_motion.py`) stay green. Accepted.
- **R-A1-5** `auto_links` and `ALLOW_SELECT` confirmed in Textual 8.2.8 (`Widget.auto_links: Reactive[bool]`,
  `Widget.ALLOW_SELECT`), checked on the pinned interpreter by the conductor.
- **R-A1-6 (visible consequence, recorded for the batch end).** With the tick no longer repainting the
  board, the lanes today-rule breath (`RULE_PHASES`) and the gantt progress pulse (`PULSE_PHASES`) stop
  moving; they rest on their tick-0 glyph. This retires an earlier visual ruling ("only the today rule moves,
  in its glyph, on a 4 s cycle"). PLAN-A named it as A1's risk and the owner approved the plan; it is shown
  to the owner at the batch end, and a cheap row-level animation can return later through the line API.

## incA2 — plan finish
- **R-A2-1 (placement).** The gantt project span-row CHIP column is unchanged (committed due, `no due`,
  `▲Nd` exactly as at base). The plan finish is drawn IN THE SPAN ROW'S FIELD, as on the approved variant A
  frames: the text `ends <Mon> <D>` plus its gap clause is right-aligned so its last cell is the cell just
  before the `┤` cap. If it does not fit between the field's first cell and the cap, or it would cover the
  today-rule cell, the gap clause is dropped; if `ends <Mon> <D>` still does not fit there, it is drawn
  left-aligned one cell after the cap when it fits before the field's end; otherwise no text (the cap
  stays). When the finish lies outside the drawn window, no cap is drawn and the text is placed against the
  field edge on the finish's side, before the shipped beyond-window mark, under the same shedding.
- **R-A2-2** No new `no due` text anywhere: a project with no plan finish draws no cap and no `ends` text on
  the gantt, and no `ends` fact on the kanban or chain-map bands.
- **R-A2-3** The toast's `ends <before> → <after>` segment is omitted when before == after (both dates
  equal, or both absent).
- **R-A2-4** No dashed overrun run. A plan finish past the committed due is told by the `┤` cap standing
  right of the `◆` and by the gap clause `▲<N>d over`. HLR-5013 keeps the cap and the `◆` only; the legend
  gains one entry (`┤`), drawn only when a cap is drawn.
- **R-A2-5** A task with a start and no due does not count toward the plan finish (latest DUE only).
- **R-A2-6** Gap words: ` · <N>d spare`, ` · ▲<N>d over`, ` · on the due`, ` · no due` when the project has
  no committed due (as on the approved frames); calendar days in this batch (`wd` arrives with batch 2). The
  date form is `<Mon> <D>` (e.g. `Jan 8`) everywhere: gantt field text, bands and toast.
- **R-A2-7** Bands ADD the fact `ends <Mon> <D> · <gap>`; they do not replace the shipped `project due …`
  fact. It is placed before that fact so it is the last to be shed by the existing right-to-left shedding.
