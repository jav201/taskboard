# Code-Wire prototype — Inc A1 — group A1 (taskboard/app.py, taskboard/views.py), the performance floor

Only the differences from `graph-baseline-A1.cw.md` (2050ec4). The prototype is the graph only: no stubs, marks or declarations in the source. A1 changes six units and adds two module constants; each changed node names its requirement ids and carries one concrete example per requirement it carries, with fixtures and expected values taken from 01-requirements.md (TC ids per the batch's numbering: LLR-500n.m → TC-51nn). Requirement ownership: BoardView owns LLR-5005.1, 5006.1 (HLR-5005, 5006); _tick owns LLR-5001.1, 5002.1, 5003.1, 5003.2 (HLR-5001, 5002, 5003); _repaint_flow (deleted) owns LLR-5003.3 (HLR-5003); refresh_view owns LLR-5004.1, 5004.2 (HLR-5004); _strip and _pad own LLR-5007.1, 5007.2, 5008.1, 5008.2 (HLR-5007, 5008).

## Nodes

BoardView
req: LLR-5005.1, LLR-5006.1
in: none
out: None
func: CHANGED: set auto_links = False (no link-tracking repaint on hover) and ALLOW_SELECT = False (no drag selection), two class attrs; on_resize untouched (the board owns drags in batch 5, A14)
module: taskboard/app.py
examples: (TC-5141) `BoardView.auto_links` `False`; N pointer-move events crossing the board's spans → `0` board repaints and no link region painted
examples: (TC-5151) `BoardView.ALLOW_SELECT` `False`; mouse-down, drag, mouse-up across the board → no `Selected` event and no reverse-video selection painted

TaskboardApp._tick
req: LLR-5001.1, LLR-5002.1, LLR-5003.1, LLR-5003.2, LLR-5003.4
in: none
out: None
func: CHANGED: drop the `if self.view_mode in ("gantt", "swimlanes"): self._repaint_flow()` block; keep update_clock(), `_tick_n += 1` and the `% 30` presence renewal. The tick drives the clock and presence but no longer re-renders the board
module: taskboard/app.py
modify: [Data: TaskboardApp._tick_n] (replace); [Data: TaskboardApp._presence] (replace); [Data: TaskboardApp._last_render_date] (replace)
examples: (TC-5101) 60 fired ticks → `60` `Ribbon.update_clock` calls; the ribbon's rendered text across two consecutive ticks differs only in `HH:MM:SS`
examples: (TC-5111) `_presence` set and `renew` falsy, 60 ticks → `2` `announce` calls (ticks 30 and 60); `_presence` unset → `0` calls
examples: (TC-5121) 60 ticks on the gantt → the `render_view` call-count delta is `0` and the `#board` text is byte-identical before and after
examples: (TC-5124) E5 addition (R-E5-2): when `date.today()` differs from `_last_render_date`, record the new date and call refresh_view once — 60 same-date ticks → `0` renders; the first tick after midnight → `1`; 60 more ticks of the new date → still `1`
examples: (TC-5122) 60 ticks on the lanes → the `render_view` call-count delta is `0` and the `#board` text is byte-identical before and after

TaskboardApp._repaint_flow
req: LLR-5003.3
in: none
out: None
func: DELETED — its only caller was _tick; the render site at app.py:2982 and its test_markup_census.py entry (78–80) go with it. refresh_view is now the sole render site
module: taskboard/app.py
examples: (TC-5123) three keys that move the selection (`↓`, `↑`, `j`) → each produces exactly `1` `render_view` call (no stray `_repaint_flow` left behind)

TaskboardApp.refresh_view
req: LLR-5004.1, LLR-5004.2, LLR-5003.4
in: none
out: None
func: CHANGED: pass `tick=_RENDER_TICK` (a named constant, 0) to render_view instead of `tick=self._tick_n` — the sole render site now feeds a frozen tick, so the gantt flow packet and the lanes today-rule cannot jump on the next key or resize
module: taskboard/app.py
modify: [Data: TaskboardApp._line_map] (replace); [Data: TaskboardApp._last_render_date] (replace)
examples: (TC-5131) render at start, advance `_tick_n` by 5 through `_tick`, render again via a key → the `tick` kwarg `render_view` received is identical in both calls (both `0`)
examples: (TC-5132) 5 key-driven refreshes interleaved with `_tick` advances, on a board with an in-progress long-reach task → the set of `▬` packet columns and the today-rule glyph are identical across all 5 renders

_strip
req: LLR-5007.1, LLR-5007.2, LLR-5008.1, LLR-5008.2
in: str markup
out: str plain
func: CHANGED: a bounded LRU memo keyed on `markup` caches the `Text.from_markup(markup, emoji=False).plain` result; the try/except fallback is unchanged. The bound is the named module constant `_STRIP_CACHE_MAX = 1024`
module: taskboard/views.py
examples: (TC-5161) `_STRIP_CACHE_MAX` = `1024`; measure more than 2048 distinct rows → the plain-text memo's current size ≤ `1024`
examples: (TC-5162) fill the plain-text memo to the bound, re-measure its oldest entry (re-touch), measure one new row → the re-touched entry still cached, the next-oldest evicted
examples: (TC-5171) for a corpus of normal rows, the memoized `_strip(markup)` equals the unmemoized one, so every row measures the same width as base's `vis(_strip(markup))`
examples: (TC-5172) hostile titles `a]b[/]`, `[@click=app.quit]x`, `\`, `x\`, `a\[b]`, `日本語のタイトル`, a control-character title, a 10 000-cell title → the plain text holds the title literally, `0` exceptions, byte-identical to base

_pad
req: LLR-5007.1, LLR-5007.2, LLR-5008.1, LLR-5008.2
in: str markup; int width
out: str row
func: CHANGED: a bounded LRU memo keyed on `markup` caches `vis(_strip(markup))` (the measured width); the padding expression `markup + " " * max(0, width - vis(_strip(markup)))` is unchanged, now fed by the memo. The bound is `_STRIP_CACHE_MAX = 1024`
module: taskboard/views.py
examples: (TC-5161) `_STRIP_CACHE_MAX` = `1024`; measure more than 2048 distinct rows → the width memo's current size ≤ `1024`
examples: (TC-5162) fill the width memo to the bound, re-measure its oldest entry (re-touch), measure one new row → the re-touched entry still cached, the next-oldest evicted
examples: (TC-5171) for a corpus of normal rows, `_pad(row, w)` returns a string of exactly `w` cells for every row, byte-identical to base's `_pad`
examples: (TC-5172) hostile titles `a]b[/]`, `[@click=app.quit]x`, `\`, `x\`, `a\[b]`, `日本語のタイトル`, a control-character title, a 10 000-cell title, each measured through the memo and rendered → the row's `cell_len` equals the view width, the plain text holds the title literally, `0` exceptions, byte-identical to base

## Entities

[Data: _RENDER_TICK]
in: int = 0
desc: the named constant refresh_view now passes as `tick` to render_view — the frozen tick value (R-A1-1)

[Data: _STRIP_CACHE_MAX]
in: int = 1024
desc: the named constant bound of both row-measurement memos (_strip's plain-text cache and _pad's width cache) (R-A1-2)

[Data: TaskboardApp._last_render_date]
in: date
desc: the calendar date of the last board render; set by refresh_view and by _tick before its date-change render (R-E5-2)

## Edges

[Data: _RENDER_TICK] ──▶ TaskboardApp.refresh_view
TaskboardApp._tick ──▶ TaskboardApp.refresh_view
[Data: _STRIP_CACHE_MAX] ──▶ _strip
[Data: _STRIP_CACHE_MAX] ──▶ _pad
BoardView ──▶ [Data: BoardView.auto_links]
BoardView ──▶ [Data: BoardView.ALLOW_SELECT]
