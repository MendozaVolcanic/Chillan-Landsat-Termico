"""Actualizacion automatica: integra al visor las pasadas nuevas de Landsat 8/9.

Por que: USGS publica cada pasada sobre el crater con dias o semanas de atraso
(el nivel 2 del 10-nov tardo dos semanas; las nocturnas salen primero como RT,
preliminares, y despues como T2). Revisar el catalogo a mano cada semana es lo que
dejo el 26-nov esperando. Este script lo hace solo:

1. Lee en docs/datos.json que pasadas ya estan publicadas (fecha, dia o noche, escena).
2. Busca en el catalogo USGS M2M todo lo que cubre el crater desde el 1-sep-2026:
   de dia, nivel 2 (temperatura de superficie), path 233 row 085; de noche, nivel 1
   (paths 119 y 120: la orbita ascendente). De noche USGS no produce nivel 2.
3. Baja, recortada a 20 km del crater, cada pasada que falta, y la version definitiva
   (T1/T2) de cada noche publicada como RT. Nada mas.
4. Regenera el sitio con generar_plataforma.py (que conserva lo ya publicado) y
   comprueba que cada pasada bajada quedo en datos.json. Si no, falla en voz alta.

Las reglas de nubes no cambian: de dia las aplica el visor (nubladoDia, y la revision
a ojo en REVISION_VISUAL de docs/index.html manda); de noche, el gradiente con la
altitud (> -5 C/km = nublada) lo calcula el generador para todas las pasadas.

Credenciales: USGS_USERNAME y USGS_M2M_TOKEN en el entorno (ver scripts/m2m.py).
Uso: python -I scripts/actualizar.py [--solo-revisar]
Salida: imprime lo integrado; si existe la variable RESUMEN_ACTUALIZACION, escribe ahi
un JSON con las fechas nuevas (el flujo de GitHub lo usa para avisar a Nicolas).
"""
import json
import os
import sys
import urllib.request as u
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from m2m import DATASET_L1, DATASET_L2, M2M  # noqa: E402

DESDE = "2026-09-01"
MEDIA_VENTANA_M = 10_000
DIA = {"lwir11": "_ST_B10.TIF", "qa": "_ST_QA.TIF", "qa_pixel": "_QA_PIXEL.TIF", "qa_radsat": "_QA_RADSAT.TIF",
       "blue": "_SR_B2.TIF", "green": "_SR_B3.TIF", "red": "_SR_B4.TIF", "nir08": "_SR_B5.TIF",
       "swir16": "_SR_B6.TIF", "swir22": "_SR_B7.TIF", "mtl": "_MTL.txt"}
NOCHE = {"lwir11": "_B10.TIF", "nir08": "_B5.TIF", "swir16": "_B6.TIF", "swir22": "_B7.TIF", "mtl": "_MTL.txt"}
# escenas que cubren la caja del crater en el catalogo pero no la ventana (se bajaron y vinieron vacias)
OMITIDAS = RAIZ / "scripts" / "escenas_omitidas.json"


def fecha_de(display_id):
    f = display_id.split("_")[3]
    return f"{f[:4]}-{f[4:6]}-{f[6:]}"


def definitiva(display_id):
    return 0 if display_id.endswith("_RT") else 1


def publicadas():
    d = json.loads((RAIZ / "docs" / "datos.json").read_text(encoding="utf-8"))
    return {(e["fecha"], e["tipo"]): e["escena"] for e in d["escenas"]}


def pendientes(cli, ya, omitidas, hasta):
    """Escenas del catalogo que hay que bajar: [(tipo, escena M2M)]."""
    out = []
    for e in cli.buscar(DATASET_L2, DESDE, hasta):
        did = e["displayId"]
        if "_233085_" in did and (fecha_de(did), "dia") not in ya and did not in omitidas:
            out.append(("dia", e))
    noches = {}
    for e in cli.buscar(DATASET_L1, DESDE, hasta):
        did = e["displayId"]
        if did.split("_")[2][:3] in ("119", "120") and did not in omitidas:
            noches.setdefault(fecha_de(did), []).append(e)
    for fecha, escenas in noches.items():
        mejor = max(definitiva(e["displayId"]) for e in escenas)
        previa = ya.get((fecha, "noche"))
        if previa is not None and definitiva(previa) >= mejor:
            continue  # ya publicada en su mejor version disponible
        # todas las filas (158 y 159) de la mejor version: el generador elige la que cubre mas
        out += [("noche", e) for e in escenas if definitiva(e["displayId"]) == mejor]
    return out


def recortar(url, area, destino):
    """Ventana de 20 km centrada en el crater, leida por rango HTTP sin bajar la escena."""
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(url) as src:
        c = area.to_crs(src.crs).geometry.union_all().centroid  # igual que los scripts de descarga
        win = from_bounds(c.x - MEDIA_VENTANA_M, c.y - MEDIA_VENTANA_M, c.x + MEDIA_VENTANA_M,
                          c.y + MEDIA_VENTANA_M, src.transform).round_offsets().round_lengths()
        datos = src.read(1, window=win, boundless=True, fill_value=src.nodata or 0)
        perfil = {"driver": "GTiff", "dtype": datos.dtype, "count": 1, "width": datos.shape[1],
                  "height": datos.shape[0], "crs": src.crs, "transform": src.window_transform(win),
                  "nodata": src.nodata if src.nodata is not None else 0, "compress": "deflate"}
    with rasterio.open(destino, "w", **perfil) as dst:
        dst.write(datos, 1)
    return bool(datos.any())


def bajar(cli, tipo, escena, area):
    """Baja una escena a datos_pc/ (dia) o datos_noche/ (noche). Devuelve False si vino vacia."""
    did = escena["displayId"]
    dataset, sufijos, carpeta = ((DATASET_L2, DIA, "datos_pc") if tipo == "dia" else (DATASET_L1, NOCHE, "datos_noche"))
    dest = RAIZ / carpeta / did
    if (dest / "listo").exists():
        return (dest / "lwir11.tif").exists()
    urls = cli.urls(dataset, escena, sufijos)
    faltan = set(sufijos) - set(urls)
    if faltan:
        raise RuntimeError(f"{did}: USGS no entrego {sorted(faltan)}")
    dest.mkdir(parents=True, exist_ok=True)
    mtl = u.urlopen(urls.pop("mtl"), timeout=120).read()
    if did.encode() not in mtl:
        raise RuntimeError(f"{did}: el MTL bajado es de otra escena")
    (dest / "MTL.txt").write_bytes(mtl)
    if not recortar(urls.pop("lwir11"), area, dest / "lwir11.tif"):
        (dest / "lwir11.tif").unlink()
        (dest / "listo").write_text("vacio")
        return False
    for nombre, url in urls.items():
        recortar(url, area, dest / f"{nombre}.tif")
    (dest / "listo").write_text("ok")
    return True


def main(solo_revisar=False):
    import geopandas as gpd
    cli = M2M()  # corta aqui, con error, si no hay credenciales
    cli.entrar()
    ya = publicadas()
    omitidas = set(json.loads(OMITIDAS.read_text(encoding="utf-8"))) if OMITIDAS.exists() else set()
    hasta = (date.today() + timedelta(days=1)).isoformat()
    try:
        tareas = pendientes(cli, ya, omitidas, hasta)
        print(f"catalogo USGS revisado {date.today()}: {len(ya)} pasadas publicadas, {len(tareas)} escenas por bajar")
        for tipo, e in tareas:
            print(f"  {tipo:5s} {e['displayId']}")
        if solo_revisar or not tareas:
            return {"nuevas": [], "reemplazadas": []}
        area = gpd.read_file(RAIZ / "shape" / "area.shp")
        nuevas_omitidas = []
        for tipo, e in tareas:
            if not bajar(cli, tipo, e, area):
                print("  fuera de la ventana:", e["displayId"])
                nuevas_omitidas.append(e["displayId"])
    finally:
        cli.salir()
    if nuevas_omitidas:
        OMITIDAS.write_text(json.dumps(sorted(omitidas | set(nuevas_omitidas)), indent=1), encoding="utf-8")
    import generar_plataforma
    generar_plataforma.main()
    despues = publicadas()
    # cada fecha con una escena bajada (no vacia) tiene que haber quedado publicada en su mejor version
    nuevas, reemplazadas = [], []
    for tipo, e in tareas:
        did = e["displayId"]
        if did in nuevas_omitidas:
            continue
        k = (fecha_de(did), tipo)
        if k not in despues or definitiva(despues[k]) < definitiva(did):
            raise RuntimeError(f"{did} se bajo pero no quedo publicada en datos.json ({despues.get(k)})")
        item = {"fecha": k[0], "tipo": tipo, "escena": despues[k]}
        if k in ya:
            if ya[k] != despues[k] and item not in reemplazadas:
                item["antes"] = ya[k]
                reemplazadas.append(item)
        elif item not in nuevas:
            nuevas.append(item)
    for x in nuevas:
        print("NUEVA", x["fecha"], x["tipo"], x["escena"])
    for x in reemplazadas:
        print("REEMPLAZADA", x["fecha"], x["tipo"], x["antes"], "->", x["escena"])
    return {"nuevas": nuevas, "reemplazadas": reemplazadas}


VISOR = "https://mendozavolcanic.github.io/Chillan-Landsat-Termico/"
GRADIENTE_NUBE = -5.0  # C/km; el mismo umbral que nubladaNoche en docs/index.html


def coma(v, dec):
    """Numero con coma decimal y signo menos tipografico, como en el visor."""
    return "sin dato" if v is None else f"{v:.{dec}f}".replace(".", ",").replace("-", "−")


def aviso(res):
    """Texto para Nicolas (issue de GitHub): que se integro y que conviene mirar a ojo.

    De dia la mascara de nubes de USGS se equivoca sobre el volcan nevado (marco nube
    el 7-sep sin nube visible), y la revision a ojo en color real manda: cada fecha de
    dia nueva se lista para revisarla y, si hace falta, sumarla a REVISION_VISUAL.
    De noche se informa el gradiente con la altitud y si cae cerca del umbral.
    """
    if not res["nuevas"] and not res["reemplazadas"]:
        return ""
    esc = {(e["fecha"], e["tipo"]): e for e in json.loads((RAIZ / "docs" / "datos.json").read_text(encoding="utf-8"))["escenas"]}
    L = [f"Se integraron pasadas nuevas de Landsat al [visor]({VISOR}).", ""]
    dias = [x for x in res["nuevas"] if x["tipo"] == "dia"]
    if dias:
        L += ["**De día: revisar a ojo en «Color real»** (la máscara de nubes de USGS se equivoca sobre el volcán nevado; "
              "si la revisión contradice al visor, agregar la fecha a `REVISION_VISUAL` en `docs/index.html`):", ""]
        L += [f"- [ ] {x['fecha']}: nubes en la escena completa según USGS {coma(esc[(x['fecha'], 'dia')].get('nube_escena'), 0)} %" for x in dias]
        L.append("")
    noches = [x for x in res["nuevas"] + res["reemplazadas"] if x["tipo"] == "noche"]
    if noches:
        L += ["**De noche** (nublada si la temperatura baja menos de 5 °C por km de altura; antes del 6-dic ninguna noche "
              "cayó entre −5,8 y −3,9, así que un valor en ese tramo es dudoso):", ""]
        for x in sorted(noches, key=lambda x: x["fecha"]):
            g = esc[(x["fecha"], "noche")]["gradiente_altitud"]
            ver = "nublada" if g > GRADIENTE_NUBE else "despejada"
            duda = " **(en el tramo dudoso: mirar el infrarrojo de onda corta)**" if -5.8 <= g <= -3.9 else ""
            prev = " (versión preliminar RT)" if x["escena"].endswith("_RT") else ""
            cambio = f", reemplaza a {x['antes']}" if "antes" in x else ""
            L.append(f"- {x['fecha']}: {coma(g, 1)} °C/km, {ver}{duda}{prev}{cambio}")
        L.append("")
    L.append("_Aviso automático del flujo «Actualizar pasadas Landsat». Cerrar el issue cuando se revise._")
    return "\n".join(L)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # el aviso lleva signos (−, °) que la consola cp1252 no tiene
    res = main(solo_revisar="--solo-revisar" in sys.argv)
    res["aviso"] = aviso(res)
    if res["aviso"]:
        print(res["aviso"])
    if os.environ.get("RESUMEN_ACTUALIZACION"):
        Path(os.environ["RESUMEN_ACTUALIZACION"]).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
