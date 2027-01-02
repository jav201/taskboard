# Commission — Batch 14 (`2027-01-01-batch-14`)

## Operator Request
Continue `taskboard` development on Track 2 — Full Mouse Support (`PLAN-A A12–A14`) immediately after Batch 13 (`7591733`) merged to `main`, opening with an interactive UI/interaction prototype round (`prototypes/mouse_round/mouse-round.html`) and `E0` increment plan for operator ruling before `E1`.

## Stories & Scope
- **US-6401 (`inc14a`, PLAN-A A12):** Pure renderer hit-map geometry and pointer click / double-click / wheel navigation across board views (`kanban`, `gantt`, `stage_gantt`, `swimlanes`, `agenda`, `focus`, `chainmap`, `setup`) with zero `style.meta`, zero `[@click]` in `views.py`, and zero state stored in renderers.
- **US-6402 (`inc14a`, PLAN-A A12):** Clickable `KeyBar` entries built purely from `fit_bar()` / `KEYMAP` cell spans, honoring `check_action` and keeping `render_key_bar` byte-identical.
- **US-6403 (`inc14b`, PLAN-A A13):** Right-click floating context menu on tasks/cards/bars derived from `KEYMAP` (honoring `check_action` and view scope, dismissing on click-outside or `esc`), plus passive non-clobbering hover echo on `StatusLine` with zero `BoardView` repaints.
- **US-6404 (`inc14b`, PLAN-A A13):** Clickable chips on `StatusRow` (`#counter` toggling `y` notices, ` · u undo` running `action_undo`), clickable view header mode chips (`focus`, Gantt `⇥` toggle, Kanban done rail `z`), and clickable day/month navigation in `CalendarModal`.
- **US-6405 (`inc14c`, PLAN-A A14):** Gantt bar drag-and-drop (body shift + optional right-edge due resize per `D6` verdict) using renderer-returned axis geometry, pure `plan_move` live cascade preview (`ends A → B`), single-undo commit via `_apply_cascade`, and `esc` cancellation.
- **US-6406 (`inc14c`, PLAN-A A14):** Kanban card drag-and-drop across phase columns and done rail with target highlight preview, single-undo commit via `set_task_phase` / atomic save, `esc` cancellation, and post-drop outcome preservation (`PLAN-A` #48).

## Hard Architectural Constraints (`PLAN-A §4` & Repository Laws)
- Zero `style.meta` on board spans (`tests/test_span_economy.py`).
- Zero `[@click=...]` or markup-parsed user text in `views.py` (`tests/test_markup_census.py` / S-1).
- Zero geometry or drag state stored in `views.py` (renderers populate caller-owned geometry dicts; `app.py` owns hit-maps and drag state).
- Zero `BoardView` repaints on pointer hover (`tests/test_perf_floor.py::test_TC_5141`).
- `BoardView.auto_links = False` and `BoardView.ALLOW_SELECT = False` preserved; `PlanView` never arms drags.
- Max 4 source files per increment (`inc14a`: 3, `inc14b`: 4, `inc14c`: 2).
- Interactive prototype round (`prototypes/mouse_round/mouse-round.html`, decisions `D1–D6`) approved by operator (`2027-01-01`: `"go with recommendations."` → `D1=A, D2=A, D3=A, D4=A, D5=A, D6=A` and `E0` increment list `inc14a`, `inc14b`, `inc14c` approved).
