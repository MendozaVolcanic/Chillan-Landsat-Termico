"""Prueba dirigida de las correcciones U01 a U06, U12 y U26, con clics reales."""
import os, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageStat

URL = os.environ.get("URL_VISOR", "http://localhost:8765/")
errs = []


def foto(page):
    return Image.open(io.BytesIO(page.locator('#mapa').screenshot())).convert('RGB')


def dif(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def fila(page, fecha):
    page.locator(f'#tb tr:has(td:text-is("{fecha}"))').first.click()
    page.wait_for_timeout(700)


with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 1366, 'height': 768})
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(URL, wait_until='networkidle', timeout=120000)
    page.wait_for_selector('#tb tr')
    print('resumen:', page.inner_text('#resumen')[:90])
    # U01: noches sin actividad, temperatura contra onda corta
    for f in ['2026-09-01', '2026-09-24', '2026-10-11', '2026-11-19']:
        fila(page, f)
        page.click('button[data-capa=temp]'); page.wait_for_timeout(600); a = foto(page)
        page.click('button[data-capa=swir]'); page.wait_for_timeout(600); c = foto(page)
        print(f'U01 {f} dif temp/swir = {dif(a, c):.1f}  escala {page.input_value("#tmin")} a {page.input_value("#tmax")}  etiquetas {page.inner_text("#cbarEt")!r}')
    page.click('button[data-capa=temp]')
    # U02-U04: fichas de dia
    for f in ['2026-11-02', '2026-09-15', '2026-11-18', '2026-09-23', '2026-10-25', '2026-09-07']:
        fila(page, f)
        print(f'FICHA {f}:', page.inner_text('#ficha').replace('\n', ' | '))
    print('GALERIA 2026-11-02:', page.locator('.mini:has(b:text-is("2026-11-02"))').inner_text().replace('\n', ' | '))
    # U12: color real de noche
    fila(page, '2026-09-01')
    page.click('button[data-capa=rgb]'); page.wait_for_timeout(500)
    print('U12 aviso:', page.inner_text('#avisoCapa'), '| activo:', page.eval_on_selector_all('#barraCapas button.activo', 'bs=>bs.map(b=>b.dataset.capa)'))
    page.click('button[data-capa=temp]')
    # U05: flecha en el deslizador avanza una fecha
    i0 = page.input_value('#sl'); page.focus('#sl'); page.keyboard.press('ArrowRight'); page.wait_for_timeout(500)
    print('U05 deslizador', i0, '->', page.input_value('#sl'))
    i0 = page.input_value('#sl'); page.focus('#op'); page.keyboard.press('ArrowLeft'); page.wait_for_timeout(500)
    print('U05 intensidad: deslizador de fecha', i0, '->', page.input_value('#sl'))
    # U06: desde = hasta
    page.fill('#tmin', '10'); page.fill('#tmax', '10'); page.press('#tmax', 'Tab'); page.wait_for_timeout(500)
    print('U06 aviso:', page.inner_text('#avisoEsc'), '| auto:', page.is_checked('#escAuto'))
    page.fill('#tmax', ''); page.press('#tmax', 'Tab'); page.wait_for_timeout(300)
    print('U10 vacio:', page.inner_text('#avisoEsc'))
    page.check('#escAuto'); page.wait_for_timeout(400)
    print('auto de nuevo:', page.input_value('#tmin'), page.input_value('#tmax'), repr(page.inner_text('#avisoEsc')))
    # U26: extremos
    fila(page, '2026-09-01')
    print('U26 primera: anterior deshabilitado =', page.is_disabled('#prev'))
    fila(page, '2026-11-28')
    print('U26 ultima: siguiente deshabilitado =', page.is_disabled('#next'))
    # U11: filtros apagados
    for c in page.locator('.filtro').all(): c.uncheck()
    page.wait_for_timeout(400)
    print('U11:', page.inner_text('#tb')[:80])
    print('errores de consola:', errs)
    b.close()
