# Batch-end canon fold — batch 2026-12-18-batch-02

The batch's US/HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the batch
changes are rewritten in place to their new truth. The six increments are folded in the order
they ran (incR0a, incR0b, incR1, incR2, incR3a, incR3b), each with its US rows, then its HLRs in
id order, then its LLRs in id order, after the last row of `2026-12-18-batch-01` (LLR-5860.8).
Every listed id of every row of each increment's amendment table (incR0a, incR0b, incR3a, incR3b
«Amended canon requirements»; incR1 §7 «Findings on the canon»; incR2 «None») was handled —
amended below, or left unchanged with its reason under «Listed but not amended». The tables were
read by eye: their rows open with a backticked id (`` | `LLR-…` ``), which `trace_check` does not
read as a definition at all, so CANON says nothing about them.

**The pre-split records are not folded.** `incR0/01-requirements.md` and
`incR3/01-requirements.md` define no requirement (each says so on its first line: R0 split into
R0a/R0b by R-E1-B9-1 and R-E3-B9-1, R3 into R3a/R3b by R-E1-B9-7 and R-E3-B9-17); every id they
name is defined once, in the split file that owns it.

US rows are folded as batch 8 did, as `| US-59nn | <story> (commission R<n>; …) |
2026-12-18-batch-02 | active |`. US-5901 is one story with two halves (incR0a the palette and the
legends, incR0b the 80×24 flaws); it is folded once, under incR0a, naming both. US-5960 is
R0b's own story for R-OWN-9-2 (one unit for a roadblock's silence).

## Counts

- Rows added: 365 = 8 US + 59 HLR + 298 LLR (296 active, 2 withdrawn).
  - incR0a = 1 US + 6 HLR + 35 LLR = 42. Its `## 8. Counts`: 6 HLR, 35 LLR, 6 AT, 47
    requirements (its count includes the ATs, which the canon does not hold) — matches.
  - incR0b = 1 US + 5 HLR + 29 LLR = 35. Its `## 7. Counts`: 5 HLR, 29 LLR, 5 AT, 39 — matches.
  - incR1 = 2 US + 16 HLR + 69 LLR = 87. Its `## 8. Requirement count`: 16 HLR + 69 LLR = 85 —
    matches.
  - incR2 = 2 US + 13 HLR + 69 LLR = 84, of which LLR-5931.5 and LLR-5931.7 are withdrawn. Its
    `## 8. Counts`: 13 HLR, 69 LLR defined, 2 withdrawn, 67 active; 80 active requirements with
    LLR-5932.9 (`StageRow.size_end`, R-E3-B9-19, added at the R2 integration) — matches.
  - incR3a = 1 US + 14 HLR + 72 LLR = 87. Its `## 8. Counts` says 71 LLR / 85; its «E5 fix pass»
    note adds LLR-5983.6 (E5-B9-7): 72 LLR, 86 requirements — matches the E5 note.
  - incR3b = 1 US + 5 HLR + 24 LLR = 30. Its `## 7. Counts` says 22 LLR / 27; its «E5 fix pass»
    note adds LLR-5985.7 and LLR-5985.8 (E5-B9-10): 24 LLR, 29 requirements — matches the E5 note.
- The two withdrawn LLRs are folded with their withdrawn text and status `withdrawn`, as the
  canon folds withdrawn ids (LLR-5849.3 in batch 8).
- Rows amended in place: 29 (incR0a 7, incR0b 11, incR1 4, incR3b 7). Two of incR3b's seven are
  beyond its table (judgment call 4).
- Rows superseded: 0. No increment supersedes a canon row; incR0b notes that LLR-5732.2's `<N>d`
  was already superseded by LLR-5810.3 in batch 8.

The added statements are the increment files' statements verbatim, after every E1/E3/E4/E5
amendment written into them, with batch 8's extraction rule:
- a `### HLR-…` block's `**Statement:**`, or an `- **LLR-… — …**` bullet up to its first
  sub-bullet;
- continuation lines joined with one space;
- the `**` bold markers and the EARS kind label dropped. Eighteen LLRs carry the whole statement
  in bold with no kind label (incR3a: LLR-5970.2–.7, 5971.2, .3, 5972.4, 5974.4, .7, 5976.5,
  5978.3, 5981.2, 5982.7; incR3b: LLR-5984.3, .6, .7); their text is taken whole, the trailing
  non-italic provenance of LLR-5984.6 and .7 included;
- trailing italic provenance notes `*(…)*` dropped (e.g. LLR-5901.5's `*(E3-R0-12)*`); inline
  non-italic provenance (`(E3-R3-15.)`, `(E5 fix pass, E5-B9-10 …)`, `(R-E3-B9-19: …)`) kept.

**The E4/E5 contracts are already in the statements this time.** LLR-5911.7 (E5-B9-1),
LLR-5982.7 (E5-B9-10), LLR-5985.4 (E5-B9-6) carry their clause in the statement, and LLR-5983.6,
LLR-5985.7, LLR-5985.8 and LLR-5932.9 are whole rows; they are folded verbatim. LLR-5911.8's
E5 addendum is a threshold arm (the explicit records' project nulled), which its statement («a
task's project that is not a recordable id is recorded as null») already covers. R-E4-B9-17
(LLR-5973.6) is a threshold and NC change only.

**Two statements are composed at the fold:**
- **LLR-5903.7** (incR0a) carries incR3a's amendment of it (incR3a's table, E3-R3-6): «…,
  `<views>` followed by the row's `Key.also` place when it names one (LLR-5972.2; incR3a's
  amendment, E3-R3-6), `<keys>` unchanged.» incR0a's file still holds the pre-R3a text.
- **LLR-5921.3** (incR1, the flow view over a history file) carries R-E5-B9-1 and R-E4-B9-16 F2:
  «…, and draw the flow view without raising over a line whose `at` reads as a time with a UTC
  offset — left out of its cycle times, heatmap and throughput as a malformed time is
  (LLR-5922.4's rule; E5-B9-9, R-E5-B9-1; `tests/test_flow_view.py::test_TC_E5_B9_9_*`) — or lies
  at the edge of Python's date range (`0001-01-01`, `9999-12-31`), its heatmap walking only the
  days of its 8-week window (R-E4-B9-16 F2; `tests/test_flow_view.py::test_R_E4_B9_16_F2_*`).»
  See judgment call 1.

Pipe escaping: 5 literal `|` escaped as `\|` in the added rows — LLR-5905.5 (4: the README row
`| \`ctrl+p\` | Palette | … |`) and LLR-5933.3 (`int | None`). None in the amended rows.

## Amended rows

Old and new text are the changed clause with its surrounding words (`…` marks cut text); a row
marked «(whole statement)» is given whole. The whole statement of each row is in
`REQUIREMENTS.md`. Rows are in increment order, each increment's in the order of its table.

| Id | Old | New | Why |
|---|---|---|---|
| LLR-1603.2 | (whole statement) keymap shall provide global_keys(view) — the live KEYMAP entries with bar=False, in declaration order; HelpModal shall paint them as Global <show> <label> <show> <label> … (entries joined by two spaces) docked at the bottom of the box, outside the scrolled content, wrapped only at an entry boundary when the inner width cannot hold one line, with the m full map · ? palette · esc/q closes hint on its own pinned row below it: 2 pinned rows at 118×30 (inner width 104, the global line ~101 cells), 3 at 80×24 (inner width 70, the global line in 2 rows). | keymap shall provide global_keys(view) — the live KEYMAP entries with bar=False, in declaration order, `^p Palette` first (LLR-5905.2); HelpModal shall paint them as Global <show> <label> <show> <label> … (entries joined by two spaces) docked at the bottom of the box, outside the scrolled content, wrapped only at an entry boundary when the content width cannot hold one line, with the m full map · ? palette · esc/q closes hint on its own pinned row below it: 4 pinned rows at 118×30 (content width 103, the global line in 3 rows), 5 at 80×24 (content width 69, the global line in 4 rows) (`global.*.rows_r0a`). | R0a — incR0a table (fixed: stale counts; batch 8 left them to backlog) — `^p Palette` first (LLR-5905.2); 4 pinned rows at 118×30, 5 at 80×24 (`global.*.rows_r0a`) |
| LLR-202.2 | … bold #e6edf7; .modal Input:focus and #palette-input:focus keep #2dd4bf. | … bold #e6edf7; .modal Input:focus keeps #2dd4bf. (`#palette-input:focus` retires with `modals.CommandPalette`, LLR-5904.1; Textual's own palette input, `CommandInput`, is outside HLR-202's clause.) | R0a — incR0a table (E3-R0-10) — the retired class takes its `#palette-input:focus` rule with it |
| LLR-5627.4 | … classes` in the palette of the kanban and the gantt (choosing each opening its screen) and in the `?` … | … classes` in the palette (choosing each in the kanban or the gantt opening its screen; in any other view `# Tags` refused with `Tags works in Gantt or Kanban — press 3 or 4 first.`, LLR-5903.2) and in the `?` … | R0a — incR0a table — one palette everywhere; `# Tags` refused outside the kanban and the gantt (LLR-5903.2) |
| LLR-5729.9 | … received, with the palette `;` listing `# Tags`, `F … | … received, with the palette (`ctrl+p`, or `?` then `?`) listing `# Tags`, `F … | R0a — incR0a table — `;` is the key bar's layer toggle, not the palette |
| HLR-5851 | … README naming `Q` New proj. | … README naming `Q` New project. | R0a — incR0a table (LLR-5902.3) — `Q` is named `New project` |
| LLR-5851.2 | … help pins `Q New proj` after `p Plan`. | … help pins `Q New project` after `p Plan`. | R0a — incR0a table (LLR-5902.3) — the same |
| LLR-5841.2 | … gutter and the end chip. | … gutter and the end chip — field 34, chip 10, end 7 from 150 columns; 30, 9, 7 from 100; 24, 8, 6 below (LLR-5908.1); the gantt field the rest, at least `GANTT_MIN`. | R0b — incR0b table (LLR-5908.1) — the Plan's width tiers |
| LLR-5722.2 | … `┫` at its plan end, in `over` while blocked, … | … `┫` at its plan end — a span whose start and end fall in one cell drawn as `┣┫` in that cell and the next, or the cell before and it at the field's last cell, wherever the stage owns its row (LLR-5907.1–.2; the Plan's BOARD rows as shipped, LLR-5907.6) — in `over` while blocked, … | R0b — incR0b table (LLR-5907.1–.2, .6) — the one-cell stage form where the stage owns its row |
| LLR-5722.3 | … after its plan-end `┫` the overrun run `┅` … | … after its plan-end `┫` (the form's `┫` for a one-cell span, LLR-5907.3) the overrun run `┅` … | R0b — incR0b table (LLR-5907.3) — the overrun after a one-cell span |
| LLR-5810.3 | … as `▲ <text>` with `<N>d silent` at the right end (G1) or `◇ <text>` with … | … as `▲ <text>` with `<N>wd silent` at the right end (G1; `<N>` its days without follow-up in working days on its own board's calendar, LLR-5960.1) or `◇ <text>` with … | R0b — incR0b table (R-OWN-9-2, R-E3-B9-3) — the tray's silence in working days |
| LLR-5810.7 | … `#1b2431`, G1's rule and `▲`/`<N>d silent` in `over`, G2's … | … `#1b2431`, G1's rule and `▲`/`<N>wd silent` in `over`, G2's … | R0b — incR0b table (R-OWN-9-2, R-E3-B9-3) — the same unit in the tone rule |
| LLR-5723.3 | … and its chip reads `Nd` in `over` bold (`N` = `silent_days`) when silent, else `open` … | … and its chip reads `<N>wd` in `over` bold (`N` its days without follow-up in working days, LLR-5960.1, LLR-5961.1) when silent, else `open` … | R0b — incR0b table (R-E3-B9-3) — the LOG lane chip in `wd` |
| HLR-5724 | … or `NO FOLLOW-UP · <N>d`, and its last note, … | … or `NO FOLLOW-UP · <N>wd` (LLR-5961.2), and its last note, … | R0b — incR0b table (R-E3-B9-3) — OPEN ROADBLOCKS in `wd` |
| LLR-5724.2 | … = `max(0, today - opened)`), two spaces, the follow-up cell fitted to 31 cells (silent: ` NO FOLLOW-UP · <N>d ` bold reverse on `#f43f5e` then ` was <md … | … = `max(0, today - opened)`, calendar days), two spaces, the follow-up cell fitted to 31 cells (silent: ` NO FOLLOW-UP · <N>wd ` bold reverse on `#f43f5e`, `N` its days without follow-up in working days (LLR-5961.2), then ` was <md … | R0b — incR0b table (R-E3-B9-3) — `wd` in the wide row; the open age stays calendar days (B9-2) |
| LLR-5724.4 | … note, `since` 22, follow-up 19 with a silent follow-up reading ` NO FOLLOW-UP · <N>d ` without its ` was` clause, title taking the cells … | … note, `since` 22, follow-up 21 with a silent follow-up reading ` NO FOLLOW-UP · <N>wd ` without its ` was` clause (LLR-5961.3), title taking the cells … | R0b — incR0b table (R-E3-B9-3, R-E4-B9-10) — the narrow follow-up cell 19 → 21 |
| LLR-5726.2 | … nothing written since · <N> days` in `over`; else when resolved, `✓` … | … nothing written since · <N>wd` in `over` (`N` its days without follow-up in working days, LLR-5961.4); else when resolved, `✓` … | R0b — incR0b table (R-E3-B9-3) — the THREAD's silent line in `wd` |
| LLR-5735.3 | … then `NO FOLLOW-UP · <N>d` when open and without … | … then `NO FOLLOW-UP · <N>wd` (`N` its days without follow-up in working days on the drawn board's calendar, LLR-5961.5) when open and without … | R0b — incR0b table (R-E3-B9-3) — the LOG block tail (views 1/2/3 and the `x` deck) in `wd` |
| LLR-5851.3 | … with the rows `readme.rows` in place of `readme.row_replaced`, … | … with the rows `readme.rows` — the `Q` row's name cell reading `New project / Projects` (HLR-5851 as amended by 2026-12-18-batch-02, R-E4-B9-I1) — in place of `readme.row_replaced`, … | R0a — R-E4-B9-I1 / the E3 rulings' «for the canon fold» — the README's `Q` row reads `New project / Projects` |
| LLR-5719.4 | … out of the handler; the birth line `Board.add_task` appended to the board's history file before the failed save stays, as the shipped add strip's rollback leaves it (`app.py:5672-5684`). | … out of the handler; no birth line is written: the birth is written only after the board write succeeds (LLR-5912.2). | R1 — incR1 §7 F-1 — the birth is written only after the board write (LLR-5912.2) |
| LLR-5848.3 | … file exactly once, atomically, and write no other … | … file exactly once, atomically, append its records to its `history.jsonl` in one write (LLR-5918.1), and write no other … | R1 — incR1 §7 F-2 — the keep records its stages in one append |
| HLR-2206 | … lines of the source's history.jsonl to the target's (appended there first, the source rewritten atomically after, every other line kept); append {"date", "project", "from", … | … lines of the source's history.jsonl, and every kind line whose project is the moved project's, with or without a task (LLR-5915.3), to the target's (appended there first, the source rewritten atomically after, every other line kept), then append to the target's one board record of the move (LLR-5915.1); append {"date", "project", "from", … | R1 — incR1 §7 F-3 (I-R1-1, R-E1-B9-2) — the project's kind lines follow it; one `board` record closes the target's lines |
| LLR-2206.1 | … as it is, a record matched only when its task is text, a target without a … | … as it is, a legacy record matched only when its task is text, a kind record also when its project is the moved project's id, with a task or without one (LLR-5915.3), and one `board` record `{project, from, to}` appended to the target's after them (LLR-5915.1), a target without a … | R1 — incR1 §7 F-3 — the same in the matcher |
| LLR-3101.1 | `report_html.extract(boards, people, marks, today, project=None) -> dict` …; … marks (classes used: key, name, shape, colour). closed and inbox … It shall read the boards and never write them. … | `report_html.extract(boards, people, marks, today, project=None, postmortem=True) -> dict` …; … marks (classes used: key, name, shape, colour); postmortem (`null`, or the postmortem part of LLR-5984.2 / .4; `null` when the caller passes `postmortem=False`, LLR-5984.7). closed and inbox … It shall read the boards and their history files and never write them. … | R3b — incR3b table (F-2, LLR-5984.1/.7) — three clauses: the keyword (the code's signature), the `postmortem` key, the history read |
| LLR-3102.1 | … toggles gantt table notes milestones; Zoom; Reset; the active-filter … | … toggles gantt table notes milestones, and postmortem first when the data holds a postmortem part (LLR-5987.1); Zoom; Reset; the active-filter … | R3b — incR3b table (F-3) — the postmortem chip first when the data holds a part |
| HLR-3103 | … to those kept tasks use, and which opens on … | … to those kept tasks use — and the projects of the «Closed projects» rows the project filter keeps; the postmortem project part only when the postmortem and notes sections are on, no filter kind but projects is active and the view keeps every task of its project (LLR-5987.3) — and which opens on … | R3b — incR3b table (E3-R3-1, R-E3-B9-18) — what a download keeps of the postmortem |
| LLR-3103.1 | … notes section is off; meta.view, the view summary, … | … notes section is off; `postmortem` reduced as LLR-5987.3 requires — a project part kept only under its conditions, else null; a closed part's rows those the project filter keeps (their projects added to the file's projects with counts over kept tasks, i.e. 0), null with none; meta.view, the view summary, … | R3b — incR3b table (E3-R3-1, R-E3-B9-18) — the same in the JSON |
| LLR-3104.1 | … shall count kept tasks only. In print the view … | … shall count kept tasks only, except the postmortem section's tiles and the «Closed projects» table, which count the project's whole history (HLR-5985, HLR-5986). In print the view … | R3b — incR3b table (E3-R3-1) — the postmortem's counts are the project's whole history |
| HLR-3102 | … toggles (gantt, table, notes, milestones), Zoom and one Reset … | … toggles (gantt, table, notes, milestones, and postmortem when the data holds a postmortem part, LLR-5987.1), Zoom and one Reset … | R3b — beyond its table (judgment call 4) — the bar's toggle list was incomplete |
| LLR-3106.1 | … innerHTML — with exactly one exception: the server-built notes_html of a kept task, inserted only into the task card's notes and the notes section; the embedded JSON — … | … innerHTML — with exactly two exceptions: the server-built notes_html of a kept task, inserted only into the task card's notes and the notes section, and the postmortem part's server-built html, inserted only into the postmortem section and the «Closed projects» table's body (LLR-5987.4); the embedded JSON — … | R3b — beyond its table (judgment call 4) — the innerHTML exception lives in this row, not LLR-3102.1 |

## Superseded rows

None.

## Status notes

Every amended row keeps its prior status and gains `(amended by 2026-12-18-batch-02, <ids>)`.

| Id | Status before | Status after |
|---|---|---|
| LLR-1603.2 | active | active (amended by 2026-12-18-batch-02, LLR-5905.2/LLR-5905.3) |
| LLR-202.2 | active (amended by 2026-12-17-batch-02, LLR-5671.4) (amended by 2026-12-18-batch-01, LLR-5804.4/LLR-5803.6) | active (amended by 2026-12-17-batch-02, LLR-5671.4) (amended by 2026-12-18-batch-01, LLR-5804.4/LLR-5803.6) (amended by 2026-12-18-batch-02, LLR-5904.1) |
| LLR-5627.4 | active | active (amended by 2026-12-18-batch-02, LLR-5901.1/LLR-5903.2) |
| LLR-5729.9 | active | active (amended by 2026-12-18-batch-02, HLR-5906/LLR-5904.1) |
| HLR-5851 | active | active (amended by 2026-12-18-batch-02, LLR-5902.3) |
| LLR-5851.2 | active | active (amended by 2026-12-18-batch-02, LLR-5902.3) |
| LLR-5841.2 | active | active (amended by 2026-12-18-batch-02, LLR-5908.1) |
| LLR-5722.2 | active (amended by 2026-12-18-batch-01, LLR-5842.1/LLR-5842.9) | active (amended by 2026-12-18-batch-01, LLR-5842.1/LLR-5842.9) (amended by 2026-12-18-batch-02, LLR-5907.1/LLR-5907.2/LLR-5907.6) |
| LLR-5722.3 | active | active (amended by 2026-12-18-batch-02, LLR-5907.3) |
| LLR-5810.3 | active | active (amended by 2026-12-18-batch-02, LLR-5960.1) |
| LLR-5810.7 | active | active (amended by 2026-12-18-batch-02, LLR-5960.1) |
| LLR-5723.3 | active | active (amended by 2026-12-18-batch-02, LLR-5960.1/LLR-5961.1) |
| HLR-5724 | active | active (amended by 2026-12-18-batch-02, LLR-5961.2) |
| LLR-5724.2 | active | active (amended by 2026-12-18-batch-02, LLR-5961.2) |
| LLR-5724.4 | active | active (amended by 2026-12-18-batch-02, LLR-5961.3) |
| LLR-5726.2 | active | active (amended by 2026-12-18-batch-02, LLR-5961.4) |
| LLR-5735.3 | active | active (amended by 2026-12-18-batch-02, LLR-5961.5) |
| LLR-5851.3 | active | active (amended by 2026-12-18-batch-02, LLR-5902.3) |
| LLR-5719.4 | active | active (amended by 2026-12-18-batch-02, LLR-5912.2) |
| LLR-5848.3 | active | active (amended by 2026-12-18-batch-02, LLR-5913.1/LLR-5918.1) |
| HLR-2206 | active | active (amended by 2026-12-18-batch-02, LLR-5915.1/LLR-5915.3) |
| LLR-2206.1 | active | active (amended by 2026-12-18-batch-02, LLR-5915.1/LLR-5915.3) |
| LLR-3101.1 | active | active (amended by 2026-12-18-batch-02, LLR-5984.1/LLR-5984.7) |
| LLR-3102.1 | active | active (amended by 2026-12-18-batch-02, LLR-5987.1) |
| HLR-3103 | active | active (amended by 2026-12-18-batch-02, LLR-5987.3) |
| LLR-3103.1 | active | active (amended by 2026-12-18-batch-02, LLR-5987.3) |
| LLR-3104.1 | active | active (amended by 2026-12-18-batch-02, HLR-5985/HLR-5986) |
| HLR-3102 | active | active (amended by 2026-12-18-batch-02, LLR-5987.1) |
| LLR-3106.1 | active | active (amended by 2026-12-18-batch-02, LLR-5987.4) |

## Listed but not amended

The text of each row below stays true after the batch, so the row is unchanged.

- **incR0a's «Checked and left unchanged»:** HLR-1603, LLR-1603.1, LLR-1104.1, LLR-5808.4,
  LLR-5840.6, LLR-5639.1, HLR-202, HLR-2204, HLR-2401, HLR-2504, HLR-2606, LLR-2606.1,
  LLR-1001.2, LLR-1301.2, LLR-3107.1, LLR-5659.1–.5, LLR-4407.24/25.
- **incR0b's «Checked and left unchanged»:** LLR-5712.2 (`silent_days` stays calendar days and
  decides who is silent; the count shown is LLR-5960.1's), LLR-5806.1–.4, LLR-5807.1–.3,
  LLR-5804.4, LLR-5810.5, LLR-5724.1, LLR-1603.1, LLR-1104.1, LLR-5842.1, LLR-5844.4/.5,
  HLR-5411, HLR-5413.
- **incR2's «None. Checked and left unchanged»:** HLR-5822/LLR-5822.1–.6, LLR-5823.6,
  HLR-5712/LLR-5712.1–.2, LLR-4304.2, LLR-5112.8, LLR-5729.4, HLR-5121/LLR-5121.3.
- **incR3a's table:**
  - **LLR-5808.4** is listed for «KEYMAP has 76 rows» → 77 with `r`. The canon statement holds no
    row count («list `y` `Notices` in the `?` key map's global keys, in the palette and in the
    README's `## Keys` table, never on the key bar»); the count lives in its tests
    (`test_tray_keys.py` TC-6646, `test_quick_add.py:1620`, `test_stage_gantt_keys.py:485`),
    re-baselined by R-E1-R3-6. Unchanged.
  - **LLR-1603.2** «checked: unchanged» (`r Postmortem` keeps 3 rows at content 103 and 4 at 69);
    it is amended once, by incR0a.
  - **LLR-5903.7** is a batch-9 row: its amendment is composed into the added statement (above).
- **incR1 §7:** F-4, F-5 and F-6 name no canon row (LLR-5920.1–.7, LLR-5917.1 and LLR-5918.4 are
  new); LLR-4304.12 (the added list's guard) stays as defence in depth.
- **Checked by the fold, beyond the tables:**
  - **HLR-3101** («build both from one extraction of the loaded boards, people and milestone
    classes … the CLI report shall stay as it is») stays true: the extraction now also reads the
    history files (LLR-3101.1 as amended), and the CLI's behaviour is unchanged but for
    LLR-5985.8's new error arm.
  - **LLR-3107.4** and **LLR-4101.2** (a write raising `OSError` → the notice / exit 1) stay true;
    the `UnicodeError` arm is LLR-5982.7's and LLR-5985.8's.
  - **LLR-5729.4** (hostile edge days on the stage gantt) is not the flow view's row; the flow
    view's edge-day rule is composed into LLR-5921.3 (judgment call 1).
  - No canon row names `CommandPalette`, `OptionList`, `palette_commands`, `KIND_WORDS`,
    `Key.words` or `TOP_KEYS` (the law-guard rulings R-E4-B9-4..8 pin no canon literal);
    LLR-202.2's `#palette-input:focus` is amended above.

## Pending case rows and record notes (where they went)

The case rows live in each increment's `02-test-cases-*.md`, as batch 8's E5 rows did; the canon
holds statements only.
- **R-E4-B9-12, the E4 mutfix tests** (6 tests for 7 survivors; 5920.5 and 5920.5#b share one):
  - `incR0a/02-test-cases-R0a.md`: LLR-5902.6/2 →
    `test_palette_seat_units.py::test_tc_7011_spaces_search_direct`;
  - `incR0b/02-test-cases-R0b.md`: LLR-5960.8/2 →
    `test_roadblock_workdays.py::test_tc_7067_recount_with_the_panel_open`;
  - `incR1/02-test-cases-R1.md`: LLR-5914.2/2 (`test_history_models.py::test_tc_7123_one_entry_leaves_one_arrives`),
    LLR-5915.2/2 (`test_history_moves.py::test_tc_7125_task_move_between_two_projects`),
    LLR-5920.5/4 (`test_history_log.py::test_tc_7149_too_deep_under_the_line_bound`),
    LLR-5922.2/2 (`test_history_log.py::test_tc_7156_unknown_kind_whose_fields_pass`).
  - LLR-5909.5 needs no row: its mutant is killed by TC-7038 and AT-5909 (R-E4-B9-12).
- **R-E4-B9-14, R3b's six call-site tests** under LLR-5984.7: `incR3b/02-test-cases-R3b.md`
  LLR-5984.7/4–/9 (`test_postmortem_report.py::test_tc_7493_call_site_h_deck_only`, `_h_workspace`,
  `_h_both`, `_present_x`, `_cli_deck`, `_cli_workspace`).
- Each touched case file ends with a one-paragraph note of the rows added and its new total
  (R0a 78, R0b 52, R1 201, R3b 89).
- **LLR-5911.2 «`when_strip` writes 3 lines» (R-E4-B9-1):** the statement holds no count, so the
  canon row is unchanged; the threshold in `incR1/01-requirements.md` now reads
  «`routes.when_strip` (3 lines: the default cascade moves Checkout too, R-E4-B9-1, as the
  regenerated examples read)», which `incR1/examples/examples.json` confirms (3 lines).
- **LLR-5851.3 «New project / Projects» (R-E4-B9-I1):** amended in the canon (above).
- **The E5 fixes' case rows** (LLR-5911.7/4–/6, LLR-5911.8/2, LLR-5983.6/1, LLR-5982.7/2,
  LLR-5973.6/3, LLR-5985.4/6, LLR-5985.7/1, LLR-5985.8/1) were already added by the E5 fix pass.
- **No case row for LLR-5921.3's composed clause:** its tests sit in `tests/test_flow_view.py`,
  outside R1's slice; the canon row names them (judgment call 1).

## Ambiguous / judgment calls

1. **Where the flow view's two fixes land (R-E5-B9-1, R-E4-B9-16 F2).** No canon row was
   dedicated to the flow view's reading of `history.jsonl` before this batch; the one that is
   now is incR1's LLR-5921.3 («draw the flow view … over a history file holding kind lines exactly
   as over the same file without them»). R-E5-B9-1 rules «an amendment of the FLOW view's canon
   rows … with its test», so the UTC-offset clause is composed into LLR-5921.3, naming its tests.
   R-E4-B9-16 F2 (the heatmap's `OverflowError` on `9999-12-31`, a 1.7 s walk on `0001-01-01`)
   was ruled at E4 with no requirement text; it is the same row's kind of promise («never raises
   on a hostile history day»), so its clause joins the same composed statement rather than staying
   untraced. Neither gets a case row in incR1's table, because `views.py` is outside R1's slice
   (the E5 record's own reason for not placing it there). The conductor may instead want a
   canon-only id; the text is ready to move.
2. **LLR-5903.7** is folded with incR3a's amendment of it; incR0a's file keeps the pre-R3a text
   (the conductor may copy the clause there).
3. **US-5901** is folded once (one story, two increments), as batch 8 folded US-5809/US-5810.
4. **Two incR3b rows beyond its table** are amended because the batch makes them false or
   incomplete:
   - **LLR-3106.1** says «never innerHTML — with exactly one exception: the server-built
     notes_html». The page now also sets the postmortem part's server-built `html` with
     `innerHTML` (`report_workspace.py:769`, `:786`). incR3b's LLR-3102.1 row names exactly this
     («the docstring exception … gains the postmortem part's server-built `html`»,
     LLR-5987.4), but the canon holds that exception in LLR-3106.1, not LLR-3102.1, so the
     clause is applied there. The «Section toggles» half of that row is applied to LLR-3102.1.
   - **HLR-3102** lists «Section toggles (gantt, table, notes, milestones)»; with a postmortem
     part the bar has a fifth toggle, which LLR-3102.1 (amended) names.
5. **LLR-3101.1** gains `postmortem=True` in its signature beside the table's two clauses: the
   row states the signature, and the shipped code is
   `extract(…, project: str | None = None, postmortem: bool = True)` (`report_html.py:102-103`).
6. **HLR-2206 and LLR-2206.1** (incR1 F-3) quote no exact replacement text; their clauses are
   written from F-3 and LLR-5915.1–.3 («the project's kind lines follow it, with or without a
   task; one `board` record closes the target's lines»).
7. **LLR-1603.2** was listed as stale in batch 8's backlog; incR0a's table replaces it whole with
   the measured rows (`global.*.rows_r0a`), so that backlog item is closed by this fold.
8. **The R1 status suffix** names the new requirement that changes each row (LLR-5912.2,
   LLR-5913.1/LLR-5918.1, LLR-5915.1/LLR-5915.3); incR1 §7 names them per finding.

## Fold check

```
canon lines: 2231 -> 2596 (+365)
US/HLR/LLR rows: 2204 -> 2569 (+365: 8 US + 59 HLR + 298 LLR)
rows added: 365 unique: True; none already in the canon: True
pre-existing rows changed: 29 (29 amended + 0 superseded); changed but not listed: none; listed but unchanged: none
rows not ending ' |': 0 ; column split not 4: 0
rows holding a control character: 0 ; file ends with one newline: True
new rows contiguous at the end: True (from line 2232)
statements left with '**' or '*(': 0
pipes escaped in added: 5 ; in amended: 0
```

The scripts (`extract.py`, `fold.py`, outside the worktree under `$HOME/.cache/b9-fold/`) read the
six requirement files with the definition forms above and asserted, for every substring
amendment, that its old clause occurs exactly once in the row.

## trace_check

The batch's requirement files are the six split files. The glob
`.dev-flow/2026-12-18-batch-02/inc*/01-requirements.md` also matches the two pre-split stubs
`incR0/` and `incR3/`, which define no requirement and have no `04-validation.md`: they add two
EVID gaps and nothing else. Use the six files:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-02/incR0a/01-requirements.md .dev-flow/2026-12-18-batch-02/incR0b/01-requirements.md .dev-flow/2026-12-18-batch-02/incR1/01-requirements.md .dev-flow/2026-12-18-batch-02/incR2/01-requirements.md .dev-flow/2026-12-18-batch-02/incR3a/01-requirements.md .dev-flow/2026-12-18-batch-02/incR3b/01-requirements.md --base 6c7221d --src taskboard --canon REQUIREMENTS.md
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

(Run once the six `04-validation.md` existed, uncommitted; a run while they were being written
gave only the EVID gap of the missing ones.) Before the fold the same
run gave 356 CANON gaps and 1 CASE gap (`R-E4-B9-17`, a ruling id that `incR3a`'s E5 note opened
a bold line with; reworded by the batch-end validation worker). The 355 active requirements are the 357 folded
HLR/LLR less the 2 withdrawn. The batch-end `evidence/batch-end-trace-check.txt` records
the same run, written by the batch-end validation worker.
