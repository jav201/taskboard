# Commission — batch 2026-12-17-batch-01 (variant A, batch 5: tags across boards, kanban project order)

**Status: DRAFT. Waiting for the owner's verdict on the prototype round. No stories or increments
are approved yet.**

## Sources

- **The owner's ask, verbatim** (capture-pad intake, 2026-12-11):
  > «he hecho boards distintos para separar tareas pero a veces esos boards tienen que ver con ellos
  > mismos... y cuando veo todo o presento es imposible traer información de otros lados... creo
  > que más bien necesito etiquetas para filtrar en las vistas de reporte o de gantt o de kanban...
  > eso y que en kanban no puedo cambiar el orden de los proyectos.»
- **PLAN-A**, the section the owner added on 2026-12-11 (`prototypes/ux_revamp/PLAN-A.md`):
  - tags across boards are a large feature and need their own prototype round;
  - reordering projects in the kanban is small.
- **The owner's go-ahead** (2026-12-12): «Prune unecessary worktrees, continue with the next batch».
- **The prototype round:**
  - page: `prototypes/tags/round.html`;
  - throwaway, untracked, as in earlier rounds;
  - built from the real app on a 3-board fixture with a temp HOME;
  - captures in `prototypes/tags/shots/` (21 frames, 196x62 and 194x29).

## Branch and base

- **Branch:** `feat/ux-a-batch5-tags`.
- **Base:** `bb819cb`, the tip of `feat/ux-a-batch4-pad`.
- **Stacked on batch 4.** Batch 4 is not pushed or merged yet; the owner's push decision on it is
  item 6 of the round form.
  - If batch 4 is merged first, this branch is rebased on `main` before E1.

## What the code holds today (read on `bb819cb`, facts for the design)

- **One board is open and editable.** Other boards are read with `peek_board` and never saved.
  The agenda (`A`), the added list (`N`), the people view and the capture pad's suggester read
  every board this way (`board_lanes`).
- **Kanban project order** is `board.projects` (file order), through `_kanban_groups` and
  `kanban_plan`. No key reorders it.
- **The presentation has its own order:** `Project.present_rank`, moved with `K`/`J` and
  `shift+↑↓` in view 3 (`set_present_order`).
- **Project keys.** Project has no `tags` field. `Project.from_dict` keeps an unknown key in
  `extra`, so a `tags` key already round-trips untouched.
- **Keys:**
  - `#` (`number_sign`) opens the milestone-class directory (`marks_manager`);
  - `K`, `J`, `shift+up`, `shift+down` and `%` are free on the main screen;
  - `F` focuses one project and `/` searches, both in the kanban and the gantt.

## The decisions the round asks for

1. **The form:**
   - A, the lens (recommended): `#` filters the kanban, gantt and presentation across every board.
     Another board's rows are read-only there, and `↵` opens them on their own board.
   - B, the tag as a board in the `B` home, with every row editable and writes going to each
     board's file.
2. **What carries a tag:** projects only (recommended), or projects and tasks.
3. **The filter:** one tag at a time (recommended), or several.
4. **Project order:** one order for the kanban, gantt and lanes, which is the file order
   (recommended), or the kanban only. The presentation keeps `present_rank` either way.
5. **The key:**
   - `#` becomes tags and the milestone classes move to `%` (recommended);
   - or tags go on `*` and `#` is unchanged.
6. **Batch 4 push:** push and merge, push the branch only, or not yet.
7. **Build:** as batch 5, or another round first.

## Next, after the verdict

- Write the stories and the increments for approval (E0), then E1 per dev-flow.
- First cut of the increments, if A is chosen. It is a draft to adjust to the verdict:
  - tags on projects: model, project form, hostile input;
  - kanban project order with `K`/`J`;
  - the lens across boards in the kanban and gantt: `#` picker, board marks, read-only rows,
    `↵` jump;
  - the lens in the presentation and its HTML export.
