"""(3) Las tres areas (equipo, zona de lava, dibujada) cambian la tabla; dibujar un rectangulo
crea el area manual. Defecto que atrapa: radios de area o herramienta de dibujo que no recalculan."""


def _tabla(page):
    return page.evaluate("[...document.querySelectorAll('#tb tr')].map(r => [...r.cells].map(c => c.innerText.trim()).join(' | '))")


def _area(page):
    return page.evaluate("(document.querySelector('input[name=area]:checked') || {}).value")


def _filas_distintas(a, b):
    return sum(1 for x, y in zip(a, b) if x != y)


def test_tres_areas_cambian_la_tabla_y_el_rectangulo_crea_area_manual(pagina):
    assert _area(pagina) == 'enviada'
    t_equipo, info_equipo = _tabla(pagina), pagina.inner_text('#infoArea')
    assert pagina.is_disabled('input[name=area][value=manual]'), '«Dibujada» habilitada antes de dibujar'

    pagina.locator('input[name=area][value=lava]').click()
    pagina.wait_for_timeout(1200)
    t_lava = _tabla(pagina)
    assert _area(pagina) == 'lava'
    assert _filas_distintas(t_equipo, t_lava) >= len(t_equipo) // 2, 'la zona de lava casi no cambio la tabla'
    assert pagina.inner_text('#infoArea') != info_equipo

    # rectangulo con arrastre real del mouse sobre el centro del mapa
    mb = pagina.locator('#mapa').bounding_box()
    cx, cy = mb['x'] + mb['width'] / 2, mb['y'] + mb['height'] / 2
    pagina.locator('.leaflet-draw-draw-rectangle').click()
    pagina.wait_for_timeout(300)
    pagina.mouse.move(cx - 40, cy - 40)
    pagina.mouse.down()
    pagina.mouse.move(cx, cy, steps=8)
    pagina.mouse.move(cx + 40, cy + 40, steps=8)
    pagina.mouse.up()
    pagina.wait_for_timeout(1500)
    assert _area(pagina) == 'manual', f'tras dibujar, el area marcada es {_area(pagina)!r}'
    assert pagina.is_enabled('input[name=area][value=manual]')
    assert pagina.locator('#mapa path.leaflet-interactive').count() == 1, 'el rectangulo no quedo como unica area'
    info_rect = pagina.inner_text('#infoArea')
    n_rect = int(info_rect.split(' celdas')[0].strip().split()[-1])  # «N celdas de 30 m (X ha)»
    assert n_rect > 0, info_rect
    t_rect = _tabla(pagina)
    assert _filas_distintas(t_lava, t_rect) >= len(t_lava) // 2, 'el rectangulo casi no cambio la tabla'
    assert _filas_distintas(t_equipo, t_rect) >= len(t_equipo) // 2

    # volver al equipo recupera exactamente su tabla; volver a «Dibujada» recupera el rectangulo
    pagina.locator('input[name=area][value=enviada]').click()
    pagina.wait_for_timeout(1200)
    assert _tabla(pagina) == t_equipo, 'volver al area del equipo no recupero la misma tabla'
    pagina.locator('input[name=area][value=manual]').click()
    pagina.wait_for_timeout(1200)
    assert _tabla(pagina) == t_rect, 'volver a «Dibujada» no recupero la tabla del rectangulo'
