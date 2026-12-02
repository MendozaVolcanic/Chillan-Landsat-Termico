"""Escala de colores, transparencia, lectura con el mouse, herramientas de dibujo (idioma), diseno en 1366x768 y 1920x1080, consola."""
import json, os
from playwright.sync_api import sync_playwright
from comun import *

os.makedirs('capturas/escala', exist_ok=True); os.makedirs('capturas/diseno', exist_ok=True)

def poner(page, sel, v):
    loc = page.locator(sel); loc.click(click_count=3); page.keyboard.press('Control+A')
    if v == '':
        page.keyboard.press('Delete')
    else:
        page.keyboard.type(v)
    page.keyboard.press('Tab'); page.wait_for_timeout(700)

with sync_playwright() as p:
    cons = []
    br, page = abrir(p, consola=cons)
    page.locator('#tb tr', has_text='2026-11-10').click(); page.wait_for_timeout(800)
    base = foto_mapa(page); cb0 = foto(page, '#cbar')
    casos = [('0', '100'), ('60', '-20'), ('-20', ''), ('', '60'), ('0', '0'), ('5.7', '5.7'), ('-20', '60')]
    for a, b in casos:
        n0 = len(cons)
        poner(page, '#tmin', a); poner(page, '#tmax', b)
        im = foto_mapa(page); im.save(f'capturas/escala/desde_{a or "vacio"}_hasta_{b or "vacio"}.png')
        e = estado(page)
        print(f'ESCALA desde={a!r} hasta={b!r}: dif vs base {dif(base, im):.4f} | dif barra {dif(cb0, foto(page, "#cbar")):.4f} | inputs', page.locator('#tmin').input_value(), page.locator('#tmax').input_value(), '| overlays', e['overlays'], '| aviso', e['aviso'], '| consola nueva', cons[n0:])
    # transparencia
    op = page.locator('#op'); ob = op.bounding_box()
    a = foto_mapa(page)
    page.mouse.click(ob['x'] + 2, ob['y'] + ob['height'] / 2); page.wait_for_timeout(500)
    b = foto_mapa(page); print('TRANSPARENCIA al minimo: valor', op.input_value(), 'dif', round(dif(a, b), 4), 'opacidad overlay', estado(page)['overlays'])
    (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); page.wait_for_timeout(800)
    print('  tras cambiar de fecha, valor', op.input_value(), 'opacidad overlay', estado(page)['overlays'])
    (page.locator('#prev').click() if page.locator('#prev').is_enabled() else print('  [#prev deshabilitado]')); page.wait_for_timeout(500)
    # con nubes marcadas, la transparencia afecta a la capa de nubes?
    page.locator('#verNube').click(); page.wait_for_timeout(600)
    a = foto_mapa(page); page.mouse.click(ob['x'] + ob['width'] - 2, ob['y'] + ob['height'] / 2); page.wait_for_timeout(500); b = foto_mapa(page)
    print('TRANSPARENCIA con nubes marcadas, al maximo: overlays', estado(page)['overlays'], 'dif', round(dif(a, b), 4))
    page.locator('#verNube').click(); page.wait_for_timeout(500)
    page.mouse.click(ob['x'] + ob['width'] * 0.85, ob['y'] + ob['height'] / 2)
    # lectura con el mouse: centro del poligono del equipo
    centro = page.evaluate("(()=>{const p=document.querySelector('#mapa path.leaflet-interactive').getBoundingClientRect();return [p.x+p.width/2,p.y+p.height/2]})()")
    for fecha in ('2026-11-10', '2026-11-11', '2026-09-23'):
        page.locator('#tb tr', has_text=fecha).click(); page.wait_for_timeout(900)
        page.mouse.move(centro[0], centro[1]); page.wait_for_timeout(300)
        l1 = estado(page)['lectura']
        page.mouse.move(centro[0] + 1, centro[1] + 1); page.wait_for_timeout(300)
        print(f'LECTURA {fecha} capa=', [b['k'] for b in estado(page)['botones'] if b['act']], '->', l1, '| fila:', page.locator('#tb tr', has_text=fecha).inner_text().replace('\t', ' ')[:80])
    page.locator('#barraCapas button[data-capa=swir]').click(); page.mouse.move(centro[0], centro[1]); page.wait_for_timeout(300)
    print('LECTURA con capa infrarrojo (09-23):', estado(page)['lectura'])
    page.locator('#barraCapas button[data-capa=nada]').click(); page.mouse.move(centro[0] + 2, centro[1]); page.wait_for_timeout(300)
    print('LECTURA con solo mapa (09-23):', estado(page)['lectura'])
    page.locator('#barraCapas button[data-capa=temp]').click()
    page.mouse.move(page.locator('#mapa').bounding_box()['x'] + 15, centro[1]); page.wait_for_timeout(300)
    print('LECTURA fuera de la ventana Landsat:', estado(page)['lectura'])
    # herramientas de dibujo: textos
    titulos = page.evaluate("[...document.querySelectorAll('.leaflet-draw a')].map(a=>a.title)")
    print('TITULOS herramientas dibujo:', titulos)
    page.locator('.leaflet-draw-draw-polygon').click(); page.mouse.move(centro[0] + 50, centro[1] + 50); page.wait_for_timeout(400)
    print('TOOLTIP al dibujar:', page.evaluate("[...document.querySelectorAll('.leaflet-draw-tooltip')].map(t=>t.innerText)"), '| acciones', page.evaluate("[...document.querySelectorAll('.leaflet-draw-actions a')].filter(a=>a.offsetParent).map(a=>a.innerText+' / '+a.title)"))
    page.screenshot(path='capturas/diseno/dibujando_tooltip.png')
    page.keyboard.press('Escape')
    br.close()

    # diseno en dos tamanos
    for w, h in ((1366, 768), (1920, 1080)):
        cons2 = []
        br, page = abrir(p, w, h, consola=cons2)
        page.screenshot(path=f'capturas/diseno/inicio_{w}x{h}.png')
        page.screenshot(path=f'capturas/diseno/completa_{w}x{h}.png', full_page=True)
        info = page.evaluate("""() => {
          const de = document.documentElement;
          const scrollers = [...document.querySelectorAll('*')].filter(el => { const s = getComputedStyle(el); return (/(auto|scroll)/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 1) || (/(auto|scroll)/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 1) }).map(el => el.tagName + '#' + el.id + '.' + el.className + ' ' + el.scrollWidth + 'x' + el.scrollHeight + ' en ' + el.clientWidth + 'x' + el.clientHeight);
          const anchos = [...document.querySelectorAll('body *')].filter(el => { const r = el.getBoundingClientRect(); return r.right > de.clientWidth + 1 && r.width > 0 }).map(el => el.tagName + '#' + el.id + ' right=' + Math.round(el.getBoundingClientRect().right));
          const r = id => { const b = document.getElementById(id).getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)] };
          return {vw: de.clientWidth, vh: innerHeight, docW: de.scrollWidth, docH: de.scrollHeight, scrollers, fuera: anchos.slice(0, 15), mapa: r('mapa'), panel: r('panel'), barra: r('barraCapas'), ficha: r('ficha'), lectura: r('lectura'), op: r('op'), galeria: r('galeria'), tabla: [Math.round(document.querySelector('table').getBoundingClientRect().width)]};
        }""")
        print(f'DISENO {w}x{h}:', json.dumps(info, ensure_ascii=False))
        # tabla: cabe?
        print('  consola', cons2)
        br.close()
    print('consola total escala:', cons)
