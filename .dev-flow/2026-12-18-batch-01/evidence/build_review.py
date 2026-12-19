"""Builds the owner's review page of batch 8 (2026-12-18-batch-01, the notice tray and the Plan).

    python .dev-flow/2026-12-18-batch-01/evidence/build_review.py   -> ../review.html

Same shape as batch 7's builder (2026-12-17-batch-03/evidence/build_review.py). The frames are the
real-app captures (capture_batch8.py, captures/INDEX.md), linked relatively. The suite, the
per-increment review and mutant counts, the E5 fix, the kitty alignment check, the font coverage,
the trace, the canon, the E2 extraction and the Windows CI baseline are read from their evidence
files, never typed. The commit, the branch and whether product code changed after the captured tree
are read from git (read-only). Every linked file is checked to exist; a missing file or figure stops
the build. The owner's round note is checked against the round's verdict file when it is reachable.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B8 = HERE.parent                                   # .dev-flow/2026-12-18-batch-01 (the page lives here)
REPO = B8.parents[1]
B5_REL = "../2026-12-17-batch-01"
B56_PAGE = "../2026-12-17-batch-02/review.html"     # the page of batches 5 and 6 (its three open items)
ROUND = "2026-12-18-batch-8"
BRANCH = "feat/ux-a-batch8-plan"
INCS = ["incP0", "incP1", "incP2", "incP3"]
SCENES = ["plan-empty", "plan-typed", "plan-deadline", "plan-late", "plan-problem", "keep-outcome",
          "undo-outcome", "quit-question", "status-counter", "toast-clock-row", "toast-modal-row",
          "tray-panel", "help-keys"]
SIZES = ["196x62", "194x29", "80x24"]
# The owner's note in the plan round's verdict (prototypes/plan/verdict-2026-12-18.json), verbatim.
OWNER_NOTE = ("Vi que algunos screenshots aparecen desalineados los caracteres y mapas... esto espero sea sólo "
              "de la terminal utiliada para los screenshots y no un problema de la aplicación en si misma.")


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


# --------------------------------------------------------------------------- the batch-end record
END = text(B8 / "05-batch-end.md")
END_FLAT = flat(END)


def cells(row: str) -> list[str]:
    """A markdown table row split on unescaped pipes."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", row)[1:-1]]


def bmm(cell: str) -> tuple[int, int, int] | None:
    m = re.search(r"(\d+) B, (\d+) M.*?(\d+) m", cell)
    return tuple(map(int, m.groups())) if m else None


INC = {}
for inc in INCS:
    row = cells(find(r"^\| " + inc + r" \|.*$", END, f"{inc} row of 05-batch-end").group(0))
    e3, e5, mut = row[-4], row[-3], row[-2]
    final = re.match(r"(\d+)/(\d+)", mut)
    if not final:
        fail(f"{inc}: mutant cell {mut!r}")
    first = re.search(r"first pass (\d+)/(\d+)", mut)
    INC[inc] = {"e3": bmm(e3), "e3_raw": e3, "e5": bmm(e5), "killed": int(final.group(1)),
                "applicable": int(final.group(2)), "first": first.groups() if first else None}
    if INC[inc]["e5"] is None or (INC[inc]["e3"] is None and "P2's review" not in e3):
        fail(f"{inc}: E3/E5 cells {e3!r} / {e5!r}")
    if INC[inc]["killed"] != INC[inc]["applicable"]:
        fail(f"{inc}: {INC[inc]['killed']}/{INC[inc]['applicable']} applicable killed")

_mt = find(r"Mutants: \*\*(\d+) killed of (\d+)\*\*", END_FLAT, "mutant total")
MUT_K, MUT_T = map(int, _mt.groups())
if MUT_K != sum(INC[i]["killed"] for i in INCS):
    fail("the per-increment mutants do not add up to the batch total")
_rest = find(r"The rest: (\d+) equivalent.*?(\d+) removed with its dead guard.*?(\d+) n/a", END, "mutant rest",
             flags=re.S)
MUT_EQ, MUT_RM, MUT_NA = map(int, _rest.groups())
if MUT_K + MUT_EQ + MUT_RM + MUT_NA != MUT_T:
    fail("mutants: killed + equivalent + removed + n/a != total")

for n in range(1, 8):
    find(r"\*\*B8-" + str(n) + r"\b", END, f"backlog B8-{n}")
E4R = flat(text(B8 / "00-e4-rulings.md"))
KEY_MS, KEY_MS_LINUX = find(r"the (\d+) ms keystroke case \((\d+) ms on Linux\)", E4R, "keystroke timing").groups()
B84 = find(r"\*\*B8-4 \(E5-B8-2\):\*\* the Plan rebuilds its frame on every key: ([\d.]+) ms, (\d+) ms at (\d+) "
           r"projects", END_FLAT, "B8-4 figures").groups()

# --------------------------------------------------------------------------- E5
E5R = flat(text(B8 / "00-e5-rulings.md"))
E5_B, E5_M, E5_MIN = map(int, find(r"(\d+) BLOCKER, (\d+) MAJOR, (\d+) MINOR", E5R, "E5 counts").groups())
_perf = find(r"went\s+from\s+([\d.]+)\s+ms\s+to\s+([\d.]+)\s+ms,\s+against\s+a\s+([\d.]+)\s+ms\s+base", E5R, "E5-B8-1 repaint")
PERF_BEFORE, PERF_AFTER, PERF_BASE = _perf.groups()

# --------------------------------------------------------------------------- the full battery
SUITE = text(HERE / "full-suite-batch8.txt")
_tree = find(r"^tree: (\S+) (\w+)", SUITE, "suite tree")
SUITE_BRANCH, SUITE_TREE = _tree.groups()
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
_failed = re.findall(r"^FAILED (\S+)", SUITE, re.M)
PRE = [f for f in _failed if re.search(r"TC_2409|precommit_gate|AT_4656", f)]
if len(_failed) != FAILED or len(PRE) != FAILED or not PASSED:
    fail(f"suite: {len(_failed)} FAILED lines, {FAILED} counted, {len(PRE)} pre-existing")

# --------------------------------------------------------------------------- the kitty check and the PNG font
ALIGN = flat(text(HERE / "alignment-check.md"))
KITTY_VER = find(r"kitty (\d+\.\d+\.\d+) on", ALIGN, "kitty version").group(1)
_adv = find(r"Noto Sans Mono \(([\d.]+) px advance, measured\) against the export's ([\d.]+) px cells", ALIGN,
            "font advance")
ADV_NOTO, ADV_CELL = _adv.groups()
DRIFT_PX, DRIFT_CELLS = find(r"drifted up to about (\d+) px, about (\d+) cells", ALIGN, "drift").groups()
CMP = json.loads(text(HERE / "kitty" / "compare.json"))
RUNS = CMP["results"]
ROWS = sum(r["rows"] for r in RUNS)
ROWS_EQ = sum(r["rows_equal"] for r in RUNS)
GLYPHS = sum(r["watched_glyphs"] for r in RUNS)
GLYPHS_SAME = sum(g["same_column"] for g in CMP["glyph_tally"].values())
if ROWS_EQ != ROWS or GLYPHS_SAME != GLYPHS or any(r["moved_in_equal_rows"] for r in RUNS) or CMP["width_mismatches"]:
    fail(f"kitty: {ROWS_EQ}/{ROWS} rows, {GLYPHS_SAME}/{GLYPHS} glyphs, mismatches {CMP['width_mismatches']}")
KITTY_SCENES = sorted({r["scene"] for r in RUNS})
WIDTHS = len(CMP["widths"])
CTRL_SCENE = CMP["controls"]["cross_scene"]["rows_differing"]
CTRL_WIDE = CMP["controls"]["simulated_wide_bar_start"]["rows_with_moved_glyphs"]
if not (CTRL_SCENE and CTRL_WIDE):
    fail("kitty: a control did not fail")
_gl = [ln.split("\t") for ln in text(HERE / "captures" / "glyphs.txt").splitlines()[1:] if ln.strip()]
if not _gl or any(g[2] != "1" or g[3] != "DejaVu Sans Mono" or g[4] != "DejaVu Sans Mono" for g in _gl):
    fail("glyphs.txt: a glyph is not one cell or not covered by DejaVu Sans Mono")
GLYPH_SET = len(_gl)

# --------------------------------------------------------------------------- captures
CAPS = sorted((HERE / "captures").glob("*.png"))
_want = {f"{s}-{z}.png" for s in SCENES for z in SIZES}
if {p.name for p in CAPS} != _want:
    fail(f"captures: missing {sorted(_want - {p.name for p in CAPS})}, extra {sorted({p.name for p in CAPS} - _want)}")
if f"**{len(CAPS)} captures" not in text(HERE / "captures" / "INDEX.md"):
    fail("captures/INDEX.md does not state the capture count")

# --------------------------------------------------------------------------- trace, canon, E2, CI baseline
_tr = find(r"trace_check: (\d+) US, (\d+) active requirements .*?CANON, (\d+) gap", text(HERE / "batch-end-trace-check.txt"),
           "trace_check", last=True)
TRACE_US, TRACE_REQS, TRACE_GAPS = _tr.groups()
CANON_R = text(HERE / "batch-end-canon-report.md")
CANON_ADDED = find(r"Rows added: (\d+)", CANON_R, "canon added").group(1)
CANON_AMENDED = find(r"Rows amended: (\d+)", CANON_R, "canon amended").group(1)
CANON_SUPERSEDED = find(r"Rows superseded: (\d+)", CANON_R, "canon superseded").group(1)
E2_DRIFT = find(r"\*\*Result: (\d+) real drift\.\*\*", text(HERE / "batch-end-e2-extraction.md"), "E2 drift").group(1)
CI = {m.group(1): m.groups()[1:] for m in re.finditer(
    r"\| suite \(3\.12, (\w+)-latest\) \| (\d+) failed, (\d+) passed, (\d+) skipped",
    text(B8 / B5_REL / "evidence" / "ci-windows-baseline.md"))}
if set(CI) != {"ubuntu", "windows"}:
    fail("CI baseline rows not found")

# --------------------------------------------------------------------------- git (read-only)
HEAD = git("rev-parse", "--short", "HEAD")
HEAD_BRANCH = git("rev-parse", "--abbrev-ref", "HEAD")
MAIN_BEHIND = int(git("rev-list", "--count", "HEAD..main"))
CODE_AFTER = git("diff", "--name-only", SUITE_TREE, "HEAD", "--", "taskboard", "tests")
if HEAD_BRANCH != BRANCH or SUITE_BRANCH != BRANCH:
    fail(f"branch: HEAD on {HEAD_BRANCH}, suite on {SUITE_BRANCH}")
if CODE_AFTER:
    fail(f"product or test code changed after the suite and captures' tree {SUITE_TREE}: {CODE_AFTER.split()}")
_main_wt = next((ln.split(" ", 1)[1] for ln in git("worktree", "list", "--porcelain").splitlines()
                 if ln.startswith("worktree ")), None)
VERDICT = Path(_main_wt) / "prototypes" / "plan" / "verdict-2026-12-18.json" if _main_wt else None
VERDICT_CHECKED = False
if VERDICT and VERDICT.is_file():
    if json.loads(VERDICT.read_text(encoding="utf-8")).get("notas") != OWNER_NOTE:
        fail("the owner's note differs from the round's verdict file")
    VERDICT_CHECKED = True

# --------------------------------------------------------------------------- html helpers
LINKED: list[str] = []


def rel(path: str) -> str:
    """A path relative to the page; it must exist."""
    if not (B8 / path).resolve().is_file():
        fail(f"linked file missing: {path}")
    LINKED.append(path)
    return path


def link(path: str, label: str | None = None) -> str:
    return f'<a href="{rel(path)}"><code>{esc(label or path)}</code></a>'


def fig(path: str, cap: str) -> str:
    p = rel(path)
    return (f'<figure><a href="{p}"><img src="{p}" alt="{esc(re.sub("<[^>]+>", "", cap))}" loading="lazy"></a>'
            f"<figcaption>{cap}</figcaption></figure>")


def radio(name: str, opts, note: bool = False, default: str = "sin decidir") -> str:
    out = []
    for v in list(opts) + [default]:
        chk = " checked" if v == default else ""
        out.append(f'<label><input type="radio" name="{name}" value="{esc(v)}"{chk}> {esc(v)}</label>')
    if note:
        out.append(f'<input type="text" class="note-in" id="n_{name}" placeholder="notas">')
    return "".join(out)


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items) -> str:
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def card(anchor: str, title: str, body: str) -> str:
    return f'<section class="card" id="{anchor}"><h2>{title}</h2>{body}</section>'


def scene(name: str, title: str, cap: str, size_notes: dict[str, str] | None = None) -> str:
    """One scene at the owner's three sizes: 196x62 full width, then 194x29 and 80x24 side by side."""
    c = "evidence/captures/"
    notes = size_notes or {}
    label = {"196x62": "196×62 · pantalla completa", "194x29": "194×29 · media pantalla", "80x24": "80×24"}
    f = {z: fig(c + f"{name}-{z}.png", f"<b>{label[z]}</b>" + (f". {notes[z]}" if z in notes else "")) for z in SIZES}
    return (f'<div class="scene"><h3>{title} <span class="tag">{name}</span></h3><p>{cap}</p>{f["196x62"]}'
            f'<div class="grid2">{f["194x29"]}{f["80x24"]}</div></div>')


def changed(items) -> str:
    return '<div class="changed"><h4>Qué cambió desde la ronda</h4>' + ul(items) + "</div>"


def sev(t) -> str:
    return f"{t[0]} · {t[1]} · {t[2]}" if t else "—"


# --------------------------------------------------------------------------- the page
def build() -> str:
    c = "evidence/captures/"
    nav = ('<nav class="toc">' + " · ".join(f'<a href="#{a}">{t}</a>' for a, t in [
        ("capturas", "Tus capturas desalineadas"), ("p0", "P0 bandeja"), ("p1", "P1 motor"), ("p2", "P2 Plan"),
        ("p3", "P3 guardar"), ("saber", "Lo que tienes que saber"), ("resultados", "Resultados"),
        ("pendientes", "Pendientes"), ("windows", "Prueba en Windows"), ("abiertos56", "Abierto de 5 y 6"),
        ("decision", "Tu decisión")]) + "</nav>")

    bluf = f"""<p class="bluf"><b>El lote 8 quedó construido, revisado y corregido en la rama <code>{BRANCH}</code>
(<code>{HEAD}</code>): la bandeja de avisos (<kbd>y</kbd>) y el Plan (<kbd>p</kbd>), las dos variantes A que elegiste.</b>
Ningún aviso se pierde: cada uno se anuncia en una sola línea en la fila del reloj y se queda en la bandeja; el contador va
al final de la línea de estado, sin agregar filas. En el kanban, <kbd>p</kbd> sobre un proyecto sin etapas abre el Plan:
escribes los pasos, cada uno ve su barra en su misma fila, el tamaño que no pones sale de tus etapas terminadas
(<code>~</code>) y <kbd>ctrl+s</kbd> los vuelve etapas y tareas reales, con una sola <kbd>u</kbd> para deshacer. Nuevo
proyecto pasa a <kbd>Q</kbd>. <b>Resultado:</b> la batería completa corrió una vez: {PASSED:,} en verde y {FAILED} fallas,
las {FAILED} de siempre. Mutantes: todos los aplicables muertos en cada incremento ({MUT_K} de {MUT_T}; el resto son
equivalentes, código muerto que se quitó o no aplican). La revisión final encontró {E5_M} defecto mayor y ya está corregido. <b>Tus capturas
desalineadas eran del programa que convierte las capturas en imagen, no de la app:</b> en una terminal real (kitty),
{ROWS_EQ}/{ROWS} filas iguales y {GLYPHS:,} caracteres en su misma columna. <b>La decisión que necesito: push de la rama del
lote 8 y merge a <code>main</code>.</b> El CI de Windows corre con el push. No he hecho push. Abajo también te pido tu
visto bueno por incremento, qué hago con lo visto a 80×24, tu prueba en Windows Terminal y las tres preguntas que siguen
abiertas de los lotes 5 y 6.</p>"""
    if MAIN_BEHIND:
        bluf = bluf[:-4] + (f" <b>Antes del merge:</b> <code>main</code> tiene {MAIN_BEHIND} commits que esta rama no tiene; "
                            "hay que unirlos primero.</p>")

    # ---------------------------------------------------------------- (a) the capture worry
    kitty_grid = esc(text(HERE / "kitty" / "plan-typed-80x24.kitty.txt").rstrip("\n"))
    not_in_kitty = len(SCENES) - len(KITTY_SCENES)
    worry = card("capturas", "Tu duda sobre las capturas desalineadas", f"""
<blockquote>«{esc(OWNER_NOTE)}»<br><span class="note">— tus notas de la ronda del Plan y la bandeja</span></blockquote>
<p class="bluf"><b>Era el programa que convierte las capturas en imagen, no la app.</b> En una terminal real cada carácter
queda en la columna que la app calcula. Las {len(CAPS)} capturas de esta página ya salen con la fuente correcta.</p>
{ul([
    f"<b>La causa.</b> Las capturas son el SVG que exporta Textual, pasado a PNG con <code>rsvg-convert</code>. El SVG pide "
    f"la fuente Fira Code, que no está instalada, así que rsvg usó Noto Sans Mono: avanza {ADV_NOTO} px por carácter, contra "
    f"celdas de {ADV_CELL} px. Además tomó algunos caracteres de otra fuente e ignora las indicaciones de ancho del SVG. En "
    f"una fila de 196 celdas, el final se corría hasta unos {DRIFT_PX} px, unas {DRIFT_CELLS} celdas: por eso los puntos y "
    "las barras se veían fuera del eje.",
    f"<b>El arreglo.</b> Las capturas nuevas usan DejaVu Sans Mono y cada carácter se coloca en su propia celda, como lo "
    f"hace una terminal. DejaVu Sans Mono tiene los {GLYPH_SET} caracteres especiales que usan las capturas, en normal y en "
    f"negrita; no falta ninguno ({link('evidence/captures/glyphs.txt', 'glyphs.txt')}).",
    f"<b>La prueba en una terminal real.</b> kitty {KITTY_VER} corrió la app real (<code>python -m taskboard</code>) sobre "
    f"los mismos datos, en {len(RUNS)} corridas de {len(KITTY_SCENES)} escenas: todas a 196×62, y el Plan y la bandeja "
    f"también a 194×29 y 80×24. Se leyó la rejilla de celdas de kitty y se comparó con el cuadro de la app: <b>{ROWS_EQ}/{ROWS} filas "
    f"iguales</b> (solo se ocultó la hora del reloj), <b>{GLYPHS:,} caracteres vigilados en la misma columna</b> "
    "(<code>┆ ┣ ┫ ▲ ▼ ~ ┄ ·</code> y otros) y los "
    f"{WIDTHS} caracteres no ASCII miden lo mismo en la app y en kitty.",
    f"<b>Los dos controles fallan, como deben:</b> comparar kitty contra otra escena da {CTRL_SCENE} filas distintas, y "
    f"simular un <code>┣</code> de dos celdas mueve caracteres en {CTRL_WIDE} filas. O sea, la comparación sí detecta un "
    "desalineado.",
    f"<b>Lo que no cubre.</b> Es kitty en Linux, no Windows Terminal: <b>tu pasada en Windows Terminal al final es la "
    f"confirmación allá</b> (paso 2 de la prueba de abajo). {len(KITTY_SCENES)} de las {len(SCENES)} escenas corrieron en "
    f"kitty; las otras {not_in_kitty} usan los mismos caracteres.",
])}
<h3>Antes y después, la misma captura del lote 7</h3>
<p class="note">El mismo SVG del gantt de etapas, convertido como antes y como ahora (recorte de la izquierda, donde el
corrimiento todavía es chico). Fíjate en <code>STAGES(focused</code> pegado en el antes, y en los puntos y los bordes de las
barras, que en el antes se separan de las marcas del eje.</p>
<div class="grid2">{fig('evidence/png-font/batch7-stage-gantt-196x62-before.png', '<b>Antes:</b> Noto Sans Mono, sin colocar cada carácter.')}
{fig('evidence/png-font/batch7-stage-gantt-196x62-after.png', '<b>Después:</b> DejaVu Sans Mono, cada carácter en su celda.')}</div>
<h3>La captura y la rejilla real de kitty, lado a lado</h3>
<div class="grid2">{fig(c + 'plan-typed-80x24.png', '<b>La captura</b> del Plan a 80×24 (la imagen de esta página).')}
<figure><pre class="grid">{kitty_grid}</pre><figcaption><b>kitty, texto de su propia rejilla</b>
({link('evidence/kitty/plan-typed-80x24.kitty.txt', 'plan-typed-80x24.kitty.txt')}), la misma escena en la terminal real.
Solo cambia la hora.</figcaption></figure></div>
<p class="note">Detalle: {link('evidence/alignment-check.md')}, {link('evidence/kitty/compare.json')} y
{link('evidence/captures/INDEX.md')}.</p>""")

    # ---------------------------------------------------------------- per increment
    p0 = card("p0", "P0 · La bandeja de avisos", f"""
<p class="what">Ningún aviso se pierde. Cada aviso de la sesión (advertencias, rechazos, errores y los resultados de la línea
de estado) queda en la bandeja con su hora. El aviso emergente ya no es un recuadro: es <b>una línea</b> en el extremo libre de
la fila del reloj y se va a los 6 segundos; si la pantalla no tiene fila del reloj (por ejemplo, con la ayuda <kbd>?</kbd>
abierta), va en su última fila. El contador va al final de la línea de estado, en su misma fila:
<code>▲ 1 without follow-up · 3 new  y notices</code> (a 80 columnas, <code>▲1 · 3  y</code>). <kbd>y</kbd> abre el panel
<code>NOTICES</code> a la derecha (56 columnas desde 120; debajo de 120 ocupa todo el ancho): primero los bloqueos sin
seguimiento, luego los seguimientos que vencen hoy y al final los avisos, del más nuevo al más viejo. <kbd>↑</kbd>
<kbd>↓</kbd> recorren y <kbd>↵</kbd> te lleva al bloqueo o a la tarea, en cualquier tablero, con el panel abierto.
<kbd>y</kbd> o <kbd>esc</kbd> lo cierran. El recuadro de inicio del lote 7 desaparece: queda como el aviso de inicio, el
contador y el primer grupo de la bandeja.</p>
{changed([
    "<b>Igual a lo que elegiste:</b> panel a la derecha, la tecla <kbd>y</kbd> y el aviso de una línea en la fila del reloj.",
    "<b>Nuevo:</b> sin fila del reloj (un modal), el aviso va en la última fila de la pantalla. Solo se ve una línea de aviso "
    "a la vez, aunque haya pantallas encima.",
    "<b>Los resultados</b> (lo que dice la línea de estado tras tu propia acción) entran a la bandeja pero no suben el "
    "<code>new</code>: ya los viste en la línea de estado.",
    "<b>En cuanto la bandeja tiene algo</b>, resultados incluidos, aparece <code>y notices</code> y el texto de la línea de "
    "estado se angosta para dejarle lugar.",
    "<b>El aviso puede tapar</b> la fecha, la semana y las ciudades durante sus 6 segundos a 120 y 80 columnas; la hora, "
    "nunca.",
    "<b>Debajo de 120 columnas</b>, el panel se cierra antes de que actúe cualquier tecla del tablero.",
    "<b>Sin pista de <kbd>y</kbd> fuera de la pantalla principal:</b> en el Plan el contador no dice <code>y notices</code>, "
    "porque ahí <kbd>y</kbd> es texto.",
    "<b>Si el tablero de un aviso ya no está en tu lista</b>, el salto se rechaza con <code>… is no longer a listed board. "
    "Nothing was opened.</code> (una ley de pruebas prohíbe hablarte en segunda persona).",
])}
{scene("status-counter", "El contador en la línea de estado",
       "Después de la sesión de prueba, en el kanban. La línea de estado termina en <code>▲ 1 without follow-up · 3 new  y "
       "notices</code> y no usa otra fila: el último resultado, <code>Plan undone — …</code>, conserva el resto de la línea.",
       {"80x24": "El contador se reduce a <code>▲1 · 3  y</code>."})}
{scene("toast-clock-row", "Un aviso: una línea en la fila del reloj",
       "<kbd>F</kbd> hasta Portal Acme y <kbd>p</kbd>: el rechazo es <b>una</b> línea en la fila del reloj, <code>▌ ! Plan: "
       "Portal Acme already has stages: … · y</code>. Nada tapa el tablero.",
       {"80x24": "La línea tapa parte de la fecha; la hora queda a la vista."})}
{scene("toast-modal-row", "Un aviso con un modal abierto",
       "<kbd>?</kbd> (un modal sin fila del reloj) y luego un aviso: va en la última fila de la pantalla. <b>Este aviso es "
       "inyectado</b> con el propio <code>app.notify</code> de la app, porque ninguna tecla lanza un aviso dentro de un modal.")}
{scene("tray-panel", "El panel NOTICES (<kbd>y</kbd>)",
       "Después de la sesión, <kbd>y</kbd>: <code>WITHOUT FOLLOW-UP 1</code> (<code>▲ El proveedor no entrega la API de "
       "pagos  2d silent</code>, su responsable, etapa, proyecto y tablero, y <code>follow-up was due Wed Dec 16</code>), "
       "<code>FOLLOW-UP DUE TODAY 1</code> (<code>◇ Ambiente de QA caído</code>) y <code>THIS SESSION 5</code>, del más nuevo "
       "al más viejo. El <code>new</code> del contador desaparece: los avisos ya se vieron.",
       {"196x62": "A la derecha; el tablero sigue a la izquierda.", "80x24": "Debajo de 120 columnas ocupa todo el ancho."})}""")

    p1 = card("p1", "P1 · El motor del Plan", f"""
<p class="what">Lee lo que escribes, un paso por línea, y arma el plan. <code>Diseño</code> es una etapa;
<code>Desarrollo 3w</code> lleva tamaño (<code>3</code> o <code>3d</code> días hábiles, <code>2w</code> semanas);
<code>- Mockups</code> es una tarea de la etapa de arriba; <code>! QA</code> es solo; <code>| Integración</code> va junto a la
de arriba; <code>by mar 26</code> es la fecha límite. Un paso sin tamaño lo toma de tus etapas terminadas: la mediana de días
hábiles reales de las que comparten una palabra con su nombre, en cualquier tablero; si no hay, la mediana del tablero; si
tampoco, 3 días. Siempre lleva <code>~</code> y dice de dónde salió. Una etapa solo nunca se traslapa con otra solo del
tablero: espera (<code>┄</code>). Con fecha límite, el plan se acomoda hacia atrás; si no cabe, se planea desde hoy y dice
cuántos días hábiles faltan. No tiene pantalla propia: se ve en las capturas de P2.</p>
{changed([
    "<b>Tu «Fase 2»:</b> el último número de la línea es su tamaño (<code>Lanzamiento 2</code> = 2 días). Para dejar un "
    "número en el nombre, termina la línea en <code>~</code> (<code>Fase 2 ~</code>, tamaño del historial) o con un tamaño "
    "(<code>Fase 2 5d</code>). La pista en pantalla dice <code>Phase 2 ~</code>, en inglés.",
    "<b>La marca solo se guarda en el archivo del tablero</b> con cada etapa; en la ronda el prototipo la llevaba aparte.",
    "<b>Fechas guardadas en los extremos del calendario</b> (el año 1, el año 9999) se recortan o se omiten; el motor "
    "nunca truena por ellas.",
    "<b>Las búsquedas tienen tope:</b> hasta 520 días hábiles (unos dos años). Un hueco solo más allá de eso no se espera y "
    "el plan empieza hoy; solo pasaría con una etapa guardada de unos dos años.",
])}""")

    p2 = card("p2", "P2 · La vista del Plan", f"""
<p class="what">En el kanban (<kbd>4</kbd>), enfoca un proyecto sin etapas (<kbd>F</kbd>) o selecciona una de sus tarjetas,
y pulsa <kbd>p</kbd>. Escribes a la izquierda; la barra de cada línea sale en su misma fila, 120 ms después de tu última
tecla. Arriba, el fin del plan; bajo las líneas, lo que dice la línea del cursor (<code>▸</code>), el resumen
<code>PLAN</code>, <code>WHERE EACH ~ COMES FROM</code>, <code>THE BOARD IN THOSE WEEKS</code> y <code>HOW TO WRITE IT</code>.
<kbd>alt+1…6</kbd> le pone tamaño a la línea del cursor, <kbd>alt+0</kbd> lo devuelve a <code>~</code> y <kbd>alt+s</kbd> la
hace solo. <kbd>esc</kbd> cierra y el borrador espera durante la sesión: al volver con <kbd>p</kbd> sigue ahí.</p>
{changed([
    "<b><kbd>alt+1…9</kbd> pasó a <kbd>alt+1…6</kbd>:</b> Windows Terminal convierte <kbd>alt+7</kbd>…<kbd>alt+9</kbd> en "
    "caracteres.",
    "<b>Textos en inglés por las leyes de pruebas:</b> la pista dice <code>Phase 2 ~</code> (tu <code>Fase 2 ~</code> "
    "funciona igual) y la leyenda dice <code>~ from finished stages</code>, sin «your»; las pistas tampoco lo llevan.",
    "<b>Una línea mal escrita</b> muestra su problema en su propia fila (<code>? Not a date: …</code>) y la lectura dice "
    "<code>line 2 is not read: …</code>; lo demás se planea. <kbd>ctrl+s</kbd> no guarda mientras haya una.",
    "<b><kbd>p</kbd> sobre un proyecto con etapas, o en el gantt,</b> se rechaza con un aviso de una línea que dice qué hacer "
    "(ver «Un aviso: una línea en la fila del reloj» en P0).",
    "<b>A 194×29 y 80×24</b> el pie dice <code>… N more rows: a taller window shows every source</code>; la fuente de la "
    "línea del cursor siempre se ve arriba.",
    "<b>Con el Plan abierto</b>, el contador sigue visible pero sin <code>y notices</code>.",
])}
{scene("plan-empty", "El Plan vacío",
       "<kbd>F</kbd> hasta Portal Globex (3 tarjetas, sin etapas) y <kbd>p</kbd>: el título <code>◆ PLAN · Portal Globex · 3 "
       "tasks, no stages</code>, la pista <code>← type the project's stages, one per line — no dates, no sizes needed</code> y, "
       "si caben, las pistas de <code>HOW TO WRITE IT</code>.")}
{scene("plan-typed", "El plan de la ronda, tecleado",
       "El texto de la ronda, tecla por tecla. Cada línea lleva su chip y su barra en su fila: <code>~9d</code>, "
       "<code>~11d</code>, <code>15d</code>, <code>~13d</code>, <code>~5d !</code>, <code>~10d</code>, <code>2d</code>; las "
       "tareas dicen <code>task</code>. El QA solo espera <code>┄┄┄</code> 3 días hábiles al QA de App móvil. Debajo: "
       "<code>PLAN</code>, <code>WHERE EACH ~ COMES FROM</code> (las medianas y de qué etapas salen) y <code>THE BOARD IN "
       "THOSE WEEKS</code>.",
       {"80x24": "<code>Lanzamiento 2</code> (2 días) mide una celda y dibuja solo su <code>┫</code>."})}
{scene("plan-deadline", "Con fecha límite que cabe",
       "<code>by mar 26</code>: el plan se acomoda hacia atrás desde la fecha. Sale la columna <code>▼</code> y la fila de la "
       "fecha límite: <code>deadline Fri Mar 26 · fits</code> y <code>start by Tue Jan 12 (15 wd from today)</code>.",
       {"80x24": "El chip de la fecha límite se corta a <code>deadli…</code>."})}
{scene("plan-late", "Con fecha límite que no cabe",
       "<code>by feb 26</code>: no cabe, así que se planea desde hoy: <code>▲ 7 wd short · it needed to start Wed Dec 9 · "
       "from today it ends Tue Mar 9</code>, y el encabezado dice <code>▲ 7 wd past the deadline</code>.")}
{scene("plan-problem", "Una línea mal escrita",
       "<code>Diseño</code> / <code>by banana</code>: la línea 2 tiene su problema en su propia fila, <code>? Not a date: "
       "deadline \"banana\" — …</code>, y la lectura dice <code>line 2 is not read: …</code>. Lo demás se planea.")}""")

    p3 = card("p3", "P3 · Guardar, deshacer, salir y <kbd>Q</kbd>", f"""
<p class="what"><kbd>ctrl+s</kbd> crea las etapas y sus tareas (fechadas con su etapa) en un solo paso, y el Plan cierra sobre
el gantt de etapas del proyecto. <kbd>u</kbd> deshace todo el guardado de una vez. Con fecha límite, la fecha del proyecto pasa
a ser esa fecha solo si no tenía una; si ya tenía, se queda y la línea de estado lo dice. Si el texto tiene un problema o no
tiene etapas, <kbd>ctrl+s</kbd> no guarda nada y dice por qué. Nuevo proyecto pasa a <kbd>Q</kbd>. Mientras un borrador del Plan
espera, <kbd>q</kbd> pregunta antes de salir, también cuando sales desde la captura (<kbd>n</kbd>).</p>
{changed([
    "<b>Tus dos respuestas de la apertura del lote:</b> la fecha límite pasa a la fecha del proyecto solo si no tenía "
    "(<kbd>u</kbd> la devuelve vacía), y salir pregunta solo si hay un borrador.",
    "<b>La captura ya no pierde el borrador:</b> antes, salir desde la captura guardaba la nota y cerraba sin preguntar. Se "
    "encontró en las pruebas y se corrigió con la prueba primero.",
    "<b>Deshacer ya tiene captura</b> (en la ronda no la había).",
    "<b>P3 nació de partir P2</b> en dos (la vista y el guardado), porque P2 ya pasaba del tamaño máximo de un incremento.",
])}
{scene("keep-outcome", "Guardar: <kbd>ctrl+s</kbd>",
       "El plan tecleado y <kbd>ctrl+s</kbd>: el Plan cierra sobre el gantt de etapas enfocado en Portal Globex, que ahora tiene "
       "7 etapas y 2 tareas. La línea de estado: <code>Portal Globex: 7 stages and 2 tasks planned · plan finish Tue Mar 9 · u "
       "undo</code>.")}
{scene("undo-outcome", "Deshacer: <kbd>u</kbd>",
       "Luego <kbd>u</kbd>: etapas y tareas se van en un solo paso: <code>Plan undone — 7 stages and 2 tasks removed from "
       "Portal Globex</code>.")}
{scene("quit-question", "Salir con un borrador esperando",
       "El plan tecleado, <kbd>esc</kbd> (el borrador espera) y <kbd>q</kbd>: <code>A plan draft waits for Portal Globex — quit "
       "anyway?</code>, con <code>y quit  n / esc cancel  ⇥ the buttons</code>.")}
{scene("help-keys", "La ayuda: <kbd>p</kbd>, <kbd>Q</kbd> y <kbd>y</kbd>",
       "<kbd>?</kbd> en el kanban: la línea <code>Global</code> lista <code>p Plan</code>, <code>Q New proj</code> y "
       "<code>y Notices</code>.",
       {"80x24": "La columna <code>Legend</code> se corta con <code>…</code>."})}""")

    shots_note = (f'<p class="note">Las {len(CAPS)} capturas son de la app real, con los datos de prueba de la ronda (tres '
                  "tableros, hoy fijo en el viernes 18 de diciembre, el bloqueo sin seguimiento y el que vence hoy), "
                  f"tomadas del código final (<code>{SUITE_TREE}</code>; después solo cambiaron registros). Cada escena "
                  "comprueba lo que dice su pie. Están a tus tres tamaños; cada imagen enlaza a su tamaño completo. "
                  f"Índice: {link('evidence/captures/INDEX.md')}. La ronda que viste: "
                  "<code>prototypes/plan/round.html</code> en tu copia principal (no está en la rama).</p>")

    # ---------------------------------------------------------------- (b) what he must know
    know = card("saber", "Lo que tienes que saber", ol([
        "<b>La barra de teclas dice <kbd>alt+1…6</kbd>:</b> Windows Terminal convierte <kbd>alt+7</kbd>…<kbd>alt+9</kbd> en "
        "caracteres.",
        "<b>La pista dice <code>Phase 2 ~</code></b> (la interfaz va en inglés); tu <code>Fase 2 ~</code> funciona igual.",
        "<b><kbd>p</kbd> es Plan y <kbd>Q</kbd> es New project</b> (con Bloq Mayús, <kbd>q</kbd> y <kbd>Q</kbd> se cruzan; por "
        "eso salir pregunta).",
        "<b>La bandeja está en <kbd>y</kbd>;</b> el contador va en la misma fila de la línea de estado y los avisos son una "
        "línea en la fila del reloj, o en la última fila de un modal.",
        "<b>Debajo de 120 columnas</b> el panel toma todo el ancho y se cierra antes de cualquier tecla del tablero.",
        "<b>No hay pista de <kbd>y</kbd> fuera de la pantalla principal</b> (en el Plan, <kbd>y</kbd> es texto).",
        "<b><kbd>alt+s</kbd> no le quita el solo a <code>! by …</code> ni a <code>! - …</code>:</b> sin su <code>!</code> "
        "serían fecha límite o tarea; edita esa línea a mano.",
        "<b>La fecha límite pasa a ser la fecha del proyecto solo si no tenía;</b> <kbd>u</kbd> la devuelve vacía.",
        "<b>Salir pregunta mientras espera un borrador del Plan,</b> también cuando sales desde la captura.",
        "<b>Los rechazos del salto dicen «a listed board»:</b> <code>… is no longer a listed board. Nothing was "
        "opened.</code>",
        "<b>A 80×24:</b> una etapa de 2 días dibuja un <code>┫</code> solo, el chip de fecha límite dice "
        "<code>deadli…</code> y la columna <code>Legend</code> de la ayuda se corta. Tú decides abajo si se queda o se "
        "corrige en el lote 9.",
    ]) + '<p class="note"><b>Fuera de este lote:</b> volver a planear un proyecto que ya tiene etapas, <code>from '
        "&lt;día&gt;</code>, los tamaños de tres puntos, el Plan dentro de la lente <kbd>#</kbd>, guardar la bandeja y los "
        "borradores entre sesiones, y el ratón en el Plan.</p>")

    # ---------------------------------------------------------------- (c) results
    names = {"incP0": "P0 · bandeja", "incP1": "P1 · motor", "incP2": "P2 · vista del Plan", "incP3": "P3 · guardar"}
    rows = ""
    for i in INCS:
        d = INC[i]
        first = f" (primera pasada {d['first'][0]}/{d['first'][1]})" if d["first"] else ""
        e3 = sev(d["e3"]) if d["e3"] else "con la de P2 (se partió de ella)"
        rows += (f"<tr><th>{names[i]}</th><td>{d['killed']}/{d['applicable']}{first}</td><td>{e3}</td>"
                 f"<td>{sev(d['e5'])}</td><td>{link(i + '/04-validation.md', '04-validation')}</td></tr>")
    results = card("resultados", "Resultados", f"""<table><thead><tr><th></th><th>Mutantes aplicables muertos</th>
<th>Revisión de diseño (E3): bloq. · may. · men.</th><th>Revisión final (E5): bloq. · may. · men.</th><th>Validación</th></tr>
</thead><tbody>{rows}</tbody></table>
<p class="note">Un mutante es una falla sembrada a propósito en el código; si alguna prueba falla, el mutante «muere». Lote 8:
{MUT_K} de {MUT_T}; los otros {MUT_T - MUT_K}: {MUT_EQ} equivalentes (no cambiaban el comportamiento), {MUT_RM} cuyo código
muerto se quitó y {MUT_NA} que no aplican aquí (uno corre solo en Windows). En E5 una misma observación puede contar en dos
incrementos.</p>"""
        + ul([
            f"<b>Batería completa, una sola vez</b> ({link('evidence/full-suite-batch8.txt')}, en <code>{SUITE_TREE}</code>, "
            f"Linux, {GROUPS} grupos en paralelo): <b>{PASSED:,} en verde, {FAILED} fallas</b>, {SKIPPED} omitidas. Las "
            f"{FAILED} fallas son las de siempre en Linux: TC-2409, AT-4656 (pasa en el CI de Windows) y la del gancho de git "
            "de esta copia. Ninguna falla nueva, así que no hubo pasada correctiva.",
            f"<b>Revisión final (E5): {E5_B} bloqueantes, {E5_M} mayor, {E5_MIN} menores.</b> El mayor (E5-B8-1): la bandeja "
            f"recontaba los bloqueos en cada repintado. Ahora solo recuenta cuando el tablero cambia: mover el cursor en un "
            f"tablero de prueba de 20 proyectos con 20 bloqueos abiertos cada uno bajó de {PERF_BEFORE} ms a {PERF_AFTER} ms "
            f"(sin ningún recuento, {PERF_BASE} ms). Corregido con la prueba primero, igual que cuatro menores; dos menores van a pendientes.",
            f"<b>Las capturas:</b> {len(CAPS)} ({len(SCENES)} escenas × 3 tamaños) y cada una comprueba su pie; en kitty, "
            f"{ROWS_EQ}/{ROWS} filas y {GLYPHS:,} caracteres en su columna.",
            f"<b>Trazabilidad</b> ({link('evidence/batch-end-trace-check.txt')}): {TRACE_GAPS} huecos en {TRACE_REQS} "
            f"requisitos de {TRACE_US} historias. <b>Canon</b> ({link('evidence/batch-end-canon-report.md')}): "
            f"+{CANON_ADDED} filas, {CANON_AMENDED} enmendadas, {CANON_SUPERSEDED} reemplazadas (el recuadro de inicio del "
            f"lote 7). <b>Código contra diseño (E2)</b> ({link('evidence/batch-end-e2-extraction.md')}): {E2_DRIFT} desvíos.",
            f"<b>CI de Windows: corre después del push.</b> Esta rama no ha pasado por el CI. La línea base en "
            f"<code>main</code> ({link(B5_REL + '/evidence/ci-windows-baseline.md')}): Windows {CI['windows'][0]} fallas "
            f"(AT-2601 ×2, que también falla en Linux) y {int(CI['windows'][1]):,} en verde. Ahí también se miden los "
            f"tiempos del Plan en Windows ({KEY_MS} ms por tecla como máximo; en Linux, {KEY_MS_LINUX} ms).",
            f"<b>Registro completo:</b> {link('05-batch-end.md')}.",
        ]))

    # ---------------------------------------------------------------- (d) backlog
    backlog = card("pendientes", "Pendientes (backlog)", ul([
        "<b>B8-1.</b> Un aviso con marcado que no se puede leer hace tronar el aviso del propio Textual. Ya existía; todos los "
        "avisos actuales están protegidos.",
        "<b>B8-2.</b> El primer resultado de la sesión se mide antes de que aparezca <code>y notices</code>, así que puede "
        "cortarse.",
        "<b>B8-3.</b> Un FIFO registrado como tablero antes de abrir bloquea la pantalla de inicio. Ya existía; Windows no "
        "tiene FIFOs así.",
        f"<b>B8-4.</b> El Plan rehace su cuadro en cada tecla: {B84[0]} ms, {B84[1]} ms con {B84[2]} proyectos (dentro de "
        "los 50 ms por tecla).",
        "<b>B8-5.</b> Deshacer un guardado del Plan escribe el archivo sin la escritura atómica, como todos los deshacer de "
        "hoy.",
        "<b>B8-6.</b> El motor truena con un hueco solo en el primer día posible si se le llama directo; los datos reales no "
        "llegan ahí.",
        "<b>B8-7.</b> A 40×12 las barras del Plan se doblan en vez de cortarse (debajo de tu mínimo de 80×24).",
    ]) + f'<p class="note">Los pendientes técnicos de registro (anclas de mutantes, filas viejas del canon y otros) están en '
         f"{link('05-batch-end.md')} § Backlog.</p>")

    # ---------------------------------------------------------------- Windows pass
    windows = card("windows", "Tu prueba en Windows Terminal (unos 15 minutos, después del push)", ol([
        f"<code>git fetch</code> y <code>git checkout {BRANCH}</code>; abre <code>taskboard</code>. Si prefieres, usa un "
        "tablero de prueba.",
        "<b>Alineación:</b> en el Plan y en el gantt de etapas, los <code>┆</code> del eje, los <code>┣ ┫</code> de las barras "
        "y la columna <code>▼</code> quedan en su columna, como en kitty.",
        "<kbd>y</kbd> abre y cierra el panel; <kbd>↑</kbd> <kbd>↓</kbd> recorren; <kbd>↵</kbd> sobre un bloqueo de otro "
        "tablero salta allá y el panel sigue abierto.",
        "Un aviso sale como una línea en la fila del reloj; con <kbd>?</kbd> abierto, en la última fila.",
        "El contador y <code>y notices</code> van en la fila de la línea de estado; la franja de abajo sigue con 3 filas.",
        "En el kanban, <kbd>F</kbd> a un proyecto sin etapas y <kbd>p</kbd>: el Plan abre y, al escribir, se dibujan las "
        "barras.",
        "<kbd>alt+1</kbd>…<kbd>alt+6</kbd>, <kbd>alt+0</kbd> y <kbd>alt+s</kbd> cambian la línea del cursor "
        "(<kbd>alt+7</kbd>…<kbd>alt+9</kbd> escriben caracteres, a propósito).",
        "<code>~</code> se escribe con tu teclado (en algunas distribuciones en español es tecla muerta; si no sale, anótalo).",
        "<kbd>ctrl+s</kbd> guarda; <kbd>u</kbd> deshace todo el guardado; la fecha del proyecto solo cambia si estaba vacía.",
        "<kbd>Q</kbd> abre New project; con un borrador esperando, <kbd>q</kbd> pregunta; con Bloq Mayús, <kbd>q</kbd> y "
        "<kbd>Q</kbd> se cruzan.",
        "Abre un tablero de <code>G:\\My Drive</code> con <code>taskboard --open</code> escribiendo la ruta con otras "
        "mayúsculas o con <code>/</code>: es el mismo tablero (el borrador del Plan y el salto de la bandeja lo encuentran).",
        "Si algo falla, anota el número del paso en las notas de abajo.",
    ]))

    # ---------------------------------------------------------------- open items of batches 5 and 6
    open56 = card("abiertos56", "Lo que sigue abierto de los lotes 5 y 6", ul([
        "<b>La línea de estado ocupa una fila propia.</b> A 194×29 el tablero tiene una fila menos. La alternativa es "
        "compartir la fila del reloj. Ten en cuenta que desde este lote esa fila propia también lleva el contador de la "
        "bandeja, y la fila del reloj lleva el aviso de una línea: si eliges compartir, hay que acomodar los dos.",
        "<b>Las etiquetas de <kbd>w</kbd>/<kbd>W</kbd> siguen diciendo <code>Week later</code> / <code>Week earlier</code></b> "
        "y obligan a desplazar la ayuda <kbd>?</kbd> a 80×24. La propuesta era <code>Week+</code> / <code>Week−</code>, como "
        "<code>Phase+</code> / <code>Phase−</code>. «como está» las deja; «cambiar» las pasa a <code>Week+</code> / "
        "<code>Week−</code> (u otra cosa que escribas).",
        "<b>Carriles (<kbd>1</kbd>) sigue ordenando por presión;</b> tu orden con <kbd>K</kbd>/<kbd>J</kbd> solo desempata. "
        "«cambiar» = que Carriles siga el orden del archivo, como el kanban y el gantt.",
    ]) + f'<p class="note">La página de esos lotes: {link(B56_PAGE)}.</p>')

    # ---------------------------------------------------------------- (e) the form
    incs = [("p0", "P0 · bandeja de avisos"), ("p1", "P1 · motor del Plan"), ("p2", "P2 · vista del Plan"),
            ("p3", "P3 · guardar, deshacer, salir y Q")]
    fields = "".join(f"<fieldset><legend>{esc(label)}</legend>{radio(key, ['Aprobado', 'Objeción (notas)'], note=True)}"
                     "</fieldset>" for key, label in incs)
    form = f"""<section class="card" id="decision"><h2>Tu decisión</h2><form id="f">{fields}
<fieldset><legend>Lo visto a 80×24 (┫ solo, deadli…, Legend cortada)</legend>{radio('obs80', ['déjalo', 'corrígelo en el lote 9'])}</fieldset>
<fieldset><legend>Push</legend>{radio('push', ['push de la rama del lote 8 y merge a main', 'todavía no'])}</fieldset>
<fieldset><legend>Prueba en Windows Terminal</legend>{radio('win', ['aún no', 'ya probé (notas)'], note=True)}</fieldset>
<fieldset><legend>Lotes 5 y 6 · línea de estado en fila propia</legend>{radio('statusrow', ['como está', 'cambiar (notas)'], note=True)}</fieldset>
<fieldset><legend>Lotes 5 y 6 · Week later / Week earlier → Week+ / Week−</legend>{radio('week', ['como está', 'cambiar (notas)'], note=True)}</fieldset>
<fieldset><legend>Lotes 5 y 6 · orden de Carriles</legend>{radio('lanes', ['como está', 'cambiar (notas)'], note=True)}</fieldset>
<label class="notes">Notas libres<textarea id="gn" rows="4"></textarea></label>
<p><button type="button" class="primary" id="exp">Exportar respuestas</button> <span id="msg"></span></p>
<textarea id="out" rows="10" hidden></textarea></form></section>"""

    keys = [[k, label.split(" · ")[0]] for k, label in incs] + [
        ["obs80", "80x24"], ["push", "push"], ["win", "prueba Windows"], ["statusrow", "5-6 línea de estado"],
        ["week", "5-6 Week+/Week−"], ["lanes", "5-6 Carriles"]]
    keys_js = ",".join(f"['{k}','{esc(v)}']" for k, v in keys)
    script = """<script>
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
function note(n){var e=document.getElementById('n_'+n);return e?e.value.trim():''}
document.getElementById('exp').addEventListener('click',function(){
 var keys=[""" + keys_js + """];
 var o={round:'""" + ROUND + """',batch:'""" + B8.name + """'};var lines=['REVISION """ + ROUND + """'];
 keys.forEach(function(k){var v=val(k[0]);o[k[0]]=v;var t=k[1]+': '+v;var nn=note(k[0]);
  if(nn){o[k[0]+'_notas']=nn;t+=' — '+nn}lines.push(t)});
 o.notas=document.getElementById('gn').value.trim();lines.push('NOTAS: '+(o.notas||'(ninguna)'));
 var txt=lines.join('\\n')+'\\n\\n'+JSON.stringify(o);var out=document.getElementById('out');out.value=txt;
 var msg=document.getElementById('msg');function fb(){out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fb)}else fb();});
</script>"""
    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.25rem;margin-top:0}h3{font-size:1.05rem;color:#c5ccd3;margin:1.2rem 0 .3rem}
h4{font-size:.95rem;color:#c5ccd3;margin:.2rem 0}
a{color:#7cc4fa}.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.7rem 1rem;border-radius:4px}
.toc{font-size:.92rem;color:#9aa4af;margin:.5rem 0 1rem}
.note{color:#9aa4af;font-size:.95rem}.what{margin-top:0}
.changed{background:#1a1f27;border-left:4px solid #7cc4fa;padding:.4rem 1rem;border-radius:4px;margin:.8rem 0}
.scene{border-top:1px solid #2a313a;margin-top:1rem}.tag{font:12px ui-monospace,Menlo,monospace;color:#9aa4af;margin-left:.4rem}
blockquote{margin:.5rem 0;padding:.5rem 1rem;border-left:4px solid #9aa4af;background:#1a1f27;font-style:italic}
code,kbd{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
kbd{border:1px solid #3a434e;border-radius:3px;padding:0 .25rem;background:#1d232b}
figure{margin:.8rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
.grid2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:1rem;align-items:start}
@media (max-width:900px){.grid2{grid-template-columns:1fr}}
pre.grid{font:11px/1.25 "DejaVu Sans Mono",ui-monospace,Menlo,monospace;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a;
border-radius:6px;padding:.5rem;margin:0;overflow:auto;white-space:pre}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #2a313a;padding:.35rem .5rem;text-align:left;vertical-align:top}
thead th{background:#1d232b}tbody th{color:#c5ccd3;font-weight:600;width:18%}
li{margin:.35rem 0}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.5rem 0}legend{color:#c5ccd3}label{margin-right:1rem;display:inline-block}
input.note-in{width:100%;margin-top:.3rem;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a;padding:.25rem .4rem}
textarea{width:100%;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a}.notes{display:block}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.5rem 1rem;border-radius:6px;font-weight:600;cursor:pointer}
</style>"""
    body = ("<h1>Lote 8 · la bandeja de avisos y el Plan</h1>" + bluf + nav + worry + shots_note + p0 + p1 + p2 + p3
            + know + results + backlog + windows + open56 + form)
    return (f"<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content=\"width=device-width\">"
            f"<title>Revisión · lote 8</title>{css}<body>{body}{script}</body></html>")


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
        if not (B8 / target).resolve().is_file():
            fail(f"page links a missing file: {target}")


if __name__ == "__main__":
    page = build()
    check_links(page)
    out = B8 / "review.html"
    out.write_text(page, encoding="utf-8")
    imgs = re.findall(r'<img src="([^"]+)"', page)
    print(out)
    print(f"linked files: {len(set(LINKED))}, all present; images: {len(imgs)} ({len(set(imgs))} distinct)")
    for i in INCS:
        d = INC[i]
        print(f"{i}: mutants {d['killed']}/{d['applicable']} (first {d['first']}); E3 {d['e3'] or d['e3_raw']} E5 {d['e5']}")
    print(f"mutants {MUT_K}/{MUT_T}: {MUT_EQ} equivalent, {MUT_RM} removed, {MUT_NA} n/a")
    print(f"suite on {SUITE_TREE}: {PASSED} passed, {FAILED} failed ({len(PRE)} pre-existing), {SKIPPED} skipped, {GROUPS} groups")
    print(f"E5: {E5_B}/{E5_M}/{E5_MIN}; repaint {PERF_BEFORE} -> {PERF_AFTER} ms (base {PERF_BASE})")
    print(f"kitty {KITTY_VER}: {len(RUNS)} runs, {len(KITTY_SCENES)} scenes, rows {ROWS_EQ}/{ROWS}, glyphs {GLYPHS_SAME}/{GLYPHS}, "
          f"widths {WIDTHS}, controls {CTRL_SCENE}/{CTRL_WIDE}; font set {GLYPH_SET}; drift {DRIFT_PX} px")
    print(f"trace: {TRACE_US} US, {TRACE_REQS} reqs, {TRACE_GAPS} gaps; canon +{CANON_ADDED}/{CANON_AMENDED}/{CANON_SUPERSEDED}; "
          f"E2 drift {E2_DRIFT}; captures {len(CAPS)}")
    print(f"git: {HEAD_BRANCH} {HEAD}; main commits not in HEAD: {MAIN_BEHIND}; code after {SUITE_TREE}: none")
    print(f"owner note checked against the round verdict: {VERDICT_CHECKED} ({VERDICT})")
