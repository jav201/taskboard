"""Compute the examples quoted in incR3b/01-requirements.md (US-5907): the `H` report's postmortem
section, the «Closed projects» rows, the page's part and «Download this view»'s rule.

Every value a requirement quotes is produced here and written to `examples.json` beside this
script, never typed. R3b uses R3a's fixture, painter, copy and per-stage tallies (R-E3-B9-17,
E3-R3-8): R3a's script (`incR3a/examples/compute_examples.py`) is run in memory under another
name, so it writes nothing, and its names are read from that namespace, never re-implemented
here. TODAY is Friday 2026-12-18; HOME is a throwaway folder (R3a's script sets it before any
`taskboard` import); the only file written is `examples.json` beside this script.

Run from the worktree root:
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
 .dev-flow/2026-12-18-batch-02/incR3b/examples/compute_examples.py`
"""
import copy
import dataclasses
import html
import json
import runpy
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
R3A_SCRIPT = HERE.parents[1] / "incR3a" / "examples" / "compute_examples.py"
A = runpy.run_path(str(R3A_SCRIPT), run_name="incr3a_examples")   # R3a's names, in memory

from taskboard import models, report_html, views  # noqa: E402  (R3a's script set HOME first)

TODAY, BOARD, RECORDS, CAL = A["TODAY"], A["BOARD"], A["RECORDS"], A["CAL"]
COMPILE, standin, per_stage = A["COMPILE"], A["standin"], A["per_stage"]
mon_d, day_label, num, sgn = A["mon_d"], A["day_label"], A["num"], A["sgn"]
VIEW_COPY = A["COPY"]                     # R3a's copy: the words R3b imports, never retypes
BOARD_NAME = "Desarrollo"

# ================================================================================================
# R3b's own copy (the report's words); the shared words are R3a's (VIEW_COPY)
# ================================================================================================
REPORT_COPY = {
    "report_h2_closed": "Postmortem · {name} · {status} {day}, {year}",
    "report_h2_closed_last": "Postmortem · {name} · {status} — last activity {day}, {year}",
    "report_h2_closed_unknown": "Postmortem · {name} · {status} — closing day unknown",
    "report_h2_open": "Postmortem · {name} · open — numbers to {day}",
    "report_sub": "Plan = {plan}. Working days on the board's calendar ({codes}). Every number "
                  "comes from the board and its history.",
    "closed_h2": "Closed projects",
    "closed_head": ["project", "board", "closed", "plan → actual", "Δ wd", "roadblocks",
                    "wd without follow-up", "dates moved later"],
    "closed_cell_last": "last activity {day}",
    "closed_cell_unknown": "unknown",
    "stage_head": ["stage", "plan", "actual", "plan wd", "actual wd", "Δ", "start",
                   "roadblocks", "slips", "added"],
    "rb_head": ["roadblock", "stage", "owner", "opened", "resolved", "wd open",
                "without follow-up", "follow-ups"],
    "slip_head": ["item", "what", "dates", "slips", "+wd"],
    "added_head": ["task", "stage", "added", "how"],
    "tiles": ["past the plan · {p} → {a}", "roadblocks · {open} wd open", "without follow-up",
              "dates moved later", "tasks added after the start", "median lead time"],
    "tile_not_started": ["not started", "plan {p} wd"],
    "chart_cap": 50,
}
CONSTANT_TAGS = sorted({"h2", "h3", "p", "div", "span", "table", "thead", "tbody", "tr", "th",
                        "td", "svg", "g", "rect", "line", "circle", "path", "text", "title"})
SECTION_TOP_KEY = "postmortem"


# ================================================================================================
# The section's facts (plain values; the HTML is built from them, escaped)
# ================================================================================================
def h2_text(pm):
    if not pm.closed:
        return REPORT_COPY["report_h2_open"].format(name=pm.name, day=day_label(TODAY))
    key = {"closed": "report_h2_closed", "last activity": "report_h2_closed_last"}.get(
        pm.end_basis, "report_h2_closed_unknown")
    return REPORT_COPY[key].format(name=pm.name, status=pm.status, day=day_label(pm.end),
                                   year=pm.end.year)


def tiles(f):
    s = f.summary
    if f.not_started:
        first = (REPORT_COPY["tile_not_started"][0],
                 REPORT_COPY["tile_not_started"][1].format(p=num(f.planned_days)))
    else:
        first = (f"{sgn(f.delta)} wd" if f.delta is not None else VIEW_COPY["unknown"],
                 REPORT_COPY["tiles"][0].format(p=num(f.planned_days), a=num(f.actual_days)))
    return [
        first,
        (str(s["roadblocks"]), REPORT_COPY["tiles"][1].format(open=s["days_open"])),
        (f"{s['days_silent']} wd", REPORT_COPY["tiles"][2]),
        (str(s["slips"]), REPORT_COPY["tiles"][3]),
        (f"{s['unforeseen']}/{s['tasks']}", REPORT_COPY["tiles"][4]),
        (f"{s['lead_median']:g} wd" if s.get("lead_median") is not None else VIEW_COPY["unknown"],
         REPORT_COPY["tiles"][5]),
    ]


def html_examples(f, board=None):
    """The H section's facts (E3-R3-9: the tiles read R2's `Summary`; E3-R3-3: the heading by
    `end_basis`; E3-R3-4: no `None`; E3-R3-13: `(removed stage)`; per-stage tallies by R3a's
    `per_stage`, by the task's stage today)."""
    pm = f.pm
    names = A["stage_names"](pm.project_id, board)
    rb_by, slip_by, add_by = per_stage(f, board)
    stage_rows = []
    for r, shift, _so, _se in f.stages:
        stage_rows.append([
            r.name,
            f"{mon_d(r.planned_start)} – {mon_d(r.planned_end)}"
            if r.planned_start and r.planned_end else "—",
            (f"{mon_d(r.start)} – {mon_d(r.closed)}" if r.start and r.closed else
             (f"{mon_d(r.start)} – open" if r.start else "—")),
            num(r.planned_days), num(r.actual_days),
            (f"{r.delta:+d}" if r.delta else "=") if r.delta is not None else "—",
            f"{shift} wd late" if shift and shift > 0 else "on time" if shift is not None else "—",
            rb_by.get(r.stage_id, 0), slip_by.get(r.stage_id, 0), add_by.get(r.stage_id, 0)])
    rb_rows = [[r.text, names.get(r.stage_id, "—"), A["owner_label"](r.owner), mon_d(r.opened),
                mon_d(r.resolved) if r.resolved else "open", r.days_open, r.days_silent,
                len(fol)] for r, fol, _s in f.rbs]
    slip_rows = [[A["slip_name"](s, n), A["SCOPE_WORDS"][s], " → ".join(mon_d(x) for x in v),
                  r.slips, f"+{r.days}"] for r, v, s, n in f.slips]
    added_rows = [[a.title if a.title is not None else VIEW_COPY["deleted"],
                   names.get(A["task_stage"](a.task_id, board), "—"), mon_d(a.added), a.source]
                  for a in pm.unforeseen.rows]
    h2 = h2_text(pm)
    lo, hi, clipped = A["axis_span"](f)
    return {"h2": h2, "h2_escaped": html.escape(h2),
            "sub": REPORT_COPY["report_sub"].format(plan=A["baseline"](f), codes=", ".join(
                models.staged_calendar(board or BOARD)[0])),
            "tiles": tiles(f), "stage_rows": stage_rows, "rb_rows": rb_rows,
            "slip_rows": slip_rows, "added_rows": added_rows,
            "chart": {"span": [lo.isoformat(), hi.isoformat()],
                      "clipped": [d.isoformat() for d in clipped],
                      "stage_rows": len(f.stages),
                      "roadblock_rows": min(len(f.rbs), REPORT_COPY["chart_cap"]),
                      "size_end": {r.stage_id: se.isoformat() if se else None
                                   for r, _s, _so, se in f.stages}},
            "notes": [n for sec in (pm.stages, pm.roadblocks, pm.entries, pm.unforeseen,
                                    pm.slips, pm.phases) for n in sec.notes]}


def closed_cell(pm):
    if pm.end_basis == "closed":
        return mon_d(pm.end)
    if pm.end_basis == "last activity":
        return REPORT_COPY["closed_cell_last"].format(day=mon_d(pm.end))
    return REPORT_COPY["closed_cell_unknown"]


def closed_rows(board=None, board_name=BOARD_NAME, key="dev"):
    """One row per completed or cancelled project WITH A STAGE (E3-R3-16), archived included,
    newest end first; the cells from R2's `Summary`; no task text (R-E3-B9-18)."""
    b = board or BOARD
    out = []
    for p in b.projects:
        if p.status not in ("completed", "cancelled") or not models.project_stages(p):
            continue
        pm = COMPILE(b, RECORDS, p.id, CAL, TODAY)
        f = standin(pm)
        s = f.summary
        out.append({"project": f"{key}:{p.id}", "name": p.name, "board": board_name,
                    "closed": pm.end.isoformat(), "end_basis": pm.end_basis,
                    "closed_text": closed_cell(pm),
                    "plan_actual": f"{num(f.planned_days)} → {num(f.actual_days)}",
                    "delta": sgn(s.get("delta")),
                    "roadblocks": f"{s['roadblocks']} · {s['days_open']} wd open",
                    "silent": s["days_silent"], "slips": s["slips"], "stages": len(f.stages)})
    out.sort(key=lambda r: r["closed"], reverse=True)
    return out


# ================================================================================================
# «Download this view» (R-E3-B9-18, E3-R3-1): the rule, over the view's state flags
# ================================================================================================
def part_travels(case):
    """The project part travels in the saved file only when the postmortem and the notes
    sections are on, no filter kind but `projects` is active, its project is in the project
    filter, and the view keeps every task of that project."""
    return (case["postmortem_on"] and case["notes_on"]
            and set(case["active_kinds"]) <= {"projects"} and case["project_kept"]
            and case["keeps_every_task"])


def closed_kept(rows, view_p):
    """The «Closed projects» rows follow the project filter (`view.p`), not the kept tasks."""
    return [r["project"] for r in rows if view_p is None or r["project"] in view_p]


def download_examples(rows):
    base = dict(postmortem_on=True, notes_on=True, active_kinds=[], project_kept=True,
                keeps_every_task=True)
    cases = {
        "no_filter": {},
        "status_done_only": {"active_kinds": ["status"], "keeps_every_task": False},
        "search_api": {"active_kinds": ["search"], "keeps_every_task": False},
        "search_keeps_all": {"active_kinds": ["search"]},
        "notes_off": {"notes_on": False},
        "postmortem_off": {"postmortem_on": False},
        "an_archived_task_default_view": {"keeps_every_task": False},
        "project_filtered_out": {"active_kinds": ["projects"], "project_kept": False,
                                 "keeps_every_task": False},
    }
    project = {k: {"flags": dict(base, **v),
                   "postmortem": "project" if part_travels(dict(base, **v)) else None}
               for k, v in cases.items()}
    all_keys = [r["project"] for r in rows]
    closed = {
        "no_filter": closed_kept(rows, None),
        "project_filter_acme": closed_kept(rows, {"dev:p-acme"}),
        "status_done_only": closed_kept(rows, None),
        "project_filter_initech": closed_kept(rows, {"dev:p-initech"}),
    }
    return {"project_report_acme": project,
            "all_report_closed_rows": closed,
            "all_report_closed_rows_none_kept": None if not closed["project_filter_initech"]
            else "rows",
            "every_closed_key": all_keys,
            "globex_tasks": sum(1 for t in BOARD.tasks if t.project_id == "p-globex")}


# ================================================================================================
# The hostile payloads (R-E3-B9-21): escaped forms, and the parse check of a reference section
# ================================================================================================
class TagCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.attrs, self.text = [], [], []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attrs += [k for k, _v in attrs]

    def handle_data(self, data):
        self.text.append(data)

    def handle_comment(self, data):
        self.tags.append("!--")


def hostile_examples():
    hp = A["hostile_project"]()
    fields = {"project_name": hp["name"], "stage_name": hp["stage0_name"],
              "roadblock_text": hp["rb1_text"], "owner_handle": hp["owner2"],
              "added_task_title": hp["added_title"], "slipped_task_title": hp["slipped_title"],
              "board_name": A["HTML_PAYLOADS"][1] + " tablero"}
    escaped = {k: report_html.esc(views._plain_line(v)) for k, v in fields.items()}
    # a reference cell row: each escaped field inside a constant <td>, parsed back
    probe = "<table><tbody><tr>" + "".join(f"<td>{e}</td>" for e in escaped.values()) + \
        "</tr></tbody></table>"
    tc = TagCollector()
    tc.feed(probe)
    tc.close()
    text = "".join(tc.text)
    return {
        "payloads": A["HTML_PAYLOADS"], "fields": fields, "escaped": escaped,
        "reference_parse": {"tags": sorted(set(tc.tags)), "attrs": sorted(set(tc.attrs)),
                            "every_field_as_text": all(views._plain_line(v) in text
                                                       for v in fields.values())},
        "constant_tags": CONSTANT_TAGS,
        "window_x": "undefined", "dialogs": 0,
        "added_title_in_compilation": hp["added_title"] in [a.title for a in
                                                             hp["pm"].unforeseen.rows],
        "slipped_title_in_compilation": hp["slipped_title"] in [r.title for r in
                                                                hp["pm"].slips.rows],
        "roadblocks": len(hp["pm"].roadblocks.rows),
        "chart_roadblock_rows": min(len(hp["pm"].roadblocks.rows), REPORT_COPY["chart_cap"]),
    }


def variants():
    out = {}
    # E3-R3-16: a completed project with no stage has no row
    b = copy.deepcopy(BOARD)
    b.projects.append(models.Project(id="p-portal-globex", name="Portal Globex",
                                     status="completed", stages=[]))
    out["stageless_completed_rows"] = [r["project"] for r in closed_rows(b)]
    # E3-R3-4: an open project with no started stage: the H tile
    def unstart(bb):
        p = bb.project_by_id("p-initech")
        for s in p.stages:
            s["start"], s["closed"], s["state"] = None, None, "planned"
        p.start_date = None
    b2 = copy.deepcopy(BOARD)
    unstart(b2)
    f = standin(COMPILE(b2, RECORDS, "p-initech", CAL, TODAY))
    t = tiles(f)
    out["unstarted_initech_tiles"] = t
    out["unstarted_holds_none"] = any("None" in f"{v} {l}" for v, l in t)
    # E3-R3-3: an end that is only today on a closed project
    gpm = COMPILE(BOARD, RECORDS, "p-globex", CAL, TODAY)
    tpm = dataclasses.replace(gpm, end_basis="today", end=TODAY)
    out["basis_today_h2"] = h2_text(tpm)
    out["basis_today_closed_cell"] = closed_cell(tpm)
    return out


def main():
    out = {"today": TODAY.isoformat()}
    out["provenance"] = {"r3a_script": "incR3a/examples/compute_examples.py (in memory)",
                         "engine": A["ENGINE"], "standin": sorted(A["STANDIN_USED"])}
    out["copy"] = REPORT_COPY
    out["imported_copy"] = {k: VIEW_COPY[k] for k in (
        "refuse_failed", "no_compilation", "deleted", "removed_stage", "unknown",
        "not_started", "no_owner_label", "moved_in")}
    out["imported_constants"] = {"scope_words": A["SCOPE_WORDS"], "kind_label": A["KIND_LABEL"],
                                 "row_cap": A["ROW_CAP"]}
    out["copy_examples"] = {"refuse_failed_value": VIEW_COPY["refuse_failed"].format(
        reason="ValueError")}
    facts = {pid: standin(COMPILE(BOARD, RECORDS, pid, CAL, TODAY))
             for pid in ("p-acme", "p-initech", "p-app")}
    out["html"] = {pid: html_examples(f) for pid, f in facts.items()}
    rows = closed_rows()
    out["closed_projects"] = rows
    out["download"] = download_examples(rows)
    out["hostile"] = hostile_examples()
    out["variants"] = variants()
    out["top_keys_added"] = [SECTION_TOP_KEY]
    out["tc_7460"] = {"file": report_html.report_name(
        "workspace", TODAY, report_html.slug(BOARD_NAME), report_html.slug("Portal Acme")),
        "project_key": "dev:p-acme", "part_kind": "project",
        "html_starts": "<h2>"}
    out["perf"] = {"h_project_seconds": 1.0, "h_closed_seconds_per_project": 0.25,
                   "windows_total_ceiling_seconds": 2.0,
                   "convention": "tests/plan_fixture.py timed + assert_within (warm-up, best of "
                                 "5, GC paused, a printed TIMING line)"}
    return out


if __name__ == "__main__":
    result = main()
    path = HERE / "examples.json"
    path.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n",
                    encoding="utf-8")
    print(f"wrote {path}")
    print("engine:", result["provenance"]["engine"])
    print("stand-in fields:", ", ".join(result["provenance"]["standin"]) or "none")
    print("closed rows:", [r["project"] for r in result["closed_projects"]])
    print("reference parse:", result["hostile"]["reference_parse"])
