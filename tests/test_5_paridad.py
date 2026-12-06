"""(7) Paridad numerica: la tabla del navegador (poligono del equipo) contra un recalculo en Python
hecho solo desde docs/datos.json. Defecto que atrapa: estadisticas mal calculadas o mal mostradas
(auditoria externa, instrumento auditoria/instrumentos/08_estadisticas_area_independiente.py).

El recalculo reproduce las reglas de la pagina, no su codigo:
  - temperatura int16 little endian en base64, decimas de C, SIN = -32768 (sin dato);
  - mascara uint8: bit 0 nube, 1 cirro, 2 sombra, 3 nieve, 4 borde de nube, 5 saturada; 255 = sin dato;
  - grilla de N x N celdas entre las esquinas de `bounds` proyectadas a Web Mercator (EPSG:3857);
  - una celda esta dentro si su centro cae en el poligono (regla par-impar sobre todos los anillos);
  - los vertices se redondean a 6 decimales, como hace Leaflet al pasar el area a GeoJSON.
"""
import base64
import json
import math
import urllib.request
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
import pytest


R = 6378137.0
MAX_LAT = 85.0511287798


def merc(lat, lon):
    d = math.pi / 180
    s = math.sin(max(min(MAX_LAT, lat), -MAX_LAT) * d)
    return R * lon * d, R * math.log((1 + s) / (1 - s)) / 2


def to_fixed(x, n=1):
    """Number.prototype.toFixed: valor binario exacto, empate hacia el de mayor modulo."""
    return str(Decimal(x).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def js_round(x):
    return math.floor(x + 0.5)


def r6(v):
    return math.floor(v * 1e6 + 0.5) / 1e6


def celdas_del_area(D):
    N = D['ancho']
    (s, w), (n, e) = D['bounds']
    x0, y0 = merc(n, w)  # esquina noroeste = P0
    x1, y1 = merc(s, e)  # esquina sureste = P1
    anillos = []
    for f in D['area']['features']:
        g = f['geometry']
        polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        for pol in polys:
            for anillo in pol:
                pts = []
                for lon, lat in anillo:
                    px, py = merc(r6(lat), r6(lon))
                    pts.append(((px - x0) / (x1 - x0) * N, (y0 - py) / (y0 - y1) * N))
                anillos.append(np.array(pts))
    todos = np.vstack(anillos)
    ii = np.arange(math.floor(todos[:, 0].min()), math.ceil(todos[:, 0].max()) + 1)
    jj = np.arange(math.floor(todos[:, 1].min()), math.ceil(todos[:, 1].max()) + 1)
    I, J = np.meshgrid(ii, jj)
    X, Y = I + 0.5, J + 0.5
    dentro = np.zeros(X.shape, bool)
    for a in anillos:
        xa, ya = a[:, 0], a[:, 1]
        xb, yb = np.roll(xa, 1), np.roll(ya, 1)
        for xi, yi, xj, yj in zip(xa, ya, xb, yb):
            if yi == yj:
                continue
            cruza = (yi > Y) != (yj > Y)
            dentro ^= cruza & (X < (xj - xi) * (Y - yi) / (yj - yi) + xi)
    ok = dentro & (I >= 0) & (J >= 0) & (I < N) & (J < N)
    return np.sort((J[ok] * N + I[ok]).ravel())


def recalcular(D):
    N = D['ancho']
    cel = celdas_del_area(D)
    filas = {}
    for e in D['escenas']:
        T = np.frombuffer(base64.b64decode(e['temp']), '<i2').reshape(-1)
        assert T.size == N * N
        t = T[cel].astype(np.int64)
        t = t[t != -32768]
        fila = {'tmax': to_fixed(int(t.max()) / 10) if t.size else '',
                'tmed': to_fixed(int(t.sum()) / t.size / 10) if t.size else '',
                'anom': to_fixed(int(t.max()) / 10 - e['fondo']) if t.size else ''}
        if 'qa' in e:
            Q = np.frombuffer(base64.b64decode(e['qa']), 'u1')[cel]
            q = Q[Q != 255].astype(np.int64)
            pc = [f'{js_round(100 * int(((q >> b) & 1).sum()) / q.size)}%' if q.size else '' for b in range(5)]
            fila.update(nube=pc[0], cirro=pc[1], sombra=pc[2], nieve=pc[3], borde=pc[4], sat=str(int(((q >> 5) & 1).sum())))
        else:
            # de noche no hay detector de USGS: la tabla marca la nubosidad estimada por el relieve
            nub = 'probable nube (relieve)' if e.get('gradiente_altitud', -99) > -5 else 'despejada (relieve)'
            fila.update(nube=nub, cirro='', sombra='', nieve='', borde='', sat='')
        filas[(e['fecha'], e['tipo'])] = fila
    return len(cel), filas


COLS = {'tmax': 3, 'tmed': 5, 'anom': 7, 'nube': 8, 'borde': 9, 'cirro': 10, 'sombra': 11, 'nieve': 12, 'sat': 13}


@pytest.fixture(scope='module')
def esperado(url_visor):
    # el datos.json del mismo sitio que se prueba (con VISOR_DIR o URL_VISOR no es el de docs/)
    with urllib.request.urlopen(url_visor + 'datos.json', timeout=60) as r:
        return recalcular(json.load(r))


def test_tabla_del_navegador_igual_al_recalculo_python(pagina, esperado):
    n_py, py = esperado
    assert pagina.evaluate("document.querySelector('input[name=area]:checked').value") == 'enviada'
    info = pagina.inner_text('#infoArea')
    assert info.startswith(f'{n_py} celdas'), f'celdas: Python {n_py}, navegador {info!r}'
    nav = pagina.evaluate("[...document.querySelectorAll('#tb tr')].map(r => [...r.cells].map(c => c.innerText.trim()))")
    assert len(nav) == len(py), f'filas: navegador {len(nav)}, datos.json {len(py)}'
    distintas = []
    for c in nav:
        tipo = 'dia' if c[1].startswith('día') else 'noche'
        esp = py[(c[0], tipo)]
        for k, j in COLS.items():
            if c[j] != esp[k]:
                distintas.append(f'{c[0]} {tipo} {k}: navegador {c[j]!r}, Python {esp[k]!r}')
    print(f'{len(nav)} fechas x {len(COLS)} columnas comparadas; {n_py} celdas en el area')
    assert not distintas, f'{len(distintas)} valores distintos:\n' + '\n'.join(distintas)


def test_control_el_recalculo_detecta_un_error_a_proposito(esperado, url_visor):
    """Linea base roja del instrumento: si la mascara se corre una columna, la comparacion debe fallar."""
    with urllib.request.urlopen(url_visor + 'datos.json', timeout=60) as r:
        D = json.load(r)
    for f in D['area']['features']:
        g = f['geometry']
        polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        for pol in polys:
            for anillo in pol:
                for p in anillo:
                    p[0] += 0.0004  # unos 35 m al este, mas de una celda
    _, corrido = recalcular(D)
    _, py = esperado
    cambios = sum(1 for k in py for c in COLS if py[k][c] != corrido[k][c])
    assert cambios > 10, f'el recalculo con el area corrida casi no cambia ({cambios} valores): instrumento muerto'
