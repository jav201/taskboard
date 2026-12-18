"""incP3 (keep, undo, the quit question, `Q`) — every computed example of `01-requirements.md`.

Run from anywhere with the project interpreter:

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-18-batch-01/incP3/examples/compute_examples.py

- It IMPORTS incP2's script (`incP2/examples/compute_examples.py`) as a module: the engine
  (taskboard.plan when it exists, else P1's mirror, executed), P1's round fixture, the
  scenarios and the formats are P2's, so nothing is restated. Importing it writes nothing (P2's
  script writes only as `__main__`). A throwaway HOME is forced by P2's script before any
  `taskboard` import; this script writes only `examples.json` beside itself.
- TODAY is frozen at Friday 2026-12-18 (P2's `TODAY`); the clock is never read.
- The README rows are computed from PR #12's README, read with the read-only
  `git show origin/docs/readme-reference:README.md` (R-E3-B8-2); no git command changes state.
- Record ids are fresh (`models._new_id`), so the examples record the records' SHAPE (keys,
  names, dates, solo, task titles and their stage by index), never an id.
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True                     # no __pycache__ beside incP2's script
HERE = Path(__file__).resolve().parent
P2_SCRIPT = HERE.parents[1] / "incP2" / "examples" / "compute_examples.py"
_spec = importlib.util.spec_from_file_location("incP2_examples", P2_SCRIPT)
P2 = importlib.util.module_from_spec(_spec)
sys.modules["incP2_examples"] = P2
_spec.loader.exec_module(P2)                       # computes P2's OUT; writes nothing

from taskboard import dates, entries, keymap, models, views  # noqa: E402

REPO = P2.REPO
TODAY, ENG, DEV, OPS, CAL = P2.TODAY, P2.ENG, P2.DEV, P2.OPS, P2.CAL
day, md, plural = P2.day, P2.md, P2.plural
OUT: dict = {"provenance": {"engine": P2.ENGINE, "p2_script": "incP2/examples/compute_examples.py",
                            "taskboard_file": P2.taskboard.__file__, "today": TODAY.isoformat(),
                            "base": P2.OUT["provenance"]["base"]}}

# =============================================================================
# 1. the keep: P1's records for the planned project (I-P1-6, item (m)), the outcome, the due date
# =============================================================================
PHASE = DEV.phases[0]                                       # item (b): the board's first phase
OUT["phase"] = {"board_phases": list(DEV.phases), "first": PHASE}


def records(text: str, board="Desarrollo", pid="p-globex"):
    pt, sizes, sch = P2.run(text, board)
    stages, tasks = ENG.plan_records(sch, pid, P2.BOARDS[board].phases[0])
    return pt, sch, stages, tasks


def shape(stages, tasks) -> dict:
    index = {s["id"]: i for i, s in enumerate(stages)}
    return {"stage_keys": [list(s.keys()) for s in stages],
            "stages": [{k: v for k, v in s.items() if k != "id"} for s in stages],
            "ids_fresh_8_hex": all(re.fullmatch(r"[0-9a-f]{8}", s["id"]) for s in stages),
            "tasks": [{"title": t.title, "stage_index": index[t.stage], "phase": t.phase,
                       "start_date": t.start_date, "due_date": t.due_date,
                       "created": t.created, "project_id": t.project_id} for t in tasks]}


DUE_SET = " · due set to <Mon D>"
DUE_KEPT = " · its due date <due> kept"


def due_suffix(deadline: date | None, stored) -> tuple[str, bool]:
    """R-OWN-8-2: with a deadline, a project whose due date is None or blank gets the deadline
    (set → ` · due set to <Mon D>`); one that has a due date — even one that does not read as a
    date — keeps it (` · its due date <due> kept`, `<due>` its `<Mon D>`, else the stored text
    through `views._plain_line`, cut to 12 cells). No deadline: no change, no suffix."""
    if deadline is None:
        return "", False
    if stored is None or not str(stored).strip():
        return DUE_SET.replace("<Mon D>", md(deadline)), True
    d = models.parse_iso(stored)
    shown = md(d) if d is not None else views.fit(views._plain_line(stored), 12).rstrip()
    return DUE_KEPT.replace("<due>", shown), False


def outcome(project: str, sch, deadline, stored_due=None) -> str:
    z = max(r.end for r in sch.rows)
    ntasks = sum(len(r.step.tasks) for r in sch.rows)
    head = (f"{project}: {plural(len(sch.rows), 'stage')} and {plural(ntasks, 'task')} planned"
            f" · plan finish {day(z)}")
    return head + due_suffix(deadline, stored_due)[0]


def undo_line(project: str, n_stages: int, n_tasks: int) -> str:
    return (f"Plan undone — {plural(n_stages, 'stage')} and {plural(n_tasks, 'task')} removed "
            f"from {project}")


S = P2.OUT["scenarios"]
_pt, _sch, _st, _tk = records(S["deadline"]["text"])
OUT["keep"] = {
    "deadline": {"text": S["deadline"]["text"], **shape(_st, _tk),
                 "deadline": _pt.deadline.isoformat(),
                 "outcome": outcome("Portal Globex", _sch, _pt.deadline),
                 "due_written": _pt.deadline.isoformat(),
                 "undo": undo_line("Portal Globex", len(_st), len(_tk)),
                 "undo_after_form_delete": undo_line("Portal Globex", len(_st) - 1, len(_tk))},
}
assert len(_st) == 7 and len(_tk) == 2, (len(_st), len(_tk))
assert [t["title"] for t in OUT["keep"]["deadline"]["tasks"]] == ["Mockups",
                                                                  "Revisión con Globex"]
_pt2, _sch2, _st2, _tk2 = records(S["default"]["text"], "Operación", "o-mudanza")
OUT["keep"]["default"] = {"text": S["default"]["text"], **shape(_st2, _tk2),
                          "outcome": outcome("Mudanza de oficina", _sch2, None)}
_pt3, _sch3, _st3, _tk3 = records(S["typed"]["text"])
OUT["keep"]["typed"] = {"outcome": outcome("Portal Globex", _sch3, None)}
OUT["keep"]["due"] = {
    "none": {"stored": None, "suffix": due_suffix(_pt.deadline, None)[0], "set": True,
             "after": _pt.deadline.isoformat(), "undo_restores": None},
    "blank": {"stored": "", "suffix": due_suffix(_pt.deadline, "")[0], "set": True,
              "after": _pt.deadline.isoformat(), "undo_restores": ""},
    "has_one": {"stored": "2027-04-30", "suffix": due_suffix(_pt.deadline, "2027-04-30")[0],
                "set": False, "after": "2027-04-30"},
    "unreadable": {"stored": "someday", "suffix": due_suffix(_pt.deadline, "someday")[0],
                   "set": False, "after": "someday"},
    "no_deadline": {"stored": None, "suffix": due_suffix(None, None)[0], "set": False,
                    "after": None},
    "form_changed_after_keep": {"written": _pt.deadline.isoformat(), "form": "2027-05-14",
                                "after_undo": "2027-05-14"},
}
OUT["undo_entry"] = {"shape": {"plan": {"project_id": "p-globex", "stage_ids": "[7 ids]",
                                        "task_ids": "[2 ids]", "due_set": True,
                                        "due_before": None,
                                        "due_written": _pt.deadline.isoformat()}},
                     "stage_ids": len(_st), "task_ids": len(_tk)}

# =============================================================================
# 2. the refusals (P1's messages verbatim) and the copy
# =============================================================================
_bad = ENG.read_plan("Diseño\nby banana", TODAY)
_three = ENG.read_plan("Diseño\nby banana\nQA 0\n- \x00\nQA ~5", TODAY)
_33 = ENG.read_plan("\n".join(f"Etapa {k} 1" for k in range(1, 34)), TODAY)
_32 = ENG.read_plan("\n".join(f"Etapa {k} 1" for k in range(1, 33)), TODAY)
OUT["copy"] = {
    "outcome": "<project>: <S> stage(s) and <T> task(s) planned · plan finish <Ddd Mon D>",
    "due_set": DUE_SET, "due_kept": DUE_KEPT,
    "undo": "Plan undone — <S> stage(s) and <T> task(s) removed from <project>",
    "keep_problem": "Nothing kept — line <n>: <message>",
    "keep_problem_more": "Nothing kept — line <n>: <message> (and <k> more lines not read)",
    "keep_empty": "Nothing kept — the plan has no stages yet.",
    "keep_project_changed": "Nothing kept — <project> is gone, archived or has stages now.",
    "save_failed": "Could not save the board: <reason>",
    "refuse_lens_new": "New project works on one board — esc leaves the lens first.",
    "quit_one": "A plan draft waits for <project> — quit anyway?",
    "quit_many": "<n> plan drafts wait (<project>, <project>, …) — quit anyway?",
    "quit_confirm": "Quit",
    "notice_title": "Plan",
}
OUT["copy_examples"] = {
    "keep_problem": f"Nothing kept — line {_bad.problems[0][0]}: {_bad.problems[0][1]}",
    "keep_problem_more": (f"Nothing kept — line {_three.problems[0][0]}: {_three.problems[0][1]}"
                          f" (and {len(_three.problems) - 1} more lines not read)"),
    "keep_problem_more_text": "Diseño\nby banana\nQA 0\n- \x00\nQA ~5",
    "keep_33": f"Nothing kept — line {_33.problems[0][0]}: {_33.problems[0][1]}",
    "keep_32_problems": len(_32.problems),
    "save_failed": f"Could not save the board: {PermissionError(13, 'Permission denied')}",
    "keep_project_changed": "Nothing kept — Portal Globex is gone, archived or has stages now.",
}
assert _33.problems[0][0] == 33 and len(_32.problems) == 0, (_33.problems, _32.problems)
assert len(_three.problems) == 3, _three.problems

# =============================================================================
# 3. the quit question (R-OWN-8-3) and the waiting draft (E3-P2-2, the conductor's definition)
# =============================================================================
QUIT_NAMES_MAX = 3


def quit_question(names: list[str]) -> str | None:
    if not names:
        return None
    if len(names) == 1:
        return f"A plan draft waits for {views._plain_line(names[0])} — quit anyway?"
    shown = [views._plain_line(n) for n in names[:QUIT_NAMES_MAX]]
    more = ", …" if len(names) > QUIT_NAMES_MAX else ""
    return f"{len(names)} plan drafts wait ({', '.join(shown)}{more}) — quit anyway?"


def waits(text: str, kept: str | None) -> bool:
    """A draft waits when its text, outer whitespace ignored, is not empty and differs from its
    settled text: the text of the project's last keep that `u` has not undone, else the empty
    text the Plan first opened with."""
    t = text.strip()
    return bool(t) and t != (kept or "").strip()


T = S["typed"]["text"]
CASES = {
    "never_typed": ("", None),
    "blank_lines_only": ("\n  \n", None),
    "typed_unkept": (T, None),
    "kept_unchanged": (T, T),
    "kept_then_edited": (T + "\nQA final", T),
    "kept_then_undone": (T, None),
    "kept_then_cleared": ("", T),
    "trailing_space_only": (T + "  \n", T),
}
OUT["waiting"] = {k: {"text": a, "kept": b, "waits": waits(a, b)} for k, (a, b) in CASES.items()}
OUT["quit"] = {
    "one": quit_question(["Portal Globex"]),
    "two": quit_question(["Portal Globex", "Mudanza de oficina"]),
    "four": quit_question(["Portal Globex", "Mudanza de oficina", "Campaña Q2", "Eterno"]),
    "hostile_name": quit_question(["Acme\nX\tY"]),
    "names_max": QUIT_NAMES_MAX,
    "order": "the drafts' insertion order in `plan_drafts` (the order they were first typed)",
    "keys": [["y", "quit"], ["n / esc", "cancel"], ["⇥", "the buttons"]],
}

# =============================================================================
# 4. `Q` New project: the seat, the help, the key delivery, the strings, the README
# =============================================================================
OUT["seat"] = {
    "Q": {"keys": "Q", "show": "Q", "action": "add_project", "label": "New proj", "bar": False,
          "views": None},
    "p": P2.OUT["seat"]["p"],
    # R-E4-B8-14/23: the seat before this increment, read from P2's base (read-only git show)
    "Q_free_before": all(k.keys != "Q" for k in P2.BASE_KEYMAP.KEYMAP),
}
assert OUT["seat"]["Q_free_before"]
_after_p2 = P2.OUT["help_global"]["after_p2"]
_after = []
for e in _after_p2:
    _after += ["p Plan", "Q New proj"] if e == "p Plan" else [e]
OUT["help_global"] = {"after_p2": _after_p2, "after_p3": _after, "rows": {}}
for _w in (36, 40, 56, 60, 69, 76, 96, 97, 103, 116, 156, 192):
    OUT["help_global"]["rows"][str(_w)] = {
        "after_p2": len(P2.global_lines(_after_p2, _w)), "after_p3": len(P2.global_lines(_after, _w))}
OUT["help_global"]["after_p3_76"] = P2.global_lines(_after, 76)
OUT["help_global"]["grows"] = sorted(int(w) for w, v in OUT["help_global"]["rows"].items()
                                     if v["after_p3"] > v["after_p2"])
OUT["help_global"]["screens"] = ["80x24", "110x24", "118x30"]
OUT["key_delivery"] = {"Q": {"legacy": ["Q", P2.parse("Q")], "kitty": ["Q", P2.parse("Q")]}}

# the product strings that name `p` as the new-project key (E3-P2-4): the law's pattern
LAW = re.compile(r"press '?p'? to add|then p to add|'p' to add")
_hits = []                     # on the increment base (R-E4-B8-14/23: read-only git show)
for _name in (n for n in P2.base_names("taskboard") if n.endswith(".py")):
    for no, line in enumerate(P2.base_source(f"taskboard/{_name}").splitlines(), 1):
        if LAW.search(line):
            _hits.append(f"taskboard/{_name}:{no}")
OUT["law"] = {"pattern": LAW.pattern, "hits_on_base": _hits,
              "modals_string": {"before": "No projects yet — press esc, then p to add one.",
                                "after": "No projects yet — press esc, then Q to add one.",
                                "site": "modals.ProjectPicker._reload"},
              "views_strings": "P2's LLR-5840.7 (views.py is P2's file)"}
assert len(_hits) == 3, _hits

# the shipped tests that press `p` for the new-project form (E4 changes each to `Q`)
_P_PRESS = re.compile(r"""press\([^)]*["']p["'][,)]""")
_press_hits = []               # on the increment base (R-E4-B8-14/23: read-only git show)
for _name in (n for n in P2.base_names("tests") if n.endswith(".py")):
    for no, line in enumerate(P2.base_source(f"tests/{_name}").splitlines(), 1):
        if _P_PRESS.search(line) or (_name == "test_emoji_picker.py" and '("p", ProjectModal)' in line):
            _press_hits.append(f"tests/{_name}:{no}")
OUT["tests_pressing_p"] = {
    "grep": _press_hits,
    "not_new_project": ["tests/test_present_html_export.py:146", "tests/test_report_export_app.py:213",
                        "tests/test_report_export_app.py:311", "tests/test_report_export_app.py:322",
                        "tests/test_report_export_app.py:330", "tests/test_report_export_app.py:366",
                        "tests/test_report_export_app.py:375"],
    "not_new_project_why": "the `H` dialog's scope key `p` (E3-P2-18 checked 311 and 330; the "
                           "others pass `p` after `H` in the same call)",
    "law_tests": ["tests/test_keymap.py:66 GLOBAL_ACTIONS gains `plan`",
                  "tests/test_project_tags.py:329-334 `Q` → add_project, `p` → plan"],
}

# the README of PR #12 (R-E3-B8-2): the `## Keys` table rows, the Key Reference cell, the prose
_REF = "origin/docs/readme-reference"
_readme = subprocess.run(["git", "-C", str(REPO), "show", f"{_REF}:README.md"], check=True,
                         capture_output=True, text=True, encoding="utf-8").stdout
_sha = subprocess.run(["git", "-C", str(REPO), "rev-parse", _REF], check=True,
                      capture_output=True, text=True).stdout.strip()
ROW_OLD = "| `p` / `P` | Projects | Add a project / manage projects |"
ROWS_NEW = ["| `p` | Plan | On a project without stages, in the kanban: type its stages one per "
            "line; each line's bar is drawn beside it. `ctrl+s` keeps them (one `u` undoes); "
            "with `by <day>` the project's due date is set when it has none. `esc` closes and "
            "the draft waits for the session; `q` asks first while a draft waits |",
            "| `Q` / `P` | Projects | Add a project / manage projects |"]
REF_OLD = "| `p` / `P` / `f` | Add project / Manage projects / Phases |"
REF_NEW = "| `p` / `Q` / `P` / `f` | Plan / Add project / Manage projects / Phases |"
PROSE_OLD = "- **Projects.** `p` adds one; `P` manages them"
PROSE_NEW = "- **Projects.** `Q` adds one; `P` manages them"
_keys_at = _readme.index("\n## Keys\n")
_keys_end = _readme.index("\n## ", _keys_at + 1)
assert _readme.count(ROW_OLD) == 1 and _keys_at < _readme.index(ROW_OLD) < _keys_end
assert _readme.count(REF_OLD) == 1 and _readme.count(PROSE_OLD) == 1
OUT["readme"] = {"ref": _REF, "sha": _sha, "keys_table_heading": "## Keys",
                 "row_replaced": ROW_OLD, "rows": ROWS_NEW,
                 "key_reference_cell": {"before": REF_OLD, "after": REF_NEW},
                 "projects_prose": {"before": PROSE_OLD, "after": PROSE_NEW},
                 "teaches_p_for_new_project_before": sum(_readme.count(x) for x in
                                                         (ROW_OLD, REF_OLD, PROSE_OLD))}


def write() -> Path:
    path = HERE / "examples.json"
    path.write_text(json.dumps(OUT, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print("engine:", P2.ENGINE)
    print("readme:", _REF, _sha)
    print("wrote", write())
