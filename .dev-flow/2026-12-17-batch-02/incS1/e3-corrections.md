# E3 corrections — incS1 (batch 2026-12-17-batch-02)

Rulings applied: `00-e3-rulings.md` (R-E3-1..R-E3-3), `00-e2-rulings.md` (R-E2-1).
Touched: `incS1/01-requirements.md`, `incS1/graph-proto-S1.cw.md`, `incS1/examples/`
(`compute_examples.py` re-run with a throwaway HOME), `incS1/evidence/e2-lint.txt`;
cross-increment notes recorded in `incS1/01-requirements.md` §9 and `steps.log`. No change to
`taskboard/` or `tests/`.

## Findings

- E3-S1-1 (BLOCKER, design-gap): applied R-E2-1 / R-E3-2 — Definitions *Strip text*, *When strip*, HLR-5657, LLR-5657.2/.3 and AT-5657 now use the one shared rule (CR/LF/CRLF → one space, `models.strip_controls`, whitespace runs incl. tab collapsed, outer stripped, `STRIP_MAX_CHARS` 200) applied in the input subclass `WhenStripInput` on typed text, bracketed paste and `ctrl+v`; requirements slice units 1/3/4 updated; graph `clean_line`, `WhenStripInput`, `parse_when`, `echo_due`, `WhenStrip` updated and the proposed interface reversal removed; `examples.json` `hostile.crlf/lf/cr.cleaned` = `fri junk`, `hostile.crlf/lf/cr.echo` = `Not a date: due "fri junk" …`, `echo_is_due_fri` false.
- E3-S1-2 (BLOCKER, design-gap): applied — LLR-5655.2/.3 now require the pre-mutation snapshot before writing/clearing and assert the snapshot holds the pre-commit pair; slice unit 13 and graph `TaskboardApp._commit_when` take `snap = self._snapshot(task)` before mutating `start_date`/`due_date`, append it, then save/refresh.
- E3-S1-3 (MAJOR, design-gap): applied — §9 re-baseline list extended to `tests/test_links.py:522`, `tests/test_markup_sites.py:262`, `tests/test_colour_budget_app.py:467-521` (`KEYBAR_BASE`), `README.md:159` key table and new `d`/`w`/`W`/`del` assertions, keeping modal-internal `d` bindings; slice/notes record the two main-screen delete tests change `d` → `delete`.
- E3-S1-4 (MAJOR, design-gap): applied — Definitions *One outcome seat*, *Move/Clear/Direct-set outcome*, LLR-5655.1–.3 and graph `TaskboardApp._outcome` keep `title="Move"` for cascade move outcomes (shipped Move toast tests/behaviour unchanged) and define `title="When"` for the new clear/direct-set outcomes; `_apply_cascade` routes through that seat with title `Move`.
- E3-S1-5 (MAJOR, design-gap): applied as cross-increment record — §9 bullet and `steps.log` record that incS3's LLR-5679.1/LLR-5671.5/AT-5679 key-bar fixture/threshold must be regenerated against the post-incS1 KEYMAP (or wording changed from "shipped" to "current seat") by whichever increment merges second; no incS3 file edited here.
- E3-S1-6 (MAJOR, design-gap): applied — new LLR-5659.5 (and TC-6137, AT-5659, HLR-5659 statement/NC, counts) blocks Textual `focus_next`/`focus_previous`/`tab`/`shift+tab` while a strip is mounted and keeps `escape` closing; slice unit 10 and graph `TaskboardApp.check_action`, `WhenStrip` updated with a tab/shift+tab pilot arm and `focus_next`/`focus_previous` refusal.
- E3-S1-7 (MAJOR, design-gap): applied — new `WhenPlan(kind, field, target_iso, sd, dd, old_iso)` node in the proto graph and Definitions *Echo*; `echo_due` computes it with the same `today`/base rule as the preview, `_commit_when` dispatches on `kind` and passes stored `sd`/`dd` to `_apply_cascade`; slice units 1/3/13 and LLR-5655.1–.3 thresholds assert preview plan = committed dates; `examples.json` adds `echo.*.plan` (`echo.due_fri.plan`, `echo.due_clear.plan`, `echo.direct_due_today.plan`, etc.).
- E3-S1-8 (MAJOR, design-gap): applied — LLR-5653.5/.6 and HLR-5653 state the ordering check is skipped for a milestone (due words only on non-milestones) and any `start` field word on a milestone, including `start none`, is refused immediately after `parse_when` before empty/clear/date handling; slice unit 3 and graph `echo_due` updated; `examples.json` adds `echo.milestone_start_none` and `ordering.milestone_start_none`; AT-5654 updated.
- E3-S1-9 (MAJOR, design-gap): applied — Definitions *When strip*, LLR-5652.1/.3, slice units 9/11 and graph `TaskboardApp.compose`/`TaskboardApp.action_due`/entity `_when_strip` make `compose` yield no strip and `action_due` mount the one `WhenStrip` between `#viewport` and `#statusbar` (removed `compose -> WhenStrip` and `compose -> _when_strip` edges; `_close_when_strip` removes it).
- E3-S1-10 (MINOR, design-gap): listed under Addenda for E4 (incS2 rebase its `StripLine*`/`kind="add"` hooks onto incS1's pinned `WhenStripInput`/`WhenStrip` names; R-E3-2 settles one widget/input). Proto graph `WhenStripInput`/`WhenStrip` note the shared base/overridable hooks today.
- E3-S1-11 (MINOR, design-gap): applied as requirement text fix — definitions, slice rows, questions and examples use `strip.clean_line`, `strip.STRIP_MAX_CHARS` and `examples.json strip_max_chars` (renamed from `max_text`/`STRIP_MAX`/`clean_text`); `compute_examples.py` and `examples.json` updated.
- E3-S1-12 (MINOR, design-gap): applied per R-E3-3 — `_outcome(text, undo=True, title="Move")` receives a suffix-less message and appends ` · u undo` when `undo` is true; Definitions *One outcome seat*/*Move outcome*/clear/direct outcomes, LLR-5655.1–.3, slice unit 14, graph `_outcome`/`_apply_cascade`/`_commit_when` and example `toasts.*` updated (cascade/week totals now end ` · m … · u undo`; clear/direct final texts unchanged; base message is the string without the suffix).
- E3-S1-13 (MINOR, design-gap): applied as requirement text fix — Definitions *Echo line*, LLR-5654.6 (markup-inert arm, 3/3), AT-5657 (literal `[b]x[/b]` arm), slice unit 4 and graph `WhenStrip`/`on_resize`/`_on_when_changed` specify a one-row `Static` (height 1, `no_wrap`, no horizontal padding) fed only Rich `Text(Echo.text)`, cut to actual content width with `…`.
- E3-S1-14 (MINOR, design-gap): listed under Addenda for E4 (direct/clear atomic write + read-only/OSError rollback and warning path is a new If requirement/NC, not a text fix to an existing requirement).

## Addenda for E4

- **E3-S1-10 — incS2 strip-symbol rebase.** R-E3-2 keeps one widget/input; incS2's graph nodes `StripLine.add_bindings`, `StripLine.add_hint`, `StripLine.on_paste`, `StripLine.action_close`, `[Data: StripLine.line]` and kind `add` must be rebased onto incS1's pinned `WhenStripInput`/`WhenStrip` (the shared base with overridable paste/hint/bindings hooks noted in the incS1 proto graph), not a second widget.
- **E3-S1-14 — direct/clear board-write failure path (Windows-first).** Specify `save_atomic()` for the new direct/clear commit path (or state parity), wrap the write to restore the pre-commit snapshot/undo push on `OSError`/`PermissionError`, notify the error with `markup=False`, add an If requirement and NC for a failed/read-only board write, and add a Windows CI test.
- **E3-S1-5 follow-through at the second merge.** Regenerate incS3's `keybar` fixture/examples (or change LLR-5679.1 wording) against the post-incS1 KEYMAP; incS1's own `KEYBAR_BASE`/README re-baseline is recorded in §9 and must land with incS1.
- **E3-S1-1 clean_line shared-name check for incS2.** Confirm incS2's `clean_line` implementation matches S1's order (CR/LF/CRLF → space before `models.strip_controls`; tab collapsed to one space; outer strip; cap 200) and its examples `hostile.crlf/lf/cr` remain aligned (already read as spaces there).

## Final lint and counts

$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-02/incS1/graph-baseline-S1.cw.md
not read=0 nodes=24 entities=3 edges=22
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-02/incS1/graph-proto-S1.cw.md
not read=0 nodes=23 entities=8 edges=58

New requirement count: 46 requirements (9 HLR + 37 LLR; added LLR-5659.5), 9 AT, 37 TC
(TC-6101..6137; TC-6138..6139 headroom); 4 source files, 16 slice units.
