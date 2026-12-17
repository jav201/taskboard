# Shared interfaces — batch 2026-12-17-batch-02 (pinned by the conductor before E1)

An increment may PROPOSE a change here in its E1/E2 output; it never changes an interface alone.

## I-S1-1 · `strip.py` (incS1 creates; incS2 extends)
- One docked one-line input at the bottom of the main screen (above the status line / key bar),
  never a modal; one strip at a time; `esc` closes it unchanged; Enter commits.
- A pure echo function per strip kind, `echo_<kind>(board, task_or_none, text, today) -> Echo`,
  `Echo(text: str, ok: bool, plan: object | None)`: what the strip shows under/after the typed text
  before Enter, computed without touching the board. The app commits `plan` only when `ok`.
- Dates are read with `dates.read_date_word` only; a refusal's words come from
  `dates.refusal_notice`.

## I-S3-1 · `app.say_outcome(text: str, undo: bool = True)` (incS3; used by incS1, incS2)
- Puts one outcome on the status line (with ` · u undo` when `undo`), replacing the previous one;
  refusals and warnings never use it (they stay on `notify`). Until incS3 lands, incS1/incS2 call
  `notify` exactly where they would call `say_outcome` (one seat, so incS3 swaps one call).

## Amendments after E1 (00-e1-rulings.md)
- I-S1-1 + R-E1-2: `strip.STRIP_MAX_CHARS = 200` and one `clean_line` (controls removed, CR/LF/CRLF
  → space) shared by every strip kind.
- I-S1-1 + R-E2-2: `echo_add(board, task_or_none, text, today, focused_project_id=None) -> Echo`
  whose `plan` is an `AddPlan(title, due_date, project_id, phase)` even when `ok` is False;
  `TaskModal(..., initial_project=None)` beside `initial_title`/`initial_due`.
