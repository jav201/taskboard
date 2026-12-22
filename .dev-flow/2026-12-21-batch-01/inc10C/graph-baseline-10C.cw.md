# Code-Wire baseline — inc10C (models.py, app.py, modals.py, history.py) at inc10B 141101b

Baseline slice of the nodes inc10C touches on `feat/ux-a-batch10-polish-ci` (`141101b`).
Every measured value comes from `inc10C/examples/examples.json`.

## Nodes

migrate_links
req: LLR-6020.1, LLR-6020.2
in: Board board
out: list[LinkChange]
func: evaluates legacy link migration in board order without mutating `board`; detects cycles via list-based reverse BFS over `into: dict[str, list[str]]` and calls `is_open(board, by_id[x])` per edge; on the 800×400 rotating board takes ~1.07 s CPU locally (~2.05 s on slow Windows CI against D-526's 2.0 s bound)
module: taskboard/models.py
examples: (TC-7701) `rotating` baseline CPU = `migrate_links.stress.rotating.baseline_cpu_s` (1.0691 s)

_fold
req: LLR-6021.3
in: str text
out: str
func: internal NFKD accent-strip + lowercase helper in `models.py`; no public `fold_text` wrapper exists, so `app.py` imports private `keymap._fold as fold_query`
module: taskboard/models.py
examples: (TC-7704) `models` has no public `fold_text`

SeatCommands.search
req: LLR-6021.3
in: str query
out: Hits
func: cleans query via `clean_query(query)` and folds it via private import `from .keymap import _fold as fold_query`
module: taskboard/app.py
examples: (TC-7704) `app.py` line 69 imports private `keymap._fold`

TaskboardApp.check_action
req: LLR-6021.1
in: str action; tuple parameters
out: bool?
func: gates actions by screen stack; checks `action in ("agenda_all", "people_directory", "marks_manager", "added_list", "capture")` with a duplicated inline 5-tuple separate from `PALETTE_SCREEN_KEYS`
module: taskboard/app.py
examples: (TC-7702) inline 5-tuple duplicates `PALETTE_SCREEN_KEYS[1:]`

HelpModal.compose
req: LLR-6021.2
in: (none)
out: ComposeResult
func: computes `self._need` from `legend_entries`, excluding milestone-class lines by matching module-local duplicated literal `HELP_CLASS_SUFFIX = " · a milestone class"` instead of `views.MILESTONE_CLASS_SUFFIX`
module: taskboard/modals.py
examples: (TC-7703) `modals.HELP_CLASS_SUFFIX` duplicates `views.MILESTONE_CLASS_SUFFIX`

note_failure
req: LLR-6022.2
in: str text
out: None
func: assigns `HISTORY_ERROR = text`, `LAST_FAILURE = text`, `FAILURES += 1` inside a dead `try / except Exception: pass` block; module also defines unused `KINDS` constant
module: taskboard/history.py
examples: (TC-7706) `note_failure` AST has 1 dead `ast.Try` node; `history.KINDS` exists unused

## Entities

[Data: PALETTE_SCREEN_KEYS]
in: tuple
desc: 6-tuple in `taskboard/app.py` duplicating `check_action`'s inline 5-tuple

[Data: HELP_CLASS_SUFFIX]
in: str
desc: duplicated `" · a milestone class"` literal in `taskboard/modals.py`

[Data: KINDS]
in: dict
desc: unused `{k: keys + ("at",)}` dict in `taskboard/history.py`

[Interface: keymap._fold]
desc: private accent-stripping + casefold helper imported by `taskboard/app.py`

## Edges

[Interface: keymap._fold] ──▶ SeatCommands.search
[Data: PALETTE_SCREEN_KEYS] ──▶ TaskboardApp.check_action
[Data: HELP_CLASS_SUFFIX] ──▶ HelpModal.compose
_fold ──▶ [Interface: keymap._fold]
