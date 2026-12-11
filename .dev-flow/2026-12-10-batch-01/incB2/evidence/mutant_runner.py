#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls (incB2, taskboard).

Filled from the template for taskboard incB2.  One mutant per E1 negative
control of `.dev-flow/2026-12-10-batch-01/incB2/01-requirements.md` —
seventeen controls, LLR-5111.1..9 and LLR-5112.1..8.  Two product files:
`taskboard/dates.py` (the pure engine) and `taskboard/modals.py` (the two
dialogs), so each mutant names its own file.  Generated evidence, never
typed by hand.

Contract:
- Each mutant is applied to the PRISTINE working-tree copy of the product
  file, one mutant at a time, in a scratch copy of the tree (never the
  working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs (run `validate_anchors()` first); a missing anchor is
  ANCHOR-MISSING and never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed
  green — a finding) / ANCHOR-MISSING (edit did not apply — fix the anchor)
  / TIMEOUT (the run outlived the per-mutant budget — a finding to rule,
  never a kill).
- Run pytest with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`; target ONE node family per mutant with `-k`.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/incB2-mut")   # this worktree root
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-10-batch-01/incB2/evidence/e4-incB2-mutants.txt"
SCRATCH = Path("/tmp/claude-1000/s/237172654234/scratchpad/mut-b2/scratch")
TREE = SCRATCH / "tree"

# (name, product file, [(old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  Multi-part mutants use several replacements in one
# entry.  Every mutant makes ONE named observable wrong that the target node
# asserts (the negative control's bug, as written in §4 NC lines).
MUTANTS = [
    # LLR-5111.1 NC: store the field text without reading it (base) ->
    # `2026-1-31` is stored.  The ISO branch must stop reading the date and
    # store today instead.
    ("LLR-5111.1 store-iso-unread", "taskboard/dates.py", [(
        "            found = date.fromisoformat(w)",
        "            found = today",
    )], "test_TC_5221", "tests/test_date_words.py"),

    # LLR-5111.2 NC: count from today inclusive -> `wed` gives 2026-12-09.
    # The weekday step must drop the `or 7` so the same weekday reads today.
    ("LLR-5111.2 count-from-today-inclusive", "taskboard/dates.py", [(
        "                    found = today + timedelta(days=(i - today.weekday()) % 7 or 7)",
        "                    found = today + timedelta(days=(i - today.weekday()) % 7)",
    )], "test_TC_5222", "tests/test_date_words.py"),

    # LLR-5111.3 NC: add N weeks -> `+3d` gives 2026-12-30.  The `d` arm must
    # multiply by 7 (read every offset as weeks).
    ("LLR-5111.3 plus-d-adds-weeks", "taskboard/dates.py", [(
        '            found = today + timedelta(days=int(m[1]) * (7 if m[2] == "w" else 1))',
        "            found = today + timedelta(days=int(m[1]) * 7)",
    )], "test_TC_5223", "tests/test_date_words.py"),

    # LLR-5111.4 NC: add N days -> `+2w` gives 2026-12-11.  The `w` arm must
    # drop the factor 7 (read every offset as days).
    ("LLR-5111.4 plus-w-adds-days", "taskboard/dates.py", [(
        '            found = today + timedelta(days=int(m[1]) * (7 if m[2] == "w" else 1))',
        "            found = today + timedelta(days=int(m[1]))",
    )], "test_TC_5224", "tests/test_date_words.py"),

    # LLR-5111.5 NC: take the nearest date (the earlier draft) -> `dec 1`
    # gives 2026-12-01.  The month-and-day year must stay this year (the
    # earlier date), never roll forward to the next on-or-after.
    ("LLR-5111.5 month-day-takes-this-year", "taskboard/dates.py", [(
        "                        year = today.year + ((i + 1, day) < (today.month, today.day))",
        "                        year = today.year",
    )], "test_TC_5225", "tests/test_date_words.py"),

    # LLR-5111.6 NC: return the first day of the next month -> 2027-01-01.
    # `eom` must add the month's length to day 1 instead of returning the
    # last day of the current month.
    ("LLR-5111.6 eom-returns-next-month-first", "taskboard/dates.py", [(
        "            found = date(today.year, today.month,\n"
        "                         calendar.monthrange(today.year, today.month)[1])",
        "            found = date(today.year, today.month, 1) + timedelta(\n"
        "                days=calendar.monthrange(today.year, today.month)[1])",
    )], "test_TC_5226", "tests/test_date_words.py"),

    # LLR-5111.7 NC: refuse an empty field -> the dialog stays open.  The
    # empty arm must raise DateWordError instead of returning None.
    ("LLR-5111.7 refuse-empty", "taskboard/dates.py", [(
        "    if not w:\n"
        "        return None",
        "    if not w:\n"
        "        raise DateWordError()",
    )], "test_TC_5227", "tests/test_date_words.py"),

    # LLR-5111.8 NC: match case-sensitively -> `FRI` refused.  The normalising
    # lower() must be dropped so `FRI` no longer reads as `fri`.
    ("LLR-5111.8 match-case-sensitively", "taskboard/dates.py", [(
        '    w = " ".join(text.lower().split())',
        '    w = " ".join(text.split())',
    )], "test_TC_5228", "tests/test_date_words.py"),

    # LLR-5111.9 NC: drop the two words -> `today` refused.  The today/tomorrow
    # arms must refuse instead of reading.
    ("LLR-5111.9 drop-today-tomorrow", "taskboard/dates.py", [(
        "        if w == \"today\":\n"
        "            found = today\n"
        "        elif w == \"tomorrow\":\n"
        "            found = today + timedelta(days=1)",
        "        if w == \"today\" or w == \"tomorrow\":\n"
        "            raise DateWordError()",
    )], "test_TC_5229", "tests/test_date_words.py"),

    # LLR-5112.1 NC: store the text as typed (base) -> `junk` reaches disk.
    # _read_dates must stop reading/refusing and store each field's raw text.
    ("LLR-5112.1 store-as-typed", "taskboard/modals.py", [(
        "        today = date.today()\n"
        "        read: list[str | None] = []\n"
        '        for field_id, name in (("f-start", "start"), ("f-due", "due")):\n'
        '            value = self.query_one(f"#{field_id}", Input).value\n'
        "            try:\n"
        "                day = read_date_word(value, today)\n"
        "            except DateWordError:\n"
        "                self.notify(refusal_notice(name, value),\n"
        '                            severity="warning", markup=False)\n'
        '                self.query_one(f"#{field_id}", Input).focus()\n'
        "                return None\n"
        "            read.append(day.isoformat() if day else None)\n"
        "        return (read[0], read[1])",
        "        read: list[str | None] = []\n"
        '        for field_id, name in (("f-start", "start"), ("f-due", "due")):\n'
        '            value = self.query_one(f"#{field_id}", Input).value\n'
        "            read.append(value.strip() or None)\n"
        "        return (read[0], read[1])",
    )], "test_TC_5241", "tests/test_date_words_dialogs.py"),

    # LLR-5112.2 NC: a generic `Invalid input` (or the notice sent as markup).
    # refusal_notice's full arm must collapse to a generic message.
    ("LLR-5112.2 generic-invalid-input", "taskboard/dates.py", [(
        "        return f'Not a date: {field} \"{text}\" — {_NOTICE_TAIL}'",
        '        return "Invalid input"',
    )], "test_TC_5242", "tests/test_date_words.py"),

    # LLR-5112.3 NC: always echo the text -> the 33-char text or the ESC is
    # in the notice.  refusal_notice must drop the length/control guard and
    # always echo the text.
    ("LLR-5112.3 always-echo-text", "taskboard/dates.py", [(
        "    if len(text) <= 32 and not any(unicodedata.category(ch) == \"Cc\" for ch in text):\n"
        "        return f'Not a date: {field} \"{text}\" — {_NOTICE_TAIL}'\n"
        "    return f\"Not a date: {field} — {_NOTICE_TAIL}\"",
        "    return f'Not a date: {field} \"{text}\" — {_NOTICE_TAIL}'",
    )], "test_TC_5243", "tests/test_date_words.py"),

    # LLR-5112.4 NC: move `feb 29` to the next leap year -> 2028-02-29.  A
    # month-and-day that fails `date(...)` must advance one year and retry
    # instead of refusing.
    ("LLR-5112.4 roll-feb29-to-next-leap", "taskboard/dates.py", [(
        "                        year = today.year + ((i + 1, day) < (today.month, today.day))\n"
        "                        found = date(year, i + 1, day)",
        "                        year = today.year + ((i + 1, day) < (today.month, today.day))\n"
        "                        try:\n"
        "                            found = date(year, i + 1, day)\n"
        "                        except ValueError:\n"
        "                            found = date(year + 1, i + 1, day)",
    )], "test_TC_5244", "tests/test_date_words.py"),

    # LLR-5112.5 NC: read Unicode digits with `int()` -> `+３d` stored as
    # 2026-12-12.  Drop the printable-ASCII guard and widen the offset digits
    # to Unicode `\\d` (which `int()` reads).
    ("LLR-5112.5 read-unicode-digits", "taskboard/dates.py", [(
        "    if any(not (\" \" <= ch <= \"~\") for ch in w):\n"
        "        raise DateWordError()\n"
        "    found: date | None = None",
        "    found: date | None = None",
    ), (
        r'        elif m := re.fullmatch(r"\+([0-9]{1,4})([dw])", w):',
        r'        elif m := re.fullmatch(r"\+(\d{1,4})([dw])", w):',
    )], "test_TC_5245", "tests/test_date_words.py"),

    # LLR-5112.6 NC: leave the focus where it was.  _read_dates must not move
    # the focus to the refused field.
    ("LLR-5112.6 leave-focus", "taskboard/modals.py", [(
        "            except DateWordError:\n"
        "                self.notify(refusal_notice(name, value),\n"
        '                            severity="warning", markup=False)\n'
        '                self.query_one(f"#{field_id}", Input).focus()\n'
        "                return None",
        "            except DateWordError:\n"
        "                self.notify(refusal_notice(name, value),\n"
        '                            severity="warning", markup=False)\n'
        "                return None",
    )], "test_TC_5246", "tests/test_date_words_dialogs.py"),

    # LLR-5112.7 NC: check the due field first -> the notice names `due`.
    # _read_dates must read #f-due before #f-start.
    ("LLR-5112.7 check-due-first", "taskboard/modals.py", [(
        '        for field_id, name in (("f-start", "start"), ("f-due", "due")):',
        '        for field_id, name in (("f-due", "due"), ("f-start", "start")):',
    )], "test_TC_5247", "tests/test_date_words_dialogs.py"),

    # LLR-5112.8 NC: no bound -> `2050-01-01` stored.  The 20-year bound check
    # must be removed so out-of-bound dates are returned.
    ("LLR-5112.8 no-bound", "taskboard/dates.py", [(
        "    if abs((found - today).days) > LIMIT_DAYS:\n"
        "        raise DateWordError()\n"
        "    return found",
        "    return found",
    )], "test_TC_5248", "tests/test_date_words.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, product_file, replacements, _k, _tf in MUTANTS:
        text = (REPO / product_file).read_text(encoding="utf-8")
        for old, _new in replacements:
            count = text.count(old)
            if count == 0:
                missing.append(f"{name}: {old[:60]!r}")
            elif count != 1:
                missing.append(f"{name}: anchor not unique ({count}x): {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):   # project dirs the tests need
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):      # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)
    examples = Path(".dev-flow/2026-12-10-batch-01/incB2/examples")
    (TREE / examples).parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(REPO / examples, TREE / examples)   # the tests read examples.json


def run_pytest(k: str, testfile: str, timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    files = sorted({pf for _n, pf, _r, _k, _tf in MUTANTS})
    pristine = {pf: (TREE / pf).read_text(encoding="utf-8") for pf in files}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls", ""]
    for name, product_file, replacements, k, testfile in MUTANTS:
        source = TREE / product_file
        text = pristine[product_file]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling)")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    for pf in files:
        (TREE / pf).write_text(pristine[pf], encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
