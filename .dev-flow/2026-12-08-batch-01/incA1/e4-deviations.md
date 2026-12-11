# E4 deviations and integration notes — incA1 (integrator: Claude Opus 5.5)

Implementer: DeepSeek v4 Pro via Hermes (15 calls, $0.10). Tester: MiniMax-M4 via Hermes (83 calls).
Both in worktree `taskboard-wt/incA1`, branch `e4-incA1`, from `ae43f24`.

- **R-E4-1 (LLR-5006.1).** Textual 8.2.8 posts `events.TextSelected` on every mouse-up, whatever
  `ALLOW_SELECT` says (measured by the tester), so "no `Selected` event" is unsatisfiable. The observable is
  "the screen holds no selected text after a drag"; requirement, threshold and NC amended in place.
- **R-E4-2 (LLR-5008.2).** The control-character arm: the board door and the renderer drop C0 bytes, so the
  painted title is the sanitised title (`ctl\x07char` paints `ctlchar`). Amended in place.
- **Implementer deviation (naming).** `_pad`'s width memo lives in a new private helper `_pad_width(markup)`
  (bounded `lru_cache`, `_STRIP_CACHE_MAX`), because `_pad(markup, width)` takes two arguments and the
  graph's memo is keyed on the markup only. Behaviour as the graph states.
- **Re-baselined law guard.** `tests/test_markup_census.py`: the `TaskboardApp._repaint_flow` exemption is
  removed (the site is deleted) and the `refresh_view` exemption follows the new call text
  (`tick=_RENDER_TICK`). Every render site is still censused; nothing is exempted that was not before.
- **Acceptance tests.** No separate AT file: AT-5001..AT-5004 are the pilot-driven tests that assert them
  (keys, ticks fired through the armed interval, pointer sweep, press-drag-release, memo bound), tagged with
  their AT id; AT-5005 is its own test.
- **Tester's own report.** `02-test-cases-A1.md` was written after the tests, against the card's order.
  `test_TC_5172` and the tick-ignoring views of `test_AT_5005` are regression guards that pass on base by
  design; the mutant run decides whether each requirement's test can fail.
- **RED on base** (`evidence/e4-incA1-red-on-base.txt`): 9 RED (the changed behaviours), 12 GREEN (the kept
  behaviours: clock, presence, one render per key, identical widths, hostile titles).
