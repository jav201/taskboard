# Batch-end canon fold — batch 2026-12-18-batch-01

The batch's US/HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the batch
changes are rewritten to their new truth. The four increments are folded in the order they ran
(incP0, incP1, incP2, incP3), each with its US rows, then its HLRs in id order, then its LLRs in
id order, after the last row of `2026-12-17-batch-03` (LLR-5739.3). Every listed id of every row
of each increment's "Amended (or superseded) canon requirements" table was handled — amended or
superseded below, or left unchanged with its reason under "Listed but not amended". The tables
were read by eye, every id of each row: `trace_check` reads only the first id of a table row.

**Departure from batch 7:** batch 7 folded no US rows (the canon held only US-3001). The
conductor's brief for this batch asks for "new rows for US/HLR/LLR", so the ten US stories are
folded too, as `| US-58nn | <story> (commission US-Pn-n) | 2026-12-18-batch-01 | active |`.

## Counts

- Rows added: 273 = 10 US + 37 HLR + 226 LLR (225 active, 1 withdrawn).
  - incP0 = 3 US + 13 HLR + 69 LLR = 85. Requirements 82 — matches its `## 8. Counts` E5 note
    ("69 LLR, 82 requirements"; the first paragraph's 68/81 predates LLR-5810.8).
  - incP1 = 4 US + 10 HLR + 72 LLR = 86. Requirements 82 — matches its `## 8. Counts` E5 note
    ("72 LLR, 82 requirements"; the first paragraph's 71/81 predates LLR-5820.15).
  - incP2 = 3 US + 9 HLR + 55 LLR = 67. Requirements 64 — matches its `## 8. Counts`.
  - incP3 = 0 US + 5 HLR + 30 LLR = 35. Requirements 34 active + LLR-5849.3 withdrawn — matches
    its `## 7. Counts`. Its US-5809 and US-5810 are the same stories incP2 defines (the E3 split,
    R-E3-B8-1); they are folded once, under incP2, with a note naming both increments' halves.
- LLR-5849.3 is folded with its withdrawn text and status `withdrawn`, as the canon folds
  withdrawn ids (LLR-4304.16, LLR-4403.30/.31, LLR-4407.26/.30).
- Rows amended: 44 (31 incP0, 5 incP1, 2 incP2, 6 incP3). LLR-5624.5 is amended once, carrying
  both incP2's `p` half and incP3's `Q` half; it is counted under incP2.
- Rows superseded: 6 (all incP0).

The added statements are the increment files' statements verbatim, after every E1/E3/E4/E5
amendment written into them (R-OWN-8-1..3, R-E3-B8-1..9, R-E4-B8-13 `Phase 2 ~` in
LLR-5844.7, R-E4-B8-25's refusals in LLR-5813.2, E5-B8-3/4/5/6 in LLR-5810.8, LLR-5820.15,
LLR-5847.3). The extraction rule is batch 7's:
- a `### HLR-…` block's `**Statement:**`, or an `- **LLR-… — …**` bullet up to its first
  sub-bullet;
- continuation lines joined with one space;
- the `**` bold markers and the EARS kind label dropped. Eighteen LLRs carry the whole statement
  in bold with no kind label (LLR-5840.2–.5, 5844.3, 5845.5, 5846.1, .2, .4, 5848.6,
  5849.1–.5, 5850.3, .5, 5851.4); their text is taken whole;
- trailing italic provenance notes `*(…)*` dropped — none occurs in these files. Inline
  non-italic provenance (`(R-E3-B8-3, E3-P0-4)`, `(E3-P0-14)`, the leading `(E5, E5-B8-5)` of
  LLR-5810.8 and `(E5, E5-B8-6)` of LLR-5820.15) is kept verbatim, as batch 7 kept it.

**Three statements are composed with their E5 clause.** E5 wrote these fixes as threshold
sub-bullets, not into the statement, so a verbatim fold would leave the canon without the fixed
contract:
- **LLR-5806.5** gains «a repaint after no change recounts nothing — the board as last counted
  is held as its object, its write count (`Board.writes`, …), TODAY and each project's identity,
  archive flag and entry list (E5-B8-1)».
- **LLR-5813.2** gains «the target's path matched to the registry by `boards._key` — one
  spelling per file: absolute, resolved, case-normalised on Windows (E5-B8-4)».
- **LLR-5820.14** gains «the rewrite never changes the line's kind: when the result would read
  as another kind — a solo stage named `by …` or `- …` … — the line comes back unchanged
  (E5-B8-3)».

The other E5 threshold additions (LLR-5841.8, 5843.5, 5844.8, 5845.4, 5846.4: R-E4-B8-26's
mutant gaps and E5-B8-3 through LLR-5820.14) strengthen tests and change no contract; their
statements are folded as written.

Pipe escaping: 10 literal `|` escaped as `\|` in the added rows — LLR-5801.3
(`("stage"|"entry", …)`), HLR-5820 (4: `[N|Nd|Nw|~]`, `|`), LLR-5820.6, LLR-5820.14 (2),
LLR-5821.5 and US-5804 (`| step`). None in the amended rows.

## Amended rows

Old and new text are the changed clause with its surrounding words (`…` marks cut text); rows
marked "(whole statement)" or longer than a clause are given whole. The whole statement of each
row is in `REQUIREMENTS.md`. Rows are in increment order, each increment's in the order of its
table.

| Id | Old | New | Why |
|---|---|---|---|
| HLR-5731 | The system shall show one follow-up warning notice at the start of the application — after the first active board is started, while the boards home is not on the screen stack, when at least one active board holds a roadblock without follow-up — and never again for the rest of that start. | The system shall show one start toast row (LLR-5807.1) at the start of the application — after the first active board is started, while the boards home is not on the screen stack, when at least one active board holds a roadblock without follow-up — and never again for the rest of that run. | P0 — incP0 table (R-E1-P0-1) — the start notice becomes one start toast row (LLR-5807.1), the counter and the tray's first group (whole statement) |
| LLR-5731.2 | While the boards home is on the screen stack at start, the system shall show no follow-up notice and read no other active board's file for it. | While the boards home is on the screen stack at start, the system shall show no start toast and read no other active board's file for it or for the live groups. | P0 — incP0 table — the home rule now also covers the live groups' read (whole statement) |
| LLR-5731.3 | While the application session has already evaluated the follow-up notice at its start, the system shall not show it again — not on a board switch, not on `B`, and not on opening another board. | While the application run has already evaluated the start toast, the system shall not show it again — not on a board switch, not on `B`, not on opening another board. | P0 — incP0 table — once per run, for the start toast (whole statement) |
| LLR-5732.3 | While the notice lists roadblocks without follow-up, the system shall list them in the order of active boards (registry order, an unlisted open board last), each board's projects in board order, each project's entries in stored order. | The system shall list the live groups' roadblocks (LLR-5806.1, .2) in the order of active boards (registry order, an unlisted open board last), each board's projects in board order, each project's entries in stored order. | P0 — incP0 table (R-E1-P0-9) — the canon order kept for the live groups' G1 rows (whole statement) |
| HLR-5733 | The system shall read every active board read-only, name each missing or unreadable board (a path that is not a regular file included, never opened) in the notice, cap the listed roadblocks at 8 with an elision line, and cut every notice line to the toast content width with `…` on a glyph boundary. | The system shall read every active board read-only for the live groups and name each missing or unreadable board (a path that is not a regular file included, never opened) as a G1 row (LLR-5806.3), with no row cap and no toast-width cut (LLR-5811.3, LLR-5802.6). | P0 — incP0 table — G1 rows name the bad boards; the 8-row cap and the toast-width cut are gone (the table's sentence «are gone» written as «with no row cap and no toast-width cut») (whole statement) |
| LLR-5733.1 | … When the notice is built at start, … | … When the live groups are read (LLR-5806.4), … | P0 — incP0 table — «When the notice is built at start» → «When the live groups are read (LLR-5806.4)»; the rest stands |
| LLR-5733.2 | … when the notice of HLR-5731 is shown, then the system shall name it `<name>: file missing` on its own message line after the roadblock lines and before the footer, … | … when the live groups are read (LLR-5806.4), then the system shall name it `<name>: file missing` as a G1 row after the roadblock rows (LLR-5806.3), … | P0 — incP0 table (→ LLR-5806.3) — the `file missing` line becomes a G1 row after the roadblock rows; no footer to stand before |
| LLR-5733.3 | … when the notice of HLR-5731 is shown, then the system shall name it `<name>: file unreadable` on its own message line after the roadblock lines and before the footer, … | … when the live groups are read (LLR-5806.4), then the system shall name it `<name>: file unreadable` as a G1 row after the roadblock rows (LLR-5806.3), … | P0 — incP0 table (→ LLR-5806.3) — the `file unreadable` line becomes a G1 row after the roadblock rows; no footer to stand before |
| LLR-5733.6 | (text unchanged) | (text unchanged; status note: its scope is the live groups' read; text unchanged) | P0 — incP0 table — «its scope is the live groups' read; text unchanged»: the text is kept and the status names the scope |
| LLR-5738.3 | … in a notice line, entry row or deck row … | … in a toast row, panel row, entry row or deck row … | P0 — incP0 table — «notice line» reads «toast row and panel row» (LLR-5802.4) |
| LLR-5738.4 | … every notice line, entry row, rule and deck row … | … every toast row, panel row, entry row, rule and deck row … | P0 — incP0 table — «notice line» reads «toast row and panel row» (LLR-5802.6) |
| LLR-5739.3 | … keep the shipped start behaviour (home first, start-up modals, status line, main views, `H` reports) unchanged. … | … keep the shipped start behaviour (home first, start-up modals, main views, `H` reports) unchanged, the status line carrying the counter of HLR-5804. … | P0 — incP0 table — the status line carries the counter of HLR-5804 |
| HLR-2708 | … also shows the follow-up notice once when a roadblock without follow-up exists (LLR-5731.1) … | … also shows the start toast of LLR-5807.1 once when a roadblock without follow-up exists … | P0 — incP0 table — «the one follow-up notice of LLR-5731.1» → «the start toast of LLR-5807.1» (HLR-2708's own wording of the clause) |
| LLR-2708.1 | … the one follow-up notice of LLR-5731.1 … | … the start toast of LLR-5807.1 … | P0 — incP0 table — «the one follow-up notice of LLR-5731.1» → «the start toast of LLR-5807.1» |
| HLR-401 | … colons included — and shall keep the screen running. … | … colons included — in the one-line form of LLR-5802.4, cut with `…` only when wider than its room, and shall keep the screen running. … | P0 — incP0 table (R-E1-P0-4) — notification text in the one-line form, cut only when wider than its room |
| LLR-401.2 | … so that the toast shows the text as written … | … so that the toast row and the panel row show the text as written … | P0 — incP0 table — the toast row and the panel row show the text as written |
| LLR-202.2 | … with no `#2dd4bf` accent, `#f43f5e` over or `#fbbf24` soon span on the `#0b0f17` statusbar; … | … with no `#2dd4bf` accent on the `#0b0f17` statusbar, and no `#f43f5e` over or `#fbbf24` soon span on it but the counter's `▲ <N> without follow-up` (over, LLR-5804.4) and the toast row's severity `▌`/glyph (LLR-5803.6); … | P0 — incP0 table (R-E1-P0-5) — the counter's over span and the toast row's severity mark are the two allowed spans on the statusbar |
| LLR-5671.4 | … and no `#2dd4bf` accent, `#f43f5e` over or `#fbbf24` soon span on the `#0b0f17` statusbar. … | … and no `#2dd4bf` accent on the `#0b0f17` statusbar, and no `#f43f5e` over or `#fbbf24` soon span on it but the counter's `▲ <N> without follow-up` (over, LLR-5804.4) and the toast row's severity `▌`/glyph (LLR-5803.6). … | P0 — incP0 table (R-E1-P0-5) — same as LLR-202.2 |
| HLR-5671 | … inside the bottom statusbar, blank while no outcome is set, in `ink` with the suffix in `mut`, leaving the clock row and the key bar as shipped. … | … inside the bottom statusbar, its row carrying the counter in its own span `#counter` at its right end (HLR-5804, LLR-5804.3), the outcome blank while no outcome is set, in `ink` with the suffix in `mut`, leaving the clock row (but the toast row's cells for its 6 s, LLR-5803.1) and the key bar as shipped. … | P0 — incP0 table (R-E3-B8-3) — the counter's own span on the status line's row; the clock row keeps its cells but the toast row's for 6 s (the same table's LLR-5671.5) |
| LLR-5671.3 | While no outcome is set, the system shall leave the status line blank and keep its row (content height 1) in the statusbar. | While no outcome is set, the system shall leave `#statusline` blank and keep its row (content height 1) in the statusbar, the counter span `#counter` showing alone at the row's right end and not displayed when the counter is empty (HLR-5804, LLR-5804.3). | P0 — incP0 table (R-E3-B8-3) — `#statusline` blank, the counter span alone, not displayed when empty (whole statement) |
| LLR-5671.2 | The system shall give the status line height 1 and one cell of horizontal padding on each side, so its content width is the screen width minus 2 cells (at 196, 194, 118 and 80 columns: `examples.json` `widths.*.content` = 194, 192, 116, 78). | The system shall give the status line's row height 1 and one cell of horizontal padding on each side, so the row's content width is the screen width minus 2 cells (194, 192, 116, 78 at 196, 194, 118, 80), shared by `#statusline` and the counter span `#counter`; `#statusline`'s own content width is the outcome room of LLR-5804.3. | P0 — incP0 table (R-E3-B8-3) — the row's content width is shared by `#statusline` and `#counter` (whole statement) |
| LLR-5671.5 | … the system shall keep the ribbon clock row and the key bar row as shipped on the post-incS1 tree: … | … the system shall keep the ribbon clock row — except the toast row's cells for its 6 s (LLR-5803.1, LLR-5803.7) — and the key bar row as shipped on the post-incS1 tree: … | P0 — incP0 table — the clock row as shipped, except the toast row's cells for its 6 s (LLR-5803.1, .7) |
| HLR-5674 | … as a notice through `notify`, leaving the status line untouched, and shall never draw a notification on the status line except through `say_outcome`. … | … as a notice through `notify`, leaving the status line's outcome untouched — the counter of HLR-5804, in its own span, counts the notice — and shall never draw a notification in the outcome except through `say_outcome`. … | P0 — incP0 table (E3-P0-6) — the counter counts the notice; nothing drawn in the outcome |
| LLR-5674.1 | … drawing nothing on the status line for it. … | … drawing nothing in the status line's outcome for it; the counter of HLR-5804 counts it. … | P0 — incP0 table (E3-P0-6) |
| LLR-5674.2 | … drawing nothing on the status line for it. … | … drawing nothing in the status line's outcome for it; the counter of HLR-5804 counts it. … | P0 — incP0 table (E3-P0-6) |
| LLR-5674.3 | … leaving the main status line unchanged. … | … leaving the main status line's outcome unchanged; the counter of HLR-5804 counts them. … | P0 — incP0 table (E3-P0-6) |
| LLR-5675.1 | … fits the status line's content width, … | … fits the outcome room of LLR-5804.3, … | P0 — incP0 table (E3-P0-6) — the outcome room of LLR-5804.3 |
| LLR-5675.3 | … is wider than the content width, then the system shall cut it to the content width with … | … is wider than the outcome room of LLR-5804.3, then the system shall cut it to the outcome room with … | P0 — incP0 table (E3-P0-6) — the outcome room of LLR-5804.3 (both occurrences) |
| LLR-5677.1 | … the status-line outcome room (screen width - 11, i.e. content width - 9) … | … the outcome room of LLR-5804.3, less 9 (LLR-5804.6) … | P0 — incP0 table (E3-P0-5, E3-P0-6) — the ladder's room beside the counter (LLR-5804.6) |
| LLR-701.3 | … the status-line outcome room (screen width - 11, i.e. content width - 9) … | … the outcome room of LLR-5804.3, less 9 (LLR-5804.6) … | P0 — incP0 table (E3-P0-5; the corrector's addition, `e3-corrections.md` item 7) — the same room rule as LLR-5677.1 |
| LLR-5015.5 | … the status line's outcome room (screen width - 11, i.e. content width - 9) … | … the outcome room of LLR-5804.3, less 9 (LLR-5804.6) … | P0 — incP0 table (E3-P0-5; the corrector's addition) — the same room rule as LLR-5677.1 |
| HLR-5701 | The system shall store a project's stages under its `stages` key and a task's stage under its `stage` key, both on a field of the model and written only when there is something to write, and read them through `models.project_stages(project)` and `models.task_stage(project, task)`, both total on any stored value, with a normalised `Stage` carrying `closed` (the ISO day it was set done, `None` otherwise). | The system shall store a project's stages under its `stages` key and a task's stage under its `stage` key, both on a field of the model and written only when there is something to write, and read them through `models.project_stages(project)` and `models.task_stage(project, task)`, both total on any stored value, with a normalised `Stage` carrying `closed` (the ISO day it was set done, `None` otherwise) and `solo` (true only for a stored JSON `true`, written only when true; HLR-5828). | P1 — incP1 table — `Stage` carries `solo` (HLR-5828) |
| LLR-5701.1 | When a project with stages is saved, the system shall write its `"stages"` list of normalised stage objects (keys `id`, `name`, `start`, `end`, `state`, `closed`, in that order) under the project's `stages` key only when non-empty, writing no `"stages"` key for a project with no stages. | When a project with stages is saved, the system shall write its `"stages"` list of normalised stage objects (keys `id`, `name`, `start`, `end`, `state`, `closed`, in that order, then `solo` only for a stage marked solo, LLR-5828.2) under the project's `stages` key only when non-empty, writing no `"stages"` key for a project with no stages. | P1 — incP1 table — `solo` written after `closed`, only when true (LLR-5828.2) (whole statement) |
| LLR-5701.3 | The system shall read a project's stages through `models.project_stages(project)` as a tuple of normalised `Stage` values (each carrying its `closed` day) in stored order with duplicate ids removed (first kept), returning `()` when the project is in the readers' rejection set (`None`, `str`, `int`, `float`, `bool`, `list`, `tuple`, `dict`) or holds no readable value, and reading any other object's `stages` attribute, else a legacy `extra["stages"]` value only when the attribute is absent, never when the field is present and empty. | The system shall read a project's stages through `models.project_stages(project)` as a tuple of normalised `Stage` values (each carrying its `closed` day and its `solo` mark, LLR-5828.1) in stored order with duplicate ids removed (first kept), returning `()` when the project is in the readers' rejection set (`None`, `str`, `int`, `float`, `bool`, `list`, `tuple`, `dict`) or holds no readable value, and reading any other object's `stages` attribute, else a legacy `extra["stages"]` value only when the attribute is absent, never when the field is present and empty. | P1 — incP1 table — each stage carries its `solo` mark (LLR-5828.1) |
| LLR-5701.5 | If a new project entry comes from a teammate's `team.json`, then the system shall read its stages through the same loading rule (`Project.from_dict`), giving the synced project its normalised stages. | If a new project entry comes from a teammate's `team.json`, then the system shall read its stages through the same loading rule (`Project.from_dict`), giving the synced project its normalised stages, `solo` included (LLR-5828.4). | P1 — incP1 table — a synced project's stages keep `solo` (LLR-5828.4) (whole statement) |
| LLR-5706.2 | When `alt+s` saves an existing project, the system shall replace the project's stages with the draft's stages (existing ids preserved on rename, order as listed, each stage's `closed` stamped or cleared per LLR-5706.5), keep every other project field unchanged, and clear the stage of every task of that project whose stage id names no stage in the saved list while keeping the stage of tasks whose id is still present and of stage-less tasks `None`, saving the board and pushing no undo entry. | When `alt+s` saves an existing project, the system shall replace the project's stages with the draft's stages (existing ids preserved on rename, each kept id keeping its stored `solo` mark, LLR-5828.5, order as listed, each stage's `closed` stamped or cleared per LLR-5706.5), keep every other project field unchanged, and clear the stage of every task of that project whose stage id names no stage in the saved list while keeping the stage of tasks whose id is still present and of stage-less tasks `None`, saving the board and pushing no undo entry. | P1 — incP1 table — a kept id keeps its stored `solo` on a form save (LLR-5828.5) |
| LLR-5624.5 | … (`a`, `p`, `P`, `f`, `X`, `O`, `L`, `I`, `K`/`shift+↑`, `J`/`shift+↓`) … | … (`a`, `p` with the verb `Plan` (LLR-5840.5), `Q` with the verb `New project` (LLR-5851.4), `P`, `f`, `X`, `O`, `L`, `I`, `K`/`shift+↑`, `J`/`shift+↓`) … | P2+P3 — incP2 table (`p`, verb `Plan`, LLR-5840.5) and incP3 table (`Q`, verb `New project`, LLR-5851.4) — one row, both halves |
| LLR-5722.2 | … no bar cell for a stage whose start or end is absent or unparsable. … | … no bar cell for a stage whose start or end is absent or unparsable; the one bar drawing takes a fill — `━` on the stage gantt (unchanged), `╍` for the Plan's estimated size (LLR-5842.1, LLR-5842.9). … | P2 — incP2 table — the one bar drawing takes a fill: `━` stage gantt, `╍` the Plan's estimated size |
| LLR-5604.1 | … for a new project with `p` or … | … for a new project with `Q` or … | P3 — incP3 table — the new form opens with `Q` |
| LLR-5607.1 | … `p` opens the new form … | … `Q` opens the new form … | P3 — incP3 table — «`p` opens the new form» reads «`Q` opens the new form» |
| LLR-5607.3 | … keep the shipped `p` (new project), `P` (projects list) … | … keep `Q` (new project), `p` (the Plan, LLR-5840.1), `P` (projects list) … | P3 — incP3 table — `Q` (new project) and `p` (the Plan, LLR-5840.1) |
| LLR-5704.1 | … for a new project with `p` or … | … for a new project with `Q` or … | P3 — incP3 table — the new form opens with `Q` (the table quotes «new (`p`)», which is LLR-5704.8's wording; LLR-5704.1 says «for a new project with `p`») |
| LLR-5704.8 | … new (`p`) … | … new (`Q`) … | P3 — incP3 table — «new (`p`)» reads «new (`Q`)» (the table quotes «`p` opens the new form», which is not in this row) |
| LLR-5708.2 | … `p` opens the new form … | … `Q` opens the new form … | P3 — incP3 table — «`p` opens the new form» reads «`Q` opens the new form» |

## Superseded rows

Each keeps its statement; its status names the successor, the batch and the reason, in the
canon's form (`superseded by HLR-305 (2026-10-02-batch-03, D-301/D-313)`).

| Id | Old statement | Status now | Why |
|---|---|---|---|
| LLR-5731.1 | When the first active board is started (at mount with a single active board or `--open`, or when the boards home is left onto a board) and at least one active board holds a roadblock without follow-up as of today, the system shall show one warning toast with the notice of HLR-5732, `severity="warning"`, `markup=False`, timeout 60 seconds, and with no silent roadblock anywhere show none. | superseded by LLR-5807.1, LLR-5807.2 (2026-12-18-batch-01, R-E1-P0-1: the 60-s warning toast with the notice of HLR-5732 is gone) | P0 — incP0 table |
| HLR-5732 | The system shall title the notice with the plural-aware count, list each roadblock without follow-up on one line `«<text>» · <owner text> · <N>d · <project>` in active-board order, project order and stored entry order, and end its message with the fixed footer. | superseded by HLR-5810 (2026-12-18-batch-01, no title, message lines or footer: the panel's G1 rows carry text, owner, days, stage, project and board) | P0 — incP0 table |
| LLR-5732.1 | When the notice is shown for `N` roadblocks without follow-up, the system shall title it `<N> roadblock without follow-up` for `N = 1` and `<N> roadblocks without follow-up` otherwise, and draw `3 opens the gantt · # every board shows them all` as its last message line. | superseded by HLR-5810, LLR-5810.1, LLR-5810.2 (2026-12-18-batch-01, no notice title and no footer: `3 opens the gantt · # every board shows them all` is gone) | P0 — incP0 table (the table names no successor; HLR-5810, LLR-5810.1 and .2 draw the panel's title row and group rules) |
| LLR-5732.2 | While the notice lists a roadblock without follow-up, the system shall draw its line as `«<text>» · <owner text> · <N>d · <project>`, with `<owner text>` `@<handle>` when the roadblock has an owner and `no owner` otherwise, `<N>` its silent days and `<project>` its project's name. | superseded by LLR-5810.3 (2026-12-18-batch-01, the line `«<text>» · <owner text> · <N>d · <project>` becomes the two-line roadblock row) | P0 — incP0 table |
| LLR-5733.4 | If more than 8 roadblocks without follow-up exist across the active boards, then the system shall list the first 8 in the order of LLR-5732.3 followed by one line `… +<K> more` with `<K>` the number left out. | superseded by LLR-5811.3 (2026-12-18-batch-01, no 8-row cap: the panel lists every row and scrolls) | P0 — incP0 table (the table names no successor; LLR-5811.3 is the scroll) |
| LLR-5733.5 | If a notice line is wider than the toast's content width at the terminal width, then the system shall cut it to that width with `…` as its last cell on a glyph boundary. | superseded by LLR-5803.4, LLR-5802.6 (2026-12-18-batch-01, no toolkit toast width: rows are cut to the toast room and the panel width) | P0 — incP0 table |

## Status notes

Every amended row keeps its prior status and gains `(amended by 2026-12-18-batch-01, <ids>)`;
LLR-5733.6's note also says "its scope is the live groups' read; text unchanged", as its table
row does.

| Id | Status before | Status after |
|---|---|---|
| HLR-5731 | active | active (amended by 2026-12-18-batch-01, HLR-5807/LLR-5807.1) |
| LLR-5731.1 | active | superseded by LLR-5807.1, LLR-5807.2 (2026-12-18-batch-01, R-E1-P0-1: the 60-s warning toast with the notice of HLR-5732 is gone) |
| LLR-5731.2 | active | active (amended by 2026-12-18-batch-01, LLR-5807.1/LLR-5806.4) |
| LLR-5731.3 | active | active (amended by 2026-12-18-batch-01, LLR-5807.1) |
| HLR-5732 | active | superseded by HLR-5810 (2026-12-18-batch-01, no title, message lines or footer: the panel's G1 rows carry text, owner, days, stage, project and board) |
| LLR-5732.1 | active | superseded by HLR-5810, LLR-5810.1, LLR-5810.2 (2026-12-18-batch-01, no notice title and no footer: `3 opens the gantt · # every board shows them all` is gone) |
| LLR-5732.2 | active | superseded by LLR-5810.3 (2026-12-18-batch-01, the line `«<text>» · <owner text> · <N>d · <project>` becomes the two-line roadblock row) |
| LLR-5732.3 | active | active (amended by 2026-12-18-batch-01, LLR-5806.1/LLR-5806.2) |
| HLR-5733 | active | active (amended by 2026-12-18-batch-01, HLR-5806/LLR-5806.3) |
| LLR-5733.1 | active | active (amended by 2026-12-18-batch-01, LLR-5806.4) |
| LLR-5733.2 | active | active (amended by 2026-12-18-batch-01, LLR-5806.3) |
| LLR-5733.3 | active | active (amended by 2026-12-18-batch-01, LLR-5806.3) |
| LLR-5733.4 | active | superseded by LLR-5811.3 (2026-12-18-batch-01, no 8-row cap: the panel lists every row and scrolls) |
| LLR-5733.5 | active | superseded by LLR-5803.4, LLR-5802.6 (2026-12-18-batch-01, no toolkit toast width: rows are cut to the toast room and the panel width) |
| LLR-5733.6 | active | active (amended by 2026-12-18-batch-01, LLR-5806.3/LLR-5806.4: its scope is the live groups' read; text unchanged) |
| LLR-5738.3 | active | active (amended by 2026-12-18-batch-01, LLR-5802.4) |
| LLR-5738.4 | active | active (amended by 2026-12-18-batch-01, LLR-5802.6) |
| LLR-5739.3 | active | active (amended by 2026-12-18-batch-01, HLR-5804) |
| HLR-2708 | active (amended by 2026-12-17-batch-03, HLR-5731/LLR-5731.1/LLR-5731.3) | active (amended by 2026-12-17-batch-03, HLR-5731/LLR-5731.1/LLR-5731.3) (amended by 2026-12-18-batch-01, LLR-5807.1) |
| LLR-2708.1 | active (amended by 2026-12-17-batch-03, LLR-5731.1) | active (amended by 2026-12-17-batch-03, LLR-5731.1) (amended by 2026-12-18-batch-01, LLR-5807.1) |
| HLR-401 | active | active (amended by 2026-12-18-batch-01, HLR-5802/LLR-5802.4/LLR-5802.6) |
| LLR-401.2 | active | active (amended by 2026-12-18-batch-01, LLR-5802.1) |
| LLR-202.2 | active (amended by 2026-12-17-batch-02, LLR-5671.4) | active (amended by 2026-12-17-batch-02, LLR-5671.4) (amended by 2026-12-18-batch-01, LLR-5804.4/LLR-5803.6) |
| LLR-5671.4 | active | active (amended by 2026-12-18-batch-01, LLR-5804.4/LLR-5803.6) |
| HLR-5671 | active | active (amended by 2026-12-18-batch-01, HLR-5804/LLR-5804.3) |
| LLR-5671.3 | active | active (amended by 2026-12-18-batch-01, LLR-5804.3) |
| LLR-5671.2 | active | active (amended by 2026-12-18-batch-01, LLR-5804.3) |
| LLR-5671.5 | active | active (amended by 2026-12-18-batch-01, LLR-5803.1/LLR-5803.7) |
| HLR-5674 | active | active (amended by 2026-12-18-batch-01, HLR-5804/HLR-5805) |
| LLR-5674.1 | active | active (amended by 2026-12-18-batch-01, HLR-5804) |
| LLR-5674.2 | active | active (amended by 2026-12-18-batch-01, HLR-5804) |
| LLR-5674.3 | active | active (amended by 2026-12-18-batch-01, HLR-5804) |
| LLR-5675.1 | active | active (amended by 2026-12-18-batch-01, LLR-5804.3) |
| LLR-5675.3 | active | active (amended by 2026-12-18-batch-01, LLR-5804.3) |
| LLR-5677.1 | active | active (amended by 2026-12-18-batch-01, LLR-5804.3/LLR-5804.6) |
| LLR-701.3 | active (amended by 2026-12-17-batch-02, LLR-5677.1/LLR-5675.2) | active (amended by 2026-12-17-batch-02, LLR-5677.1/LLR-5675.2) (amended by 2026-12-18-batch-01, LLR-5804.3/LLR-5804.6) |
| LLR-5015.5 | active (amended by 2026-12-17-batch-02, LLR-5677.1/LLR-5675.2) | active (amended by 2026-12-17-batch-02, LLR-5677.1/LLR-5675.2) (amended by 2026-12-18-batch-01, LLR-5804.3/LLR-5804.6) |
| HLR-5701 | active | active (amended by 2026-12-18-batch-01, HLR-5828) |
| LLR-5701.1 | active | active (amended by 2026-12-18-batch-01, LLR-5828.2) |
| LLR-5701.3 | active | active (amended by 2026-12-18-batch-01, LLR-5828.1) |
| LLR-5701.5 | active | active (amended by 2026-12-18-batch-01, LLR-5828.4) |
| LLR-5706.2 | active | active (amended by 2026-12-18-batch-01, LLR-5828.5) |
| LLR-5624.5 | active | active (amended by 2026-12-18-batch-01, LLR-5840.5/LLR-5851.4) |
| LLR-5722.2 | active | active (amended by 2026-12-18-batch-01, LLR-5842.1/LLR-5842.9) |
| LLR-5604.1 | active | active (amended by 2026-12-18-batch-01, HLR-5851/LLR-5851.1) |
| LLR-5607.1 | active | active (amended by 2026-12-18-batch-01, HLR-5851/LLR-5851.1) |
| LLR-5607.3 | active | active (amended by 2026-12-18-batch-01, HLR-5851/LLR-5851.1/LLR-5840.1) |
| LLR-5704.1 | active | active (amended by 2026-12-18-batch-01, HLR-5851/LLR-5851.1) |
| LLR-5704.8 | active (added at the batch end, R-BE-1) | active (added at the batch end, R-BE-1) (amended by 2026-12-18-batch-01, HLR-5851/LLR-5851.1) |
| LLR-5708.2 | active | active (amended by 2026-12-18-batch-01, HLR-5851/LLR-5851.1) |

## Listed but not amended

The text of each row below stays true after the batch, so the row is unchanged.

- **incP0's table:**
  - **HLR-5738** is listed with LLR-5738.3/.4 for «"notice line" reads "toast row and panel
    row"», but its text holds no "notice line" («… flatten whitespace before composing any line,
    measure and cut rows in display cells …»), which already covers the toast and panel rows.
    LLR-5738.3 and LLR-5738.4 are amended.
- **incP0's "checked and left unchanged":** LLR-2202.2 (the jump refusals of LLR-5813.1 are its
  "refusal where the board would be opened"; the row came with the CI fix `5b329ce` and is left as it is),
  HLR-2407/LLR-2407.1, LLR-1603.2, LLR-3107.4, LLR-4503.1, LLR-4503.4, LLR-4503.6, LLR-4503.7,
  HLR-5001/LLR-5001.1, I-S3-1 (not a canon row id); and, by E3 (E3-P0-6), HLR-5679/LLR-5679.1,
  HLR-5739/LLR-5739.1, HLR-5675/LLR-5675.2/.4/.5, LLR-5674.4.
- **incP1's "checked and left unchanged":** LLR-5701.2, .4, .6–.9, HLR-5702/LLR-5702.1–.9,
  LLR-5706.1, LLR-5706.6, HLR-5707/LLR-5707.2, HLR-5121/LLR-5121.1–.3, HLR-5111/HLR-5112,
  LLR-4403.1, LLR-5704.4/LLR-5706.4.
- **incP2's "checked and left unchanged":** LLR-4203.16, HLR-1603, HLR-201/HLR-202, HLR-401
  (amended by incP0 only), LLR-5729.4, LLR-2202.2.
- **incP3's "checked and left unchanged":** HLR-2409, LLR-4301.3, HLR-1603, HLR-5706,
  LLR-5701.4, LLR-4407.46/47.

## Ambiguous / judgment calls

1. **Listed but still true means unchanged** (batch 7's rule). Only a row the batch makes false
   or incomplete is amended.
2. **The three E5-composed statements** (LLR-5806.5, LLR-5813.2, LLR-5820.14), above. The
   increment files keep the clause in a threshold sub-bullet; the conductor may move it into the
   statement there too.
3. **HLR-5733's «The 8-row cap and the toast-width cut are gone»** is a reason, not EARS text;
   it is written as «with no row cap and no toast-width cut (LLR-5811.3, LLR-5802.6)».
4. **HLR-2708** does not hold the table's phrase «the one follow-up notice of LLR-5731.1»; its
   own clause «shows the follow-up notice once when a roadblock without follow-up exists
   (LLR-5731.1)» is rewritten to the start toast of LLR-5807.1. LLR-2708.1 holds the phrase.
5. **LLR-5739.3** keeps its head «shall show no follow-up notice» as the table's `…` keeps it;
   only the parenthesis and tail change. Read with HLR-5731, «follow-up notice» there is the
   start toast.
6. **HLR-5671 also gains the toast row's exception on the clock row** («leaving the clock row
   (but the toast row's cells for its 6 s, LLR-5803.1) and the key bar as shipped»): without it
   the HLR contradicts the same table's LLR-5671.5. The table gives only the counter clause.
7. **incP3's `LLR-5704.1` and `LLR-5704.8` rows quote each other's phrase.** LLR-5704.1 says «for
   a new project with `p`» and LLR-5704.8 says «new (`p`)»; the intent (`p` → `Q` for the new
   form) is applied to each row's own wording.
8. **LLR-5732.1 and LLR-5733.4** are superseded with no successor named in the table; the status
   names HLR-5810/LLR-5810.1/.2 and LLR-5811.3, whose texts replace them.
9. **LLR-1603.2's measured rows were stale before this batch and are left as they are.** It
   reads «2 pinned rows at 118×30 (inner width 104, the global line ~101 cells)». On the base
   the global line was already 2 rows at content width 103–116 (`incP2/examples` `help_global`
   `shipped`); with `y` and `Q` it is 3 at 103 (R-E4-B8-23). incP0 and incP3 list it (and
   HLR-1603) as unchanged; HLR-1603 holds («visible without scrolling»). Backlog: restate
   LLR-1603.2's numbers from `help_global`.
10. **LLR-401.1's «six sites the census declares» is stale and left as it is.** R-E4-B8-6 adds
    one `EXEMPT` row (`TaskboardApp.notify`), but `tests/test_markup_census.py` already declared
    more than six (marks manager, the class `Select`, the added list, `InkArea`, …) from earlier
    batches without amending LLR-401.1. Batch 7 read the census rule as keyed generically.
    Backlog: restate LLR-401.1 as "the sites the census declares".
11. **LLR-4503.1 («show the information toast … for 10 s») is left as incP0 lists it**: the
    `notify` call still passes `timeout=10`, handed to the toolkit unchanged (LLR-5801.4); the
    painted toast row lasts 6 s (LLR-5803.1) while the `o` offer stays 10 s. The README's «while
    the toast is up (10 s)» was corrected at E4 (`evidence/e4-integ-p0p1.md` row 3), which also
    flags that LLR-5808.4 names only the `H` row while the § Presentation sentence was fixed the
    same way; LLR-5808.4 is folded as written.
12. **R-E4/E5 rulings checked for canon text outside the increment files:** R-E1-B8-1..3 and
    R-OWN-8-1..3 are in the added statements; the law-guard rulings (`plan.STOP_WORDS` in
    `test_english`'s data exemptions, the markup sites, R-E4-B8-6/8/15/22's re-baselines) pin no
    canon literal (no canon row names `STOP_WORDS`, `KIND_WORDS` or `len(KEYMAP)`); R-E3-B8-7's
    «the canon is LLR-5729.4» names the clamp rule the engine follows, not an amendment;
    `Board.writes` (E5-B8-1) is in memory only and never written, so no canon key list changes.

## Fold check

```
canon lines: 1958 -> 2231 (+273)
US/HLR/LLR rows: 1931 -> 2204; HLR/LLR rows: 1930 -> 2193 (+263)
rows added: 273 unique: True; none already in the canon: True
pre-existing rows changed: 50 (44 amended + 6 superseded); changed but not listed: none; listed but unchanged: none
rows not ending in ' |': 0 ; column split not 4: 0
rows holding a control character: 0 ; file ends with one newline: True
new rows contiguous at the end: True
pipes escaped in added: 10 (9 HLR/LLR + 1 US) ; in amended: 0
```

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/inc*/01-requirements.md" --base 9cf0f6c --src taskboard --canon REQUIREMENTS.md
trace_check: 10 US, 270 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

CANON is clean. The 270 active requirements are the 263 folded HLR/LLR less the withdrawn
LLR-5849.3 (262), plus the 8 canon ids the incP2/incP3 amended tables open their rows with
(LLR-5624.5, LLR-5722.2, LLR-5604.1, LLR-5607.1, LLR-5607.3, LLR-5704.1, LLR-5704.8,
LLR-5708.2; LLR-5624.5 in both), which `trace_check` counts as defined there. The batch-end
`evidence/batch-end-trace-check.txt` is the conductor's run.
