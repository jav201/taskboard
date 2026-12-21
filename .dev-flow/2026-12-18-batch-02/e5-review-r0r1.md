# E5 review: batch 9, R0a + R0b + R1 (the palette, the 80×24 fixes and tray working days, the action log)

**Verdict: OK to advance.** 0 BLOCKER · 0 MAJOR · 5 MINOR. The five MINOR findings go to the backlog
under the stage rule. Nothing found corrupts or blocks a board write, writes a record for a failed
save, or runs a typed-text command over the capture pad or the Plan. Each of those claims has a
probe run pasted below.

**Reviewer:** E5, one pass, code and security together (`roles/reviewer.md`, E5 part).

**Scope read:**
- The whole diff: `git diff 6c7221d..HEAD -- taskboard` on `e5/review-b9` (dbcfb91), 9 files:
  `app`, `boards`, `history`, `keymap`, `modals`, `models`, `plan_view`, `tray` and `views`.
- Code outside the diff that the change calls:
  - `lens.LensBoard`, `team_sync.apply_config_to_board` and `inbox._dump_other` (birth order);
  - `Task.from_dict` (id handling), `Board.load`/`write_atomic`, `entries.project_entries` and
    `models._workdays_between`;
  - every `action_undo` branch, `PhaseEditor` rename/delete, and `_on_delete`;
  - Textual 8.2.8's `CommandPalette._select_or_command`, `_dispatch_action` and hit sorting.

**Requirements read:**
- `COMMISSION.md`, `00-e1-rulings.md` and `00-e3-rulings.md` (with its E4 sections);
- R1 §1 and §3 in full, and the LLRs each finding cites;
- R0a §4.2–4.6;
- the R0b diff against R-E3-B9-3/4;
- `evidence/e4-integ-r0r1.md`.

**How the probes ran:**
- Location: `/tmp/e5b9probe/p1..p9*.py`, with `HOME=$(mktemp -d)` and
  `PYTHONPATH=<worktree>`. Python 3.14 and Textual 8.2.8.
- No probe touched `~/.taskboard`, the clipboard or another worktree, and none ran a git command
  that changes state.
- **Workspace note (fail loud):** the first probes (00:15–00:16) wrote gitignored bytecode in
  `taskboard/__pycache__/` of this worktree. `git status` is clean. I left it in place, because
  removing it takes an `rm -rf`, which needs the owner's approval. Every later probe set
  `PYTHONDONTWRITEBYTECODE=1`.

---

## Findings

### E5-B9-1: MINOR · impl · R1. Explicit records skip the recordable-id rule, and an unhashable id empties the snapshot

- **Where:**
  - `history.py:140` (`if tid not in tasks and _recordable(tid)`) and `:145` (same for `pid`): the
    membership test runs first.
  - `history.py:281-288` (`deleted()`), `models.py:1884` (the birth) and `boards.py:879` and
    `:1053` (the `board` records): these write `task.id`, `task_id` and `project_id` verbatim.
- **What:**
  - A task id that is not hashable raises `TypeError` inside `snapshot`. The snapshot returns the
    empty state, so that board logs nothing for any task, at every write.
  - LLR-5911.7 says a non-recordable id gets no record of its changes, and the diff obeys it. The
    explicit records do not: a deletion of a 65-character id is written, and the every-kind reader
    then counts that line as damaged.
  - A 70,000-character id writes a 70 KB line. HLR-5918 asks that each value be bounded.
  - A dict id holding text lands in the log, which HLR-5924 forbids.
- **Evidence** (executed, `p1_model.py`, `p9_id65.py`):
  ```
  1 unhashable id: lines= [] failures+ 1 last= TypeError: cannot use 'list' as a dict key ...   # t1's due change lost
  2 dict id delete lines: ['{"kind": "deleted", "task": {"title": "Secret plan for client X"}, ...}']
  2b long id delete: line bytes [70108] read every_kind -> 1 skipped
  65-char id due change lines: []
  65-char id delete lines: ['{"kind": "deleted", "task": "ttttttttt...']   every_kind: ([], 1)
  ```
- **Why MINOR:**
  - The open app already crashes while rendering a list or dict id, before any of this matters
    (`p2_app_oddid.py`: `TypeError` in the swimlanes, pre-existing).
  - So the unhashable path is reachable only at the model layer: the capture filing into another
    board, and the tray's lanes.
  - The long-string path is reachable, but the board stays safe and the reader skips the line.
- **Proposed fix (test first):**
  - Swap the operands: `_recordable(tid) and tid not in tasks`, and the same for `pid`.
  - In `_finish`, drop an explicit record whose `task` is not recordable. That is LLR-5911.7's
    rule: no record of that task. Pass its `project` through `_id_or_none`.
  - **RED tests:**
    - a list-id task beside `t1`: `t1`'s due change is written;
    - deleting a 65-character id writes 0 lines.

### E5-B9-2: MINOR · impl · R1. `LensBoard` inherits `log_next`, but its `save` never drains it, and it builds a baseline nobody uses

- **Where:**
  - `lens.py:234` calls `Board.__init__` with `_baseline=True`.
  - `lens.py:246-250`: `save`/`save_atomic` delegate to `open_board.save()`, so the lens's
    `_log_write` never runs.
  - `models.py:1633` (`log_next`) is not overridden.
- **What:**
  - Records and an undo flag queued on a lens are dropped, and the flag stays set on the lens
    object.
  - Every recompose takes a snapshot of the merged boards that is never read: 2.9 ms for 2,000
    tasks (`p3_perf.py`).
  - No caller does this today. Undo uses `_real_board()`, and `add_task`/`delete_task`
    delegate. So nothing is lost now, but the trap is silent.
- **Evidence** (executed, `p8_lens.py`):
  ```
  LensBoard overrides log_next: False | has own baseline: True
  written: {"kind": "blocked", ...}                       # no `deleted`, no `undo: true`
  lens queue left: [{'kind': 'deleted', ...}] undo flag left: True
  ```
- **Proposed fix:**
  - `super().__init__(..., _baseline=False)`;
  - `def log_next(self, records=(), undo=False): self.open_board.log_next(records, undo)`;
  - a unit test asserting the record and the mark reach the open board's file.

### E5-B9-3: MINOR · impl (simplicity) · R0a. The palette's screen-key list duplicates `check_action`'s

- **Where:** `app.py:2988` (`PALETTE_SCREEN_KEYS`) restates the action tuple at `app.py:3223`. The
  palette gate at `app.py:4448` reads one list, and the key's own `check_action` reads the other.
- **Why it matters:** a screen key added to one list and not the other makes the palette refuse a
  key that works when pressed, or the reverse, and no test names the pairing.
- **Proposed fix:** one module constant, `SCREEN_KEYS = ("agenda_all", "people_directory",
  "marks_manager", "added_list", "capture")`. `check_action` reads it, and
  `PALETTE_SCREEN_KEYS = ("quit",) + SCREEN_KEYS`.

### E5-B9-4: MINOR · impl (simplicity) · R0b. The help modal re-types the milestone-class legend suffix

- **Where:** `modals.py:4006` (`HELP_CLASS_SUFFIX = " · a milestone class"`) copies the literal
  that `views.py:10973` builds. `modals.py:4085` filters on it.
- **Why it matters:** if the legend's wording changes, the class lines re-enter `_need`. A long
  stored class name would then force the stacked layout at every width (LLR-5909.1). No test ties
  the two strings together.
- **Proposed fix:** define `MILESTONE_CLASS_SUFFIX` in `views.py`, use it at `:10973`, and import
  it in `modals.py`. `modals.py` already imports from `views`.

### E5-B9-5: MINOR · impl (simplicity) · R0b, R1. Dead or defensive code

- `views.py:4360`: `silent_wd`'s `cal=None` default builds a throwaway
  `models.Board([], [], Path(""))`, which now also takes a baseline, just to read the default
  calendar. Every product caller passes `cal`. A `models.default_calendar()` would serve the
  tests.
- `views.py:8536`: `_ctx_cal` keeps a fallback for a 2-tuple `ctx`, but every `_entry_ctx` in
  `taskboard/` returns 3 items.
- `history.py:61`: `KINDS` is used by no product module and no test. The tests use the fixture's
  own `C["kinds"]`, and it is not pinned in `interfaces.md`.
- `history.py:76-84`: the `try/except` in `note_failure` wraps three global assignments that cannot
  raise.
- `app.py:69`: imports the private `keymap._fold`. Make it public (`fold`) or fold inside
  `clean_query`'s caller.

---

## Lens checks with no finding (executed unless marked)

- **History never blocks or corrupts the board write** (HLR-5917). The write comes first and
  `_log_write` is in a `finally` that never raises.
  - A failed save writes nothing and keeps the baseline. The next good save records the change once.
  - An undo flag queued before a failed save is cleared, so it never marks a later write.
  - `p1` #3 and `p7`:
    ```
    3 save raised FileNotFoundError / 3 after failed save lines: [] / 3 after good save lines: ['{"kind": "date", ...}']
    after failed undo-marked save, ordinary save -> {"kind": "date", ... "to": "2026-12-21", "at": ...}   # no undo key
    ```
- **The cap** (R-E1-B9-4). One record short of 32 MiB:
  - two writes are refused;
  - the size stays at or under the cap;
  - the full message is the last failure;
  - renaming the file starts a new log (`p7`):
    ```
    cap: size 33554422 <= cap True failures+ 2 | text: history.jsonl is full (32 MiB): ... The board is saved.
    after rename: {"kind": "blocked", ...}
    ```
- **Undo marks.** All 9 `action_undo` branches that save call `log_next(undo=True)` right before their one
  save (`app.py:5919–6174`). The capture's append undo is unmarked by R-E1-R1-13.
- **Moves between boards.**
  - The `board` record lands after the moved lines, on the target only.
  - The deep copies carry the baselines, so neither save records the moved objects.
  - The kind-line matcher follows LLR-5915 as written: the lines of a task that left the project
    move with the project. That is accepted by HLR-5915's statement, so it is not a finding.
- **Two writers.**
  - There is no lock, per R-E1-R1-9: each object logs its own diff, and there is one `write` per
    append.
  - The Windows CRT append race and Drive conflict copies remain accepted risks.
  - Team config changes are recorded at the owner's next write (E3-R1-4).
- **Hostile record lines** (`p5_reader.py`, executed). 14 lines were read and nothing raised:
  - lone surrogates in `at`, a date and an id;
  - `NaN`, a 5,000-digit integer and 30,000-deep nesting under `LINE_MAX`;
  - `undo: 1`, an extra stage key (dropped), a zone-aware `at`, a non-canonical date and a
    non-UTF-8 line;
  - CRLF endings.

  The result: `every_kind: 4 records, 10 skipped`; the legacy view gave 1 record and 2 skipped.
  A lone-surrogate task id (`t\ud800`) is recordable by the definition and reaches R2. That is a
  note for R2 and R3's HTML encoding, not a finding here.
- **Palette queries** (`p4_palette.py`). Nothing raised on `\ud800`, `\x00\x1b[31m`,
  `[b]plan[/b]`, `\u2028` and 10,000 `x`.
  - A pasted query of 5,000 one-letter words took about 48 ms per pass, under LLR-5902.8's
    100 ms.
  - `proyecto nuevo` and `ÑUEVO proyecto` find `Q`, and `reunion` finds `8`.
  - KEYMAP actions are unique, and no view-scoped row has an empty `works in`.
- **The palette gate** (`p6_gate.py`, a pilot):
  ```
  gantt 'sort' -> stack ['Screen'] [('Palette', 'Sort works in Kanban — press 4 first.')]
  pad 'all boards' -> stack ['Screen', 'CaptureView'] [('Palette', 'All boards works on the board — esc leaves this screen first.')]
  pad 'nuevo proyecto' -> stack ['Screen', 'CaptureView'] [('Palette', 'New project works on the board — esc leaves this screen first.')]
  ```
  - Over a modal, only `q` passes. The five screen keys pass only where `check_action` allows them,
    and it refuses them under any `ModalScreen`.
  - Textual's `run_action` does not consult `check_action`. That is the same as the shipped
    palette path, so it is not a regression.
- **Performance** (`p3_perf.py`, large board: 2,000 tasks, 50×32 stages, 50×200 entries):
  - snapshot: 2.6 ms;
  - `changes` for one due change: 0.2 ms;
  - `save_atomic`: 49.9 ms with the log and 46.1 ms without;
  - `board_calendar`: 0.002 ms;
  - `silent_wd`: 0.011 ms.

  The tray's recount adds one `board_calendar` per lane.
- **Privacy.** `history.py` imports no network or process module. Only stage, phase and board
  names reach the log as text, apart from E5-B9-1's id path.
- **R0b drawing** (read, not rendered).
  - `_stage_cells`' one-cell form shifts to the cell before at the field's last cell.
  - The today rule uses the original `a0`/`reach`, so the form is never blanked.
  - The closing `┫` is blanked when today sits on it, which is the shipped rule for every stage.
  - The Plan's `╶╴` mirrors it.
  - `fol_w` 21 holds ` NO FOLLOW-UP · 99wd `.

## Full/partial marks re-checked (card rule 4, sampled)

16 of 321 rows were sampled:
- R0a: LLR-5902.8/1, 5903.4/1–5, 5906.1/1–3;
- R1: LLR-5911.7/1, 5918.1/1–3, 5924.2/1;
- R0b: LLR-5960.2/1–2.

Every mark agrees with the file's own definition. Two `full` rows depend on runs that are still
**planned**:
- TC-7058, the owner's Windows Terminal `ctrl+p` pass;
- TC-7136/3's windows-latest arm (two processes appending).

## Checks not run, and why

- **Windows:** no host was available.
  - Not observed: the two-process append race, `ctrl+p` in Windows Terminal, and the CRLF that the
    board move's text-mode writes produce. The CRLF case was reasoned only: the reader strips
    `\r`.
  - These are planned for the windows-latest CI and the owner's pass.
- **kitty → herdr:** whether herdr passes `ctrl+p` to the app was not observed in the owner's
  terminal.
- **Python 3.12 (CI)** deep nesting: reasoned per R-E4-B9-12, not run.
- **Test suites:** not re-run. Running them would write caches into this read-only worktree, and
  E4's re-run is recorded (1,028 passed, 4 skipped). The E5 suite run is the conductor's.
- **80×24 captures:** not rendered by the reviewer. They are the conductor's capture step.
- **Synced drive (G:):** the latency of opening `history.jsonl` on each write that has changes was
  not reproducible here.
- **A symlinked `history.jsonl`:** the append follows the link. That is pre-existing since the
  shipped `history.append`, so it was not probed.

## Verdict

**OK to advance.** No BLOCKER or MAJOR is open. E5-B9-1 to E5-B9-5 are MINOR and go to the
backlog under the stage rule. E5-B9-1 is the one to schedule first: its fix is two operands and
one filter.
