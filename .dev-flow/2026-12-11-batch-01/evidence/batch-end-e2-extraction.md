# Batch-end E2 extraction — batch 2026-12-11-batch-01

Run on a throwaway clone of `feat/ux-a-batch3-calendar` at `f127d2c`. The six prototype graphs were
layered in increment order: incC1 G1, G2; incC2; incC3 G1, G2, G3.

Tools: `codewire_marks.py --layered` (58 marks written; 6 nodes replaced by a later graph, as
designed: incC2 changes incC1's Setup nodes, and incC3 changes `project_calendar`), then
`codewire_extract.py --layered --path taskboard`:
`marks=58 graph_nodes=60 calls=214 findings=54 parse_failures=0`.
The full list is `batch-end-e2-diff-report.md`.

## Rulings on the list

- **R-BE-1 — two nodes without a mark, accepted.** `COUNTRY_NAMES` is a constant and `_PresentGeo`
  is a `NamedTuple` class; the marker marks only functions, a tool limit, as R-BE-1 of batch 2.
  - `COUNTRY_NAMES` is covered by TC-5507 and TC-5510.
  - `_PresentGeo.board` is covered by the present-view tests (TC-1601, TC-1608) and TC-557x.
- **R-BE-2 — parameters made optional at E4/E5, accepted.** The graphs kept the E2 signatures, and
  the code follows the later rulings, each recorded with its reason:
  - `board=None` on `_due_fact` and `gantt_due_chip`, and `task=None, project_id=None` on
    `counter_days`, `gantt_due_chip` and `_present_due` (R-E4-2, R-E3-6);
  - `ProjectModal(board_hint=None)` (incC3 E4 deviation; `test_modal_keys`);
  - `_on_setup_date_added(value, group=None)` (incC1 E4 integration ruling);
  - `calendar_setting(..., counters=None)` (I-C1-3, added by incC2).
- **R-BE-3 — pre-existing signatures, accepted.** These parameters predate the batch, and the
  batch did not annotate them (surgical changes):
  - `render_setup`'s `team_state` and unannotated `board`;
  - `card_cell`'s six display parameters;
  - `_gantt_frame`'s and `_rail_cells`' unannotated parameters and return;
  - `ProjectModal`'s `project` (the graph wrote `project?`);
  - the `Select.Changed` handler's `event`.
- **R-BE-4 — tuple notation, accepted.** The graphs name tuple elements
  (`tuple[str text, str tone]`) and the code annotates `tuple[str, str]`. The types are the same.

No behaviour drift: every finding is a signature or notation difference already ruled.
