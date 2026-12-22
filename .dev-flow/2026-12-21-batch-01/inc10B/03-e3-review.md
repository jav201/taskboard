# E3 Design & Security Review — inc10B (shared interfaces I-10-1, I-10-2, I-10-3)

Code-free review of `inc10B/01-requirements.md`, `graph-10B.cw.md`, `interfaces.md`, and
downstream `inc10C` callers before E4 implementation.

## Interface compatibility check

1. **`I-10-1: models.default_calendar() -> Calendar`**
   - Pure, zero-argument factory returning `Calendar(holidays=_board_holidays(("MX", "US"), (), (), date.today().year))`.
   - Callers in `inc10B`: `models.board_calendar` (non-dict fallback), `views.silent_wd`, `views._roadblock_row`, `views._flow_cycle_times`, `views._thread_lines`.
   - Callers in `inc10C`: none break; `models.py` stays clean for `TC-518` (`migrate_links`) in `inc10C`.
   - **Verdict:** OK.

2. **`I-10-2: LensBoard.calendar_for(project_id: str | None) -> Calendar`**
   - **Ruling R-E3-10B-1 (applied in E1/E2):** Keep `Origin` as its shipped 5-field `NamedTuple` (`LLR-5625.1`) and store `board_calendars: dict[str | None, Calendar]` on `LensBoard` instead of adding a 6th field to `Origin`. Avoids carrying a `Calendar` reference on every task's `Origin` and avoids breaking tuple-unpacking or `_fields` assertions.
   - **Ruling R-E3-10B-2 (applied in E1/E2):** For own projects (`rec.own is True`) and unknown/None ids, return live `board_calendar(self.open_board)` so Setup calendar edits take effect immediately without stale cache; for foreign projects (`not rec.own`), return the origin board's `Calendar` captured once at `compose` time.
   - **Verdict:** OK.

3. **`I-10-3: views.MILESTONE_CLASS_SUFFIX = " · a milestone class"`**
   - Exported from `taskboard/views.py`, used in `legend_entries` (`views.py:10983`).
   - Checked against `inc10C` consumer (`taskboard/modals.py:4020`, `HELP_CLASS_SUFFIX`): `modals.py` already imports from `views` (one-way import `modals -> views`), so `inc10C` can import `MILESTONE_CLASS_SUFFIX` directly with zero circular-import risk.
   - **Verdict:** OK.

## Security, hostile-input & boundary check

- **Import layering:** `views.py` imports `plan` (pure: only imports `dates`, `models`, `suggest` — already imported by `postmortem.py`); no circular import.
- **Hostile dates:**
  - Future `opened` / `rb.at` clamped with `max(0, ...)` (`LLR-6010.2`, `LLR-6011.2`, `LLR-6012.1`).
  - Unparsable `opened` / `rb.at` handled via `parse_iso` (`since ?` / `open 0 wd` / `0`), never raising.
  - `0001-01-01` and `9999-12-31` in FLOW computed via O(holidays) arithmetic `models._workdays_between` (divmod by 7, at most 6 date steps), never overflowing `date.min`/`date.max` (`LLR-6013.3`).
  - Negative FLOW intervals (`end.date() < start.date()`) skipped (`LLR-6013.3`).
  - Weekend-only stage slip (`closed > end` with `0 wd`) suppressed (`LLR-6012.2`).
- **Foreign board privacy / isolation:** `lens._board_from_raw` and `LensBoard` remain strictly read-only on foreign boards; `LensBoard.log_next` delegates only to `self.open_board`, so no file is ever written beside a foreign board (`LLR-5625.2`, `LLR-6015.2`).
- **No external I/O added.**

## Findings

- **BLOCKER:** 0
- **MAJOR:** 0
- **MINOR:** 0 (design refinements `R-E3-10B-1` and `R-E3-10B-2` folded cleanly into `interfaces.md`, `01-requirements.md`, and `graph-10B.cw.md`).

**Verdict:** Ready for owner approval to start E4.
