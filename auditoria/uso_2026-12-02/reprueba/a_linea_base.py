"""Linea base roja: el instrumento debe marcar SIN CAMBIO un clic sobre texto y CAMBIO un clic en 'siguiente'."""
import json, sys
from playwright.sync_api import sync_playwright
from comun import *

def huella(page):
    return foto_mapa(page), estado(page)

def comparar(nombre, a, b):
    (ia, ea), (ib, eb) = a, b
    d = dif(ia, ib)
    campos = [k for k in ea if ea[k] != eb[k]]
    veredicto = 'CAMBIO' if (d > 0.005 or campos) else 'SIN CAMBIO'
    print(f'{nombre:45s} pix_dif={d:.4f} hash {hash_img(ia)}->{hash_img(ib)} campos={campos} => {veredicto}')
    return veredicto

with sync_playwright() as p:
    cons = []
    br, page = abrir(p, consola=cons)
    h0 = huella(page)
    print('estado inicial fecha:', h0[1]['fecha'], '| capa activa:', [b['k'] for b in h0[1]['botones'] if b['act']])
    page.locator('h1').click(); h1 = huella(page)
    v1 = comparar('clic en el titulo h1 (texto, control muerto)', h0, h1)
    page.locator('legend', has_text='Escala de colores').click(); h2 = huella(page)
    v2 = comparar('clic en leyenda "Escala de colores" (texto)', h1, h2)
    (page.locator('#next').click() if page.locator('#next').is_enabled() else print('  [#next deshabilitado]')); h3 = huella(page)
    v3 = comparar('clic en "siguiente" (control vivo)', h2, h3)
    print('fecha antes/despues de siguiente:', h2[1]['fecha'], '->', h3[1]['fecha'])
    (page.locator('#prev').click() if page.locator('#prev').is_enabled() else print('  [#prev deshabilitado]')); h4 = huella(page)
    v4 = comparar('clic en "anterior" (control vivo)', h3, h4)
    # ruido de teselas: la misma pantalla fotografiada dos veces
    h5 = huella(page); comparar('misma pantalla, dos fotos (ruido)', h4, h5)
    ok = v1 == 'SIN CAMBIO' and v2 == 'SIN CAMBIO' and v3 == 'CAMBIO' and v4 == 'CAMBIO'
    print('INSTRUMENTO DISTINGUE MUERTO DE VIVO:', ok)
    print('consola:', cons)
    br.close()
