# Commission — batch 2026-12-08-batch-01 (variant A, batch 1)

**Operator's request (2026-12-08):** «this repo needs a huge revamp for performance and ease of use… I need
controls to make it easier to use… some times I only need to estimate a project date… enhance the ease of use by
both keyboard and mouse… revamp the whole UI/UX». Design round: `prototypes/ux_revamp/` (verdict page, three
runnable variants). Verdict: «Estoy de acuerdo con A y el análisis que dices... y si después hacer adopción de
features propuestos en C. No tengo objeciones.» (`VERDICT.md`). Plan: `PLAN-A.md` (14 increments, 5 batches),
approved for batch 1 with «Aprobado».

**This batch = PLAN-A batch 1, two increments, no owner ruling pending:**

- **incA1 — performance floor (no product change).** The 1 s tick stops repainting the board while it keeps the
  ribbon clock; the tick value passed to the renderers is frozen so nothing jumps on the next key; the board
  widget stops repainting on pointer movement (`auto_links` off) and stops text selection by drag
  (`ALLOW_SELECT` off — the board will own drags in batch 5); a bounded memo for the renderer's row measurement.
  Measured baseline: idle repaint 52-122 ms/s in gantt/lanes (12 % of a core at 200x60); pointer move 7-59 ms and
  17-134 KB per crossed span; gantt render 28.1 ms → 4.7 ms with a row-measure cache (in-process probe).
- **incA2 — plan finish as a fact.** Every project states when its open work ends: `ends <date>` on the gantt
  project row, on the kanban project band and on the chain-map band, with its gap to the committed due; a date
  move's message states the project's end before and after (`ends A → B`). Units are calendar days in this
  batch; working days arrive with batch 2 (D2). New drawn marks get legend entries. Never the words "forecast"
  or "predicted" (D1).

**Prototype round:** covered by the 2026-12-08 round (variant A frames show `ends Fri Jan 8 · 5 wd spare` on
every project row; verdict A). Deviation to show at the batch end: this batch prints calendar days (`d`), not
`wd`, until batch 2.

**Out of scope:** working days, date words, any key or binding change, the mouse, the Plan view, the city clocks
(they stay), the critical chain's algorithm (perf of `critical_chain` stays out unless it is the measured floor).

**Ids:** US-5001; incA1 HLR-5001.., LLR-500n.m, AT-500n; incA2 HLR-5011.., LLR-501n.m, AT-501n; TC-51nn.
Base: `2050ec4` on `main`; branch `feat/ux-a-batch1`. Platform: Linux (CachyOS), Python 3.14.10,
Textual 8.2.8, rich 15.0.0, interpreter `/home/javierg/github/taskboard/.venv/bin/python`.
