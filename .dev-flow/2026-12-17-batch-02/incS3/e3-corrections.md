# E3 corrections — incS3 (batch 2026-12-17-batch-02)

- **E3-S3-1 (BLOCKER)** — Added incS3 `TaskboardApp._outcome` graph node + slice unit 20, new `LLR-5672.5`/`TC-6216`, §1 scope bullet and amended-canon incS1 row; amended incS1 definitions/slice unit 14 (`_outcome(text, undo=True)` receives the message WITHOUT ` · u undo`, `undo` adds it; incS3 replaces its body with `say_outcome`), incS1 graph `_outcome`/outcome examples, and re-baselined `incS1/examples` `toasts.*`/`week.*` (`toasts.due_fri_118`, `toasts.start_fri_118`, `week.*.toast_118`) via `compute_examples.py`; added incS1 tests (`tests/test_strip.py`, `tests/test_keymap.py`) to the re-baseline list; graph edges `TaskboardApp._apply_cascade → TaskboardApp._outcome → TaskboardApp.say_outcome`; examples keys touched: incS1 `toasts.*`/`week.*`.
- **E3-S3-2 (MAJOR)** — Ladder budget is now the status-line outcome room (`screen - 11 = content - 9`) in `LLR-5677.1` (including the two-cell-band threshold/NC), amended canon `LLR-701.3`, §6 unit 17 and graph node `TaskboardApp._cascade_toast`; added `TC-6218`; examples keys added: `outcomes.cascade_band["118"]` and `["80"]` (`old_rung_cells`, `old_text_cells`, `outcome_room`, `old_cut_line`, `text`, `text_cells`, `line`, `line_cells`), computed by `compute_examples.py`.
- **E3-S3-3 (MAJOR)** — Pinned `format_outcome(..., width)` as the status-line content width (`screen - 2`: 194/192/116/78) in §6 unit 1 and graph node `ribbon.format_outcome` (clip to `width - 9` when undo, `width` otherwise); corrected TC-6198 graph example inputs from 185/183/107/69 to 194/192/116/78; examples `long.lines` values unchanged.
- **E3-S3-4 (MAJOR)** — Added the failed-switch rollback arm to `LLR-5673.2` (3/3) and `TC-6217`, amended canon `LLR-2202.1`, §6 unit 9 (`switch_board` remembers/restores the stored `(text, undo)`), graph node `TaskboardApp.switch_board` and edge `switch_board → StatusLine.show`.
- **E3-S3-5 (MAJOR)** — Re-baselined key-bar snapshots on the post-incS1 tree in §6/LLR-5671.5, `LLR-5679.1`, `AT-5671`, `AT-5679`, graph `TaskboardApp.compose`, and baseline graph `keymap.key_bar_plain`; recorded the merged-tree re-baseline in the amended table; updated `compute_examples.py` to model incS1's `d`/`w`/`W` rows and `delete`/`del` in memory; examples keys `keybar.tree` (`"post-incS1"`), `keybar.primary`, `keybar.more`, and new `bindings` (67 post-incS1 bindings).
- **E3-S3-6 (MAJOR)** — Added `tests/test_counters.py` (TC-5577, TC-5579) to the re-baseline list with `_toggle_toast` re-pointed at `#statusline` text, keeping `▲5wd`/`▲7d`.
- **E3-S3-7 (MINOR)** — not applied (design choice for quick-add `created` undo confirmation); see Addenda for E4.
- **E3-S3-8 (MINOR)** — not applied (StatusLine constructor/markup-census design change); see Addenda for E4.
- **E3-S3-9 (MINOR)** — not applied (`format_outcome` `width <= 0`/startup paint design change); see Addenda for E4.
- **E3-S3-10 (MINOR, text fix)** — Corrected `AT-5671` to list `196×30, 194×29, 118×30, 80×24` in that order with content widths `194/192/116/78`, and limited the key-bar equality to `118×30` (with `examples.json` `clock`/`keybar` on the post-incS1 tree).
- **E3-S3-11 (MINOR, text fix)** — Stated the `ribbon.datetime` freeze at 2026-12-11 12:34:56 (UTC 18:34:56) in §5, `LLR-5671.5`, `AT-5671` and graph `TaskboardApp.compose`; examples `clock.*` unchanged (script already freezes it).
- **E3-S3-12 (MINOR, text fix)** — Corrected the §1 site table to separate `nothing to remove — the selection waits on no task` (line 4241, `warning`, `Links`) from the two `information` refusals (`Nothing to undo.`, `m re-applies …`); corrected `LLR-5674.2` threshold and `AT-5674` wording to two information refusals plus the `Links` warning refusal.
- **E3-S3-13 (MINOR, text fix)** — Added computed examples `outcomes.milestone_set_moved` and `outcomes.milestone_set_late` in `compute_examples.py`/`examples.json`; cited them in `LLR-5677.3` (threshold 4/4), `AT-5677` and graph node `TaskboardApp.action_milestone_toggle`.
- **E3-S3-14 (MINOR)** — not applied (proto-graph entity addition); see Addenda for E4.

## Addenda for E4

- **E3-S3-7** — Decide the incS2 quick-add `created` undo confirmation: include that branch in incS3's `action_undo` slice with `say_outcome("Undone — <title> left the board.", undo=False)` and `LLR-5678.1`, or rule in `HLR-5674` that it stays a notice; record the choice in the graph.
- **E3-S3-8** — Remove `StatusLine`'s constructor `str text = ""` parameter (keep `id`/`classes`) or pass `Text("")`/`markup=False`; pin this in graph `StatusLine` and `LLR-5676.2` so the markup census covers the sink without an exemption.
- **E3-S3-9** — Define `format_outcome(..., width <= 0)` as a blank `Text` (no suffix); have `StatusLine` paint at `self.content_size.width or max(0, self.size.width - 2)`; add a TC for the start-up `Links migrated` outcome painted at the real width after resize (and pin in the graph/`LLR-5675`/`LLR-5671`).
- **E3-S3-14** — Add the amended `[Interface: statusbar]` entity to `graph-proto-S3.cw.md` (height 3; `#ribbon` row 0, `#statusline` row 1, `#keybar` row 2; background `#0b0f17`) so it supersedes the baseline's height-2 description.

Final lint lines:

    not read=0 nodes=17 entities=2 edges=16
    not read=0 nodes=21 entities=2 edges=37

New requirement count: **45** (9 HLR, 36 LLR, 9 AT; 38 TC TC-6181..6218).
