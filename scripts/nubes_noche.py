"""Medicion de nubosidad en las pasadas NOCTURNAS de Landsat 8/9 (U20, A25).

Por que: de noche USGS solo entrega nivel 1 y el visor calcula temperatura de
brillo de la banda 10. Si la noche estaba nublada, el satelite midio el tope de
la nube, no el suelo: un crater "frio" esa noche no significa que la actividad
paro. El criterio vigente (mediana de la ventana bajo -25 C) es un umbral fijo de
temperatura, y confunde "noche fria y despejada" con "nube". Aqui se mide la
nubosidad con evidencia independiente, por escena:

1. QA_PIXEL nocturno de USGS (CFMask en L1): se baja y se cuenta, por bit, que
   fraccion de la ventana marca nube, confianza de nube y cirro. Se mira si
   cambia entre noches o da lo mismo en todas (si no distingue nada, no sirve).
2. Textura del terreno: con cielo despejado la temperatura de brillo sigue el
   relieve (el aire y la nieve se enfrian con la altura) y la superficie es
   heterogenea; una capa de nube la tapa y la aplana. Se mide la correlacion
   temperatura-altitud (DEM Copernicus GLO-30, abierto) y la pendiente (C/km).
3. Diferencia banda 10 menos banda 11 (TIRS): sensible al vapor y a nube delgada;
   se reporta como indicador secundario.
4. Otro sensor a la misma hora: mascara de cielo despejado de GOES-Este ABI
   (producto ACM, cada 10 min, abierto en AWS), en el pixel del crater y en la
   ventana. Es la fuente mas independiente: otro instrumento, otro algoritmo.

Resultado (2-dic-2026, auditoria/nubes_noche/INFORME.md): el QA_PIXEL nocturno
vale 0 en todas las celdas validas de las 35 escenas (confianza de nube "no
asignada"): no distingue nada. El gradiente con la altitud si separa las noches.

Uso (cargar ../Landsat-v1/.env en el entorno para "bajar"):
  python -I scripts/nubes_noche.py bajar      # QA_PIXEL y B11 a datos_noche_extra/
  python -I scripts/nubes_noche.py medir      # tabla en auditoria/nubes_noche/
  python -I scripts/nubes_noche.py replica    # gradiente con todas las escenas
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ.parent / "Landsat-v1"))

EXTRA = RAIZ / "datos_noche_extra"
SALIDA = RAIZ / "auditoria" / "nubes_noche"
BANDAS_EXTRA = {"qa_pixel": "_QA_PIXEL.TIF", "lwir12": "_B11.TIF"}


def bajar():
    import geopandas as gpd
    from descargar_bandas_m2m import recortar, urls_de
    from landsat_downloader import M2MClient
    area = gpd.read_file(RAIZ / "shape" / "area.shp")
    cli = M2MClient()
    cli.login()
    for d in sorted((RAIZ / "datos_noche").iterdir()):
        dest = EXTRA / d.name
        if all((dest / f"{b}.tif").exists() for b in BANDAS_EXTRA):
            continue
        urls = urls_de(cli, "landsat_ot_c2_l1", d.name, BANDAS_EXTRA)
        if set(urls) != set(BANDAS_EXTRA):
            print("sin bandas", d.name, sorted(urls))
            continue
        dest.mkdir(parents=True, exist_ok=True)
        for nombre, url in urls.items():
            recortar(url, area, dest / f"{nombre}.tif")
        print("ok", d.name, flush=True)


DEM_URL = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S37_00_W072_00_DEM/"
           "Copernicus_DSM_COG_10_S37_00_W072_00_DEM.tif")
GOES = "https://noaa-goes19.s3.amazonaws.com"


def goes_xy(lat, lon, h, a, b, lon0):
    """Angulos de barrido x, y (rad) de la grilla fija GOES-R para un punto geodesico
    (proyeccion geoestacionaria con barrido en x; para el crater da los mismos x, y
    que pyproj con proj=geos, sweep=x: comprobado el 2-dic-2026)."""
    import numpy as np
    phi, lam = np.radians(lat), np.radians(lon - lon0)
    phic = np.arctan((b * b) / (a * a) * np.tan(phi))
    e2 = (a * a - b * b) / (a * a)
    rc = b / np.sqrt(1 - e2 * np.cos(phic) ** 2)
    sx = h - rc * np.cos(phic) * np.cos(lam)
    sy = -rc * np.cos(phic) * np.sin(lam)
    sz = rc * np.sin(phic)
    return np.arcsin(-sy / np.sqrt(sx * sx + sy * sy + sz * sz)), np.arctan(sz / sx)


def goes_acm(fecha, lat, lon):
    """Mascara de nubes ABI (ACM, 4 niveles) de GOES-19 en el crater, para las dos
    imagenes de disco completo que empiezan a las 03:10 y 03:20 UTC."""
    import re
    import urllib.request as u
    from datetime import date

    import fsspec
    import h5py
    import numpy as np
    doy = date.fromisoformat(fecha).timetuple().tm_yday
    lista = u.urlopen(f"{GOES}/?list-type=2&prefix=ABI-L2-ACMF/{fecha[:4]}/{doy:03d}/03/", timeout=60).read().decode()
    out = {}
    for clave in re.findall(r"<Key>([^<]+)</Key>", lista):
        ini = re.search(r"_s\d{7}(\d{4})", clave).group(1)
        if ini not in ("0310", "0320"):
            continue
        with fsspec.open(f"{GOES}/{clave}", "rb", block_size=2**20) as f, h5py.File(f, "r") as h:
            p = h["goes_imager_projection"].attrs
            a, b = float(p["semi_major_axis"][0]), float(p["semi_minor_axis"][0])
            hh = float(p["perspective_point_height"][0]) + a
            gx, gy = goes_xy(lat, lon, hh, a, b, float(p["longitude_of_projection_origin"][0]))
            xs = h["x"][:] * h["x"].attrs["scale_factor"][0] + h["x"].attrs["add_offset"][0]
            ys = h["y"][:] * h["y"].attrs["scale_factor"][0] + h["y"].attrs["add_offset"][0]
            i, j = int(np.argmin(abs(ys - gy))), int(np.argmin(abs(xs - gx)))
            acm = h["ACM"][i - 3:i + 4, j - 3:j + 4]
            dqf = h["DQF"][i - 3:i + 4, j - 3:j + 4]
            prob = h["Cloud_Probabilities"][i, j] * float(h["Cloud_Probabilities"].attrs["scale_factor"][0])
        c = acm[2:5, 2:5]
        out[ini] = {"acm_crater": int(acm[3, 3]), "dqf_crater": int(dqf[3, 3]), "prob_crater": round(prob, 2),
                    "nubes_3x3": int((c >= 2).sum()), "nubes_7x7": int((acm >= 2).sum()),
                    "dqf_malo_7x7": int((dqf != 0).sum())}
    return out


def medir():
    """Por noche (la escena que usa datos.json), en la grilla de 10 km del visor."""
    import base64
    import csv
    import json

    import geopandas as gpd
    import numpy as np
    from rasterio.features import rasterize
    from generar_plataforma import a_grilla, coef, grilla, temp_brillo

    area = gpd.read_file(RAIZ / "shape" / "area.shp")
    tr, n, _ = grilla(area)
    datos = json.loads((RAIZ / "docs" / "datos.json").read_text(encoding="utf-8"))
    assert datos["ancho"] == n
    en_area = rasterize(area.to_crs("EPSG:3857").geometry, (n, n), transform=tr).astype(bool)
    dem = a_grilla(DEM_URL, tr, n, nearest=False)
    print("DEM: altitud de la ventana", np.nanmin(dem).round(), "a", np.nanmax(dem).round(), "m")
    c = area.to_crs(4326).geometry.union_all().centroid
    filas = []
    for e in datos["escenas"]:
        if e["tipo"] != "noche":
            continue
        t = np.frombuffer(base64.b64decode(e["temp"]), "<i2").reshape(n, n).astype(float)
        t[t == -32768] = np.nan
        t /= 10
        ok = np.isfinite(t) & np.isfinite(dem)
        # textura: dispersion del entorno y como sigue al relieve
        p5, p25, p50, p75, p95 = np.nanpercentile(t, [5, 25, 50, 75, 95])
        r = np.corrcoef(dem[ok], t[ok])[0, 1]
        pend = np.polyfit(dem[ok] / 1000, t[ok], 1)[0]  # C por km
        fila = {"fecha": e["fecha"], "hora": e["hora"], "escena": e["escena"], "fondo_json": e["fondo"],
                "mediana": round(p50, 1), "iqr": round(p75 - p25, 1), "p95_p5": round(p95 - p5, 1),
                "r_altitud": round(r, 2), "pendiente_c_km": round(pend, 1),
                "max_area": round(np.nanmax(t[en_area]), 1),
                "anomalia": round(np.nanmax(t[en_area]) - e["fondo"], 1)}
        # QA_PIXEL nocturno y banda 11
        d = EXTRA / e["escena"]
        mtl = (RAIZ / "datos_noche" / e["escena"] / "MTL.txt").read_text()
        fila["cloud_cover_mtl"] = coef(mtl, "CLOUD_COVER")
        # control (no criterio): onda corta 2,2 um en el area. De noche solo emite lo
        # incandescente; una nube gruesa tambien lo tapa. Radiancia W/m2/sr/um.
        sw = RAIZ / "datos_noche" / e["escena"] / "swir22.tif"
        if sw.exists():
            m7, a7 = coef(mtl, "RADIANCE_MULT_BAND_7"), coef(mtl, "RADIANCE_ADD_BAND_7")
            s7 = a_grilla(sw, tr, n, fn=lambda x: np.where(x == 0, np.nan, x * m7 + a7))
            fila["swir22_max_area"] = round(float(np.nanmax(s7[en_area])), 2)
        # gradiente robusto: sin las celdas mas de 15 C sobre la mediana (calor del volcan)
        frio = ok & (t - p50 < 15)
        fila["pendiente_sin_calientes"] = round(np.polyfit(dem[frio] / 1000, t[frio], 1)[0], 1)
        if (d / "qa_pixel.tif").exists():
            q = a_grilla(d / "qa_pixel.tif", tr, n)
            v = np.isfinite(q) & (q != 1)
            qi = np.nan_to_num(q).astype("uint16")[v]
            pct = lambda m: round(100 * m.mean(), 1)  # noqa: E731
            fila.update(qa_valores=" ".join(f"{k}:{c_}" for k, c_ in zip(*np.unique(qi, return_counts=True))),
                        qa_nube_pct=pct((qi >> 3) & 1), qa_dilatada_pct=pct((qi >> 1) & 1),
                        qa_conf_nube_alta_pct=pct(((qi >> 8) & 3) == 3), qa_conf_nube_media_pct=pct(((qi >> 8) & 3) == 2),
                        qa_cirro_pct=pct((qi >> 2) & 1), qa_despejado_pct=pct((qi >> 6) & 1),
                        qa_nieve_pct=pct((qi >> 5) & 1))
        if (d / "lwir12.tif").exists():
            m11 = mtl  # coeficientes de la banda 11 del mismo MTL
            k11 = {"ML": coef(m11, "RADIANCE_MULT_BAND_11"), "AL": coef(m11, "RADIANCE_ADD_BAND_11"),
                   "K1": coef(m11, "K1_CONSTANT_BAND_11"), "K2": coef(m11, "K2_CONSTANT_BAND_11")}
            t11 = a_grilla(d / "lwir12.tif", tr, n, fn=temp_brillo(k11))
            dif = t - t11
            fila.update(b10_b11_mediana=round(np.nanmedian(dif), 2), b10_b11_iqr=round(
                np.subtract(*np.nanpercentile(dif, [75, 25])), 2))
        try:
            g = goes_acm(e["fecha"], c.y, c.x)
            for ini, val in g.items():
                for k, x in val.items():
                    fila[f"goes{ini}_{k}"] = x
        except Exception as ex:  # noqa: BLE001
            print("GOES sin dato", e["fecha"], ex)
        filas.append(fila)
        print(json.dumps(fila, ensure_ascii=False), flush=True)
    SALIDA.mkdir(parents=True, exist_ok=True)
    cols = sorted({k for f in filas for k in f}, key=lambda k: list(filas[0]).index(k) if k in filas[0] else 99)
    with open(SALIDA / "medicion_por_noche.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(filas)
    print("escrito", SALIDA / "medicion_por_noche.csv")


def replica():
    """Control de repetibilidad: el mismo gradiente con TODAS las escenas, incluidas las
    de la fila vecina (158 y 159 se toman con ~24 s de diferencia: mismo cielo)."""
    import geopandas as gpd
    import numpy as np
    from generar_plataforma import a_grilla, coef, grilla, temp_brillo
    area = gpd.read_file(RAIZ / "shape" / "area.shp")
    tr, n, _ = grilla(area)
    dem = a_grilla(DEM_URL, tr, n, nearest=False)
    for d in sorted((RAIZ / "datos_noche").iterdir(), key=lambda p: (p.name.split("_")[3], p.name)):
        mtl = (d / "MTL.txt").read_text()
        k = {"ML": coef(mtl, "RADIANCE_MULT_BAND_10"), "AL": coef(mtl, "RADIANCE_ADD_BAND_10"),
             "K1": coef(mtl, "K1_CONSTANT_BAND_10"), "K2": coef(mtl, "K2_CONSTANT_BAND_10")}
        t = a_grilla(d / "lwir11.tif", tr, n, fn=temp_brillo(k))
        ok = np.isfinite(t) & np.isfinite(dem)
        ok &= t - np.nanmedian(t) < 15
        if ok.mean() < 0.5:
            print(d.name, "cubre", round(ok.mean(), 2), "de la ventana: se omite")
            continue
        g = np.polyfit(dem[ok] / 1000, t[ok], 1)[0]
        print(d.name, "cubre", round(ok.mean(), 2), "gradiente", round(g, 1), "r", round(np.corrcoef(dem[ok], t[ok])[0, 1], 2))


if __name__ == "__main__":
    {"bajar": bajar, "medir": medir, "replica": replica}[sys.argv[1]]()
