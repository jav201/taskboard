# Code-Wire baseline — incB2 — the dialogs' date fields at `cb239a1`

The code in scope as it stands on `cb239a1`, read from `taskboard/modals.py`.

## Nodes

TaskModal._save
req: LLR-001.3, LLR-4203.11, LLR-2602.1
in: TaskModal self
out: None
func: reads every field; `start_date` and `due_date` are the `#f-start` and `#f-due` texts as typed, or None when empty; dismisses with the dict (no date is read or checked)
module: taskboard/modals.py
examples: due `junk` → the dict carries `due_date: "junk"`, which reaches the board file

ProjectModal._save
req: LLR-604.5
in: ProjectModal self
out: None
func: reads name, colour, status, pinned, `start_date` and `due_date` (the texts as typed, or None when empty) and `date_links`; dismisses with the dict
module: taskboard/modals.py
examples: due `2026-1-31` → stored as typed

DatePickerMixin._open_calendar
req: LLR-001.3
in: DatePickerMixin self; str field_id
out: None
func: opens `CalendarModal` on the field's current text and writes the picked `YYYY-MM-DD` back into that input
module: taskboard/modals.py
examples: pick 2026-12-11 → the input reads `2026-12-11`
