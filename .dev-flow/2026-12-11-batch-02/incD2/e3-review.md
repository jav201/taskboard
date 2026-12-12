# E3 review — incD2, send to an existing task (batch 2026-12-11-batch-02)

Design + security lens, one pass, no files changed (never `taskboard/`, `tests/`, the requirements or
the graphs; no git). Code-free: no incD2 code exists on this copy, so every signature and example
check is against the base code the graphs reuse (`inbox._copy_images`, `Inbox._entry`,
`_task_fields`, `entry_for`, `suggest.corpus`/`suggest`, `hit_text`, `action_undo`,
`ReviewList.action_dump`) and against the recomputed examples. The shared interfaces were checked
against this increment and against the later increments' stories that use them (incD3's `blocked`
append, incD4's recent block and underline). TODAY is Friday 2026-12-11.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-incD2-1 | design-gap | BLOCKER | The new task documents and the append trust a board task's `id` without the `ID_RE` rule. A hostile board can carry any `Task.id`: two equal-scored tasks whose ids are `123` and `"t-g2"` make the new sort key raise `TypeError '<' not supported between instances of 'str' and 'int'` (the capture rail dies); an id `../../escaped` makes `append_note`'s image copy write outside `images/<task id>/` (run R3), after which the append's own store record holds an id `Inbox._entry` rejects, so the undo is lost. `Task.from_dict` never validates the id (`models.py:1035`), and `suggest` promises "never raises". | `taskboard/models.py:1035`; `taskboard/suggest.py:187-227`; graph-proto-D2-G1.cw.md:27-36; graph-proto-D2-G1.cw.md:42-46; taskboard/inbox.py:780-811 (`_copy_images`), :1104 (`image_dir`); run R3 | In `corpus`, include a task only when its id is a string matching `ID_RE` (or coerce a non-string to `str` and use that consistently; a task the rule cannot name is not suggested). In `append_note`, require the target id to match `ID_RE` before any lookup or `image_dir` use; refuse otherwise with the gone-target notice. Add a threshold with a hostile board id. |
| E3-incD2-2 | design-gap | MAJOR | The G2 prototype omits the changed `entry_for`, but its `DUMPED` ten-key tuple and `_shape` write require it. The unchanged `entry_for` still returns the eight shipped keys, so the first dump's `write_pad(record=…)` raises `KeyError: 'kind'` in `_shape` (run R2). The requirement's §6 row 11 says `entry_for` is changed; the graph's node list does not. | graph-proto-D2-G2.cw.md:7-14 (`DUMPED`), :26-32 (`_shape`); 01-requirements.md:468 (slice row 11); taskboard/inbox.py:348-360 (`entry_for`), :551-562 (`_shape`); run R2 | Add a changed `entry_for` node to G2: `kind` `"dump"`, `block` `""`, `urls` `[]`, in the ten-key order. Add one threshold that a dump's store write keeps the ten keys (TC-4583's successor). |
| E3-incD2-3 | design-gap | MAJOR | The graph's strict ten-key `_entry` drops every shipped eight-key dump record and the shared `tests/capture_fixture.entry` helper. The store may hold seven days of pre-upgrade dumps; after the increment `alt+u` can no longer undo them, and `_shape`/`_entry` disagree with the pinned I-D2-1, which says "a dump's record has no `kind`, read as `\"dump\"`". The 02 file's re-baseline list names only `test_suggest.py` counts and `hit_text`'s paint, not `tests/test_inbox_store.py:773-793` (TC-4583's eight keys), `:79-82`/`tests/capture_fixture.py:268-272` (`fx.entry`), or `:915-930` (TC-4590's entries). | interfaces.md:25-27 (I-D2-1); graph-proto-D2-G2.cw.md:16-24 (`Inbox._entry`); taskboard/inbox.py:60-69, :406-434; tests/capture_fixture.py:268-272; tests/test_inbox_store.py:79-82, :773-793, :915-930; 02-test-cases-D2.md:210-223; run R2 | Pin one shape. Either keep I-D2-1's optional `kind` (absent reads `"dump"`, `block`/`urls` absent read empty) and accept the shipped eight-key records, or declare the migration and name the re-baselines (`fx.entry`, TC-4583, TC-4590) in the slice and 02. Add a threshold for an old eight-key dump record. |
| E3-incD2-4 | design-gap | MAJOR | `append_note(target, task_id, note, folder)` cannot produce the gone-target notice `<task title> is no longer open — nothing filed.` (LLR-5515.1). When the task is deleted, `task_by_id` returns None (run R7), so the store-side append has no title; `AppendOutcome` has no title field either. The graph says `append_note` refuses with the titled notice, but its signature carries only the id. | interfaces.md:21-22 (I-D2-1); graph-proto-D2-G2.cw.md:42-57; 01-requirements.md:290-305, :373-382; taskboard/models.py:1294-1297; run R7 | Add `task_title` to `append_note` (and I-D2-1), or produce the gone notice in `_append` from the hit's `doc.task_title`; the store-side call still needs the title for the archived/missing read paths. Add a threshold for a deleted target (the test already builds it). |
| E3-incD2-5 | design-gap | MAJOR | Appending images to a task that already has an `images/<task id>/` folder fails: the only shipped copy helper, `_copy_images`, calls `dest_dir.mkdir()` with no `exist_ok`, so an existing task image folder raises `FileExistsError` (run R4). A naive merge (`mkdir(exist_ok=True)` + `copy2`) overwrites a same-named existing image (`api.png` → new bytes), and the append record's `images` stores only names, so `undo_append` cannot tell the old entry from the new one and can remove the wrong image. LLR-5513.3 and `append_images` only cover `images_before: []`. | taskboard/inbox.py:780-811 (`_copy_images`), :1097-1125 (`_images_back`); graph-proto-D2-G2.cw.md:42-57; 01-requirements.md:245-251; examples.json `append_images.images_before`; run R4 | Pin a merge-copy for an existing folder: create it when missing, copy each name under a free name (`_free_name`) when taken, record the new names/paths, and have the undo remove exactly those. Add a threshold with a task that already holds an image, including a name collision. |
| E3-incD2-6 | design-gap | MAJOR | The pinned detector `note_urls` is "Capped at 50" (I-D1-1), but the rail must count up to 100 (`↗ 99+ links`, R-E1-6/LLR-5505.3), incD4 must underline every URL the detector returns, and incD2 must add "at most 50 [URLs] the task does not already have" (LLR-5513.5), which needs the 51st and later to be visible before skipping. The incD2 mirror is uncapped and `url_cap.note_urls` is 51, so the example contradicts the interface. E3-incD1-1 raised this; `interfaces.md` still carries the cap. | interfaces.md:8-14 (I-D1-1); 00-e1-rulings.md:40-49 (R-E1-6), :107-114 (R-E1-17); 01-requirements.md:260-265 (LLR-5513.5); examples.json `url_cap.note_urls`; compute_examples.py:295-303; .dev-flow/2026-12-11-batch-02/incD1/e3-review.md:14 | Drop "Capped at 50" from I-D1-1: it returns every distinct URL in order (the graph's wording). Put the 50 on what a filing/append writes, after skipping URLs the task already holds. |
| E3-incD2-7 | design-gap | MAJOR | G1 says "the project documents keep the shipped rules (R-E1-1: the shipped scorer's numbers do not move)"; that is false. Adding the task documents changes `_idf` (N and df over the whole corpus), so every project hit's score moves: the same note and two-board fixture gives `Portal cliente` 0.774 under the shipped project-only corpus and 0.743 in the mixed corpus (run R1). `check_project_half` only compares the project-only mirror (`include_tasks=False`, the script's own docstring says "with no open task"), so `self_check_rows: 4` does not support the script's conclusion that "the numbers this script prints are the shipped scorer's numbers"; the requirement's header repeats the row-for-row claim without the corpus caveat. The 02 Open gaps names only `corpus.docs` counts; the many existing score assertions (`tests/test_suggest.py:226`, :249, :302-306, :315`) will also change. | graph-proto-D2-G1.cw.md:20; 01-requirements.md:21-24 (header); compute_examples.py:8-10 (docstring), :369-386 (`check_project_half`); taskboard/suggest.py:174-184 (`_idf`); examples.json `task_beats_project.hits[1].score`; tests/test_suggest.py:226, :249, :302-306, :315; 02-test-cases-D2.md:216-223; run R1 | Correct the claim: the project documents' rules do not move, but the corpus-wide idf (and every score) does. Re-baseline the score assertions, or (if the shipped project numbers must be preserved) define the project half's idf separately — but one corpus means the shift is inherent. Name the score re-baselines in the 02 file and in the requirement's self-check note. |
| E3-incD2-8 | design-gap | MAJOR | The append record and `undo_append` cannot carry the `blocked` state that incD3 needs. R-E1-34 says "the undo record stores the `blocked` state the filing set, and the unchanged check compares against it"; incD3's LLR-5525.2 files a waiting note into an existing task through incD2's append and sets `blocked`. I-D2-1's append record has only `appended: {notes, urls, images}`; G2's record has `kind, block, urls, images`; neither has `blocked`, and incD3's slice changes `entry_for`/`DUMPED`/`_unchanged` (the dump path), not `append_entry_for`/`undo_append`. An append that sets `blocked` cannot be undone to the prior state. | interfaces.md:21-31 (I-D2-1); 00-e1-rulings.md:164-165 (R-E1-34); .dev-flow/2026-12-11-batch-02/incD3/01-requirements.md:374-378 (LLR-5525.2), :473-476 (slice units 11-14); graph-proto-D2-G2.cw.md:7-14, :34-40, :59-71 | Add the target's prior `blocked` (or the state the filing set) to the append record and restore it in `undo_append`; update I-D2-1 and incD3's slice. If the ruling means only a created task, say so and remove the append claim from I-D2-1. |
| E3-incD2-9 | design-gap | MAJOR | Two HLR rows are marked `full` where the named acceptance test drives only part of the HLR, the rest living in another AT or at layer 0. HLR-5513/1 names AT-5511: AT-5511 never drives an image append (AT-5513), the failure notices (TC-5765, layer 0) or the review list's `d` (AT-5516). HLR-5514/1 names AT-5513: AT-5513 drives the notes, reopen, changed, image and gone arms, but not the URL removal/the URL left alone (LLR-5514.2, layer 0). They should be `partial`, as HLR-5511/1 and HLR-5512/1 already are. | 02-test-cases-D2.md:33-40 (HLR table); 01-requirements.md:395-431 (AT-5511/AT-5513 bodies), :384-452 (AT list); 02-test-cases-D2.md:169-172, :189-195 (the layer-0 split it states); .dev-flow/2026-12-11-batch-01/incC1/e3-review.md:14; incD1/e3-review.md:19 | Re-mark HLR-5513/1 and HLR-5514/1 `partial`; keep HLR-5515/1 `full` (AT-5514 drives all three states) and the other two `partial`. |
| E3-incD2-10 | design-gap | MAJOR | The append record's `block` is checked only as a string. An entry with `kind: "append"` and `block: ""` passes, and `undo_append`'s "notes end with block" test is vacuously true (`"…".endswith("") is True`, run R5), so the undo removes the recorded `urls` and `images` from the task with no appended block to remove. A corrupt or hostile store can therefore strip links/images from a task. LLR-5514.6 only names a wrong type and a bad image name; an empty/non-separator block is a third malformed case. | graph-proto-D2-G2.cw.md:16-24 (`block` a string), :59-71 (`undo_append`); 01-requirements.md:348-352 (LLR-5514.6); run R5 | In `_entry`, when `kind` is `"append"`, require `block` non-empty and its first line to be the `— <Mon D>, from capture —` separator; otherwise reject the entry. Make `undo_append` refuse an empty block. Add a threshold (`"block": ""` → `Nothing to undo.`, the board byte-identical). |
| E3-incD2-11 | design-gap | MAJOR | The open-board append's failure rollback is unspecified. On the other board the dump's `_dump_other` shape rolls back; on the open board `_dump_open` removes the task on an `add_task` `OSError` (`inbox.py:900-909`). An append must instead restore the task's `notes`, `urls` and `images` and remove the images it copied when `live.save()` raises; G2 only says "one board write on the shipped shapes" and G3 says nothing about a rollback. If it does not, the in-memory board keeps the append while the pad keeps the note and the store has no record; a later save persists an append that cannot be undone. LLR-5513.10 and TC-5765 only exercise `Casa`'s `save_atomic` (the other board). | graph-proto-D2-G2.cw.md:42-57; graph-proto-D2-G3.cw.md:34-43; 01-requirements.md:297-305 (LLR-5513.10); taskboard/inbox.py:900-909 (`_dump_open` rollback), :967-972 (`_dump_other`); 02-test-cases-D2.md:196-199 | Pin the open-board rollback: snapshot `notes`/`urls`/`images`, restore them and remove the copied image files on any save `OSError`, return the refusal; add an open-board save-failure threshold. |
| E3-incD2-12 | design-gap | MAJOR | incD2's "the note's lines" is not incD1's `_task_fields`. After incD1 lands, `_task_fields(text, moved, written)` takes the URLs the filing wrote and removes a URL-only line only when **all** its URLs were written; a line with an unwritten URL stays whole (incD1 LLR-5507.3). incD2 says `_task_fields` is "reused unchanged" and its `note_lines` mirror removes every URL-only line, so the `url_cap` note (51 URL-only lines, 50 written) loses `doc-51` from the block (run R8), even though incD1's rule keeps it; a multi-URL-only line has the same problem, and a leading `img:` line is mis-titled by the mirror. The append and its undo must pass the written URL set. | .dev-flow/2026-12-11-batch-02/incD1/01-requirements.md:472 (slice row 8), LLR-5507.3; incD1/graph-proto-D1-G2.cw.md:34-40 (`_task_fields` third input); 01-requirements.md:65-68 (the note's lines), :260-265 (LLR-5513.5), :470 (slice row 13, "reused unchanged"); compute_examples.py:320-342 (`note_lines`); run R8 | State the incD1 call: `_task_fields(text, set(moved), written_urls)`, where `written_urls` is the URLs the append actually added (skipping those the task already held, at most 50). The block's line removal follows LLR-5507.3; a line with one unwritten URL stays whole, so `url_cap`'s 51st line stays. Fix the mirror and add a threshold for the block/toast of the 51-URL note. |
| E3-incD2-13 | design-gap | MINOR | The separator's clock seam is not pinned. `append_note(target, task_id, note, folder)` has no `now`, yet it writes `— <Mon D>, from capture —`; the AT plan freezes only `app_module.datetime` ("the separator's `<Mon D>` is the only clock an append reads"), and a run shows patching `app_module.datetime` leaves `inbox.datetime` at the real clock (run R6). The store's `_commit`/`last_dump` also prune with `inbox.datetime.now()`, so on a test day other than Dec 11 the record can be pruned in the same run. | interfaces.md:21-22; graph-proto-D2-G2.cw.md:42-57; 02-test-cases-D2.md:203-204; taskboard/inbox.py:588 (`prune_dumped` in `_commit`), :686 (`last_dump`); incD3/01-requirements.md:410-414 (it freezes both modules); run R6 | Add `now` to `append_note` (or have it read `inbox.datetime` and freeze `inbox.datetime` in the tests); freeze the store's prune clock too. Pin the seam in I-D2-1 and the 02 clock note. |
| E3-incD2-14 | design-gap | MINOR | The append strips the task's pre-existing trailing newlines (`task_notes.rstrip("\n")` before adding the separator), but the record keeps only the block, so `undo_append` cannot restore them; LLR-5514.1's "leaving them as they were before" fails on a task whose notes end in `\n` (or are whitespace-only). The example's task has no trailing newline, so no threshold catches it. | compute_examples.py:350-353 (`appended`), :642-650 (`undo`); graph-proto-D2-G2.cw.md:42-57; 01-requirements.md:317-323 (LLR-5514.1) | Pin whether the append strips the tail. If it does, store the stripped tail (or the original notes) in the record and restore it; add a threshold with `notes="text\n"` and with whitespace-only notes. |
| E3-incD2-15 | impl | MINOR | LLR-5513.9's threshold and its test row name different scenarios. The requirement says the note `Arreglar el login del portal…`, chosen project `Portal cliente` at 0.743, the board seven→eight tasks, and the toast `Dumped → Portal cliente · Trabajo`; the test row cites `huerta.rows[0]` (`  → Huerta · Casa ▰▰▰`, 0.7173) and AT-5515 uses `Regar los tomates` with six→seven tasks and `Dumped → Huerta · Casa`. The implementer cannot satisfy both. | 01-requirements.md:290-296 (LLR-5513.9); 02-test-cases-D2.md:91 (the row); 01-requirements.md:438-446 (AT-5515); examples.json `huerta.rows[0]`, `task_beats_project.hits[1].row`; run R9 | Make the requirement's threshold use the Huerta/Casa note the AT and test row use, or add the Arreglar/Portal case as its own TC and point the row at it. |
| E3-incD2-16 | impl | MINOR | Several LLR rows cite an example that does not evidence the alternative they mark `full`: LLR-5513.1/2 cites `append.block` for "a task whose notes are empty gets the block alone"; LLR-5513.3/3 cites `append_images.lines` for "that file exists"; LLR-5514.2/2-3 cite `append_images.images_before` for the after-undo state; LLR-5514.3/2 cites `append.block` for "as a note of its own". The tests may still assert the facts, but the table's example ids do not carry them. | 02-test-cases-D2.md:71-72, :75-77, :101-103, :104-105; examples.json `append`, `append_images`, `undo`, `skip_existing` (no empty-notes block, no after-undo URL/image list, no note-as-own-note fact); 02-test-cases-D2.md:205-208 | Re-point the rows to the facts the thresholds assert, or add the missing examples (an empty-notes task, the image file's existence, `urls_after_undo`/`images_after_undo` for `append_urls`/`append_images`, and the restored note as a pad part). |
| E3-incD2-17 | design-gap | MINOR | G3's `_append(self, part, hit, quiet)` has no `rebuild` parameter, but `dump_part` has `rebuild=True` and `ReviewList.action_dump` calls it with `rebuild=False` expecting one corpus rebuild after the batch. If `_append` always rebuilds, the review list rebuilds once per checked row, contrary to G3's own `ReviewList` node ("one corpus rebuild") and the shipped batch behavior. | graph-proto-D2-G3.cw.md:25-32 (`dump_part`), :34-43 (`_append`), :56-62 (`ReviewList`); taskboard/app.py:2263-2282 (`ReviewList.action_dump`); 01-requirements.md:306-313 (LLR-5513.11) | Add `rebuild` to `_append` and forward `dump_part`'s argument; keep the review list's single rebuild. |
| E3-incD2-18 | design-gap | MINOR | The toast's `<N>` is ambiguous. G3 says "`<N>` the block's lines"; the block includes the separator, so a literal count of `append.block` gives 4, while every example and LLR-5513.7 expects 3 (`1 line` for `single_counts`). The examples' `append.lines` is `len(note_lines)` (the separator excluded). | graph-proto-D2-G3.cw.md:34-43; 01-requirements.md:271-283 (LLR-5513.7); examples.json `append.block` (4), `append.toast` (3), `append.lines` (3); run R9 | Pin `<N>` = the block's lines minus the separator (the note's lines), as the examples do; say so in G3 and the requirement. |
| E3-incD2-19 | design-gap | MINOR | A standalone target's `<project>` is not pinned in the append toast/record. `<project>` is defined as the project's name or `no project` for a standalone task; `hit_text` substitutes, but `append_note`'s `project_name` for a target with `project_id=None` is empty, and G2's outcome has only `project_name`; the toast would read `Added to … ·  — …` and the record's `project` would be empty, so incD4's recent row shows a blank project. | 01-requirements.md:71-73 (the `<project>` definition), :79-82 (toast); graph-proto-D2-G2.cw.md:42-46 (`AppendOutcome`); graph-proto-D2-G3.cw.md:34-43; incD4/01-requirements.md:76-79 (the recent row's project text) | Have `append_note` (or `_append`) use `no project` for a target with no project, and store a usable project text in the record; add a standalone append threshold. |
| E3-incD2-20 | design-gap | MINOR | `AppendOutcome` carries `missing` (the images that were not found), but G3's `_append` never shows the shipped `N image(s) not found: …` notice the dump shows. The note's image line stays in the block (it was not moved) and the task's `images` lacks it; without the notice the loss is silent. | graph-proto-D2-G2.cw.md:42-46 (`missing`); graph-proto-D2-G3.cw.md:34-43 (no missing notice); taskboard/app.py:1999-2001 (the dump's notice); 01-requirements.md:245-251 | Show the dump's missing-image notice from `_append`, and add a threshold with a missing pad image (the dump's behavior is the model). |
| E3-incD2-21 | design-gap | MINOR | The append's other failure notices are unpinned: the other-board `_dump_other` returns a bare `str(exc)` from its outer `except OSError` and has `changed while dumping — nothing dumped.`; the append's design says "the dump's texts with `— nothing filed.`" but names only save/image/unreadable. The app's `action_undo` `failed` branch shows `<board> could not be changed: … — nothing undone.`, while LLR-5514.6 expects `Nothing to undo.` for a malformed append record; G3's `action_undo` node lists only changed/gone/undone. | taskboard/inbox.py:937-939, :963-966, :974-975; taskboard/app.py:2155-2158, :2178-2181; graph-proto-D2-G3.cw.md:45-54; 01-requirements.md:297-305, :348-352; 00-e1-rulings.md:153-154 (R-E1-29) | Pin the append's `changed while filing`, outer-OSError and `failed` notices (the dump's family with `— nothing filed.`, and `Nothing to undo.` for a malformed record) and add one threshold for the changed-while-filing and one for the malformed-record `failed` branch. |
| E3-incD2-22 | design-gap | MINOR | A task whose `project_id` names no project is dropped from the task documents by the compute mirror (`if p is None and t.project_id: continue`), although LLR-5511.1 says every open task on every readable board. A hostile or stale board can hide such a task from the rail; no example or threshold covers it. | compute_examples.py:182-184; 01-requirements.md:156-164 (LLR-5511.1), :52-57 (the standalone definition); graph-proto-D2-G1.cw.md:16-25 (corpus); run R7 | Pin the orphan: include it with the empty project name (`no project`) as a standalone, or rule it excluded and say so; add one threshold with a `project_id` that names no project. |

## Runs

Run 0 — environment and examples recompute (the script sets its own temporary `HOME`; rerun from a
scratch copy so the committed `examples.json` is not overwritten):

```
$ SCR=$(mktemp -d); cp .dev-flow/2026-12-11-batch-02/incD2/examples/compute_examples.py "$SCR/"
$ cd "$SCR" && PYTHONPATH=<repo> /home/javierg/github/taskboard/.venv/bin/python compute_examples.py > run.out
rc=0  (stderr empty)
$ diff <(normalised committed examples.json) <(normalised run.out)  -> IDENTICAL
```

All 22 findings below that quote an example reproduce from the script; the recompute is not evidence
that the mixed-corpus scores are the shipped scorer's numbers (finding E3-incD2-7).

Run 1 — the idf shift (E3-incD2-7):

```
PROJECT-ONLY shipped vs mirror:
'Arreglar el login del portal\ne' shipped [('Portal cliente', 0.6794)] mirror [('Portal cliente', 0.6794)]
'Regar los tomates\nel riego por' shipped [('Huerta', 0.7174)] mirror [('Huerta', 0.7174)]
'Pasar la ITV\ncambiar las rueda' shipped [('Coche', 0.6307)] mirror [('Coche', 0.6307)]
'presupuesto del albañil' shipped [('Reforma', 0.647)] mirror [('Reforma', 0.647)]
MIXED mirror:
'Arreglar el login del portal\ne' [('task','Arreglar el login','Portal cliente',0.8949), ('project','Portal cliente','Portal cliente',0.6495), ('task','Login con SSO','Portal cliente',0.5047)]
'Regar los tomates\nel riego por' [('project','Huerta','Huerta',0.7173), ('task','Tomates','Huerta',0.6692), ('task','Riego por goteo','Huerta',0.5776)]
'Pasar la ITV\ncambiar las rueda' [('task','Ruedas de invierno','Coche',0.663), ('project','Coche','Coche',0.6055), ('task','ITV','Coche',0.1747)]
'presupuesto del albañil' [('task','Presupuesto del albañil','Reforma',0.9733), ('project','Reforma','Reforma',0.6276)]
scored task_beats: 'Arreglar el login del portal\nel botón de acceso no responde\nhttps://portal.example.com/login'
shipped project-only: [('Portal cliente', 0.774)]
mixed mirror: [('task','Arreglar el login','Portal cliente',0.9103), ('project','Portal cliente','Portal cliente',0.743), ('task','Login con SSO','Portal cliente',0.6058)]
```

Run 2 — the record shape (E3-incD2-2/E3-incD2-3):

```
base DUMPED keys: ['at', 'text', 'task', 'title', 'board', 'project', 'new_project', 'images']
base entry_for keys: ['at', 'text', 'task', 'title', 'board', 'project', 'new_project', 'images']
graph _shape over an old entry raises KeyError: 'kind'
graph _entry(old 8-key dump): None
base _entry(old 8-key dump) accepted? True
```

The `graph` tuple was the G2 ten-key `DUMPED` run over the shipped `entry_for` record and over the
shared `tests/capture_fixture.entry` shape; the base `_entry` accepts it, the graph's does not.

Run 3 — a hostile board task id (E3-incD2-1):

```
== a mixed-type id crashes the sort ==
b = B([P("Inbox","blue","p-in")],
      [T("Widget gamma","p-in","Doing",tid=123),
       T("Widget gamma","p-in","Doing",tid="t-g2")], ...)
hits_for("widget", mixed(lanes(("Inbox","sky",b))))
-> TypeError '<' not supported between instances of 'str' and 'int'

== an escaping id writes outside images/<task id>/ ==
hostile = "../../escaped"
dest = board.image_dir(hostile)
moved, missing, paths = inbox._copy_images(folder, ["api.png"], dest)
dest (unresolved): .../boards/casa/images/../../escaped
moved: ['api.png']
written exists: True
written resolve: .../boards/escaped/api.png
inside images/? False
```

The write is `shutil.copy2` into the escaped path; `_links_ok` is only consulted to decide whether
to unlink the pad copy, after `_copy_images` has already created the escaped folder.

Run 4 — an existing task image folder (E3-incD2-5):

```
base = Path(tempfile.mkdtemp()); dest = base/"images"/"t-existing"; dest.mkdir(parents=True)
(dest/"old.png").write_bytes(b"old")
inbox._copy_images(pad, ["api.png"], dest)
-> FileExistsError [Errno 17] File exists: '.../images/t-existing'

# the naive merge:
shutil.copy2(pad/"api.png", dest2/"api.png")   # existing api.png
after merge-copy api.png -> b'new'             # the old image is overwritten
```

Run 5 — an empty append block (E3-incD2-10):

```
'x\nblock'.endswith('') -> True
a record block '' would pass a type-only check: True
```

The `_entry` node checks `block` only as a string (graph-proto-D2-G2.cw.md:16-24), so `block: ""`
passes; the `undo_append` endswith test then succeeds and the recorded URLs/images are removed.

Run 6 — the clock seam (E3-incD2-13):

```
class Frozen(RealDateTime):
    @classmethod
    def now(cls, tz=None): return cls(2026, 12, 15, 12, 0, 0)  # not today
app.datetime = Frozen
app.datetime.now():   2026-12-15 12:00:00
inbox.datetime.now(): 2026-12-11 20:24:46.731083
same class object? False
```

The 02 clock note freezes `app_module.datetime` only; `append_note` is in `inbox.py`, and the
store's prune is `inbox.datetime.now()`.

Run 7 — a deleted target's title, and a dangling project (E3-incD2-4/E3-incD2-22):

```
== a deleted task's title is unavailable by id ==
before: Ruedas de invierno
after delete: None

== a dangling project_id is dropped from the mixed corpus ==
docs: [('project', '', 'Taller'), ('task', 'Revisar el widget', '')]
```

The `Huérfana` task with `project_id="p-ghost"` is absent; the standalone task is present.

Run 8 — the 51st URL-only line (E3-incD2-12):

```
many = "Reindexar el ingest\n" + "\n".join(f"https://example.com/doc-{k}" for k in range(1,52))
urls = note_urls(many)                         # 51, uncapped mirror
block = append_block(many)
note_urls: 51 first https://example.com/doc-1 51st https://example.com/doc-51
block has doc-51? False block lines: ['— Dec 11, from capture —', 'Reindexar el ingest']
urls[:50] has doc-51? False
```

incD1's LLR-5507.3 keeps a URL-only line whole when one of its URLs was not written; the first 50
are written, so the 51st line should stay in the block, but the incD2 `note_lines` mirror drops it.

Run 9 — the example/test mismatch and the toast count (E3-incD2-15/E3-incD2-18):

```
huerta.rows[0]:   → Huerta · Casa ▰▰▰
huerta.hits: [('project','Huerta','Huerta',0.7173), ('task','Tomates','Huerta',0.6692), ('task','Riego por goteo','Huerta',0.5776)]
task_beats_project.hits[1]: {'kind':'project','title':'Portal cliente','project':'Portal cliente','board':'Trabajo','score':0.743,...}
append.block len: 4 toast: Added to Pipeline nocturno · Ingest de datos — 3 lines, 0 links · alt+u undo
```

## checks not run, and why

- **pytest / GREEN / the six pilot ATs.** No incD2 code exists on this copy; the suite would exercise
  only the base functions, and the ATs need the built increment and a live Textual app.
- **The full existing suite's GREEN after the re-baselines.** I read the assertions, not ran them:
  `tests/test_suggest.py`'s score probes (finding E3-incD2-7), `tests/test_inbox_store.py`'s
  TC-4583/TC-4590 and `tests/capture_fixture.entry` (E3-incD2-3), and `tests/test_capture_view.py`'s
  `hit_text` paint. The actual RED/GREEN belongs to the implementers.
- **The append's real board write and undo.** The code does not exist; I ran the shipped helpers
  (`_copy_images`, `_entry`, `entry_for`) and the incD2 compute mirror, not `append_note`/
  `undo_append`.
- **incD1's `_task_fields` itself.** It is not on this base tree; I read its requirement and G2
  signature (finding E3-incD2-12) and ran the incD2 mirror, which is the oracle the examples use.
- **A hostile board through the whole app.** I ran the suggester/helper with a hostile id (run R3),
  not the capture view or a board write; the path escape is shown at the helper level.
- **The store's prune with a frozen date.** I read `_commit`/`last_dump` and the AT clock note; I did
  not build a store around a date other than Dec 11.
- **The Textual layout/rail/pilot rows.** No incD2 code; the rail text checks are the base
  `hit_text`/`rail_rows` read.
- **Windows.** incD2 adds no platform branch; R-E1-2 has nothing to run here.
- **The later increments' built behavior.** I read incD3's `blocked` append/undo and incD4's recent
  block to check the interfaces (E3-incD2-8/E3-incD2-19); no code exists to run.

## verdict: 1 BLOCKER, 11 MAJOR, 10 MINOR
