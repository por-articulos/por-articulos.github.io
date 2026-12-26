"""Lee las leyes consolidadas, carga las preguntas y comprueba que cada respuesta sale literalmente del artículo citado."""
import re, hashlib, unicodedata
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
LEYES = {
  "estatuto": {"id": "BOE-A-2007-5825", "ruta": "es/fd/BOE-A-2007-5825.md", "slug": "estatuto-autonomia-andalucia",
    "menu": "Estatuto", "corto": "Estatuto de Autonomía para Andalucía", "nombre": "Ley Orgánica 2/2007, de 19 de marzo, de reforma del Estatuto de Autonomía para Andalucía"},
  "laula": {"id": "BOE-A-2010-11491", "ruta": "es-an/af/BOE-A-2010-11491.md", "slug": "ley-5-2010-autonomia-local-andalucia",
    "menu": "Ley 5/2010", "corto": "Ley 5/2010 (LAULA)", "nombre": "Ley 5/2010, de 11 de junio, de autonomía local de Andalucía"},
  "junta": {"id": "BOE-A-2007-19819", "ruta": "es-an/3a/BOE-A-2007-19819.md", "slug": "ley-9-2007-administracion-junta-andalucia", "anclas": {118: "a1-2"},
    "menu": "Ley 9/2007", "corto": "Ley 9/2007 (LAJA)", "nombre": "Ley 9/2007, de 22 de octubre, de la Administración de la Junta de Andalucía"},
}
def limpia(t):
    t = re.sub(r'(?m)^>.*$', '', t)                 # notas de redacción del BOE
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\*\*(.*?)\*\*', r'\1', t, flags=re.S)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = t.replace('\\', '')
    return re.sub(r'\n\s*\n+', '\n', t).strip()
def articulos(clave):
    txt = (RAIZ / 'leyes' / (LEYES[clave]['id'] + '.md')).read_text(encoding='utf-8')
    out, titulo = {}, ''
    trozos = re.split(r'(?m)^(?=#{2,6} )', txt)
    for tr in trozos:
        cab, _, cuerpo = tr.partition('\n')
        if cab.startswith('## '): titulo = cab[3:].strip()
        m = re.match(r'###### Artículo (\d+)\.\s*(.*)', cab)
        if m: out[int(m[1])] = {"n": int(m[1]), "rubrica": m[2].strip().rstrip('.'), "titulo": titulo, "texto": limpia(cuerpo)}
    fecha = re.search(r'last_updated: "([\d-]+)"', txt)[1]
    return out, fecha
def huella(t): return hashlib.sha256(re.sub(r'\s+', ' ', t).encode()).hexdigest()[:16]
def norm(t): return re.sub(r'\s+', ' ', t).strip()
def preguntas(clave):
    arts, _ = articulos(clave); out = []; fallos = []
    for i, l in enumerate((RAIZ / 'datos' / f'{clave}.txt').read_text(encoding='utf-8').splitlines(), 1):
        if not l.strip() or l.startswith('#'): continue
        p = [x.strip() for x in l.split(' | ')]
        if len(p) != 7: fallos.append(f'{clave}:{i} tiene {len(p)} campos'); continue
        ref, enun, ok, d1, d2, d3, cita = p
        n, _, ap = ref.partition('.')
        a = arts.get(int(n))
        if not a: fallos.append(f'{clave}:{i} no existe el artículo {n}'); continue
        if norm(cita).lower() not in norm(a['texto']).lower(): fallos.append(f'{clave}:{i} art. {ref}: la cita ya no está en la ley -> {cita}')
        elif not any(norm(cita).lower() in norm(x).lower() for x in a['texto'].split('\n')): fallos.append(f'{clave}:{i} art. {ref}: la cita ocupa varias líneas y no se subrayaría')
        elif ap:
            ini = re.search(rf'(?m)^{ap}\.\s', a['texto']); fin = re.search(rf'(?m)^{int(ap)+1}\.\s', a['texto'])
            if ini:
                sec = a['texto'][ini.start(): fin.start() if fin and fin.start() > ini.start() else None]
                if norm(cita).lower() not in norm(sec).lower(): fallos.append(f'{clave}:{i} art. {ref}: la cita está en otro apartado')
            else: fallos.append(f'{clave}:{i} art. {ref}: no encuentro el apartado')
        ops = [ok, d1, d2, d3]
        if len({x.lower() for x in ops}) != 4: fallos.append(f'{clave}:{i} opciones repetidas')
        pid = clave[0] + hashlib.sha1((ref + enun).encode()).hexdigest()[:7]
        giro = int(hashlib.sha1(pid.encode()).hexdigest(), 16) % 4
        orden = ops[1:]; orden.insert(giro, ok)
        out.append({"id": pid, "ref": ref, "art": int(n), "titulo": a['titulo'], "q": enun, "o": orden, "ok": giro, "cita": cita})
    if len({x['id'] for x in out}) != len(out): fallos.append(f'{clave}: preguntas duplicadas')
    return out, fallos
