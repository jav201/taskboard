# Validation, inc14c

## Verdict

PASS

## Runs

The `inc14c` suite went RED on unmodified base (`evidence/red.txt`, 9 failed) and passed 9/9 GREEN on the implemented tree (`evidence/green.txt`), with 155/155 passed (0 skipped, 0 failed) across the 12 law-guard and regression suites including `test_batch14_inc14a.py`, `test_batch14_inc14b.py`, `test_perf_floor.py`, `test_span_economy.py`, `test_markup_census.py`, `test_markup_sites.py`, `test_colour_budget_app.py`, `test_modal_keys.py`, `test_hygiene.py`, `test_english.py`, and `test_prism_laws.py`. Mutant transcript is in `evidence/mutants.txt`.

## Mutant score

9/9 killed (0 survived, 0 timeout).

## Review verdicts

PASS — E3 design/security review (Gemini + Qwen 3.5) surfaced 8 findings (`F-1..F-8`: 5 BLOCKER, 2 MAJOR, 1 MINOR), all folded and sealed before code; E5 code/security review (Gemini + Qwen 3.5) and E5 regression sweep surfaced 8 valid implementation/test findings (`F-9..F-15`, `F-17`: 2 BLOCKER, 4 MAJOR, 2 MINOR, all fixed) plus Qwen false-positive notes ruled `rejected` (`F-16`), leaving 0 open findings in `03-rulings.md`.

## Not run

Windows-native CI execution (verified on Linux Python 3.12; deferred to windows-latest CI after push).
