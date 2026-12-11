I have everything I need. Here is the E5 review.

Findings table

| id | tag | severity | finding | evidence | proposed fix |
|---|---|---|---|---|---|
| E5-B2-1 | design-gap | MINOR | `refusal_notice` routes only Unicode category **Cc** to the short notice. Format (Cf: bidi override U+202E, zero-width U+200B) and surrogate (Cs) characters are echoed verbatim in the full notice when ≤32 chars, contradicting the module's own "an over-long or control-holding text is never echoed" claim (dates.py:117-118) and the graph's "no control character (category Cc)" pin (graph-proto-B2.cw.md:39). Cf/Cs are the very classes a terminal/renderer treats specially — the codebase already treats a lone surrogate in rendered text as a crash (`InkArea`, modals.py:622-625, SEC-6). Not reachable via paste of an *invalid* string (clipboard decode is `"replace"`, models.py:599/706), but a bidi override is valid UTF-8 and is echoed. | run C below; dates.py:120 | Widen the short-notice condition from Cc-only to "Cc or Cf or Cs" (or reuse `strip_controls` as the keep-test), and update LLR-5112.3 + graph-proto to pin the class so the "never echoed" property means what it says. |
| E5-B2-2 | design-gap | MINOR | The calendar picker's navigation is unbounded (`action_month`, modals.py:218-224; `action_move`) but its result now flows through `read_date_word`, which refuses anything beyond 7320 days (dates.py:105-106). So a user can page the calendar past the 20-year bound, pick a date, see it land in the field, and then have the save refused with the word notice. The scope pins the picker as "not in scope / already returns YYYY-MM-DD" (01-requirements.md:23), so this new reader-bound interaction is unnamed in the requirements and untested. | run A; modals.py:230-231 vs dates.py:105-106 | Either bound `CalendarModal` navigation to today ± LIMIT_DAYS so the picker never offers a date the reader rejects, or name the interaction in the scope/requirements (picker output is read as a date word and therefore bound). |
| E5-B2-3 | design-gap | MINOR | Case table LLR-5112.8/1..5 all cite `test_TC_5248_beyond_the_20_year_bound_raises`, but that function parametrizes only the 4 bound texts (`+9999d`, `+1046w`, `2050-01-01`, `2000-01-01`); the 5th alternative (the year-9999 overflow arm) is actually `test_TC_5248_plus999w_at_the_year_9999_raises_DateWordError_never_OverflowError` (test_date_words.py:204-210). The "full" mark itself is correct — the arm IS covered — only the row's test-name column points at the wrong function. | 02-test-cases-B2.md:76-80 vs test_date_words.py:198-210 | Fix the test-name in the LLR-5112.8/5 row to the overflow test. |
| E5-B2-4 | design-gap | MINOR | AT-5111's HLR row (02-test-cases-B2.md:20) and AT row (line 93) are marked "full", but the test asserts only the reading (dialog dismisses, `start_date`/`due_date` correct); AT-5111's third clause "every view frame of the rest of the board is unchanged" is not asserted and is left to the pre-existing golden-frame suite. The table's own "Open gaps" (lines 121-125) discloses this, so it is not hidden — but "full" overstates a mark the table itself qualifies. | 02-test-cases-B2.md:20,93 vs 121-125; test_date_words_dialogs.py:187-202 | Re-mark AT-5111/1 "partial" (reading full; no-chrome clause deferred to the golden-frame suite) or add the qualifier to the row. |

Runs

Run A — pytest, the increment's two test files (cwd = snapshot, venv python):

59 passed in 7.62s (0 skipped — layer-0 tests execute, `taskboard.dates` present). All seven dialog tests pass, including TC-5246 focus-after-refusal (focus moved to #f-title before save, so only the refusal can bring it back) and the TC-5248 overflow arm.

Run B — hostile-input and bound probe (`read_date_word` / `refusal_notice`):

ISO gating: '2026-W01-1', '20261209', '2026-12-09T00:00:00', '2026-121', '2026-12-9', '9999-12-31' -> DateWordError; '2026-12-09' (and with surrounding spaces) -> 2026-12-09. The `[0-9]{4}-[0-9]{2}-[0-9]{2}` regex plus the printable-ASCII gate (dates.py:66) really do exclude every wider fromisoformat form.

Digit runs: '+9999d', '+10000d', '+999999999999999999d', and a 1,000,000-digit string -> DateWordError (linear, no ReDoS; the `{1,4}` bound and the non-digit first char fail fast).

Bound/overflow: '+7320d' -> OK (2046-12-24); '+7321d', '+1046w', '+9999d', '2050-01-01', '2000-01-01' -> DateWordError; 'read_date_word("+999w", date(9999,1,1))' -> DateWordError (never OverflowError), 'read_date_word("+9999w", date(9999,1,1))' -> DateWordError.

Run C — the notice's "never echoed" claim (E5-B2-1):

refusal_notice("due","fri\u202e")  -> 'Not a date: due "fri\u202e" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD'   (Cf echoed)
refusal_notice("due","fri\u200b") -> 'Not a date: due "fri\u200b" — ...'   (Cf echoed)
refusal_notice("due","\ud800")    -> 'Not a date: due "\ud800" — ...'      (Cs echoed; category Cs, not Cc)
refusal_notice("due","ab\x1b[2Jcd") -> short notice, no ESC   (Cc correctly dropped)

and the render hazard the codebase already documents (SEC-6): `rich.Text("...\ud800...").plain` raises `UnicodeEncodeError: surrogates not allowed`, i.e. a surrogate echoed into a rendered string is the crash class `InkArea` guards against.

Verification of the remaining check-list items (clean, no finding): every save path (task add/edit, project add/edit) routes through `DatePickerMixin._read_dates`; the calendar picker writes only `YYYY-MM-DD` back and that value is re-read on save; the milestone box canonicalizes via `set_milestone` (`parse_iso` + `isoformat`, models.py:771-784) on already-ISO values; paste goes into the Input and is re-read; `app.py`'s handlers (`_on_task_added` `Task(**data)`, `_on_task_edited` delta via `parse_iso`, `_on_project_added`/`_on_edited`) already accept ISO-or-None and none of them assumes a raw string; `Task(**data)` and `Project(**data)` accept every key `_save` emits. Team sync remains untouched (R-E3-4, backlog). All six E3 rulings (R-E3-1..6) are realized in the code.

verdict: 0 BLOCKER, 0 MAJOR, 4 MINOR

checks not run:
- The full suite's unrelated `test_marks_manager.py` failures seen in the E4 GREEN log (2 failed) — not this increment's lens; the two incB2 test files are 59/59 here.
- A live terminal run of the bidi-override toast (visual reordering) — `run_test`'s console does not strictly encode, so the surrogate render crash could not be reproduced end-to-end in the pilot; the `rich.Text.plain` raise is shown instead as the standing evidence.
- The calendar-picker >20-year interaction (E5-B2-2) via a full pilot key-sequence — reasoned from `action_month` being unbounded and `read_date_word("2050-01-01")` refusing; not driven through `CalendarModal` navigation.
- incB3/incB4 cross-checks (working-day functions, holidays) — out of this increment's lens, and not yet built in this snapshot.
- Team-sync import validation (E3-B2-4) — ruled backlog/out of scope at E3, not re-tested here.
