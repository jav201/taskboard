# E4 brief — taskboard batch 8 (2026-12-18-batch-01), build ∥ test design

The dev-flow E4 stage text: «Goal: the approved graph as code, proven by independent tests. Launch an implementer and a tester per file group … Tests reach private seams lazily (`importlib.import_module` + `getattr` inside the test body), so the suite collects on the base and every node fails RED individually. Done when: GREEN on the tree; RED on base for each fix and each behaviour that exists on base.»

**Your role card**
- Implementer: `/home/javierg/.claude/skills/dev-flow/roles/implementer.md`.
- Tester: `/home/javierg/.claude/skills/dev-flow/roles/tester.md`.
- Read it first and obey it. The hand-back is not done without the pasted outputs it asks for.

**Records (read-only)**, folder `/home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01/`:
- `COMMISSION.md`, `interfaces.md` (with its E1/E3 amendments), `00-e1-rulings.md`, `00-e3-rulings.md`;
- your increment's `inc<ID>/`:
  - `01-requirements.md`;
  - `graph-<ID>.cw.md`, the approved design;
  - `02-test-cases-<ID>.md`;
  - `examples/examples.json`, the oracle values: never retype them, read them;
  - `e3-corrections.md`, with the addenda for E4.

**Your worktree** is named in your prompt. It is a branch of feat/ux-a-batch8-plan at 9cf0f6c, the base of this stage. Work and write only there:
- The implementer changes only the source files of its increment, plus `tests/` nothing.
- The tester writes only `tests/` files: new files named for the increment, plus the re-baselines the rulings list, each with a comment naming the ruling.
- Never edit a law guard (test_markup_census, test_markup_sites, test_keymap, test_readme, test_colour_budget_app, test_hygiene, test_english) unless a ruling names that exact change. The rulings name `test_english` data exemptions for `plan.STOP_WORDS` and `test_markup_sites` sites for the toast and panel rows.
- Do not edit `README.md`. The `## Keys` rows wait for PR #12; the integrator adds them.

**The tester**
- Writes from the requirements and the case table only, never from the implementer's code. You run in parallel and cannot see it.
- Pastes a RED run on the base (9cf0f6c). Each new test must fail individually, as a failed assertion or a lazy-seam `AttributeError`/`ModuleNotFoundError` inside the test body. A collection error does not count.
- Names its tests by their TC/AT ids.

**The implementer**
- Runs the examples of its nodes, as the card says.
- Runs `tests/` files that already exist and touch its files, plus the law guards, and pastes the result. Run only those, NEVER the whole suite. The owner's rule is to test only what changed.

**Safety**
- Every python that imports taskboard runs with `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python …`.
- Never touch ~/.taskboard, the clipboard, the network or another worktree.
- Run NO git command that changes state. The conductor commits.

**Final message**, at most 12 lines:
- the files changed;
- the examples or RED results, as counts with the evidence path you wrote under `inc<ID>/evidence/` in YOUR worktree;
- the deviations;
- the findings against the requirements.
