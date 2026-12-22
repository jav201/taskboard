# Batch-end E2 extraction — batch 2026-12-22-batch-01 (Batch 11)

**Verdict: 0 real behavioral drift (`marks=57`, `graph_nodes=60`, `calls=100`, `findings=57`, `parse_failures=0`).**

Raw tool output: `evidence/batch-end-e2-diff-report.md`.

## Method

- Executed in a throwaway git clone of `HEAD` (`642f1a1`), deleted immediately after extraction.
- Layered all eight Batch 11 graphs in increment order via `codewire_marks.py --layered` and
  `codewire_extract.py --layered`:
  1. `inc11A/graph-baseline-11A.cw.md` → `inc11A/graph-11A.cw.md`
  2. `inc11B/graph-baseline-11B.cw.md` → `inc11B/graph-11B.cw.md`
  3. `inc11C/graph-baseline-11C.cw.md` → `inc11C/graph-11C.cw.md`
  4. `inc11D/graph-baseline-11D.cw.md` → `inc11D/graph-11D.cw.md`

## Ruling on all 57 findings (`R-E2X-B11-1`)

| Finding kind | Count | Ruling |
|---|---:|---|
| Graph node without mark (no code yet) | 3 | **Expected (0 drift):** `ProjectInfoDrawer`, `ProjectInfoEditModal`, and `MigrateInfoModal` in `taskboard/project_info_view.py` are Textual widget/modal `class` definitions (not `def`s marked by `codewire_marks.py`). |
| Parameter in code, not an input in graph | 2 | **Pre-existing signature (0 drift):** `src_team` and `dst_team` on `boards._refusal` (`taskboard/boards.py:704`) were pre-existing and untouched by Batch 11. |
| Input type mismatch | 1 | **Qualified alias (0 drift):** `TaskboardApp.on_resize` (`taskboard/app.py:3885`) annotates `events.Resize` vs bare `Resize` in the graph. |
| Parameter unannotated in code (cannot compare) | 15 | **Codebase convention (0 drift):** pre-existing and adjacent unannotated parameters across `models.py`, `boards.py`, `views.py`, `app.py`, and `report_html.py`. |
| Output type mismatch | 29 | **Extractor notation artifact (0 drift):** single-word `out: <Type>` lines parsed as an output name with `None` type against annotated Python returns. |
| Return unannotated in code (cannot compare) | 2 | **Codebase convention (0 drift):** `SeatCommands._textual` (`taskboard/app.py:3015`, pre-existing) and `TaskboardApp.get_system_commands` (`taskboard/app.py:4519`, generator). |
| Info: nodes replaced by a later graph (`--layered`) | 1 | **Expected info:** 21 nodes updated cleanly from baseline to prototype graphs across `inc11A`–`inc11D`. |
| Info: graph names the bare container only (loose match) | 4 | **Expected info:** `names: tuple`, `urls: list`, and `budget: list` matched loosely against `tuple[str, str]`, `list[str]`, and `list[int]`. |
| **Total** | **57** | **0 real behavioral drift** |
