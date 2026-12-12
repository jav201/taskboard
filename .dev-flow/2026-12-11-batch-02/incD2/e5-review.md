# E5 review — incD2, send to an existing task (batch 2026-12-11-batch-02)

Code + security lens, one pass, at the increment's GREEN commit `f993f0f` (branch
`e5-incD2-review`, worktree clean; no file under `taskboard/` or `tests/` was changed, nothing was
staged or committed; no git write of any kind). The change read is
`git diff 6a93506 HEAD -- taskboard/ tests/`: `app.py` 185 lines, `inbox.py` 515, `suggest.py` 171,
`tests/test_capture_append.py` (new, 1327 lines), `tests/test_capture_append_app.py` (new, 411),
`tests/test_capture_view.py` 153, `tests/test_inbox_store.py` 16, `tests/test_suggest.py` 8 (8 files,
2623 insertions, 163 deletions). I read
`00-e1-rulings.md`, `00-e3-rulings.md`, `interfaces.md`, `01-requirements.md`,
`02-test-cases-D2.md`, `e4-deviations.md`, the three G1/G2/G3 graphs and the tests. Every Python run
below had `HOME` at a scratch folder, never the operator's; the examples were recomputed in a scratch
copy (never in place). The machine's clock crossed midnight during the runs, so a raw probe's
separator sometimes reads `Dec 12`; the suites freeze 2026-12-11.

The increment is sound in its main lines. The split `suggest()`/`suggest_all()` is the shipped
project scorer plus a task corpus of its own, and the project scores hold (R2, R3); the id rule is
applied before any lookup or `image_dir` use; the eight-key record still loads and undoes and every
wrong-typed optional key drops a record (R9); the append's images and URLs, the tail, the control
strip, the 50-URL cap with the 51st line kept, the save-then-rollback, the gone/done refusal, the
undo's block cut/URL/image removal/`blocked_before`, and the failure texts all behave as the
requirements word them (R1, R2). Nothing but the board file and `images/<task id>/` is written
by a successful append (R10), and six plausible regressions each turn their named case RED (R11).
Two MAJORs sit in the new collision copy (R-E3-7): the renamed destination name is fed back where the
note's source name belongs, and the copy follows a symlinked task image folder out of `images/`; a
third is the open board's non-atomic `save()` on the failure path the requirement calls safe
(E5-D2-9). Six MINORs: the undo's basename match, one unreproducible example, six over-stated `full`
rows (one finding), the `I-D2-2` `None`/empty mismatch, a hostile title encoding the pad newly
reads, and the id rule's two copies.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-D2-1 | impl | MAJOR | When the task already holds an image under the note's name, `_merge_images` copies it as `api (2).png` and returns that **destination** spelling in `moved`; both append paths then call `_task_fields(note, set(moved), written)`, which compares the note's `img: api.png` against `{"api (2).png"}` and therefore leaves the image line **inside** the appended block, and `_drop_pad_copies(folder, moved, …)` looks for `inbox-images/api (2).png`, so the pad's `api.png` is never removed. The result (run R4): the task's notes name `api.png` (the old bytes, and that file is not in `task.images`) while its `images` hold `.../api (2).png`; the pad keeps an orphan copy; the toast counts one line too many; and after the undo the pad holds both `api.png` and `api (2).png`, the restored note naming the old one. The example's own mirror takes the source names (`note_lines(text, moved_images)`), so the oracle and the code disagree exactly on the R-E3-7 collision case; TC-5751 asserts only the file names and the absent overwrite, not the block, the pad copy or the undo. | `taskboard/inbox.py:1054-1062` (`_merge_images`), `:1315-1320` and `:1364-1370` (the calls), `:341-373` (`_task_fields`; the `normcase` compare at `:362`), `:1017-1027` (`_drop_pad_copies`), `:1653-1694` (`_images_back`/`_renamed`); `.dev-flow/2026-12-11-batch-02/incD2/examples/compute_examples.py:369-396`; `tests/test_capture_append.py:673-711` (TC-5751); run R4 | Have `_merge_images` report the source name beside the destination name; pass the **source** names to `_task_fields` and `_drop_pad_copies` and keep the destination names for `task.images`. Record the pairing in the record (keep `appended.images` the destination names and add, e.g., `appended.sources` the note's names — an amendment to I-D2-1 and G2) so the undo can restore each file under the note's name (`_free_name` when the pad holds it, `_renamed` for the line). Add a threshold on the `existing_folder` append: no `img:` line in the block, `inbox-images/api.png` gone, and after the undo the pad holds `api.png` once. |
| E5-D2-2 | impl | MAJOR | `_merge_images` creates and fills `images/<task id>/` with `mkdir(parents=True, exist_ok=True)` and `copy2(...)` without the shipped link rule. If that folder is a symlink (or a Windows junction) to a place outside `images/`, the copy is written outside the board's `images/`, the task's `images` records the resolved outside path, and the board save persists it (run R5: `written outside images/?: True`, `task.images: [.../outside/api.png]`). `_links_ok` — the shipped SEC-6/LLR-4408.20 check that a link is never written or unlinked through — is consulted only *after* the save, and only to decide whether the pad copy may be unlinked (`:1336`, `:1390`). The dump's `_copy_images` cannot reach this: it creates the folder exclusively, so a taken path is refused; R-E3-7 introduced the merge and neither it nor LLR-5513.3 forbids a link. | `taskboard/inbox.py:1030-1075` (`_merge_images`), `:950-962` (`_links_ok`), `:1336`, `:1390`; `00-e3-rulings.md:61-62` (R-E3-7); `01-requirements.md:288-299` (LLR-5513.3); `graph-proto-D2-G2.cw.md:58`; run R5 | In both append paths, require `_links_ok(folder, board, task_id)` (and `not islink`/`not isjunction` on the task's image folder) **before** `_merge_images`, refusing with the image-moved (or gone) notice; add the sentence to R-E3-7 and LLR-5513.3 and to G2's `append_note` node; add a threshold with a symlinked task image folder (a POSIX symlink plus the faked junction seam of R-E1-2). |
| E5-D2-3 | impl | MINOR | `_drop_appended` removes image entries from the task by **basename** (`Path(i).name not in names`). A pre-existing entry in another folder with the same basename is removed too, contrary to LLR-5514.2's "the image names and the URLs that filing added, and nothing else". Reproduced (run R6): a task holding `/somewhere/else/api.png` plus the append's `images/t-p/api.png` leaves `images: []` after the undo. Needs a hand-edited or migrated `images` list, hence MINOR. | `taskboard/inbox.py:1496-1505` (`_drop_appended`); `01-requirements.md:399-408` (LLR-5514.2); run R6 | Remove by the exact path the filing added (`board.image_dir(entry["task"]) / name`) or record the full paths in `appended`; keep the basename match only as a fallback. Add a threshold with a same-named entry elsewhere. |
| E5-D2-4 | impl | MINOR | LLR-5513.7's `single_counts` arm names "the note of `single_counts`" and quotes a toast for `Reindexado`, but that note (`Revisar el DNS` + a URL-only line) scores no hit at all on the fixture (`suggest_all` → `[]`, run R7), so `alt+d` would open the name field, not append. The example's toast is written by hand (`toast("Reindexado", …)`), and TC-5755 substitutes a different note (`Reindexado` + one URL) and documents the substitution. The singular wording itself is implemented and asserted. | `examples/examples.json` `single_counts`; `compute_examples.py:974-985`; `tests/test_capture_append.py:804-811`; `01-requirements.md:322-335`; `02-test-cases-D2.md:102`; run R7 | Make `single_counts.note` a note that hits `Reindexado` (its title plus the URL), or write the synthesized note into the requirement and the row. Keep the toast. |
| E5-D2-5 | impl | MINOR | Six rows are `full` while the named test does not assert the named example: **LLR-5514.7/1** cites `undo_images.renames`, but TC-5767 asserts only that the pad/board files exist, never the returned mapping (nor `missing_name_renames` `{}`); **LLR-5514.6/2** cites `notices.nothing_to_undo` for the `../x.png` arm, but the test only asserts `Inbox._entry(...) is None` and drives `alt+u` for the `kind: 7` arm alone; **LLR-5515.1/1, /2, /5, /7** cite `notices.gone`, `other_board.done_notice` and `hostile_id.refused_notice`, but TC-5764 asserts only `out.ok is False` and `out.notice is None` (the app words it) and AT-5514 asserts the generic `notices.gone`. `hostile_id.refused_notice` is asserted by no test (`grep -rn refused_notice tests/` finds none) and is unreachable through the app, since the corpus filters the id so no hit can name it. The behaviour is covered in part elsewhere; the marks are not. | `02-test-cases-D2.md:102`, `:133`, `:136`, `:142-149`; `tests/test_capture_append.py:1174-1176`, `:1205-1233`, `:1261-1301`; `tests/test_capture_append_app.py:313-340`; `examples/examples.json` `undo_images`, `hostile_id`, `other_board` | Assert the missing facts (the `renames` mapping, the second malformed arm through `alt+u`, the refused wording from a crafted hit) or mark those rows `partial` and say in 02 that the gone text is asserted by AT-5514 only; if the invalid-id wording is unobservable, drop that arm from LLR-5515.1's threshold or test `_append`'s wording directly. |
| E5-D2-6 | design-gap | MINOR | I-D2-2 pins "a project option has `task_id` `None`"; the code writes `""` for a project document (and `task_title` likewise) and `_key` tests truthiness, so the behaviour is right but the pinned interface and the code disagree. A reader implementing incD3 or incD4 from `interfaces.md` would write `is None`. | `interfaces.md:42-45` (I-D2-2); `taskboard/suggest.py:105-118` (`Doc`), `:195`, `:212-214`; `taskboard/app.py:1742-1755` (`_key`) | Amend I-D2-2 to "empty for a project option" (or have `corpus` write `None` and `_key` test `is not None`); no behaviour change. |
| E5-D2-7 | impl | MINOR | A hostile board task title holding a lone surrogate is kept by `Task.from_dict`/`corpus` and becomes the hit's `task_title`; `hit_text` appends it to the Rich `Text`, and painting that row raises `UnicodeEncodeError: surrogates not allowed` (run R8). The shipped project-name path and the board views have the same exposure, so this predates incD2; the increment newly reads a **task** title into the pad's row. A title with a newline is likewise painted into the one-row rail (`add to: Line one\nLine two …`), without raising. | `taskboard/models.py:1065-1066`; `taskboard/suggest.py:204`, `:214`; `taskboard/app.py:1379-1405` (`hit_text`); run R8 | Strip controls and encode-probe the title where the document is built (`strip_controls` and/or `encode("utf-8", "replace")`), and the project's name at the same seam; add a threshold. |
| E5-D2-8 | design-gap | MINOR | R-E3-6's id rule is written **twice**: `suggest.ID_RE` (a deliberate copy, because the module imports no taskboard module) and `inbox.ID_RE` (the record's rule). The interface's opening rule is "One detector per idea … never a copy"; the two pattern texts are equal today and `re.compile`'s own cache happens to return the same object (run R12), but nothing ties them at the source: tighten `inbox.ID_RE` and the pad offers a task the append refuses with "is no longer open"; loosen it and the append accepts an id the pad never showed. No test compares them. | `interfaces.md:5-6` (the one-detector rule), `:35-36` (R-E3-6); `taskboard/suggest.py:55-57`; `taskboard/inbox.py:58`; run R12 | Name one owner (e.g. `inbox.ID_RE`, imported by `suggest` — it has no taskboard imports, so no cycle) or pin equality in a layer-0 test (`suggest.ID_RE.pattern == inbox.ID_RE.pattern`); say which in I-D2-1/R-E3-6. |
| E5-D2-9 | impl | MAJOR | The open-board append writes with `live.save()` — `Board.save` is `path.write_text(text)` (`models.py:1238-1240`), **not atomic** — after mutating the task in memory. If the write fails part-way (the very `disk full` case LLR-5513.10 and TC-5765 name), the `except OSError` restores the task in memory and says `— nothing filed.`, but the board **file** is left truncated: reproduced with a save that writes half the text then raises (run R13: 721 bytes before, 392 after, in-memory notes restored, notice `Trabajo could not be saved: disk full — nothing filed.`). LLR-5513.10 says the failure leaves "the target as it was" and 02 says "no board file is written"; neither holds for the open board, and the test's /1b arm patches `Board.save` to raise *before* writing, so it cannot see this. `Board.save_atomic` exists (`models.py:1242-1245`) and the other board's path already uses it; the dump's `_dump_open` shares the defect. The undo's open save (`:1522-1527`) has the same shape. | `taskboard/inbox.py:1324-1333` (`_append_open`), `:1518-1527` (`_undo_append_open`); `taskboard/models.py:1238-1245` (`save`/`save_atomic`); `01-requirements.md:352-365` (LLR-5513.10); `tests/test_capture_append.py:952-966` (the /1b arm); `00-e3-rulings.md:66-68` (E3-D2-10, "the board's atomic save"); run R13 | Use `live.save_atomic()` in `_append_open` and `_undo_append_open` (a drop-in: same serialized text, the temp-then-replace keeps the old bytes on failure), and re-point TC-5765/1b's seam to it; amend LLR-5513.10/02's "no board file is written" to name the open board's atomic save, and note the dump's `_dump_open` for the next batch (it cannot be fixed here without exceeding the slice). Add a threshold that makes the write fail after the temp is written and asserts the board file's bytes unchanged. |

## Runs

Run 1 — the increment's own tests (HOME at a scratch folder):

```
$ HOME=/home/javierg/.hermes/cache/scratch/home-e5 /home/javierg/github/taskboard/.venv/bin/python \
      -m pytest tests/test_capture_append.py tests/test_capture_append_app.py -q
......................................                                   [100%]
38 passed in 31.51s
```

Run 2 — the shipped capture / store / suggester suites the increment re-baselines:

```
$ HOME=… … -m pytest tests/test_suggest.py tests/test_inbox_store.py tests/test_capture_view.py -q
........................................................................ [ 21%]
........................................................................ [ 42%]
.......................s................................................ [ 64%]
........................................................................ [ 85%]
.................................................                        [100%]
336 passed, 1 skipped in 254.80s (0:04:14)
```

Run 3 — the examples recomputed in a scratch copy against the committed file (no drift):

```
$ SCR=$(mktemp -d); cp .dev-flow/2026-12-11-batch-02/incD2/examples/compute_examples.py "$SCR/"
$ cd "$SCR" && HOME=… PYTHONPATH=<worktree> /home/javierg/github/taskboard/.venv/bin/python compute_examples.py > run.out
rc=0; stderr: 0 bytes
identical: True
self_check_rows: 4 today: 2026-12-11
```

Run 4 — R-E3-7's collision, append then undo (E5-D2-1):

```
== the task already holds api.png (old bytes); the pad's api.png is the new bytes ==
append ok: True moved: ['api (2).png']
block: '— Dec 12, from capture —\nPipeline\nimg: api.png\nsigue el ingest'
record appended: {'block': '— Dec 12, from capture —\nPipeline\nimg: api.png\nsigue el ingest', 'urls': [], 'images': ['api (2).png']}
pad before undo: ['api.png']
undo: undone note_text: 'Pipeline\nimg: api.png\nsigue el ingest'
pad after undo: ['api (2).png', 'api.png']
task images: []
note names an existing pad file?: True
```

The block keeps the `img:` line the mirror would drop (the image moved), the pad copy is never
removed, and the undo leaves the appended bytes under a second name. The earlier probe (R4a) shows
the same block and the still-present pad copy without the undo:

```
out.images == ['api (2).png'];  task.images basenames == ['api (2).png']
pad api.png still there?: True
```

Run 5 — a task image folder that is a symlink out of `images/` (E5-D2-2):

```
image_dir islink: True
append ok: True notice: None
written outside images/?: True   inside images/?: True   # "inside" is the same symlink
task.images: ['/home/javierg/.hermes/cache/scratch/tmpsqt5mi33/outside/api.png']
```

Run 6 — the undo's basename match (E5-D2-3):

```
images after append: ['/somewhere/else/api.png', '.../board/images/t-p/api.png']
undo state: undone   images after undo: []
```

Run 7 — `single_counts` (E5-D2-4):

```
$ … suggest_all(EX["single_counts"]["note"], corpus_of(two fixture boards))
Revisar el DNS
https://dns.example.com
[]
```

Run 8 — hostile board content (wrong types, a huge list, control characters) and a hostile title
(E5-D2-7). The board was written by hand under a temp root and loaded with `Board.load`:

```
loaded tasks: [('t-ok','str','str'), ('t-p','str','str'), (['not','a','str'],'list','str'),
               ('t-int','str','str'), ('t-ctl','str','str'), ('t-huge','str','str')]
corpus ok; task docs: ['Widget delta', 'Pipeline', 'Ctl[31m title', 'Huge']
hits: [('task', 'Pipeline', 0.2887), ('task', 'Widget delta', 0.25)]
hit_text plain: 'add to: Ctl[31m title · Inbox ▰▰▰'
```

The wrong-typed task (`title: 123`, `project_id: 5`, `phase: 7`, `notes: [...]`, `archived: "yes"`)
loads coerced and is left out only because `bool("yes")` is True (it reads as archived); the list id is
skipped; the 2.4 MB notes is cut at `DOC_CHARS`; the `Ctl` title's control characters are dropped by
the paint. A lone surrogate in a title (the shipped project-name path shares it):

```
nl loaded title: 'Line one\nLine two'
  hit_text plain: 'add to: Line one\nLine two · Inbox ▰▰▰'      painted ok
sur loaded title: 'Bad \ud800 title'
  hit_text plain: 'add to: Bad \ud800 title · Inbox ▰▰▰'
  painting the row RAISED: UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' …: surrogates not allowed
```

Run 9 — R-E3-3's record: the shipped eight-key record still loads and undoes, and every malformed
case drops the record:

```
dump ok: True
dump entry_for keys: ['at','kind','text','task','title','board','project','new_project','images']
old 8-key keys:      ['at','text','task','title','board','project','new_project','images']
_entry(old8): {'at': '…', 'kind': 'dump', 'text': 'A note\nwith a line', 'task': '4d1ed450',
               'title': 'A note', 'board': '…/board.json', 'project': 'p-in',
               'new_project': False, 'images': []}
undo_dump(old 8-key): undone
append record valid: True ['at', 'kind', 'text', 'task', 'title', 'board', 'project',
                           'new_project', 'images', 'urls', 'appended', 'blocked_before']
  kind 7 -> None      image ../x.png -> None       appended.block '' -> None
  block no separator -> None                        urls [dict] -> None
  appended.urls [dict] -> None                      blocked_before 'yes' -> None
  appended.images ../x -> None
```

Run 10 — what a successful append writes (R-E1-8's "one board write"), both paths:

```
== live=True  ok=True
    changed board/board.json (881 bytes)
    added  board/images/t-p/api.png (3 bytes)
    removed inbox-images/api.png
   history: []
== live=False ok=True
    changed board/board.json (881 bytes)
    added  board/images/t-p/api.png (3 bytes)
    removed inbox-images/api.png
   history: []
```

Run 11 — **the tests can fail.** On a scratch copy of the tree (never this worktree), each mutation
is a plausible regression and the named case goes RED; the copy was cleaned of `__pycache__` first:

```
$ … -m pytest tests/test_capture_append.py::test_TC_5751_images_go_to_the_task \
      …::test_TC_5753_at_most_fifty_urls …::test_TC_5762_an_edited_task_refuses \
      …::test_TC_5743_one_list_ties_project_first -q
>       assert names == [EX["existing_folder"]["second"], EX["existing_folder"]["third"]]
E       AssertionError: assert ['api.png'] == ['api (2).png', 'api (3).png']
>       assert len(out.urls) == EX["url_cap"]["added"]
E       AssertionError: assert 51 == 50
>       assert und.state == "changed", und
E       assert 'undone' == 'changed'
FAILED tests/test_capture_append.py::test_TC_5751_images_go_to_the_task - Ass...
FAILED tests/test_capture_append.py::test_TC_5753_at_most_fifty_urls - Assert...
FAILED tests/test_capture_append.py::test_TC_5762_an_edited_task_refuses - As...
FAILED tests/test_capture_append.py::test_TC_5743_one_list_ties_project_first
4 failed in 0.62s

$ … -m pytest …::test_TC_5755_the_toast_text …::test_TC_5748_alt_o_walks_every_hit -q
>           assert fx.notified(app, EX["append"]["toast"]), fx.messages(app)
E           AssertionError: ['… ', 'Added to Pipeline nocturno · Ingest de datos — 4 lines, 0 links · alt+u undo']
>           assert seen[:len(rows)] == [painted(r) for r in rows], seen
E           AssertionError: ['▌  → add to: Arreglar el login · Portal cliente…'] ×4
FAILED tests/test_capture_append.py::test_TC_5755_the_toast_text - AssertionE...
FAILED tests/test_capture_append.py::test_TC_5748_alt_o_walks_every_hit - Ass...
2 failed in 2.61s
```

(The six mutations: A `_merge_name` returns the taken name; B `[:50]` → `[:5000]`; C the undo's
ends-with check removed on both boards; E the kind slot removed from `_order_key`; F `<N>` counted
with the separator; G `_key` keyed by `(board, project)` alone.)

Run 12 — the id rule's two copies (E5-D2-8):

```
$ … python -c "from taskboard import suggest, inbox; …"
suggest.ID_RE: [A-Za-z0-9_-]{1,64} is inbox.ID_RE: True
inbox.ID_RE:   [A-Za-z0-9_-]{1,64}
equal text: True
distinct objects: False
```

The identity is `re`'s compile cache answering the same pattern text; the two source files hold the
same literal independently.

Run 13 — a save that fails part-way on the open board (E5-D2-9). `Board.save` replaced with a
function that writes half the serialized text and then raises (a disk that filled up):

```
ok: False notice: Trabajo could not be saved: disk full — nothing filed.
in-memory notes restored?: True
file unchanged?: False len before: 721 len after: 392
board still parses: True
```

The truncated board still parses, so the loss is silent: the tasks in the second half are gone.

Run 14 — the full suite at `f993f0f` (HOME at a scratch folder). The run started just before
midnight and finished after it; the tail:

```
FAILED tests/test_boards_backlog_round.py::test_TC_2409_the_markers - assert ...
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]
FAILED tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script
FAILED tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck
FAILED tests/test_report_cli.py::test_AT_4101_two_boards_pick_two_writes_b_and_c_for_board_two
FAILED tests/test_report_cli.py::test_AT_4102_a_writes_reports_covering_all_boards
FAILED tests/test_report_cli.py::test_AT_4104_board_flag_does_not_prompt_and_project_scopes
FAILED tests/test_report_cli.py::test_AT_4107_the_old_report_is_not_reachable_and_the_readme_says_so
FAILED tests/test_report_cli.py::test_TC_4101_report_kind_selects_the_files[workspace-expected0]
FAILED tests/test_report_cli.py::test_TC_4101_report_kind_selects_the_files[deck-expected1]
FAILED tests/test_report_cli.py::test_TC_4101_report_kind_selects_the_files[both-expected2]
FAILED tests/test_report_cli.py::test_TC_4106_a_path_with_two_spaces_is_printed_unchanged
FAILED tests/test_report_cli.py::test_TC_4110_stdin_that_misbehaves_never_tracebacks
FAILED tests/test_report_cli.py::test_TC_4112_a_falls_back_when_the_default_board_is_unreadable
FAILED tests/test_report_cli.py::test_TC_4114_a_stdout_that_cannot_spell_the_path_still_prints_it
16 failed, 4740 passed, 39 skipped in 1390.17s (0:23:10)
```

Eleven are `test_report_cli.py`, and every one differs only in the report's date suffix: the test
module computes `TODAY = date.today().isoformat()` **at import** (2026-12-11, before midnight) while
the CLI subprocess it launches reads the real date (2026-12-12, after midnight):

```
E  assert '…/workspace-2026-12-12.html' == '…/workspace-2026-12-11.html'
```

Re-running two of them after midnight, so both sides see 12-12:

```
$ … -m pytest tests/test_report_cli.py::test_AT_4101_… tests/test_report_cli.py::test_TC_4110_… -q
..                                                                       [100%]
2 passed in 1.84s
```

So the suite's real result at this commit is the five the committed evidence calls pre-existing
(TC-2409, `test_marks_manager` ×2, the operator's `core.hooksPath` gate, and AT-4656), and TC-4517 —
the conductor's own error — is green (its correction at `f993f0f` holds).

## `full`/`partial` re-check

- **HLR rows (6):** correct. HLR-5511/1, -5512/1, -5513/1, -5513/2 and -5514/1 are `partial`
  (each AT drives one part of its HLR: AT-5511 no image arm, AT-5512 no standalone form, AT-5516 the
  review list only, AT-5513 no URL arm), and HLR-5515/1 is `full` (AT-5514 drives all three states
  with the notice, the pad and the file's bytes). E3-incD2-9's re-mark stands.
- **LLR rows (99):** the alternatives are present for every LLR, and the N/N counts match the
  thresholds (checked each LLR's row run against its test body). Six rows are over-stated —
  LLR-5514.7/1, LLR-5514.6/2, and LLR-5515.1/1,/2,/5,/7 (E5-D2-5); LLR-5513.7/4's note is not the
  one its example names (E5-D2-4). The rest stand, including the ones E3-incD2-16 re-pointed
  (`append_empty.block`, `append_images.file_exists`, `undo.images_undo_of_append_images`,
  `append.note`) and the 51-URL block (`url_cap.block_keeps_fifty_first_line`, TC-5753 asserts it).
- **AT rows (6):** `full`, correct — each drives the example ids it lists; AT-5516's `Dumped 2 of 2`
  is built from the review's own row count rather than a pinned literal, but the notes/URLs/count
  assertions are exact and the shipped pattern is the same.
- **The integration pass's 44 shipped-capture re-baselines.** I read the diff: each project-purpose
  case swaps only its fixture note (so the project stays the chosen destination) and keeps its exact
  equality assertions; TC-4577 and AT-4405 change their default options and scripted keys to follow
  the mixed list and still assert exact targets, notes and counts (their `e4-deviations.md` account
  matches). I saw no weakened assertion in the rows I read, and the conductor's own count (11 exact
  comparisons removed, 11 added) is what the diff shows; the four strongest-looking changes (TC-4516,
  TC-4517, TC-4577, AT-4405) are exact-string or exact-count checks, and the review row TC-4517 pins
  the painted cut text after the conductor's correction.
- **RED-on-base inventory:** I re-read the tester's committed transcript (36 failed, 2 passed; the
  two base-PASS pins are TC-5757 and AT-5515) rather than re-running it: the base tree would need a
  second checkout, and this seat is forbidden a git write. Nothing in the transcript contradicts the
  tests I read.

## checks not run, and why

- **The five failures the full suite still reports** (TC-2409, `test_marks_manager` ×2,
  `test_precommit_gate` — the operator's `core.hooksPath` — and AT-4656): the committed
  `evidence/full-suite-integrated.txt` also reports them, and none touches the capture pad, but I did
  not independently establish their base status. The 11 `test_report_cli.py` failures the same run
  showed were the midnight crossing (Run 14) and are settled by the re-run.
- **A real Windows junction and a real Windows run.** This host is Linux; R-E1-2 defers the real
  check to the owner's checklist. R5 is the POSIX symlink analogue of the same path; the junction
  branch of `_links_ok` (`os.path.isjunction`) was read, not exercised.
- **A real terminal paint of a hostile title.** R8 drives Rich's own encoder; Textual's headless
  driver in the tests does not encode a row to a terminal, so the crash is shown at the Rich seam,
  not through the pilot. A newline title paints without raising (R8), so it is a layout question,
  not a crash.
- **The app outside pytest, and the real clipboard / home.** Forbidden by the batch's rules and
  unnecessary: every key path in R1/R2 runs through `TaskboardApp.run_test` with `Path.home()` faked
  by `tests/conftest.py`; my probes ran with `HOME` at a scratch folder.
- **A genuine pre-incD2 `inbox.json` written by the old binary.** R9's eight-key record is built
  from `entry_for` and the key popped; the loader does not inspect provenance, but I did not run an
  old store written by a previous release.
- **The examples' project half against the shipped `suggest` for every fixture.** Run 3 recomputes
  the file identically and the script's own `check_project_half` (4 rows) runs inside it; I did not
  re-derive each project score by hand.
- **`trace_check`.** Not run here; the tester's hand-back reports `0 gap(s)` for HLR-551* / LLR-551*.
- **The later increments' built behavior (incD3's blocked append, incD4's recent block).** No code
  exists in those worktrees at this commit; I checked the interfaces they consume (I-D2-1's
  `blocked_before`, the record's two kinds) by reading, not running.

## verdict: 0 BLOCKER, 3 MAJOR, 6 MINOR
