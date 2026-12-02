"""Textos que ve el geologo: ficha de cada fecha, galeria, tabla, avisos por estado, contraste de enlaces."""
import json, re
from playwright.sync_api import sync_playwright
from comun import *

with sync_playwright() as p:
    br, page = abrir(p)
    fichas = []
    filas = page.evaluate("[...document.querySelectorAll('#tb tr')].map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    gal = page.evaluate("[...document.querySelectorAll('.mini')].map(m=>m.innerText.replace(/\\n/g,' | '))")
    for k in range(33):
        page.locator('#tb tr').nth(k).click(); page.wait_for_timeout(300)
        fichas.append(estado(page)['ficha'].replace('\n', ' | '))
    for f, g, fi in zip(filas, gal, fichas):
        print(f'{f[0]} {f[1]:10s} Tmax={f[3]:6s} tmed={f[5]:6s} entorno={f[6]:6s} sobre={f[7]:6s} nubes_tabla={f[8]!r:22s} borde={f[9]:4s}\n   GALERIA: {g}\n   FICHA: {fi}')
    open('texto_pagina.txt', 'w', encoding='utf-8').write(page.evaluate('document.body.innerText'))
    print('HEADERS:', page.evaluate("[...document.querySelectorAll('th')].map(t=>t.innerText.replace(/\\n/g,' '))"))
    print('ENLACES color:', page.evaluate("[...new Set([...document.querySelectorAll('a')].map(a=>getComputedStyle(a).color))]"), 'fondo body', page.evaluate("getComputedStyle(document.body).backgroundColor"))
    print('TITLES con tooltip:', page.evaluate("[...document.querySelectorAll('[title]')].filter(e=>e.title).map(e=>e.tagName+': '+e.title)"))
    page.locator('#graf').screenshot(path='capturas/nav/graf_inicial.png')
    br.close()
