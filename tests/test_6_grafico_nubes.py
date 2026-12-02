"""(7) Grafico: las pasadas con nubes no se unen a la curva.

Defecto que vigila: el grafico unia con linea las pasadas con nubes (tope de nube, bajo 0 °C) a las
validas. Una noche nublada a -34 °C entre dos noches de 60 a 80 °C dibujaba un desplome y parecia que
la actividad se apagaba y se volvia a prender. Ahora la pasada nublada es un circulo hueco con su
valor, sin linea, y con la casilla #nubConValor desmarcada va a una franja «nubes» al pie.

Instrumento (pixeles del canvas #graf, leidos con toDataURL; los clics son reales):
1. Se elige la serie «máximo» y se hace clic en la fila de la fecha nublada. La fecha seleccionada es
   la unica que se dibuja con anillo blanco, asi que el centroide de los pixeles blancos del canvas
   da la posicion del punto nublado en pantalla, sin repetir la escala de la pagina. Lo mismo con la
   pasada valida vecina del mismo tipo (dia o noche).
2. Se muestrea el tramo recto entre esos dos centros, del 30 al 70 % del camino (lejos de ambos
   circulos), buscando pixeles del color de la serie (azul de noche, naranjo de dia).
Si el defecto vuelve, la linea de la serie pasa justo por ese tramo y casi todas las muestras dan
color de serie. Sin el defecto, la linea de la serie va del vecino a la siguiente pasada valida y el
tramo queda vacio. Los casos se eligieron para que esa otra linea quede lejos del tramo:
10-19 (noche nublada, -34 °C) junto a 10-18 (79 °C); 11-18 (dia nublado, 26 °C) junto a 11-10 (91 °C).
"""
import base64
import io

import numpy as np
import pytest
from PIL import Image

from conftest import ir_fila

CASOS = [('2026-10-19', '2026-10-18', 'noche'), ('2026-11-18', '2026-11-10', 'dia')]


def canvas(page):
    url = page.evaluate("() => document.getElementById('graf').toDataURL('image/png')")
    return np.array(Image.open(io.BytesIO(base64.b64decode(url.split(',', 1)[1]))).convert('RGBA')).astype(int)


def centro_seleccionado(page):
    """Centroide del anillo blanco de la fecha seleccionada (unico trazo blanco del canvas)."""
    a = canvas(page)
    # Blanco, o blanco mezclado con el color de la serie por el suavizado: los tres canales sobre 180.
    # Ningun otro trazo del area del grafico es tan claro (naranjo y azul tienen un canal bajo 140;
    # rotulos y grilla son grises bajo 160). La leyenda (gris claro) esta en las primeras 24 filas.
    m = (a[..., :3].min(axis=-1) > 180) & (a[..., 3] > 150)
    m[:24] = False
    ys, xs = np.nonzero(m)
    assert len(xs) >= 6, 'no se encontro el anillo blanco de la fecha seleccionada en el grafico'
    return float(xs.mean()), float(ys.mean()), a


def es_color_serie(px, tipo):
    r, g, b, al = px
    if al < 30:
        return False
    return (b - r > 40) if tipo == 'noche' else (r - b > 60)


def seleccionar(page, fecha):
    ir_fila(page, fecha)
    sel = page.evaluate("() => (document.querySelector('#ficha b') || {}).innerText")
    assert sel == fecha, f'la ficha muestra {sel}, no {fecha}'


def nublada(page, fecha):
    return page.evaluate("""f => { const i = ESC.findIndex(e => e.fecha === f);
        return nubladoDia(stats[i]) || nubladaNoche(ESC[i]) }""", fecha)


@pytest.mark.parametrize('nub,vecina,tipo', CASOS, ids=[c[0] for c in CASOS])
def test_la_linea_no_pasa_por_la_pasada_con_nubes(pagina, nub, vecina, tipo):
    assert nublada(pagina, nub), f'{nub} deberia estar marcada con nubes (cambio el criterio o los datos)'
    assert not nublada(pagina, vecina), f'{vecina} deberia ser valida'
    pagina.locator('input[name=serie][value=tmax]').click()
    seleccionar(pagina, vecina)
    ax, ay, _ = centro_seleccionado(pagina)
    seleccionar(pagina, nub)
    bx, by, img = centro_seleccionado(pagina)
    assert by > ay + 20, f'el punto nublado ({bx:.0f},{by:.0f}) deberia quedar mas abajo que {vecina} ({ax:.0f},{ay:.0f})'
    h, w = img.shape[:2]
    golpes = 0
    for t in np.linspace(0.3, 0.7, 15):
        x, y = ax + t * (bx - ax), ay + t * (by - ay)
        ventana = img[max(0, int(y) - 2):min(h, int(y) + 3), max(0, int(x) - 2):min(w, int(x) + 3)].reshape(-1, 4)
        golpes += any(es_color_serie(p, tipo) for p in ventana)
    print(f'{nub}: vecina en ({ax:.0f},{ay:.0f}), nublada en ({bx:.0f},{by:.0f}); muestras con color de serie: {golpes}/15')
    assert golpes <= 3, f'la linea de la serie une {vecina} con la pasada nublada {nub} ({golpes}/15 muestras del tramo con su color)'


def test_casilla_desmarcada_manda_las_nubes_a_la_franja(pagina):
    casilla = pagina.locator('#nubConValor')
    assert casilla.count() == 1, 'no existe la casilla #nubConValor'
    assert casilla.is_checked(), 'la casilla #nubConValor deberia partir marcada'
    pagina.locator('input[name=serie][value=tmax]').click()
    casilla.click()
    pagina.wait_for_timeout(300)
    alto = pagina.evaluate("() => document.getElementById('graf').height")
    seleccionar(pagina, '2026-10-19')
    _, y_nub, _ = centro_seleccionado(pagina)
    seleccionar(pagina, '2026-10-18')
    _, y_ok, _ = centro_seleccionado(pagina)
    print(f'alto {alto}; nublada en y={y_nub:.0f}, valida en y={y_ok:.0f}')
    # franja de 26 px sobre el margen inferior de 26 px
    assert alto - 52 <= y_nub <= alto - 26, f'la pasada nublada no esta en la franja del pie (y={y_nub:.0f}, alto {alto})'
    assert y_ok < alto - 52, f'la pasada valida quedo en la franja (y={y_ok:.0f})'
