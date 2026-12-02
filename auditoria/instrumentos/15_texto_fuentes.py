"""15_texto_fuentes.py
Mide: nada del visor; extrae el texto plano de las paginas USGS guardadas en fuentes/ y muestra
las frases que contienen los patrones pedidos, para citar la fuente con texto copiado y no de memoria.
 (1) Si la pagina no contuviera el patron, se veria: imprime "SIN COINCIDENCIA".
 (2) Instrumento muerto: no imprime nada por archivo.
Uso: python -I 15_texto_fuentes.py <archivo.html> <regex> [<regex>...]
"""
import re, sys, html
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
t = re.sub(r'(?is)<(script|style).*?</\1>', ' ', t)
t = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', t)); t = re.sub(r'\s+', ' ', t)
for pat in sys.argv[2:]:
    ms = list(re.finditer(pat, t, re.I))
    print('##', sys.argv[1], '| patron', repr(pat), '|', len(ms), 'coincidencias')
    if not ms: print('   SIN COINCIDENCIA')
    for m in ms[:4]:
        print('   ...' + t[max(0, m.start() - 220): m.end() + 260] + '...')
