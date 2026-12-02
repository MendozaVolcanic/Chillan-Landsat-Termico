"""08_estadisticas_area_independiente.py
Mide: T max, T media y % de nube/cirro/sombra/nieve dentro del area original, por fecha diurna,
calculados de tres maneras, para ver si lo que muestra la tabla del visor es lo que dice ser:
  NAV   = valores que mostro el navegador (salidas/07_navegador_commit_auditado.json)
  REPL  = mi recalculo en Python sobre datos.json usando las celdas que marco el navegador
          (comprueba la aritmetica de calcular() en index.html:97-99, no la mascara)
  NATIVO= mi recalculo sobre los pixeles de origen (UTM 30 m, ventana bajada por 03), con el
          poligono exacto: regla de centro de pixel (C), ponderado por fraccion cubierta (W)
          y "toca el poligono" (T).
Ademas compara la mascara de celdas del navegador con la que sale de la geometria exacta
sobre la grilla real (H_cod) y sobre la grilla que cree el navegador (H_bounds).
Control con error a proposito: REPL con las celdas desplazadas 1 columna debe dejar de calzar.
Preguntas del instrumento:
 (1) Si la estadistica del visor estuviera mal calculada, fallaria? Si: REPL != NAV.
 (2) Instrumento muerto? El control desplazado imprimiria los mismos numeros; se muestra.
Uso: python -I 08_... <datos.json> <area.shp> <datos_pc_auditor> <07_navegador.json>
"""
import base64, json, sys, math, re
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from pyproj import Transformer
from shapely.geometry import box
from shapely.ops import transform as stransform
D = json.load(open(sys.argv[1])); area = gpd.read_file(sys.argv[2]); base = Path(sys.argv[3]); NAV = json.load(open(sys.argv[4], encoding='utf-8'))
N = D['ancho']; (s, w), (n_, e) = D['bounds']
tf = Transformer.from_crs(4326, 3857, always_xy=True)
x0, y1 = tf.transform(w, n_); x1, y0 = tf.transform(e, s)
lat = area.to_crs(4326).geometry.union_all().centroid.y
p_cod = 30 / math.cos(math.radians(lat)); p_bnd = (x1 - x0) / N
cells = np.array(NAV['cells']); rows, cols = cells // N, cells % N
poly3857 = area.to_crs(3857).geometry.union_all()

def cobertura(p):
    """fraccion de cada celda de la grilla (paso p) cubierta por el poligono"""
    f = np.zeros((N, N))
    bx = poly3857.bounds
    i0, i1 = int((bx[0] - x0) / p) - 1, int((bx[2] - x0) / p) + 2
    j0, j1 = int((y1 - bx[3]) / p) - 1, int((y1 - bx[1]) / p) + 2
    for j in range(j0, j1):
        for i in range(i0, i1):
            c = box(x0 + i * p, y1 - (j + 1) * p, x0 + (i + 1) * p, y1 - j * p)
            f[j, i] = c.intersection(poly3857).area / c.area
    return f
fb, fc = cobertura(p_bnd), cobertura(p_cod)
mnav = np.zeros((N, N), bool); mnav[rows, cols] = True
print('celdas navegador', mnav.sum(), '| suma de fracciones (area exacta en celdas): H_bounds %.2f H_cod %.2f' % (fb.sum(), fc.sum()))
for thr in (100 / 255, 0.5):
    print('  mascara por cobertura H_bounds > %.3f: %d celdas; difieren del navegador %d' % (thr, (fb > thr).sum(), ((fb > thr) != mnav).sum()))
print('  cobertura (H_bounds) de las celdas del navegador: min %.3f ; max cobertura de celdas NO marcadas %.3f' % (fb[mnav].min(), fb[~mnav].max()))
print('  mascara regla de centro sobre grilla real H_cod (cobertura>0.5 aprox): %d celdas; difieren del navegador %d' % ((fc > 0.5).sum(), ((fc > 0.5) != mnav).sum()))
print('  celdas del navegador con cobertura real (H_cod) < 0.5: %d ; celdas con cobertura real >= 0.5 que el navegador omite: %d' % ((mnav & (fc < 0.5)).sum(), (~mnav & (fc >= 0.5)).sum()))

tabla = {t.split(' | ')[0] + ('d' if 'día' in t else 'n'): t for t in NAV['tabla']}
def st(T, Q, m):
    t = T[m]; t = t[t != -32768]
    r = ['%.1f' % (t.max() / 10), '%.1f' % (t.mean() / 10)]
    if Q is not None:
        q = Q[m]; q = q[q != 255]
        r += ['%d%%' % int(math.floor(100 * ((q >> b) & 1).sum() / q.size + 0.5)) for b in range(4)]
    return ' | '.join(r)

for esc in D['escenas']:
    T = np.frombuffer(base64.b64decode(esc['temp']), '<i2').reshape(N, N)
    Q = np.frombuffer(base64.b64decode(esc['qa']), 'u1').reshape(N, N) if 'qa' in esc else None
    nav = ' | '.join(x.strip() for x in tabla[esc['fecha'] + esc['tipo'][0]].split(' | ')[4:10]).rstrip(' |')
    repl = st(T, Q, mnav)
    ctrl = st(T, Q, np.roll(mnav, 1, axis=1))
    print(esc['fecha'], esc['tipo'], '\n   NAV  ', nav, '\n   REPL ', repl, ' ->', 'IGUAL' if nav.replace('sin máscara', '').strip(' |') == repl else 'DISTINTO', '\n   CTRL (mascara +1 col)', ctrl,
          '->', 'detecta' if ctrl != repl else 'NO detecta')
    d = base / esc['escena']
    if esc['tipo'] != 'dia' or not d.exists():
        continue
    with rasterio.open(d / 'lwir11.tif') as src:
        dn = src.read(1); t = src.transform; crs = src.crs
    qa = rasterio.open(d / 'qa_pixel.tif').read(1); stqa = rasterio.open(d / 'qa.tif').read(1); rs = rasterio.open(d / 'qa_radsat.tif').read(1)
    pu = stransform(Transformer.from_crs(3857, crs, always_xy=True).transform, poly3857)
    pu = area.to_crs(crs).geometry.union_all()
    bx = pu.bounds
    c0, c1 = int((bx[0] - t.c) / 30) - 1, int((bx[2] - t.c) / 30) + 2
    r0, r1 = int((t.f - bx[3]) / 30) - 1, int((t.f - bx[1]) / 30) + 2
    F = np.zeros(dn.shape); Cn = np.zeros(dn.shape, bool)
    from shapely.geometry import Point
    for r in range(r0, r1):
        for c in range(c0, c1):
            cel = box(t.c + c * 30, t.f - (r + 1) * 30, t.c + (c + 1) * 30, t.f - r * 30)
            F[r, c] = cel.intersection(pu).area / 900
            Cn[r, c] = pu.contains(Point(t.c + (c + .5) * 30, t.f - (r + .5) * 30))
    K = dn.astype('float64') * 0.00341802 + 149 - 273.15
    assert (dn[F > 0] != 0).all()
    def bits(m, wts=None):
        out = []
        for nombre, b in [('nube b3', 3), ('cirro b2', 2), ('sombra b4', 4), ('nieve b5', 5), ('nube_dilatada b1', 1), ('despejado b6', 6), ('agua b7', 7)]:
            v = ((qa >> b) & 1).astype(float)
            out.append('%s %.1f%%' % (nombre, 100 * (v[m] * (wts[m] if wts is not None else 1)).sum() / ((wts[m].sum()) if wts is not None else m.sum())))
        return ', '.join(out)
    print('   NATIVO centro: n=%d Tmax %.2f Tmed %.2f | %s' % (Cn.sum(), K[Cn].max(), K[Cn].mean(), bits(Cn)))
    print('   NATIVO ponderado: area=%.2f px Tmed %.2f | %s' % (F.sum(), (K * F).sum() / F.sum(), bits(F > 0, F)))
    print('   NATIVO toca: n=%d Tmax %.2f Tmed %.2f | DN max %d (n con ese DN: %d) | ST_QA incert. K: media %.2f max %.2f | QA_RADSAT valores %s | QA_PIXEL valores %s'
          % ((F > 0).sum(), K[F > 0].max(), K[F > 0].mean(), dn[F > 0].max(), (dn[F > 0] == dn[F > 0].max()).sum(),
             stqa[F > 0].mean() * 0.01, stqa[F > 0].max() * 0.01, sorted(set(rs[F > 0].tolist())), sorted(set(qa[F > 0].tolist()))))
