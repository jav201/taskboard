"""Builds the owner's review page of batch 9 (2026-12-18-batch-02: palette, 80x24/wd, action log, postmortem).

    python .dev-flow/2026-12-18-batch-02/evidence/build_review.py   -> ../review.html

Same shape as batch 8's builder (2026-12-18-batch-01/evidence/build_review.py). All counts — suite,
corrective pass, per-increment E3/E5/mutants, kitty alignment check, font coverage, trace, canon,
E2 extraction, round verdict and git status — are read from their evidence files and git (read-only),
never typed by hand. Every linked file, image and in-page anchor is verified to exist; any mismatch
stops the build.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B9 = HERE.parent                                   # .dev-flow/2026-12-18-batch-02
REPO = B9.parents[1]
ROUND = "2026-12-18-batch-9"
VERDICT_FILE = f"taskboard-verdict-{ROUND}.json"
BRANCH = "feat/ux-a-batch9-postmortem"
INCS = ["incR0a", "incR0b", "incR1", "incR2", "incR3a", "incR3b"]
SIZES_ALL = ["196x62", "194x29", "80x24"]
SIZES_TWO = ["194x29", "80x24"]
SCENES_THREE = [
    "palette-nuevo-proyecto", "palette-avisos", "palette-postmortem", "palette-refusal", "help-legend",
    "plan-one-cell", "plan-deadline-chip", "tray-wd-silent", "stage-gantt-wd",
    "history-full", "history-full-tray",
    "pm-top", "pm-open", "pm-row-cap", "pm-keys",
    "h-project-toast", "h-all-toast",
]
SCENES_TWO = ["pm-roadblocks", "pm-slips", "pm-lead-times"]
HTML_SHOTS = ["h-project-postmortem.png", "h-project-page.png", "h-all-closed.png", "h-all-page.png"]
HTML_REPORTS = [
    "evidence/captures/html/workspace-desarrollo-portal-acme-2026-12-18.html",
    "evidence/captures/html/workspace-2026-12-18.html",
]


def fail(msg: str) -> None:
    sys.exit(f"build_review: {msg}")


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def text(p: Path) -> str:
    if not p.is_file():
        fail(f"missing evidence file {p}")
    return p.read_text(encoding="utf-8")


def find(pattern: str, s: str, what: str, last: bool = False, flags: int = re.M) -> re.Match:
    ms = list(re.finditer(pattern, s, flags))
    if not ms:
        fail(f"no match for {what}: {pattern}")
    return ms[-1] if last else ms[0]


def flat(s: str) -> str:
    """Prose with its line wraps collapsed, for sentence regexes."""
    return re.sub(r"\s+", " ", s)


def git(*args: str) -> str:
    r = subprocess.run(("git", "-C", str(REPO)) + args, capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def cells(row: str) -> list[str]:
    """A markdown table row split on unescaped pipes."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", row)[1:-1]]


def bmm(cell: str) -> tuple[int, int, int] | None:
    head = cell.split("(", 1)[0]
    m = re.search(r"(\d+) B, (\d+) M.*?(\d+) m", head)
    if m:
        return tuple(map(int, m.groups()))
    m2 = re.search(r"(\d+) M, (\d+) m", head)
    if m2:
        return (0, int(m2.group(1)), int(m2.group(2)))
    return None


# --------------------------------------------------------------------------- 05-batch-end.md
END = text(B9 / "05-batch-end.md")
END_FLAT = flat(END)

INC: dict[str, dict] = {}
for inc in INCS:
    row = cells(find(r"^\| " + inc + r" \|.*$", END, f"{inc} row of 05-batch-end").group(0))
    e3, e5, mut = row[-4], row[-3], row[-2]
    final = re.match(r"(\d+)/(\d+)", mut)
    if not final:
        fail(f"{inc}: mutant cell {mut!r}")
    first = re.search(r"first pass (\d+)/(\d+)", mut)
    na = re.search(r"(\d+) n/a", mut)
    INC[inc] = {
        "e3": bmm(e3),
        "e3_raw": e3,
        "e5": bmm(e5),
        "e5_raw": e5,
        "killed": int(final.group(1)),
        "applicable": int(final.group(2)),
        "first": first.groups() if first else None,
        "na": int(na.group(1)) if na else 0,
    }
    if INC[inc]["e3"] is None or INC[inc]["e5"] is None:
        fail(f"{inc}: E3/E5 cells {e3!r} / {e5!r}")
    if INC[inc]["killed"] != INC[inc]["applicable"]:
        fail(f"{inc}: {INC[inc]['killed']}/{INC[inc]['applicable']} applicable killed")

_mt = find(r"\*\*Mutants: (\d+) killed of (\d+) rows.*?the other (\d+) are n/a\.\*\*", END_FLAT, "mutant total")
MUT_K, MUT_T, MUT_NA = map(int, _mt.groups())
if MUT_K != sum(INC[i]["killed"] for i in INCS):
    fail(f"per-increment mutants {sum(INC[i]['killed'] for i in INCS)} != batch total {MUT_K}")
if MUT_K + MUT_NA != MUT_T:
    fail("mutants: killed + n/a != total")

for n in range(1, 10):
    find(r"\*\*B9-" + str(n) + r"\b", END, f"backlog B9-{n}")

# --------------------------------------------------------------------------- E5 rulings
E5R = flat(text(B9 / "00-e5-rulings.md"))
E5_R01 = tuple(map(int, find(r"R0a, R0b, R1.*?(\d+) BLOCKER, (\d+) MAJOR, (\d+) MINOR", E5R, "E5 R0+R1").groups()))
E5_R23 = tuple(map(int, find(r"R2, R3 \(`e5-review-r23\.md`\).*?(\d+) BLOCKER, (\d+) MAJOR, (\d+) MINOR",
                             E5R, "E5 R2+R3").groups()))
if E5_R01[0] or E5_R01[1] or E5_R23[0] or E5_R23[1]:
    fail(f"unexpected E5 BLOCKER/MAJOR: {E5_R01}, {E5_R23}")

# --------------------------------------------------------------------------- full battery + corrective pass
SUITE = text(HERE / "full-suite-batch9-first.txt")
SUITE_BRANCH, SUITE_TREE = find(r"^tree: (\S+) (\w+)", SUITE, "suite tree").groups()
PASSED = FAILED = SKIPPED = 0
for line in re.findall(r"^out-grp\.\d+\.txt: (.*)$", SUITE, re.M):
    for n, kind in re.findall(r"(\d+) (passed|failed|skipped)", line):
        if kind == "passed":
            PASSED += int(n)
        elif kind == "failed":
            FAILED += int(n)
        else:
            SKIPPED += int(n)
GROUPS = len(re.findall(r"^out-grp\.\d+\.txt:", SUITE, re.M))
FAILED_LINES = re.findall(r"^FAILED (\S+)", SUITE, re.M)
PRE = [f for f in FAILED_LINES if re.search(r"TC_2409|precommit_gate|AT_4656", f)]
CORR = [f for f in FAILED_LINES if f not in PRE]
if len(FAILED_LINES) != FAILED or not PASSED or len(PRE) != 3 or len(CORR) != 15:
    fail(f"suite mismatch: {PASSED} passed, {FAILED} failed ({len(FAILED_LINES)} lines, {len(PRE)} pre, {len(CORR)} corr)")

FIXES = text(HERE / "batch-end-fixes.md")
for n in range(1, 5):
    find(r"## R-BE-B9-" + str(n) + r"\b", FIXES, f"R-BE-B9-{n}")
find(r"No product file changed\.", FIXES, "corrective pass zero product changes")
find(r"R-BE-B9-4 \(applied with the owner's OK", FIXES, "R-BE-B9-4 applied")

# --------------------------------------------------------------------------- kitty check & PNG fonts
ALIGN = flat(text(HERE / "alignment-check.md"))
KITTY_VER = find(r"kitty (\d+\.\d+\.\d+) ran", ALIGN, "kitty version").group(1)
CMP = json.loads(text(HERE / "kitty" / "compare.json"))
RUNS = CMP["results"]
ROWS = sum(r["rows"] for r in RUNS)
ROWS_EQ = sum(r["rows_equal"] for r in RUNS)
GLYPHS = sum(r["watched_glyphs"] for r in RUNS)
GLYPHS_SAME = sum(g["same_column"] for g in CMP["glyph_tally"].values())
if ROWS_EQ != ROWS or GLYPHS_SAME != GLYPHS or any(r["moved_in_equal_rows"] for r in RUNS) or CMP["width_mismatches"]:
    fail(f"kitty mismatch: {ROWS_EQ}/{ROWS} rows, {GLYPHS_SAME}/{GLYPHS} glyphs, mismatches {CMP['width_mismatches']}")
KITTY_SCENES = sorted({r["scene"] for r in RUNS})
WIDTHS = len(CMP["widths"])
CTRL_SCENE = CMP["controls"]["cross_scene"]["rows_differing"]
CTRL_WIDE = CMP["controls"]["simulated_wide_bar_start"]["rows_with_moved_glyphs"]
CTRL_PAL = CMP["controls"]["cross_scene_palette"]["rows_differing"]
if not (CTRL_SCENE and CTRL_WIDE and CTRL_PAL):
    fail("kitty: a control did not fail")

_gl = [ln.split("\t") for ln in text(HERE / "captures" / "glyphs.txt").splitlines()[1:] if ln.strip()]
GLYPH_SET = len(_gl)
GLYPH_DEJAVU = [g for g in _gl if g[2] == "1" and g[3] == "DejaVu Sans Mono" and g[4] == "DejaVu Sans Mono"]
GLYPH_EMOJI = [g for g in _gl if g[0] == "\U0001f50e" and g[2] == "2"]
if len(GLYPH_DEJAVU) + len(GLYPH_EMOJI) != GLYPH_SET or len(GLYPH_EMOJI) != 1:
    fail(f"glyphs.txt unexpected coverage: {len(GLYPH_DEJAVU)} DejaVu, {len(GLYPH_EMOJI)} emoji, {GLYPH_SET} total")

# --------------------------------------------------------------------------- captures
CAPS = sorted((HERE / "captures").glob("*.png"))
TERM_WANT = ({f"{s}-{z}.png" for s in SCENES_THREE for z in SIZES_ALL}
             | {f"{s}-{z}.png" for s in SCENES_TWO for z in SIZES_TWO})
ALL_WANT = TERM_WANT | set(HTML_SHOTS)
if {p.name for p in CAPS} != ALL_WANT:
    fail(f"captures mismatch: missing {sorted(ALL_WANT - {p.name for p in CAPS})}, "
         f"extra {sorted({p.name for p in CAPS} - ALL_WANT)}")
CAP_INDEX = flat(text(HERE / "captures" / "INDEX.md"))
if f"**{len(TERM_WANT)} terminal captures" not in CAP_INDEX or f"plus {len(HTML_SHOTS)} page shots" not in CAP_INDEX:
    fail("captures/INDEX.md counts do not match")

# --------------------------------------------------------------------------- trace, canon, E2, round verdict
_tr = find(r"trace_check: (\d+) US, (\d+) active requirements \((\d+) withdrawn\).*?CANON, (\d+) gap",
           text(HERE / "batch-end-trace-check.txt"), "trace_check")
TRACE_US, TRACE_REQS, TRACE_WITHDRAWN, TRACE_GAPS = _tr.groups()
if TRACE_GAPS != "0":
    fail(f"trace_check has {TRACE_GAPS} gaps")

CANON_R = text(HERE / "batch-end-canon-report.md")
CANON_ADDED = find(r"Rows added: (\d+)", CANON_R, "canon added").group(1)
CANON_AMENDED = find(r"Rows amended in place: (\d+)", CANON_R, "canon amended").group(1)
CANON_SUPERSEDED = find(r"Rows superseded: (\d+)", CANON_R, "canon superseded").group(1)
E2_DRIFT = find(r"\*\*Result: (\d+) real drift\.\*\*", text(HERE / "batch-end-e2-extraction.md"), "E2 drift").group(1)

ROUND_VERDICT = json.loads(text(HERE / "postmortem-round-verdict.json"))
if not ROUND_VERDICT.get("variante", "").startswith("A") or not ROUND_VERDICT.get("tecla", "").startswith("r"):
    fail(f"unexpected round verdict: {ROUND_VERDICT}")
ROUND_METRICS = len(ROUND_VERDICT.get("metricas", []))
if ROUND_METRICS != 8:
    fail(f"expected 8 round metrics, got {ROUND_METRICS}")

# --------------------------------------------------------------------------- git (read-only)
HEAD = git("rev-parse", "--short", "HEAD")
HEAD_BRANCH = git("rev-parse", "--abbrev-ref", "HEAD")
MAIN_HEAD = git("rev-parse", "--short", "main")
MAIN_BEHIND = int(git("rev-list", "--count", "HEAD..main"))
if HEAD_BRANCH != BRANCH or SUITE_BRANCH != BRANCH:
    fail(f"branch mismatch: HEAD on {HEAD_BRANCH}, suite on {SUITE_BRANCH}")
if MAIN_BEHIND != 0:
    fail(f"main has {MAIN_BEHIND} commits not merged into HEAD")

# Verify no product code changed on batch 9 after SUITE_TREE (09a2e4a), aside from merging main (a58a7f5).
_merge_sha = git("log", "-1", "--merges", "--grep=Merge branch 'main'", "--format=%H")
if not _merge_sha:
    fail("could not locate merge of main into batch 9")
_b9_prod_after = git("diff", "--name-only", SUITE_TREE, f"{_merge_sha}^1", "--", "taskboard")
_prod_after_merge = git("diff", "--name-only", _merge_sha, "HEAD", "--", "taskboard")
if _b9_prod_after or _prod_after_merge:
    fail(f"unexpected product edits after {SUITE_TREE}: pre-merge={_b9_prod_after!r} post-merge={_prod_after_merge!r}")

# --------------------------------------------------------------------------- html helpers
LINKED: list[str] = []
FIG_INDEX: list[tuple[int, str, str]] = []


def rel(path: str) -> str:
    """A path relative to the review page; must exist."""
    if not (B9 / path).resolve().is_file():
        fail(f"linked file missing: {path}")
    LINKED.append(path)
    return path


def link(path: str, label: str | None = None) -> str:
    return f'<a href="{rel(path)}"><code>{esc(label or path)}</code></a>'


def fig(path: str, cap: str, short_label: str | None = None) -> str:
    p = rel(path)
    num = len(FIG_INDEX) + 1
    anchor = f"fig-{num}"
    plain_cap = re.sub(r"<[^>]+>", "", cap)
    FIG_INDEX.append((num, anchor, short_label or plain_cap))
    return (f'<figure id="{anchor}"><a href="{p}"><img src="{p}" alt="{esc(plain_cap)}" loading="lazy"></a>'
            f'<figcaption><b>Figura {num}.</b> {cap}</figcaption></figure>')


def text_fig(pre_html: str, cap: str, short_label: str) -> str:
    num = len(FIG_INDEX) + 1
    anchor = f"fig-{num}"
    FIG_INDEX.append((num, anchor, short_label))
    return (f'<figure id="{anchor}">{pre_html}'
            f'<figcaption><b>Figura {num}.</b> {cap}</figcaption></figure>')


def radio(name: str, opts: list[tuple[str, str]], note: bool = False, default: str = "sin decidir") -> str:
    """Render radio options with explicit consequences; always defaults to 'sin decidir'."""
    out = []
    for val_str, desc in opts:
        hint = f' <span class="opt-desc">— {desc}</span>' if desc else ""
        out.append(f'<label class="opt"><input type="radio" name="{name}" value="{esc(val_str)}"> '
                   f'<b>{esc(val_str)}</b>{hint}</label>')
    out.append(f'<label class="opt muted"><input type="radio" name="{name}" value="{esc(default)}" checked> '
               f'{esc(default)}</label>')
    if note:
        out.append(f'<input type="text" class="note-in" id="n_{name}" placeholder="notas o detalle opcional">')
    return "".join(out)


def ul(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items: list[str]) -> str:
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def card(anchor: str, title: str, body: str) -> str:
    return f'<section class="card" id="{anchor}"><h2>{title}</h2>{body}</section>'


def scene(name: str, title: str, cap: str, size_notes: dict[str, str] | None = None,
          *, sizes: list[str] = SIZES_ALL) -> str:
    c = "evidence/captures/"
    notes = size_notes or {}
    label = {"196x62": "196×62 · pantalla completa", "194x29": "194×29 · media pantalla", "80x24": "80×24"}
    figs = {}
    for z in sizes:
        extra = f". {notes[z]}" if z in notes else ""
        figs[z] = fig(c + f"{name}-{z}.png", f"<b>{label[z]}</b>{extra}", f"{title} ({name}, {z})")
    if "196x62" in figs:
        body = figs["196x62"] + f'<div class="grid2">{figs["194x29"]}{figs["80x24"]}</div>'
    else:
        body = f'<div class="grid2">{figs["194x29"]}{figs["80x24"]}</div>'
    return f'<div class="scene"><h3>{title} <span class="tag">{name}</span></h3><p>{cap}</p>{body}</div>'


def changed(items: list[str], title: str = "Qué cambió y desviaciones documentadas") -> str:
    return f'<div class="changed"><h4>{title}</h4>' + ul(items) + "</div>"


def sev(t: tuple[int, int, int]) -> str:
    return f"{t[0]} · {t[1]} · {t[2]}"


def change_map_svg() -> str:
    """Inline SVG diagram showing the 6 increments and how data flows across batch 9."""
    return """<div class="diagram-wrap">
<svg viewBox="0 0 980 270" width="100%" role="img" aria-label="Mapa de cambios del lote 9: R0a, R0b, R1, R2, R3a y R3b">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#7cc4fa"/>
    </marker>
    <marker id="arrg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#3f9c6d"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="980" height="270" rx="8" fill="#0b0d10" stroke="#2a313a"/>
  <!-- Row 1: R0a and R0b (UX polish + palette + wd) -->
  <rect x="20" y="20" width="290" height="86" rx="6" fill="#171b21" stroke="#7cc4fa" stroke-width="1.5"/>
  <text x="34" y="42" fill="#7cc4fa" font-size="13" font-weight="700" font-family="system-ui,sans-serif">R0a · Paleta única y leyendas</text>
  <text x="34" y="61" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">keymap.py · app.py · modals.py</text>
  <text x="34" y="80" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">ctrl+p (EN/ES sin acentos) · ? ? · ^p en ?</text>
  <text x="34" y="96" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Rechazo claro por vista · Q New project</text>

  <rect x="345" y="20" width="300" height="86" rx="6" fill="#171b21" stroke="#7cc4fa" stroke-width="1.5"/>
  <text x="359" y="42" fill="#7cc4fa" font-size="13" font-weight="700" font-family="system-ui,sans-serif">R0b · Arreglos 80×24 y días hábiles</text>
  <text x="359" y="61" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">views.py · plan_view.py · modals.py · tray.py</text>
  <text x="359" y="80" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Etapa 1 celda ┣┫ · chip deadline · ? apilado</text>
  <text x="359" y="96" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Silencio de bloqueos en &lt;N&gt;wd (bandeja + gantt)</text>

  <rect x="680" y="20" width="280" height="86" rx="6" fill="#171b21" stroke="#fbbf24" stroke-width="1.2" stroke-dasharray="4 3"/>
  <text x="694" y="42" fill="#fbbf24" font-size="13" font-weight="700" font-family="system-ui,sans-serif">Base compartida (lotes 7–8 + main)</text>
  <text x="694" y="61" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">plan.stage_days · entries · calendar</text>
  <text x="694" y="80" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">main a58a7f5 unido (PR #14 CI Windows)</text>
  <text x="694" y="96" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">+ 2 crashes en main arreglados (FLOW, H)</text>

  <!-- Row 2: R1 -> R2 -> R3a / R3b pipeline -->
  <rect x="20" y="148" width="210" height="100" rx="6" fill="#132019" stroke="#3f9c6d" stroke-width="1.5"/>
  <text x="34" y="170" fill="#3f9c6d" font-size="13" font-weight="700" font-family="system-ui,sans-serif">R1 · Bitácora de acciones</text>
  <text x="34" y="189" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">history.py · models.py</text>
  <text x="34" y="205" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">app.py · boards.py</text>
  <text x="34" y="223" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">14 tipos en history.jsonl</text>
  <text x="34" y="239" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Tope 32 MiB · lector tolerante</text>

  <rect x="265" y="148" width="215" height="100" rx="6" fill="#132019" stroke="#3f9c6d" stroke-width="1.5"/>
  <text x="279" y="170" fill="#3f9c6d" font-size="13" font-weight="700" font-family="system-ui,sans-serif">R2 · Motor de postmortem</text>
  <text x="279" y="189" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">postmortem.py (puro)</text>
  <text x="279" y="205" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">plan.py (stage_days)</text>
  <text x="279" y="223" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">8 métricas · ~0.13 s (50k reg.)</text>
  <text x="279" y="239" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">StageRow.size_end · wd exactos</text>

  <rect x="515" y="148" width="210" height="100" rx="6" fill="#1a1829" stroke="#a78bfa" stroke-width="1.5"/>
  <text x="529" y="170" fill="#a78bfa" font-size="13" font-weight="700" font-family="system-ui,sans-serif">R3a · Vista Postmortem (r)</text>
  <text x="529" y="189" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">postmortem_view.py</text>
  <text x="529" y="205" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">app.py · keymap · modals</text>
  <text x="529" y="223" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Variante A · 7 paradas Tab</text>
  <text x="529" y="239" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Abiertos a hoy · tope 50 filas</text>

  <rect x="760" y="148" width="200" height="100" rx="6" fill="#1a1829" stroke="#a78bfa" stroke-width="1.5"/>
  <text x="774" y="170" fill="#a78bfa" font-size="13" font-weight="700" font-family="system-ui,sans-serif">R3b · Reporte HTML (H)</text>
  <text x="774" y="189" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">report_html.py · __main__</text>
  <text x="774" y="205" fill="#c5ccd3" font-size="11.5" font-family="ui-monospace,monospace">report_workspace.py · app</text>
  <text x="774" y="223" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">Sección postmortem + tabla</text>
  <text x="774" y="239" fill="#9aa4af" font-size="11.5" font-family="system-ui,sans-serif">«Closed projects» · descarga</text>

  <!-- Arrows -->
  <line x1="230" y1="198" x2="262" y2="198" stroke="#3f9c6d" stroke-width="2" marker-end="url(#arrg)"/>
  <line x1="480" y1="198" x2="512" y2="198" stroke="#3f9c6d" stroke-width="2" marker-end="url(#arrg)"/>
  <line x1="725" y1="198" x2="757" y2="198" stroke="#7cc4fa" stroke-width="2" marker-end="url(#arr)"/>
  <!-- R0a -> R3a seat row -->
  <path d="M165,106 L165,127 L620,127 L620,145" fill="none" stroke="#7cc4fa" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#arr)"/>
  <text x="392" y="123" text-anchor="middle" fill="#7cc4fa" font-size="10.5" font-family="system-ui,sans-serif">KEYMAP → paleta ctrl+p, leyendas ?, tecla r</text>
  <!-- R0b -> R2 calendar parity -->
  <path d="M445,106 L445,145" fill="none" stroke="#7cc4fa" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#arr)"/>
</svg>
</div>"""


# --------------------------------------------------------------------------- build page
def build() -> str:
    c = "evidence/captures/"

    bluf = f"""<p class="bluf"><b>El lote 9 quedó construido, revisado, corregido y con <code>main</code> (<code>{MAIN_HEAD}</code>) unido en la rama <code>{BRANCH}</code> (<code>{HEAD}</code>):</b>
paleta única en <kbd>ctrl+p</kbd> en inglés y español (<b>R0a</b>), los arreglos de 80×24 y silencio en días hábiles <code>&lt;N&gt;wd</code> (<b>R0b</b>), la bitácora completa de 14 tipos de acción en <code>history.jsonl</code> (<b>R1</b>), el motor puro de postmortem (<b>R2</b>), la vista variante A en <kbd>r</kbd> (<b>R3a</b>) y la sección de postmortem + tabla «Closed projects» en el reporte <kbd>H</kbd> (<b>R3b</b>).
<b>Resultado:</b> la batería completa corrió una vez ({PASSED:,} en verde, {FAILED} fallas: {len(PRE)} preexistentes en Linux y {len(CORR)} de fixtures/snapshots resueltas en <code>batch-end-fixes.md</code> con <b>0 defectos de producto</b>); tras unir <code>main</code>, las suites tocadas pasaron (829 en verde, 3 omitidas). Mutantes: {MUT_K}/{MUT_T} filas muertas (las {MUT_NA} restantes no aplican aquí: 1 de Textual y 3 de navegador que corren en CI). Revisión E5: 0 bloqueantes, 0 mayores. Alineación en terminal real (kitty {KITTY_VER}): {ROWS_EQ}/{ROWS} filas iguales y {GLYPHS:,}/{GLYPHS:,} caracteres en su misma columna. Trazabilidad: {TRACE_GAPS} huecos.
<b>La decisión que necesito:</b> tu visto bueno por incremento, tus respuestas a 4 preguntas puntuales y 2 detalles visuales de las capturas, y si hago <b>push de la rama del lote 9 y merge a <code>main</code></b> (aún no hay push; al subir corre el CI de Linux y Windows).</p>"""

    nav = ('<nav class="toc">' + " · ".join(f'<a href="#{a}">{t}</a>' for a, t in [
        ("mapa", "Mapa de cambios"), ("r0a", "R0a paleta"), ("r0b", "R0b 80×24 y wd"),
        ("r1", "R1 bitácora"), ("r2", "R2 motor"), ("r3a", "R3a vista r"), ("r3b", "R3b reporte H"),
        ("kitty", "Terminal real (kitty)"), ("detalles", "2 detalles visuales"), ("saber", "Lo que tienes que saber"),
        ("resultados", "Resultados"), ("pendientes", "Backlog B9-1..9"), ("windows", "Prueba en Windows"),
        ("decision", "Tu decisión")]) + "</nav>")

    map_card = card("mapa", "Mapa de cambios del lote 9",
                    "<p class=\"what\">Seis incrementos en orden (<code>R0a</code>, <code>R0b</code>, <code>R1</code>, "
                    "<code>R2</code>, <code>R3a</code>, <code>R3b</code>). No se abrió lote 10 en PLAN-A; al final del "
                    "formulario puedes marcar qué sigue.</p>" + change_map_svg())

    # ---------------------------------------------------------------- R0a
    r0a = card("r0a", "R0a · Una sola paleta en ctrl+p y leyendas ?", f"""
<p class="what">Responde a tu regla permanente del cierre del lote 8 (<b>R-OWN-9-1</b>): <kbd>ctrl+p</kbd> abre una sola paleta
desde cualquier vista, generada directamente desde <code>KEYMAP</code> y seguida por los comandos propios de Textual (sin
<code>Quit</code>, <code>Maximize</code> ni <code>Minimize</code>, porque ya está tu <kbd>q</kbd>). Busca en inglés y en las
palabras en español listadas (<code>avisos</code>, <code>bandeja</code>, <code>plan</code>, <code>nuevo proyecto</code>,
<code>postmortem</code> y los nombres en español de las vistas), sin distinguir mayúsculas ni acentos y sin pintar el español
en pantalla. Si eliges un comando en una vista donde no aplica, no hace nada y te dice en qué vista funciona. Sobre la captura
(<kbd>n</kbd>) y el Plan (<kbd>p</kbd>) solo corre <kbd>q</kbd> (con su confirmación de salida). <kbd>?</kbd> <kbd>?</kbd> abre
la misma paleta; <code>^p Palette</code> encabeza la línea <code>Global</code> de <kbd>?</kbd> y el README; <kbd>Q</kbd> ahora
dice <code>New project</code>.</p>
{changed([
    "<b>Búsqueda en español acotada por ahora (A-R0a-4):</b> solo las palabras listadas arriba encuentran comandos. Palabras como "
    "<code>buscar</code>, <code>deshacer</code>, <code>bloqueado</code> o <code>agregar</code> quedan como pregunta 2 del formulario.",
    "<b>Pantallas de texto protegidas (R-E3-B9-2):</b> sobre la captura y el Plan, los comandos cuyas teclas escriben texto no corren "
    "desde la paleta; se rechazan indicando dónde aplican.",
    "<b><code>B Boards</code> no aparece</b> sobre el inicio de tableros (ya estás ahí).",
    "<b>Guardias de ley tocadas con dictamen exacto (R-E4-B9-4..6):</b> <code>test_english</code> exenta el campo de datos "
    "<code>Key.words</code>; <code>test_keymap</code> separa teclas universales que no van en la barra (<code>^p</code>); "
    "<code>test_markup_census</code> quita <code>OptionList</code> al retirarse la paleta vieja.",
], "Decisiones y ajustes de R0a")}
{scene("palette-nuevo-proyecto", "Buscar en español: «nuevo proyecto»",
       "En el kanban, <kbd>ctrl+p</kbd> y escribir <code>nuevo proyecto</code>: único resultado <code>Q  New project</code>. "
       "Las palabras en español sirven para buscar, nunca se pintan.")}
{scene("palette-avisos", "Buscar en español: «avisos»",
       "<kbd>ctrl+p</kbd> y <code>avisos</code>: encuentra <code>y  Notices</code>.")}
{scene("palette-postmortem", "Buscar «postmortem» con pista de vista",
       "<kbd>ctrl+p</kbd> y <code>postmortem</code>: encuentra <code>r  Postmortem</code> con su ayuda "
       "<code>works in Gantt, Kanban or the P list</code>.")}
{scene("palette-refusal", "Rechazo claro cuando el comando no aplica en esta vista",
       "Desde Agenda (<kbd>2</kbd>), <kbd>ctrl+p</kbd>, elegir <code>r  Postmortem</code> y pulsar <kbd>↵</kbd>: no abre nada y "
       "avisa en una línea en la fila del reloj: <code>! Palette: Postmortem works in Gantt, Kanban or the P list — press 3 or 4 first.</code>")}
{scene("help-legend", "La ayuda <kbd>?</kbd>: <code>^p Palette</code> y columnas apiladas a 80×24",
       "La línea <code>Global</code> abre con <code>^p Palette</code> e incluye <code>p Plan  r Postmortem  Q New project … y Notices</code>.",
       {"80x24": "A 80×24 (arreglo R0b), <code>Legend</code> y <code>Example</code> se apilan completas, sin cortarse con <code>…</code>."})}""")

    # ---------------------------------------------------------------- R0b
    r0b = card("r0b", "R0b · Los 3 arreglos de 80×24 y silencio en días hábiles (wd)", f"""
<p class="what">Cierra tus tres notas de 80×24 del lote 8 y tu elección «Hábiles en ambos» (<b>R-OWN-9-2</b>):
(1) una etapa de 2 días que cae en una sola celda ahora se dibuja <code>┣┫</code> en vez de un <code>┫</code> suelto (y su tarea
<code>╶╴</code> en vez de un <code>╴</code> suelto), solo donde una etapa es dueña de la fila;
(2) el chip <code>deadline</code> en el Plan sale completo debajo de 100 columnas (ya no <code>deadli…</code>);
(3) la columna <code>Legend</code> de la ayuda <kbd>?</kbd> se apila entera a 80×24 (ver <code>help-legend</code> arriba).
Además, el silencio de un bloqueo sin seguimiento cuenta <b>días hábiles</b> en el calendario de su propio tablero
(<code>&lt;N&gt;wd silent</code>, incluso <code>0wd silent</code>), tanto en la bandeja <kbd>y</kbd> como en el gantt de etapas y
los bloques <code>LOG</code>.</p>
{changed([
    "<b>Celda de seguimiento en el gantt de etapas (LLR-5961.3):</b> debajo de 100 columnas creció de 19 a 21 celdas para que "
    "<code>NO FOLLOW-UP · 5wd</code> nunca se corte (el título cede 2 celdas).",
    "<b>Quedan en días naturales (B9-2, pregunta 3):</b> la edad abierta <code>since…·Nd</code> (junto a <code>2wd</code> en "
    "OPEN ROADBLOCKS), el eco de <code>strip.py</code> y los hechos de RETRO. Si quieres consistencia total en días hábiles, "
    "márcalo en la pregunta 3.",
    "<b>Lente <code>#</code> (B9-3):</b> en la lente, un bloqueo de otro tablero usa el calendario del tablero abierto (arreglarlo "
    "requiere tocar <code>lens.py</code>, un quinto archivo; va a backlog).",
], "Ajustes y límites de R0b")}
{scene("plan-one-cell", "Etapa de una celda <code>┣┫</code> y tarea <code>╶╴</code>",
       "El plan del lote 8 con <code>  - Aviso</code> bajo <code>Lanzamiento 2</code>.",
       {"80x24": "A 80×24, <code>Lanzamiento 2</code> ocupa una celda y dibuja <code>┣┫</code> (antes: <code>┫</code>); su tarea dibuja <code>╶╴</code>."})}
{scene("plan-deadline-chip", "Chip <code>deadline</code> entero a 80×24",
       "<code>by mar 26</code> en el Plan: la fila de fecha límite muestra el chip completo.",
       {"80x24": "Lee <code>deadline</code> completo (en el lote 8 se cortaba a <code>deadli…</code>)."})}
{scene("tray-wd-silent", "Bandeja <kbd>y</kbd>: silencio en días hábiles (<code>2wd silent</code>)",
       "<code>WITHOUT FOLLOW-UP</code> muestra <code>▲ El proveedor no entrega la API de pagos  2wd silent</code> (antes: <code>2d silent</code>).")}
{scene("stage-gantt-wd", "Gantt de etapas: mismo conteo <code>2wd</code> en carril LOG, lista y hilo",
       "En Portal Acme (<kbd>3</kbd>, <kbd>F</kbd>), el chip del carril <code>LOG</code>, la fila <code>OPEN ROADBLOCKS</code> "
       "(<code>NO FOLLOW-UP · 2wd  was Dec 16</code>) y el hilo (<code>THREAD</code> a 196×62) coinciden en días hábiles.",
       {"80x24": "Nota visual: <code>Diseño</code> (1 celda pasado del plan) se pinta <code>┣━━━━━┫┫</code> a 80×24 (a 196 col: <code>┣━━━━┫┅┅┅┅┅┫</code>)."})}""")

    # ---------------------------------------------------------------- R1
    r1 = card("r1", "R1 · La bitácora completa de acciones (history.jsonl)", f"""
<p class="what">Cada cambio que haces en una tarea, etapa, entrada, proyecto o tablero se graba en el <code>history.jsonl</code>
del tablero al momento de guardar: <b>14 tipos de registro</b> (fechas de tarea y proyecto, bloqueado sí/no, entradas de bitácora
y seguimientos, reasignaciones de proyecto/etapa/tablero, altas/cambios/cierres de etapas, cambio de estatus de proyecto y los
movimientos de fase de siempre). Las líneas de fase conservan su formato original; el JSON es ASCII puro para que un carácter
roto nunca tire una línea. El lector multi-tipo nunca lanza excepciones aunque el archivo esté dañado a medias. Al llegar al tope
de <b>32 MiB</b> (~9.5 años a 100 cambios por día hábil), la bitácora deja de crecer, avisa una vez y <b>nunca rota</b> para no
borrar historia vieja de postmortems. Nada sale de la máquina.</p>
{changed([
    "<b>El tablero nunca se pierde por la bitácora:</b> si <code>history.jsonl</code> está lleno o falla al escribir, el tablero sí "
    "se guarda, cada rechazo/fallo se cuenta y el aviso aparece en el siguiente repintado.",
    "<b>Cambios de configuración de equipo:</b> se registran en el siguiente guardado que hagas.",
    "<b>Detalle visual en la captura:</b> el aviso de bitácora llena corta su frase final (<code>The board is saved.</code>) con "
    "<code>…</code> en la fila del reloj a 196 columnas y antes en la bandeja (ver sección de detalles visuales abajo).",
    "<b>Arreglo en E5 (E5-B9-1, prueba primero):</b> un id de tarea no textual ya no vacía la bitácora y los registros explícitos "
    "recortan ids desmedidos.",
], "Comportamiento y garantías de R1")}
{scene("history-full", "Bitácora llena (tope 32 MiB): la tarjeta se mueve y el aviso sale una vez",
       "Escena preparada con un <code>history.jsonl</code> de 32 MiB antes de abrir; al mover una tarjeta con <kbd>]</kbd>, el "
       "tablero se guarda, el log rechaza la línea y avisa en la fila del reloj: "
       "<code>! Transition log: history.jsonl is full (32 MiB): this change was not logged — rename the file to start a new log.…</code>")}
{scene("history-full-tray", "El aviso de bitácora llena queda guardado en la bandeja <kbd>y</kbd>",
       "Al abrir <kbd>y</kbd>, aparece primero bajo <code>THIS SESSION</code> (cortado al ancho del panel a 196/194 col y al "
       "ancho completo a 80×24).")}""")

    # ---------------------------------------------------------------- R2
    r2 = card("r2", "R2 · El motor puro de métricas (postmortem.py)", f"""
<p class="what">Módulo puro (<code>taskboard/postmortem.py</code>, sin I/O ni Textual) que compila un proyecto a partir del
tablero, los registros de R1, el calendario del tablero y <code>TODAY</code>. Calcula las <b>{ROUND_METRICS} métricas</b> que
aprobaste en la ronda: (1) plan contra real por etapa con <code>StageRow.size_end</code>, (2) bloqueos (cantidad y días hábiles
abiertos), (3) días hábiles sin seguimiento (cruzado contra la regla de R0b), (4) bloqueos por dueño, (5) entradas por tipo por
semana ISO, (6) tareas imprevistas agregadas después del inicio, (7) corrimientos de fecha (etapas, tareas y fecha límite del
proyecto, cascadas incluidas) y (8) tiempos por fase y <i>lead time</i> (mediana y p90). Comparte <code>plan.stage_days</code>
(ahora público en <code>plan.py</code>) para coincidir exacto con la escalera del Plan. Si la historia es parcial (anterior a
R1), lo declara con notas; datos hostiles nunca truenan. Rendimiento medido: 2,000 tareas / 50,000 registros en ~0.13 s (tope
0.2 s). No tiene pantalla propia: su salida se ve en R3a y R3b.</p>
{changed([
    "<b>Definiciones de la ronda aplicadas (R-E3-B9-14):</b> el plan es el plan tal como se guardó; «over» se mide contra el tamaño "
    "planeado; los días sin seguimiento usan la regla de la bandeja en días hábiles; cualquier fin o fecha límite movida hacia "
    "adelante cuenta como corrimiento (cascadas incluidas); un cambio del inicio del proyecto se muestra como «started N wd late», "
    "no como corrimiento (R-E3-B9-16); el lead time corre desde la primera entrada a una fase intermedia (<code>Next</code>) hasta "
    "<code>Done</code>, con mediana y p90 (rango más cercano).",
    "<b>Divergencias respecto al prototipo descartable de la ronda (mantenidas en R2):</b> "
    "(a) el real de una etapa corre de su inicio guardado a su cierre (igual que la escalera del Plan, US-5905); "
    "(b) <b>ADDED AFTER THE START</b> cuenta tareas agregadas tras el inicio del proyecto, no tras el día en que se guardó el plan "
    "(<b>R-E1-B9-9, pregunta 1</b>); "
    "(c) los dueños se ordenan por cantidad de bloqueos y luego por días abiertos (el prototipo ordenaba solo por días abiertos); "
    "(d) el silencio cuenta hasta el día de la siguiente nota inclusive (regla exacta de la bandeja; el prototipo paraba el día anterior).",
    "<b>Proyectos abiertos:</b> compilan hasta hoy (<code>TODAY</code>), como pediste en tu veredicto de la ronda.",
], "Definiciones y divergencias de R2")}""")

    # ---------------------------------------------------------------- R3a
    r3a = card("r3a", "R3a · La vista de Postmortem en la app (tecla r)", f"""
<p class="what">Tu variante A («un informe, un eje») sobre el eje de fechas del gantt de etapas. Pulsar <kbd>r</kbd> sobre un
proyecto con etapas en el kanban (<kbd>4</kbd>), el gantt (<kbd>3</kbd>) o la lista de proyectos (<kbd>P</kbd>) abre el informe
completo del proyecto — cerrado o abierto (con números hasta hoy). <kbd>⇥</kbd> / <kbd>⇧⇥</kbd> recorren las 7 paradas
(secciones); <kbd>↑↓</kbd> / <kbd>j k</kbd> / <kbd>pgup pgdn</kbd> / rueda del ratón desplazan; <kbd>H</kbd> escribe el reporte
HTML del proyecto y <kbd>o</kbd> lo abre (durante 10 s); <kbd>?</kbd> abre <code>POSTMORTEM KEYS</code>; <kbd>esc</kbd> cierra.
Sobre el postmortem solo actúan sus propias teclas y <kbd>q</kbd>/<kbd>ctrl+p</kbd> (R-E3-B9-20). Los datos hostiles (HTML/markup)
se pintan literales.</p>
{changed([
    "<b>Desviaciones respecto a la ronda aprobadas en E1 (R-E1-B9-8):</b> "
    "<kbd>r</kbd> también funciona desde la lista <kbd>P</kbd>; <kbd>H</kbd> escribe el reporte del proyecto y la barra suma "
    "<code>o Open</code>; hay <b>7 paradas de Tab</b> (<code>BY OWNER</code> tiene parada propia); el color teal queda reservado "
    "para las marcas de hoy (ni <code>+</code>, ni lead time ni <code>✓ r</code> van en teal); las listas largas paran en "
    "<b>50 filas</b> con <code>… n more — H writes them all</code>.",
    "<b>Ajustes de E3/E4:</b> la base de cierre se aclara (<code>completed Fri Dec 11</code> solo si existe el cambio de estatus, "
    "si no <code>completed — last activity …</code>); un proyecto abierto sin etapa iniciada dice <code>not started</code> (nunca "
    "pinta <code>None</code>); <code>▽ ▼</code> en la regla no llevan negrita; el título de la lista <kbd>P</kbd> es una sola "
    "etiqueta de dos filas; a 80×24 la barra mantiene <code>H Report</code> y <code>o Open</code> y solo abrevia <code>?</code>.",
    "<b>Costo de apertura en hilo de UI (B9-8 / B9-9):</b> en el tablero grande de prueba tarda 655 ms en Linux (tope 1 s) y "
    "1.9 s con 5× registros. El CI de Windows decidirá si se pasa a un hilo worker o caché por tamaño/mtime.",
    "<b>Detalle visual en la captura:</b> en <code>POSTMORTEM KEYS</code> (<kbd>?</kbd>), la línea de scroll envuelve "
    "<code>wheel too)</code> al borde izquierdo de la caja en los tres tamaños (ver sección de detalles visuales).",
], "Qué cambió desde la ronda (R3a)")}
{scene("pm-top", "Postmortem cerrado: Portal Acme (inicio y cuerpo completo a 196×62)",
       "Encabezado <code>◆ POSTMORTEM · Portal Acme · completed Fri Dec 11 · 12 tasks · 5 stages … plan 51 wd → actual 68 wd · +17 wd (+33%)</code> "
       "y <code>PLAN VS ACTUAL</code> (<code>╌</code> plan, <code>┣━┫</code> real, <code>┅</code> pasado del plan, <code>▽</code> fin del plan, "
       "<code>▼</code> cierre).",
       {"196x62": "Las 54 filas del cuerpo caben completas en las 55 filas de la ventana: se ven todas las secciones y el pie en un solo cuadro.",
        "194x29": "A media pantalla se recorren las secciones con <code>⇥</code> (capturas siguientes)."})}
{scene("pm-roadblocks", "Sección ROADBLOCKS (tras <kbd>⇥</kbd>)",
       "<code>4 · 26 wd open · 14 wd without follow-up · 1 still open</code>; cada bloqueo dibuja <code>▲ • ┄ ✓</code> sobre los "
       "mismos días del eje, su dueño y sus días hábiles sin seguimiento. (No se repite a 196×62 porque ya cabe completo en <code>pm-top</code>.)",
       sizes=SIZES_TWO)}
{scene("pm-slips", "Sección DATE SLIPS (5× <kbd>⇥</kbd>)",
       "<code>14 dates moved later, 11 items · the project's due 2× (+8 wd)</code>; cada fila dibuja su caminata <code>◇╌◆</code>.",
       sizes=SIZES_TWO)}
{scene("pm-lead-times", "Sección PHASE LEAD TIMES y pie (6× <kbd>⇥</kbd>)",
       "<code>━</code> mediana, <code>╌┤</code> p90, <code>lead time  Doing → Done 8wd</code> y el pie con las fuentes y conteos omitidos.",
       sizes=SIZES_TWO)}
{scene("pm-open", "Proyecto abierto: Sitio Initech (números hasta hoy)",
       "Encabezado <code>OPEN — numbers to Fri Dec 18 … plan 29 wd to Dec 11 · 34 wd so far</code>; la etapa activa corre hasta hoy con <code>▶</code>.",
       {"80x24": "A 80 columnas el encabezado resume <code>34 of 29 wd</code>."})}
{scene("pm-row-cap", "Tope de 50 filas: Migración ERP (64 bloqueos)",
       "Proyecto cerrado con 64 bloqueos tras bajar con <kbd>j</kbd>: muestra 50 filas y remata con "
       "<code>… 14 more roadblocks — H writes them all</code>. El encabezado aclara <code>completed — last activity Thu Aug 20</code>.")}
{scene("pm-keys", "Ventana de teclas del postmortem (<kbd>?</kbd>)",
       "<code>POSTMORTEM KEYS</code>, generada desde la misma tabla <code>PM_KEYS</code> que alimenta los bindings y la barra. "
       "<b>Fíjate en la línea <code>Scroll</code>:</b> envuelve <code>wheel too)</code> al borde izquierdo de la caja.")}""")

    # ---------------------------------------------------------------- R3b
    r3b = card("r3b", "R3b · La sección en el reporte HTML (H) y la tabla «Closed projects»", f"""
<p class="what"><kbd>H</kbd> desde un postmortem escribe el reporte HTML del proyecto con la sección <code>postmortem</code>
completa (sin el tope de 50 filas de la terminal): seis tarjetas resumen, gráfica SVG plan-contra-real con bloqueos en los
mismos días, tabla por etapa, bloqueos por dueño, entradas por tipo, bloqueos, corrimientos, tareas agregadas y tiempos por fase.
El reporte general (todos los proyectos / todos los tableros, desde <kbd>H</kbd> o <code>taskboard --report</code>) incluye la
tabla <b>«Closed projects»</b>, una fila por proyecto cerrado con etapas (números y nombre únicamente). Todo texto de datos va
escapado y ningún tag o atributo HTML viene del tablero (R-E3-B9-21). «Download this view» nunca filtra datos ocultos por filtros
o notas apagadas (R-E3-B9-18). Las 4 capturas del navegador salieron con Firefox headless sin red (<code>unshare -rn</code>).</p>
{changed([
    "<b>Columnas de «Closed projects» (A-R3b-2):</b> tiene 8 columnas (project, board, closed, plan → actual, Δ wd, roadblocks, "
    "wd without follow-up, dates moved later) frente al «cuatro números» del boceto inicial. Proyectos cerrados sin etapas quedan "
    "fuera de la tabla (la vista tampoco los abre).",
    "<b>Regla conservadora de «Download this view» (R-E3-B9-18, A-R3b-4 pregunta 4):</b> la parte de postmortem de un proyecto "
    "viaja en la descarga solo cuando el chip <code>postmortem</code> y notas están encendidos, no hay filtros fuera de proyecto "
    "y todas las tareas del proyecto siguen visibles. Hoy una búsqueda que no oculta ninguna tarea igual la omite (pregunta 4).",
    "<b>Sitios solo-deck (R-E3-B9-22):</b> <code>x</code> (presentación) y <code>--report deck</code> pasan "
    "<code>postmortem=False</code> para no leer historia innecesariamente.",
    "<b>Pruebas de navegador (Playwright):</b> Playwright no está instalado en esta máquina, así que los 21 nodos de navegador de R3b "
    "(y 1 de <code>test_report_html</code>) se omiten aquí y corren en el CI con <code>TASKBOARD_REQUIRE_BROWSER=1</code>.",
    "<b>Arreglos en E5 (prueba primero):</b> las barras de fase buscan la primera fase por posición y no por el nombre literal "
    "«Backlog» (E5-B9-6); un surrogate aislado en un texto del tablero ya no truena <code>write_reports</code> ni deja archivos a medias (E5-B9-10, también en <code>main</code>).",
], "Detalles y contratos de R3b")}
{scene("h-project-toast", "Escribir el reporte del proyecto (<kbd>H</kbd> en el postmortem)",
       "Pulsar <kbd>H</kbd> sobre el postmortem de Portal Acme: avisa en una línea en la fila del reloj "
       "<code>• Report: Report written: workspace-desarrollo-portal-acme-2026-12-18.html · …</code> y habilita <kbd>o</kbd> por 10 s.")}
{scene("h-all-toast", "Escribir el reporte de todos los tableros (<kbd>H</kbd>, luego <kbd>b</kbd>)",
       "Desde el kanban, <kbd>H</kbd> y alcance <code>all boards (2)</code>: escribe <code>workspace-2026-12-18.html</code>.")}
<div class="scene"><h3>Capturas en Firefox de los dos reportes HTML <span class="tag">h-project / h-all</span></h3>
<p>Los archivos HTML generados por la app están enlazados aquí para que los abras en tu navegador si quieres inspeccionarlos en vivo:
{link(HTML_REPORTS[0], 'workspace-desarrollo-portal-acme-2026-12-18.html')} y
{link(HTML_REPORTS[1], 'workspace-2026-12-18.html')}.</p>
<div class="grid2">
{fig(c + "h-project-postmortem.png", "<b>Reporte de proyecto · solo sección <code>postmortem</code></b> (<code>#v=1&amp;sec=postmortem</code>): seis tarjetas, gráfica plan-contra-real, etapas, dueños, entradas, bloqueos, corrimientos, agregadas y tiempos por fase.", "Reporte H proyecto: sección postmortem")}
{fig(c + "h-all-closed.png", "<b>Reporte todos los tableros · solo tabla «Closed projects»</b>: Portal Acme, Campaña Globex, App móvil (<code>last activity Sep 7</code>) y Migración ERP (<code>64 · 321 wd open</code>).", "Reporte H global: tabla Closed projects")}
</div>
<div class="grid2">
{fig(c + "h-project-page.png", "<b>Reporte de proyecto · página completa al abrir</b> (todas las secciones juntas).", "Reporte H proyecto: página completa")}
{fig(c + "h-all-page.png", "<b>Reporte todos los tableros · página completa al abrir</b>.", "Reporte H global: página completa")}
</div></div>""")

    # ---------------------------------------------------------------- Real terminal (kitty)
    kitty_grid = esc(text(HERE / "kitty" / "pm-top-80x24.kitty.txt").rstrip("\n"))
    not_in_kitty = len(SCENES_THREE) + len(SCENES_TWO) - len(KITTY_SCENES)
    kitty_card = card("kitty", "Comprobación en terminal real (kitty)", f"""
<p class="bluf"><b>Ningún desalineado en terminal real.</b> Cada carácter que dibujan las pantallas del lote 9 cayó en la rejilla
de kitty en la misma columna que calcula la app: <b>{ROWS_EQ}/{ROWS} filas iguales</b> y <b>{GLYPHS:,}/{GLYPHS:,} caracteres
vigilados en la misma columna</b>.</p>
{ul([
    f"<b>Corridas reales:</b> kitty {KITTY_VER} corrió la app real (<code>python -m taskboard</code>) sobre los mismos fixtures en "
    f"<b>{len(RUNS)} corridas de {len(KITTY_SCENES)} escenas</b> (paleta, ayuda, Plan 80×24, bandeja, gantt de etapas y 7 escenas del "
    "postmortem). Solo se enmascaró la hora del reloj (<code>HH:MM[:SS]</code>).",
    f"<b>Anchos de caracteres:</b> los {WIDTHS} caracteres no ASCII que aparecen en kitty tienen el mismo ancho en celdas en la app "
    "(<code>rich.cells.cell_len</code>) y en kitty (<code>kitty.fast_data_types.wcswidth</code>): 64 miden 1 celda y el ícono de "
    "búsqueda de la paleta <code>🔎</code> mide 2 celdas en ambos (0 desajustes).",
    f"<b>Controles negativos:</b> los tres controles fallan como deben — comparar contra otra escena del postmortem difiere en "
    f"{CTRL_SCENE} filas, otra escena de la paleta difiere en {CTRL_PAL} filas, y simular un <code>┣</code> de 2 celdas mueve "
    f"caracteres en {CTRL_WIDE} filas.",
    f"<b>Fuente de los PNG:</b> el mismo método del lote 8 (DejaVu Sans Mono colocando cada carácter en su celda). Cubre "
    f"{len(GLYPH_DEJAVU)} de los {GLYPH_SET} caracteres no ASCII; <code>🔎</code> usa Noto Color Emoji dentro de sus 2 celdas sin "
    f"mover nada a la derecha ({link('evidence/captures/glyphs.txt', 'glyphs.txt')}).",
    f"<b>Límite:</b> es kitty en Linux, no Windows Terminal. Las {not_in_kitty} escenas no corridas en kitty (chip deadline, "
    "bitácora llena y toasts de H) comparten el mismo conjunto de caracteres ya verificado.",
])}
<h3>La captura PNG y la rejilla real de kitty, lado a lado (Postmortem a 80×24)</h3>
<div class="grid2">
{fig(c + "pm-top-80x24.png", "<b>Captura PNG</b> del postmortem de Portal Acme a 80×24.", "Postmortem 80×24 (PNG vs kitty)")}
{text_fig(f'<pre class="grid">{kitty_grid}</pre>',
          f"<b>kitty {KITTY_VER}, rejilla real de texto</b> ({link('evidence/kitty/pm-top-80x24.kitty.txt', 'pm-top-80x24.kitty.txt')}). "
          "Misma escena, mismas columnas; solo cambia la hora del reloj.",
          "Postmortem 80×24 (rejilla real de kitty)")}
</div>
<p class="note">Detalle completo: {link('evidence/alignment-check.md')}, {link('evidence/kitty/compare.json')} y
{link('evidence/captures/INDEX.md')}.</p>""")

    # ---------------------------------------------------------------- Visual nits
    nits_card = card("detalles", "Dos detalles visuales encontrados en las capturas", f"""
<p class="what">Al revisar las 57 capturas de terminal salieron dos detalles menores de presentación (no fallan ningún requisito
ni prueba, pero quiero que los veas explícitamente antes del push):</p>
{ol([
    "<b>La ventana <code>POSTMORTEM KEYS</code> (<kbd>?</kbd> en postmortem) envuelve una línea en los tres tamaños</b> "
    "(ver <code>pm-keys</code> en R3a): el texto <code>scrolls the body a row or a page (the mouse wheel too)</code> no cabe "
    "en la caja de 72 celdas, así que <code>wheel too)</code> baja pegado al borde izquierdo de la caja. "
    "<i>Arreglo si lo pides:</i> ensanchar la caja o acortar el texto a <code>scrolls the body (mouse wheel too)</code>.",
    "<b>El aviso de bitácora llena (<code>Transition log</code> a 32 MiB) nunca se lee completo</b> "
    "(ver <code>history-full</code> y <code>history-full-tray</code> en R1): su última frase (<code>The board is saved.</code>) "
    "se corta con <code>…</code> incluso a 196 columnas en la fila del reloj, y mucho antes en el panel de la bandeja. "
    "<i>Arreglo si lo pides:</i> acortar el texto del aviso para que lo esencial quepa en una línea.",
])}
<p class="note"><b>Otras notas de observación (comportamiento esperado / preexistente):</b>
en <code>stage-gantt-wd</code> a 80×24, <code>Diseño</code> (1 celda pasado del plan) se ve <code>┣━━━━━┫┫</code> (la segunda
<code>┫</code> es la celda ámbar de retraso); <code>OPEN ROADBLOCKS</code> mezcla <code>since Wed Dec 9 · 9d</code> con
<code>NO FOLLOW-UP · 2wd</code> (es la pregunta 3 / B9-2); y la banda del kanban para <code>Migración ERP</code> dice
<code>0 open · project 140d late</code> (texto preexistente del kanban, no cambiado en el lote 9).</p>""")

    # ---------------------------------------------------------------- What he must know
    know = card("saber", "Lo que tienes que saber", ol([
        "<b><kbd>ctrl+p</kbd> es la paleta única:</b> lista todos los comandos de la app desde <code>KEYMAP</code> y luego los de "
        "Textual (sin Quit/Maximize/Minimize). Busca en inglés y en las palabras en español listadas sin acentos. Sobre captura y "
        "Plan solo corre <kbd>q</kbd>. <code>^p Palette</code> encabeza <kbd>?</kbd> y <kbd>Q</kbd> dice <code>New project</code>.",
        "<b>Silencio en días hábiles (<code>3wd silent</code>)</b> en la bandeja y el gantt de etapas; la celda de seguimiento bajo "
        "100 col ahora mide 21 celdas. Edad abierta <code>since…·Nd</code>, eco de <code>strip.py</code>, RETRO y FLOW siguen en "
        "días naturales (B9-1, B9-2).",
        "<b>Cada cambio queda en <code>history.jsonl</code>:</b> 14 tipos, ASCII JSON, tope en 32 MiB (~9.5 años a 100 cambios/día "
        "hábil) sin rotar y avisando una vez; nada sale de la máquina.",
        "<b>El postmortem (<kbd>r</kbd>) usa las definiciones de la ronda</b> (plan guardado, «over» contra tamaño planeado, "
        "silencio en <code>wd</code>, corrimientos con cascadas, lead time Next → Done). Un inicio movido sale como «started N wd "
        "late», no como corrimiento.",
        "<b>Desviaciones respecto a la ronda aprobadas (R-E1-B9-8):</b> <kbd>r</kbd> también en <kbd>P</kbd>, <kbd>H</kbd>/<kbd>o</kbd> "
        "escriben/abren el reporte, 7 paradas de Tab, sin teal fuera de marcas de hoy, tope de 50 filas en terminal, <code>▽ ▼</code> "
        "sin negrita y título de <kbd>P</kbd> en dos filas.",
        "<b>ADDED AFTER THE START</b> cuenta desde el inicio del proyecto (pregunta 1 abajo).",
        "<b>Dos crashes que existían en <code>main</code> quedaron corregidos con este lote:</b> "
        "(1) la vista FLOW (<kbd>7</kbd>) al leer fechas <code>9999-12-31</code> o con zona horaria UTC en <code>history.jsonl</code>; "
        "(2) escribir el reporte <kbd>H</kbd> con un surrogate aislado en algún texto del tablero.",
        "<b>Abrir un postmortem lee y compila la historia en el hilo de UI:</b> 655 ms en el fixture grande en Linux (tope 1 s) y "
        "1.9 s a 5× registros (B9-8, B9-9). Al subir la rama, el CI de Windows confirmará si cabe o si conviene moverlo a un worker/caché.",
        "<b>Los 21 tests de navegador de la sección <kbd>H</kbd> corren solo en el CI</b> (Playwright no está instalado aquí).",
        "<b><code>main</code> (<code>" + MAIN_HEAD + "</code>) ya está unido a esta rama</b> (PR #14 con los arreglos de CI Windows "
        "del lote 8). Las suites tras el merge pasaron (829 en verde, 3 omitidas).",
    ]))

    # ---------------------------------------------------------------- Results
    inc_names = {
        "incR0a": "R0a · paleta y ?",
        "incR0b": "R0b · 80×24 y wd",
        "incR1": "R1 · bitácora",
        "incR2": "R2 · motor puro",
        "incR3a": "R3a · vista r",
        "incR3b": "R3b · reporte H",
    }
    rows_html = ""
    for i in INCS:
        d = INC[i]
        first = f" (1.ª pasada {d['first'][0]}/{d['first'][1]})" if d["first"] else ""
        na_txt = f"; {d['na']} n/a" if d["na"] else ""
        e3_extra = ""
        if "R0's review" in d["e3_raw"]:
            e3_extra = " <span class=\"note\">(R0 total: 0 · 8 · 12)</span>"
        elif "R3's review" in d["e3_raw"]:
            e3_extra = " <span class=\"note\">(R3 total: 0 · 8 · 11)</span>"
        rows_html += (
            f"<tr><th>{inc_names[i]}</th>"
            f"<td>{d['killed']}/{d['applicable']}{first}{na_txt}</td>"
            f"<td>{sev(d['e3'])}{e3_extra}</td>"
            f"<td>{sev(d['e5'])}</td>"
            f"<td>{link(i + '/04-validation.md', '04-validation')}</td></tr>"
        )

    fail_rows = ""
    for f in FAILED_LINES:
        if f in PRE:
            why = "Preexistente en Linux (también falla en main)"
        elif "TC_6214" in f:
            why = "R-BE-B9-2: snapshot congelado de teclas sin la fila r de R3a (re-baselined)"
        elif "TC_6601" in f:
            why = "R-BE-B9-3: censo de notify contaba los 2 rechazos PM_TITLE de R3a (pineado == 2)"
        elif "TC_615_none_chosen" in f:
            why = "R-BE-B9-4 (aprobado por ti): setup movía to3 en memoria sin fresh() (arreglado)"
        else:
            why = "R-BE-B9-1: kg_board.shifted guardaba su propio setup en history.jsonl (fresh() en fixture)"
        fail_rows += f"<tr><td><code>{esc(f)}</code></td><td>{why}</td></tr>"

    results = card("resultados", "Resultados", f"""
<table><thead><tr><th>Incremento</th><th>Mutantes aplicables muertos</th>
<th>Revisión E3 (bloq. · may. · men.)</th><th>Revisión E5 (bloq. · may. · men.)</th><th>Validación</th></tr>
</thead><tbody>{rows_html}</tbody></table>
<p class="note">Totales del lote 9: <b>{MUT_K}/{MUT_T} filas de mutantes muertas</b> ({MUT_NA} n/a: LLR-5903.8 es de Textual y
LLR-5987.1..3 son de navegador en CI). E3: 1 bloqueante en R2 y mayores en R0–R3, todos resueltos antes de código. E5:
<b>0 bloqueantes, 0 mayores</b> ({E5_R01[2]} menores en R0–R1 y {E5_R23[2]} en R2–R3; 7 correcciones aplicadas prueba primero en
{link('evidence/e5-fixes.md')}). Seis anclas de mutantes quedaron viejas tras E5 y se refrescarán antes de cualquier re-corrida.</p>
{ul([
    f"<b>Batería completa, una sola vez</b> ({link('evidence/full-suite-batch9-first.txt')}, en <code>{SUITE_TREE}</code>, Linux, "
    f"{GROUPS} grupos en paralelo): <b>{PASSED:,} en verde, {FAILED} fallas</b>, {SKIPPED} omitidas. De las {FAILED} fallas, "
    f"<b>{len(PRE)} son preexistentes en Linux</b> (TC-2409, AT-4656 y <code>test_precommit_gate</code>) y <b>{len(CORR)} quedaron "
    f"verdes en la pasada correctiva</b> ({link('evidence/batch-end-fixes.md')}, R-BE-B9-1..4; <b>0 defectos de producto</b>, ninguna "
    "aserción relajada y ninguna guardia de ley tocada). Por regla del proceso, la batería completa no se repite tras las correcciones; "
    "tras unir <code>main</code> corrieron las suites tocadas y las 9 guardias de ley (829 en verde, 3 omitidas).",
    f"<b>Capturas y terminal real:</b> {len(TERM_WANT)} capturas de terminal (20 escenas) + {len(HTML_SHOTS)} de Firefox para los "
    f"reportes H; en kitty {KITTY_VER}, {ROWS_EQ}/{ROWS} filas y {GLYPHS:,}/{GLYPHS:,} caracteres en su columna.",
    f"<b>Trazabilidad</b> ({link('evidence/batch-end-trace-check.txt')}, contra <code>main</code> <code>{MAIN_HEAD}</code> con "
    f"<code>--fixes</code> y <code>--canon</code>): <b>{TRACE_GAPS} huecos</b> en {TRACE_REQS} requisitos activos ({TRACE_WITHDRAWN} "
    f"retirados) de {TRACE_US} historias. <b>Canon</b> ({link('evidence/batch-end-canon-report.md')}): +{CANON_ADDED} filas, "
    f"{CANON_AMENDED} enmendadas, {CANON_SUPERSEDED} reemplazadas. <b>Código contra diseño (E2)</b> "
    f"({link('evidence/batch-end-e2-extraction.md')}): <b>{E2_DRIFT} desvíos reales</b>.",
    f"<b>CI de Linux y Windows: corre después del push.</b> La línea base actual en <code>main</code> (<code>{MAIN_HEAD}</code>, "
    "tras PR #14) es: <b>Linux 2 fallas preexistentes</b> (TC-2409, AT-4656) y <b>Windows 0 fallas</b>. Al hacer push compararemos "
    "el CI del lote 9 contra esa base (incluidos los 21 tests de navegador, Python 3.12, concurrencia en Windows y los límites de tiempo).",
    f"<b>Registro completo:</b> {link('05-batch-end.md')}.",
])}
<details><summary>Desglose de las {FAILED} fallas de la batería completa ({len(PRE)} preexistentes + {len(CORR)} resueltas sin defectos de producto)</summary>
<table><thead><tr><th>Prueba</th><th>Disposición</th></tr></thead><tbody>{fail_rows}</tbody></table>
</details>""")

    # ---------------------------------------------------------------- Backlog
    backlog = card("pendientes", "Pendientes (backlog B9-1 a B9-9)", ul([
        "<b>B9-1 (R-E1-B9-6):</b> la vista FLOW (<kbd>7</kbd>) conserva mediana 0.5 y días naturales, fuera de la regla de días hábiles.",
        "<b>B9-2:</b> la edad abierta <code>since…·Nd</code>, el eco de <code>strip.py</code> y los hechos de RETRO siguen en días naturales (<b>pregunta 3 abajo</b>).",
        "<b>B9-3:</b> en la lente <kbd>#</kbd>, un bloqueo de otro tablero se cuenta con el calendario del tablero abierto (requiere tocar <code>lens.py</code>).",
        "<b>B9-4 (E5-B9-1): cerrado.</b> Corregido prueba primero en la pasada E5 (<code>09a2e4a</code>).",
        "<b>B9-5 (E5-B9-2):</b> <code>LensBoard</code> hereda <code>log_next</code> sin drenarlo y arma un baseline sin usar (sin efecto actual).",
        "<b>B9-6 (E5-B9-3/4/5):</b> pasada de limpieza sobre literales duplicados y código muerto/defensivo.",
        "<b>B9-7:</b> TC-7256 mata su control negativo en 206 ms contra 200 ms; un contador determinista de operaciones lo independizaría del CPU.",
        "<b>B9-8 (F8):</b> leer y compilar el tablero grande toma 474 ms del tope de 1 s en Linux; si el CI de Windows falla el tope, cachear por tamaño y fecha de modificación.",
        "<b>B9-9 (E5-B9-8):</b> cada apertura lee y compila la historia en el hilo de UI (655 ms; 1.9 s a 5× registros); decisión de diseño pendiente (worker o caché) según el CI de Windows.",
    ]) + f'<p class="note">Pendientes menores de registro (anclas de mutantes viejas tras E5, carpetas <code>__pycache__</code> en worktrees de revisión, etc.): {link("05-batch-end.md")} § Backlog.</p>')

    # ---------------------------------------------------------------- Windows checklist
    windows = card("windows", "Tu prueba manual en Windows Terminal (lotes 4–9, cuando decidas hacerla)", ol([
        "En Windows Terminal, <kbd>ctrl+p</kbd> abre la paleta de la app desde cualquier vista (la de Windows Terminal es <kbd>ctrl+shift+p</kbd>). "
        "<code>nuevo proyecto</code> y <code>avisos</code> encuentran sus comandos, con o sin acentos.",
        "<kbd>?</kbd> <kbd>?</kbd> abre la misma paleta. Un comando elegido donde no aplica dice dónde funciona. Sobre la captura, "
        "escribir <code>A</code> o <code>n</code> teclea la letra normalmente.",
        "A 80×24: una etapa de 2 días dibuja <code>┣┫</code>, el chip <code>deadline</code> sale entero y la columna <code>Legend</code> "
        "de la ayuda <kbd>?</kbd> se apila completa.",
        "La bandeja <kbd>y</kbd> muestra <code>&lt;N&gt;wd silent</code> y el chip del gantt de etapas muestra el mismo número.",
        "Un cambio de fecha límite, un bloqueo, una entrada y un movimiento entre tableros agregan líneas a <code>history.jsonl</code> "
        "junto al tablero. Un tablero en <code>G:\\My Drive</code> sigue guardando sin trabarse.",
        "<kbd>r</kbd> sobre un proyecto en kanban, gantt y la lista <kbd>P</kbd> abre el postmortem; <kbd>⇥</kbd>/<kbd>⇧⇥</kbd> "
        "recorren las 7 paradas; los glifos <code>⇥ ⇧⇥ ◂ ▸ ▽ ▼ ┣┫</code> miden 1 celda cada uno; abre en menos de 1 s en tu tablero más grande.",
        "<kbd>H</kbd> en el postmortem escribe el reporte y <kbd>o</kbd> lo abre. La sección y la tabla «Closed projects» se ven bien "
        "en el navegador, y «Download this view» conserva solo la vista filtrada.",
        "<code>taskboard --report</code> desde la línea de comandos escribe la misma sección.",
    ]) + '<p class="note">Tu prueba manual conjunta de los lotes 4–9 sigue marcada «hasta finalizar»; si aún no la corres, deja '
         '«aún no (al final, lotes 4–9)» en el formulario.</p>')

    # ---------------------------------------------------------------- Decision form
    inc_fields = [
        ("r0a", "R0a · Paleta única en ctrl+p y leyendas ?"),
        ("r0b", "R0b · Arreglos 80×24 y silencio en días hábiles (wd)"),
        ("r1", "R1 · Bitácora completa de acciones (history.jsonl)"),
        ("r2", "R2 · Motor puro de postmortem (postmortem.py)"),
        ("r3a", "R3a · Vista de Postmortem en la app (r)"),
        ("r3b", "R3b · Sección en reporte HTML (H) y tabla «Closed projects»"),
    ]
    inc_html = "".join(
        f"<fieldset><legend>{esc(label)}</legend>"
        + radio(key, [
            ("Aprobado", "aceptas este incremento tal como quedó"),
            ("Objeción (notas)", "pausa este punto y anota qué quieres cambiar"),
        ], note=True)
        + "</fieldset>"
        for key, label in inc_fields
    )

    form = f"""<section class="card" id="decision"><h2>Tu decisión</h2>
<p class="note">Todas las opciones inician en <b>sin decidir</b>. Al terminar, pulsa <b>Descargar respuestas</b>: tu navegador
guardará <code>{VERDICT_FILE}</code> en <code>~/Downloads/</code> y yo leeré ese archivo directamente cuando me avises (sin tener
que pegar nada).</p>
<form id="f">
<h3>1. Visto bueno por incremento</h3>
{inc_html}

<h3>2. Las cuatro preguntas abiertas del lote 9</h3>
<fieldset><legend>Pregunta 1 · R-E1-B9-9 · ¿Desde cuándo cuenta «ADDED AFTER THE START»?</legend>
{radio("q_unforeseen", [
    ("desde el inicio del proyecto (como quedó)", "mantiene el título ADDED AFTER THE START y el motor R2 sin cambios"),
    ("desde el día en que se guardó el plan", "cambio chico en R2 para contar imprevistas desde el plan guardado"),
], note=True)}
</fieldset>

<fieldset><legend>Pregunta 2 · A-R0a-4 · ¿Ampliar palabras en español en la paleta ctrl+p?</legend>
{radio("q_spanish", [
    ("dejar la lista actual", "solo avisos, bandeja, plan, nuevo proyecto, postmortem y nombres de vistas"),
    ("ampliar a más comandos en español", "agregar buscar, deshacer, bloqueado, agregar y el resto en un ajuste siguiente"),
], note=True)}
</fieldset>

<fieldset><legend>Pregunta 3 · B9-2 · ¿Pasar edad abierta (since…·Nd), eco de strip.py y RETRO a días hábiles?</legend>
{radio("q_workdays", [
    ("dejar en días naturales", "solo el silencio de bloqueos usa wd; edad abierta, strip y RETRO siguen en días naturales"),
    ("pasar todo a días hábiles (wd)", "unifica todos los conteos de bloqueos a días hábiles en un ajuste siguiente"),
], note=True)}
</fieldset>

<fieldset><legend>Pregunta 4 · A-R3b-4 · En «Download this view», ¿una búsqueda que no oculta ninguna tarea debe conservar el postmortem?</legend>
{radio("q_search_dl", [
    ("omitir al descargar con búsqueda (como quedó)", "regla conservadora: cualquier filtro fuera de proyecto omite el postmortem"),
    ("conservar si la búsqueda no oculta tareas", "conserva el postmortem cuando la búsqueda deja visibles todas las tareas del proyecto"),
], note=True)}
</fieldset>

<h3>3. Detalles visuales, push y cierre</h3>
<fieldset><legend>Los 2 detalles visuales de las capturas (POSTMORTEM KEYS envuelto + aviso de Transition log cortado)</legend>
{radio("nits", [
    ("dejar así", "no se tocan"),
    ("corregir en el próximo lote", "quedan registrados en backlog y el lote 9 sale tal cual"),
    ("corregir antes de push", "se ajustan antes de subir la rama a main"),
], note=True)}
</fieldset>

<fieldset><legend>Push y merge a main</legend>
{radio("push", [
    ("push de la rama del lote 9 y merge a main", "sube la rama, hace merge --no-ff a main, corre CI Linux+Windows y compara contra a58a7f5"),
    ("todavía no", "la rama queda local sin push ni merge"),
], note=True)}
</fieldset>

<fieldset><legend>Prueba manual en Windows Terminal</legend>
{radio("win", [
    ("aún no (al final, lotes 4–9)", "se mantiene pendiente para tu pasada conjunta"),
    ("ya probé (notas)", "anota el número de paso si algo falló"),
], note=True)}
</fieldset>

<fieldset><legend>¿Qué sigue después del lote 9? (PLAN-A no define lote 10)</legend>
{radio("next_work", [
    ("backlog B8/B9 y respuestas abiertas", "armar un lote de pulido con lo que elegiste arriba y el backlog B8/B9"),
    ("plantillas por tipo de proyecto", "iniciar el bloque de plantillas por tipo de proyecto"),
    ("pausa / decidir después (notas)", "cerrar el lote 9 y pausar antes de planear lo siguiente"),
], note=True)}
</fieldset>

<label class="notes">Notas generales / libres<textarea id="gn" rows="4" placeholder="Cualquier comentario, ajuste o instrucción adicional..."></textarea></label>
<p class="actions">
  <button type="button" class="primary" id="dl">Descargar respuestas</button>
  <button type="button" class="secondary" id="copy">Copiar resumen</button>
  <span id="msg"></span>
</p>
<textarea id="out" rows="12" hidden></textarea>
</form></section>"""

    # Build Figure Index AFTER all figures have been registered!
    fig_list = "".join(f'<li><a href="#{a}"><b>Figura {n}.</b> {esc(lbl)}</a></li>' for n, a, lbl in FIG_INDEX)
    fig_index_html = (
        f'<details class="fig-index"><summary>Índice de figuras ({len(FIG_INDEX)} figuras: '
        f'{len(TERM_WANT)} capturas de terminal + {len(HTML_SHOTS)} de reportes H + 1 rejilla kitty)</summary>'
        f'<ol class="fig-cols">{fig_list}</ol></details>'
    )

    shots_note = (
        f'<p class="note">Las {len(TERM_WANT)} capturas de terminal y {len(HTML_SHOTS)} de Firefox son de la app real sobre los '
        f'fixtures comprometidos del lote (hoy fijo en viernes 18 de diciembre de 2026), tomadas del código final del lote 9 '
        f'(<code>{SUITE_TREE}</code>; después solo entraron los arreglos de tests de <code>batch-end-fixes.md</code> y el merge de '
        f'<code>main</code> <code>{MAIN_HEAD}</code>). Cada imagen enlaza a su tamaño completo. '
        f'Índice: {link("evidence/captures/INDEX.md")}.</p>'
    )

    keys = [
        ("r0a", "R0a"), ("r0b", "R0b"), ("r1", "R1"), ("r2", "R2"), ("r3a", "R3a"), ("r3b", "R3b"),
        ("q_unforeseen", "P1 R-E1-B9-9 imprevistas"),
        ("q_spanish", "P2 A-R0a-4 español paleta"),
        ("q_workdays", "P3 B9-2 días hábiles"),
        ("q_search_dl", "P4 A-R3b-4 búsqueda descarga"),
        ("nits", "Detalles visuales"),
        ("push", "Push y merge"),
        ("win", "Prueba Windows"),
        ("next_work", "Qué sigue"),
    ]
    keys_js = ",".join(f"['{k}','{esc(v)}']" for k, v in keys)

    script = f"""<script>
function val(n){{var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}}
function note(n){{var e=document.getElementById('n_'+n);return e?e.value.trim():''}}
function collect(){{
 var keys=[{keys_js}];
 var o={{round:'{ROUND}',batch:'{B9.name}',branch:'{BRANCH}',head:'{HEAD}',saved_at:new Date().toISOString()}};
 var lines=['REVISION {ROUND}'];
 keys.forEach(function(k){{
  var v=val(k[0]);o[k[0]]=v;var t=k[1]+': '+v;var nn=note(k[0]);
  if(nn){{o[k[0]+'_notas']=nn;t+=' — '+nn}}
  lines.push(t);
 }});
 var gn=document.getElementById('gn').value.trim();
 o.notas=gn;
 o.general_note=gn;
 lines.push('NOTAS: '+(gn||'(ninguna)'));
 return {{obj:o,txt:lines.join('\\n')+'\\n\\n'+JSON.stringify(o,null,2)}};
}}
document.getElementById('dl').addEventListener('click',function(){{
 var d=collect();
 var blob=new Blob([JSON.stringify(d.obj,null,2)+'\\n'],{{type:'application/json;charset=utf-8'}});
 var url=URL.createObjectURL(blob);
 var a=document.createElement('a');
 a.href=url;a.download='{VERDICT_FILE}';
 document.body.appendChild(a);a.click();document.body.removeChild(a);
 setTimeout(function(){{URL.revokeObjectURL(url)}},1000);
 var out=document.getElementById('out');out.value=d.txt;out.hidden=false;
 document.getElementById('msg').textContent='Descargado como {VERDICT_FILE} (en ~/Downloads). Avísame para leerlo.';
}});
document.getElementById('copy').addEventListener('click',function(){{
 var d=collect();
 var out=document.getElementById('out');out.value=d.txt;
 var msg=document.getElementById('msg');
 function fb(){{out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}}
 if(navigator.clipboard&&navigator.clipboard.writeText){{
  navigator.clipboard.writeText(d.txt).then(function(){{msg.textContent='Resumen copiado al portapapeles.'}},fb);
 }}else fb();
}});
</script>"""

    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1240px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.25rem;margin-top:0}h3{font-size:1.05rem;color:#c5ccd3;margin:1.2rem 0 .4rem}
h4{font-size:.95rem;color:#c5ccd3;margin:.2rem 0}
a{color:#7cc4fa}.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.75rem 1rem;border-radius:4px}
.toc{font-size:.92rem;color:#9aa4af;margin:.5rem 0 1rem;line-height:1.8}
.note{color:#9aa4af;font-size:.95rem}.what{margin-top:0}
.changed{background:#1a1f27;border-left:4px solid #7cc4fa;padding:.4rem 1rem;border-radius:4px;margin:.8rem 0}
.scene{border-top:1px solid #2a313a;margin-top:1rem}.tag{font:12px ui-monospace,Menlo,monospace;color:#9aa4af;margin-left:.4rem}
.diagram-wrap{margin:.6rem 0;overflow-x:auto}
code,kbd{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
kbd{border:1px solid #3a434e;border-radius:3px;padding:0 .25rem;background:#1d232b}
figure{margin:.8rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
.grid2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:1rem;align-items:start}
@media (max-width:900px){.grid2{grid-template-columns:1fr}}
pre.grid{font:11px/1.25 "DejaVu Sans Mono",ui-monospace,Menlo,monospace;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a;
border-radius:6px;padding:.5rem;margin:0;overflow:auto;white-space:pre}
table{border-collapse:collapse;width:100%;font-size:.94rem}th,td{border:1px solid #2a313a;padding:.35rem .5rem;text-align:left;vertical-align:top}
thead th{background:#1d232b}tbody th{color:#c5ccd3;font-weight:600;width:17%}
li{margin:.35rem 0}
details{background:#14181e;border:1px solid #2a313a;border-radius:6px;padding:.5rem .8rem;margin:.8rem 0}
summary{cursor:pointer;color:#c5ccd3;font-weight:600}
.fig-cols{columns:2;column-gap:1.5rem;font-size:.88rem;padding-left:1.3rem}
@media (max-width:900px){.fig-cols{columns:1}}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.6rem 0;padding:.55rem .8rem}legend{color:#c5ccd3;font-weight:600;padding:0 .3rem}
label.opt{display:block;margin:.25rem 0;cursor:pointer}.opt-desc{color:#9aa4af;font-size:.92rem}.muted{color:#9aa4af}
input.note-in{width:100%;box-sizing:border-box;margin-top:.35rem;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a;border-radius:4px;padding:.3rem .5rem}
textarea{width:100%;box-sizing:border-box;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a;border-radius:4px;padding:.4rem}.notes{display:block;margin-top:.8rem;font-weight:600}
.actions{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.55rem 1.1rem;border-radius:6px;font-weight:700;cursor:pointer}
button.secondary{background:#222831;color:#e6e8eb;border:1px solid #3a434e;padding:.5rem .9rem;border-radius:6px;font-weight:600;cursor:pointer}
#msg{color:#3f9c6d;font-weight:600}
</style>"""

    body = (
        "<h1>Lote 9 · paleta única, 80×24 y días hábiles, bitácora de acciones y postmortem</h1>"
        + bluf + nav + fig_index_html + shots_note
        + map_card + r0a + r0b + r1 + r2 + r3a + r3b
        + kitty_card + nits_card + know + results + backlog + windows + form
    )
    return (
        "<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content=\"width=device-width\">"
        f"<title>Revisión · lote 9</title>{css}<body>{body}{script}</body></html>"
    )


def check_links(page: str) -> None:
    """Every src/href of the page is relative (or an in-page anchor) and names a file that exists."""
    anchors = set(re.findall(r'id="([^"]+)"', page))
    for target in re.findall(r'(?:src|href)="([^"]+)"', page):
        if target.startswith("#"):
            if target[1:] not in anchors:
                fail(f"page links a missing anchor: {target}")
            continue
        if re.match(r"[a-z]+:|/", target):
            fail(f"non-relative link {target}")
        if not (B9 / target).resolve().is_file():
            fail(f"page links a missing file: {target}")


if __name__ == "__main__":
    page = build()
    check_links(page)
    out = B9 / "review.html"
    out.write_text(page, encoding="utf-8")
    imgs = re.findall(r'<img src="([^"]+)"', page)
    if len(set(imgs)) != len(ALL_WANT):
        fail(f"page embeds {len(set(imgs))} distinct images, expected all {len(ALL_WANT)} captures")
    print(out)
    print(f"linked files: {len(set(LINKED))}, all present; figures: {len(FIG_INDEX)}; "
          f"images: {len(imgs)} ({len(set(imgs))} distinct)")
    for i in INCS:
        d = INC[i]
        print(f"{i}: mutants {d['killed']}/{d['applicable']} (first {d['first']}, n/a {d['na']}); "
              f"E3 {d['e3']} E5 {d['e5']}")
    print(f"mutants {MUT_K}/{MUT_T}: {MUT_NA} n/a")
    print(f"suite on {SUITE_TREE}: {PASSED} passed, {FAILED} failed ({len(PRE)} pre-existing, {len(CORR)} corrective), "
          f"{SKIPPED} skipped, {GROUPS} groups")
    print(f"kitty {KITTY_VER}: {len(RUNS)} runs, {len(KITTY_SCENES)} scenes, rows {ROWS_EQ}/{ROWS}, "
          f"glyphs {GLYPHS_SAME}/{GLYPHS}, widths {WIDTHS}, controls {CTRL_SCENE}/{CTRL_WIDE}/{CTRL_PAL}; "
          f"font set {GLYPH_SET}")
    print(f"trace: {TRACE_US} US, {TRACE_REQS} reqs ({TRACE_WITHDRAWN} withdrawn), {TRACE_GAPS} gaps; "
          f"canon +{CANON_ADDED}/{CANON_AMENDED}/{CANON_SUPERSEDED}; E2 drift {E2_DRIFT}; captures {len(CAPS)}")
    print(f"git: {HEAD_BRANCH} {HEAD}; main {MAIN_HEAD} behind={MAIN_BEHIND}; product edits after {SUITE_TREE} outside main merge: none")
