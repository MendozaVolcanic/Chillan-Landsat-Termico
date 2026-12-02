"""Mide cuanto varia la temperatura del entorno de dia y de noche (ventana de 10 km).

Por que: la pagina afirma que sin sol el crater resalta mas. Ninguna fuente leida
lo dice para la banda termica, asi que se mide en los propios datos: la dispersion
del entorno (rango entre el percentil 25 y el 75, sin celdas con nube) es el "ruido" contra el que tiene
que destacar el crater. Las laderas al sol y a la sombra lo agrandan de dia.
Uso: python -I scripts/contraste_dia_noche.py
"""
import base64
import json
from pathlib import Path

import numpy as np

D = json.loads((Path(__file__).resolve().parents[1] / "docs" / "datos.json").read_text(encoding="utf-8"))
SIN = -32768
filas = []
for e in D["escenas"]:
    t = np.frombuffer(base64.b64decode(e["temp"]), dtype="<i2") / 10.0
    valido = t != SIN / 10.0
    if e["tipo"] == "noche":  # mismo criterio que el visor: el terreno no se enfria con la altura
        nub = e["gradiente_altitud"] > -5
    else:  # de dia se descartan las celdas marcadas nube o borde (QA_PIXEL); escena nublada si quedan < 20 %
        q = np.frombuffer(base64.b64decode(e["qa"]), dtype="u1")
        valido &= (q != 255) & ((q & 17) == 0)
        nub = valido.mean() < 0.2
    if valido.sum() < 100:  # escena tapada entera: no hay entorno que medir
        filas.append((e["fecha"], e["tipo"], e["fondo"], float("nan"), float("nan"), True))
        print(f"{e['fecha']} {e['tipo']:5s} NUBE entorno {e['fondo']:6.1f}  (sin celdas despejadas)")
        continue
    t = t[valido]
    p25, p50, p75 = np.percentile(t, [25, 50, 75])
    filas.append((e["fecha"], e["tipo"], e["fondo"], p75 - p25, t.max() - p50, nub))
    print(f"{e['fecha']} {e['tipo']:5s} {'NUBE' if nub else '    '} entorno {e['fondo']:6.1f}  dispersion P75-P25 {p75 - p25:5.1f}  max-mediana {t.max() - p50:6.1f}")
for tipo in ("dia", "noche"):
    v = [f[3] for f in filas if f[1] == tipo and not f[5]]  # sin pasadas nubladas (criterio del visor)
    print(tipo, "n =", len(v), "dispersion mediana", round(float(np.median(v)), 1), "rango", round(min(v), 1), "a", round(max(v), 1))
