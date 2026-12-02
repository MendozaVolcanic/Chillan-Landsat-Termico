"""(2) Sincronia entre mapa, ficha, fila de la tabla, miniatura y deslizador.
Defectos historicos: U05 (una flecha sobre el deslizador avanzaba dos fechas, porque se sumaban
el manejador global de flechas y el del propio control) y U26 (anterior/siguiente sin limite)."""
from conftest import capa, ir_fila, sincronia


def _sincronizado(page, donde):
    s = sincronia(page)
    f = s['ficha']
    errores = []
    if not f:
        errores.append('la ficha no muestra fecha')
    if (s['fila'], s['nFilasSel']) != (f, 1):
        errores.append(f"fila seleccionada {s['fila']!r} (n={s['nFilasSel']})")
    if (s['mini'], s['nMiniSel']) != (f, 1):
        errores.append(f"miniatura seleccionada {s['mini']!r} (n={s['nMiniSel']})")
    if f in s['filas'] and s['sl'] != s['filas'].index(f):
        errores.append(f"deslizador en {s['sl']}, la fecha esta en la posicion {s['filas'].index(f)}")
    # con la capa Falso color infrarrojo, la imagen del mapa es un archivo con la fecha en el nombre
    if not any(f'/{f}_swir' in u for u in s['overlays']):
        errores.append(f"mapa muestra {[u.split('/')[-1] for u in s['overlays']]}")
    assert not errores, f'{donde}: ficha {f!r} desincronizada: ' + '; '.join(errores)
    return s


def test_siguiente_y_anterior_recorren_todo_sincronizado(pagina):
    capa(pagina, 'swir')
    fechas = sincronia(pagina)['filas']
    ir_fila(pagina, fechas[0])
    assert pagina.is_disabled('#prev'), 'U26: anterior habilitado en la primera fecha'
    vistas = [_sincronizado(pagina, 'inicio')['ficha']]
    for k in range(len(fechas) - 1):
        pagina.locator('#next').click()
        vistas.append(_sincronizado(pagina, f'siguiente #{k + 1}')['ficha'])
    assert vistas == fechas, 'siguiente no recorre las fechas en orden, una por una'
    assert pagina.is_disabled('#next'), 'U26: siguiente habilitado en la ultima fecha'
    for k in range(5):
        pagina.locator('#prev').click()
        assert _sincronizado(pagina, f'anterior #{k + 1}')['ficha'] == fechas[-2 - k]


def test_deslizador_fila_y_miniatura_sincronizan(pagina):
    capa(pagina, 'swir')
    fechas = sincronia(pagina)['filas']
    caja = pagina.locator('#sl').bounding_box()
    for fr in (0.02, 0.3, 0.6, 0.98):
        pagina.mouse.click(caja['x'] + caja['width'] * fr, caja['y'] + caja['height'] / 2)
        pagina.wait_for_timeout(400)
        _sincronizado(pagina, f'clic en el deslizador al {fr:.0%}')
    for f in (fechas[3], fechas[17], fechas[-1]):
        ir_fila(pagina, f)
        assert _sincronizado(pagina, f'clic en la fila {f}')['ficha'] == f
    for f in (fechas[5], fechas[22]):
        m = pagina.locator(f'.mini:has(b:text-is("{f}"))').first
        m.scroll_into_view_if_needed()
        m.click()
        pagina.wait_for_timeout(500)
        assert _sincronizado(pagina, f'clic en la miniatura {f}')['ficha'] == f


def test_flecha_sobre_el_deslizador_avanza_exactamente_una_fecha(pagina):
    """U05."""
    capa(pagina, 'swir')
    fechas = sincronia(pagina)['filas']
    ir_fila(pagina, fechas[10])
    pagina.focus('#sl')
    pagina.keyboard.press('ArrowRight')
    pagina.wait_for_timeout(500)
    s = _sincronizado(pagina, 'flecha derecha en el deslizador')
    assert s['ficha'] == fechas[11], f'una flecha derecha llevo de {fechas[10]} a {s["ficha"]} (esperado {fechas[11]})'
    pagina.keyboard.press('ArrowLeft')
    pagina.wait_for_timeout(500)
    s = _sincronizado(pagina, 'flecha izquierda en el deslizador')
    assert s['ficha'] == fechas[10], f'una flecha izquierda llevo de {fechas[11]} a {s["ficha"]} (esperado {fechas[10]})'


def test_flecha_sobre_intensidad_no_cambia_la_fecha(pagina):
    """U05: la flecha sobre el control de intensidad mueve la intensidad, no la fecha."""
    f0 = sincronia(pagina)['ficha']
    op0 = pagina.input_value('#op')
    pagina.focus('#op')
    pagina.keyboard.press('ArrowLeft')
    pagina.wait_for_timeout(400)
    assert sincronia(pagina)['ficha'] == f0, 'la flecha sobre la intensidad cambio la fecha'
    assert pagina.input_value('#op') != op0, 'la flecha sobre la intensidad no la cambio'
