"""Verificacion independiente del gradiente termico con la altitud (U20).

Por que: el criterio de noche nublada que propone scripts/nubes_noche.py se apoya
en una sola medicion. Aqui se recalcula por otro camino: la temperatura sale de
docs/datos.json (lo mismo que ve la pagina, no de los GeoTIFF) y la grilla se
reconstruye desde los limites publicados en datos.json, no desde el codigo del
generador. Si las pendientes coinciden, la medicion no depende de un eslabon
compartido roto.
Uso: python -I auditoria/nubes_noche/verificacion_independiente.py
"""
import base64
import csv
import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_bounds

RAIZ = Path(__file__).resolve().parents[2]
D = json.loads((RAIZ / "docs" / "datos.json").read_text(encoding="utf-8"))
N = D["ancho"]
(s, w), (n_, e) = D["bounds"]
x0, y0, x1, y1 = transform_bounds("EPSG:4326", "EPSG:3857", w, s, e, n_)
tr = from_bounds(x0, y0, x1, y1, N, N)
DEM = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S37_00_W072_00_DEM/"
       "Copernicus_DSM_COG_10_S37_00_W072_00_DEM.tif")
dem = np.full((N, N), np.nan, "float32")
with rasterio.open(DEM) as src:
    reproject(rasterio.band(src, 1), dem, dst_transform=tr, dst_crs="EPSG:3857",
              resampling=Resampling.bilinear, dst_nodata=np.nan)
dem = dem.ravel()
print("altitud de la ventana:", round(float(np.nanmin(dem))), "a", round(float(np.nanmax(dem))), "m")

ref = {}
with open(RAIZ / "auditoria" / "nubes_noche" / "medicion_por_noche.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        ref.setdefault(row["fecha"], float(row["pendiente_sin_calientes"]))

dmax = 0
for esc in D["escenas"]:
    if esc["tipo"] != "noche":
        continue
    t = np.frombuffer(base64.b64decode(esc["temp"]), dtype="<i2").astype("float32")
    t = np.where(t == -32768, np.nan, t / 10)
    ok = np.isfinite(t) & np.isfinite(dem)
    frio = ok & (t <= np.nanmedian(t) + 15)
    g = np.polyfit(dem[frio] / 1000, t[frio], 1)[0]
    r = ref.get(esc["fecha"])
    dmax = max(dmax, abs(g - r)) if r is not None else dmax
    print(f"{esc['fecha']}  gradiente {g:6.1f} C/km  (nubes_noche.py: {r})  {'NUBLADA' if g > -5 else 'despejada'}")
print("diferencia maxima con nubes_noche.py:", round(dmax, 2), "C/km")
