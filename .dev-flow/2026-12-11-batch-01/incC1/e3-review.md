# E3 review — incC1, the calendar section in Setup (batch 2026-12-11-batch-01)

Design + security lens, one pass, no files changed (never `taskboard/`, `tests/`, the
requirements or the graphs; no git). Code-free: no increment code exists on this tree
(`d8126ff`), so every signature/example check is against the base code the graph reuses
and the recomputed examples.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-incC1-1 | design-gap | MAJOR | The lenient reader's country ORDER is pinned three different ways. `_calendar_codes` keeps INPUT order (run: `["XX","US","MX","US"]` -> `("US","MX")`), and the requirement LLR-5406.3 threshold says "US and MX" (input order). But I-C1-2 says staged codes are "kept in HOLIDAY_CODES order", and the baseline graph and the G1 proto graph both write the example as `("MX","US")`. The implementer following the interface/graph produces `("MX","US")` and fails TC-5528 (which asserts the requirement's "US and MX"). | interfaces.md:13-15 (I-C1-2); graph-baseline-C1.cw.md:37; graph-proto-C1-G1.cw.md:32; 01-requirements.md:287 (LLR-5406.3 threshold); models.py:2177-2187 | Pin the staged order as INPUT order (what `_calendar_codes` does); fix I-C1-2 and both graph examples to `("US","MX")`. Display (LLR-5402.2) and save (LLR-5406.4) already reorder into HOLIDAY_CODES order independently, so this only affects the staged tuple and TC-5528. |
| E3-incC1-2 | design-gap | MAJOR | `calendar_setting` is told to "reuse `_calendar_codes`", but `_calendar_codes` preserves INPUT order, while LLR-5406.4 and I-C1-3 require the saved `countries` "in HOLIDAY_CODES order". Reachable from the UI: default (MX,US) -> toggle MX off -> toggle CZ on -> toggle DE on -> staged ("US","CZ","DE"); the writer would save `["US","CZ","DE"]` instead of `["US","DE","CZ"]`. The only save test (TC-5529 / `save_example`) uses US+DE, which is order-invariant, so no test catches it. | graph-proto-C1-G1.cw.md:20 ("reuses `_calendar_codes`/`_calendar_dates`"); 01-requirements.md:295-296 (LLR-5406.4); interfaces.md:19 (I-C1-3); models.py:2177-2187 | The writer must order by HOLIDAY_CODES, not reuse `_calendar_codes`: `[c for c in HOLIDAY_CODES if c in countries]`. Add a save threshold with a non-HOLIDAY_CODES-ordered staged input (e.g. CZ then DE) so the reorder is asserted. |
| E3-incC1-3 | design-gap | MAJOR | Five of the ten HLR rows are marked `full` where the acceptance test drives only part of the HLR, the rest living at layer 0 or in other ATs — the same split incC3 marks `partial` ("the reader is layer 0"). HLR-5402 (AT-5401 shows no date row or dropped-holiday tag), HLR-5403 (AT-5402 does no `space`-inert or `enter` alias), HLR-5406 (AT-5402 does no default-on-no-calendar or lenient read), HLR-5407/1 (AT-5404 covers only the staged-read, not list-5 / none / non-selectable), HLR-5408 (AT-5405 covers only all-off, not names-on-screen / codes-in-file). | 02-test-cases-C1.md:26-35 (HLR table); 01-requirements.md:360-380 (AT-5401..5405 bodies); incC3 02-test-cases-C3.md:27 (the "partial (layer 0)" precedent) | Re-mark these five rows `partial`; keep HLR-5401, HLR-5404/1-.2, HLR-5405/1, HLR-5407/2 as they are. |
| E3-incC1-4 | design-gap | MINOR | The preview contract for "fewer than five" non-weekend days off in the next 366 days is undefined: LLR-5407.1 says "the next five dates", R-E1-22 only covers zero. A board with every country off plus one added date has exactly one such day (run below), so the screen shows a 1-date list the requirement does not describe — and `compute_examples.py`'s `_next_off_with` has an unbounded `while len(out) < n` with no 366-day cap, which would never terminate for a calendar with 0..4 days off in the whole year window. | 01-requirements.md:307-323 (LLR-5407.1-.3); compute_examples.py:45-52; run "next_off fewer-than-five" | Rule the preview as "up to five" within a 366-day window, and bound `_next_off_with` to that window; add a threshold for a 1..4-day-off staged calendar. |
| E3-incC1-5 | impl | MINOR | AT-5402's coverage list includes LLR-5404.4 (`x` removes a date), but the AT body never presses `x` (toggle, `a`, type, `esc`, reopen, `ctrl+s` only). `x` is tested only at TC-5519. Either the AT needs an `x` step or the coverage list is wrong. | 01-requirements.md:360-366 (AT-5402 body vs "Covers … LLR-5404.4"); 02-test-cases-C1.md:124 (AT-5402/1 coverage) | Drop LLR-5404.4 from AT-5402's "Covers", or add an `x` on the added row before save. |
| E3-incC1-6 | design-gap | MINOR | Two interface-shape/robustness points are left implicit. (a) `staged_calendar` returns a TUPLE (I-C1-2) but I-C1-4 pins `setup_state["calendar"]` as a DICT; `_stage_setup_state`'s tuple->dict conversion is never stated. (b) `calendar_setting`'s `old` is typed `dict?`, but a hostile board with `settings["calendar"] = 7` (exactly LLR-5406.3's input) reaches the writer as `old=7` on save; I-C1-3's "keeps every other key of old" silently assumes a dict and would crash on `old.items()`. | interfaces.md:12-15 vs :25-38; interfaces.md:17-23 (I-C1-3); graph-proto-C1-G2.cw.md:7-13 | State the conversion in `_stage_setup_state`; make the writer coerce a non-dict `old` to `{}`. |
| E3-incC1-7 | design-gap | MINOR | `render_setup`'s signature has no `today` parameter, and the graph does not say where the `next off:` preview reads "today". It must read the frozen `date` seam (`date.today()`), as `board_calendar` does, or TC-5531/5532 (frozen TODAY 2026-12-11) will drift. | views.py:8673-8674 (signature); graph-proto-C1-G2.cw.md:87-103 (render_setup node); models.py:2234 (`today = date.today()` seam) | Pin in the graph that the preview reads `date.today()` (the module seam), matching `board_calendar`. |
| E3-incC1-8 | design-gap | MINOR | The interaction of the full-list limit with the move-between-lists rule is unspecified. LLR-5405.1 (refuse a full list) and LLR-5405.3 (a date in the other list moves) have no stated precedence; the graph's `_on_setup_date_added` checks "full" before "already listed"/"move", so moving a date from a 366-entry other list into a full list refuses, while a literal reading of LLR-5405.3 moves it (and could make 367). No threshold covers a full-list move. | 01-requirements.md:255-270 (LLR-5405.1-.3); graph-proto-C1-G2.cw.md:49-60 | Rule the precedence (full-list check first is fine) and add one threshold for "move into a full list". |
| E3-incC1-9 | design-gap | MINOR | R-E1-33 requires incC1 to draw the `counters` row as `counters   calendar days` (inert), but no incC1 test asserts its text; TC-5534 only counts 9 rows (which includes it), and AT-5401's list omits the counters row. The requirement scope also says the counters row's content is incC2's, which sits uneasily with R-E1-33's fixed text. | 00-e1-rulings.md:188-190 (R-E1-33); 01-requirements.md:36-37 (scope); 02-test-cases-C1.md:123 (AT-5401) | Assert the counters row text `counters   calendar days` in TC-5534 or AT-5401, or move the fixed text to incC2 and have incC1 draw only the row placeholder. |

## Runs

Run 1 — environment and examples recompute:

```
$ /home/javierg/github/taskboard/.venv/bin/python -c "import holidays,datetime;print(holidays.__version__, datetime.date(2026,12,11).strftime('%A'))"
holidays 0.110 Friday

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-11-batch-01/incC1/examples/compute_examples.py > /tmp/c1_recompute.json
$ diff: sorted committed examples.json == recomputed -> MATCH
```

`holidays` 0.110 (the version the requirements pin), TODAY is a Friday, and every example in
`examples.json` (next_off_default/next_off_mx, tag_2027-*, save_example, refusal notices, the
2027 per-country sets) reproduces exactly.

Run 2 — the reused reader's order (the E3-incC1-1/E3-incC1-2 evidence):

```
$ HOME=$(mktemp -d) .../python -c "from taskboard.models import _calendar_codes,_calendar_dates,HOLIDAY_CODES; ..."
HOLIDAY_CODES ('MX', 'US', 'DE', 'IN', 'CZ')
_calendar_codes([XX,US,MX,US]) -> ('US', 'MX')
_calendar_codes([DE,US])        -> ('DE', 'US')
_calendar_codes(['US','CZ','DE'])-> ('US', 'CZ', 'DE')
HOLIDAY_CODES-order of {DE,US}  -> ('US', 'DE')
_calendar_dates([banana,2027-01-28,123]) -> (datetime.date(2027,1,28),)
```

Run 3 — preview edge ("fewer than five", E3-incC1-4):

```
$ HOME=$(mktemp -d) .../python -c "… bounded 366-day next_off over taskboard.dates.national_holidays …"
all-off + 1 added date (2027-03-04): ['2027-03-04']
all-off + 0:                        []
MX+US:       ['2026-12-25','2027-01-01','2027-01-18','2027-02-01','2027-02-15']
MX only:     ['2026-12-25','2027-01-01','2027-02-01','2027-03-15','2027-09-16']
```

The two `next off:` thresholds (default and MX-only) match `examples.json` exactly; the
all-off-plus-one-date calendar shows a single date, which the requirement does not describe.

## checks not run, and why

- Full pytest / build: no incC1 code exists on this tree (base `d8126ff`); the suite would
  exercise only the base Setup, not the calendar section.
- Textual pilot / the five ATs: require the built increment and a live TUI; not possible in a
  code-free snapshot.
- The `keymap` tab-in-Setup interaction was read, not run. `tab` is bound universally
  (`app_bindings()` binds every KEYMAP entry; `views` only gates the bar/palette), so
  `toggle_presentation` already reaches `action_setup_section` in Setup, and `render_setup`'s
  hard-coded footer already shows "tab section". The KeyBar itself does not list `tab` for
  `setup` (its `views` is `("kanban","focus","swimlanes")`), a pre-existing tension with the
  keymap law ("every key that works is shown"), not introduced by incC1; the increment's
  12-unit slice correctly touches no keymap seat. Left out of the findings as pre-existing.
- The EARS-form labelling of the `If…then…` requirements (LLR-5404.5, LLR-5405.1-.3) was read
  but not flagged: R-E1-31 scopes the "Unwanted/If" label fix to incC2/incC3, and whether
  incC1's `If` forms need the literal "Unwanted" label is a style judgement I could not resolve
  confidently.
- Existing Setup tests (`test_setup_help.py`, `test_sync_fields.py`) assert `SETUP`, `team` and
  `roster` as substrings, not the exact header or a `% 3` cycle, so they survive the fourth
  section; no re-baseline is provably required from a read, but I did not run them.

## verdict: 0 BLOCKER, 3 MAJOR, 6 MINOR
