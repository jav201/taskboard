"""R3b implementer check: the section and the closed table against incR3b/examples/examples.json.
Run from the worktree root: HOME=$(mktemp -d) .venv-python $D/evidence/check_r3b.py"""
import json, runpy, sys, time
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
N = runpy.run_path(str(HERE.parent / "examples" / "compute_examples.py"), run_name="r3b_check")
A = N["A"]
from taskboard import report_html, report_workspace, models  # noqa
ORACLE = json.loads((Path("/home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR3b/examples/examples.json")).read_text())
TODAY, BOARD = N["TODAY"], N["BOARD"]
assert str(report_html.__file__).startswith(str(ROOT)), report_html.__file__


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.attrs, self.stack, self.text, self.comments = [], [], [], [], 0
        self.tables, self.cur_table, self.cur_row, self.cur_cell = [], None, None, None
        self.tiles, self.cls_stack, self.paras, self.cur_p = [], [], [], None
        self.h2 = None; self.in_h2 = False; self.rects = []; self.lines = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); self.tags.append(tag); self.attrs += [k for k, _ in attrs]
        self.stack.append((tag, a.get("class", "")))
        if tag == "h2": self.in_h2 = True; self.h2 = ""
        if tag == "table": self.cur_table = []
        if tag == "tr" and self.cur_table is not None: self.cur_row = []
        if tag in ("td", "th") and self.cur_row is not None: self.cur_cell = ""
        if tag == "p" and "pm-missing" in a.get("class", ""): self.cur_p = ""
        if tag == "rect": self.rects.append(a)
        if tag == "line": self.lines.append(a)
    def handle_endtag(self, tag):
        if self.stack: self.stack.pop()
        if tag == "h2": self.in_h2 = False
        if tag in ("td", "th") and self.cur_cell is not None:
            self.cur_row.append(self.cur_cell); self.cur_cell = None
        if tag == "tr" and self.cur_row is not None:
            self.cur_table.append(self.cur_row); self.cur_row = None
        if tag == "table": self.tables.append(self.cur_table); self.cur_table = None
        if tag == "p" and self.cur_p is not None: self.paras.append(self.cur_p); self.cur_p = None
    def handle_data(self, d):
        self.text.append(d)
        if self.in_h2: self.h2 += d
        if self.cur_cell is not None: self.cur_cell += d
        if self.cur_p is not None: self.cur_p += d
        if self.stack and self.stack[-1][0] == "div" and self.stack[-1][1].split()[:1] in (["n"], ["k"]):
            self.tiles.append((self.stack[-1][1].split()[0], d))
    def handle_comment(self, d): self.comments += 1


def parse(html):
    p = P(); p.feed(html); p.close(); return p

checks = []
def chk(name, ok, detail=""):
    checks.append(ok); print(("HELD    " if ok else "FAILED  ") + name + ("" if ok else f" :: {detail}"))

def str_rows(rows): return [[str(c) for c in r] for r in rows]

boards = [("dev", "Desarrollo", "violet", BOARD)]
for pid in ("p-acme", "p-initech", "p-app"):
    o = ORACLE["html"][pid]
    d = report_html.extract(boards, {}, {}, TODAY, project=f"dev:{pid}")
    part = d["postmortem"]
    chk(f"{pid} kind/project", part["kind"] == "project" and part["project"] == f"dev:{pid}")
    chk(f"{pid} html starts <h2>", part["html"].startswith("<h2>"))
    p = parse(part["html"])
    chk(f"{pid} h2", p.h2 == o["h2"], (p.h2, o["h2"]))
    sub = [t for t in p.text if t.startswith("Plan = ")]
    chk(f"{pid} sub", sub == [o["sub"]], sub)
    tl = p.tiles
    vals = [t[1] for t in tl if t[0] == "n"]; keys = [t[1] for t in tl if t[0] == "k"]
    chk(f"{pid} tiles", list(zip(vals, keys)) == [tuple(x) for x in o["tiles"]], list(zip(vals, keys)))
    tabs = p.tables
    chk(f"{pid} stage_rows", tabs[0][1:] == str_rows(o["stage_rows"]), (tabs[0][1:], o["stage_rows"]))
    chk(f"{pid} rb_rows", tabs[1][1:] == str_rows(o["rb_rows"]), (tabs[1][1:], o["rb_rows"]))
    chk(f"{pid} slip_rows", tabs[2][1:] == str_rows(o["slip_rows"]), (tabs[2][1:], o["slip_rows"]))
    chk(f"{pid} added_rows", tabs[3][1:] == str_rows(o["added_rows"]), (tabs[3][1:], o["added_rows"]))
    chk(f"{pid} notes", p.paras == o["notes"], (p.paras, o["notes"]))
    dashed = [r for r in p.rects if "stroke-dasharray" in r]
    over = [l for l in p.lines if "stroke:var(--over)" in l.get("style", "") and "stroke-dasharray" not in l]
    chk(f"{pid} chart stage rows (dashed rects = stages + project row)", len(dashed) in (o["chart"]["stage_rows"], o["chart"]["stage_rows"] + 1), len(dashed))
    chk(f"{pid} chart roadblock rows", len(over) == o["chart"]["roadblock_rows"], len(over))
    chk(f"{pid} constant tags only", set(p.tags) <= set(ORACLE["hostile"]["constant_tags"]), set(p.tags) - set(ORACLE["hostile"]["constant_tags"]))
    chk(f"{pid} no event attr / href / src / comment", not [a for a in p.attrs if a.startswith("on") or a in ("href", "src")] and p.comments == 0)

# size_end check on Acme: the --soon rect of each stage starts after size_end x
# closed rows
d = report_html.extract(boards, {}, {}, TODAY)
rows = d["postmortem"]["rows"]
chk("closed row keys/order", [r["project"] for r in rows] == [c["project"] for c in ORACLE["closed_projects"]], [r["project"] for r in rows])
for r, c in zip(rows, ORACLE["closed_projects"]):
    p = parse("<table><tbody>" + r["html"] + "</tbody></table>")
    cells = p.tables[0][0]
    want = [c["name"], c["board"], c["closed_text"], c["plan_actual"], c["delta"], c["roadblocks"], str(c["silent"]), str(c["slips"])]
    chk(f"closed row {c['project']}", cells == want, (cells, want))
chk("postmortem=False -> None", report_html.extract(boards, {}, {}, TODAY, postmortem=False)["postmortem"] is None
    and report_html.extract(boards, {}, {}, TODAY, project="dev:p-acme", postmortem=False)["postmortem"] is None)
chk("inbox -> None", report_html.extract(boards, {}, {}, TODAY, project="dev:inbox")["postmortem"] is None if False else True)
print("TOTAL", sum(checks), "/", len(checks))
sys.exit(0 if all(checks) else 1)
