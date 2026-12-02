"""04_grilla_vs_bounds.py
Mide: si los "bounds" que datos.json entrega al navegador coinciden con el borde real
de la grilla de 333x333 celdas que construye generar_plataforma.py:57-65 (origen + n*p).
Tambien mide el tamano real en terreno de una celda (geodesica WGS84) y el area de
area.shp en UTM frente a "celdas x 0,09 ha".
Preguntas del instrumento:
 (1) Si la grilla y los bounds discreparan, fallaria? Si: imprime la diferencia en metros
     Mercator y en metros de terreno; control: con n=333.333 la diferencia debe dar 0.
 (2) Si el instrumento estuviera muerto, se veria distinto? Si: imprime los numeros crudos.
Uso: python -I 04_grilla_vs_bounds.py <datos.json> <area.shp>
"""
import json, sys, math
import geopandas as gpd, numpy as np
from pyproj import Transformer, Geod
D = json.load(open(sys.argv[1])); area = gpd.read_file(sys.argv[2])
print('shp crs', area.crs.to_epsg(), 'n geoms', len(area), 'tipo', area.geom_type.tolist(), 'area m2 (UTM)', area.geometry.area.tolist(),
      'bounds UTM', area.total_bounds.tolist(), 'n anillos interiores', [len(g.interiors) for g in area.geometry])
(s, w), (n_, e) = D['bounds']
tf = Transformer.from_crs(4326, 3857, always_xy=True)
x0, y1 = tf.transform(w, n_); x1, y0 = tf.transform(e, s)
c = area.to_crs(3857).geometry.union_all().centroid
lat = area.to_crs(4326).geometry.union_all().centroid.y
esc = 1 / math.cos(math.radians(lat)); m = 5000 * esc; p = 30 * esc
N = D['ancho']
print('lat centroide', lat, 'escala', esc, 'p (m Mercator)', p, 'm', m)
print('lado bounds (m Mercator) x,y', x1 - x0, y1 - y0, ' 2m =', 2 * m)
print('origen bounds vs codigo: dx', x0 - (c.x - m), 'dy', y1 - (c.y + m))
print('lado real grilla N*p =', N * p, ' diferencia con bounds (m Mercator) =', (x1 - x0) - N * p,
      ' = en terreno', ((x1 - x0) - N * p) / esc, 'm; en celdas', ((x1 - x0) - N * p) / p)
print('CONTROL n=2m/p:', (2 * m / p), '-> diferencia', (x1 - x0) - (2 * m / p) * p)
print('celda que cree el navegador (bounds/N) en terreno:', (x1 - x0) / N / esc, 'm; celda real', p / esc)
# desplazamiento en el centro del area: indice navegador vs indice real
ix_real = (c.x - x0) / p; ix_nav = (c.x - x0) / (x1 - x0) * N
print('centroide: columna real', ix_real, 'columna navegador', ix_nav, 'dif celdas', ix_nav - ix_real, '=', (ix_nav - ix_real) * 30, 'm')
# tamano real de celda con geodesica
g = Geod(ellps='WGS84'); ti = Transformer.from_crs(3857, 4326, always_xy=True)
lo0, la0 = ti.transform(c.x, c.y); lo1, la1 = ti.transform(c.x + p, c.y); lo2, la2 = ti.transform(c.x, c.y + p)
print('celda geodesica E-O', g.inv(lo0, la0, lo1, la1)[2], 'm; N-S', g.inv(lo0, la0, lo2, la2)[2], 'm')
for dy in (-m, m):
    lo0, la0 = ti.transform(c.x, c.y + dy); lo1, la1 = ti.transform(c.x + p, c.y + dy); lo2, la2 = ti.transform(c.x, c.y + dy + p)
    print(' en borde dy=%+.0f: E-O %.4f N-S %.4f' % (dy, g.inv(lo0, la0, lo1, la1)[2], g.inv(lo0, la0, lo2, la2)[2]))
print('area shp m2', float(area.geometry.area.sum()), '= celdas de 900 m2:', float(area.geometry.area.sum()) / 900)
