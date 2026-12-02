# Respuesta a la auditoría de uso (2-dic-2026)

La auditoría (`INFORME_USO.md`) la hizo un revisor sin contexto, con clics reales en Playwright sobre el sitio publicado en el commit `ef7d158`. Su instrumento pasó la línea base roja: un clic en un texto da SIN CAMBIO y un clic en «siguiente» da CAMBIO. Cada hallazgo se verificó contra el código antes de corregirlo. La batería completa del auditor se volvió a correr contra la versión corregida (`reprueba/`, salidas `s_*.txt`).

Ajuste del instrumento en la reprueba: `ir_a_primera` apretaba «anterior» hasta que la fecha dejara de cambiar. Desde U26 ese botón se deshabilita en la primera fecha, y Playwright esperaba sin fin. Ahora el clic se hace solo si el botón está habilitado.

| ID | Gravedad | Veredicto | Qué se hizo |
|---|---|---|---|
| U01 | 4 | Confirmado (escala fija de −20 a 60 °C: la noche caía en el extremo negro de la paleta) | Escala automática por fecha: desde 25 °C bajo el entorno hasta 80 °C sobre él. Al escribir un valor, la escala queda fija. Medido con la métrica del auditor en 6 fechas: temperatura contra onda corta cambia entre el 60 y el 100 % de los píxeles (antes, entre 0 y 1 %). Un primer intento (de −10 a +70) dio menos de 1 %: el fondo quedaba morado casi negro. |
| U02 | 4 | Confirmado | El criterio de «dudoso» ahora es si la celda más caliente está marcada como nube o borde de nube, no la cobertura total. El 2-nov (95 °C) dice que la celda más caliente está despejada y que el máximo es del suelo. |
| U03 | 3 | Confirmado | Ficha y galería muestran nube y borde por separado, como la tabla. |
| U04 | 3 | Confirmado | Se eliminó «Área despejada: N % de nubes». |
| U05 | 3 | Confirmado (manejador global de flechas sumado al del control) | Las flechas cambian de fecha solo fuera de los controles. Verificado: el deslizador avanza una fecha; la intensidad no cambia la fecha. |
| U06 | 3 | Confirmado (división por cero) | La escala se valida: si «hasta» no es mayor que «desde» o falta un valor, hay aviso y se sigue usando la última escala válida. |
| U07 | 3 | Confirmado | Leyenda de la capa de nubes, incluido el fucsia de las celdas saturadas. |
| U08 | 3 | Confirmado | La ficha de noche dice que en Chile es cerca de la medianoche entre el día anterior y esa fecha. |
| U09 | 2 | Confirmado | Texto del entorno corregido (cerca de 0 °C de día, bajo cero de noche). |
| U10 | 2 | Confirmado | Barra de colores con sus valores; validación de U06. |
| U11 | 2 | Confirmado | Mensaje en la tabla cuando no hay filtros marcados. |
| U12 | 2 | Confirmado | «Color real» de noche ya no está deshabilitado: al apretarlo explica por qué no existe, y el resaltado queda en la capa que se ve. |
| U13 | 2 | Confirmado | La lectura con el mouse indica temperatura de brillo de noche, y si la celda es nube o borde. |
| U14 | 2 | Confirmado | Herramientas de dibujo en español, se explica cómo volver a otra área y hay un botón «Borrar el área dibujada». |
| U15 | 2 | Confirmado | La casilla dice que vale solo de día y qué celdas excluye. |
| U16 | 2 | Confirmado | Enlaces en celeste claro. |
| U17 | 2 | Confirmado | Clic en ambos gráficos lleva la fecha al mapa y sube la página. |
| U18 | 2 | Confirmado | Renombrado a «Intensidad de la imagen», con aclaración. |
| U19 | 2 | Confirmado | La ficha de noche dice «Temperatura de brillo máxima (sin corregir)». El gráfico mantiene un eje, con colores distintos y una nota debajo: los puntos de noche no se comparan con los de día. |
| U20 | 2 | Confirmado, y era peor | Medido en `auditoria/nubes_noche/`: el criterio viejo dejaba 8 noches nubladas o dudosas sin aviso, no 3. El nuevo usa el enfriamiento del terreno con la altura (nublada si baja menos de 5 °C por km), verificado por un segundo camino con diferencia menor a 0,05 °C/km. Marca 11 noches. |
| U21 | 2 | Corregido, sin abrir en Excel | Botón «Descargar para Excel»: punto y coma, coma decimal y marca UTF-8. El contenido se verificó con Playwright; no se abrió en Excel. |
| U22 | 2 | No es defecto | Editar el polígono del equipo o la zona de lava lo convierte en área dibujada, a propósito (manejador `draw:edited`). El original se recupera eligiéndolo de nuevo. |
| U23 | 1 | Confirmado | El contorno en la galería usa el mismo color que en el mapa. |
| U24 | 1 | Confirmado | Siglas explicadas donde aparecen (nivel 1 y 2, path y row, UTC, DN, MTL, ST_QA, CFMask, µm) y «35 escenas» aclarado. |
| U25 | 1 | Confirmado | «T máx» y «T media» reemplazados por «máximo» y «promedio». |
| U26 | 1 | Confirmado | «anterior» y «siguiente» se deshabilitan en los extremos. |
| U27 | 1 | Confirmado | Mensaje de carga mientras bajan los datos. |

Nota sobre el instrumento (detectada al escribir `tests/`): `comun.dif` devuelve 1,0 cuando las dos capturas tienen distinto tamaño, y el alto de `#mapa` puede variar 2 píxeles. Algunos 1,0 de `reprueba/h_noche.py` pueden venir de ahí. Con la comparación sobre la zona común (`tests/`), de noche Temperatura y Falso color infrarrojo difieren en 0,85 a 0,98 de los píxeles: la conclusión de U01 se mantiene.
