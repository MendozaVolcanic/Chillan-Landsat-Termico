"""03_bajar_ventanas_pc.py
Instrumento de descarga independiente: baja de Planetary Computer (token anonimo)
una ventana de +-7 km alrededor del centroide del area para cada escena 233/085 y
233/086 listada en la respuesta STAC guardada por 02, con las bandas ST (lwir11),
QA_PIXEL, QA_RADSAT, ST_QA (qa) y las 6 reflectivas; guarda el MTL y el item STAC.
No reutiliza codigo del repo auditado.
Preguntas del instrumento:
 (1) Si la descarga estuviera rota, fallaria? Si: rasterio lanza excepcion y no escribe "listo".
 (2) Si el instrumento estuviera muerto, se veria distinto? Si: imprime por banda shape, dtype,
     minimo y maximo leidos; sin lectura no hay linea.
Uso: python -I 03_bajar_ventanas_pc.py <area.shp> <stac.json> <salida> [filtro_id]
"""
import json, sys, urllib.request as u
from pathlib import Path
import geopandas as gpd, rasterio
from rasterio.windows import from_bounds
shp, stac, sal = sys.argv[1], sys.argv[2], Path(sys.argv[3])
filtro = sys.argv[4] if len(sys.argv) > 4 else ''
area = gpd.read_file(shp)
feats = json.load(open(stac))["features"]
sas = json.load(u.urlopen("https://planetarycomputer.microsoft.com/api/sas/v1/token/landsat-c2-l2", timeout=30))["token"]
B = ["lwir11", "qa_pixel", "qa_radsat", "qa", "blue", "green", "red", "nir08", "swir16", "swir22"]
H = 7000
for it in sorted(feats, key=lambda f: f["id"]):
    if filtro and filtro not in it["id"]:
        continue
    d = sal / it["id"]
    if (d / "listo").exists():
        print("ya", it["id"]); continue
    d.mkdir(parents=True, exist_ok=True)
    json.dump(it, open(d / "item.json", "w"))
    (d / "MTL.txt").write_bytes(u.urlopen(it["assets"]["mtl.txt"]["href"] + "?" + sas, timeout=90).read())
    for b in B:
        with rasterio.open(it["assets"][b]["href"] + "?" + sas) as src:
            c = area.to_crs(src.crs).geometry.union_all().centroid
            win = from_bounds(c.x - H, c.y - H, c.x + H, c.y + H, src.transform).round_offsets().round_lengths()
            x = src.read(1, window=win)
            prof = dict(driver="GTiff", dtype=x.dtype, count=1, width=x.shape[1], height=x.shape[0], crs=src.crs,
                        transform=src.window_transform(win), nodata=src.nodata, compress="deflate")
            print(it["id"], b, x.shape, x.dtype, int(x.min()), int(x.max()), 'crs', src.crs.to_epsg(), 'res', src.res, 'nodata', src.nodata)
        with rasterio.open(d / f"{b}.tif", "w", **prof) as dst:
            dst.write(x, 1)
    (d / "listo").write_text("ok")
