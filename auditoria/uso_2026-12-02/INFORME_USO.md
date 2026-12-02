# Auditoría de USO del visor térmico Landsat de Nevados de Chillán

- **Hora de medición:** 2026-12-02, entre 15:48 y 16:01 (hora de Chile, -0300).
- **Qué se midió:** el sitio publicado https://mendozavolcanic.github.io/Chillan-Landsat-Termico/ . Su `index.html` es idéntico, salvo fines de línea, a `docs/index.html` del commit **ef7d158** (sha1 sin CR: 66e46508... en ambos). Ojo: mientras auditaba apareció en `main` el commit 81a49f9 (solo cambia el texto de la línea 105); el sitio publicado seguía en ef7d158. Los números de línea citados son de `ef7d158:docs/index.html` (copia en `index_ef7d158.html` de esta carpeta).
- **Instrumento:** Playwright + Chromium, clics reales con el mouse y el teclado. JavaScript solo para LEER estado (texto de la ficha, fila y miniatura marcadas, imágenes superpuestas, botones). Huella del mapa: captura del elemento `#mapa` y fracción de píxeles que cambian más de 30 niveles en algún canal.
- **Qué NO miré:** otros navegadores (Firefox, Safari), celular o tableta, lector de pantalla, apertura real del CSV en Excel, red lenta, la exactitud física de los valores (eso fue la auditoría anterior), el tooltip nativo del navegador sobre botones deshabilitados (no sale en capturas), y el guardado de una edición con el botón «Editar» (entré al modo edición y cancelé).
- **Scripts y salidas:** `comun.py`, `a_linea_base.py` a `f_textos.py`, y `salida_*.txt/json` en esta misma carpeta. Capturas en `capturas\`, descargas en `descargas\`.

## En una pantalla

1. Los cuatro botones de capa sí cambian la imagen en las 33 fechas, pero en 13 de las 23 noches «Temperatura» y «Falso color infrarrojo» se ven idénticos (mapa casi negro): para el geólogo, un botón muerto.
2. La ficha, la galería y el gráfico mandan descartar el 2-nov (95,0 °C, el máximo de toda la serie) «porque había nubes», cuando el 58 % es «borde de nube» y una nube no puede medir 95 °C; además dice «Área despejada: 44 % de nubes» el 15-sep.
3. La palabra «nubes» tiene dos números distintos para la misma fecha (tabla 82 %, ficha y galería 100 % el 18-nov).
4. Las flechas del teclado hacen doble trabajo: en el deslizador saltan dos fechas, y en la transparencia o en los botones redondos cambian a la vez el control y la fecha.
5. Navegación, sincronía mapa/ficha/tabla/galería, áreas, dibujo, descargas y diseño en 1366x768 y 1920x1080 funcionan; los problemas están en lo que la página dice y en estados límite (escala con desde = hasta rompe el mapa sin aviso).

## Línea base roja (salida cruda de `a_linea_base.py`)

```
estado inicial fecha: 2026-11-10 | capa activa: ['temp']
clic en el titulo h1 (texto, control muerto)  pix_dif=0.0000 hash 00b8d443a4->00b8d443a4 campos=[] => SIN CAMBIO
clic en leyenda "Escala de colores" (texto)   pix_dif=0.0000 hash 00b8d443a4->00b8d443a4 campos=[] => SIN CAMBIO
clic en "siguiente" (control vivo)            pix_dif=0.0841 hash 00b8d443a4->516c7f7604 campos=['ficha', 'fecha', 'overlays', 'botones', 'sl', 'filaSel', 'miniSel', 'verNube'] => CAMBIO
fecha antes/despues de siguiente: 2026-11-10 -> 2026-11-11
clic en "anterior" (control vivo)             pix_dif=0.0841 hash 516c7f7604->00b8d443a4 campos=['ficha', 'fecha', 'overlays', 'botones', 'sl', 'filaSel', 'miniSel', 'verNube'] => CAMBIO
misma pantalla, dos fotos (ruido)             pix_dif=0.0000 hash 00b8d443a4->00b8d443a4 campos=[] => SIN CAMBIO
INSTRUMENTO DISTINGUE MUERTO DE VIVO: True
consola: []
```

El instrumento marca SIN CAMBIO un clic sobre texto, CAMBIO un clic en anterior/siguiente, y no tiene ruido entre dos fotos de la misma pantalla. Además, sobre los 23 botones «Color real» deshabilitados se hizo un clic forzado: `dif_tras_clic` = 0.0 en los 23 (`salida_b_capas.json`).

## Hallazgos, por gravedad

### U01. De noche, «Temperatura» y «Falso color infrarrojo» se ven iguales: el botón parece muerto en 13 noches
- **DÓNDE:** botones de capa (líneas 55 y 57); escala por defecto -20 a 60 °C (línea 75); paleta `col()` (línea 159) e `imgTemp` (línea 232).
- **QUÉ PASA:** el botón sí cambia la imagen (la superpuesta pasa de `data:...` a `img/AAAA-MM-DD_swir_noche.png`), pero en noches sin actividad la temperatura de brillo queda bajo o cerca de -20 °C, el extremo negro de la paleta, y el infrarrojo de onda corta también es negro. Resultado: diferencia de píxeles entre ambas capas de 0,0 a 0,0013 (umbral 30) en 12 noches y 0,0106 en una más. En la noche del 1-sep la diferencia media es de 0,5 a 4 niveles de 255.
- **CÓMO SE VE:** un velo oscuro sobre el mapa, igual con un botón que con el otro. El geólogo, que ya vio botones que no hacían nada, concluye que el botón vuelve a fallar, o que la noche «no tiene datos».
- **CÓMO REPRODUCIRLO:** fecha 2026-09-01 (o 09-08, 09-09, 09-24, 09-25, 10-02, 10-03, 10-11, 10-18, 10-19, 11-03, 11-19, 11-20), clic en «Temperatura» y luego en «Falso color infrarrojo (calor)». Capturas `capturas\capas\00_2026-09-01_temp.png` y `00_2026-09-01_swir.png`. Lista completa en `salida_b_capas.txt` (campo `temp-swir`).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 4

### U02. La página manda descartar el 2-nov (95 °C, el máximo de la serie) como «nube», y su propio texto usa ese 95 °C
- **DÓNDE:** aviso de la ficha (línea 247), criterio `nubladoDia` = nube + borde >= 50 % (línea 188), etiqueta de la galería (línea 227), círculo hueco del gráfico (líneas 205 y 206), texto «sube a entre 60 y 95 °C» (línea 107).
- **QUÉ PASA:** el 2-nov la tabla dice nubes 23 % y borde de nube 58 %. Como la suma da 81 %, la ficha dice «⚠ Había nubes sobre el área (81 % de las celdas). Donde hay nube, el satélite midió la temperatura de la nube y no la del suelo: este dato no sirve para el cráter.» Pero el máximo es 95,0 °C: ninguna nube tiene 95 °C, así que ese píxel es suelo caliente. El gráfico lo dibuja hueco («probablemente había nubes»). La miniatura en color real del 2-nov (área dibujada, `capturas\areas\pol1_galeria.png`) muestra el cráter oscuro, sin blanco encima. Con «No usar las celdas tapadas por nubes» activada el máximo sigue en 95,0 °C (salida de `d_areas.py`), o sea, el píxel más caliente no está marcado como nube ni borde, y aun así la ficha sigue diciendo que el dato no sirve. Lo mismo pasa el 7-sep (20 % nube + 50 % borde = 70 %).
- **CÓMO SE VE:** el dato más alto del período aparece con advertencia amarilla «no sirve», justo el que más le importa a quien vigila el volcán. A la vez, el texto «Cómo leer» dice que en actividad la temperatura «sube a entre 60 y 95 °C», es decir, usa ese mismo valor.
- **CÓMO REPRODUCIRLO:** clic en la fila 2026-11-02 de la tabla; leer la ficha. Luego marcar «No usar las celdas tapadas por nubes» y volver a leer la ficha y la fila. Salidas en `salida_f_textos.txt` y `salida_d_areas.txt`.
- **CONFIANZA:** CONFIRMADO (los textos y números). Que el píxel de 95 °C sea suelo y no nube es inferencia física, no medición mía.
- **GRAVEDAD:** 4

### U03. «Nubes» tiene dos números distintos para la misma fecha
- **DÓNDE:** columna «Nubes sobre el área» de la tabla (usa solo la nube, línea 192, `barra(s.nube)`); ficha (líneas 247 y 248), galería (línea 227) y gráfico de nubes (línea 218), que usan nube + borde.
- **QUÉ PASA:** 18-nov: tabla 82 %, ficha y galería 100 %. 15-sep: tabla 4 %, galería «nubes 44 %». 2-nov: tabla 23 %, galería 81 %. 25-oct: tabla 0 %, galería 10 %. 7-sep: tabla 20 %, galería 70 %.
- **CÓMO SE VE:** el geólogo compara la fila con la ficha y los números no calzan; no hay nada en pantalla que diga que uno incluye el borde y el otro no.
- **CÓMO REPRODUCIRLO:** ver `salida_f_textos.txt`, líneas de cada fecha de día (campo `nubes_tabla` contra `GALERIA` y `FICHA`).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 3

### U04. «Área despejada: 44 % de nubes»
- **DÓNDE:** ficha, línea 248 (umbral de 50 % en la línea 188).
- **QUÉ PASA:** toda pasada de día con nube + borde menor a 50 % se rotula «Área despejada», aunque tenga 44 % (15-sep), 10 % (25-oct) o 3 % (17-oct).
- **CÓMO SE VE:** una frase que se contradice a sí misma, en verde («ok»), en el lugar más visible de la página. Además, 15-sep es una de las dos pasadas que el texto presenta como «casi despejadas» (línea 105).
- **CÓMO REPRODUCIRLO:** clic en la fila 2026-09-15. También aparece al abrir la página con ambos filtros apagados (`capturas\nav\ambos_filtros_apagados.png`).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 3

### U05. Las flechas del teclado hacen doble trabajo
- **DÓNDE:** manejador global de flechas (línea 271), que solo excluye los campos numéricos.
- **QUÉ PASA:** con el foco en el deslizador de fechas, una flecha derecha avanza dos fechas (índice 16 a 18, 17-oct a 19-oct) y una izquierda retrocede dos. Con el foco en «Transparencia», una flecha izquierda baja la transparencia (0,85 a 0,8) y además cambia la fecha (17-oct a 11-oct). Con el foco en los botones redondos del área, una flecha cambia el área (equipo a lava) y la fecha a la vez. En los botones redondos del gráfico, cambia la serie y la fecha.
- **CÓMO SE VE:** el geólogo usa las flechas para afinar el deslizador y se salta una fecha sin notarlo; o ajusta la transparencia y el mapa cambia de día.
- **CÓMO REPRODUCIRLO:** clic en el centro del deslizador, pulsar flecha derecha una vez. Salida en `salida_c_navegacion.txt` (líneas «TECLADO ...»).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 3

### U06. Escala con «desde» igual a «hasta» borra la imagen sin aviso y produce un error
- **DÓNDE:** campos «desde/hasta» (línea 75), `imgTemp` (línea 232), `col()` (línea 159).
- **QUÉ PASA:** con desde = hasta (0 y 0, o 5,7 y 5,7) el navegador lanza `Cannot read properties of undefined (reading 'map')`, la imagen de temperatura desaparece (lista de imágenes superpuestas vacía) y no aparece ningún aviso; el botón «Temperatura» sigue marcado. Pasa también en estados intermedios al escribir: con «hasta» vacío (que vale 0) y «desde» vacío, o al poner «desde» = 60 cuando «hasta» ya es 60 antes de cambiar «hasta».
- **CÓMO SE VE:** el mapa queda solo con la foto de fondo, como si esa fecha no tuviera dato (`capturas\escala\desde_0_hasta_0.png`).
- **CÓMO REPRODUCIRLO:** fecha 2026-11-10, escribir 0 en «desde» y 0 en «hasta», salir del campo con Tab. Salida en `salida_e_escala_diseno.txt`.
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 3

### U07. La capa «Marcar nubes detectadas» no tiene leyenda y sus colores se confunden con los de la temperatura
- **DÓNDE:** casilla (línea 59), colores en `imgNube` (línea 235): fucsia para celdas saturadas, rojo para nube, naranjo para borde, celeste para cirro.
- **QUÉ PASA:** al marcar la casilla aparecen manchas rojas, naranjas y fucsia sobre una paleta de temperatura que también va del morado al naranjo y amarillo. En ninguna parte de la página se explica el fucsia (busqué «magenta», «fucsia», «rosad», «morad» en el texto: solo aparece «saturadas» en la tabla). El texto del gráfico de nubes explica rojo, naranjo y celeste, pero está más abajo y no se refiere al mapa.
- **CÓMO SE VE:** el 10-nov, unas celdas fucsia dentro del cráter y grandes zonas rojo-naranjo alrededor (`capturas\capas\25_2026-11-10_nube.png`); se puede confundir borde de nube con calor.
- **CÓMO REPRODUCIRLO:** fecha 2026-11-10, capa Temperatura, marcar «Marcar nubes detectadas».
- **CONFIANZA:** CONFIRMADO (falta de leyenda y colores). La confusión del geólogo es SOSPECHA razonable.
- **GRAVEDAD:** 3

### U08. Las fechas de noche están en UTC y equivalen a la noche anterior en Chile, pero eso solo se dice al final de la página
- **DÓNDE:** ficha («2026-11-11 de noche, 03:25 UTC», línea 251); tabla, galería y gráfico usan la misma fecha. La aclaración está en «Limitaciones conocidas» (línea 140).
- **QUÉ PASA:** la pasada «11-nov, de noche» fue la noche del 10-nov en hora de Chile. Nada cerca de la ficha, la tabla ni la galería lo advierte.
- **CÓMO SE VE:** al cruzar con reportes de OVDAS o cámaras, el geólogo asocia la anomalía al día equivocado.
- **CÓMO REPRODUCIRLO:** clic en cualquier fila de noche y leer la ficha; buscar «noche anterior» en el texto (solo aparece en la línea 140).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 3

### U09. El texto dice que el entorno sale entre -5 y -20 °C; la tabla muestra otra cosa
- **DÓNDE:** «¿Por qué hay temperaturas bajo cero?», línea 107.
- **QUÉ PASA:** en las pasadas de día el entorno es -4,2 (7-sep), -0,1 (15-sep), 0,6 (17-oct), 0,5 (25-oct), 0,5 (2-nov), 5,7 (10-nov) y 0,8 (18-nov) °C. Solo una pasada de día cae en el rango: el 9-oct, con -9,3 °C y 100 % de nubes. Las de 23-sep y 1-oct están bajo -35 °C por nubes.
- **CÓMO SE VE:** el texto explicativo no coincide con los números de la columna «Entorno».
- **CÓMO REPRODUCIRLO:** comparar la línea 107 con la columna «Entorno °C» (`salida_f_textos.txt`).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U10. La escala de colores acepta valores absurdos en silencio y su barra no tiene números
- **DÓNDE:** campos desde/hasta (línea 75) y barra `#cbar` (línea 76).
- **QUÉ PASA:** con «hasta» menor que «desde» (60 y -20) la imagen se invierte (lo frío sale amarillo) sin aviso; la barra de colores no cambia (diferencia 0,0000 en todos los casos probados). Un campo vacío vale 0 °C sin aviso. La barra nunca muestra valores; solo los dos campos.
- **CÓMO SE VE:** con la escala invertida, la nieve sale brillante y el cráter oscuro, y la barra sigue diciendo que amarillo es caliente.
- **CÓMO REPRODUCIRLO:** fecha 2026-11-10, desde 60, hasta -20 (`capturas\escala\desde_60_hasta_-20.png`).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U11. Con los dos filtros apagados la página queda medio vacía sin explicación
- **DÓNDE:** casillas «pasadas de día / de noche» (líneas 83 y 84), manejador en línea 276.
- **QUÉ PASA:** tabla con 0 filas, galería con 0 miniaturas, gráficos vacíos, sin mensaje. El mapa y la ficha siguen mostrando el 15-sep. Anterior, siguiente y el deslizador no hacen nada.
- **CÓMO SE VE:** `capturas\nav\ambos_filtros_apagados.png`.
- **CÓMO REPRODUCIRLO:** desmarcar ambas casillas «Mostrar».
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U12. «Color real» deshabilitado de noche: la razón solo está en un tooltip, y el botón queda marcado como activo
- **DÓNDE:** `botones()` (línea 237), texto `NO_HAY` (línea 236), `pintar()` (línea 240).
- **QUÉ PASA:** en las 23 noches «Color real» está deshabilitado (gris tenue) y la razón está solo en el atributo `title`. Si el geólogo elige «Color real» un día y pasa a una noche, el botón deshabilitado queda resaltado como activo mientras el mapa muestra temperatura; «Temperatura» no queda resaltado. Sí aparece un aviso naranjo arriba del mapa que lo explica. Lo mismo con «Marcar nubes detectadas»: de noche queda deshabilitada y marcada.
- **CÓMO SE VE:** `capturas\areas\rgb_y_nube_en_noche.png`.
- **CÓMO REPRODUCIRLO:** fecha 2026-09-07, clic en «Color real», marcar nubes, clic en «siguiente».
- **CONFIANZA:** CONFIRMADO (estado de botones y aviso). Si el tooltip se ve sobre un botón deshabilitado: SIN DATO.
- **GRAVEDAD:** 2

### U13. La lectura con el mouse siempre da temperatura, sin decir de qué
- **DÓNDE:** línea 268; texto «Pasa el mouse por el mapa para leer la temperatura» (línea 77).
- **QUÉ PASA:** con capa infrarrojo o «Solo mapa de fondo» igual muestra °C de la banda térmica. El 23-sep (nube 100 %) lee «-53,7 °C» sin advertir que es el tope de la nube. De noche lee temperatura de brillo sin corregir (11-nov: 75,1 °C) con el mismo formato que de día.
- **CÓMO SE VE:** una cifra en °C bajo el mapa, sin contexto.
- **CÓMO REPRODUCIRLO:** fecha 2026-09-23, pasar el mouse por el centro del polígono (`salida_e_escala_diseno.txt`, líneas «LECTURA»).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U14. Las herramientas de dibujo están en inglés y no hay forma de borrar lo dibujado
- **DÓNDE:** control Leaflet.draw (línea 165, `remove:false`); texto de ayuda (línea 69).
- **QUÉ PASA:** títulos «Draw a polygon», «Draw a rectangle», «Edit layers»; al dibujar, «Click to start drawing shape.» y acciones «Finish», «Delete last point», «Cancel»; en edición «Save» y «Cancel». No existe botón de borrar (0 elementos `.leaflet-draw-edit-remove`); la única salida es elegir otra área.
- **CÓMO SE VE:** `capturas\diseno\dibujando_tooltip.png`, `capturas\areas\modo_edicion.png`.
- **CÓMO REPRODUCIRLO:** clic en el pentágono a la izquierda del mapa.
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U15. «No usar las celdas tapadas por nubes» no cambia ni el porcentaje de nubes ni el aviso, ni dice que solo vale de día
- **DÓNDE:** casilla (línea 70), cálculo (líneas 180 y 181).
- **QUÉ PASA:** al activarla cambian 9 filas, todas de día; las noches no cambian y la página no lo dice. El porcentaje de nubes y el aviso «este dato no sirve» quedan iguales (2-nov sigue en 23 % y con aviso). Las fechas totalmente nubladas (23-sep, 1-oct, 9-oct, 18-nov) quedan con celdas vacías en la tabla, sin texto que explique por qué. Excluye también el borde de nube (`v&17`), lo que el rótulo no dice.
- **CÓMO REPRODUCIRLO:** marcar la casilla con el área del equipo; `salida_d_areas.txt`, bloque «SIN NUBE».
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U16. Los enlaces casi no se leen
- **DÓNDE:** enlaces de «Fuentes», de la auditoría y del repositorio (líneas 131, 145 a 153).
- **QUÉ PASA:** color por defecto del navegador `rgb(0, 0, 238)` sobre fondo `rgb(17, 17, 17)`: contraste aproximado 2:1 (mi cálculo con la fórmula de luminancia relativa; lo mínimo recomendado para texto es 4,5:1).
- **CÓMO SE VE:** azul oscuro sobre casi negro (`capturas\nav\ambos_filtros_apagados.png`, parte inferior).
- **CONFIANZA:** CONFIRMADO (colores leídos); la razón de contraste es cálculo mío.
- **GRAVEDAD:** 2

### U17. Clic en el gráfico cambia la fecha del mapa, pero el mapa queda fuera de la vista
- **DÓNDE:** `c.onclick` del gráfico (línea 208).
- **QUÉ PASA:** el clic lleva a la fecha más cercana (18-oct a 25-sep, todo sincronizado), pero la página no sube (scrollY 1117 antes y después), a diferencia de la tabla y la galería. El gráfico de nubes no responde al clic (fecha igual antes y después).
- **CÓMO REPRODUCIRLO:** bajar al gráfico y hacer clic; `salida_c_navegacion.txt`.
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U18. «Transparencia de la imagen» funciona al revés de su nombre
- **DÓNDE:** línea 78, manejador línea 275.
- **QUÉ PASA:** el valor es la opacidad: deslizar a la izquierda (valor 0) deja la imagen invisible, a la derecha (1) la deja opaca. Tampoco afecta a la capa de nubes (su opacidad queda vacía mientras la de la imagen cambia a 1).
- **CÓMO REPRODUCIRLO:** clic en el extremo izquierdo del deslizador; `salida_e_escala_diseno.txt`, líneas «TRANSPARENCIA».
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U19. De noche la ficha dice «Temperatura máxima» igual que de día, y el gráfico pone día y noche en el mismo eje
- **DÓNDE:** ficha (línea 251); gráfico (líneas 203 a 206); texto «Día y noche no se comparan en grados» (línea 108).
- **QUÉ PASA:** la cifra de noche es temperatura de brillo sin corrección atmosférica, pero se rotula igual. El gráfico dibuja ambas en la misma escala de grados, unidas por líneas, mientras el texto pide no compararlas en grados.
- **CÓMO SE VE:** `capturas\nav\graf_inicial.png`.
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 2

### U20. Criterio de noche nublada: marca 3 noches, y otras 3 con el mismo patrón quedan sin marca
- **DÓNDE:** `nubladaNoche` (línea 189, entorno < -25 °C); texto línea 109 («entorno sale muy frío (bajo -25 °C) y el área casi no está más caliente que el entorno»).
- **QUÉ PASA:** marcadas: 24-sep, 19-oct, 19-nov. Sin marca, con entorno entre -20 y -23 °C y área igual o más fría que el entorno: 1-sep (-22,9 / -0,1), 2-oct (-20,2 / -1,3), 11-oct (-21,6 / -0,5).
- **CONFIANZA:** CONFIRMADO que no se marcan; que esas noches estuvieran nubladas es SOSPECHA.
- **GRAVEDAD:** 2

### U21. SOSPECHA: el CSV probablemente se abre mal en Excel con configuración de Chile
- **DÓNDE:** descarga CSV (líneas 278 a 281).
- **QUÉ PASA:** separador coma, decimales con punto y dos líneas iniciales con «#» (la segunda contiene el GeoJSON completo). En Excel con configuración regional chilena (separador de lista «;») es probable que todo quede en una columna. El contenido sí es coherente con la tabla (ver VERIFICADO LIMPIO).
- **CONFIANZA:** SOSPECHA (no abrí Excel).
- **GRAVEDAD:** 2

### U22. SOSPECHA: con «Editar» se puede deformar el polígono del equipo o la zona de lava
- **DÓNDE:** línea 165 (`edit:{featureGroup:dibujos}`) y línea 266.
- **QUÉ PASA:** el modo edición se abre también con el área del equipo cargada (lo vi: aparecen «Save» y «Cancel»). Según el código, al guardar el área pasa a «Dibujada por ti»; con la zona de lava, si tiene varias piezas, solo se guardaría la primera como dibujo manual. No lo guardé con clics.
- **CONFIANZA:** SOSPECHA.
- **GRAVEDAD:** 2

### U23. El contorno del área dibujada sale cian en la galería y rosado en el mapa
- **DÓNDE:** línea 231 (solo distingue lava; todo lo demás va en cian, el color del área del equipo).
- **CÓMO SE VE:** `capturas\areas\pol1_galeria.png` contra `capturas\areas\pol1_mapa.png`.
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 1

### U24. Siglas y términos sin explicar, o explicados lejos de donde aparecen
- **DÓNDE:** texto de la página (`texto_pagina.txt`).
- **QUÉ PASA:** «UTC» en la ficha, explicado solo al final (línea 140). «CFMask» (línea 138), «NHI» (139), «path» y «row» (115), «nivel 1» y «nivel 2», «temperatura de brillo» (117), «µm» (111), «DN», «MTL», «ST_QA», «QA_PIXEL» (116 y 121) quedan sin definir para alguien sin teledetección. Línea 117 dice «iguales en las 35 escenas bajadas» cuando la página habla de 33 pasadas, sin explicar la diferencia.
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 1

### U25. El texto nombra columnas que no existen con ese nombre
- **DÓNDE:** «Las columnas de la tabla» (línea 106) usa «T máx» y «T media»; los encabezados dicen «Máximo: píxel más caliente, °C» y «Promedio del área, °C». El asterisco de «Sombra*» se explica en otro párrafo (línea 109).
- **CONFIANZA:** CONFIRMADO.
- **GRAVEDAD:** 1

### U26. «siguiente» en la última fecha (y «anterior» en la primera) no hace nada ni se deshabilita
- **QUÉ PASA:** secuencia de 34 clics termina en «2026-11-28, 2026-11-28».
- **CONFIANZA:** CONFIRMADO (`salida_c_navegacion.txt`).
- **GRAVEDAD:** 1

### U27. La página descarga 12,7 MB de datos antes de mostrar nada
- **QUÉ PASA:** `datos.json` pesa 12.734.457 bytes (cabecera Content-Length del sitio). En la red de la oficina cargó bien; en una conexión lenta o desde terreno la espera puede ser larga y no hay mensaje de «cargando».
- **CONFIANZA:** CONFIRMADO el tamaño; el efecto en conexión lenta es SOSPECHA.
- **GRAVEDAD:** 1

## VERIFICADO LIMPIO

- **Cada botón de capa en cada fecha cambia lo que se ve:** en las 33 fechas, toda capa habilitada difiere de «Solo mapa de fondo» en más de 0,5 de los píxeles; en las 10 de día las cuatro capas difieren entre sí (mínimo 0,3374). Contra `salida_b_capas.txt`. (Excepción visual: U01.)
- **Botones deshabilitados no hacen nada al clic:** 23 de 23, diferencia 0,0. Contra `salida_b_capas.json`.
- **«Marcar nubes detectadas» de día:** agrega una segunda imagen en las 10 fechas de día (diferencias de 0,05 a 0,86). De noche está deshabilitada en las 23 con el texto «De noche no hay detector de nubes» en el `title`. Contra `salida_b_capas.txt`.
- **Sincronía:** clic en cada una de las 33 filas y en cada una de las 33 miniaturas: ficha, fila marcada y miniatura marcada coinciden siempre, con una sola fila marcada. 34 clics en «siguiente»: la secuencia recorre las 33 fechas en orden y el deslizador coincide con la posición. Clic en el deslizador al 2, 25, 50, 75 y 98 %: fechas 09-01, 09-23, 10-17, 11-10, 11-28, sincronizadas. Contra `salida_c_navegacion.txt`.
- **Filtros día/noche:** solo día deja 10 filas, 10 miniaturas y deslizador 0 a 9, saltando a la primera fecha de día; solo noche deja 23; ambos encendidos vuelve a 33. Contra `salida_c_navegacion.txt`.
- **Cuatro opciones del gráfico:** las cuatro imágenes difieren entre sí (0,0144 a 0,0471 de los píxeles, en un gráfico mayormente vacío). Contra `capturas\nav\graf_*.png` y la salida.
- **Áreas:** pasar de equipo (113 celdas) a lava (216) cambia 32 de 33 filas y la galería; polígono dibujado (1171 celdas) cambia 33 de 33; un segundo polígono reemplaza al primero (sigue habiendo 1 dibujo, 306 celdas); rectángulo (441 celdas) cambia 33 de 33; rectángulo diminuto da 1 celda; rectángulo sobre el borde avisa «572 celdas del área quedan fuera de la imagen y no se usan». Volver al área del equipo deja todo idéntico al inicio (0 filas distintas, diferencia 0,0); volver a «Dibujada por ti» recupera el último dibujo. El botón «Dibujada por ti» está deshabilitado hasta dibujar. Contra `salida_d_areas.txt`.
- **Descargas:** 4 GeoJSON y 5 CSV bajan con contenido. GeoJSON de equipo, lava, polígono y rectángulo: un `Polygon` cada uno. El CSV trae 2 líneas de cabecera con área, celdas y opción de nubes, encabezado y 33 filas; el 10-nov da tmax 91.5, sobre entorno 85.8, tmed 51.67 (equipo) y 42.37 (lava), igual que la tabla (51,7 y 42,4). El CSV con nubes excluidas dice «Excluir celdas con nube: si». Contra `descargas\` y la salida de `head`/`grep`.
- **Transparencia:** cambia la imagen y se conserva al cambiar de fecha (0 se mantiene). Contra `salida_e_escala_diseno.txt`.
- **Lectura fuera de la ventana Landsat:** dice «fuera de la imagen». Contra la misma salida.
- **Diseño:** en 1366x768 y 1920x1080 no hay barras de scroll anidadas (0 elementos con desborde interno), nada sale del ancho de la ventana, el documento mide exactamente el ancho de la ventana, y el mapa (alto 630) y el panel caben en la primera pantalla (hasta y = 750). Contra `salida_e_escala_diseno.txt` y `capturas\diseno\inicio_1366x768.png`.
- **Consola:** sin errores en carga, navegación, capas y áreas; solo una advertencia de la librería de dibujo («Deprecated use of _flat»). Los únicos errores son los de U06. Contra las salidas de los scripts.
- **Aviso de versión preliminar:** el 28-nov la ficha dice «Versión preliminar de USGS: puede cambiar levemente.», como anuncia el texto. Contra `salida_f_textos.txt`.
- **Aviso de noche nublada:** aparece en ficha y galería en las 3 noches con entorno bajo -25 °C. Contra `salida_f_textos.txt` (ver U20 para las que no).
- **Guiones largos:** 0 en `index_ef7d158.html` (conteo con `grep -c` del carácter U+2014).

## SIN DATO

- Si Chrome muestra el tooltip `title` sobre un botón deshabilitado (no aparece en capturas).
- Comportamiento en Firefox, Safari, Edge, celular o tableta.
- Apertura del CSV en Excel con configuración regional chilena (U21).
- Guardar una edición del polígono del equipo con «Editar» (U22).
- Tiempo de carga en conexión lenta (U27).
- La afirmación «en las 9 noches entre el 1-sep y el 3-oct no marca ninguna celda» de la zona de lava: conté 9 noches en ese rango, pero no medí las celdas marcadas por noche.
