#!/usr/bin/env python3
"""E4 mutant battery for incD1 (batch 2026-12-11-batch-02) — negative controls.

Filled from the dev-flow mutant runner template. One MUTANTS entry per `*NC:*`
line of `incD1/01-requirements.md` (32 lines, one per LLR, each naming its TC).
Each mutant:

- is applied to the PRISTINE copy of its product file, one mutant at a time, in
  a scratch copy of the tree (never this worktree);
- is anchored to an exact snippet that must occur EXACTLY ONCE in the pristine
  file (checked before the battery — no anchor, no verdict);
- targets exactly one TC node with `-k`;
- overruns of 300 s are TIMEOUT, a finding, never a kill.

Every pytest process runs with HOME (and the XDG dirs) moved to a scratch
folder: no test and no check touches the operator's real clipboard or home.

Usage:  .venv/bin/python mutant_runner.py [scratch-dir]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]      # <repo>/evidence/inc/batch/.dev-flow
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-11-batch-02/incD1/evidence/e4-incD1-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path("/home/javierg/.hermes/cache/scratch") / "e4-incD1-mutants")
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"
TESTS = "tests/test_capture_links.py"
PRODUCT_FILES = ("taskboard/models.py", "taskboard/inbox.py", "taskboard/app.py")
TIMEOUT = 300

# (control id, TC, product file, [(old, new), ...], pytest -k expression)
# `old` is an exact snippet of the pristine file, occurring exactly once.  The
# replacement implements the fault the NC describes; the target TC must go RED.
MUTANTS = [
    # ---- HLR-5501: ctrl+v reads the platform's first working reader ----------
    ("NC-LLR-5501.1", "TC-5701", "taskboard/models.py", [(
        "        if sys.platform == \"win32\":\n"
        "            return _clean_clipboard_text(_win_clipboard_text())\n"
        "        import subprocess",
        "        import subprocess",
    )], "TC_5701"),
    ("NC-LLR-5501.2", "TC-5702", "taskboard/models.py", [(
        "    if sys.platform == \"darwin\":\n"
        "        return ((\"pbpaste\",),)",
        "    if sys.platform == \"darwin\":\n"
        "        return ((\"xclip\", \"-selection\", \"clipboard\", \"-o\"),)",
    )], "TC_5702"),
    ("NC-LLR-5501.3", "TC-5703", "taskboard/models.py", [(
        "    if sys.platform == \"darwin\":\n"
        "        return ((\"pbpaste\",),)\n"
        "    if os.environ.get(\"WAYLAND_DISPLAY\"):\n"
        "        return ((\"wl-paste\", \"--no-newline\"),\n"
        "                (\"xclip\", \"-selection\", \"clipboard\", \"-o\"),\n"
        "                (\"xsel\", \"-b\", \"-o\"))\n"
        "    return ((\"xclip\", \"-selection\", \"clipboard\", \"-o\"),\n"
        "            (\"xsel\", \"-b\", \"-o\"))",
        "    return ((\"pbpaste\",),\n"
        "            (\"xclip\", \"-selection\", \"clipboard\", \"-o\"),\n"
        "            (\"xsel\", \"-b\", \"-o\"))",
    )], "TC_5703"),
    ("NC-LLR-5501.4", "TC-5704", "taskboard/models.py", [(
        "    if os.environ.get(\"WAYLAND_DISPLAY\"):\n"
        "        return ((\"wl-paste\", \"--no-newline\"),\n"
        "                (\"xclip\", \"-selection\", \"clipboard\", \"-o\"),\n"
        "                (\"xsel\", \"-b\", \"-o\"))\n"
        "    return ((\"xclip\", \"-selection\", \"clipboard\", \"-o\"),\n"
        "            (\"xsel\", \"-b\", \"-o\"))",
        "    return ((\"wl-paste\", \"--no-newline\"),\n"
        "            (\"xclip\", \"-selection\", \"clipboard\", \"-o\"),\n"
        "            (\"xsel\", \"-b\", \"-o\"))",
    )], "TC_5704"),
    ("NC-LLR-5501.5", "TC-5705", "taskboard/models.py", [(
        "        for argv in _text_readers():\n"
        "            try:\n"
        "                res = subprocess.run(list(argv), capture_output=True, timeout=2)\n"
        "            except (OSError, subprocess.SubprocessError):\n"
        "                continue",
        "        for argv in _text_readers():\n"
        "            res = subprocess.run(list(argv), capture_output=True, timeout=2)",
    )], "TC_5705"),
    ("NC-LLR-5501.6", "TC-5706", "taskboard/app.py", [(
        "        text = grab_clipboard_text()\n"
        "        if not text:\n"
        "            self.notify(\"Clipboard has no text.\", title=\"Capture\",\n"
        "                        severity=\"warning\", markup=False)\n"
        "            return",
        "        text = grab_clipboard_text()\n"
        "        if not text:\n"
        "            return",
    )], "TC_5706"),
    ("NC-LLR-5501.7", "TC-5707", "taskboard/models.py", [(
        "    return strip_controls(text)[:_MAX_PASTE_CHARS] or None",
        "    return text",
    )], "TC_5707"),
    ("NC-LLR-5501.8", "TC-5708", "taskboard/app.py", [(
        "        return line\n"
        "\n"
        "\n"
        "class CaptureView(Screen[None]):",
        "        return line\n"
        "\n"
        "    def _on_paste(self, event) -> None:\n"
        "        text = grab_clipboard_text()\n"
        "        if text:\n"
        "            self.insert(text)\n"
        "        event.stop()\n"
        "\n"
        "\n"
        "class CaptureView(Screen[None]):",
    )], "TC_5708"),
    # ---- HLR-5502: ctrl+c writes through the first working writer ------------
    ("NC-LLR-5502.1", "TC-5709", "taskboard/models.py", [(
        "        if sys.platform == \"win32\":\n"
        "            return _win_clipboard_set(text)",
        "        pass",
    )], "TC_5709"),
    ("NC-LLR-5502.2", "TC-5710", "taskboard/models.py", [(
        "        return ((\"pbcopy\",),)",
        "        return ((\"pbcopy\",), (\"xsel\", \"-b\", \"-i\"))",
    )], "TC_5710"),
    ("NC-LLR-5502.3", "TC-5711", "taskboard/models.py", [(
        "    if os.environ.get(\"WAYLAND_DISPLAY\"):\n"
        "        return ((\"wl-copy\",),\n"
        "                (\"xclip\", \"-selection\", \"clipboard\", \"-i\"),\n"
        "                (\"xsel\", \"-b\", \"-i\"))\n"
        "    return ((\"xclip\", \"-selection\", \"clipboard\", \"-i\"),\n"
        "            (\"xsel\", \"-b\", \"-i\"))",
        "    return ((\"xclip\", \"-selection\", \"clipboard\", \"-i\"),\n"
        "            (\"xsel\", \"-b\", \"-i\"))",
    )], "TC_5711"),
    ("NC-LLR-5502.4", "TC-5712", "taskboard/models.py", [(
        "        for argv in _text_writers():\n"
        "            try:\n"
        "                res = subprocess.run(list(argv), input=text.encode(\"utf-8\"),\n"
        "                                     timeout=2, capture_output=True)\n"
        "            except (OSError, subprocess.SubprocessError):\n"
        "                continue",
        "        for argv in _text_writers():\n"
        "            res = subprocess.run(list(argv), input=text.encode(\"utf-8\"),\n"
        "                                 timeout=2, capture_output=True)",
    )], "TC_5712"),
    ("NC-LLR-5502.5", "TC-5713", "taskboard/app.py", [(
        "        if stash_clipboard_text(selected):",
        "        if True:",
    )], "TC_5713"),
    # ---- HLR-5503: alt+i attaches Pillow's image on every platform -----------
    ("NC-LLR-5503.1", "TC-5714", "taskboard/models.py", [(
        "    try:\n"
        "        data = ImageGrab.grabclipboard()\n"
        "    except Exception:\n"
        "        return None",
        "    import subprocess\n"
        "    try:\n"
        "        subprocess.run([\"wl-paste\", \"-t\", \"image\"],\n"
        "                       capture_output=True, timeout=2)\n"
        "        data = None\n"
        "    except Exception:\n"
        "        return None",
    )], "TC_5714"),
    ("NC-LLR-5503.2", "TC-5715", "taskboard/app.py", [(
        "        j = part.end\n"
        "        while j >= part.start and pad.document.get_line(j).strip() == \"\":\n"
        "            j -= 1\n"
        "        if j < part.start:\n"
        "            j = part.end\n"
        "        line = pad.document.get_line(j)\n"
        "        pad.insert(\"\".join(\"\\nimg: \" + n for n in res.names), (j, len(line)))",
        "        j = len(pad.text.split(\"\\n\")) - 1\n"
        "        line = pad.document.get_line(j)\n"
        "        pad.insert(\"\".join(\"\\nimg: \" + n for n in res.names), (j, len(line)))",
    )], "TC_5715"),
    ("NC-LLR-5503.3", "TC-5716", "taskboard/inbox.py", [(
        "                shutil.copy2(p, folder / name)",
        "                shutil.move(p, folder / name)",
    )], "TC_5716"),
    ("NC-LLR-5503.4", "TC-5717", "taskboard/models.py", [(
        "    try:\n"
        "        data = ImageGrab.grabclipboard()\n"
        "    except Exception:\n"
        "        return None",
        "    data = ImageGrab.grabclipboard()",
    )], "TC_5717"),
    ("NC-LLR-5503.5", "TC-5718", "taskboard/inbox.py", [(
        "        candidates = [p for p in grabbed\n"
        "                      if isinstance(p, str)\n"
        "                      and Path(p).suffix.lower() in IMAGE_EXTS\n"
        "                      and os.path.isfile(p)]",
        "        candidates = [p for p in grabbed if isinstance(p, str)]",
    )], "TC_5718"),
    # ---- HLR-5504: what counts as a note's URL ------------------------------
    ("NC-LLR-5504.1", "TC-5719", "taskboard/inbox.py", [(
        "            url = views.valid_url(strip_controls(line[start:end]))",
        "            url = views.valid_url(line[start:end])",
    )], "TC_5719"),
    ("NC-LLR-5504.2", "TC-5720", "taskboard/inbox.py", [(
        "        token = strip_controls(match.group(0))\n"
        "        if len(token) > URL_MAX_CHARS:\n"
        "            continue\n"
        "        if views.valid_url(token):",
        "        token = strip_controls(match.group(0))\n"
        "        if views.valid_url(token):",
    )], "TC_5720"),
    ("NC-LLR-5504.3", "TC-5721", "taskboard/inbox.py", [(
        "            if url and url not in seen:\n"
        "                seen.add(url)\n"
        "                urls.append(url)",
        "            if url:\n"
        "                urls.append(url)",
    )], "TC_5721"),
    ("NC-LLR-5504.4", "TC-5732", "taskboard/inbox.py", [(
        "            spans.append(match.span())",
        "            spans.append(match.span())\n"
        "            break",
    )], "TC_5732"),
    # ---- HLR-5505: the rail's link count ------------------------------------
    # The line-count fault lives where the note is read (_paint), not in
    # rail_rows, which only receives the count.
    ("NC-LLR-5505.1", "TC-5722", "taskboard/app.py", [(
        "            rail_notes.append(RailNote(nt.title, len(nt.images), opts,\n"
        "                                       self.chosen(p.text), self._hits[p.text],\n"
        "                                       len(nt.urls)))",
        "            rail_notes.append(RailNote(nt.title, len(nt.images), opts,\n"
        "                                       self.chosen(p.text), self._hits[p.text],\n"
        "                                       len(p.text.split(\"\\n\"))))",
    )], "TC_5722"),
    ("NC-LLR-5505.2", "TC-5723", "taskboard/app.py", [(
        "        if note.links:\n"
        "            if note.links == 1:\n"
        "                r.append(\"  \u2197 1 link\", HEX[\"amber\"])\n"
        "            elif note.links <= 99:\n"
        "                r.append(f\"  \u2197 {note.links} links\", HEX[\"amber\"])\n"
        "            else:\n"
        "                r.append(\"  \u2197 99+ links\", HEX[\"amber\"])",
        "        if note.links == 1:\n"
        "            r.append(\"  \u2197 1 link\", HEX[\"amber\"])\n"
        "        elif note.links <= 99:\n"
        "            r.append(f\"  \u2197 {note.links} links\", HEX[\"amber\"])\n"
        "        else:\n"
        "            r.append(\"  \u2197 99+ links\", HEX[\"amber\"])",
    )], "TC_5723"),
    ("NC-LLR-5505.3", "TC-5724", "taskboard/app.py", [(
        "                r.append(\"  \u2197 99+ links\", HEX[\"amber\"])",
        "                r.append(f\"  \u2197 {note.links} links\", HEX[\"amber\"])",
    )], "TC_5724"),
    # ---- HLR-5506: filing carries the URLs into the links -------------------
    ("NC-LLR-5506.1", "TC-5725", "taskboard/inbox.py", [(
        "    task = Task(title, project_id=pid, phase=live.phases[0], notes=notes,\n"
        "                urls=list(written), images=paths, id=tid)",
        "    task = Task(title, project_id=pid, phase=live.phases[0], notes=notes,\n"
        "                urls=[], images=paths, id=tid)",
    )], "TC_5725"),
    ("NC-LLR-5506.2", "TC-5726", "taskboard/inbox.py", [(
        "            written = tuple(nt.urls[:50])\n"
        "            title, notes = _task_fields(note, set(moved), written)\n"
        "            if clean_name is not None:",
        "            written = tuple(nt.urls)\n"
        "            title, notes = _task_fields(note, set(moved), written)\n"
        "            if clean_name is not None:",
    )], "TC_5726"),
    ("NC-LLR-5506.3", "TC-5727", "taskboard/inbox.py", [(
        "        urls=list(urls),",
        "        urls=[],",
    )], "TC_5727"),
    # ---- HLR-5507: which lines the notes keep ------------------------------
    ("NC-LLR-5507.1", "TC-5728", "taskboard/inbox.py", [(
        "        if _url_only_written(line, written_urls):\n"
        "            continue",
        "        if False and _url_only_written(line, written_urls):\n"
        "            continue",
    )], "TC_5728"),
    ("NC-LLR-5507.2", "TC-5729", "taskboard/inbox.py", [(
        "        if _url_only_written(line, written_urls):\n"
        "            continue",
        "        if url_spans(line):\n"
        "            continue",
    )], "TC_5729"),
    ("NC-LLR-5507.3", "TC-5730", "taskboard/inbox.py", [(
        "    return all(views.valid_url(strip_controls(line[s:e])) in written\n"
        "               for s, e in spans)",
        "    return any(views.valid_url(strip_controls(line[s:e])) in written\n"
        "               for s, e in spans)",
    )], "TC_5730"),
    ("NC-LLR-5507.4", "TC-5731", "taskboard/inbox.py", [(
        "    for i, line in enumerate(lines):\n"
        "        if image_name(line) is None and strip_controls(_visible(line)).strip():\n"
        "            return i\n"
        "    return None",
        "    for i, line in enumerate(lines):\n"
        "        if image_name(line) is None and strip_controls(_visible(line)).strip():\n"
        "            tokens = re.findall(r\"\\S+\", line)\n"
        "            if tokens and len(url_spans(line)) == len(tokens):\n"
        "                continue\n"
        "            return i\n"
        "    return None",
    )], "TC_5731"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    """Every `old` must occur exactly once in its pristine product file."""
    problems: list[str] = []
    for control, tc, filename, replacements, _k in MUTANTS:
        text = (REPO / filename).read_text(encoding="utf-8")
        for old, _new in replacements:
            count = text.count(old)
            if count == 0:
                problems.append(f"{control}/{tc}: ANCHOR-MISSING {old[:70]!r}")
            elif count > 1:
                problems.append(f"{control}/{tc}: ANCHOR-AMBIGUOUS x{count} {old[:70]!r}")
    return problems


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(REPO / name, TREE / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
    # the case file reads its expected values from the increment's examples
    examples = TREE / ".dev-flow/2026-12-11-batch-02/incD1/examples"
    examples.mkdir(parents=True)
    for name in ("examples.json", "compute_examples.py"):
        shutil.copy2(REPO / ".dev-flow/2026-12-11-batch-02/incD1/examples" / name,
                     examples / name)


def _env() -> dict:
    env = os.environ.copy()
    env["HOME"] = str(HOME)
    env["XDG_CONFIG_HOME"] = str(HOME / ".config")
    env["XDG_CACHE_HOME"] = str(HOME / ".cache")
    env["XDG_DATA_HOME"] = str(HOME / ".local/share")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("PYTHONPATH", None)          # never import the worktree's package
    env.pop("WAYLAND_DISPLAY", None)     # the tests set it themselves
    return env


def run_pytest(k: str | None, timeout: int = TIMEOUT) -> tuple[int, str]:
    argv = [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", TESTS]
    if k:
        argv += ["-k", k]
    proc = subprocess.run(argv, cwd=TREE, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout,
                          env=_env())
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    problems = validate_anchors()
    if problems:
        print("ANCHOR PROBLEMS before battery (fix and rerun):")
        for line in problems:
            print("  ", line)
        return 2
    prepare_tree()
    HOME.mkdir(parents=True, exist_ok=True)
    pristine = {f: (TREE / f).read_text(encoding="utf-8") for f in PRODUCT_FILES}

    lines = [
        "mutant battery — incD1, batch 2026-12-11-batch-02",
        f"planned E1 negative controls: {len(MUTANTS)} (one per LLR, each naming its TC)",
        f"product files: {', '.join(PRODUCT_FILES)}",
        f"target test file: {TESTS}",
        f"per-mutant timeout: {TIMEOUT} s; interpreter: {PY}",
        "each mutant applied to a pristine copy in a scratch tree; HOME moved to a scratch folder",
        "",
    ]

    # pre-flight: the pristine scratch tree is green for the whole case file
    code, tail = run_pytest(None)
    baseline = "GREEN" if code == 0 else f"NOT-GREEN (exit {code})"
    lines.append(f"baseline (pristine tree, whole case file): {baseline}")
    for t in tail.splitlines():
        lines.append(f"    {t}")
    lines.append("")

    table = []
    counts = {"KILLED": 0, "SURVIVED": 0, "TIMEOUT": 0,
              "ANCHOR-MISSING": 0, "NO-TESTS": 0}
    for control, tc, filename, replacements, k in MUTANTS:
        for f, text in pristine.items():
            (TREE / f).write_text(text, encoding="utf-8")
        text = pristine[filename]
        applied = True
        for old, new in replacements:
            if text.count(old) != 1:
                applied = False
                break
            text = text.replace(old, new, 1)
        if not applied:
            verdict = "ANCHOR-MISSING"
            counts[verdict] += 1
            table.append((control, tc, filename, verdict))
            lines.append(f"{control} {tc} {filename}: ANCHOR-MISSING (never a verdict)")
            lines.append("")
            continue
        (TREE / filename).write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k)
        except subprocess.TimeoutExpired:
            verdict = "TIMEOUT"
            counts[verdict] += 1
            table.append((control, tc, filename, verdict))
            lines.append(f"{control} {tc} {filename}: TIMEOUT (needs ruling, "
                         f"not a kill; {TIMEOUT} s)")
            lines.append("")
            continue
        if code == 0:
            verdict = "SURVIVED"
        elif code == 5:
            verdict = "NO-TESTS"          # -k matched nothing: nothing proved
        else:
            verdict = "KILLED"
        counts[verdict] += 1
        table.append((control, tc, filename, verdict))
        note = "" if verdict == "KILLED" else "  <-- finding"
        lines.append(f"{control} {tc} {filename}: {verdict} (exit {code})")
        lines.append(f"    target -k {k}{note}")
        for t in tail.splitlines():
            lines.append(f"    {t}")
        lines.append("")

    for f, text in pristine.items():
        (TREE / f).write_text(text, encoding="utf-8")

    lines.append("TABLE")
    lines.append(f"{'control':<16} {'TC':<8} {'file':<22} verdict")
    for control, tc, filename, verdict in table:
        lines.append(f"{control:<16} {tc:<8} {filename:<22} {verdict}")
    lines.append("")
    lines.append("TOTALS  " + "  ".join(f"{k}={v}" for k, v in counts.items())
                 + f"  mutants={len(MUTANTS)}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
