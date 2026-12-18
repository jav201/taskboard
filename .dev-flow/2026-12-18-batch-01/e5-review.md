# E5 review: batch 8 (notice tray, Plan engine, Plan view, keep/undo/quit/Q)

**Reviewer:** E5, one pass, code and security together (`roles/reviewer.md`, E5 part).

**Scope read:** `git diff 9cf0f6c..HEAD -- taskboard` on `e5/review` (2ed129f). That covers:
- the new files `taskboard/tray.py`, `plan.py` and `plan_view.py`;
- the batch-8 hunks in `app.py`, `ribbon.py`, `keymap.py`, `models.py`, `views.py` and `modals.py`.

Some code outside the diff was read because the change calls it:
- `dates.py` (Calendar, `add_workdays`, `LIMIT_DAYS`);
- `models.strip_controls`, `normalise_stage*`, `Project.from_dict`, `Board.save`/`save_atomic`;
- `boards._key` and `Registry.entry_for`;
- `entries.open_roadblocks`/`project_entries`;
- `ConfirmModal`;
- `__main__.open_app`;
- `action_undo`'s other branches.

**Requirements read:**
- `COMMISSION.md`, `interfaces.md` and the `00-e1`, `00-e3` and `00-e4` rulings;
- `incP3/01-requirements.md` in full;
- for P0–P2, the HLR sections and the LLRs each finding cites.

**How the probes ran:**
- Location: `/tmp/e5probe/*.py`, with `HOME=$(mktemp -d)` and `PYTHONPATH=<worktree>`.
- Python 3.14.10 and Textual 8.2.8.
- Most probes build their boards with the batch's own `tests/plan_keep_fixture.py`.
- None of them touched `~/.taskboard`, the clipboard or another worktree, and none ran a git command that changes state.
- The early probes left gitignored `__pycache__/` folders in `taskboard/` and `tests/`, created 12:50–12:51. They hold bytecode and can be rebuilt. They are left in place because removing them takes an `rm -rf`, which needs the owner's approval. The later runs set `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`.

**Counts:** 0 BLOCKER · 1 MAJOR · 6 MINOR.

---

## Findings

### E5-B8-1: MAJOR · impl · P0. The open board's roadblocks are recounted on every repaint, not only after a change

- **Where:**
  - `app.py:6159`: `refresh_view` ends with `self._tray_read(full=False)`.
  - `app.py:3684`: `_tray_read` calls `tray.live_groups`, which calls `entries.open_roadblocks` for every unarchived project.
  - `open_roadblocks` re-parses the stored entries (`project_entries`). It then scans every entry for each open roadblock, so the cost per project is O(E + R×E).
  - `refresh_view` runs on every cursor key (`action_cursor`, `action_hmove`), in every view.
- **Against:** LLR-5806.5 says "When the open board is repainted **after a change**…". The code recounts on every repaint, including one where nothing changed.
- **Evidence (`perf3.py`):** 196×62, the swimlanes view, and the open board enlarged with N projects × R open roadblocks × F other entries.

  ```
  NPROJ=10 roadblocks/proj=5  other entries/proj=100: _tray_read(full=False) 6.2 ms per refresh_view; silent rows 50
    refresh_view (swimlanes) 11.7 ms vs 5.3 ms without the tray read
  NPROJ=20 roadblocks/proj=20 other entries/proj=400: _tray_read(full=False) 51.7 ms per refresh_view; silent rows 400
    refresh_view (swimlanes) 59.1 ms vs 6.3 ms without the tray read
  NPROJ=5  roadblocks/proj=100 other entries/proj=800: _tray_read(full=False) 38.3 ms per refresh_view; silent rows 500
    refresh_view (swimlanes) 43.4 ms vs 4.3 ms without the tray read
  ```

  `perf4.py` made 20 `action_cursor(1)` moves with no data changed. That gave 3 full recounts, at 9.2 ms a move on average, against 0.2 ms with the recount stubbed.

  `perf2.py` (60 extra projects, 360 open roadblocks): the kanban costs 41.7 ms with the recount and 32.1 ms without.

  On a realistic board (10 projects, 5 open roadblocks and ~100 log entries each), each repaint doubles. The cost grows with the journal, which only grows.
- **Fix, test first:**
  - **RED test:** spy `tray.live_groups`. Make 20 cursor moves with no data change, and expect 0 calls. Today the spy counts one call per `refresh_view`.
  - **Keep GREEN:** TC-6638. `E` writes a follow-up, and the counter updates at that repaint.
  - **Product change:** recount only when the open board changed. Two ways:
    - a write counter on `Board`, bumped by `save`/`save_atomic` (every mutation of the open board saves), which `_tray_read(full=False)` compares with the count at its last recount;
    - or a memo per project keyed by `(id(project), archived, name, id(entries list), len(entries list), today)`.
  - The full reads at a switch, on `y` and at a date change stay as they are.
  - **Optional:** index follow-ups by parent in `open_roadblocks`, so it runs in O(E).

### E5-B8-2: MINOR · impl · P2. The Plan rebuilds its whole frame on every typed key; only the engine is debounced

- **Where:**
  - `plan_view.py:886`: `on_text_area_selection_changed` calls `_paint`, which calls `_compose_frame` (`:936`). This fires on every typed key, because typing moves the cursor.
  - `_compose_frame` builds every solo-slot row (`:977`) and every board row (`:984`). `foot_rows` then throws away what does not fit in the foot.
  - R-E3-B8-6 debounces the engine, which takes ~1–2 ms. The paint is the larger part of the cost, and it runs on every key.
- **Evidence:**
  - On the perf fixture (TC-6819 with a timing spy, `paintspy.py`):

    ```
    TIMING preview (linux): second fastest of 5 24.1 ms, bound 100 ms
    SPY paint: n=10 median=12.8 ms max=13.5 ms
    SPY preview: n=8 median=24.8 ms max=26.7 ms
    ```

  - On bigger boards (`perf.py`, `perf2.py`, 196×62):

    | Open board | Frame build per key |
    |---|---|
    | 24 projects | 15 ms |
    | 64 projects | 36 ms |
    | 154 projects | 56 ms |

    At 64 projects the frame builds 91 slot rows (11 ms) and 63 board rows (16 ms), but the foot shows 46 rows.
  - Within budget at the perf fixture's size. The cost grows linearly with the board, and Windows was not measured.
- **Fix:**
  - Build the foot sections only up to `foot_n` rows, and count the rest for the overflow row without drawing them.
  - Optionally, on a selection change, repaint only the cursor rows of the bars and the read-back. Everything else depends on the reading alone.

### E5-B8-3: MINOR · design-gap · P1 (I-P1-7) / P2. Turning solo off with `alt+s` can turn a stage line into a deadline or a task line

- **Where:** `plan.py:240-251` (`with_solo`, LLR-5820.14) and `plan_view.py` `action_solo` (LLR-5845.4).
- **The problem:** `! by mar 26` is a solo stage named `by mar`, 26 days long. Only the mark makes it a stage. With the mark gone, the line reads as another kind.
- **Evidence (`solo_off.py`):**

  ```
  '! by hand 2'    -> [('by hand', 2, True)]  | alt+s off -> 'by hand 2'   [] problems: Not a date: deadline "hand 2"
  '! by mar 26'    -> [('by mar', 26, True)]  | alt+s off -> 'by mar 26'   [] deadline 2027-03-26
  '! - Mockups 3'  -> [('- Mockups', 3, True)]| alt+s off -> '- Mockups 3' [] problems: A task needs a stage above it.
  ```

  The second case quietly adds a deadline. A keep would then also set the project's due date (R-OWN-8-2). The preview shows the change, so nothing is lost.
- **Other checks:**
  - A fuzz of 20,000 random lines found only these `solo-lost` cases.
  - `with_size` round-trips cleanly for 1, 5, 260 and `None`.
- **Fix:**
  - In `with_solo`, return the line unchanged when the rewritten line's `_kind(...)` is not `stage`. No non-solo spelling exists for such a name.
  - Add the case to `line_helpers.with_solo` and `round_trip`, and to LLR-5820.14's threshold.

### E5-B8-4: MINOR · impl · P2 + P0. A board's path is compared by its literal spelling, not through the registry's `_key`

- **Where:**
  - The drafts key is `str(board.path)`: `app.py:7455`, `app.py:7530` and `plan_view.py:867` (the `board_path` given at `app.py:7531`).
  - The tray jump compares `Path(e.path) == where`: `app.py:3811-3813`.
  - The registry's own rule is `boards._key` ("one spelling per file: absolute, resolved, case-normalised on Windows"), and `Registry.entry_for` uses it.
- **When it shows:**
  - `taskboard --open <path>` passes the path unresolved (`__main__.open_app`: `expand_home(unlisted)`).
  - If that path is a listed board written another way (relative, or `..`), the app still finds its registry id. `self.board.path` then keeps the typed spelling until a board switch reloads the board from the registry's path.
- **Evidence (`relpath.py`):**

  ```
  started with board_path 'desarrollo/board.json' -> board.path desarrollo/board.json board_id desarrollo
  drafts after esc: [('desarrollo/board.json', 'p-globex')]
  after switching away and back, board.path /tmp/tmpha2r7j67/desarrollo/board.json
  Plan reopened on the same project, field: ''
  waiting_drafts(): ['Portal Globex'] drafts keys: [('desarrollo/board.json', 'p-globex')]
  ---
  target: Target(board_path='desarrollo/board.json', project_id=None, kind='task', id='p-globex-t0')
  after jump: board_id comercial (start board was desarrollo) | newest notice: Desarrollo is no longer a listed board. Nothing was opened.
  ```

  - The typed draft can no longer be reached from the Plan, but the quit question keeps naming it for the rest of the session, even after a keep.
  - A jump to that board's notices is refused, although the board is listed.
  - On normal launches (the registry's last board, or `--board`), the registry path is already resolved, so the strings match.
- **Fix:**
  - Key the drafts with `boards._key(board.path)` at all three sites, or resolve the `--open` path when the board opens.
  - In `_tray_jump`, use `self.registry.entry_for(target.board_path)` and compare `_key(...)` with the open board.

### E5-B8-5: MINOR · impl · P0. The notice panel crashes at very narrow widths

- **Where:** `tray.py:351`. `Text(...).wrap(Console(width=room), room)` is called with `room = w - vis(lead) - vis(glead)`, which can be 0.
- **Evidence (`tray_narrow.py`):**

  ```
  2026-12-18 content widths that raise: [(8, 'ValueError')]
  2026-12-17 content widths that raise: [(15, 'ValueError')]
  ```

  - Below 120 columns the panel is full width, so its content is the terminal width less 3.
  - A notice from another day therefore crashes `TrayPanel.render` in an 18-column terminal, which stops the app. A today notice crashes it at 11 columns.
  - The pane splits in `herdr` can reach such widths.
- **Fix:** clamp the room (`room = max(1, …)`) before the wrap and in the one-line branch. Add the widths 1–40 as a total-function test.

### E5-B8-6: MINOR · impl · P0/P1/P2. Dead code, copy written twice, and the line kind decided in two places

- **Where:**
  - `PANEL_W` is imported and never used (`app.py:67`).
  - `tray._pad` is defined and never used (`tray.py:272`).
  - `LEGEND_LEFT`, `LEGEND_FULL` and `LEGEND_SHORT` are never used (`plan_view.py:52-57`). `legend_text` writes the same copy a second time, piece by piece.
  - `read_plan` decides each line's kind inline (`plan.py:151`, `:170-171`). `with_size` and `with_solo` use `_kind` (`:122`). That is two copies of one rule, in the module whose docstring says "one grammar, one reader".
- **Evidence:** the import and definition scan over the changed files: each name has a single occurrence, and a grep of `taskboard/` and `tests/` finds no reader.
- **Fix:**
  - Delete the three dead names.
  - Build `legend_text` from the constants, or drop the constants.
  - Make `read_plan` dispatch on `_kind(body)`.

### E5-B8-7: MINOR · design-gap · P3. Undoing a keep writes the board non-atomically

- **Where:** `app.py:5989`. The `plan` branch of `action_undo` calls `board.save()`.
- **Why it is out of line:**
  - The keep itself writes with `save_atomic` (LLR-5848.3).
  - The other undos that restore many records also write atomically: the cascade with more than one task (`:5937`) and the project order (`:6030`).
  - A keep's undo can remove up to 32 stages, 200 tasks and a due date in one write.
- **What the requirement says:** LLR-5850.2's threshold pins "one `Board.save` per `u`". The code follows the requirement, so this is a design gap.
- **Fix:** use `save_atomic` in the `plan` branch, and amend LLR-5850.2's threshold to "one atomic write".

---

## Safety claims, each with its run

- **Data safety of keep and undo (`bytes.py`):**

  ```
  open Plan + esc + y twice: writes [] | any board changed: []
  keep: writes [('save_atomic', 'desarrollo')] | changed: ['Desarrollo']
  undo: writes [('save', 'board.json', 'desarrollo')] | open board bytes equal to before the keep: True | others untouched: True
  ```

- **Last keystroke before `esc` (`esc_race.py`):** a key and `esc` in the same tick are both kept. The draft reads `'Diseño\nQAX'`, and reopening the Plan shows it.
- **FIFO and mode-000 boards registered after start (`fifo2.py`):**
  - The tray lists both as `file unreadable`.
  - The Plan shows `2 boards could not be read: their finished stages are not counted`.
  - Neither one blocks.
  - A FIFO registered *before* start still hangs the start-up home (`fifo.py`, timeout). That is the pre-existing B8-3 (R-E4-B8-17), not new.
- **Hostile stored dates (`hostile_dates.py`):**
  - Stages stored at `0001-01-01`, at `9999-12-31` and inverted, in all three states and marked solo, on all three boards.
  - No crash and no preview failure. None of them is learned from as a finished stage.
  - The keep and the undo complete.
- **Hostile typed text (`hostile_plan.py`):**
  - Markup, an ESC character, a BEL character and U+202E in step lines are painted literally: the read-back shows `[bold red]Diseño[/]`.
  - About 5,000 task lines (4,795 problems) preview in 17 ms. 9,990 stage lines (9,958 problems) preview in 28 ms.
  - The quit question's `ConfirmModal` wraps its message in `Text(...)` and never parses it.
- **Engine fuzz (`fuzz_sched.py`):** 3,000 random plans with solo, alongside, deadline and busy slots, against a holiday calendar.
  - 0 violations.
  - Checked: no solo step overlaps a slot or another solo step; nothing starts before today; every start and end is a working day; every size is exact; `fits`, `short` and `latest_start` are consistent; and no later start fits when `fits` is true.
- **Frame widths at 80×24, 120×30, 196×62 and 194×29 (`widths.py`):**
  - Every row of the header and the foot is exactly the screen width.
  - Every bars row is exactly `plan_widths().bars`.
  - The field plus the bars fill the row.
  - The tray panel is 56 columns on the right from 120 columns up, and covers the whole width below that.
- **Typed keys in the Plan (`keys_in_plan3.py`):** `h j k l y q Q p u n ? # 1 4 x` all reach the field. The app's priority bindings (`hjkl`, the arrows, `tab`) are refused by `check_action` while the Plan is on the stack. The arrows move the field's cursor.
- **Hidden toolkit toasts (`toastclick.py`):** with 12 warnings live and the panel open at 130×40, `get_widget_at` over the panel's area returns `TrayPanel`. No hidden `Toast` takes the clicks.

## The `full`/`partial` marks

- **Re-checked:** the marks of the requirements these findings touch: LLR-5806.5, LLR-5820.14, LLR-5845.4, LLR-5842.7/.8 and LLR-5850.2. Each one is `full` against its requirement as written. The gaps above are in what the requirements ask (B8-3, B8-7) or in what the tests can observe (B8-1, B8-2: timing).
- **Not re-derived:** the six `partial` marks (P1 ×2, P2 ×2, P3 ×2).

## Checks not run, and why

- **Windows:**
  - No Windows host was available, so nothing was timed on Windows: not the keystroke costs of B8-1 and B8-2, and not TC-6819's windows-latest arm.
  - Key delivery in Windows Terminal (`ctrl+s`, `alt+0…6`, `alt+s`, `y`, `Q`) was reasoned from Textual's parser and the requirements' §7 table, not observed.
- **Synced drives:** a board on a synced drive (Google Drive "G:\My Drive") can block while it is read. Those reads are synchronous on the UI thread, on `y`, at a switch and when the Plan opens. This is not reproducible here and is left as a risk.
- **Real-terminal captures:** the commission asks for kitty captures of the Plan and the tray at E5. That is the conductor's capture step, not run by the reviewer.
- **The full test battery:** not run. Only TC-6819 ran, under a timing spy; it passed on Linux and skipped its Windows arm. Suite execution is the conductor's and QA's lane, and E4's re-run is recorded (1,492 passed, 4 skipped).
- **R-E4-B8-7 (backlog B8-1):** the toolkit's toast crashing on unparseable markup was not re-probed. It is pre-existing and ruled.

## Verdict

**BLOCK-UNTIL: E5-B8-1.** Fix it test first, then the reviewer re-reads it on the diff. E5-B8-2 to E5-B8-7 are MINOR and go to the backlog under the stage rule. No BLOCKER was found.
