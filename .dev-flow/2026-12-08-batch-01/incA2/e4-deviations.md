# E4 rulings and deviations — incA2 (integrator: Claude Opus 5.5)

Implementers: DeepSeek v4 Pro via Hermes (models+app 46 calls $0.21; views 53 calls $0.28). Tester:
MiniMax-M4 via Hermes (74 calls). Worktree `taskboard-wt/incA2`, branch `e4-incA2`, on top of incA1.
Integrator's first run: 12 failed, 503 passed (15 suites) — `evidence/e4-incA2-first-run.txt`.

- **R-E4-3 (product, LLR-5012.6).** The field text reached the field's last cell; the law says it ends
  BEFORE the last cell. Off by one in `_place_finish`; fixed in `views.py`.
- **R-E4-4 (product, LLR-5013.1).** A project with a plan finish but no committed due and no drawn project
  span (fixture F's Refresh) got its text but no `┤` cap: the cap is drawn wherever the plan-finish cell is
  inside the window, span or not. Fixed in `views.py`.
- **R-E4-5 (test, LLR-5013.3).** On a cell shared by the committed-due `◆` and the progress dot `●`, the
  shipped renderer draws `●` (`views.py` `_gantt_span`, the dot is written after the diamond, as at base).
  That precedence is base behaviour and out of scope; TC-5153 asserts the `◆` except where the `●` holds
  the cell, and asserts the `┤` never takes the `◆`'s cell.
- **R-E4-6 (re-baselines, LLR-5014.1/.2, R-E3-7/8).** `test_chainmap.py` TC-801/TC-802 exact frames: only the
  band rows change (they gain `ends <Mon> <D> · <gap>`; at 80 columns the left-to-right clip sheds the band's
  last fact, as the shipped clip does). `test_kanban_readable.py` TC-306: the band text gains the `ends`
  fact between `N high ↑` and `project due`. `test_kanban_milestones.py` AT-603 and `test_milestone_marks.py`
  AT-2603/AT-2606: the milestone segment loses the `ends` fact's width (R-E3-8, accepted); each test keeps
  its intent (the band names what is coming; a class's state and its filter show in text) at a width where
  the segment holds the milestone title whole, and says why in its docstring.
