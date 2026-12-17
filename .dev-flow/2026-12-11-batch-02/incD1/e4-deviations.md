# incD1 — E4 deviations and integration rulings

The implementer and tester are MiniMax-M4 (Hermes), each in its own worktree from `4ebeea3`.
Integration is by merge (`38d9026`), and the integrator is Opus 5.5.

## The implementer's deviations (`evidence/e4-implementer-handback.md`)

All are accepted:
- a private helper `_url_only_written` and a constant `URL_MAX_CHARS = 2000`, which keep one rule
  in one place;
- `entry_for` writes the optional `urls` key only when the filing wrote one, so the shipped
  eight-key record holds for a filing without URLs (R-E3-3);
- the lenient `urls` read in `_unchanged`/`undo_dump`;
- the link count drawn in the amber of the `▣` count (incD4 owns the final colours);
- `_text_readers`/`_text_writers`, never reached on Windows.

The Win32 paths are byte for byte unchanged (R-E1-2).

## Integration rulings: the examples and the tests (no product change)

- **The rail rows in `examples/examples.json` did not follow the shipped row format.** The shipped
  `rail_rows` starts an off-cursor row with a space and a cursor row with `▌`. The script dropped
  the space, and numbered `s2` as note 2, although every test draws the note alone, as note 1.
  `compute_examples.py` was corrected and re-run (14 values changed).
- `rail_lines` drops the rail's trailing blank separator.
- TC-5724/TC-5722 parse the row number after `strip()`.
- AT-5501's `rail_row` reads the cursor's `▌` as the space an off-cursor row wears.
- TC-5731 compares `list(nt.urls)`. `NoteTask.urls` is a tuple, the NamedTuple's immutable
  default.

None of these weakens an assertion.

## Result

`tests/test_capture_links.py` and `tests/test_capture_links_app.py`: 37 passed. The RED on base is
in `evidence/e4-tester-handback.md`: 18 failed, 17 passed (the Windows and macOS branches and the
guards that already held), 2 skipped.

The full suite started on the working tree of `38d9026` plus these integration fixes, which were
committed while it ran: `evidence/full-suite-integrated.txt`.
