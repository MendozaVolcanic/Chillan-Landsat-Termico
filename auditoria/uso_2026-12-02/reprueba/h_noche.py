"""Metrica del auditor (fraccion de pixeles con cambio >30) entre Temperatura y onda corta, noches."""
import sys
from playwright.sync_api import sync_playwright
from comun import *
with sync_playwright() as p:
    br, page = abrir(p, 1366, 768)
    for f in ['2026-09-01', '2026-10-11', '2026-11-19', '2026-11-03', '2026-11-27', '2026-11-10']:
        page.locator(f'#tb tr:has(td:text-is("{f}"))').first.click()
        page.locator('#barraCapas button[data-capa=temp]').click(); a = foto_mapa(page); a.save(f'capturas_{f}_temp.png')
        page.locator('#barraCapas button[data-capa=swir]').click(); c = foto_mapa(page)
        page.locator('#barraCapas button[data-capa=nada]').click(); n = foto_mapa(page)
        print(f, 'temp-swir', round(dif(a, c), 3), 'temp-nada', round(dif(a, n), 3), 'escala', page.input_value('#tmin'), page.input_value('#tmax'))
    br.close()
