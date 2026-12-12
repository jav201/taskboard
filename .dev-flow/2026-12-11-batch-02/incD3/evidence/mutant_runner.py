#!/usr/bin/env python3
"""incD3 (batch 2026-12-11-batch-02) E4 mutant battery — one mutant per E1
negative control (`*NC:*` line of 01-requirements.md), each run against the
`-k` selection of the TC that control names.

Derived from /home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py
(the template's single-PRODUCT shape is widened to a per-mutant product file:
this increment lives in taskboard/inbox.py and taskboard/app.py).

Contract (unchanged from the template):
- each mutant is applied to the pristine product file, in a scratch copy of the
  tree, never the working tree;
- every anchor is validated against the CURRENT file before the battery
  (`validate_anchors()`), and must occur exactly once;
- verdicts KILLED (exit != 0) / SURVIVED (green — a finding) /
  ANCHOR-MISSING (edit did not apply) / TIMEOUT (300 s — a finding, never a
  kill);
- pytest runs with the project interpreter, `-p no:cacheprovider`, one node
  family per mutant, HOME on a fresh temporary folder.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]      # <repo>/.dev-flow/<batch>/<inc>/evidence/x.py
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD3" / "evidence" / "e4-incD3-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    tempfile.mkdtemp(prefix="incD3-mutants-", dir=str(Path.home() / ".hermes/cache/scratch")))
TREE = SCRATCH / "tree"
HOME_DIR = SCRATCH / "home"
TIMEOUT = 300

INBOX = "taskboard/inbox.py"
APP = "taskboard/app.py"

# (control, product file, [(old, new), ...], pytest -k, test file)
MUTANTS = [
    # ---- HLR-5521: the wait state is plain text ---------------------------- #
    ("NC-5521.1 · TC-5781 · wait recognised in lower case only", INBOX, [(
        r'''    if len(body) < 5 or body[:4].lower() != "wait" or body[4] not in " :":''',
        r'''    if len(body) < 5 or body[:4] != "wait" or body[4] not in " :":''',
    )], "TC_5781", "tests/test_capture_wait.py"),

    ("NC-5521.2 · TC-5782 · the whole rest taken as who", INBOX, [(
        r'''        who = rest
        for word in WAIT_WORD_RE.findall(rest):
            if word.startswith("@"):
                who = word
                break
        return cleaned, who''',
        r'''        who = rest
        return cleaned, who''',
    )], "TC_5782", "tests/test_capture_wait.py"),

    ("NC-5521.3 · TC-5783 · the wait/colon prefix kept in who", INBOX, [(
        r'''        who = rest
        for word in WAIT_WORD_RE.findall(rest):''',
        r'''        who = cleaned
        for word in WAIT_WORD_RE.findall(rest):''',
    )], "TC_5783", "tests/test_capture_wait.py"),

    ("NC-5521.4 · TC-5784 · the last wait line read", INBOX, [(
        r'''    for line in text.split("\n"):
        rest = wait_target(line)
        if rest is None:
            continue''',
        r'''    for line in reversed(text.split("\n")):
        rest = wait_target(line)
        if rest is None:
            continue''',
    )], "TC_5784", "tests/test_capture_wait.py"),

    ("NC-5521.5 · TC-5785 · the control byte kept in the key", INBOX, [(
        r'''        cleaned = strip_controls(line).lstrip(" ")''',
        r'''        cleaned = line.lstrip(" ")''',
    )], "TC_5785", "tests/test_capture_wait.py"),

    ("NC-5521.6 · TC-5809 · wait matched as a bare prefix", INBOX, [(
        r'''    if len(body) < 5 or body[:4].lower() != "wait" or body[4] not in " :":''',
        r'''    if len(body) < 5 or body[:4].lower() != "wait":''',
    )], "TC_5809", "tests/test_capture_wait.py"),

    # ---- HLR-5522: alt+w --------------------------------------------------- #
    ("NC-5522.1 · TC-5786 · the line appended without its trailing space", APP, [(
        r'''        pad.insert("\nwait ", (j, len(line)))
        pad.move_cursor((j + 1, 5))''',
        r'''        pad.insert("\nwait", (j, len(line)))
        pad.move_cursor((j + 1, 4))''',
    )], "TC_5786", "tests/test_capture_wait.py"),

    ("NC-5522.2 · TC-5787 · a second wait line appended", APP, [(
        r'''        if wait_of(part.text) is not None:
            self.notify("This note already waits.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        j = part.end''',
        r'''        j = part.end''',
    )], "TC_5787", "tests/test_capture_wait.py"),

    ("NC-5522.3 · TC-5788 · the pad acted on with the field open", APP, [(
        r'''        cursor keeps the shipped refusal. The name field keeps the key inert."""
        if self._field is not None:
            return
        pad = self._pad()''',
        r'''        cursor keeps the shipped refusal. The name field keeps the key inert."""
        pad = self._pad()''',
    )], "TC_5788", "tests/test_capture_wait.py"),

    ("NC-5522.4 · TC-5789 · a wait line written with no note under the cursor", APP, [(
        r'''        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        if wait_of(part.text) is not None:''',
        r'''        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            row = pad.cursor_location[0]
            pad.insert("\nwait ", (row, 0))
            pad.move_cursor((row + 1, 5))
            return
        if wait_of(part.text) is not None:''',
    )], "TC_5789", "tests/test_capture_wait.py"),

    ("NC-5522.5 · TC-5790 · alt+w added to CAPTURE_KEYS", APP, [(
        r'''CAPTURE_KEYS = [("alt+d", "dump"), ("alt+o", "other"), ("alt+n", "new project"),
                ("alt+a", "review"), ("alt+i", "image"), ("alt+u", "undo"),
                ("ctrl+v", "paste"), ("ctrl+c", "copy"), ("esc", "close")]''',
        r'''CAPTURE_KEYS = [("alt+d", "dump"), ("alt+o", "other"), ("alt+n", "new project"),
                ("alt+a", "review"), ("alt+i", "image"), ("alt+u", "undo"),
                ("ctrl+v", "paste"), ("ctrl+c", "copy"), ("esc", "close"),
                ("alt+w", "wait")]''',
    )], "TC_5790", "tests/test_capture_wait.py"),

    # ---- HLR-5523: the rail and the header --------------------------------- #
    ("NC-5523.1 · TC-5791 · arrow instead of the hourglass", APP, [(
        r'''            r.append(f"⧗ waiting on {who} · {label}", HEX["soon"])''',
        r'''            r.append(f"→ waiting on {who} · {label}", HEX["soon"])''',
    )], "TC_5791", "tests/test_capture_wait.py"),

    ("NC-5523.2 · TC-5792 · the waiting line in the mut hue", APP, [(
        r'''            r.append(f"⧗ waiting on {who} · {label}", HEX["soon"])''',
        r'''            r.append(f"⧗ waiting on {who} · {label}", HEX["mut"])''',
    )], "TC_5792", "tests/test_capture_wait.py"),

    ("NC-5523.3 · TC-5793 · both the destination and the waiting line", APP, [(
        r'''            r = Text(no_wrap=True)
            r.append(p, HEX["dim"])
            r.append("  then → ", HEX["dim"])''',
        r'''            r = Text(no_wrap=True)
            r.append(p, HEX["accent"] if is_cur else None)
            r.append("  → ", HEX["accent"])
            r.append_text(hit_text(note.chosen))
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
            r = Text(no_wrap=True)
            r.append(p, HEX["dim"])
            r.append("  then → ", HEX["dim"])''',
    )], "TC_5793", "tests/test_capture_wait.py"),

    ("NC-5523.4 · TC-5794 · the token shown at zero (`0 waiting`)", APP, [(
        r'''    if waiting > 0:
        t.append(f" · {waiting} waiting", HEX["soon"])''',
        r'''    if waiting >= 0:
        t.append(f" · {waiting} waiting", HEX["soon"])''',
    )], "TC_5794", "tests/test_capture_wait.py"),

    ("NC-5523.5 · TC-5795 · the whole line drawn, never cut", APP, [(
        r'''            r.append(f"⧗ waiting on {who} · {label}", HEX["soon"])
            r.truncate(width, overflow="ellipsis")''',
        r'''            r.append(f"⧗ waiting on {who} · {label}", HEX["soon"])''',
    )], "TC_5795", "tests/test_capture_wait.py"),

    ("NC-5523.6 · TC-5810 · the why line kept, no then arrow", APP, [(
        r'''            r.append("  then → ", HEX["dim"])
            dest = hit_text(note.chosen)
            dest.stylize(HEX["dim"])
            r.append_text(dest)''',
        r'''            r.append("    why ", HEX["dim"])
            if note.chosen is not None:
                r.append(" · ".join(note.chosen.why[:3]), HEX["mut"])''',
    )], "TC_5810", "tests/test_capture_wait.py"),

    ("NC-5523.7 · TC-5811 · alt+o returned early on a waiting note", APP, [(
        r'''        opts = self.options_for(part.text)
        i = opts.index(self.chosen(part.text))
        self.choice[part.text] = self._key(opts[(i + 1) % len(opts)])
        self._paint()''',
        r'''        if wait_of(part.text) is not None:
            return
        opts = self.options_for(part.text)
        i = opts.index(self.chosen(part.text))
        self.choice[part.text] = self._key(opts[(i + 1) % len(opts)])
        self._paint()''',
    )], "TC_5811", "tests/test_capture_wait.py"),

    # ---- HLR-5524: the first-seen date ------------------------------------ #
    ("NC-5524.1 · TC-5796 · days inclusive of both ends", INBOX, [(
        r'''    days = (today - first_seen).days''',
        r'''    days = (today - first_seen).days + 1''',
    )], "TC_5796", "tests/test_capture_wait.py"),

    ("NC-5524.2 · TC-5797 · the stored date rewritten on every write", INBOX, [(
        r'''            seen.setdefault(key, today)''',
        r'''            seen[key] = today''',
    )], "TC_5797", "tests/test_capture_wait.py"),

    ("NC-5524.3 · TC-5798 · a missing entry read as a made-up date", APP, [(
        r'''                    first = date.fromisoformat(raw) if isinstance(raw, str) else today''',
        r'''                    first = (date.fromisoformat(raw) if isinstance(raw, str)
                             else date(2026, 11, 28))''',
    )], "TC_5798", "tests/test_capture_wait.py"),

    ("NC-5524.4 · TC-5799 · every entry kept, none dropped", INBOX, [(
        r'''            seen = {k: v for k, v in (base.get("wait_seen") or {}).items() if k in set(keys)}''',
        r'''            seen = dict(base.get("wait_seen") or {})''',
    )], "TC_5799", "tests/test_capture_wait.py"),

    ("NC-5524.5 · TC-5801 · a missing map read as an error", INBOX, [(
        r'''        seen_raw = raw.get("wait_seen")''',
        r'''        seen_raw = raw["wait_seen"]''',
    )], "TC_5801", "tests/test_capture_wait.py"),

    ("NC-5524.6 · TC-5802 · a non-object iterated as a mapping", INBOX, [(
        r'''        if isinstance(seen_raw, dict) and len(seen_raw) <= WAIT_SEEN_MAX:
            for key, value in seen_raw.items():''',
        r'''        if seen_raw is not None:
            for key, value in seen_raw.items():''',
    )], "TC_5802", "tests/test_capture_wait.py"),

    ("NC-5524.7 · TC-5803 · the whole map dropped on one bad value", INBOX, [(
        r'''                if not isinstance(key, str) or not isinstance(value, str):
                    continue''',
        r'''                if not isinstance(key, str) or not isinstance(value, str):
                    wait_seen = {}
                    break''',
    ), (
        r'''                except ValueError:
                    continue''',
        r'''                except ValueError:
                    wait_seen = {}
                    break''',
    )], "TC_5803", "tests/test_capture_wait.py"),

    ("NC-5524.8 · TC-5804 · the 1,001st entry accepted", INBOX, [(
        r'''        if isinstance(seen_raw, dict) and len(seen_raw) <= WAIT_SEEN_MAX:''',
        r'''        if isinstance(seen_raw, dict):''',
    )], "TC_5804", "tests/test_capture_wait.py"),

    ("NC-5524.9 · TC-5805 · the store rewritten without its dumped entry", INBOX, [(
        r'''            "dumped": [{k: e[k] for k, _ in DUMPED if k in e} for e in state["dumped"]],''',
        r'''            "dumped": [],''',
    )], "TC_5805", "tests/test_capture_wait.py"),

    ("NC-5524.10 · TC-5812 · the dates subtracted with no clamp", INBOX, [(
        r'''    if first_seen > today:
        first_seen = today
    days = (today - first_seen).days''',
        r'''    days = (today - first_seen).days''',
    )], "TC_5812", "tests/test_capture_wait.py"),

    # ---- HLR-5525: filing blocks the task ---------------------------------- #
    ("NC-5525.1 · TC-5806 · the task created with the default blocked", INBOX, [(
        r'''            task = Task(title, project_id=pid, phase=fresh.phases[0], notes=notes,
                        urls=list(written), images=paths, created=models.stamp(now),
                        id=tid, blocked=waits)''',
        r'''            task = Task(title, project_id=pid, phase=fresh.phases[0], notes=notes,
                        urls=list(written), images=paths, created=models.stamp(now),
                        id=tid)''',
    )], "TC_5806", "tests/test_capture_wait.py"),

    ("NC-5525.2 · TC-5807 · the append without the flag", INBOX, [(
        r'''    if waits:
        task.blocked = True                  # R-E1-15, LLR-5525.2
    try:
        live.save_atomic()                     # R-E5-4: the dump's atomic path''',
        r'''    try:
        live.save_atomic()                     # R-E5-4: the dump's atomic path''',
    )], "TC_5807", "tests/test_capture_wait.py"),

    ("NC-5525.3 · TC-5808 · blocked set on every filed note", INBOX, [(
        r'''            task = Task(title, project_id=pid, phase=fresh.phases[0], notes=notes,
                        urls=list(written), images=paths, created=models.stamp(now),
                        id=tid, blocked=waits)''',
        r'''            task = Task(title, project_id=pid, phase=fresh.phases[0], notes=notes,
                        urls=list(written), images=paths, created=models.stamp(now),
                        id=tid, blocked=True)''',
    )], "TC_5808", "tests/test_capture_wait.py"),

    ("NC-5525.4 · TC-5815 · the flag left set by the undo", INBOX, [(
        r'''    gone = set(urls)
    task.urls = [u for u in task.urls if u not in gone]
    if type(blocked_before) is bool:
        task.blocked = blocked_before''',
        r'''    gone = set(urls)
    task.urls = [u for u in task.urls if u not in gone]''',
    )], "TC_5815", "tests/test_capture_wait.py"),

    # ---- HLR-5526: the undo of the filing ---------------------------------- #
    ("NC-5526.1 · TC-5813 · the shipped unchanged check, blocked off", INBOX, [(
        r'''    blocked = entry.get("blocked_before") is False and wait_of(entry["text"]) is not None''',
        r'''    blocked = False''',
    )], "TC_5813", "tests/test_capture_wait.py"),

    ("NC-5526.2 · TC-5814 · the record dropped when the task is gone", INBOX, [(
        r'''            if task is None or task.archived:      # archived counts as gone (R-E1-31, R-E3-5)
                return UndoOutcome("gone", entry["text"], None), None''',
        r'''            if task is None or task.archived:      # NC-5814: the record dropped, the note lost
                return UndoOutcome("failed", "", None), None''',
    )], "TC_5814", "tests/test_capture_wait.py"),
]


def validate_anchors() -> list[str]:
    problems = []
    for name, product, replacements, _k, _tf in MUTANTS:
        text = (REPO / product).read_text(encoding="utf-8")
        for old, _new in replacements:
            count = text.count(old)
            if count != 1:
                problems.append(f"{name}: {product} anchor occurs {count}x: {old[:70]!r}")
    return problems


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(REPO / name, TREE / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    examples = (REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD3" / "examples")
    shutil.copytree(examples, TREE / ".dev-flow" / "2026-12-11-batch-02" / "incD3" / "examples",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")


def run_pytest(k: str, testfile: str) -> tuple[int, str]:
    env = os.environ.copy()
    env["HOME"] = str(HOME_DIR)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("PYTHONPATH", None)
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q",
         "--basetemp", str(SCRATCH / "pytest-tmp"), testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=TIMEOUT, env=env,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-4:])
    return proc.returncode, tail


def main() -> int:
    problems = validate_anchors()
    if problems:
        print("ANCHOR PROBLEMS before battery (fix and rerun):")
        for line in problems:
            print("  ", line)
        return 2
    prepare_tree()
    pristine = {p: (TREE / p).read_text(encoding="utf-8") for p in (INBOX, APP)}
    lines = [f"mutant-run: {len(MUTANTS)} mutants, one per E1 negative control "
             f"(incD3, batch 2026-12-11-batch-02)", f"tree: {TREE}", ""]
    for name, product, replacements, k, testfile in MUTANTS:
        shutil.rmtree(TREE / "taskboard" / "__pycache__", ignore_errors=True)
        shutil.rmtree(TREE / "tests" / "__pycache__", ignore_errors=True)
        shutil.rmtree(SCRATCH / "pytest-tmp", ignore_errors=True)
        shutil.rmtree(HOME_DIR, ignore_errors=True)
        HOME_DIR.mkdir(parents=True)
        for path, text in pristine.items():
            (TREE / path).write_text(text, encoding="utf-8")
        source = TREE / product
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name} | {product} | -k {k} | TIMEOUT (needs ruling)")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name} | {product} | -k {k} | {verdict} (exit {code})")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    for path, text in pristine.items():
        (TREE / path).write_text(text, encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
