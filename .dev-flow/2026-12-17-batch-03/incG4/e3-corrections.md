# E3 corrections — incG4 (batch 2026-12-17-batch-03)

Applied per `00-e3-rulings.md` (R-E3-1 blanket; R-E3-4 pins E3-G4-1). incG4 reads neither
`Task.stage` nor `stage_sel`, so R-E3-2 and R-E3-3 need no change here. The snapshot's incG4
files were first reset to the committed copy, because a failed earlier run had left partial
edits. `examples/compute_examples.py` was edited and re-run with a throwaway HOME. Every new
value is read from `examples/examples.json`. New TC ids stay in incG4's share, TC-6460..6479.

## Findings

- **E3-G4-1 (BLOCKER) — the notice no longer writes.**
  - Requirements:
    - Definitions gain the *no-write read* `read_board_quiet` and its classification.
      `notice_lanes` builds the notice's lanes in `board_lanes` order.
    - LLR-5733.1 gets a statement, a threshold (a board nested 1,000 deep is
      `file unreadable` and no file appears, `*.corrupt` included) and an NC (`peek_board`
      writes the sidecar). New TC-6460.
    - The HLR-5733 NC, AT-5733 and the §1 "Not in" list (`boards.py` unchanged) follow.
    - §7 adds slice units 19 `read_board_quiet` and 20 `notice_lanes`, and unit 3 uses
      `notice_lanes`. The slice note says `boards.py`/`models.py` stay unchanged.
  - Proto graph: new nodes `read_board_quiet` and `notice_lanes`. `_notify_followups` changed.
    Edges `_notify_followups → notice_lanes → read_board_quiet ← [I/O: Board files]`; the I/O
    entity is corrected.
  - Baseline graph: new `peek_board` node, which states the shipped sidecar write.
    `board_lanes` and `[I/O: Board files]` are corrected.
  - Examples: `notice.readonly` is a probe on throwaway files. The quiet read leaves
    `new_files []`; the shipped `peek_board` writes `deep1000.json.corrupt`.
- **E3-G4-2 (BLOCKER) — every LOG block line is padded to the width.**
  - Requirements:
    - Definitions: entry rows and the LOG block are padded with `views._pad` to the frame or
      timeline width.
    - New **LLR-5735.6** (Ubiquitous): every LOG block line is exactly the width, with a
      threshold and an NC. New TC-6461.
    - LLR-5735.1's threshold says the rows are padded. AT-5735 covers LLR-5735.1–.6.
  - Graph: `present_entry_row`, `present_entries_block`, `render_present`, `_all_timeline` and
    `render_present_all` gain the padding, the LLR-5735.6 req and TC-6461 examples. The
    coverage list gains LLR-5735.6.
  - Examples: `entries.views.*.block` and `entries.view3.*.block` are recomputed as painted,
    padded lines. They gain `block_cells` and `every_line_is_width`, which is true at all four
    widths.
- **E3-G4-3 (MAJOR) — LLR-5731.2's threshold tests only the notice path.**
  - Until `enter`, `_notify_followups`/`notice_lanes` are not called and no Toast exists. The
    home's own `peek_board` card reads are shipped behaviour. The count goes from 2/2 to 3/3.
  - AT-5731 and the `_open_board` example in the proto graph follow.
- **E3-G4-4 (MAJOR) — the re-baseline list is completed.**
  - It now names `tests/test_present_narrow.py`. Its WORDINGS/THRESHOLDS are measured into
    `hints.narrow_rebaseline`. The script first reproduces the shipped THRESHOLDS literal from
    the shipped `_keys_hint` (`self_check_shipped_equals_test_literal` true).
  - It also names `tests/test_present_milestone_row.py` TC-4926 with
    `tests/milestone_row_present_base.json` (`bindings`, `keys_lines`).
  - The "untouched" sentence is narrowed to the frame and deck oracles.
  - Graph: the `_keys_hint` and `keymap.PRESENT_KEYS` funcs name these re-baselines, and
    `_keys_hint` gains a TC-1904 re-baseline example.
- **E3-G4-5 (MAJOR) — the key baseline is the merged siblings' tree.**
  - LLR-5739.1's statement and threshold, and AT-5739, compare `app_bindings()` and the key
    bar with the merged incG1–incG3 tree: incG2's `E` and incG3's `<`/`>` are theirs.
  - The §7 slice note records the cross-increment key baseline.
  - Graph: the `keymap.PRESENT_KEYS` AT-5739 example.
- **E3-G4-6 (MAJOR) — board text is painted through `views._literal`.**
  - LLR-5738.2 now uses `views._literal` after a plain clip, never bare `escape`, and also
    covers backslashes.
    - Threshold: `markup.row_painted_118`, and the `markup.backslash` row exact at 29 of 29
      widths.
    - NC: bare `escape` misprints at `escape_misprinted_widths`. New TC-6462.
  - The §1 scope line, the amended-canon HLR-401 row, AT-5738 and slice unit 11 follow.
  - Graph: the `present_entry_row` func and a TC-6462 example.
  - Examples: `markup.backslash` and `markup.row_painted_118*`.
- **E3-G4-7 (MAJOR) — `Roadblock` dates follow the amended I-G2-1: ISO strings.**
  - The conductor amended `interfaces.md` under R-E3-1 for E3-G2-7. `Roadblock.opened` and
    `last_note` are ISO date strings, and `next` is an ISO string or None, as `Stage.start`/
    `end` and `Entry.at` are.
  - The reviewer's first option (`date | None`) contradicts that newer pin. Its second option,
    accepting the value through `parse_iso`, is the one taken.
  - Definitions: *Roadblock entry* types its fields. *Entry tail* parses `next` with the
    shipped total `parse_iso` and formats it through `GRID_MONTHS`. An unparsable `next`
    draws only the owner and never raises.
  - LLR-5735.3: the statement and the threshold (10/10) cover `next=None` (` · @luis`),
    `next="2026-12-18"` (` · next Dec 18`) and an unparsable `next` (` · @luis`, nothing
    raised). The NC is treating `next` as a `date` (`AttributeError`) or printing the raw ISO
    text. TC-6463 is kept and retargeted. AT-5735 and slice unit 11 follow.
  - Graph: the `present_entry_tail` func and a TC-6463 example; the I-G2-1 entity is typed
    with ISO strings.
  - Examples: `Roadblock.opened`/`last_note: str` and `next: str | None`. The mirror's date
    parse is the total `models.parse_iso`. `entries.tails` gains `next_bad` and
    `nc_as_date_raises`. No other value changed.
- **E3-G4-8 (MINOR, applied with the graph) — the toggle repaints through `_paint()` and
  resets the scroll.**
  - LLR-5734.1's threshold adds the split-scroll reset (4/4). AT-5734 and slice unit 7 follow.
  - Graph: the edge `action_entries → _paint` replaces `→ _frame_text`. Unchanged
    `PresentScreen._paint` nodes are added to both graphs, with `_paint → _frame_text`. The
    entity sequence now ends at `_paint`.
- **E3-G4-9 (MINOR) — not applied.** Listed under Addenda.
- **E3-G4-10 (MINOR, text part applied) — a locked path is `file unreadable`.**
  - The E3-G4-1 reader classifies by attempting the read: `FileNotFoundError` is
    `file missing`, any other `OSError` is `file unreadable`.
  - LLR-5733.3's statement and threshold cover a mode-000 folder (`notice.readonly.
    locked_state`, `locked_path_exists_says` false). New TC-6465.
  - The baseline `board_lanes` example records the shipped misclassification.
  - The Windows CI check is listed under Addenda.
- **E3-G4-11 (MINOR, text fix) — the bad-board lines show only inside a notice.**
  - LLR-5733.2 and LLR-5733.3 are qualified "when the notice of HLR-5731 is shown". They stay
    Unwanted form.
  - The LLR-5733.2 threshold and NC cover only-bad boards with no silent roadblock: no Toast,
    nothing written (`notice.only_bad`). New TC-6464. AT-5732 follows.
- **E3-G4-12 (MINOR, text fix) — the counts match the clauses.**
  - LLR-5735.1's NC: "more than seven lines".
  - LLR-5735.3: 7 listed checks, now 10/10 with the E3-G4-7 and E3-G4-13 additions.
  - LLR-5737.4: 3/3.
- **E3-G4-13 (MINOR, text fix) — the token's style is tested.**
  - LLR-5735.3's threshold: the uncut `NO FOLLOW-UP · 2d` token is one span styled reverse
    `over`, and the 80-column cut row has no reverse span.
  - The *Entry tail* definition and the `present_entry_row` func say "only when uncut".
- **E3-G4-14 (MINOR, text fix) — the deep-list fixture has a stated depth.**
  - LLR-5738.5's fixture is a list nested 40 deep beside a valid entry (`notice.readonly`
    `deep40` keeps it). The 1,000-deep board is LLR-5733.1's unreadable board. AT-5733
    follows.

## Addenda for E4

- **E3-G4-9 — the small-height rule in view 3.**
  - At small heights or with many projects, `_all_fit`'s `+N more rows not shown` row
    replaces the last block line. The block is appended last, and `_all_layout` cannot fold
    below one row per project.
  - E4 must choose the rule and state it in LLR-5735.2 and the graph: either the block elides
    its own rows first, or the overflow row may cover the block tail. Add thresholds at, for
    example, 80×10 and 118×8 with two projects and a 7-line block.
  - Until then, LLR-5735.2's "never covers it" is proven only at 118×30.
- **E3-G4-10 — the Windows run.**
  - On Windows CI, check a locked or unready drive and an ACL-denied board for
    `file unreadable`.
  - The shipped `board_lanes` still says `file missing` for such a path in the agenda, the
    list and the lens. It is out of incG4's scope; record it beside R-E3-4's backlog note.
- **R-E3-4 — the backlog note for the owner.**
  - `peek_board` writes `<board>.corrupt` on a deep-nesting valid-JSON board for the agenda
    `A`, the list `N` and the lens (`notice.readonly.shipped_peek_board`).
  - It is pre-existing and protective, but it is a write. It is unchanged here and recorded
    for the batch end.

## Final lint

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-03/incG4/graph-baseline-G4.cw.md
not read=0 nodes=22 entities=2 edges=17
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-03/incG4/graph-proto-G4.cw.md
not read=0 nodes=26 entities=9 edges=45
```

## Counts

| item | before | after |
|---|---|---|
| requirements | 44 | 45 (9 HLR + 36 LLR) |
| new requirement | — | LLR-5735.6 |
| TCs | 39 | 45 (TC-6421..TC-6465) |
| slice units | 18 | 20 |
| source files | 4 | 4 |
