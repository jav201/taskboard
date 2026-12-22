# Batch-end E2 extraction — batch 2026-12-21-batch-01 (Batch 10)

**Verdict: 0 real behavioral drift (`marks=35`, `graph_nodes=37`, `calls=91`, `findings=92`, `parse_failures=0`).**

Raw tool output: `evidence/batch-end-e2-diff-report.md`.

## Method

- Executed in a throwaway git clone of `HEAD` (`b255247` + batch-end graph notation fix), deleted immediately after extraction.
- Layered all six Batch 10 graphs in increment order via `codewire_marks.py` and `codewire_extract.py --layered`:
  1. `inc10A/graph-baseline-10A.cw.md` → `inc10A/graph-10A.cw.md`
  2. `inc10B/graph-baseline-10B.cw.md` → `inc10B/graph-10B.cw.md`
  3. `inc10C/graph-baseline-10C.cw.md` → `inc10C/graph-10C.cw.md`
- **Record-only graph fix (`R-E2X-B10-0`):** `inc10B/graph-baseline-10B.cw.md` and `inc10B/graph-10B.cw.md` replaced space-containing `out: dict[str, tuple[...]]` with bare `out: dict` (4 lines total) so `codewire_extract.py:erase_dict_params` parses without `IndexError`. Both graphs re-linted cleanly (`not read=0`).

## Ruling on all 92 findings (`R-E2X-B10-1`)

| Finding kind | Count | Ruling |
|---|---:|---|
| Graph node without mark (no code yet) | 2 | **Expected (0 drift):** `taskboard/keymap.py:Key` is a frozen `@dataclass` (not a `def` marked by `codewire_marks.py`); `taskboard/views.py:_ctx_cal` was intentionally removed by `LLR-6015.3` (present only in `graph-baseline-10B.cw.md`). |
| Parameter in code, not an input in graph | 1 | **Pre-existing signature (0 drift):** `stage_gantt(..., line_map: dict \| None = None)` (`taskboard/views.py:5148`) was untouched by Batch 10; omitted from the abbreviated graph node signature. |
| Input type mismatch | 3 | **Notation / pre-existing (0 drift):** `LensBoard.__init__`'s `label` has tighter element types in code (`tuple[str, str] \| None` vs `Optional[tuple]`); `stage_gantt`'s `today` and `search_query` keep their pre-existing nullable annotations (`date \| None`, `str \| None`) untouched by Batch 10. |
| Parameter unannotated in code (cannot compare) | 52 | **Codebase convention (0 drift):** pre-existing and newly added helpers follow the surrounding unannotated parameter style across `history.py`, `app.py`, `lens.py`, `strip.py`, and `views.py`. |
| Default value mismatch | 1 | **Pre-existing signature (0 drift):** `stage_gantt`'s `search_query` defaults to `None` in code (pre-existing, untouched by Batch 10) vs shorthand `""` in the graph. |
| Output type mismatch | 28 | **Extractor notation artifact (0 drift):** 25 single-word `out: <Type>` lines parsed as an output name with `None` type against annotated code returns, plus 3 space-containing generic returns (`list[tuple[str, str]]`, `tuple[Text, dict]`) truncated at the space by `codewire_extract.py`. |
| Return unannotated in code (cannot compare) | 2 | **Codebase convention (0 drift):** `LensBoard.calendar_for` (`taskboard/lens.py:248`) and `_board_cal_for` (`taskboard/views.py:4355`) omit return annotations like adjacent helpers. |
| Info: nodes replaced by a later graph (`--layered`) | 1 | **Expected info:** 15 nodes updated from baseline to prototype graphs across `inc10A`, `inc10B`, and `inc10C`. |
| Info: graph names the bare container only (loose match) | 2 | **Expected info:** `intervals: dict` (`taskboard/views.py:6239`) and `parameters: tuple` (`taskboard/app.py:3191`). |
| **Total** | **92** | **0 real behavioral drift** |
