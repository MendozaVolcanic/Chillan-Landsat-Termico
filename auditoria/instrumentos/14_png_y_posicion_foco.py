"""14_png_y_posicion_foco.py
Mide: (a) si los PNG de docs/img (SWIR 7-6-5 y color natural) estan georreferenciados igual que
la grilla de temperatura y con la conversion declarada: recalculo el canal R del SWIR (banda 7,
reflectancia = DN*2.75e-5-0.2, /0.6, recorte 0..1, *255, truncado) y el canal R del RGB (banda 4,
/1.0, gamma 0.5) con mi propio muestreo (H_cod) y busco el desplazamiento (dx,dy en celdas) que
maximiza la coincidencia. Control: el desplazamiento (1,0) debe dar peor coincidencia que (0,0).
(b) donde cae el foco caliente en cada fecha (centroide de las celdas con T > mediana + 15 C,
ponderado por el exceso) respecto del centroide del area, en metros, para comparar la posicion
de las nocturnas L1GT contra las diurnas L1TP. Control: se desplaza una fecha 2 celdas y se
verifica que el centroide se mueve 60 m.
Preguntas del instrumento:
 (1) PNG desplazado o con otra conversion -> la coincidencia en (0,0) cae; se ve.
 (2) Instrumento muerto -> los controles no cambiarian; se imprimen.
Uso: python -I 14_png_y_posicion_foco.py <datos.json> <area.shp> <datos_pc_auditor> <docs>
"""
import base64, json, sys, math
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from PIL import Image
from pyproj import Transformer
D = json.load(open(sys.argv[1])); area = gpd.read_file(sys.argv[2]); base = Path(sys.argv[3]); docs = Path(sys.argv[4])
N = D['ancho']; (s, w), (n_, e) = D['bounds']
tf = Transformer.from_crs(4326, 3857, always_xy=True); x0, y1 = tf.transform(w, n_)
lat = area.to_crs(4326).geometry.union_all().centroid.y; p = 30 / math.cos(math.radians(lat))
c3857 = area.to_crs(3857).geometry.union_all().centroid
def muestrear(ruta, dx=0, dy=0):
    j, i = np.mgrid[0:N, 0:N]; X = x0 + (i + .5 + dx) * p; Y = y1 - (j + .5 + dy) * p
    with rasterio.open(ruta) as src:
        a = src.read(1); t = src.transform; crs = src.crs
    ux, uy = Transformer.from_crs(3857, crs, always_xy=True).transform(X, Y)
    return a[np.floor((uy - t.f) / t.e).astype(int), np.floor((ux - t.c) / t.a).astype(int)]
print('(a) PNG')
for esc in D['escenas']:
    if 'swir' not in esc: continue
    d = base / esc['escena']
    sw = np.array(Image.open(docs / esc['swir'])); rg = np.array(Image.open(docs / esc['rgb']))
    res = {}
    for dx, dy in [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)]:
        b7 = muestrear(d / 'swir22.tif', dx, dy).astype('float64'); b4 = muestrear(d / 'red.tif', dx, dy).astype('float64')
        m7 = (np.clip(np.where(b7 == 0, 0, b7 * 2.75e-05 - 0.2) / 0.6, 0, 1) * 255).astype('uint8')
        m4 = (np.clip(np.where(b4 == 0, 0, b4 * 2.75e-05 - 0.2) / 1.0, 0, 1) ** 0.5 * 255).astype('uint8')
        res[(dx, dy)] = ((np.abs(m7.astype(int) - sw[..., 0]) <= 1).mean(), (np.abs(m4.astype(int) - rg[..., 0]) <= 1).mean())
    print(esc['fecha'], 'forma', sw.shape, 'alfa<255: swir', int((sw[..., 3] < 255).sum()), 'rgb', int((rg[..., 3] < 255).sum()),
          '| coincidencia (swir R, rgb R) por desplazamiento:', {k: '%.3f/%.3f' % v for k, v in res.items()})
print('(b) posicion del foco respecto del centroide del area (m, +E, +N); celdas sobre mediana+15')
def foco(T):
    t = np.where(T == -32768, np.nan, T / 10); ex = t - np.nanmedian(t) - 15; m = ex > 0
    if m.sum() < 3: return None
    j, i = np.nonzero(m); wts = ex[m]
    cx = x0 + ((i + .5) * wts).sum() / wts.sum() * p; cy = y1 - ((j + .5) * wts).sum() / wts.sum() * p
    jm, im = np.unravel_index(np.nanargmax(t), t.shape)
    return int(m.sum()), (cx - c3857.x) * 30 / p, (cy - c3857.y) * 30 / p, (x0 + (im + .5) * p - c3857.x) * 30 / p, (y1 - (jm + .5) * p - c3857.y) * 30 / p, np.nanmax(t), int((t == np.nanmax(t)).sum())
rows = []
for esc in D['escenas']:
    T = np.frombuffer(base64.b64decode(esc['temp']), '<i2').reshape(N, N)
    f = foco(T)
    if f:
        rows.append((esc['tipo'], f[1], f[2]))
        print('  %s %-5s %s %-42s n=%3d centroide dE %+7.1f dN %+7.1f | celda max dE %+7.1f dN %+7.1f | Tmax %.1f (celdas con ese valor: %d)' % (esc['fecha'], esc['tipo'], esc['satelite'][-1], esc['escena'], *f))
        ultimo = T
for tp in ('dia', 'noche'):
    a = np.array([(r[1], r[2]) for r in rows if r[0] == tp])
    print('  resumen', tp, 'n', len(a), 'media dE %.1f dN %.1f | desv dE %.1f dN %.1f | rango dE [%.1f, %.1f] dN [%.1f, %.1f]' % (*a.mean(0), *a.std(0), a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()))
f0 = foco(ultimo); f1 = foco(np.roll(ultimo, 2, axis=1))
print('  CONTROL desplazar 2 celdas al E la ultima fecha: dE pasa de %.1f a %.1f' % (f0[1], f1[1]))
