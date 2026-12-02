"""Mide cuanto varia la temperatura del entorno de dia y de noche (ventana de 10 km).

Por que: la pagina afirma que sin sol el crater resalta mas. Ninguna fuente leida
lo dice para la banda termica, asi que se mide en los propios datos: la dispersion
del entorno (rango entre el percentil 25 y el 75) es el "ruido" contra el que tiene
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
    t = np.frombuffer(base64.b64decode(e["temp"]), dtype="<i2")
    t = t[t != SIN] / 10.0
    p25, p50, p75, p999 = np.percentile(t, [25, 50, 75, 99.9])
    filas.append((e["fecha"], e["tipo"], e["fondo"], p75 - p25, t.max() - p50))
    print(f"{e['fecha']} {e['tipo']:5s} entorno {e['fondo']:6.1f}  dispersion P75-P25 {p75 - p25:5.1f}  max-mediana {t.max() - p50:6.1f}")
for tipo in ("dia", "noche"):
    v = [f[3] for f in filas if f[1] == tipo and f[2] > -25]  # sin noches nubladas (criterio del visor)
    print(tipo, "n =", len(v), "dispersion mediana", round(float(np.median(v)), 1), "rango", round(min(v), 1), "a", round(max(v), 1))
