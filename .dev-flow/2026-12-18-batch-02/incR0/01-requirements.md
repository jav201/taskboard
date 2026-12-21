# Requirements — taskboard — incR0 (batch 2026-12-18-batch-02): split into incR0a and incR0b

**This file defines no requirement.** At E3, R0 was split by R-E1-B9-1 and R-E3-B9-1 (finding
E3-R0-1) because it held 6 source files once R-OWN-9-2 landed, over the cap of 4:

- **`incR0a/01-requirements.md`** — the palette and the legends: US-5901 (its part),
  HLR-5901..HLR-5906, their LLRs, AT-5901..AT-5906; TC-7001..TC-7030, TC-7044..TC-7049, and its
  E3 additions TC-7053..TC-7059. Files: `keymap.py`, `app.py`, `modals.py` (the palette), the
  README.
- **`incR0b/01-requirements.md`** — the 80×24 flaws and the tray's working days: US-5901 (its
  part), US-5960, HLR-5907..HLR-5909, HLR-5960..HLR-5961, their LLRs, AT-5907..AT-5909,
  AT-5960..AT-5961; TC-7031..TC-7043, TC-7050..TC-7052, and TC-7060..TC-7077. Files: `views.py`,
  `plan_view.py`, `modals.py` (the help's columns), `tray.py`.

Every id kept its number where it moved. Each increment has its own `01-requirements.md`,
`graph-baseline-*.cw.md`, `graph-*.cw.md`, `02-test-cases-*.md`, `examples/` and
`e3-corrections.md` (the ruling applied to each finding of `incR0/e3-review.md`, and where).

The E1 text of this file (52 requirements, 5 source files) is kept in git:
`git show 54f3928:.dev-flow/2026-12-18-batch-02/incR0/01-requirements.md`. The other incR0
records stay as E1 and E3 wrote them: `e1-notes.md` (the audit and R-E1-R0-1..10, cited by both
increments), `audit/`, `examples/` (E1's), `graph-baseline-R0.cw.md`, `graph-R0.cw.md`,
`02-test-cases-R0.md` and `e3-review.md`.
