"""Mutant runner for Batch 14, inc14a (adapted from dev-flow mutant_runner_template.py)."""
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
    ("LLR-6401.1", "taskboard/views.py",
     "            ny = y + delta if y >= min_y else y",
     "            ny = y + delta"),
    ("LLR-6401.2", "taskboard/views.py",
     "    if (isinstance(x, bool) or isinstance(y, bool)\n"
     "            or not isinstance(x, int) or not isinstance(y, int)\n"
     "            or x < 0 or y < 0):",
     "    if not isinstance(x, int) or not isinstance(y, int) or x < 0 or y < 0:"),
    ("LLR-6401.3", "taskboard/app.py",
     "            if self._stage_scope() is not None:\n"
     "                self.stage_sel = (\"task\", target)\n"
     "                self._mirror_stage_sel()",
     "            if False:\n"
     "                self.stage_sel = (\"task\", target)\n"
     "                self._mirror_stage_sel()"),
    ("LLR-6401.4", "taskboard/app.py",
     "            if chain >= 2:\n"
     "                self.action_details()",
     "            if False:\n"
     "                self.action_details()"),
    ("LLR-6401.5", "taskboard/app.py",
     "        if not self._board_mouse_active() or self.view_mode not in self._WHEEL_VIEWS:\n"
     "            return False",
     "        if not self._board_mouse_active():\n"
     "            return False"),
    ("LLR-6401.6", "taskboard/app.py",
     "        return (len(self.screen_stack) == 1\n"
     "                and getattr(self, \"_when_strip\", None) is None\n"
     "                and not self._tray_open\n"
     "                and not self._pinfo_open)",
     "        return (len(self.screen_stack) == 1\n"
     "                and getattr(self, \"_when_strip\", None) is None\n"
     "                and not self._pinfo_open)"),
    ("LLR-6402.1", "taskboard/keymap.py",
     "        w = vis(text)\n"
     "        spans.append((pos, pos + w, keys[idx]))\n"
     "        pos += w",
     "        w = vis(text)\n"
     "        spans.append((pos, pos + max(1, w - 1), keys[idx]))\n"
     "        pos += w"),
    ("LLR-6402.2", "taskboard/keymap.py",
     "        if (event.button != 1\n"
     "                or len(self.app.screen_stack) != 1\n"
     "                or self.screen is not self.app.screen):\n"
     "            return",
     "        if event.button != 1:\n"
     "            return"),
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
                "tests/test_batch14_inc14a.py"]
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
        print("usage: run_mutants_14a.py <mutants.txt>", file=sys.stderr)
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
