# E4 rulings — batch 2026-12-18-batch-01 (conductor, 2026-12-18)

## The P2/P3 corrector's five calls (all accepted)

- **R-E4-B8-1.** The two `views.py` hints "press 'p' to add one" are P2's (LLR-5840.7). P3's
  LLR-5851.5 checks all three strings.
- **R-E4-B8-2.** P2 adds lines to `app.py`'s `_tick` (the Plan's clock row) and to
  `read_board_quiet`, which keeps a board's stored settings so its calendar is right (I-P1-3). The
  owner table is updated below.
- **R-E4-B8-3.** A waiting draft is text that is not blank and differs from the last keep that `u`
  has not undone, else from the empty text. The open Plan's text counts, and `ctrl+q` asks too.
  This includes P3 addendum A5.
- **R-E4-B8-4.**
  - P2 binds and draws `ctrl+s`, and P3 writes its action.
  - P2's `p` and P3's `Q` land in the same integration.
  - The `p`→`Q` test re-baselines are P3's.
- **R-E4-B8-5.** The README rows go into `main`'s `## Keys` table. PR #12 is merged (81e3829) and
  batch 8 merges `main` in before the P0/P1 integration.

**Owner table, updated:**
- **app.py:**
  - P0: `notify`, `y`, the panel, the start fold, and its `__init__`/`check_action` lines;
  - P2: `action_plan`, `plan_drafts`, `_tick`'s Plan line, `read_board_quiet`'s settings, and its
    `check_action` line;
  - P3: `keep_plan`, the `plan` undo branch, and the quit question.
- **keymap.py:** P0 owns `y`, P2 owns `p`, P3 owns `Q`.
- **views.py:** P2.
- **modals.py:** P3.
- **README:** P0 owns the `y` row; P3 owns the `p` and `Q` rows.

## E4 findings of P0 and P1

- **R-E4-B8-6, the census exemption.** `TaskboardApp.notify` hands the caller's `markup` flag to the
  toolkit unchanged, as LLR-5801.4 requires. `test_markup_census` gets exactly one `EXEMPT` row:
  `("app.py", "TaskboardApp.notify", "notify", "message")`, with a comment naming this ruling.
  - The census counts in the tray tests (191/154) are re-baselined to the real counts after the
    start-notice call is deleted and the refusals are added. The integrator records them.
- **R-E4-B8-7, a pre-existing crash risk goes to the backlog.** With notifications on, a
  `markup=True` message whose markup does not parse crashes the toolkit's own toast render. This
  already happens on base: the census guarantees every caller escapes or passes `markup=False`.
  LLR-5802.3 is scoped to the tray's own rendering. Backlog B8-1.
- **R-E4-B8-8, the `y` hint narrows the status line.** Once the tray holds any notice, outcomes
  included, the `y notices` part shows. The re-baselines the P0 implementer listed (reason
  E3-P0-5) are accepted as the intended effect of «sin quitar el espacio». Each one gets a comment
  naming E3-P0-5 / R-E4-B8-8:
  - in `test_status_line`, TC-6216, 6198, 6199, 6200, 6201, 6215 and 6220;
  - `test_cascade_app` AT-607;
  - `test_week_shift_app` TC-6124;
  - in `test_when_strip_app`, TC-6119 and TC-6135;
  - in `test_status_line` TC-6214 and `test_quick_add` TC-6175, the key-count change from 73 to 74
    rows.
  - LLR-5804.6's first-outcome edge (the ladder is measured before the `y` part shows) is accepted
    as MINOR: B8-2.
- **R-E4-B8-9, LLR-5813.1 on Python 3.14.** Python 3.14 reports a mode-000 folder as missing, and
  the label `file missing` is the known E3-G4-10 limit. The test expects the label of the running
  Python. CI runs 3.12.
- **R-E4-B8-10, the P0 tester's other findings.** These go to the integrator:
  - `]`/`>` outcomes: tested with `>`. Accepted.
  - LLR-5803.7 is compared left of `#counter`. Accepted.
  - `no_counter_line` has no product route. The case is marked n/a with this ruling.
  - `esc` in swimlanes: the test moves to a view where `escape` is live.
  - Unpinned field names of the live-group rows: accepted; the test reads them tolerantly.
- **R-E4-B8-11, LLR-5822.3 is an equivalent mutant.** The loader keeps `closed` only while the stage
  is `done`, so "not done" and "no closed day" cannot be told apart. The negative control is
  recorded as equivalent, not as a survivor.
- **R-E4-B8-12, the timing cases.** The tests print every run (`TIMING` lines). Windows CI is the
  check for the 50 ms keystroke case (31 ms on Linux). If windows-latest fails it, the fix is in the
  product: the idle debounce of R-E3-B8-6 already bounds typing, and the threshold is not relaxed.

## E4 findings of P2 (implementer and tester)

- **R-E4-B8-13, the cue is English (P2 implementer).** The "how to write it" cue for R-OWN-8-1 reads
  `Phase 2 ~`, not `Fase 2 ~`: UI strings are English, which is `test_english`'s law. The guard
  gets no exemption. The P2/P3 integrator amends the copy requirement and the examples.
- **R-E4-B8-14, stale examples (P2 tester finding 1).** `help_global` changes with P0's `y` row.
  The integrator re-runs `incP2/examples/compute_examples.py` on the integrated tree and drops
  the base-state asserts that no longer hold (the hint count, `p New proj`).
- **R-E4-B8-15, the glyph table (P2 tester finding 2).** `↵` and `—` are added to the one-cell
  glyph table.
- **R-E4-B8-16, A5's overrun (P2 tester finding 3 and the implementer's deviation).**
  `views.stage_cells(closed=)` draws an overdue active stage's `┅` overrun to TODAY. This is
  accepted as LLR-5844.5's implementation.
- **R-E4-B8-17, backlog B8-3.** `BoardsHome._load` → `peek_board` blocks on a FIFO registered at
  start-up. It is pre-existing, and the Plan's own FIFO arm is safe. Windows has no FIFOs in that
  form.
- **R-E4-B8-18, no key for New project between P2 and P3 (implementer).** P2 and P3 are
  integrated together (R-E4-B8-4), so no build reaches the owner without `Q`.

## Mutant battery P0+P1 (first pass, `evidence/e4-mutants-p0p1.md`)

- **Result:** 156 mutants: 145 killed, 9 survived, 0 timeouts, 2 n/a. Every anchor matched exactly
  once.
- **R-E4-B8-19, R-E4-B8-11 is withdrawn.** The battery's `closed or end` mutant of LLR-5822.3 was
  killed by TC-6728. The requirement is not equivalent, and its control stands.
- **R-E4-B8-20, the survivors go to a mutfix pass.** Each survivor gets one of:
  - a test that kills it: RED with the mutant, GREEN without;
  - a demonstrated equivalence, recorded with its reason;
  - for dead code, the code removed. Removal is preferred over a guard.

  The survivors are:
  - LLR-5806.2, LLR-5813.2a, LLR-5803.7, LLR-5803.1d, LLR-5804.3c and LLR-5806.4b, which are test
    or fixture gaps;
  - LLR-5826.1, LLR-5807.1 and LLR-5808.3, which are claimed equivalent or dead code.

  The first pass is kept, and re-runs are appended.

## E4 findings of P3

- **R-E4-B8-21, the capture pad does not lose a draft (P3 tester).** This is a product defect against
  R-OWN-8-3. From the capture view, an unsaved pad is written first, as the shipped guard does,
  and then the quit question asks while a Plan draft waits. The integrator fixes it test first;
  the tester's test is the RED.
- **R-E4-B8-22, the `Q` row's key-count re-baselines.** Each gets a comment naming this ruling:
  - `test_quick_add` TC-6175 (`len(KEYMAP)`);
  - `test_stage_gantt_keys` TC-6412;
  - `test_tray_keys` `keymap_len_after` (74→75);
  - `test_added_list` `global_keys` (`Q` after `p`).
- **R-E4-B8-23, `help_global` examples after P0 (P3 tester).** At 118×30 the pinned line is 3 rows,
  as the P3 tester computed on the integrated tree. The examples are re-run and not retyped
  (R-E4-B8-14).
- **R-E4-B8-24, one clock (P3 tester).** The Plan reads the day as `date.today()` through its
  module's `date` name, the same seam the tests freeze. The integrator checks that `plan_view.py`
  does.

## P2+P3 integration (`evidence/e4-integ-p2p3.md`)

- **R-E4-B8-25, the second-person law (F-1, conductor).** P0's two jump refusals broke
  `test_prism_laws` and now read `<name> is no longer a listed board. Nothing was opened.` and
  `<name> is not open and not a listed board. Nothing was opened.` "Listed" is the home's own word
  (`· not listed`). The change is made in the product, the requirement (LLR-5813.2), the examples
  (the two strings taken from the script's output; the base-state fields kept) and the test
  docstring. The law guard is not touched.
- **The integrator's own rulings are accepted:**
  - E4-P23-1, the variant-A margins;
  - the toolkit timer excluded from the clock test;
  - TC-6865 reads `copy.rule_where`;
  - the FIFO arms come after the start-up home;
  - the notify census is 195;
  - "your" is dropped from P2's legend and cues.
  - The examples keep their base-state asserts by reading ecfb236 through read-only `git show`.
    This replaces R-E4-B8-14's "drop": the requirement's before/after check stays meaningful.

## Mutant battery P2+P3 (first pass, `evidence/e4-mutants-p2p3.md`)

- **Result:** 87 rows: 78 killed, 7 survived, 2 n/a.
  - LLR-5849.3 is withdrawn.
  - In LLR-5860.2, `q` and `ctrl+q` share `App.action_quit`.
  - Every anchor matched exactly once.
- **R-E4-B8-26, survivors.**
  - **Four test gaps go to the E5 fix pass, test first:**
    - LLR-5841.8: assert that the gantt field is at least 10 at 40 columns;
    - LLR-5843.5: two solo slots, so "first slot" differs from `Row.behind`;
    - LLR-5844.8: a board with US holidays only;
    - LLR-5846.4: a solo slot at `date.max` reaches `plan_axis`'s clamp.
  - **Equivalent:**
    - LLR-5844.5: the planned project has no stage; the stronger 5844.5b is killed.
    - LLR-5845.6: on Textual 8.2.8 the priority seat never fires inside the field. The probe is
      recorded in the table.
