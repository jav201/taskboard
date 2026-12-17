# E3 corrections — incS2 — review findings applied (batch 2026-12-17-batch-02)

Source: `.dev-flow/2026-12-17-batch-02/00-e3-rulings.md` (R-E3-1, R-E3-2, R-E3-3) and
`incS2/e3-review.md`. Edits are in `incS2/01-requirements.md`,
`incS2/graph-proto-S2.cw.md` and `incS2/examples/` (`compute_examples.py` updated and re-run
with a throwaway `HOME`); the baseline graph was unchanged (no finding was about it).

E3-S2-1 (MAJOR, applied) → strip nodes/edges rewritten from `StripLine.*` to extend incS1's `WhenStrip`/`WhenStripInput` (`WhenStrip`, `WhenStrip.add_bindings`, `WhenStrip.add_hint`, `WhenStrip.action_close`, `WhenStrip.on_resize`, `WhenStripInput`, `WhenStrip.show_refusal`), entity `[Data: WhenStrip.line]`; Definitions *The add strip* / *The line* / scope Not in, §7 row 6.
E3-S2-2 (BLOCKER, applied) → cleaning lives in incS1's `WhenStripInput` on typed text, bracketed paste (`events.Paste`) and `ctrl+v` (no incS2 override); HLR-5668, Definitions, §6 paste row/bullets, §7 row 6; LLR-5668.2 threshold adds the `ctrl+v` monkeypatched-clipboard multi-line arm (4/4) and AT-5668/§5; graph `WhenStripInput` and `[Data: WhenStrip.line]`; examples reuse `hostile.crlf`.
E3-S2-3 (MAJOR, applied) → `_commit_add_strip` and `action_undo` call incS1's one `_outcome(text, undo=...)` seat only (text without ` · u undo`, markup off inside `_outcome`); LLR-5664.4, LLR-5667.2, Definitions *Outcome/Undo text*, scope Not in, §7 rows 8 and 10; graph `TaskboardApp._outcome` added with edges from `_commit_add_strip` and `action_undo`; examples `cases[...].outcome`, `markup.case.outcome`.
E3-S2-4 (MAJOR, applied) → added `TaskboardApp._on_add_changed` and `WhenStrip.show_refusal`; initial `empty_echo` painted on open, `Echo.text` painted as markup-inert `Text` cut to strip width, refusal cleared on change/close; LLR-5661.1, LLR-5663.4, LLR-5665.1, AT-5661/AT-5663, §7 rows 6 and 14; graph nodes/edges and entities `[Data: WhenStrip.echo]`, `[Data: WhenStrip.refusal]`; examples `markup.case.echo`.
E3-S2-5 (MAJOR, applied) → new LLR-5663.5 and TC-6176 for the add echo one-row width cut at 196/194/118/80 with `…` (long title, CJK, long project); HLR-5663 statement, AT-5663, §7 rows 6/14; graph `WhenStrip.on_resize`, `TaskboardApp._on_add_changed`; examples `echo_cut.widths`, `echo_cut.cases.{long_title,cjk,long_project}.{text,cell_width,cuts,cut_widths}`.
E3-S2-6 (MAJOR, applied) → LLR-5667.2 looks up `board.task_by_id(id)`, skips a missing id with no write/notice (`continue`) and still says `Nothing to undo.` on an empty stack; threshold stale arm (3/3), NC, AT-5667, §7 row 10; graph `TaskboardApp.action_undo` node/example and `[Data: TaskboardApp._undo_stack]`.
E3-S2-7 (MINOR, applied on incS2 side) → incS2 fires the strip-added undo confirmation through `_outcome(..., undo=False)` in LLR-5667.2, Definitions *Undo text*, §7 row 10, graph `TaskboardApp._outcome` / `action_undo`; incS3's LLR-5678.1/action_undo slice alignment is in Addenda for E4.
E3-S2-8 (MAJOR, applied) → LLR-5669.4 threshold/NC, AT-5669 and graph `KEYMAP` now assert the shipped post-incS1 bar: bare `a` key in both layers at 118 and `a Add` at 196/194 primary; `KEYMAP` unchanged; examples `key_bar` (computed on the post-incS1 tree per R-E3-3; `key_bar.views.{swimlanes,kanban}.{196,194,118}.{primary|more}.{plain,a_key,a_add}`).
E3-S2-9 (MAJOR, applied) → §Tests this changes moves `tests/test_marks_manager.py:415` from unaffected to Other base-tree sites (`a`, `tab`); `:433` stays unaffected.
E3-S2-10 (MINOR, not applied) → listed in Addenda for E4 (sibling incS1 graph/requirements text).
E3-S2-11 (MINOR, applied) → LLR-5669.1 states every `SEAT_ACTIONS` action including `cursor`/`hmove` is released while any strip is open and adds the `down`/`j`/`h` threshold arm; graph `TaskboardApp.check_action` and `WhenStrip.add_bindings` examples; §7 row 11.
E3-S2-12 (MINOR, applied) → LLR-5669.1 threshold adds the direct `check_action("add_task", ()) is False` assertion and the NC now drops that release so TC-6172 can go RED; §6 notes `Input.check_consume_key`; AT-5669 and graph `TaskboardApp.check_action`.
E3-S2-13 (MINOR, applied) → AT-5669 and §6 record the reproducible ESC method (`_sequence_to_key_events("\x1b")` → `escape`, or feed `\x1b` alone and advance/await `ESCAPE_DELAY`) and separate `a\t`, `\r` feeds; no synchronous `\x1b\r` feed.
E3-S2-14 (MINOR, applied) → LLR-5666.1 threshold arm count corrected `5/5` → `6/6`.
E3-S2-15 (MINOR, applied) → LLR-5661.4 uses the concrete 78-cell 80×24 content width with `examples.json` `key_hint_80` / `key_hint_width_80`; graph `WhenStrip.add_hint`; examples `key_hint_80`, `key_hint_width_80`.
E3-S2-16 (MINOR, applied) → HLR-5665, HLR-5667, HLR-5668, HLR-5669 reworded to one `shall` each (compound predicate); HLR-5662 also reworded to one `shall`.
E3-S2-17 (MINOR, not applied) → listed in Addenda for E4 (impl change in `TaskModal.compose`).

## Addenda for E4

- E3-S2-10 (incS1): incS1's proto `clean_line` still takes only the first line and removes tab, and incS1's requirements/slice table still name `clean_text`/`STRIP_MAX`; apply R-E2-1's promised correction (CR/LF/CRLF → one space, tab as whitespace, names `clean_line`/`STRIP_MAX_CHARS`) in incS1 before implementation so both increments share one `strip.clean_line`.
- E3-S2-17 (impl): `TaskModal.compose` should compute the project value once (`t.project_id if t else (initial_project or NONE_VALUE)`) and use it for `proj_value`, the `#f-project` Select and `_team_default_label`, so the `#f-team` Default label matches the prefilled landing project; add a threshold if that label is pinned.
- E3-S2-7 (incS3): incS3's LLR-5678.1 and `action_undo` slice still move only the four existing confirmations to `say_outcome(..., undo=False)`; include the strip-added `Undone — <title> left the board.` confirmation (incS2 now calls `_outcome(..., undo=False)`) or state explicitly in both increments that it remains a notice; update incS3 requirements/graph.
- R-E3-3 (incS3): incS3's key-bar snapshots (`keybar.primary`/`keybar.more` at 116) are currently computed from the batch-base KEYMAP; re-snapshot them on the post-incS1 tree as R-E3-3 requires.
- R-E3-2 (incS1): ensure incS1's `WhenStripInput` owns the typed/`events.Paste` (`_on_paste`)/`ctrl+v` (`action_paste`) cleaning via `clean_line`/`STRIP_MAX_CHARS`; incS2 relies on it and adds no paste override.

## Final lint

$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-02/incS2/graph-baseline-S2.cw.md
not read=0 nodes=5 entities=3 edges=4
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-02/incS2/graph-proto-S2.cw.md
not read=0 nodes=23 entities=6 edges=33

## New requirement count

9 HLR, 36 LLR, 9 AT, 36 TC (TC-6141..6176); 45 requirements (HLR + LLR), 14 slice units in
3 source files. New requirement: LLR-5663.5 (with TC-6176).
