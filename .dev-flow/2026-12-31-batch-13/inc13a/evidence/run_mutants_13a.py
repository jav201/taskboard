"""Mutant runner for Batch 13, inc13a (adapted from dev-flow mutant_runner_template.py)."""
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
    ("LLR-6301.1", ".githooks/pre-commit", "__CHMOD_0644__", ""),
    ("LLR-6301.2", ".githooks/pre-commit",
     'if command -v python3 >/dev/null 2>&1 && python3 -c "" >/dev/null 2>&1; then',
     "if false; then"),
    ("LLR-6302.1", "taskboard/app.py",
     'if hasattr(os, "startfile"):\n                os.startfile(ref)\n            else:\n                webbrowser.open(resolved.as_uri())',
     "os.startfile(ref)"),
    ("LLR-6302.2", "taskboard/app.py",
     "if resolved.suffix.lower() not in IMAGE_EXTS:\n                return",
     "if False:\n                return"),
    ("LLR-6303.1", "taskboard/boards.py",
     'except PermissionError:\n            if os.name != "nt":\n                raise\n            fd = None',
     "except PermissionError:\n            fd = None"),
    ("LLR-6303.2", "taskboard/boards.py",
     'except PermissionError:\n            if os.name != "nt":\n                raise\n            fd = None',
     "except PermissionError:\n            raise"),
    ("LLR-6304.1", "taskboard/boards.py",
     "if st is None or not stat.S_ISREG(st.st_mode):",
     "if st is None:"),
    ("LLR-6304.2", "taskboard/models.py",
     "if st is None or not stat.S_ISREG(st.st_mode):",
     "if st is None:"),
    ("LLR-6304.3", "taskboard/models.py",
     'with open(backup, "xb") as dst:',
     'with open(backup, "wb") as dst:'),
    ("LLR-6304.4", "taskboard/boards.py",
     'return "" if p.is_file() else "file unreadable"',
     'return ""'),
]


def validate(root):
    bad = []
    for name, rel, old, _ in ANCHORS:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            bad.append(f"{name}: {rel} is missing")
            continue
        if old == "__CHMOD_0644__":
            continue
        text = open(path, encoding="utf-8").read()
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
                "tests/test_batch13_inc13a.py"]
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
        if old == "__CHMOD_0644__":
            os.chmod(path, 0o644)
            return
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
        print("usage: run_mutants_13a.py <mutants.txt>", file=sys.stderr)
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
