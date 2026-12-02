"""(1) Botones de capa. Defectos historicos: botones que no cambiaban nada (auditoria externa,
commit ebcbbe8) y U01 (de noche, Temperatura y Falso color infrarrojo se veian casi iguales
porque la escala fija de -20 a 60 C dejaba la noche en el extremo negro de la paleta)."""
import pytest

from comun import estado, foto_mapa
from conftest import capa, dif_mapa as dif, ir_fila

DIA, NOCHE = '2026-11-02', '2026-11-19'
UMBRAL_CAMBIO = 0.05  # al menos 5 % de los pixeles del mapa cambia mas de 30 niveles


def _activo(page):
    return page.eval_on_selector_all('#barraCapas button.activo', 'bs => bs.map(b => b.dataset.capa)')


@pytest.mark.parametrize('fecha,capas', [(DIA, ['temp', 'rgb', 'swir']), (NOCHE, ['temp', 'swir'])], ids=['dia', 'noche'])
def test_cada_boton_cambia_el_mapa(pagina, fecha, capas):
    ir_fila(pagina, fecha)
    capa(pagina, 'nada')
    fotos = {'nada': foto_mapa(pagina)}
    for k in capas:
        capa(pagina, k)
        assert _activo(pagina) == [k], f'{fecha}: tras clic en {k} el resaltado queda en {_activo(pagina)}'
        fotos[k] = foto_mapa(pagina)
    ks = list(fotos)
    difs = {f'{a}-{b}': round(dif(fotos[a], fotos[b]), 3) for i, a in enumerate(ks) for b in ks[i + 1:]}
    print(fecha, difs)
    iguales = {par: d for par, d in difs.items() if d < UMBRAL_CAMBIO}
    assert not iguales, f'{fecha}: pares de capas que casi no cambian el mapa: {iguales} (todas: {difs})'


def test_color_real_de_noche_explica_y_no_queda_mudo(pagina):
    """U12: de noche no hay color real; el boton debe explicarlo y el resaltado quedar en la capa visible."""
    ir_fila(pagina, NOCHE)
    capa(pagina, 'temp')
    antes = estado(pagina)['overlays']
    capa(pagina, 'rgb')
    aviso = pagina.inner_text('#avisoCapa').strip()
    assert 'noche' in aviso.lower(), f'sin aviso al pedir color real de noche: {aviso!r}'
    assert _activo(pagina) == ['temp']
    # se compara la imagen superpuesta y no la captura: el aviso cambia en 2 px el alto del mapa
    assert [o['src'] for o in estado(pagina)['overlays']] == [o['src'] for o in antes], 'la imagen del mapa no es la temperatura'


@pytest.mark.parametrize('fecha', ['2026-09-01', '2026-10-11', NOCHE])
def test_noche_temperatura_y_falso_color_difieren_mas_de_la_mitad(pagina, fecha):
    """U01 con la metrica del auditor: de noche, Temperatura contra Falso color infrarrojo > 50 %."""
    ir_fila(pagina, fecha)
    capa(pagina, 'temp')
    a = foto_mapa(pagina)
    capa(pagina, 'swir')
    c = foto_mapa(pagina)
    d = dif(a, c)
    print(f'{fecha} dif temp/swir = {d:.3f} (capturas {a.size} y {c.size})')
    assert d > 0.5, f'{fecha}: Temperatura y Falso color infrarrojo difieren solo en {d:.1%} de los pixeles'
