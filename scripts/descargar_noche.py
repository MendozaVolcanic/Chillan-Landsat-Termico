"""Descarga las pasadas NOCTURNAS de Landsat 8/9 sobre el area (paths 119/120,
~03:20 UTC), solo banda 10 y MTL, recortadas a 20 km del crater.

Por que de noche: sin sol, lo que queda caliente es calor propio del volcan, y el
infrarrojo de onda corta solo ve fuentes muy calientes (sin luz reflejada). En la
banda termica la ganancia de contraste es chica sobre entorno nevado: ver
scripts/contraste_dia_noche.py.
De noche USGS solo procesa nivel 1 (sin producto de temperatura de superficie),
asi que la banda 10 se convierte a temperatura de BRILLO: L = ML*DN + AL ;
T = K2 / ln(K1/L + 1). Este script baja solo la banda 10; el MTL de cada escena
lo baja scripts/descargar_mtl_noche.py. No corrige atmosfera ni emisividad,
por eso no es directamente comparable con la temperatura diurna L2.

Usa el cliente M2M y el token del propio Landsat-v1 (.env), nunca contrasena.
Uso: (cargar ../Landsat-v1/.env en el entorno) python -I scripts/descargar_noche.py <area.shp> <salida> <desde> <hasta>
"""
import sys
from datetime import datetime
from pathlib import Path

# reutiliza el cliente M2M de Landsat-v1 (repo hermano); token en su .env
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Landsat-v1"))

import geopandas as gpd  # noqa: E402
import rasterio  # noqa: E402
from rasterio.windows import from_bounds  # noqa: E402

from landsat_downloader import M2MClient  # noqa: E402

DATASET_L1 = "landsat_ot_c2_l1"
MEDIA_VENTANA_M = 10_000


def main(shp: Path, salida: Path, desde: str, hasta: str) -> None:
    area = gpd.read_file(shp)
    c = area.to_crs(4326).geometry.union_all().centroid
    cli = M2MClient()
    cli.login()
    escenas = cli.scene_search(c.y, c.x, 1, datetime.fromisoformat(desde), datetime.fromisoformat(hasta),
                               max_cloud=100, dataset=DATASET_L1)
    noct = [e for e in escenas if e["displayId"].split("_")[2][:3] in ("119", "120")]
    print(len(escenas), "escenas L1;", len(noct), "nocturnas")
    # una version por escena: si ya hay T2 se descarta la RT (tiempo real) de la misma toma
    clave = lambda d: "_".join(d.split("_")[i] for i in (0, 2, 3))  # noqa: E731
    con_t2 = {clave(e["displayId"]) for e in noct if not e["displayId"].endswith("_RT")}
    noct = [e for e in noct if not (e["displayId"].endswith("_RT") and clave(e["displayId"]) in con_t2)]
    for e in sorted(noct, key=lambda e: e["displayId"]):
        did = e["displayId"]
        dest = salida / did
        if (dest / "listo").exists():
            continue
        urls = cli.get_band_urls(e["entityId"], DATASET_L1, {"lwir11": "_B10.TIF"})
        if "lwir11" not in urls:
            print("sin URL", did)
            continue
        dest.mkdir(parents=True, exist_ok=True)
        with rasterio.open(urls["lwir11"]) as src:
            cc = area.to_crs(src.crs).geometry.union_all().centroid
            win = from_bounds(cc.x - MEDIA_VENTANA_M, cc.y - MEDIA_VENTANA_M,
                              cc.x + MEDIA_VENTANA_M, cc.y + MEDIA_VENTANA_M,
                              src.transform).round_offsets().round_lengths()
            datos = src.read(1, window=win, boundless=True, fill_value=0)
            perfil = {"driver": "GTiff", "dtype": datos.dtype, "count": 1, "width": datos.shape[1],
                      "height": datos.shape[0], "crs": src.crs, "transform": src.window_transform(win),
                      "nodata": 0, "compress": "deflate"}
        if not datos.any():
            print("fuera de la escena", did)
            (dest / "listo").write_text("vacio")
            continue
        with rasterio.open(dest / "lwir11.tif", "w", **perfil) as dst:
            dst.write(datos, 1)
        (dest / "listo").write_text("ok")
        print("ok", did)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4])
