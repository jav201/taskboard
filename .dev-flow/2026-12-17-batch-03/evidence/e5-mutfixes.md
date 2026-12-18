# E5 second fix round — the mutant rulings of incG3 and incG4 (batch 2026-12-17-batch-03)

**Verdict: all 7 rulings done. 6 survivors now KILLED: incG3 59/59, incG4 45/45. F-4's RED test is
GREEN. The touched set and the law guards: 448 passed.**

- Agent: Claude (Opus 5.5) subagent.
- Worktree: `taskboard-wt/b7-mutfix`, branch `e5-batch07-mutfix`, base HEAD `59a4174`.
- No git command that changes state was run.
- Every python that imported `taskboard` ran with `HOME=$(mktemp -d)`.
  - The mutant runners also give each pytest its own fresh HOME.
- Nothing touched `~/.taskboard`, the clipboard (the fixtures' `no_clipboard` is autouse) or another worktree.
- No run took the whole suite.
- A coordinator pause (no pytest until 22:14) was honoured until it was lifted. Tests and the patch were written meanwhile, and the patch was applied only after the RED run.

## Source files changed (4, the cap)

| file | change |
|---|---|
| `taskboard/views.py:8495` | new `_present_hidden_task_ids(board, project)`. It holds the ids of the tasks the presentation hides: `show_in_present` off, or a hidden class's milestone (`present_tasks_m`'s two rules). In a lens a task counts on its project's origin board only, matched by `Origin.original_id`, the id the entries store. |
| `taskboard/views.py:8515` | `_entries_in_order(board, project)` drops every entry whose `task_id` is in that set. Its two callers pass their board: `present_entries_block` `:8539` and `present_entries_data` `:8573`, docstring included. |
| `taskboard/app.py:744` | `action_export` reads the deck rows through the presented board: `present_entries_data(self._board, ids, today)`. `ids` still comes from the proxy's projects. The proxy drops the hidden tasks, so the rule needs the board that still holds them. Comment updated at `:736-740`. The `EXPORT_GATE` anchor line is kept. |
| `taskboard/report_deck.py:20, :522-525` | `render` flattens every project name with `flat`. This covers the cover's scope line, the overview and the slide head. The fix sits in the shared renderer, so `H`'s deck and `x`'s keep identical bytes (LLR-4501.3/.4). |
| `taskboard/report_html.py:26, :29` | `flat = _entry_flat`, re-exported beside `esc = _e`. The deck may import nothing of the package but `report_html` (TC-3104, LLR-3101.3). |

**Correction during the round.** My first version imported `_entry_flat` straight from `views` into `report_deck.py`. The extra targeted run caught it: `test_report_deck.py::test_TC_3104_the_deck_reads_the_dict_only` went RED (`Left contains one more item: ('taskboard.views', ['_entry_flat'])`). The deck now gets the function through `report_html`, the same route `esc` takes, so the flatten rule still has one home. **Conductor: please confirm this route.** The alternatives were a second, stdlib-only flatten rule in the deck, or flattening in `extract`. Flattening in `extract` would also change the H file-name slug for names with runs of spaces.

## incG3 — test strengthenings (no product change)

### F-1 — LLR-5721.1 · TC-6381

- New test `tests/test_stage_gantt_frame.py:62` `test_TC_6381_LLR_5721_1_a_part_whose_count_is_0_is_left_out`.
- Setup: App móvil focused. It has 0 blocked stages and 0 open roadblocks; its only roadblock is resolved.
- It asserts the head's right summary is exactly `0 open roadblocks`, with no `▲` and no `without follow-up` part.
- GREEN on the product.

### F-2 — LLR-5727.9 · TC-6486

- Changed `tests/test_stage_gantt_keys.py:234`.
- A `monkeypatch` spy on `strip.echo_entry` records the selection the strip receives at `E`.
- For `stage_s3` and `open_e4` it asserts that selection equals `stage_sel`. It asserts the same of `app._entry_selection()`.
- The old assertions are kept.
- GREEN on the product.

### F-3 — LLR-5729.3 · TC-6413

- `_literal_ok` (`:502`) now checks every occurrence of `literal.hostile` on a line, not only the first. That includes the head's focus suffix.
- The suffix assertion now needs the closing `)`: `("(focused: " + H + ")") in ls[0]` (`:539`).
- GREEN on the product.

### Re-run lines (appended to `incG3/evidence/e4-incG3-mutants.txt`)

Driver: `incG3/evidence/e5-ruled-rerun.py`. It runs the runner unchanged with REPO, OUT and MUTANTS overridden, like incG2's. The runner has no per-mutant selector, and run whole it would overwrite the transcript.

```
LLR-5721.1 always draw the blocked-stages part (0 blocked stages): KILLED (exit 1) target -k TC_6381 in tests/test_stage_gantt_frame.py [mutated: taskboard/views.py]
LLR-5727.9 hand incG2 selected_task_id instead of stage_sel: KILLED (exit 1) target -k TC_6486 in tests/test_stage_gantt_keys.py [mutated: taskboard/app.py]
LLR-5729.3 cut name painted through rich.markup.escape after rstrip: KILLED (exit 1) target -k TC_6413 in tests/test_stage_gantt_keys.py [mutated: taskboard/views.py]
counts: KILLED 3 — total 3
```

Cause check (`--tb=line`): each kill fails on the new assertion.
- frame `:77`: `▲0 blocked stage · 0 open roadblocks`.
- keys `:265`: the strip received `('project', 'p-portal')`.
- keys `:539`: the suffix shows `\\`, two backslashes.

**incG3 final: KILLED 59/59, SURVIVED 0.**

## incG4

### F-1 — LLR-5733.5 · TC-6431 (strengthening)

- New test `tests/test_followup_notice.py:203` `test_TC_6431_LLR_5733_5_a_wide_glyph_line_is_cut_in_cells`.
- The roadblock text is 40 CJK glyphs: the line is 70 characters and 110 cells.
- At each width the test asserts the exact cut: `«` + k glyphs + a pad space where one wide glyph does not fit (at 57) + `…`, with `vis == cw`.
- GREEN on the product.

### F-2 — LLR-5737.3 · TC-6446 (strengthening)

- Changed `tests/test_present_entries_deck.py:159, :167`.
- A spy on `report_deck.render` captures the dict `x` hands it.
- The `entries` keys must be among the deck's own project keys:
  - `{p-portal}` in view 1;
  - Fixture P's shown projects in view 3 (`{sp1, sp2}`, or `{sp1}` with sp2 hidden);
  - never the archived one.
- GREEN on the product.

### F-3 — LLR-5738.3 · TC-6450 (product gap, test first)

New tests use a project named `Portal\tAcme\r\nDos`, stage s3 named `Integra\r\nción\tfinal`, and a board named `Calidad\r\n\tInterna`:
- `tests/test_present_entries_deck.py:300` `..._a_CR_LF_TAB_name_reaches_the_deck_flat`: `x` deck. **RED → GREEN.**
- `tests/test_followup_notice.py:241` `..._a_CR_LF_TAB_project_and_board_name_flattened`: notice. GREEN on the product; it kills the mutant.
- `tests/test_present_entries_views.py:470` `..._a_CR_LF_TAB_project_name_flat_in_the_view_3_suffix`: view 3 LOG rows. GREEN on the product; it kills the mutant.

### F-4 — LLR-4502.1 (product defect, test first)

- `tests/test_present_entries_deck.py:273`: E4's RED test, unchanged.
- New `tests/test_present_entries_views.py:494` `test_LLR_4502_1_the_LOG_block_holds_no_entry_of_a_hidden_task`.
  - Setup: views 1, 2 and 3, with Portal logging e5, e6, e6f1 and e7.
  - Control: with `t-sso` shown, e7 is drawn.
  - With `t-sso` hidden, e7 is not drawn, the other three rows stay, and `Login con SSO` is drawn nowhere.

RED on the unfixed product, then GREEN after the fix:

```
taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-mutfix/taskboard/__init__.py
$ pytest tests/test_present_entries_deck.py tests/test_present_entries_views.py tests/test_followup_notice.py -k "LLR_4502_1 or TC_6450"
E       assert not ['Dec 16 · + Acme pide SSO: se agrega la tarea · Integración']
tests/test_present_entries_deck.py:296: AssertionError
E       assert '<span class="pname">Portal Acme Dos</span>' in '<!doctype html>...
tests/test_present_entries_deck.py:324: AssertionError
E               AssertionError: (True, 'gantt', ['── LOG · the entries on the same days ──...
tests/test_present_entries_views.py:522: AssertionError
FAILED tests/test_present_entries_deck.py::test_LLR_4502_1_x_holds_no_entry_of_a_hidden_task
FAILED tests/test_present_entries_deck.py::test_TC_6450_LLR_5738_3_a_CR_LF_TAB_name_reaches_the_deck_flat
FAILED tests/test_present_entries_views.py::test_LLR_4502_1_the_LOG_block_holds_no_entry_of_a_hidden_task
3 failed, 5 passed, 66 deselected in 1.26s
--- fix applied (views.py, app.py, report_deck.py; later report_html.py, see the correction) ---
taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-mutfix/taskboard/__init__.py
8 passed, 66 deselected in 1.33s
```

On the unfixed product the deck wrote `Project Portal\tAcme\nDos on Main`, `<text …>Portal\tAcme\nDos</text>` and `<span class="pname">Portal\tAcme\nDos</span>`. The entry rows' stage was already flat.

### Re-run lines (appended to `incG4/evidence/e4-incG4-mutants.txt`)

- Driver: `incG4/evidence/e5-ruled-rerun.py`.
- LLR-5737.3 is **re-anchored** on the fixed `action_export` line. The mutated lines are byte-identical to the first pass's mutant: `ids` from `self._board.projects`.

```
LLR-5733.5 notice lines cut with Python len(): KILLED (exit 1) target -k TC_6431 in tests/test_followup_notice.py [mutated: taskboard/app.py]
LLR-5737.3 the source board's projects iterated instead of the deck's (re-anchored on the E5 fix): KILLED (exit 1) target -k TC_6446 in tests/test_present_entries_deck.py [mutated: taskboard/app.py]
LLR-5738.3 rows composed before stripping/flattening: KILLED (exit 1) target -k TC_6450 in tests/test_followup_notice.py tests/test_present_entries_views.py tests/test_present_entries_deck.py [mutated: taskboard/views.py]
    FAILED ...test_followup_notice.py::test_TC_6450_LLR_5738_3_a_CR_LF_TAB_project_and_board_name_flattened
    FAILED ...test_present_entries_views.py::test_TC_6450_LLR_5738_3_a_CR_LF_TAB_project_name_flat_in_the_view_3_suffix
    FAILED ...test_present_entries_deck.py::test_TC_6450_LLR_5738_3_a_CR_LF_TAB_name_reaches_the_deck_flat
counts: KILLED 3 — total 3
```

Cause check: each kill fails on its new assertion.
- notice `:221`: the 110-cell line is left uncut.
- deck `:163`: the entries keys `{main:p-app, main:p-portal}` are not among the deck keys `[main:p-portal]`.
- notice `:258`: the notice splits into `'Portal\tAcme'` / `'Dos'` / `'Calidad\r'` lines.

After the TC-3104 correction, the same subset was re-run on the final code and appended as a second ruled section: `counts: KILLED 3 — total 3`, all three baselines exit 0.
- The incG3 re-run already ran after the views/app fix. The later change only routes an import between `report_deck` and `report_html`, which no incG3 target reaches.

**incG4 final: KILLED 45/45, SURVIVED 0.**

## Touched set and law guards

```
$ HOME=$(mktemp -d) .venv/bin/python -m pytest -p no:cacheprovider -q tests/test_stage_gantt_*.py tests/test_followup_notice.py tests/test_present_entries_*.py tests/test_present_html_export.py tests/test_lens_drawn.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-mutfix/taskboard/__init__.py
448 passed in 401.58s (0:06:41)          # final code (after the TC-3104 correction)
```

Extra targeted run on the final code, because `report_deck.render` (H's deck) and the present LOG reader changed. These files are outside the ruled set: `test_report_deck`, `test_report_export_app`, `test_report_html`, `test_present_milestone_row`, `test_colour_notes`, `test_present`, `test_present_all`, `test_present_polish`, `test_present_backlog_round`, `test_present_narrow`.

```
261 passed, 7 skipped in 89.16s (0:01:29)
```

- All 7 skips are `test_report_deck.py` browser nodes: `could not import 'playwright.sync_api'`. Playwright is not installed.
- The same run before the correction was `1 failed (TC-3104), 260 passed, 7 skipped`.

## New finding — not fixed (scope)

**View 3's project header row paints a raw project name. View 1/2's title probably does too.**
- View 3 was probed. For view 1/2, `render_present` paints `escape(proj.name)`; that was read, not probed.
- Both surfaces predate LLR-5738.3.
- A name holding TAB or LF reaches the frame unflattened.
- Probe output: view 3's header prints `'⟦ ■ Portal\tAcme'` and the next line begins `'Dos 1 ┆…'`. The row splits in two.
- Cause: `Board.load` keeps tab and newline (the load rule), and these shipped rows use `escape(name)` alone.
- Not fixed: this ruling covers notice/entry/deck rows only. Needs a ruling.
- The new view-3 test checks the LOG rows only, and says so in its docstring.

## Risks and pending items

- **Anchors moved.** F-4's fix moved three first-pass incG4 anchors:
  - `IN_ORDER` (LLR-5738.5);
  - `DATA_ROWS` (LLR-5737.1);
  - `EXPORT_SCOPE` (LLR-5737.3, re-anchored above).
  - LLR-5736.2's mutant text also calls the old `_entries_in_order(p)` signature.
  - A full re-run of `incG4/evidence/mutant_runner.py` would report ANCHOR-MISSING for the first three, and a TypeError kill for 5736.2. Re-anchor them before any full re-run.
- **H's deck changes.** The project name is now flattened in H's deck too (by design, for byte identity with `x`). A name with tabs, newlines or runs of spaces now writes collapsed bytes. Browsers collapse that whitespace anyway, so the visible result is the same.
  - Board names and task titles in either deck are not flattened; they are outside the ruling.
- **"Hidden" is narrow.** It means `show_in_present` off or a hidden class's milestone. Entries of an archived task, or of a deleted task, stay listed.
  - A hidden task's title written into some other entry's free text is not filtered.
- Lens matching (`Origin.original_id`) is covered by reasoning only. No lens test hides a task and shows entries.
