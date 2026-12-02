"""02_stac_pc_inventario.py
Mide: que escenas Landsat (cualquier path/row, cualquier plataforma) tiene Planetary
Computer (landsat-c2-l2) sobre el centroide del area entre dos fechas, SIN el filtro
"_233085_" que aplica scripts/descargar_pc.py:33. Guarda la respuesta cruda.
Preguntas del instrumento:
 (1) Si el catalogo no respondiera o el filtro espacial estuviera mal, fallaria? Si:
     imprime el numero de features y el punto consultado; 0 features = SIN DATO, no "no hay".
 (2) Si el instrumento estuviera muerto, se veria distinto? Si: no imprime filas.
Uso: python -I 02_stac_pc_inventario.py <area.shp> <desde> <hasta> <salida.json>
"""
import json, sys, urllib.request as u
import geopandas as gpd
shp, desde, hasta, sal = sys.argv[1:5]
c = gpd.read_file(shp).to_crs(4326).geometry.union_all().centroid
print('centroide lon,lat', c.x, c.y)
q = {"collections": ["landsat-c2-l2"], "limit": 200,
     "intersects": {"type": "Point", "coordinates": [c.x, c.y]}, "datetime": f"{desde}/{hasta}"}
req = u.Request("https://planetarycomputer.microsoft.com/api/stac/v1/search", json.dumps(q).encode(), {"Content-Type": "application/json"})
r = json.load(u.urlopen(req, timeout=90))
json.dump(r, open(sal, 'w'))
fs = sorted(r["features"], key=lambda f: f["properties"]["datetime"])
print('features', len(fs), 'links next?', [l['rel'] for l in r.get('links', [])])
for f in fs:
    p = f["properties"]
    print(f["id"], p["datetime"], p.get("platform"), 'path', p.get("landsat:wrs_path"), 'row', p.get("landsat:wrs_row"),
          'cloud', p.get("eo:cloud_cover"), 'tier', p.get("landsat:collection_category"), 'sun_el', p.get("view:sun_elevation"),
          'scene_id', p.get("landsat:scene_id"))
