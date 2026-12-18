# E2 rulings — batch 2026-12-17-batch-02 (conductor, Opus 5.5)

Seven graphs were drawn by MiniMax-M4 workers. The conductor re-ran the lint, and each graph prints
`not read=0` (`inc*/evidence/e2-lint.txt`, plus the conductor's re-run). Each graph covers every
requirement id of its increment.

## R-E2-1. incS1's proposal on `clean_line`: interface kept, requirement amended

- **The rule stays as I-S1-1 pins it:** a pasted CR, LF or CRLF reads as a space, for every strip
  kind.
- **Why:** taking the first line only would drop the rest of a paste silently. With the rule kept,
  `fri\r\njunk` reads as `fri junk`, which is not a date and is refused visibly.
- **What changes:** LLR-5657.3 and its example are amended in the E3 correction pass.
- **Names:** the slice uses `strip.clean_line` and `strip.STRIP_MAX_CHARS`, as interfaces.md pins.

## R-E2-2. incS2's three proposals: accepted, and interfaces.md amended

- `echo_add(board, task_or_none, text, today, focused_project_id=None)`. The fifth argument is
  optional.
- `TaskModal(..., initial_project=None)`, next to `initial_title` and `initial_due`.
- `echo_add` returns its `AddPlan` even when `ok` is False. The app commits it only when `ok` is
  True.
