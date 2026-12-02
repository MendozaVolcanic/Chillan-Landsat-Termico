"""16_varios.py
Mide cuatro cosas chicas:
 (i) cuantos pixeles de origen (30 m UTM) dentro de la grilla quedan SIN representar o DUPLICADOS
     por el remuestreo de vecino mas cercano (se reconstruye con mi muestreo H_cod, que calza 97,5 %
     con datos.json), en toda la ventana y entre los que tocan el area;
 (ii) si el LANDSAT_PRODUCT_ID del MTL servido por Planetary Computer es el mismo que lista hoy USGS;
 (iii) sombra (bit 4) el 25-oct con las tres reglas de mascara, para contrastar el "76 %" del README;
 (iv) por noche: T max de la ventana, cuantas celdas la comparten, y el tope de T de brillo del
      reescalado L1 por satelite (ML*65535+AL), para ver si alguna noche esta pegada al tope.
 Preguntas: (1) roto -> se ve en los conteos; control en (i): con paso de grilla 15 m no debe faltar ninguno.
            (2) muerto -> no imprime.
Uso: python -I 16_varios.py <datos.json> <area.shp> <datos_pc_auditor> <stac_usgs_l2st.json>
"""
import base64, json, sys, math, re
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from pyproj import Transformer
from shapely.geometry import box
D = json.load(open(sys.argv[1])); area = gpd.read_file(sys.argv[2]); base = Path(sys.argv[3]); US = json.load(open(sys.argv[4]))
N = D['ancho']; (s, w), (n_, e) = D['bounds']
tf = Transformer.from_crs(4326, 3857, always_xy=True); x0, y1 = tf.transform(w, n_)
lat = area.to_crs(4326).geometry.union_all().centroid.y; p = 30 / math.cos(math.radians(lat))
d = next(base.glob('*233085_20261025*'))
with rasterio.open(d / 'lwir11.tif') as src:
    a = src.read(1); t = src.transform; crs = src.crs
qa = rasterio.open(d / 'qa_pixel.tif').read(1)
def indices(paso, n):
    j, i = np.mgrid[0:n, 0:n]; X = x0 + (i + .5) * paso; Y = y1 - (j + .5) * paso
    ux, uy = Transformer.from_crs(3857, crs, always_xy=True).transform(X, Y)
    return np.floor((uy - t.f) / t.e).astype(int), np.floor((ux - t.c) / t.a).astype(int)
pu = area.to_crs(crs).geometry.union_all()
for nombre, paso, n in [('grilla del visor (30 m)', p, N), ('CONTROL grilla 15 m', p / 2, 2 * N)]:
    r, c = indices(paso, n)
    cnt = np.zeros(a.shape, int); np.add.at(cnt, (r, c), 1)
    # pixeles de origen completamente dentro de la extension de la grilla: margen de 12 px
    inner = np.zeros(a.shape, bool); inner[r.min() + 12:r.max() - 12, c.min() + 12:c.max() - 12] = True
    toca = np.zeros(a.shape, bool)
    bx = pu.bounds
    for rr in range(int((t.f - bx[3]) / 30) - 1, int((t.f - bx[1]) / 30) + 2):
        for cc in range(int((bx[0] - t.c) / 30) - 1, int((bx[2] - t.c) / 30) + 2):
            toca[rr, cc] = box(t.c + cc * 30, t.f - (rr + 1) * 30, t.c + (cc + 1) * 30, t.f - rr * 30).intersects(pu)
    print('(i)', nombre, '| pixeles de origen interiores', int(inner.sum()), '| sin representar', int((inner & (cnt == 0)).sum()),
          '(%.2f%%)' % (100 * (inner & (cnt == 0)).sum() / inner.sum()), '| duplicados', int((inner & (cnt >= 2)).sum()),
          '| entre los %d que tocan el area: sin representar %d, duplicados %d' % (toca.sum(), (toca & (cnt == 0)).sum(), (toca & (cnt >= 2)).sum()))
ids = {f['id'] for f in US['features']}
for dd in sorted(base.iterdir()):
    if '_233085_' in dd.name and (dd / 'MTL.txt').exists():
        pid = re.search(r'LANDSAT_PRODUCT_ID = "(\S+)"', (dd / 'MTL.txt').read_text()).group(1)
        print('(ii)', dd.name, '-> MTL en PC:', pid, '| en STAC USGS hoy:', (pid + '_ST') in ids)
from shapely.geometry import Point
F = np.zeros(a.shape); C = np.zeros(a.shape, bool)
bx = pu.bounds
for rr in range(int((t.f - bx[3]) / 30) - 1, int((t.f - bx[1]) / 30) + 2):
    for cc in range(int((bx[0] - t.c) / 30) - 1, int((bx[2] - t.c) / 30) + 2):
        cel = box(t.c + cc * 30, t.f - (rr + 1) * 30, t.c + (cc + 1) * 30, t.f - rr * 30)
        F[rr, cc] = cel.intersection(pu).area / 900; C[rr, cc] = pu.contains(Point(t.c + (cc + .5) * 30, t.f - (rr + .5) * 30))
sh = ((qa >> 4) & 1).astype(float)
print('(iii) sombra 25-oct: centro %.1f%% (n=%d) | ponderado %.1f%% | toca %.1f%% (n=%d)' % (100 * sh[C].mean(), C.sum(), 100 * (sh * F).sum() / F.sum(), 100 * sh[F > 0].mean(), (F > 0).sum()))
tope = {'8': 1321.0789 / math.log(774.8853 / (0.0003342 * 65535 + 0.1) + 1) - 273.15, '9': 1329.2405 / math.log(799.0284 / (0.00038 * 65535 + 0.1) + 1) - 273.15}
print('(iv) tope T brillo por reescalado L1: L8 %.2f C, L9 %.2f C' % (tope['8'], tope['9']))
for esc in D['escenas']:
    if esc['tipo'] == 'noche':
        T = np.frombuffer(base64.b64decode(esc['temp']), '<i2') / 10
        if T.max() > 40:
            print('     ', esc['fecha'], esc['satelite'], 'Tmax %.1f' % T.max(), 'celdas con Tmax', int((T == T.max()).sum()), '| margen al tope %.1f C' % (tope[esc['satelite'][-1]] - T.max()))
