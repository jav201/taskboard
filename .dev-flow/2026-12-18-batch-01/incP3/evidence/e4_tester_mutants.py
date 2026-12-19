import subprocess, sys, os, tempfile, shutil
from pathlib import Path
R = Path("/tmp/p3standin")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
M = [
 ("TC-6847 NC convert dicts to Stage (solo dropped)", "taskboard/app.py",
  "        p.stages.extend(stages)\n", "        p.stages.extend([{k: v for k, v in x.items() if k != 'solo'} for x in stages])\n",
  "tests/test_plan_keep_app.py::test_tc_6847_keep_adds_the_records"),
 ("TC-6848 NC one stamp per task", "taskboard/app.py",
  "                t.created = s\n", "                t.created = models.stamp()\n",
  "tests/test_plan_keep_app.py::test_tc_6848_one_stamp"),
 ("TC-6849 NC add_task per task", "taskboard/app.py",
  "        board.tasks.extend(tasks)\n", "        for t in tasks:\n            board.add_task(t)\n",
  "tests/test_plan_keep_app.py::test_tc_6849_one_atomic_write"),
 ("TC-6850 NC toast instead of status line", "taskboard/app.py",
  '        self._outcome(msg, undo=True, title="Plan")\n        return True', '        self.notify(msg, title="Plan")\n        return True',
  "tests/test_plan_keep_app.py::test_tc_6850_the_outcome_line"),
 ("TC-6851 NC stay in kanban", "taskboard/app.py",
  '        self.action_view("gantt")\n        self.focused_project_id = project_id', '        self.focused_project_id = project_id',
  "tests/test_plan_keep_app.py::test_tc_6851_the_gantt_focused"),
 ("TC-6900 NC set due whatever", "taskboard/app.py",
  "        due_set = deadline is not None and (p.due_date is None or not str(p.due_date).strip())", "        due_set = deadline is not None",
  "tests/test_plan_keep_app.py::test_tc_6900_the_deadline_becomes_the_due_date"),
 ("TC-6856 NC keep due in memory on failure", "taskboard/app.py",
  "del board.tasks[n_tk:]; p.due_date = due_before", "del board.tasks[n_tk:]",
  "tests/test_plan_keep_app.py::test_tc_6856_a_failed_write_rolls_back"),
 ("TC-6901 NC no re-check", "taskboard/app.py",
  "        if p is None or p.archived or models.project_stages(p):", "        if p is None:",
  "tests/test_plan_keep_app.py::test_tc_6901_the_project_changed_behind_the_plan"),
 ("TC-6857 NC one entry per stage", "taskboard/app.py",
  '        self._undo_stack.append({"plan": {', '        self._undo_stack.extend({"x": 1} for _ in stages[1:])\n        self._undo_stack.append({"plan": {',
  "tests/test_plan_keep_app.py::test_tc_6857_one_entry_per_keep"),
 ("TC-6858 NC restore stages to [] and due to before", "taskboard/app.py",
  '                project.stages[:] = [x for x in project.stages if x.get("id") not in sids]', '                project.stages[:] = []\n                project.due_date = info["due_before"]',
  "tests/test_plan_keep_app.py::test_tc_6858_undo_removes_exactly_what_keep_added"),
 ("TC-6866 NC entry counts", "taskboard/app.py",
  "                n, m = len(rs), len(rt)", "                n, m = len(sids), len(tids)",
  "tests/test_plan_keep_app.py::test_tc_6866_the_undo_outcome"),
 ("TC-6902 NC write for nothing", "taskboard/app.py",
  "                if not rs and not rt and not give:\n                    continue", "                if not rs and not rt and not give:\n                    board.save()\n                    continue",
  "tests/test_plan_keep_app.py::test_tc_6902_a_stale_plan_entry_skips"),
 ("TC-6910 NC clear draft on keep", "taskboard/app.py",
  '        e["text"] = text; e["kept"] = text', '        e["text"] = ""; e["kept"] = ""',
  "tests/test_plan_keep_app.py::test_tc_6910_the_kept_text_stays_the_draft"),
 ("TC-6904 NC count every entry", "taskboard/app.py",
  '            if t and t != (e.get("kept") or "").strip():', '            if True:',
  "tests/test_plan_keep_units.py::test_tc_6904_which_drafts_wait tests/test_plan_quit_app.py::test_tc_6904_which_drafts_wait"),
 ("TC-6904/3 NC read the entry only", "taskboard/app.py",
  "                live[(sc.board_path, sc.project_id)] = sc.query_one(TextArea).text", "                pass",
  "tests/test_plan_quit_app.py::test_tc_6904_which_drafts_wait"),
 ("TC-6908 NC second question", "taskboard/app.py",
  '        if any(isinstance(sc, ConfirmModal) and sc.confirm == "Quit" for sc in self.screen_stack):\n            return', '',
  "tests/test_plan_quit_app.py::test_tc_6908_no_second_question"),
 ("TC-6911 NC leave kept after undo", "taskboard/app.py",
  '                    d.pop("kept", None)', '                    pass',
  "tests/test_plan_quit_app.py::test_tc_6911_the_undo_makes_the_text_wait"),
 ("TC-6907 NC quit on esc", "taskboard/app.py",
  "            def answer(ok):\n                if ok:", "            def answer(ok):\n                if True:",
  "tests/test_plan_quit_app.py::test_tc_6907_the_answer"),
 ("TC-6906 NC no plain_line", "taskboard/modals.py",
  'return f"A plan draft waits for {_plain_line(names[0])} — quit anyway?"', 'return f"A plan draft waits for {names[0]} — quit anyway?"',
  "tests/test_plan_keep_units.py::test_tc_6906_the_question_names_the_drafts tests/test_plan_quit_app.py::test_tc_6906_the_question_names_the_drafts"),
 ("TC-6861 NC Q on the bar", "taskboard/keymap.py",
  'Key("Q", "Q", "add_project", "New proj", group="misc", bar=False)', 'Key("Q", "Q", "add_project", "New proj", group="misc", bar=True)',
  "tests/test_plan_keep_units.py::test_tc_6861_the_seat_q_row_and_the_help tests/test_plan_keep_app.py::test_tc_6861_the_help_pinned_line_is_visible"),
 ("TC-6863 NC drop lens check", "taskboard/app.py",
  '        if self._board_wide_refusal("New project"):\n            return\n', '',
  "tests/test_plan_keep_app.py::test_tc_6863_q_in_a_lens_refuses"),
 ("TC-6903 NC modals string left", "taskboard/modals.py",
  "No projects yet — press esc, then Q to add one.", "No projects yet — press esc, then p to add one.",
  "tests/test_plan_keep_units.py::test_tc_6903_no_product_string_names_p_for_a_new_project tests/test_plan_keep_app.py::test_tc_6903_the_empty_project_list_names_q"),
]
M += [
 ("TC-6909 NC question before the capture guard", "taskboard/app.py",
  "        view = next((sc for sc in self.screen_stack if isinstance(sc, CaptureView)), None)\n        if view is not None and view._unsaved():",
  "        if self.waiting_drafts():\n            from .modals import quit_question\n            self.push_screen(ConfirmModal(quit_question(self.waiting_drafts()), confirm='Quit'))\n            return\n        view = next((sc for sc in self.screen_stack if isinstance(sc, CaptureView)), None)\n        if view is not None and view._unsaved():",
  "tests/test_plan_quit_app.py::test_tc_6909_no_waiting_draft_quits_as_today"),
 ("TC-6853 NC keep the steps that read", "taskboard/plan_view.py",
  "        if pt.problems:", "        if False:",
  "tests/test_plan_keep_app.py::test_tc_6853_problems_refuse tests/test_plan_keep_app.py::test_tc_6855_a_33rd_stage_is_a_problem"),
 ("TC-6859 NC raise on missing project", "taskboard/app.py",
  "                if project is None:\n                    continue", "                if project is None:\n                    project.stages",
  "tests/test_plan_keep_app.py::test_tc_6859_a_missing_project_skips"),
 ("TC-6860 NC p stays add_project", "taskboard/keymap.py",
  'Key("p", "p", "plan", "Plan", group="misc", bar=False),', 'Key("p", "p", "add_project", "New proj", group="misc", bar=False),',
  "tests/test_plan_keep_app.py::test_tc_6860_q_opens_the_new_project_form tests/test_plan_keep_units.py::test_tc_6861_the_seat_q_row_and_the_help"),
]
only = sys.argv[1:]
for name, rel, old, new, tests in M:
    if only and not any(o in name for o in only):
        continue
    p = R / rel; orig = p.read_text(encoding="utf-8")
    assert orig.count(old) == 1, (name, orig.count(old))
    p.write_text(orig.replace(old, new), encoding="utf-8")
    try:
        env = dict(os.environ, HOME=tempfile.mkdtemp())
        r = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=no", *tests.split()],
                           cwd=R, env=env, capture_output=True, text=True, timeout=900)
        last = [l for l in r.stdout.splitlines() if l.strip()][-1]
        print(f"{'KILLED' if r.returncode else 'SURVIVED'}  {name}  ->  {last}", flush=True)
    finally:
        p.write_text(orig, encoding="utf-8")
