# E5 review — incG1 (stages in the model, the stage editor, the people email) — batch 2026-12-17-batch-03

Reviewer: Claude (Opus 5.5), one pass, code and security. Worktree `taskboard-wt/g1-rev`, HEAD
`21bfde0` (all four increments integrated). Reviewed: `git diff 5f49908 HEAD -- taskboard/models.py
taskboard/modals.py taskboard/app.py taskboard/people.py` (incG1's slice: the stage readers and
writers, `apply_project_stages`, `Board._to_dict`, `ProjectModal`'s stage editor, `ProjectPicker._on_edited`,
`TaskboardApp._on_project_added`, `PersonForm`, `people.Directory`), the four incG1 test files and
`stages_fixture.py`, `01-requirements.md`, `02-test-cases-G1.md`, `interfaces.md`, `00-e1-rulings.md`,
`00-e3-rulings.md` (there is no `00-e2-rulings.md` in the batch folder; `steps.log` records no E2
ruling), `e3-corrections.md`, `evidence/e4-*.md`. Every python run below had `HOME=$(mktemp -d)` and
`PYTHONDONTWRITEBYTECODE=1`; probes live in `/tmp/e5rev/` and write only under fresh temp folders. No
git command that changes state was run; no clipboard, no network.

**Verdict: 0 BLOCKER, 2 MAJOR, 5 MINOR.** The data-safety core holds under a real OS error (paste
below). The integrated tree is NOT green for incG1: two incG1 nodes fail at HEAD (E5-G1-1).

## Findings

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-G1-1 | design-gap | MAJOR | LLR-5709.1 / HLR-5709 / AT-5709 still require "the gantt renders identically with and without stages". incG3 now draws the stage gantt for any board holding stages (`views.render_view` → `_stage_scope` → `stage_gantt`, `views.py:10006-10028`), as incG3's requirements say. Nobody re-baselined incG1's requirement or tests. The incG3+G4 integration did not re-run `tests/test_stage_save_app.py`. TC-6338 and AT-5709 are RED at HEAD, so the batch's "integrated GREEN" does not hold for incG1. Both tests check the gantt before the agenda and the presentation, so those two frames never run at HEAD. | Run 1: `2 failed, 268 passed`, both in `test_stage_save_app.py` (`AssertionError: gantt`, frame `◆ GANTT · STAGES …`). Run 3: only the gantt differs (kanban, agenda, lanes, focus and present are equal). | Amend LLR-5709.1, HLR-5709 and AT-5709. Keep the kanban, agenda, lanes and presentation equality. For the gantt, name incG3's rule (the shipped gantt stays byte for byte for a board without stages, LLR-5721.4) and its stage gantt for a staged board. Re-baseline TC-6338 and AT-5709 the same way. Add the amended-canon row, then re-run `test_stage_save_app.py`. |
| E5-G1-2 | design-gap | MAJOR | When the editor holds no stage, text typed into its fields is silently dropped on save, with no stage and no notice. This happens on a new project before `alt+n`, and after the last stage is deleted. The four fields stay enabled and show their placeholders (`stage name`, `start`, `end`). `on_input_changed` returns when `_stage_index is None` (`modals.py` `ProjectModal.on_input_changed`). The only hint, `alt+n add` on the `Stages` label, is below the fold when the form opens (E5-G1-4). This breaks fail-loud on the owner's most natural first move. The E4 implementer flagged it ("Risks / notes for E5", first bullet), but no requirement covers it. | Run 4: `NEW rows before save: [] \| stage-name field: Diseño` → `NEW saved project has stages key: False \| notices: []`. After deleting all three stages and typing: `EDIT saved stages: None \| notices: []`. | Requirement and graph. In LLR-5704.2/.3, choose one rule and add its TC: (a) disable the three stage inputs and the Select while no draft is highlighted; or (b) the first change in an empty editor creates a draft, as `alt+n` does; or (c) `alt+s` refuses with "Add a stage first — alt+n" while a stage field holds text and no draft exists. |
| E5-G1-3 | design-gap | MINOR | The loader and the editor read stage dates by different rules. The loader keeps any `parse_iso` date (LLR-5702.7: `2099-06-30`, `1900-01-01`). `_read_stages` re-reads every draft date, stored ones included, through `read_date_word`, which refuses anything over ±20 years (`dates.LIMIT_DAYS`). A project holding such a stage cannot be saved at all, not even renamed. The notice says to use `YYYY-MM-DD`, which the field already holds. | Run 5: stored end `2099-06-30` survives load and save. A rename + `alt+s` keeps the form open with `Not a date: stage end "2099-06-30" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, and the file still reads `Portal`. | Either accept a draft date whose text equals its stored canonical value without re-reading it, or apply the same window in `normalise_stage_date`, so the loader drops what the editor would refuse. Amend LLR-5702.7 or LLR-5705.1 accordingly. |
| E5-G1-4 | design-gap | MINOR | The stage editor opens below the fold. At 118×30 and 80×24, and so at the owner's 194×29, none of its widgets is on screen when the form opens (`#f-stages` starts at y=36, the box is 21–27 rows). Scrolling, `tab` or `alt+n` reaches it. Save was already below the fold at base (y=35), so this is not new in kind, but the stage keys on the label cannot be seen on open. | Run 6: `f-stages (36, 5, False) … 'Stages' painted: False` at both sizes. Base `5f49908`: `save Region(y=35)`. | Record it for the owner. If wanted, put the stage keys where they show on open (for example the form's key line), or scroll the editor into view on open. Neither is required today. |
| E5-G1-5 | impl | MINOR | `people.Directory.edit(handle, name, role, note, email="")` defaults the email to `""`. A three-argument caller would silently erase a stored email. The only caller today, `PeopleDirectory._saved` (`app.py:1405`, `*fields` from the four-field `PersonForm`), passes it, so the trap is latent. | `grep "\.edit("`: `app.py:1405` is the only `people.edit` call. | Default to `email: str \| None = None`, meaning "keep the stored email". |
| E5-G1-6 | design-gap | MINOR | A multi-line paste into `#f-stage-name`, `#f-stage-start`, `#f-stage-end` (or `#f-email`) keeps only its first line, which is Textual `Input`'s paste rule; the rest is silently dropped. incG2's strip reads CR, LF and CRLF as one space. The commission's "typed text handles CRLF and IME paste" has no threshold in incG1. Nothing raises, and IME characters (`ñ`, `á`) are kept. | Run 7: pasting `"Diseño\r\nrápido\x07 ñandú"` gives `'Diseño'`; pasting `"fri\r\n"` gives `'fri'`, saved as `2026-12-18`. | Add a CRLF/IME threshold to LLR-5705.4 and LLR-5710.2. Either read pastes through one cleaning rule (CR/LF → space, as `strip.clean_line` does) or accept and record the first-line rule. |
| E5-G1-7 | design-gap | MINOR | Graph drift. `graph-proto-G1.cw.md` does not name the two guarded actions `stage_add_in_list` and `stage_delete_in_list`, nor their `SkipAction`; implementer deviation D-4 asked the conductor to add them. The five pre-existing coverage-drift lines noted in `e3-corrections.md` are still open. | `grep -c "stage_add_in_list\|SkipAction\|_in_list" graph-proto-G1.cw.md` → `0`. | Add the two actions (and `on_mount`, `_highlight`, `_read_stages`) to the graph, then re-lint to `not read=0`. |

Checked and found sound (each claim has a run below):
- **Save failure (R-E5-1).** The rollback works on both paths with a REAL `PermissionError` from the OS, not only the monkeypatch: the board file is read-only.
- **Markup.** Stage rows and the label are `Text` pieces, and the census passes.
- **No other board written.** TC-6339 passes.
- **Email stays in `people.json`.** TC-6507 scans `team.json` too.
- **`alt+n` / `alt+x` from the terminal's `ESC n` / `ESC x`.**
- **Key conflicts.** No App or main-screen binding uses `alt+n` or `alt+x`. The only other bindings sit on `CaptureView` and `MarksManager` (`app.py:2047`, `modals.py:3293`), which are other screens.
- **Positional calls.** `Task.stage` and `Project.stages` are appended after `id`, so shipped positional calls keep their meaning (TC-6509).

## Runs

**Run 1 — incG1's touched test files and the law guards (the owner's segmented rule)**
```
$ cd taskboard-wt/g1-rev && HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE \
    tests/test_stages_model.py tests/test_stage_editor_app.py tests/test_stage_save_app.py tests/test_people_email.py \
    tests/test_markup_census.py tests/test_keymap.py tests/test_readme.py tests/test_modal_keys.py \
    tests/test_date_echo.py tests/test_people_directory.py tests/test_people_view.py tests/test_people_picker.py
FAILED tests/test_stage_save_app.py::test_tc_6338_every_view_renders_the_same_with_and_without_stages
FAILED tests/test_stage_save_app.py::test_at_5709_no_other_surface_changed - ...
2 failed, 268 passed in 247.06s (0:04:07)
```
(Both fail at the gantt frame: `AssertionError: gantt`, staged frame `◆ GANTT · STAGES … 0 open roadblocks`.)

**Run 2 — save failure with a real OS error (`chmod 444` on the board file), both paths** (`/tmp/e5rev/g1_rollback_probe.py`)
```
EDIT fields+stages restored: True
EDIT task stages restored: True [('t1', 's2'), ('t2', 's3'), ('t3', 's9'), ('t4', None)]
EDIT file bytes unchanged: True
EDIT undo unchanged: True
EDIT screen: ProjectPicker | running: True
EDIT notices: [("Could not save the board: [Errno 13] Permission denied: '/tmp/tmpchr10nlk/board.json'", 'warning', False, 'Project')]
EDIT later save keeps name/stages: Portal ['s1', 's2', 's3']
NEW projects in memory: ['Portal'] == before ['Portal']
NEW file bytes unchanged: True | undo unchanged: True
NEW screen: Screen | running: True
NEW notices: [("Could not save the board: [Errno 13] Permission denied: '/tmp/tmpchr10nlk/board2.json'", 'warning', False, 'Project')]
NEW later save holds 'App móvil': False
```

**Run 3 — which frames differ with and without stages at HEAD** (`/tmp/e5rev/g1_frames_probe.py`, the TC-6338 boards, 118×30)
```
kanban   equal: True
gantt    equal: False
agenda   equal: True
lanes    equal: True
focus    equal: True
present  equal: True
```

**Run 4 — typing into the stage fields with no stage** (`/tmp/e5rev/g1_empty_probe.py`)
```
NEW rows before save: [] | stage-name field: Diseño
NEW saved project has stages key: False | notices: []
EDIT rows after deleting all + typing: []
EDIT saved stages: None | notices: []
```

**Run 5 — a stored stage date outside the date words' window** (`/tmp/e5rev/g1_window_probe.py`; layer-0 cross-check `read_date_word` refuses `0001-01-01`, `1900-01-01`, `2099-06-30`, `9999-12-31` while `normalise_stage_date` keeps them)
```
stored end after load+save: 2099-06-30
screen after alt+s: ProjectModal | notices: ['Not a date: stage end "2099-06-30" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD']
file name: Portal
```

**Run 6 — where the form puts the stage editor** (`/tmp/e5rev/g1_fit_probe.py` at HEAD; `/tmp/e5rev/base_fit_probe.py` on `git archive 5f49908 taskboard`)
```
(80, 24) edit box region Region(x=9, y=1, width=62, height=21) scrollable: True
   widgets (y, h, fully on screen): {'f-name': (7, 3, True), 'f-stages': (36, 5, False), 'f-stage-name': (41, 3, False), 'f-stage-state': (44, 3, False), 'save': (48, 3, False), 'cancel': (48, 3, False)}
   'Save' painted: False | 'Stages' painted: False
(118, 30) edit box region Region(x=28, y=1, width=62, height=27) scrollable: True   (same widget rows)
base 5f49908: (80, 24) save Region(x=33, y=35, …)   (118, 30) save Region(x=52, y=35, …)
```

**Run 7 — CRLF / IME paste into the stage fields** (`/tmp/e5rev/g1_paste_probe.py`)
```
field values: 'Diseño' 'fri' | row: Diseño
screen: ProjectPicker | notices: []
saved last stage: {'id': 'c79e319e', 'name': 'Diseño', 'start': '2026-12-18', 'end': None, 'state': 'planned', 'closed': None}
```

**Run 8 — terminal key delivery through Textual 8.2.8's parser** (the parser the Windows driver feeds)
```
textual 8.2.8
ESC n   '\x1bn'        -> [('alt+n', 'n')]
ESC x   '\x1bx'        -> [('alt+x', 'x')]
kitty CSI-u alt+n  '\x1b[110;3u' -> [('alt+n', None)]
kitty CSI-u alt+x  '\x1b[120;3u' -> [('alt+x', None)]
```
In Run 1, TC-6335 passes: `alt+n` and `alt+x` act from inside an input, `n` and `x` act in the list, `n` and `x` stay text in the four inputs, and they change nothing on `#f-color` or `#save`. The markup claims rest on two passes in Run 1: TC-6510 (hostile names: `Text` rows, no span, clicks run nothing) and `test_markup_census.py`.

## Full / partial re-check (card point 4)

There are 249 case rows: 247 marked `full` and 2 marked `partial`. I re-read each row's test against its requirement's route. Five marks change:

| case | was | now | why |
|---|---|---|---|
| LLR-5709.1/2 (gantt frame) | full | **RED: superseded** | The test fails at HEAD (Run 1), because incG3 draws stages on the gantt. Re-mark once E5-G1-1 re-baselines it. |
| LLR-5709.1/3 (agenda frame) | full | **not run at HEAD** | The loop stops at the gantt assertion. Run 3 shows the frame would pass. Mark it full again after the re-baseline. |
| LLR-5709.1/4 (presentation frame) | full | **not run at HEAD** | As /3 (Run 3: equal). |
| HLR-5709/1 (AT-5709) | full | **RED: superseded** | Same gantt assertion (Run 1). |
| HLR-5708/1 (AT-5708, "deliver `alt+n`/`alt+x` on Windows Terminal") | full | **partial** | Windows Terminal delivery is shown by the Textual source record (§7) and the parser (Run 8) only. The pilot posts the already-parsed key. incG2 marks the same kind of evidence `partial` (LLR-5713.6/3, G-1), so the batch should mark it one way. |

Rows confirmed as marked:
- **LLR-5708.1/1, /2: full.** The threshold names the route "posted as the terminal delivers it", and `post_key` does exactly that through the driver queue.
- **LLR-5706.2/4 and LLR-5706.6/5: partial.** Both are layer-0 `apply_project_stages` calls beside a full pilot case.
- **LLR-5707.1/1 and LLR-5707.2/1: full.** The monkeypatched `Board.save` is the requirement's named seam, and Run 2 shows the same result with a real OS error.
- **Every test named in the table exists.** I matched all 249 rows' `X::test_…` names against the files.
- **A coverage gap that no mark covers:** no case covers typing into an empty editor (E5-G1-2).

## Checks not run, and why

- **Windows Terminal itself** (the `WindowsDriver` / `win32.EventMonitor` delivery of `alt+n`, `alt+x`, plain `n`/`x`, IME composition, a real Windows `PermissionError` from a locked file). This host is Linux and has no Windows console. I checked only the shared parser (Run 8) and a POSIX read-only-file `PermissionError` (Run 2). A manual pass on Windows Terminal (latam layout) is still owed.
- **The full suite.** It was not run, per the owner's segmented rule. Run 1 covers incG1's four files plus the law guards and the shipped neighbours its requirements name (`test_date_echo`, `test_people_*`, `test_modal_keys`, `test_markup_census`, `test_keymap`, `test_readme`).
- **`ctrl+v` paste into the stage fields** (`ClipboardPasteMixin`). It reads the real clipboard, which this review must not touch. Only bracketed paste (`events.Paste`) was probed (Run 7).
- **A save failure in the middle of the write** (`ENOSPC` after `Board.save`'s `write_text` has truncated the file). Not run. It is pre-existing: `Board.save` is not atomic (`save_atomic` exists). The rollback restores memory, but a failure after the truncation would leave a short file on disk. This is out of incG1's slice and noted for the batch end.
- **Team sync push with stage keys.** Not run end to end against a real shared folder beyond TC-6305/6306/6507. The push now carries a task's `stage` id (`_to_dict(t)`), which a teammate's board reads as no stage unless it holds that stage id. This is harmless by design (LLR-5703.3) and was not probed further.
- **The mutation battery.** It was not re-run. `evidence/e4-incG1-mutants.txt` reports 63/63 KILLED, accepted as recorded.
