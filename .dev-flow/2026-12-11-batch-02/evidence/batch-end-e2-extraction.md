# Batch-end E2 extraction — batch 2026-12-11-batch-02

This ran on a throwaway clone (`git clone --no-hardlinks`) of `feat/ux-a-batch4-pad` at `b659e30`.
The nine prototype graphs were layered in increment order: incD1 G1, G2, G3; incD2 G1, G2, G3;
incD3; incD4; incD5.

Tools:
- `codewire_marks.py --layered` wrote 67 marks. 13 nodes were replaced by a later graph, as
  designed: incD2–incD4 change incD1's and each other's capture nodes (`rail_rows`,
  `capture_head`, `CaptureView._paint`, `CaptureView._key`, `hit_text`, `RailNote`, the store's
  `_entry`/`_shape`/`entry_for`/`_dump_open`/`_dump_other`/`append_note`/`_unchanged`).
- `codewire_extract.py --layered --path taskboard` gave
  `marks=67 graph_nodes=76 calls=79 findings=52 parse_failures=0`.

The full list is `batch-end-e2-diff-report.md`.

## Rulings on the list

- **R-BE-1 — nine nodes without a mark, accepted.**
  - **Five are not functions:** `DUMPED` and `DATE_EXAMPLES` are constants, `RailNote` and `Doc`
    are `NamedTuple` classes, and `CaptureView.BINDINGS` is a class attribute. The marker marks
    only functions, a tool limit as in the earlier batches. They are covered by TC-5727/TC-5733
    (`DUMPED`), the incD5 echo TCs (`DATE_EXAMPLES`), the rail TCs of incD1–incD4 (`RailNote`),
    TC-4583/TC-4489 (`Doc`) and AT-5521/AT-5531 (`BINDINGS`).
  - **Four are a container error in incD1 G3's graph:** it named `TaskboardApp._paint`,
    `.action_paste_text`, `.action_copy_text` and `.action_image`. The code holds them as
    `CaptureView._paint`, `CaptureView.action_paste_text` (app.py:1963),
    `InkArea.action_copy_text` (modals.py:358) and `CaptureView.action_image` (app.py:2530).
    - Three are marked UNCHANGED in the graph, named only for the requirements they carry.
    - `CaptureView._paint` is matched through the later graphs that replace it.
    - No behaviour is missing: TC-5706/5708/5711/5713 and TC-5722/5723 run on those members.
- **R-BE-2 — pre-existing signatures, accepted.** These predate the batch:
  - `stash_clipboard_text(text: str | None)` (on main at `c58f5bc`; the graph wrote `str`);
  - `_read_dates` returning `None` on a refusal (batch 2, LLR-5112.1; the graph wrote the tuple);
  - the capture module's unannotated parameters (`rail_rows`, `hit_text`, `dump_part`, `_append`'s
    `part/quiet/rebuild/target/hit`). The new `recent_rows` and `pad_highlights` follow that
    module convention (rule 11, conformance).
- **R-BE-3 — notation, accepted.** These name the same type:
  - named tuple elements in the graph against `tuple[...]` in the code (`head_counts`,
    `wait_target`, `_text_readers/_text_writers`);
  - `DescendantFocus` against `events.DescendantFocus`;
  - descriptive text in the graph's `out` (`Corpus corpus — …`, `UndoOutcome outcome (…)`);
  - `object` against `AppendOutcome`;
  - constructor nodes `None` against their class;
  - `Optional[dict]` against `dict[str, Style] | None`.

No behaviour drift: every finding is a notation difference, a container name or a signature that
predates the batch.
- **R-BE-5 — a corrective pass, not an extraction finding:** see `batch-end-fixes.md` (LLR-5505.5).
