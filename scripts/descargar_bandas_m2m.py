"""Baja desde USGS M2M ventanas de bandas que Planetary Computer no tiene.

Dos usos:
- dia: la escena L2 del 10-nov (no esta en Planetary Computer). Se guarda con
  los mismos nombres que descargar_pc.py, en datos_pc/, para que el generador
  la trate igual que las demas.
- noche: bandas 5, 6 y 7 (OLI) de las nocturnas L1. De noche no hay luz solar
  reflejada, asi que en el infrarrojo de onda corta (1,6 y 2,2 um) solo se ven
  fuentes de calor intensas, como lava o fuego (USGS EROS, 13-abr-2026; Blackett
  2014, doi:10.3390/rs6032282).

Usa el token M2M de Landsat-v1 (.env cargado en el entorno), nunca contrasena.
Uso:
  python -I scripts/descargar_bandas_m2m.py dia LC08_L2SP_233085_20261110_20261124_02_T1 shape/area.shp datos_pc
  python -I scripts/descargar_bandas_m2m.py noche - shape/area.shp datos_noche
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Landsat-v1"))

import geopandas as gpd  # noqa: E402
import rasterio  # noqa: E402
from rasterio.windows import from_bounds  # noqa: E402

from landsat_downloader import M2MClient  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
MEDIA_VENTANA_M = 10_000
DIA = {"lwir11": "_ST_B10.TIF", "qa": "_ST_QA.TIF", "qa_pixel": "_QA_PIXEL.TIF", "qa_radsat": "_QA_RADSAT.TIF",
       "blue": "_SR_B2.TIF", "green": "_SR_B3.TIF", "red": "_SR_B4.TIF", "nir08": "_SR_B5.TIF",
       "swir16": "_SR_B6.TIF", "swir22": "_SR_B7.TIF", "mtl": "_MTL.txt"}
NOCHE = {"nir08": "_B5.TIF", "swir16": "_B6.TIF", "swir22": "_B7.TIF"}


def urls_de(cli, dataset, display_id, bandas):
    """URL de descarga por banda, emparejando por el nombre de archivo en la URL."""
    f = display_id.split("_")[3]
    fecha = f"{f[:4]}-{f[4:6]}-{f[6:]}"
    r = cli._call("scene-search", {"datasetName": dataset, "maxResults": 50, "sceneFilter": {
        "acquisitionFilter": {"start": fecha, "end": fecha},
        "spatialFilter": {"filterType": "mbr", "lowerLeft": {"latitude": -36.88, "longitude": -71.39},
                          "upperRight": {"latitude": -36.86, "longitude": -71.37}}}}) or {}
    ent = next((s for s in r.get("results", []) if s.get("displayId") == display_id), None)
    if ent is None:
        return {}
    opts = cli._call("download-options", {"datasetName": dataset, "entityIds": [ent["entityId"]]}) or []
    # hay mas de una opcion "Band File" (una por familia de bandas): se juntan todas
    sd = [s for o in opts if "Band File" in (o.get("productName") or "") and o.get("available")
          for s in (o.get("secondaryDownloads") or [])]
    pedir = {}
    for nombre, suf in bandas.items():
        e = next((s for s in sd if s["displayId"] == display_id + suf), None)
        if e:
            pedir[nombre] = e
    res = cli._call("download-request", {"downloads": [{"entityId": e["entityId"], "productId": e["id"]}
                                                       for e in pedir.values()]}) or {}
    # la URL no trae el nombre del archivo; el entityId de cada descarga si (con "_" en vez de ".")
    disp = res.get("availableDownloads", [])
    out = {}
    for nombre, e in pedir.items():
        a = next((x for x in disp if e["displayId"].replace(".", "_") in x.get("entityId", "")), None)
        if a:
            out[nombre] = a["url"]
    return out


def recortar(url, area, destino):
    with rasterio.open(url) as src:
        c = area.to_crs(src.crs).geometry.union_all().centroid
        win = from_bounds(c.x - MEDIA_VENTANA_M, c.y - MEDIA_VENTANA_M, c.x + MEDIA_VENTANA_M,
                          c.y + MEDIA_VENTANA_M, src.transform).round_offsets().round_lengths()
        datos = src.read(1, window=win, boundless=True, fill_value=src.nodata or 0)
        perfil = {"driver": "GTiff", "dtype": datos.dtype, "count": 1, "width": datos.shape[1],
                  "height": datos.shape[0], "crs": src.crs, "transform": src.window_transform(win),
                  "nodata": src.nodata, "compress": "deflate"}
    with rasterio.open(destino, "w", **perfil) as dst:
        dst.write(datos, 1)


def main(modo, display_id, shp, salida):
    import urllib.request as u
    area = gpd.read_file(shp)
    cli = M2MClient()
    cli.login()
    if modo == "dia":
        dest = salida / display_id
        dest.mkdir(parents=True, exist_ok=True)
        urls = urls_de(cli, "landsat_ot_c2_l2", display_id, DIA)
        faltan = set(DIA) - set(urls) - {"mtl"}
        assert not faltan, f"faltan bandas: {faltan}"
        if "mtl" in urls:
            mtl = u.urlopen(urls.pop("mtl"), timeout=120).read()
        else:
            # el MTL de nivel 2 no siempre se empareja por entityId; se usa el del tar original
            mtl = next((RAIZ / "datos" / display_id).glob("*_MTL.txt")).read_bytes()
        assert display_id.encode() in mtl, "el MTL bajado no es de la escena pedida"
        (dest / "MTL.txt").write_bytes(mtl)
        for nombre, url in urls.items():
            recortar(url, area, dest / f"{nombre}.tif")
        (dest / "listo").write_text("ok")
        print("ok", display_id)
        return
    for d in sorted(salida.iterdir()):
        if not (d / "lwir11.tif").exists() or (d / "swir22.tif").exists():
            continue
        urls = urls_de(cli, "landsat_ot_c2_l1", d.name, NOCHE)
        if set(urls) != set(NOCHE):
            print("sin bandas", d.name, sorted(urls))
            continue
        for nombre, url in urls.items():
            recortar(url, area, d / f"{nombre}.tif")
        print("ok", d.name)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
