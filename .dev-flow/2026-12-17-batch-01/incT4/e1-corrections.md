# E1 corrections — incT4 (batch 2026-12-17-batch-01)

Applied `00-e1-rulings.md` to `01-requirements.md` and its `examples/` (targeted edits; ids and
counts unchanged: 9 HLR, 32 LLR, 9 AT, 32 TC, 41 requirements). `compute_examples.py` was re-run
with a temp `HOME`; `examples.json` regenerated.

## R-E1-7 (Pinned) — the lens label tuple is exact

- **`01-requirements.md` §1 Definitions, *Lens*:** the label is now stated as the exact tuple
  `("<word> · <B> boards · <P> projects", "lens")`, `<word>` = `# <tag>` or `every board`
  (for `* every board`); the second element is the fixed marker `"lens"`, never a board colour
  (never reaches `board_hex`/`HEX`); `board_chip`/`board_chip_text` key on `label[1] == "lens"`
  and split the first element on the first ` · `. (LLR-5634.1)
- **`01-requirements.md` LLR-5634.1:** statement now names the exact `Board.label` tuple, the
  tag word drawn whole within incT1's 24-character bound (not cut to 24 cells), and that `"lens"`
  never enters the board-colour lookup; threshold adds `lens_label_tuple.acme`,
  `lens_label_tuple.every` and `marker_is_board_colour` false (9/9). (LLR-5634.1)
- **`examples/compute_examples.py` / `examples.json`:** added `lens_label_tuple` (both tuple
  values and `marker_is_board_colour` false), asserted from the composed lenses. (LLR-5634.1)
- **`01-requirements.md` §10:** draft Q1 deleted (section now records no open questions).

## R-E1-11 (Q1 and Q5 follow R-E1-7 and R-E1-8) — reports folder through `LensBoard.path`

- **`01-requirements.md` §1 Scope, `x` bullet, and §1 Definitions, *The open board's reports
  folder*:** the folder is `Path(LensBoard.path).parent / "reports"`; `LensBoard.path` is the
  open board's own path (I-T3-1, R-E1-8), so the deck is written in the open board's folder,
  never beside a synthetic file (`lens-never-written.json`) and never in another board's
  folder. (LLR-5636.1)
- **`01-requirements.md` LLR-5636.1:** statement now states the folder via `LensBoard.path`,
  the never-beside-synthetic / never-another-board clause, and lane order as first appearance
  of each origin board in lens project order; threshold adds
  `deck.reports_folder_relative` = `dev/reports`, `reports_folder_is_open_board` true,
  `reports_folder_beside_synthetic` false, `reports_folder_in_other_board` false (9/9); a
  second *NC* covers the synthetic-file / other-board-folder failure. (LLR-5636.1)
- **`01-requirements.md` §7 slice row 10:** records that `PresentScreen.action_export`'s
  `folder` stays `Path(self._board.path).parent / "reports"`, which with `LensBoard.path` the
  open board's path is the open board's folder (R-E1-8); no slice unit added. (LLR-5636.1)
- **`examples/compute_examples.py` / `examples.json`:** `compose_lens` now sets the lens
  board's path to the open board's `board.json` path (`BOARDS_BY_ID["dev"].path`) instead of
  the synthetic `lens-never-written.json`; added `deck.reports_folder_relative`,
  `reports_folder_is_open_board`, `reports_folder_beside_synthetic`,
  `reports_folder_in_other_board`, asserted. (LLR-5636.1)
- **`01-requirements.md` §10:** draft Q5 deleted with Q1 above.

## R-E1-10 (Accepted Q2, Q3, Q4, Q6, Q7, Q8 — answers stand as written)

- **Q2 (origins read per project):** LLR-5637.1 statement records that the project seats and
  deck lanes call `lens.origin(lens, project)` and never invent an origin from an id prefix;
  a task's origin is read only if incT3 returns it. (LLR-5637.1)
- **Q3 (views 1/2 keep their header):** §1 Scope and LLR-5635.2 record that views 1/2's
  shipped header and span row carry no board mark. (LLR-5635.2)
- **Q4 (modal shows the lens chip):** already recorded in §8 HLR-2408 / LLR-2408.1; no new
  edit beyond deleting the question.
- **Q6 (tag drawn whole):** LLR-5634.1 statement records the tag word whole within incT1's
  24-character bound and the header's shipped fallback. (LLR-5634.1)
- **Q7 (deck lanes follow first appearance):** LLR-5636.1 statement records first appearance
  in lens project order. (LLR-5636.1)
- **Q8 (Windows key record stands, digits fallback):** §5 table already records it; no edit
  beyond deleting the question.
- **`01-requirements.md` §10:** draft Q2, Q3, Q4, Q6, Q7, Q8 deleted.

## Knock-on example fields added (no requirement-id change)

- **LLR-5635.4:** `examples.json` gains `empty_present.present_project_id` (`None`), computed
  from `views.present_project_id` on an empty lens board; threshold now 2/2. (LLR-5635.4)
- **`01-requirements.md` §9:** notes the E1 rulings amended wording/thresholds only; counts
  stand at 9 HLR, 32 LLR, 9 AT, 32 TC, 41 requirements.
