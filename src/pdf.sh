#!/bin/sh
# Imprime las versiones en papel con Chrome.
set -e; cd "$(dirname "$0")/.."; mkdir -p publico/pdf
python3 -m http.server 8765 -d publico >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
for par in estatuto:estatuto-autonomia-andalucia laula:ley-5-2010-autonomia-local-andalucia junta:ley-9-2007-administracion-junta-andalucia; do
 google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf="publico/pdf/test-${par#*:}.pdf" "http://localhost:8765/imprimir/${par%%:*}/" 2>/dev/null
done; ls -la publico/pdf
