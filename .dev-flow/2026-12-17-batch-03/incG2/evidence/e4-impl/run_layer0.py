"""E4 implementer: run the graph's pure examples (entries.*, strip.echo_entry,
strip.WhenStrip hint, KEYMAP) against the shipped code. Not a test file."""
from __future__ import annotations

import copy
import dataclasses
import tempfile
from datetime import date
from pathlib import Path

import g2fix as fx
from g2fix import ex, TODAY

fx.freeze_today()
from taskboard import entries, strip, keymap, models, views          # noqa: E402

RESULTS = []


def check(name, got, want):
    ok = got == want
    RESULTS.append((name, ok))
    print(("HELD      " if ok else "NOT HELD  ") + name
          + ("" if ok else f"\n    got:  {got!r}\n    want: {want!r}"))


tmp = Path(tempfile.mkdtemp())
B = fx.make_board(tmp / "b.json", save=False)
P = B.project_by_id("p-portal")


def as_dict(en):
    d = dataclasses.asdict(en)
    d["stakeholders"] = list(d["stakeholders"])
    return d


# --- entries.project_entries (TC-6342..6344) -------------------------------
check("TC-6342 order", [x.id for x in entries.project_entries(P)],
      ["e1", "e2", "e3", "f1", "r1", "e4", "f2", "f3", "e5", "e6", "f4", "e7"])
e4 = next(x for x in entries.project_entries(P) if x.id == "e4")
check("TC-6342 e4 entry", as_dict(e4), ex("open_roadblocks", "e4", "entry"))
check("TC-6342 Entry fields", [f.name for f in dataclasses.fields(entries.Entry)],
      ex("constants", "entry_keys"))
for key in ("roadblock", "with_no_owner", "note", "task", "followup", "resolved"):
    pj = models.Project("X", extra={"entries": [ex("stored", key)]})
    check(f"TC-6342 stored.{key}", [as_dict(x) for x in entries.project_entries(pj)],
          [ex("stored", key)])


def ids(value):
    return [x.id + "|" + x.text for x in entries.project_entries(models.Project("X", extra={"entries": value}))]


def ent(eid, kind="note", at="2026-12-17", text="x"):
    return fx.e(eid, "s3", kind, at, text)


check("TC-6343 not_a_list", ids(7), ex("hostile_read", "not_a_list"))
check("TC-6343 non_dicts", ids([7, "x", None]), ex("hostile_read", "non_dicts"))
check("TC-6343 bad_kind", ids([ent("a", kind="bogus")]), ex("hostile_read", "bad_kind"))
check("TC-6343 bad_at", ids([ent("a", at="nope")]), ex("hostile_read", "bad_at"))
check("TC-6343 no_id", ids([{"kind": "note", "at": "2026-12-17", "text": "x"}]), ex("hostile_read", "no_id"))
check("TC-6343 duplicate_id", ids([ent("a", text="one"), ent("a", text="two")]),
      ex("hostile_read", "duplicate_id"))
many = [ent(f"e{i}") for i in range(1001)]
check("TC-6343 over_max_len", len(ids(many)), ex("hostile_read", "over_max_len"))
check("TC-6343 at_max_len", len(ids(many[:1000])), ex("hostile_read", "at_max_len"))
check("TC-6343 none_project_len", len(entries.project_entries(None)), ex("hostile_read", "none_project_len"))
check("TC-6343 non_project_len", len(entries.project_entries(7)), ex("hostile_read", "non_project_len"))
hostile = {"id": " e1\x07 ", "stage": "s3 ", "kind": "note", "at": " 2026-12-17 ",
           "text": "hola\x07 mundo" + "x" * 300, "owner": 7, "next": "bad",
           "stakeholders": ["laura", 7, "laura", "jlo\x07"], "parent": [], "task_id": None}
got = [as_dict(x) for x in entries.project_entries(models.Project("X", extra={"entries": [hostile]}))]
check("TC-6344 hostile_fields", got, ex("hostile_read", "hostile_fields"))
check("TC-6344 hostile_fields_text_len", len(got[0]["text"]), ex("hostile_read", "hostile_fields_text_len"))

# --- entries.open_roadblocks (TC-6345, TC-6346) ----------------------------
rbs = entries.open_roadblocks(P, TODAY)
check("TC-6345 open ids", [r.entry.id for r in rbs], ["e4", "e6"])
for r in rbs:
    want = dict(ex("open_roadblocks", r.entry.id))
    want.pop("stage")
    got = {"entry": as_dict(r.entry), "opened": r.opened, "last_note": r.last_note,
           "next": r.next, "owner": r.owner, "silent_days": r.silent_days}
    check(f"TC-6345 open_roadblocks.{r.entry.id}", got, want)
    check(f"TC-6345 types.{r.entry.id}",
          {k: type(getattr(r, k)).__name__ for k in ("opened", "last_note", "next")},
          ex("open_roadblocks_types", r.entry.id))
for rid, days in ex("silent_by_today").items():
    for d, want in days.items():
        got = next(r.silent_days for r in entries.open_roadblocks(P, date.fromisoformat(d))
                   if r.entry.id == rid)
        check(f"TC-6346 silent_by_today.{rid}.{d}", got, want)
late = models.Project("X", stages=copy.deepcopy(fx.STAGES), extra={"entries": copy.deepcopy(fx.ENTRIES) + [
    fx.e("f-late", "s3", "followup", "2026-12-16", "Escrito tras la fecha", parent="e4")]})
check("TC-6346 silent_after_due_followed",
      next(r.silent_days for r in entries.open_roadblocks(late, TODAY) if r.entry.id == "e4"),
      ex("silent_after_due_followed"))

# --- entries.stage_blocked (TC-6347) ----------------------------------------
for sid, want in ex("stage_blocked").items():
    sid = None if sid == "null" else sid
    check(f"TC-6347 stage_blocked.{sid}", entries.stage_blocked(P, sid, TODAY), want)
ghost_stages = [s for s in fx.STAGES if s["id"] != ex("ghost", "deleted_stage")]
G = fx.portal(stages=ghost_stages)
check("TC-6347 ghost.open_roadblocks", [r.entry.id for r in entries.open_roadblocks(G, TODAY)],
      ex("ghost", "open_roadblocks"))
check("TC-6347 ghost.stage_blocked_s3", entries.stage_blocked(G, "s3", TODAY), ex("ghost", "stage_blocked_s3"))

# --- labels (TC-6360, TC-6368) ----------------------------------------------
for d, want in ex("day_label").items():
    check(f"TC-6360 day_label.{d}", entries.day_label(date.fromisoformat(d)), want)
for d, lab in ex("labels").items():
    check(f"TC-6368 labels.{d}.mon_d", entries.mon_d(date.fromisoformat(d)), lab["mon_d"])
check("today_label", entries.day_label(TODAY), ex("today_label"))

# --- entries.parse_entry (TC-6354..6359) ------------------------------------
for line, want in ex("parse").items():
    r = entries.parse_entry(line, fx.PEOPLE, TODAY)
    got = {"cleaned": r["cleaned"], "kind": r["kind"], "text": r["text"], "owner": r["owner"],
           "stakeholders": r["stakeholders"],
           "next": r["next"].isoformat() if r["next"] else None,
           "due": r["due"].isoformat() if r["due"] else None, "errors": r["errors"]}
    check(f"TC-6354..6356 parse[{line!r}]", got, want)
r = entries.parse_entry("n: algo +laura +laura", fx.PEOPLE, TODAY)
check("TC-6359 duplicate +laura", r["stakeholders"], ["laura"])
# 21 distinct stakeholders: a people directory of 21 extra persons
many_people = dict(fx.PEOPLE)
for i in range(21):
    h = f"zz{chr(97 + i)}"
    many_people[h] = fx.Person(h, f"Zeta {chr(97 + i).upper()}{i}")
line = "n: algo " + " ".join(f"+zz{chr(97 + i)}" for i in range(21))
check("TC-6359 21 stakeholders", entries.parse_entry(line, many_people, TODAY)["errors"],
      [ex("messages", "stake_many")])
for k, raw in (("crlf", "b: api\r\ncaída @maria"), ("control", "n: hola\x07 mundo"),
               ("tabs", "n:\tuno\tdos"), ("unicode", "t: mañana ñ")):
    check(f"TC-6352 clean.{k}", entries.parse_entry(raw, fx.PEOPLE, TODAY)["cleaned"], ex("clean", k))
long = entries.parse_entry("b: " + "x" * 250, fx.PEOPLE, TODAY)["cleaned"]
check("TC-6352 clean.long_len", len(long), ex("clean", "long_len"))
check("TC-6352 clean.long_tail", long[-4:], ex("clean", "long_tail"))

# --- entries.current_stage / entry_target (TC-6364, TC-6365, TC-6379) --------
for d, want in ex("current_stage").items():
    st = entries.current_stage(P, date.fromisoformat(d))
    check(f"TC-6364 current_stage.{d}", st.id if st else None, want)
SELS = {"project": ("project", "p-portal"), "stage_s2": ("stage", "p-portal", "s2"),
        "entry_e5": ("entry", "p-portal", "e5"), "entry_e4": ("entry", "p-portal", "e4"),
        "task_t_sso": ("task", "t-sso"), "none": None, "unknown_stage": ("stage", "p-portal", "nope"),
        "task_no_stage": ("task", "t-nostage"), "task_ghost_stage": ("task", "t-ghost"),
        "foreign_entry": ("entry", "p-other", "e9")}
for name, sel in SELS.items():
    t = entries.entry_target(B, sel, TODAY)
    got = None if t is None else {"project": t[0].id, "stage": t[1].id, "entry": t[2].id if t[2] else None}
    check(f"TC-6364/6365 targets.{name}", got, ex("targets", name))
GB = fx.make_board(tmp / "g.json", stages=ghost_stages, save=False)
t = entries.entry_target(GB, ("entry", "p-portal", "e6"), TODAY)
check("TC-6379 ghost.target_e6", {"project": t[0].id, "stage": t[1], "entry": t[2].id},
      ex("ghost", "target_e6"))

# --- strip.echo_entry (TC-6357..6368, 6378, 6379) ----------------------------
S3 = ("stage", "p-portal", "s3")
E4, E6 = ("entry", "p-portal", "e4"), ("entry", "p-portal", "e6")
ECHO = {
    "roadblock_owner_mail": ("b: el proveedor no entrega los certificados @maria next mon +jlo", S3),
    "roadblock_no_owner_default": ("b: ambiente de QA caído", S3),
    "note": ("nota: acme pide facturación +laura", S3),
    "note_no_email_stakeholder": ("nota: avisar al soporte +pedro", S3),
    "task_with_due": ("t: probar pagos en sandbox fri +jlopez", S3),
    "task_no_due": ("t: revisar contrato", S3),
    "followup_next": ("n: llamada al proveedor next fri", E4),
    "followup_no_next": ("n: sin fecha", E4),
    "followup_followed": ("n: revisado con luis next mon", E6),
    "resolve_stays_blocked": ("r: servidor de QA reinstalado", E6),
    "resolve_blank_stays_blocked": ("r:", E6),
    "resolve_no_roadblock": ("r: listo", S3),
    "no_target": ("n: algo", None),
    "state_only_cue": ("", S3),
    "partial_cue": ("b: @maria next fri", S3),
    "unknown_owner": ("b: algo @nadie", S3),
    "ambiguous_owner": ("b: algo @ma", S3),
    "many_owners": ("b: algo @maria @luis", S3),
    "unknown_stake": ("n: algo +nadie", S3),
    "ambiguous_stake": ("n: algo +ma", S3),
    "resolve_with_stake": ("r: listo +laura", E6),
    "empty_no_target": ("", None),
    "resolve_none_multi": ("r: listo", None),
    "resolve_no_roadblock_e3": ("r: listo", ("entry", "p-portal", "e3")),
    "resolve_no_roadblock_e5": ("r: listo", ("entry", "p-portal", "e5")),
}
OK_KEYS = {"roadblock_owner_mail", "roadblock_no_owner_default", "note", "note_no_email_stakeholder",
           "task_with_due", "task_no_due", "followup_next", "followup_no_next", "followup_followed",
           "resolve_stays_blocked", "resolve_blank_stays_blocked", "resolve_with_stake"}
for name, (line, sel) in ECHO.items():
    echo = strip.echo_entry(B, sel, line, TODAY)
    check(f"echo.{name}", (echo.text, echo.ok, echo.plan is None),
          (ex("echo", name), name in OK_KEYS, name not in OK_KEYS))
check("echo.b: alone", strip.echo_entry(B, S3, "b:", TODAY).text, ex("messages", "cue"))
B1 = fx.make_board(tmp / "one.json", two=False, save=False)
for name, line in (("resolve_no_roadblock_none_single", "r: listo"), ("empty_single_cue", "")):
    echo = strip.echo_entry(B1, None, line, TODAY)
    check(f"echo.{name}", (echo.text, echo.ok), (ex("echo", name), False))
HB = fx.make_board(tmp / "h.json", settings={"calendar": {"weekend": [5, 6], "countries": [],
                                                           "add": ["2026-12-21"]}}, save=False)
check("TC-6360 echo.roadblock_default_with_holiday",
      strip.echo_entry(HB, S3, "b: ambiente de QA caído", TODAY).text,
      ex("echo", "roadblock_default_with_holiday"))
check("TC-6360 holiday plan next", strip.echo_entry(HB, S3, "b: ambiente de QA caído", TODAY).plan.next,
      ex("default_follow", "with_holiday_monday"))
LB = fx.make_board(tmp / "l.json", entries=[x for x in fx.ENTRIES if x["id"] in ("e6", "f4")], save=False)
check("TC-6362 echo.resolve_back_on_track", strip.echo_entry(LB, E6, "r:", TODAY).text,
      ex("echo", "resolve_back_on_track"))
FB = fx.make_board(tmp / "f.json", entries=[ent(f"x{i}") for i in range(1000)], save=False)
fe = strip.echo_entry(FB, S3, "n: algo", TODAY)
check("TC-6378 commit_hostile.at_max_echo", {"text": fe.text, "ok": fe.ok}, ex("commit_hostile", "at_max_echo"))
NB = fx.make_board(tmp / "n.json", entries=[ent(f"x{i}") for i in range(999)], save=False)
check("TC-6378 999 accepted", strip.echo_entry(NB, S3, "n: algo", TODAY).ok, True)
# ghost
for key, line, sel in (("followup_echo", "n: revisado con luis next mon", E6),
                       ("resolve_echo", "r: listo", E6),
                       ("roadblock_refused", "b: otro bloqueo", E6),
                       ("note_on_task_entry_refused", "n: algo", ("entry", "p-portal", "e7"))):
    check(f"TC-6379 ghost.{key}", strip.echo_entry(GB, sel, line, TODAY).text, ex("ghost", key))
gf = strip.echo_entry(GB, E6, "n: revisado con luis next mon", TODAY).plan
check("TC-6379 ghost.followup_plan", (gf.stage, gf.parent),
      (ex("ghost", "followup_plan_stage"), ex("ghost", "followup_plan_parent")))
gr = strip.echo_entry(GB, E6, "r: listo", TODAY).plan
check("TC-6379 ghost.resolve_plan", (gr.stage, gr.parent),
      (ex("ghost", "resolve_plan_stage"), ex("ghost", "resolve_plan_parent")))

# plans
PLANS = {"roadblock_owner": ("b: el proveedor no entrega los certificados @maria next mon +jlo", S3),
         "roadblock_no_owner": ("b: ambiente de QA caído", S3),
         "note_s2": ("n: diseño entregado a desarrollo", ("entry", "p-portal", "e5")),
         "followup": ("n: llamada al proveedor next fri", E4),
         "followup_no_next": ("n: sin fecha", E4),
         "resolved": ("r: servidor de QA reinstalado", E6),
         "resolved_blank": ("r:", E6),
         "task": ("t: probar pagos en sandbox fri +jlopez", S3)}
for name, (line, sel) in PLANS.items():
    plan = dataclasses.asdict(strip.echo_entry(B, sel, line, TODAY).plan)
    want = dict(ex("plans", name))
    if "due" not in want:
        check(f"plans.{name} (no due)", plan.pop("due"), None)
    check(f"plans.{name}", plan, want)

# echo cut (TC-6350)
long_echo = strip.echo_entry(B, S3, "b: el proveedor no entrega los certificados de la API de pagos "
                             "ni la documentación técnica del servicio @maria next mon +jlopez",
                             TODAY).text
check("TC-6350 echo_cut.full_len", len(long_echo), ex("echo_cut", "full_len"))
for w in (194, 80):
    cut = strip._cut(long_echo, w)
    check(f"TC-6350 echo_cut.cut_{w}", cut, ex("echo_cut", f"cut_{w}"))
    check(f"TC-6350 echo_cut.cut_{w}_len", views.vis(cut), ex("echo_cut", f"cut_{w}_len"))

# outcomes (TC-6373)
OUT = {"roadblock_owner": "roadblock_owner", "roadblock_no_owner": "roadblock_no_owner",
       "note": "note_s2", "followup_next": "followup", "followup_no_next": "followup_no_next",
       "resolved": "resolved", "task": "task"}
for name, pname in OUT.items():
    line, sel = PLANS[pname]
    plan = strip.echo_entry(B, sel, line, TODAY).plan
    check(f"TC-6373 outcomes.{name}", strip.entry_outcome(B, plan), ex("outcomes", name))

# hint (TC-6350) and placeholder/cue constants
check("hint.pairs", [list(p) for p in strip.ENTRY_HINT_PAIRS], ex("hint", "pairs"))
for w in (194, 118, 80):
    check(f"TC-6350 hint.plain_{w}", keymap.key_line(strip.ENTRY_HINT_PAIRS, w).plain, ex("hint", f"plain_{w}"))
check("placeholder", strip.ENTRY_PLACEHOLDER, ex("placeholder"))
check("cue", strip.ENTRY_CUE, ex("cue"))
check("messages", entries.MESSAGES, ex("messages"))
check("constants", {"strip_max_chars": strip.STRIP_MAX_CHARS, "entries_max": entries.ENTRIES_MAX,
                    "entry_field_max": entries.ENTRY_FIELD_MAX,
                    "stakeholders_max": entries.STAKEHOLDERS_MAX,
                    "default_follow_wd": entries.DEFAULT_FOLLOW_WD,
                    "entry_keys": list(entries.ENTRY_KEYS), "entry_kinds": list(entries.ENTRY_KINDS)},
      ex("constants"))

# KEYMAP (TC-6348)
rows = [k for k in keymap.KEYMAP if k.keys == "E"]
check("TC-6348 one E row", len(rows), 1)
row = rows[0]
check("TC-6348 key_row", {"keys": row.keys, "show": row.show, "action": row.action, "label": row.label,
                          "universal": row.universal, "priority": row.priority, "views": row.views,
                          "primary": row.primary, "group": row.group, "bar": row.bar}, ex("key_row"))
acts = [k.action for k in keymap.KEYMAP]
check("TC-6348 after add_task", acts.index("entry_strip"), acts.index("add_task") + 1)
check("TC-6348 key_token in primary bar", ex("key_token") in keymap.key_bar_plain(400, "gantt", "primary"), True)

print(f"\n{sum(ok for _, ok in RESULTS)}/{len(RESULTS)} held")
