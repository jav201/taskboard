# E3 corrector brief — taskboard batch 9 (2026-12-18-batch-02)

The dev-flow E3 stage text for your role: «One agent corrects with targeted edits, never a rewrite. Minor findings go to E4 as addenda. Done when: every finding has a ruling, and each MAJOR's ruling is visible in the graph or the requirements diff.»

Worktree `/home/javierg/github/taskboard-wt/b9` (branch feat/ux-a-batch9-postmortem). Read:
- `.dev-flow/2026-12-18-batch-02/00-e1-rulings.md` and `00-e3-rulings.md`. They are binding. The conductor's R-E3-B8-n rulings override the reviewer's proposals where they differ.
- Your increment's `e3-review.md` and its records.

Apply every finding with targeted edits to your increment's records:
- `01-requirements.md`, the graph `graph-<ID>.cw.md`, `02-test-cases-<ID>.md`, `examples/compute_examples.py` (re-run it so `examples.json` is regenerated, never typed), and `e1-notes.md` when a note changes.
- A MAJOR must be visible in the requirements or graph diff. A MINOR is fixed in place when small, otherwise it goes in an "Addenda for E4" list.
- Re-run the Code-Wire lint until `not read=0`:
  `/home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py <graph>`
- Re-run trace_check:
  `.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/inc<ID>/01-requirements.md" --base 6c7221d --src taskboard`
  Only TEST/EVID gaps may remain.

Write `inc<ID>/e3-corrections.md`:
- per finding: the ruling applied and where (file and section);
- the addenda for E4;
- the lint and trace outputs pasted.

Safety:
- Use `HOME=$(mktemp -d)` and `/home/javierg/github/taskboard/.venv/bin/python` for any python that imports taskboard.
- Never touch ~/.taskboard, the clipboard, the network or other worktrees.
- Write only in your increment's folder(s).
- Run NO git command that changes state.

Final message, at most 8 lines: findings applied, the requirement count, lint and trace results, and anything you could not apply.
