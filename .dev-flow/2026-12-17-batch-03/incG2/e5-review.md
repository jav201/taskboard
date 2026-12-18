# E5 review — incG2 (the entry log on `E`) — batch 2026-12-17-batch-03

Reviewer: Claude (Opus 5.5), one pass, code and security. Worktree `taskboard-wt/g2-rev`, HEAD
`21bfde0` (all four increments integrated). I reviewed:
- **The code:** `git diff 5f49908 HEAD -- taskboard/entries.py taskboard/strip.py taskboard/app.py taskboard/keymap.py`,
  incG2's slice:
  - all of `entries.py`;
  - `strip.echo_entry`, `entry_outcome` and the `entry` kind of `WhenStrip`;
  - `TaskboardApp.action_entry_strip`, `_entry_selection`, `_on_entry_changed`, `_commit_entry`,
    and the `"entry"` branch of `action_undo`;
  - the `E` row in `KEYMAP`.
- **The tests:** `tests/test_entries.py`, `tests/test_entries_app.py`, `tests/entries_fixture.py`.
- **The documents:** `01-requirements.md`, `02-test-cases-G2.md`, `interfaces.md`, `00-e1-rulings.md`,
  `00-e3-rulings.md` (there is no `00-e2-rulings.md` in the batch folder, and `steps.log` records no
  E2 ruling), `e3-corrections.md`, and `evidence/e4-*.md`.

Every python run below had `HOME=$(mktemp -d)` and `PYTHONDONTWRITEBYTECODE=1`. The probes live in
`/tmp/e5rev/` and write only under fresh temp folders. No git command that changes state was run.
Nothing touched the clipboard or the network.

**Verdict: 0 BLOCKER, 1 MAJOR, 5 MINOR.** incG2's touched suites and law guards are green (Run 1).
- **Holds under a real OS error:** commit, undo and the R-E5-1 rollback, with the board file made read-only (Run 4).
- **Holds against hostile text:** typed and stored text never becomes markup (Run 2).
- **Holds on paste:** CRLF and IME text are cleaned (Run 3).
- **The one data-loss path:** committing onto an over-cap log (E5-G2-1).

## Findings

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-G2-1 | design-gap | MAJOR | **One `E` + Enter silently destroys a stored log over the cap, and `u` does not bring it back.** LLR-5711.3 reads a list over 1,000 items as no entries. LLR-5717.6 then has the next commit replace the whole list with `[new entry]` (`app.py` `_commit_entry`: `project.extra["entries"] = [record]`). The undo record keeps only the new entry's id. `u` removes it and deletes the `entries` key (LLR-5719.3), so the 1,001 stored entries are gone from disk. No notice is shown. The app itself never writes past 1,000 (`_log_full` refuses at 1,000). So the path opens through a hand edit, a merged file, or a future version with a larger cap — a forward-compatibility hazard. It contradicts US-5702's «Nothing that happens on a project is lost». | Run 5: on disk before, `1001 entries`. After `E` + `n: algo` + Enter, on disk `['30']` (one new entry), notices `[]`. After `u`, the `entries` key is `<absent>`. TC-6377[over_max] asserts the replacement and passes (Run 1). | Change the requirements and the graph. (a) Never replace a list. For any stored list of 1,000 items or more, refuse with `messages.entries_full`, as LLR-5717.7 already does at exactly 1,000; replace only a value that is not a list. (b) When a value is replaced, the undo record keeps the prior stored value and `u` restores it, so the bytes are unchanged. (c) Optionally, LLR-5711.3 reads the first 1,000 items of an over-cap list instead of none. Amend LLR-5711.3, LLR-5717.6 and LLR-5719.3, and TC-6377/6374. |
| E5-G2-2 | design-gap | MINOR | **Ordinary first words that end in a colon are read as entry kinds.** The rule takes any folded prefix of the kind words (LLR-5714.1). With an open roadblock selected — the normal state while following up — the e-mail idiom `Re: llamada con el proveedor` RESOLVES the roadblock instead of logging a follow-up. `No: hay acuerdo` becomes the note «Hay acuerdo», which drops the «No». `Ta: pendiente` becomes a task. The echo shows each reading before Enter, and `u` reverts it. | Run 6: on `e4`, `'Re: llamada con el proveedor' -> ok=True kind=resolved \| resolves «El proveedor no entrega la API de pagos» · open 8 days …`. `'No: hay acuerdo' -> kind=note \| note «Hay acuerdo»`. `'Ta: pendiente' -> kind=task`. | Accept only the single letters `b`/`n`/`t`/`r` and the whole words (`block`, `bloqueo`, `note`, `nota`, `task`, `tarea`, `resolved`, `resuelto`, `resolve`). Alternatively, require a prefix of at least three letters beyond the single letter. Any other `xx:` stays in the text. Amend LLR-5714.1 and add `Re:` and `No:` rows to `parse`. |
| E5-G2-3 | design-gap | MINOR | **A `t:` line with a past trailing date creates an inverted task.** The task gets start = today and a due before it. The shipped `d` strip refuses exactly that ("due … is before the start of …", `strip.py:221-223`). The echo also drops the year: `2025-01-15` shows as `due Wed Jan 15`. | Run 7: `'t: revisar contrato 2025-01-15' -> True \| new task «Revisar contrato» · … · due Wed Jan 15 \| plan start 2026-12-17 due 2025-01-15`. | Refuse in the echo as the `d` strip does, or leave `start_date` empty as the shipped add strip `a` does (`app.py` `Task(title, project_id, phase, due_date)`). Show the year when the due is not in the current year. Amend LLR-5717.4 and LLR-5717.5. |
| E5-G2-4 | design-gap | MINOR | **The refusal is misleading when a task is selected.** With a selected task that has no stage (its project has stages), the echo says `select a stage, a task or a roadblock first`. The focused-project fallback is never reached, because the task selection wins (LLR-5717.2). The app always selects a task when one exists (`_select_first`, G-11), and no existing task has a stage until `>` moves it. So outside the stage gantt, `E` refuses on most tasks with words the operator cannot act on. | Run 8: `('task', 't-nostage') -> False \| select a stage, a task or a roadblock first`. `('project', 'p-portal') -> True \| note «Algo» · in Integración …`. | Option 1: give a distinct message, such as `this task is in no stage — > in the gantt puts it in one, or select a stage`. Option 2 (a requirement change): fall through to the task's project's current stage. Either way, amend LLR-5717.2. |
| E5-G2-5 | design-gap | MINOR | **The new primary `E` pushes shipped keys off the key bar.** At 80 columns the gantt primary bar now sheds `↓ ↑`. At 118 the gantt "more" bar sheds `C`. The integration ruled this the shipped fit rule and re-baselined `KEYBAR_BASE`. The keys still work, but the owner was not shown the change. | `incG2/evidence/e4-integration.md`, item 2. | Record it for the owner. If it matters, make `E` non-primary in the views where it displaces arrows. |
| E5-G2-6 | impl | MINOR | **A failed undo of an entry is titled like a date move.** When the save fails on `u`, the warning carries the title `When`, from the shared `fail_save` (`app.py:5387`). A failed commit carries `Entry`. | Run 4: commit and undo notices both read `Could not save the board: [Errno 13] …`. Code: `fail_save(...)` → `title="When"`. | Pass the record kind's title (`Entry`) to `fail_save`. |

**Checked and found sound** (each claim has a run below):
- **Rollback and undo under a real `PermissionError`.** The board file was set to `chmod 444`, for a note and for a `t:` line, on commit and on undo:
  - memory, tasks, the undo stack and the file are unchanged;
  - the strip stays open and focused;
  - one plain warning is shown;
  - the retry works;
  - a second `u` restores the original bytes.
- **Markup inertness.** I tried typed `[@click=…]`, `[b]`, `[link=…]` and a stored roadblock text holding the same. The echo, status line and stored text carry no link or click span.
- **The one cleaning rule on paste and IME input.**
- **`E`, `e`, `<` and `>` reach the app.** Textual's parser, which the Windows driver feeds, delivers `E` and `e`; `<` and `>` arrive as `less_than_sign`/`greater_than_sign`.
- **`E` is free in `KEYMAP`.** Its only other binding is `PresentScreen`'s `e E` (incG4), on another screen.
- **`E` is refused in a lens** (`_board_wide_refusal`, incG3's TC-6486 green in the batch run).
- **The echo is cheap:** 19–24 ms per keystroke with 999 open roadblocks.

## Runs

**Run 1 — incG2's touched test files and the law guards (the owner's segmented rule)**
```
$ cd taskboard-wt/g2-rev && HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE \
    tests/test_entries.py tests/test_entries_app.py tests/test_when_strip.py tests/test_when_strip_app.py \
    tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py \
    tests/test_colour_budget_app.py tests/test_quick_add.py tests/test_status_line.py
322 passed in 373.15s (0:06:13)
```

**Run 2 — markup in typed and stored text** (`/tmp/e5rev/g2_probe.py`, `markup_probe`; the plain text and the spans of each widget's render)
```
MARKUP typed echo: ('note «[@click=app.quit]x[/] [b]neg[/b] [link=https://e.example]l[/link]» · in Integración (Portal Acme) · Thu Dec 17', [])
MARKUP status line: ('Noted «[@click=app.quit]x[/] [b]neg[/b] [link=https://e.example]l[/link]» · Integración · u undo', [(0, 96, '#e6edf3'), (87, 96, 'rgb(139,152,165)')])
MARKUP stored text: [@click=app.quit]x[/] [b]neg[/b] [link=https://e.example]l[/link]
MARKUP stored-roadblock echo: ('follow-up on «[@click=app.quit]boom[/] [link=https://e.example]l[/link]» · «Ok» · no new date (add next <day>)', [])
MARKUP running: True
```
The status line's only spans are its two colour styles; there is no `link` or `@click`.

**Run 3 — CRLF / control / IME paste into the `E` line** (`paste_probe`: bracketed `events.Paste("n: hola\r\nmundo\x07\ttab\r\n")`, then `ñandú` posted as composed key events)
```
PASTE input value: 'n: hola mundo tabñandú' | focus on input: True
PASTE echo: note «Hola mundo tabñandú» · in Integración (Portal Acme) · Thu Dec 17
PASTE stored text: 'Hola mundo tabñandú'
```
The paste's trailing CRLF is stripped by the shared `clean_line`, which is the shipped batch-6 rule, so the typed `ñandú` joins `tab`.

**Run 4 — a REAL `PermissionError` (`chmod 444` on the board file), on commit and on undo** (`save_fail_probe`)
```
COMMIT[n: acme pide facturación] memory entries unchanged: True | tasks unchanged: True | undo unchanged: True | file unchanged: True
COMMIT[n: acme pide facturación] strip open: True | focus on input: True | running: True
COMMIT[n: acme pide facturación] notices: [("Could not save the board: [Errno 13] Permission denied: '/tm", 'warning', False)]
COMMIT[n: acme pide facturación] retry wrote one entry: True | undo +1: True
UNDO[n: acme pide facturación] memory kept: True | tasks kept: True | record re-pushed: True | file unchanged: True
UNDO[n: acme pide facturación] notices: [("Could not save the board: [Errno 13] Permission denied: '/tm", 'warning', False)]
UNDO[n: acme pide facturación] second u removed it: True | tasks back: True | file == before: True
COMMIT[t: probar pagos en sandbox fri] memory entries unchanged: True | tasks unchanged: True | undo unchanged: True | file unchanged: True
COMMIT[t: probar pagos en sandbox fri] strip open: True | focus on input: True | running: True
COMMIT[t: probar pagos en sandbox fri] folder entries before/after: [... 'people.json'] [... 'history.jsonl', ... 'people.json']
COMMIT[t: probar pagos en sandbox fri] retry wrote one entry: True | undo +1: True
UNDO[t: probar pagos en sandbox fri] memory kept: True | tasks kept: True | record re-pushed: True | file unchanged: True
UNDO[t: probar pagos en sandbox fri] second u removed it: True | tasks back: True | file == before: True
```
After a failed `t:` commit, `history.jsonl` exists: `Board.add_task` writes its birth line before the save. LLR-5719.4 accepts this, and it matches the shipped add strip.

**Run 5 — committing onto a stored log over the cap, then `u`** (`/tmp/e5rev/g2_overcap_probe.py`)
```
on disk before: 1001 entries
after E + enter, on disk: ['30'] | notices: []
after u, on disk 'entries' key: <absent>
```

**Run 6 — first words that end in a colon** (`/tmp/e5rev/g2_kind_probe.py`, pure `strip.echo_entry`)
```
entry:e4  'Re: llamada con el proveedor'           -> ok=True kind=resolved | resolves «El proveedor no entrega la API de pagos» · open 8 days · «Llamada con el proveedor» · Integración stays blocked (1 more)
entry:e4  'n: Re: llamada con el proveedor'        -> ok=True kind=followup | follow-up on «El proveedor no entrega la API de pagos» · «Re: llamada con el proveedor» · …
stage:s3  'Re: propuesta de Acme'                  -> ok=False kind=None | r resolves the SELECTED roadblock: select it first
stage:s3  'No: hay acuerdo'                        -> ok=True kind=note | note «Hay acuerdo» · in Integración (Portal Acme) · Thu Dec 17
stage:s3  'Ta: pendiente'                          -> ok=True kind=task | new task «Pendiente» · in Integración (Portal Acme) · no due
```

**Run 7 — a `t:` line with a past trailing date** (`/tmp/e5rev/g2_due_probe.py`)
```
't: revisar contrato 2026-12-01' -> True | new task «Revisar contrato» · in Integración (Portal Acme) · due Tue Dec 1 | plan start 2026-12-17 due 2026-12-01
't: revisar contrato 2025-01-15' -> True | new task «Revisar contrato» · in Integración (Portal Acme) · due Wed Jan 15 | plan start 2026-12-17 due 2025-01-15
```

**Run 8 — a selected task with no stage** (`/tmp/e5rev/g2_task_nostage_probe.py`)
```
t-nostage project p-portal stages 4 task_stage None
('task', 't-nostage') -> False | select a stage, a task or a roadblock first
('project', 'p-portal') -> True | note «Algo» · in Integración (Portal Acme) · Thu Dec 17
```

**Run 9 — key delivery through Textual 8.2.8's parser** (the parser `win32.EventMonitor` feeds with `uChar.UnicodeChar`)
```
textual 8.2.8
E plain (Windows uChar / legacy) 'E'   -> [('E', 'E')]
e                                'e'   -> [('e', 'e')]
<                                '<'   -> [('less_than_sign', '<')]
>                                '>'   -> [('greater_than_sign', '>')]
kitty CSI-u shift+e   '\x1b[101;2u'    -> [('shift+e', None)]
```
A terminal that sends shifted letters as CSI-u (the kitty protocol's "all keys as escapes" flag) would deliver `shift+e`, which `E` does not match. Textual asks only for the disambiguate flag, so `E` arrives as text, the same as the shipped `P`, `A` and `N`. I record this but do not count it as a finding.

**Run 10 — echo cost per keystroke** (`/tmp/e5rev/g2_perf_probe.py`)
```
100 open roadblocks: echo on a stage 1 ms, on a roadblock 1 ms, ok=True
500 open roadblocks: echo on a stage 6 ms, on a roadblock 9 ms, ok=True
999 open roadblocks: echo on a stage 19 ms, on a roadblock 24 ms, ok=True
```

## Full / partial re-check (card point 4)

There are 223 case rows: 205 marked `full` and 18 marked `partial`. Every test the table names exists; I matched each `L::`/`A::` name against the files. I re-read each row's test against its requirement's Validation route.

**One mark changes:**

| case | was | now | why |
|---|---|---|---|
| HLR-5713/1 (`E` … "including … Windows Terminal's `E`") | full | **partial** | Windows Terminal delivery of `E` is shown only by the §8 source record and the parser (Run 9). The table already marks its own LLR-5713.6/3 `partial` (G-1), so the HLR roll-up cannot be `full`. incG1's HLR-5708/1 gets the same re-mark. |

**Confirmed as marked, with notes:**
- **The 18 partials.**
  - LLR-5713.5/1–6: the shipped `clean_line`.
  - LLR-5713.6/3: Windows.
  - LLR-5715.3/4: the shipped `add_workdays`.
  - LLR-5717.3/4 and LLR-5717.4/5: the plan, before the commit.
  - LLR-5717.8/2–7: `_entry_selection` called directly.
  - LLR-5719.3/4–5: the stage removed in memory.
- **LLR-5719.4/1–2 and LLR-5719.5/1–2: full.** The monkeypatched save matches the requirement's Validation route, and Run 4 shows the same with a real OS error.
- **LLR-5716.3/2, LLR-5716.3/3, LLR-5717.1/3 and LLR-5719.2/3: full at layer 0** (pure `entry_target`, `echo_entry` and `entry_outcome` on the stated premise). Note:
  - Since incG3 landed, the app cannot reach these premises: a selected note `e5` and a resolved roadblock `e3` are not drawn rows (LLR-5729.1 heals `stage_sel` to stage, task and open-roadblock rows).
  - Their pilot halves run on the `s2` stage row, a different premise.
  - The requirements still describe these selections as reachable. Amend them at the batch end, or keep them as layer-0 guards.
- **LLR-5717.6/2 (`over_max`): the mark is right.** The test proves the requirement. The requirement itself is the defect (E5-G2-1).
- **Coverage gaps that no mark covers:**
  - E5-G2-2: the `Re:` kind collision.
  - E5-G2-3: the inverted `t:` task.

## Checks not run, and why

- **Windows Terminal itself.** I did not run the `WindowsDriver` delivery of `E`, of `:`, `@` and `+` on the latam layout, of IME composition, or of `ctrl+v`, nor a real Windows `PermissionError` from a locked file. This host is Linux with no Windows console. I checked the shared parser (Run 9) and a POSIX read-only `PermissionError` (Run 4). A manual pass on Windows Terminal is still owed (G-1).
- **`ctrl+v` into the `E` line.** It reads the real clipboard, which this review must not touch. Only bracketed paste was probed (Run 3).
- **The full suite.** Not run, per the owner's segmented rule. Run 1 covers incG2's files, the strip's shipped suites (`strip.py` changed) and the key-seat and markup law guards.
- **A failure in the middle of the write** (`ENOSPC` after `Board.save`'s `write_text` truncated the file). Not run. This is pre-existing: `Board.save` is not atomic. The rollback restores memory, but a failure after truncation leaves a short file on disk. It is outside incG2's slice; I note it for the batch end.
- **Entries arriving through a teammate's `team.json`.** A new synced project brings `extra["entries"]`. That path was not exercised end to end. The reader is total (TC-6343/6344) and the echo is markup-inert (Run 2), but incG3 and incG4 draw those texts, and drawing is outside this slice.
- **The mutation battery.** Not re-run. `evidence/e4-incG2-mutants.txt` (43/45 plus the ruled re-run for F-1/F-2) is accepted as recorded.
- **`E` in the `setup` view (G-2) and the per-kind token grammar (G-3).** There is no requirement to check against.
