# Code-Wire prototype — incT2 (models.py, app.py, keymap.py, README.md) — kanban project order

Only the differences from `graph-baseline-T2.cw.md` (`dc9f7ed`). Every computed order, notice
text, refusal, undone order, stale restore, propagation, presentation value and key-seat row
quoted below is read from `incT2/examples/examples.json`, produced by
`examples/compute_examples.py`. The slice files are `taskboard/models.py`, `taskboard/app.py`,
`taskboard/keymap.py` and `README.md`; the view seats (`views._kanban_groups`, `kanban_order`,
`gantt_plan`, `_kanban_matrix`, `_kanban_lanes`), `models.present_order`,
`models.set_present_order`, `models.write_atomic`, `Board.save_atomic`,
`TaskboardApp.__init__`, `switch_board`, `_select_first`, `refresh_view` and `app_bindings`
stay unchanged (baseline) and already read `board.projects` or derive from `KEYMAP`.

## Nodes

Board.move_project
req: HLR-5611, HLR-5618, LLR-5611.1, LLR-5611.2, LLR-5611.3, LLR-5618.3
in: Board self; object project_id; int delta
out: bool moved
func: NEW, per I-T2-1: finds the project among `board.projects` by id (missing, non-str, or archived id → `False`, order unchanged, no raise); `delta` must be `-1` or `+1` (any other value → `False`, order unchanged); takes the non-archived projects in file order and swaps the found project's entry in `board.projects` with the nearest preceding (`delta = -1`) or following (`delta = +1`) non-archived entry; returns `True`; archived entries never move and keep their indices; no save here
module: taskboard/models.py
examples: (TC-5941) fixture order `orders.initial`, `project_id` `p-app`, `delta` `-1` → `True`; board.projects equals `orders.app_up` `["p-app","p-portal","p-old","p-ingest","p-infra"]`
examples: (TC-5941) `project_id` `p-ingest`, `delta` `-1` → `True`; order equals `orders.ingest_up_crosses_archived` `["p-portal","p-ingest","p-old","p-app","p-infra"]`, with archived `p-old` still at index `2`
examples: (TC-5942) `project_id` `p-app`, `delta` `1` → `True`; order equals `orders.app_down` `["p-portal","p-ingest","p-old","p-app","p-infra"]`
examples: (TC-5942) `project_id` `p-portal`, `delta` `1` → `True`; order equals `orders.portal_down` `["p-app","p-portal","p-old","p-ingest","p-infra"]`
examples: (TC-5943) `p-app`, delta `-1` → archived places `archived_places.before` `{"p-old": 2}` equal `archived_places.after_app_up` `{"p-old": 2}`; two-archived fixture `archived_pair.before` `["p-1","a-1","p-2","a-2","p-3"]`, `p-3`, delta `-1` → `archived_pair.after` `["p-1","a-1","p-3","a-2","p-2"]` with archived `{"a-1": 1, "a-2": 3}` equal before and after
examples: (TC-5969) each `hostile_ids` input — `project_id` `null`, `7`, `["x"]`, `{"x": 1}`, `"missing"`, `"p-old"` at delta `-1` → `ok` `False`, order `orders.initial` `["p-portal","p-app","p-old","p-ingest","p-infra"]`, `unchanged` `True`, no raise; `hostile_deltas` — `p-app` at delta `0` and `2` → `ok` `False`, order `orders.initial`, `unchanged` `True`

TaskboardApp.action_project_move
req: HLR-5611, HLR-5612, HLR-5613, HLR-5614, HLR-5615, HLR-5616, HLR-5617, HLR-5618, HLR-5619, LLR-5611.1, LLR-5611.2, LLR-5611.3, LLR-5612.1, LLR-5612.2, LLR-5612.3, LLR-5612.4, LLR-5613.1, LLR-5613.2, LLR-5613.3, LLR-5614.1, LLR-5614.2, LLR-5614.3, LLR-5614.4, LLR-5615.1, LLR-5616.1, LLR-5616.2, LLR-5617.5, LLR-5618.1, LLR-5618.2, LLR-5618.4, LLR-5619.1, LLR-5619.2, LLR-5619.3, LLR-5619.4, LLR-5619.5
in: TaskboardApp self; int delta
out: None
func: NEW: not in the kanban → silent no-op; grouped or lanes with `kanban_group` priority/horizon → `messages.group` warning (`markup=False`, title `Order`), nothing written (matrix allowed); resolves the selected task and its project from `self.board` (never the filtered view): no card → `messages.none`; no project or unknown project id → `messages.inbox`; archived project → `messages.archived` (all with `markup=False`, title `Order`); `<project>` = `views.clip(name, 40)`; snapshots the pre-move ids, calls `self.board.move_project(pid, delta)` (False → `messages.top` for delta -1 or `messages.bottom` for delta +1, warning `markup=False`, title `Order`, nothing written); pushes one `{"project_order": <pre-move ids>}` undo entry; saves with `self.board.save_atomic()` and on `OSError` restores the pre-move ids, pops the entry and shows `messages.save_failed` (`markup=False`, title `Order`); calls `refresh_view()`; shows the outcome notice (`messages.outcome_up`/`outcome_down`, title `Order`, `markup=False`); the move leaves `selected_task_id` on the same task when the view draws it (F-3 relocation applies to a selection the view does not draw) and lets refresh_view keep it drawn and scrolled into view; leaves every `present_rank` value untouched (ranked projects keep rank order; unranked projects keep the shipped board-order tie-break and follow a move)
module: taskboard/app.py
examples: (AT-5611) kanban project grouping, selected `t-app-1` in `p-app`, `K` → board.projects `orders.app_up` `["p-app","p-portal","p-old","p-ingest","p-infra"]`, reloaded order `saved.reloaded_order` equals `saved.order`, notice `messages.outcome_up`
examples: (AT-5611) selected `t-app-1`: `shift+up` → `orders.app_up`, `J` → `orders.app_down` `["p-portal","p-ingest","p-old","p-app","p-infra"]`, `shift+down` → `orders.app_down`, notice `messages.outcome_down`; on `t-ingest-1` `K` → `orders.ingest_up_crosses_archived` with `p-old` at index `2`
examples: (AT-5612) selected open card `t-app-1` → project `p-app`; high-band card `t-portal-high` → project `p-portal` (`cards.high_band_card.project`), `J` → `high_band.order_after` `["p-app","p-portal","p-old","p-ingest","p-infra"]`, notice `high_band.message`; done-rail title `t-app-done` → project `p-app`; matrix row and lanes card `t-app-1` → `p-app`; archived task in active project `t-app-archived` → `p-app`
examples: (AT-5612) Inbox card `t-inbox` or ghost-project card `t-ghost` → notice `messages.inbox` `Inbox tasks have no project to move.`, `refusals.inbox.ok` `False` and `unchanged` `True`; no selected task (`selected_task_id` `None`) → notice `messages.none` `No card selected.`, `orders.initial` unchanged
examples: (AT-5612) `/` search query `inicio` active, `search.filtered_projects_before` `["p-app"]`, `K` on `t-app-1` → real order `search.real_order_after` = `orders.app_up`, while `search.filtered_projects_after` stays `["p-app"]`
examples: (AT-5613) selected `t-portal-1` in first project `p-portal`, `K` or `shift+up` → notice `messages.top` `Portal Acme is already first.`, `refusals.top.ok` `False`, `refusals.top.order` = `orders.initial`, `unchanged` `True`, no file/undo/selection/view change
examples: (AT-5613) selected `t-infra-1` in last project `p-infra`, `J` or `shift+down` → notice `messages.bottom` `Infra is already last.`, `refusals.bottom.ok` `False`, `refusals.bottom.order` = `orders.initial`, `unchanged` `True`
examples: (AT-5614) `K` on `t-app-1` then repaint → `propagation.after.kanban_bands` `["App móvil","Portal Acme","Ingest de datos","Infra","Inbox"]`, `propagation.after.gantt_groups` the same, `propagation.after.matrix_rows` `["▐ App móvil","▐ Portal Acme","▐ Ingest de d…","▐ Infra","▐ Inbox"]`, `propagation.after.kanban_lanes` `["▐ APP MÓVIL","▐ PORTAL ACME","▐ INGEST DE DATOS","▐ INFRA","▐ INBOX"]`; `present.ranks_after` equals `present.ranks_before` `{"p-portal": 2, "p-app": 1, "p-old": null, "p-ingest": 3, "p-infra": 0}`, `present.order_after` equals `present.order_before` `["p-infra","p-app","p-portal","p-ingest"]`, `present.board_order_after` = `orders.app_up`; on the unranked fixture `present.unranked_order_before` `["p-portal","p-app","p-ingest","p-infra"]` → `present.unranked_order_after` `["p-app","p-portal","p-ingest","p-infra"]` follows `present.unranked_board_order_after` while `present.unranked_ranks_after` equals `present.unranked_ranks_before` (all `null`)
examples: (AT-5615) `K` on `p-app` pushes one undo entry holding `orders.initial`; `undo.after_first` = `orders.app_up`; then `J` on `p-portal` → `undo.after_second` `["p-app","p-ingest","p-old","p-portal","p-infra"]`; one `u` → `undo.one_undo` = `undo.after_first`, second `u` → `undo.two_undos` = `undo.initial`, notice `messages.undo`
examples: (AT-5616) done-rail title `t-app-done` selected before `p-app` up → `selection.after` = `t-app-done`, `selection.project_after` = `p-app`, `selection.order_after` = `orders.app_up`; open card `t-app-1` stays selected on `K` and after `u`; at 80×24 the folded done-rail selection is relocated by F-3 to `selection.folded_80.selected_after` = `t-portal-high` at row 4 before any move; on the 26-project tall matrix fixture at 80×24 (`selection.tall_80`), after `p-26` up `line_map[t-26]` is row 27 ≥ viewport height 22, `scroll_offset.y` = 7 > 0 and the row lies inside `[7, 29)`
examples: (AT-5617) `K` as `events.Key("K","K")` moves up and `J` as `events.Key("J","J")` moves down; `shift+up` and `shift+down` do the same; in swimlanes, agenda, gantt and focus `K`/`J` change nothing and show no notice
examples: (AT-5618) `write_atomic` spy: `K` and `u` each call it once and the reloaded order equals `saved.reloaded_order` = `saved.order` = `orders.app_up`; with `write_atomic` raising `PermissionError("denied")`, `K` on `p-app` leaves order `orders.initial`, file bytes and stack length unchanged, notice `messages.save_failed` `The project order could not be saved: denied.` with title `Order` and `markup=False`; a failed undo keeps its entry and board at `undo.after_first`; a write error `[b]denied[/b]` gives `literal.save_failed` with `markup=False`
examples: (AT-5618) project named `[b]App[/b]` moved up → notice `literal.outcome` `[b]App[/b] moved up — the kanban and the gantt keep this order; the presentation's ranked projects keep their rank (K J there) · u undo`, `markup=False`; project `[b]Legacy[/b]` archived refusal → `literal.refusal` `[b]Legacy[/b] is archived — an archived project keeps its place.`, `markup=False`; top/bottom refusals match `literal.top`/`literal.bottom`, `markup=False`; long name `literal.long_name` clips to `literal.clipped_name` (40 cells) and its top refusal equals `literal.long_top`, `markup=False`
examples: (AT-5619) grouped or lanes with group `priority` or `horizon` → `group_modes.grouped_priority.allowed`/`grouped_horizon`/`lanes_priority`/`lanes_horizon` all `False`, notice `messages.group` `Project order moves in the project grouping — press g.`, `orders.initial` unchanged
examples: (AT-5619) matrix presentation with group `priority` → `group_modes.matrix_priority.allowed` `True`; `K` on `p-app` → `orders.app_up` and notice `messages.outcome_up`
examples: (AT-5619) focus on project `p-app`, selected `t-app-1`, `K` → `focus.order_after_up` = `orders.app_up` and `focus.message` = `messages.outcome_up`
examples: (AT-5619) `v` on with archived project `p-old` card `t-old-1` selected → notice `archived_shown.archived_refusal` = `messages.archived` `Legacy is archived — an archived project keeps its place.`, `refusals.archived` and `refusals.archived_down` `ok` `False` and `unchanged` `True`, order `orders.initial`
examples: (AT-5619) `v` on with `t-app-1` in active `p-app` selected, `J` → `archived_shown.order_after_down` `["p-portal","p-ingest","p-old","p-app","p-infra"]`, archived positions `archived_shown.archived_positions` `{"p-old": 2}`

TaskboardApp.action_undo
req: HLR-5615, HLR-5618, LLR-5615.1, LLR-5615.2, LLR-5615.3, LLR-5615.4, LLR-5618.1, LLR-5618.2
in: TaskboardApp self
out: None
func: CHANGED: adds a `"project_order"` branch before the single-task fall-through; pops the entry, restores its recorded ids by identity/position (per-id queues of the objects, or an index permutation over the pre-undone list, never a `{p.id: p}` map so duplicate project ids keep every object) as the recorded projects that remain in recorded order followed by any unrecorded project in current order (missing skipped); saves with `self.board.save_atomic()`; on `OSError` restores the pre-undo objects by identity/position, re-appends the entry, shows `messages.save_failed` (title `Order`, `markup=False`) and returns; calls `refresh_view()`; shows `messages.undo` (title `Undo`, `markup=False`); the task, cascade, milestones, migration and templates branches unchanged
module: taskboard/app.py
examples: (AT-5615) stack top `{"project_order": undo.initial}`, `u` → board.projects `undo.one_undo` `["p-app","p-portal","p-old","p-ingest","p-infra"]` with archived `p-old` at index `2`; two such entries, two `u` → `undo.one_undo` then `undo.two_undos` = `orders.initial`
examples: (AT-5615) two-archived fixture: move gives `archived_pair.after` `["p-1","a-1","p-3","a-2","p-2"]`; `u` restores `archived_pair.before` `["p-1","a-1","p-2","a-2","p-3"]` with archived `{"a-1": 1, "a-2": 3}` = `archived_before` = `archived_after`
examples: (AT-5615) stale entry: recorded `undo.stale.recorded` = `orders.initial`; board now `undo.stale.after_change` `["p-app","p-portal","p-old","p-infra","p-new"]` (`p-ingest` deleted, `p-new` appended); `u` → `undo.stale.restored` `["p-portal","p-app","p-old","p-infra","p-new"]`
examples: (AT-5615, TC-5957/E3-T2-12) duplicate-id board `undo.duplicate_ids`: recorded `["p-dup","p-2","p-dup","p-3"]`, `after_change` `["p-dup","p-dup","p-3","p-new"]`; `u` → `restored` `["p-dup","p-dup","p-3","p-new"]` with `restored_names` `["Dup A","Dup B","Three","New"]` (identity/positional restore, not a `{p.id: p}` map)
examples: (AT-5615) `u` on a project-order entry → one notice `messages.undo` `Project order undone — the projects are back as they were.`, title `Undo`, `markup=False`; the single-task notice `Undone — <task> is back as it was.` is absent
examples: (AT-5618) successful undo calls `write_atomic` once and reloads `saved.reloaded_order` = `orders.app_up`; with `write_atomic` raising `PermissionError("denied")`, board stays `undo.after_first` `["p-app","p-portal","p-old","p-ingest","p-infra"]`, the entry stays on the stack, notice `messages.save_failed` `The project order could not be saved: denied.`

TaskboardApp.BOARD_ACTIONS
req: HLR-5617, LLR-5617.1, LLR-5617.2, LLR-5617.3
in: none
out: frozenset[str] actions
func: CHANGED: adds `"project_move"` beside `kanban_sort`, `kanban_group` and `collapse_toggle`; only the four-seat tests read `BOARD_ACTIONS` on this base — no production code consults it and `check_action` does not use it
module: taskboard/app.py
examples: (AT-5617) `keys.up.action` `project_move(-1)` and `keys.down.action` `project_move(1)` → action base name `project_move` is in `BOARD_ACTIONS` for the four-seat tests (modal inertness comes from the non-priority binding, not this set)

KEYMAP
req: HLR-5617, LLR-5617.1, LLR-5617.2, LLR-5617.3, LLR-5617.5, LLR-5617.6
in: none
out: tuple[Key, ...] rows
func: CHANGED: adds after `z` (`collapse_toggle`) and before `F` the two kanban-only rows `Key("K,shift+up","K","project_move(-1)","Proj↑",views=("kanban",),group="kanban")` and `Key("J,shift+down","J","project_move(1)","Proj↓",views=("kanban",),group="kanban")`; both keep `bar=True`; no existing row changes and `PRESENT_KEYS` stays untouched
module: taskboard/keymap.py
examples: (TC-5961) up row → equals `keys.up`: keys `K,shift+up`, show `K`, action `project_move(-1)`, label `Proj↑`, views `["kanban"]`, group `kanban`, bar `True`
examples: (TC-5962) down row → equals `keys.down`: keys `J,shift+down`, show `J`, action `project_move(1)`, label `Proj↓`, views `["kanban"]`, group `kanban`, bar `True`
examples: (TC-5963) `bar_keys("kanban","more")` and `palette_commands("kanban")` hold `K Proj↑` and `J Proj↓`; `bar_keys("swimlanes","more")`, `bar_keys("agenda","more")`, `bar_keys("gantt","more")` and `bar_keys("focus","more")` hold neither; the primary kanban bar omits both; `fit_bar`/`key_bar_plain` outputs equal `keys.bar.widths` at 196, 194, 118 and 80 (`shows_K`/`shows_J` true at 196, 194, 118; at 80 the tail drops with `+22`)
examples: (TC-5965) raw seat keys today = `keys.keys_existing` with neither `K,shift+up` nor `J,shift+down`; after the two rows `K` and `J` alone and `shift+up` and `shift+down` each move
examples: (TC-5966) presentation seat `keys.presentation.up` `{"keys":"shift+up,K","action":"reorder(-1)"}` and `keys.presentation.down` `{"keys":"shift+down,J","action":"reorder(1)"}` unchanged; `K` in view 3 moves the presentation order and leaves `board.projects` `orders.initial`

README.key_table
req: HLR-5617, LLR-5617.4
in: tuple[Key, ...] KEYMAP
out: str table_row
func: CHANGED: documents both kanban project-order bindings in the README key table beside `s g z` with the seat's exact spellings `K,shift+up` and `J,shift+down`, and describes in README §Kanban that `K`/`J` move the selected card's project (kanban and gantt follow; ranked presentation projects keep their rank and unranked follow the board order; `K`/`J` in the presentation); the same increment re-baselines `tests/test_readme.py`'s `spelled` map with `"K,shift+up": "K"` and `"J,shift+down": "J"` (or splits comma spellings in that test)
module: README.md
examples: (TC-5964) raw `KEYMAP` keys `K,shift+up` and `J,shift+down` → the README key table holds both exact backticked spellings and both `tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat` and the re-baselined `tests/test_readme.py::test_TC_120_every_key_the_readme_documents_is_bound` pass

## Entities

[Data: Board.projects]
in: list[Project]
desc: CHANGED: the file-order list; `Board.move_project` swaps non-archived entries in place, `action_project_move` and `action_undo` write it back, and archived entries keep their indices and relative order
sequence:
  move: Board.move_project → TaskboardApp.action_project_move wins → Board.save_atomic
  undo: TaskboardApp.action_undo wins → Board.save_atomic

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: CHANGED: each successful move pushes exactly one `{"project_order": [pre-move project ids]}` entry; a refusal pushes nothing; `action_undo` pops it; a failed save restores the board and the entry; `switch_board` still clears the stack

[Data: TaskboardApp.selected_task_id]
in: str?
desc: read by `action_project_move`; a move and its undo leave it on the same task whenever the view draws that task (a folded done-rail title at 80×24 is first relocated by the shipped `_select_first` F-3 law); `refresh_view` redraws the task and scrolls its row into view (tall matrix fixture `selection.tall_80`: row 27 ≥ viewport 22, scroll top 7)

[I/O: board file]
desc: CHANGED: written atomically on a successful move and on its undo through `save_atomic`; on `OSError` the in-memory order rolls back and the notice reads `messages.save_failed` (`markup=False`, title `Order`); reload gives `saved.reloaded_order` = `saved.order` = `orders.app_up`

[Data: Project.present_rank]
in: int?
desc: unchanged by a move or its undo; `present.ranks_after` equals `present.ranks_before` and ranked `present.order_after` equals `present.order_before`; on the unranked fixture `present.unranked_order_after` follows `present.unranked_board_order_after` while ranks stay null

[Interface: kanban key bar and help map]
desc: the kanban more layer, palette and `?` map list `K Proj↑` and `J Proj↓` only in kanban; other views list neither; the primary kanban bar omits both; `fit_bar`/`key_bar_plain` at 196, 194, 118 and 80 equal `keys.bar.widths` (K/J shown at 196/194/118; at 80 the tail drops with `+22`)
offers: (TC-5965) "K Proj↑" → TaskboardApp.action_project_move
offers: (TC-5965) "J Proj↓" → TaskboardApp.action_project_move

## Edges

[Data: Board.projects] ──▶ Board.move_project
Board.move_project ──▶ [Data: Board.projects]
[Data: Board.projects] ──▶ TaskboardApp.action_project_move
TaskboardApp.action_project_move ──▶ Board.move_project
TaskboardApp.action_project_move ──▶ [Data: Board.projects]
TaskboardApp.action_project_move ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_project_move ──▶ [I/O: board file]
TaskboardApp.action_project_move ──▶ TaskboardApp.refresh_view
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_undo ──▶ [Data: Board.projects]
TaskboardApp.action_undo ──▶ [I/O: board file]
TaskboardApp.action_undo ──▶ TaskboardApp.refresh_view
[Data: TaskboardApp.selected_task_id] ──▶ TaskboardApp.action_project_move
KEYMAP ──▶ [Interface: kanban key bar and help map]
KEYMAP ──▶ README.key_table
[Outside: key K] ──▶ TaskboardApp.action_project_move
when: view_mode is kanban, a task is selected, and the grouping allows the move
[Outside: key shift+up] ──▶ TaskboardApp.action_project_move
when: view_mode is kanban, a task is selected, and the grouping allows the move
[Outside: key J] ──▶ TaskboardApp.action_project_move
when: view_mode is kanban, a task is selected, and the grouping allows the move
[Outside: key shift+down] ──▶ TaskboardApp.action_project_move
when: view_mode is kanban, a task is selected, and the grouping allows the move

### Requirement coverage
> HLR-5611 → Board.move_project, TaskboardApp.action_project_move
> HLR-5612 → TaskboardApp.action_project_move
> HLR-5613 → TaskboardApp.action_project_move
> HLR-5614 → TaskboardApp.action_project_move
> HLR-5615 → TaskboardApp.action_project_move, TaskboardApp.action_undo
> HLR-5616 → TaskboardApp.action_project_move
> HLR-5617 → TaskboardApp.action_project_move, TaskboardApp.BOARD_ACTIONS, KEYMAP, README.key_table
> HLR-5618 → Board.move_project, TaskboardApp.action_project_move, TaskboardApp.action_undo
> HLR-5619 → TaskboardApp.action_project_move
> LLR-5611.1 → Board.move_project, TaskboardApp.action_project_move
> LLR-5611.2 → Board.move_project, TaskboardApp.action_project_move
> LLR-5611.3 → Board.move_project, TaskboardApp.action_project_move
> LLR-5612.1 → TaskboardApp.action_project_move
> LLR-5612.2 → TaskboardApp.action_project_move
> LLR-5612.3 → TaskboardApp.action_project_move
> LLR-5612.4 → TaskboardApp.action_project_move
> LLR-5613.1 → TaskboardApp.action_project_move
> LLR-5613.2 → TaskboardApp.action_project_move
> LLR-5613.3 → TaskboardApp.action_project_move
> LLR-5614.1 → TaskboardApp.action_project_move
> LLR-5614.2 → TaskboardApp.action_project_move
> LLR-5614.3 → TaskboardApp.action_project_move
> LLR-5614.4 → TaskboardApp.action_project_move
> LLR-5615.1 → TaskboardApp.action_project_move, TaskboardApp.action_undo
> LLR-5615.2 → TaskboardApp.action_undo
> LLR-5615.3 → TaskboardApp.action_undo
> LLR-5615.4 → TaskboardApp.action_undo
> LLR-5616.1 → TaskboardApp.action_project_move
> LLR-5616.2 → TaskboardApp.action_project_move
> LLR-5617.1 → TaskboardApp.BOARD_ACTIONS, KEYMAP
> LLR-5617.2 → TaskboardApp.BOARD_ACTIONS, KEYMAP
> LLR-5617.3 → TaskboardApp.BOARD_ACTIONS, KEYMAP
> LLR-5617.4 → README.key_table
> LLR-5617.5 → KEYMAP, TaskboardApp.action_project_move
> LLR-5617.6 → KEYMAP
> LLR-5618.1 → TaskboardApp.action_project_move, TaskboardApp.action_undo
> LLR-5618.2 → TaskboardApp.action_project_move, TaskboardApp.action_undo
> LLR-5618.3 → Board.move_project
> LLR-5618.4 → TaskboardApp.action_project_move
> LLR-5619.1 → TaskboardApp.action_project_move
> LLR-5619.2 → TaskboardApp.action_project_move
> LLR-5619.3 → TaskboardApp.action_project_move
> LLR-5619.4 → TaskboardApp.action_project_move
> LLR-5619.5 → TaskboardApp.action_project_move
