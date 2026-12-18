#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incG2 (batch 2026-12-17-batch-03).

Filled from the dev-flow template (`skills/dev-flow/scripts/mutant_runner_template.py`),
with incG1's harness extensions (several product files per mutant, a fresh HOME per run,
a pristine baseline, NO-TESTS and MUTANT-BROKEN). One mutant per negative control (NC) of
`incG2/01-requirements.md`: the 8 HLR NCs and the 37 LLR NCs. Generated evidence, never
typed by hand.

Variant rule (an NC naming several alternatives gets ONE mutant): the NC's first-named
alternative. When an HLR NC's first alternative restates a defect an LLR mutant of this
battery already realizes, the HLR mutant realizes the same named defect at a different
code site or by a different mechanism (never the same code change twice). HLR-5713's first
alternative "open a modal or a second strip" is split: LLR-5713.2 takes the modal, HLR-5713
the second strip. HLR-5719's second alternative ("compare the undo with a changed board as
`changed`") names no mechanism of the requirement set, so HLR-5719 takes its first.

Target rule: `-k` holds the TC ids the NC line names; the test files are every one of
`tests/test_entries.py` / `tests/test_entries_app.py` defining a test whose name holds one
of those ids (computed by `files_for`, never typed per mutant).

Contract (the template's, kept):
- Each mutant is applied to the PRISTINE copy of the product file(s), one mutant at a
  time, in a scratch copy of the tree (never the working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the battery
  runs (`validate_anchors()`); a missing (or non-unique) anchor is ANCHOR-MISSING and
  never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed green — a
  finding) / ANCHOR-MISSING / TIMEOUT (a finding to rule, never a kill) / NO-TESTS
  (pytest exit 5: the -k selected nothing — never a kill) / MUTANT-BROKEN (the mutated
  file does not compile — never a kill).
- pytest runs with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`, ONE node family per mutant with `-k`, HOME pointed at a fresh
  temporary folder for every run. A pristine baseline of every target runs first: a
  red baseline voids the battery.

Usage: HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d> [--validate]
"""
from __future__ import annotations

import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/g2-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-03/incG2/evidence/e4-incG2-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") \
    else Path(tempfile.mkdtemp(prefix="incG2-mutants-"))
TREE = SCRATCH / "tree"

ENTRIES = "taskboard/entries.py"
STRIP = "taskboard/strip.py"
APP = "taskboard/app.py"
KEYMAP = "taskboard/keymap.py"
MODELS = "taskboard/models.py"

L = "tests/test_entries.py"
A = "tests/test_entries_app.py"

# --- shared pristine snippets ---------------------------------------------------
CUE = '''    if not r["text"] and r["kind"] != "resolved":
        return Echo(ENTRY_CUE, False, None)'''
TARGET_END = '''        if proj is None or stage is None:
            return None
        return proj, stage, None'''
ENTRY_TARGET = "                return proj, _stage_by_id(proj, ent.stage), ent\n"
FOLLOWUP_PLAN = '''        return Echo(body, True, plan("followup", rb.stage,
                                     nxt.isoformat() if nxt else None, parent=rb.id))'''
RESOLVED_PLAN = '''        return Echo(body, True, plan("resolved", rb.stage,
                                     nxt.isoformat() if nxt else None, parent=rb.id))'''
SAVE_ONCE = '''            if task is not None:
                board.add_task(task)                   # its own save, the one save
            else:
                board.save()
'''
COMMIT_ROLLBACK = '''        except (OSError, PermissionError) as exc:
            if had_key:
                project.extra["entries"] = before_value
            else:
                project.extra.pop("entries", None)
            board.tasks = before_tasks
            self.refresh_view()
'''
OPEN_STRIP = '''        widget = strip.WhenStrip(self, None, echo=echo, kind="entry")
        self._when_strip = widget
        self._when_task_id = None
        self.mount(widget, after="#viewport")
'''
ROADBLOCK_BRANCH = '''    if r["kind"] == "roadblock":
        follow = nxt or dates.add_workdays(today, entries.DEFAULT_FOLLOW_WD,
                                           models.project_calendar(board, project.id))
'''

# (name, [(file, old, new), ...], pytest -k expression)
# Every `old` is an exact snippet of the PRISTINE file and must occur exactly once.
MUTANTS = [
    # ---------------------------------------------------------------- HLR NCs
    ("HLR-5711 keep the entry only in memory (the non-task commit never saved)", [(APP,
        SAVE_ONCE, SAVE_ONCE.replace(
            "            else:\n                board.save()\n",
            "            else:\n                pass                                   # memory only\n"))],
     "tc_6341 or tc_6342"),
    ("HLR-5712 count a resolved roadblock as open (resolutions keyed on their own id)", [(ENTRIES,
        '    resolved = {e.parent for e in es if e.kind == "resolved" and e.parent}\n',
        '    resolved = {e.id for e in es if e.kind == "resolved" and e.parent}\n')],
     "tc_6345 or tc_6347"),
    ("HLR-5713 a second strip mounted on a second E (the one-strip guard dropped)", [(APP,
        '        if len(self.screen_stack) > 1 or getattr(self, "_when_strip", None) is not None:\n'
        '            return\n'
        '        if self._board_wide_refusal("Entry"):\n',
        '        if len(self.screen_stack) > 1:\n'
        '            return\n'
        '        if self._board_wide_refusal("Entry"):\n')],
     "tc_6349 or tc_6350 or tc_6351"),
    ("HLR-5714 exact b:/n:/t:/r: spelling only (the kind-word table cut to the letters)", [(ENTRIES,
        '''KIND_WORDS = (
    ("roadblock", ("block", "bloqueo")),
    ("note", ("note", "nota")),
    ("task", ("task", "tarea")),
    ("resolved", ("resolved", "resuelto", "resolve")),
)''',
        '''KIND_WORDS = (
    ("roadblock", ("b",)),
    ("note", ("n",)),
    ("task", ("t",)),
    ("resolved", ("r",)),
)''')],
     "tc_6354 or tc_6356"),
    ("HLR-5715 refuse a roadblock with no @owner (in the parser)", [(ENTRIES,
        "    seen: list[str] = []\n    for tok in stake_tokens:\n",
        '    if out["kind"] == "roadblock" and not owner_tokens:\n'
        '        out["errors"].append("A roadblock needs an @owner.")\n'
        "    seen: list[str] = []\n    for tok in stake_tokens:\n")],
     "tc_6358 or tc_6360"),
    ("HLR-5716 a follow-up written with parent None (at the commit)", [(APP,
        '"stakeholders": list(plan.stakeholders), "parent": plan.parent,',
        '"stakeholders": list(plan.stakeholders),'
        ' "parent": None if plan.kind == "followup" else plan.parent,')],
     "tc_6361 or tc_6363"),
    ("HLR-5717 land on the project's first stage regardless of selection", [
        (ENTRIES, ENTRY_TARGET,
         "                return proj, (models.project_stages(proj) or [None])[0], ent\n"),
        (ENTRIES, TARGET_END, TARGET_END.replace(
            "        return proj, stage, None",
            "        return proj, models.project_stages(proj)[0], None"))],
     "tc_6364 or tc_6367"),
    ("HLR-5719 leave the created entry on the board when the save fails", [(APP,
        COMMIT_ROLLBACK,
        "        except (OSError, PermissionError) as exc:\n"
        "            board.tasks = before_tasks\n"
        "            self.refresh_view()\n")],
     "tc_6372 or tc_6375"),
    # ---------------------------------------------------------------- LLR NCs
    ("LLR-5711.1 always write \"entries\": [] on every project", [(MODELS,
        "            if stages:\n                d[\"stages\"] = list(stages)\n"
        "        if isinstance(item, Task):\n",
        "            if stages:\n                d[\"stages\"] = list(stages)\n"
        "            extra.setdefault(\"entries\", [])\n"
        "        if isinstance(item, Task):\n")],
     "tc_6341"),
    ("LLR-5711.2 sort the returned entries by at", [(ENTRIES,
        "                             task_id=_opt(item.get(\"task_id\"))))\n"
        "        return tuple(out)\n",
        "                             task_id=_opt(item.get(\"task_id\"))))\n"
        "        return tuple(sorted(out, key=lambda x: x.at))\n")],
     "tc_6342"),
    ("LLR-5711.3 iterate a non-list as a list (the list check dropped)", [(ENTRIES,
        "        if not isinstance(raw, list) or len(raw) > ENTRIES_MAX:\n",
        "        if raw is None or len(raw) > ENTRIES_MAX:\n")],
     "tc_6343"),
    ("LLR-5711.4 keep control characters in a stored field", [(ENTRIES,
        '    return " ".join(models.strip_controls(value).split())[:ENTRY_FIELD_MAX].strip()\n',
        '    return " ".join(value.split())[:ENTRY_FIELD_MAX].strip()\n')],
     "tc_6344"),
    ("LLR-5712.1 include a resolved roadblock", [(ENTRIES,
        '        if e.kind != "roadblock" or e.id in resolved:\n',
        '        if e.kind != "roadblock":\n')],
     "tc_6345"),
    ("LLR-5712.2 count days from any passed next, ignoring last_note", [(ENTRIES,
        "                  if due is not None and due < today and last_note < nxt else None)\n",
        "                  if due is not None and due < today else None)\n")],
     "tc_6346"),
    ("LLR-5712.3 every stage blocked while any roadblock is open", [(ENTRIES,
        "        return any(rb.entry.stage == stage_id for rb in open_roadblocks(project, today))\n",
        "        return bool(open_roadblocks(project, today))\n")],
     "tc_6347"),
    ("LLR-5713.1 bind e instead of E", [(KEYMAP,
        'Key("E", "E", "entry_strip", "Entry", primary=True, group="task"),',
        'Key("e", "e", "entry_strip", "Entry", primary=True, group="task"),')],
     "tc_6348"),
    ("LLR-5713.2 open a ModalScreen for the entry line", [(APP,
        OPEN_STRIP,
        OPEN_STRIP.replace(
            '        self.mount(widget, after="#viewport")\n',
            "\n        class _EntryModal(ModalScreen):\n"
            "            def compose(self):\n"
            "                yield widget\n\n"
            "        self.push_screen(_EntryModal())\n"))],
     "tc_6349"),
    ("LLR-5713.3 show the cue only on a fully empty line", [(STRIP,
        CUE, CUE.replace('    if not r["text"] and r["kind"] != "resolved":',
                         '    if not r["cleaned"]:'))],
     "tc_6350"),
    ("LLR-5713.4 the view's focus_exit acts on esc", [(STRIP,
        "            self.app._close_when_strip()    # unchanged: nothing was written\n",
        "            self.app._close_when_strip()    # unchanged: nothing was written\n"
        "            self.app.action_focus_exit()\n")],
     "tc_6351"),
    ("LLR-5713.5 keep a control byte in the cleaned line", [(STRIP,
        "    no_controls = models.strip_controls(spaced)\n"
        "    return \" \".join(no_controls.split())[:STRIP_MAX_CHARS]\n",
        "    no_controls = spaced\n"
        "    return \" \".join(no_controls.split())[:STRIP_MAX_CHARS]\n")],
     "tc_6352"),
    ("LLR-5713.6 a seat action (e: edit) fires while the strip input has focus", [(STRIP,
        "            event.prevent_default()\n"
        "            self._typed_insert(event.character)\n",
        "            event.prevent_default()\n"
        "            self._typed_insert(event.character)\n"
        "            if event.character == \"e\":\n"
        "                self.app.action_edit()\n")],
     "tc_6353"),
    ("LLR-5714.1 match only the exact literals b:, n:, t:, r:", [(ENTRIES,
        "    for kind, words in KIND_WORDS:\n"
        "        if any(w.startswith(h) for w in words):\n"
        "            return kind\n"
        "    return None\n",
        '    return {"b": "roadblock", "n": "note", "t": "task", "r": "resolved"}.get(head)\n')],
     "tc_6354"),
    ("LLR-5714.2 leave the kind word in the text", [(ENTRIES,
        "            words = ([rest] if rest else []) + words[1:]\n",
        "            pass\n")],
     "tc_6355"),
    ("LLR-5714.3 swallow an unreadable next word", [(ENTRIES,
        "            if found is not None:\n"
        "                continue\n"
        "            keep.append(w)\n"
        "            i += 1\n",
        "            if found is not None:\n"
        "                continue\n"
        "            i += 1\n")],
     "tc_6356"),
    ("LLR-5714.4 accept a roadblock with empty text", [(STRIP,
        CUE, CUE.replace('r["kind"] != "resolved"', 'r["kind"] not in ("resolved", "roadblock")'))],
     "tc_6357"),
    ("LLR-5715.1 refuse a roadblock without an owner (in the echo)", [(STRIP,
        ROADBLOCK_BRANCH, ROADBLOCK_BRANCH.replace(
            '    if r["kind"] == "roadblock":\n',
            '    if r["kind"] == "roadblock":\n'
            '        if not r["owner"]:\n'
            '            return Echo("A roadblock needs an @owner.", False, None)\n'))],
     "tc_6358"),
    ("LLR-5715.2 keep duplicate stakeholders", [(ENTRIES,
        "        elif hits[0].id not in seen:\n            seen.append(hits[0].id)\n",
        "        else:\n            seen.append(hits[0].id)\n")],
     "tc_6359"),
    ("LLR-5715.3 the default follow-up in calendar days (today + 2)", [(STRIP,
        ROADBLOCK_BRANCH, ROADBLOCK_BRANCH.replace(
            "        follow = nxt or dates.add_workdays(today, entries.DEFAULT_FOLLOW_WD,\n"
            "                                           models.project_calendar(board, project.id))\n",
            "        follow = nxt or date.fromordinal(today.toordinal() + entries.DEFAULT_FOLLOW_WD)\n"))],
     "tc_6360"),
    ("LLR-5716.1 write the follow-up's parent null (in the plan)", [(STRIP,
        FOLLOWUP_PLAN, FOLLOWUP_PLAN.replace("parent=rb.id", "parent=None"))],
     "tc_6361"),
    ("LLR-5716.2 leave the roadblock open (the resolution written with no parent)", [(STRIP,
        RESOLVED_PLAN, RESOLVED_PLAN.replace("parent=rb.id", "parent=None"))],
     "tc_6362"),
    ("LLR-5716.3 resolve the stage's only open roadblock without a selection", [(STRIP,
        '        if block is None:\n'
        '            return Echo(entries.MESSAGES["resolve_needs_roadblock"], False, None)\n',
        '        if block is None and stage is not None:\n'
        '            _same = [o for o in open_rbs if o.entry.stage == stage.id]\n'
        '            block = _same[0] if len(_same) == 1 else None\n'
        '        if block is None:\n'
        '            return Echo(entries.MESSAGES["resolve_needs_roadblock"], False, None)\n')],
     "tc_6363"),
    ("LLR-5716.4 no target for a deleted-stage entry", [(ENTRIES,
        ENTRY_TARGET,
        "                _st = _stage_by_id(proj, ent.stage)\n"
        "                return (proj, _st, ent) if _st is not None else None\n")],
     "tc_6379"),
    ("LLR-5717.1 ignore the selected entry's stage (its project's current stage)", [(ENTRIES,
        ENTRY_TARGET, "                return proj, current_stage(proj, today), ent\n")],
     "tc_6364"),
    ("LLR-5717.2 write an entry with stage None instead of refusing", [
        (ENTRIES, TARGET_END, TARGET_END.replace("        if proj is None or stage is None:",
                                                 "        if proj is None:")),
        (STRIP,
         "    if stage is None:\n"
         "        # a selected entry on a deleted stage: only a follow-up or a resolution lands\n"
         "        return Echo(entries.MESSAGES[\"no_target\"], False, None)\n",
         "    if stage is None:\n"
         "        # a selected entry on a deleted stage: only a follow-up or a resolution lands\n"
         "        stage = __import__(\"types\").SimpleNamespace(id=None, name=\"\")\n")],
     "tc_6365"),
    ("LLR-5717.3 omit stage from the written entry", [(APP,
        '        record = {"id": eid, "stage": plan.stage, "kind": plan.kind, "at": plan.at,\n',
        '        record = {"id": eid, "kind": plan.kind, "at": plan.at,\n')],
     "tc_6366"),
    ("LLR-5717.4 write the task's stage into extra[\"stage\"]", [(APP,
        "                        start_date=plan.at, due_date=plan.due, stage=plan.stage,\n"
        "                        extra={\"people\": list(plan.stakeholders)} if plan.stakeholders else {})\n",
        "                        start_date=plan.at, due_date=plan.due,\n"
        "                        extra=dict({\"people\": list(plan.stakeholders)} if plan.stakeholders else {},\n"
        "                                   stage=plan.stage))\n")],
     "tc_6367"),
    ("LLR-5717.5 show the owner's email in the owner clause", [(STRIP,
        "        owner = (f\"owner {_person_name(people, r['owner'])}\" if r[\"owner\"]\n",
        "        owner = (f\"owner {_person_name(people, r['owner'], mail=True)}\" if r[\"owner\"]\n")],
     "tc_6368"),
    ("LLR-5717.6 append to the stored value as it is", [(APP,
        "        if not isinstance(before_value, list) or len(before_value) > entries.ENTRIES_MAX:\n"
        "            project.extra[\"entries\"] = [record]        # unreadable as a whole: replaced\n"
        "        else:\n"
        "            project.extra[\"entries\"] = before_value + [record]\n",
        "        project.extra.setdefault(\"entries\", []).append(record)\n")],
     "tc_6377"),
    ("LLR-5717.7 append the 1,001st item (no full-log refusal)", [(STRIP,
        "    return isinstance(raw, list) and len(raw) == entries.ENTRIES_MAX\n",
        "    return False\n")],
     "tc_6378"),
    ("LLR-5717.8 read an incG2-defined selection attribute, not stage_sel", [(APP,
        '        sel = getattr(self, "stage_sel", None)\n',
        '        sel = getattr(self, "selected_entry_id", None)\n')],
     "tc_6380"),
    ("LLR-5719.1 board.save() after Board.add_task (two saves)", [(APP,
        SAVE_ONCE, SAVE_ONCE.replace(
            "                board.add_task(task)                   # its own save, the one save\n",
            "                board.add_task(task)                   # its own save, the one save\n"
            "                board.save()\n"))],
     "tc_6372"),
    ("LLR-5719.2 post a toast instead of the status line", [(APP,
        "        self._close_when_strip()\n"
        "        self.refresh_view()\n"
        "        self._outcome(outcome, undo=True)\n",
        "        self._close_when_strip()\n"
        "        self.refresh_view()\n"
        "        self.notify(outcome)\n")],
     "tc_6373"),
    ("LLR-5719.3 undo removes the last entry regardless of which commit it was", [(APP,
        "                rest = stored[:idx] + stored[idx + 1:]\n",
        "                rest = stored[:-1]\n")],
     "tc_6374"),
    ("LLR-5719.4 leave the appended entry/task in memory after a failed save", [(APP,
        COMMIT_ROLLBACK,
        "        except (OSError, PermissionError) as exc:\n"
        "            self.refresh_view()\n")],
     "tc_6375"),
    ("LLR-5719.5 pop the undo record before saving without re-pushing", [(APP,
        "                        project.extra[\"entries\"] = stored\n"
        "                        board.tasks = before_tasks\n"
        "                    fail_save(exc, entry, rollback)\n",
        "                        project.extra[\"entries\"] = stored\n"
        "                        board.tasks = before_tasks\n"
        "                    rollback()\n"
        "                    done()\n"
        "                    self.notify(f\"Could not save the board: {exc}\", title=\"When\",\n"
        "                                severity=\"warning\", markup=False)\n")],
     "tc_6376"),
]


def files_for(k: str) -> list[str]:
    """The test files defining a test whose name holds one of the TC ids in `k`."""
    tokens = re.findall(r"tc_\d+", k)
    out = []
    for tf in (L, A):
        text = (REPO / tf).read_text(encoding="utf-8")
        if any(re.search(rf"def test_\w*{t}", text) for t in tokens):
            out.append(tf)
    return out


class AnchorMissing(Exception):
    pass


def validate_anchors(mutants=None) -> list[str]:
    """Every `old` must occur exactly once in the pristine file (0 = missing,
    >1 = ambiguous: both are ANCHOR-MISSING, never a verdict)."""
    missing = []
    for name, replacements, _k in (MUTANTS if mutants is None else mutants):
        for path, old, _new in replacements:
            text = (REPO / path).read_text(encoding="utf-8")
            n = text.count(old)
            if n != 1:
                missing.append(f"{name}: {path} x{n} {old[:70]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    # the product, the tests, and the committed examples the tests read
    for name in ("taskboard", "tests", ".dev-flow"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):                # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)


def _env() -> dict:
    """A fresh temporary HOME for every run: no test can reach the real home."""
    home = Path(tempfile.mkdtemp(prefix="home-", dir=SCRATCH))
    env = dict(os.environ)
    env["HOME"] = str(home)
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["XDG_DATA_HOME"] = str(home / ".local" / "share")
    env["XDG_CACHE_HOME"] = str(home / ".cache")
    env.pop("PYTHONPATH", None)
    return env


def run_pytest(k: str, testfiles: list[str], timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf", *testfiles, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=_env(),
    )
    out = proc.stdout.strip().splitlines()
    failed = [ln for ln in out if ln.startswith("FAILED")][:4]
    tail = "\n".join(failed + out[-1:] if failed else out[-2:])
    return proc.returncode, tail


def baseline() -> list[str]:
    """The pristine tree: `taskboard` imports from the scratch tree, and every
    target node family is green. Returns transcript lines; raises on a red one."""
    lines = []
    probe = subprocess.run([PY, "-c", "import taskboard; print(taskboard.__file__)"],
                           cwd=TREE, capture_output=True, text=True, env=_env())
    where = probe.stdout.strip()
    lines.append(f"baseline: taskboard imported from {where}")
    if not where.startswith(str(TREE)):
        raise SystemExit(f"taskboard is not imported from the scratch tree: {where!r}")
    by_file: dict[str, set[str]] = {}
    for _name, _r, k in MUTANTS:
        for tf in files_for(k):
            by_file.setdefault(tf, set()).update(x.strip() for x in k.split(" or "))
    for tf, ks in sorted(by_file.items()):
        k = " or ".join(sorted(ks))
        code, tail = run_pytest(k, [tf], timeout=1800)
        lines.append(f"baseline {tf}: exit {code} target -k {k}")
        lines.extend(f"    {t}" for t in tail.splitlines())
        if code != 0:
            print("\n".join(lines))
            raise SystemExit(f"pristine baseline RED for {tf}: the battery is void")
    lines.append("")
    return lines


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    no_files = [name for name, _r, k in MUTANTS if not files_for(k)]
    if no_files:
        print("NO TEST FILE for:", no_files)
        return 2
    if "--validate" in sys.argv:
        print(f"anchors OK: {len(MUTANTS)} mutants, every anchor unique in its pristine file")
        for name, _r, k in MUTANTS:
            print(f"  {name} -> -k {k} in {' '.join(files_for(k))}")
        return 0
    prepare_tree()
    pristine = {}
    for _name, replacements, _k in MUTANTS:
        for path, _old, _new in replacements:
            pristine.setdefault(path, (TREE / path).read_text(encoding="utf-8"))
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incG2, batch 2026-12-17-batch-03)",
             f"tree: scratch copy {TREE} of {REPO} (the worktree is never edited)", ""]
    lines += baseline()
    counts: dict[str, int] = {}
    for name, replacements, k in MUTANTS:
        testfiles = files_for(k)
        texts = dict(pristine)
        for path, old, new in replacements:
            texts[path] = texts[path].replace(old, new, 1)
        touched = sorted({path for path, _o, _n in replacements})
        for path in touched:
            (TREE / path).write_text(texts[path], encoding="utf-8")
        broken = []
        for path in touched:
            try:
                py_compile.compile(str(TREE / path), doraise=True,
                                   cfile=str(SCRATCH / "compile-check.pyc"))
            except py_compile.PyCompileError as exc:
                broken.append(f"{path}: {exc.msg.strip().splitlines()[-1]}")
        if broken:
            verdict, code, tail = "MUTANT-BROKEN", None, "\n".join(broken)
        else:
            try:
                code, tail = run_pytest(k, testfiles)
                verdict = ("NO-TESTS" if code == 5 else "KILLED" if code != 0 else "SURVIVED")
            except subprocess.TimeoutExpired:
                verdict, code, tail = "TIMEOUT", None, "(needs ruling)"
        for path in touched:
            (TREE / path).write_text(pristine[path], encoding="utf-8")
        counts[verdict] = counts.get(verdict, 0) + 1
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k} in {' '.join(testfiles)}"
                     f" [mutated: {', '.join(touched)}]")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        print(lines[-2 - len(tail.splitlines())], flush=True)
    lines.append("counts: " + ", ".join(f"{v} {n}" for v, n in sorted(counts.items()))
                 + f" — total {len(MUTANTS)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
