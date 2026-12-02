"""Fixtures de la bateria de regresion del visor (pendiente A22).

Que se prueba: por defecto la version LOCAL de docs/, servida con `python -m http.server`
en un puerto libre. Dos variables cambian el objetivo:
  URL_VISOR  : prueba un sitio ya levantado (por ejemplo el publicado en GitHub Pages).
  VISOR_DIR  : sirve otra carpeta en vez de docs/ (asi se hizo la linea base roja con ef7d158).

Los helpers de captura y la metrica `dif` se reutilizan del instrumento de la auditoria de uso
(auditoria/uso_2026-12-02/reprueba/comun.py), sin copiarlos.
"""
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / 'docs'
sys.path.insert(0, str(RAIZ / 'auditoria' / 'uso_2026-12-02' / 'reprueba'))
import comun  # noqa: E402  (helpers del auditor: estado, foto_mapa, dif, esperar_mapa)

# Errores de consola de todas las paginas abiertas en la sesion (prueba 6).
ERRORES_SESION = []
PAGINAS_ABIERTAS = []


def _puerto_libre():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


@pytest.fixture(scope='session')
def url_visor():
    url = os.environ.get('URL_VISOR')
    if url:
        yield url if url.endswith('/') else url + '/'
        return
    carpeta = Path(os.environ.get('VISOR_DIR', DOCS))
    puerto = _puerto_libre()
    proc = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1',
                             '--directory', str(carpeta)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f'http://127.0.0.1:{puerto}/'
    for _ in range(100):
        try:
            urllib.request.urlopen(url + 'index.html', timeout=1).close()
            break
        except OSError:
            time.sleep(0.1)
    else:
        proc.kill()
        pytest.fail(f'no levanto el servidor local sobre {carpeta}')
    print(f'\n[visor] sirviendo {carpeta} en {url}')
    yield url
    proc.terminate()
    proc.wait(10)


@pytest.fixture(scope='session')
def navegador():
    with sync_playwright() as p:
        br = p.chromium.launch()
        yield br
        br.close()


@pytest.fixture
def pagina(navegador, url_visor, request):
    """Visor cargado y listo (tabla y galeria dibujadas). Registra errores de consola."""
    ctx = navegador.new_context(viewport={'width': 1366, 'height': 768}, accept_downloads=True)
    page = ctx.new_page()
    page.set_default_timeout(15000)
    errores = []

    def _consola(m):
        if m.type == 'error':
            errores.append(f'[console.error] {m.text} @ {m.location.get("url", "")}')

    page.on('console', _consola)
    page.on('pageerror', lambda e: errores.append(f'[pageerror] {e}'))
    page.errores = errores
    page.goto(url_visor, wait_until='networkidle', timeout=120000)
    page.wait_for_function("document.querySelectorAll('.mini').length > 0 && document.querySelectorAll('#tb tr').length > 0",
                           timeout=120000)
    comun.esperar_mapa(page)
    PAGINAS_ABIERTAS.append(request.node.name)
    yield page
    ERRORES_SESION.extend(f'{request.node.name}: {e}' for e in errores)
    ctx.close()


# ---------- helpers compartidos por las pruebas ----------

def dif_mapa(a, b):
    """`comun.dif` sobre la zona comun de dos capturas del mapa.

    `comun.dif` devuelve 1.0 si los tamanos difieren, y el alto de #mapa sigue al del panel de la
    derecha (cambia unos pixeles con el texto de la ficha o un aviso). Sin este recorte, una prueba
    de «las capas difieren» pasaria por el tamano y no por el contenido. Leaflet deja el mapa anclado
    arriba a la izquierda cuando cambia el contenedor, asi que se recorta abajo y a la derecha.
    """
    (wa, ha), (wb, hb) = a.size, b.size
    assert abs(wa - wb) <= 10 and abs(ha - hb) <= 10, f'capturas del mapa de tamanos muy distintos: {a.size} y {b.size}'
    w, h = min(wa, wb), min(ha, hb)
    return comun.dif(a.crop((0, 0, w, h)), b.crop((0, 0, w, h)))


def ir_fila(page, fecha):
    """Clic real en la fila de la tabla con esa fecha."""
    page.locator(f'#tb tr:has(td:text-is("{fecha}"))').first.click()
    page.wait_for_timeout(600)


def capa(page, k):
    page.locator(f'#barraCapas button[data-capa={k}]').click()
    page.wait_for_timeout(300)


def sincronia(page):
    """Lo que muestra cada parte de la pagina sobre la fecha actual."""
    return page.evaluate(r"""() => {
      const q = s => document.querySelector(s);
      const fila = q('#tb tr.sel'), mini = q('.mini.sel');
      const ov = [...document.querySelectorAll('#mapa img.leaflet-image-layer')].map(i => i.src);
      const filas = [...document.querySelectorAll('#tb tr')].map(r => r.cells[0].innerText.trim());
      return {
        ficha: (q('#ficha b') || {}).innerText || null,
        fila: fila ? fila.cells[0].innerText.trim() : null,
        nFilasSel: document.querySelectorAll('#tb tr.sel').length,
        mini: mini ? mini.querySelector('b').innerText.trim() : null,
        nMiniSel: document.querySelectorAll('.mini.sel').length,
        sl: +q('#sl').value, filas: filas, overlays: ov,
      };
    }""")
