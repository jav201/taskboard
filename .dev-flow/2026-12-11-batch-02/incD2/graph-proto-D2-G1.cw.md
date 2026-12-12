# Code-Wire prototype — incD2 group G1 (suggest.py) — one document per open task, and the order

Only the differences from `graph-baseline-D2.cw.md`. What changes is which documents exist, which corpus each half is scored against and how two documents of equal score are ordered. TODAY Friday 2026-12-11; every value is in `incD2/examples/examples.json`.

## Nodes

Doc
req: HLR-5511, HLR-5512, LLR-5511.1, LLR-5512.1
in: none
out: NamedTuple Doc (kind, lane, board_name, board_colour, board_path, project_id, project_name, project_colour, position, task_id, task_title, tf, vec, norm)
func: CHANGED (R-E1-7, R-E1-27, R-E3-8): the document record carries `kind` (`"project"` or `"task"`), `task_id` and `task_title`; the last two are empty on a project document, and a standalone task's `project_name` is empty, so the sort key can put a project before a task on a tie and `hit_text` (G3) can tell two hits of one project apart and name a task's project.
module: taskboard/suggest.py
examples: (TC-5741) the one-board fixture of `standalone_case` (project `Taller`, the standalone task `Revisar el widget`) → two documents: the project's with `kind` `project` and `task_id` empty, the task's with `kind` `task`, `task_id` `t-stand`, `task_title` `Revisar el widget` and `project_name` empty
examples: (TC-5746) the two-board fixture → each of the 6 project documents carries `kind` `project` and an empty `task_id`

corpus
req: HLR-5511, LLR-5511.1, LLR-5511.2, LLR-5511.5, LLR-5511.6, LLR-5511.7
in: list[tuple[str, str, object | None, str]] lanes; dict marks
out: Corpus corpus — the project documents with their own idf, and the task documents with their own
func: CHANGED (R-E1-7, R-E1-27, R-E3-6, R-E3-8, E5-D2-7): **two corpora**. The project documents keep the shipped rules and the shipped idf over the project documents alone, so the shipped project scores do not move (R-E3-8). Beside them, one document per open task — every task of a readable board that is not archived and not in the board's last phase — whose id is a plain `[A-Za-z0-9_-]{1,64}` string (R-E3-6, `inbox.ID_RE`'s pattern): a task with any other id is no document at all, so it can never be a target; its title at W_TITLE, its notes at W_NOTES and an `@handle` in them at W_PEOPLE, inside the DOC_CHARS budget. A task that belongs to no project, and one whose `project_id` names no project of its board, is a standalone document with an empty project name (R-E1-27, E3-incD2-22). A document's title, project name, notes and mark name lose control characters and lone surrogates where the row is built (`_doc_text`), so `hit_text` never paints a character the UTF-8 encode refuses (E5-D2-7, LLR-5511.7).
module: taskboard/suggest.py
examples: (TC-5741) the fixture of `open_only` → three documents: the project `Archivo`, the tasks `Old golden review` (in `Review`) and `Review the contract` (in `Backlog`); the archived `Old golden set` and the `Done` `Old golden report` are no documents
examples: (TC-5741) the fixture of `standalone_case` → the standalone task `Revisar el widget` is a document with an empty `project_name`
examples: (TC-5741) the fixture of `orphan_case` → the task `Revisar el widget` (its `project_id` `p-ghost` names no project) is a document with `project_name` empty, its row `add to: Revisar el widget · no project ▰▰▰`
examples: (TC-5769) the fixture of `hostile_id` (tasks `Widget delta` `t-ok`, `Widget gamma` id `123`, `Widget epsilon` id `../../escaped`) → the task documents are exactly `["Widget delta"]`; both bad ids fail the rule and are no documents
examples: (TC-5742) the fixture of `weights_case`, note `ruedas` → the `Coche` task's weighted counts are `{"@maria": 2, "coche": 2, "rueda": 1}` (title at 2, `@handle` at 2, note word at 1)
examples: (TC-5745) a lane whose board is None → skipped, `1 board not read` in the head
examples: (TC-5775) a board with the task title `Bad \ud800 title` and the project `Pro\ud800ject` → the documents' `task_title` is `Bad  title` and `project_name` `Project`, the hit row carries no surrogate and its UTF-8 encode does not raise

suggest
req: HLR-5511, LLR-5511.3, LLR-5511.4
in: str note; Corpus corpus
out: list[Hit] hits
func: CHANGED (R-E1-7, R-E1-28, R-E3-8): each half is scored with its own idf (the project half with the shipped idf, the task half with the task corpus's), the same cosine, the same LOW cut and the same MAX_HITS; the two hit lists are merged by score into one list, and the sort key gains the document's kind right after the score (a project before a task on a tie), keeps the shipped keys (lane, project name case-folded, project name) and ends, for a task, with the title case-folded and the task id in place of the project's position. A standalone task takes part under the project text `no project`.
module: taskboard/suggest.py
examples: (TC-5743) the two-project fixture of `tie_case`, note `Reindexar el ingest` → `The · Trabajo ▰▰▰`, `add to: Reindexar el ingest · Ingest de datos ▰▰▰`, `add to: Reindexar el ingest · The ▰▰▰`, all 1.0; the project `Ingest de datos` fourth at 0.7237
examples: (TC-5743) `task_tie_case.title_tie`, note `widget` → `widget Alfa` then `Widget Zulu`, both 0.3027 (raw titles sort the other way)
examples: (TC-5743) `task_tie_case.id_tie` → `t-g1` then `t-g2`, both 0.3536, their board positions 1 and 0
examples: (TC-5744) note `pintar las paredes del baño antes del viernes` → 4 documents at or above 0.08, 3 kept, the fourth (`Facturación`, 0.1019) left out
examples: (TC-5746) note `Arreglar el login del portal` → the task `Arreglar el login` 0.9105 above the project `Portal cliente` 0.774 (the shipped number, unmoved)

## Entities

[Data: Board.tasks]
in: list[Task]
desc: the tasks of every readable board, each with `project_id` (None when standalone), `archived`, `phase`, `title`, `notes` and `id`; read by `corpus`, the id through the `[A-Za-z0-9_-]{1,64}` rule

[Interface: Doc]
desc: the document record with `kind`, `task_id` and `task_title`, read by `suggest`'s sort key, `hit_text` and `rail_rows` (G3)

[Interface: corpus]
desc: `corpus(lanes, marks) -> Corpus`, called by `_rebuild_docs` (G3) once per view; the Corpus holds the project documents and their idf and the task documents and theirs

[Interface: suggest]
desc: `suggest(note, corpus) -> list[Hit]`, called by `options_for` (G3)

## Edges

[Data: Board.tasks] ──▶ corpus
corpus ──▶ suggest
