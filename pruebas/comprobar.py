import sys; from pathlib import Path; from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
from leyes import *
mal = []
for c in LEYES:
    p, f = preguntas(c); mal += f
    print(c, len(p), 'preguntas;', 'posición de la correcta', dict(sorted(Counter(x['ok'] for x in p).items())))
    for t, n in Counter(x['titulo'] for x in p).items(): print('   ', n, t)
    larga = sum(1 for x in p if len(x['o'][x['ok']]) > max(len(o) for i, o in enumerate(x['o']) if i != x['ok']))
    print('    la correcta es la más larga en', larga, 'de', len(p))
if mal: print('\n'.join(mal)); sys.exit(1)
print('TODO CORRECTO')
