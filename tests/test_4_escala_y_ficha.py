"""(4) Escala invalida y (5) ficha del 2-nov.
U06/U10: con «desde» = «hasta» la pagina dividia por cero; con un campo vacio no avisaba.
U02/U04: la ficha del 2026-11-02 (95 C) decia que «este dato no sirve» por la nubosidad total del
area, aunque la celda mas caliente estaba despejada."""
import pytest

from comun import foto_mapa
from conftest import capa, ir_fila


@pytest.mark.parametrize('desde,hasta', [('10', '10'), ('10', ''), ('', '')], ids=['desde_igual_hasta', 'hasta_vacio', 'ambos_vacios'])
def test_escala_invalida_avisa_sin_errores(pagina, desde, hasta):
    ir_fila(pagina, '2026-11-19')
    capa(pagina, 'temp')
    pagina.fill('#tmin', desde)
    pagina.fill('#tmax', hasta)
    pagina.press('#tmax', 'Tab')
    pagina.wait_for_timeout(500)
    aviso = pagina.inner_text('#avisoEsc').strip()
    assert aviso, f'sin aviso con escala desde={desde!r} hasta={hasta!r}'
    etiquetas = pagina.inner_text('#cbarEt')
    assert not any(x in etiquetas for x in ('NaN', 'Infinity', 'undefined')), etiquetas
    assert pagina.locator('#mapa img.leaflet-image-layer').count() >= 1, 'el mapa quedo sin imagen'
    foto_mapa(pagina)
    pagina.locator('#next').click()  # cambiar de fecha con la escala invalida tampoco debe romper nada
    pagina.wait_for_timeout(500)
    assert pagina.errores == [], f'errores de consola con escala invalida: {pagina.errores}'


def test_ficha_2026_11_02_celda_caliente_despejada(pagina):
    ir_fila(pagina, '2026-11-02')
    ficha = pagina.inner_text('#ficha')
    print(ficha)
    assert '2026-11-02' in ficha
    assert 'no sirve' not in ficha, f'la ficha dice que el dato no sirve: {ficha!r}'
    assert 'celda más caliente está despejada' in ficha, f'la ficha no dice que la celda más caliente está despejada: {ficha!r}'
