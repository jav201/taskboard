# E3 corrections — incR1, the action log (batch 2026-12-18-batch-02)

Corrector: Claude (Opus 5.5), one pass, targeted edits. Inputs: `e3-corrections` brief,
`00-e1-rulings.md`, `00-e3-rulings.md`, `incR1/e3-review.md` (0 BLOCKER, 3 MAJOR, 9 MINOR).

**Result.** All 12 findings ruled and applied. The 3 MAJORs are visible in the requirements and
graph diffs. 8 MINORs are fixed in place. E3-R1-10 is applied as the conductor's rulings read
it, not as the reviewer recommended; see its row. 85 requirements (16 HLR + 69 LLR). Lint
`not read=0`. trace_check shows only TEST and EVID gaps.

Files edited (only in `incR1/`): `01-requirements.md`, `graph-R1.cw.md`, `02-test-cases-R1.md`,
`examples/compute_examples.py`, `examples/examples.json` (regenerated), `e1-notes.md`, this file.

## Rulings applied, per finding

| Finding | Sev. | Ruling applied | Where |
|---|---|---|---|
| E3-R1-1 `status` / `project_date` missing | MAJOR | R-E3-B9-6. Two new kinds: `status` (`kind, project, from, to`, both in `models.PROJECT_STATUSES`) and `project_date` (`kind, project, field` `start`/`due`, `from, to` days or null). `snapshot` keeps the raw (start, due, status) per project. `changes` emits, per project and before its stages, `project_date` start, then due, then `status`. HLR-5913 now covers "stage and project changes". New routes: `P` → `e` status and due, the keep's empty due set to the deadline, the plan undo's due given back with `undo: true`. | req §1 (Not in, record table, tracked state), HLR-5913, **LLR-5913.5 (new)**, **LLR-5913.6 (new)**, LLR-5910.2 (14/14), .4 (order, 9/9), .5, LLR-5922.2/.3; graph `snapshot`, `changes`, [Data: record table]; examples `routes.project_form_status_due`, `plan_keep_deadline(_undo)`, `project_hostile`; TC rows LLR-5913.5/1–3, 5913.6/1–4, 5910.4/7–9 |
| E3-R1-2 `ensure_ascii=False` drops a write on a lone surrogate | MAJOR | R-E3-B9-7. Both writers write `json.dumps(…, ensure_ascii=True)`, encoded ASCII, LF-terminated. The breaker special case is removed. `history.append` becomes a thin wrapper over the writer: signature and return value kept; it gains the guard, the cap, LF and the catch-all. Privacy check: each line is decoded before the search. `bound` recomputed: 141.5 B/line, still 9.5 years. | **LLR-5918.4 rewritten** (5/5), HLR-5918, LLR-5924.2 + HLR-5924 NC, LLR-5919.2 bound, §7 **F-6** (new canon finding), §6 slice rows 6, 8; graph `append_records`, **`append` (CHANGED node)**, [Data: history.jsonl]; examples `writer.ascii_only`, `writer.append_wrapper`, `privacy.nc_entry_text`; TC rows LLR-5918.4/1–5, 5924.2/1 |
| E3-R1-3 the 32 MiB stop never told; a success erases a failure | MAJOR | R-E3-B9-8. A single seat, `history.note_failure`, counts every refusal and every failure. `LAST_FAILURE` is never cleared by a success. `HISTORY_ERROR` keeps its shipped meaning, so `test_history.py:145` stays green. The notice shows `LAST_FAILURE` when the count rose and the text differs from the last one shown. "Once" means once per app session. For (c), the stop flag (the reviewer's recommendation): a *stopped log* refuses every later append while its size is at least its size at the refusal, and a rename starts a new log. | §1 definitions (failure texts, failure count, stopped log), HLR-5919, HLR-5923 (+NC), **LLR-5919.1** (4/4), **LLR-5923.1** (5/5), LLR-5923.2, §5; graph `append_records`, **`note_failure` (new node)**, `_warn_history_error`, [Data: LAST_FAILURE], [Data: STOPPED]; examples `writer.cap.stop`, `writer.cap.refusal_counted`, `notice.*`; TC rows LLR-5919.1/2–4, 5923.1/3–5, 5923.2/1 |
| E3-R1-4 team-config changes recorded at the next write | MINOR | Accepted as stated (`00-e3-rulings.md`). The requirement says so: a team sync's in-memory change is recorded at the owner's next write, stamped with that write's `at`, and carries `undo: true` when that write is an undo. TC added: two sync ticks, then a write → one `status`, no `undo`. I read "the record says so" as the requirement record. No new history key was added. | LLR-5913.5 (stated block), §1 routes, §6 callers; examples `routes.team_config_next_write(_is_undo)`; TC LLR-5913.5/2; e1-notes risks |
| E3-R1-5 readers' cost; bounds near the cap | MINOR | Fixed, per ruling. The legacy view reuses an unchanged file by its `st_size` and `st_mtime_ns`, taken before the read, through a memo in `history.read`. A flow paint and its legend open the file once, and an unchanged repaint opens it 0 times. `views.py` is untouched. HLR-5919 states that the move's appends can pass 32 MiB, and that past 64 MiB the newest lines are not read (accepted). | **LLR-5925.4 (new)**, HLR-5925, HLR-5919 (bound stated), §1 Not in; graph `read`, [Data: read memo]; examples `existing_readers.opens_per_paint`; TC LLR-5925.4/1–3 |
| E3-R1-6 the baseline unguarded | MINOR | Fixed in place, folded into LLR-5917.3 so the requirement count stays the same. If taking the baseline raises, the board still loads, the failure is noted and the baseline is empty. `snapshot` and `rephase` never raise. | HLR-5917, **LLR-5917.3** (3/3); graph `snapshot`, `rephase`, `Board.__init__`, `Board.load`; examples `routes.baseline_failed`; TC LLR-5917.3/3 |
| E3-R1-7 a project move leaves its deleted tasks' records | MINOR | Fixed: every kind line whose `project` is the moved project moves, with or without a task. Legacy lines still move by task. | HLR-5915, **LLR-5915.3** (3/3, NCs `nc_task_only_target`, `nc_taskless_only_target`), §7 F-3; graph `move_project`; examples `moves.*` (`deleted_task_lines_follow`); TC LLR-5915.3/3 |
| E3-R1-8 "no free text" contradicts the table | MINOR | Fixed: "…no free text of the owner's other than stage, phase and board names". The names' persistence after a rename or move is stated. | HLR-5924 |
| E3-R1-9 two writers argued, not tested | MINOR | Fixed, per ruling. A two-subprocess test runs on windows-latest and on Linux. The open-twice divergence is stated under the residual risks. On Linux the guard can add a blank line when it reads the other process's half-written last line, and the reader passes over it. | LLR-5918.1 (3/3), HLR-5918; examples `writer.two_processes` (1,000 records, 0 skipped, measured here); TC LLR-5918.1/3; e1-notes risks |
| E3-R1-10 I-R2-1 reads two ways | MINOR | Pinned the way the binding rulings read it. R-E1-B9-5 says "R2 reads R1's kinds as R1 has them now", and R-E3-B9-9 says "exactly what R1's every-kind reader returns". So a legacy line never carries `project` or `undo`, and the every-kind view gives it `project: null`. The reviewer's recommendation (grant `project` on phase-move lines) is **not** taken. It also agrees with E3-R2-1/E3-R2-2's proposals. **The conductor should write this reading into `interfaces.md`**, which I may not edit. | §1 Legacy line, every-kind record, LLR-5910.3; graph [Data: history.jsonl] |
| E3-R1-11 the undo mark can leak | MINOR | Fixed: LLR-5916.1 now reads "…and of no other write". TC: `u` over only stale entries, then `]` → the legacy line, no `undo`. The graph states that `log_next` is called only right before a write. | LLR-5916.1 (7/7); graph `Board.log_next`, `action_undo`; examples `routes.undo_stale_then_phase_move`; TC LLR-5916.1/7 |
| E3-R1-12 card rule 4 | MINOR | Fixed: LLR-5917.2/2 is re-marked partial. An A row was added: `P` → `e` with `Board.save` raising, the form's rollback, then a write → `[]`. The two-process row is under E3-R1-9. | LLR-5917.2 (4/4); examples `routes.form_failed_save_rollback`; TC LLR-5917.2/2 (partial), 5917.2/4 |

**Binding rulings beyond the findings.**
- **R-E1-B9-2:** files `history.py`, `models.py`, `app.py`, `boards.py`. I-R1-1 is marked accepted in §1, HLR-5915, §7 and e1-notes.
- **R-E1-B9-3:** `project_date`.
- **R-E1-B9-4:** stop and say so, with no rotation (LLR-5919.1, LLR-5923.1). Q-R1-1 and Q-R1-2 are marked answered in e1-notes.
- **R-E3-B9-9:** the every-kind output shapes are pinned in a definition, §1 "Every-kind record", with one example of each shape in `reader_shapes.by_name` (23 lines, all 14 kinds).
- **Reader tightened to keep R2's era rule exact:**
  - a `phase` kind line is read only with `undo: true`;
  - a stage value is returned as a fresh dict of its five keys.

  Both rules are covered by LLR-5922.1 and .3.

## Requirement count

16 HLR + 69 LLR = **85**:
- 82 at E1;
- +2 for LLR-5913.5/.6, which makes the 84 R-E3-B9-6 accepted;
- +1 for LLR-5925.4.

LLR-5925.4 carries the MINOR the conductor ruled "fixed" (the flow view reads an unchanged file once). No existing requirement could hold it with one `shall`. This is one over the accepted 84; the conductor decides. The split seam is still HLR-5915 + LLR-5915.1–.3 (4 requirements, `boards.py` only).

Test cases: 193 rows (16 HLR, 177 LLR alternatives), up from 163.

## Addenda for E4

1. The F fixture resets `history.HISTORY_ERROR`, `STOPPED` and `MEMO`. It leaves `FAILURES` and `LAST_FAILURE` alone (LLR-5923.2 makes a stale count harmless).
2. TC-7136/3, the two-process test, runs its children with `sys.executable -I` against the product `history.append_records`. If windows-latest loses lines, the measured rate goes to the owner with R-E1-R1-9. Do not loosen the threshold.
3. TC-2206's exact target lines change in two ways: they gain the `board` line (F-3), and any kind line of the moved project now moves too (E3-R1-7). Check the shipped fixture for such lines.
4. `history.append` as a wrapper writes a kind-less record in the legacy shape `{task, from, to, at}`. Every caller today passes only those keys: `inbox._dump_other`, `tests/test_history.py`, `tests/kg_board.py`. A caller that passes other keys would lose them.
5. A phase name over about 65 KB makes its legacy line unreadable under LLR-5920.4, where the shipped reader read it (E3-R1-5 evidence). This is accepted as a bound, with no change.
6. Information for R3: the reviewer measured the every-kind read of a file at the cap at 1.3 s (Linux, 3.14). The legacy-view memo does not cover the every-kind view (LLR-5925.4). The postmortem screen reads it once per open, so R3 should state its own bound or read it off the UI thread.
7. CI runs Python 3.12, and the reviewer's timings are on 3.14. The every-kind `at` check (`datetime.fromisoformat`, naive only) runs in CI on 3.12 through TC-7158.

## For R2 — the final record table (what `history.read(board_path, every_kind=True)` returns)

The pinned shapes are in `01-requirements.md` §1 "Every-kind record". One record of each shape is in `examples.json` `reader_shapes.by_name.<name>.every_kind` (23 records, 14 kinds); build fixtures from these, not from file lines (R-E3-B9-9).

Every record is a fresh dict with:
- keys in this order: the kind's keys below, then `undo` (only `true`, only on a record an undo wrote), then `at`;
- `at`: the stored text, naive, readable by `datetime.fromisoformat`.

| kind | keys before `undo`/`at` | values |
|---|---|---|
| `phase` (a legacy line) | kind, task, project, from, to | `project` always **null**; `from` null = birth; never `undo` |
| `phase` (an undo's) | kind, task, project, from, to | always `undo: true`; `project` the task's project or null |
| `date` | kind, task, project, field, from, to | `field` `start`/`due`; days `YYYY-MM-DD` or null |
| `blocked` | kind, task, project, from, to | booleans |
| `project` | kind, task, project, from, to | `from` the earlier project (null = Inbox), `to` the new one; `project` = `to` |
| `stage` | kind, task, project, from, to | a task's stage id or null |
| `deleted` | kind, task, project, from, to | phase → null (deleted); null → phase with `undo: true` (put back) |
| `board` | kind, task, project, from, to | board names; `task` **null** for a project move |
| `project_date` | kind, project, field, from, to | `field` `start`/`due`; days or null |
| `status` | kind, project, from, to | both in `models.PROJECT_STATUSES` |
| `stage_added` | kind, project, stage, from, to | `from` null; `to` `{name, start, end, state, solo}` (exactly these keys) |
| `stage_removed` | kind, project, stage, from, to | `from` the five-key dict; `to` null |
| `stage_changed` | kind, project, stage, field, from, to | `field` `name`/`start`/`end`/`state`/`solo`; the field's values |
| `entry_added` | kind, project, stage, entry, parent, from, to | `from` null; `to` an entry kind; `stage`/`parent` id or null |
| `entry_removed` | kind, project, stage, entry, parent, from, to | `from` an entry kind; `to` null |

What R2 can rely on:
- **The era rule (E3-R2-1).** A `phase` record without `undo` is always a legacy line, and one with `undo` is always an undo's. The reader skips and counts a `phase` kind line without `undo`.
- **Legacy lines carry no `project` (E3-R2-2).** R2 maps their task to a project itself. The task's `project` records give its project over time.
- **Undo records (E3-R2-5, LLR-5938.5).** An undo's records reverse the change they undo: a `date` or `project_date` with `from`/`to` swapped, and a `phase` with `from`/`to` swapped.
- **The project's due (E3-R2-4).** `project_date` with `field` `due`. The keep sets an empty due (`from` null), and the plan undo gives it back (`to` null, `undo: true`).
- **`status`.** Its `to` is the project's status after that write. A team sync's change is recorded at the owner's next write, with that write's time. It carries `undo: true` when that write is an undo (accepted, `routes.team_config_next_write_is_undo`).
- **After a project move,** the target holds the project's kind lines (deleted tasks' included), the moved tasks' legacy lines and the `board` record.

## Checks run (pasted)

**Examples**, run twice from the worktree root (`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-18-batch-02/incR1/examples/compute_examples.py`); `cmp` of the two outputs: `DETERMINISTIC`.

```
reference timings (not stored): record (snapshot+changes) 2.5 ms (a snapshot with no baseline, as at load: 2.2 ms; an entry added to a project of 200: 4.5 ms) vs the board's serialisation 57.5 ms; legacy read 10.4 ms; again unchanged 0.02 ms; every-kind read 131.8 ms; shipped read of the same file 59.3 ms
wrote /home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR1/examples/examples.json
```

Every pre-existing `routes.*` value is unchanged. The diff against the E1 file:
- `bound` recomputed;
- `moves.*` changed (E3-R1-7);
- the lines holding non-ASCII text now escaped (`·` in the board names, `ñ` in `writer.readers_decide.stages_not_a_list`);
- `reader_mixed` and `reader_hostile.all` grew with the new lines;
- `writer.phase_breaker` replaced by `writer.ascii_only`;
- every other key is new.

**Code-Wire lint**

```
$ codewire_lint.py graph-R1.cw.md
not read=0 nodes=26 entities=8 edges=43
$ codewire_lint.py graph-baseline-R1.cw.md
not read=0 nodes=19 entities=2 edges=20
```

**trace_check** (`--base 6c7221d --src taskboard`, from the worktree root):

```
TEST   LLR-5925.4 is named by no file under tests, and neither is a TC/AT id it lists
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR1/01-requirements.md
trace_check: 2 US, 85 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 77 gap(s)
```

The gaps are 76 TEST and 1 EVID, the expected mid-batch gaps; US, CASE and SLICE are 0 (`awk '{print $1}' | sort | uniq -c`: `1 EVID`, `76 TEST`).

**EARS self-check** (one `shall` per statement; Event = `When …, the system shall`; Unwanted = `If …, then the system shall`; Ubiquitous = `The system shall`; an NC and a threshold in every block): `HLR 16 LLR 69 bad 0`.

**Not run:** no product code exists yet, so the new rows are checked against the mirrored rules only. No Windows run: the two-process result above is Linux only, and windows-latest is TC-7136/3's job in E4.
