"""Sincronia entre anterior/siguiente, deslizador, filas, galeria, grafico, teclado, filtros y opciones del grafico."""
import json, os
from playwright.sync_api import sync_playwright
from comun import *

os.makedirs('capturas/nav', exist_ok=True)

def sincronia(e):
    f = e['fecha']
    fs = (e['filaSel'] or '').split(' ')
    ms = (e['miniSel'] or '').split(' ')
    return {'ficha': f, 'fila': fs[1] if len(fs) > 1 else None, 'mini': ms[1] if len(ms) > 1 else None,
            'idx_fila': fs[0] if fs else None, 'sl': e['sl'], 'nFilasSel': e['nFilasSel'],
            'ok': f == (fs[1] if len(fs) > 1 else None) == (ms[1] if len(ms) > 1 else None)}

with sync_playwright() as p:
    cons = []
    br, page = abrir(p, consola=cons)
    out = {}
    # 1) clic en cada fila de la tabla
    filas = []
    for k in range(page.locator('#tb tr').count()):
        tr = page.locator('#tb tr').nth(k)
        fecha_fila = tr.locator('td').first.inner_text()
        tr.click(); page.wait_for_timeout(700)
        e = estado(page); s = sincronia(e); s['fila_clicada'] = fecha_fila
        s['scrollY'] = page.evaluate('scrollY')
        filas.append(s)
    out['filas'] = filas
    print('FILAS: desincronizadas =', [s for s in filas if not s['ok'] or s['fila_clicada'] != s['ficha']])
    print('FILAS: scrollY tras clic (deberia ser 0):', sorted(set(s['scrollY'] for s in filas)))
    # 2) clic en cada miniatura
    minis = []
    for k in range(page.locator('.mini').count()):
        m = page.locator('.mini').nth(k)
        fm = m.locator('b').inner_text()
        m.click(); page.wait_for_timeout(700)
        s = sincronia(estado(page)); s['mini_clicada'] = fm; minis.append(s)
    print('MINIS: desincronizadas =', [s for s in minis if not s['ok'] or s['mini_clicada'] != s['ficha']])
    # 3) siguiente en toda la serie + slider index coherente
    ir_a_primera(page)
    seq = []
    for k in range(34):
        s = sincronia(estado(page)); seq.append(s)
        (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]'))
    print('SIGUIENTE: secuencia', [x['ficha'] for x in seq])
    print('SIGUIENTE: sl vs posicion', [(i, x['sl']) for i, x in enumerate(seq) if str(min(i, 32)) != x['sl']])
    print('SIGUIENTE: desincronizadas', [x for x in seq if not x['ok']])
    # 4) deslizador: clic real en distintos puntos
    sl = page.locator('#sl'); bb = sl.bounding_box()
    dsl = []
    for fr in (0.02, 0.25, 0.5, 0.75, 0.98):
        page.mouse.click(bb['x'] + bb['width'] * fr, bb['y'] + bb['height'] / 2); page.wait_for_timeout(500)
        s = sincronia(estado(page)); s['fr'] = fr; dsl.append(s)
    print('DESLIZADOR:', [(x['fr'], x['sl'], x['ficha'], x['ok']) for x in dsl])
    # 5) teclado: foco en el deslizador y flecha derecha UNA vez
    page.mouse.click(bb['x'] + bb['width'] * 0.5, bb['y'] + bb['height'] / 2); page.wait_for_timeout(400)
    a = estado(page); page.keyboard.press('ArrowRight'); page.wait_for_timeout(500); b = estado(page)
    print('TECLADO en deslizador, 1 flecha derecha: sl', a['sl'], '->', b['sl'], '| fecha', a['fecha'], '->', b['fecha'])
    page.keyboard.press('ArrowLeft'); page.wait_for_timeout(500); c = estado(page)
    print('TECLADO en deslizador, 1 flecha izquierda: sl', b['sl'], '->', c['sl'], '| fecha', b['fecha'], '->', c['fecha'])
    # teclado con foco en transparencia
    op = page.locator('#op'); ob = op.bounding_box()
    page.mouse.click(ob['x'] + ob['width'] * 0.85, ob['y'] + ob['height'] / 2); page.wait_for_timeout(300)
    a = estado(page); va = op.input_value(); page.keyboard.press('ArrowLeft'); page.wait_for_timeout(500); b = estado(page)
    print('TECLADO en transparencia, 1 flecha izquierda: op', va, '->', op.input_value(), '| fecha', a['fecha'], '->', b['fecha'])
    # teclado con foco en radio de area (clic en el radio ya marcado)
    page.locator('input[name=area][value=enviada]').click(); page.wait_for_timeout(500)
    a = estado(page); page.keyboard.press('ArrowRight'); page.wait_for_timeout(1500); b = estado(page)
    print('TECLADO en radio de area, 1 flecha derecha: area', a['area'], '->', b['area'], '| fecha', a['fecha'], '->', b['fecha'])
    page.locator('input[name=area][value=enviada]').click(); page.wait_for_timeout(800)
    # teclado con foco en radio del grafico
    page.locator('input[name=serie][value=ambas]').click(); a = estado(page)
    v0 = page.evaluate("document.querySelector('input[name=serie]:checked').value")
    page.keyboard.press('ArrowRight'); page.wait_for_timeout(500); b = estado(page)
    v1 = page.evaluate("document.querySelector('input[name=serie]:checked').value")
    print('TECLADO en radio del grafico, 1 flecha derecha: serie', v0, '->', v1, '| fecha', a['fecha'], '->', b['fecha'])
    page.locator('input[name=serie][value=ambas]').click()
    # 6) clic en el grafico
    g = page.locator('#graf'); g.scroll_into_view_if_needed(); gb = g.bounding_box()
    a = estado(page); y0 = page.evaluate('scrollY')
    page.mouse.click(gb['x'] + gb['width'] * 0.30, gb['y'] + gb['height'] * 0.5); page.wait_for_timeout(600)
    b = estado(page)
    print('CLIC EN GRAFICO al 30%: fecha', a['fecha'], '->', b['fecha'], 'sync', sincronia(b)['ok'], 'scrollY', y0, '->', page.evaluate('scrollY'))
    page.screenshot(path='capturas/nav/tras_clic_grafico_viewport.png')
    # clic en grafico de nubes
    gn = page.locator('#grafNube'); gnb = gn.bounding_box(); a = estado(page)
    page.mouse.click(gnb['x'] + gnb['width'] * 0.6, gnb['y'] + gnb['height'] * 0.5); page.wait_for_timeout(500)
    print('CLIC EN GRAFICO DE NUBES: fecha', a['fecha'], '->', estado(page)['fecha'])
    # 7) opciones del grafico
    fotos = {}
    for v in ('ambas', 'tmax', 'tmed', 'anom'):
        page.locator(f'input[name=serie][value={v}]').click(); page.wait_for_timeout(300)
        fotos[v] = foto(page, '#graf'); fotos[v].save(f'capturas/nav/graf_{v}.png')
    print('GRAFICO opciones dif:', {f'{a}-{b}': round(dif(fotos[a], fotos[b]), 4) for a in fotos for b in fotos if a < b})
    page.locator('input[name=serie][value=ambas]').click()
    # 8) filtros dia/noche
    page.locator('#tb tr').nth(2).click(); page.wait_for_timeout(500)  # una noche
    base = estado(page); print('antes filtros: fecha', base['fecha'], 'filas', base['nFilas'], 'minis', base['nMini'], 'slmax', base['slmax'])
    graf0 = foto(page, '#graf'); nub0 = foto(page, '#grafNube')
    page.locator('.filtro[value=noche]').click(); page.wait_for_timeout(800); e = estado(page)
    print('SIN NOCHE: fecha', e['fecha'], 'filas', e['nFilas'], 'minis', e['nMini'], 'slmax', e['slmax'], 'sl', e['sl'], 'sync', sincronia(e), 'dif graf', round(dif(graf0, foto(page, '#graf')), 4))
    (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); page.wait_for_timeout(400); e2 = estado(page); print('  siguiente con solo dia ->', e2['fecha'], sincronia(e2)['ok'])
    page.locator('.filtro[value=dia]').click(); page.wait_for_timeout(800); e = estado(page)
    print('AMBOS APAGADOS: fecha', e['fecha'], 'filas', e['nFilas'], 'minis', e['nMini'], 'slmax', e['slmax'], 'sl', e['sl'], 'ficha', e['ficha'].replace('\n', ' | '))
    page.screenshot(path='capturas/nav/ambos_filtros_apagados.png', full_page=True)
    (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); page.wait_for_timeout(400); print('  siguiente con ambos apagados ->', estado(page)['fecha'])
    page.mouse.click(bb['x'] + bb['width'] * 0.9, bb['y'] + bb['height'] / 2); page.wait_for_timeout(400); print('  deslizador con ambos apagados ->', estado(page)['fecha'], 'sl', estado(page)['sl'])
    page.locator('.filtro[value=noche]').click(); page.wait_for_timeout(800); e = estado(page)
    print('SOLO NOCHE: fecha', e['fecha'], 'filas', e['nFilas'], 'minis', e['nMini'], 'slmax', e['slmax'], 'sync', sincronia(e))
    page.locator('.filtro[value=dia]').click(); page.wait_for_timeout(800); e = estado(page)
    print('AMBOS ENCENDIDOS: fecha', e['fecha'], 'filas', e['nFilas'], 'slmax', e['slmax'], 'sync', sincronia(e))
    json.dump(out, open('salida_c_navegacion.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('consola:', cons)
    br.close()
