"""Mutant runner for Batch 13, inc13b (adapted from dev-flow mutant_runner_template.py)."""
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
    ("LLR-6305.1", "taskboard/app.py",
     "                try:\n                    to_content(message)\n                except Exception:\n                    safe_markup = False",
     "                pass"),
    ("LLR-6305.2", "taskboard/app.py",
     "        safe_markup = bool(markup)",
     "        safe_markup = False"),
    ("LLR-6306.1", "taskboard/app.py",
     "            try:\n                board.log_next(back, undo=True)\n                board.save_atomic()",
     "            try:\n                board.log_next(back, undo=True)\n                board.save()"),
    ("LLR-6306.2", "taskboard/app.py",
     "        def fail_save(exc, entry, rollback):\n            board._log_write(False)",
     "        def fail_save(exc, entry, rollback):\n            pass"),
    ("LLR-6306.3", "taskboard/models.py",
     "        if atomic:\n            self.save_atomic()\n        else:\n            self.save()",
     "        self.save()"),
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
                "tests/test_batch13_inc13b.py"]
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
        print("usage: run_mutants_13b.py <mutants.txt>", file=sys.stderr)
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
