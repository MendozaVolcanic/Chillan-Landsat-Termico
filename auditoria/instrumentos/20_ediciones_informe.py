"""20_ediciones_informe.py
No mide el visor: aplica correcciones de redaccion al INFORME.md (reemplazos exactos, falla si
alguno no calza) y cuenta guiones largos/medios y voseo por caracter, no por byte.
"""
import sys, re
sys.stdout.reconfigure(encoding='utf-8')
p = sys.argv[1]; t = open(p, encoding='utf-8').read()
R = [
 ("no se muestra la incertidumbre del producto (4,4 a 6,4 K en el cráter)", "no se muestra la incertidumbre del producto (4,4 a 6,7 K en el cráter)"),
 ("### A03. No se muestra la incertidumbre del producto de temperatura (ST_QA): 4,4 a 6,4 K dentro del área en días despejados", "### A03. No se muestra la incertidumbre del producto de temperatura (ST_QA): 4,4 a 6,7 K dentro del área en días despejados"),
 ("Corrimiento de 5 m en el cráter y 10 m en la esquina sureste.", "Corrimiento de 5 m al este y 5 m al sur en el cráter, y de 10 m y 10 m en la esquina sureste."),
 ("quedan estirados 0,1 %: 5 m hacia el sureste en el cráter, 10 m en la esquina sureste.", "quedan estirados 0,1 % desde la esquina noroeste: 5 m al este y 5 m al sur en el cráter, 10 m y 10 m en la esquina sureste."),
 ("Los productos de Landsat 8 de este período salieron de RT entre 4 y 14 días después de la toma, y el 28-nov nocturno de Landsat 8 todavía es RT el día de la medición.", "Los productos vigentes de Landsat 8 de este período se procesaron entre 2 y 14 días después de la toma (los de Landsat 9, entre 0 y 1), y la nocturna del 28-nov de Landsat 8 todavía es RT en `datos.json`, generado el 2-dic, 6 días después del 26-nov."),
 ("con fecha >= 20261121: ['LC09_L1GT_120158_20261127_20261127_02_T2']", "con fecha >= 20261121: ['LC09_L1GT_120158_20261127_20261127_02_T2']\nLC08 dias entre toma y procesamiento vigente: min 2 max 14 n 26 [2, 4, 4, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 8, 8, 8, 8, 9, 10, 12, 12, 12, 13, 13, 14, 14]\nLC09 dias entre toma y procesamiento vigente: min 0 max 1 n 30"),
 ("2026-10-17 NATIVO toca: n=136 ... ST_QA incert. K: media 5.40 max 6.19", "2026-09-07 NATIVO toca: n=136 ... ST_QA incert. K: media 6.37 max 6.72\n2026-10-17 NATIVO toca: n=136 ... ST_QA incert. K: media 5.40 max 6.19"),
]
for a, b in R:
    assert t.count(a) == 1, (t.count(a), a[:60])
    t = t.replace(a, b)
if len(sys.argv) > 2:
    t = t.replace("última medición `Wed Dec  2 16:55:33 UTC 2026`", "última medición `" + sys.argv[2] + "`")
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('guiones largos', t.count('—'), 'guiones medios', t.count('–'), 'raya horizontal', t.count('―'))
print('voseo:', re.findall(r'\b(vos|ten[eé]s|pod[eé]s|quer[eé]s|sab[eé]s|mir[aá]\b(?=,)|fijate|and[aá] a|dale|prob[aá]\b)', t)[:10])
print('lineas', t.count('\n'))
