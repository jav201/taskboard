# E5 fixes — taskboard batch 2026-12-17-batch-01 (R-E5-1..3)

Worktree `/home/javierg/github/taskboard-wt/b5-fix`, branch `e5-batch05-fix`, base `3e5cfa0`.
All Python processes ran with `HOME=$(mktemp -d)`; no network, no real clipboard, no git state change.
Tests were written first and shown RED, then fixed and shown GREEN.

## Shared RED run (before fixes)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/b5-fix/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_lens_app.py::test_TC_6026_details_modal_L_refused_in_a_lens tests/test_lens_app.py::test_TC_6028_I_templates_refused_in_a_lens tests/test_lens.py::test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens tests/test_lens_drawn_app.py::test_TC_6067_presentation_curation_refuses_in_a_lens
FFFF                                                                     [100%]
=================================== FAILURES ===================================
________________ test_TC_6026_details_modal_L_refused_in_a_lens ________________
tests/test_lens_app.py:824: AssertionError
AssertionError: ('kanban', [])
assert False

__________________ test_TC_6028_I_templates_refused_in_a_lens __________________
tests/test_lens_app.py:903: AssertionError
AssertionError: ('t-sso', [])
assert False

________ test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens ________
tests/test_lens.py:425: AssertionError
AssertionError: assert True is False

_____________ test_TC_6067_presentation_curation_refuses_in_a_lens _____________
tests/test_lens_drawn_app.py:576: AssertionError
AssertionError: ('space', [])
assert False

=========================== short test summary info ============================
FAILED tests/test_lens_app.py::test_TC_6026_details_modal_L_refused_in_a_lens
FAILED tests/test_lens_app.py::test_TC_6028_I_templates_refused_in_a_lens
FAILED tests/test_lens.py::test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens
FAILED tests/test_lens_drawn_app.py::test_TC_6067_presentation_curation_refuses_in_a_lens
4 failed in 4.52s
```

The full pytest FAILURES tracebacks (4 failures, 173 lines) were captured in
`/home/javierg/.hermes/cache/scratch/e5-red.txt`; the exact commands and
`taskboard.__file__` line are above, and the four failure assertions are pasted per finding below.

## R-E5-1 — `L` in a lens by every path, and the link-writer guard (E5-T3-1)

- Tests:
  - `tests/test_lens_app.py::test_TC_6026_details_modal_L_refused_in_a_lens` (TC-6026, LLR-5624.4):
    `enter` on own `t-sso` in the acme lens opens `TaskDetails`; `L` inside it in kanban and gantt
    shows `board_wide_refusal.messages["L"]` (title `# acme`, markup off), opens no
    `LinkPicker`/`GanttLinkMode`, leaves every board file byte-identical and keeps the lens.
  - `tests/test_lens.py::test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens` (TC-6027,
    LLR-5624.8): while the acme lens is on, `link_tasks(t-sso, com:t-renov)` returns False, notes
    `Link works on one board — esc leaves the lens first.` (title `# acme`, markup off), leaves
    `t-sso.depends_on == []`, every board file byte-identical and no `com:` id in DEV's `depends_on`.
- RED excerpt (from the shared RED run above):
  ```
  FAILED tests/test_lens_app.py::test_TC_6026_details_modal_L_refused_in_a_lens
  AssertionError: ('kanban', [])
  FAILED tests/test_lens.py::test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens
  AssertionError: assert True is False
  ```
  `taskboard.__file__` printed: `/home/javierg/github/taskboard-wt/b5-fix/taskboard/__init__.py`.
- Fix (file:line):
  - `taskboard/modals.py:3620-3622` — `TaskDetails.action_link` refuses in a lens with
    `self.app._board_wide_refusal("Link")` before `open_link_picker`.
  - `taskboard/app.py:4427-4431` — `open_link_picker` refuses in a lens and otherwise passes
    `self._real_board()` to `LinkPicker` (never the `LensBoard`).
  - `taskboard/app.py:4434-4443` — `_on_link_picked` resolves the predecessor on `_real_board()`.
  - `taskboard/app.py:4458-4475` — `link_tasks` refuses any predecessor id `not a task of the
    OPEN board` (returns False, board-wide `Link` refusal in a lens, no mutation/save).
- GREEN run (with the other new tests; shared command):
  ```
  $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
  /home/javierg/github/taskboard-wt/b5-fix/taskboard/__init__.py
  $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_lens_app.py::test_TC_6026_details_modal_L_refused_in_a_lens tests/test_lens_app.py::test_TC_6028_I_templates_refused_in_a_lens tests/test_lens.py::test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens tests/test_lens_drawn_app.py::test_TC_6067_presentation_curation_refuses_in_a_lens
  ....                                                                     [100%]
  4 passed in 6.48s
  ```
- Requirement changes: `incT3/01-requirements.md` LLR-5624.4 amended (details-modal `L` path,
  4/4 threshold, TC-6026), new LLR-5624.8 (link-writer foreign predecessor guard, TC-6027),
  HLR-5624 statement, definitions, AT-5624, slice unit 52 and counts updated; test-case rows
  LLR-5624.4/3, LLR-5624.8/1, TC-6026/1, TC-6027/1 added in `incT3/02-test-cases-T3.md`.

## R-E5-2 — `I` (templates) refused in a lens (E5-T3-2)

- Test: `tests/test_lens_app.py::test_TC_6028_I_templates_refused_in_a_lens` (TC-6028, LLR-5624.7):
  in the acme lens `I` on own `t-sso` and foreign `ops:t-mesa` shows exactly
  `Templates works on one board — esc leaves the lens first.` (title `# acme`, markup off), opens no
  `TemplatePicker`/`TemplateEditor`, changes no lens state and leaves every board file byte-identical.
- RED excerpt (from the shared RED run above):
  ```
  FAILED tests/test_lens_app.py::test_TC_6028_I_templates_refused_in_a_lens
  AssertionError: ('t-sso', [])
  ```
  `taskboard.__file__` printed: `/home/javierg/github/taskboard-wt/b5-fix/taskboard/__init__.py`.
- Fix (file:line):
  - `taskboard/app.py:3874-3881` — `action_templates` calls `self._board_wide_refusal("Templates")`
    first on any row, before `present_project_id`/`TemplatePicker`.
  - `.dev-flow/2026-12-17-batch-01/incT3/examples/compute_examples.py` `BOARD_WIDE` gains the `I`
    entry (`verb` `Templates`, message `Templates works on one board — esc leaves the lens first.`);
    `examples.json` regenerated with a throwaway HOME (`board_wide_count` 10,
    `board_wide_refusal.messages["I"]`). `TC-6020` / `AT-5624` / `TC-5999` now exercise the 10
    board-wide keys; forbidden-screen lists strengthened with `TemplatePicker`.
- GREEN run: included in the shared GREEN run above (`4 passed in 6.48s`, test passed).
- Requirement changes: `incT3/01-requirements.md` new LLR-5624.7 (with exact message, 2/2
  threshold, NC, TC-6028); LLR-5624.5 and definitions *Layer keys* / HLR-5624 statement updated
  to 10 board-wide keys including `I` (`Templates`); AT-5624, slice unit 51 and counts updated;
  test-case rows LLR-5624.7/1 and TC-6028/1 added in `incT3/02-test-cases-T3.md`.

## R-E5-3 — Presentation curation read-only in a lens (E5-T4-1)

- Test: `tests/test_lens_drawn_app.py::test_TC_6067_presentation_curation_refuses_in_a_lens`
  (TC-6067, LLR-5635.5): in the acme lens presentation, views 1/2 `space`/`a`/`u` and view 3 the
  same plus `K`/`J`/`shift+up`/`shift+down` each refuse with the exact lens message (verbs `Hide`,
  `Show all`, `Hidden list`, `Presentation order`; title `# acme`, markup off), open no
  `PresentHiddenPicker`, change no `show_in_present`/`present_rank`, leave every board file
  byte-identical; `1`/`2`/`3`/`tab`/`shift+tab` still switch views and `x` writes
  `present-2026-12-17.html` matching `deck.sha256_view3`.
- RED excerpt (from the shared RED run above):
  ```
  FAILED tests/test_lens_drawn_app.py::test_TC_6067_presentation_curation_refuses_in_a_lens
  AssertionError: ('space', [])
  ```
  `taskboard.__file__` printed: `/home/javierg/github/taskboard-wt/b5-fix/taskboard/__init__.py`.
- Fix (file:line):
  - `taskboard/app.py:340-348` — new `PresentScreen._lens_refusal(verb)` notifies the exact
    `<Verb> works on one board — esc leaves the lens first.` (lens title, markup off) when the
    presented board is a `LensBoard`.
  - `taskboard/app.py:531-535` (`action_hide`), `:557-559` (`_hide_all`), `:586-589`
    (`action_show_all`), `:619-625` (`action_reorder`), `:666-670` (`action_hidden_picker`) —
    refuse in a lens before any mutation/save/picker; removed `_curation_notice`/`_curate_own`
    and the E3-T4-8 own-row gating (remove, don't guard).
- GREEN run: included in the shared GREEN run above (`4 passed in 6.48s`, test passed).
- Requirement changes: `incT4/01-requirements.md` new LLR-5635.5 under HLR-5635 (exact verbs,
  17/17 threshold, NC, TC-6067), HLR-5635 statement, definitions *Presentation curation refusal
  message*, scope note, AT-5635, slice unit 20 and counts updated; test-case rows
  LLR-5635.5/1, HLR-5635/3, AT-5635/5 and TC-6067/1 added in `incT4/02-test-cases-T4.md`.

## Final run — touched suites + law guards

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/b5-fix/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_lens.py tests/test_lens_app.py tests/test_lens_drawn_app.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
........................................................................ [ 47%]
........................................................................ [ 94%]
........                                                                 [100%]
152 passed in 278.43s (0:04:38)
```

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-17-batch-01/inc*/01-requirements.md" --base 3e5cfa0 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT4/01-requirements.md
trace_check: 4 US, 220 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
```

(US/CASE/TEST/SLICE are gap-free; only the pre-existing EVID gaps remain — no
`04-validation.md` exists beside any increment's requirements and git state was not changed.)
