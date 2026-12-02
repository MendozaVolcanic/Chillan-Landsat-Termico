# Pruebas de regresión del visor (pendiente A22)

Dos auditorías encontraron defectos que solo se ven usando la página: botones que no cambiaban el mapa, una flecha que saltaba dos fechas, una ficha que daba por inservible un dato bueno, estadísticas mal calculadas. Estas pruebas repiten esos usos con clics reales (Playwright y Chromium) y fallan si alguno de esos defectos vuelve.

## Cómo se corren

Desde la carpeta del proyecto:

```
python -m pytest tests -v
```

Por defecto se prueba la versión local: un fixture levanta `python -m http.server` sobre `docs/` en un puerto libre y lo apaga al final. Dos variables cambian el objetivo:

- `URL_VISOR=https://mendozavolcanic.github.io/Chillan-Landsat-Termico/` prueba el sitio publicado.
- `VISOR_DIR=C:\ruta\a\otra\carpeta` sirve otra carpeta en vez de `docs/` (así se hizo la línea base roja).

La batería completa tarda unos minutos (ver `SALIDA_VERDE.txt`). Necesita internet para las teselas del mapa de fondo.

Las capturas y la métrica `dif` (fracción de píxeles del mapa que cambian más de 30 niveles) vienen del instrumento de la auditoría de uso, `auditoria/uso_2026-12-02/reprueba/comun.py`, que se importa sin copiarlo. Ojo: `comun.dif` da 1,0 cuando las dos capturas tienen distinto tamaño, y el alto del mapa cambia 2 píxeles según el texto de la ficha. Por eso las pruebas usan `dif_mapa` (en `conftest.py`), que compara la zona común; sin ese recorte, «las capas difieren» pasaba por el tamaño y no por el contenido.

## Qué cubre cada prueba y qué defecto atrapa

| Archivo | Prueba | Defecto histórico |
|---|---|---|
| `test_1_capas.py` | Cada botón de capa cambia el mapa en una fecha de día (2026-11-02) y una de noche (2026-11-19). | Botones sin efecto (auditoría externa, corregido en `ebcbbe8`). |
| `test_1_capas.py` | De noche, Temperatura contra Falso color infrarrojo cambian más del 50 % de los píxeles (3 noches). | U01: con la escala fija de −20 a 60 °C la noche caía en el negro de la paleta y las dos capas se veían iguales. |
| `test_1_capas.py` | «Color real» de noche avisa por qué no existe y el resaltado queda en la capa visible. | U12. |
| `test_2_navegacion.py` | Mapa, ficha, fila, miniatura y deslizador muestran la misma fecha con siguiente, anterior, deslizador, clic en fila y en miniatura; anterior y siguiente se deshabilitan en los extremos. | Desincronización; U26. |
| `test_2_navegacion.py` | Una flecha sobre el deslizador avanza exactamente una fecha; sobre «Intensidad» no cambia la fecha. | U05: dos manejadores sumados hacían saltar dos fechas. |
| `test_3_areas.py` | Equipo, zona de lava y área dibujada cambian la tabla; un rectángulo dibujado crea el área «Dibujada»; volver a cada área recupera su tabla. | Radios o dibujo que no recalculan. |
| `test_4_escala_y_ficha.py` | Escala con «desde» igual a «hasta» o con campos vacíos: hay aviso, la barra no muestra NaN y no hay errores de consola. | U06 (división por cero) y U10. |
| `test_4_escala_y_ficha.py` | La ficha del 2026-11-02 no dice que el dato no sirve y dice que la celda más caliente está despejada. | U02 y U04: el criterio usaba la nubosidad total del área. |
| `test_5_paridad.py` | Máximo, promedio, diferencia con el entorno, porcentajes de nube, borde, cirro, sombra y nieve, y celdas saturadas de las 33 fechas (polígono del equipo) son iguales a un recálculo en Python hecho solo desde `docs/datos.json`. | Estadísticas mal calculadas (instrumento 08 de la auditoría externa). |
| `test_5_paridad.py` | Control: con el polígono corrido unos 35 m, el recálculo cambia. | Instrumento muerto (una comparación que no puede fallar). |
| `test_6_grafico_nubes.py` | Con la serie «máximo», la línea no pasa por la pasada con nubes: se ubica cada punto por el anillo blanco de la fecha seleccionada (clic en la fila) y se muestrea el tramo recto entre la pasada nublada y su vecina válida; no debe tener el color de la serie (10-19 junto a 10-18 de noche, 11-18 junto a 11-10 de día). | La curva unía las pasadas con nubes (bajo 0 °C) a las válidas y parecía que la actividad se apagaba (corregido en `31b6e63`). |
| `test_6_grafico_nubes.py` | Con #nubConValor desmarcada, la pasada nublada queda en la franja «nubes» del pie y la válida no. | Misma corrección, con la casilla de `76ec522`. |
| `test_7_dias_huecos_y_m2.py` | Con el polígono del equipo, los días huecos son exactamente 09-23, 10-01, 10-09 y 11-18; la ficha del 09-07 dice «la nube cubre poco del área» y no avisa con ⚠. | Un día quedaba hueco solo porque USGS marcaba nube en la celda más caliente (corregido en `6e6a13c`). |
| `test_7_dias_huecos_y_m2.py` | #infoArea dice «113 celdas de 30 × 30 m = 101.700 m².» y la ficha de noches despejadas da la zona caliente en m² (N × 900). | Áreas en hectáreas (corregido en `6e6a13c`). |
| `test_8_descarga_enlaces_ancho.py` | Con las noches ocultas en la tabla, cada opción de #queBajar descarga en CSV y en Excel las filas que dice: todas 33, día 10, noche 23, despejadas = 33 menos las nubladas, tabla 10, actual 1; el contador #cuantasBajar coincide. | La descarga bajaba solo las filas visibles sin decirlo (corregido en `be241a2`). |
| `test_8_descarga_enlaces_ancho.py` | Clic en los 3 enlaces a #noche y en el enlace a #brillo de la ficha nocturna: el destino queda arriba de la ventana. | Las referencias a la sección nocturna no eran enlaces (corregido en `32a4bb9`). |
| `test_8_descarga_enlaces_ancho.py` | En una ventana de 1920 px, las notas de #abajo miden más de 1700 px. | Notas con ancho máximo de 1150 px (corregido en `0b6a692`). |
| `test_9_consola.py` | Recorrido de todas las fechas con todas las capas sin errores de consola, y ninguna prueba anterior dejó errores. | Errores de JavaScript silenciosos. |

El recálculo de la paridad reproduce las reglas de la página, no su código: temperatura int16 en décimas de °C con −32768 como «sin dato», máscara uint8 (bit 0 nube, bit 4 borde, 255 sin dato), grilla en Web Mercator y celda dentro si su centro cae en el polígono, con los vértices redondeados a 6 decimales como hace Leaflet.

## Línea base roja

Una prueba que no puede fallar no prueba nada. `LINEA_BASE_ROJA.txt` guarda la salida de la batería contra la versión vieja de la página (`git show ef7d158:docs/index.html`, antes de las correcciones de la auditoría de uso), servida con los datos actuales. `LINEA_BASE_ROJA_2.txt` guarda la salida de las pruebas 6, 7 y 8 contra la versión que tenía cada defecto (b424793, 0b6a692, 76ec522, 32a4bb9 y e219a42), con los datos actuales, que son los mismos de esos commits. `SALIDA_VERDE.txt` guarda la salida de la batería completa contra la versión actual.

Si una prueba falla contra la versión actual, no se ajusta la prueba para que pase: primero se revisa si volvió el defecto.
