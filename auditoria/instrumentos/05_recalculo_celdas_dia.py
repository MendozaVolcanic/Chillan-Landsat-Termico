"""05_recalculo_celdas_dia.py
Mide: si cada celda de temperatura y de mascara QA de las escenas diurnas en datos.json
es la que sale de los datos de origen (ventanas bajadas por 03 desde Planetary Computer),
recalculada con una implementacion propia (pyproj + indice entero, sin rasterio.warp).
Hipotesis de georreferencia que se comparan:
  H_cod   = grilla del codigo (origen NO de bounds, paso p=30/cos(lat))
  H_bounds= grilla que cree el navegador (bounds repartidos en N celdas)
Control con error a proposito: se repite H_cod desplazando 1 celda (dx=+1) y cambiando
el coeficiente multiplicativo en 1 % (deben romper la coincidencia).
Preguntas del instrumento:
 (1) Si la conversion o la georreferencia estuvieran rotas, fallaria? Si: la fraccion de
     celdas identicas cae (lo demuestran los controles).
 (2) Si el instrumento estuviera muerto (p. ej. comparando un arreglo consigo mismo)?
     Los controles darian 100 %; se imprime su resultado para verlo.
Uso: python -I 05_recalculo_celdas_dia.py <datos.json> <area.shp> <carpeta datos_pc_auditor>
"""
import base64, json, sys, math, re
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from pyproj import Transformer
D = json.load(open(sys.argv[1])); area = gpd.read_file(sys.argv[2]); base = Path(sys.argv[3])
N = D['ancho']; (s, w), (n_, e) = D['bounds']
tf = Transformer.from_crs(4326, 3857, always_xy=True)
x0, y1 = tf.transform(w, n_); x1, y0 = tf.transform(e, s)
lat = area.to_crs(4326).geometry.union_all().centroid.y
p_cod = 30 / math.cos(math.radians(lat)); p_bnd = (x1 - x0) / N

def centros(p, dx=0, dy=0):
    j, i = np.mgrid[0:N, 0:N]
    return x0 + (i + 0.5 + dx) * p, y1 - (j + 0.5 + dy) * p

def muestrear(ruta, X, Y):
    with rasterio.open(ruta) as src:
        a = src.read(1); t = src.transform; crs = src.crs
    tr = Transformer.from_crs(3857, crs, always_xy=True)
    ux, uy = tr.transform(X, Y)
    col = np.floor((ux - t.c) / t.a).astype(int); row = np.floor((uy - t.f) / t.e).astype(int)
    assert col.min() >= 0 and row.min() >= 0 and col.max() < a.shape[1] and row.max() < a.shape[0]
    return a[row, col]

def mi_qa(q):  # mismo empaquetado que declara el visor: 1 nube(b3) 2 cirro(b2) 4 sombra(b4) 8 nieve(b5)
    q = q.astype(np.uint16)
    return (((q >> 3) & 1) | (((q >> 2) & 1) << 1) | (((q >> 4) & 1) << 2) | (((q >> 5) & 1) << 3)).astype(np.uint8)

for esc in D['escenas']:
    if esc['tipo'] != 'dia':
        continue
    d = base / esc['escena']
    if not d.exists():
        print(esc['fecha'], esc['escena'], 'SIN DATO (no esta en Planetary Computer)'); continue
    item = json.load(open(d / 'item.json'))
    rb = item['assets']['lwir11']['raster:bands'][0]
    mtl = (d / 'MTL.txt').read_text()
    mm = float(re.search(r'TEMPERATURE_MULT_BAND_ST_B10 = (\S+)', mtl).group(1)); aa = float(re.search(r'TEMPERATURE_ADD_BAND_ST_B10 = (\S+)', mtl).group(1))
    T = np.frombuffer(base64.b64decode(esc['temp']), '<i2').reshape(N, N)
    Q = np.frombuffer(base64.b64decode(esc['qa']), 'u1').reshape(N, N)
    def conv(dn, mult=rb['scale']):
        t = dn.astype('float64') * mult + rb['offset'] - 273.15
        return np.where(dn == 0, -32768, np.round(t.astype('float32') * 10)).astype('<i2')
    out = [esc['fecha'], 'STAC scale/offset', rb['scale'], rb['offset'], 'MTL', mm, aa]
    for nombre, p, dx, mult in [('H_cod', p_cod, 0, rb['scale']), ('H_bounds', p_bnd, 0, rb['scale']),
                                ('CTRL dx=+1', p_cod, 1, rb['scale']), ('CTRL mult*1.01', p_cod, 0, rb['scale'] * 1.01)]:
        X, Y = centros(p, dx)
        mine = conv(muestrear(d / 'lwir11.tif', X, Y), mult)
        dif = (mine.astype(int) - T.astype(int)) / 10
        mq = mi_qa(muestrear(d / 'qa_pixel.tif', X, Y))
        out.append('%s: T iguales %.4f maxdif %.1f | QA iguales %.4f' % (nombre, (dif == 0).mean(), np.abs(dif).max(), (mq == Q).mean()))
    print(' | '.join(str(o) for o in out))
