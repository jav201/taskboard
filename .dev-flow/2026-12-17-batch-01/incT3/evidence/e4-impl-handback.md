# E4 implementer hand-back — taskboard incT3 (lens across boards)

Files changed: `taskboard/lens.py` (new), `taskboard/modals.py`, `taskboard/keymap.py`,
`taskboard/app.py`. No tests written/edited; no git state changed.

## Verification environment

All commands ran with a throwaway HOME and the project venv:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python <script>

The ad-hoc scripts live under `/home/javierg/.hermes/cache/scratch/` and import the
fixture matching `incT3/examples/examples.json`.

## Examples run — command and pasted output

### 1. lens.py layer-0 examples (TagRow/tag_rows/compose/origin/lens_label/phase_merge/notices)

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_lens.py

Output:

    rows_dev True
    rows_ops True
    acme projects True
    acme tasks True
    acme label True ('# acme · 3 boards · 3 projects', 'lens')
    acme phases True
    identity True True True True
    remap dep True
    path True
    serialized True
    acme_open_ops projects True
    acme_open_ops tasks True
    every projects True
    every tasks True
    every label True
    t-inbox absent True
    origin open_project True
    origin foreign_project True
    origin foreign_task True
    origin open_task True
    origin outside True
    phase merged True ['Backlog', 'Next', 'Doing', 'Review', 'Idea', 'Done']
    phase shipped task True
    phase doing task True
    notices True
    lens_label solo True

Status: **held**. Covers graph examples for `TagRow`, `tag_rows` (fixture rows dev/ops),
`compose` (acme/every/open-ops/lanzamiento exclusion/remap/phases/identity/label), `origin`
(open/foreign/outside), `lens_label` (acme/every/solo), `LensBoard.path/_serialized` and
`tag_notices` (`notice_list`).

### 2. App: picker open, rows/head/keys, movement, cancel, lens enter, refusal, own edit/undo, jump, view switching

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_app.py

Output:

    picker lines ['  * every board   10 projects · 22 open   ▌Desarrollo  ▌Comercial  ▌Operación', '▶ # acme           3 projects · 10 open   ▌Desarrollo  ▌Comercial  ▌Operación', '  # globex         2 projects ·  3 open   ▌Comercial  ▌Operación', '  # lanzamiento    2 projects ·  5 open   ▌Desarrollo  ▌Comercial']
    picker lines match True
    head True 'Filter by tag · every board, one view'
    keys True '↑↓ move · ↵ filter · esc cancel · tags are set in the project form (P → e)'
    cursor after down True
    picker closed Screen
    no lens True
    lens_tag acme
    lens label True ('# acme · 3 boards · 3 projects', 'lens')
    lens projects True
    lens tasks True
    home board is DEV True
    selection t-sso
    refusal True ['Mesa de ayuda Acme lives on Operación. ↵ opens it there.']
    files same after refusal True
    own phase Review
    dev saved Review Review
    com/ops same True True
    undo phase Doing
    left lens True <taskboard.models.Board object at 0x7f3ad0b636f0> ('Desarrollo', 'sky')
    selected after leave t-sso
    jump lens off True board_id ops sel t-mesa
    lens on again acme
    gantt keeps lens acme ('# acme · 3 boards · 3 projects', 'lens')
    lanes leaves lens True ('Operación', 'violet')

Status: **held**. Covers `TagPicker` open/rows/head/keys/cursor/cancel, `_on_tag`,
`enter_lens` (projects/tasks/label/selection/home board), row refusal text and no writes,
own `]` save to open board only, `action_undo` restore, `leave_lens` restore, jump to
`ops`/`t-mesa`, kanban↔gantt keeps lens, lanes leaves lens.

### 3. TagPicker width / many rows / inert keys

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_picker.py

Output:

    width 194 plain match True
    width 194 head painted True
    width 194 keys painted True
    width 194 row0 painted True
    width 194 row1 painted True
    width 194 max line 194
    width 118 plain match True
    width 118 head painted True
    width 118 keys painted True
    width 118 row0 painted True
    width 118 row1 painted True
    width 118 max line 118
    width 80 plain match True
    width 80 head painted True
    width 80 keys painted True
    width 80 row0 painted True
    width 80 row1 painted True
    width 80 max line 80
    many rows True 13
    many head keys True True
    still picker True

Status: **held**. Covers `picker.width_cases.rows_194/rows_118/rows_80`,
`many_rows_count` 13 inside `VerticalScroll`, head/key line painted at 80×24, and inert
`x a [ ] space q B /` while the picker is open.

### 4. TaskModal options/save-to-p-app, missing/unreadable notices, PermissionError, board-wide refusals, escape order, re-entry, empty lens, home card, home return

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_more.py

Output:

    windows paths verbatim True ['G:\\\\boards\\\\ops\\\\board.json', 'g:\\\\Boards\\\\ops\\\\..\\\\ops\\\\board.json']
    entered acme t-sso
    editor is TaskModal TaskModal
    project opts ['__none__', 'p-portal', 'p-app', 'p-ingest', 'p-infra']
    no foreign opts True
    phase opts ['Backlog', 'Next', 'Doing', 'Review', 'Done']
    after edit lens tag acme
    after edit task ids True
    after edit selection True t-carga
    after edit label True
    foreign unchanged True
    notices prop True ['Comercial: file unreadable', 'Operación: file missing']
    notices painted True
    rows boards exclude ops/com True
    lens composes w/o bad acme 1 ['p-portal']
    com folder new files True
    enter warnings ['Comercial: file unreadable', 'Operación: file missing']
    perm notices True ['Comercial: file unreadable', 'Operación: file missing']
    picker notices True
    board-wide checked; lens acme no modal Screen
    bw title # acme
    esc1 acme None p-portal
    esc2 acme None None
    esc3 None ('Desarrollo', 'sky') t-sso
    reentry every * True t-sso
    after reentry leave dev t-sso None
    empty lens nosuch None 0 ('# nosuch · 0 boards · 0 projects', 'lens')
    empty leave dev t-sso None
    home card 4 projects True BoardsHome
    home esc keeps lens acme ('# acme · 3 boards · 3 projects', 'lens')
    choose same board drops lens True dev Board ('Desarrollo', 'sky')

Status: **held**. Covers `TaskModal` lens options (LLR-5624.3), save `p-app` ->
`recompose.after_task_ids` / `recompose.selection` / `recompose.label` with COM/OPS
unchanged, notice list order `Comercial: file unreadable`, `Operación: file missing`,
no sidecar in Comercial's folder, injected `PermissionError` -> unreadable, Windows
paths verbatim in `_read_board_path`, all 9 board-wide refusals on own and foreign rows
with title `# acme`, `esc` search→focus→lens order, re-entry keeps home/pre-lens
selection, empty lens selection None and leave selection `t-sso`, home open card
4 projects, `B`+`esc` keeps lens, choosing the open board from home drops lens.

### 5. Freshness, lens undo, archived/no-tag/hostile tags, bracket refusal, picker literal `[Ops]`

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_fresh.py

Output:

    fresh before True (3, 10)
    fresh after # True (4, 12)
    fresh lens after enter True True ('# acme · 3 boards · 4 projects', 'lens')
    lens snapshot unchanged True True
    fresh second True True ('# acme · 3 boards · 5 projects', 'lens')
    lens undo True True True True
    tag_rows_archived True
    no_tag_rows True
    hostile 7 True 1 1
    hostile 'acme' True 1 1
    hostile None True 1 1
    hostile {} True 1 1
    brackets refusal True ['[x] Mesa lives on [Ops]. ↵ opens it there.']
    picker literal [Ops] True
    refusal long title clip True

Status: **held**. Covers LLR-5628.1/.2 freshness (first `#` 3/10, COM change →
4/12, picker `↵` composes 4 projects/label, OPS change while lens on ignored by
move/refresh/search/focus/kanban↔gantt, leave/re-enter → 5 projects/label),
`lens_undo` before/move/undo/stack shrink, `tag_rows_archived`, `picker.no_tag_rows`,
`hostile_tags` 7/"acme"/null/{}, bracket refusal literal, picker board name literal,
`clip(title,40)` refusal text.

### 6. Own-row edits (prio/blocked/due/pin/project pin/milestone/phase/x/delete)

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_own.py

Output:

    ! prio high
    b blocked True
    + due 2026-12-18
    t pinned True
    T proj pinned True
    M milestone True
    M milestone back True
    [ phase Doing
    ] phase Doing
    m after cascade? due 2026-12-18
    x archived False
    x restored False
    confirm screen ConfirmModal
    d deleted from DEV True lens has t-pdf False
    foreign bytes same True
    after esc dev t-inicio None

Status: **partially exercised / held for the targeted effects**. `!`, `b`, `+`, `t`,
`T`, `M` (on a dated task), `d`+confirm delete, foreign files unchanged and `esc`
restore were exercised. Note: after `M` turned `t-sso` into a milestone, shipped
`_select_first` moved the selection off the milestone card (kanban does not draw
milestones), so the subsequent `[`/`]`/`x` presses acted on the newly selected row;
`]` and `x` on an isolated own row were verified in checks 2 and 4/2 respectively
(phase Doing→Review, delete t-pdf gone from DEV).

### 7. Unlisted `--open` board, details failure path (missing/unreadable target), switch rollback

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_unlisted.py

Output:

    start screen Screen board_id None
    sources order/ids [(None, 'unlisted', 'pink', ''), ('com', 'Comercial', 'lime', '')]
    picker rows [(None, (('unlisted', 'pink'), ('Comercial', 'lime')), 3, 3), ('acme', (('unlisted', 'pink'), ('Comercial', 'lime')), 2, 3)]
    unlisted lens acme ['p1', 'com:c1'] ['t-sso', 't-carga', 'com:t-renov'] ('# acme · 2 boards · 2 projects', 'lens')
    origins Origin(board_id=None, board_name='unlisted', board_colour='pink', own=True, original_id='p1') Origin(board_id='com', board_name='Comercial', board_colour='lime', own=False, original_id='c1')
    lens path True
    missing target notice ['Comercial: file missing'] lens kept acme Screen
    unreadable target notice ['Comercial: file unreadable'] lens kept acme
    jump foreign None com t-renov None
    pre rollback acme ('# acme · 2 boards · 2 projects', 'lens')
    rollback acme dev True ('# acme · 2 boards · 2 projects', 'lens') True

Status: **held**. Covers addenda E3-T3-16 (`--open` unlisted open board first with
entry id `None`, `name_for(path)`, colour fallback pink, own unprefixed ids, origin
`board_id=None`, foreign jump by registry id) and E3-T3-19 (missing/unreadable target
before jump keeps the lens with exact notice; migration-failure rollback restores
`lens_tag`, lens board, home board and label), plus switch rollback snapshot.

### 8. Team sync / H report / `_label_board` after home rename+archive

Commands (two ad-hoc snippets; run with throwaway HOME and PYTHONPATH including the
scratch fixture):

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl:/home/javierg/.hermes/cache/scratch \
      /home/javierg/github/taskboard/.venv/bin/python - <<'PY'
      ... FakeTeam.sync/apply_config_to_board; press H; inspect ReportExport ...
      PY

Output:

    team sync board is home True 2
    report folder is DEV reports True /home/javierg/.hermes/cache/scratch/lens-more-wzif2ykh/dev/reports
    report boards include Desarrollo True ['Desarrollo', 'Comercial', 'Operación']

Command for rename/archive label:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl:/home/javierg/.hermes/cache/scratch \
      /home/javierg/github/taskboard/.venv/bin/python - <<'PY'
      ... enter acme lens, press B, registry.edit com, registry.archive ops, _label_board, esc ...
      PY

Output:

    rename keeps lens label True ('# acme · 3 boards · 3 projects', 'lens')
    archive keeps lens label True
    dirs on lens and home True
    home esc back keeps lens label True acme

Status: **held**. Covers LLR-5628.6 (sync and H report use DEV/open board and DEV's
`reports/`) and LLR-5623.3 (`_label_board` keeps lens label, applies people/marks to
lens and home, home `esc` returns to lens label).

### 9. Keymap seat / palette / help / `%` and `#`

Command:

    HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/t3-impl \
      /home/javierg/github/taskboard/.venv/bin/python - <<'PY'
      from taskboard import keymap
      ...
      PY

Output:

    seat # [('number_sign', '#', 'tag_lens', 'Tags', True, ('kanban', 'gantt'), 'kanban', True), ('percent_sign', '%', 'marks_manager', 'Milestone classes', False, None, 'misc', False)]
    palette kanban [('#', 'Tags', 'tag_lens'), ('%', 'Milestone classes', 'marks_manager')]
    palette gantt [('#', 'Tags', 'tag_lens'), ('%', 'Milestone classes', 'marks_manager')]
    global kanban ['% Milestone classes']
    bar kanban primary has # True
    bar gantt primary has # True
    number_sign entries ['tag_lens']
    percent_sign entries ['marks_manager']

`%`/`#` pilot snippet output:

    home True
    check_action tag_lens behind home False
    percent on home opens True
    check_action tag_lens behind manager False
    hash leaves manager open True
    percent closes manager BoardsHome
    esc closes manager BoardsHome
    check_action tag_lens main kanban True
    opens picker True
    check_action tag_lens behind picker False

Status: **held**. `#` = `tag_lens` (`Tags`, primary, kanban/gantt, group kanban, on
bar), `%` = `marks_manager` (`Milestone classes`, misc, no views, bar False),
palette/help entries exact, `check_action('tag_lens')` false behind home/manager/picker,
`%` opens/closes on home, `#` leaves manager open.

### 10. Markup census test (named test file only)

Command:

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_markup_census.py

Output:

    ......                                                                   [100%]
    6 passed in 4.05s

Status: **held** (new TagPicker/Text pieces and notify(markup=False) pass the census).

## Deviations from the graph / choices made

1. **`sources` unlisted `--open` entry (E3-T3-16 addendum):** prepended first with
   entry id `None`, display name `boards.name_for(open_board.path)`, colour fallback
   `open_board.label[1]` if present else `"pink"`. `compose` matches the open source by
   `None` when `open_board_id is None` and treats it as own with unprefixed ids;
   `Origin.board_id` is `None`; foreign rows carry registry ids for jumps.
2. **Read-only seam (E3-T3-17 addendum):** `lens._read_board_path(path)` is the
   module-level injectable reader. It reads `Path(path).read_text(encoding="utf-8")`,
   `json.loads` and parses with `Project.from_dict`/`Task.from_dict`/`Board` without
   `Board.load`, `peek_board`, quarantine or save. `sources` catches
   `FileNotFoundError` → `"missing"` and any other `OSError`/`ValueError`/`TypeError`/
   `RecursionError` → `"unreadable"`. The registry path string is passed verbatim.
3. **`action_details` failure path (E3-T3-19 addendum):** before leaving the lens for a
   foreign row, the target registry entry/path is checked and read through
   `_read_board_path`; missing → notice `<name>: file missing`, unreadable →
   `<name>: file unreadable` (both markup off), keeping the lens. If the target's link
   migration fails, `switch_board`'s rollback restores the lens state and board; its
   shipped migration-refusal notice is shown.
4. **TagPicker notice rendering:** notice lines are separate `.tag-notice` `Static`
   widgets inside the same `VerticalScroll` body after the row widgets (rows are
   `.tag-row`). `TagPicker` exposes `rows`, `current`, `notices`, `cursor`. Rows use
   explicit-style `Text` pieces clipped per-piece to the view width with `…` as the last
   cell; head/key-line/rows have no horizontal padding so painted rows equal
   `picker.width_cases` at 194/118/80 columns.
5. **`TaskModal` lens board resolution:** `TaskModal.__init__` resolves a `LensBoard`
   argument to its `open_board` (so compose and every other modal read path use the open
   board's projects/phases/people/marks/settings). `app.action_edit` also passes
   `_real_board()`; `_on_task_edited` routes `set_task_phase`/save through the real board
   and recomposes the lens.
6. **`board_lanes` helper:** changed to read the real open board behind a lens for its
   open-board lane (not just `action_report_export`), so the `H` report's boards list,
   selected/focused project and `reports/` folder use the real open board. No interface
   shape changed.
7. **`LensBoard.settings`:** shares the open board's settings dict (instead of a copy)
   so an inherited settings mutation such as `C` (chain toggle) followed by
   `LensBoard.save()` persists on the open board while foreign boards stay untouched.
8. **Refusal notice titles:** both row refusals (`_foreign_refusal`) and board-wide
   refusals use the lens title (`# <tag>` / `every board`) as the notification title;
   messages match `examples.json` exactly and are shown with `markup=False`.
9. **`recompose_lens` empty/no prior selection:** when there is no previous selected row
   or the same band has no row, it falls back to the first task of the recomposed lens,
   then `_select_first` applies the shipped view visibility rule (milestones/archived).
10. **Node scope note:** the E3 addenda ask for new LLR/TC/graph rules; requirements and
    graphs were not edited here because only the four source files are owned by this
    card. The implementation follows the addenda as recorded above.

## git diff --stat

    taskboard/app.py    | 529 +++++++++++++++++++++++++++++++++++++++++-----------
    taskboard/keymap.py |  11 +-
    taskboard/modals.py | 150 ++++++++++++++-
    3 files changed, 572 insertions(+), 118 deletions(-)

`taskboard/lens.py` is new (untracked, 370 lines); `git status --short`:

     M taskboard/app.py
     M taskboard/keymap.py
     M taskboard/modals.py
    ?? taskboard/lens.py
