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
| U14 | 2 | Confirmado | Herramientas de dibujo en español; se explica cómo volver a otra área. No se agregó botón de borrar. |
| U15 | 2 | Confirmado | La casilla dice que vale solo de día y qué celdas excluye. |
| U16 | 2 | Confirmado | Enlaces en celeste claro. |
| U17 | 2 | Confirmado | Clic en ambos gráficos lleva la fecha al mapa y sube la página. |
| U18 | 2 | Confirmado | Renombrado a «Intensidad de la imagen», con aclaración. |
| U19 | 2 | Confirmado en parte | La ficha de noche dice «Temperatura de brillo máxima (sin corregir)». El gráfico sigue con día y noche en el mismo eje, con colores distintos. |
| U20 | 2 | Pendiente | El criterio de noche nublada (entorno bajo −25 °C) no se cambió. Que las otras 3 noches estuvieran nubladas es SOSPECHA del auditor. |
| U21 | 2 | Pendiente | CSV con coma: puede abrirse en una sola columna en Excel con configuración chilena. Sin probar. |
| U22 | 2 | No es defecto | Editar el polígono del equipo o la zona de lava lo convierte en área dibujada, a propósito (manejador `draw:edited`). El original se recupera eligiéndolo de nuevo. |
| U23 | 1 | Confirmado | El contorno en la galería usa el mismo color que en el mapa. |
| U24 | 1 | Confirmado en parte | Se aclaró «35 escenas» frente a 23 noches. Las siglas restantes ya tienen explicación en la sección de noche o en las limitaciones. |
| U25 | 1 | Confirmado | «T máx» y «T media» reemplazados por «máximo» y «promedio». |
| U26 | 1 | Confirmado | «anterior» y «siguiente» se deshabilitan en los extremos. |
| U27 | 1 | Confirmado | Mensaje de carga mientras bajan los datos. |
