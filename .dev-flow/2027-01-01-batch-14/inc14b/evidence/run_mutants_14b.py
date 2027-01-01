"""Mutant runner for Batch 14, inc14b (adapted from dev-flow mutant_runner_template.py)."""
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
    ("LLR-6403.1", "taskboard/app.py",
     "            _ns, base, params = parse_action(k.action)\n"
     "            if self.check_action(base, params) is False:\n"
     "                continue",
     "            _ns, base, params = parse_action(k.action)\n"
     "            if False:\n"
     "                continue"),
    ("LLR-6403.2", "taskboard/modals.py",
     "            if 0 <= idx < len(self._items):\n"
     "                event.stop()\n"
     "                self.dismiss(self._items[idx][2])",
     "            if 0 <= idx < len(self._items):\n"
     "                event.stop()\n"
     "                self.dismiss(None)"),
    ("LLR-6403.3", "taskboard/modals.py",
     "        if not box.region.contains(event.screen_x, event.screen_y):\n"
     "            event.stop()\n"
     "            self.dismiss(None)\n"
     "            return",
     "        if False:\n"
     "            event.stop()\n"
     "            self.dismiss(None)\n"
     "            return"),
    ("LLR-6403.4", "taskboard/ribbon.py",
     "        if self._text:\n"
     "            self.update(format_outcome(self._text, self._undo, w))",
     "        if self._text and not self._hover:\n"
     "            self.update(format_outcome(self._text, self._undo, w))"),
    ("LLR-6403.5", "taskboard/modals.py",
     "        mx = max(0, min(self._anchor[0], term_w - box_w))",
     "        mx = self._anchor[0]"),
    ("LLR-6404.1", "taskboard/ribbon.py",
     "        if span[0] <= cx < span[1]:\n"
     "            event.stop()\n"
     "            await self.app.run_action(\"undo\")",
     "        if cx >= 0:\n"
     "            event.stop()\n"
     "            await self.app.run_action(\"undo\")"),
    ("LLR-6404.2", "taskboard/views.py",
     "        if board.phases and plan.rail_w > 0:\n"
     "            _add_hit(hit_map, 1, rail_x0, rail_x0 + plan.rail_w, \"chip\", \"collapse_toggle\")",
     "        if False:\n"
     "            _add_hit(hit_map, 1, rail_x0, rail_x0 + plan.rail_w, \"chip\", \"collapse_toggle\")"),
    ("LLR-6404.3", "taskboard/app.py",
     "            if target == \"focus_exit\":\n"
     "                if self.focused_project_id is None:\n"
     "                    return False\n"
     "                self.focused_project_id = None",
     "            if target == \"focus_exit\":\n"
     "                self.action_focus_exit()\n"
     "                return True\n"
     "                self.focused_project_id = None"),
    ("LLR-6404.4", "taskboard/modals.py",
     "            if (chain >= 2 and self._last_day_click is not None\n"
     "                    and self._last_day_click[0] == event.screen_x\n"
     "                    and self._last_day_click[1] == event.screen_y):",
     "            if False:"),
    ("LLR-6404.5", "taskboard/modals.py",
     "    if (isinstance(x, bool) or isinstance(y, bool)\n"
     "            or not isinstance(x, int) or not isinstance(y, int)\n"
     "            or x < 0 or y <= 0):",
     "    if not isinstance(x, int) or not isinstance(y, int) or x < 0 or y < 0:"),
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
                "tests/test_batch14_inc14b.py"]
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
        print("usage: run_mutants_14b.py <mutants.txt>", file=sys.stderr)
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
