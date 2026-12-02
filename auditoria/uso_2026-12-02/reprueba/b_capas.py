"""Cada boton de capa en cada una de las 33 fechas, con clics reales. Tambien casilla de nubes."""
import json, os
from playwright.sync_api import sync_playwright
from comun import *

os.makedirs('capturas/capas', exist_ok=True)
CAPAS = ['temp', 'rgb', 'swir', 'nada']
res = []
with sync_playwright() as p:
    cons = []
    br, page = abrir(p, consola=cons)
    ir_a_primera(page)
    for n in range(33):
        e0 = estado(page)
        fila = {'n': n, 'fecha': e0['fecha'], 'ficha1': e0['ficha'].split('\n')[0], 'sync': {k: e0[k] for k in ('sl', 'filaSel', 'miniSel', 'nFilasSel')}}
        fotos = {}
        for k in CAPAS:
            b = page.locator(f'#barraCapas button[data-capa={k}]')
            if b.is_disabled():
                antes = foto_mapa(page)
                b.click(force=True)  # clic real sobre boton deshabilitado: no deberia hacer nada
                despues = foto_mapa(page)
                fila[k] = {'deshabilitado': True, 'title': b.get_attribute('title'), 'dif_tras_clic': round(dif(antes, despues), 4)}
                continue
            b.click()
            im = foto_mapa(page); est = estado(page)
            fotos[k] = im
            im.save(f'capturas/capas/{n:02d}_{e0["fecha"]}_{k}.png') if n in (0, 1, 7, 10, 25, 32) else None
            fila[k] = {'deshabilitado': False, 'activo': [x['k'] for x in est['botones'] if x['act']], 'overlays': est['overlays'], 'aviso': est['aviso']}
        # matriz de diferencias entre capas
        ks = list(fotos)
        fila['dif'] = {f'{a}-{b}': round(dif(fotos[a], fotos[b]), 4) for i, a in enumerate(ks) for b in ks[i + 1:]}
        # casilla de nubes
        cb = page.locator('#verNube')
        page.locator('#barraCapas button[data-capa=temp]').click()
        a = foto_mapa(page)
        if cb.is_disabled():
            cb.click(force=True)
            b_ = foto_mapa(page)
            fila['nube'] = {'deshabilitada': True, 'title_label': estado(page)['verNube']['title'], 'dif': round(dif(a, b_), 4)}
        else:
            cb.click(); b_ = foto_mapa(page); est = estado(page)
            fila['nube'] = {'deshabilitada': False, 'dif': round(dif(a, b_), 4), 'overlays': len(est['overlays']), 'aviso': est['aviso']}
            if n in (1, 7, 25): b_.save(f'capturas/capas/{n:02d}_{e0["fecha"]}_nube.png')
            cb.click()
        res.append(fila)
        print(json.dumps({k: fila[k] for k in ('n', 'fecha', 'dif', 'nube')}, ensure_ascii=False), {k: ('DESH' if fila[k]['deshabilitado'] else 'ok') for k in CAPAS if k in fila})
        (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]'))
    json.dump(res, open('salida_b_capas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('consola:', cons)
    br.close()
