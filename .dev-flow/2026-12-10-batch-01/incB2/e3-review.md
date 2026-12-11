Findings table (E3, design + security lens, one pass; no code exists — `taskboard/dates.py` is absent, confirmed):

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-B2-1 | design-gap | MAJOR | Interface-stability claim I-B2-1 ("Neither changes this signature") is not safe as written. incB4 makes working-day counts skip per-board holidays; a `wd` word resolved inside `read_date_word(text, today)` has no calendar/holiday input, and the weekend being Sat/Sun is the only thing incB3 can hard-code. incB3/incB4 need a `calendar`/`holidays` parameter (country set + the board's own added/dropped dates) on whichever function counts working days. | graph-proto-B2.cw.md:72 ("incB3 … may add a `wd` form; incB4 adds holidays. Neither changes this signature"); COMMISSION.md:36-50 (incB4: "Working-day counts skip holidays", holidays per board); 01-requirements.md:185-186 (E3 runs because "an interface a later increment uses") | Record which of two designs is chosen and reword I-B2-1: (a) `read_date_word` stays calendar-free and incB3/incB4 put working-day counting in a sibling `add_working_days(date, n, calendar)`; or (b) `read_date_word` gains an optional `calendar=None`/`holidays=None`. Name the parameter now, in the graph. |
| E3-B2-2 | design-gap | MINOR | `refusal_notice` text is pinned to the five incB2 forms; the graph says incB3 "may add a `wd` form", which would make the exact notice in LLR-5112.2/5112.3 stale. | graph-proto-B2.cw.md:72; 01-requirements.md:42-44 and 125-138 (exact strings) | Either keep `wd` out of the typed grammar (so the notice never changes), or note in incB3's scope that it amends the refusal-notice text and the LLR thresholds. |
| E3-B2-3 | design-gap | MAJOR | Normative LLR-5111.5 says "the existing date … nearest to today", but the graph searches only `today.year-1 … today.year+2`, an asymmetric 4-year window. That is not "nearest": from 2030-02-28, `feb 29` yields 2032-02-29 (+731 d) although 2028-02-29 (−730 d) is nearer; around a century gap (2098-06-01) the window holds no Feb 29 at all and refuses, though 2096-02-29 and 2104-02-29 exist. | run below; graph-proto-B2.cw.md:19 ("in the years today.year - 1 … today.year + 2 … none exists → refuse"); 01-requirements.md:94-105 | State the bound in the requirement so spec and graph agree: "the nearest existing date in today.year−1…today.year+2, ties to the later, none → refuse" — or widen symmetrically (year−4…year+4) to honour "nearest" for Feb 29. |
| E3-B2-4 | design-gap | MAJOR | A date-writing path bypasses the new reading: `team_sync.apply_config_to_board` copies project `start_date`/`due_date` from a teammate's `team.json` (any `str`) straight onto the board via `Project.from_dict` + `setattr`, with no `read_date_word` and no ISO check. That contradicts US-5111 / PLAN-A A3 ("no unreadable date is ever saved to a board"); R-E1-4 excuses only *loading* a junk date leniently, not an import that writes one. | team_sync.py:280-288; models.py:949-950 (`start_date=start if isinstance(start, str) else None` — any str accepted); 01-requirements.md:26 (only loading is scoped lenient) | Either route synced project dates through a lenient parse (drop/refuse non-ISO, keep the field unchanged) or amend the scope to name the sync-import path explicitly as out of scope. |
| E3-B2-5 | design-gap | MINOR | "No overflow path exists" (R-E1-3) is true only because every caller passes `date.today()`. The pure contract "raises DateWordError otherwise" is not airtight: `read_date_word("+999w", date(9999,1,1))` raises `OverflowError`, not `DateWordError`. | run below; 00-e1-rulings.md:38-39 ("no overflow path exists"); graph-proto-B2.cw.md:19 (only the `date()` ValueError is mapped to DateWordError) | Accept as-is (callers pass `date.today()`) and record the contract as "DateWordError for unreadable text; offset overflow undefined for an unreachable `today`", or wrap the offset add to raise DateWordError. |
| E3-B2-6 | design-gap | MINOR | Markup-safety (`markup=False`) is pinned only in the slice table and graph, not in the LLR text. The full notice embeds the user's text inside quotes, so a text like `[red]junk[/red]` (≤32 chars, no Cc) is safe only because the caller notifies with `markup=False`. | 01-requirements.md:181 (§6 row 3 "notify (`markup=False`)") vs LLR text at 01-requirements.md:125-138 (no markup statement); graph-proto-B2.cw.md:37,46 | State "as plain text (never markup)" in LLR-5112.2/5112.3 so the safety property lives in the requirement, not only in the design. |

Runs (stdlib only, on this snapshot):

Run A — the requirement/graph example dates, verified:

```
today weekday: 2 (Mon=0)        # Wednesday
fri -> 2026-12-11
wed -> 2026-12-16
MON -> 2026-12-14
+3d -> 2026-12-12
+0d -> 2026-12-09
+999d -> 2029-09-03
+2w -> 2026-12-23
+1W -> 2026-12-16
eom -> 2026-12-31
```

Run B — `<mon> <D>` nearest/tie, and the asymmetric-window defect:

```
jan 11 -> 2027-01-11
dec 1 -> 2026-12-01
jun 9 -> 2027-06-09
feb 29 -> 2028-02-29
Jan  11 -> 2027-01-11
2027-12-01 jun 1 -> 2028-06-01        # tie 183/183 -> later, matches threshold
2030-02-28 feb 29 window -> 2032-02-29 (2032-02-29 = +731d)
  true nearest existing Feb 29 = 2028-02-29 = -730d  (excluded: year-2 not in window)
2098-06-01 feb 29 window -> None (none in 2097..2100; 2096 and 2104 exist)
```

Run C — overflow claim and the printable-ASCII gate:

```
OverflowError (not DateWordError): date value out of range   # +999w from date(9999,1,1)
+999w from 2026-12-09 -> 2046-01-31
wed from Wed -> 2026-12-16                                     # 'or 7' never returns today
'+３d' non-printable-ASCII: True
'ｆri' non-printable-ASCII: True
'fri\u200b' non-printable-ASCII: True
```

All five requirement example dates, the eom thresholds, the `+N`/`+Nw` thresholds and the `compute_examples.py` output (`examples.json`) agree; the only requirement-vs-graph disagreement found is the "nearest" window (E3-B2-3).

Checks I did run and found clean: app-side application of the returned dict (`_on_task_added` `Task(**data)`, `_on_task_edited` via lenient `parse_iso`, `_on_project_added`/`_on_edited` via `setattr`) assumes no raw string — the ISO-or-None values it now receives are exactly what those paths already handle; `set_milestone`/`_apply_editor_milestone` parse leniently and canonicalize with `isoformat()`. The capture pad (inbox.py:891-961) and setup view (app.py:4346-4399) write no dates; keyboard moves/cascades compute ISO from deltas, never a raw string. CalendarModal returns `YYYY-MM-DD` and its result flows back through `_read_dates`.

verdict: 0 BLOCKER, 3 MAJOR, 3 MINOR

checks not run:
- Test-case `full`/`partial` re-mark — no pilot marks file exists in this snapshot; steps.log records "TEST/CASE/EVID pending E4", so there is nothing at E3 to re-check.
- Live execution of the dialogs / board-file byte-identity — no code exists (`taskboard/dates.py` is absent) and the repo is a read-only snapshot; the negative controls (TC-5221/TC-5241) are design-level and were judged against the graph, not by running the app.
- incB1 graph cross-check — out of this increment's lens (incB2 only; steps.log notes E3 was skipped for incB1).
- `holidays` package behaviour (incB4) — a runtime dependency not yet added and not installable in this stdlib-only snapshot; the incB4 extensibility claim was judged from the commission text alone.
