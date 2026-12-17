"""Builds the owner's review page of batches 5 and 6 (2026-12-17-batch-01 and 2026-12-17-batch-02),
which close together on the integration branch `integ/batch5-batch6`.

    python .dev-flow/2026-12-17-batch-02/evidence/build_review.py   -> ../review.html

The frames are the real-app captures of each batch (capture_batch5.py, capture_batch6.py), linked
relatively. The mutants, the review counts, the suite, the corrective pass, the canon, the E2
extraction, the trace and the Windows CI baseline are read from their evidence files, never typed.
Every linked file is checked to exist; a missing one stops the build.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B6 = HERE.parent                                   # .dev-flow/2026-12-17-batch-02 (the page lives here)
B5 = B6.parent / "2026-12-17-batch-01"
ROUND = "2026-12-17-batches-5-6"
B5_REL = "../2026-12-17-batch-01"


def fail(msg: str) -> None:
    sys.exit(f"build_review: {msg}")


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def text(p: Path) -> str:
    if not p.is_file():
        fail(f"missing evidence file {p}")
    return p.read_text(encoding="utf-8")


def find(pattern: str, s: str, what: str, last: bool = False) -> re.Match:
    ms = list(re.finditer(pattern, s, re.M))
    if not ms:
        fail(f"no match for {what}: {pattern}")
    return ms[-1] if last else ms[0]


# --------------------------------------------------------------------------- figures from evidence
VERDICT = (re.compile(r"^\s*(\S+?)(?: \[[^\]]+\])?: (KILLED|SURVIVED|TIMEOUT|NO-TESTS)\b"),
           re.compile(r"^(NC-\S+)\s+\S+\s+\S+\s+(KILLED|SURVIVED|TIMEOUT|NO-TESTS)\s*$"))


def mutants(batch: Path, inc: str) -> tuple[int, int]:
    """(killed, total) after the ruled re-runs: the last verdict of each mutant id wins."""
    s = text(batch / inc / "evidence" / f"e4-{inc}-mutants.txt")
    total = int(find(r"mutant-run: (\d+) mutants", s, f"{inc} mutant count").group(1))
    last: dict[str, str] = {}
    for line in s.splitlines():
        for rx in VERDICT:
            m = rx.match(line)
            if m:
                last[m.group(1)] = m.group(2)
                break
    if len(last) != total:
        fail(f"{inc}: {len(last)} mutant ids read, transcript says {total}")
    return sum(v == "KILLED" for v in last.values()), total


def severities(rulings: Path) -> dict[str, tuple[int, int, int]]:
    """The BLOCKER/MAJOR/MINOR table of a rulings file, per increment."""
    s = text(rulings)
    return {"inc" + m.group(1): (int(m.group(2)), int(m.group(3)), int(m.group(4)))
            for m in re.finditer(r"^\| ([TS]\d) \| (\d+) \| (\d+) \| (\d+) \|", s, re.M)}


def canon(batch: Path) -> tuple[int, int]:
    s = text(batch / "evidence" / "batch-end-canon-report.md")
    return (int(find(r"Rows added: (\d+)", s, "canon added").group(1)),
            int(find(r"Rows amended: (\d+)", s, "canon amended").group(1)))


def e2(batch: Path) -> tuple[int, int]:
    """(findings, drift after the rulings)."""
    s = text(batch / "evidence" / "batch-end-e2-extraction.md")
    findings = int(find(r"findings=(\d+) parse_failures=0", s, "E2 summary").group(1))
    m = re.search(r"REAL DRIFT: (\d+)", s)
    if m:
        return findings, int(m.group(1))
    flagged = int(find(r"Drift count: \*\*(\d+)\*\*", s, "E2 drift count").group(1))
    ruled = 'R-BE-5, the two "REAL DRIFT" lines, accepted. Not drift.' in s
    if not ruled or flagged != 2:
        fail("batch 6 E2: the conductor's not-drift ruling on the flagged lines is missing")
    return findings, 0


INCS5 = ["incT1", "incT2", "incT3", "incT4"]
INCS6 = ["incS1", "incS2", "incS3"]
MUT = {i: mutants(B5, i) for i in INCS5} | {i: mutants(B6, i) for i in INCS6}
E5 = severities(B5 / "00-e5-rulings.md") | severities(B6 / "00-e5-rulings.md")
CANON5, CANON6 = canon(B5), canon(B6)
E2_5, E2_6 = e2(B5), e2(B6)

SUITE = text(HERE / "full-suite-integ56-first.txt")
_sm = find(r"(\d+) failed, (\d+) passed, (\d+) skipped in [\d.]+s \(([\d:]+)\)", SUITE, "suite totals", last=True)
FAILED, PASSED, SKIPPED, DURATION = _sm.group(1), _sm.group(2), _sm.group(3), _sm.group(4)
_failed = re.findall(r"^FAILED (\S+)", SUITE, re.M)
PRE = [f for f in _failed if re.search(r"TC_2409|precommit_gate|AT_4656", f)]
REBASED = [f for f in _failed if f not in PRE]
FIXES = text(HERE / "batch-end-fixes.md")
for f in REBASED:
    if f.split("::")[1].split("[")[0] not in FIXES:
        fail(f"{f} failed in the full suite but batch-end-fixes.md does not name it")
if len(_failed) != int(FAILED) or len(PRE) != 3:
    fail(f"suite: {len(_failed)} FAILED lines, {len(PRE)} pre-existing")
_fx = find(r"^(\d+) passed, (\d+) skipped in", FIXES, "corrective pass final run", last=True)
FIX_PASSED, FIX_SKIPPED = _fx.group(1), _fx.group(2)

_tr = find(r"trace_check: (\d+) US, (\d+) active requirements .*?(\d+) gap", text(HERE / "batch-end-trace-check.txt"),
           "trace_check", last=True)
TRACE_US, TRACE_REQS, TRACE_GAPS = _tr.groups()

CI = {m.group(1): m.groups()[1:] for m in re.finditer(
    r"\| suite \(3\.12, (\w+)-latest\) \| (\d+) failed, (\d+) passed, (\d+) skipped", text(B5 / "evidence" / "ci-windows-baseline.md"))}
if set(CI) != {"ubuntu", "windows"}:
    fail("CI baseline rows not found")

INTEG = find(r"^(\d+) passed, (\d+) skipped in", text(HERE / "integ-batch5-batch6.md"), "integration run", last=True)


def mut_sum(incs) -> tuple[int, int]:
    return sum(MUT[i][0] for i in incs), sum(MUT[i][1] for i in incs)


def sev_sum(incs) -> tuple[int, int, int]:
    return tuple(sum(E5[i][k] for i in incs) for k in range(3))  # type: ignore[return-value]


# --------------------------------------------------------------------------- html helpers
LINKED: list[str] = []


def rel(path: str) -> str:
    """A path relative to the page; it must exist."""
    if not (B6 / path).resolve().is_file():
        fail(f"linked file missing: {path}")
    LINKED.append(path)
    return path


def link(path: str, label: str | None = None) -> str:
    return f'<a href="{rel(path)}"><code>{esc(label or path)}</code></a>'


def fig(path: str, cap: str) -> str:
    p = rel(path)
    return (f'<figure><a href="{p}"><img src="{p}" alt="{esc(cap)}" loading="lazy"></a>'
            f"<figcaption>{cap}</figcaption></figure>")


def radio(name: str, opts, default: str = "sin decidir") -> str:
    out = []
    for v in list(opts) + [default]:
        chk = " checked" if v == default else ""
        out.append(f'<label><input type="radio" name="{name}" value="{esc(v)}"{chk}> {esc(v)}</label>')
    return "".join(out)


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items) -> str:
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def card(title: str, body: str) -> str:
    return f'<section class="card"><h2>{title}</h2>{body}</section>'


def m(inc: str) -> str:
    k, t = MUT[inc]
    return f"{k}/{t}"


# --------------------------------------------------------------------------- the page
def build() -> str:
    k5, t5 = mut_sum(INCS5)
    k6, t6 = mut_sum(INCS6)
    s5, s6 = sev_sum(INCS5), sev_sum(INCS6)
    c5 = f"{B5_REL}/evidence/captures/"
    c6 = "evidence/captures/"

    bluf = f"""<p class="bluf"><b>Los lotes 5 y 6 quedaron construidos, revisados y unidos en una sola rama
(<code>integ/batch5-batch6</code>).</b> El lote 5 trae etiquetas en los proyectos, el orden de proyectos con
<kbd>K</kbd>/<kbd>J</kbd> y la lente <kbd>#</kbd>, que junta en un kanban o un gantt los proyectos de una etiqueta de
todos tus tableros, y también la presenta. El lote 6 trae la tira de fecha en <kbd>d</kbd>, el alta rápida en
<kbd>a</kbd> y una línea de estado bajo el reloj. Mutantes: {k5 + k6} de {t5 + t6}. La batería completa corrió una vez,
sobre los dos lotes unidos: {PASSED} en verde y {FAILED} fallas. Tres son las de siempre; las otras {len(REBASED)} eran
pruebas que pedían el comportamiento que estos lotes cambiaron a propósito, y se ajustaron sin tocar código del producto.
Trazabilidad: {TRACE_GAPS} huecos en {TRACE_REQS} requisitos. <b>Necesito de ti:</b> tu visto bueno por incremento,
tres decisiones (Carriles, la fila de la línea de estado y las etiquetas <code>Week+</code>/<code>Week−</code>), la prueba
en Windows y el push. No he hecho push.</p>"""

    what = card("Qué trae", "<h3>Lote 5 · etiquetas entre tableros</h3>" + ul([
        "<b>incT1 · etiquetas en proyectos:</b> el formulario de proyecto (<kbd>P</kbd> → <kbd>e</kbd>) tiene el campo "
        "<code>Tags</code>, con las etiquetas que ya usas en todos tus tableros y cuántos proyectos tiene cada una. Se "
        "guardan en minúsculas, sin repetidas ni caracteres de control, y solo si hay alguna.",
        "<b>incT2 · orden de proyectos:</b> en el kanban, <kbd>K</kbd> o <kbd>shift+↑</kbd> sube el proyecto de la tarjeta "
        "seleccionada y <kbd>J</kbd> o <kbd>shift+↓</kbd> lo baja. Cambia el orden del archivo, que siguen el kanban y el "
        "gantt; <kbd>u</kbd> lo deshace. La presentación conserva su propio orden.",
        "<b>incT3 · la lente <kbd>#</kbd>:</b> en el kanban o el gantt, <kbd>#</kbd> abre la lista de etiquetas "
        "(<code>* every board</code> y cada etiqueta, con sus tableros). <kbd>↵</kbd> muestra en una sola vista los "
        "proyectos con esa etiqueta de todos los tableros. Las filas de otros tableros son de solo lectura: una tecla de "
        "edición te dice dónde vive la fila, y <kbd>↵</kbd> la abre en su tablero. <kbd>esc</kbd> sale de la lente. Las "
        "clases de hito pasan a <kbd>%</kbd>. Un tablero que falta o no se puede leer se nombra, y la app sigue.",
        "<b>incT4 · la lente dibujada:</b> cada banda del kanban lleva la marca de su tablero en su color, cada proyecto "
        "del gantt lleva <code>▌</code> en ese color y la cabecera lleva el chip <code># etiqueta</code>. <kbd>R</kbd> "
        "presenta la lente, y su HTML (<kbd>x</kbd>) nombra el tablero de cada proyecto.",
    ]) + "<h3>Lote 6 · tiras y línea de estado</h3>" + ul([
        "<b>incS1 · tira de fecha en <kbd>d</kbd>:</b> <kbd>d</kbd> abre una línea abajo. Escribes una palabra de fecha "
        "(<code>fri</code>, <code>+3d</code>, <code>jan 11</code>…) y, antes de Enter, ves la fecha nueva, qué tareas empuja "
        "y cómo cambia el fin del proyecto. Enter la aplica por la misma cascada de siempre, con un solo deshacer. Lo que no "
        "es fecha se rechaza en la misma línea, y <code>none</code> quita la fecha. <kbd>w</kbd>/<kbd>W</kbd> mueven la "
        "tarea una semana después o antes. <kbd>Delete</kbd> sigue borrando.",
        "<b>incS2 · alta rápida en <kbd>a</kbd>:</b> <kbd>a</kbd> abre una línea; escribes el título y, si quieres, una fecha "
        "al final (<code>Llamar al proveedor jan 11</code>). El eco dice dónde aterriza la tarea: en el proyecto enfocado "
        "(<kbd>F</kbd>), si no en el de la tarjeta seleccionada, y si no en Inbox, siempre en la primera fase. "
        "<kbd>⇥</kbd> abre el formulario completo con lo que escribiste. <kbd>u</kbd> deshace el alta.",
        "<b>incS3 · una línea de estado:</b> los resultados (mover fechas, la cascada, el orden de proyectos, deshacer) "
        "salen en una línea bajo el reloj, con <code>· u undo</code> cuando se pueden deshacer, en vez de apilarse como "
        "avisos. Los rechazos y las advertencias siguen como avisos.",
    ]))

    shots = card("Capturas de la app real (194×29, tu media pantalla; una a 80×24)",
        "<p class=\"note\">Las del lote 5 se tomaron en su rama, antes de unirla con el lote 6, sobre tres tableros de prueba "
        "(Desarrollo, Comercial, Operación) y con la fecha fija del jueves 17 de diciembre. Por eso su barra dice "
        "<code>d Del</code> y el resultado de <kbd>K</kbd> sale como aviso: en la rama unida, <kbd>d</kbd> es la fecha y ese "
        "resultado va a la línea de estado. Las del lote 6 usan un tablero de prueba y la fecha fija del viernes 11 de "
        "diciembre. Cada imagen enlaza a su tamaño completo.</p>"
        "<h3>Lote 5</h3>"
        + fig(c5 + "project-form-tags-194x29.png", "<b>incT1.</b> El formulario de proyecto: el campo Tags bajo el nombre, "
              "con <code>acme</code>, y «in use: acme 3 · globex 2 · lanzamiento 2», que cuenta todos los tableros.")
        + fig(c5 + "kanban-K-move-up-194x29.png", "<b>incT2.</b> <kbd>K</kbd> sobre «Pantalla de inicio» subió App móvil al "
              "primer lugar. El aviso dice que el kanban y el gantt guardan este orden y que la presentación conserva el "
              "suyo.")
        + fig(c5 + "tag-picker-hash-194x29.png", "<b>incT3.</b> <kbd>#</kbd> en el kanban: «Filter by tag · every board, "
              "one view», con <code>* every board</code> y cada etiqueta con sus proyectos, tareas abiertas y tableros. El "
              "cursor está en <code># acme</code>.")
        + fig(c5 + "lens-refusal-foreign-row-194x29.png", "<b>incT3.</b> En la lente <code># acme</code>, <kbd>]</kbd> sobre "
              "«Mesa de ayuda Acme», que vive en Operación, se rechaza: «Mesa de ayuda Acme lives on Operación. ↵ opens it "
              "there.» No cambia nada.")
        + fig(c5 + "lens-enter-opens-row-194x29.png", "<b>incT3.</b> <kbd>↵</kbd> sobre esa fila sale de la lente y abre "
              "Operación con «Mesa de ayuda Acme» seleccionada.")
        + fig(c5 + "percent-milestone-classes-194x29.png", "<b>incT3/incT4.</b> <kbd>%</kbd> abre las clases de hito; la "
              "cabecera dice «% Milestone classes».")
        + fig(c5 + "lens-kanban-acme-194x29.png", "<b>incT4.</b> La lente <code># acme</code> en el kanban: Portal Acme, "
              "Contrato Acme y Soporte Acme, de tres tableros. Cada banda lleva el chip de su tablero en su color, y la "
              "cabecera el chip <code># acme</code> con «3 boards · 3 projects».")
        + fig(c5 + "lens-gantt-acme-194x29.png", "<b>incT4.</b> La misma lente en el gantt: cada proyecto lleva "
              "<code>▌</code> en el color de su tablero.")
        + fig(c5 + "lens-present-view3-194x29.png", "<b>incT4.</b> <kbd>R</kbd> presenta la lente (vista 3) con el "
              "<code>▌</code> de cada proyecto y, abajo, el chip <code># acme</code>. En esta captura, «3 boards · 3 projects» sale gris sobre "
              "el turquesa del chip y casi no se lee. <b>Ya está corregido</b> (R-BE-1, con prueba primero); la captura es de "
              "antes de la corrección.")
        + "<h3>Lote 6</h3>"
        + fig(c6 + "when-strip-live-echo-194x29.png", "<b>incS1.</b> <kbd>d</kbd> sobre «Design system» y <code>fri</code>: "
              "antes de Enter, la tira dice «due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes Build portal pages, QA, "
              "Launch · ends Dec 24 → Dec 31 · ↵ sets it».")
        + fig(c6 + "when-strip-refused-80x24.png", "<b>incS1, a 80×24.</b> «blob» no es una fecha: se rechaza en la misma "
              "tira, con las formas que sí sirven. La fila vacía entre el reloj y la barra de teclas es la fila reservada "
              "de la línea de estado.")
        + fig(c6 + "week-shift-status-194x29.png", "<b>incS1 + incS3.</b> <kbd>w</kbd> movió «Design system» una semana "
              "(due Dec 17, +5 wd) y empujó Build portal, QA y Launch. La línea bajo el reloj dice el resultado y termina "
              "en «u undo».")
        + fig(c6 + "add-strip-echo-194x29.png", "<b>incS2.</b> <kbd>a</kbd> y «Call the printer fri»: el eco dice «new task "
              "Call the printer · in Client A portal · Backlog · due Dec 18», el proyecto de la tarjeta seleccionada. "
              "Debajo: «↵ add · ⇥ form · esc close».")
        + fig(c6 + "status-outcome-194x29.png", "<b>incS3.</b> <kbd>d</kbd>, <code>today</code>, Enter sobre «Write "
              "notes»: la línea de estado dice «Write notes due Dec 11 · u undo». Las dos filas vacías bajo el tablero son "
              "donde estaba la tira: el tablero no las ocupó al cerrarse la tira (tras <kbd>u</kbd> sí, en la siguiente "
              "captura). Lo vi al armar esta página y queda en pendientes.")
        + fig(c6 + "status-after-undo-194x29.png", "<b>incS3.</b> <kbd>u</kbd>: la línea cambia a «Undone — Write notes "
              "is back as it was.», sin «u undo»."))

    def row(label, a, b):
        return f"<tr><th>{label}</th><td>{a}</td><td>{b}</td></tr>"

    figures = card("Las cifras", f"""<table><thead><tr><th></th><th>Lote 5 (<code>2026-12-17-batch-01</code>)</th>
<th>Lote 6 (<code>2026-12-17-batch-02</code>)</th></tr></thead><tbody>
{row("Mutantes muertos", f"{k5} de {t5}: T1 {m('incT1')} · T2 {m('incT2')} · T3 {m('incT3')} · T4 {m('incT4')}",
     f"{k6} de {t6}: S1 {m('incS1')} · S2 {m('incS2')} · S3 {m('incS3')}")}
{row("Revisión final (E5): bloqueantes · mayores · menores", f"{s5[0]} · {s5[1]} · {s5[2]}",
     f"{s6[0]} · {s6[1]} · {s6[2]}")}
{row("Requisitos al canon", f"+{CANON5[0]} filas, {CANON5[1]} enmendadas", f"+{CANON6[0]} filas, {CANON6[1]} enmendadas")}
{row("Código contra diseño (E2)", f"{E2_5[1]} desvíos ({E2_5[0]} hallazgos clasificados)",
     f"{E2_6[1]} desvíos ({E2_6[0]} hallazgos; las dos líneas marcadas son los valores de retorno que añadió E5)")}
</tbody></table>
<p class="note">Los mutantes cuentan después de reforzar las pruebas que dejaron vivo alguno (T1, T3 y S1); la primera
pasada queda en cada transcripción. Todo bloqueante y mayor de E5 se corrigió con la prueba primero; los menores van a
pendientes.</p>"""
        + ul([
            f"<b>Batería completa, una vez, sobre los dos lotes unidos</b> ({link('evidence/full-suite-integ56-first.txt')}): "
            f"{PASSED} en verde, {FAILED} fallas, {SKIPPED} omitidas, en {DURATION}. Las de siempre: TC-2409, la del "
            f"gancho de git (no está instalado aquí) y AT-4656. Las otras {len(REBASED)} pedían el comportamiento viejo "
            f"(<code>#</code> en vez de <code>%</code>, la fila de la línea de estado, <code>del</code>/<code>d</code>/"
            f"<code>w</code>/<code>W</code>) y se ajustaron sin tocar el producto ({link('evidence/batch-end-fixes.md')}).",
            f"<b>Después del ajuste</b> corrieron solo los archivos tocados y las guardas: {FIX_PASSED} en verde y "
            f"{FIX_SKIPPED} omitidas (Playwright no está instalado). La batería completa no se volvió a correr.",
            f"<b>Al unir los lotes</b> ({link('evidence/integ-batch5-batch6.md')}): las suites tocadas, {INTEG.group(1)} en "
            "verde. La lente rechaza <kbd>d</kbd>/<kbd>w</kbd>/<kbd>W</kbd> en filas ajenas y <kbd>a</kbd> en toda la lente, "
            "y el resultado de <kbd>K</kbd>/<kbd>J</kbd> pasó a la línea de estado.",
            f"<b>Trazabilidad</b> ({link('evidence/batch-end-trace-check.txt')}): {TRACE_GAPS} huecos en {TRACE_REQS} "
            f"requisitos de {TRACE_US} historias, con la pasada correctiva y el canon.",
            f"<b>CI de Windows, línea base</b> ({link(B5_REL + '/evidence/ci-windows-baseline.md')}, en <code>main</code> "
            f"antes de estos lotes): Linux {CI['ubuntu'][0]} fallas y {CI['ubuntu'][1]} en verde; Windows "
            f"{CI['windows'][0]} fallas (AT-2601 ×2) y {CI['windows'][1]} en verde. La rama unida aún no pasa por el CI: "
            "corre cuando haya push.",
        ]))

    know = card("Lo que tienes que saber", ul([
        "<b>Carriles (<kbd>1</kbd>) sigue ordenando por presión.</b> El orden que pones con <kbd>K</kbd>/<kbd>J</kbd> lo "
        "siguen el kanban y el gantt; en Carriles solo desempata entre proyectos con la misma presión. La página de "
        "etiquetas te prometió «kanban, gantt y carriles»: el error fue mío. Si quieres que Carriles siga también el orden "
        "del archivo, márcalo abajo.",
        "<b>La línea de estado ocupa una fila propia.</b> A 194×29 el tablero tiene 26 filas en vez de 27. A 80×24, el "
        "gantt de hitos dobla un grupo y el mapa de cadenas deja de mostrar una cadena (F-2 en "
        f"{link('evidence/batch-end-fixes.md', 'batch-end-fixes.md')}). La alternativa es compartir la fila del reloj: no "
        "se pierde ninguna fila y el resultado tiene unas 120 celdas a tu ancho.",
        "<b>«Week later» y «Week earlier» obligan a desplazar la ayuda <kbd>?</kbd> a 80×24</b> (F-1): son las etiquetas más "
        "anchas de las teclas del gantt y bajan el bloque de 4 a 3 columnas. Propuesta: <code>Week+</code> / "
        "<code>Week−</code>, como <code>Phase+</code> / <code>Phase−</code>; así vuelve a caber sin desplazar.",
        "<b><kbd>d</kbd> ya no borra.</b> Borrar es <kbd>Delete</kbd> (<code>del</code> en la barra), con confirmación; "
        "<kbd>d</kbd> abre la tira de fecha. <kbd>#</kbd> es etiquetas, y las clases de hito pasaron a <kbd>%</kbd>.",
        "<b>En la lente no se edita lo de otros tableros:</b> una tecla de edición sobre una fila ajena te dice dónde vive y "
        "<kbd>↵</kbd> la abre allá. Las acciones de todo un tablero se rechazan con «… works on one board — esc leaves the "
        "lens first.»: <kbd>a</kbd>, <kbd>p</kbd>, <kbd>P</kbd>, <kbd>f</kbd>, <kbd>X</kbd>, <kbd>O</kbd>, <kbd>L</kbd>, "
        "<kbd>I</kbd>, <kbd>K</kbd>/<kbd>J</kbd>, y en la presentación ocultar y reordenar. <kbd>d</kbd>, <kbd>w</kbd> y "
        "<kbd>W</kbd> sí funcionan sobre las filas del tablero abierto.",
        "<b>AT-4656, una falla vieja que solo ocurre en Linux, no se tocó:</b> en el CI de Windows pasa.",
        "<b>Leer otros tableros puede dejar un respaldo <code>.corrupt</code>.</b> La agenda (<kbd>A</kbd>) y la lista "
        "(<kbd>N</kbd>) leen los otros tableros con <code>peek_board</code>; si uno ya está corrupto, escriben "
        "<code>&lt;tablero&gt;.json.corrupt</code> junto a él. Es comportamiento previo y protege tus datos; queda en "
        "pendientes. El lector propio de la lente no escribe nada: lo comprobé con un archivo corrupto.",
        "<b>El repo es público</b> y los registros de <code>.dev-flow</code> llevan rutas <code>/home/javierg/…</code>, "
        "como los lotes anteriores.",
        "<b>Dos defectos que salieron en las capturas ya están corregidos, con prueba primero:</b> el texto gris sobre "
        "turquesa en el chip de la presentación de la lente (R-BE-1) y las filas vacías que dejaba la tira al cerrarse "
        "(R-BE-2, nuevo requisito LLR-5652.4; de paso el tablero ya se repinta al agrandar la terminal). Las suites de "
        "redimensionado y rendimiento pasan (438).",
    ]))

    windows = card("Prueba en Windows (10 minutos, después del push de la rama)", ol([
        "En Windows: <code>git fetch</code> y <code>git checkout integ/batch5-batch6</code>, abre <code>taskboard</code>. Si "
        "prefieres, usa un tablero de prueba.",
        "Ponle la misma etiqueta a dos proyectos de tableros distintos: <kbd>P</kbd>, elige el proyecto, <kbd>e</kbd>, "
        "campo Tags.",
        "En el kanban (<kbd>4</kbd>), pulsa <kbd>#</kbd> con tu teclado: se abre la lista de etiquetas.",
        "<kbd>↵</kbd> sobre la etiqueta: ves los proyectos de los dos tableros, cada uno con la marca de su tablero. "
        "<kbd>esc</kbd> sale.",
        "Pulsa <kbd>%</kbd>: se abren las clases de hito. <kbd>esc</kbd> cierra.",
        "En el kanban, <kbd>K</kbd> y <kbd>J</kbd> mueven el proyecto de la tarjeta seleccionada; luego prueba "
        "<kbd>shift+↑</kbd> y <kbd>shift+↓</kbd>.",
        "Sobre una tarea, <kbd>d</kbd>, escribe <code>fri</code> y Enter: la fecha cambia y la línea bajo el reloj dice el "
        "resultado. <kbd>u</kbd> lo deshace.",
        "<kbd>w</kbd> mueve la tarea una semana después y <kbd>W</kbd> una semana antes.",
        "<kbd>a</kbd>, escribe un título que termine en <code>jan 11</code> y Enter: la tarea nueva queda con fecha 11 de "
        "enero. <kbd>u</kbd> la quita.",
        "<kbd>a</kbd> y luego <kbd>⇥</kbd>: se abre el formulario completo con lo que escribiste.",
        "Copia dos líneas de texto en otra app, abre la tira con <kbd>d</kbd> y pégalas (si Windows Terminal avisa que "
        "pegas varias líneas, acepta): deben quedar en una sola línea; si no es una fecha, la tira lo rechaza ahí mismo.",
        "Selecciona una tarea de prueba y pulsa <kbd>Delete</kbd> (Supr): pide confirmación antes de borrar.",
        "Si algo falla, anota el número del paso en las notas de abajo.",
    ]))

    incs = [("t1", "incT1 · etiquetas en proyectos"), ("t2", "incT2 · orden de proyectos con K/J"),
            ("t3", "incT3 · la lente #"), ("t4", "incT4 · la lente dibujada y presentada"),
            ("s1", "incS1 · tira de fecha en d, w/W"), ("s2", "incS2 · alta rápida en a"),
            ("s3", "incS3 · línea de estado")]
    fields = "".join(f"<fieldset><legend>{esc(label)}</legend>{radio(key, ['Aprobado', 'Objeción (notas)'])}</fieldset>"
                     for key, label in incs)
    form = f"""<section class="card"><h2>Tu decisión</h2><form id="f">{fields}
<fieldset><legend>Carriles (1)</legend>{radio('carriles', ['así', 'quiero el orden del archivo también'])}</fieldset>
<fieldset><legend>Línea de estado</legend>{radio('estado', ['fila reservada', 'compartir la fila del reloj'])}</fieldset>
<fieldset><legend>Etiquetas Week+ / Week−</legend>{radio('week', ['sí', 'no'])}</fieldset>
<fieldset><legend>Prueba en Windows</legend>{radio('win', ['funcionó', 'algo falló (notas)', 'aún no'])}</fieldset>
<fieldset><legend>Push</legend>{radio('push', ['push de la rama de integración y merge a main', 'solo push de la rama (pruebo en Windows antes)', 'todavía no'])}</fieldset>
<label class="notes">Notas<textarea id="gn" rows="4"></textarea></label>
<p><button type="button" class="primary" id="exp">Exportar respuestas</button> <span id="msg"></span></p>
<textarea id="out" rows="8" hidden></textarea></form></section>"""

    keys = [[k, label.split(" · ")[0]] for k, label in incs] + [
        ["carriles", "carriles"], ["estado", "linea de estado"], ["week", "Week+/Week-"],
        ["win", "prueba Windows"], ["push", "push"]]
    keys_js = ",".join(f"['{k}','{esc(v)}']" for k, v in keys)
    script = """<script>
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
document.getElementById('exp').addEventListener('click',function(){
 var keys=[""" + keys_js + """];
 var o={round:'""" + ROUND + """',batch:'""" + ROUND + """'};var lines=['REVISION """ + ROUND + """'];
 keys.forEach(function(k){o[k[0]]=val(k[0]);lines.push(k[1]+': '+val(k[0]))});
 o.notas=document.getElementById('gn').value.trim();lines.push('NOTAS: '+(o.notas||'(ninguna)'));
 var txt=lines.join('\\n')+'\\n\\n'+JSON.stringify(o);var out=document.getElementById('out');out.value=txt;
 var msg=document.getElementById('msg');function fb(){out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fb)}else fb();});
</script>"""
    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.25rem;margin-top:0}h3{font-size:1.05rem;color:#c5ccd3;margin:1rem 0 .3rem}
a{color:#7cc4fa}.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.7rem 1rem;border-radius:4px}
.note{color:#9aa4af;font-size:.95rem}
code,kbd{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
kbd{border:1px solid #3a434e;border-radius:3px;padding:0 .25rem;background:#1d232b}
figure{margin:1rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #2a313a;padding:.35rem .5rem;text-align:left;vertical-align:top}
thead th{background:#1d232b}tbody th{color:#c5ccd3;font-weight:600;width:24%}
li{margin:.35rem 0}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.5rem 0}legend{color:#c5ccd3}label{margin-right:1rem;display:inline-block}
textarea{width:100%;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a}.notes{display:block}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.5rem 1rem;border-radius:6px;font-weight:600;cursor:pointer}
</style>"""
    body = ("<h1>Lotes 5 y 6 · etiquetas entre tableros, tiras y línea de estado</h1>" + bluf + what + shots + figures
            + know + windows + form)
    return (f"<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content=\"width=device-width\">"
            f"<title>Revisión · lotes 5 y 6</title>{css}<body>{body}{script}</body></html>")


def check_links(page: str) -> None:
    """Every src/href of the page is relative and names a file that exists."""
    for target in re.findall(r'(?:src|href)="([^"]+)"', page):
        if re.match(r"[a-z]+:|/", target):
            fail(f"non-relative link {target}")
        if not (B6 / target).resolve().is_file():
            fail(f"page links a missing file: {target}")


if __name__ == "__main__":
    page = build()
    check_links(page)
    out = B6 / "review.html"
    out.write_text(page, encoding="utf-8")
    print(out)
    print(f"linked files: {len(set(LINKED))}, all present")
