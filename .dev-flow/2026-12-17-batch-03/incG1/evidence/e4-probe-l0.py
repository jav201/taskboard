"""incG1 E4 layer-0 examples probe: every value compared with examples.json."""
import dataclasses, json, os, sys, tempfile
from pathlib import Path
os.environ["HOME"] = tempfile.mkdtemp(prefix="g1-l0-")
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from taskboard import models, people
from taskboard.models import (Board, Project, Task, project_stages, task_stage, normalise_stages,
                              normalise_stage_entry, normalise_stage_id, normalise_stage_name,
                              normalise_stage_date, apply_project_stages)
EX = json.loads((ROOT / ".dev-flow/2026-12-17-batch-03/incG1/examples/examples.json").read_text())
res = []
def check(tag, got, want):
    ok = got == want
    res.append(ok)
    print(("HELD " if ok else "FAIL ") + tag + ("" if ok else f"  got={got!r} want={want!r}"))
A = lambda st: [dataclasses.asdict(s) for s in st]
PORTAL = EX["stored_shape"]["with_stages"]["stages"]
class O:
    def __init__(self, **kw): self.__dict__.update(kw)
class Legacy:
    def __init__(self, extra): self.extra = extra
# constants
check("stages_max", models.STAGES_MAX, EX["stages_max"])
check("stage_name_max", models.STAGE_NAME_MAX, EX["stage_name_max"])
check("stage_id_max", models.STAGE_ID_MAX, EX["stage_id_max"])
check("stage_states", list(models.STAGE_STATES), EX["stage_states"])
check("email_max", people.EMAIL_MAX, EX["email_max"])
# project_stages_read (LLR-5701.3)
R = EX["project_stages_read"]
check("psr.with_stages", A(project_stages(Project("Portal", stages=PORTAL))), R["with_stages"])
check("psr.none", A(project_stages(None)), R["none"])
check("psr.dict", A(project_stages({})), R["dict"])
check("psr.int", A(project_stages(7)), R["int"])
check("psr.legacy_no_attribute", A(project_stages(Legacy({"stages": PORTAL}))), R["legacy_no_attribute"])
check("psr.field_empty_legacy_present", A(project_stages(Project("P", extra={"stages": PORTAL}))), R["field_empty_legacy_present"])
for t in ("x", 7, 1.5, True, [PORTAL], (1,), {"stages": PORTAL}):
    check(f"psr.rejected {type(t).__name__}", project_stages(t), ())
check("stage_record_keys", list(dataclasses.asdict(project_stages(Project("P", stages=PORTAL))[0])), EX["stored_shape"]["stage_record_keys"])
# task_stage (LLR-5701.4, 5703.x)
T = EX["task_stage"]
portal = Project("Portal", stages=PORTAL)
check("ts.valid", task_stage(portal, Task("a", stage="s1")), T["valid"])
check("ts.cleaned", task_stage(portal, Task("a", stage=" s1\x07 ")), T["cleaned"])
check("ts.no_stage", task_stage(None, Task("a")), T["no_stage"])
check("ts.non_task", [task_stage(None, None), task_stage(None, 7), task_stage(None, "s1"), task_stage(None, {})], T["non_task"])
for h in T["hostile"]:
    check(f"ts.hostile {h['raw']!r:.20}", normalise_stage_id(h["raw"]), h["id"])
    check(f"ts.hostile via task {h['raw']!r:.20}", task_stage(None, Task("a", stage=h["raw"])), h["id"])
check("ts.unknown.with_project", task_stage(portal, Task("a", stage="ghost")), T["unknown"]["with_project"])
check("ts.unknown.without_project", task_stage(None, Task("a", stage="ghost")), T["unknown"]["without_project"])
check("ts.legacy.no_attribute", task_stage(None, Legacy({"stage": "s1"})), T["legacy_extra"]["no_attribute"])
check("ts.legacy.none_attribute", task_stage(None, Task("a", extra={"stage": "s1"})), T["legacy_extra"]["none_attribute"])
# hostile (LLR-5702.x)
H = EX["hostile"]
for item in H["not_list"]:
    check(f"hostile.not_list {item['raw']!r}", A(project_stages(Project.from_dict({"name": "x", "stages": item["raw"]}))), item["stages"])
check("hostile.non_objects", list(normalise_stages(H["non_objects"]["raw"])), H["non_objects"]["stages"])
for item in H["bad_ids"]:
    check(f"hostile.bad_ids {item['raw_id']!r:.12}", normalise_stage_entry({"id": item["raw_id"], "name": item["stage"]["name"] if item["stage"] else "x"}) if item["stage"] else normalise_stage_entry({"id": item["raw_id"], "name": "x"}), item["stage"])
check("hostile.duplicates", list(normalise_stages(H["duplicates"]["raw"])), H["duplicates"]["stages"])
check("hostile.controls", normalise_stage_entry(H["controls"]["raw"]), H["controls"]["stage"])
for item in H["names"]:
    check(f"hostile.names {str(item['raw'])[:12]!r}", normalise_stage_name(item["raw"]), item["name"])
for item in H["dates"]:
    check(f"hostile.dates {item['raw']!r}", normalise_stage_date(item["raw"]), item["date"])
E = H["end_before_start"]
check("hostile.end_before_start", normalise_stage_entry(E["before"]), E["stage"])
check("hostile.same_day", normalise_stage_entry({"id": "s1", "name": "A", "start": "2026-12-11", "end": "2026-12-11"}), E["same_day"])
check("hostile.end_only", normalise_stage_entry({"id": "s1", "name": "A", "start": None, "end": "2026-12-11"}), E["end_only"])
for item in H["states"]:
    check(f"hostile.states {item['raw']!r}", normalise_stage_entry({"id": "s1", "name": "A", "state": item["raw"]})["state"], item["state"])
big = [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(H["count"]["raw_count"])]
check("hostile.count", list(normalise_stages(big)), H["count"]["stages"])
check("hostile.count.len", len(project_stages(Project("x", stages=big))), 32)
st33 = normalise_stages(big[:33])
check("hostile.thirty_three", {"len": len(st33), "last_id": st33[-1]["id"]}, H["thirty_three"])
# stage_closed read (LLR-5701.7)
C = EX["stage_closed"]
check("closed.read_done", normalise_stage_entry({"id": "s1", "name": "A", "state": "done", "closed": "2026-12-01"})["closed"], C["read_done"])
check("closed.read_bad", normalise_stage_entry({"id": "s1", "name": "A", "state": "done", "closed": "2026-1-5"})["closed"], C["read_bad"])
check("closed.read_not_done", normalise_stage_entry({"id": "s1", "name": "A", "state": "active", "closed": "2026-12-01"})["closed"], C["read_not_done"])
# fields (LLR-5701.9)
F = EX["fields"]
check("fields.task_last", [f.name for f in dataclasses.fields(Task)][-1], F["task_proposed_last"])
check("fields.task_before_last", [f.name for f in dataclasses.fields(Task)][-2], F["task_shipped_last"])
check("fields.project_last", [f.name for f in dataclasses.fields(Project)][-1], F["project_proposed_last"])
check("fields.project_before_last", [f.name for f in dataclasses.fields(Project)][-2], F["project_shipped_last"])
probe = Task("multi", None, "Backlog", "high")
check("fields.positional_probe", {"priority": probe.priority, "stage": probe.stage}, {k: F["positional_probe"][k] for k in ("priority", "stage")})
check("fields.task_fourth", [f.name for f in dataclasses.fields(Task)][3], F["task_shipped_fourth"])
check("fields.project_positional_stages", Project("Portal", "violet").stages, F["project_positional_stages"])
# stored shape through Board.save/load (LLR-5701.1/.2/.8, LLR-5703.3)
tmp = Path(tempfile.mkdtemp(prefix="g1-board-"))
b = Board([Project("Portal", id="p1", stages=PORTAL), Project("Plain", id="p2")],
          [Task("A", project_id="p1", id="t1", stage="s3"), Task("B", project_id="p1", id="t2")],
          tmp / "board.json")
b.save()
raw = json.loads((tmp / "board.json").read_text())
check("stored.with_stages", {"stages": raw["projects"][0]["stages"]}, EX["stored_shape"]["with_stages"])
check("stored.without_stages", {k: v for k, v in raw["projects"][1].items() if k == "stages"}, EX["stored_shape"]["without_stages"])
check("stored.task_with_stage", {k: v for k, v in raw["tasks"][0].items() if k == "stage"}, EX["stored_shape"]["task_with_stage"])
check("stored.task_without_stage", {k: v for k, v in raw["tasks"][1].items() if k == "stage"}, EX["stored_shape"]["task_without_stage"])
bytes1 = (tmp / "board.json").read_bytes()
Board.load(tmp / "board.json").save()
check("stored.roundtrip byte-identical (with stages)", (tmp / "board.json").read_bytes(), bytes1)
# a board with no stage keys: load/save byte-identical
b2 = Board([Project("Plain", id="p2")], [Task("B", project_id="p2", id="t2")], tmp / "b2.json"); b2.save()
nb = (tmp / "b2.json").read_bytes(); Board.load(tmp / "b2.json").save()
check("stored.roundtrip byte-identical (no stages)", (tmp / "b2.json").read_bytes(), nb)
check("stored.no stage keys", (b"stage" in nb), False)
# ghost id (LLR-5703.3)
b3 = Board([Project("Portal", id="p1", stages=PORTAL)], [Task("G", project_id="p1", id="t9", stage="ghost")], tmp / "b3.json"); b3.save()
gb = (tmp / "b3.json").read_bytes(); l3 = Board.load(tmp / "b3.json")
check("ghost reads None", task_stage(l3.projects[0], l3.tasks[0]), None)
l3.save(); check("ghost bytes unchanged", (tmp / "b3.json").read_bytes(), gb)
# field_writer / extra_writer (LLR-5701.8)
FW, XW = T["field_writer"], T["extra_writer"]
ft = Task("Probar pagos", project_id=None, id="t9", stage="s3", extra={"people": ["ana.ruiz"]})
xt = Task("Probar login", project_id=None, id="t8", extra={"stage": "s3"})
check("field_writer.before", task_stage(portal, ft), FW["before"])
check("extra_writer.before", task_stage(portal, xt), XW["before"])
b4 = Board([portal], [ft, xt], tmp / "b4.json"); b4.save()
r4 = json.loads((tmp / "b4.json").read_text())["tasks"]
check("field_writer.stored keys", {k: r4[0][k] for k in FW["stored"]}, FW["stored"])
check("extra_writer.stored has no stage", "stage" in r4[1], False)
l4 = Board.load(tmp / "b4.json")
check("field_writer.after_reload", task_stage(l4.projects[0], l4.tasks[0]), FW["after_reload"])
check("extra_writer.after_reload", task_stage(l4.projects[0], l4.tasks[1]), XW["after_reload"])
# team.json (LLR-5701.5/.6)
from taskboard.team_sync import TeamState
ts = TeamState.__new__(TeamState)
ts.config = {"projects": [{"id": "pnew", "name": "Shared", "stages": [{"id": "s1", "name": "Diseño", "start": "dec 1"}, {"id": "s1", "name": "Dup"}, 7]},
                          {"id": "phostile", "name": "H", "stages": 7},
                          {"id": "p1", "name": "Portal", "stages": [{"id": "z9", "name": "Other"}]}]}
b5 = Board([Project("Portal", id="p1", stages=PORTAL)], [], tmp / "b5.json")
ts.apply_config_to_board(b5)
by = {p.id: p for p in b5.projects}
check("team.new project stages", A(project_stages(by["pnew"])), [{"id": "s1", "name": "Diseño", "start": None, "end": None, "state": "planned", "closed": None}])
check("team.hostile stages", project_stages(by["phostile"]), ())
check("team.existing keeps its three", len(project_stages(by["p1"])), 3)
# apply_project_stages (form.orphan / clear_all, LLR-5706.2/.6)
O_ = EX["form"]["orphan"]
def orphan_board():
    pr = Project("Portal", id="p1", stages=PORTAL)
    ts_ = [Task(r["task"], project_id="p1", id=r["task"], stage=r["stage"]) for r in O_["before"]]
    other = Task("other", project_id="p2", id="o1", stage="s2")
    return Board([pr, Project("Other", id="p2", stages=[{"id": "s2", "name": "X"}])], ts_ + [other], tmp / "b6.json"), pr, other
b6, pr, other = orphan_board()
apply_project_stages(b6, pr, [s for s in PORTAL if s["id"] in O_["saved_stage_ids"]])
check("form.orphan.after", [{"task": t.id, "stage": t.stage} for t in b6.tasks if t.project_id == "p1"], O_["after"])
check("form.orphan other project untouched", other.stage, "s2")
CA = EX["form"]["clear_all"]
b7, pr7, _ = orphan_board()
apply_project_stages(b7, pr7, CA["payload"]["stages"])
check("form.clear_all.stages", project_stages(pr7), ())
check("form.clear_all.after", [{"task": t.id, "stage": t.stage} for t in b7.tasks if t.project_id == "p1"], CA["after"])
b7.path = tmp / "b7.json"; b7.save()
rec = json.loads((tmp / "b7.json").read_text())["projects"][0]
check("form.clear_all.stored_project", {k: v for k, v in rec.items() if k == "stages"}, CA["stored_project"])
# email (LLR-5710.x)
EM = EX["email"]
d = people.Directory(tmp / "people.json")
p = d.add("Ana Ruiz", "PM", "", EM["valid"]["raw"])
pj = json.loads((tmp / "people.json").read_text())["people"]
check("email.valid stored", pj[0].get("email"), EM["valid"]["clean"])
for k in ("control", "long", "shape", "spaces", "empty"):
    pp = d.edit("ana.ruiz", "Ana Ruiz", "PM", "", EM[k]["raw"] if EM[k]["raw"] is not None else None)
    stored = json.loads((tmp / "people.json").read_text())["people"][0].get("email", "")
    check(f"email.{k} stored", stored, EM[k]["clean"])
    check(f"email.{k} reloaded", people.Directory.load(tmp / "people.json").get("ana.ruiz").email, EM[k]["clean"])
(tmp / "legacy.json").write_text(json.dumps({"version": 1, "people": [{"id": "ana.ruiz", "name": "Ana Ruiz", "role": "PM", "note": ""}]}, indent=2, ensure_ascii=False))
dl = people.Directory.load(tmp / "legacy.json")
check("email.legacy_missing", dl.get("ana.ruiz").email, EM["legacy_missing"])
dl.add("Luis Mora", "", "", EM["valid"]["raw"])
recs = json.loads((tmp / "legacy.json").read_text())["people"]
check("email.record.legacy_keys", list(recs[0]), EM["record"]["legacy_keys"])
check("email.record.legacy_text", json.dumps(recs[0], indent=2, ensure_ascii=False), EM["record"]["legacy_text"])
check("email.record.with_email", recs[1], EM["record"]["with_email"])
check("email.two-arg add kept", d.add("Eva Paz", "Dev").email, "")
print(f"\n{sum(res)}/{len(res)} held")
