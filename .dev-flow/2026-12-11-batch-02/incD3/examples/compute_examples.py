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
  rule (`models.strip_controls`);
* the rail label `⧗ waiting on <who> · since <Mon D> (<N> day|days)`, `<N>` the
  whole days from the first-seen date to TODAY, a date after TODAY read as
  TODAY (R-E1-38), and the row prefix (the cursor marker, then two spaces) and
  truncation at the rail's width (48 cells, the same Rich
  `Text.truncate(width, overflow="ellipsis")` `rail_rows` uses);
* the `then → <destination>` row (R-E1-37), built with the shipped `hit_text`;
* the capture header with its ` · <W> waiting` token (R-E1-33), built from the
  shipped `capture_head` by inserting the token right after the note count;
* the undo record's `blocked` field (R-E1-34) and the equality the shipped
  `_unchanged` gets wrong.

TODAY is the frozen 2026-12-11 (a Friday). Every date, day count, rail label,
cut row and header here is computed, never typed. The title, the handle
tokeniser and the control rule come from the shipped modules — nothing under
`taskboard/` is edited.
Run from `.dev-flow/2026-12-11-batch-02/incD3` with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py`.
HOME is forced to a throwaway folder before any `taskboard` import.
"""
import json
import os
import sys
import tempfile
from collections import Counter
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="incd3-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))   # the repository root

from rich.text import Text                                   # noqa: E402

from taskboard import app as app_module                      # noqa: E402
from taskboard import inbox as inbox_module                  # noqa: E402
from taskboard.inbox import DumpOutcome, note_task           # noqa: E402
from taskboard.models import Task, strip_controls            # noqa: E402
from taskboard.suggest import Doc, Hit, WORD_RE              # noqa: E402

TODAY = date(2026, 12, 11)                 # a Friday (the requirements' frozen TODAY)
RAIL_WIDTH = 48                            # `rail_rows(..., 48 if wide else ...)`, app.py:1779
WAIT_SEEN_MAX = 1_000                      # R-E1-14
assert TODAY.weekday() == 4, "TODAY must be a Friday"


def mon_d(d: date) -> str:
    """`<Mon D>`: three-letter month, day without a leading zero."""
    return f"{d:%b} {d.day}"


def seen(d: date) -> date:
    """R-E1-38: a first-seen date after TODAY reads as TODAY."""
    return TODAY if d > TODAY else d


def days_since(first_seen: date) -> int:
    """The whole days from `first_seen` to TODAY; 0 for TODAY or any later day."""
    return (TODAY - seen(first_seen)).days


def day_word(n: int) -> str:
    return "day" if n == 1 else "days"


def label(who: str, first_seen: date) -> str:
    when = seen(first_seen)
    n = days_since(when)
    return f"⧗ waiting on {who} · since {mon_d(when)} ({n} {day_word(n)})"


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


def stub_hit(project: str, project_colour: str, board: str, score: float) -> Hit:
    """A project Hit with the four fields `hit_text` reads (a plain input)."""
    doc = Doc(lane=0, board_name=board, board_colour="sky", board_path=Path("/b/board.json"),
              project_id="pe", project_name=project, project_colour=project_colour,
              position=0, tf=Counter(), vec={}, norm=1.0)
    return Hit(doc=doc, score=score, why=["presupuesto"])


LONG_WHO = "the signed quote from the vendor, with the taxes already included"
assert len(LONG_WHO) > RAIL_WIDTH - 3, "the truncation example must be wider than the rail"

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
                 "wait @maria\nmañana",
                 "  wait @maria",
                 "Pagar\nimg: recibo.png\nwait: pay\x07 now",
                 "Comprar un regalo\npara mi sobrina")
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

# the `then →` row (R-E1-37) and the change `alt+o` shows (R-E1-39)
o["then_row"] = {
    "hit": then_row(stub_hit("Eval harness", "blue", "Client A", 0.91)),
    "cursor": then_row(stub_hit("Eval harness", "blue", "Client A", 0.91), True),
    "other": then_row(stub_hit("Pilot rollout", "indigo", "Client A", 0.58)),
    "new": then_row(None),
}
assert o["then_row"]["new"] == "   then → + new project", o["then_row"]["new"]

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

# the undo record (R-E1-34): the shipped `entry_for` plus the `blocked` field
undo_task = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
                 notes="wait @maria", id="t0000001", blocked=True,
                 created="2026-12-11T12:00:00")
undo_out = DumpOutcome(True, undo_task, "pe", "Eval harness", False, [], [], None)
o["undo_entry"] = dict(
    inbox_module.entry_for(undo_out, "Confirmar el presupuesto\nwait @maria",
                           Path("/home/boards/client-a/board.json"),
                           datetime(2026, 12, 11, 12, 0)),
    blocked=undo_task.blocked,
)

# the equality `_unchanged` runs (R-E1-34): the shipped expected task leaves
# `blocked` off, the ruled one carries the record's state
actual = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
              notes="wait @maria", id="t0000001", created=None, blocked=True)
expected_ship = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
                     notes="wait @maria", id="t0000001", created=actual.created)
expected_ruled = Task("Confirmar el presupuesto", project_id="pe", phase="Backlog",
                      notes="wait @maria", id="t0000001", created=actual.created, blocked=True)
o["unchanged"] = {
    "ship_equal": asdict(actual) == asdict(expected_ship),
    "ruled_equal": asdict(actual) == asdict(expected_ruled),
    "actual_blocked": actual.blocked,
}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
