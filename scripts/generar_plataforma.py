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
  coeficientes de banda 10 constantes por sensor (verificados identicos en los
  10 MTL diurnos). Sin correccion atmosferica: no comparar en absoluto con el dia.

Nubosidad (solo dia; de noche USGS no entrega mascara util): bits de QA_PIXEL,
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
EQUIPO = {"2026-09-23", "2026-10-01", "2026-10-09", "2026-10-17", "2026-10-25",
          "2026-11-02", "2026-11-10", "2026-11-18"}


def coef(mtl, clave):
    return float(re.search(rf"{clave}\s*=\s*([-+\d.eE]+)", mtl).group(1))


def grilla(area):
    c = area.to_crs(DST).geometry.union_all().centroid
    lat = area.to_crs(4326).geometry.union_all().centroid.y
    escala = 1 / np.cos(np.radians(lat))  # Mercator estira con la latitud
    m, p = MEDIA_M * escala, PIX_M * escala
    n = int(round(2 * m / p))
    tr = from_origin(c.x - m, c.y + m, p, p)
    ll = transform_bounds(DST, "EPSG:4326", c.x - m, c.y - m, c.x + m, c.y + m)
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
    return {"fecha": fecha, "hora": hora, "satelite": sat, "tipo": tipo, "origen": origen,
            "producto": producto, "escena": escena,
            "temp": b64(np.where(np.isnan(t), -32768, np.round(t * 10)).astype("<i2"))}


def dia(d, tr, n, desde_tar=False):
    if desde_tar:
        mtl = next(d.glob("*_MTL.txt")).read_text()
        rut = {"lwir11": next(d.glob("*ST_B10.TIF")), "qa_pixel": next(d.glob("*QA_PIXEL.TIF"))}
    else:
        mtl = (d / "MTL.txt").read_text()
        rut = {p.stem: p for p in d.glob("*.tif")}
    fecha = re.search(r"DATE_ACQUIRED = (\S+)", mtl).group(1)
    hora = re.search(r'SCENE_CENTER_TIME = "(\d\d:\d\d)', mtl).group(1)
    origen = "equipo" if fecha in EQUIPO else "descargada_dia"
    t = a_grilla(rut["lwir11"], tr, n, fn=temp_l2(mtl))
    qa = a_grilla(rut["qa_pixel"], tr, n, fn=lambda x: np.where(x == 1, np.nan, x.astype("float32")))
    q = np.nan_to_num(qa).astype("uint16")
    mask = (((q >> 3) & 1) | (((q >> 2) & 1) << 1) | (((q >> 4) & 1) << 2) | (((q >> 5) & 1) << 3)).astype("uint8")
    mask[np.isnan(qa)] = 255
    r = registro_base(fecha, hora, "Landsat " + d.name[3], "dia", origen,
                      "L2 temperatura de superficie", d.name, t, tr)
    r.update(qa=b64(mask), nube_escena=coef(mtl, "CLOUD_COVER"))
    if "swir22" in rut:
        sr = {}
        for b, k in [("blue", 2), ("green", 3), ("red", 4), ("nir08", 5), ("swir16", 6), ("swir22", 7)]:
            m_, a_ = coef(mtl, f"REFLECTANCE_MULT_BAND_{k}"), coef(mtl, f"REFLECTANCE_ADD_BAND_{k}")
            sr[k] = a_grilla(rut[b], tr, n, fn=lambda x, m_=m_, a_=a_: np.where(x == 0, np.nan, x * m_ + a_))
        r["rgb"] = guardar_png(f"{fecha}_rgb.png", sr[4], sr[3], sr[2], 1.0, 0.5)
        r["swir"] = guardar_png(f"{fecha}_swir.png", sr[7], sr[6], sr[5], 0.6)
    return r


def constantes_sensor():
    """Coeficientes de banda 10 por satelite, desde los MTL diurnos; exige que sean unicos."""
    ks = {}
    for f in (RAIZ / "datos_pc").glob("*/MTL.txt"):
        mtl = f.read_text()
        k = {"ML": coef(mtl, "RADIANCE_MULT_BAND_10"), "AL": coef(mtl, "RADIANCE_ADD_BAND_10"),
             "K1": coef(mtl, "K1_CONSTANT_BAND_10"), "K2": coef(mtl, "K2_CONSTANT_BAND_10")}
        sat = f.parent.name[:4]
        assert ks.setdefault(sat, k) == k, f"coeficientes distintos en {f}"
    return ks


def noche(tr, n, area):
    ks = constantes_sensor()
    regs = {}
    for d in sorted((RAIZ / "datos_noche").iterdir()):
        if not (d / "lwir11.tif").exists():
            continue
        partes = d.name.split("_")
        fecha = f"{partes[3][:4]}-{partes[3][4:6]}-{partes[3][6:]}"
        t = a_grilla(d / "lwir11.tif", tr, n, fn=temp_brillo(ks[d.name[:4]]))
        validos = np.isfinite(t).mean()
        # filas 158 y 159 se traslapan: por fecha, la que cubre mas de la ventana
        if fecha in regs and regs[fecha][0] >= validos:
            continue
        r = registro_base(fecha, "03:2x", "Landsat " + d.name[3], "noche", "descargada_noche",
                          "L1 temperatura de brillo", d.name, t, tr)
        r["hora"] = "~03:20"
        r["nivel_proceso"] = partes[1]
        regs[fecha] = (validos, r)
    return [r for _, r in regs.values()]


LAVA_UMBRAL_C = 15.0   # exceso sobre la mediana de la ventana, de noche
LAVA_MIN_NOCHES = 2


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


def main():
    area = gpd.read_file(RAIZ / "shape" / "area.shp")
    tr, n, bounds = grilla(area)
    (DOCS / "img").mkdir(parents=True, exist_ok=True)
    regs = []
    for d in sorted((RAIZ / "datos_pc").iterdir()):
        if "20260830" in d.name:
            continue  # anterior a septiembre
        regs.append(dia(d, tr, n))
    regs.append(dia(next((RAIZ / "datos").glob("LC08_L2SP_233085_20261110_*")), tr, n, desde_tar=True))
    regs += noche(tr, n, area)
    regs.sort(key=lambda r: (r["fecha"], r["tipo"]))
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
