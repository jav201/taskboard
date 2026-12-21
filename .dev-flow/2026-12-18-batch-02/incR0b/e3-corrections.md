# E3 corrections — incR0b, the 80×24 flaws and the tray's working days (batch 2026-12-18-batch-02)

Corrector: one agent, targeted edits on the split records (R-E3-B9-1). Inputs: `incR0/e3-review.md`
(0 BLOCKER, 8 MAJOR, 12 MINOR), `00-e1-rulings.md`, `00-e3-rulings.md` (binding; the conductor's
rulings override the reviewer's proposals where they differ; every other finding takes the
reviewer's proposal). incR0a's findings are ruled in `incR0a/e3-corrections.md`.

Records written: `01-requirements.md`, `graph-baseline-R0b.cw.md`, `graph-R0b.cw.md`,
`02-test-cases-R0b.md`, `examples/compute_examples.py` (re-run: `examples.json` regenerated, never
typed), this file.

**Counts:** 5 HLR, 29 LLR, 5 AT — 39 requirements (34 active HLR/LLR for the trace); 4 source
files (`views.py`, `plan_view.py`, `modals.py`, `tray.py`), at the cap.

## Findings and the ruling applied

| finding | sev. | ruling applied | where |
|---|---|---|---|
| E3-R0-1 | MAJOR | R-E3-B9-1: R0 split; incR0b holds HLR-5907..5909 with their ids and the new HLR-5960..5961 (ids from HLR-5960 / TC-7060); TC-7036 and TC-7042 moved to `W`; TC-7043 compares only R0b's rows (the pinned foot masked); R0b's tests have their own fixture `G` | `01-requirements.md` header, §1, §6 (Count), §7, Cross-increment seams; `02-test-cases-R0b.md`; both graphs' headers; LLR-5909.6 |
| E3-R0-2 | MAJOR | R-OWN-9-2, R-E3-B9-3: new rows pin the count (working days strictly after `next`, not after TODAY, on `models.board_calendar(<the board that holds the entry>)`, never the open board's when the entry is elsewhere; a project's `country` ignored, as in R2; HLR-5413's counter unit ignored); who is silent unchanged (the toast and the counter keep their numbers; `0wd silent` on Saturday pinned by an example); the text `<N>wd silent`; LLR-5810.3 and LLR-5810.7 amended (no other P0 row counts days); a bad board stays a `BadBoard` row; a calendar setting that does not read gives the default; a Setup save recounts the open board; the re-baselines listed | Definitions *Days without follow-up*, §1, new US-5960, HLR-5960, LLR-5960.1–.8 (TC-7060..TC-7067), AT-5960 (TC-7076); Amended canon `LLR-5810.3`, `LLR-5810.7`; graph `silent_wd`, `live_groups`, `_roadblock_lines`; examples `wd.*`, `tray.*` |
| E3-R0-3 | MAJOR | the reviewer's first option: count with the arithmetic seat (`models._workdays_between`), under 1 ms per roadblock for `next` `0001-01-02` on windows-latest and Linux; NC the per-day walk. R2's reach rule (the alternative) is not taken; the seam is passed to R2 (A-R0b-4) | LLR-5960.5 (TC-7064); graph `silent_wd`, `[Interface: models._workdays_between]`; examples `wd.far_past` (528,517 wd in 1.3e-05 s; the walk 0.48 s) |
| E3-R0-4 | MAJOR | R-E3-B9-3 picks (a): the same roadblock's counts on the stage gantt (the LOG lane chip, the OPEN ROADBLOCKS row, the THREAD) move to `<N>wd`, and so does the LOG block tail of views 1/2/3 and the `x` deck (LLR-5735.3, the same count, "any batch-7/8 canon row that shows a roadblock's days"); the counter unit is ignored there too. LLR-5723.3, HLR-5724, LLR-5724.2, LLR-5724.4, LLR-5726.2 and LLR-5735.3 amended. `views.py` was already R0b's, so the file count stays 4 | HLR-5961, LLR-5961.1–.6 (TC-7068..TC-7073), AT-5961 (TC-7077); Amended canon (six rows); graph `stage_gantt`, `_log_rows`, `_roadblock_row`, `_thread_lines`, `present_entry_tail`; examples `stage.*` |
| E3-R0-7 | MAJOR | R-E3-B9-4: the form only where one stage owns the row (the stage gantt, `line_row`, `slot_rows`); `board_rows` keeps the shipped drawing (`form=False`, the reviewer's first option); the three composed cases are the threshold | HLR-5907 (statement), Definitions *Owns its row*, LLR-5907.1 (stated for an owned row), new LLR-5907.6 (TC-7074); Amended canon `LLR-5722.2`; graph `_stage_cells` (`form`), `stage_cells`, `board_rows`; examples `board_rows.*`, `bar_units.*.r0b_form_off`, `sweep.form_off_equals_shipped` |
| E3-R0-8 | MAJOR | R-E1-B9-1 folds F-R0-4 in, R-E3-B9-4 gives it its requirement: a task whose span falls in one cell draws `╶╴` on its stage's two cells (`a−1, a` at the last cell); example and TC from R0b's range | HLR-5907 (statement), Definitions *Form*, new LLR-5907.7 (TC-7075); graph `line_row` (task branch); examples `bar_units.task_units`, `plan_80x24.task.*` |
| E3-R0-11 | MINOR | fixed in place: R0b's re-baselines added (`test_tray_app.py:2710-2861`, `test_tray_model.py:643`, the stage gantt and LOG block tests) | `02-test-cases-R0b.md` §Re-baselines |
| E3-R0-17 | MINOR | fixed in place: the help decides on its fixed Legend lines (every line but a milestone class's) and its Example; a line with stored text clips by LLR-1104.1 | Definitions *fixed Legend line*, HLR-5909 (statement), LLR-5909.1 (threshold + `help_class_case`), LLR-5909.6; graph `HelpModal._fit_keys`, `legend_entries`; examples `help.*.widest_fixed_legend`, `help_class_case` |
| E3-R0-18 | MINOR | R0b's marks stand (TC-7036 and TC-7042 keep `full` in `W`); the new layer-0 companions are `partial` | `02-test-cases-R0b.md` |
| Boundary (review §"The R0a / R0b boundary") | — | TC-7043 masks the pinned foot rows (`help.*.pinned_foot_rows`), so R0a's Global line cannot fail it; R0b imports no R0a fixture; `modals.py` one owner per function | LLR-5909.6; §6 Count; Cross-increment seams |

incR0a's findings (E3-R0-5, -6, -9, -10, -12..-16, -19, -20 and the R0a halves of -1, -11, -18)
are in `incR0a/e3-corrections.md`.

### Corrector's findings

- **C-R0b-1 (applied, a consequence of `wd` at 80 columns).** Below 100 columns the OPEN
  ROADBLOCKS row's follow-up cell is 19 cells: ` NO FOLLOW-UP · 5wd ` is 20, so even a one-digit
  count would be cut (` NO FOLLOW-UP · 5w…`; the shipped cell already cuts a two-digit `12d`). The
  cell becomes 21 cells and the title gives the 2: up to `99wd` whole. LLR-5961.3 (TC-7070),
  amended `LLR-5724.4`; graph `_roadblock_row`; examples `stage.narrow_cell`,
  `stage.narrow_title_cells`.
- **C-R0b-2 (not applied; for the conductor, rule 7).** Three other roadblock day counts stay in
  calendar days: the OPEN ROADBLOCKS open age `since <date> · <N>d` (LLR-5724.2, on the same row
  as `NO FOLLOW-UP · <N>wd`), the `r:` echo's `open <N> days` (`strip.py:408`, LLR-5716.2 — a
  fifth file) and the RETRO facts' `days blocked in total` / `longest … · <N>d` (LLR-5727.4).
  They count how long a roadblock was open or held, not its silence, which is what R-OWN-9-2 and
  R-E3-B9-3 name; the postmortem counts «días abierto» in working days (R2). Proposed: log them as
  one B9 item for the owner (one unit for every roadblock count), or rule them into R0b (the open
  age is in `views.py`; the echo needs `strip.py`).
- **C-R0b-3 (not applied; A-R0b-3).** In the lens the stage gantt and the LOG blocks draw a
  `LensBoard`, whose settings are the open board's (`lens.py:226-235`): another board's roadblock
  counts on the open board's calendar there, unlike the tray. Equal whenever the two calendars
  agree on the span. Exact per-board calendars in the lens need `lens.py` (a fifth file).
- **C-R0b-4 (seam, A-R0b-4).** R2 reads a day beyond `dates.LIMIT_DAYS` as no day (its reach
  rule); R0b counts a far-past `next` arithmetically. Within reach both give the same number; a
  `next` of `0001-01-02` shows `528517wd silent` in the tray and no interval in the postmortem.

## Addenda for E4

- **A-R0b-1.** `LiveRow` gains `silent_wd: int | None = None` (only `tray.live_groups` builds a
  `LiveRow`, `tray.py:172`); G2 rows keep `None`. `live_groups` builds each lane's calendar once.
- **A-R0b-2.** `_entry_ctx` carries the calendar (a third item or an argument: E4's choice); a
  caller with no board gets the default calendar (`models.board_calendar` of a board with no
  calendar setting).
- **A-R0b-3.** The lens's per-board calendar (C-R0b-3): a later batch, with `lens.py`.
- **A-R0b-4.** R2's corrector: the reach-rule seam (C-R0b-4).
- **A-R0b-5.** `_roadblock_order` keeps sorting by the calendar `silent_days`. On one board's
  calendar that order is the working days' (`stage.order_wd_non_increasing`); with several
  calendars in the lens two rows could tie in working days and keep their calendar order.
- **A-R0b-6.** The re-baselines of `02-test-cases-R0b.md`.

## Lint and trace

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py graph-baseline-R0b.cw.md
not read=0 nodes=16 entities=3 edges=14
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py graph-R0b.cw.md
not read=0 nodes=17 entities=3 edges=22
```

`trace_check --req .dev-flow/2026-12-18-batch-02/incR0b/01-requirements.md --base 6c7221d --src taskboard`
(only TEST and EVID gaps: no test exists before E4, no `04-validation.md` before E5; US, CASE and
SLICE 0; HLR-5907..5909, HLR-5960 and HLR-5961 are counted as named because their traceability
cites canon LLRs that existing tests name — F-R0-8):

```
TEST   LLR-5907.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5907.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5907.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5907.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5907.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5907.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5907.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5908.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5908.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5909.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5909.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5909.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5909.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5909.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5909.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5960.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5961.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5961.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5961.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5961.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5961.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5961.6 is named by no file under tests, and neither is a TC/AT id it lists
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR0b/01-requirements.md
trace_check: 2 US, 34 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 30 gap(s)
```

Examples: `HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python incR0b/examples/compute_examples.py`
→ `examples.json: 204912 bytes; 13 top keys` (about 13 s; the Plan and the help through
`run_test`, the tray and the stage gantt at layer 0 over batch 8's and batch 7's boards).
