"""(8) Dias huecos solo con nube sobre el area, y areas en m2.

Defecto 2: un dia quedaba hueco (pasada con nubes, sin unir a la curva) solo porque USGS marcaba nube
o borde de nube en la celda mas caliente, aunque casi no hubiera nube sobre el area. El 2026-09-07
(nube 20 %) se perdia asi. Ahora nubladoDia exige ademas nube >= 50 % del area.
Instrumento: con el poligono del equipo se lee nubladoDia sobre cada pasada de dia (solo lectura) y se
compara con la lista exacta que fijo el dueno; ademas, con clic en la fila, la ficha del 09-07 dice que
la nube cubre poco del area y la de cada dia hueco avisa con «⚠». Si el criterio vuelve a ser solo la
celda mas caliente, el 09-07 entra a la lista y su ficha pierde la frase.

Defecto 5: las areas se mostraban en hectareas. Instrumento: el texto de #infoArea con el poligono del
equipo y la ficha de una noche despejada con zona caliente, que debe decir «N celdas, X m²» con
X = N × 900 escrito con punto de miles.
"""
import re

from conftest import ir_fila

HUECOS = ['2026-09-23', '2026-10-01', '2026-10-09', '2026-11-18']


def test_dias_huecos_exactos_con_el_poligono_del_equipo(pagina):
    assert pagina.locator('input[name=area][value=enviada]').is_checked(), 'no parte con el poligono del equipo'
    huecos = pagina.evaluate("() => ESC.map((e, i) => [e, i]).filter(([e, i]) => e.tipo === 'dia' && nubladoDia(stats[i])).map(([e]) => e.fecha)")
    print('dias huecos:', huecos)
    # HUECOS se reviso con las pasadas hasta el 28-nov; las que agrega la actualizacion automatica
    # no tienen veredicto fijado aqui (las revisa Nicolas a ojo, ver REVISION_VISUAL)
    revisados = [f for f in huecos if f <= '2026-11-28']
    assert revisados == HUECOS, f'dias huecos {revisados}, se esperaban {HUECOS}'
    ir_fila(pagina, '2026-09-07')
    ficha = pagina.inner_text('#ficha')
    print(ficha)
    # desde el 2-dic el 7-sep tiene revision visual (despejado): la ficha lo declara en vez del aviso de la mascara
    assert 'Revisado a ojo' in ficha and 'sin nube' in ficha, f'la ficha del 2026-09-07 no declara la revision visual: {ficha!r}'
    assert '⚠' not in ficha, f'la ficha del 2026-09-07 avisa como si el dato no sirviera: {ficha!r}'
    for f in HUECOS:
        ir_fila(pagina, f)
        assert '⚠' in pagina.inner_text('#ficha'), f'la ficha del dia hueco {f} no avisa de nubes'


def test_areas_en_metros_cuadrados(pagina):
    info = pagina.inner_text('#infoArea').strip()
    print(info)
    assert info.startswith('113 celdas de 30 × 30 m = 101.700 m².'), f'#infoArea: {info!r}'
    assert ' ha' not in info and 'hect' not in info
    noches = pagina.evaluate("() => Object.keys(D.lava_criterio.por_noche).filter(f => { const i = ESC.findIndex(e => e.fecha === f); return i >= 0 && !nubladaNoche(ESC[i]) && D.lava_criterio.por_noche[f] > 0 })")
    assert noches, 'no hay noches despejadas con zona caliente para revisar la ficha'
    for f in noches[-2:]:
        ir_fila(pagina, f)
        ficha = pagina.inner_text('#ficha')
        m = re.search(r'zona caliente[^:]*: (\d+) celdas, ([\d.]+) m²', ficha)
        print(f, m.group(0) if m else ficha)
        assert m, f'la ficha del {f} no da la zona caliente en m²: {ficha!r}'
        n, area = int(m.group(1)), m.group(2)
        assert area == f'{n * 900:,}'.replace(',', '.'), f'{n} celdas deberian ser {n * 900} m², la ficha dice {area}'
