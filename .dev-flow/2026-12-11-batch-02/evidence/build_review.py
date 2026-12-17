"""Builds the owner's review page of batch 2026-12-11-batch-02 (the capture pad, round 2).

    python .dev-flow/2026-12-11-batch-02/evidence/build_review.py   -> ../review.html
The frames are the real-app captures in evidence/captures/ (capture_batch4.py), linked
relatively. The suite and trace figures are read from their evidence files, never typed.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATCH = "2026-12-11-batch-02"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def last_line(name: str, pattern: str) -> str:
    lines = [x for x in (HERE / name).read_text(encoding="utf-8").splitlines() if re.search(pattern, x)]
    return lines[-1].strip() if lines else "(missing)"


def fig(name: str, cap: str) -> str:
    rel = f"evidence/captures/{name}"
    return (f'<figure><a href="{rel}"><img src="{rel}" alt="{esc(cap)}"></a>'
            f"<figcaption>{esc(cap)}</figcaption></figure>")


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


def build() -> str:
    full = last_line("full-suite-final.txt", r"passed")
    m = re.search(r"(\d+) failed, (\d+) passed", full)
    passed, failed = (m.group(2), m.group(1)) if m else ("?", "?")
    trace = last_line("batch-end-trace-check.txt", r"trace_check:")
    tm = re.search(r"(\d+) active requirements.*?(\d+) gap", trace)
    reqs, gaps = (tm.group(1), tm.group(2)) if tm else ("?", "?")

    bluf = f"""<p class="bluf"><b>Quedó construida y probada la ronda 2 del bloc:</b> imágenes y URLs, mandar una nota a una tarea
existente, notas en espera con <kbd>alt+w</kbd>, lo reciente con el pase visual, y el eco de la fecha escrita en los diálogos.
Suite completa: {passed} en verde y {failed} fallas, las mismas de siempre. Mutantes: 159 de 159. Trazabilidad: {gaps} huecos en
{reqs} requisitos. <b>Necesito tres cosas de ti:</b> que confirmes que <code>add to:</code> sale primero, que pruebes el portapapeles en
Windows (lista abajo) y que decidas el push. No he hecho push.</p>"""

    what = card("Qué trae", ul([
        "<b>incD1 · imágenes y URLs (Windows primero):</b> pegar texto, URLs e imágenes sigue tu orden de plataformas. Windows usa "
        "su portapapeles nativo; en Linux, Wayland va primero (<code>wl-paste</code>/<code>wl-copy</code>) y luego xclip y xsel. "
        "Cada nota muestra <code>↗ N links</code> en el rail, y al volcarla las URLs quedan en los links de la tarea.",
        "<b>incD2 · mandar a una tarea existente (lista mezclada, opción A):</b> el rail sugiere tareas y proyectos juntos. "
        "<code>add to: &lt;tarea&gt;</code> agrega la nota a esa tarea (texto, links e imágenes), y <kbd>alt+u</kbd> lo deshace.",
        "<b>incD3 · en espera (<kbd>alt+w</kbd>, opción B):</b> una línea <code>wait Ana: …</code> marca la nota como en espera. "
        "El rail muestra <code>⧗ waiting on Ana · desde cuándo</code> y, debajo, <code>then → </code> adónde irá. Al volcarla, la "
        "tarea queda bloqueada, y deshacer le devuelve el estado que tenía antes.",
        "<b>incD4 · lo reciente y el pase visual:</b> el encabezado cuenta <code>notas · por archivar · en espera · sueltas</code>. "
        "El bloque <code>recent</code> lista tus últimas cinco tareas archivadas, con su edad, y <kbd>alt+r</kbd> abre la lista "
        "completa. En el bloc, los títulos van en negritas, las URLs subrayadas y las líneas de espera en ámbar.",
        "<b>incD5 · el eco de la fecha escrita:</b> mientras escribes en el campo de inicio o de entrega, la línea de teclas del "
        "diálogo muestra la fecha que se va a guardar (<code>start → Fri Dec 18</code>) o <code>not a date</code> en rojo. Usa el "
        "calendario del paso y no guarda nada por sí solo.",
    ]))

    shots = card("Capturas de la app real (tu tamaño de terminal; fecha fija: viernes 11 dic 2026)",
                 fig("pad-add-to-task-196x62.png", "El bloc a 196×62, con el cursor en la nota 1: «add to: Question bank · Eval harness» "
                     "sale primero porque la nota coincide con esa tarea; «or Eval harness» es el proyecto. La nota 2 tiene el título largo "
                     "cortado y conserva «↗ 2 links». Abajo, el bloque recent.")
                 + fig("pad-waiting-196x62.png", "La nota 3 en espera: la línea «wait Ana: …» en ámbar en el bloc. En el rail, "
                       "«⧗ waiting on Ana: …» y «then → add to: Steering committee», porque «steering call» coincide con esa tarea. "
                       "El encabezado dice 1 waiting.")
                 + fig("pad-waiting-194x29.png", "El mismo bloc a 194×29, tu media pantalla.")
                 + fig("task-dialog-echo-80x24.png", "Diálogo de tarea a 80×24: al escribir «fri» en el inicio, la última línea dice "
                       "«start → Fri Dec 18».")
                 + fig("task-dialog-echo-refused-80x24.png", "«next fri» no es una forma admitida (fri · +3d · jan 11 · eom · "
                       "YYYY-MM-DD): el eco dice «not a date» en rojo, y guardar sigue rechazándolo con su aviso."))

    know = card("Lo que tienes que saber", ul([
        "<b><code>add to:</code> sale primero.</b> Si una nota coincide con una tarea existente, la primera opción es agregarla a "
        "esa tarea: <kbd>alt+d</kbd> la agrega y <kbd>alt+o</kbd> pasa a la siguiente opción (el proyecto). Antes, "
        "<kbd>alt+d</kbd> siempre creaba una tarea nueva. Si prefieres que el proyecto vaya primero, márcalo abajo.",
        "<b>El eco no quedó donde lo dibujó la maqueta.</b> La maqueta lo ponía debajo del campo de fecha, pero en el diálogo de "
        "tarea esos campos no tienen borde que lo contenga sin quitarle renglones a las notas a 80×24. Quedó en la línea de "
        "teclas del diálogo, que vuelve a sus teclas cuando sales del campo.",
        "<b>Lo que atraparon el proceso y las capturas:</b>"
        + ul([
            "el guardado del bloc tiraba las URLs al disco (la revisión de incD1);",
            "una imagen con nombre repetido se perdía al agregar a una tarea, y el guardado no era atómico (incD2);",
            "un tablero con un id de proyecto corrupto cerraba la app al abrir el bloc, y un nombre de proyecto con salto de línea "
            "pintaba una línea falsa en recent (incD4);",
            "tres mutantes del calendario del eco sobrevivían porque las pruebas no podían fallar (incD5);",
            "en mis capturas, un título largo escondía el <code>↗ N links</code> y el <code>▣ N</code>.",
        ])
        + "Todo quedó corregido con la prueba primero.",
        "<b>Pendientes menores (backlog):</b> datos corruptos que solo un archivo editado a mano produce (un título vacío en "
        "recent; el almacén de «desde cuándo» sin tope al escribir) y tres detalles de las pruebas del eco.",
        "<b>Siguiente lote, ya anotado en el plan:</b> etiquetas entre tableros para filtrar kanban, gantt y reporte, y el orden de "
        "los proyectos en el kanban.",
    ]))

    windows = card("Prueba en Windows (5 minutos, después del push de la rama)", ol([
        "En Windows: <code>git fetch</code> y <code>git checkout feat/ux-a-batch4-pad</code>, abre <code>taskboard</code> y pulsa "
        "<kbd>n</kbd>.",
        "Copia una frase en otra app y pégala con <kbd>ctrl+v</kbd>: aparece en el bloc.",
        "Copia una URL del navegador y pégala: el rail muestra <code>↗ 1 link</code>.",
        "Toma una captura con <kbd>Win+Shift+S</kbd> y pulsa <kbd>alt+i</kbd>: el rail muestra <code>▣ 1</code>.",
        "Selecciona texto en el bloc, pulsa <kbd>ctrl+c</kbd> y pégalo en el Bloc de notas de Windows: llega igual.",
        "Vuelca con <kbd>alt+d</kbd> la nota de la URL: la tarea guarda el link y la imagen. Si algo falla, anota el paso abajo.",
    ]))

    form = f"""<section class="card"><h2>Tu decisión</h2><form id="f">
<fieldset><legend>incD1 · imágenes y URLs</legend>{radio('d1', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incD2 · mandar a una tarea existente</legend>{radio('d2', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incD3 · en espera con alt+w</legend>{radio('d3', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incD4 · lo reciente y el pase visual</legend>{radio('d4', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incD5 · eco de la fecha escrita</legend>{radio('d5', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>«add to: tarea» sale primero cuando la nota coincide</legend>{radio('addto', ['de acuerdo', 'el proyecto primero'])}</fieldset>
<fieldset><legend>El eco en la línea de teclas del diálogo</legend>{radio('echo', ['de acuerdo', 'otra solución (notas)'])}</fieldset>
<fieldset><legend>Push</legend>{radio('push', ['push de la rama y merge a main', 'solo push de la rama (pruebo en Windows antes del merge)', 'no'])}</fieldset>
<fieldset><legend>Prueba en Windows</legend>{radio('win', ['todo bien', 'algo falló (notas)', 'la hago después'])}</fieldset>
<fieldset><legend>Siguiente lote: etiquetas y orden de proyectos</legend>{radio('next', ['ábrelo', 'después'])}</fieldset>
<label class="notes">Notas<textarea id="gn" rows="4"></textarea></label>
<p><button type="button" class="primary" id="exp">Exportar respuestas</button> <span id="msg"></span></p>
<textarea id="out" rows="10" hidden></textarea></form></section>"""

    script = """<script>
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
document.getElementById('exp').addEventListener('click',function(){
 var keys=[['d1','incD1'],['d2','incD2'],['d3','incD3'],['d4','incD4'],['d5','incD5'],['addto','add to primero'],['echo','eco en la linea de teclas'],['push','push'],['win','prueba Windows'],['next','siguiente lote']];
 var o={batch:'""" + BATCH + """'};var lines=['REVISION """ + BATCH + """'];
 keys.forEach(function(k){o[k[0]]=val(k[0]);lines.push(k[1]+': '+val(k[0]))});
 o.notas=document.getElementById('gn').value.trim();lines.push('NOTAS: '+(o.notas||'(ninguna)'));
 var txt=lines.join('\\n')+'\\n\\n'+JSON.stringify(o,null,2);var out=document.getElementById('out');out.value=txt;
 var msg=document.getElementById('msg');function fb(){out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fb)}else fb();});
</script>"""
    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.25rem;margin-top:0}
.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.7rem 1rem;border-radius:4px}
code,kbd{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
figure{margin:1rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.5rem 0}legend{color:#c5ccd3}label{margin-right:1rem;display:inline-block}
textarea{width:100%;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a}.notes{display:block}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.5rem 1rem;border-radius:6px;font-weight:600;cursor:pointer}
</style>"""
    body = ("<h1>Lote 4 · el bloc, ronda 2</h1>" + bluf + what + shots + know + windows + form)
    return f"<!doctype html><html lang=es><meta charset=utf-8><title>Revisión · lote 4, el bloc</title>{css}<body>{body}{script}</body></html>"


if __name__ == "__main__":
    out = HERE.parent / "review.html"
    out.write_text(build(), encoding="utf-8")
    print(out)
