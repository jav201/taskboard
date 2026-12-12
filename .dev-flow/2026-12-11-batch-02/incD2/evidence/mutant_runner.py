#!/usr/bin/env python3
"""Mutant battery for incD2 E4: one mutant per E1 negative control.

Generated evidence, never typed by hand — the anchors below are exact snippets
of the CURRENT tree.  Each mutant is applied to a PRISTINE scratch copy of the
tree (never the working tree), one mutant at a time.

Contract (from the dev-flow E4 mutant template):
- every anchor is validated against the pristine product file BEFORE the
  battery; a missing anchor is ANCHOR-MISSING and never a verdict;
- verdicts: KILLED (the designated TC went RED, exit != 0) / SURVIVED (the TC
  stayed green — a finding) / TIMEOUT (300 s, a finding to rule, never a kill).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]      # .dev-flow/<batch>/<inc>/evidence/… → repo root
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-11-batch-02/incD2/evidence/e4-incD2-mutants.txt"
SCRATCH = (Path(sys.argv[1])
           if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else
           Path(sys.argv[3]) if len(sys.argv) > 3 else
           Path(tempfile.gettempdir()) / "incD2-mutants")
TREE = SCRATCH / "tree"

TESTFILE = "tests/test_capture_append.py"

# (control id, product file, [(old, new), ...], pytest -k expression)
# `old` is an exact snippet of the pristine file; a multi-part mutant lists
# one replacement per edited region.
MUTANTS = [
    # ---- HLR-5511 · suggest.py -------------------------------------------
    ("nc-5511.1", "taskboard/suggest.py", [(
        "        for ti, t in enumerate(board.tasks):\n"
        "            if t.archived or (board.phases and t.phase == board.phases[-1]):\n"
        "                continue                       # an open task only (R-E1-7)",
        "        for ti, t in enumerate(board.tasks):\n"
        "            if board.phases and t.phase == board.phases[-1]:\n"
        "                continue                       # an open task only (R-E1-7)",
    )], "TC_5741"),
    ("nc-5511.2", "taskboard/suggest.py", [(
        "            piece = t.notes[:left]\n"
        "            left -= len(piece)\n"
        "            for s, _w in words(piece):\n"
        "                tf[s] += W_PEOPLE if s.startswith(\"@\") else W_NOTES\n"
        "            task_rows.append((\"task\", li, board_name, board_colour, board.path,",
        "            piece = t.notes[:left]\n"
        "            left -= len(piece)\n"
        "            for s, _w in words(piece):\n"
        "                tf[s] += W_TITLE\n"
        "            task_rows.append((\"task\", li, board_name, board_colour, board.path,",
    )], "TC_5742"),
    ("nc-5511.3", "taskboard/suggest.py", [(
        "    score, d, _share = row\n"
        "    head = (-score, 0 if d.kind == \"project\" else 1, d.lane,\n"
        "            d.project_name.casefold(), d.project_name)\n"
        "    if d.kind == \"task\":\n"
        "        return head + (d.task_title.casefold(), d.task_id)\n"
        "    return head + (d.position, \"\")",
        "    score, d, _share = row\n"
        "    return (-score, d.lane, d.project_name.casefold(), d.project_name, d.position)",
    )], "TC_5743"),
    ("nc-5511.4", "taskboard/suggest.py", [(
        "    kept = [row for row in scored if row[0] >= LOW][:MAX_HITS]",
        "    kept = [row for row in scored if row[0] >= LOW]",
    )], "TC_5744"),
    ("nc-5511.5", "taskboard/suggest.py", [(
        "        if board is None:                      # a missing/unreadable board: skip\n"
        "            continue\n",
        "",
    )], "TC_5745"),
    ("nc-5511.6", "taskboard/suggest.py", [(
        "            if not isinstance(t.id, str) or not ID_RE.fullmatch(t.id):\n"
        "                continue                       # never a target (R-E3-6)",
        "            if not isinstance(t.id, str):\n"
        "                continue                       # never a target (R-E3-6)",
    )], "TC_5769"),

    # ---- HLR-5512 · app.py ------------------------------------------------
    ("nc-5512.1", "taskboard/app.py", [(
        "            t.append(\" · \", HEX[\"dim\"])\n"
        "            t.append(doc.project_name or \"no project\",\n"
        "                     f\"b {HEX.get(doc.project_colour, HEX['sky'])}\")",
        "            t.append(\" · \", HEX[\"dim\"])\n"
        "            t.append(doc.board_name,\n"
        "                     f\"b {HEX.get(doc.project_colour, HEX['sky'])}\")",
    )], "TC_5746"),
    ("nc-5512.2", "taskboard/app.py", [(
        "        else:\n"
        "            t.append(doc.project_name, f\"b {HEX.get(doc.project_colour, HEX['sky'])}\")\n"
        "            t.append(\" · \", HEX[\"dim\"])\n"
        "            t.append(doc.board_name, board_hex(doc.board_colour))\n"
        "            t.append(\" \" + bars(hit.score), cue)",
        "        else:\n"
        "            t.append(\"add to: \", cue)\n"
        "            t.append(doc.project_name, f\"b {HEX.get(doc.project_colour, HEX['sky'])}\")\n"
        "            t.append(\" · \", HEX[\"dim\"])\n"
        "            t.append(doc.board_name, board_hex(doc.board_colour))",
    )], "TC_5747"),
    ("nc-5512.3", "taskboard/app.py", [(
        "        doc = opt.doc\n"
        "        if getattr(doc, \"task_id\", \"\"):\n"
        "            return (str(doc.board_path), doc.project_id, doc.task_id)\n"
        "        return (str(doc.board_path), doc.project_id)",
        "        doc = opt.doc\n"
        "        return (str(doc.board_path), doc.project_id)",
    )], "TC_5748"),

    # ---- HLR-5513 · inbox.py / app.py ------------------------------------
    ("nc-5513.1", "taskboard/inbox.py", [(
        "    title, notes = _task_fields(note, set(moved), written)\n"
        "    block = \"\\n\".join([_separator(datetime.now()), title]",
        "    title, notes = _task_fields(note, set(moved), written)\n"
        "    block = \"\\n\".join([title]",
    ), (
        "            title, notes = _task_fields(note, set(moved), written)\n"
        "            block = \"\\n\".join([_separator(datetime.now()), title]",
        "            title, notes = _task_fields(note, set(moved), written)\n"
        "            block = \"\\n\".join([title]",
    )], "TC_5749"),
    ("nc-5513.2", "taskboard/app.py", [(
        "        pad = self._pad()\n"
        "        new, row = without_note(pad.text, part)\n"
        "        entry = append_entry_for(out, part.text, doc.board_path, datetime.now())",
        "        pad = self._pad()\n"
        "        new, row = pad.text, 0\n"
        "        entry = append_entry_for(out, part.text, doc.board_path, datetime.now())",
    )], "TC_5750"),
    ("nc-5513.3", "taskboard/inbox.py", [(
        "            paths.append(str((dest_dir / free).resolve()))",
        "            paths.append(str((folder / name).resolve()))",
    )], "TC_5751"),
    ("nc-5513.4", "taskboard/inbox.py", [(
        "if u not in set(task.urls))[:50]",
        ")[:50]",
    ), (
        "if u not in set(task.urls))[:50]",
        ")[:50]",
    ), (
        "    have = set(task.urls)\n"
        "    return list(task.urls) + [u for u in written if u not in have]",
        "    return list(task.urls) + list(written)",
    )], "TC_5752"),
    ("nc-5513.5", "taskboard/inbox.py", [(
        "if u not in set(task.urls))[:50]",
        "if u not in set(task.urls))",
    ), (
        "if u not in set(task.urls))[:50]",
        "if u not in set(task.urls))",
    )], "TC_5753"),
    ("nc-5513.6", "taskboard/inbox.py", [(
        "            task.notes = after\n"
        "            task.urls = _with_urls(task, written)\n"
        "            task.images = list(task.images) + list(paths)\n"
        "            if _file_stamp(path) != s0:",
        "            task.notes = after\n"
        "            task.urls = _with_urls(task, written)\n"
        "            task.images = list(task.images) + list(paths)\n"
        "            fresh.tasks.append(Task(title, project_id=task.project_id,\n"
        "                                    phase=fresh.phases[0], notes=notes))\n"
        "            if _file_stamp(path) != s0:",
    )], "TC_5754"),
    ("nc-5513.7", "taskboard/app.py", [(
        "            self.notify(f\"Added to {out.title} · {out.project_name} — {lines} \"",
        "            self.notify(f\"Added to {out.title} · {doc.board_name} — {lines} \"",
    )], "TC_5755"),
    ("nc-5513.8", "taskboard/inbox.py", [(
        "    title = strip_controls(_visible(lines[r])).strip() if r is not None else \"\"",
        "    title = _visible(lines[r]).strip() if r is not None else \"\"",
    ), (
        "    return title, strip_controls(notes)",
        "    return title, notes",
    )], "TC_5756"),
    ("nc-5513.9", "taskboard/app.py", [(
        "        if getattr(ch.doc, \"task_id\", \"\"):\n"
        "            return self._append(part, ch, quiet, rebuild)",
        "        if ch is not None:\n"
        "            return self._append(part, ch, quiet, rebuild)",
    )], "TC_5757"),
    ("nc-5513.10", "taskboard/inbox.py", [(
        "                return _append_refusal(f\"{name} could not be saved: {exc} \"\n"
        "                                       \"— nothing filed.\")",
        "                return _append_refusal(f\"{name} could not be saved: {exc} \"\n"
        "                                       \"— nothing dumped.\")",
    )], "TC_5765"),
    ("nc-5513.11", "taskboard/app.py", [(
        "        if getattr(ch.doc, \"task_id\", \"\"):\n"
        "            return self._append(part, ch, quiet, rebuild)\n"
        "        return self._dump(part, ch.doc.board_path, ch.doc.board_name, ch.doc.project_id,\n"
        "                          None, quiet, ch.doc.project_name, rebuild)",
        "        return self._dump(part, ch.doc.board_path, ch.doc.board_name, ch.doc.project_id,\n"
        "                          None, quiet, ch.doc.project_name, rebuild)",
    )], "TC_5766"),
    ("nc-5513.12", "taskboard/inbox.py", [(
        "                missing.append(name)\n"
        "                continue\n"
        "            if not made:",
        "                pass\n"
        "                continue\n"
        "            if not made:",
    )], "TC_5770"),

    # ---- HLR-5514 · inbox.py ---------------------------------------------
    ("nc-5514.1", "taskboard/inbox.py", [(
        "    if notes == block:\n"
        "        return \"\"\n"
        "    if notes.endswith(\"\\n\" + block):\n"
        "        return notes[:-len(block) - 1]",
        "    if notes == block:\n"
        "        return block.split(\"\\n\")[0]\n"
        "    if notes.endswith(\"\\n\" + block):\n"
        "        return notes[:-len(block) - 1] + \"\\n\" + block.split(\"\\n\")[0]",
    )], "TC_5758"),
    ("nc-5514.2", "taskboard/inbox.py", [(
        "    names = set(images)\n"
        "    task.images = [i for i in task.images if Path(i).name not in names]\n"
        "    gone = set(urls)\n"
        "    task.urls = [u for u in task.urls if u not in gone]",
        "    names = set(images)\n"
        "    task.images = []\n"
        "    gone = set(urls)\n"
        "    task.urls = []",
    )], "TC_5759"),
    ("nc-5514.3", "taskboard/inbox.py", [(
        "    try:\n"
        "        os.rmdir(live.image_dir(entry[\"task\"]))\n"
        "    except OSError:\n"
        "        pass\n"
        "    return UndoOutcome(\"undone\", _renamed(entry[\"text\"], renames), None)",
        "    try:\n"
        "        os.rmdir(live.image_dir(entry[\"task\"]))\n"
        "    except OSError:\n"
        "        pass\n"
        "    return UndoOutcome(\"undone\", \"\", None)",
    ), (
        "    try:\n"
        "        os.rmdir(fresh.image_dir(entry[\"task\"]))\n"
        "    except OSError:\n"
        "        pass\n"
        "    return UndoOutcome(\"undone\", _renamed(entry[\"text\"], renames), None)",
        "    try:\n"
        "        os.rmdir(fresh.image_dir(entry[\"task\"]))\n"
        "    except OSError:\n"
        "        pass\n"
        "    return UndoOutcome(\"undone\", \"\", None)",
    )], "TC_5760"),
    ("nc-5514.4", "taskboard/inbox.py", [(
        "            \"dumped\": [{k: e[k] for k, _ in DUMPED if k in e} for e in state[\"dumped\"]],",
        "            \"dumped\": [{k: e[k] for k, _ in DUMPED if k in e}\n"
        "                       for e in state[\"dumped\"] if e.get(\"kind\") != \"append\"],",
    )], "TC_5761"),
    ("nc-5514.5", "taskboard/inbox.py", [(
        "    if not task.notes.endswith(block):\n"
        "        return UndoOutcome(\"changed\", entry[\"text\"],\n"
        "                           \"The task changed since — nothing undone.\")",
        "    if False:                              # ends-with check dropped\n"
        "        return UndoOutcome(\"changed\", entry[\"text\"],\n"
        "                           \"The task changed since — nothing undone.\")",
    ), (
        "            if not task.notes.endswith(block):\n"
        "                return UndoOutcome(\"changed\", entry[\"text\"],\n"
        "                                   \"The task changed since — nothing undone.\")",
        "            if False:                      # ends-with check dropped\n"
        "                return UndoOutcome(\"changed\", entry[\"text\"],\n"
        "                                   \"The task changed since — nothing undone.\")",
    )], "TC_5762"),
    ("nc-5514.6", "taskboard/inbox.py", [(
        "        if not isinstance(item, dict):\n"
        "            return None\n"
        "        out: dict = {}",
        "        if not isinstance(item, dict):\n"
        "            return None\n"
        "        return dict(item)",
    )], "TC_5763"),
    ("nc-5514.7", "taskboard/inbox.py", [(
        "    renames = _images_back(live.image_dir(entry[\"task\"]), folder, images,\n"
        "                           _links_ok(folder, live, entry[\"task\"]))",
        "    renames: dict[str, str] = {}",
    ), (
        "    renames = _images_back(fresh.image_dir(entry[\"task\"]), folder, images,\n"
        "                           _links_ok(folder, fresh, entry[\"task\"]))",
        "    renames: dict[str, str] = {}",
    )], "TC_5767"),
    ("nc-5514.8", "taskboard/inbox.py", [(
        "    task = live.task_by_id(entry[\"task\"])\n"
        "    if task is None or task.archived:\n"
        "        return UndoOutcome(\"gone\", entry[\"text\"],\n"
        "                           f\"{entry['title']} is gone — the note is back in the pad.\")",
        "    task = live.task_by_id(entry[\"task\"])\n"
        "    if task is None or task.archived:\n"
        "        return UndoOutcome(\"changed\", entry[\"text\"],\n"
        "                           \"The task changed since — nothing undone.\")",
    ), (
        "            task = fresh.task_by_id(entry[\"task\"])\n"
        "            if task is None or task.archived:\n"
        "                return UndoOutcome(\"gone\", entry[\"text\"],\n"
        "                                   f\"{entry['title']} is gone — the note is back in the pad.\")",
        "            task = fresh.task_by_id(entry[\"task\"])\n"
        "            if task is None or task.archived:\n"
        "                return UndoOutcome(\"changed\", entry[\"text\"],\n"
        "                                   \"The task changed since — nothing undone.\")",
    )], "TC_5768"),

    # ---- HLR-5515 · inbox.py ---------------------------------------------
    ("nc-5515.1", "taskboard/inbox.py", [(
        "    task = live.task_by_id(task_id)\n"
        "    if task is None or task.archived or live.is_done(task):\n"
        "        return _append_refusal(None)           # not open: the app names the hit",
        "    task = live.task_by_id(task_id)\n"
        "    if task is None:\n"
        "        return _append_refusal(None)           # not open: the app names the hit",
    ), (
        "            task = fresh.task_by_id(task_id)\n"
        "            if task is None or task.archived or fresh.is_done(task):\n"
        "                return _append_refusal(None)   # not open: the app names the hit",
        "            task = fresh.task_by_id(task_id)\n"
        "            if task is None:\n"
        "                return _append_refusal(None)   # not open: the app names the hit",
    )], "TC_5764"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    texts = {f: (REPO / f).read_text(encoding="utf-8")
             for f in {m[1] for m in MUTANTS}}
    missing = []
    for name, product, replacements, _k in MUTANTS:
        for old, _new in replacements:
            if old not in texts[product]:
                missing.append(f"{name} [{product}]: {old.splitlines()[0][:70]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    examples_src = REPO / ".dev-flow/2026-12-11-batch-02/incD2/examples"
    examples_dst = TREE / ".dev-flow/2026-12-11-batch-02/incD2/examples"
    examples_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(examples_src, examples_dst)
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
    (SCRATCH / "home").mkdir(parents=True, exist_ok=True)


def run_pytest(k: str, testfile: str, timeout: int = 300) -> tuple[int, str]:
    env = dict(os.environ)
    env["HOME"] = str(SCRATCH / "home")
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=env,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def rerun(name: str) -> int:
    """Re-run one CORRECTED mutant and APPEND its result to the transcript.

    The first-pass lines are never deleted or overwritten (dev-flow E4 rule:
    a ruled-fixed survivor re-runs in a ruled section of the same file)."""
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before re-run (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    entry = next((m for m in MUTANTS if m[0] == name), None)
    if entry is None:
        print(f"no mutant named {name!r}")
        return 2
    prepare_tree()
    products = sorted({m[1] for m in MUTANTS})
    pristine = {p: (REPO / p).read_text(encoding="utf-8") for p in products}
    for p in products:
        (TREE / p).write_text(pristine[p], encoding="utf-8")
    _name, product, replacements, k = entry
    text = pristine[product]
    for old, new in replacements:
        text = text.replace(old, new, 1)
    (TREE / product).write_text(text, encoding="utf-8")
    try:
        code, tail = run_pytest(k, TESTFILE)
    except subprocess.TimeoutExpired:
        line = f"{name} | {Path(product).name} | {k} | TIMEOUT (needs ruling)"
        tail_lines = []
    else:
        verdict = "KILLED" if code != 0 else "SURVIVED"
        line = f"{name} | {Path(product).name} | {k} | {verdict} (exit {code})"
        tail_lines = list(tail.splitlines())
    (TREE / product).write_text(pristine[product], encoding="utf-8")
    section = ["", "",
               f"---- ruled section: {name} re-run after the mutant was corrected "
               "(first pass above kept) ----", line]
    section += [f"    {t}" for t in tail_lines]
    with OUT.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(section) + "\n")
    print("\n".join(section))
    return 0


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    products = sorted({m[1] for m in MUTANTS})
    pristine = {p: (REPO / p).read_text(encoding="utf-8") for p in products}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 negative controls",
             f"tree: {TREE}", ""]
    for name, product, replacements, k in MUTANTS:
        for p in products:
            (TREE / p).write_text(pristine[p], encoding="utf-8")
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        (TREE / product).write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, TESTFILE)
        except subprocess.TimeoutExpired:
            lines.append(f"{name} | {Path(product).name} | {k} | TIMEOUT (needs ruling)")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name} | {Path(product).name} | {k} | {verdict} (exit {code})")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    for p in products:
        (TREE / p).write_text(pristine[p], encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--rerun":
        raise SystemExit(rerun(sys.argv[2]))
    raise SystemExit(main())
