# Validation — inc12A (batch 2026-12-23-batch-01)

Gantt (`3`) `Tab` layout toggle (`Stages` ↔ `Tasks` all-projects view), subtle header cues,
sticky session posture with clean selection/focus handoff, and updated keybar/`?`/`ctrl+p`/README
(`US-6201`, `HLR-6201..6204`, `LLR-6201.1..6204.2`, `AT-6201..6204`, `TC-8001..8010`).

## Scope & slice verification

- **Source files modified (3 ≤ 4 cap):**
  - `taskboard/keymap.py` (`tab` `views=("kanban", "focus", "swimlanes", "gantt")`, `len(KEYMAP) == 78`).
  - `taskboard/views.py` (`render_view(..., gantt_presentation="stages")`, `render_gantt`/`_gantt_frame(..., staged_hint=False)`, subtle dim header cues in `stage_gantt` and `_gantt_frame` with strict right-summary preservation).
  - `taskboard/app.py` (`gantt_presentation = "stages"`, `_stage_scope()` guard when `"tasks"`, `"gantt"` branch in `action_toggle_presentation` with stageless-board status outcome [0 new `.notify` sites] and clean selection/focus handoff, forwarded `gantt_presentation` in `refresh_view`).
- **Docs updated:** `README.md` (`| \`Tab\` |` row updated to include `gantt`).
- **Test files added / re-baselined:**
  - Added: `tests/test_batch12_inc12a.py` (`14` test cases: `TC-8001..8010`, `AT-6201..6204`).
  - Re-baselined (declared `LLR-202.2` / `LLR-6201.1` amendment expanding `⇥ Layout` to `"gantt"`):
    - `tests/test_keymap.py` (`tab.views` includes `"gantt"`).
    - `tests/test_colour_budget_app.py` (`KW["gantt"] = "gantt_presentation"`, 18 view/presentation census pairs, `KEYBAR_BASE` for `gantt` 80-primary `+3` and 118-more `+13`, `AT-201` `gantt` mapping).
    - `tests/test_markup_census.py` (updated existing `TaskboardApp.refresh_view` exemption signature to include `gantt_presentation=self.gantt_presentation`; 0 new exemptions).
    - `tests/palette_fixture.py` & `tests/palette_seat_keybar_base.json` (`⇥  Layout` live in Gantt, help/refusal text naming Gantt `3`, Gantt keybar strings, `?` Keys-band cell `"3": "B"`).

## Evidence summary

| Gate | Command / artifact | Result |
|---|---|---|
| RED baseline (before source edits, on `d144e7c`) | `.dev-flow/2026-12-23-batch-01/inc12A/evidence/e4-red.txt` | **14 failed** (100% RED on base) |
| GREEN `inc12A` suite | `.dev-flow/2026-12-23-batch-01/inc12A/evidence/e4-green.txt` | **14 passed in 5.39s** |
| Targeted mutant battery (`M01..M12`) | `.dev-flow/2026-12-23-batch-01/inc12A/evidence/e4-mutants.md` | **12/12 killed, 0 survived** (`M04` initially survived on first-project coincidence; `test_tc_8005` strengthened to place an earlier unstaged project first, then killed) |
| 9 law guards + privacy sweep | `.dev-flow/2026-12-23-batch-01/inc12A/evidence/e5-law-guards.txt` | **111 passed in 134.60s** (`test_keymap`, `test_colour_budget_app`, `test_help_keys`, `test_readme`, `test_markup_census`, `test_markup_sites`, `test_hygiene`, `test_english`, `test_prism_laws`, `test_privacy_sweep`) |
| Touched existing suites | `test_stage_gantt_frame`, `test_stage_gantt_keys`, `test_stage_gantt_lower`, `test_legend`, `test_tray_model` + re-baselined `test_palette_seat_units` (23/23) + affected `test_palette_seat_app` (32/32) | **0 failed** across all touched suites |
| Traceability check | `trace_check.py --req .dev-flow/2026-12-23-batch-01/inc12A/01-requirements.md --base 588823e --src taskboard` | Verified post-commit (`0 gap(s)`) |
| Privacy & hygiene sweep | Case-insensitive grep over staged diff + `test_privacy_sweep.py` | **0 leaks** |

## Requirement coverage matrix

| Req ID | Verified by | Negative control / mutant | Status |
|---|---|---|---|
| `HLR-6201` / `LLR-6201.1` | `TC-8001`, `AT-6201`, `test_keymap`, `test_palette_seat_units` | `M01-LLR-6201.1-tabviews` (KILLED) | PASS |
| `LLR-6201.2` | `TC-8002`, `AT-6201`, `test_readme` | `README.md` `Tab` row check | PASS |
| `HLR-6202` / `LLR-6202.1` | `TC-8003`, `AT-6202` | `M02-LLR-6202.1-cycle`, `M12-LLR-6204.1-refresh-pass` (KILLED) | PASS |
| `LLR-6202.2` | `TC-8004`, `AT-6202`, `test_hygiene` | `M03-LLR-6202.2-stageless` (KILLED) | PASS |
| `LLR-6202.3` | `TC-8005`, `AT-6202` | `M04-LLR-6202.3-handoff-task`, `M05-LLR-6202.3-clear-focus` (KILLED) | PASS |
| `HLR-6203` / `LLR-6203.1` | `TC-8006`, `AT-6203` | `M06-LLR-6203.1-dispatch` (KILLED) | PASS |
| `LLR-6203.2` | `TC-8007`, `AT-6203`, `test_stage_gantt_frame` | `M07-LLR-6203.2-stage-cue`, `M08-LLR-6203.2-stage-fit` (KILLED) | PASS |
| `LLR-6203.3` | `TC-8008`, `AT-6203` | `M09-LLR-6203.3-tasks-cue`, `M10-LLR-6203.3-tasks-fit` (KILLED) | PASS |
| `HLR-6204` / `LLR-6204.1` | `TC-8009`, `AT-6204`, `test_colour_budget_app` | `M11-LLR-6204.1-scope-guard` (KILLED) | PASS |
| `LLR-6204.2` | `TC-8010`, `AT-6204` | Multi-board `#` tag lens toggle test | PASS |
