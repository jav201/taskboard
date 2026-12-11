#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — taskboard incC3.

Derived from mutant_runner_template.py.  One MUTANTS entry per planned E1
negative control (*NC:* line of 01-requirements.md, 27 LLRs, TC-5601..5652).
Each mutant is applied to the PRISTINE working-tree copy of its product file,
one mutant at a time, in a scratch copy of the tree (never this working tree).

Contract (from the template):
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs (`validate_anchors()`); a missing or non-unique anchor is
  ANCHOR-MISSING and never a verdict.
- Verdicts: KILLED (target test RED, exit != 0) / SURVIVED (stayed green — a
  finding) / ANCHOR-MISSING / TIMEOUT (the run outlived 300 s — a finding,
  never a kill).
- pytest runs with the project's own interpreter as an absolute path,
  `-p no:cacheprovider`, one node family per mutant via `-k`.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/c3-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = (REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC3" / "evidence"
       / "e4-incC3-mutants.txt")
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else (
    Path(tempfile.gettempdir()) / "e4-incC3-mutants")
TREE = SCRATCH / "tree"
TIMEOUT = 300
EM = "\u2014"          # the em dash the dialogs' hints wear

TESTFILE = "tests/test_team_country.py"


def _join(*lines: str) -> str:
    return "\n".join(lines)


# (name, tc, product_file, [(old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  The replacement implements the NC's described fault.
MUTANTS = [
    # ---- HLR-5421 the country reader (country_code, models.py) ------------
    ("NC-5421.1", "TC-5601", "taskboard/models.py", [(
        "    return raw if raw in HOLIDAY_CODES else None",
        _join("    if raw not in HOLIDAY_CODES:",
              '        raise ValueError(f"unknown country code: {raw!r}")',
              "    return raw"),
    )], "test_TC_5601_the_reader_keeps_only_the_offered_codes", TESTFILE),
    ("NC-5421.2", "TC-5602", "taskboard/models.py", [(
        "    return raw if raw in HOLIDAY_CODES else None",
        _join('    if not isinstance(raw, str):',
              '        raise TypeError("country must be a string")',
              "    return raw if raw in HOLIDAY_CODES else None"),
    )], "test_TC_5602_a_non_string_country_reads_none", TESTFILE),
    ("NC-5421.3", "TC-5603", "taskboard/models.py", [(
        "    return raw if raw in HOLIDAY_CODES else None",
        "    return raw.upper() if isinstance(raw, str) and raw.upper() in HOLIDAY_CODES else None",
    )], "test_TC_5603_a_non_code_string_country_reads_none", TESTFILE),
    # a `country` dataclass field, read by from_dict: `extra["country"]` stays empty
    ("NC-5421.4", "TC-5604", "taskboard/models.py", [
        (_join("    created: str | None = None",
               "    extra: dict = field(default_factory=dict)",
               "    id: str = field(default_factory=_new_id)"),
         _join("    created: str | None = None",
               "    extra: dict = field(default_factory=dict)",
               "    id: str = field(default_factory=_new_id)",
               "    country: str | None = None")),
        ('              "created",               # when first added; read by `Task.from_dict`',
         '              "created",               # when first added; read by `Task.from_dict`\n'
         '              "country",'),
        (_join('                created=d["created"] if isinstance(d.get("created"), str) else None,',
               "            )"),
         _join('                created=d["created"] if isinstance(d.get("created"), str) else None,',
               '                country=d.get("country"),',
               "            )")),
    ], "test_TC_5604_the_country_round_trips_through_extra", TESTFILE),

    # ---- HLR-5422 the resolution (task_calendar / project_calendar) -------
    ("NC-5422.1", "TC-5611", "taskboard/models.py", [(
        _join("    year = date.today().year",
              '    code = country_code(task.extra.get("country"))',
              "    if code is not None:",
              "        return _country_calendar(code, year)",
              "    proj = board.project_by_id(task.project_id)",
              "    if proj is not None:",
              '        pcode = country_code(proj.extra.get("country"))',
              "        if pcode is not None:",
              "            return _country_calendar(pcode, year)",
              "    return board_calendar(board)"),
        "    return board_calendar(board)",
    )], "test_TC_5611_task_calendar_resolves_own_then_project_then_board", TESTFILE),
    ("NC-5422.2", "TC-5612", "taskboard/models.py", [(
        _join("    year = date.today().year",
              "    proj = board.project_by_id(project_id)",
              "    if proj is not None:",
              '        code = country_code(proj.extra.get("country"))',
              "        if code is not None:",
              "            return _country_calendar(code, year)",
              "    return board_calendar(board)"),
        "    return board_calendar(board)",
    )], "test_TC_5612_project_calendar_resolves_project_then_board", TESTFILE),
    ("NC-5422.3", "TC-5613", "taskboard/models.py", [(
        "    return Calendar(holidays=national_holidays((code,), year - 1, year + 8))",
        "    return Calendar(holidays=national_holidays(_calendar_codes(None), year - 1, year + 8))",
    )], "test_TC_5613_a_country_calendar_is_weekend_plus_that_country_only", TESTFILE),
    ("NC-5422.4", "TC-5614", "taskboard/models.py", [(
        _join("    year = date.today().year",
              '    code = country_code(task.extra.get("country"))',
              "    if code is not None:",
              "        return _country_calendar(code, year)"),
        _join("    year = date.today().year",
              '    code = country_code(task.extra.get("country"))',
              "    if code is not None:",
              "        _own = _country_calendar(code, year)",
              '        _setting = board.settings.get("calendar")',
              '        _add = _calendar_dates(_setting.get("add")) if isinstance(_setting, dict) else ()',
              "        return Calendar(holidays=frozenset(_own.holidays) | set(_add))"),
    )], "test_TC_5614_the_boards_own_dates_stay_board_only", TESTFILE),

    # ---- HLR-5423 the task dialog (TaskModal, modals.py) ------------------
    ("NC-5423.1", "TC-5621", "taskboard/modals.py", [(
        _join('        team_options = [(Text("Default"), NONE_VALUE)] + [',
              "            (Text(name), code) for code, name in COUNTRY_NAMES.items()",
              "        ]"),
        _join('        team_options = [(Text("Default"), NONE_VALUE)] + [',
              "            (Text(code), code) for code, name in COUNTRY_NAMES.items()",
              "        ]"),
    )], "test_TC_5621_the_task_team_select_lists_default_then_the_five_names", TESTFILE),
    ("NC-5423.2", "TC-5622", "taskboard/modals.py", [(
        '                return Text(f"(project default: {COUNTRY_NAMES[code]})")',
        '                return Text(f"(project default: {code})")',
    )], "test_TC_5622_the_task_hint_names_the_projects_country", TESTFILE),
    ("NC-5423.3", "TC-5623", "taskboard/modals.py", [(
        f'        return Text(f"(project default: Board {EM} {{calendar_names(self.board)}})")',
        '        return Text("(project default: Board)")',
    )], "test_TC_5623_the_task_hint_names_the_boards_on_countries", TESTFILE),
    ("NC-5423.4", "TC-5624", "taskboard/modals.py", [(
        '            "country": country_code(self._val("f-team")),   # the code, or None for Default',
        '            "country": COUNTRY_NAMES.get(self._val("f-team"), self._val("f-team")),',
    )], "test_TC_5624_saving_a_country_stores_the_code", TESTFILE),
    ("NC-5423.5", "TC-5625", "taskboard/modals.py", [(
        '            "country": country_code(self._val("f-team")),   # the code, or None for Default',
        '            "country": country_code(self._val("f-team")) or "Default",',
    )], "test_TC_5625_saving_default_removes_the_country", TESTFILE),
    ("NC-5423.6", "TC-5626", "taskboard/modals.py", [(
        '        team_value = (country_code(t.extra.get("country")) if t else None) or NONE_VALUE',
        _join('        _stored = t.extra.get("country") if t else None',
              "        if _stored is not None and _stored not in HOLIDAY_CODES:",
              '            raise ValueError(f"unknown country code: {_stored!r}")',
              "        team_value = _stored or NONE_VALUE"),
    )], "test_TC_5626_the_dialog_selects_the_stored_country_or_default", TESTFILE),
    ("NC-5423.7", "TC-5627", "taskboard/modals.py", [(
        _join('        if event.select.id != "f-project":',
              "            return",
              '        self.query_one("#team-hint", Label).update(self._project_hint(str(event.value)))'),
        _join('        if event.select.id != "f-project":',
              "            return"),
    )], "test_TC_5627_the_task_hint_updates_when_the_project_changes", TESTFILE),

    # ---- HLR-5424 the project dialog (ProjectModal, modals.py) ------------
    ("NC-5424.1", "TC-5631", "taskboard/modals.py", [(
        '        team_options = [(Text("Board"), NONE_VALUE)] + [',
        '        team_options = [(Text("Default"), NONE_VALUE)] + [',
    )], "test_TC_5631_the_project_team_select_lists_board_then_the_five_names", TESTFILE),
    ("NC-5424.2", "TC-5632", "taskboard/modals.py", [(
        '            yield Label(Text(f"(board: {self.board_hint})"), id="board-hint")',
        f'            yield Label(Text(f"(board: Board {EM} {{self.board_hint}})"), id="board-hint")',
    )], "test_TC_5632_the_project_hint_names_the_boards_on_countries", TESTFILE),
    ("NC-5424.3", "TC-5633", "taskboard/modals.py", [(
        '            "country": country_code(self._val("f-team")),   # the code, or None for Board',
        '            "country": COUNTRY_NAMES.get(self._val("f-team"), self._val("f-team")),',
    )], "test_TC_5633_saving_a_country_stores_the_code", TESTFILE),
    ("NC-5424.4", "TC-5634", "taskboard/modals.py", [(
        '            "country": country_code(self._val("f-team")),   # the code, or None for Board',
        '            "country": country_code(self._val("f-team")) or "Board",',
    )], "test_TC_5634_saving_board_removes_the_country", TESTFILE),
    ("NC-5424.5", "TC-5635", "taskboard/modals.py", [(
        '        team_value = (country_code(p.extra.get("country")) if p else None) or NONE_VALUE',
        _join('        _stored = p.extra.get("country") if p else None',
              "        if _stored is not None and _stored not in HOLIDAY_CODES:",
              '            raise ValueError(f"unknown country code: {_stored!r}")',
              "        team_value = _stored or NONE_VALUE"),
    )], "test_TC_5635_the_dialog_selects_the_stored_country_or_board", TESTFILE),

    # ---- HLR-5425 the gantt slot and the per-row shading (views.py) -------
    ("NC-5425.1", "TC-5641", "taskboard/views.py", [(
        '        prefix = slot(code) if slot_on else ""',
        '        prefix = ""',
    )], "test_TC_5641_a_country_row_gets_the_code_slot", TESTFILE),
    ("NC-5425.2", "TC-5642", "taskboard/views.py", [(
        _join("    slot_on = any(lane_by_stop.get(t.id) is None and effective_country(board, t)",
              "                  for g in groups if g.unfolded",
              "                  for t in g.rows)"),
        "    slot_on = True",
    )], "test_TC_5642_no_slot_when_no_task_has_a_country", TESTFILE),
    ("NC-5425.3", "TC-5643", "taskboard/views.py", [(
        "        wk = ax.weekends(task_calendar(board, t)) if code else weekends",
        "        wk = weekends",
    )], "test_TC_5643_a_country_row_shades_its_own_non_working_days", TESTFILE),
    ("NC-5425.4", "TC-5644", "taskboard/views.py", [(
        "    head, rest = _wrap_title(task.title, tw)",
        _join("    _cc = effective_country(board, task)",
              '    head, rest = _wrap_title((f"{_cc} " if _cc else "") + task.title, tw)'),
    )], "test_TC_5644_no_other_view_shows_the_country", TESTFILE),
    ("NC-5425.5", "TC-5645", "taskboard/views.py", [(
        _join("            return row(gantt_lane_label(lane, selected_id, board, ax, today, label_w),",
              '                       " ", gantt_milestone_row(lane, selected_id, board, ax, today),',
              "                       chip)"),
        _join('            return row((slot(effective_country(board, t)) if slot_on else "")',
              "                       + gantt_lane_label(lane, selected_id, board, ax, today, label_w),",
              '                       " ", gantt_milestone_row(lane, selected_id, board, ax, today),',
              "                       chip)"),
    )], "test_TC_5645_the_lane_row_draws_no_code_slot", TESTFILE),

    # ---- HLR-5426 the moves (app.py action_due_bump / models.py plan_move) -
    ("NC-5426.1", "TC-5651", "taskboard/app.py", [(
        "        cal = task_calendar(self.board, task)",
        "        cal = board_calendar(self.board)",
    )], "test_TC_5651_plus_moves_by_the_tasks_own_calendar", TESTFILE),
    ("NC-5426.2", "TC-5652", "taskboard/models.py", [(
        _join("    def put(w: Task, k: int):",
              "        # a dependent moves by k working days in its OWN calendar (R-E3-9)",
              "        wcal = task_calendar(board, w)"),
        _join("    def put(w: Task, k: int):",
              "        # a dependent moves by k working days in its OWN calendar (R-E3-9)",
              "        wcal = board_calendar(board)"),
    )], "test_TC_5652_the_cascade_moves_a_dependent_by_its_own_calendar", TESTFILE),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, _tc, product_file, replacements, _k, _tf in MUTANTS:
        text = (REPO / product_file).read_text(encoding="utf-8")
        for old, _new in replacements:
            if old not in text:
                missing.append(f"{name} ({product_file}): {old[:60]!r}")
            elif text.count(old) != 1:
                missing.append(f"{name} ({product_file}): anchor not unique "
                               f"({text.count(old)}x): {old[:60]!r}")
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
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
    ex_dst = TREE / ".dev-flow" / "2026-12-11-batch-01" / "incC3" / "examples"
    ex_dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC3"
                 / "examples" / "examples.json", ex_dst / "examples.json")


def run_pytest(k: str | None, testfile: str | list[str],
               timeout: int = TIMEOUT) -> tuple[int, str]:
    files = [testfile] if isinstance(testfile, str) else list(testfile)
    cmd = [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", *files]
    if k:
        cmd += ["-k", k]
    proc = subprocess.run(
        cmd, cwd=TREE, capture_output=True, text=True, encoding="utf-8",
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
    print(f"anchors OK: {len(MUTANTS)} mutants")
    if "--validate" in sys.argv:
        return 0
    prepare_tree()
    pristines = {f: (TREE / f).read_text(encoding="utf-8")
                 for f in sorted({mf for _, _, mf, _, _, _ in MUTANTS})}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incC3)", ""]

    # the baseline: both country files green on the pristine scratch tree
    code, tail = run_pytest(None, ["tests/test_team_country.py",
                                   "tests/test_team_country_app.py"])
    lines.append(f"BASELINE (pristine scratch tree, both country files): exit {code}")
    for tail_line in tail.splitlines():
        lines.append(f"    {tail_line}")
    lines.append("")

    tally = {"KILLED": 0, "SURVIVED": 0, "TIMEOUT": 0, "ANCHOR-MISSING": 0}
    for name, tc, product_file, replacements, k, testfile in MUTANTS:
        source = TREE / product_file
        text = pristines[product_file]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            tally["TIMEOUT"] += 1
            lines.append(f"{name} [{tc}] {product_file}: TIMEOUT (needs ruling)")
            lines.append("")
            continue
        if code == 5:  # pytest: no tests collected -> the -k is wrong, not a kill
            tally["ANCHOR-MISSING"] += 1
            lines.append(f"{name} [{tc}] {product_file}: NODES-MISSING "
                         f"(no test matched -k {k})")
            lines.append("")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        tally[verdict] += 1
        lines.append(f"{name} [{tc}] {product_file}: {verdict} (exit {code}) -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    for f, text in pristines.items():          # leave the scratch tree pristine
        (TREE / f).write_text(text, encoding="utf-8")
    summary = (f"TOTALS: KILLED={tally['KILLED']} SURVIVED={tally['SURVIVED']} "
               f"TIMEOUT={tally['TIMEOUT']} ANCHOR-MISSING={tally['ANCHOR-MISSING']}")
    lines.append(summary)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
