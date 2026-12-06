"""(9) Que pasadas se descargan, enlaces a la explicacion nocturna y ancho de los textos.

Defecto 3: la descarga bajaba solo las filas visibles en la tabla, sin decirlo. Ahora el selector
#queBajar elige que pasadas van al archivo y #cuantasBajar dice cuantas.
Instrumento: se ocultan las noches de la tabla con su casilla (clic real), y para cada opcion se elige
en el selector, se descarga con #bajarCsv y con #bajarExcel y se cuentan las filas de datos del
archivo. Con las noches ocultas, «todas» tiene que traer todas las pasadas de datos.json (33 el 6-dic-2026);
si la descarga vuelve a seguir a la tabla, trae solo las de dia. Los conteos se leen de datos.json del
mismo sitio probado, porque la actualizacion automatica agrega pasadas. Ademas el contador y las fechas del archivo deben coincidir con la opcion.

Defecto 4: las referencias a «Por que las imagenes de noche son distintas» no eran enlaces.
Instrumento: clic real en cada enlace a #noche y en el enlace a #brillo de la ficha nocturna; el
destino debe existir y quedar arriba de la ventana. Sin enlaces, no hay nada que clicar y falla.

Defecto 6: los textos .nota tenian ancho maximo de 1150 px. Instrumento: en una ventana de 1920 px se
mide el ancho de cada .nota visible de #abajo; con el tope vuelto, ninguna pasa de 1150.
"""
import json
import re
import urllib.request

import pytest

from conftest import ir_fila

OPCIONES = ['todas', 'dia', 'noche', 'despejadas', 'despejadas_dia', 'despejadas_noche', 'tabla', 'actual']
FECHA = re.compile(r'^(\d{4}-\d{2}-\d{2})[,;](dia|noche)[,;]')


def esperadas(page, op):
    """Fechas que deberia traer cada opcion, desde el estado de la pagina (solo lectura)."""
    return page.evaluate("""op => {
      const dud = i => nubladoDia(stats[i]) || nubladaNoche(ESC[i]);
      const tabla = [...document.querySelectorAll('#tb tr')].map(r => r.cells[0].innerText.trim());
      const actual = document.querySelector('#ficha b').innerText.trim();
      return ESC.map((e, i) => [e, i]).filter(([e, i]) =>
        op === 'todas' || op === e.tipo ||
        (op === 'despejadas' && !dud(i)) || (op === 'despejadas_dia' && e.tipo === 'dia' && !dud(i)) ||
        (op === 'despejadas_noche' && e.tipo === 'noche' && !dud(i)) ||
        (op === 'tabla' && tabla.includes(e.fecha)) || (op === 'actual' && e.fecha === actual)).map(([e]) => e.fecha)
    }""", op)


def filas_archivo(page, boton):
    with page.expect_download() as d:
        page.locator(boton).click()
    txt = open(d.value.path(), encoding='utf-8-sig').read()
    return [m.groups() for m in (FECHA.match(l) for l in txt.splitlines()) if m]


def test_selector_de_descarga_trae_lo_que_dice(pagina, url_visor):
    assert pagina.locator('#queBajar').count() == 1, 'no existe el selector #queBajar'
    pagina.locator('.filtro[value=noche]').uncheck()  # tabla solo con dias
    pagina.wait_for_timeout(400)
    with urllib.request.urlopen(url_visor + 'datos.json', timeout=60) as r:
        tipos = [e['tipo'] for e in json.load(r)['escenas']]
    n_dia, n_todas = tipos.count('dia'), len(tipos)
    assert pagina.locator('#tb tr').count() == n_dia
    fijos = {'todas': n_todas, 'dia': n_dia, 'noche': n_todas - n_dia, 'tabla': n_dia, 'actual': 1}
    nub = pagina.evaluate("() => ESC.filter((e, i) => nubladoDia(stats[i]) || nubladaNoche(e)).length")
    fijos['despejadas'] = n_todas - nub
    for op in OPCIONES:
        pagina.select_option('#queBajar', op)
        pagina.wait_for_timeout(200)
        exp = esperadas(pagina, op)
        cont = int(re.match(r'\s*(\d+)', pagina.inner_text('#cuantasBajar')).group(1))
        csv = filas_archivo(pagina, '#bajarCsv')
        xls = filas_archivo(pagina, '#bajarExcel')
        print(f'{op}: esperadas {len(exp)}, contador {cont}, csv {len(csv)}, excel {len(xls)}')
        if op in fijos:
            assert len(exp) == fijos[op], f'{op}: se esperaban {fijos[op]} pasadas, el estado da {len(exp)}'
        assert cont == len(exp), f'{op}: el contador dice {cont}, deberian ser {len(exp)}'
        for nombre, filas in (('CSV', csv), ('Excel', xls)):
            assert [f for f, _ in filas] == exp, f'{op}: el {nombre} trae {[f for f, _ in filas]}, se esperaban {exp}'
            if op.endswith('dia') or op.endswith('noche'):
                assert {t for _, t in filas} == {op.split('_')[-1]}, f'{op}: el {nombre} mezcla dia y noche'


def _arriba(page, ancla):
    page.wait_for_function(f"Math.abs(document.getElementById('{ancla}').getBoundingClientRect().top) < 3", timeout=3000)
    return page.evaluate(f"document.getElementById('{ancla}').getBoundingClientRect().top")


def test_enlaces_a_la_explicacion_nocturna_llegan(pagina):
    enlaces = pagina.locator('a[href="#noche"]')
    n = enlaces.count()
    assert n == 3, f'hay {n} enlaces a #noche, se esperaban 3'
    assert pagina.locator('#noche').count() == 1, 'no existe el destino #noche'
    for k in range(n):
        pagina.keyboard.press('Home')  # volver arriba como lo haria una persona
        pagina.wait_for_function('window.scrollY === 0', timeout=3000)
        enlaces.nth(k).click()
        top = _arriba(pagina, 'noche')
        print(f'enlace {k + 1} a #noche: destino a {top:.1f} px del borde superior')
    noche = pagina.evaluate("() => ESC.filter(e => e.tipo === 'noche' && !nubladaNoche(e)).map(e => e.fecha).pop()")
    ir_fila(pagina, noche)
    brillo = pagina.locator('#ficha a[href="#brillo"]')
    assert brillo.count() == 1, f'la ficha nocturna del {noche} no enlaza a #brillo'
    assert pagina.locator('#brillo').count() == 1, 'no existe el destino #brillo'
    brillo.click()
    print(f'#brillo desde la ficha del {noche}: a {_arriba(pagina, "brillo"):.1f} px del borde superior')


@pytest.fixture
def pagina_ancha(navegador, url_visor):
    ctx = navegador.new_context(viewport={'width': 1920, 'height': 1080})
    page = ctx.new_page()
    page.goto(url_visor, wait_until='networkidle', timeout=120000)
    page.wait_for_function("document.querySelectorAll('#tb tr').length > 0", timeout=120000)
    yield page
    ctx.close()


def test_notas_usan_todo_el_ancho(pagina_ancha):
    anchos = pagina_ancha.evaluate("() => [...document.querySelectorAll('#abajo .nota')].filter(n => n.offsetParent !== null).map(n => Math.round(n.getBoundingClientRect().width))")
    print('anchos de las notas de #abajo en 1920 px:', anchos)
    assert len(anchos) >= 3, f'solo {len(anchos)} notas visibles en #abajo'
    assert min(anchos) > 1700, f'notas angostas: {anchos}'
