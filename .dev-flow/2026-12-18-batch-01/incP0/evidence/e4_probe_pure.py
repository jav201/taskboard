"""E4 implementer probe (incP0): the pure nodes against examples.json. Prints
`held`/`DID NOT HOLD` per group with the first mismatch."""
import importlib.util, json, sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("ce", HERE.parent / "examples" / "compute_examples.py")
ce = importlib.util.module_from_spec(spec); spec.loader.exec_module(ce)
EX = json.loads((HERE.parent / "examples" / "examples.json").read_text(encoding="utf-8"))
from taskboard import tray, ribbon, views

W = ("196", "194", "120", "118", "80")
CLOCK_C = EX["clock"]["cells_with_padding"]
bad = []
n = 0
def chk(name, got, want):
    global n
    n += 1
    if got != want:
        bad.append((name, got, want))

# toast_room
for w, v in EX["toast_room"].items():
    chk(f"toast_room.{w}", tray.toast_room(int(w), CLOCK_C), v)
for w, v in EX["toast_room_longest_cities"].items():
    chk(f"toast_room_long.{w}", tray.toast_room(int(w), EX["clock"]["longest_cells_with_padding"]), v)

# toast rows
for k, t in EX["toasts"].items():
    for w in W:
        room = tray.toast_room(int(w), CLOCK_C)
        row = tray.toast_row(t["severity"], tray.source_of(t["source"]), tray.kept_text(t["message"], t["markup"]), room, True)
        chk(f"toasts.{k}.rows.{w}", row.plain, t["rows"][w])
        row = tray.toast_row(t["severity"], tray.source_of(t["source"]), tray.kept_text(t["message"], t["markup"]), room, False)
        chk(f"toasts.{k}.rows_off_main.{w}", row.plain, t["rows_off_main"][w])
for k, t in EX["hostile"].items():
    if "toast" in t:
        for w in W:
            room = tray.toast_room(int(w), CLOCK_C)
            chk(f"hostile.{k}.kept", tray.kept_text(t["message"], t["markup"]), t["kept_text"])
            row = tray.toast_row("warning", "Links", tray.kept_text(t["message"], t["markup"]), room, True)
            chk(f"hostile.{k}.toast.{w}", row.plain, t["toast"][w])
for r, t in EX["hostile"]["wide_cut_by_room"].items():
    row = tray.toast_row("warning", "", "日本語のタスク 🚀 emoji ✓ done" if False else ce.__dict__.get("WIDE", "日本語"), int(r), True) if False else None
for k, v in EX["toast_tiny"].items():
    row = tray.toast_row("warning", "Links", "x" * 50, int(k) - 17, True) if False else None
for k, t in EX["start_toast"].items():
    for w in W:
        room = tray.toast_room(int(w), CLOCK_C)
        chk(f"start.{k}.rows.{w}", tray.start_toast_row(int(k), room, True).plain, t["rows"][w])
        chk(f"start.{k}.off.{w}", tray.start_toast_row(int(k), room, False).plain, t["rows_off_main"][w])

# counter
for w in W:
    cw = EX["counter"][w]["content_width"]
    for form, want in EX["counter"][w]["forms"].items():
        # form names: n<N>_m<M>[_rows|_empty]
        parts = form.split("_")
        nn, mm = int(parts[0][1:]), int(parts[1][1:])
        y = nn > 0 or mm > 0 or form.endswith("rows")
        if form.endswith("empty"): y = False
        chk(f"counter.{w}.{form}", ribbon.format_counter(nn, mm, y, cw).plain, want)
for w in W:
    s = EX["status_line"][w]
    chk(f"outcome_room.{w}", ribbon.outcome_room(int(w) - 2, views.vis(s["counter"]) if False else s["counter_span"]["width"] - 2), s["outcome_room"])

# panel
notices = []
for d in ce.NEWEST_FIRST:
    h, m = d["at"].split(":")
    tg = d["target"]
    tgt = tray.Target(tg["board"], tg["project"], tg["kind"], tg["id"]) if tg else None
    notices.append(tray.Notice(datetime(2026, 12, 18, int(h), int(m)), d["severity"], d["source"], d["text"], d["board"], tgt, d["undo"], d["seen"]))
live = tray.LiveGroups(
    tuple(tray.LiveRow(r["board"], r["path"], r["project_id"], r["project"], r["entry_id"], r["text"], r["owner"], r["stage"], r["last_note"], r["next"], r["silent_days"]) for r in ce.LIVE["silent"]),
    tuple(tray.LiveRow(r["board"], r["path"], r["project_id"], r["project"], r["entry_id"], r["text"], r["owner"], r["stage"], r["last_note"], r["next"], r["silent_days"]) for r in ce.LIVE["due_today"]),
    tuple(tray.BadBoard(b["board"], b["state"]) for b in ce.LIVE["bad"]))
undo = notices[ce.UNDO_ROW]
for size, p in EX["panel"].items():
    w = p["content_width"]
    h = int(size.split("x")[1]) - 3
    for cur, key, vkey in ((0, "lines_cursor_0", "visible_cursor_0"), (p["report_row"], "lines_cursor_report", "visible_cursor_report"), (p["last_row"], None, "visible_cursor_last")):
        lines, rows = tray.panel_lines(live, notices, cur, w, ce.TODAY, undo)
        if key: chk(f"panel.{size}.{key}", [str(x) for x in lines], p[key])
        win = tray.panel_window(rows, cur, h)
        chk(f"panel.{size}.{vkey}", [str(lines[i]) for i in win], p[vkey])
lines, _ = tray.panel_lines(tray.LiveGroups(), [], 0, 53, ce.TODAY, None)
chk("panel_empty", [str(x) for x in lines], EX["panel_empty"]["53"])

print(f"{n} checks, {len(bad)} did not hold")
for b in bad[:12]:
    print("NOT HELD", b[0]); print("  got ", repr(b[1])[:400]); print("  want", repr(b[2])[:400])

bad.clear()
wide = EX["hostile"]["wide"]["kept_text"]
for r, t in EX["hostile"]["wide_cut_by_room"].items():
    row = tray.toast_row("warning", "", wide, int(r), True)
    chk(f"wide_cut.{r}", row.plain, t["row"]); chk(f"wide_cells.{r}", row.cell_len, t["cells"])
for k, v in EX["toast_tiny"].items():
    t = EX["toasts"]["links_warning"]
    room = tray.toast_room(int(k), CLOCK_C)
    row = tray.toast_row("warning", "Links", "x" * 60, room, True)
    chk(f"tiny.{k}", row.plain, v)
print("wide/tiny:", len(bad), "did not hold")
for b in bad[:6]: print(b)
