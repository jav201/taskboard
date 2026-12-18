# E1 + E2 brief — taskboard batch 8 (2026-12-18-batch-01), one increment

You are the requirements and design author for ONE increment (named in your prompt) of a dev-flow batch on the taskboard app (Python 3.12+/Textual TUI). Your card is the E1 and E2 stage text pasted at the end of this brief, verbatim from the dev-flow skill (`/home/javierg/.claude/skills/dev-flow/SKILL.md`; tool forms in `references/tooling.md`).

Inputs, all read-only:
- Worktree `/home/javierg/github/taskboard-wt/b8` (branch feat/ux-a-batch8-plan, base 5b329ce = main 132d8fd + the CI fixes). The product is in `taskboard/`, the tests in `tests/`, and the canon in `REQUIREMENTS.md`.
- `.dev-flow/2026-12-18-batch-01/COMMISSION.md` (stories, increments, file budget, out-of-scope) and `interfaces.md` (pinned shapes and the shared-file owner table; propose changes in your record, never change them alone).
- The owner's round: `/home/javierg/github/taskboard/prototypes/plan/` (`round.html`, `common.py`, `v_plan_a.py`, `v_tray_a.py`, `shots/`; verdict `verdict-2026-12-18.json`), the estimate grammar `/home/javierg/github/taskboard/prototypes/ux_revamp/engine.py`. These are throwaway: requirements come from the owner's choices, not from the prototype's code.
- Model record of the previous batch (format to copy): `.dev-flow/2026-12-17-batch-03/incG1/01-requirements.md`, `examples/compute_examples.py`, `graph-baseline-G1.cw.md`, `02-test-cases-G1.md`, `e1-corrections.md`, and `.dev-flow/2026-12-17-batch-03/00-e1-rulings.md`.
- The project's laws: `CLAUDE.md`/`AGENTS.md` at the repository root, `README.md`. Law guards (tests that scan all source): tests/test_markup_census.py, test_markup_sites.py, test_keymap.py, test_readme.py, test_colour_budget_app.py, test_hygiene.py, test_english.py.

Deliverables, written ONLY under `.dev-flow/2026-12-18-batch-01/inc<ID>/`:
1. `01-requirements.md`: scope list in and out; user stories (ids given in your prompt); HLR and LLR in strict EARS, one `shall` each, with a numeric threshold and a negative control each; every failure path and hostile input (size, control characters, markup, dates, an inaccessible board) as its own `If`; the exact text of every message and label with `<placeholders>`; the slice of functions to change or add, named, counted and mapped to requirements; findings on existing canon requirements, fixed in place with an E1 ruling. Stay under ~80 requirements; if you cannot, say where to split.
2. `examples/compute_examples.py` + `examples/examples.json`: every computed example (dates, widths, labels) is produced by the script, never typed. The script forces a throwaway HOME before importing `taskboard`, and TODAY is frozen at 2026-12-18 (a Friday).
3. `graph-baseline-<ID>.cw.md` (the code in scope today) and `graph-<ID>.cw.md` (the prototype: the differences only, contracts and examples from the requirements, no code). Run `/home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py <graph>` and fix every line until it reports `not read=0`; paste the final lint output in the record.
4. `02-test-cases-<ID>.md`: one row per alternative of a requirement (format: `/home/javierg/.claude/skills/dev-flow/roles/tester.md`).
5. `e1-notes.md`: the rulings you propose (R-E1-<ID>-n) with reasons, the interface changes you propose, the open questions for the owner (only those that code and the verdict cannot answer), and every check you ran with its output.

Safety: `HOME=$(mktemp -d)` for every python that imports taskboard; interpreter `/home/javierg/github/taskboard/.venv/bin/python`; never touch ~/.taskboard, the clipboard, the network or other worktrees; change nothing under `taskboard/` or `tests/`; NO git command that changes state. Other increments' authors work in sibling folders at the same time: do not write there.

Final message (≤ 12 lines): counts (US/HLR/LLR/AT/TC), the slice (functions, files), the lint result, proposed rulings and interface changes, open questions, and whether a split is needed.

---
**E1 — Requirements.** Goal: each requirement is one EARS sentence that meets ISO/IEC/IEEE 29148 (necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct, conforming).
- One `shall`, one response, "the system" as subject; split until it cannot be split; an "only when" becomes two requirements. Five forms only:
  - Ubiquitous — `The system shall …` (always true)
  - Event — `When <trigger>, the system shall …` (something happens; a command option is an event)
  - State — `While <state>, the system shall …` (a lasting state of the system, never a property of the input)
  - Unwanted — `If <condition>, then the system shall …` (a defect, a missing file, a bad argument)
  - Optional — `Where <feature>, the system shall …` (a feature a build or configuration may leave out)
- Every failure path gets its own `If` requirement; alternatives in one condition share the response. Each input from outside (file, argument, clipboard, environment) gets `If` requirements for hostile content: size, depth, control characters, paths. [case: 7 BLOCKER/MAJOR were unspecified hostile input]
- A statement names what can be observed, never the function, file or test that does it. A message requirement fixes its exact text, with `<placeholders>`. Definitions hold terms and formats only; anything the system does is a requirement.
- Each requirement carries a numeric pass threshold (`3/3` for yes-or-no behaviour) and a negative control: a mutant that turns its test RED.
- Examples computed by a script are committed as data, with the script. [case: lost script, 27 retyped positions off by one]
- Before a requirement depends on an input — a key, a terminal feature, a system call — check that it reaches the app on the target platform.
- Done when: the scope list is written, defects in existing requirements are fixed in place (a split keeps the parent id with `.1`, `.2`), the rulings file records each change and its reason, and the slice of functions to change is named, counted and mapped to its requirements.

**E2 — Prototype as a Code-Wire graph.** Goal: the design as contracts and examples from the requirements, before code. Method, extractor and lint: the Code-Wire repository, v3.2 or later, https://github.com/jav201/code-wire (start at its README).
- The prototype is the graph only: no stubs, marks or declarations in the source. Extractor marks go only in a throwaway clone. Build a baseline graph of the code in scope during E1; the prototype writes only the differences.
- From an earlier increment's graph, mark a clone (`python <code-wire>/tools/codewire_marks.py --repo <clone> --layered --graph <g1> --graph <g2>`), extract the slice (`python <code-wire>/tools/codewire_extract.py --repo <clone> --layered --graph <g1> --graph <g2> --path <slice> --out <dir>`; `--layered`: a later graph replaces a node of an earlier one only when both have a node with the same module and name), rule on the list and update the graph before designing. Not a gate. [case: run in 0 of 12; five graphs stale]
- If the slice is larger than about 8 nodes, split it by file ownership, one agent per group. The orchestrator pins the shared interfaces in `interfaces.md` first. An agent proposes changes there and never changes an interface alone.
- The graph's author runs the lint and fixes every line it lists; nothing is kept. [case: exit 0 in 13 of 13]
- Done when: every requirement has a concrete example, and every requirement and every edit to a shared file has one owner group. [case: half a shared edit had no owner]
- Verified CLI forms for lint, marks, extraction and trace: `references/tooling.md`.

