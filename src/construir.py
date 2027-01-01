"""Genera la web estática en publico/. Uso: BASE_URL=https://... GOATCOUNTER=codigo python3 src/construir.py"""
import os, sys, json, html, shutil, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from leyes import *
BASE = os.environ.get('BASE_URL', 'https://EJEMPLO.github.io').rstrip('/')
GC = os.environ.get('GOATCOUNTER', '')
SAL = RAIZ / 'publico'; shutil.rmtree(SAL, ignore_errors=True); shutil.copytree(RAIZ / 'estatico', SAL)
e = html.escape; LET = 'ABCD'; paginas = []
MES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
def fecha(s): a, m, d = map(int, s.split('-')); return f'{d} de {MES[m-1]} de {a}'
D = {}
for c, l in LEYES.items():
    arts, ult = articulos(c); p, f = preguntas(c)
    if f: sys.exit('\n'.join(f))
    D[c] = {**l, 'arts': arts, 'ult': ult, 'p': p}
TOTAL = sum(len(d['p']) for d in D.values())
def paquete(ps, n=10):
    ley = {}
    for q in ps:
        d = D[q['ley']]; L = ley.setdefault(q['ley'], {'corto': d['corto'], 'id': d['id'], 'arts': {}})
        a = d['arts'][q['art']]; L['arts'][q['art']] = {'r': a['rubrica'], 't': a['texto'], **({'a': d['anclas'][q['art']]} if q['art'] in d.get('anclas', {}) else {})}
    return json.dumps({'n': n, 'p': ps, 'leyes': ley}, ensure_ascii=False).replace('</', '<\\/')
for c in D:
    for q in D[c]['p']: q['ley'] = c
MENU = [(d['slug'] + '/', d['menu']) for d in D.values()] + [('plazos-y-mayorias-estatuto-andalucia/', 'Plazos'), ('pase/', 'Pase')]
def monta(c):
    """Lo que va antes de <!--/--> ocupa la banda amarilla; si después viene el test, la hoja la solapa."""
    a, m, b = c.partition('<!--/-->')
    if not m: return f'<div class="ancho">{c}</div>'
    return f'<div class="banda{" previa" if "solapa" in b else ""}"><div class="ancho">{a}</div></div>' + (f'<div class="ancho">{b}</div>' if b else '')
def pagina(ruta, titulo, desc, cuerpo, datos=None, indexa=True, faq=None):
    prof = ruta.count('/'); r = '../' * prof
    ld = f'<script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>' if faq else ''
    gc = f'<script data-goatcounter="https://{GC}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' if GC else ''
    h = f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">
{'' if indexa else '<meta name="robots" content="noindex">'}<link rel="canonical" href="{BASE}/{ruta}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:locale" content="es_ES"><meta property="og:image" content="{BASE}/compartir.png"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#ffe14d">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23ffe14d'/%3E%3Cpath d='M8 9h16M8 16h16M8 23h9' stroke='%2315203a' stroke-width='3'/%3E%3C/svg%3E">
<link rel="preload" href="{r}literata.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{r}estilo.css">{ld}</head><body>
<header class="cab"><div class="ancho"><a class="logo" href="{r or './'}">Por <mark>Artículos</mark></a><nav aria-label="Principal">{''.join(f'<a href="{r}{u}"{" aria-current=page" if ruta.startswith(u) else ""}>{e(t)}</a>' for u, t in MENU)}</nav></div></header>
<main>{monta(cuerpo).replace('@/', r)}</main>
<footer><div class="ancho"><p>Los textos legales proceden de la legislación consolidada de la <a href="https://www.boe.es">Agencia Estatal Boletín Oficial del Estado</a>, que tiene carácter informativo. Esta web es independiente: no pertenece a la Junta de Andalucía ni al BOE.</p><p><a href="{r}como-se-comprueba/">Cómo se comprueban las preguntas</a> <a href="{r}privacidad/">Privacidad</a></p></div></footer>
{f'<script type="application/json" id="datos">{datos}</script><script src="{r}test.js"></script>' if datos else ''}{gc}</body></html>'''
    f = SAL / ruta / 'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(h, encoding='utf-8')
    if indexa: paginas.append(ruta)
def ajustes(partes=None):
    s = ''
    if partes: s = '<label>Parte de la ley<select id="parte"><option value="">Toda la ley</option>' + ''.join(f'<option value="{e(t)}">{e(nt(t))}</option>' for t in partes) + '<option value="fallos">Mis fallos</option></select></label>'
    return f'<details class="ajustes noimp" id="ajustes"><summary><span id="resumen">10 preguntas. Los errores no restan.</span> <b>Cambiar el test</b></summary><div class="campos">{s}<label>Preguntas<select id="num"><option>10</option><option>20</option><option>40</option></select></label><label>Cada error<select id="resta"><option value="0">No resta</option><option value="0.3333333">Resta 1/3</option><option value="0.25">Resta 1/4</option></select></label><button class="boton" type="button" id="empezar">Empezar este test</button></div></details>'
CAJA = '<div id="test" data-raiz="@/"><noscript><p>El test necesita JavaScript. Más abajo tienes las preguntas con sus respuestas.</p></noscript></div>'
# La portada y las páginas de ley no llevan las preguntas escritas: sin JavaScript hay que decir dónde están.
ABAJO = 'Más abajo tienes las preguntas con sus respuestas.'
CAJA_LEY = CAJA.replace(ABAJO, 'Entra en uno de los títulos de más abajo para ver sus preguntas con las respuestas.')
CAJA_PORTADA = CAJA.replace(ABAJO, 'Elige una ley más abajo y entra en uno de sus títulos para ver las preguntas con las respuestas.')
def nt(t):
    m = re.match(r'TÍTULO (\S+?)(?:\. (.*))?$', t); 
    return f'Título {m[1].lower() if m[1]=="PRELIMINAR" else m[1]}' + (f': {m[2]}' if m[2] else '')
def solucion(ps): return ''.join(f'<div class="preg"><p><strong>{i}. {e(q["q"])}</strong></p><ol>{"".join(f"<li>{e(o)}</li>" for o in q["o"])}</ol><p>Respuesta: <strong>{LET[q["ok"]].lower()}</strong>. Art. {q["ref"]}: <mark>{e(q["cita"])}</mark></p></div>' for i, q in enumerate(ps, 1))
def de(d): return ('del ' if d['corto'].startswith('Estatuto') else 'de la ') + d['corto']
def slugt(t): m = re.match(r'TÍTULO (\S+?)(?:\.|$)', t); return 'titulo-' + m[1].lower()
for c, d in D.items():
    ps = d['p']; grupos = {}
    for q in ps: grupos.setdefault(q['titulo'], []).append(q)
    aviso = '<p>Incluye el cambio del artículo 9.12 (licencia ambiental y ruido), en vigor desde el 20 de junio de 2026.</p>' if c == 'laula' else '<p>Incluye los cambios de 2024 en el registro (artículos 82 a 84) y de 2025 en la estructura de las Consejerías (artículo 24.1).</p>' if c == 'junta' else ''
    subs = {t: v for t, v in grupos.items() if len(v) >= 7}
    lst = ''.join(f'<li><a href="{slugt(t)}/">{e(nt(t))}</a><span class="avance" data-titulo="{e(t)}">{len(v)} preguntas</span></li>' for t, v in subs.items())
    pagina(d['slug'] + '/', f'Test {d["corto"]} por títulos, gratis y con el artículo', f'{len(ps)} preguntas tipo test {de(d)}, con el artículo del BOE y la frase exacta de cada respuesta. Gratis y sin registro.',
      f'<p class="miga"><a href="@/">Inicio</a> / {e(d["corto"])}</p><h1>Test {e(de(d))}</h1>' +
      f'<p class="entra">{len(ps)} preguntas. Al responder ves el artículo con la frase que da la respuesta.</p><!--/--><section class="hoja solapa" aria-label="Test">{ajustes(list(grupos))}{CAJA_LEY}</section>'
      f'<h2>Practica por títulos</h2><ul class="leyes">{lst}</ul><div class="par"><section><h2>En papel</h2><p>Todas las preguntas con sus respuestas, listas para imprimir.</p><p><a class="boton sec" href="@/pdf/test-{d["slug"]}.pdf">Descargar el PDF</a></p></section>'
      f'<section><h2>Qué texto se usa</h2>{aviso}<p>{e(d["nombre"])}. Texto consolidado del BOE en la versión vigente desde el {fecha(d["ult"])}. <a href="https://www.boe.es/buscar/act.php?id={d["id"]}">Ver la ley en el BOE</a></p></section></div>', paquete(ps))
    for t, v in subs.items():
        pagina(f'{d["slug"]}/{slugt(t)}/', f'Test {d["corto"]}, {nt(t)}', f'{len(v)} preguntas con respuesta del {nt(t).split(':')[0]} {de(d)}. Cada una cita el artículo del BOE.',
          f'<p class="miga"><a href="@/">Inicio</a> / <a href="@/{d["slug"]}/">{e(d["corto"])}</a> / {e(nt(t).split(":")[0])}</p><h1>Test {e(nt(t))}</h1><p class="entra">{e(d["corto"])}. {len(v)} preguntas de los artículos {min(q["art"] for q in v)} a {max(q["art"] for q in v)}.</p><!--/--><section class="hoja solapa" aria-label="Test">{ajustes()}{CAJA}</section><h2>Preguntas con respuesta</h2><details><summary>Mostrar las {len(v)} preguntas resueltas</summary>{solucion(v)}</details>', paquete(v))
    pagina(f'imprimir/{c}/', f'Test {d["corto"]} con respuestas', 'Versión para imprimir', f'<h1>Test: {e(d["corto"])}</h1><p>{len(ps)} preguntas con respuesta y artículo. Texto del BOE vigente desde el {fecha(d["ult"])}.</p>{solucion(ps)}', indexa=False)
filas = []
arts = D['estatuto']['arts']
for l in (RAIZ / 'datos/plazos.txt').read_text(encoding='utf-8').splitlines():
    if l.startswith('#') or not l.strip(): continue
    ref, as_, dato, cita = [x.strip() for x in l.split(' | ')]
    if norm(cita).lower() not in norm(arts[int(ref.split('.')[0])]['texto']).lower(): sys.exit(f'Tabla de plazos, art. {ref}: la cita no está en la ley')
    filas.append(f'<tr><td>{e(as_)}</td><td><strong class="dato">{e(dato)}</strong></td><td><a href="https://www.boe.es/buscar/act.php?id=BOE-A-2007-5825#a{ref.split(".")[0]}">Art. {ref}</a></td></tr>')
pagina('plazos-y-mayorias-estatuto-andalucia/', 'Plazos y mayorías del Estatuto de Andalucía: tabla con artículos', f'{len(filas)} plazos y mayorías del Estatuto de Autonomía para Andalucía en una tabla, con el artículo de cada uno.',
  f'<p class="miga"><a href="@/">Inicio</a> / Plazos y mayorías</p><h1>Plazos y mayorías del Estatuto de Andalucía</h1><p class="entra">Los {len(filas)} datos que más se confunden en un examen tipo test, con su artículo.</p><!--/--><p class="noimp tapa"><button class="boton" type="button" id="tapar">Tapar los plazos</button> Tápalos, intenta recordarlos y toca cada marca para comprobarlo.</p><div class="tabla"><table><thead><tr><th>Asunto</th><th>Plazo o mayoría</th><th>Artículo</th></tr></thead><tbody>{"".join(filas)}</tbody></table></div><p style="margin-top:1.5rem"><a class="boton" href="@/estatuto-autonomia-andalucia/titulo-iv/">Practicar el Título IV</a></p><script src="@/plazos.js"></script>')
muestra = [q for c in D for q in D[c]['p']]
pagina('', 'Por Artículos: test de normativa andaluza para oposiciones', f'{TOTAL} preguntas tipo test del Estatuto de Andalucía, la Ley 9/2007 y la Ley 5/2010, con la frase exacta del BOE en cada respuesta. Gratis y sin registro.',
  f'<div class="dos"><div><h1>Aprende la ley por la frase que decide la respuesta</h1><p class="entra">{TOTAL} preguntas tipo test para oposiciones a la Junta de Andalucía y a los ayuntamientos. Al responder ves el artículo del BOE con la frase subrayada.</p><p>Gratis y sin registro.</p></div><section class="hoja" aria-label="Test de prueba">{CAJA_PORTADA}</section></div><!--/--><h2>Elige una ley</h2><ul class="leyes">' +
  ''.join(f'<li><div><a href="{d["slug"]}/">{e(d["corto"])}</a><p>{e(d["nombre"])}</p></div><span class="avance" data-ley="{c}">{len(d["p"])} preguntas</span></li>' for c, d in D.items()) + f'<li><div><a href="plazos-y-mayorias-estatuto-andalucia/">Tabla de plazos y mayorías</a><p>Para memorizar los datos del Estatuto que más se confunden</p></div><span class="avance">{len(filas)} datos</span></li></ul>', paquete(muestra, 5))
pagina('como-se-comprueba/', 'Cómo se comprueban las preguntas | Por Artículos', 'Cada respuesta se contrasta con el texto consolidado del BOE. Si la ley cambia, la pregunta se retira.',
  '<h1>Cómo se comprueban las preguntas</h1><!--/--><p>Las preguntas se redactan con ayuda de inteligencia artificial a partir del texto consolidado del BOE. No son preguntas de exámenes oficiales.</p><p>Cada una lleva la frase literal de la ley que justifica la respuesta. Antes de publicar, un programa comprueba que esa frase está en el artículo y el apartado citados. Si no está, la web no se publica.</p><p>El programa no puede juzgar si las otras tres opciones están bien elegidas. Si ves un error, pulsa «Avisar de un error» al responder y la revisaremos. Siempre manda el texto del BOE, enlazado en cada respuesta.</p>')
pagina('pase/', 'Pase para opositores en Andalucía | Por Artículos', 'Qué incluirá el pase de Por Artículos y cuánto costará.',
  '<h1>El pase todavía no está a la venta</h1><p class="entra">Los test actuales son gratis y lo seguirán siendo. Estamos valorando un pase con más leyes andaluzas y simulacros.</p><!--/--><section class="hoja estrecha"><h2 style="margin-top:0">Lo que incluiría</h2><ul><li>Ley 5/2023, de la Función Pública de Andalucía</li><li>Más preguntas de las leyes que ya están en la web</li><li>Simulacros con tiempo y penalización</li><li>PDF de la Ley 5/2023 para imprimir</li></ul><p>Precio previsto: <strong>9,90 € por seis meses</strong>, en un pago único y sin renovación automática.</p>' + ('<button class="boton" type="button" id="interes">Lo compraría a ese precio</button><p id="gracias" role="status"></p><p>Al pulsar no compras nada ni dejas datos. Solo contamos cuántas personas pulsan.</p></section><script>document.getElementById("interes").onclick=function(){this.disabled=true;try{window.goatcounter&&window.goatcounter.count({path:"interes-pase-990",event:true})}catch(e){}document.getElementById("gracias").textContent="Anotado. Gracias."}</script>' if GC else '</section>') + '')
pagina('privacidad/', 'Privacidad | Por Artículos', 'Qué datos trata esta web.', '<h1>Privacidad</h1><!--/--><p>No hay registro, no se piden datos personales y no se usan cookies.</p><p>Tu progreso y los ajustes del test se guardan solo en tu navegador. Puedes borrarlos aquí.</p><p><button class="boton sec" type="button" id="borrar">Borrar mi progreso</button></p><script>document.getElementById("borrar").onclick=function(){try{["progreso","fallos","ajustes"].forEach(function(k){localStorage.removeItem("porarticulos."+k)});this.textContent="Progreso borrado";this.disabled=true}catch(e){}}</script>' + ('<p>Para contar visitas se usa <a href="https://www.goatcounter.com">GoatCounter</a>, un servicio externo que no usa cookies. Registra la página vista, la web de la que vienes, el navegador y el sistema, el tamaño de pantalla y el país o la región. Distingue visitas repetidas durante un máximo de ocho horas. También se cuenta cuándo se empieza, se termina o se comparte un test, qué preguntas se avisan como erróneas y cuántas personas pulsan el botón del pase.</p>' if GC else '') + '<p>La web está en fase de prueba: no vende nada ni muestra publicidad.</p>', indexa=False)
hoy = datetime.date.today().isoformat()
(SAL / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{BASE}/{p}</loc><lastmod>{hoy}</lastmod></url>' for p in paginas) + '</urlset>')
(SAL / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
(SAL / '.nojekyll').write_text('')
# página de error: se sirve desde cualquier ruta, así que sus enlaces son absolutos
pagina('404/', 'Página no encontrada | Por Artículos', 'Esta dirección no existe.', '<h1>Esta página no existe</h1><p class="entra">Puede que la dirección esté mal escrita o que haya cambiado.</p><!--/--><p><a class="boton" href="@/">Elegir una ley</a></p>', indexa=False)
t404 = (SAL / '404/index.html').read_text(encoding='utf-8').replace('"../', f'"{BASE}/'); shutil.rmtree(SAL / '404'); (SAL / '404.html').write_text(t404, encoding='utf-8')
print(len(paginas), 'páginas indexables;', TOTAL, 'preguntas')
