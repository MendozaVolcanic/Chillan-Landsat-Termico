# Respuesta a la revisión de comprensión (2-dic-2026)

Origen: Nicolás preguntó por qué había noches con temperaturas altas y otras con «huecos bajo 0», si de noche no se calculaba temperatura. Las dos auditorías anteriores (valores y uso) no vieron esa confusión. Un revisor sin contexto usó la página como geólogo, intentando responder cuatro preguntas (`INFORME_COMPRENSION.md`). Lo corregido se verificó con `python -m pytest tests -q` (19 de 19) y con clics sobre las fichas.

| ID | Gravedad | Qué se hizo |
|---|---|---|
| C01 | 5 | El texto ya no dice que no hubo actividad hasta el 3-oct. Las noches entre el 18-sep y el 9-oct estaban nubladas: el inicio quedó entre el 17-sep (última noche despejada sin calor) y el 10-oct. |
| C02 | 5 | Las pasadas con nubes ya no se unen a la curva: van en una franja «nubes» al pie del gráfico, sin valor, y no definen la escala. |
| C03 | 4 | La leyenda dice «franja de abajo: pasadas con nubes, sin temperatura del suelo». |
| C04 | 4 | La tabla marca cada noche como «probable nube (relieve)» o «despejada (relieve)». |
| C05 | 4 | Encabezado de la tabla, galería («brillo máx.»), botón Temperatura y texto sobre el gráfico dicen que de noche es temperatura de brillo. |
| C06 | 4 | Evolución de la zona caliente noche a noche en el texto (4 celdas el 10-oct, 134 el 18-oct, 228 el 27-nov), y la ficha de cada noche despejada da sus celdas y hectáreas. |
| C07 | 4 | El 10-oct se describe como primera señal débil. El rango de noches despejadas se da exacto (5,8 a 9,6 °C/km), así que el 10-oct queda dentro. |
| C08 | 4 | El texto concluye que el 4 y el 20-nov el cráter seguía activo y que el bajo cero es de la nube. |
| C09 | 3 | Junto al gráfico: sin actividad, el máximo quedó entre 8 y 19 °C sobre el entorno; con actividad, entre 54 y 95 °C. |
| C10 | 3 | El margen de error se explica como error de la medición de la celda de 100 m, no de la lava, y sin sentido sobre una nube. |
| C11 | 3 | La saturación de onda corta aparece en la tabla solo de día; el texto lo dice. |
| C12 | 3 | «Zona caliente de noche (cráter y lava)»: el criterio detecta calor, y que sea lava se apoya en el brillo de onda corta. |
| C13 | 3 | Pendiente. El brillo al norte del cráter el 27-nov no se investigó (SOSPECHA del revisor). |
| C14 | 2 | Cifras de la sección de contraste recalculadas con el criterio nuevo de nubes (7 días y 12 noches despejadas, sin celdas con nube): de día el fondo es aún más parejo (1,8 °C contra 3,2). La conclusión no cambia. |
| C15 | 2 | La ficha dice «la temperatura baja solo 3,9 °C por cada km de subida», sin signos mezclados. |
| C16 | 2 | La página abre en la última pasada despejada, de día o de noche (hoy, 28-nov). |
| C17 | 2 | Junto a la escala por fecha: un mismo color no es la misma temperatura en dos fechas. |
| C18 | 2 | El CSV trae la columna `dia_maximo_en_nube`. |

También se reescribió «¿Por qué hay valores bajo cero?», a partir de la pregunta de Nicolás sobre si elegir el área lo arreglaba. Con el polígono del cráter, el máximo queda bajo cero en 16 pasadas. En 14 hay nubes, y ahí elegir el área no ayuda, porque la nube tapa el cráter. Las otras 2 son noches despejadas del 8 y 9-sep, con el cráter frío antes de la actividad. La columna «Entorno» no depende del área.
