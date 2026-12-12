# Code-Wire prototype — incD2 group G1 (suggest.py) — one document per open task, and the order

Only the differences from `graph-baseline-D2.cw.md`. The scored text is unchanged; what changes is which documents exist and how two documents of equal score are ordered. TODAY Friday 2026-12-11; every value is in `incD2/examples/examples.json`.

## Nodes

Doc
req: HLR-5511, HLR-5512, LLR-5511.1, LLR-5512.1
in: none
out: NamedTuple Doc (lane, board_name, board_colour, board_path, project_id, project_name, project_colour, position, task_id, task_title, tf, vec, norm)
func: CHANGED (R-E1-7, R-E1-27): the document record carries `task_id` and `task_title`; both are empty on a project document, and a standalone task's `project_name` is empty, so `hit_text` (G3) can tell two hits of one project apart and name a task's project.
module: taskboard/suggest.py
examples: (TC-5741) the one-board fixture of `standalone_case` (project `Taller`, the standalone task `Revisar el widget`) → two documents: the project's with `task_id` empty, the task's with `task_id` `t-stand`, `task_title` `Revisar el widget` and `project_name` empty
examples: (TC-5746) the two-board fixture → each of the 6 project documents carries an empty `task_id`

corpus
req: HLR-5511, LLR-5511.1, LLR-5511.2, LLR-5511.5
in: list[tuple[str, str, object | None, str]] lanes; dict marks
out: Corpus corpus
func: CHANGED (R-E1-7, R-E1-27): beside each non-archived project's document, one document per open task — every task of a readable board that is not archived and not in the board's last phase, whether or not it belongs to a project; its title at W_TITLE, its notes at W_NOTES and an `@handle` in them at W_PEOPLE, inside the DOC_CHARS budget. The project documents keep the shipped rules (R-E1-1: the shipped scorer's numbers do not move).
module: taskboard/suggest.py
examples: (TC-5741) the fixture of `open_only` → three documents: the project `Archivo`, the tasks `Old golden review` (in `Review`) and `Review the contract` (in `Backlog`); the archived `Old golden set` and the `Done` `Old golden report` are no documents
examples: (TC-5741) the fixture of `standalone_case` → the standalone task `Revisar el widget` is a document with an empty `project_name`
examples: (TC-5742) the fixture of `weights_case`, note `ruedas` → the `Coche` task's weighted counts are `{"@maria": 2, "coche": 2, "rueda": 1}` (title at 2, `@handle` at 2, note word at 1)
examples: (TC-5745) a lane whose board is None → skipped, `1 board not read` in the head

suggest
req: HLR-5511, LLR-5511.3, LLR-5511.4
in: str note; Corpus corpus
out: list[Hit] hits
func: CHANGED (R-E1-7, R-E1-28): the same cosine, the same LOW cut and the same MAX_HITS; the sort key gains the document's kind right after the score (a project before a task on a tie), keeps the shipped keys (lane, project name case-folded, project name) and ends, for a task, with the title case-folded and the task id in place of the project's position. A standalone task takes part under the project text `no project`.
module: taskboard/suggest.py
examples: (TC-5743) the two-project fixture of `tie_case`, note `Reindexar el ingest` → `The · Trabajo ▰▰▰`, `add to: Reindexar el ingest · Ingest de datos ▰▰▰`, `add to: Reindexar el ingest · The ▰▰▰`, all 1.0
examples: (TC-5743) `task_tie_case.title_tie`, note `widget` → `widget Alfa` then `Widget Zulu`, both 0.3146 (raw titles sort the other way)
examples: (TC-5743) `task_tie_case.id_tie` → `t-g1` then `t-g2`, both 0.3536, their board positions 1 and 0
examples: (TC-5744) note `pintar las paredes del baño antes del viernes` → 4 documents at or above 0.08, 3 kept, the fourth (`Facturación`, 0.1022) left out

## Entities

[Data: Board.tasks]
in: list[Task]
desc: the tasks of every readable board, each with `project_id` (None when standalone), `archived`, `phase`, `title` and `notes`; read by `corpus`

[Interface: Doc]
desc: the document record with `task_id` and `task_title`, read by `hit_text` and `rail_rows` (G3)

[Interface: corpus]
desc: `corpus(lanes, marks) -> Corpus`, called by `_rebuild_docs` (G3) once per view

[Interface: suggest]
desc: `suggest(note, corpus) -> list[Hit]`, called by `options_for` (G3)

## Edges

[Data: Board.tasks] ──▶ corpus
