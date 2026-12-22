# Interfaces — batch 2026-12-21-batch-01 (pinned at E0)

E1/E2 may refine names. A change to a cross-increment contract is ruled by the conductor, never made unilaterally.

## Cross-increment interfaces

### I-10-1: `models.default_calendar()` (introduced in `inc10B`, `taskboard/models.py`)
- Returns the default `dates.Calendar` without constructing a throwaway `Board([], [], Path(""))` (eliminating an unused `history.snapshot()` baseline in `views.silent_wd` when `cal is None`, `E5-B9-5`).

### I-10-2: `LensBoard.calendar_for(project_id)` (introduced in `inc10B`, `taskboard/lens.py`)
- Refined at E1 (conductor ruling): `Origin` keeps its 5-field `NamedTuple` (`LLR-5625.1`) unchanged; `LensBoard` stores `board_calendars: dict[str | None, Calendar]` computed once per readable source board at `compose` time and exposes `LensBoard.calendar_for(project_id: str | None) -> Calendar` (origin board's calendar for foreign projects; live `models.board_calendar(self.open_board)` for own projects and unknown/fallback ids).
- `views.stage_gantt`, `views.present_entries_block`, `views.present_entries_data`, and `strip.echo_entry` ask for the project's calendar (`board.calendar_for(project.id)` when present, else `models.board_calendar(board)`), so every foreign board's roadblock counts use its own board's calendar (`B9-3`).

### I-10-3: `views.MILESTONE_CLASS_SUFFIX` (introduced in `inc10B` / consumed by `inc10C`)
- Single source of truth for `" · a milestone class"` exported by `taskboard/views.py` and imported by `taskboard/modals.py` (`E5-B9-4`).

### I-10-4: `TaskboardApp._counter_text(screen, *, with_notice: bool = False)` (introduced in `inc10A`, `taskboard/app.py`)
- Default `with_notice=False` preserves existing behavior for every caller (`Counter._paint`, etc.).
- `_cascade_toast` passes `with_notice=True` so the first cascade outcome of a session measures its ladder against the room `#counter` will leave once `y notices` / `y` is displayed (`B8-2`, `LLR-6004.1`).

## Shared files (one owner per increment, sequential `10A → 10B → 10C`)

| File | inc10A | inc10B | inc10C |
|---|---|---|---|
| `keymap.py` | English-only `words` (`A-R0a-4`) | — | — |
| `postmortem_view.py` | `PM_KEYS` Scroll description (`LLR-6002.1`) | — | — |
| `history.py` | `FULL_MESSAGE` concise copy (`LLR-6003.1`) | — | Remove unused `KINDS`, dead `try/except` in `note_failure` (`E5-B9-5`) |
| `app.py` | `_counter_text(with_notice=True)` (`B8-2`), `action_undo("plan")` `save_atomic` (`B8-5`) | — | `SCREEN_KEYS` dedup (`E5-B9-3`), remove `_fold` private import, `AT-4656` export newline rule if product-side |
| `views.py` | — | Working days (`B9-2`, `B9-1`), lens calendar hook (`B9-3`), `silent_wd`/`_ctx_cal` cleanup, export `MILESTONE_CLASS_SUFFIX` | — |
| `strip.py` | — | `echo_entry` resolved open age in `wd` (`B9-2`) | — |
| `lens.py` | — | `Origin` calendar + `calendar_for` (`B9-3`), `_baseline=False` + `log_next` (`B9-5`) | — |
| `models.py` | — | `default_calendar()` (`I-10-1`) | `migrate_links` cycle-check speedup (`TC-518`) |
| `modals.py` | — | — | Import `MILESTONE_CLASS_SUFFIX` (`E5-B9-4`) |
