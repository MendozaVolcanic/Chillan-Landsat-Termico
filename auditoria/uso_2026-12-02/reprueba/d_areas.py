"""Areas (equipo, lava, dibujo poligono y rectangulo), sinNube, descargas, y combinaciones de capa/nube al cambiar de fecha."""
import json, os, csv, io
from playwright.sync_api import sync_playwright
from comun import *

os.makedirs('capturas/areas', exist_ok=True); os.makedirs('descargas', exist_ok=True)

def resumen(page, tag):
    e = estado(page)
    filas = page.evaluate("[...document.querySelectorAll('#tb tr')].map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    gal = page.evaluate("[...document.querySelectorAll('.mini')].map(m=>m.innerText.replace(/\\n/g,' | '))")
    return {'tag': tag, 'area': e['area'], 'info': e['infoArea'], 'ficha': e['ficha'].replace('\n', ' | '), 'filas': filas, 'gal': gal,
            'graf': foto(page, '#graf'), 'galimg': foto(page, '#galeria'), 'dibujos': e['dibujos']}

def comp(a, b):
    nf = sum(1 for x, y in zip(a['filas'], b['filas']) if x != y)
    return f"{a['tag']} -> {b['tag']}: filas distintas {nf}/{len(a['filas'])}, galeria texto distinto {sum(1 for x,y in zip(a['gal'],b['gal']) if x!=y)}/{len(a['gal'])}, dif graf {dif(a['graf'], b['graf']):.4f}, dif galeria img {dif(a['galimg'], b['galimg']) if a['galimg'].size==b['galimg'].size else 'tam distinto'}"

def bajar(page, sel, nombre):
    with page.expect_download() as d:
        page.locator(sel).click()
    path = f'descargas/{nombre}_{d.value.suggested_filename}'
    d.value.save_as(path)
    return path

with sync_playwright() as p:
    cons = []
    br, page = abrir(p, consola=cons)
    R = {}
    R['equipo'] = resumen(page, 'equipo'); print('EQUIPO info:', R['equipo']['info'], '| dibujos', R['equipo']['dibujos'])
    print('  fila 11-10:', [f for f in R['equipo']['filas'] if f[0] == '2026-11-10'])
    f_eq = bajar(page, '#bajarArea', 'equipo'); c_eq = bajar(page, '#bajarCsv', 'equipo')
    page.locator('input[name=area][value=lava]').click(); page.wait_for_timeout(1500)
    R['lava'] = resumen(page, 'lava'); print('LAVA info:', R['lava']['info'], '| dibujos', R['lava']['dibujos']); print(' ', comp(R['equipo'], R['lava']))
    print('  fila 11-10:', [f for f in R['lava']['filas'] if f[0] == '2026-11-10'])
    page.locator('#mapa').screenshot(path='capturas/areas/lava_mapa.png')
    f_lava = bajar(page, '#bajarArea', 'lava'); c_lava = bajar(page, '#bajarCsv', 'lava')
    # radio "Dibujada" deshabilitado antes de dibujar
    print('radio manual deshabilitado antes de dibujar:', page.locator('input[name=area][value=manual]').is_disabled())
    # dibujar poligono con clics reales
    mb = page.locator('#mapa').bounding_box(); cx, cy = mb['x'] + mb['width'] / 2, mb['y'] + mb['height'] / 2
    page.locator('.leaflet-draw-draw-polygon').click(); page.wait_for_timeout(300)
    pts = [(cx - 80, cy - 60), (cx + 90, cy - 50), (cx + 70, cy + 70), (cx - 60, cy + 60)]
    for x, y in pts:
        page.mouse.click(x, y); page.wait_for_timeout(250)
    page.mouse.click(*pts[0]); page.wait_for_timeout(2000)
    R['pol1'] = resumen(page, 'poligono1'); print('POLIGONO 1 info:', R['pol1']['info'], '| area', R['pol1']['area'], '| dibujos', R['pol1']['dibujos']); print(' ', comp(R['lava'], R['pol1']))
    page.locator('#mapa').screenshot(path='capturas/areas/pol1_mapa.png'); page.locator('#galeria').screenshot(path='capturas/areas/pol1_galeria.png')
    f_pol = bajar(page, '#bajarArea', 'pol1'); c_pol = bajar(page, '#bajarCsv', 'pol1')
    # segundo poligono
    page.locator('.leaflet-draw-draw-polygon').click(); page.wait_for_timeout(300)
    pts2 = [(cx - 300, cy - 150), (cx - 200, cy - 150), (cx - 200, cy - 60)]
    for x, y in pts2:
        page.mouse.click(x, y); page.wait_for_timeout(250)
    page.mouse.click(*pts2[0]); page.wait_for_timeout(2000)
    R['pol2'] = resumen(page, 'poligono2'); print('POLIGONO 2 info:', R['pol2']['info'], '| dibujos', R['pol2']['dibujos']); print(' ', comp(R['pol1'], R['pol2']))
    page.locator('#mapa').screenshot(path='capturas/areas/pol2_mapa.png')
    # rectangulo con arrastre real
    page.locator('.leaflet-draw-draw-rectangle').click(); page.wait_for_timeout(300)
    page.mouse.move(cx - 40, cy - 40); page.mouse.down(); page.mouse.move(cx + 10, cy + 5, steps=8); page.mouse.move(cx + 40, cy + 40, steps=8); page.mouse.up(); page.wait_for_timeout(2000)
    R['rect'] = resumen(page, 'rectangulo'); print('RECTANGULO info:', R['rect']['info'], '| dibujos', R['rect']['dibujos']); print(' ', comp(R['pol2'], R['rect']))
    c_rect = bajar(page, '#bajarCsv', 'rect'); f_rect = bajar(page, '#bajarArea', 'rect')
    # rectangulo diminuto (un clic casi sin arrastre)
    page.locator('.leaflet-draw-draw-rectangle').click(); page.wait_for_timeout(300)
    page.mouse.move(cx + 200, cy + 100); page.mouse.down(); page.mouse.move(cx + 203, cy + 102, steps=3); page.mouse.up(); page.wait_for_timeout(1500)
    e = estado(page); print('RECTANGULO DIMINUTO info:', e['infoArea'], '| area', e['area'], '| dibujos', e['dibujos'])
    # rectangulo fuera de la imagen (sobre el borde izquierdo del mapa, fuera de la ventana Landsat)
    page.locator('.leaflet-draw-draw-rectangle').click(); page.wait_for_timeout(300)
    page.mouse.move(mb['x'] + 20, mb['y'] + 250); page.mouse.down(); page.mouse.move(mb['x'] + 160, mb['y'] + 350, steps=10); page.mouse.up(); page.wait_for_timeout(2000)
    R['borde'] = resumen(page, 'rect_borde'); print('RECT EN EL BORDE info:', R['borde']['info'], '| ficha', R['borde']['ficha'][:200])
    page.locator('#infoArea').screenshot(path='capturas/areas/rect_borde_info.png')
    # volver al equipo y otra vez a manual
    page.locator('input[name=area][value=enviada]').click(); page.wait_for_timeout(1500)
    R['equipo2'] = resumen(page, 'equipo_de_nuevo'); print('VUELTA AL EQUIPO:', comp(R['equipo'], R['equipo2']), '| info', R['equipo2']['info'])
    page.locator('input[name=area][value=manual]').click(); page.wait_for_timeout(1500)
    e = estado(page); print('OTRA VEZ MANUAL info:', e['infoArea'], '| dibujos', e['dibujos'])
    # edicion: boton editar con area del equipo
    page.locator('input[name=area][value=enviada]').click(); page.wait_for_timeout(1000)
    page.locator('.leaflet-draw-edit-edit').click(); page.wait_for_timeout(500)
    page.screenshot(path='capturas/areas/modo_edicion.png')
    toolbar = page.evaluate("[...document.querySelectorAll('.leaflet-draw-actions a')].filter(a=>a.offsetParent).map(a=>a.innerText)")
    print('MODO EDICION, acciones visibles:', toolbar)
    page.locator('.leaflet-draw-actions a:visible', has_text='Cancel').first.click()
    print('Boton borrar existe:', page.locator('.leaflet-draw-edit-remove').count())
    # sinNube
    page.locator('input[name=area][value=enviada]').click(); page.wait_for_timeout(1000)
    a = resumen(page, 'sinNube_off'); page.locator('#sinNube').click(); page.wait_for_timeout(1500); b = resumen(page, 'sinNube_on')
    print('SIN NUBE:', comp(a, b))
    for x, y in zip(a['filas'], b['filas']):
        if x != y: print('   ', x[:9], '=>', y[:9])
    c_sn = bajar(page, '#bajarCsv', 'sinnube')
    page.locator('#sinNube').click(); page.wait_for_timeout(800)
    # combinaciones: Color real en dia y paso a noche
    page.locator('#tb tr').nth(1).click(); page.wait_for_timeout(600)  # 09-07 dia
    page.locator('#barraCapas button[data-capa=rgb]').click(); page.locator('#verNube').click(); page.wait_for_timeout(600)
    (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); page.wait_for_timeout(1200)
    e = estado(page); print('COLOR REAL + NUBES y paso a noche:', e['fecha'], '| botones', [(b['k'], 'act' if b['act'] else '', 'desh' if b['dis'] else '') for b in e['botones']], '| overlays', e['overlays'], '| aviso:', e['aviso'], '| verNube', e['verNube'])
    page.screenshot(path='capturas/areas/rgb_y_nube_en_noche.png')
    (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); page.wait_for_timeout(1200)
    e = estado(page); print('  dos noches despues y de vuelta a dia:', e['fecha'], '| overlays', e['overlays'], '| aviso:', e['aviso'])
    json.dump(cons, open('consola_d.json', 'w'))
    print('consola:', cons)
    print('ARCHIVOS', [f_eq, c_eq, f_lava, c_lava, f_pol, c_pol, c_rect, f_rect, c_sn])
    br.close()
