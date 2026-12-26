"""Baja la última versión consolidada de cada ley. Si cambia un artículo con preguntas, lo deja escrito en cambios.md."""
import sys, urllib.request; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from leyes import *
URL = 'https://raw.githubusercontent.com/legalize-dev/legalize-es/main/'
out = []
for c, l in LEYES.items():
    antes, f0 = articulos(c); usados = {q['art'] for q in preguntas(c)[0]}; fich = RAIZ / 'leyes' / (l['id'] + '.md')
    with urllib.request.urlopen(sys.argv[1] + l['ruta'] if len(sys.argv) > 1 else URL + l['ruta'], timeout=60) as r: nuevo = r.read().decode()
    if len(nuevo) < 50000 or l['id'] not in nuevo[:2000]: sys.exit(f'{c}: descarga incompleta, no se toca nada')
    fich.write_text(nuevo, encoding='utf-8'); ahora, f1 = articulos(c)
    camb = [n for n in sorted(set(antes) | set(ahora)) if huella(antes.get(n, {}).get('texto', '')) != huella(ahora.get(n, {}).get('texto', ''))]
    for n in camb: out.append(f'- {l["corto"]}, artículo {n}: ha cambiado' + (' y **tiene preguntas que revisar**' if n in usados else ', sin preguntas') + f' (actualizado el {f1}).')
(RAIZ / 'cambios.md').write_text('\n'.join(out), encoding='utf-8'); print('\n'.join(out) or 'Sin cambios en las leyes')
