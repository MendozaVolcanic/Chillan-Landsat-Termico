# Auditoría de comprensión: visor térmico Landsat de Nevados de Chillán

Página auditada: https://mendozavolcanic.github.io/Chillan-Landsat-Termico/ (versión publicada el 2026-12-02, datos hasta el 2026-11-28).
Rol: geólogo vulcanólogo sin formación en teledetección que abre la página por primera vez.
Método: Playwright con Chromium, clics reales en la galería, en los cuatro modos del gráfico, en «Zona de lava» y en «Falso color infrarrojo»; texto completo extraído; tabla CSV descargada desde la página. Evidencia en esta carpeta: `texto.txt` (todo el texto), `fichas.txt` (ficha de 15 fechas), `tabla.csv`, `tabla_lava.txt`, capturas `part0.png` a `part4.png`, `f_<fecha>.png`, `fc_<fecha>.png`, `fc_comp.png`, `g0.png` a `g3.png`, `lava_map.png`.

Nota: el `docs/index.html` local tiene cambios sin commitear (la corrección del gráfico en curso, con una nota nueva «Qué es cada punto»). Ese texto NO está en la página publicada y no se auditó.

## Mis respuestas a las cuatro preguntas, usando solo la página

**1. ¿Cómo evolucionó la actividad del cráter?**
Septiembre tranquilo: el cráter queda 8 a 10 °C sobre el entorno de noche y 15 a 18 °C de día (eso me parece «algo de calor» pero la página no me dice si es ruido). Entre fines de septiembre y el 9-oct casi todo está nublado. Desde el 17-18 de octubre el cráter está muy caliente (máximos de 60 a 95 °C, 54 a 94 °C sobre el entorno) y se mantiene así hasta el 28-nov. El 3-4 y el 19-20 de noviembre el gráfico cae a cero o bajo cero; si no hubiera leído el párrafo «Nubes», habría dicho que la actividad se apagó dos veces. El 28-nov (53,9 °C) parece una baja respecto del 27-nov (69,0 °C), pero no sé si es real o variabilidad. No puedo decir si la actividad crece, se mantiene o decae: la página no lo resume.

**2. ¿Hubo emisión de lava y desde cuándo?**
La página la da por hecha («Zona de lava», un contorno alargado de unos 216 celdas hacia el suroeste del cráter), pero no dice en ninguna parte la fecha de inicio ni cuánto avanzó. Deduje, juntando galería y tabla: el último dato despejado sin actividad es la noche del 17-sep; luego tres semanas nubladas; la noche del 10-oct el infrarrojo de onda corta ya muestra brillo en el cráter y un punto tenue al suroeste, aunque la banda térmica solo marca +16 °C; el 17-18 oct ya está la cola completa. Mi respuesta: inicio entre el 18-sep y el 10-oct, probablemente cerca del 10-oct; flujo visible desde el 17-18 oct. Pero la propia página me empuja a decir «después del 3-oct» (ver C01).

**3. ¿Qué noches o días no sirven y por qué?**
Días: 23-sep, 1-oct, 9-oct (nube 100 %) y 18-nov (máximo en nube); el 7-sep tiene el máximo en nube. Noches: 1-sep, 24-sep, 25-sep, 2-oct, 3-oct, 11-oct, 19-oct, 3-nov, 4-nov, 19-nov y 20-nov, marcadas como «probable nube» por el relieve. Esto lo saqué de la galería y la ficha: la tabla no lo dice (pone «no hay detector» en todas las noches). Del 4 y 20-nov no sé qué concluir: el infrarrojo muestra brillo pero la temperatura dice −8,8 y −5,2 °C.

**4. ¿Cuánto confiar en cada número?**
De día, la página da un margen (± 4 a 9 °C) que parece pequeño, pero no sé qué significa sobre lava: la celda de 100 m mezcla lava con roca fría y el margen no lo incluye. De noche no hay ningún margen; solo sé que el valor «sale menor a la verdadera» por emisividad y que la atmósfera lo mueve «hacia abajo o hacia arriba» sin cifra. No puedo decir si un cambio de 15 °C entre dos noches (27 y 28-nov) es real. No sé qué diferencia con el entorno es actividad y cuál es ruido.

## Hallazgos, de mayor a menor gravedad

### C01. La página afirma que no hubo actividad hasta el 3-oct, pero 5 de esas 9 noches estaban nubladas según ella misma
- DÓNDE: «Cómo leer esto», párrafo «Zona de lava»; «¿Resalta más el cráter sin sol?»; «Por qué el resultado es confiable», punto «Zona de lava». Fechas 1-sep a 10-oct.
- QUÉ ENTENDÍ: que entre el 1-sep y el 3-oct no hubo actividad, y que por lo tanto comenzó después del 3-oct.
- POR QUÉ ES UN PROBLEMA: las noches 1-sep, 24-sep, 25-sep, 2-oct y 3-oct están marcadas «probable nube» en la galería y la ficha; los días 23-sep, 1-oct y 9-oct tienen nube 100 %. El último dato despejado sin actividad es la noche del 17-sep. La ventana real de inicio es 18-sep a 10-oct (tres semanas), no «después del 3-oct». El control de la zona de lava («no marca nada en noches sin actividad») mezcla noches tranquilas con noches nubladas, que tampoco pueden marcar nada.
- QUÉ HARÍA FALTA: decir explícitamente cuál es el último dato despejado sin actividad y el primero con actividad, y contar el control solo con noches despejadas.
- EVIDENCIA: texto «Control: en las 9 noches entre el 1-sep y el 3-oct no marca ninguna celda»; «Entre el 1-sep y el 3-oct, sin actividad, la celda más tibia...»; «No marca nada en noches sin actividad». Fichas de 1-sep y 3-oct: «⚠ Probablemente nublada» (`fichas.txt`). `tabla.csv`, columna `noche_probablemente_nublada` = si en 09-01, 09-24, 09-25, 10-02, 10-03.
- CONFIANZA: alta.
- GRAVEDAD: 5.

### C02. En el gráfico, las noches nubladas aparecen como caídas a 0 o bajo 0 unidas a las noches calientes: parece que la actividad se apagó
- DÓNDE: «Temperatura en el área, fecha a fecha», los cuatro modos; 19-oct, 3-4 nov, 19-20 nov.
- QUÉ ENTENDÍ: en el modo recomendado («cuánto más caliente que el entorno») la curva azul baja de 86 a 0 el 19-oct, de 65 a 0 el 3-nov y de 79 a 2 el 19-nov: tres «apagones». El punto es hueco, pero la línea lo une igual y la forma de sierra domina.
- POR QUÉ ES UN PROBLEMA: es exactamente la lectura equivocada que la página quiere evitar; en el modo recomendado una noche nublada vale casi 0 y es indistinguible de «cráter frío». (Se está corrigiendo; lo dejo registrado.)
- QUÉ HARÍA FALTA: que las pasadas nubladas no entren en la curva de actividad.
- EVIDENCIA: `g3.png` (modo recomendado), `g1.png` (solo máximo), `part1.png`.
- CONFIANZA: alta.
- GRAVEDAD: 5.

### C03. La palabra «hueco» de la leyenda se lee como «falta de dato», y alimenta la duda del dueño
- DÓNDE: leyenda del gráfico: «○ hueco: probablemente había nubes».
- QUÉ ENTENDÍ: al principio, que «hueco» era un vacío en la serie; después, que era un círculo sin relleno. El dueño habla de «huecos bajo 0»: son esos círculos, que tienen valor numérico (temperatura del tope de la nube) y están dibujados en °C como si fueran del cráter.
- POR QUÉ ES UN PROBLEMA: en español «hueco» es un hoyo en los datos. Si es un hoyo, no debería tener un valor bajo 0; si tiene valor, ¿de qué? La página no dice en el gráfico que ese número es la nube y no el volcán.
- QUÉ HARÍA FALTA: nombrar el símbolo como lo que es («círculo vacío: dato de nube, no del volcán»).
- EVIDENCIA: leyenda en `g1.png` y `g3.png`; pregunta del dueño citada en el encargo.
- CONFIANZA: media (la lectura del dueño es inferencia mía, coherente con la leyenda).
- GRAVEDAD: 4.

### C04. La tabla no marca las noches nubladas y en su lugar dice «no hay detector»
- DÓNDE: «Tabla de todas las pasadas», columna «Nubes sobre el área», todas las filas de noche.
- QUÉ ENTENDÍ: que de noche no hay forma de saber si había nubes, y que el −8,9 °C del 3-nov es un dato del cráter. La galería, para la misma fecha, dice «probable nube». La tabla y la galería se contradicen.
- POR QUÉ ES UN PROBLEMA: quien trabaje con la tabla (o la copie a un informe) no ve qué noches descartar. El CSV sí trae `noche_probablemente_nublada`, la tabla en pantalla no.
- QUÉ HARÍA FALTA: mostrar en la tabla la marca de noche probablemente nublada.
- EVIDENCIA: `part2.png` (fila 2026-11-03: «-8.9 ... no hay detector»); galería: «2026-11-03 noche ... máximo -8.9 °C · probable nube»; `tabla.csv` última columna.
- CONFIANZA: alta.
- GRAVEDAD: 4.

### C05. Las noches se presentan como «temperatura» en casi todos lados, aunque el texto dice que de noche no se calcula temperatura de superficie
- DÓNDE: título («temperatura del cráter»), galería («máximo 79.0 °C»), tabla («Máximo: píxel más caliente, °C» sin distinguir día y noche), gráfico (eje en grados); en contraste, la ficha sí dice «Temperatura de brillo máxima (sin corregir)».
- QUÉ ENTENDÍ: que había temperaturas de noche iguales a las de día. Solo en la ficha y en un párrafo largo abajo («Por qué las imágenes de noche son distintas») aparece que es «temperatura de brillo». Sumado a la frase «USGS no produce nivel 2 de noche», se arma justo la contradicción del dueño: «¿no habíamos dicho que de noche no se calculaba?».
- POR QUÉ ES UN PROBLEMA: el reconocimiento de que son magnitudes distintas está en la ficha y en el texto, pero no en las tres vistas que se usan para comparar (galería, tabla, gráfico). Además «no hay detector» en la columna de nubes de noche se puede leer como «no hay medición».
- QUÉ HARÍA FALTA: rotular la magnitud de noche como temperatura de brillo en galería, tabla y gráfico, y decir en una frase visible arriba qué se calcula de noche y qué no.
- EVIDENCIA: `texto.txt` líneas 1, 101 a 147, 156 a 158; ficha 10-18 en `fichas.txt`.
- CONFIANZA: alta.
- GRAVEDAD: 4.

### C06. La página no dice cuándo empezó la lava ni cuánto avanzó, aunque los datos para responderlo existen
- DÓNDE: área «Zona de lava»; párrafo «Zona de lava»; no hay sección de resumen.
- QUÉ ENTENDÍ: que hay una zona caliente alargada al suroeste del cráter (`lava_map.png`), calculada con todas las noches juntas. No supe en qué noche apareció la cola ni si creció.
- POR QUÉ ES UN PROBLEMA: la pregunta central (¿emisión de lava y desde cuándo?) queda para que el lector la reconstruya. El archivo de datos que carga la página tiene el conteo de celdas calientes por noche (4 el 10-oct, 134 el 18-oct, 120 a 133 a fines de octubre, 186 a 187 el 11-12 nov, 228 el 27-nov, 192 el 28-nov), que muestra crecimiento, pero no se muestra. El texto solo dice «entre 120 y 228». No hay largo del flujo ni dirección escrita.
- QUÉ HARÍA FALTA: una línea de tiempo o tabla corta por noche con extensión de la zona caliente y primera noche en que aparece.
- EVIDENCIA: `lava_map.png`; galería 10-10, 10-18 y 11-27 (`part0.png`, `part1.png`, `fc_comp.png`); `datos.json`, `lava_criterio.por_noche` (dato no visible en la página).
- CONFIANZA: alta en que falta; media en la interpretación de crecimiento (no verifiqué el desplazamiento entre escenas L1GT).
- GRAVEDAD: 4.

### C07. La noche del 10-oct, posible inicio, queda ambigua: brillo claro en onda corta, pero solo +16 °C térmicos, al nivel del ruido de septiembre
- DÓNDE: galería y ficha 2026-10-10; gráfico modo recomendado.
- QUÉ ENTENDÍ: la imagen de onda corta muestra un punto brillante en el cráter y un punto rojo tenue al suroeste; la banda térmica da 16,2 °C sobre el entorno, menos que el día tranquilo del 15-sep (18,5 °C). Además el relieve da 5,8 °C por km, fuera del rango «6 a 10» que la página da para noches claras, y la ficha igual dice «como en una noche clara».
- POR QUÉ ES UN PROBLEMA: es la observación más importante para fechar el inicio y la página no la comenta. El lector que use solo el gráfico recomendado no la ve como inicio.
- QUÉ HARÍA FALTA: comentar explícitamente la noche del 10-oct como primera evidencia (o no) de actividad y cuál de los dos sensores manda.
- EVIDENCIA: `fc_comp.png` (izquierda); ficha 10-10 en `fichas.txt`: «Probablemente despejada: el terreno se enfría 5,8 °C por cada km»; ficha de noche nublada: «con cielo despejado baja de 6 a 10».
- CONFIANZA: alta en lo observado; la interpretación del punto suroeste como frente de lava es SOSPECHA.
- GRAVEDAD: 4.

### C08. Las noches del 4 y 20-nov: la imagen muestra calor y el número dice −8,8 y −5,2 °C; la página no dice qué concluir
- DÓNDE: galería y ficha 4-nov y 20-nov; párrafo «Nubes».
- QUÉ ENTENDÍ: la ficha dice que si el falso color muestra brillo «la nube era parcial o delgada». Bien, pero entonces: ¿hubo actividad esas noches? (sí, parece). ¿Y por qué la banda térmica no ve nada si la nube era delgada? No hay respuesta.
- POR QUÉ ES UN PROBLEMA: quien solo mire tabla o gráfico concluye «cráter frío»; quien mire la galería ve un cráter incandescente. Son las dos fuentes de la página en contradicción para la misma fecha, sin una conclusión escrita.
- QUÉ HARÍA FALTA: para estas noches, decir en la ficha y la tabla «actividad confirmada por onda corta; temperatura no utilizable».
- EVIDENCIA: `fc_2026-11-04.png` (brillo en el cráter) frente a `f_2026-11-04.png` (−8,8 °C, mapa uniforme); galería `part1.png`.
- CONFIANZA: alta.
- GRAVEDAD: 4.

### C09. No hay umbral visible de «esto es actividad» en la métrica recomendada
- DÓNDE: gráfico, modo «Cuánto más caliente que el entorno»; columna de la tabla con el mismo nombre.
- QUÉ ENTENDÍ: en septiembre sin actividad el cráter ya está 15 a 18 °C sobre el entorno de día y 8 a 10 de noche. No sé desde qué valor hablar de anomalía. El único umbral que aparece es 15 °C para la zona de lava, y el texto reconoce que sin actividad la celda más tibia de la ventana llegó a 15 °C de noche y 19 de día.
- POR QUÉ ES UN PROBLEMA: el 10-oct (16,2) y el 18-nov (25,4, en nube) quedan sin poder interpretarse.
- QUÉ HARÍA FALTA: marcar en el gráfico la banda de valores sin actividad (de día y de noche por separado).
- EVIDENCIA: `g3.png`; tabla filas 09-07 (15.3), 09-15 (18.5), 10-10 (16.2); texto «hasta 19 °C sobre la mediana en las dos pasadas de día despejadas ... y hasta 15 °C en las noches».
- CONFIANZA: alta.
- GRAVEDAD: 3.

### C10. El margen de error de día da falsa precisión, y de noche no hay ninguno
- DÓNDE: ficha, tabla «Margen de error ± °C», «Limitaciones conocidas».
- QUÉ ENTENDÍ: «91.5 °C (± 4.4 °C)» me sonó a temperatura de la lava medida con ±4 °C. Recién en «Limitaciones» dice que la celda de 100 m diluye un foco más chico. El 23-sep la ficha muestra «-53.2 °C (± 9.3 °C)», un margen para un número que es de la nube. De noche no hay cifra, solo «menor a la verdadera» y que la atmósfera mueve el valor «hacia abajo o hacia arriba».
- POR QUÉ ES UN PROBLEMA: la pregunta «cuánto confiar» no se puede responder para las noches, que son 23 de 33 pasadas, ni para comparar dos noches seguidas (27-nov 69,0 frente a 28-nov 53,9: ¿bajó la actividad?). Y la lava real está a cientos de grados: el lector sin teledetección puede creer que la lava está a 90 °C.
- QUÉ HARÍA FALTA: decir junto al número que es la temperatura promedio de una celda de 100 m, no de la lava, y dar un orden de magnitud de la variación entre noches sin cambio real.
- EVIDENCIA: fichas 09-23, 11-10, 11-27, 11-28 en `fichas.txt`; `texto.txt` líneas 204, 220, 247.
- CONFIANZA: alta.
- GRAVEDAD: 3.

### C11. «Celdas saturadas» se presenta como la señal de noche, pero la tabla no la calcula de noche
- DÓNDE: «Qué muestra el infrarrojo de onda corta de noche»; tabla y CSV, columna «Celdas saturadas».
- QUÉ ENTENDÍ: el texto dice que la saturación de las bandas de onda corta de noche aparece en la tabla como «celdas saturadas». En las filas de noche esa columna está vacía (CSV: campo vacío). Solo hay valores de día (0 a 8).
- POR QUÉ ES UN PROBLEMA: contradicción directa; además la onda corta de noche es la evidencia más limpia de lava (lo dice la propia página) y no tiene ningún número.
- QUÉ HARÍA FALTA: calcular la saturación también de noche o corregir la frase.
- EVIDENCIA: texto «en la tabla eso aparece como «celdas saturadas»»; `part2.png`; `tabla.csv` (`celdas_saturadas` vacío en todas las noches).
- CONFIANZA: alta.
- GRAVEDAD: 3.

### C12. «Zona de lava» se afirma como lava sin justificar que sea lava
- DÓNDE: selector de área y párrafo «Zona de lava».
- QUÉ ENTENDÍ: que la página da por confirmado un flujo de lava. El criterio es «más de 15 °C sobre su entorno en al menos 2 noches»; eso detecta calor, no tipo de material. El texto mismo admite «Es la zona caliente (cráter más flujo), no el borde exacto de la lava».
- POR QUÉ ES UN PROBLEMA: para un informe a la jefatura, «zona de lava» es una afirmación volcanológica; la página no muestra el argumento (forma alargada ladera abajo, brillo en onda corta, crecimiento en el tiempo) que la sostiene.
- QUÉ HARÍA FALTA: nombrarla «zona caliente» o escribir por qué se interpreta como lava.
- EVIDENCIA: `texto.txt` líneas 24 y 212; `lava_map.png`.
- CONFIANZA: media (es una crítica de redacción; la interpretación como lava puede ser correcta).
- GRAVEDAD: 3.

### C13. La noche del 27-nov el brillo de onda corta se extiende al norte del cráter, fuera del polígono, sin comentario
- DÓNDE: galería y falso color, 2026-11-27.
- QUÉ ENTENDÍ: aparece una mancha amarilla hacia el norte, además de la cola al suroeste. No sé si es un foco nuevo, luz dispersada por gases o desplazamiento de la escena.
- POR QUÉ ES UN PROBLEMA: podría ser un cambio de actividad importante y nada en la página lo menciona; el polígono del equipo no lo cubre y la zona de lava tampoco.
- QUÉ HARÍA FALTA: una nota en la ficha cuando el brillo sale del área analizada.
- EVIDENCIA: `fc_comp.png` (derecha); galería `part1.png`.
- CONFIANZA: alta en lo visto; la causa es SOSPECHA.
- GRAVEDAD: 3.

### C14. Cifras de noches que no cuadran entre párrafos: 23, 35, 12 y 20
- DÓNDE: «Nubes», «¿Resalta más el cráter sin sol?», «Temperatura de noche».
- QUÉ ENTENDÍ: arriba dice 23 pasadas de noche; «Nubes» habla de «las 35 escenas nocturnas» y de «12 noches claras» más 11 nubladas; «¿Resalta más...?» dice «las 20 noches despejadas» y «las 8 pasadas de día» (hay 10). Las 35 escenas se explican recién en el método (dos escenas vecinas por noche).
- POR QUÉ ES UN PROBLEMA: «20 noches despejadas» contradice «12 noches claras» y me hace dudar de toda la clasificación de nubes.
- QUÉ HARÍA FALTA: unificar los conteos o aclarar a qué conjunto se refiere cada uno.
- EVIDENCIA: `texto.txt` líneas 2, 210, 224, 233.
- CONFIANZA: alta.
- GRAVEDAD: 2.

### C15. La ficha de noche nublada describe el enfriamiento con signos y palabras que chocan
- DÓNDE: ficha de noches «Probablemente nublada».
- QUÉ ENTENDÍ: «el terreno casi no se enfría con la altura (-3,9 °C por km; con cielo despejado baja de 6 a 10)». Enfriarse 3,9 °C por km no es «casi no»; y el signo negativo junto a «baja de 6 a 10» positivo obliga a pensar. El 2-oct el valor es +2,9 (se calienta con la altura) y la frase es la misma.
- POR QUÉ ES UN PROBLEMA: el criterio es razonable, pero escrito así parece arbitrario.
- QUÉ HARÍA FALTA: usar el mismo signo y decir «se enfría menos de 5 °C por km» o «se calienta».
- EVIDENCIA: fichas 09-01, 11-04 en `fichas.txt`; `tabla.csv` gradiente 10-02 = 2.9.
- CONFIANZA: alta.
- GRAVEDAD: 2.

### C16. La página abre en el 10-nov, no en el dato más reciente
- DÓNDE: estado inicial del mapa y la ficha.
- QUÉ ENTENDÍ: al abrir vi «91.5 °C» y lo tomé como el estado actual; el último dato es el 28-nov (53,9 °C de brillo).
- POR QUÉ ES UN PROBLEMA: lo primero que se lee condiciona la respuesta a «cómo está hoy».
- QUÉ HARÍA FALTA: abrir en la última pasada utilizable o decir por qué se abre en esa fecha.
- EVIDENCIA: `part0.png`.
- CONFIANZA: alta.
- GRAVEDAD: 2.

### C17. Con la escala ajustada a cada fecha, el mismo color no es la misma temperatura entre fechas
- DÓNDE: «Escala de colores», casilla marcada por defecto.
- QUÉ ENTENDÍ: al pasar del 10-nov (−19 a 86 °C) al 4-nov (−32 a 73 °C) los colores cambian de significado; si comparo mapas a ojo me equivoco.
- POR QUÉ ES UN PROBLEMA: un geólogo compara mapas de fechas distintas como compara fotos.
- QUÉ HARÍA FALTA: advertirlo junto a la barra o dejar la escala fija por defecto.
- EVIDENCIA: `part0.png` y `f_2026-11-04.png` (valores «desde» y «hasta»).
- CONFIANZA: alta.
- GRAVEDAD: 2.

### C18. El CSV no trae la marca «máximo en nube» de los días
- DÓNDE: «Descargar la tabla (CSV)».
- QUÉ ENTENDÍ: el CSV marca las noches nubladas pero no los días con el máximo en nube (7-sep, 23-sep, 1-oct, 9-oct, 18-nov), que la galería sí marca.
- POR QUÉ ES UN PROBLEMA: quien filtre en Excel deja pasar el 26,2 °C del 18-nov como dato del suelo.
- QUÉ HARÍA FALTA: agregar esa columna al CSV y a la tabla.
- EVIDENCIA: encabezado de `tabla.csv`.
- CONFIANZA: alta.
- GRAVEDAD: 2.

## Lo que sí se entiende bien

- La ficha de cada fecha es lo más claro de la página: dice si es día o noche, la hora en Chile, «temperatura de brillo (sin corregir)» de noche, y en noches nubladas advierte que «un cráter frío esta noche no significa que la actividad paró».
- La galería es muy útil: color real de día y onda corta de noche permiten ver a simple vista nubes y lava. Con ella pude fechar el inicio mejor que con el gráfico.
- La explicación de por qué hay valores bajo cero (nieve, tope de nube, falta de corrección) es clara y responde directamente a una duda natural.
- La explicación de por qué USGS no corrige de noche, con fuente y sección, es convincente y entendible sin teledetección.
- La advertencia de que la sombra del detector de USGS no es nube (25-oct) evita una lectura errónea.
- Los días nublados con el máximo en nube se marcan bien en ficha, galería y gráfico.
- El criterio de nubes de noche por el relieve está explicado con su límite (inversión térmica) y su control independiente.
- El CSV trae la marca de noche probablemente nublada y el gradiente con la altura.
