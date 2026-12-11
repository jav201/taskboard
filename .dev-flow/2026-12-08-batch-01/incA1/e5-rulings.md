# E5 rulings — incA1 (performance floor)

Review: `e5-review.md` (MiniMax-M4, 1 MAJOR, 3 MINOR). Ruled by the integrator on 2026-12-10.

- Ruling R-E5-1 (R5-A1-1, MAJOR, accepted). AT-5005 compares `f(x)` with `f(x)`: the
  `tick != 0` guard already forces `tick=0`, so it cannot fail. The only render-path change
  incA1 makes is the two memos (`_strip`, `_pad_width`). AT-5005 is rewritten to compare,
  for every view, the frame rendered with the memos bypassed (`__wrapped__`) against the
  frame rendered with the memos warm (render twice, compare the second). A frozen
  `2050ec4` oracle is rejected: incA2 changes three of the frames on purpose and would
  re-baseline it at once. Base byte-identity across the batch rests on the pre-existing
  golden frames and the width-law suite (the reviewer's `_pad` +3 mutant reds
  `tests/test_cells.py` on its first test). Mark: AT-5005 `partial`, with that reason.
  Mutant control: a `_strip` memo keyed on `len(markup)` only must red the new AT-5005.
- Ruling R-E5-2 (R5-A1-2, MINOR, fixed in product). With no tick repaint, a board left
  open past midnight keeps yesterday's today rule, late chips and `ago` labels until the
  next key. The owner keeps the board open all day. New LLR-5003.4 (Event): when the tick
  fires and the calendar date differs from the date of the last board render, the system
  shall invoke the board renderer exactly once. LLR-5003.1 and LLR-5003.2 keep their
  zero-render threshold for ticks on the same date. Test first (RED on `e7b2b82`), then
  the `_tick` change. Cost: one render per day.
- Ruling R-E5-3 (R5-A1-3, MINOR, fixed). The `tests/test_markup_census.py` docstring is
  corrected now. `REQUIREMENTS.md:105` (LLR-401.1) is corrected in the batch-end canon
  fold, where `REQUIREMENTS.md` is edited.
- Ruling R-E5-4 (R5-A1-4, MINOR, fixed). AT-5003 is parametrized over the views its text
  names (gantt and lanes) plus the kanban it already sweeps.
