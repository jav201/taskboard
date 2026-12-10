# E3 rulings — incA2 (conductor: Claude Opus 5.5)

Review: `incA2/03-pdr-design.md` (MiniMax-M4 via Hermes, 33 calls; design + security lens; 1 BLOCKER, 10 MAJOR,
4 MINOR). Every finding is ruled here; the corrections are targeted edits to `01-requirements.md`,
`interfaces.md`, `graph-proto-A2m.cw.md` and `graph-proto-A2v.cw.md`.

- **R-E3-1 (E3-1, BLOCKER) — the field text moves RIGHT of the project's end; R-A2-1's placement is
  replaced.** The reviewer proposed removing the gantt text; rejected, because "no view says when a project
  ends" is the owner's first complaint and the gantt is his main view. New law: the text `ends <Mon> <D>`
  plus its gap clause starts two cells right of the rightmost of the project's `┤` cap and `◆` cell, written
  one glyph per cell, and must end before the field's last cell without covering the today-rule cell or any
  non-blank cell; if it does not fit, the gap clause is dropped; if `ends <Mon> <D>` still does not fit, no
  text is drawn (the cap stays). When the plan-finish cell lies outside the drawn window, no cap and no text
  are drawn (the edge placement of R-A2-1 is removed). Fixture F at 118: Portal text at cells 28..49
  (cap 20, ◆ 26, today 12), Signals from cell 20 (◆ 12 = today, cap 18).
- **R-E3-2 (E3-2)** `_gantt_span` gains `finish: date | None = None`; only the board gantt's `span_row`
  passes it. The presentation (`_present_span_row`, `_all_head_row`, `_all_echo_span`) and the direct test
  call keep today's output (the presentation is out of scope).
- **R-E3-3 (E3-3)** One text contract, I-3 `plan_finish_text(end, due) -> str` (pure words, `''` for no
  end); the placement is a separate new pure helper `_place_finish(cells, text, cap_c, diamond_c, tc,
  field_w)` owned by the views group (I-5), called from `span_row`. Slice unit 4 renamed; its "no text
  when outside the window" now agrees with R-E3-1.
- **R-E3-4 (E3-4) / R-E3-5 (E3-5)** `graph-proto-A2m` carries R-E2-1/R-E2-2 in prose and examples too:
  `moved` holds `date` objects; the toast's date form is `models._md`, with `no due` for none; no
  `views.plan_finish_text` import in app.
- **R-E3-6 (E3-6)** I-1 completed: `project_id` None or unknown → `None` (new If-requirement); a `moved`
  entry whose due is `None` → that task contributes no due (new If-requirement).
- **R-E3-7 (E3-7)** Band placement follows the shipped left-to-right clip: the `ends` fact goes right after
  the band's count facts (kanban: after `N open` / `N high ↑` / `at risk`, before `project due …`;
  chain map: right after the band name, before `N linked`). LLR-5014.3's "shed last" claim is replaced by:
  at 118 columns on fixture F every band shows its `ends` fact whole; every band line is exactly the width.
- **R-E3-8 (E3-8)** Accepted: the `ends` fact takes room from the kanban milestone segment. Priced: the
  kanban milestone tests that pin segment text/room are listed as changed tests; the `carries a ◆` legend
  flag must stay true on fixture F at 118.
- **R-E3-9 (E3-9)** The `◆` line in `_gantt_span` (`cells[c1] = ("◆", project.color)`) is NOT edited: the cap
  is written before it, so a `◆` on the same cell overwrites the cap (R-E2-5 by construction). Priced:
  `test_milestone_marks.py` census and `test_kanban_readable.py:277` as changed tests.
- **R-E3-10 (E3-10)** LLR-5015.5 becomes: the toast row is never wider than its width (the shipped `fit`);
  NC = remove the final `fit` → a row wider than the width. The `ends` segment may be cut by `fit` with `…`;
  no new ladder rung.
- **R-E3-11 (E3-11)** The preamble and slice-unit-4 text saying the date "reuses gantt_due_chip wording"
  are deleted: the date form is `<Mon> <D>` always (R-A2-6), also for a finish already past.
- **R-E3-12 (E3-12)** `legend_entries`' `┤` swatch is in `hue` (the legend's single project hue, as the shipped
  committed-due entry); `_gantt_legend`'s `┤` is in `mut`, like its `◆`.
- **R-E3-13 (E3-13)** LLR-5016.2 is marked `— withdrawn` (the trace tool's form); active LLR count 29.
  (`steps.log` line E1 said 28; corrected in the E3 line.)
- **R-E3-14 (E3-14)** LLR-5015.6 moves after LLR-5015.5; citations corrected to the snapshot's lines.
- **R-E3-15 (E3-15)** The field text is generated from dates only (no user text, no escape needed) and is
  written one glyph per cell; it is NOT a second writer of the `run:` tone (SEC-9 invariant untouched).
