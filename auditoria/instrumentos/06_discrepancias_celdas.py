"""06_discrepancias_celdas.py
Mide: de las celdas diurnas de datos.json que NO coinciden con mi muestreo exacto (H_cod),
cuantas se explican por haber tomado un pixel vecino (8-vecindad) y a que distancia del
borde de pixel de origen esta el centro de la celda (en pixeles de origen). Sirve para
decidir si el 2-3 % de diferencia es el transformador aproximado de GDAL (error <= 0.125 px)
o un defecto de conversion.
Preguntas del instrumento:
 (1) Si la conversion estuviera rota, fallaria? Si: las celdas distintas no coincidirian con ningun vecino.
 (2) Instrumento muerto? Imprime conteos crudos por fecha; 0 celdas distintas no es el caso (05 ya dio >2 %).
Uso: python -I 06_discrepancias_celdas.py <datos.json> <area.shp> <carpeta datos_pc_auditor>
"""
import base64, json, sys, math
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from pyproj import Transformer
D = json.load(open(sys.argv[1])); area = gpd.read_file(sys.argv[2]); base = Path(sys.argv[3])
N = D['ancho']; (s, w), (n_, e) = D['bounds']
tf = Transformer.from_crs(4326, 3857, always_xy=True)
x0, y1 = tf.transform(w, n_)
lat = area.to_crs(4326).geometry.union_all().centroid.y
p = 30 / math.cos(math.radians(lat))
j, i = np.mgrid[0:N, 0:N]; X = x0 + (i + 0.5) * p; Y = y1 - (j + 0.5) * p
for esc in D['escenas']:
    d = base / esc['escena']
    if esc['tipo'] != 'dia' or not d.exists():
        continue
    with rasterio.open(d / 'lwir11.tif') as src:
        a = src.read(1); t = src.transform; crs = src.crs
    ux, uy = Transformer.from_crs(3857, crs, always_xy=True).transform(X, Y)
    fc = (ux - t.c) / t.a; fr = (uy - t.f) / t.e
    col = np.floor(fc).astype(int); row = np.floor(fr).astype(int)
    conv = lambda dn: np.where(dn == 0, -32768, np.round((dn.astype('float64') * 0.00341802 + 149 - 273.15).astype('float32') * 10)).astype('<i2')
    T = np.frombuffer(base64.b64decode(esc['temp']), '<i2').reshape(N, N)
    bad = conv(a[row, col]) != T
    vec = np.zeros_like(bad)
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            vec |= conv(a[row + dr, col + dc]) == T
    dist = np.minimum(np.minimum(fc - col, col + 1 - fc), np.minimum(fr - row, row + 1 - fr))
    print(esc['fecha'], 'distintas', int(bad.sum()), 'explicadas por vecino', int((bad & vec).sum()),
          'dist al borde (px) de las distintas: max %.4f mediana %.4f' % (dist[bad].max(), np.median(dist[bad])),
          '| dist de las iguales: min %.4f' % dist[~bad].min())
