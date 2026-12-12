"""Compute the waiting examples quoted in incD3/01-requirements.md.

Mirrors rulings R-E1-11 … R-E1-15 and the later rulings that touch incD3
(R-E1-33 … R-E1-39, R-E1-31's gone wording):

* the wait line: a line whose text, with leading spaces removed, starts with
  `wait` (any case) followed by one space or one colon (R-E1-35), and the rest
  of that line;
* `<who>`: the first `@handle` of the rest (the shipped `suggest.WORD_RE`
  tokeniser) when there is one, else the rest with outer whitespace removed;
* the first-seen store key: `inbox.note_task(note).title` + a newline + the
  wait line (leading spaces removed, R-E1-35), both under the pad's own control
  rule (`models.strip_controls`) — the one builder `inbox.wait_key` (E3-incD3-6);
* `<Mon D>` from the app's locale-free table `views.GRID_MONTHS` (E3-incD3-8),
  never `strftime("%b")`;
* the pure since label `inbox.wait_since_label(first_seen, today) ->
  "since <Mon D> (<N> day|days)"` (E3-incD3-3), `<N>` the whole days from the
  first-seen date to TODAY, a date after TODAY read as TODAY (R-E1-38); the
  rail label is `⧗ waiting on <who> · ` + that label, and the row prefix (the
  cursor marker, then two spaces) and truncation at the rail's width (48 cells,
  the same Rich `Text.truncate(width, overflow="ellipsis")` `rail_rows` uses);
* the `then → <destination>` row (R-E1-37), built with the shipped `hit_text`
  from Fixture F's own suggestions (E3-incD3-2: `tests/capture_fixture.py`'s
  board) — the pad's MIXED project+task list, scored through the shipped
  `corpus`/`suggest_all`/`options` (I-D2-1, R-E5-5), so N1 + its wait line
  offers three rows and the chosen (top) one is the open task `Question bank`;
* the two further date forms `date.fromisoformat` accepts on Python 3.14 beside
  `YYYY-MM-DD` — `20261128` (basic) and `2026-W48-6` (ISO week) — which
  `Inbox._parse` keeps as written (E5-D3-2: the rule is `isinstance(value, str)`
  then `date.fromisoformat`, and the label uses the date they parse to);
* the capture header with its ` · <W> waiting` token (R-E1-33), built from the
  shipped `capture_head` by inserting the token right after the note count;
* the undo record's `blocked_before` field (R-E3-4) and the equality the
  shipped `_unchanged` gets wrong.

TODAY is the frozen 2026-12-11 (a Friday). Every date, day count, rail label,
cut row and header here is computed, never typed. The title, the handle
tokeniser and the control rule come from the shipped modules — nothing under
`taskboard/` is edited.
Run from the repository root with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-11-batch-02/incD3/examples/compute_examples.py`
(the paths are resolved from this file). HOME is forced to a throwaway folder before any
`taskboard` import.
"""
import json
import os
import sys
import tempfile
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="incd3-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))            # Fixture F (read only)

from rich.text import Text                                   # noqa: E402

import capture_fixture as fx                                 # noqa: E402
from taskboard import app as app_module                      # noqa: E402
from taskboard import inbox as inbox_module                  # noqa: E402
from taskboard import views                                  # noqa: E402
from taskboard.inbox import DumpOutcome, note_task           # noqa: E402
from taskboard.models import Task, strip_controls            # noqa: E402
from taskboard.suggest import WORD_RE, corpus, options, suggest_all  # noqa: E402

TODAY = date(2026, 12, 11)                 # a Friday (the requirements' frozen TODAY)
RAIL_WIDTH = 48                            # `rail_rows(..., 48 if wide else ...)`, app.py:1779
WAIT_SEEN_MAX = 1_000                      # R-E1-14
assert TODAY.weekday() == 4, "TODAY must be a Friday"


def mon_d(d: date) -> str:
    """`<Mon D>`: the app's locale-free month table and the day (E3-incD3-8)."""
    return f"{views.GRID_MONTHS[d.month - 1]} {d.day}"


def seen(d: date) -> date:
    """R-E1-38: a first-seen date after TODAY reads as TODAY."""
    return TODAY if d > TODAY else d


def days_since(first_seen: date) -> int:
    """The whole days from `first_seen` to TODAY; 0 for TODAY or any later day."""
    return (TODAY - seen(first_seen)).days


def day_word(n: int) -> str:
    return "day" if n == 1 else "days"


def wait_since_label(first_seen: date, today: date) -> str:
    """`inbox.wait_since_label` (E3-incD3-3): the pure `since … (N day|days)`
    label `_paint` passes to the rail; a date after `today` reads as `today`."""
    d = today if first_seen > today else first_seen
    n = (today - d).days
    return f"since {mon_d(d)} ({n} {day_word(n)})"


def label(who: str, first_seen: date) -> str:
    return f"⧗ waiting on {who} · {wait_since_label(first_seen, TODAY)}"


def rail_row(who: str, first_seen: date, cursor: bool) -> str:
    """The rail's waiting row: the cursor marker, two spaces, the label, cut to
    the rail's width the way `rail_rows` cuts every row."""
    row = Text(("▌" if cursor else " ") + "  " + label(who, first_seen), no_wrap=True)
    row.truncate(RAIL_WIDTH, overflow="ellipsis")
    return row.plain


def wait_target(line: str) -> str | None:
    """R-E1-11 + R-E1-35: the rest of a wait line, or None. Leading spaces are
    ignored; the line must then START with `wait` in any case followed by one
    space or one colon; the rest is taken after that one separator, control
    characters removed (the pad's rule), outer whitespace stripped."""
    s = strip_controls(line).lstrip(" ")
    head = s[:4].casefold()
    if head != "wait" or len(s) < 5 or s[4] not in " :":
        return None
    return s[5:].strip()


def who_of(rest: str) -> str:
    """R-E1-11: the first `@handle` of the rest, else the rest itself."""
    for w in WORD_RE.findall(rest):
        if w.startswith("@"):
            return w
    return rest


def wait_line(line: str) -> str:
    """The wait line as the store keys it: cleaned, leading spaces removed."""
    return strip_controls(line).lstrip(" ")


def first_wait(note: str) -> tuple[str, str] | None:
    """The note's first wait line and its `<who>`, else None (line order)."""
    for line in note.split("\n"):
        rest = wait_target(line)
        if rest is not None:
            return wait_line(line), who_of(rest)
    return None


def wait_key(note: str) -> str | None:
    """R-E1-14: the note's store key = its title line, a newline, its wait line."""
    wait = first_wait(note)
    if wait is None:
        return None
    return f"{note_task(note).title}\n{wait[0]}"


def head(count: int, waiting: int, unread: int = 0, width: int = 116) -> str:
    """R-E1-33: the shipped head with ` · <W> waiting` right after the note
    count, and only when W > 0."""
    base = app_module.capture_head(count, unread, width).plain
    if waiting == 0:
        return base
    tok = f"{count} note{'' if count == 1 else 's'}"
    return base.replace(tok, tok + f" · {waiting} waiting", 1)


def then_row(hit, cursor: bool = False) -> str:
    """R-E1-37: the cursor marker, two spaces, `then → `, the destination as the
    shipped `hit_text` draws it, cut to the rail's width."""
    row = Text(("▌" if cursor else " ") + "  then → " + app_module.hit_text(hit).plain,
               no_wrap=True)
    row.truncate(RAIL_WIDTH, overflow="ellipsis")
    return row.plain


def f_options(note: str) -> list:
    """A note's options in Fixture F, as `CaptureView.options_for` builds them:
    the shipped `note_task` split, then the shipped `suggest_all` over the
    `corpus` of the fixture's two boards — the pad's mixed project+task list
    (I-D2-1, E3-incD3-2, R-E5-5), never the project-only `suggest`."""
    nt = note_task(note)
    return options(suggest_all(nt.title + "\n" + nt.notes, F_DOCS))


LONG_WHO = "the signed quote from the vendor, with the taxes already included"
assert len(LONG_WHO) > RAIL_WIDTH - 3, "the truncation example must be wider than the rail"

# Fixture F in memory (tests/capture_fixture.py, never saved) and its corpus
F_LANES = fx.f_lanes(Path(tempfile.mkdtemp(prefix="incd3-fixtureF-")))
F_DOCS = corpus(F_LANES, fx.f_marks())
N1_WAIT = fx.N1 + "\nwait @maria"          # the waiting note the TCs drive

o = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "rail_width": RAIL_WIDTH,
    "wait_seen_max": WAIT_SEEN_MAX,
}

# `<Mon D>` and the day count for every first-seen date an example uses.
seen_dates = ("2026-12-09", "2026-12-10", "2026-12-11", "2026-11-28", "2026-12-01",
              "2026-12-12", "2026-12-20")
o["mon_d"] = {iso: mon_d(seen(date.fromisoformat(iso))) for iso in seen_dates}
o["days_since"] = {iso: days_since(date.fromisoformat(iso)) for iso in seen_dates}
o["wait_since"] = {iso: wait_since_label(date.fromisoformat(iso), TODAY) for iso in seen_dates}

# the other forms `date.fromisoformat` accepts (E5-D3-2): `Inbox._parse` keeps a
# str the parser takes, so `20261128` and `2026-W48-6` survive as written and the
# rail labels the date they parse to — both 2026-11-28 here
o["date_forms"] = {
    form: {"date": (parsed := date.fromisoformat(form)).isoformat(),
           "days": days_since(parsed),
           "label": wait_since_label(parsed, TODAY)}
    for form in ("2026-11-28", "20261128", "2026-W48-6")
}

# the rail label (R-E1-13, R-E1-38) for the subjects the requirements use
o["wait_label"] = {
    "@maria|2026-12-09": label("@maria", date(2026, 12, 9)),
    "@maria|2026-12-10": label("@maria", date(2026, 12, 10)),
    "@maria|2026-12-11": label("@maria", TODAY),
    "the quote from the vendor|2026-12-11": label("the quote from the vendor", TODAY),
    "|2026-12-11": label("", TODAY),
    "@maria|2026-12-12": label("@maria", date(2026, 12, 12)),
    "@maria|2026-12-20": label("@maria", date(2026, 12, 20)),
}

# the row as `rail_rows` draws it (R-E1-13): cursor marker, two spaces, label
o["wait_row"] = {
    "cursor": rail_row("@maria", date(2026, 12, 9), True),
    "plain": rail_row("@maria", date(2026, 12, 9), False),
}

# the wait-line reading (R-E1-11, R-E1-35): what is a wait line and what `<who>`
o["who_examples"] = []
for line in ("wait @maria", "Wait: the quote from the vendor", "wait ask @maria, now",
             "WAIT: pay now", "wait:the quote", "wait ", "  wait @maria",
             "waiting @maria", "wait,@maria", "wait\t@maria", "wait"):
    rest = wait_target(line)
    o["who_examples"].append({"line": line, "who": None if rest is None else who_of(rest)})

# the control-character rule (R-E1-11): the wait line is read cleaned, as the
# pad's own rule cleans it
raw = "wait: pay\x07 now"
o["control_example"] = {"raw": raw, "cleaned": strip_controls(raw),
                        "who": who_of(wait_target(raw))}

# the store key (R-E1-14) and the store's `wait_seen` shape (R-E1-14)
o["wait_keys"] = [
    {"note": note, "key": wait_key(note)}
    for note in ("Confirmar el presupuesto\nwait @maria",
                 N1_WAIT,
                 "  wait @maria",
                 "Pagar\nimg: recibo.png\nwait: pay\x07 now",
                 "Comprar un regalo\npara mi sobrina",
                 "wait @maria\nmañana",
                 "wait @maria\nluego")
]
o["store_example"] = {
    "wait_seen": {wait_key("Confirmar el presupuesto\nwait @maria"): "2026-12-11"},
}

# the row of a subject wider than the rail (R-E1-11 "fitted", R-E1-13)
o["truncated_row"] = {
    "who": LONG_WHO,
    "label": label(LONG_WHO, TODAY),
    "row": rail_row(LONG_WHO, TODAY, False),
}

# the capture header (R-E1-33): the token after the note count, only when W > 0
o["head"] = {
    "one": head(1, 1),
    "two": head(2, 2),
    "none": head(1, 0),
    "note": head(3, 1),
    "two_one": head(2, 1),
}

# the `then →` row (R-E1-37) and the change `alt+o` shows (R-E1-39), on Fixture F's
# own MIXED options (the pad's list, I-D2-1, R-E5-5): N1 + its wait line offers three
# rows — the open task `Question bank` (in `Eval harness`), the project `Eval harness`
# of board `Client A`, and the open task `Pilot rollout` (in `Steering committee`) —
# and `Confirmar el presupuesto` scores none (`+ new project`, E3-incD3-2)
F_OPTS = f_options(N1_WAIT)
assert [app_module.hit_text(opt).plain for opt in F_OPTS] == [
    "add to: Question bank · Eval harness ▰▰▰",
    "Eval harness · Client A ▰▰▰",
    "add to: Steering committee · Pilot rollout ▰▰▱",
], [app_module.hit_text(opt).plain for opt in F_OPTS]
o["then_row"] = {
    "note": N1_WAIT,
    "count": len(F_OPTS),
    "kinds": ["task" if getattr(opt.doc, "task_id", "") else "project" for opt in F_OPTS],
    "options": [app_module.hit_text(opt).plain for opt in F_OPTS],
    "hit": then_row(F_OPTS[0]),
    "cursor": then_row(F_OPTS[0], True),
    "other": then_row(F_OPTS[1]),
    "next": then_row(F_OPTS[2]),
    "wrap": then_row(F_OPTS[0]),
    "new": then_row(f_options("Confirmar el presupuesto\nwait @maria")[0]),
}
assert o["then_row"]["new"] == "   then → + new project", o["then_row"]["new"]

# the note that would otherwise score a project (LLR-5523.3) and one that does not,
# as the `hit_text` text of every option the pad offers (mixed list, R-E5-5)


def opt_names(note: str) -> list:
    return [app_module.hit_text(opt).plain for opt in f_options(note)]


o["scores"] = {
    "n1_wait": opt_names(N1_WAIT),
    "plain": opt_names(fx.N2),
    "confirmar_wait": opt_names("Confirmar el presupuesto\nwait @maria"),
}

# the append's target (LLR-5525.2/.4): Fixture F's open task `Question bank`, not blocked
QBANK = next(t for t in F_LANES[0][2].tasks if t.title == "Question bank")
o["append"] = {"task": QBANK.title, "id": QBANK.id, "phase": QBANK.phase,
               "blocked_before": QBANK.blocked}

# the task a filing writes (R-E1-15, R-E1-36): the shipped `note_task` splits
# title from notes; a wait line that is the first line is the title, so the
# notes do not repeat it
o["filing"] = []
for note in ("Confirmar el presupuesto\nwait @maria",
             "Revisar el contrato\nwait: the quote\nask @dan",
             "wait @maria\nmañana"):
    nt = note_task(note)
    o["filing"].append({"note": note, "title": nt.title, "notes": nt.notes,
                        "waits": first_wait(note) is not None})

# the undo record (R-E3-4): the shipped `entry_for` plus the pre-filing `blocked`
# state, `blocked_before` (a task the filing creates was not blocked before it)
undo_task = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
                 notes="wait @maria", id="t0000001", blocked=True,
                 created="2026-12-11T12:00:00")
undo_out = DumpOutcome(True, undo_task, "pe", "Eval harness", False, [], [], None)
undo_note = "Confirmar el presupuesto\nwait @maria"
o["undo_entry"] = dict(
    inbox_module.entry_for(undo_out, undo_note,
                           Path("/home/boards/client-a/board.json"),
                           datetime(2026, 12, 11, 12, 0)),
    blocked_before=False,
)

# the equality `_unchanged` runs (R-E1-34 amended by R-E3-4): the expected task
# carries `blocked` on when the record holds `blocked_before` and its note waits
# (the state the filing wrote), off for a record written before the field (R-E3-3)
def expected_blocked(entry: dict) -> bool:
    return entry.get("blocked_before") is False and first_wait(entry["text"]) is not None


actual = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
              notes="wait @maria", id="t0000001", created=None, blocked=True)
prefield = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
                notes="wait @maria", id="t0000001", created=None, blocked=False)


def expected(blocked: bool, task: Task) -> Task:
    return Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
                notes="wait @maria", id="t0000001", created=task.created, blocked=blocked)


o["unchanged"] = {
    "ship_equal": asdict(actual) == asdict(expected(False, actual)),
    "ruled_equal": asdict(actual) == asdict(expected(expected_blocked(o["undo_entry"]), actual)),
    "prefield_equal": asdict(prefield) == asdict(
        expected(expected_blocked({k: v for k, v in o["undo_entry"].items()
                                   if k != "blocked_before"}), prefield)),
    "actual_blocked": actual.blocked,
    "ruled_blocked": expected_blocked(o["undo_entry"]),
}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
