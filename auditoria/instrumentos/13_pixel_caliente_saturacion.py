"""13_pixel_caliente_saturacion.py
Mide: en las escenas diurnas con foco caliente, los 6 valores mas altos de ST dentro de +-600 m
del centroide del area, y en esos mismos pixeles la radiancia termica de banda 10 (ST_TRAD),
la emisividad (ST_EMIS), la transmitancia (ST_ATRAN), la incertidumbre (ST_QA) y QA_PIXEL /
QA_RADSAT. Compara ST_TRAD con el tope de radiancia que permite el reescalado de nivel 1
(ML*65535+AL, con ML y AL del MTL): si la radiancia del pixel mas caliente esta pegada a ese
tope, o varios pixeles comparten el mismo maximo, el sensor estaria saturado y la T seria un piso.
Preguntas del instrumento:
 (1) Si hubiera saturacion, fallaria (la veria)? Si: radiancia == tope o meseta de valores iguales.
 (2) Instrumento muerto? Imprime los valores crudos leidos de cada banda.
Uso: python -I 13_pixel_caliente_saturacion.py <area.shp> <datos_pc_auditor> <id> [<id>...]
"""
import json, sys, re, urllib.request as u
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds
area = gpd.read_file(sys.argv[1]); base = Path(sys.argv[2])
sas = json.load(u.urlopen("https://planetarycomputer.microsoft.com/api/sas/v1/token/landsat-c2-l2", timeout=30))["token"]
for sid in sys.argv[3:]:
    d = next(base.glob(f'*{sid}*')); it = json.load(open(d / 'item.json')); mtl = (d / 'MTL.txt').read_text()
    ML = float(re.search(r'RADIANCE_MULT_BAND_10 = (\S+)', mtl).group(1)); AL = float(re.search(r'RADIANCE_ADD_BAND_10 = (\S+)', mtl).group(1))
    K1 = float(re.search(r'K1_CONSTANT_BAND_10 = (\S+)', mtl).group(1)); K2 = float(re.search(r'K2_CONSTANT_BAND_10 = (\S+)', mtl).group(1))
    R = {}
    for b in ['lwir11', 'trad', 'emis', 'atran', 'urad', 'qa', 'qa_pixel', 'qa_radsat', 'swir22']:
        with rasterio.open(it['assets'][b]['href'] + '?' + sas) as src:
            c = area.to_crs(src.crs).geometry.union_all().centroid
            win = from_bounds(c.x - 600, c.y - 600, c.x + 600, c.y + 600, src.transform).round_offsets().round_lengths()
            R[b] = src.read(1, window=win)
    lmax = ML * 65535 + AL
    print(d.name, '| ML', ML, 'AL', AL, '| tope radiancia L1 = ML*65535+AL = %.3f W/(m2 sr um) -> T brillo tope %.2f C' % (lmax, K2 / np.log(K1 / lmax + 1) - 273.15))
    o = np.argsort(R['lwir11'].ravel())[::-1][:6]
    for k in o:
        r, c_ = divmod(int(k), R['lwir11'].shape[1])
        trad = R['trad'][r, c_] * 0.001
        print('   fila %2d col %2d ST_DN %5d = %.2f C | TRAD %.3f (%.1f%% del tope; T brillo %.2f C) | EMIS %.4f | ATRAN %.4f | URAD %.3f | ST_QA %.2f K | QA_PIXEL %d | RADSAT %d | SR_B7 DN %d'
              % (r, c_, R['lwir11'][r, c_], R['lwir11'][r, c_] * 0.00341802 + 149 - 273.15, trad, 100 * trad / lmax, K2 / np.log(K1 / trad + 1) - 273.15,
                 R['emis'][r, c_] * 0.0001, R['atran'][r, c_] * 0.0001, R['urad'][r, c_] * 0.001, R['qa'][r, c_] * 0.01, R['qa_pixel'][r, c_], R['qa_radsat'][r, c_], R['swir22'][r, c_]))
    print('   TRAD max en la ventana %.3f ; n pixeles con TRAD == max: %d ; n con ST_DN == max: %d' % (R['trad'].max() * 0.001, (R['trad'] == R['trad'].max()).sum(), (R['lwir11'] == R['lwir11'].max()).sum()))
