# E1 corrections — incG4 (batch 2026-12-17-batch-03)

Rulings from `.dev-flow/2026-12-17-batch-03/00-e1-rulings.md` applied to
`01-requirements.md` and its `examples/`.

## R-E1-3 — interface amendments (G4 Q1)

- **What changed:** the *Roadblock entry* definition now reads a `Roadblock` through
  `entries.open_roadblocks(project, today)` with `entry: Entry` (id, stage, text, owner,
  stakeholders) plus the five derived fields `opened`, `last_note`, `next`, `owner` and
  `silent_days`; follow-up and resolution entries are read by `parent` equal to `entry.id`.
  The derived-path fallback and the question proposing `id`/`entry` were removed.
- **Slice:** unit 2 (`app.py` `followup_notice_lines`) now reads I-G2-1
  (`open_roadblocks` and each `Roadblock.entry`) instead of `project_entries`/derived open and
  silent arithmetic.
- **Examples:** `examples/compute_examples.py` now mirrors I-G2-1 as amended (a `Roadblock`
  named tuple and `open_roadblocks` feeding the notice source); re-run with a temporary HOME,
  `examples/examples.json` is byte-identical (sha256
  `73456361bd61041d6cb5e7e613d6a9697577a74387def1410159e829ba362622`).
- **LLR ids affected:** LLR-5732.2, LLR-5732.3, LLR-5733.1–.5, LLR-5735.3–.5, LLR-5738.5
  (the notice and presentation entry definitions that consume I-G2-1); no requirement text
  other than the definition and slice needed editing.

## R-E1-4 — accepted as proposed (G4 Q2 to Q9)

- **What changed:** deleted the answered questions Q2–Q9 from
  `## Questions for the conductor` (notice line names project; no notice when only a board is
  unreadable; 8-row and 5-row caps; toast content-width clip; entries shown by default with
  `e`/`E`; LOG block in the presentation; deck entries in `report_deck.py` only; scope as
  drafted). Q10 (Windows evidence) and Q11 (fourth source file `keymap.py`) remain open.
- **LLR ids affected:** none changed (answers confirm HLR-5732–HLR-5739 and
  LLR-5732.1–LLR-5739.3, including LLR-5734.1–.5, LLR-5735.1–.5, LLR-5737.1–.4).
- **Counts:** verified unchanged — 9 HLR, 35 LLR, 9 AT, 39 TC, 4 source files, 18 slice units,
  44 requirements (HLR + LLR).
