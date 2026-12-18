"""The entry log of a project's stages (batch 2026-12-17-batch-03, incG2; I-G2-1).

What happens to a stage is logged as dated entries on one line (`E`): a
roadblock, a note, a task, a follow-up or a resolution. Each entry is a JSON
object on its project's record in the board file, under `entries` in
`project.extra`, with the ten keys of `ENTRY_KEYS` in that order; the key is
written only while the project holds at least one entry.

`project_entries(project)` is the ONLY reader: total on any stored value, in
stored order. `open_roadblocks` and `stage_blocked` derive the roadblock state
from the entries; nothing derived is stored. `parse_entry` reads one entry
line, `entry_target` resolves where it lands. Pure: nothing here writes a board
or a file.

Requirements: HLR-5711, HLR-5712, HLR-5714, HLR-5715, HLR-5717; LLR-5711.1-.4,
LLR-5712.1-.3, LLR-5714.1-.4, LLR-5715.1-.3, LLR-5716.4, LLR-5717.1-.2.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from . import dates, models
from .people import fold

# --- constants (examples.json `constants`) -----------------------------------
ENTRIES_MAX = 1000              # a stored list longer than this reads as no entries
ENTRY_FIELD_MAX = 200           # a stored text field is cut to this many characters
STAKEHOLDERS_MAX = 20           # at most this many stakeholders per entry
DEFAULT_FOLLOW_WD = 2           # a new roadblock's default follow-up, in working days
ENTRY_KEYS = ("id", "stage", "kind", "at", "text", "owner", "next",
              "stakeholders", "parent", "task_id")
ENTRY_KINDS = ("roadblock", "note", "task", "followup", "resolved")

# the kind word: exactly one of these, folded (LLR-5714.1, R-E5-4) — the single
# letter, the full Spanish word, the full English word. Any other colon-ended word
# (`Re:`, `No:`) stays text: a prefix match resolved a roadblock by accident.
KIND_WORDS = (
    ("roadblock", ("b", "bloqueo", "roadblock")),
    ("note", ("n", "nota", "note")),
    ("task", ("t", "tarea", "task")),
    ("resolved", ("r", "resuelto", "resolved")),
)

# the fixed English weekday table (never `strftime`, which follows the locale)
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

MESSAGES = {
    "no_target": "select a stage, a task or a roadblock first",
    "resolve_needs_roadblock": "r resolves the SELECTED roadblock: select it first",
    "owner_unknown": "@{raw} is not in the people directory — add them in People (@).",
    "owner_ambiguous": "@{raw} matches more than one person — type more of the name.",
    "owner_many": "One owner per entry — keep one @name.",
    "stake_unknown": "+{raw} is not in the people directory — add them in People (@).",
    "stake_ambiguous": "+{raw} matches more than one person — type more of the name.",
    "stake_many": f"Too many stakeholders — an entry takes at most {STAKEHOLDERS_MAX}.",
    "cue": "b roadblock · n note · t task · r resolve — then what happened; "
           "@owner +stakeholder next <day>",
    "placeholder": "b: el proveedor no entrega la API @maria next fri",
    "save_failure_prefix": "Could not save the board: ",
    "entries_full": f"This project's log is full — it keeps at most {ENTRIES_MAX} entries.",
}

# the undo confirmations (LLR-5719.3); `the log` when the entry's stage is gone
UNDO_TEXTS = {
    "non_task": "Undone — the entry left {stage}.",
    "task": "Undone — the task and its entry left {stage}.",
}
STAGE_GONE = "the log"


@dataclass(frozen=True)
class Entry:
    """One read entry (I-G2-1), the ten stored keys in order."""
    id: str
    stage: str | None
    kind: str
    at: str                             # ISO date
    text: str
    owner: str | None                   # people handle; None = «sin responsable»
    next: str | None                    # ISO date
    stakeholders: tuple[str, ...]
    parent: str | None                  # the roadblock a followup/resolved belongs to
    task_id: str | None                 # the task a `task` entry created


@dataclass(frozen=True)
class Roadblock:
    """One open roadblock (I-G2-1 + R-E1-3 + E3-G2-7): dates as ISO strings."""
    entry: Entry
    opened: str
    last_note: str
    next: str | None
    owner: str | None
    silent_days: int | None


# --- the one reader ---------------------------------------------------------
def _field(value) -> str:
    """A stored string field: controls removed, whitespace collapsed, capped at
    ENTRY_FIELD_MAX and trimmed; "" for a non-str."""
    if not isinstance(value, str):
        return ""
    return " ".join(models.strip_controls(value).split())[:ENTRY_FIELD_MAX].strip()


def _opt(value) -> str | None:
    """An optional stored string field: as `_field`, an empty result None."""
    return _field(value) or None


def _iso(value) -> str | None:
    """A stored ISO date as canonical `YYYY-MM-DD`, None when it does not read."""
    if not isinstance(value, str):
        return None
    day = models.parse_iso(value)
    return day.isoformat() if day is not None else None


def _stored(project):
    """The project's raw stored `entries` value, None when there is none."""
    if project is None or isinstance(project, (str, int, float, bool, list, tuple, dict)):
        return None
    extra = getattr(project, "extra", None)
    return extra.get("entries") if isinstance(extra, dict) else None


def project_entries(project) -> tuple[Entry, ...]:
    """The project's entries in stored order (LLR-5711.2-.4). Total: a value
    that is not a list, or a list over ENTRIES_MAX items, reads as no entries;
    an item that is not an object, has no id, repeats an id, has an unknown
    kind or an unreadable `at` is skipped; every field is coerced. Never raises."""
    try:
        raw = _stored(project)
        if not isinstance(raw, list) or len(raw) > ENTRIES_MAX:
            return ()
        out: list[Entry] = []
        seen: set[str] = set()
        for item in raw:
            if not isinstance(item, dict):
                continue
            ident = _field(item.get("id"))
            kind = item.get("kind")
            at = _iso(item.get("at"))
            if not ident or ident in seen or kind not in ENTRY_KINDS or at is None:
                continue
            seen.add(ident)
            stake: list[str] = []
            raw_st = item.get("stakeholders")
            if isinstance(raw_st, list):
                for h in raw_st:
                    h = _field(h) if isinstance(h, str) else ""
                    if h and h not in stake and len(stake) < STAKEHOLDERS_MAX:
                        stake.append(h)
            out.append(Entry(id=ident, stage=_opt(item.get("stage")), kind=kind, at=at,
                             text=_field(item.get("text")), owner=_opt(item.get("owner")),
                             next=_iso(item.get("next")), stakeholders=tuple(stake),
                             parent=_opt(item.get("parent")),
                             task_id=_opt(item.get("task_id"))))
        return tuple(out)
    except Exception:
        return ()


# --- derived roadblock state --------------------------------------------------
def open_roadblocks(project, today: date) -> tuple[Roadblock, ...]:
    """Every roadblock with no `resolved` child, in stored order (LLR-5712.1-.2).
    `last_note` is the latest `at` of the roadblock and its follow-ups; `next`
    is the `next` of the latest follow-up carrying one (latest `at`, ties by
    stored order — E3-G2-10), else the roadblock's own; `silent_days` counts
    from a passed `next` only while nothing was written since it."""
    es = project_entries(project)
    resolved = {e.parent for e in es if e.kind == "resolved" and e.parent}
    out: list[Roadblock] = []
    for e in es:
        if e.kind != "roadblock" or e.id in resolved:
            continue
        follows = [x for x in es if x.kind == "followup" and x.parent == e.id]
        last_note = max([e.at] + [x.at for x in follows])
        nxt = e.next
        latest = None
        for x in follows:
            if x.next and (latest is None or x.at >= latest.at):
                latest = x
        if latest is not None:
            nxt = latest.next
        due = models.parse_iso(nxt)
        silent = ((today - due).days
                  if due is not None and due < today and last_note < nxt else None)
        out.append(Roadblock(entry=e, opened=e.at, last_note=last_note, next=nxt,
                             owner=e.owner, silent_days=silent))
    return tuple(out)


def stage_blocked(project, stage_id, today: date) -> bool:
    """True exactly when an open roadblock carries `stage_id` and that id names
    a stage of the project (LLR-5712.3). Never raises."""
    try:
        if stage_id is None or stage_id not in {s.id for s in models.project_stages(project)}:
            return False
        return any(rb.entry.stage == stage_id for rb in open_roadblocks(project, today))
    except Exception:
        return False


# --- labels -------------------------------------------------------------------
def mon_d(d: date) -> str:
    """`<Mon D>` from the locale-free month table, the day without a zero."""
    from .views import GRID_MONTHS          # lazy: views may read this module
    return f"{GRID_MONTHS[d.month - 1]} {d.day}"


def day_label(d: date) -> str:
    """`<Weekday> <Mon D>` from the fixed weekday table (never `strftime`)."""
    return f"{WEEKDAYS[d.weekday()]} {mon_d(d)}"


# --- the entry grammar --------------------------------------------------------
def _kind_of(head: str) -> str | None:
    h = fold(head)
    if not h:
        return None
    for kind, words in KIND_WORDS:
        if h in words:
            return kind
    return None


def find_people(query: str, people) -> list:
    """The folded person lookup: an exact handle first; else every person whose
    handle, folded name or a word of the folded name starts with the query."""
    if not isinstance(people, dict):
        return []
    q = fold(query)
    if q in people:
        return [people[q]]
    hits = []
    for handle, p in people.items():
        name = fold(getattr(p, "name", "") or "")
        if (str(handle).startswith(q) or name.startswith(q)
                or any(w.startswith(q) for w in name.split())):
            hits.append(p)
    return hits


def _date_word(words: list[str], today: date) -> date | None:
    """`words` read as one date word, None when they do not read."""
    try:
        return dates.read_date_word(" ".join(words), today)
    except dates.DateWordError:
        return None


def parse_entry(text: str, people, today: date) -> dict:
    """Read one entry line `[kind:] text [@owner] [+stakeholder ...]
    [next <day>] [<day>]` (LLR-5714.1-.3, LLR-5715.1-.2). Returns the cleaned
    line, `kind`, `text`, `owner`, `stakeholders`, `next`/`due` (dates or
    None) and `errors` (the exact refusals, in order). Pure."""
    from .strip import clean_line           # lazy: strip imports this module
    cleaned = clean_line(text or "")
    words = cleaned.split()
    out = {"cleaned": cleaned, "kind": "note", "text": "", "owner": None,
           "stakeholders": [], "next": None, "due": None, "errors": []}
    if words and ":" in words[0]:
        head, _, rest = words[0].partition(":")
        kind = _kind_of(head)
        if kind:
            out["kind"] = kind
            words = ([rest] if rest else []) + words[1:]
    owner_tokens: list[str] = []
    stake_tokens: list[str] = []
    keep: list[str] = []
    i = 0
    while i < len(words):
        w = words[i]
        if w.lower() == "next" and i + 1 < len(words):
            found = None
            for n in (2, 1):
                cand = words[i + 1:i + 1 + n]
                if len(cand) == n and (found := _date_word(cand, today)) is not None:
                    out["next"] = found          # the last readable clause wins
                    i += 1 + n
                    break
            if found is not None:
                continue
            keep.append(w)
            i += 1
            continue
        if w.startswith("@") and len(w) > 1:
            owner_tokens.append(w)
        elif w.startswith("+") and len(w) > 1 and w[1].isalpha():
            stake_tokens.append(w)
        else:
            keep.append(w)
        i += 1

    if len(owner_tokens) > 1:
        out["errors"].append(MESSAGES["owner_many"])
    elif owner_tokens:
        raw = owner_tokens[0][1:]
        hits = find_people(raw, people)
        if not hits:
            out["errors"].append(MESSAGES["owner_unknown"].format(raw=raw))
        elif len(hits) > 1:
            out["errors"].append(MESSAGES["owner_ambiguous"].format(raw=raw))
        else:
            out["owner"] = hits[0].id
    seen: list[str] = []
    for tok in stake_tokens:
        raw = tok[1:]
        hits = find_people(raw, people)
        if not hits:
            out["errors"].append(MESSAGES["stake_unknown"].format(raw=raw))
        elif len(hits) > 1:
            out["errors"].append(MESSAGES["stake_ambiguous"].format(raw=raw))
        elif hits[0].id not in seen:
            seen.append(hits[0].id)
    if len(seen) > STAKEHOLDERS_MAX:
        out["errors"].append(MESSAGES["stake_many"])
    out["stakeholders"] = seen

    if out["kind"] == "task":
        for tail in (2, 1):
            if len(keep) > tail and (due := _date_word(keep[-tail:], today)) is not None:
                out["due"] = due
                keep = keep[:-tail]
                break
    body = " ".join(keep)
    out["text"] = (body[:1].upper() + body[1:]) if body[:1].isalpha() else body
    return out


# --- where an entry lands -----------------------------------------------------
def current_stage(project, today: date):
    """The current stage (LLR-5717.1): the last stage whose start is on or
    before today and whose end is unreadable or on or after today; else the
    first starting after today; else the last; None with no stages."""
    stages = models.project_stages(project)
    if not stages:
        return None
    live = [s for s in stages
            if (st := models.parse_iso(s.start)) is not None and st <= today
            and ((en := models.parse_iso(s.end)) is None or today <= en)]
    if live:
        return live[-1]
    ahead = [s for s in stages
             if (st := models.parse_iso(s.start)) is not None and st > today]
    return ahead[0] if ahead else stages[-1]


def _stage_by_id(project, sid):
    return next((s for s in models.project_stages(project) if s.id == sid), None)


def entry_target(board, selection, today: date):
    """`(project, stage, entry | None)` the selection lands on, or None
    (LLR-5717.1-.2, LLR-5716.4). A selected entry whose stage names no stage of
    its project targets that project with stage None."""
    try:
        if isinstance(selection, tuple) and selection:
            form = selection[0]
            if form == "entry" and len(selection) == 3:
                proj = board.project_by_id(selection[1])
                if proj is None:
                    return None
                ent = next((e for e in project_entries(proj) if e.id == selection[2]), None)
                if ent is None:
                    return None
                return proj, _stage_by_id(proj, ent.stage), ent
            if form == "stage" and len(selection) == 3:
                proj = board.project_by_id(selection[1])
                stage = _stage_by_id(proj, selection[2]) if proj is not None else None
            elif form == "task" and len(selection) == 2:
                task = board.task_by_id(selection[1])
                proj = board.project_by_id(task.project_id) if task is not None else None
                sid = models.task_stage(proj, task) if proj is not None else None
                stage = _stage_by_id(proj, sid) if sid is not None else None
            elif form == "project" and len(selection) == 2:
                proj = board.project_by_id(selection[1])
                stage = current_stage(proj, today) if proj is not None else None
            else:
                return None
        elif selection is None:
            live = [p for p in board.projects if not p.archived]
            if len(live) != 1:
                return None
            proj = live[0]
            stage = current_stage(proj, today)
        else:
            return None
        if proj is None or stage is None:
            return None
        return proj, stage, None
    except Exception:
        return None
