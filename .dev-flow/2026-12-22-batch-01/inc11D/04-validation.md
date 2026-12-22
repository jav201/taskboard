# Validation — inc11D (batch 2026-12-22-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: Project Info extraction and offline size-capped inline raster image
embedding (`INFO_IMG_MAX_BYTES = 2 MiB`, `INFO_IMG_TOTAL_MAX_BYTES = 10 MiB`, magic-byte
header validation, zero local parent path leaks, zero network fetches) in `report_html.py`,
conditional filterable `<section id="s-project-info">` with *"Download this view"* parity
and `safeDataImg` defense in `report_workspace.py` (`H`), and compact **Project brief**
(`.pi-deck`) cards with `safe_data_image` defense on project slides in `report_deck.py`
(`x`) (`US-6104`, `I-11-5`).

- **Source files changed (3, ≤ 4 cap):** `taskboard/report_html.py`,
  `taskboard/report_workspace.py`, `taskboard/report_deck.py`.
- **Requirements:** 1 US (`US-6104`), 5 HLR (`HLR-6130`–`HLR-6134`), 12 LLR
  (`LLR-6130.1`–`LLR-6134.2`); 17 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-11D.md` (17 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-11D.cw.md` (`not read=0 nodes=3 entities=3 edges=5`)
  and `graph-11D.cw.md` (`not read=0 nodes=8 entities=5 edges=12`).
- **E3 design & security review:** `03-e3-review.md` — 0 BLOCKER, 0 MAJOR, 0 MINOR.

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, Node.js, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `b23437b` (before any source edit):** `evidence/e4-red.txt` —
   **17 failed, 0 passed** in 0.86 s on `tests/test_batch11_inc11d.py`.
2. **GREEN inc11D + 7 report suites:** `evidence/e4-green.txt` — **134 passed, 53 skipped
   (Playwright not installed locally), 0 failed** across `test_batch11_inc11d` (17/17,
   including real Node.js execution of `report_workspace.JS` `SECTIONS`, `HAS_PINFO`,
   `renderProjectInfo`, `reduce`, and `safeDataImg`), `test_report_html`,
   `test_report_deck`, `test_report_cli`, `test_report_export_app`,
   `test_postmortem_report`, `test_report_workspace`, `test_postmortem_report_page`.
3. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_11d.py`) —
   **15/15 killed** (0 survived, 0 timeout) in 13 s across every LLR negative control
   (including `M06-LLR-6131.2-totalcap` after strengthening `test_tc_7963` to verify the
   6th image exceeding the 10 MiB cumulative budget is rejected before `read_bytes`).
4. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed,
   0 failed** in 135.37 s (`test_markup_census`, `test_markup_sites`, `test_keymap`,
   `test_readme`, `test_colour_budget_app`, `test_hygiene`, `test_english`,
   `test_prism_laws`, `test_help_keys`, `test_privacy_sweep`).

## E5 review

- Diff audited line by line across all 3 source files:
  - `taskboard/report_html.py`: strict raster-only `_INFO_IMG_MIME` + magic-byte validation
    (blocks `.svg` and HTML/SVG renamed `.png`), pre-read `os.stat` caps (`2 MiB`/image,
    `10 MiB`/report) plus post-read TOCTOU guard, remote `http(s)` URLs noted offline without
    network I/O, UNC/`file://` refused, basename-only `"name"`, strictly read-only,
    `extraction_offences == []`.
  - `taskboard/report_workspace.py`: `<section id="s-project-info" hidden></section>` before
    `#s-postmortem` and `#s-gantt`, `HAS_PINFO`-conditional `'project-info'` section toggle,
    `textContent` for all board/image strings, `safeHref` + `safeDataImg` defense in depth,
    `reduce()` parity stripping `info: null` when disabled and omitting unchecked projects,
    `renderer_offences == []`.
  - `taskboard/report_deck.py`: compact `.pi-deck` brief right after `<p class="sub">` on
    populated slides only (zero clutter on empty slides), `safe_data_image` + `safe_href` +
    `esc` defense in depth, responsive mobile + print CSS, `renderer_offences == []`.
- `tests/test_report_html.py`: updated `PROJECT_KEYS` strictly for the declared `LLR-3101.1`
  amendment (`"info"` added).

## What was not run

- Browser Playwright tests in `test_report_workspace.py` / `test_postmortem_report_page.py`
  (Playwright is absent locally; `report_workspace.JS` behavior was executed directly in
  Node.js).
- The full ~7,500-test suite (runs next at Batch 11 end per dev-flow policy).
- Windows / Python 3.12 CI (runs when Batch 11 is pushed).

## `trace_check`

Verified post-commit with `--req .dev-flow/2026-12-22-batch-01/inc11A/01-requirements.md .dev-flow/2026-12-22-batch-01/inc11B/01-requirements.md .dev-flow/2026-12-22-batch-01/inc11C/01-requirements.md .dev-flow/2026-12-22-batch-01/inc11D/01-requirements.md --base 1bf4ae8 --src taskboard`: **0 gap(s)**.
