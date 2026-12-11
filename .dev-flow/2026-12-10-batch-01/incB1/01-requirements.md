# Requirements — taskboard — incB1, the owner's band rulings (batch 2026-12-10-batch-01)

E1 rulings: `.dev-flow/2026-12-10-batch-01/00-e1-rulings.md`

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5101, HLR-5101..5102, LLR-5101.n..5102.n, AT-5101..5102.
> - Test cases: LLR-5101.n → TC-(5200+n); LLR-5102.n → TC-(5210+n).
>
> Base: `cb239a1` on `main` (branch `feat/ux-a-batch2`). Commission: `COMMISSION.md`
> (incB1). Owner rulings: R-OWN-1 and R-OWN-2 in
> `.dev-flow/2026-12-08-batch-01/05-batch-end.md` § Owner decision. The form's question
> was: «En ventanas de 118 y 80 columnas, ¿está bien que el fin vaya primero aunque se
> recorte el resto de la banda?» — answer «no, el fin al final». A second question was
> «Kanban: cuando el fin cae justo en la fecha límite, ¿quito el «project due +Nd»
> repetido?» — answer «sí, quitarlo».

## 1. Scope

**In:**
- The kanban project band rule: `_band_facts` and `band_rule_facts`, at `views.py:5874-5976`.
- The chain-map band rule: its facts at `views.py:6858-6866` and `_chainmap_band_rule`.

**Not in:**
- The gantt span-row field. It already sheds its own text first (LLR-5012.6).
- The toast.
- The plan-finish fact (`project_end`) and its words (`plan_finish_text`).
- Any key or binding.
- Working days: every count stays in calendar days until incB3.

**Definitions.**
- *The `ends` fact:* the text `plan_finish_text(...)` on a band (` · ends <Mon> <D> · <gap>`
  on kanban, `ends <Mon> <D> · <gap>` on the chain map).
- *A band's other facts:* every fact the band draws beside its `ends` fact. The kanban
  `project due …` fact is not one of them when LLR-5102.1 omits it (R-E4-1). Otherwise they
  are every fact the same band draws when it has no `ends` fact:
  - kanban: name, counts, `at risk`, `project due …`, the ` ── ` milestone run;
  - chain map: `N linked`, `critical chain`, `N open not linked`, the mode switch.
- *Drawn whole:* the fact's full text appears on the line, unclipped.
- *Fixture boards:*
  - fixture F of incA2 (TODAY 2026-01-08; Portal, Signals, Refresh, P4);
  - `tests/kg_board.py` (TODAY 2026-09-30, `kg_board.TODAY`; the chain-map bands; E5-B1-1);
  - `tests/multi_board_fixture.py` (TODAY 2026-10-20; Retail RAG, finish on its due,
    milestone `Pilot sign-off`).

## 2. Source user story

- **US-5101.** As the owner, I want a narrow window to keep a band's existing facts
  (counts, links, milestones, the due) and give up the planned finish first, and I want
  the kanban band not to repeat the due when the finish falls on it, so that the band I
  read at any width carries the facts I rely on most, with nothing said twice.

## 3. High-level requirements

### HLR-5101 — the `ends` fact is the first a band gives up
- **Traceability:** US-5101 · COMMISSION incB1 · R-OWN-1 · R-E1-1. Amends LLR-5014.3 and the HLR-801 / LLR-801.1 shed points (R-E5-8).
- **Statement:** The system shall omit a band's `ends` fact before it omits or clips any of the band's other facts.
- **Validation:** `test` — the kanban and chain-map renderers on the three fixture boards at 80, 118 and 196 columns.
- **Numeric pass threshold:** all LLR-5101.n thresholds.
- **Acceptance test(s):** AT-5101, AT-5102.
- **Negative control:** keep the base order (`ends` inserted first, facts shed from the right): TC-5201 and TC-5202 RED.

### HLR-5102 — the kanban band does not repeat the due
- **Traceability:** US-5101 · COMMISSION incB1 · R-OWN-2 · R-E1-2 · R-OWN-3 (the owner's verdict i2, batch end).
- **Statement:** The system shall not draw the kanban band's `project …` due fact when the band's drawn `ends` fact says `on the due`.
- **Amended at the batch end (R-OWN-3):** the base text kept a past due (`and the due is today or later`); the owner ruled "no, quítalo también", so a late due is no longer repeated either.
- **Validation:** `test` — `band_rule_facts` on `multi_board_fixture` and fixture F.
- **Numeric pass threshold:** all LLR-5102.n thresholds.
- **Acceptance test(s):** AT-5101, AT-5102.
- **Negative control:** keep the due fact (base): TC-5211 RED.

## 4. Low-level requirements

### 4.1 Shedding (HLR-5101)

- **LLR-5101.1 — Unwanted.** If a kanban band rule cannot draw its `ends` fact and all
  of its other facts whole within the view width, then the system shall draw the rule
  without the `ends` fact.
  - Threshold:
    - on `multi_board_fixture`, Retail RAG at 80 shows the `◆ Nov 1` milestone run and no
      `ends` text;
    - at 118 it shows `ends Nov 1 · on the due` and the same run as without it (R-E4-1);
    - on fixture F at 196, every project band shows its `ends` fact;
    - 3/3.
  - *NC:* keep the `ends` fact unconditionally (base behaviour) → the milestone fact is
    gone at 80: RED. (TC-5201)
- **LLR-5101.2 — Unwanted.** If a chain-map band rule cannot draw its `ends` fact and all
  of its other facts within the view width, then the system shall draw the rule without
  the `ends` fact.
  - Threshold: on `kg_board`:
    - at 118 and at 80, every band keeps every fact it draws without its `ends` fact;
    - at 118, Mobile App sheds `ends` and keeps `1 open not linked`;
    - at 80, Website Redesign and API Platform shed `ends` and keep their `open not linked`
      count;
    - at 196, every band shows its `ends` fact;
    - 4/4 (R-E4-2).
  - *NC:* keep inserting the finish at index 0 and popping from the right (base) → the
    open-not-linked count is gone at 118: RED. (TC-5202)
- **LLR-5101.3 — Ubiquitous.** The system shall draw a band's `ends` fact, when it draws
  it, at the place it has on the base. On kanban that is after the count facts and
  `at risk`, before `project due …`. On the chain map it is right after the band name.
  - Threshold: fixture F at 196, kanban and chain map, every `ends` fact sits at the
    same cell offset as on `cb239a1`; 2/2.
  - *NC:* append the `ends` fact at the end of the facts → offset moves: RED. (TC-5203)
- **LLR-5101.4 — Ubiquitous.** The system shall draw every kanban and chain-map band rule
  exactly the view width.
  - Threshold: the three fixture boards at 80, 118 and 196, both views → every band
    line `cell_len` == width; 3/3 widths.
  - *NC:* skip the clip when the `ends` fact is omitted → a short line: RED. (TC-5204)
- **LLR-5101.5 — Ubiquitous.** The system shall draw a band identically to the base when
  the band's `ends` fact and all its other facts fit whole within the view width.
  - Threshold: fixture F and `kg_board` at 196, both views → every band line equals the
    `cb239a1` frame; 2/2 boards. (`multi_board_fixture` is left out: LLR-5102.1 changes
    Retail RAG's band there on purpose.)
  - *NC:* omit the `ends` fact whenever the band has a milestone run → a 196 frame
    differs: RED. (TC-5205)

### 4.2 The due not repeated (HLR-5102)

- **LLR-5102.1 — State.** While a kanban band draws its `ends` fact with the gap words
  `on the due` and the committed due is today or later, the system shall omit the band's
  `project due …` fact.
  - Threshold: Retail RAG at 196 → the rule has `ends Nov 1 · on the due` and no
    `project due`; a copy whose due is today → `on the due` and no `due today`; 2/2.
  - *NC:* keep the `project due` fact (base) → `project due +12d` present: RED. (TC-5211)
- **LLR-5102.2 — State.** While a kanban band draws its `ends` fact with the gap words
  `on the due` and the committed due is before today, the system shall omit the band's
  `project <N>d late` fact.
  - Amended at the batch end by R-OWN-3 (the owner's verdict i2: "no, quítalo también");
    the text it replaces said "shall draw the band's `project <N>d late` fact".
  - Threshold: Retail RAG with TODAY 2026-11-04 → `ends Nov 1 · on the due` and no
    `project 3d late`; the band's milestone fact still says `3d late`; 1/1.
  - *NC:* keep the late fact when the due is past (the pre-verdict rule, `due >= today`)
    → `project 3d late` present: RED. (TC-5212)
- **LLR-5102.3 — Ubiquitous.** The system shall draw the kanban band's `project due …`
  fact whenever the band does not draw its `ends` fact.
  - Threshold: Retail RAG at 80 → `project due +12d` present and no `ends` text; 1/1.
  - *NC:* decide the omission from the finish alone, not from the drawn fact → no due
    fact at 80: RED. (TC-5213)
- **LLR-5102.4 — Ubiquitous.** The system shall draw the kanban band's `project due …`
  fact when the `ends` fact's gap words are `<N>d spare`, `▲<N>d over` or `no due`, as
  on the base.
  - Threshold: fixture F at 196 → Portal `3d spare` and Signals `▲3d over` keep their
    `project` due fact; 2/2.
  - *NC:* omit the due fact on every drawn `ends` → Portal loses it: RED. (TC-5214)

## 5. Acceptance tests (black-box, through keys)

- **AT-5101** — narrow widths. `multi_board_fixture` at 80x24 and 118x30:
  - key `4` (kanban) at 80: Retail RAG's band shows the `◆ Nov 1` run and `project due
    +12d`, and no `ends`;
  - `kg_board` with key `6` (chain map): the bands named in LLR-5101.2 show their
    `open not linked` count;
  - every line is exactly the width.
  - Covers LLR-5101.1, .2, .4 and LLR-5102.3.
- **AT-5102** — the owner's width. Both boards at 196x62, keys `4` and `6`:
  - every band carries its `ends` fact at its base place;
  - Retail RAG reads `ends Nov 1 · on the due` with no `project due`;
  - the fixture F and `kg_board` bands equal the `cb239a1` frames.
  - Covers LLR-5101.3, .5 and LLR-5102.1, .4.

## 6. Slice of functions to change (verified at file:line on `cb239a1`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | views.py | `_band_facts` (`5874-5890`) | changed: build the facts without the `ends` fact and return it apart, so the caller decides | LLR-5101.1, .3; LLR-5102.1–.4 |
| 2 | views.py | `band_rule_facts` (`5962-5976`) | changed: lay the milestone run without the `ends` fact; insert the `ends` fact at its base place only when the facts and the run are unchanged by it and the line fits; drop `project due` when the inserted fact says `on the due` and the due is not past | LLR-5101.1, .3, .5; LLR-5102.1–.4 |
| 3 | views.py | the chain-map band facts (`6858-6866`, in the chain-map renderer) | changed: pass the finish apart instead of inserting it at index 0 | LLR-5101.2, .3 |
| 4 | views.py | `_chainmap_band_rule` (`6579-6595`) | changed: gain `finish: str = ""`; lay the other facts as on base, then place the finish right after the name only when the other facts all remain | LLR-5101.2–.5 |

**Count:** 4 functions, 1 source file. Callers of `band_rule_facts`: the kanban renderer
and the `?` legend's `carries a ◆` flag. The legend reads the same seat, so it follows
with no change (law K-1).

## 7. Counts

2 HLR, 9 LLR, 2 AT; 1 source file.

## 8. Rulings applied

R-E1-1, R-E1-2 (see `00-e1-rulings.md`); R-E4-1, R-E4-2 (see `incB1/e4-deviations.md`).
