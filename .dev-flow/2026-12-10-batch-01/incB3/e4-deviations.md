# E4 deviations and rulings — incB3

The two implementers (G1: `dates.py`, `models.py`; G2: `app.py`, `views.py`) and the tester
were DeepSeek v4 Pro via Hermes. A DeepSeek pass classified the 20 failures of the first
integrated run. The conductor (Opus 5.5) checked each change and corrected four.

- **R-E4-5 — the past-due amount uses the project's calendar (G1 deviation 1).** The
  graph named no calendar for `over`. G1 used `project_calendar(board, pr.id)`, the
  project-level measure, which is the natural seat for incB6. Accepted.
- **R-E4-6 — the incB1 frame comparisons mask the gap and do not regenerate the base.**
  - The integration pass had regenerated `tests/band_shed_base_frames.json` and
    `band_shed_app_frames.json` from the incB3 product. That would compare the product
    with itself, so LLR-5101.5 could no longer fail.
  - Reverted. TC-5205 and AT-5102 compare against the committed base frames instead. On
    both sides they mask the gap amount and unit (` · <gap>`) and compare each run of
    rule fill as one mark.
  - incB3's own tests judge the gap.
- **R-E4-7 — in a push mode the calendar overlap of an already-overlapping pair can grow
  (TC-618).**
  - `push_delta` pushes the overlap the move added, measured in working days (R-E1-6). A
    pair that already overlapped keeps its working-day overlap, but across a weekend its
    calendar overlap can grow. On tm2 +3, tm3's overlap goes from 2 to 4 days.
  - `plan.new_conflicts`, which stays in calendar days, then lists that pair.
  - It is printed only in `flag` mode. In push modes its only effect is that an editor save
    shows the Move message.
  - Accepted as a consequence of R-E1-6 and recorded for the owner at the batch end.
- **R-E4-8 — two new tests fixed (class D).**
  - TC-5264 selected the milestone on the kanban, where a milestone is never a card
    (LLR-603.1). The key then moved nothing. It now selects on the gantt (`3`).
  - AT-5123 kept today at 2026-12-09 while fixture F is dated 2026-01. The gantt axis
    follows today, so F's rows were off the window. It now freezes F's own TODAY.
- **R-E4-9 — the open notice reaches every app test.**
  - TC-634 and TC-635 asserted that no toast at all appears after an editor save. They
    now assert no `Move` toast.
  - AT-501 counted cards under the notice; it clears notifications first.
  - The GREEN run is the full suite, because the notice reaches every app test.
- **Re-baselined, under the amended requirements (16 tests):**
  - `test_cascade.py`: TC-618 and TC-629 (HLR-5123); TC-619 and TC-624 (the invariants
    R-E3-12 and R-E1-6).
  - `test_cascade_app.py`: AT-607..611, TC-632, TC-633, TC-637 (working-day dates,
    `+N wd each`, `+N wd past ◆`; the `flag` amounts stay `+Nd`).
  - `test_project_finish.py`: AT-5012 at 80 (the gap clause sheds first) and the `wd`
    oracle.
  - `test_milestone_marks.py` and `test_band_shed.py` TC-5214: the `wd` unit.
- **R-E4-10 — the two gantt emptiness bounds go from 29.5 to 29.6.**
  - The ` wd` unit, the form variant A verdicted, is two cells longer than `d`. On the
    extreme fixture it raises the dead-screen share to 29.51.
  - The probe `evidence/probe_wd_len.py` writes the unit at base length and passes both
    tests (`evidence/probe_wd_len.txt`), so the whole 0.01 comes from the unit.
  - The bounds are not law guards (not in the law-guard set). The new value is the
    measured one, rounded up by a tenth.
- **R-E4-11 — the pinned frames are regenerated from the product, with the date frozen,
  and each diff is checked.**
  - `tests/milestone_row_link_golden.json` (through
    `tests/test_zz_regen_link_golden.py`, skipped unless `REGEN_LINK_GOLDEN=1`, importing
    the module's autouse `_pin_today`) changes only Pilot rollout's `8d spare` → `6 wd
    spare` and Eval harness's `6d spare` → `5 wd spare`, at 118 only.
  - The C-2b frames (`incB1/evidence/regen_c2b_frames.py`) change only Website Redesign's
    `▲4d over` → `▲3 wd over` and API Platform's `14d spare` → `10 wd spare`.
  - A first regeneration of the golden without the frozen date produced a different frame
    entirely. It was discarded before any use.
  - `test_kanban_readable.py` TC-306's pinned band text is re-baselined to `▲3 wd over`.
- **R-E4-12 — AT-1602's byte law starts from a board that already carries the calendar
  setting.** Its `_saved` normalisation adds `{"weekend": [5, 6]}`, so the first save in
  the test does not change the file's shape (LLR-5126.2).
- **Full suite** on the integrated tree: 4541 passed, 37 skipped, 12 failed. After the fixes
  above, the files of those 12 plus the touched suites: 534 passed, 5 failed. The 5 are the
  failures that already fail on the base on this Linux machine (`evidence/e4-incB3-green.txt`).
