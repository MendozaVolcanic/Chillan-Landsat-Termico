"""10_stac_usgs_inventario.py
Mide: que escenas Landsat 8/9 lista el catalogo STAC publico de USGS (landsatlook, sin login)
sobre el centroide del area, en las colecciones landsat-c2l1 y landsat-c2l2-st, entre dos
fechas. Sirve para contrastar: (a) las 23 noches, su hora real y su nivel; (b) si existe la
diurna del 26-nov y la del 10-nov; (c) si los items nocturnos listan un asset MTL.
Guarda la respuesta cruda.
Preguntas del instrumento:
 (1) Si el catalogo fallara o devolviera vacio, se confundiria con "no hay escenas"? Se imprime
     numberMatched/numberReturned y el codigo HTTP; vacio = SIN DATO.
 (2) Instrumento muerto? Sin respuesta no hay filas.
Uso: python -I 10_stac_usgs_inventario.py <area.shp> <desde> <hasta> <coleccion> <salida.json>
"""
import json, sys, urllib.request as u
import geopandas as gpd
shp, desde, hasta, col, sal = sys.argv[1:6]
c = gpd.read_file(shp).to_crs(4326).geometry.union_all().centroid
q = {"collections": [col], "limit": 200, "intersects": {"type": "Point", "coordinates": [c.x, c.y]}, "datetime": f"{desde}/{hasta}"}
req = u.Request("https://landsatlook.usgs.gov/stac-server/search", json.dumps(q).encode(), {"Content-Type": "application/json", "User-Agent": "auditoria-generica/1.0"})
resp = u.urlopen(req, timeout=120)
r = json.load(resp)
json.dump(r, open(sal, 'w'))
fs = sorted(r["features"], key=lambda f: f["properties"]["datetime"])
print('HTTP', resp.status, 'coleccion', col, 'numberMatched', r.get('numberMatched'), r.get('context'), 'devueltas', len(fs))
for f in fs:
    p = f["properties"]
    print(f["id"], p["datetime"], p.get("platform"), 'path', p.get("landsat:wrs_path"), 'row', p.get("landsat:wrs_row"),
          'cloud', p.get("eo:cloud_cover"), 'sun_el', p.get("view:sun_elevation"), 'corr', p.get("landsat:correction"),
          'cat', p.get("landsat:collection_category"), 'assets', ','.join(sorted(f["assets"].keys()))[:160])
