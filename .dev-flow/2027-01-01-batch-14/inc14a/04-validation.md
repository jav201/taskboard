# Validation, inc14a

## Verdict

PASS

## Runs

The `inc14a` suite went RED on unmodified base (`evidence/red.txt`, 8 failed) and passed 8/8 GREEN on the implemented tree (`evidence/green.txt`), with 88/88 passed (0 skipped, 0 failed) across the five targeted invariant and regression suites (`test_span_economy.py`, `test_perf_floor.py`, `test_markup_census.py`, `test_keymap.py`, `test_colour_budget_app.py`). Mutant transcript is in `evidence/mutants.txt`.

## Mutant score

8/8 killed (0 survived, 0 timeout).

## Review verdicts

PASS — E3 design/security review (Gemini + Qwen 3.5) surfaced 10 findings (`F-1..F-10`: 5 BLOCKER, 3 MAJOR, 2 MINOR), all folded and sealed before code; E5 code/security review (Gemini + Qwen 3.5) surfaced 5 findings (`F-11..F-15`: 4 MAJOR, 1 MINOR; Qwen reported zero blocking findings), all fixed in `taskboard/views.py`, `taskboard/app.py`, and `tests/test_batch14_inc14a.py` with 0 open findings in `03-rulings.md`.

## Not run

Windows-native CI execution (verified on Linux Python 3.12; deferred to windows-latest CI after push).
