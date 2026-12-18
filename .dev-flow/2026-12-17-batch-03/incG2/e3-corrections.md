# E3 corrections — incG2 (batch 2026-12-17-batch-03)

Applied under `00-e3-rulings.md` (R-E3-1 blanket; R-E3-2 the `Task.stage` field; R-E3-3 the one
`stage_sel` seam) to the review `e3-review.md`. Examples regenerated with
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-03/incG2/examples/compute_examples.py`;
every pre-existing `examples.json` value is unchanged except `plans.task_fields.extra.stage`
(removed by E3-G2-1).

## Findings

- **E3-G2-1 (BLOCKER)** → the `t:` task is built with the `Task.stage` field (`stage=`), never
  `extra["stage"]`; `extra` holds `people` only when any. Scope bullet, HLR-5717 NC, LLR-5717.4
  (statement, threshold 4/4 with `models.task_stage(project, task)` before save and after reload,
  NC); AT-5717; slice row 15; graph `TaskboardApp._commit_entry`, `strip.echo_entry` (TC-6367).
  Examples: `plans.task_fields` (`stage`, `extra`), new `plans.task_stage.{before_save,after_reload,plan_stage}`;
  fixture `TASKS` now carry a `stage` field read by the `task_stage_of(project, task)` mirror.
- **E3-G2-2 (BLOCKER)** → per R-E3-3 incG2 reads incG3's `TaskboardApp.stage_sel` (no board id)
  and defines no `selected_entry_id`/`selected_stage_id`. Scope (In/Not in), Definitions
  *Selection*/*Target*, new LLR-5717.8 (TC-6380), AT preamble, AT-5716, AT-5717, slice row 13.
  Graph: `TaskboardApp._entry_selection` rewritten; nodes `TaskboardApp.__init__` and
  `TaskboardApp.switch_board` removed; entities `selected_entry_id`/`selected_stage_id` replaced
  by `[Data: TaskboardApp.stage_sel]`; edges updated. Examples: new `selection.*` (a `stage_sel`
  naming another board's project or a stale id falls through), `targets.foreign_entry`.
- **E3-G2-3 (MAJOR)** → `models.task_stage(project, task)` everywhere: Definitions, Not-in,
  LLR-5717.1 (threshold count 13/13), LLR-5717.2 (threshold 6/6 adding `targets.task_no_stage`,
  `targets.task_ghost_stage`, `targets.foreign_entry`), slice row 7 and the reads paragraph;
  graph `entries.entry_target` (+ edge to `[Interface: I-G1-1 task_stage]`). Fixture tasks on the
  board with a project (`t-sso`, `t-nostage`, `t-ghost`).
- **E3-G2-4 (MAJOR)** → commit order and save ownership pinned: build the `Task` first, set the
  entry's `task_id`, append the entry, then ONE save (`Board.add_task`'s own save for a task,
  `board.save()` otherwise); undo removes a task through `Board.delete_task` (its save is the one
  save). The history birth line left by a failed `add_task` save is explicitly accepted, as the
  shipped add strip's rollback leaves it (`app.py:5672-5684`). LLR-5719.1 (threshold 5/5 with a
  save-count spy, NC), LLR-5719.3, LLR-5719.4 (threshold 3/3 incl. the history line); slice rows
  15–16; graph `TaskboardApp._commit_entry`, `TaskboardApp.action_undo` (TC-6372 example).
- **E3-G2-5 (MAJOR)** → new LLR-5717.6 (TC-6377): a stored `entries` value that is not a list or
  holds more than `entries_max` items is replaced by `[entry]` on commit (reviewer's fix); a list
  within the cap keeps its unreadable items. New LLR-5717.7 (TC-6378): a list already at
  `entries_max` is refused with the new `messages.entries_full` — added because appending the
  1,001st item to a readable 1,000-item list would make the whole log unreadable (a case the
  reviewer's fix does not cover). Undo skips a record whose stored value is no longer a list
  (LLR-5719.3). AT-5717; graph `strip.echo_entry`, `TaskboardApp._commit_entry`. Examples: new
  `commit_hostile.{not_a_list,non_dict_items,non_dict_items_stored_len,over_max,at_max_echo}`,
  `messages.entries_full`.
- **E3-G2-6 (MAJOR)** → refusal precedence pinned once in Definitions *Echo*: target → cue →
  parse error → kind refusal → full log → ok. LLR-5713.3 (cue once a target resolves; no-target
  first; threshold 9/9), LLR-5714.4 (statement), LLR-5716.3 (threshold 5/5: `None` on a
  one-project board, `e3`, `e5`, and `None` on the two-project board giving `no_target`);
  AT-5713, AT-5716; graph `strip.echo_entry`. Examples: new `echo.empty_no_target`,
  `echo.empty_single_cue`, `echo.resolve_none_multi`, `echo.resolve_no_roadblock_e3`,
  `echo.resolve_no_roadblock_e5`, `echo.resolve_no_roadblock_none_single`.
- **E3-G2-7 (MAJOR)** → `Roadblock.opened`/`last_note` are ISO strings and `next` an ISO string
  or `None`: `interfaces.md` I-G2-1 bullets amended (plus an Amendments line); LLR-5712.1
  (statement, threshold 4/4 with `open_roadblocks_types`, NC); AT-5712; slice row 3; graph
  `entries.open_roadblocks`. Examples: new `open_roadblocks_types`.
- **E3-G2-8 (MAJOR)** → incG2-side ghost-stage policy (incG1 unchanged): a selected entry whose
  stage names no stage of its project targets its project with no stage; a follow-up or `r:` on
  it (an open roadblock) is accepted on the roadblock's own stored stage id with no
  stays-blocked/back-on-track clause; every other line is refused with `messages.no_target`; the
  undo confirmation falls back to `Undone — the entry left the log.` /
  `Undone — the task and its entry left the log.`; `stage_blocked` is false for a deleted stage.
  New LLR-5716.4 (TC-6379); LLR-5712.3 (threshold 7/7), LLR-5719.3; Definitions *Project stages*
  and *Target*; AT-5712, AT-5716, AT-5719; slice rows 4, 7, 8, 16; graph `entries.entry_target`,
  `entries.stage_blocked` (+ edge to `[Interface: I-G1-1 project_stages]`), `strip.echo_entry`,
  `TaskboardApp.action_undo`. Examples: new `ghost.*`, `undo.stage_gone`,
  `undo.task_stage_gone`; follow-up/resolved plans now take the roadblock's own `stage`
  (same values for every existing key).
- **E3-G2-9 (MINOR, applied with E3-G2-8)** → the `stage_blocked` mirror checks membership in the
  project's stages; LLR-5712.3 threshold gains `ghost.stage_blocked_s3`; graph node text.
- **E3-G2-13 (MINOR, requirement text)** → LLR-5719.3: undo deletes the `entries` key when the
  list becomes empty; threshold "commit + undo on an entry-less project restores the bytes";
  graph `TaskboardApp.action_undo`.
- **E3-G2-18 (MINOR, requirement text)** → LLR-5713.3 count corrected and narrow-width cases added:
  `hint.plain_80` (`key_line` drops labels from the right rather than cutting with `…`, so the
  statement now says the hint fits itself) and `echo_cut.cut_80`; Definitions *Echo*; AT-5713.
- **E3-G2-19 (MINOR, requirement text)** → counts: LLR-5711.3 10/10 (+ `hostile_read.non_project_len`),
  LLR-5717.1 13/13, LLR-5719.2 10/10.
- **E3-G2-20 (MINOR, requirement text)** → §9: the README row for `E` is mandatory and the incS3
  `bindings` and key-bar primary/more snapshots in `tests/test_status_line.py` are re-baselined.
- E3-G2-10, E3-G2-11, E3-G2-12, E3-G2-14, E3-G2-15, E3-G2-16, E3-G2-17, E3-G2-21 → Addenda below.

## Addenda for E4

- **E3-G2-10:** define "latest follow-up carrying `next`" as latest `at` (ties by stored order),
  fix the mirror's stored-order loop and add an out-of-order follow-up threshold to LLR-5712.1.
- **E3-G2-11:** state that `parse_entry`/`echo_entry` read `board.people` (handle →
  `people.Person`), add `[Data: Board.people]` and its edges; layer-0 tests set `board.people`.
- **E3-G2-12:** compute `echo.roadblock_default_with_holiday` through the mirror's `echo_entry`
  with `models.project_calendar(board, project_id)` instead of the f-string assembly.
- **E3-G2-14 (owned by incG3 under R-E3-3):** incG3 must reset `stage_sel` on `switch_board`
  (keep/restore it on a failed switch) and when the stage gantt is not drawn; otherwise incG2's
  `_entry_selection` may read a stale `stage_sel` that still names something on the open board.
- **E3-G2-15:** graph `strip.WhenStrip.action_close` names `app._on_entry_cancelled` (no node);
  make it call `_close_when_strip` directly (as its edge says) or add the node.
- **E3-G2-16:** decide `E` in the `setup` view (refuse, or open with the resolved target) and add
  it to LLR-5713.2's guard/threshold and AT-5713.
- **E3-G2-17:** per-kind token grammar: `t: ... next <day>` and `r: ... @owner` currently consume
  tokens the plan drops; keep them in the text, refuse them, or carry them into the plan.
- **E3-G2-21:** pin the import direction (`strip.py` imports `entries` at top; `entries.py`
  imports `strip.clean_line` lazily inside `parse_entry`) in the slice/graph.
- **Cross-increment:** incG4's mirror declares `opened: date`, `last_note: date`,
  `next: str | None` (`incG4/examples/compute_examples.py:88-96`) and incG3 may mirror the same;
  both must follow the amended I-G2-1 (ISO strings). incG3/incG4 draw open roadblocks that may
  carry a deleted (ghost) stage id (LLR-5716.4).
- **Id collision (pre-existing, not from E3):** incG1's TC-6341..6347 (TC-6301..6347) collide with
  incG2's TC-6341..6347 (TC-6341..6368); the conductor should renumber one side at the batch canon.

## Final lint and counts

```
not read=0 nodes=26 entities=5 edges=25   (graph-baseline-G2.cw.md)
not read=0 nodes=26 entities=5 edges=44   (graph-proto-G2.cw.md)
```

8 HLR, 37 LLR (was 33: + LLR-5716.4, LLR-5717.6, LLR-5717.7, LLR-5717.8), 8 AT, 37 TC
(TC-6341..6368, 6372..6380); 45 requirements (was 41). Coverage section lists all 45 ids.
