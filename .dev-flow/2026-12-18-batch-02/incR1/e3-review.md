# E3 review — incR1, the action log (batch 2026-12-18-batch-02)

Reviewer: Claude (Opus 5.5), E3 design and security lens, one pass. Card:
`~/.claude/skills/dev-flow/roles/reviewer.md`.

Inputs read: `COMMISSION.md`, `interfaces.md`, `00-e1-rulings.md`; `incR1/` (requirements, e1-notes,
both graphs, test cases, `examples/compute_examples.py`); `incR2/01-requirements.md` and
`incR2/e1-notes.md` (the R1→R2 seam); the R3 round (`prototypes/postmortem/round.html`).

Code read: the callers of everything the graph changes —
- `taskboard/history.py`;
- `models.Board` (`__init__`, `load`, `save`, `save_atomic`, `set_task_phase`, `add_task`,
  `delete_task`, `rename_phase`, `delete_phase`), `write_atomic`;
- `app.action_undo`, `_warn_history_error`, `_run_team_sync`, `keep_plan`;
- `modals.ProjectPicker._on_edited`, `PhaseEditor`;
- `inbox._dump_other`;
- `boards.move_project`, `move_task`, `peek_board`;
- `lens.LensBoard`, `lens.compose`;
- `team_sync.push`, `apply_config_to_board`;
- the readers `views.render_flow` (6273), the flow legend (10960), `views.added_rows` (11506);
- the shipped tests that read the log.

Worktree `/home/javierg/github/taskboard-wt/b9`, branch `feat/ux-a-batch9-postmortem`, HEAD `0aac90c`
(`taskboard/` the same as 54f3928).

**Result:** 0 BLOCKER, 3 MAJOR, 9 MINOR.

The recording seat is sound:
- the board write, a diff against each board object's own baseline, records after the write;
- one append per write, a binary writer, a reader that never raises.

The cost is measured below and holds. The MAJORs are:
- the binding E1 rulings not yet carried (`status` and the project's dates);
- an encoding hole that hostile text opens;
- a notice contract that, as the graph writes it, never says the 32 MiB stop.

## Findings

### E3-R1-1 — MAJOR · design-gap — the `status` kind and the project's start/due are missing (binding R-E1-B9-3, R-E1-B9-5/I-R2-2)

**Where.** §1 "Not in" (`01-requirements.md:55-58`) excludes "a project's own fields (name, colour,
status, dates…)". The record table (`:75-93`) has twelve kinds. LLR-5910.2 (`:328-334`) counts
"12/12 kinds". The graph's `snapshot` (`graph-R1.cw.md:38`) keeps only (stages, entries) per
project. R-E1-R1-4 (`e1-notes.md:38-42`) and Q-R1-1 (`:121-125`) are still open in the text.

**Evidence.**
- `00-e1-rulings.md` R-E1-B9-3 records a project's own start and due changes as R1 kinds.
- R-E1-B9-5 accepts I-R2-2, the `status` kind. R1 owns it.
- R2 reads `status` with `project` text and `to` text (`incR2/01-requirements.md:100-101`), and
  LLR-5930.3 takes the end day from it.
- The routes that change these fields all end in a board write:
  - the project form, `setattr(proj, k, v)` then `self.board.save()` (`modals.py:2094`, `2097`);
  - the Plan's keep sets an empty due, `app.py:7494`;
  - the plan undo gives the due back, `app.py:6007`;
  - the team apply, `team_sync.py:280` (see E3-R1-4).

**Proposed ruling (requirements diff + graph).**

Two new kinds in `constants.kinds`:
- `status`: `kind, project, from, to` (+ `undo`), `at`. `from`/`to` are one of
  `models.PROJECT_STATUSES`. `Project.from_dict` already coerces to them (`models.py:1113`).
- `project_date`: `kind, project, field` (`start`/`due`), `from, to` (+ `undo`), `at`. Day values,
  as `date`.

A new kind name is required. A `date` record with a null `task` would be counted as damaged by
R2 (`incR2/01-requirements.md:405-410`, LLR-5931.5).

The graph:
- `snapshot` adds the raw `(status, start_date, due_date)` to each project's key;
- `changes` emits, per project and before its stage records, `project_date` (start, then due),
  then `status`.

The requirements:
- HLR-5913 becomes "stage and project changes", with LLR-5913.5 (`status`) and LLR-5913.6
  (`project_date`).
- The amended rows:
  - LLR-5910.2: 14/14 kinds;
  - LLR-5910.4: the order;
  - LLR-5910.5: the tracked set;
  - LLR-5922.1/.3: validation, where a status outside `PROJECT_STATUSES` or a day that is not
    canonical is skipped and counted;
  - §1, R-E1-R1-4.
- The new routes in `examples.json`: `P`→`e` status and due, the keep's due null → deadline, the
  plan undo's due back with `undo: true`.
- LLR-5915.3 needs no change: these records carry no task, so they follow a project move.
- The count goes 82 → 84 against R-E1-B9-2's 82. The conductor re-rules, or takes the HLR-5915
  seam (§8).

**Seam note for the conductor.** R2's slips are per task only (`incR2/01-requirements.md:613-616`,
R-E1-R2-7 "due dates only"). The round's "the project's due 2× (+8 wd)" (`round.html:112`) needs
R2 to read `project_date` too. That is R2's row, not R1's.

### E3-R1-2 — MAJOR · design-gap — `ensure_ascii=False` lets a lone surrogate drop a write's records, and the kept `history.append` crashes on it

**Where.**
- The graph's `append_records` (`graph-R1.cw.md:77`: `json.dumps(ensure_ascii=False)`, the three
  breakers escaped).
- LLR-5918.4 (`01-requirements.md:573-577`).
- The kept `history.append` (`history.py:33-46`: text mode, `except OSError` only), called after
  the board save in `inbox._dump_other` (`inbox.py:1373`, inside `with file_lock`, where only
  `OSError` is caught at `:1374`).
- No requirement states the file's byte encoding.

**Evidence (run C below).**
- A board file holding `"t\ud800"` as a task id and `"QA\ud800"` as a stage name loads with both
  intact. The id is "recordable" under the definition (`:95-96`), and the name passes
  `normalise_stages` and `strip_controls`.
- The record line then raises `UnicodeEncodeError` at `.encode("utf-8")`. By LLR-5917.3 that is
  caught, but every record of that write is lost: a cascade, the keep's 32 stages, whatever shares
  the write. It is lost again at every write that names the value, and the gate shows the notice
  once.
- The shipped `history.append` raises `UnicodeEncodeError` out of `_dump_other` after the other
  board was saved.
- `Board.save` itself is unaffected, because its `json.dumps` default is `ensure_ascii=True`.
- The source can be a hand-edited or hostile board file, or a teammate's `team.json`: new shared
  projects arrive through `Project.from_dict`, stages included (`team_sync.py:289-297`).

**Proposed ruling (prefer removing the special case to guarding it).**
- `append_records` writes `json.dumps(record, ensure_ascii=True)` + `\n`, encoded ASCII. Every
  non-ASCII character is escaped, so:
  - U+0085/U+2028/U+2029 need no special case;
  - the bytes are the same on every platform;
  - the Windows code page can never matter.
- LLR-5918.4 becomes "every record line is ASCII-only JSON". Threshold: the id `t\ud800`, the stage
  `QA\ud800` and the phase `En\u2028curso` each give one line that encodes, splits to 1 under
  `str.splitlines`, and reads back equal. *NC:* `ensure_ascii=False` → `UnicodeEncodeError`, 0
  lines.
- `history.append` (R1's file, signature and return value kept) becomes a thin wrapper over the
  writer, with one record and its `at`. It then gets the newline guard, the cap, LF bytes and the
  catch-all. The kept writer today has none of these: it writes CRLF on Windows and appends a birth
  onto a torn last line.
- E4 must change LLR-5924.2's check to decode each line (`json.loads`) before searching. The
  script's raw search (`compute_examples.py:1103-1104`, `f'"{s}"' in ln`) would miss
  `Escrib\u00ed a soporte`, so the NC would go green on a real leak.
- Byte cost: an accented letter takes 6 bytes instead of 2. Recompute `bound` (≈9.5 years stays
  ≈9 years).

### E3-R1-3 — MAJOR · design-gap — the notice never says the 32 MiB stop, and a later success erases a failure

**Where.**
- The graph's `append_records` (`graph-R1.cw.md:77`). At the cap it sets only
  `HISTORY_ERROR = full message`. "`FAILURES` + 1" is written only on "any exception".
- LLR-5919.1 (`01-requirements.md:598-605`) sets only the text.
- `_warn_history_error` (`graph-R1.cw.md:204`) "does nothing while `history.FAILURES` equals the
  count it saw".
- Success sets `HISTORY_ERROR` None (`graph-R1.cw.md:77`). The shipped
  `tests/test_history.py:145` requires that.

**Evidence (read from the graph, no code exists).**

(a) As drawn, a refused append at the cap does not raise the count, so the owner is never told
the log stopped. This contradicts:
- R-E1-B9-4 ("the log stops and says so once");
- TC-7159/3, which expects one notice.

(b) A failure, then a successful append before the repaint, leaves the count risen but
`HISTORY_ERROR` None, and no notice shows. Examples:
- the capture view files notes to two boards, the first board's history is unwritable, and the
  app repaints only when the view closes;
- any action that writes two boards.

(c) After a large batch is refused at the cap, a smaller later batch can still fit, so the log
resumes with a silent gap. R-E1-B9-4 says it stops.

**Proposed ruling.**
- Every refused or failed append, the cap included:
  - raises `FAILURES`;
  - sets a module text `history.LAST_FAILURE`, never cleared by a success.
- `HISTORY_ERROR` keeps its shipped meaning (cleared on success), so `test_history.py:145` stays
  green.
- `_warn_history_error` shows `LAST_FAILURE` when the count rose and the text differs from the
  last one shown.
- LLR-5919.1 gains "and raise the failure count by one". LLR-5923.1 names `LAST_FAILURE`.
- New TC: a directory at board A's history, a write on A, then a write on board B, then a repaint
  → 1 notice with A's text.
- For (c), the requirement states one of two choices:
  - once refused, refuse every later append in this process (a flag in `history`);
  - or accept the gap.

  Recommended: the flag, which matches "the log stops".
- "Once" is once per app session: the first write after each launch says it again. State that in
  LLR-5923.1.

### E3-R1-4 — MINOR · design-gap — team-config changes are recorded at the owner's next unrelated write

**Where / evidence.**
- `_run_team_sync` (`app.py:4176-4183`) calls `apply_config_to_board`. That sets a shared
  project's `status`, `start_date` and `due_date` in memory without a write
  (`team_sync.py:280-287`; the `_held_stamp` docstring, `app.py:1091-1094`).
- Once E3-R1-1 lands, those values are recorded at the owner's next write, stamped with that
  write's `at`. If that write is a `u`, they are marked `undo: true`, and R2 then drops a real due
  slip (R2 LLR-5938.1 skips undone moves).
- Team mode has no shared history. Each member's `history.jsonl` sits beside their own board; the
  shared folder holds `board.<user>.json` and `team.json` (`team_sync.py:165`). So this is the
  only team effect on R1.

**Proposed ruling.** In `_run_team_sync` (R1's `app.py`), append the drift right after the apply:
- `board.log_drift()`: the differences since the baseline, stamped now, never undo-marked;
- then take the baseline.

Or accept the mis-dating and state it in LLR-5913.5/.6. Either way, add a TC: two sync ticks with
the same `team.json`, then a write → one `status` record, no `undo`.

Recommended: accept and state it. `log_drift` would record again at every launch, because the
board file never holds the team value until a write.

### E3-R1-5 — MINOR · design-gap — the existing readers' cost now grows about 10× faster; the bounds near and past the cap

**Where.**
- `render_flow` reads the whole file at every paint (`views.py:6273`), and the flow legend reads
  it again (`views.py:10960`).
- LLR-5925.3 (`01-requirements.md:742-746`) bounds only the one-year file (3.4 MB).

**Evidence (run B, Linux, Python 3.14).** At the cap (33,553,436 bytes, 248,360 lines, one in ten
legacy):

| reader | time |
|---|---|
| the legacy view | 121 ms |
| the every-kind view | 1,331 ms |
| the shipped reader | 709 ms |
| `render_flow` over that file with the shipped reader | 1,280 ms |

The last row shows that LLR-5921.2's pass-over is load-bearing.

Today's file holds only phase moves. R1 writes about 100 records a working day, so the flow
view's two reads per paint reach about 60 ms each by year 5.

Other bounds:
- The reader keeps the first 64 MiB (LLR-5920.6). A file pushed past 32 MiB by the board move's
  raw appends (`boards.py:862-868`, text mode, no cap) loses its newest records first.
- A phase name over about 65 KB now makes its legacy line unreadable (LLR-5920.4). The shipped
  reader read it.

**Proposed ruling.**
- Add LLR-5925.3 thresholds for the cap file: legacy ≤ 150 ms and every-kind ≤ 2 s on CI.
- Or, simpler and better: memoise `history.read` by (path, `st_size`, `st_mtime_ns`,
  `every_kind`), one dict in `history.py`. The flow view's second read and repeated paints become
  free.
- State in HLR-5919 that the move's appends may pass 32 MiB and that the reader then drops the
  newest. Accepted, since the cap is about 9 years away.

### E3-R1-6 — MINOR · design-gap — the baseline itself is unguarded

**Where.** `snapshot` runs in:
- `Board.__init__` (`graph-R1.cw.md:104`);
- `Board.load` (`:112`);
- `rephase` (`:69`).

All three are outside `_log_write`'s catch-all (`:120`). HLR-5917 promises "never let recording
raise", and LLR-5917.3 covers only building or appending the records.

**Why it matters.** A raise there stops every board from opening: `Board.load`, `peek_board`, the
tray, `lens.compose` (`lens.py:234`). That is worse than a lost log. On JSON-derived data
`snapshot` looks total (the isinstance checks come first), but nothing pins it.

**Proposed ruling.** A new LLR: "If taking the baseline raises, then the system shall take an
empty baseline, set the failure text and raise the failure count." Threshold: `snapshot`
monkeypatched to raise → `Board.load` returns the board.

### E3-R1-7 — MINOR · design-gap — a project move leaves its deleted tasks' records behind

**Where.** LLR-5915.3 (`01-requirements.md:492-497`) and the graph's `move_project`
(`graph-R1.cw.md:231`) move a line when its `task` is a moved task, or when it has no task and its
`project` is the moved project.

**Evidence.**
- The `date` and `deleted` records of the project's deleted tasks name a task that is not moved,
  so they stay in the source.
- R2 keeps a deleted task's slips (LLR-5938.4, `incR2/01-requirements.md:637-640`) and attributes
  a kind record by its own `project` (`:393-395`). The target's postmortem therefore loses them.

**Proposed ruling.** Also move a kind line whose `project` is the moved project, with a task or
without one. Legacy lines still move by moved task id. This matches R2's attribution. Add a row to
`moves`: a deleted task's due slip follows the project.

### E3-R1-8 — MINOR · design-gap — HLR-5924's "no free text" contradicts the record table

**Where.** HLR-5924 (`01-requirements.md:296-304`) says "write no free text of the owner's into
it". The record table writes free text the owner typed:
- stage names (`stage_added.to.name`, `stage_changed` name);
- board names (`board`);
- phase names (legacy lines).

These names stay in the log after a rename or a deletion. A project move carries them into the
target's folder.

**Proposed ruling.** Reword HLR-5924: "…write no free text of the owner's other than stage, phase
and board names…" LLR-5924.2 keeps its list, and its check decodes lines (E3-R1-2).

### E3-R1-9 — MINOR · impl (test) — two writers on one file are argued, not tested

**Where.** LLR-5918.7's only row (`02-test-cases-R1.md`, TC-7142) runs two board objects in one
process. The e1-notes risk (`e1-notes.md:133-136`) says Windows' CRT `_O_APPEND` seeks and then
writes, and so can lose one write's bytes. Nothing runs it.

**Evidence.** The real two-writer cases are:
- "open twice" — warned: "Both save the same file: the last save wins", `app.py:3258`;
- the capture filing into a board open in another window. `_dump_other` holds the file lock; the
  other window's own saves do not take it.

Under open-twice, the board file is last-save-wins, but each window logs its own diff. The
history can then hold a change the board file lost. LLR-5918.7's NC (diff against the file read
back) would be the faithful record, but it costs a read-back.

**Proposed ruling.**
- Accept the design, and state the open-twice divergence under the residual risks.
- E4 adds a two-subprocess test that runs on windows-latest: 2 × 500 one-record appends to one
  file, then read. Expected: 1,000 lines, 0 skipped.
- If Windows loses lines, the measured rate goes to the owner with R-E1-R1-9.

### E3-R1-10 — MINOR · design-gap (interface) — R-E1-B9-5's "I-R2-1: accepted" reads two ways

**Where.**
- I-R2-1 (`incR2/e1-notes.md:114-123`) makes one request: carry `project` on the kind-less
  phase-move line and keep it in the every-kind view.
- R1 forbids that: LLR-5910.3 (`01-requirements.md:335-340`, NC "add `project`… RED") and
  LLR-5922.1 (`:674-677`, `project: null`).
- The ruling says "accepted. R2 reads R1's kinds as R1 has them now".

**Cost of each reading.** R2's mutant `by_current_project` (Backlog 11 against 10) prices the
fallback: a task that changed project counts its earlier stays in its current project.

**Proposed ruling.** The conductor pins one reading in `interfaces.md`.

Recommended: grant it for phase-move lines only:
- `project` after `to`, before `at`;
- births keep TC-4305's exact dict;
- the legacy readers ignore extra keys;
- every-kind keeps a text `project`.

LLR-5910.3's NC flips accordingly. If declined, state that legacy lines never carry `project`.

### E3-R1-11 — MINOR · impl (test) — the undo mark can leak to the next ordinary write

**Where.** `Board.log_next` sets an undo mark that stays "until the write" (`graph-R1.cw.md:130`).
The undo branches call it "right before" their write (`:220`).

**Risk.** A branch that calls it and then skips or returns without writing marks the next `]` or
`+` as an undo. R2 then drops a real slip. Neither LLR-5916.1 nor a TC pins the negative.

The carried change of a failed write without rollback (`no_rollback_next_write`) is mis-marked
the same way if the next write is a `u`. Accept that case.

**Proposed ruling.** Add a TC under LLR-5916.1: `u` over a stack of only stale entries (no write),
then `]` → the legacy line, no `undo` anywhere.

### E3-R1-12 — MINOR · impl (test marks) — card rule 4

I re-checked all 163 rows. Two changes:
- LLR-5917.2/2 (`M::test_tc_7132_after_the_rollback_nothing`) simulates the app's rollback at the
  model layer, so it is **partial**, not full. Add an A row: `P`→`e` with `Board.save` raising
  `PermissionError`, the form's rollback (`modals.py:2098-2103`), then a successful write → `[]`.
- No row covers two processes (E3-R1-9).

The other `full` and `partial` marks hold under the file's own definition (`02-test-cases-R1.md:31-34`).

## Checks run (pasted)

A throwaway script (`/tmp/e3r1-*/measure.py`, outside the repo, `HOME` forced to a temp folder,
removed after) imports the shipped `taskboard` from this worktree. It `exec`s the mirrored rules of
`examples/compute_examples.py:59-284` (`snapshot`, `changes`, `finish`, `line_of`) and `:843-975`
(`norm_kind`, `read`) without running the script, so `examples.json` was not touched.

**A. Cost on the large board** (2,000 tasks, 50×32 stages, 50×200 entries; best of 5, ms):

```
board file 4,691,195 bytes
snapshot                         2.2
snapshot+changes, 1 due           2.5
snapshot+changes, 1 stage name    2.9
snapshot+changes, all 50 projects' stage keys differ (closed only)   24.7  records=0
snapshot+changes, an entry added in all 50 projects  103.3
_serialized                      58.9
save() (shipped, no log)         62.1
Board.load (shipped)            239.9
  + 2 snapshots at load (__init__ and after the snap)    5.5
```

The e1-notes figures (2.8 / 2.4 ms) are confirmed: about 4 % of a save and 2 % of a load. The two
bulk rows are synthetic: no route rewrites every project's stages or entries in one write.

**B. History at the cap** (see E3-R1-5):

```
file 33,553,436 bytes, 248,360 lines
legacy view (flow view, per render)    120.9
every-kind view (R2/R3)               1331.1
shipped reader, same file              708.5
render_flow over the cap file (shipped reader)   1279.6
```

**C. Lone surrogates and line breakers** (see E3-R1-2):

```
loaded task id 't\ud800' recordable: True
stage name after reader 'QA\ud800' text(): 'QA\ud800'
phases ['Backlog', 'Do\u2028ing']
task id : encode raises UnicodeEncodeError
stage name : encode raises UnicodeEncodeError
Board.save with the surrogates: ok (json.dumps ensure_ascii=True)
strip_controls U+2028 kept: True | U+0085 kept: False
ensure_ascii=True escapes U+2028/U+0085/surrogate: {"a": "\u2028\u0085\ud800"}
shipped history.append raises UnicodeEncodeError (only OSError is caught)
```

**E. Windows line endings, emulated.** On Windows, the text-mode writers write CRLF:
- `history.append`;
- the board move's `open(target_hist, "a", encoding="utf-8")` (`boards.py:866`);
- `write_atomic`'s `os.fdopen(fd, "w", encoding="utf-8")` (`models.py:861`).

None of them passes `newline=""`. I emulated them on Linux with `newline="\r\n"`, then ran R1's
binary append:

```
bytes: 2 CRLF, 3 LF total
legacy view 0 skipped, 1 records | every-kind 3 records, 0 skipped
shipped reader ([{'task': 't1', ...}, {'kind': 'date', ... }], 1)
```

What this shows:
- A mixed LF/CRLF file reads correctly in both views.
- The newline guard sees `\n` as the last byte of a CRLF line, so it adds no blank line.
- R1's writer writes LF only.
- Every open names `encoding="utf-8"`, so the Windows code page is never used.
- The last line shows the shipped reader taking a kind line as a phase move. LLR-5921 is needed.

**Read, not run:**
- **Lens.** In a lens, `LensBoard.save`, `add_task`, `delete_task` and `set_task_phase` delegate
  to the open board, and `action_undo` uses `_real_board()`. So the lens's own baseline and queue
  are never written, and nothing is lost. The phase editor is refused in a lens
  (`app.py:3425-3431`). Foreign rows are refused (`app.py:3410-3423`).
- **Board move.** `copy.deepcopy(src/dst)` (`boards.py:796`) carries the baselines. The moved
  tasks and the project sit in neither copy's baseline on both sides, so neither save records
  them. Correct.
- **Nothing left unwritten on esc/quit.** The queue lives only inside one handler, between
  `log_next` and its write.
- **The board file is written once.** The hook never touches the board file.
- **Unreadable boards (LLR-2202.2).** `peek_board` gives `Board([], [], p)`, an empty baseline.
  The reader never raises on their history.
- **Shipped tests that read the log:**
  - `test_boards_home.py:423` (only `]`) stays green;
  - `test_task_created.py:226` (the seed, no file) stays green;
  - TC-2206 (`test_boards_move.py:208`, `:526`) is listed under F-3.
- **The H report.** `report_html.py` does not read the history today.

## Checks not run, and why

- **No Windows run.** Two things need windows-latest:
  - the CRT `_O_APPEND` race between two processes (E3-R1-9);
  - the extra file open per write on a Google Drive folder (DriveFS latency).

  CRLF was emulated with `newline="\r\n"` on Linux.
- **Python version.** CI runs Python 3.12 (`ci.yml:38`); the timings are Linux, Python 3.14.10.
  The reader's `datetime.fromisoformat` accepts the same naive forms on both, but this was not run
  on 3.12.
- **No product code exists.** E3-R1-3 (the notice) and E3-R1-11 (the undo mark) are read from the
  graph text, not run.
- **Google Drive conflicts.** How Drive for desktop resolves two machines appending to one
  `history.jsonl` was not checked. It is the same exposure as today's file.
- **`compute_examples.py` was not re-run.** It rewrites `examples.json`, and this stage writes only
  this file.
