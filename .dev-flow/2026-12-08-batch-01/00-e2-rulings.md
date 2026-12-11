# E2 rulings — batch 2026-12-08-batch-01 (conductor: Claude Opus 5.5)

Graphs: DeepSeek v4 Pro via Hermes, three groups (incA1; incA2 models+app; incA2 views), $0.51. The conductor
re-ran the lint on all five graphs (`not read=0` each) and confirmed the snapshot's other files unchanged.
The earlier-increment extraction (marks + `codewire_extract.py --layered`) was not run: no earlier graph covers
these functions (not a gate).

- **R-E2-1 (I-1).** `project_end`'s `moved` argument takes `date` objects, the shape `Plan.moved` already
  holds (`models.py:2149-2160`), not ISO strings. `interfaces.md` I-1 and `graph-proto-A2m` amended.
- **R-E2-2 (I-4).** The toast's `<Mon> <D>` comes from the shipped `models._md` (`models.py:2332`), not from
  `views.plan_finish_text` (which carries the gap clause). No app → views helper import. I-4 and the
  `graph-proto-A2m` edge amended.
- **R-E2-3** The bounded memo (1024) applies to both `_strip` (plain text) and `_pad` (width), each bounded.
- **R-E2-4** `_band_facts` gains a `board` parameter; its one call site `band_rule_facts` (`views.py:5880`)
  changes by one line, same file and group.
- **R-E2-5** When the plan finish equals the committed due, the `◆` stays and no `┤` is drawn over it (the
  gap clause says ` · on the due`).
- **R-E2-6** Tones: the field text and the band `ends` fact in the muted tier; the `┤` cap and its legend
  swatch in the project hue. No accent, no red or amber except the existing `▲` judgement in the gap clause.
