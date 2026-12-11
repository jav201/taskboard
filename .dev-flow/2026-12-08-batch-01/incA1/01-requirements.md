E1 rulings: .dev-flow/2026-12-08-batch-01/00-e1-rulings.md

# Requirements — taskboard — Inc A1, the performance floor (dev-flow-v4)

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a numeric
> pass threshold and a negative control (*NC*). Ids: US-5001, HLR-5001..5008, LLR-500n.m, AT-5001..5005.
> **Base:** `2050ec4` on `main`; branch `feat/ux-a-batch1`. **Commission:**
> `.dev-flow/2026-12-08-batch-01/COMMISSION.md` (incA1 bullet); **Plan:** `PLAN-A.md` §2 "A1 — Performance
> floor"; **Verdict:** `VERDICT.md` (variant A approved, «No tengo objeciones»).
> **Rulings carried:** E1 — `.dev-flow/2026-12-08-batch-01/00-e1-rulings.md` (R-A1-1 … R-A1-6, applied
> in place; see §Rulings applied).
> **TC numbering:** LLR-5001.n → TC-5101..; LLR-5002.n → TC-5111..; LLR-5003.n → TC-5121..;
> LLR-5004.n → TC-5131..; LLR-5005.n → TC-5141..; LLR-5006.n → TC-5151..; LLR-5007.n → TC-5161..;
> LLR-5008.n → TC-5171... (a decade per HLR; no other doc in this batch reserves TC-51nn).
> **Measured baselines (COMMISSION.md, in-process probe):** idle repaint 52–122 ms/s in gantt/lanes
> (12 % of a core at 200×60); pointer move 7–59 ms and 17–134 KB per crossed span; gantt render
> 28.1 ms → 4.7 ms with a row-measure cache. Success: idle board repaint → ~0 (measured ceiling 0.4 ms/s).

## 1. Scope

**In:** the performance floor, a pure perf change with no new feature. Four levers, each already sitting in
the base tree:

1. **The 1 s tick stops repainting the board.** `TaskboardApp._tick` (`app.py:2956`) today calls
   `_repaint_flow()` (`app.py:2967`) when the view is `gantt` or `swimlanes`, which re-renders the whole
   board every second. The increment drops that call while keeping `Ribbon.update_clock()` (`app.py:2959`,
   `ribbon.py:42`) and the presence renewal at `_tick_n % 30 == 0` (`app.py:2961-2963`).
2. **A frozen tick to the renderer.** Both render sites pass `tick=self._tick_n` (`app.py:2982` in
   `_repaint_flow`, `app.py:4178` in `refresh_view`). After the freeze there is one render site
   (`refresh_view`), and it passes a constant, so the gantt flow packet and the lanes today-rule cannot
   jump forward when a key or resize next re-renders.
3. **The board stops reacting to the pointer.** `BoardView(Static)` (`app.py:87`) inherits Textual's
   `auto_links = True` (link tracking repaints on hover) and `ALLOW_SELECT = True` (drag selects text). Both
   are set `False`. The board will own drags in batch 5 (A14); this increment only removes the repaint/select
   cost.
4. **A bounded memo on the row measurement.** `_pad` (`views.py:1633`) computes `vis(_strip(markup))`
   (`_strip` at `views.py:630`, `vis` at `views.py:84`), and `_strip` parses markup with rich once per
   composed row. A bounded LRU memo on `_strip`/`_pad` is the measured 28.1 → 4.7 ms win.

**Not in:** any key or binding change (`keymap.py` is the one seat; untouched, its 24 pinned tests stay
green); the mouse's future semantics (selection, click, drag arrive in A12–A14); the ribbon's content or the
city clocks (they keep updating); the Plan view; the critical-chain algorithm (perf of `critical_chain`
stays out — it is not the measured floor); working days / date words / `wd` units (A3/A4); any UI text.
No "forecast" or second person is added — this increment adds no text at all.

**Definitions.**

| Term | Meaning |
|---|---|
| tick | one firing of the app's single 1 s interval (`TICK_SECONDS = 1.0`, `app.py:71`, armed at `app.py:2596`) |
| tick value | the integer passed as `tick=` to `render_view`/`render_gantt`/`render_swimlanes` |
| frozen tick | a tick value the app passes that is the same on every render |
| ribbon clock | the `Ribbon` widget's time line, written by `Ribbon.update_clock()` (`ribbon.py:42`) |
| presence renewal | `renew(self._presence)` / `announce(...)` run when `_tick_n % 30 == 0` (`app.py:2961-2963`) |
| board | the `#board` `BoardView` widget (`app.py:87`) |
| render | one `render_view` call, or one `BoardView.update` it feeds |
| key-driven refresh | `refresh_view` (`app.py:4163`) run from a key binding, `on_resize` (`app.py:90`) or a board change |
| flow packet | the gantt's in-progress `▬` marker (`views._gantt_bar`, `views.py:3102`) and the `PULSE_PHASES` progress breath (`views._progress_glyph`, `views.py:2289`, phases `views.py:2202`) |
| today-rule breath | the lanes' `RULE_PHASES` glyph cycle (`views.field_rows` `views.py:209`, `views.lattice_tail` `views.py:1659`, phases `views.py:133`) |
| row measurement | `vis(_strip(markup))`, the visible-cell width of a composed markup row, the quantity `_pad` pads with |
| memo / memo bound | a bounded LRU cache keyed on the row's markup string, storing the measured width; the bound is the fixed maximum entry count `_STRIP_CACHE_MAX` |

## 2. Source user story

**US-5001.** As the board's owner, I want the app to sit idle without burning a core while it keeps its
clock, and to be faster and easier to drive with the keyboard and the mouse, so that I can keep the board
open all day, reach a project's end date in one step, and edit with the least friction. (Commission: «este
repo necesita un huge revamp for performance and ease of use… enhance the ease of use by both keyboard and
mouse… some times I only need to estimate a project date». Inc A1 delivers the performance floor — the
first clause — with no product change; the ease-of-use clauses are the rest of the batch.)

## 3. High-level requirements

### HLR-5001 — the tick still drives the clock
- **Traceability:** US-5001 · COMMISSION "keeps the ribbon clock" · PLAN-A A1
- **Statement (Event):** When the 1 s tick fires, the system shall update the ribbon clock.
- **Validation:** `test` — spy on `Ribbon.update_clock` over fired ticks
- **Numeric pass threshold:** LLR-5001.1 (1 call per tick).
- **Acceptance test(s):** AT-5001
- **Negative control:** `_tick` without `update_clock()` — the clock freezes; TC-5101 RED.

### HLR-5002 — the tick still renews presence
- **Traceability:** US-5001 · COMMISSION "keeps … the presence renewal" · PLAN-A A1
- **Statement (Event):** When the tick count reaches a multiple of 30, the system shall renew the board's presence marker.
- **Validation:** `test` — spy on `renew`/`announce` over 60 fired ticks
- **Numeric pass threshold:** LLR-5002.1.
- **Acceptance test(s):** AT-5001
- **Negative control:** the `% 30` gate dropped — `renew` runs every tick; TC-5111 RED.

### HLR-5003 — the idle floor
- **Traceability:** US-5001 · COMMISSION "the 1 s tick stops repainting the board" · measured 52–122 ms/s → ~0
- **Statement (State):** While the app is open on the gantt or lanes view, the system shall not re-render the board on the 1 s tick, except once on the first tick after the calendar date changes (LLR-5003.4; amended at E5, R-E5-2).
- **Validation:** `test` — render-count probe (new `tests/test_perf_floor.py`)
- **Numeric pass threshold:** all LLR-5003.n thresholds.
- **Acceptance test(s):** AT-5001
- **Negative control:** `_tick` still calling `_repaint_flow` — ≥1 render per tick; TC-5121/5122 RED.

### HLR-5004 — the frozen tick
- **Traceability:** US-5001 · COMMISSION "the tick value passed to the renderers is frozen so nothing jumps on the next key" · PLAN-A A1 (review issue #4)
- **Statement (Ubiquitous):** The system shall render the board with a tick value that does not advance between renders.
- **Validation:** `test` — same `tick` kwarg across key/resize renders; packet/rule glyph stability
- **Numeric pass threshold:** all LLR-5004.n thresholds.
- **Acceptance test(s):** AT-5002
- **Negative control:** `refresh_view` passes `tick=self._tick_n` — the packet jumps on the next key; TC-5131 RED.

### HLR-5005 — the pointer rests
- **Traceability:** US-5001 · COMMISSION "the board widget stops repainting on pointer movement (`auto_links` off)" · measured 7–59 ms, 17–134 KB per crossed span
- **Statement (State):** While the pointer moves across the board, the system shall not re-render the board.
- **Validation:** `test` — `BoardView.auto_links is False`; no repaint on pointer-move events
- **Numeric pass threshold:** LLR-5005.1.
- **Acceptance test(s):** AT-5003
- **Negative control:** `auto_links` left `True` — a cross-span move fires a repaint; TC-5141 RED.

### HLR-5006 — no drag selection
- **Traceability:** US-5001 · COMMISSION "stops text selection by drag (`ALLOW_SELECT` off — the board will own drags in batch 5)"
- **Statement (State):** While the user drags the pointer across the board, the system shall not select board text.
- **Validation:** `test` — `BoardView.ALLOW_SELECT is False`; no selected text after a drag (R-E4-1)
- **Numeric pass threshold:** LLR-5006.1.
- **Acceptance test(s):** AT-5003
- **Negative control:** `ALLOW_SELECT` left `True` — a drag posts `Selected`; TC-5151 RED.

### HLR-5007 — the memo is bounded
- **Traceability:** US-5001 · COMMISSION "a bounded memo for the renderer's row measurement" · PLAN-A A1 (review issue #7)
- **Statement (Ubiquitous):** The system shall hold at most a fixed number of entries in the row-measurement memo.
- **Validation:** `test` — cache length after hammering with more distinct rows than the bound
- **Numeric pass threshold:** all LLR-5007.n thresholds.
- **Acceptance test(s):** AT-5004
- **Negative control:** an unbounded dict — length grows past the bound; TC-5161 RED.

### HLR-5008 — byte-identical output
- **Traceability:** US-5001 · "no product change" · owner rule "renderers stay pure functions" and "every rendered row is exactly the view width"
- **Statement (Ubiquitous):** The system shall render, for the same inputs and tick value, the same board byte for byte with the row-measurement memos as without them (amended at E5, R-E5-1: base identity across the batch rests on the golden-frame and width-law suites).
- **Validation:** `test` — memo-bypassed against memo-warm frames on every view (AT-5005), plus the width law
- **Numeric pass threshold:** all LLR-5008.n thresholds.
- **Acceptance test(s):** AT-5005
- **Negative control:** a memo that returns a wrong width for some row (e.g. keys on the stripped text and collides two markups of different widths) — a row leaves the view width; TC-5171 RED.

## 4. Low-level requirements

### 4.1 The clock (HLR-5001)

- **LLR-5001.1 — Event.** When the 1 s tick fires, the system shall update the ribbon clock exactly once.
  Threshold: 60 fired ticks → 60 `Ribbon.update_clock` calls, and the ribbon's rendered text differs across
  two consecutive ticks only in the `HH:MM:SS` field; 3/3 (count, first-sample text, second-sample text).
  *NC:* `_tick` without the `update_clock()` call → 0 calls → RED.

### 4.2 The presence (HLR-5002)

- **LLR-5002.1 — Event.** When the tick count reaches a multiple of 30, the system shall renew the board's presence marker once, and not at any other tick.
  Threshold: with `_presence` set and `renew` returning a falsy value (marker gone), 60 ticks → exactly 2
  `announce` calls (ticks 30 and 60); with `_presence` unset → 0 calls; 2/2. *NC:* the `% 30` gate dropped →
  `renew` runs 60 times → RED.

### 4.3 The idle floor (HLR-5003)

- **LLR-5003.1 — Event.** When the 1 s tick fires while the view is the gantt and the calendar date is unchanged, the system shall not invoke the board renderer.
  Threshold: 60 ticks on the same date → the `render_view` call-count delta is 0 and the `#board` widget's
  rendered text is byte-identical before and after; 2/2 (count, bytes). *NC:* `_tick` still calls
  `_repaint_flow` → ≥1 render and the bytes change → RED.
- **LLR-5003.2 — Event.** When the 1 s tick fires while the view is the lanes and the calendar date is unchanged, the system shall not invoke the board renderer.
  Threshold: as LLR-5003.1 on `swimlanes`; 2/2. *NC:* the `("gantt", "swimlanes")` gate kept → ≥1 render → RED.
- **LLR-5003.3 — Event.** When a key re-renders the board, the system shall invoke the board renderer exactly once.
  Threshold: three different keys that move the selection (`↓`, `↑`, `j`) → each produces exactly 1
  `render_view` call; 3/3. *NC:* a key path that renders twice (a stray `_repaint_flow` left behind) → 2
  calls → RED.
- **LLR-5003.4 — Event.** When the 1 s tick fires and the calendar date differs from the date of the last board render, the system shall invoke the board renderer exactly once.
  Threshold: the first tick after the date changes → exactly 1 `render_view` call, and the later ticks of
  that same date → 0; 2/2 (the date-change tick, the later ticks of the new date). *NC:* no date check in
  `_tick` → 0 renders on the date-change tick → RED.

### 4.4 The frozen tick (HLR-5004)

- **LLR-5004.1 — Ubiquitous.** The system shall pass the same tick value to the board renderer on every render.
  Threshold: render at start, advance `_tick_n` by 5 through `_tick`, render again via a key → the `tick`
  kwarg `render_view` received is identical in both calls; 2/2. *NC:* `refresh_view` passing
  `tick=self._tick_n` → the second value differs → RED.
- **LLR-5004.2 — Event.** When a key or resize re-renders the board, the system shall draw the gantt flow packet at the same cell and the lanes today-rule at the same phase as the previous render.
  Threshold: 5 key-driven refreshes interleaved with `_tick` advances, on a board with an in-progress
  long-reach task → the set of `▬` packet columns and the today-rule glyph are identical across all 5
  renders; 5/5. *NC:* any path that still passes the advancing tick → a packet column differs → RED.

### 4.5 The pointer (HLR-5005)

- **LLR-5005.1 — State.** While the pointer moves across the board, the system shall not re-render the board and shall not highlight or follow a link under the pointer.
  Threshold: `BoardView.auto_links is False`; N pointer-move events crossing the board's spans → 0 board
  repaints and no link region painted; 3/3 (flag, repaint count, no-highlight). *NC:* `auto_links` left
  `True` → a cross-span move fires a repaint → RED.

### 4.6 The drag (HLR-5006)

- **LLR-5006.1 — State.** While the user drags the pointer across the board, the system shall not select board text.
  Threshold: `BoardView.ALLOW_SELECT is False`; mouse-down, drag, mouse-up across the board → the screen holds no selected text (R-E4-1; Textual 8.2.8 posts `TextSelected` on every mouse-up whatever `ALLOW_SELECT` says)
  and no reverse-video selection painted; 3/3. *NC:* `ALLOW_SELECT` left `True` → the drag leaves selected
  text → RED.

### 4.7 The bound (HLR-5007)

- **LLR-5007.1 — Ubiquitous.** The system shall hold at most `_STRIP_CACHE_MAX` entries in the row-measurement memo.
  Threshold: `_STRIP_CACHE_MAX = 1024` (a named module constant); measure more than 2048 distinct rows →
  the memo's current size ≤ 1024; 3/3 (three distinct batches). *NC:* an unbounded cache → size grows past
  1024 → RED.
- **LLR-5007.2 — Event.** When the memo is full and a new row is measured, the system shall evict the least-recently-used entry.
  Threshold: fill to the bound, re-measure the oldest entry (re-touch), measure one new row → the re-touched
  entry is still cached and the next-oldest is evicted; 3/3. *NC:* FIFO eviction instead of LRU → the
  re-touched entry is evicted → RED.

### 4.8 Byte-identical output (HLR-5008)

- **LLR-5008.1 — Ubiquitous.** The system shall measure every row to the same width as the unmemoized `vis(_strip(markup))`, and pad it to exactly the view width.
  Threshold: for a corpus of normal rows, `_pad(row, w)` returns a string of exactly `w` cells for every row,
  byte-identical to base's `_pad`; 3/3. *NC:* a memo that returns a width off by one (e.g. keys on the
  stripped text and collides two markups that differ by one cell) → a row leaves `w` → RED.
- **LLR-5008.2 — Unwanted.** If a row's markup holds markup brackets, backslashes, wide glyphs, control characters, or a title longer than the view width, then the system shall draw it as literal text within the view width and raise no exception.
  Threshold: titles `a]b[/]`, `[@click=app.quit]x`, `\`, `x\`, `a\[b]`, `日本語のタイトル`, a control-character
  title, and a 10 000-cell title, each measured through the memo and rendered → the row's `cell_len` equals
  the view width, the plain text holds the title (or its `…` cut) literally, control characters removed as the board door removes them (R-E4-2), 0 exceptions, and the output is
  byte-identical to base; 8/8. *NC:* the memo bypasses `_strip`'s `emoji=False`/exception fallback and
  returns a width that differs from base → a row leaves the view width → RED. (The memo keys on the already-
  composed markup string, so user text is never parsed as markup — the owner rule holds unchanged.)

## 5. Acceptance tests (black-box, through keys and pointer)

- **AT-5001** — the idle floor. Open the gantt, then the lanes; in each, wait three ticks (the ribbon clock
  visibly advances each second) and assert the board's rendered text is byte-identical across the wait and
  that no board repaint happened (render-count probe). The ribbon still shows time/date/week/two clocks;
  a 60-tick run renews presence exactly twice. (HLR-5001, 5002, 5003 · LLR-5001.1, 5002.1, 5003.1–.3)
- **AT-5002** — no jump on the next key. On a gantt with an in-progress long-reach task, note the `▬`
  packet column at start, wait several ticks, then press `↓`/`↑`/`j` (each re-renders): the packet stays in
  the same column and the lanes today-rule stays on the same glyph on every refresh. (HLR-5004 · LLR-5004.1–.2)
- **AT-5003** — the pointer rests. Sweep the pointer across the board (gantt and lanes): no repaint, no
  link highlight; press-and-drag across the board: nothing is selected (no selected text). (HLR-5005, 5006 ·
  LLR-5005.1, 5006.1)
- **AT-5004** — the memo is bounded and exact. Render a board with more than the bound's worth of distinct
  rows (hostile titles included): the memo's size never exceeds `_STRIP_CACHE_MAX`, every row is exactly the
  view width, and no exception is raised. (HLR-5007, 5008 · LLR-5007.1–.2, 5008.1–.2)
- **AT-5005** — no product change. At tick 0, every view (lanes, gantt, kanban, agenda, focus, chainmap,
  flow, standup, people, setup) renders byte-identical to a base oracle captured on `2050ec4` with the same
  inputs. (HLR-5008)

## 6. Slice of functions to change (named and counted)

| # | File | Unit | Change | Requirements |
|---|---|---|---|---|
| 1 | app.py | `BoardView` (`app.py:87`) | set `auto_links = False`, `ALLOW_SELECT = False` (2 class attrs; `on_resize` untouched) | HLR-5005, 5006 (LLR-5005.1, 5006.1) |
| 2 | app.py | `TaskboardApp._tick` (`app.py:2956-2967`) | drop the `if self.view_mode in ("gantt","swimlanes"): self._repaint_flow()` block (`2964-2967`); keep `update_clock()` (`2959`), `_tick_n += 1` (`2960`), the `% 30` presence renewal (`2961-2963`) | HLR-5001, 5002, 5003 (LLR-5001.1, 5002.1, 5003.1–.2) |
| 3 | app.py | `TaskboardApp._repaint_flow` (`app.py:2969-2993`) | deleted — its only caller was `_tick` (verified: `app.py:2967`); removes the render site at `app.py:2982` and its `test_markup_census.py:78-80` entry | HLR-5003 |
| 4 | app.py | `TaskboardApp.refresh_view` (`app.py:4163-4193`) | change `tick=self._tick_n` (`app.py:4178`) to `_RENDER_TICK = 0` (a named constant; this is now the sole render site) | HLR-5004 (LLR-5004.1–.2) |
| 5 | views.py | `_strip` (`views.py:630-645`) | bounded LRU memo keyed on `markup`, caching the `Text.from_markup(markup, emoji=False).plain` result; `try/except` fallback unchanged | HLR-5007, 5008 (LLR-5007.1–.2, 5008.1–.2) |
| 6 | views.py | `_pad` (`views.py:1633-1637`) | bounded LRU memo keyed on `markup`, caching `vis(_strip(markup))`; padding expression unchanged | HLR-5007, 5008 (LLR-5007.1–.2, 5008.1–.2) |
| — | views.py | `vis` (`views.py:84-92`), `collapse_runs` (`views.py:789`), `to_text` (`views.py:857`) | unchanged on purpose (the commission fixes `collapse_runs`/`to_text`; `vis` stays the only ruler) | HLR-5008 |
| — | views.py | `_progress_glyph` (`2284`), `_gantt_bar` (`3069`), `field_rows` (`190`), `lattice_tail` (`1643`) | unchanged: they still read their `tick`/`phase` argument; the app just feeds a constant | HLR-5004 |
| — | keymap.py | `KEYMAP` | unchanged on purpose (owner rule: keymap.py is the one seat of keys; A1 changes no key) | — |

**Count: 6 units in 2 source files** (app.py: 4 — one deleted, one two-flag, one dropped-block, one
frozen-literal; views.py: 2 — the memo), plus 2 new module constants (`_STRIP_CACHE_MAX = 1024`,
`_RENDER_TICK = 0`). The memo is a pure cache (same input → same output), so the "renderers stay
pure functions" owner rule holds. The only tests that re-baseline are `tests/test_markup_census.py`
(the two pinned `render_view(… tick=self._tick_n …)` call-site strings at lines 79/82 and the
`_repaint_flow` entry at 78–80) and the new `tests/test_perf_floor.py`; confirmed by R-A1-4.

## 7. Counts

US 1 · HLR 8 · LLR 14 (5001: 1, 5002: 1, 5003: 4, 5004: 2, 5005: 1, 5006: 1, 5007: 2, 5008: 2) · AT 5 ·
TC 14 (5101..5172).

## Rulings applied

- Ruling R-A1-1 — Frozen tick value pinned to `_RENDER_TICK = 0`; `refresh_view` is the only render site. §6
  row 4 and the §6 count note drop the "recommended"/"literal `tick=0` satisfies it" hedge: `_RENDER_TICK = 0`
  is now the definitive named constant.
- Ruling R-A1-2 — Memo bound `_STRIP_CACHE_MAX = 1024` accepted as the named constant; LLR-5007.1 already pinned
  it, unchanged.
- Ruling R-A1-3 — `_repaint_flow` is deleted (its only caller was `_tick`); §6 row 3 already recorded the
  deletion, unchanged.
- Ruling R-A1-4 — Tick frozen at the app's call site; the renderers keep their `tick` parameter, so
  `test_flow.py`, `test_tick_label.py` and `test_motion.py` stay green; no requirement change. §6's changed-
  tests note now cites R-A1-4 instead of the removed Open point 5.
- Ruling R-A1-5 — `auto_links` and `ALLOW_SELECT` confirmed in Textual 8.2.8 (`Widget.auto_links: Reactive[bool]`,
  `Widget.ALLOW_SELECT`); HLR-5005/5006 and LLR-5005.1/5006.1 use the exact names, unchanged.
- Ruling R-A1-6 — Visible consequence recorded for the batch end: with the tick no longer repainting the board,
  the lanes today-rule breath (`RULE_PHASES`) and the gantt progress pulse (`PULSE_PHASES`) stop moving and
  rest on their tick-0 glyph; no requirement change. This retires the earlier visual ruling "only the today
  rule moves, in its glyph, on a 4 s cycle".
