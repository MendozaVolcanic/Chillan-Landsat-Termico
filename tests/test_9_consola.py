"""(6) Consola sin errores en toda la sesion. Corre al final (el nombre del archivo la deja ultima):
recorre todas las fechas con todas las capas y revisa ademas los errores que juntaron las
pruebas anteriores (cada pagina abierta por el fixture `pagina` registra los suyos)."""
import conftest
from conftest import capa


def test_recorrido_completo_sin_errores_de_consola(pagina):
    n = pagina.locator('#tb tr').count()
    pagina.locator('#tb tr').first.click()
    pagina.wait_for_timeout(400)
    pagina.locator('#verNube').check() if pagina.is_enabled('#verNube') else None
    for _ in range(n):
        for k in ('temp', 'rgb', 'swir', 'nada'):
            capa(pagina, k)
        pagina.mouse.move(*_centro(pagina))  # lectura con el mouse
        if pagina.is_enabled('#next'):
            pagina.locator('#next').click()
    for v in ('tmax', 'tmed', 'anom', 'ambas'):
        pagina.locator(f'input[name=serie][value={v}]').click()
    pagina.locator('#sinNube').click()
    pagina.wait_for_timeout(500)
    assert pagina.errores == [], f'errores de consola en el recorrido: {pagina.errores}'


def _centro(page):
    b = page.locator('#mapa').bounding_box()
    return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2


def test_ninguna_prueba_anterior_dejo_errores_de_consola():
    print('paginas abiertas en la sesion:', len(conftest.PAGINAS_ABIERTAS))
    assert conftest.PAGINAS_ABIERTAS, 'no se abrio ninguna pagina: la prueba no revisa nada'
    assert conftest.ERRORES_SESION == [], 'errores de consola en la sesion:\n' + '\n'.join(conftest.ERRORES_SESION)
