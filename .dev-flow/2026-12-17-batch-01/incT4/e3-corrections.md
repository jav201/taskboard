# E3 corrections — incT4 (batch 2026-12-17-batch-01)

Applied the E3 review of incT4 and ruling R-E3-3 to `01-requirements.md`,
`graph-baseline-T4.cw.md`, `graph-proto-T4.cw.md` and `examples/` (targeted edits; no
`taskboard/` or `tests/` change). `compute_examples.py` was re-run with a throwaway `HOME`;
`examples.json` regenerated. New requirement count: **45** (9 HLR + 36 LLR; 9 AT, 36 TC).

## Findings applied

- **E3-T4-1 (MAJOR) → applied.** `compute_examples.py` `compose_lens` now copies foreign
  projects/tasks with `<entry>:<id>` ids and remaps `project_id`/`depends_on` per I-T3-1;
  `present_project_id_foreign` is `com:c-acme`, `present_headers.foreign_gantt` is computed
  from `com:c-acme`/`com:t-renov`, and `deck.sha256_view3` is
  `9ebc9cd5ce3fc06903ae42a290dd11a38230eed5a988bcd0df452c85d2b1f3ec`. Requirements:
  LLR-5635.2, AT-5635, §7 row 10 (returned-lane-id + `project.id`, `com:com:c-acme`,
  matching `report_html.extract`). Graph: `present_deck_boards`,
  `PresentScreen.action_export`, `_all_head_row`; baseline `PresentScreen.action_export`.
  Examples keys: `present_headers.present_project_id_foreign`,
  `present_headers.foreign_gantt`, `deck.sha256_view3`, `origin_probe`.
- **E3-T4-2 (MAJOR) → applied.** Requirements: LLR-5638.4 (rendered band cases and
  `chip-violet`), LLR-5631.1, §7 rows 6 and 12, §8 HLR-303. Graph: `_band_facts`,
  `[Data: views.HEX]` and its edges. Examples keys: `unknown_colour_band.not_a_colour`,
  `unknown_colour_band.hostile_colour` (`tone` `chip-violet`, `chip_style`
  `bold #0d1117 on #a78bfa`), plus `board_hex_unknown`/`_fallback`.
- **E3-T4-3 (MAJOR) → applied (option a).** Requirements: HLR-5631, LLR-5631.6 (matrix),
  LLR-5631.7 (lanes project labels), LLR-5631.8 (priority/horizon cards), AT-5631,
  TC-6064–TC-6066, §1 Scope/Definitions, §7 rows 13–18, §8 HLR-303. Graph nodes:
  `_origin_mark`, `_kanban_matrix`, `_kanban_lanes`, `_kanban_grouped`, `_kanban_cell`,
  `kanban_card`, `card_cell` plus edges/coverage; baseline nodes added for the same existing
  functions. Examples keys: `kanban_modes.matrix[196/194/118/80]`,
  `kanban_modes.lanes[196/194/118/80]`, `kanban_modes.priority` and
  `kanban_modes.horizon` (`<w>` and `<w>-lanes`, `marked_cards`, `sample`, `all_marked`).
- **E3-T4-4 (MAJOR) → applied.** Requirements: HLR-5638, LLR-5638.1, LLR-5638.3, AT-5638,
  §1 Scope/Definitions, §7 rows 1, 2, 6, 11, §8 HLR-2203/HLR-303. Graph nodes:
  `_board_name` (new), `board_chip`, `board_chip_text`, `_band_facts`; baseline
  `board_chip`/`board_chip_text`. Examples keys: `whitespace_board_name.short` and `.long`
  (`raw`, `flat`, `fitted`, `band`, `head`, `non_lens_head`, `chip_markup`, `chip_plain`,
  `chip_text_plain`, `band_one_line`, `head_one_line`, `non_lens_head_one_line`,
  `chip_one_line`).
- **E3-T4-5 (MINOR, text fix) → applied.** Requirements: HLR-5634, LLR-5634.2, §1 Scope,
  AT-5634 (kanban and gantt head rows only; setup/other views removed, view-switch NC);
  §8 HLR-2203. Examples keys: `head.acme.gantt_head_196/118/80`,
  `head.every.gantt_head_196/118/80`. Graph: `board_chip`/`board_chip_text` requirements
  unchanged in scope.
- **E3-T4-6 (MINOR, text fix) → applied.** Requirements: §1 Definitions
  *Examples and right-stripping*, LLR-5631.1/LLR-5638.1 and AT-5631 wording; 20-column
  fallback unchanged. Examples: no new keys (stored lines stay `.rstrip()`ed).
- **E3-T4-7 (MINOR, text fix) → applied.** Requirements: §1 Definitions *Lens chip* and §7
  row 12 (`HEX` values `#0d1117 on <hex>`, no `bold`; callers add `b`/`bold`). Graph:
  `[Data: views.HEX]`, `board_chip`, `board_chip_text`, `_band_facts`. Examples:
  `tag_chip_colour` unchanged (`#0d1117 on #2dd4bf`).
- **E3-T4-9 (MINOR, text fix) → applied in part.** Requirements: LLR-5636.1 lane order is
  first appearance in `present_order(lens)`; §7 row 9; graph `present_deck_boards`. Remaining
  fixture/threshold work is under Addenda for E4.
- **E3-T4-10 (MINOR, text fix) → applied.** Requirements: HLR-5639 statement (printable
  `UnicodeChar`s by name; `tab` `\t`; `shift+tab` console event/CSI Z with digits fallback),
  §5 evidence bullets and table citations (`keymap.py:242-246`, `:243`, `:259`;
  `textual/app.py:4005-4008` is `_normalize_keymap`, normalization at
  `textual/binding.py:155-156`). Examples keys unchanged (`keys.*`).
- **R-E3-3 → applied (added requirement).** New **LLR-5639.4** under HLR-5639 (and AT-5639,
  §7 row 19, §8 HLR-2606/LLR-2606.3, §9 counts): `views.render_marks` head is
  `% Milestone classes`, never `#`; old id named: moved from incT3 (E3-T3-6), amends the
  head text of canon LLR-2606.3. Graph node: `render_marks`; baseline `render_marks` shows
  today's `#`. Examples keys: `marks_head[196/118/80]`.

## Addenda for E4

- **E3-T4-8 (MINOR, deferred).** Presentation curation on a lens: gate `space`, `a`,
  `shift+↑↓`/`K`/`J` reorder on `origin(lens, item).own` (refuse/lens notice on foreign
  rows, skip `save()` when only copies changed, renumber only own projects from relative
  lens order); add requirement/AT/NC and a PresentScreen curation graph node. Not a text-only
  requirement fix.
- **E3-T4-9 (MINOR, remainder).** Add a fixture with non-null `present_rank` and a
  lane/overview order threshold plus NC for `present_order(lens)` lane ordering.
- **E3-T4-11 (MINOR, deferred; graph alignment partly adopted).** Make incT3's
  `origin(lens_board, item)` total on any plain `Board` (`getattr(lens, "origins", {})`) and
  add its plain-Board test in incT3; add missing graph nodes/edges for `_band_rule`,
  `_hint`, `origin`/I-T3-1; drop the LLR-5639.1/.2 req tags from `_all_head_row`. This pass
  already applied the `lens_board` parameter naming, the `g.project is not None` guard in
  `_gantt_group_label`, and the `views.HEX` incoming edges while applying E3-T4-1/2/3/7.

## Final lint

$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-01/incT4/graph-baseline-T4.cw.md
not read=0 nodes=16 entities=2 edges=10
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-01/incT4/graph-proto-T4.cw.md
not read=0 nodes=18 entities=2 edges=20

New requirement count: 45 (9 HLR, 36 LLR; 9 AT, 36 TC).
