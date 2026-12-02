"""12_mtl_y_metadatos.py
Mide: (a) los coeficientes que el generador toma de cada MTL con su propia expresion regular
(copiada literal de generar_plataforma.py:53-54, es lo unico reutilizado) y cuantas veces
aparece cada clave en el MTL (si aparece mas de una vez, re.search toma la primera);
(b) si ML, AL, K1, K2 de banda 10 son unicos por satelite en los MTL bajados;
(c) la definicion de bits de QA_PIXEL y las escalas de lwir11 y de ST_QA segun el item STAC.
Preguntas del instrumento:
 (1) Si una clave estuviera duplicada con valores distintos, se veria? Si: imprime todas las ocurrencias.
 (2) Instrumento muerto? Imprime valores crudos por MTL.
Uso: python -I 12_mtl_y_metadatos.py <datos_pc_auditor>
"""
import json, re, sys
from pathlib import Path
base = Path(sys.argv[1])
def coef(mtl, clave):
    return float(re.search(rf"{clave}\s*=\s*([-+\d.eE]+)", mtl).group(1))
ks = {}
for d in sorted(base.iterdir()):
    if not (d / 'MTL.txt').exists() or '_233085_' not in d.name:
        continue
    mtl = (d / 'MTL.txt').read_text()
    k = {c: coef(mtl, c) for c in ("RADIANCE_MULT_BAND_10", "RADIANCE_ADD_BAND_10", "K1_CONSTANT_BAND_10", "K2_CONSTANT_BAND_10")}
    ks.setdefault(d.name[:4], set()).add(json.dumps(k))
    extra = {c: re.findall(rf"\b{c}\s*=\s*(\S+)", mtl) for c in ("TEMPERATURE_MULT_BAND_ST_B10", "TEMPERATURE_ADD_BAND_ST_B10", "REFLECTANCE_MULT_BAND_4", "REFLECTANCE_ADD_BAND_4", "CLOUD_COVER", "DATE_ACQUIRED", "SCENE_CENTER_TIME", "LANDSAT_PRODUCT_ID", "DATE_PRODUCT_GENERATED", "PROCESSING_LEVEL", "DATA_SOURCE_AIR_TEMPERATURE", "DATA_SOURCE_REANALYSIS", "PROCESSING_SOFTWARE_VERSION")}
    print(d.name, '| regex del generador:', k, '| CLOUD_COVER (regex)', coef(mtl, "CLOUD_COVER"), '| REFL_MULT_4 (regex)', coef(mtl, "REFLECTANCE_MULT_BAND_4"), coef(mtl, "REFLECTANCE_ADD_BAND_4"))
    print('    todas las ocurrencias:', json.dumps(extra))
print('UNICIDAD por satelite:', {s: len(v) for s, v in ks.items()}, {s: sorted(v) for s, v in ks.items()})
it = json.load(open(next(base.glob('*20261102*')) / 'item.json'))
a = it['assets']
print('lwir11 raster:bands', a['lwir11'].get('raster:bands'), a['lwir11'].get('title'), '|', a['lwir11'].get('description'))
print('qa (ST_QA) raster:bands', a['qa'].get('raster:bands'), a['qa'].get('title'), '|', a['qa'].get('description'))
print('trad', a['trad'].get('raster:bands'), a['trad'].get('description'))
print('qa_pixel:', a['qa_pixel'].get('title'), '|', a['qa_pixel'].get('description'))
for b in a['qa_pixel'].get('classification:bitfields', []):
    print('   bit offset', b['offset'], 'length', b['length'], b['name'], '|', b.get('description'), '|', [(c['value'], c['name']) for c in b['classes']])
print('qa_radsat:')
for b in a['qa_radsat'].get('classification:bitfields', []):
    print('   bit offset', b['offset'], b['name'], '|', b.get('description'))
print('assets:', sorted(a.keys()))
