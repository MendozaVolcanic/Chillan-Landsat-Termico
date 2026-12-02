"""Instrumento comun: abrir el visor publicado, huella de estado (solo LECTURA) y diferencia de pixeles."""
import hashlib, io, json, time
from PIL import Image, ImageChops

import os
URL = os.environ.get("URL_VISOR", "https://mendozavolcanic.github.io/Chillan-Landsat-Termico/")

LEER_ESTADO = r"""() => {
 const q = s => document.querySelector(s);
 const h = s => { let x = 0; for (let i = 0; i < s.length; i++) { x = (x * 31 + s.charCodeAt(i)) | 0 } return x };
 const imgs = [...document.querySelectorAll('#mapa img.leaflet-image-layer')].map(i => ({src: i.src.startsWith('data:') ? 'data#' + h(i.src) : i.src.split('/').slice(-2).join('/'), op: i.style.opacity}));
 const btn = [...document.querySelectorAll('#barraCapas button')].map(b => ({k: b.dataset.capa, dis: b.disabled, act: b.classList.contains('activo'), title: b.title}));
 const selRow = q('#tb tr.sel'); const selMini = q('.mini.sel');
 const av = q('#avisoCapa');
 return {
  ficha: q('#ficha').innerText,
  fecha: (q('#ficha b') || {}).innerText,
  overlays: imgs, botones: btn,
  aviso: av.style.display === 'none' ? '' : av.innerText,
  sl: q('#sl').value, slmax: q('#sl').max,
  filaSel: selRow ? selRow.dataset.i + ' ' + selRow.cells[0].innerText + ' ' + selRow.cells[1].innerText : null,
  nFilasSel: document.querySelectorAll('#tb tr.sel').length,
  miniSel: selMini ? selMini.dataset.i + ' ' + selMini.querySelector('b').innerText : null,
  nFilas: document.querySelectorAll('#tb tr').length,
  nMini: document.querySelectorAll('.mini').length,
  verNube: {checked: q('#verNube').checked, dis: q('#verNube').disabled, title: q('#verNube').parentElement.title},
  infoArea: q('#infoArea').innerText,
  lectura: q('#lectura').innerText,
  area: (q('input[name=area]:checked') || {}).value,
  dibujos: document.querySelectorAll('#mapa path.leaflet-interactive').length,
 };
}"""


def esperar_mapa(page, timeout=15):
    """Espera a que no queden teselas cargando y a que las imagenes superpuestas esten completas."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        pend = page.evaluate("""() => [...document.querySelectorAll('#mapa img')].filter(i => !i.complete).length""")
        if pend == 0:
            break
        time.sleep(0.2)
    time.sleep(0.35)


def foto_mapa(page):
    esperar_mapa(page)
    b = page.locator('#mapa').screenshot()
    return Image.open(io.BytesIO(b)).convert('RGB')


def foto(page, sel):
    b = page.locator(sel).screenshot()
    return Image.open(io.BytesIO(b)).convert('RGB')


def dif(a, b, umbral=30):
    """Fraccion de pixeles que cambian mas de `umbral` en algun canal."""
    if a.size != b.size:
        return 1.0
    d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > umbral else 0)
    return sum(1 for v in d.getdata() if v) / (a.size[0] * a.size[1])


def hash_img(im):
    return hashlib.sha1(im.tobytes()).hexdigest()[:10]


def abrir(p, ancho=1920, alto=1080, consola=None):
    br = p.chromium.launch()
    ctx = br.new_context(viewport={'width': ancho, 'height': alto}, accept_downloads=True)
    page = ctx.new_page()
    if consola is not None:
        page.on('console', lambda m: consola.append(f'[{m.type}] {m.text}'))
        page.on('pageerror', lambda e: consola.append(f'[pageerror] {e}'))
    page.goto(URL, wait_until='networkidle', timeout=120000)
    page.wait_for_function("document.querySelectorAll('.mini').length > 0", timeout=120000)
    esperar_mapa(page)
    return br, page


def estado(page):
    return page.evaluate(LEER_ESTADO)


def ir_a_primera(page):
    # clic real en "anterior" hasta que la ficha no cambie
    prev = None
    for _ in range(40):
        f = estado(page)['fecha']
        if f == prev:
            break
        prev = f
        (page.locator('#prev').click() if page.locator('#prev').is_enabled() else print('  [#prev deshabilitado]'))
