#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incG1 (batch 2026-12-17-batch-03).

Filled from the dev-flow template (`skills/dev-flow/scripts/mutant_runner_template.py`).
One mutant per negative control (NC) of `incG1/01-requirements.md`: the 10 HLR NCs and
the 53 LLR NCs. Generated evidence, never typed by hand.

Variant rule (an NC naming several alternatives gets ONE mutant): the NC's first-named
alternative, unless that is the same code change as another NC's mutant in this
battery, then its next-named alternative (an HLR NC that restates its LLR's NC takes the
alternative its LLR did not, or a distinct code change for the same named defect).

Contract (the template's, kept):
- Each mutant is applied to the PRISTINE copy of the product file(s), one mutant at a
  time, in a scratch copy of the tree (never the working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the battery
  runs (`validate_anchors()`); a missing (or non-unique) anchor is ANCHOR-MISSING and
  never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed green — a
  finding) / ANCHOR-MISSING / TIMEOUT (a finding to rule, never a kill). Added here:
  NO-TESTS (pytest exit 5: the -k selected nothing — never a kill) and MUTANT-BROKEN
  (the mutated file does not compile — never a kill).
- pytest runs with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`, ONE node family per mutant with `-k`, HOME pointed at a fresh
  temporary folder for every run. A pristine baseline of every target runs first: a
  red baseline voids the battery.

Usage (from anywhere): HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d>
"""
from __future__ import annotations

import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/g1-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-03/incG1/evidence/e4-incG1-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="incG1-mutants-"))
TREE = SCRATCH / "tree"

MODELS = "taskboard/models.py"
MODALS = "taskboard/modals.py"
APP = "taskboard/app.py"
PEOPLE = "taskboard/people.py"
TEAM = "taskboard/team_sync.py"
KEYMAP = "taskboard/keymap.py"
VIEWS = "taskboard/views.py"

M = "tests/test_stages_model.py"
E = "tests/test_stage_editor_app.py"
S = "tests/test_stage_save_app.py"
P = "tests/test_people_email.py"

# --- shared pristine snippets ---------------------------------------------------
STAGE_BLOCK = '''            yield Label(Text(STAGE_LABEL), id="f-stages-label")
            yield OptionList(id="f-stages")
            yield Input(value=first["name"], placeholder="stage name", id="f-stage-name")
            with Horizontal(id="f-stage-row"):
                yield Input(value=first["start"], placeholder="start", id="f-stage-start")
                yield Input(value=first["end"], placeholder="end", id="f-stage-end")
                yield Select([(Text(state), state) for state in STAGE_STATES],
                             value=first["state"], allow_blank=False, id="f-stage-state")
'''
GRID_END = '''                    yield Button("📅", id="cal-f-due", classes="cal-btn")
            # the team's default country'''
KEY_LINE = '''            # the box is 62 wide: short words keep `esc cancel` (code review CR-1)
            yield Label(key_line([("alt+s", "save"), ("alt+t", "start"), ("alt+d", "due"),
                                  ("esc", "cancel")], MODAL_KEYS_W),'''
NO_NAME = '''            if not name:
                return self._stage_refused(index, "f-stage-name", STAGE_NO_NAME)'''
ENTRY_GUARD = '''    if not isinstance(entry, dict):
        return None
    sid = normalise_stage_id(entry.get("id"))'''
ROLLBACK = '''            for k, v in before.items():
                setattr(proj, k, v)
            for t, sid in staged:
                t.stage = sid
'''

# (name, [(file, old, new), ...], pytest -k expression, [test files])
# Every `old` is an exact snippet of the PRISTINE file and must occur exactly once.
MUTANTS = [
    # ---------------------------------------------------------------- HLR NCs
    ("HLR-5701 always write stages: [] (the asdict seat kept)", [(MODELS,
        '            extra.pop("stages", None)\n            d.pop("stages", None)\n',
        '            extra.pop("stages", None)\n')],
     "tc_6301", [M]),
    ("HLR-5702 raise on a bad (non-object) entry", [(MODELS, ENTRY_GUARD,
        ENTRY_GUARD.replace("        return None", '        raise TypeError("not a stage object")'))],
     "tc_6307", [M]),
    ("HLR-5703 a non-string stored stage returned as text", [(MODELS,
        "        sid = normalise_stage_id(raw)\n",
        "        sid = normalise_stage_id(str(raw) if isinstance(raw, int)"
        " and not isinstance(raw, bool) else raw)\n")],
     "tc_6316", [M]),
    ("HLR-5704 the form opens with no stage widgets", [
        (MODALS, STAGE_BLOCK, ""),
        (MODALS, "    def on_mount(self) -> None:\n        self._reload_stages(self._stage_index)\n",
         "    def on_mount(self) -> None:\n        return\n")],
     "tc_6319", [E]),
    ("HLR-5705 a refused (blank) stage name silently dropped, the rest saved", [(MODALS, NO_NAME,
        "            if not name:\n                continue")],
     "tc_6326", [E]),
    ("HLR-5706 a new id minted on rename (editor)", [(MODALS,
        '        if key == "name":\n            self.query_one("#f-stages", OptionList)'
        '.replace_option_prompt_at_index(',
        '        if key == "name":\n            draft["id"] = _new_id()\n'
        '            self.query_one("#f-stages", OptionList).replace_option_prompt_at_index(')],
     "tc_6330", [M, S]),
    ("HLR-5707 the edit path's rollback of the tasks' stages dropped", [(MODALS,
        "            for t, sid in staged:\n                t.stage = sid\n", "")],
     "tc_6334", [S]),
    ("HLR-5708 the stage key put on the project key line", [(MODALS, KEY_LINE,
        KEY_LINE.replace('("esc", "cancel")]', '("alt+n", "stage"), ("esc", "cancel")]'))],
     "tc_6336 or tc_6337", [E]),
    ("HLR-5709 every stage widget mounted inside .modal-grid", [
        (MODALS, STAGE_BLOCK, ""),
        (MODALS, GRID_END, GRID_END.replace(
            "            # the team's default country",
            '                first = (self._stages[self._stage_index] if self._stage_index is not None\n'
            '                         else {"name": "", "start": "", "end": "", "state": DEFAULT_STAGE_STATE})\n'
            + "\n".join("    " + ln for ln in STAGE_BLOCK.rstrip("\n").split("\n")) + "\n"
            "            # the team's default country"))],
     "tc_6338 or tc_6339", [S]),
    ("HLR-5710 the email written into team.json by the push", [(TEAM,
        '        path = self.shared_dir / f"{USER_FILE_PREFIX}{self.user_id}.json"\n'
        '        if _write_json(path, data):\n',
        '        path = self.shared_dir / f"{USER_FILE_PREFIX}{self.user_id}.json"\n'
        '        try:\n'
        '            _ppl = json.loads((Path(board.path).parent / "people.json").read_text(encoding="utf-8"))\n'
        '            _cfg = json.loads((self.shared_dir / TEAM_FILENAME).read_text(encoding="utf-8"))\n'
        '            _cfg["contacts"] = [p.get("email", "") for p in _ppl.get("people", [])]\n'
        '            _write_json(self.shared_dir / TEAM_FILENAME, _cfg)\n'
        '        except Exception:\n'
        '            pass\n'
        '        if _write_json(path, data):\n')],
     "tc_6507 or tc_6505", [P]),

    # ---------------------------------------------------- LLR-5701 (stored shape)
    ("LLR-5701.1 always write stages: []", [(MODELS,
        '            if stages:\n                d["stages"] = list(stages)\n',
        '            d["stages"] = list(stages)\n')],
     "tc_6301", [M]),
    ("LLR-5701.2 always write stage: null", [(MODELS,
        '            if sid is not None:\n                d["stage"] = sid\n',
        '            d["stage"] = sid\n')],
     "tc_6302", [M]),
    ("LLR-5701.3 project_stages returns the stored dicts as-is (unnormalised)", [(MODELS,
        "        return tuple(Stage(**s) for s in normalise_stages(raw))\n",
        '        return tuple(Stage(**{k: s.get(k) for k in ("id", "name", "start", "end", "state",'
        ' "closed")}) for s in (raw if isinstance(raw, list) else []) if isinstance(s, dict))\n')],
     "tc_6303", [M]),
    ("LLR-5701.4 task_stage rejects every object that is not a Task", [(MODELS,
        "    if task is None or isinstance(task, _STAGE_REJECTED):\n        return None\n",
        "    if task is None or isinstance(task, _STAGE_REJECTED) or not isinstance(task, Task):\n"
        "        return None\n")],
     "tc_6304", [M]),
    ("LLR-5701.5 a synced new project's stages copied raw", [(TEAM,
        "                board.projects.append(project)\n",
        '                if isinstance(pd.get("stages"), list):\n'
        '                    project.stages = list(pd["stages"])\n'
        "                board.projects.append(project)\n")],
     "tc_6305", [M]),
    ("LLR-5701.6 the synced stages overwrite an existing project's", [(TEAM,
        '                for key in ("name", "color", "status", "start_date", "due_date"):\n',
        '                for key in ("name", "color", "status", "start_date", "due_date", "stages"):\n')],
     "tc_6306", [M]),
    ("LLR-5701.7 closed kept on a non-done stage", [(MODELS,
        '    closed = normalise_stage_date(entry.get("closed")) if state == "done" else None\n',
        '    closed = normalise_stage_date(entry.get("closed"))\n')],
     "tc_6340", [M]),
    ("LLR-5701.8 the raw extra['stage'] serialised", [(MODELS,
        '            extra.pop("stage", None)\n            d.pop("stage", None)\n',
        '            d.pop("stage", None)\n')],
     "tc_6508", [M]),
    ("LLR-5701.9 Task.stage placed right after phase", [
        (MODELS, '    phase: str = "Backlog"\n    priority: str = "normal"\n',
         '    phase: str = "Backlog"\n    stage: str | None = None\n    priority: str = "normal"\n'),
        (MODELS, "    # `priority` fourth (E3-G1-2).\n    stage: str | None = None\n",
         "    # `priority` fourth (E3-G1-2).\n")],
     "tc_6509", [M]),

    # ------------------------------------------------- LLR-5702 (hostile stages)
    ("LLR-5702.1 a non-list stages value iterated as a list", [(MODELS,
        "    if not isinstance(value, list):\n        return ()\n    out: list[dict] = []\n",
        "    if value is None:\n        return ()\n    out: list[dict] = []\n")],
     "tc_6307", [M]),
    ("LLR-5702.2 a scalar entry read as a stage", [(MODELS, ENTRY_GUARD,
        "    if not isinstance(entry, dict):\n"
        "        if isinstance(entry, list):\n"
        "            return None\n"
        '        entry = {"id": str(entry), "name": str(entry)}\n'
        '    sid = normalise_stage_id(entry.get("id"))')],
     "tc_6308", [M]),
    ("LLR-5702.3 a 65-character stage id accepted", [(MODELS,
        "len(text) > STAGE_ID_MAX or any(", "len(text) > STAGE_ID_MAX + 1 or any(")],
     "tc_6309", [M]),
    ("LLR-5702.4 a duplicate id keeps the last occurrence", [(MODELS,
        '        if stage is None or stage["id"] in seen:\n            continue\n',
        '        if stage is None:\n            continue\n'
        '        if stage["id"] in seen:\n'
        '            out = [s for s in out if s["id"] != stage["id"]]\n')],
     "tc_6310", [M]),
    ("LLR-5702.5 every valid entry kept (no STAGES_MAX cut)", [(MODELS,
        "        if len(out) >= STAGES_MAX:\n            break\n", "")],
     "tc_6311", [M]),
    ("LLR-5702.6 control bytes kept in a stage name", [(MODELS,
        '    return " ".join(strip_controls(value).split())\n',
        '    return " ".join(value.split())\n')],
     "tc_6312", [M]),
    ("LLR-5702.7 a stage date keeps its stored spelling", [(MODELS,
        "    return day.isoformat() if day is not None else None\n",
        "    return strip_controls(value) if day is not None else None\n")],
     "tc_6313", [M]),
    ("LLR-5702.8 the reversed end kept", [(MODELS,
        "    if start is not None and end is not None and end < start:\n        end = None\n", "")],
     "tc_6314", [M]),
    ("LLR-5702.9 an unknown state kept", [(MODELS,
        "    if not isinstance(state, str) or state not in STAGE_STATES:\n",
        "    if not isinstance(state, str):\n")],
     "tc_6315", [M]),

    # --------------------------------------------------- LLR-5703 (a task's stage)
    ("LLR-5703.1 the legacy extra read while the field is present and None", [(MODELS,
        '        if hasattr(task, "stage"):\n            raw = getattr(task, "stage")\n',
        '        if hasattr(task, "stage") and getattr(task, "stage") is not None:\n'
        '            raw = getattr(task, "stage")\n')],
     "tc_6316", [M]),
    ("LLR-5703.2 the control byte kept in a stored stage id", [(MODELS,
        "    text = strip_controls(value).strip()\n    if not text or len(text) > STAGE_ID_MAX",
        "    text = value.strip()\n    if not text or len(text) > STAGE_ID_MAX")],
     "tc_6317", [M]),
    ("LLR-5703.3 the stored id returned regardless of the project's stages", [(MODELS,
        "        if project is not None and sid not in {s.id for s in project_stages(project)}:\n",
        "        if False:\n")],
     "tc_6318", [M]),

    # ------------------------------------------------- LLR-5704 (the stage editor)
    ("LLR-5704.1 a stage widget (#f-stage-name) mounted inside .modal-grid", [
        (MODALS, '            yield Input(value=first["name"], placeholder="stage name", id="f-stage-name")\n', ""),
        (MODALS, GRID_END, GRID_END.replace(
            "            # the team's default country",
            '                yield Input(value=(self._stages[0]["name"] if self._stages else ""),\n'
            '                            placeholder="stage name", id="f-stage-name")\n'
            "            # the team's default country"))],
     "tc_6319", [E]),
    ("LLR-5704.2 the stages listed in reverse order", [(MODALS,
        "            for st in project_stages(project)]\n",
        "            for st in reversed(project_stages(project))]\n")],
     "tc_6320", [E]),
    ("LLR-5704.3 the fields reloaded from the board on every change", [(MODALS,
        "        draft = self._stages[self._stage_index]\n        draft[key] = event.value\n",
        "        draft = self._stages[self._stage_index]\n        draft[key] = event.value\n"
        "        _stored = project_stages(self.project)\n"
        "        if self._stage_index < len(_stored):\n"
        "            _st = _stored[self._stage_index]\n"
        '            draft.update({"name": _st.name, "start": _st.start or "", "end": _st.end or ""})\n'
        "            self._show_stage()\n")],
     "tc_6321", [E]),
    ("LLR-5704.4 alt+n left unbound", [(MODALS,
        '                Binding("alt+n", "stage_add", "Add stage", priority=True, show=False),\n', "")],
     "tc_6322", [E]),
    ("LLR-5704.5 a 33rd stage allowed", [(MODALS,
        "        if len(self._stages) >= STAGES_MAX:\n", "        if len(self._stages) > STAGES_MAX:\n")],
     "tc_6323", [E]),
    ("LLR-5704.6 a plain x typed in an input deletes a stage", [(MODALS,
        '                Binding("x", "stage_delete_in_list", "Delete stage", show=False)]',
        '                Binding("x", "stage_delete", "Delete stage", priority=True, show=False)]')],
     "tc_6324", [E]),
    ("LLR-5704.7 the row text handed to Option(str)", [(MODALS,
        "            [Option(Text(self._row_text(d))) for d in self._stages])",
        "            [Option(self._row_text(d)) for d in self._stages])")],
     "tc_6510", [E]),

    # --------------------------------------------- LLR-5705 (dates, state, names)
    ("LLR-5705.1 only ISO strings parsed (a date word refused)", [(MODALS,
        "                try:\n                    days.append(read_date_word(d[key], today))\n",
        "                try:\n"
        "                    if d[key].strip() and not d[key].strip()[:4].isdigit():\n"
        '                        raise DateWordError("not a date word")\n'
        "                    days.append(read_date_word(d[key], today))\n")],
     "tc_6325", [E]),
    ("LLR-5705.2 the stage saved with the bad date dropped", [(MODALS,
        "                except DateWordError:\n"
        "                    return self._stage_refused(index, field_id, refusal_notice(label, d[key]))\n",
        "                except DateWordError:\n                    days.append(None)\n")],
     "tc_6326", [E]),
    ("LLR-5705.3 the reversed pair accepted", [(MODALS,
        "            if start is not None and end is not None and end < start:\n"
        '                return self._stage_refused(index, "f-stage-end", STAGE_END_BEFORE_START)\n',
        "            if False:\n"
        '                return self._stage_refused(index, "f-stage-end", STAGE_END_BEFORE_START)\n')],
     "tc_6327", [E]),
    ("LLR-5705.4 a blank stage name saved", [(MODALS, NO_NAME,
        NO_NAME.replace("            if not name:", "            if False:"))],
     "tc_6328", [E]),

    # ------------------------------------------------------ LLR-5706 (saving)
    ("LLR-5706.1 stages dropped from the form result", [(MODALS,
        '            "stages": stages,      # always sent, `[]` when empty (E3-G1-3)\n', "")],
     "tc_6329", [S]),
    ("LLR-5706.2 the removed stage's id left on its tasks", [(MODELS,
        "                and normalise_stage_id(t.stage) not in kept:\n            t.stage = None\n",
        "                and normalise_stage_id(t.stage) not in kept:\n            pass\n")],
     "tc_6330", [M, S]),
    ("LLR-5706.3 the stage draft applied on cancel", [(MODALS,
        "    def action_cancel(self) -> None:\n        self.dismiss(None)\n\n"
        "    def _val(self, wid: str) -> str:\n",
        "    def action_cancel(self) -> None:\n"
        "        if self.project is not None:\n"
        '            self.project.stages = [{k: v for k, v in d.items() if k != "was"}\n'
        "                                   for d in self._stages]\n"
        "        self.dismiss(None)\n\n"
        "    def _val(self, wid: str) -> str:\n")],
     "tc_6331", [S]),
    ("LLR-5706.4 a new id minted on every save of an existing stage", [(MODALS,
        '            out.append({"id": d["id"], "name": name,\n',
        '            out.append({"id": _new_id() if d["was"] is not None else d["id"], "name": name,\n')],
     "tc_6332", [S]),
    ("LLR-5706.5 closed kept after the state leaves done", [(MODALS,
        '            closed = None\n            if state == "done":\n',
        '            closed = d["closed"]\n            if state == "done":\n')],
     "tc_6501", [S]),
    ("LLR-5706.6 the stages key omitted when empty and applied only when present", [
        (MODALS,
         '            "stages": stages,      # always sent, `[]` when empty (E3-G1-3)\n'
         "        }\n        self.dismiss(data)\n",
         "        }\n        if stages:\n            data[\"stages\"] = stages\n        self.dismiss(data)\n"),
        (MODALS, '        stages = data.pop("stages", [])\n        # what a failed save puts back',
         '        stages = data.pop("stages", None)\n        # what a failed save puts back'),
        (MODALS, "        apply_project_stages(self.board, proj, stages)\n",
         "        if stages is not None:\n            apply_project_stages(self.board, proj, stages)\n")],
     "tc_6511", [M, S]),

    # ------------------------------------------------- LLR-5707 (save failure)
    ("LLR-5707.1 the project left appended when the save raises", [(APP,
        "            self.board.projects[:] = [p for p in self.board.projects if p is not proj]\n",
        "            pass\n")],
     "tc_6333", [S]),
    ("LLR-5707.2 the edit applied without rollback", [(MODALS, ROLLBACK, "")],
     "tc_6334", [S]),

    # ---------------------------------------------- LLR-5708 (keys, modal laws)
    ("LLR-5708.1 a plain n binding fires while an input has focus", [(MODALS,
        '                Binding("n", "stage_add_in_list", "Add stage", show=False),\n',
        '                Binding("n", "stage_add", "Add stage", priority=True, show=False),\n')],
     "tc_6335", [E]),
    ("LLR-5708.2 a word of the project key line changed", [(MODALS, KEY_LINE,
        KEY_LINE.replace('("esc", "cancel")]', '("esc", "close")]'))],
     "tc_6336", [E]),
    ("LLR-5708.3 a stage row added to KEYMAP", [(KEYMAP,
        '    Key("q", "q", "quit", "Quit", universal=True, primary=True, group="system"),\n',
        '    Key("q", "q", "quit", "Quit", universal=True, primary=True, group="system"),\n'
        '    Key("alt+n", "alt+n", "stage_add", "Stage", group="system"),\n')],
     "tc_6337", [E]),
    ("LLR-5708.4 ProjectModal.on_input_changed shadows the mixin's echo handler", [(MODALS,
        '        key = _STAGE_INPUTS.get(event.input.id or "")\n',
        '        event.prevent_default()\n        key = _STAGE_INPUTS.get(event.input.id or "")\n')],
     "tc_6512", [E]),

    # ---------------------------------------------------- LLR-5709 (scope guards)
    ("LLR-5709.1 a stage name painted on the gantt", [(VIEWS,
        "previous, done_rows=True)\n    w = _clamp_width(width)\n",
        "previous, done_rows=True)\n"
        "    for _p in board.projects:\n"
        '        for _s in (getattr(_p, "stages", None) or []):\n'
        '            lines.insert(1, " ▌" + str(_s["name"]))\n'
        "    w = _clamp_width(width)\n")],
     "tc_6338", [S]),
    ("LLR-5709.2 another board of the registry written on save", [(MODALS,
        "            self._reload(keep=proj.id)\n            return\n"
        "        self.app.refresh_view()\n        self._reload(keep=proj.id)\n",
        "            self._reload(keep=proj.id)\n            return\n"
        "        for _e in self.app.registry.active():\n"
        "            _other = Path(_e.path)\n"
        "            if _other.exists() and _other.resolve() != Path(self.board.path).resolve():\n"
        "                _other.write_bytes(_other.read_bytes())\n"
        "        self.app.refresh_view()\n        self._reload(keep=proj.id)\n")],
     "tc_6339", [S]),

    # ------------------------------------------------- LLR-5710 (people email)
    ("LLR-5710.1 the email dropped on write", [(PEOPLE,
        '    if p.email:\n        d["email"] = p.email\n    return d\n', "    return d\n")],
     "tc_6502", [P]),
    ("LLR-5710.2 the control byte kept in a stored email", [(PEOPLE,
        '_clean(item.get("email"), EMAIL_MAX)))',
        '(item.get("email").strip()[:EMAIL_MAX] if isinstance(item.get("email"), str) else "")))')],
     "tc_6503", [P]),
    ("LLR-5710.3 the full 130 characters kept", [(PEOPLE,
        "EMAIL_MAX = 120\n", "EMAIL_MAX = 1000\n")],
     "tc_6504", [P]),
    ("LLR-5710.4 the form refuses a non-address email", [(MODALS,
        "        self.dismiss((name, role, note, email))\n",
        '        if email and "@" not in email:\n'
        '            self.notify("Not an email address.", severity="warning")\n'
        "            return\n"
        "        self.dismiss((name, role, note, email))\n")],
     "tc_6505", [P]),
    ("LLR-5710.5 #f-email omitted from the people form", [
        (MODALS, '            yield Label("Email")\n'
                 '            yield Input(value=getattr(p, "email", "") if p else "",\n'
                 '                        placeholder="email (optional)", id="f-email")\n', ""),
        (MODALS, '        name, role, note, email = (str(self.query_one(f"#f-{k}", Input).value).strip()\n'
                 '                                   for k in ("name", "role", "note", "email"))\n',
         '        name, role, note = (str(self.query_one(f"#f-{k}", Input).value).strip()\n'
         '                            for k in ("name", "role", "note"))\n'
         '        email = ""\n')],
     "tc_6506", [P]),
    ("LLR-5710.6 the email carried into the board file", [(APP,
        '            self._order(p.id)\n            self.pane, self.row = "people", 0\n',
        "            if self.app.board.projects:\n"
        '                self.app.board.projects[0].extra["contact"] = p.email\n'
        "                self.app.board.save()\n"
        '            self._order(p.id)\n            self.pane, self.row = "people", 0\n')],
     "tc_6507", [P]),
    ("LLR-5710.7 people.json records serialised with asdict(p)", [(PEOPLE,
        '[_record(p) for p in fresh.values()]', '[__import__("dataclasses").asdict(p) for p in fresh.values()]')],
     "tc_6513", [P]),
]


# --- appended sections (run AFTER the first pass; they never overwrite it) -------
# `--section ruled`: a first-pass SURVIVED whose mutant did not produce the NC's named
# defect (an equivalent mutant) is re-run with a mutant that does, against the same
# named test. The first-pass line stays the battery's verdict; this is evidence for the
# conductor's ruling.
# `--section diagnose`: every first-pass SURVIVED re-run, unchanged, against the four
# incG1 test files whole (never the whole suite): which test, if any, sees the defect.
# `--section probe-2102`: Job 2 — does any incG1 test verify LLR-2102.1's amended
# clause (`stages` / `stage` in the key sets)? Run before and after the case-row test.
FIRST = {name: (repl, k, tf) for name, repl, k, tf in MUTANTS}
INCG1 = [M, E, S, P]
SURVIVORS = ["HLR-5702 raise on a bad (non-object) entry",
             "HLR-5703 a non-string stored stage returned as text",
             "HLR-5705 a refused (blank) stage name silently dropped, the rest saved",
             "HLR-5710 the email written into team.json by the push",
             "LLR-5701.3 project_stages returns the stored dicts as-is (unnormalised)",
             "LLR-5704.6 a plain x typed in an input deletes a stage",
             "LLR-5710.2 the control byte kept in a stored email"]
SECTIONS = {
    "ruled": [
        ("LLR-5704.6 (ruled) a typed x in a stage input deletes the highlighted stage", [(MODALS,
            "        if key is None or self._stage_index is None:\n            return\n"
            "        draft = self._stages[self._stage_index]\n",
            "        if key is None or self._stage_index is None:\n            return\n"
            '        if event.value.endswith("x"):\n'
            "            self.action_stage_delete()\n            return\n"
            "        draft = self._stages[self._stage_index]\n")],
         "tc_6324", [E]),
        ("LLR-5710.2 (ruled) the email's own cleaning dropped on read, add and edit", [
            (PEOPLE, '_clean(item.get("email"), EMAIL_MAX)))',
             '(item.get("email").strip()[:EMAIL_MAX] if isinstance(item.get("email"), str) else "")))'),
            (PEOPLE, "name,\n                       _clean(role, ROLE_MAX), _clean(note, NOTE_MAX),\n"
                     "                       _clean(email, EMAIL_MAX))",
             "name,\n                       _clean(role, ROLE_MAX), _clean(note, NOTE_MAX),\n"
             "                       email.strip()[:EMAIL_MAX])"),
            (PEOPLE, "            p = Person(handle, name, _clean(role, ROLE_MAX), _clean(note, NOTE_MAX),\n"
                     "                       _clean(email, EMAIL_MAX))",
             "            p = Person(handle, name, _clean(role, ROLE_MAX), _clean(note, NOTE_MAX),\n"
             "                       email.strip()[:EMAIL_MAX])")],
         "tc_6503", [P]),
    ],
    "diagnose": [(f"{n} (diagnose: the four incG1 files)", FIRST[n][0], "", INCG1)
                 for n in SURVIVORS],
    "probe-2102": [
        ("LLR-2102.1 probe: `stages` / `stage` dropped from _PROJECT_KEYS / _TASK_KEYS", [
            (MODELS, '"tags",\n                 "stages"}                # read by `Project.from_dict` (incG1)\n',
             '"tags"}\n'),
            (MODELS, '              "stage",                 # the task\'s stage id (incG1, R-E3-2)\n', "")],
         "", INCG1),
    ],
    # `--section ruled-rerun`: the conductor's ruling on the five real survivors. The
    # first-pass mutant of each, UNCHANGED, re-run against the tests its NC now names:
    # TC-6507 strengthened (it scans `team.json` too), TC-6303 strengthened (unnormalised
    # stored dicts straight to the reader), and the HLR-5702/5703/5705 NC lines amended
    # in `01-requirements.md` to name the tests that see the defect.
    "ruled-rerun": [
        (f"{n} (ruled re-run)", FIRST[n][0], k, tf) for n, k, tf in (
            ("HLR-5702 raise on a bad (non-object) entry",
             "tc_6307 or tc_6308 or tc_6305 or at_5702", [M, E]),
            ("HLR-5703 a non-string stored stage returned as text", "tc_6317 or tc_6318", [M]),
            ("HLR-5705 a refused (blank) stage name silently dropped, the rest saved",
             "tc_6326 or tc_6328 or at_5705", [E]),
            ("HLR-5710 the email written into team.json by the push", "tc_6507 or tc_6505", [P]),
            ("LLR-5701.3 project_stages returns the stored dicts as-is (unnormalised)",
             "tc_6303", [M]))],
}
# A section listed here gets its own header line and a pristine baseline of its targets
# (taskboard imported from the scratch tree, every target green) before its mutants.
SECTION_HEADERS = {
    "ruled-rerun": "== ruled re-run (conductor ruling, Claude subagent): the five real survivors"
                   " (HLR-5702, HLR-5703, HLR-5705, HLR-5710, LLR-5701.3) after TC-6507/TC-6303"
                   " were strengthened and three HLR NC lines retargeted",
}


class AnchorMissing(Exception):
    pass


def validate_anchors(mutants=None) -> list[str]:
    """Every `old` must occur exactly once in the pristine file (0 = missing,
    >1 = ambiguous: both are ANCHOR-MISSING, never a verdict)."""
    missing = []
    for name, replacements, _k, _tf in (MUTANTS if mutants is None else mutants):
        for path, old, _new in replacements:
            text = (REPO / path).read_text(encoding="utf-8")
            n = text.count(old)
            if n != 1:
                missing.append(f"{name}: {path} x{n} {old[:70]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    # the product, the tests, and the committed examples the tests read
    for name in ("taskboard", "tests", ".dev-flow"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):                # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)


def _env() -> dict:
    """A fresh temporary HOME for every run: no test can reach the real home."""
    home = Path(tempfile.mkdtemp(prefix="home-", dir=SCRATCH))
    env = dict(os.environ)
    env["HOME"] = str(home)
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["XDG_DATA_HOME"] = str(home / ".local" / "share")
    env["XDG_CACHE_HOME"] = str(home / ".cache")
    env.pop("PYTHONPATH", None)
    return env


def run_pytest(k: str, testfiles: list[str], timeout: int = 600) -> tuple[int, str]:
    """`k` empty = the files whole; then every FAILED node is kept in the tail."""
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf", *testfiles,
         *(["-k", k] if k else [])],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=_env(),
    )
    out = proc.stdout.strip().splitlines()
    keep = [ln for ln in out if ln.startswith("FAILED")] if not k else []
    tail = "\n".join(keep + out[-1:] if keep else out[-3:])
    return proc.returncode, tail


def run_section(section: str) -> int:
    """Run one appended section against a fresh scratch copy and APPEND its lines to
    the first-pass transcript (which is never rewritten)."""
    mutants = SECTIONS[section]
    missing = validate_anchors(mutants)
    if missing:
        print("ANCHOR-MISSING before section (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    if section in SECTION_HEADERS:
        lines = ["", f"{SECTION_HEADERS[section]} ({len(mutants)} runs; scratch {TREE};"
                 " the first-pass verdicts above stand) =="]
        probe = subprocess.run([PY, "-c", "import taskboard; print(taskboard.__file__)"],
                               cwd=TREE, capture_output=True, text=True, env=_env())
        where = probe.stdout.strip()
        lines.append(f"baseline: taskboard imported from {where}")
        if not where.startswith(str(TREE)):
            raise SystemExit(f"taskboard is not imported from the scratch tree: {where!r}")
        for _name, _r, k, testfiles in mutants:
            code, tail = run_pytest(k, testfiles, timeout=1800)
            lines.append(f"baseline (pristine) -k {k} in {' '.join(testfiles)}: exit {code}")
            lines.extend(f"    {t}" for t in tail.splitlines())
            if code != 0:
                print("\n".join(lines))
                raise SystemExit("pristine baseline RED: the section is void")
    else:
        lines = ["", f"=== appended section `{section}` ({len(mutants)} runs; scratch {TREE};"
                 " the first-pass verdicts above stand) ==="]
    counts: dict[str, int] = {}
    for name, replacements, k, testfiles in mutants:
        touched = sorted({path for path, _o, _n in replacements})
        pristine = {p: (TREE / p).read_text(encoding="utf-8") for p in touched}
        texts = dict(pristine)
        for path, old, new in replacements:
            texts[path] = texts[path].replace(old, new, 1)
        for path in touched:
            (TREE / path).write_text(texts[path], encoding="utf-8")
        try:
            for path in touched:
                py_compile.compile(str(TREE / path), doraise=True,
                                   cfile=str(SCRATCH / "compile-check.pyc"))
            code, tail = run_pytest(k, testfiles, timeout=1800)
            verdict = ("NO-TESTS" if code == 5 else "KILLED" if code != 0 else "SURVIVED")
        except py_compile.PyCompileError as exc:
            verdict, code, tail = "MUTANT-BROKEN", None, exc.msg.strip().splitlines()[-1]
        except subprocess.TimeoutExpired:
            verdict, code, tail = "TIMEOUT", None, "(needs ruling)"
        for path in touched:
            (TREE / path).write_text(pristine[path], encoding="utf-8")
        target = f"-k {k}" if k else "(files whole)"
        lines.append(f"{name}: {verdict} (exit {code}) target {target} in {' '.join(testfiles)}"
                     f" [mutated: {', '.join(touched)}]")
        lines.extend(f"    {t}" for t in tail.splitlines())
        print(lines[-1 - len(tail.splitlines())], flush=True)
        counts[verdict] = counts.get(verdict, 0) + 1
    if section in SECTION_HEADERS:
        lines.append("section counts: " + ", ".join(f"{v} {n}" for v, n in sorted(counts.items()))
                     + f" — total {len(mutants)}")
    with OUT.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"APPENDED TO {OUT}")
    return 0


def baseline() -> list[str]:
    """The pristine tree: `taskboard` imports from the scratch tree, and every
    target node family is green. Returns transcript lines; raises on a red one."""
    lines = []
    probe = subprocess.run([PY, "-c", "import taskboard; print(taskboard.__file__)"],
                           cwd=TREE, capture_output=True, text=True, env=_env())
    where = probe.stdout.strip()
    lines.append(f"baseline: taskboard imported from {where}")
    if not where.startswith(str(TREE)):
        raise SystemExit(f"taskboard is not imported from the scratch tree: {where!r}")
    by_file: dict[str, set[str]] = {}
    for _name, _r, k, testfiles in MUTANTS:
        for tf in testfiles:
            by_file.setdefault(tf, set()).update(x.strip() for x in k.split(" or "))
    for tf, ks in sorted(by_file.items()):
        k = " or ".join(sorted(ks))
        code, tail = run_pytest(k, [tf], timeout=1800)
        lines.append(f"baseline {tf}: exit {code} target -k {k}")
        lines.extend(f"    {t}" for t in tail.splitlines())
        if code != 0:
            print("\n".join(lines))
            raise SystemExit(f"pristine baseline RED for {tf}: the battery is void")
    lines.append("")
    return lines


def main() -> int:
    if "--section" in sys.argv:
        return run_section(sys.argv[sys.argv.index("--section") + 1])
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    if "--validate" in sys.argv:
        print(f"anchors OK: {len(MUTANTS)} mutants, every anchor unique in its pristine file")
        return 0
    prepare_tree()
    pristine = {}
    for _name, replacements, _k, _tf in MUTANTS:
        for path, _old, _new in replacements:
            pristine.setdefault(path, (TREE / path).read_text(encoding="utf-8"))
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incG1, batch 2026-12-17-batch-03)",
             f"tree: scratch copy {TREE} of {REPO} (the worktree is never edited)", ""]
    lines += baseline()
    counts: dict[str, int] = {}
    for name, replacements, k, testfiles in MUTANTS:
        texts = dict(pristine)
        for path, old, new in replacements:
            texts[path] = texts[path].replace(old, new, 1)
        touched = sorted({path for path, _o, _n in replacements})
        for path in touched:
            (TREE / path).write_text(texts[path], encoding="utf-8")
        broken = []
        for path in touched:
            try:
                py_compile.compile(str(TREE / path), doraise=True,
                                   cfile=str(SCRATCH / "compile-check.pyc"))
            except py_compile.PyCompileError as exc:
                broken.append(f"{path}: {exc.msg.strip().splitlines()[-1]}")
        if broken:
            verdict, code, tail = "MUTANT-BROKEN", None, "\n".join(broken)
        else:
            try:
                code, tail = run_pytest(k, testfiles)
                verdict = ("NO-TESTS" if code == 5 else "KILLED" if code != 0 else "SURVIVED")
            except subprocess.TimeoutExpired:
                verdict, code, tail = "TIMEOUT", None, "(needs ruling)"
        for path in touched:
            (TREE / path).write_text(pristine[path], encoding="utf-8")
        counts[verdict] = counts.get(verdict, 0) + 1
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k} in {' '.join(testfiles)}"
                     f" [mutated: {', '.join(touched)}]")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        print(lines[-2 - len(tail.splitlines())], flush=True)
    lines.append("counts: " + ", ".join(f"{v} {n}" for v, n in sorted(counts.items()))
                 + f" — total {len(MUTANTS)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
