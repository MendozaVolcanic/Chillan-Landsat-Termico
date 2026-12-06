"""Genera el sitio docs/ (GitHub Pages): datos.json + imagenes PNG + index.html.

Todas las fechas, diurnas y nocturnas, se reproyectan a UNA misma grilla Web
Mercator de 10 km de lado centrada en el area. Asi el navegador puede recalcular,
para cualquier area que el usuario dibuje, temperatura y nubosidad en todas las
fechas a la vez, sin servidor.

Fuentes y origen de cada escena (se muestra en el visor):
- "equipo": las 8 escenas diurnas que el equipo bajo a OneDrive (tar USGS L2).
  Sus pixeles se leen de Planetary Computer: se verifico que son identicos bit a
  bit al tar (escena 2026-11-18). La del 10-nov no esta en Planetary Computer y
  se lee del tar recortado (datos/).
- "descargada_dia": diurnas que faltaban (7 y 15-sep), Planetary Computer.
- "descargada_noche": nocturnas, USGS M2M nivel 1 (scripts/descargar_noche.py).

Temperatura:
- Dia: producto L2 ST (temperatura de superficie, con correccion atmosferica y
  de emisividad). K = DN*MULT + ADD del MTL.
- Noche: temperatura de BRILLO desde nivel 1, L = ML*DN + AL, T = K2/ln(K1/L+1),
  coeficientes del MTL propio de cada escena (scripts/descargar_mtl_noche.py).
  Sin correccion atmosferica: no comparar en absoluto con el dia.

Nubosidad de noche: la mascara QA_PIXEL nocturna de USGS viene vacia (todas las
celdas validas en 0, auditoria/nubes_noche/INFORME.md), asi que no sirve. Se usa el
gradiente de temperatura con la altitud (campo gradiente_altitud, C/km, modelo de
elevacion Copernicus GLO-30): con cielo despejado el terreno se enfria con la
altura (-5,8 a -9,6 C/km en las 12 noches claras); bajo una capa de nubes el
satelite mide el tope de la nube y la relacion desaparece (-3,9 a +2,9 C/km).
Ninguna noche cae en el hueco; el visor marca nublada si el gradiente es > -5.

Nubosidad de dia: bits de QA_PIXEL,
separados porque significan cosas distintas sobre un volcan:
  bit 3 nube, bit 2 cirro, bit 4 sombra de nube, bit 5 nieve.
La sombra se reporta aparte porque el algoritmo confunde lava y roca oscura con
sombra (76 % del area el 25-oct, con cielo despejado).

Uso: python -I scripts/generar_plataforma.py
"""
import base64
import io
import json
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_bounds

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"
MEDIA_M = 5_000  # media ventana en metros de terreno
PIX_M = 30.0
DST = "EPSG:3857"
DEM_URL = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S37_00_W072_00_DEM/"
           "Copernicus_DSM_COG_10_S37_00_W072_00_DEM.tif")
GRADIENTE_EXCLUIR_C = 15.0  # celdas mas de 15 C sobre la mediana (el crater) no entran a la recta
EQUIPO = {"2026-09-23", "2026-10-01", "2026-10-09", "2026-10-17", "2026-10-25",
          "2026-11-02", "2026-11-10", "2026-11-18"}


def definitiva(escena):
    """1 si la escena es version definitiva de USGS (T1 o T2), 0 si es preliminar (RT)."""
    return 0 if escena.endswith("_RT") else 1


def coef(mtl, clave):
    return float(re.search(rf"{clave}\s*=\s*([-+\d.eE]+)", mtl).group(1))


def grilla(area):
    c = area.to_crs(DST).geometry.union_all().centroid
    lat = area.to_crs(4326).geometry.union_all().centroid.y
    escala = 1 / np.cos(np.radians(lat))  # Mercator estira con la latitud
    m, p = MEDIA_M * escala, PIX_M * escala
    n = int(round(2 * m / p))
    tr = from_origin(c.x - m, c.y + m, p, p)
    # limites exactos de la grilla de n x n celdas (auditoria A06: antes 2*m, no n*p)
    ll = transform_bounds(DST, "EPSG:4326", c.x - m, c.y + m - n * p, c.x - m + n * p, c.y + m)
    return tr, n, [[ll[1], ll[0]], [ll[3], ll[2]]]


def a_grilla(ruta, tr, n, nearest=True, fn=None):
    with rasterio.open(ruta) as s:
        x = s.read(1)
        src_tr, crs, nod = s.transform, s.crs, s.nodata
    x = fn(x) if fn else x.astype("float32")
    out = np.full((n, n), np.nan, "float32")
    reproject(x.astype("float32"), out, src_transform=src_tr, src_crs=crs, dst_transform=tr,
              dst_crs=DST, src_nodata=np.nan, dst_nodata=np.nan,
              resampling=Resampling.nearest if nearest else Resampling.bilinear)
    return out


def b64(arr):
    return base64.b64encode(arr.tobytes()).decode()


def guardar_png(nombre, r, g, b, hi, gamma=1.0):
    est = lambda x: np.clip(np.nan_to_num(x) / hi, 0, 1) ** gamma  # noqa: E731
    rgba = np.dstack([est(r), est(g), est(b), ~np.isnan(r)]) * 255
    Image.fromarray(rgba.astype("uint8"), "RGBA").save(DOCS / "img" / nombre, optimize=True)
    return f"img/{nombre}"


def temp_l2(mtl):
    m, a = coef(mtl, "TEMPERATURE_MULT_BAND_ST_B10"), coef(mtl, "TEMPERATURE_ADD_BAND_ST_B10")
    return lambda dn: np.where(dn == 0, np.nan, dn * m + a - 273.15)


def temp_brillo(k):
    def f(dn):
        rad = dn * k["ML"] + k["AL"]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = k["K2"] / np.log(k["K1"] / rad + 1) - 273.15
        return np.where(dn == 0, np.nan, t)
    return f


def registro_base(fecha, hora, sat, tipo, origen, producto, escena, t, tr):
    # fondo = mediana de toda la ventana de 10 km; con nube queda muy frio y la
    # anomalia (T del area - fondo) se achica: asi se reconoce una noche nublada (A04)
    return {"fecha": fecha, "hora": hora, "satelite": sat, "tipo": tipo, "origen": origen,
            "producto": producto, "escena": escena, "fondo": round(float(np.nanmedian(t)), 1),
            "nivel": escena.split("_")[1] + " " + escena.split("_")[-1],
            "temp": b64(np.where(np.isnan(t), -32768, np.round(t * 10)).astype("<i2"))}


def dia(d, tr, n, desde_tar=False):
    if desde_tar:
        mtl = next(d.glob("*_MTL.txt")).read_text()
        rut = {"lwir11": next(d.glob("*ST_B10.TIF")), "qa_pixel": next(d.glob("*QA_PIXEL.TIF")),
               "qa": next(d.glob("*_ST_QA.TIF"))}
    else:
        mtl = (d / "MTL.txt").read_text()
        rut = {p.stem: p for p in d.glob("*.tif")}
    fecha = re.search(r"DATE_ACQUIRED = (\S+)", mtl).group(1)
    hora = re.search(r'SCENE_CENTER_TIME = "(\d\d:\d\d)', mtl).group(1)
    origen = "equipo" if fecha in EQUIPO else "descargada_dia"
    t = a_grilla(rut["lwir11"], tr, n, fn=temp_l2(mtl))
    qa = a_grilla(rut["qa_pixel"], tr, n, fn=lambda x: np.where(x == 1, np.nan, x.astype("float32")))
    q = np.nan_to_num(qa).astype("uint16")
    # bits de salida: 1 nube (QA bit 3), 2 cirro (bit 2), 4 sombra (bit 4), 8 nieve (bit 5),
    # 16 borde de nube o nube dilatada (bit 1, A02), 32 SWIR 6 o 7 saturado (QA_RADSAT bits 5 y 6, A16)
    mask = (((q >> 3) & 1) | (((q >> 2) & 1) << 1) | (((q >> 4) & 1) << 2) | (((q >> 5) & 1) << 3)
            | (((q >> 1) & 1) << 4)).astype("uint8")
    if "qa_radsat" in rut:
        rs = np.nan_to_num(a_grilla(rut["qa_radsat"], tr, n)).astype("uint16")
        mask |= ((((rs >> 5) & 1) | ((rs >> 6) & 1)) << 5).astype("uint8")
    mask[np.isnan(qa)] = 255
    # incertidumbre de la temperatura (ST_QA, K x 0,01; A03), guardada en decimas de K
    inc = a_grilla(rut["qa"], tr, n, fn=lambda x: np.where(x == -9999, np.nan, x * 0.01))
    inc_b = np.where(np.isnan(inc), 255, np.clip(np.round(inc * 10), 0, 254)).astype("uint8")
    r = registro_base(fecha, hora, "Landsat " + d.name[3], "dia", origen,
                      "L2 temperatura de superficie", d.name, t, tr)
    r.update(qa=b64(mask), inc=b64(inc_b), nube_escena=coef(mtl, "CLOUD_COVER"))
    if "swir22" in rut:
        sr = {}
        for b, k in [("blue", 2), ("green", 3), ("red", 4), ("nir08", 5), ("swir16", 6), ("swir22", 7)]:
            m_, a_ = coef(mtl, f"REFLECTANCE_MULT_BAND_{k}"), coef(mtl, f"REFLECTANCE_ADD_BAND_{k}")
            sr[k] = a_grilla(rut[b], tr, n, fn=lambda x, m_=m_, a_=a_: np.where(x == 0, np.nan, x * m_ + a_))
        r["rgb"] = guardar_png(f"{fecha}_rgb.png", sr[4], sr[3], sr[2], 1.0, 0.5)
        r["swir"] = guardar_png(f"{fecha}_swir.png", sr[7], sr[6], sr[5], 0.6)
    return r


NOCHE_SWIR_MAX = 10.0  # W/m2/sr/um; fondo nocturno ~0,01, focos activos hasta ~31 (medido en las 35 noches)


def noche(tr, n, area):
    regs = {}
    for d in sorted((RAIZ / "datos_noche").iterdir()):
        if not (d / "lwir11.tif").exists():
            continue
        partes = d.name.split("_")
        fecha = f"{partes[3][:4]}-{partes[3][4:6]}-{partes[3][6:]}"
        # coeficientes del MTL propio de cada escena (A09; scripts/descargar_mtl_noche.py)
        mtl = (d / "MTL.txt").read_text()
        assert d.name in mtl, f"MTL ajeno en {d}"
        k = {"ML": coef(mtl, "RADIANCE_MULT_BAND_10"), "AL": coef(mtl, "RADIANCE_ADD_BAND_10"),
             "K1": coef(mtl, "K1_CONSTANT_BAND_10"), "K2": coef(mtl, "K2_CONSTANT_BAND_10")}
        t = a_grilla(d / "lwir11.tif", tr, n, fn=temp_brillo(k))
        validos = np.isfinite(t).mean()
        # filas 158 y 159 se traslapan: por fecha, la version definitiva (T1/T2) antes que la
        # preliminar (RT), y entre iguales la que cubre mas de la ventana
        if fecha in regs and regs[fecha][0] >= (definitiva(d.name), validos):
            continue
        hora = re.search(r'SCENE_CENTER_TIME = "(\d\d:\d\d)', mtl).group(1)
        r = registro_base(fecha, hora, "Landsat " + d.name[3], "noche", "descargada_noche",
                          "L1 temperatura de brillo", d.name, t, tr)
        regs[fecha] = ((definitiva(d.name), validos), r, d, mtl)
    out = []
    for _, r, d, mtl in regs.values():
        if (d / "swir22.tif").exists():
            # SWIR nocturno: sin sol, solo emite en 1,6 y 2,2 um lo que esta a cientos de grados.
            # Radiancia (W/m2/sr/um) con los coeficientes del MTL; misma escala fija en todas las noches.
            rad = {}
            for b, k in [("nir08", 5), ("swir16", 6), ("swir22", 7)]:
                m_, a_ = coef(mtl, f"RADIANCE_MULT_BAND_{k}"), coef(mtl, f"RADIANCE_ADD_BAND_{k}")
                rad[k] = a_grilla(d / f"{b}.tif", tr, n, fn=lambda x, m_=m_, a_=a_: np.where(x == 0, np.nan, x * m_ + a_))
            r["swir"] = guardar_png(f"{r['fecha']}_swir_noche.png", rad[7], rad[6], rad[5], NOCHE_SWIR_MAX, 0.5)
        out.append(r)
    return out


LAVA_UMBRAL_C = 15.0   # exceso sobre la mediana de la ventana, de noche
LAVA_MIN_NOCHES = 2


def gradiente_altitud(regs, tr, n):
    """Pendiente de la temperatura contra la altitud (C/km) en cada pasada de noche.

    Por que: de noche no hay detector de nubes. Con cielo despejado el terreno se
    enfria con la altura; si una nube tapa el volcan, el satelite mide su tope y
    esa relacion se pierde. El crater (celdas > mediana + 15 C) se excluye para
    que la actividad no tuerza la recta. Verificado por otro camino en
    auditoria/nubes_noche/verificacion_independiente.py (diferencia < 0,05 C/km).
    """
    dem = a_grilla(DEM_URL, tr, n, nearest=False).ravel()
    for r in regs:
        if r["tipo"] != "noche":
            continue
        t = np.frombuffer(base64.b64decode(r["temp"]), dtype="<i2").astype("float32")
        t = np.where(t == -32768, np.nan, t / 10)
        ok = np.isfinite(t) & np.isfinite(dem)
        frio = ok & (t <= np.nanmedian(t) + GRADIENTE_EXCLUIR_C)
        r["gradiente_altitud"] = round(float(np.polyfit(dem[frio] / 1000, t[frio], 1)[0]), 1)


def zona_lava(regs, tr, n):
    """Zona con anomalia termica nocturna persistente, como poligono WGS84.

    Por que de noche: sin sol, una celda solo queda mucho mas caliente que su
    entorno si tiene calor propio. Se resta la mediana de la ventana de 10 km
    (el fondo frio de esa noche) y se cuenta en cuantas noches cada celda supera
    el umbral. Pedir 2 noches descarta un valor aislado.
    Control: en las noches tranquilas de septiembre el criterio da 0 celdas.
    El pixel nativo de la banda 10 es de 100 m: el contorno sale mas ancho que la
    lava real. Es la zona termicamente anomala, no un mapeo del flujo.
    """
    from rasterio.features import shapes
    from shapely.geometry import shape as a_geom
    from shapely.ops import unary_union
    cuenta = np.zeros((n, n), int)
    por_noche = {}
    for r in regs:
        if r["tipo"] != "noche":
            continue
        t = np.frombuffer(base64.b64decode(r["temp"]), "<i2").reshape(n, n).astype(float)
        t[t == -32768] = np.nan
        t /= 10
        sobre = (t - np.nanmedian(t)) > LAVA_UMBRAL_C
        cuenta += sobre
        por_noche[r["fecha"]] = int(sobre.sum())
    m = (cuenta >= LAVA_MIN_NOCHES).astype("uint8")
    geoms = [a_geom(g) for g, v in shapes(m, mask=m == 1, transform=tr) if v == 1]
    poli = gpd.GeoSeries([unary_union(geoms)], crs=DST).to_crs(4326)
    return json.loads(poli.to_json()), int(m.sum()), por_noche


def sumar_previas(regs):
    """Junta lo recien calculado con las pasadas ya publicadas en docs/datos.json.

    Por que: los datos crudos (datos_pc/, datos_noche/) viven solo en el computador y
    no en git, y la actualizacion automatica corre en GitHub Actions bajando solo las
    pasadas nuevas. datos.json guarda todo lo que el visor usa de cada pasada
    (temperatura, mascara, imagenes en docs/img/), asi que sirve de memoria: una pasada
    publicada se conserva aunque sus crudos no esten aqui. Si una fecha esta en los dos
    lados gana la version definitiva (T2 reemplaza a RT) y, entre iguales, la recien
    calculada. Asi correr el generador en el computador no borra lo que integro
    Actions, ni al reves.
    """
    previo = DOCS / "datos.json"
    if not previo.exists():
        return regs
    nuevos = {(r["fecha"], r["tipo"]): r for r in regs}
    for p in json.loads(previo.read_text(encoding="utf-8"))["escenas"]:
        k = (p["fecha"], p["tipo"])
        if k not in nuevos or definitiva(p["escena"]) > definitiva(nuevos[k]["escena"]):
            p.pop("gradiente_altitud", None)  # se recalcula con el resto
            nuevos[k] = p
    return list(nuevos.values())


def main():
    area = gpd.read_file(RAIZ / "shape" / "area.shp")
    tr, n, bounds = grilla(area)
    (DOCS / "img").mkdir(parents=True, exist_ok=True)
    regs = []
    for d in sorted((RAIZ / "datos_pc").iterdir()):
        if "20260830" in d.name:
            continue  # anterior a septiembre
        regs.append(dia(d, tr, n))
    regs += noche(tr, n, area)
    regs = sumar_previas(regs)
    regs.sort(key=lambda r: (r["fecha"], r["tipo"] == "dia"))  # noche (03 UTC) antes que dia (14 UTC), A20
    gradiente_altitud(regs, tr, n)
    lava, celdas_lava, por_noche = zona_lava(regs, tr, n)
    print("zona de lava:", celdas_lava, "celdas; celdas sobre umbral por noche:", por_noche)
    out = {"ancho": n, "alto": n, "bounds": bounds, "area": json.loads(area.to_crs(4326).to_json()),
           "lava": lava, "lava_criterio": {"umbral_c": LAVA_UMBRAL_C, "min_noches": LAVA_MIN_NOCHES,
                                           "celdas": celdas_lava, "por_noche": por_noche},
           "generado": __import__("datetime").date.today().isoformat(), "escenas": regs}
    (DOCS / "datos.json").write_text(json.dumps(out), encoding="utf-8")
    for r in regs:
        print(r["fecha"], r["tipo"], r["origen"], r["escena"][:40])
    print(len(regs), "fechas;", round((DOCS / "datos.json").stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
