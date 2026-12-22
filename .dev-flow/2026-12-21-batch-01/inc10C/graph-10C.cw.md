# Code-Wire prototype — inc10C (models.py, app.py, modals.py, history.py)

Differences from `graph-baseline-10C.cw.md` for inc10C (`US-6005`, `HLR-6020`–`HLR-6024`).
Every measured value is read from `inc10C/examples/examples.json`.

## Nodes

migrate_links
req: LLR-6020.1, LLR-6020.2
in: Board board
out: list[LinkChange]
func: CHANGED: indexes unique tasks (`idx`, precomputed `open_flag`), tracks kept incoming edges as per-node integer bitmasks (`in_mask`, `done_mask`), and runs bitmask reverse-BFS with early exit `if not (wanted_done & ~reach): break`; returns bit-identical `list[LinkChange]` while cutting `rotating` CPU from ~1.07 s to ~0.12 s (< 0.5 s target, comfortably inside D-526's 2.0 s Windows CI bound)
module: taskboard/models.py
examples: (TC-7700) 6 stress boards + 50 seeded random graphs match reference BFS 100%
examples: (TC-7701) `rotating` CPU = `migrate_links.stress.rotating.bitmask_cpu_s` (0.1165 s < 0.5 s)

fold_text
req: LLR-6021.3
in: str text
out: str
func: NEW: public accent-stripping + casefold helper `return _fold(text).casefold()` matching `keymap._fold` across `simplicity.fold_samples`
module: taskboard/models.py
examples: (TC-7704) `fold_text("Straße") == "strasse"`, `fold_text("  Café  ") == "cafe"`

SeatCommands.search
req: LLR-6021.3
in: str query
out: Hits
func: CHANGED: calls public `fold_text(cleaned)` imported from `.models`; private `from .keymap import _fold as fold_query` import removed
module: taskboard/app.py
examples: (TC-7704) `not hasattr(app, "fold_query")`; palette search matches accented and ASCII queries identically

TaskboardApp.check_action
req: LLR-6021.1
in: str action; tuple parameters
out: bool?
func: CHANGED: checks `if action in SCREEN_KEYS:` using the one module constant `SCREEN_KEYS`, from which `PALETTE_SCREEN_KEYS = ("quit",) + SCREEN_KEYS` is derived
module: taskboard/app.py
examples: (TC-7702) `app.PALETTE_SCREEN_KEYS == ("quit",) + app.SCREEN_KEYS`; 0 inline duplicates in `check_action`

HelpModal.compose
req: LLR-6021.2
in: (none)
out: ComposeResult
func: CHANGED: filters milestone-class legend lines from `_need` using `MILESTONE_CLASS_SUFFIX` imported from `.views` (`I-10-3`); duplicated `HELP_CLASS_SUFFIX` removed
module: taskboard/modals.py
examples: (TC-7703) `not hasattr(modals, "HELP_CLASS_SUFFIX")`; `modals.MILESTONE_CLASS_SUFFIX is views.MILESTONE_CLASS_SUFFIX`

note_failure
req: LLR-6022.1, LLR-6022.2
in: str text
out: None
func: CHANGED: assigns `HISTORY_ERROR = text`, `LAST_FAILURE = text`, `FAILURES += 1` directly with zero `try/except` wrapper; unused `KINDS` constant removed from `taskboard/history.py`
module: taskboard/history.py
examples: (TC-7705) `not hasattr(history, "KINDS")`; `len(history.KIND_KEYS) == 14`
examples: (TC-7706) `note_failure` AST has 0 `ast.Try` nodes and updates all 3 globals

## Entities

[Data: SCREEN_KEYS]
in: tuple
desc: NEW: single 5-tuple `("agenda_all", "people_directory", "marks_manager", "added_list", "capture")` in `taskboard/app.py`

[Data: PALETTE_SCREEN_KEYS]
in: tuple
desc: CHANGED: derived as `("quit",) + SCREEN_KEYS` in `taskboard/app.py`

[Data: MILESTONE_CLASS_SUFFIX]
in: str
desc: shared `" · a milestone class"` exported by `taskboard/views.py` (`I-10-3`) and imported by `taskboard/modals.py`

[Data: KIND_KEYS]
in: dict
desc: 14 action-log record schemas in `taskboard/history.py` (unchanged; unused `KINDS` removed)

## Edges

fold_text ──▶ SeatCommands.search
[Data: SCREEN_KEYS] ──▶ [Data: PALETTE_SCREEN_KEYS]
[Data: SCREEN_KEYS] ──▶ TaskboardApp.check_action
[Data: MILESTONE_CLASS_SUFFIX] ──▶ HelpModal.compose
[Data: KIND_KEYS] ──▶ note_failure
