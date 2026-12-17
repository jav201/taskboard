# E5 code + security review — incT3 (the lens across boards)

Reviewed: `git diff 3e5cfa0 HEAD -- taskboard/lens.py taskboard/modals.py
taskboard/keymap.py taskboard/app.py` (incT3 parts), `incT3/01-requirements.md`,
`incT3/02-test-cases-T3.md`, `interfaces.md`, `00-e1-rulings.md`, `00-e3-rulings.md`,
`incT3/e3-corrections.md`, `incT3/evidence/e4-*.md`, `tests/test_lens.py`,
`tests/test_lens_app.py`, `tests/lens_fixture.py`, `tests/test_markup_census.py`,
and the lens callers in `modals.py`/`app.py`. All Python processes that imported
`taskboard` ran with a throwaway `HOME` (`HOME=$(mktemp -d)`); no network, no real
clipboard, no git state changed.

| id | tag (impl/design-gap) | severity (BLOCKER/MAJOR/MINOR) | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-T3-1 | impl | BLOCKER | **`L` inside the details modal bypasses the lens refusal and gives `LinkPicker` the `LensBoard`; picking a foreign row writes an `<entry id>:`-prefixed foreign task id into the open board's file.** `TaskDetails.action_link` calls `app.open_link_picker(...)`; `open_link_picker` builds `LinkPicker(self.board, waiter)` (`self.board` is the lens) and `_on_link_picked`/`link_tasks` resolve the predecessor and save on `self.board` (the lens). The picker lists every lens task including foreign copies (`com:t-renov`, `ops:t-mesa`); choosing one appends `com:t-renov` to an own task's `depends_on` and `LensBoard.save()` delegates to `open_board.save()`, so DEV's file receives a foreign prefixed id. Violates LLR-5624.4 ("the link picker/gantt link mode remain outside a lens and are never given the lens board") and LLR-5625.3 (the open board's file holds no foreign task/id; no `<entry id>:` prefix), and breaks the batch guarantee "the open board's file never receives a foreign row/id". Existing tests only press `L` on the main screen (`TC-5997`), not inside `TaskDetails`. | `taskboard/app.py:5790` (`TaskDetails(task, self._real_board())` from own row); `taskboard/modals.py:3620-3621` (`action_link` -> `app.open_link_picker`); `taskboard/app.py:4438-4440` (`LinkPicker(self.board, waiter)`); `taskboard/app.py:4442-4478` (`_on_link_picked`, `link_tasks` use `self.board`); `taskboard/lens.py:243-250` (`LensBoard.save` delegates). Probe run (throwaway HOME, `/home/javierg/.hermes/cache/scratch/e5_probe.py`): `lens: LensBoard lens_tag acme` / `after enter on own row: TaskDetails` / `after L in details: LinkPicker` / `link candidate ids: ['__new__', None, 'c:t-pdf', 'c:t-metricas', 'c:t-carga', None, 'c:com:t-anexo', 'c:ops:t-capac', 'c:com:t-firma', 'c:ops:t-manual', 'c:ops:t-mesa', 'c:com:t-renov']` / `after choosing com:t-renov: TaskDetails` / `DEV file t-sso.depends_on: ['com:t-renov']` / `DEV file has foreign prefixed id: True` / `COM bytes same: True` / `OPS bytes same: True`. | Guard the details-modal link path as well: in `TaskDetails.action_link`, when a lens is on, refuse with the shipped board-wide refusal (`self.app._board_wide_refusal("Link")`: `Link works on one board — esc leaves the lens first.`, markup off, title `# <tag>`/`every board`) and open no picker; also make `open_link_picker`/`_on_link_picked`/`link_tasks`/`unlink_tasks` resolve `_real_board()` outside a lens and never pass a `LensBoard` to `LinkPicker`/`GanttLinkMode` (defence in depth). Add a regression test for `↵` on own row → `TaskDetails` → `L` in kanban and gantt (no picker/no foreign candidate, or refusal exact message; DEV file has no prefixed id in `depends_on`, COM/OPS bytes identical), and widen TC-5997/AT-5624/LLR-5624.4 threshold wording to name the details-modal `L` path. |
| E5-T3-2 | design-gap | MAJOR | **`I` (templates) is missing from the lens refusal design and implementation; in a lens it opens `TemplatePicker` on the `LensBoard`, reports success, appends ghost tasks to the lens only, rewrites the open board's file, and loses the inserted tasks on recompose/leave.** R-E3-2's refused board-wide keys list (`a,p,P,f,X,O,L,K/J`), definitions *Board-wide keys* and LLR-5624.5/§6 slice unit list omit `I`/`action_templates`. The action resolves its target from `self.board` (lens; a foreign selected row yields a prefixed project id), `TemplatePicker` gets the lens board, `_on_template_picked` appends directly to `self.board.tasks` and calls `self.board.save()` (delegates to `open_board.save()`), so the open board's file is written without the tasks and the lens's new tasks vanish on the next recompose/leave. `I` is a board-wide mutating command; R-E3-2's principle ("remove, don't guard") says refuse it on any row. | `taskboard/app.py:3888-3903` (`action_templates` uses `present_project_id(self.board, ...)` and `TemplatePicker(self.board)`), `taskboard/app.py:3905-3937` (`self.board.tasks.append(new)`, `self.board.save()`); `taskboard/modals.py:2255-2308` (`TemplatePicker`); `taskboard/lens.py:252-255` (`LensBoard.add_task`); requirements definitions `01-requirements.md:121-129`, LLR-5624.5 `:530-542`, slice table `:935-1000`. Probe run (`e5_probe.py`): `after I in lens: TemplatePicker` / `template options: [('__new__', 'New template...'), ('0', 'Simple chain — 3 tasks'), ('1', 'Bugfix — 3 tasks')]` / `after choosing Simple chain: Screen` / `notifications: [('This board now counts working days...'), ("Inserted 'Simple chain' — 3 tasks into Portal Acme", 'Templates')]` / `lens has inserted tasks: ['Plan', 'Build', 'Ship']` / `DEV file has inserted tasks: []` / `DEV file rewritten (bytes changed): True` / `after leaving lens lens tasks inserted: []`. | Add `I`/`templates` to the board-wide refusal set: new fixed verb (e.g. `Templates`), `_board_wide_refusal("Templates")` at the top of `action_templates` (before `present_project_id`/`TemplatePicker`), add it to the requirements' *Board-wide keys* definition, LLR-5624.5 threshold/NC, `examples.json` `board_wide`/`board_wide_count` (recomputed with `compute_examples.py`), graph proto node/edge for `action_templates`, slice unit, and TC-6020/AT-5624 (or a new TC) covering `I` on own and foreign rows in kanban/gantt with files unchanged and no picker. |
| E5-T3-3 | impl | MINOR | **TagPicker's word field is padded by code points, not cells.** `_row_text` computes `word = clip(..., 16)` (cell-aware) then `f"{word:<16}"`; a wide Unicode tag (allowed by I-T1-1: Unicode letters; e.g. `日本語`, 6 cells) is padded with 11 spaces instead of 10, shifting the counts/boards right by 3 cells and violating LLR-5621.3 ("left-justified to 16 cells") and LLR-5621.7 width/cell rules. Existing width fixtures are ASCII only. | `taskboard/modals.py:2207-2213` (`word = clip(..., 16)`; `(f"{word:<16}", None)`); probe (`e5_probe.py` / direct `TagPicker._row_text`, throwaway HOME): `plain: '  # 日本語            1 project ·  1 open   ▌W'` / `start of '1 project': 22` vs ASCII control `ascii start of count: 19` (expected cell 19 for a 16-cell word field after the 2-cell marker). | Pad with `views.fit(word, 16)` (cell-aware) or `word + " " * max(0, 16 - cell_len(word))` (`rich.cells.cell_len`) in `TagPicker._row_text`; add a wide-tag/picker width test (or extend TC-6018 fixture) asserting the count starts at the fixed cell and the line fits the view width. |
| E5-T3-4 | impl | MINOR | **`origin()` falls back to the other item kind when the requested kind is absent, so an item not in the lens can return another item's `Origin`.** `origin(lens, item)` tries `("project", id)` then `("task", id)` for a `Project` (and vice versa for a `Task`); a `Project` not in the lens whose id equals a lens task id returns that task's `Origin` instead of `None`. Violates LLR-5625.1 ("None ... for an item not in it") on hostile/colliding ids. | `taskboard/lens.py:357-370` (`kinds = ("task", "project") if isinstance(item, Task) else ("project", "task") if isinstance(item, Project) else ...`); probe `e5_probe2.py` (throwaway HOME): `origin(lens, outside Project id=t-sso): Origin(board_id='dev', board_name='Desarrollo', board_colour='sky', own=True, original_id='t-sso')` / `is None: False`. | For `Project` check only `("project", id)`; for `Task` only `("task", id)`; only fall back for unknown item types (or return `None` when neither). Add a layer-0 assertion in TC-5998 for a colliding id of the other kind. |
| E5-T3-5 | impl | MINOR | **`tag_rows` de-duplicates contributing boards by board *name*, not by board entry.** Two active boards may share a display name (Registry `create`/`edit` do not enforce unique names); the second board's projects/open counts are added but its `(name, colour)` pair is dropped, so the row shows only the first board's colour and loses a distinct contributing board (LLR-5621.3 "contributing boards ... distinct ... in composition order"). | `taskboard/lens.py:183-184` (`if not any(b[0] == name for b in r["boards"]): r["boards"].append((name, colour))`); probe `e5_probe2.py` two boards named `Same` (`lime`, `violet`): `duplicate-name rows: [TagRow(tag=None, boards=(('Same', 'lime'),), projects=2, open=2), TagRow(tag='acme', boards=(('Same', 'lime'),), projects=2, open=2)]`. | Key the de-duplication by the board entry id (`_eid`/entry identity) while storing `(name, colour)` pairs in composition order; or define/guard duplicate board names in the registry. Add a layer-0 test for duplicate names if names remain allowed. |

## Safety runs (card point 3)

Every run below used `HOME=$(mktemp -d)` and
`/home/javierg/github/taskboard/.venv/bin/python`; no network, no real clipboard,
no git changes. The probes above are the runs that **reproduce** the defects
(E5-T3-1, E5-T3-2, E5-T3-3, E5-T3-4, E5-T3-5); the passing tests below show what
the shipped tests actually prove, not a blanket safety claim.

- **incT3 layer-0 + markup census + keymap law guards** — command:
  `HOME=$(mktemp -d) ... pytest -q -p no:cacheprovider tests/test_lens.py tests/test_markup_census.py tests/test_keymap.py`
  — output: `48 passed in 5.45s`.
- **incT3 app/AT suite (all 45 tests)** — command:
  `HOME=$(mktemp -d) ... pytest -q -p no:cacheprovider tests/test_lens_app.py`
  — output: `45 passed in 122.97s (0:02:02)`.
- **Safety-claim subset** (`TC-5999` no foreign writes, `TC-6017` delegation/raw
  bytes, `AT-5625` origin/no foreign writes, `TC-5994` row refusals, `TC-5997`
  link refusal, `TC-6020` board-wide refusals, `TC-5995` own-row edits,
  `TC-6013` unreadable/PermissionError, `TC-6015` verbatim Windows path) — command:
  `HOME=$(mktemp -d) ... pytest -p no:cacheprovider -q tests/test_lens.py tests/test_lens_app.py -k "TC_5999 or TC_6017 or AT_5625 or TC_5994 or TC_5997 or TC_6020 or TC_6013 or TC_6015 or TC_5995"`
  — output: `........... [100%]` / `11 passed, 52 deselected in 34.60s`.
  This proves the tested main-screen row-edit/refusal/undo/session paths keep
  non-open files and folders byte-identical and DEV's serialized form free of
  foreign rows/ids. It does **not** cover the `TaskDetails` `L` path, which
  E5-T3-1 reproduces as writing `com:t-renov` into DEV, nor `I`, which E5-T3-2
  reproduces as opening a picker and losing inserted tasks.
- **R-E4-1 (00-e3-rulings.md, end)** — requirement `incT1/01-requirements.md:455-463`
  has the amended LLR-5607.3 (no tags action except `tag_lens`, key list not
  pinned); the old digest assertions/helper are absent; tests were run:
  `HOME=$(mktemp -d) ... pytest -q -p no:cacheprovider tests/test_project_tags.py::test_TC_5928_keymap_keeps_p_P_and_binds_no_tags_key tests/test_project_tags_app.py::test_AT_5608_keys_geometry_and_typed_input`
  → `3 passed in 12.36s`; keymap probe output:
  `_character_to_key('#') = number_sign` / `_character_to_key('%') = percent_sign`
  / `number_sign entries: [('number_sign', 'tag_lens')]`
  / `percent_sign entries: [('percent_sign', 'marks_manager')]`
  / `tag actions: [('number_sign', 'tag_lens')]`.
  Observation: `tests/test_project_tags.py:357-358` docstring still says "the
  keymap's key list is unchanged", though the body only checks frame equality; a
  stale comment, not a requirement or behaviour gap.
- **Modal-key / README law guards** — `tests/test_modal_keys.py tests/test_readme.py`
  → `46 passed in 38.18s` (TagPicker is in the modal inventory, README key table
  matches the seat).
- **R-E3-2 listed keys** — the 9 board-wide keys and 13 row-edit keys are refused
  on own/foreign rows by the main-screen tests above (`11 passed` / `45 passed`);
  the two gaps in that guarantee are E5-T3-1 (`TaskDetails` `L`) and E5-T3-2
  (`I` templates).

## Full/partial re-check result (card point 4)

Parsed every case-table and amended-canon row of `incT3/02-test-cases-T3.md`:
**242 rows checked, 242 marked `full`, 0 `partial`; 0 test names missing from
`tests/`.** No mark was changed. I re-checked the named tests against the file's
definition ("`full` = the product itself ... produces what is asserted"): all
rows run the real `TaskboardApp` through the pilot, real `lens.py`, the real
`keymap`/`palette`/`help` or raw board files; the injected `lens._read_board_path`
spy/raising seam (`TC-6013`, `TC-6015`, `AT-5629`) and the injected failing
`run_link_migration` (`TC-6011`, `TC-6025`, `AT-5628`) are the requirement's own
seam/failure injection, and the assertions are on the real product's state/files,
so those rows remain `full`. One coverage caveat (not a mark change): `TC-6018`'s
LLR-5621.7/5 row asserts `…` somewhere in the long-tag line rather than
specifically that the word field ends with `…`, and markup inertness is enforced
by `tests/test_markup_census.py` (law guard) rather than inside `TC-6018`; the
row is still product-level `full`. Also note the missing cases for the two defects
(E5-T3-1 details-modal `L`, E5-T3-2 `I`) — their rows are absent, not mis-marked.

## Checks not run, and why

- **Whole pytest suite:** not run — owner's TEST SCOPE says only touched test
  files and the law guards, never the whole suite.
- **Other touched sibling-increment test files in full** (`test_project_order.py`,
  `test_project_order_app.py`, `test_project_tags.py`/`test_project_tags_app.py`
  beyond the targeted R-E4-1 tests, `test_lens_drawn.py`, `test_lens_drawn_app.py`,
  `test_colour_budget_app.py`, `test_marks_manager.py`, `test_legend.py`,
  `test_directory_refresh.py`, `test_modal_keys.py` already run): not run in full
  — this review scopes incT3's code/tests (`test_lens.py`, `test_lens_app.py`) and
  the named law/R-E4-1 guards; the other files serve incT1/incT2/incT4 and were
  only inspected where they pin incT3 behaviour.
- **Windows runtime checks:** not run — host is Linux. Real Windows Terminal
  AltGr+`#`/`%` delivery, `windows-latest` CI, the owner's manual checklist, real
  Windows `PermissionError`/locked-file reads and saves, and reading a real
  `G:\...` path on another drive cannot be exercised here; `#`/`%` were checked
  only through Textual 8.2.8 `keys._character_to_key` and the keymap probe above,
  and the Windows-path/`PermissionError` behaviour through the requirement's
  injected seam tests (`TC-6013`, `TC-6015`, `AT-5629`).
- **Real clipboard/network/real home:** not run — no network; all tests and probes
  used throwaway HOME and `tmp_path` fixtures; clipboard paths were not exercised.
- **`compute_examples.py` re-run:** not run — it writes
  `incT3/examples/examples.json`; no requirement/examples value was changed in
  this review, so the committed examples were read and compared by the tests
  instead.
- **Manual pilot/keyboard exploration beyond the reproduced probes:** not run —
  automated pilot tests plus the focused probes covered the reported defects and
  safety paths; no source or test file was edited in this E5 pass.
