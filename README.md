# Por Artículos
Test de normativa andaluza para oposiciones. Cada respuesta se comprueba contra el texto consolidado del BOE.
- `datos/*.txt`: preguntas y tabla de plazos. `leyes/`: texto consolidado. `src/`: generador. `pruebas/`: comprobador.
- Construir en local: `python3 pruebas/comprobar.py && python3 src/construir.py && ./src/pdf.sh`
- Cada lunes se bajan las leyes, se comprueban las respuestas y se publica. Si una cita ya no está en la ley, no se publica y se abre una incidencia.
Texto legal: Agencia Estatal Boletín Oficial del Estado (https://www.boe.es), obtenido a través de legalize-dev/legalize-es.
