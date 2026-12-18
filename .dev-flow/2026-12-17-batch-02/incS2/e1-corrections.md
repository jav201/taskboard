# E1 corrections — incS2 — rulings applied (batch 2026-12-17-batch-02)

Source: `.dev-flow/2026-12-17-batch-02/00-e1-rulings.md`. Every edit is in
`incS2/01-requirements.md` and its `incS2/examples/`; no new LLR/AT/TC ids were added
(9 HLR, 35 LLR, 9 AT, 35 TC unchanged). `examples/compute_examples.py` was updated and
re-run with a throwaway `HOME` to regenerate `examples/examples.json`.

## R-E1-2 — one shared cap and one clean rule (`strip.STRIP_MAX_CHARS = 200`)

- `examples/compute_examples.py`: `STRIP_MAX_CHARS` 2000 → 200; `clean_line` reads a pasted
  CR, LF or CRLF as one space (no first-line truncation), then `strip_controls`, whitespace
  collapse and the cap; size cases renamed `keep_199` / `cut_204` / `paste_10000`;
  `hostile.first_line_empty` renamed `hostile.leading_break` and recomputed.
- Requirements: Definitions *The line / `<clean_line>`* now states the shared rule (controls
  removed, CR/LF/CRLF → space, cap 200); scope In/Out updated; HLR-5668 statement updated;
  LLR-5668.1 unchanged text; **LLR-5668.2** rewritten (line breaks read as spaces, not
  dropped) with its threshold; **LLR-5668.3** thresholds renamed to `size.keep_199` /
  `size.cut_204`; **LLR-5666.5** threshold updated; **LLR-5662.1** references the shared
  rule; AT-5668 description; §6 paste evidence/table; §7 slice rows 1, 2 and 6; Decisions.
  `INK_MAX_LINE` is no longer used by incS2 (only named in the ruling record).
- LLR ids: LLR-5668.1, LLR-5668.2, LLR-5668.3, LLR-5666.5, LLR-5662.1.

## R-E1-3 — landing project, first phase, echo, `⇥` project prefill

- `examples/compute_examples.py`: added the landing resolution (focused project when `F` is
  on, else the selected task's project when it exists, else Inbox; phase `board.phases[0]`);
  every echo now `new task <title> · in <project> · <phase>` (+ ` · due <Mon D>`); every
  outcome now `Added <title> · in <project>` (+ due, R-E1-5); added `landing` arms
  (`inbox`, `selected`, `focused`), project fields in every case and in `prefill` /
  `landing[*].prefill`.
- Requirements: Definitions *New-task defaults*, *The add plan*, *Echo texts*, *Outcome
  text*, *The prefill*; scope In and Not in (`@project` paragraph now cites the landing
  rule); HLR-5663, HLR-5664, HLR-5666 statements and negative controls; **LLR-5663.1**,
  **LLR-5663.2** echo texts; **LLR-5664.2** rewritten to the landing project/phase rule and
  3-arm threshold; **LLR-5664.4** outcome text; **LLR-5666.1** prefill + landing arms;
  **LLR-5666.2** `#f-project` landing; **LLR-5666.3** saved project; **LLR-5666.5** project
  prefill; AT-5664/AT-5666; §7 slice rows 3, 5, 8, 9, 12, 13 (adds proposed optional
  `focused_project_id` / `initial_project`); canon LLR-2503.2 amendment; Decisions.
- LLR ids: LLR-5663.1, LLR-5663.2, LLR-5664.2, LLR-5664.4, LLR-5666.1, LLR-5666.2,
  LLR-5666.3, LLR-5666.5.

## R-E1-4 — longest trailing date word, 2 words then 1

- `examples/compute_examples.py`: `read_add_line` tries `n in (2, 1)` trailing words through
  `dates.read_date_word`, only with a title word before the tail; added
  `Llamar al proveedor jan 11`, `Llamar al proveedor 11 jan`, `Call the printer at fri`
  (fallback) and `jan 11` (date-only); added `trailing_phrase`, `multiword_date` (3 entries),
  `two_word_fallback`; `date_only` gains `jan 11`.
- Requirements: scope In/Not in; Definitions *Words* and *Trailing date word*; HLR-5662
  statement; **LLR-5662.1** rewritten to the 2-then-1 rule with `multiword_date` /
  `trailing_phrase` / `two_word_fallback` thresholds and NC; **LLR-5662.2** fallback wording;
  **LLR-5662.3** covers two-word date-only lines; **LLR-5662.4** trailing one-or-two-word
  wording; AT-5662; §7 slice row 4; Decisions.
- LLR ids: LLR-5662.1, LLR-5662.2, LLR-5662.3, LLR-5662.4.

## R-E1-5 — outcome `Added <title> · in <project>`

- `examples/compute_examples.py`: every outcome recomputed as `Added <title> · in <project>`
  with ` · due <Mon D>` when a due is set.
- Requirements: Definitions *Outcome text*; HLR-5664 statement; **LLR-5664.4** text,
  threshold and NC; AT-5664; Decisions.
- LLR ids: LLR-5664.4 (with LLR-5663.1/2 landing text from R-E1-3).

## R-E1-6 — accepted Q2, Q4, Q5, Q7–Q9

- Accepted answers kept: date-only line is the title (LLR-5662.3); out-of-range trailing date
  word stays in the title with no due (LLR-5668.4); ISO due prefill and cancelled form keeps
  the strip closed (LLR-5666.1–.5); shared cap/clean rule (R-E1-2, LLR-5668.2/.3, LLR-5666.5);
  undo entry shape and notice (LLR-5667.1–.3); all base-tree `a`→`Tab` tests re-baselined
  (LLR-5661.1, LLR-5666.1).
- All nine answered items were deleted from `## Questions for the conductor` (now "None —
  every E1 question was answered in `00-e1-rulings.md`"); Decisions recorded updated to cite
  the accepted rulings; no new questions.
- LLR ids touched only through the cited rulings: LLR-5662.3, LLR-5668.4, LLR-5666.1–.5,
  LLR-5667.1–.3, LLR-5668.2/.3, LLR-5661.1.

## Counts correction

- `## 8. Counts`: corrected "43 requirements (HLR + LLR)" to "44 requirements" (9 HLR +
  35 LLR); 9 AT and 35 TC (TC-6141..6175), 13 slice units in 3 source files unchanged.
