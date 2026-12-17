# E1 rulings applied to incG2 requirements

- **R-E1-1** — Removed the people-directory email requirements from incG2: deleted HLR-5718,
  LLR-5718.1–.3, AT-5718, TC-6369..6371, the `people.py` slice rows (old 12–15), and the
  HLR-2501/LLR-2501.1–.2/HLR-2507 canon rows; `people.py` is incG1's. Reworded the scope,
  definitions and slice notes to read the stakeholder email through `people.Person.email` as
  incG1 pins it. Added `keymap.py` (the `E` row) to the slice as the fourth source file
  (LLR-5713.1); renumbered the slice to 17 units. Updated the counts: 8 HLR, 33 LLR, 8 AT,
  33 TC, 41 requirements. In `examples/compute_examples.py`: dropped `EMAIL_MAX`,
  `constants.email_max`, `email_clean` and `email_clean_len`, and re-ran it with a temp HOME
  (LLR-5713.1, LLR-5717.5).
- **R-E1-3** — `Roadblock` now carries `entry: Entry` (the roadblock entry): amended
  LLR-5712.1 (statement and threshold) and the slice rows for `Entry`/`Roadblock` and
  `open_roadblocks`; `compute_examples.py`'s `open_roadblocks` now emits `entry`, and
  `examples.json` was regenerated (LLR-5712.1).
- **R-E1-4** — Accepted the incG2 answers Q3–Q7 (Q1/Q2 superseded by R-E1-1) and deleted all
  answered items from `## Questions for the conductor` (now None). The unknown-name refusal
  messages `owner_unknown` and `stake_unknown` now end ` — add them in People (@).`; amended
  LLR-5715.1 and LLR-5715.2 thresholds and regenerated `examples.json` (`messages`,
  `echo.unknown_owner`, `echo.unknown_stake`) (LLR-5714.1–.4, LLR-5715.1–.3, LLR-5716.1–.3,
  LLR-5717.1–.5, LLR-5719.1–.5).
