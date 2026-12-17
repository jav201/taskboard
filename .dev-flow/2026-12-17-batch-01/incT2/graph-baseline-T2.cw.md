# Code-Wire baseline — incT2 — kanban project order as the code stands at `dc9f7ed`

The code incT2 touches and the reusable seats it builds on: the board's project list and its
atomic save, the session undo stack and the kanban actions, the key seat and its derived bar,
and the view ordering seats that already read `board.projects`. `Board.move_project` and
`TaskboardApp.action_project_move` do not exist yet on this base. TODAY Thursday 2026-12-17.

## Nodes

write_atomic
req: LLR-5618.1
in: Path path; str text
out: None
func: writes `text` to a temporary file beside the resolved path and replaces the target atomically; refuses a read-only target and removes the temporary file on failure
module: taskboard/models.py
examples: (AT-5618) a board write through write_atomic → the file holds either the previous bytes or the complete new text, never a truncated half

Board.__init__
req: to trace
in: Board self; list[Project] projects; list[Task] tasks; Path path; dict? settings = None; list[str]? phases = None
out: None
func: sets `projects` (the file-order list), `tasks`, `path`, `settings`, the phases and the app-set label, people and marks directories; no project-order move method today
module: taskboard/models.py
examples: (AT-5611) fixture board with 5 projects → `board.projects` in `orders.initial` order with `p-old` archived

Board.save
req: LLR-5618.1
in: Board self
out: None
func: writes `_serialized()` straight to `self.path` with `write_text`, not atomically
module: taskboard/models.py
examples: (TC-5967) a save through `Board.save()` → `write_atomic` is not called

Board.save_atomic
req: LLR-5618.1
in: Board self
out: None
func: saves through `write_atomic(self.path, self._serialized())`, so the file on disk holds the old bytes or the complete new board
module: taskboard/models.py
examples: (AT-5618) after `p-app` up and `save_atomic` → the reloaded order equals `saved.order` = `saved.reloaded_order` = `orders.app_up`

Board.project_by_id
req: LLR-5612.1, LLR-5618.3
in: Board self; str? pid
out: Project? project
func: the first project whose `id` equals `pid`, or `None` when `pid` is `None` or no project holds it; equality only, no type guard
module: taskboard/models.py
examples: (AT-5612) pid `p-app` → project `App móvil`; pid `p-ghost` → `None`

Board.task_by_id
req: LLR-5612.1
in: Board self; str? tid
out: Task? task
func: the first task whose `id` equals `tid`, or `None` when `tid` is `None` or no task holds it
module: taskboard/models.py
examples: (AT-5612) tid `t-app-done` → task whose project is `p-app`

Board.visible_projects
req: LLR-5611.3, LLR-5614.3
in: Board self; bool show_archived
out: list[Project] projects
func: `board.projects` filtered to the non-archived projects, or all projects when `show_archived`; the file order is kept
module: taskboard/models.py
examples: (AT-5611) fixture `show_archived` False → `fixture.non_archived` `["p-portal","p-app","p-ingest","p-infra"]`; True → all 5 including `p-old`

Board.add_project
req: LLR-5615.3
in: Board self; Project project
out: None
func: appends `project` to `self.projects` and calls `self.save()`
module: taskboard/models.py
examples: (AT-5615) after a move, deleting `p-ingest` and appending `p-new` through the app → `p-new` sits at the end of `undo.stale.after_change`

present_order
req: LLR-5614.4, LLR-5617.6
in: Board board
out: list[Project] projects
func: visible projects with a `present_rank` first by ascending rank, then the remaining visible projects, board order breaking ties; the presentation's own order
module: taskboard/models.py
examples: (AT-5614) fixture with ranks → `present.order_before` = `["p-infra","p-app","p-portal","p-ingest"]`; after `p-app` up, `present.order_after` equals `present.order_before` while `present.board_order_after` = `orders.app_up`; on the unranked fixture (all `present_rank` null) `present.unranked_order_before` `["p-portal","p-app","p-ingest","p-infra"]` → `present.unranked_order_after` `["p-app","p-portal","p-ingest","p-infra"]` follows the moved board order

set_present_order
req: LLR-5614.4, LLR-5617.6
in: Board board; list[str] ids
out: None
func: assigns `present_rank = i` to `board.project_by_id(ids[i])` for each id; in memory only, the caller saves
module: taskboard/models.py
examples: (AT-5617) presentation `K` reorder → `present_rank` values change and are saved, while `board.projects` stays as it was

TaskboardApp.__init__
req: to trace
in: TaskboardApp self; str? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: loads the board and registry, sets `view_mode` `"swimlanes"`, `kanban_presentation` `"grouped"`, `kanban_group` `"project"`, `_undo_stack` `[]`, `selected_task_id` `None`, `show_archived` `False` and the other session state; no project-order action today
module: taskboard/app.py
examples: (AT-5615) a fresh app on the fixture → `_undo_stack` `[]`, `selected_task_id` `None`, view `swimlanes`

TaskboardApp.selected_task
req: LLR-5612.1
in: TaskboardApp self
out: Task? task
func: `self.board.task_by_id(self.selected_task_id)`, the selected card's task or `None`
module: taskboard/app.py
examples: (AT-5612) `selected_task_id` `t-app-done` → task whose project is `p-app`

TaskboardApp._view_board
req: LLR-5612.4
in: TaskboardApp self
out: Board board
func: the real board, or a shallow `filtered_board` copy when `search_query` is active in kanban or gantt; `self.board` remains the open board
module: taskboard/app.py
examples: (AT-5612) search query `inicio` → `_view_board().projects` is `search.filtered_projects_before` `["p-app"]`, while `self.board.projects` stays `orders.initial`

TaskboardApp.action_kanban_sort
req: to trace
in: TaskboardApp self
out: None
func: `s` — cycles `kanban_sort` project→priority→due→recent→unblock in the kanban only, then `refresh_view()`; no-op in every other view
module: taskboard/app.py
examples: (AT-5614) kanban sort `project` → pressing `s` gives `priority` and repaints

TaskboardApp.action_kanban_group
req: LLR-5619.1, LLR-5619.2
in: TaskboardApp self
out: None
func: `g` — cycles `kanban_group` project→priority→horizon in the kanban only, then `refresh_view()`; no-op in every other view
module: taskboard/app.py
examples: (AT-5619) kanban group `project` → pressing `g` gives `priority`; pressing `g` again gives `horizon`

TaskboardApp.action_undo
req: HLR-5615, LLR-5615.1, LLR-5615.2, LLR-5615.3, LLR-5615.4, LLR-5618.1, LLR-5618.2
in: TaskboardApp self
out: None
func: CURRENT: pops the newest `_undo_stack` entry; branches `milestones`, `migration`, `cascade`, `templates`, else restores the single task snapshot, saves and notifies; no `project_order` branch today
module: taskboard/app.py
examples: (AT-5615) an empty `_undo_stack` → notice `Nothing to undo.`
examples: (AT-5615) a task snapshot entry → the same task is restored and the notice reads `Undone — <task> is back as it was.`

TaskboardApp.refresh_view
req: HLR-5614, HLR-5616, LLR-5614.1, LLR-5614.2, LLR-5614.3, LLR-5616.2
in: TaskboardApp self
out: None
func: validates focus, calls `_select_first()`, tracks the gantt group, renders the current view through `render_view` over `self.board` into `_line_map`, updates BoardView, then `_scroll_selected_into_view()` and heals the chainmap selection
module: taskboard/app.py
examples: (AT-5614) after `p-app` up and a repaint → kanban bands `propagation.after.kanban_bands`, gantt groups `propagation.after.gantt_groups`, matrix rows `propagation.after.matrix_rows`, lanes `propagation.after.kanban_lanes`
examples: (AT-5616) selected `t-app-1` at 118×30 after a move → `line_map` names a drawn row and the viewport scroll window contains it

TaskboardApp._select_first
req: LLR-5616.1
in: TaskboardApp self
out: None
func: keeps `selected_task_id` on a currently visible task for the current view (focus and gantt rules), else picks a fallback; never clears a still-valid selected id
module: taskboard/app.py
examples: (AT-5616) selected `t-app-done` after `p-app` up → `selected_task_id` stays `t-app-done`

TaskboardApp._scroll_selected_into_view
req: LLR-5616.2
in: TaskboardApp self
out: None
func: reads `_line_map[selected_task_id]` and scrolls `#viewport` only when the row lies above or below the visible height; no-op when unmapped
module: taskboard/app.py
examples: (AT-5616) selected row below the viewport (tall matrix fixture `selection.tall_80` at 80×24: row 27 ≥ viewport height 22) → the viewport scrolls to `scroll_offset.y` = 7 so the row lies inside `[7, 29)`

TaskboardApp.switch_board
req: to trace
in: TaskboardApp self; str bid
out: None
func: opens another board in place and resets per-board session state, including `selected_task_id = None` and `_undo_stack = []`
module: taskboard/app.py
examples: (AT-5615) switch to another board → `_undo_stack` is empty, any project-order entry is gone

TaskboardApp.action_toggle_presentation
req: LLR-5619.2
in: TaskboardApp self
out: None
func: `tab` — in kanban cycles `kanban_presentation` grouped→matrix→lanes (other views cycle their own modes), then `refresh_view()`
module: taskboard/app.py
examples: (AT-5619) kanban grouped with `g` priority → `tab` gives matrix presentation

KEYMAP
req: HLR-5617, LLR-5617.1, LLR-5617.2, LLR-5617.3, LLR-5617.5
in: none
out: tuple[Key, ...] rows
func: CURRENT: the one key seat; has `s`/`g`/`z` kanban rows and `F`/`escape`/`/`/`tab`, and no `K,shift+up` or `J,shift+down` rows today; `K` and `J` are free on the main screen
module: taskboard/keymap.py
examples: (AT-5617) raw `KEYMAP` keys today → `keys.keys_existing` list; `"K,shift+up"` and `"J,shift+down"` are absent

PRESENT_KEYS
req: LLR-5617.6
in: none
out: tuple[PresentKey, ...] rows
func: the presentation's own key seat: `shift+up,K` → `reorder(-1)` and `shift+down,J` → `reorder(1)`; unchanged
module: taskboard/keymap.py
examples: (AT-5617) presentation rows → `keys.presentation.up` = `{"keys":"shift+up,K","action":"reorder(-1)"}`, `keys.presentation.down` = `{"keys":"shift+down,J","action":"reorder(1)"}`

app_bindings
req: LLR-5617.1, LLR-5617.2, LLR-5617.5
in: none
out: list[Binding] bindings
func: generates the app's `BINDINGS` from `KEYMAP`, one `Binding(k.keys, k.action, k.label, priority=k.priority)` per row
module: taskboard/keymap.py
examples: (AT-5617) the current `KEYMAP` → `app_bindings()` has one binding per row and no `K`/`J` main-screen project-move binding yet

bar_keys
req: LLR-5617.3
in: str view; str layer = "more"
out: list[Key] keys
func: live keys for `view` and `layer`, universal first, with `bar=False` globals excluded; derived from `KEYMAP`
module: taskboard/keymap.py
examples: (AT-5617) `bar_keys("kanban", "more")` today → the kanban-only rows `s g z F esc /` and the universal keys, no `K Proj↑` or `J Proj↓`

palette_commands
req: LLR-5617.3
in: str view
out: list[tuple[str, str, str]] commands
func: `(show, label, action)` for every key live in `view` in the more layer, universal first; feeds the palette and the `?` map
module: taskboard/keymap.py
examples: (AT-5617) `palette_commands("kanban")` today → the live kanban commands, no `K Proj↑` or `J Proj↓` yet

_kanban_groups
req: LLR-5614.1, LLR-5614.3
in: Board board; list[Task] tasks; bool show_archived
out: list[tuple[str, str, list[Task]]] groups
func: one `(name, color, tasks)` group per visible project that owns any of `tasks`, in `board.visible_projects(show_archived)` order, with Inbox last
module: taskboard/views.py
examples: (AT-5614) fixture before a move → kanban bands `propagation.before.kanban_bands`; after `p-app` up → `propagation.after.kanban_bands`

kanban_order
req: LLR-5614.1, LLR-5614.3, LLR-5619.1
in: Board board; list[Task] tasks; bool show_archived; str group = "project"; str sort = "project"; bool collapsed = False; str? focus = None; date? today = None; bool band = False
out: list[tuple[str, str, list[Task]]] groups
func: the one kanban ordering seat: project grouping delegates to `_kanban_groups`; priority/horizon group by priority/urgency; band, focus and collapse filters; pure
module: taskboard/views.py
examples: (AT-5614) fixture `group="project"` → bands read `board.projects` order; after `p-app` up gives `propagation.after.kanban_bands`

lanes_of
req: LLR-5614.3
in: Board board; bool show_archived; date today
out: list[LaneFacts] lanes
func: every visible project as a lane then Inbox, ranked by resting, closed and `lane_pressure`; board order breaks equal-pressure ties only (not changed by incT2)
module: taskboard/views.py
examples: (AT-5614) fixture Lanes view → pressure-ranked lanes; equal-pressure projects keep `board.projects` order

gantt_plan
req: LLR-5614.2
in: Board board; bool show_archived; str? selected_id; date today; int body_rows; str? focus = None; str? previous = None; str? pinned = None; bool done_rows = False
out: list[GanttGroup] groups
func: the one gantt plan seat: loops `board.visible_projects(show_archived)` for the project groups then Inbox, folds open rows by urgency; reads `board.projects` order
module: taskboard/views.py
examples: (AT-5614) fixture before a move → gantt groups `propagation.before.gantt_groups`; after `p-app` up → `propagation.after.gantt_groups`

filtered_board
req: LLR-5612.4
in: Board board; str query; bool show_archived
out: Board proxy
func: shallow copy of the board whose tasks match `query` and whose projects are kept only when a matching task names them; does not reorder the real board
module: taskboard/views.py
examples: (AT-5612) fixture query `inicio` → filtered projects `search.filtered_projects_before` `["p-app"]`; after `p-app` up `search.filtered_projects_after` stays `["p-app"]`

_kanban_matrix
req: LLR-5614.3
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map
out: list[str] lines
func: matrix presentation: one row per `board.visible_projects(show_archived)` project in that order plus Inbox, phase cells drawn as blocks
module: taskboard/views.py
examples: (AT-5614) fixture with `p-app` up → painted matrix rows `propagation.after.matrix_rows` `["▐ App móvil","▐ Portal Acme","▐ Ingest de d…","▐ Infra","▐ Inbox"]` at 118×30 (Inbox appended; long name clipped)

_kanban_lanes
req: LLR-5614.3
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map; str sort = "project"; str group = "project"; bool collapsed = False; str? focus = None
out: list[str] lines
func: lanes presentation: lanes come from `kanban_order` (project lanes in `board.projects` order when `group="project"`), one lane per active group × phase
module: taskboard/views.py
examples: (AT-5614) fixture with `p-app` up → painted lanes `propagation.after.kanban_lanes` `["▐ APP MÓVIL","▐ PORTAL ACME","▐ INGEST DE DATOS","▐ INFRA","▐ INBOX"]` at 118×30 (lane labels upper-cased; Inbox lane present)

## Entities

[Data: Board.projects]
in: list[Project]
desc: the ordered list of Project entries, the board file order; archived projects included with their archived flag; read by every view ordering seat and as the presentation tie-break; no move method today

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: session LIFO of pre-mutation entries (task snapshots, milestones, migration, cascade, templates); cleared on board switch; no project-order entry kind today

[Data: TaskboardApp.selected_task_id]
in: str?
desc: the id of the selected task; read by `selected_task` and the view renderers; kept valid by `_select_first` and scrolled into view by `refresh_view`

[I/O: board file]
desc: the JSON file behind the board, written by `Board.save` directly or `Board.save_atomic` through `write_atomic`

## Edges

[Data: Board.projects] ──▶ Board.project_by_id
[Data: Board.projects] ──▶ Board.visible_projects
[Data: Board.projects] ──▶ present_order
Board.save_atomic ──▶ write_atomic
TaskboardApp.refresh_view ──▶ TaskboardApp._select_first
TaskboardApp.refresh_view ──▶ TaskboardApp._scroll_selected_into_view
TaskboardApp.selected_task ──▶ Board.task_by_id
_kanban_groups ──▶ Board.visible_projects
kanban_order ──▶ _kanban_groups
_kanban_lanes ──▶ kanban_order
_kanban_matrix ──▶ Board.visible_projects
gantt_plan ──▶ Board.visible_projects
filtered_board ──▶ Board.visible_tasks
present_order ──▶ Board.visible_projects
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_undo ──▶ TaskboardApp.refresh_view
TaskboardApp.switch_board ──▶ [Data: TaskboardApp._undo_stack]
KEYMAP ──▶ app_bindings
KEYMAP ──▶ bar_keys
KEYMAP ──▶ palette_commands
[Data: TaskboardApp.selected_task_id] ──▶ TaskboardApp._scroll_selected_into_view
