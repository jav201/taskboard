"""Append-only action log sidecar for a board (batch 2026-12-18-batch-02, R1).

Every recorded change is written to ``<board_dir>/history.jsonl`` as one line of
ASCII-only JSON: a phase move or a birth in today's legacy shape
``{task, from, to, at}``, every other change as a *kind line*
``{"kind": ..., ..., "at": ...}`` (fourteen kinds, ``KIND_KEYS``).

The one recording seat is the board write (``models.Board.save`` and
``save_atomic`` call ``Board._log_write``): ``snapshot`` takes the tracked state
of a board, ``changes`` is the pure difference between two states and
``append_records`` writes a write's records with one open and one write. The
writer and both readers never raise: a refusal or a failure is passed through
``note_failure`` (``HISTORY_ERROR``, ``LAST_FAILURE``, ``FAILURES``) and the
board mutation always wins.

Two views of the reader: ``read(path)`` gives today's phase records to the
flow view and the added list, an unchanged file served from ``MEMO``;
``read(path, every_kind=True)`` gives every valid record in the pinned shapes
(R2's input). Nothing here touches the network or a process.
"""

from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

HISTORY_ERROR: str | None = None     # None after a successful append (shipped meaning)
LAST_FAILURE: str | None = None      # the latest refusal's or failure's text; never cleared
FAILURES: int = 0                    # refusals and failures counted in this process
STOPPED: dict[str, int] = {}         # history path -> its size at the cap refusal
MEMO: dict[str, tuple] = {}          # history path -> (size, mtime_ns, records, skipped)

ID_MAX = 64
TEXT_MAX = 200
CAP_BYTES = 32 * 1024 * 1024
READ_MAX = 64 * 1024 * 1024
LINE_MAX = 65_536
KIND_PREFIX = '{"kind":'
FULL_MESSAGE = ("history.jsonl is full (32 MiB): this change was not logged \u2014 rename "
                "the file to start a new log. The board is saved.")
STAGE_FIELDS = ("name", "start", "end", "state", "solo")
KIND_KEYS = {
    "phase": ("kind", "task", "project", "from", "to"),
    "date": ("kind", "task", "project", "field", "from", "to"),
    "blocked": ("kind", "task", "project", "from", "to"),
    "project": ("kind", "task", "project", "from", "to"),
    "stage": ("kind", "task", "project", "from", "to"),
    "deleted": ("kind", "task", "project", "from", "to"),
    "board": ("kind", "task", "project", "from", "to"),
    "project_date": ("kind", "project", "field", "from", "to"),
    "status": ("kind", "project", "from", "to"),
    "stage_added": ("kind", "project", "stage", "from", "to"),
    "stage_removed": ("kind", "project", "stage", "from", "to"),
    "stage_changed": ("kind", "project", "stage", "field", "from", "to"),
    "entry_added": ("kind", "project", "stage", "entry", "parent", "from", "to"),
    "entry_removed": ("kind", "project", "stage", "entry", "parent", "from", "to"),
}
KINDS = {k: keys + ("at",) for k, keys in KIND_KEYS.items()}

_BAD_ID = re.compile("[\x00-\x1f\x7f-\x9f]")
_LOCK_TIMEOUT = 5.0
_LOCK_OFFSET = 0x4000_0000  # 1 GiB: past 64 MiB READ_MAX, below 2 GiB long (never blocks readers)
_LOCKER = None       # test seam for simulating Windows msvcrt.locking on POSIX (R-CI-B9-1)


def _lock_win(f, locker=None) -> bool:
    """Serialize cross-process appends on Windows (`os.name == 'nt'`), where UCRT
    emulates `a+b` with non-atomic `SetFilePointer(END) + WriteFile` (TC-7136,
    CI run 50834369625, R-CI-B9-1). Locks 1 byte at `_LOCK_OFFSET` on the
    already-open file handle so no extra file or open is made, concurrent
    readers on bytes 0..EOF never collide with Windows mandatory locks, and the
    OS releases on process exit."""
    if locker is None:
        if os.name != "nt":
            return False
        import msvcrt
        locker = msvcrt
    fd = f.fileno()
    deadline = time.monotonic() + _LOCK_TIMEOUT
    delay = 0.0005
    while True:
        f.seek(_LOCK_OFFSET, os.SEEK_SET)
        try:
            locker.locking(fd, locker.LK_NBLCK, 1)
            return True
        except OSError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(delay)
            delay = min(delay * 2, 0.02)


def _unlock_win(f, locker=None) -> None:
    if locker is None:
        import msvcrt
        locker = msvcrt
    try:
        f.seek(_LOCK_OFFSET, os.SEEK_SET)
        locker.locking(f.fileno(), locker.LK_UNLCK, 1)
    except OSError:
        pass


def history_path(board_path: str | Path) -> Path:
    """Sidecar path: ``history.jsonl`` beside the board JSON file."""
    return Path(board_path).parent / "history.jsonl"


def now() -> datetime:
    """The log's one clock seam: read once per board write."""
    return datetime.now()


def note_failure(text: str) -> None:
    """The one seat of every refusal and failure (counted, last text kept)."""
    global HISTORY_ERROR, LAST_FAILURE, FAILURES
    try:
        HISTORY_ERROR = text
        LAST_FAILURE = text
        FAILURES += 1
    except Exception:       # pragma: no cover - never raises
        pass


def _failure(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"


# ---- value rules -------------------------------------------------------------
def _recordable(v) -> bool:
    return isinstance(v, str) and 1 <= len(v) <= ID_MAX and not _BAD_ID.search(v)


def _id_or_none(v):
    return v if _recordable(v) else None


def _day(v):
    from . import models
    d = models.parse_iso(v) if isinstance(v, str) else None
    return d.isoformat() if d is not None else None


def _text(v):
    from . import models
    return models.strip_controls(v)[:TEXT_MAX] if isinstance(v, str) else None


# ---- the tracked state ---------------------------------------------------------
def _stage_key(raw):
    if not isinstance(raw, list):
        return type(raw).__name__
    return tuple((s.get("id"), s.get("name"), s.get("start"), s.get("end"), s.get("state"),
                  s.get("closed"), s.get("solo")) if isinstance(s, dict) else None
                 for s in raw)


def _entry_key(raw):
    if not isinstance(raw, list):
        return type(raw).__name__
    return tuple((item.get("id"), item.get("kind"), item.get("at"), item.get("stage"),
                  item.get("parent")) if isinstance(item, dict) else None for item in raw)


def snapshot(board) -> dict:
    """The tracked state of ``board`` as raw keys, nothing normalised.

    ``tasks``: per task holding a recordable id (its first holder) the tuple
    (project, phase, start, due, blocked, stage) as stored. ``projects``: per
    project holding a recordable id (its first holder) the stored stages and
    entries as tuples and the raw (start, due, status). Never raises: any
    exception is noted and the empty state returned."""
    try:
        tasks: dict = {}
        projects: dict = {}
        for t in board.tasks:
            tid = t.id
            if _recordable(tid) and tid not in tasks:     # an unhashable id never hashed
                tasks[tid] = (t.project_id, t.phase, t.start_date, t.due_date,
                              bool(t.blocked), t.stage)
        for p in board.projects:
            pid = p.id
            if _recordable(pid) and pid not in projects:
                extra = p.extra if isinstance(p.extra, dict) else {}
                projects[pid] = (_stage_key(getattr(p, "stages", None)),
                                 _entry_key(extra.get("entries")),
                                 (p.start_date, p.due_date, p.status))
        return {"tasks": tasks, "projects": projects}
    except Exception as exc:
        note_failure(_failure(exc))
        return {"tasks": {}, "projects": {}}


def _project_values(raw):
    from . import models
    start, due, status = raw
    return {"start": _day(start), "due": _day(due),
            "status": status if status in models.PROJECT_STATUSES else None}


def _task_values(raw):
    from . import models
    project, phase, start, due, blocked, stage = raw
    return {"phase": phase if isinstance(phase, str) else None, "start": _day(start),
            "due": _day(due), "blocked": blocked, "project": _id_or_none(project),
            "stage": models.normalise_stage_id(stage)}


def _stages_of(key):
    from . import models
    if not isinstance(key, tuple):
        return {}
    raw = [dict(zip(("id", "name", "start", "end", "state", "closed", "solo"), k))
           for k in key if k is not None]
    out = {}
    for st in models.normalise_stages(raw):
        out[st["id"]] = {"name": _text(st["name"]), "start": st["start"], "end": st["end"],
                         "state": st["state"], "solo": st.get("solo") is True}
    return out


class _Holder:
    def __init__(self, entries):
        self.extra = {"entries": entries}


def _entries_of(key):
    from . import entries
    if not isinstance(key, tuple):
        return {}
    raw = [dict(zip(("id", "kind", "at", "stage", "parent"), k)) if k is not None else 0
           for k in key]
    out = {}
    for e in entries.project_entries(_Holder(raw)):
        if _recordable(e.id):
            out[e.id] = {"kind": e.kind, "stage": _id_or_none(e.stage),
                         "parent": _id_or_none(e.parent)}
    return out


def changes(before: dict, after: dict) -> list[dict]:
    """The records between two states, pure, in the fixed order: per task in board
    order its phase, start, due, blocked, project and stage; then per project in
    board order its start and due (``project_date``), status, removed, added and
    changed stages and added and removed entries. Only objects held in both states
    are compared and values are read only where the raw keys differ."""
    out: list[dict] = []
    old_tasks = before["tasks"]
    for tid, raw in after["tasks"].items():
        old = old_tasks.get(tid)
        if old is None or old == raw:
            continue
        was, now_ = _task_values(old), _task_values(raw)
        pid = now_["project"]
        if was["phase"] != now_["phase"] and isinstance(now_["phase"], str):
            out.append({"kind": "phase", "task": tid, "project": pid,
                        "from": was["phase"], "to": now_["phase"]})
        for f in ("start", "due"):
            if was[f] != now_[f]:
                out.append({"kind": "date", "task": tid, "project": pid, "field": f,
                            "from": was[f], "to": now_[f]})
        if was["blocked"] != now_["blocked"]:
            out.append({"kind": "blocked", "task": tid, "project": pid,
                        "from": was["blocked"], "to": now_["blocked"]})
        if was["project"] != now_["project"]:
            out.append({"kind": "project", "task": tid, "project": pid,
                        "from": was["project"], "to": now_["project"]})
        if was["stage"] != now_["stage"]:
            out.append({"kind": "stage", "task": tid, "project": pid,
                        "from": was["stage"], "to": now_["stage"]})
    old_projects = before["projects"]
    for pid, (skey, ekey, fkey) in after["projects"].items():
        old = old_projects.get(pid)
        if old is None:
            continue
        if old[2] != fkey:
            was_p, now_p = _project_values(old[2]), _project_values(fkey)
            for f in ("start", "due"):
                if was_p[f] != now_p[f]:
                    out.append({"kind": "project_date", "project": pid, "field": f,
                                "from": was_p[f], "to": now_p[f]})
            if (was_p["status"] != now_p["status"] and was_p["status"] is not None
                    and now_p["status"] is not None):
                out.append({"kind": "status", "project": pid, "from": was_p["status"],
                            "to": now_p["status"]})
        if old[0] != skey:
            was_s, now_s = _stages_of(old[0]), _stages_of(skey)
            for sid, st in was_s.items():
                if sid not in now_s:
                    out.append({"kind": "stage_removed", "project": pid, "stage": sid,
                                "from": dict(st), "to": None})
            for sid, st in now_s.items():
                if sid not in was_s:
                    out.append({"kind": "stage_added", "project": pid, "stage": sid,
                                "from": None, "to": dict(st)})
            for sid, st in now_s.items():
                o = was_s.get(sid)
                if o is None:
                    continue
                for f in STAGE_FIELDS:
                    if o[f] != st[f]:
                        out.append({"kind": "stage_changed", "project": pid, "stage": sid,
                                    "field": f, "from": o[f], "to": st[f]})
        if old[1] != ekey:
            was_e, now_e = _entries_of(old[1]), _entries_of(ekey)
            for eid, e in now_e.items():
                if eid not in was_e:
                    out.append({"kind": "entry_added", "project": pid, "stage": e["stage"],
                                "entry": eid, "parent": e["parent"], "from": None,
                                "to": e["kind"]})
            for eid, e in was_e.items():
                if eid not in now_e:
                    out.append({"kind": "entry_removed", "project": pid, "stage": e["stage"],
                                "entry": eid, "parent": e["parent"], "from": e["kind"],
                                "to": None})
    return out


def deleted(task, back: bool = False) -> dict:
    """A ``deleted`` record: phase -> null, or with ``back`` (an undo putting it
    back) null -> phase."""
    rec = {"kind": "deleted", "task": task.id, "project": _id_or_none(task.project_id),
           "from": task.phase, "to": None}
    if back:
        rec["from"], rec["to"] = None, task.phase
    return rec


def rephase(baseline: dict, moves: dict) -> None:
    """Move the baseline with a phase rename or deletion, so the tasks it moves
    are not read as phase moves. Never raises: a failure is noted and the
    baseline emptied."""
    try:
        tasks = baseline["tasks"]
        for tid, phase in moves.items():
            held = tasks.get(tid)
            if held is not None:
                tasks[tid] = (held[0], phase) + tuple(held[2:])
    except Exception as exc:
        note_failure(_failure(exc))
        try:
            baseline["tasks"], baseline["projects"] = {}, {}
        except Exception:
            pass


# ---- the writer ------------------------------------------------------------------
def _finish(records, undo: bool, at: str) -> list[dict]:
    """Each record as written: a phase change no undo made and a record with no
    ``kind`` (a birth) in the legacy shape, every other one as a kind line with
    exactly its table keys, ``undo`` before ``at``, ``at`` last. The id rules hold for every
    record handed in (E5-B9-1): one whose task is not a recordable id is not written
    (LLR-5911.7), and a project that is not one is written as null (LLR-5911.8)."""
    out = []
    for r in records:
        if "task" in r and not _recordable(r["task"]):
            continue
        own = r.get("at")
        if "kind" not in r:
            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": own or at})
            continue
        kind = r["kind"]
        if kind == "phase" and not undo:
            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": at})
            continue
        rec = {k: r[k] for k in KIND_KEYS[kind] if k in r}
        if "project" in rec:
            rec["project"] = _id_or_none(rec["project"])
        if kind == "board":
            rec["from"], rec["to"] = _text(rec.get("from")), _text(rec.get("to"))
        if undo:
            rec["undo"] = True
        rec["at"] = own or at
        out.append(rec)
    return out


def append_records(board_path, records, undo: bool = False) -> int:
    """Append all ``records`` of one board write with one open and one write.

    Each line is ASCII-only JSON ending in LF. Refused (nothing written, the
    failure noted, 0 returned) when it would pass 32 MiB or the log is stopped;
    any exception is noted and 0 returned. Returns the count written."""
    global HISTORY_ERROR
    if not records:
        return 0
    try:
        at = now().isoformat(timespec="seconds")
        finished = _finish(records, undo, at)
        if not finished:
            return 0
        data = "".join(json.dumps(r, ensure_ascii=True) + "\n"
                       for r in finished).encode("ascii")
        path = history_path(board_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        key = str(path)
        with open(path, "a+b") as f:
            locked = _lock_win(f, _LOCKER)
            try:
                f.seek(0, os.SEEK_END)
                size = f.tell()
                lead = b""
                if size:
                    f.seek(-1, os.SEEK_END)
                    if f.read(1) != b"\n":
                        lead = b"\n"
                if size + len(lead) + len(data) > CAP_BYTES or (
                        key in STOPPED and size >= STOPPED[key]):
                    STOPPED[key] = min(size, STOPPED.get(key, size))
                    note_failure(FULL_MESSAGE)
                    return 0
                f.seek(0, os.SEEK_END)
                f.write(lead + data)
                if locked:
                    f.flush()
            finally:
                if locked:
                    _unlock_win(f, _LOCKER)
        STOPPED.pop(key, None)
    except Exception as exc:
        note_failure(_failure(exc))
        return 0
    HISTORY_ERROR = None
    return len(finished)


def append(board_path, record: dict, at: datetime | None = None) -> dict | None:
    """Append one record (today's signature and return value), a thin wrapper
    over ``append_records``: the line record when written, None when refused or
    failed. ``record`` is extended with ``at`` (ISO-8601, second precision)."""
    try:
        line_record = {**record, "at": (at or now()).isoformat(timespec="seconds")}
    except Exception as exc:
        note_failure(_failure(exc))
        return None
    return line_record if append_records(board_path, [line_record]) == 1 else None


# ---- the reader --------------------------------------------------------------------
def _day_ok(v, parse_iso, cache: dict) -> bool:
    if v is None:
        return True
    if not isinstance(v, str):
        return False
    hit = cache.get(v)
    if hit is None:
        d = parse_iso(v)
        hit = d is not None and d.isoformat() == v
        cache[v] = hit
    return hit


def _stage_dict_ok(v, parse_iso, stage_states, day_cache: dict) -> bool:
    return (isinstance(v, dict)
            and isinstance(v.get("name"), str) and len(v.get("name")) <= TEXT_MAX
            and _day_ok(v.get("start"), parse_iso, day_cache)
            and _day_ok(v.get("end"), parse_iso, day_cache)
            and v.get("state") in stage_states
            and isinstance(v.get("solo"), bool))


def _norm_kind(obj, _parse_iso=None, _proj_statuses=None, _stage_states=None,
               _entry_kinds=None, _day_cache=None, _at_cache=None):
    """The every-kind validation: the normalised record, or None (skipped)."""
    if _parse_iso is None:
        from . import entries, models
        _parse_iso = models.parse_iso
        _proj_statuses = models.PROJECT_STATUSES
        _stage_states = models.STAGE_STATES
        _entry_kinds = entries.ENTRY_KINDS
        _day_cache = {}
    at = obj.get("at")
    if not isinstance(at, str):
        return None
    if _at_cache is not None:
        ok_at = _at_cache.get(at)
        if ok_at is None:
            try:
                when = datetime.fromisoformat(at)
                ok_at = when.tzinfo is None
            except ValueError:
                ok_at = False
            _at_cache[at] = ok_at
        if not ok_at:
            return None
    else:
        try:
            when = datetime.fromisoformat(at)
        except ValueError:
            return None
        if when.tzinfo is not None:
            return None
    if "kind" not in obj:
        task = obj.get("task")
        to = obj.get("to")
        frm = obj.get("from")
        if not (isinstance(task, str) and isinstance(to, str)
                and (frm is None or isinstance(frm, str))):
            return None
        return {"kind": "phase", "task": task, "project": None,
                "from": frm, "to": to, "at": at}
    kind = obj.get("kind")
    if not isinstance(kind, str) or kind not in KIND_KEYS:
        return None
    undo = obj.get("undo")
    if undo is not None and undo is not True:
        return None

    f, t_ = obj.get("from"), obj.get("to")
    if kind in ("phase", "date", "blocked", "project", "stage", "deleted"):
        proj = obj.get("project")
        ok = (_recordable(obj.get("task"))
              and ((proj is None and "project" in obj) or _recordable(proj)))
        if not ok:
            return None
        if kind == "phase":                    # only an undo writes a `phase` kind line
            ok = (f is None or isinstance(f, str)) and isinstance(t_, str) and undo is True
        elif kind == "date":
            ok = (obj.get("field") in ("start", "due")
                  and _day_ok(f, _parse_iso, _day_cache)
                  and _day_ok(t_, _parse_iso, _day_cache))
        elif kind == "blocked":
            ok = isinstance(f, bool) and isinstance(t_, bool)
        elif kind in ("project", "stage"):
            ok = (f is None or _recordable(f)) and (t_ is None or _recordable(t_))
        else:
            ok = ((f is None or isinstance(f, str))
                  and (t_ is None or isinstance(t_, str)) and (f is None) != (t_ is None))
    elif kind == "board":
        proj = obj.get("project")
        ok = ((("task" not in obj) or _recordable(obj.get("task")))
              and ((proj is None and "project" in obj) or _recordable(proj))
              and isinstance(f, str) and len(f) <= TEXT_MAX
              and isinstance(t_, str) and len(t_) <= TEXT_MAX)
    elif kind == "project_date":
        ok = (_recordable(obj.get("project")) and obj.get("field") in ("start", "due")
              and _day_ok(f, _parse_iso, _day_cache)
              and _day_ok(t_, _parse_iso, _day_cache))
    elif kind == "status":
        ok = (_recordable(obj.get("project")) and f in _proj_statuses
              and t_ in _proj_statuses)
    elif kind in ("stage_added", "stage_removed"):
        ok = (_recordable(obj.get("project")) and _recordable(obj.get("stage"))
              and ((f is None and _stage_dict_ok(t_, _parse_iso, _stage_states, _day_cache))
                   if kind == "stage_added"
                   else (_stage_dict_ok(f, _parse_iso, _stage_states, _day_cache) and t_ is None)))
    elif kind == "stage_changed":
        fld = obj.get("field")
        ok = _recordable(obj.get("project")) and _recordable(obj.get("stage"))
        if ok:
            if fld == "name":
                ok = (isinstance(f, str) and len(f) <= TEXT_MAX
                      and isinstance(t_, str) and len(t_) <= TEXT_MAX)
            elif fld in ("start", "end"):
                ok = (_day_ok(f, _parse_iso, _day_cache)
                      and _day_ok(t_, _parse_iso, _day_cache))
            elif fld == "state":
                ok = f in _stage_states and t_ in _stage_states
            elif fld == "solo":
                ok = isinstance(f, bool) and isinstance(t_, bool)
            else:
                ok = False
    else:
        st_id = obj.get("stage")
        par = obj.get("parent")
        ok = (_recordable(obj.get("project"))
              and ((st_id is None and "stage" in obj) or _recordable(st_id))
              and _recordable(obj.get("entry"))
              and ((par is None and "parent" in obj) or _recordable(par))
              and ((f is None and t_ in _entry_kinds) if kind == "entry_added"
                   else (f in _entry_kinds and t_ is None)))
    if not ok:
        return None
    out = {k: obj.get(k) for k in KIND_KEYS[kind]}
    for k in ("from", "to"):                   # a stage value: a fresh dict of its five keys
        if isinstance(out[k], dict):
            out[k] = {sk: out[k][sk] for sk in STAGE_FIELDS}
    if undo:
        out["undo"] = True
    out["at"] = at
    return out


def _legacy_ok(obj) -> bool:
    return (isinstance(obj.get("task"), str)
            and (obj.get("from") is None or isinstance(obj.get("from"), str))
            and isinstance(obj.get("to"), str) and isinstance(obj.get("at"), str))


def _read_file(path, every_kind: bool):
    out: list[dict] = []
    skipped = 0
    try:
        with open(path, "rb") as f:
            data = f.read(READ_MAX + 1)
    except OSError:
        return [], 1, False
    rest = len(data) > READ_MAX
    if rest:                                  # whole lines only; the rest is one skipped line
        data = data[:data.rfind(b"\n", 0, READ_MAX) + 1]
    loads = json.loads
    if every_kind:
        from . import entries, models
        parse_iso = models.parse_iso
        proj_statuses = models.PROJECT_STATUSES
        stage_states = models.STAGE_STATES
        entry_kinds = entries.ENTRY_KINDS
        day_cache: dict = {}
        at_cache: dict = {}
    for raw in data.split(b"\n"):
        raw = raw.strip()
        if not raw:
            continue
        if len(raw) > LINE_MAX:
            skipped += 1
            continue
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            skipped += 1
            continue
        if not every_kind and s.startswith(KIND_PREFIX):
            continue
        try:
            obj = loads(s)
        except (ValueError, RecursionError):
            skipped += 1
            continue
        if not isinstance(obj, dict):
            skipped += 1
            continue
        if every_kind:
            n = _norm_kind(obj, parse_iso, proj_statuses, stage_states, entry_kinds,
                           day_cache, at_cache)
            if n is None:
                skipped += 1
            else:
                out.append(n)
        elif _legacy_ok(obj):
            out.append(obj)
        else:
            skipped += 1
    if rest:
        skipped += 1
    return out, skipped, True


def read(board_path, every_kind: bool = False) -> tuple[list[dict], int]:
    """Read the history and count the lines skipped. Never raises.

    With no option: today's phase records (a line beginning ``{"kind":`` is
    passed over uncounted), a file unchanged since the last such read served
    from ``MEMO`` without opening it. With ``every_kind=True``: every valid
    record as an every-kind record (legacy lines as ``phase`` records with
    ``project`` null), a record breaking the table skipped and counted; always
    read from the file. Reads at most the first 64 MiB."""
    try:
        path = history_path(board_path)
        try:
            st = os.stat(path)
        except FileNotFoundError:
            return [], 0
        except OSError:
            return [], 1
        key = str(path)
        hit = None if every_kind else MEMO.get(key)
        if hit is not None and hit[:2] == (st.st_size, st.st_mtime_ns):
            return list(hit[2]), hit[3]
        out, skipped, ok = _read_file(path, every_kind)
        if ok and not every_kind:
            MEMO[key] = (st.st_size, st.st_mtime_ns, out, skipped)
        return list(out), skipped
    except Exception:
        return [], 1
