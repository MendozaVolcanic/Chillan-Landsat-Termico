"""Baja el MTL (metadato) propio de cada escena nocturna ya descargada.

Por que: la conversion a temperatura de brillo usa coeficientes del MTL. La
primera version tomaba los de las escenas diurnas (son constantes por sensor);
la auditoria externa (A09) mostro que USGS si entrega el MTL nocturno, asi que
ahora cada escena usa el suyo. El emparejamiento se hace por la URL entregada,
que contiene el nombre del archivo.

Uso: (cargar ../Landsat-v1/.env en el entorno) python -I scripts/descargar_mtl_noche.py datos_noche
"""
import sys
import urllib.request as u
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Landsat-v1"))

from landsat_downloader import M2MClient  # noqa: E402

DATASET_L1 = "landsat_ot_c2_l1"


def main(carpeta: Path) -> None:
    cli = M2MClient()
    cli.login()
    for d in sorted(carpeta.iterdir()):
        if not (d / "lwir11.tif").exists() or (d / "MTL.txt").exists():
            continue
        f = d.name.split("_")[3]
        fecha = f"{f[:4]}-{f[4:6]}-{f[6:]}"
        # busqueda por fecha y por el punto del crater; se empareja por nombre exacto
        r = cli._call("scene-search", {"datasetName": DATASET_L1, "maxResults": 50, "sceneFilter": {
            "acquisitionFilter": {"start": fecha, "end": fecha},
            "spatialFilter": {"filterType": "mbr", "lowerLeft": {"latitude": -36.88, "longitude": -71.39},
                              "upperRight": {"latitude": -36.86, "longitude": -71.37}}}}) or {}
        ents = [s_ for s_ in r.get("results", []) if s_.get("displayId") == d.name]
        if not ents:
            print("sin escena", d.name)
            continue
        opts = cli._call("download-options", {"datasetName": DATASET_L1, "entityIds": [ents[0]["entityId"]]}) or []
        sd = next((s for o in opts if "Band File" in (o.get("productName") or "") and o.get("available")
                   for s in (o.get("secondaryDownloads") or []) if s["displayId"].endswith("_MTL.txt")), None)
        if sd is None:
            print("sin MTL", d.name)
            continue
        res = cli._call("download-request", {"downloads": [{"entityId": sd["entityId"], "productId": sd["id"]}]}) or {}
        urls = [a["url"] for a in res.get("availableDownloads", [])]
        if not urls:
            print("MTL en preparacion", d.name)
            continue
        txt = u.urlopen(urls[0], timeout=120).read()
        assert d.name.encode() in txt, f"el MTL bajado no es de {d.name}"
        (d / "MTL.txt").write_bytes(txt)
        print("ok", d.name)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
