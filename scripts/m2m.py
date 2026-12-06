"""Cliente minimo del USGS M2M (catalogo y descarga de Landsat Collection 2).

Por que propio y no el de Landsat-v1: la actualizacion automatica corre en GitHub
Actions con solo este repo; depender del codigo de otro proyecto la romperia si
ese proyecto cambia. Son cuatro llamadas: login-token, scene-search,
download-options y download-request.

Credenciales: USGS_USERNAME y USGS_M2M_TOKEN en el entorno (token de aplicacion
M2M, nunca contrasena). Si faltan o vienen vacias se corta con error: en GitHub
Actions un secret ausente se lee como texto vacio, y sin este control el flujo
terminaria "verde" sin haber revisado nada.
"""
import os

import requests

API = "https://m2m.cr.usgs.gov/api/api/json/stable"
DATASET_L1 = "landsat_ot_c2_l1"
DATASET_L2 = "landsat_ot_c2_l2"
# punto del crater (caja de ~2 km): todas las escenas que lo cubren
CRATER = {"filterType": "mbr", "lowerLeft": {"latitude": -36.88, "longitude": -71.39},
          "upperRight": {"latitude": -36.86, "longitude": -71.37}}


class FaltaCredencial(SystemExit):
    pass


class M2M:
    def __init__(self):
        self.usuario = os.environ.get("USGS_USERNAME", "").strip()
        self.token = os.environ.get("USGS_M2M_TOKEN", "").strip()
        if not self.usuario or not self.token:
            raise FaltaCredencial(
                "[ERROR] Faltan USGS_USERNAME o USGS_M2M_TOKEN (o estan vacias). "
                "En GitHub Actions: revisar los secrets del repo. En el computador: cargar ../Landsat-v1/.env.")
        self.s = requests.Session()
        self.clave = None

    def _post(self, endpoint, cuerpo):
        h = {"X-Auth-Token": self.clave} if self.clave else {}
        r = self.s.post(f"{API}/{endpoint}", json=cuerpo, headers=h, timeout=120)
        r.raise_for_status()
        d = r.json()
        if d.get("errorCode"):
            raise RuntimeError(f"M2M {endpoint}: {d['errorCode']} {d.get('errorMessage', '')}")
        return d.get("data")

    def entrar(self):
        self.clave = self._post("login-token", {"username": self.usuario, "token": self.token})
        if not self.clave:
            raise RuntimeError("M2M login-token no devolvio clave")

    def salir(self):
        try:
            self._post("logout", {})
        except Exception:  # cerrar sesion es cortesia: no debe tapar el resultado
            pass

    def buscar(self, dataset, desde, hasta):
        """Escenas que cubren el crater entre dos fechas (AAAA-MM-DD, inclusivas)."""
        r = self._post("scene-search", {"datasetName": dataset, "maxResults": 500, "sceneFilter": {
            "acquisitionFilter": {"start": desde, "end": hasta}, "spatialFilter": CRATER}}) or {}
        return r.get("results", [])

    def urls(self, dataset, escena, sufijos):
        """URL de descarga de cada archivo pedido de una escena.

        sufijos: {nombre: "_B10.TIF", ...}. La URL no trae el nombre del archivo; se
        empareja por el entityId de cada descarga, que si lo contiene con "_" en vez de "." y en
        mayusculas en la extension (..._MTL_TXT para ..._MTL.txt; medido el 6-dic-2026).
        """
        opts = self._post("download-options", {"datasetName": dataset, "entityIds": [escena["entityId"]]}) or []
        sec = [s for o in opts if "Band File" in (o.get("productName") or "") and o.get("available")
               for s in (o.get("secondaryDownloads") or [])]
        pedir = {}
        for nombre, suf in sufijos.items():
            e = next((s for s in sec if s["displayId"] == escena["displayId"] + suf), None)
            if e:
                pedir[nombre] = e
        if not pedir:
            return {}
        res = self._post("download-request", {"downloads": [
            {"entityId": e["entityId"], "productId": e["id"]} for e in pedir.values()]}) or {}
        disp = res.get("availableDownloads", []) + res.get("preparingDownloads", [])
        out = {}
        for nombre, e in pedir.items():
            clave = e["displayId"].replace(".", "_").upper()
            a = next((x for x in disp if clave in x.get("entityId", "").upper()), None)
            if a and a.get("url"):
                out[nombre] = a["url"]
        return out
