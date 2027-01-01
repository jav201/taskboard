"""Mutant runner for Batch 14, inc14c (adapted from dev-flow mutant_runner_template.py)."""
import os
import shutil
import subprocess
import sys
import tempfile

TIMEOUT = 60
IGNORE = shutil.ignore_patterns(
    ".git", "__pycache__", ".venv", ".claude",
    "_tui_prism_proposal", ".s19tool", "prototypes", "docs", "brand",
)

ANCHORS = [
    ("LLR-6405.1", "taskboard/views.py",
     "            if bx1 - bx0 >= 2 and x == bx1 - 1:\n"
     "                return (\"resize\", tid)",
     "            if False:\n"
     "                return (\"resize\", tid)"),
    ("LLR-6405.2", "taskboard/app.py",
     "        return (delta if s is not None else 0, delta if d is not None else 0)",
     "        return (delta, delta)"),
    ("LLR-6405.3", "taskboard/app.py",
     "            ok = self._apply_cascade(task, sd, dd)",
     "            ok = False"),
    ("LLR-6405.4", "taskboard/app.py",
     "        if self._drag is not None:\n"
     "            self._drag_cancel()\n"
     "            return",
     "        if False:\n"
     "            self._drag_cancel()\n"
     "            return"),
    ("LLR-6405.5", "taskboard/views.py",
     "    if (isinstance(start_x, bool) or isinstance(cur_x, bool)\n"
     "            or not isinstance(start_x, int) or not isinstance(cur_x, int)\n"
     "            or start_x < 0 or cur_x < 0):\n"
     "        return 0",
     "    if (not isinstance(start_x, int) or not isinstance(cur_x, int)\n"
     "            or start_x < 0 or cur_x < 0):\n"
     "        return 0"),
    ("LLR-6406.1", "taskboard/views.py",
     "    if \"body_y1\" in kb:\n"
     "        by1 = kb.get(\"body_y1\")\n"
     "        if isinstance(by1, bool) or not isinstance(by1, int) or y >= by1:\n"
     "            return None",
     "    if False:\n"
     "        by1 = kb.get(\"body_y1\")\n"
     "        if isinstance(by1, bool) or not isinstance(by1, int) or y >= by1:\n"
     "            return None"),
    ("LLR-6406.2", "taskboard/app.py",
     "        canon_target = own_phases.get(target_phase.strip().lower())\n"
     "        if canon_target is None or canon_target == task.phase:\n"
     "            self._restore_drag_status(prior)\n"
     "            return False",
     "        canon_target = target_phase\n"
     "        if canon_target == task.phase:\n"
     "            self._restore_drag_status(prior)\n"
     "            return False"),
    ("LLR-6406.3", "taskboard/app.py",
     "        if drag.get(\"active\"):\n"
     "            self._suppress_click = True\n"
     "            self._restore_drag_status(drag.get(\"prior_outcome\", (\"\", False)))",
     "        if drag.get(\"active\"):\n"
     "            self._suppress_click = True"),
    ("LLR-6406.4", "taskboard/app.py",
     "        if (self.view_mode == \"kanban\"\n"
     "                and self.kanban_presentation in (\"grouped\", \"lanes\")\n"
     "                and isinstance(self._hit_map.get(\"kanban\"), dict)):",
     "        if self.view_mode == \"kanban\":"),
]


def validate(root):
    bad = []
    for name, rel, old, _ in ANCHORS:
        path = os.path.join(root, rel)
        text = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
        if text.count(old) != 1:
            bad.append(f"{name}: {rel} does not hold the anchor exactly once (count={text.count(old)})")
    return bad


def scratch_run(root, edit=None):
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "tree")
        home = os.path.join(tmp, "home")
        os.makedirs(home)
        shutil.copytree(root, work, ignore=IGNORE)
        if edit:
            edit(work)
        env = dict(os.environ)
        env.pop("NO_COLOR", None)
        env["HOME"] = home
        env["PYTHONPATH"] = work
        argv = [sys.executable, "-m", "pytest", "-q", f"--basetemp={home}/pt",
                "tests/test_batch14_inc14c.py"]
        run = subprocess.run(
            argv, cwd=work, env=env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=TIMEOUT,
        )
    last = (run.stdout + run.stderr).strip().splitlines()[-1:] or ["no output"]
    return run.returncode, last[0]


def run_one(root, anchor):
    name, rel, old, new = anchor

    def mutate(work):
        path = os.path.join(work, rel)
        text = open(path, encoding="utf-8").read()
        open(path, "w", encoding="utf-8", newline="\n").write(text.replace(old, new, 1))

    try:
        code, last = scratch_run(root, mutate)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", f"no verdict within {TIMEOUT} s"
    return ("KILLED" if code else "SURVIVED"), last


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: run_mutants_14c.py <mutants.txt>", file=sys.stderr)
        return 2
    root = os.getcwd()
    bad = validate(root)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 2
    code, last = scratch_run(root)
    if code:
        print(f"baseline failed (exit {code}): {last}", file=sys.stderr)
        return 2
    lines = [f"mutant-run: {len(ANCHORS)} mutant(s)"]
    for anchor in ANCHORS:
        verdict, detail = run_one(root, anchor)
        lines += [f"{anchor[0]}: {verdict}", f"    {detail}", ""]
    os.makedirs(os.path.dirname(os.path.abspath(args[0])), exist_ok=True)
    with open(args[0], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
