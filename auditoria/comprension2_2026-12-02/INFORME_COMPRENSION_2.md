# Informe de comprensión 2: visor térmico Landsat de Nevados de Chillán

Revisor: geólogo vulcanólogo sin formación en teledetección, primera vez que abre la página.
Fecha de la revisión: 2026-12-02.
Página: https://mendozavolcanic.github.io/Chillan-Landsat-Termico/

## Qué versión revisé

- `git rev-parse HEAD` en `<proyecto>`: `6e6a13cb17e8c17cfe327475b6a77cd22ebac87f` (commit "Visor: dia hueco solo con nube sobre el area; areas en m2", 2026-12-02 18:29 -0300).
- Último commit del remoto (`gh api .../commits`): el mismo `6e6a13c`.
- Última compilación de GitHub Pages (`gh api .../pages/builds/latest`): commit `6e6a13c`, estado `built`, 2026-12-02 21:30:12 UTC.
- Bajé `index.html` y `datos.json` del sitio publicado: `datos.json` es idéntico bit a bit al del repositorio (sha1 `703a1713...`); `index.html` es idéntico salvo los saltos de línea (CRLF en el disco local, LF en el sitio; sha1 sin `\r` igual a `git show HEAD:docs/index.html`).
- **Conclusión: el sitio publicado coincide con HEAD.**

Método: Python + Playwright (Chromium) contra el sitio publicado, con clics reales, en 1920x1080, 1366x768 y celular 390x844 (modo móvil, táctil). Scripts en `<temporal> capturas en `...\comprension2\cap\`, archivos bajados en `...\comprension2\bajadas\`, textos extraídos en `...\comprension2\s1.json` a `s4.json`. No toqué el repositorio ni `tests/`.

---

## Mis respuestas al jefe, solo con la página

### (1) ¿Cómo evolucionó la actividad del cráter?

- **Septiembre, sin actividad térmica.** Con cielo despejado, el píxel más caliente del cráter quedó entre 7,7 y 18,5 °C sobre el entorno de 10 km (noches 8, 9, 16 y 17-sep: 7,7 a 10,0 °C; días 7 y 15-sep: 15,3 y 18,5 °C). El infrarrojo de onda corta de esas noches está negro.
- **Del 18-sep al 9-oct no se sabe nada:** las cuatro pasadas de día (23-sep, 1-oct, 9-oct) y las noches (24, 25-sep, 2, 3-oct) están nubladas.
- **10-oct (noche): primera señal.** El cráter queda 16,2 °C sobre el entorno (zona caliente de 4 celdas), y el infrarrojo de onda corta muestra un punto brillante en el cráter.
- **Desde el 17-oct, cráter claramente activo y estable en lo grueso hasta fines de noviembre:** en las pasadas despejadas el píxel máximo queda 54 a 95 °C sobre el entorno (día 17-oct 77,1; 25-oct 73,3; 2-nov 94,5; 10-nov 85,8; noches 18-oct 86,1; 26/27-oct 65,6 y 77,4; 11/12-nov 79,2 y 79,3; 27-nov 69,2; 28-nov 54,3).
- **El 28-nov baja a 54 °C**, pero es una escena preliminar de USGS y la noche anterior marcaba 69 °C; no lo interpretaría como enfriamiento sin otra pasada.

### (2) ¿Hubo emisión de lava, desde cuándo y cuánto creció?

- **Sí, según la página:** la "zona caliente" nocturna se alarga hacia el SW desde el cráter, y el infrarrojo de onda corta muestra una franja incandescente en esa dirección.
- **Desde cuándo:** la página no separa el inicio del calor en el cráter del inicio del flujo. Lo que yo veo: el 10-oct hay brillo en el cráter y una cola tenue hacia el SW en onda corta; el 18-oct la franja SW ya es clara (134 celdas calientes). La página dice que "el inicio" quedó entre el 17-sep y el 10-oct. Para la lava yo diría "entre el 10 y el 18-oct, probablemente ya iniciándose el 10-oct", y para el calor en el cráter "entre el 17-sep y el 10-oct".
- **Cuánto creció:** celdas de la ventana de 10 km sobre 15 °C de anomalía nocturna: 18-oct 134 (120.600 m²); 26 y 27-oct 120 y 133; 11 y 12-nov 186 y 187 (unos 168.000 m²); 27-nov 228 (205.200 m²); 28-nov 192 (172.800 m²). Es decir, de unos 0,12 a unos 0,2 km² en un mes y medio. La página advierte que eso sobreestima la lava (celda térmica de 100 m) e incluye el cráter. No da el largo del flujo ni el avance del frente.

### (3) ¿Qué noches o días no sirven y por qué?

- **Días con nube sobre el cráter (la temperatura es del tope de la nube o está atenuada):** 23-sep (100 % nube, -53 °C), 1-oct (100 %, -44 °C), 9-oct (100 %, -8,6 °C), 18-nov (82 % nube, 26 °C atenuado; se ve la nube en color real).
- **Noches probablemente nubladas (el terreno no se enfría con la altura):** 1-sep, 24 y 25-sep, 2, 3, 11 y 19-oct, 3, 4, 19 y 20-nov. En 4 y 20-nov (y algo en 3 y 19-nov) el infrarrojo de onda corta igual muestra brillo, o sea, el cráter seguía activo bajo nube delgada.
- **Dudosas:** 7-sep (USGS marca nube o borde en la celda más caliente; en color real no veo nube, la página dice que entonces vale) y 28-nov (preliminar).
- Útiles: 18 de 33 (6 de día y 12 de noche), que es lo que cuenta el selector "Solo las despejadas".

### (4) ¿Cuánto confiar en cada número?

- **Máximo de día:** USGS da ±4,4 a ±6,8 °C en días despejados (±8,6 a ±9,3 en los nublados, donde no tiene sentido). Es la temperatura media de una celda de 100 m, no de la lava.
- **Máximo de noche:** es temperatura de brillo, sin corrección atmosférica ni de emisividad; la página dice que subestima la temperatura real "por definición", pero no da cuánto, y no hay margen de error. Sirve para comparar noches entre sí, no con el día.
- **"Más caliente que el entorno":** lo más comparable entre fechas. Ruido sin actividad: hasta unos 19 °C de día y 11 °C de noche, según la propia página.
- **Zona caliente (m²):** sobreestima la lava (resolución de 100 m) y varía 10 a 15 % entre noches consecutivas (120 contra 133; 228 contra 192), así que diferencias menores a eso no las interpretaría.
- **Clasificación de nubes:** de día depende del detector de USGS, que la página reconoce que se equivoca sobre volcanes (sombra en la lava, posible nube en la pluma). De noche es una inferencia por el relieve, sin detector; el 10-oct quedó justo en el límite (5,8 °C/km).
- **Ubicación de noche:** puede estar corrida hasta unos 30 m (una celda).

### (5) Excel con solo las pasadas útiles

Bajé, con el polígono del cráter y "Solo las despejadas (sin nube sobre el cráter)", el archivo
`<temporal>
(18 filas, separado por punto y coma, coma decimal, con BOM). Para mi gráfico usaría `sobre_entorno_c` separando día y noche con la columna `pasada`. Ojo: incluye el 7-sep con `dia_maximo_en_nube = si` y mezcla en `tmax_c` temperatura de superficie (día) y de brillo (noche) (ver D04 y D05).

---

## Hallazgos, ordenados por gravedad

### D01. Con un área dibujada, el día nublado 18-nov vuelve a unirse a la curva y simula una caída de actividad
- **DÓNDE:** gráfico "Temperatura en el área", vistas "Máximo y promedio" y "Cuánto más caliente que el entorno"; área "Dibujada por ti" (rectángulo de 900 celdas sobre la parte alta del flujo, al SW del cráter); fecha 18-nov día; 1920x1080. También en la descarga "Solo las despejadas".
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el 18-nov aparece como punto lleno, unido a la línea naranja, bajando de 33,6 °C sobre el entorno (10-nov) a 18,1 °C. Leído sin más: "el flujo se enfrió a mediados de noviembre". Pero en "Color real" con "Marcar nubes detectadas" el 18-nov tiene nube sobre toda la mitad oriental de la ventana y borde de nube justo en el costado de mi rectángulo, y la ficha dice que la celda más caliente está marcada como nube o borde.
- **POR QUÉ ES UN PROBLEMA:** es exactamente el error que el dueño corrigió para el polígono del cráter (una pasada con nubes unida a la curva que parece apagar la actividad). La regla del hueco exige que la nube cubra al menos la mitad del área elegida; en un área dibujada al lado de la nube (16 % nube, 22 % borde) la regla no se cumple y el punto pasa como válido, aunque la celda máxima esté marcada. Además entra en "Solo las despejadas" (19 pasadas con mi área, contra 18 con el cráter).
- **QUÉ HARÍA FALTA:** que una pasada cuya celda más caliente está marcada como nube o borde no se una a la curva ni cuente como despejada sin que alguien lo confirme, sea cual sea el área.
- **EVIDENCIA:** `cap\1920_graf_manual_anom.png` (punto lleno del 18-nov unido a la curva); `cap\1920_manual_18nov_rgbnube.png`; ficha copiada: "USGS marca nube o borde de nube en la celda más caliente, pero la nube cubre poco del área (nube 16 %, borde 22 %). Si en «Color real» no se ve nube, el máximo vale."; fila del archivo `bajadas\manual_despejadas_excel.csv`: `2026-11-18;dia;...;18,9;5,9;2,04;900;0,8;18,1;16;22;...;si` (entra en "despejadas" con `dia_maximo_en_nube = si`).
- **CONFIANZA:** alta en lo que muestra la página; media en que el valor del 18-nov esté atenuado (en "Color real" ampliado no logro decidir a simple vista si hay velo sobre mi rectángulo, `cap\zoom_manual_18nov_rgb.png`).
- **GRAVEDAD:** 5

### D02. Las líneas cruzan un mes sin datos y dibujan un calentamiento gradual que nadie midió
- **DÓNDE:** gráfico "Temperatura en el área", todas las vistas, sobre todo la "recomendada" (cuánto más caliente que el entorno); polígono del cráter; 1920x1080 y 1366x768.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** la línea naranja de día va recta desde el 15-sep (18,5 °C) hasta el 17-oct (77,1 °C) y pasa por unos 45 °C a comienzos de octubre. La línea azul de noche sube del 17-sep al 10-oct y de ahí al 18-oct. Mi primera lectura fue "el cráter se fue calentando de a poco durante fines de septiembre y octubre".
- **POR QUÉ ES UN PROBLEMA:** entre el 15-sep y el 17-oct todas las pasadas de día están nubladas (23-sep, 1-oct, 9-oct) y las noches entre el 18-sep y el 9-oct también. La página misma dice que el inicio no se puede precisar más con Landsat. La rampa sugiere un calentamiento progresivo, que es una interpretación volcanológica (intrusión lenta contra apertura brusca) que los datos no sostienen.
- **QUÉ HARÍA FALTA:** que la línea se corte, o se marque distinto, donde hay huecos largos sin pasadas útiles.
- **EVIDENCIA:** `cap\1920_graf_anom.png`, `cap\1920_graf_ambas.png`, `cap\1366_graf.png`; tabla: 23-sep, 1-oct y 9-oct con 100 % de nube sobre el área.
- **CONFIANZA:** alta
- **GRAVEDAD:** 4

### D03. "El inicio" de la lava queda mezclado con el inicio del calor en el cráter
- **DÓNDE:** texto "Zona caliente (lava)", sección "Cómo leer esto"; galería y mapa en "Falso color infrarrojo" para 10, 17 y 18-oct; 1920x1080.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el texto dice que "el inicio quedó entre el 17-sep ... y el 10-oct". No me queda claro si es el inicio del calor en el cráter o de la emisión de lava. El 10-oct la zona caliente son 4 celdas en el cráter (3.600 m²); la franja hacia el SW, que es lo que yo llamaría flujo, aparece clara recién el 18-oct (134 celdas) y apenas insinuada el 10-oct.
- **POR QUÉ ES UN PROBLEMA:** el jefe pregunta desde cuándo hay lava. Si respondo "desde antes del 10-oct" por lo que dice la página, puedo estar adelantando la efusión una semana o más; si el 10-oct ya había una cola SW, el dato es otro. La página no responde la pregunta que más le importa a un vulcanólogo: cuándo salió lava del cráter.
- **QUÉ HARÍA FALTA:** decir por separado desde cuándo hay anomalía en el cráter y desde cuándo hay calor fuera del cráter (flujo), con la pasada que lo muestra.
- **EVIDENCIA:** texto copiado: "10-oct, 4 (primera señal, débil: ...); 18-oct, 134 (120.600 m²) ... el inicio quedó entre el 17-sep (última noche despejada sin calor) y el 10-oct"; `cap\swir_comparado.png` (de izquierda a derecha 10-oct noche, 17-oct día, 18-oct noche, 4-nov noche, 28-nov noche), donde el 10-oct muestra punto brillante con una cola rojiza tenue y el 18-oct una franja más marcada.
- **CONFIANZA:** media (la cola del 10-oct es tenue y la juzgo a ojo)
- **GRAVEDAD:** 4

### D04. "Solo las despejadas" incluye pasadas con nube sobre el cráter, y el archivo no permite reproducir la regla del gráfico
- **DÓNDE:** bloque "Descargar los datos", opción "Solo las despejadas (sin nube sobre el cráter)", botón "Descargar para Excel"; polígono del cráter; 1920x1080.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** esperaba 18 filas sin nube. Vienen 18 filas, pero el 7-sep tiene `nube_pct 20`, `borde_nube_pct 50` y `dia_maximo_en_nube = si`, y el 2-nov tiene `nube_pct 23`, `borde_nube_pct 58`. Leyendo solo el archivo, la columna me dice que el máximo del 7-sep estaba en nube y a la vez el archivo dice que es una pasada despejada. Al revés, en "Todas" el 18-nov también tiene `dia_maximo_en_nube = si`, igual que el 7-sep, pero uno es válido para la página y el otro no.
- **POR QUÉ ES UN PROBLEMA:** la tarea (5) es justamente graficar solo lo útil fuera de la página. Con el archivo no puedo saber qué criterio usó el gráfico (celda marcada y nube en al menos la mitad del área) porque ninguna columna lo trae; y el nombre de la opción ("sin nube sobre el cráter") es literalmente falso para el 7-sep y el 2-nov.
- **QUÉ HARÍA FALTA:** una columna que diga si la pasada es útil según el mismo criterio del gráfico, y un nombre de opción que diga lo que de verdad filtra.
- **EVIDENCIA:** `bajadas\chillan_landsat_enviada_despejadas_excel.csv`, primera fila de datos: `2026-09-07;dia;...;11,1;6,2;0,09;113;-4,2;15,3;20;50;35;39;38;0;0,94;;;si`; fila 2-nov: `...;95,0;4,8;30,51;113;0,5;94,5;23;58;2;77;0;8;17,94;;;no`; en `bajadas\chillan_landsat_enviada_todas_excel.csv`, 18-nov: `...;26,2;5,7;6,20;113;0,8;25,4;82;18;...;si`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 3

### D05. En el archivo, la temperatura de día y la de brillo de noche van en la misma columna
- **DÓNDE:** archivos de "Descargar para Excel" y "Descargar CSV"; columnas `tmax_c`, `tmed_c`.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** al abrir el archivo, `tmax_c` parece una sola variable. Solo la columna `producto` ("L2 temperatura de superficie" o "L1 temperatura de brillo") avisa que no son lo mismo. El encabezado del archivo no lo dice.
- **POR QUÉ ES UN PROBLEMA:** la página insiste en que día y noche no se comparan en grados, pero esa advertencia no viaja con los datos. Quien hace su propio gráfico con `tmax_c` vuelve a mezclar ambos.
- **QUÉ HARÍA FALTA:** que el nombre de la columna o la línea de encabezado del archivo diga que de noche es temperatura de brillo y que se compare `sobre_entorno_c`.
- **EVIDENCIA:** encabezado del archivo: `fecha;pasada;hora_utc;satelite;origen;producto;nivel;escena;tmax_c;margen_error_c;...`; primera línea: "Nevados de Chillan, Landsat 8/9 banda 10. Area: enviada, 113 celdas de 30 m. ..." sin mención de brillo.
- **CONFIANZA:** alta
- **GRAVEDAD:** 3

### D06. El crecimiento de la zona caliente no tiene ni gráfico, ni columna en la tabla, ni columna en el archivo
- **DÓNDE:** gráfico, tabla, descarga; dato solo en la ficha de cada noche y en un párrafo de "Cómo leer esto".
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** para responder "cuánto creció la lava" tuve que hacer clic noche por noche en la ficha ("zona caliente: 134 celdas, 120.600 m²") o buscar la lista dentro de un párrafo largo. El Excel no trae esas celdas.
- **POR QUÉ ES UN PROBLEMA:** es la pregunta (2), la más importante para la alerta, y es la que peor se responde con la página. Además el área "Zona caliente de noche" es fija (la unión de las noches), así que elegirla no muestra el crecimiento.
- **QUÉ HARÍA FALTA:** mostrar el área caliente por noche como serie (gráfico o columna) e incluirla en la descarga.
- **EVIDENCIA:** columnas del archivo (24, ninguna de zona caliente); fichas copiadas en `s1.json` ("zona caliente: 228 celdas, 205.200 m²" el 27-nov); texto: "Cómo evolucionó, contando las celdas ... 18-oct, 134 ...; 27-nov, 228 (205.200 m²); 28-nov, 192".
- **CONFIANZA:** alta
- **GRAVEDAD:** 3

### D07. El polígono "Zona caliente de noche" es más chico que la zona caliente del 27-nov y deja calor afuera
- **DÓNDE:** área "Zona caliente de noche (cráter y lava)"; 27-nov noche, "Temperatura" y "Falso color infrarrojo"; 1920x1080.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el área elegida tiene 216 celdas (194.400 m²), pero la ficha del 27-nov dice "zona caliente: 228 celdas, 205.200 m²". En onda corta se ve brillo fuera del contorno verde: al norte del cráter y más allá de la punta SW.
- **POR QUÉ ES UN PROBLEMA:** el nombre invita a usarla como "el flujo de lava"; si el flujo avanzó al final del período, ese avance queda fuera del promedio y del máximo de esa área, justo lo que se quiere seguir. Tampoco se explica qué es el brillo al norte.
- **QUÉ HARÍA FALTA:** decir que el contorno es la unión de al menos dos noches y que puede no contener la última extensión, o mostrar la extensión de cada noche.
- **EVIDENCIA:** `cap\1920_lava_swir_2026-11-27.png`, `cap\1920_lava_2026-11-27.png`; texto del panel: "216 celdas de 30 × 30 m = 194.400 m²."
- **CONFIANZA:** alta en la diferencia de celdas y en el brillo fuera del contorno; SOSPECHA sobre qué es el brillo al norte (no lo pude verificar).
- **GRAVEDAD:** 3

### D08. La baja del 28-nov cierra el gráfico sin ninguna referencia de cuánto varía una noche de otra
- **DÓNDE:** gráfico (último punto, que además es la fecha seleccionada al abrir y se dibuja más grande); ficha del 28-nov.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el gráfico termina en una caída de 69 a 54 °C sobre el entorno y la zona caliente baja de 228 a 192 celdas. Lo primero que pensé fue "la actividad está bajando". Solo la ficha dice "preliminar", y el texto "Día y noche no se comparan" lo menciona de pasada.
- **POR QUÉ ES UN PROBLEMA:** en noches consecutivas sin cambio volcánico esperable la página misma muestra diferencias de 10 °C (26-oct 65,6 contra 27-oct 77,4) y 15 °C (27 contra 28-nov). Sin esa referencia, el último punto se lee como tendencia, y es el más visible de la página.
- **QUÉ HARÍA FALTA:** marcar en el gráfico las pasadas preliminares y dar una idea de la variación normal entre noches seguidas.
- **EVIDENCIA:** `cap\1920_graf_anom.png`; tabla: 26-oct 65.6, 27-oct 77.4, 27-nov 69.2, 28-nov 54.3; fichas: 27-nov "228 celdas", 28-nov "192 celdas" y "· preliminar".
- **CONFIANZA:** alta en lo que se ve; SOSPECHA en la causa de la baja (no se puede saber con la página).
- **GRAVEDAD:** 3

### D09. La señal del 10-oct se describe como débil, pero el infrarrojo de onda corta la muestra clara, y esa noche quedó en el límite del criterio de nubes
- **DÓNDE:** texto "Zona caliente (lava)"; galería y mapa del 10-oct noche; ficha del 10-oct.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el texto dice "primera señal, débil: el cráter queda solo 16 °C sobre el entorno, en el límite de lo que se ve sin actividad". Pero la miniatura y el mapa en onda corta muestran un punto incandescente nítido, como en noches de plena actividad. La ficha dice "se enfría 5,8 °C/km", que es justo el valor más bajo del rango "despejada: 5,8 a 9,6".
- **POR QUÉ ES UN PROBLEMA:** si leo solo el texto, dudo de que el 10-oct haya actividad; si miro la imagen, no hay duda. Que la noche esté en el borde del criterio de nubes sugiere que la banda térmica pudo estar atenuada, y entonces "débil" sería un efecto de la nube y no del volcán.
- **QUÉ HARÍA FALTA:** que el texto del 10-oct cite también la onda corta y advierta que esa noche está en el límite del criterio de nubes.
- **EVIDENCIA:** `cap\1920_swir_2026-10-10.png`, `cap\swir_comparado.png` (primer panel), galería en `cap\1920_full_0.png`; ficha: "✓ Probablemente despejada (se enfría 5,8 °C/km con la altura) · zona caliente: 4 celdas, 3.600 m²".
- **CONFIANZA:** alta en la contradicción; SOSPECHA en que la banda térmica estuviera atenuada.
- **GRAVEDAD:** 3

### D10. La tabla no dice qué filas no sirven; los valores nublados se leen igual que los buenos
- **DÓNDE:** "Tabla de todas las pasadas"; columnas "Máximo" y "Más caliente que el entorno"; 1920x1080.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el 18-nov dice 25,4 °C sobre el entorno y el 23-sep 4,5 °C, con el mismo formato que el 17-oct. Para saber si sirven tengo que cruzar la columna de nubes (de día, por porcentaje) o "probable nube" (de noche), y aplicar yo la regla del gráfico.
- **POR QUÉ ES UN PROBLEMA:** un lector que solo mira la tabla puede tomar el 18-nov (25 °C, sobre el ruido de septiembre) como actividad débil, o el 23-sep como dato. El gráfico ya distingue las pasadas con nubes; la tabla no.
- **QUÉ HARÍA FALTA:** marcar en la tabla las mismas pasadas que el gráfico dibuja huecas.
- **EVIDENCIA:** filas copiadas en `s1.json`: `2026-11-18 | día 14:34 | equipo | 26.2 | 5.7 | 6.2 | 0.8 | 25.4 | 82% ...`, `2026-09-23 | ... | -53.2 | 9.3 | -53.8 | -57.7 | 4.5 | 100% ...`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 3

### D11. En celular no hay mapa
- **DÓNDE:** toda la parte superior; 390x844, modo móvil.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** al abrir veo el título, la ficha y los controles, pero no el mapa. El botón "Color real" aparece flotando encima del texto de la ficha. La página se ensancha a 980 px por la tabla y queda medio vacía a la derecha.
- **POR QUÉ ES UN PROBLEMA:** las instrucciones dicen "usa ⬟ o ■ a la izquierda del mapa", "revisa «Color real»", "pasa el mouse por el mapa": nada de eso se puede hacer. En terreno o en una reunión, con el celular, no puedo verificar nubes ni dibujar un área.
- **QUÉ HARÍA FALTA:** que en pantallas angostas el mapa se apile con un alto visible y la tabla tenga su propio desplazamiento horizontal.
- **EVIDENCIA:** `cap\movil_inicio.png`; medido con Playwright: `#mapa` ancho 0, `window.innerWidth` 980, tabla de 962 px.
- **CONFIANZA:** alta
- **GRAVEDAD:** 3

### D12. "Marcar nubes detectadas" pinta toda la escena del 7-sep como nubes altas, sin explicación
- **DÓNDE:** casilla "Marcar nubes detectadas", 7-sep día, "Color real"; 1920x1080.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** toda la ventana de 10 km queda celeste (leyenda: "nubes altas delgadas"). Sin la marca, en color real se ve nieve limpia. La tabla dice 35 % de nubes altas sobre el área y 0,94 % de nubes en la imagen completa.
- **POR QUÉ ES UN PROBLEMA:** no sé si creerle a la capa (todo cubierto de cirros que atenúan el térmico) o al color real y a la cifra de escena (despejado). La página explica la sombra y el borde de nube, pero no qué hacer con las nubes altas, y el 7-sep es una de las pasadas que fijan el ruido "sin actividad" de septiembre.
- **QUÉ HARÍA FALTA:** decir si las nubes altas marcadas afectan el máximo y cómo se trataron.
- **EVIDENCIA:** `cap\1920_rgbnube_2026-09-07.png` frente a `cap\1920_rgb_2026-09-07.png`; fila de la tabla: `2026-09-07 | día | ... | 20% | 50% | 35% | 39% | 38% | 0 | 0.94%`.
- **CONFIANZA:** alta en lo que se ve; SOSPECHA en el efecto real sobre la temperatura.
- **GRAVEDAD:** 3

### D13. No hay cifra de incertidumbre para la noche ni para el área caliente
- **DÓNDE:** ficha, tabla ("Margen de error"), textos "Temperatura de brillo" y "Limitaciones conocidas".
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** de día hay ±4,4 a ±9,3 °C. De noche la columna queda vacía y el texto dice que la temperatura de brillo es menor que la real "por definición" y que "no es una cifra medida en este visor". Para el área caliente solo se dice que "sale más ancho que la lava real".
- **POR QUÉ ES UN PROBLEMA:** la tarea (4) pide cuánto confiar en cada número y la página responde cualitativamente justo para los dos números que más uso (noches y área). No puedo decirle al jefe si 205.200 m² es "más o menos 20 %" o "el doble".
- **QUÉ HARÍA FALTA:** un orden de magnitud, aunque sea aproximado y con su fuente, del sesgo nocturno y de la sobreestimación del área.
- **EVIDENCIA:** texto copiado: "suponer que es perfecta da una temperatura menor a la verdadera: eso sale de la propia definición, no es una cifra medida en este visor"; "El contorno sale más ancho que la lava real, porque el sensor de temperatura ve en píxeles de 100 m."
- **CONFIANZA:** alta
- **GRAVEDAD:** 3

### D14. El 7-sep recibe cuatro mensajes distintos según dónde se mire
- **DÓNDE:** galería, gráfico, ficha y descarga, 7-sep día.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** la galería dice "máximo en nube" (sin color de aviso); el gráfico lo dibuja lleno y unido; la ficha dice "Si en «Color real» no se ve nube, el máximo vale"; el Excel lo pone como despejado pero con `dia_maximo_en_nube = si`.
- **POR QUÉ ES UN PROBLEMA:** el 7-sep fija parte del ruido "sin actividad" (15,3 °C sobre el entorno). Con "Excluir celdas con nube" y la zona caliente como área, ese máximo baja de 11,1 a -0,1 °C y la anomalía de 15,3 a 4,1, o sea, el máximo del 7-sep sí estaba en una celda marcada.
- **QUÉ HARÍA FALTA:** el mismo veredicto en las cuatro vistas.
- **EVIDENCIA:** `s1.json` galería: "2026-09-07 día / color real / máximo 11.1 °C · nube 20%, borde 50%, máximo en nube"; `s2.json` tabla con exclusión: `2026-09-07 | día 14:34 | descargada, día | -0.1 | 6.3 | -9.4 | -4.2 | 4.1 | ...`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 2

### D15. El gráfico de nubes muestra 81 % el día del máximo de todo el período
- **DÓNDE:** gráfico "Nubes sobre el área", 2-nov (y 70 % el 7-sep); 1920x1080.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el 2-nov, día del máximo (95 °C), la barra dice 81 %. Pensé que ese 95 °C estaba bajo nube. La ficha aclara que la celda más caliente está despejada; la barra suma nube (23 %) y borde (58 %).
- **POR QUÉ ES UN PROBLEMA:** el número grande del gráfico de nubes es el que se ve primero y contradice, a primera vista, el punto lleno del gráfico de temperatura.
- **QUÉ HARÍA FALTA:** que el gráfico de nubes indique, para cada día, si la celda más caliente estaba despejada.
- **EVIDENCIA:** `cap\1920_full_1.png` (barra "81%" el 2-nov); ficha: "✓ La celda más caliente está despejada (nube 23 %, borde 58 %; el promedio puede estar afectado)".
- **CONFIANZA:** alta
- **GRAVEDAD:** 2

### D16. Fechas del eje en mes-día ("10-01", "11-01")
- **DÓNDE:** eje horizontal de ambos gráficos.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** en Chile "10-01" se lee como 10 de enero. Solo "09-15" y "11-15" me hicieron entender que era mes-día.
- **POR QUÉ ES UN PROBLEMA:** confusión de fechas en la pregunta "desde cuándo".
- **QUÉ HARÍA FALTA:** fechas como "1-oct", que es como las escribe el resto de la página.
- **EVIDENCIA:** `cap\1920_graf_ambas.png`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 2

### D17. La ficha da "zona caliente" con cualquier área, sin decir que es de toda la ventana de 10 km
- **DÓNDE:** ficha de noches despejadas, con área dibujada.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** con mi rectángulo de 900 celdas la ficha del 28-nov dice "zona caliente: 192 celdas, 172.800 m²". Pensé que eran 192 de mis 900.
- **POR QUÉ ES UN PROBLEMA:** se puede atribuir a un sector del flujo un área que es del conjunto.
- **QUÉ HARÍA FALTA:** que la ficha diga "en la ventana de 10 km".
- **EVIDENCIA:** `s3.json`, `ficha_manual`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 2

### D18. En "Temperatura", un día cubierto parece mostrar el terreno
- **DÓNDE:** capa "Temperatura", 23-sep día (100 % nube), intensidad 0,85 por defecto, escala ajustada a la fecha.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el mapa se ve morado con todo el relieve del volcán dibujado, como si el satélite hubiera visto el suelo. Es el mapa de fondo que se trasluce bajo una nube pareja. La escala pasa a -83 a 22 °C sin que nada lo destaque.
- **POR QUÉ ES UN PROBLEMA:** a primera vista no se distingue un día cubierto de uno despejado en la capa principal; hay que leer la ficha.
- **QUÉ HARÍA FALTA:** un aviso sobre el mapa cuando la pasada se considera nublada.
- **EVIDENCIA:** `cap\1920_temp_2026-09-23.png`; salida del script: "2026-09-23 -83 °C -30.5 °C 22 °C".
- **CONFIANZA:** media (deduzco que el relieve es del mapa de fondo por la transparencia)
- **GRAVEDAD:** 2

### D19. En celular el gráfico es ilegible
- **DÓNDE:** gráficos de temperatura y nubes; 390x844.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el dibujo se comprime a lo ancho: la leyenda y las fechas no se leen y los puntos se ven como óvalos.
- **POR QUÉ ES UN PROBLEMA:** la diferencia entre punto lleno y hueco, que es lo que separa dato de nube, no se distingue.
- **QUÉ HARÍA FALTA:** que el gráfico se redibuje al ancho real de la pantalla.
- **EVIDENCIA:** `cap\movil_full_c.png`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 2

### D20. Textos largos y repetidos
- **DÓNDE:** párrafo "Qué es cada punto" (sobre el gráfico), párrafo "Nubes", sección "Por qué las imágenes de noche son distintas".
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** la temperatura de brillo se explica tres veces (sobre el gráfico, en la ficha con texto emergente y en la sección `#brillo`). El párrafo "Nubes" ocupa unas 7 líneas a 1920 px y mezcla día, sombra, noche, control independiente e inversión térmica. Las respuestas que busco (qué fechas no sirven, desde cuándo hay lava) están enterradas ahí.
- **POR QUÉ ES UN PROBLEMA:** me trabé buscando la lista de celdas calientes dentro del párrafo "Zona caliente"; un lector apurado no llega.
- **QUÉ HARÍA FALTA:** un resumen corto arriba con las conclusiones y las fechas no útiles, y dejar el detalle abajo una sola vez.
- **EVIDENCIA:** `cap\1920_full_1.png`, `cap\1920_full_3.png`; texto completo en `s1.json` (`body`).
- **CONFIANZA:** alta
- **GRAVEDAD:** 1

### D21. Coma y punto decimal mezclados
- **DÓNDE:** ficha (coma: "11,1 °C") frente a tabla y galería (punto: "11.1 °C").
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** nada grave, pero en una misma pantalla conviven ambos.
- **POR QUÉ ES UN PROBLEMA:** al copiar de la tabla a una planilla con configuración chilena, el punto se interpreta como miles o texto.
- **QUÉ HARÍA FALTA:** usar coma decimal en toda la página.
- **EVIDENCIA:** `s1.json`: ficha "Máximo: 11,1 °C ± 6,2", galería "máximo 11.1 °C", tabla "11.1".
- **CONFIANZA:** alta
- **GRAVEDAD:** 1

### D22. Enlaces que dicen un archivo y llevan a una carpeta
- **DÓNDE:** "Por qué el resultado es confiable", textos "auditoria/RESPUESTA.md" y "auditoria/uso_2026-12-02/RESPUESTA_USO.md".
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** el texto nombra el archivo, pero el enlace abre la carpeta (`/tree/main/auditoria` y `/tree/main/auditoria/uso_2026-12-02`). Los archivos existen en HEAD.
- **POR QUÉ ES UN PROBLEMA:** un clic más y un listado que no se esperaba.
- **QUÉ HARÍA FALTA:** que el enlace apunte al archivo nombrado.
- **EVIDENCIA:** `href` en `pub_index.html`; `git ls-tree` muestra `auditoria/RESPUESTA.md` y `auditoria/uso_2026-12-02/RESPUESTA_USO.md`. Todos los enlaces de GitHub y DOI respondieron 200; los de usgs.gov respondieron 403 a mi cliente automático, así que no pude comprobarlos (no lo cuento como hallazgo).
- **CONFIANZA:** alta
- **GRAVEDAD:** 1

### D23. Detalles numéricos sin explicar en el lugar donde aparecen
- **DÓNDE:** párrafo "Nubes" y lista de controles.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** (a) "su máscara viene vacía en las 35 escenas nocturnas", pero arriba dice 23 pasadas de noche; la razón (noches con dos escenas vecinas) recién aparece en el paso 3 del método. (b) El control independiente compara "la temperatura de día del 18-nov" con `NChillan_LST_Celsius_20261119.tif`, sin explicar por qué el archivo dice 19.
- **POR QUÉ ES UN PROBLEMA:** al leer pensé que faltaban 12 noches, y que el control podía ser de otra fecha.
- **QUÉ HARÍA FALTA:** aclararlo en la misma frase.
- **EVIDENCIA:** textos copiados en `s1.json` (`body`).
- **CONFIANZA:** alta
- **GRAVEDAD:** 1

### D24. Explicaciones solo en texto emergente, y controles pensados para mouse
- **DÓNDE:** "Ajustar a cada fecha ⓘ", enlace "(de brillo)" de la ficha, "Pasa el mouse por el mapa", deslizador de fechas.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** que la escala automática hace que un mismo color no sea la misma temperatura entre fechas solo se ve al dejar el mouse sobre ⓘ. En celular no hay forma de verlo. El deslizador no dice qué fecha va a mostrar hasta soltarlo.
- **POR QUÉ ES UN PROBLEMA:** comparar colores del mapa entre fechas con la escala automática (que viene marcada) induce a error, y la advertencia está escondida.
- **QUÉ HARÍA FALTA:** dejar la advertencia visible junto a la escala.
- **EVIDENCIA:** atributo `title` leído: "Desde 25 °C bajo el entorno hasta 80 °C sobre él. Así, un mismo color no es la misma temperatura en dos fechas: ..."; `#sl` sin `aria-label` ni `title`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 1

### D25. El encabezado del archivo dice "sin nube sobre el cráter" aunque el área sea otra, y la descarga aparece antes que los datos
- **DÓNDE:** primera línea del Excel con área dibujada; orden de las secciones.
- **QUÉ ENTENDÍ / QUÉ ME CONFUNDIÓ:** con mi rectángulo, el archivo dice "Pasadas: Solo las despejadas (sin nube sobre el cráter)". Además el bloque "Descargar los datos" está antes de la galería, el gráfico y la tabla, o sea, antes de que uno sepa qué está bajando.
- **POR QUÉ ES UN PROBLEMA:** menor; el archivo describe mal su propio filtro.
- **QUÉ HARÍA FALTA:** que el texto de la opción se refiera al área elegida, y poner la descarga después de la tabla.
- **EVIDENCIA:** `bajadas\chillan_landsat_manual_despejadas_noche_excel.csv` y `bajadas\manual_despejadas_excel.csv`, primera línea; `cap\1920_inicio.png`.
- **CONFIANZA:** alta
- **GRAVEDAD:** 1

---

## Lo que sí se entiende bien

- **El arreglo principal funciona con el polígono del cráter:** las 11 noches probablemente nubladas y los 4 días cubiertos se dibujan huecos y sin unir; la curva ya no "se apaga" en noviembre. La casilla que manda las pasadas con nubes a una franja aparte también funciona.
- **La ficha es clara y corta:** fecha, hora UTC con "≈ medianoche en Chile", satélite, origen, "preliminar" cuando corresponde, máximo con su margen, y un veredicto de nubes en verde o naranjo con la razón ("se enfría solo 3,0 °C/km ... despejada: 5,8 a 9,6").
- **El criterio de nubes de noche por el relieve** está bien explicado y se puede comprobar en la galería: las noches marcadas como nubladas casi no superan al entorno (3,2 °C o menos) y, cuando el infrarrojo de onda corta igual brilla (4 y 20-nov), el texto lo dice.
- **La galería es lo más útil para un geólogo:** en una sola vista se ve el antes (septiembre negro), el punto incandescente del 10-oct, la franja SW desde el 18-oct y el alargamiento hacia fines de noviembre.
- **Los números del texto coinciden con la tabla:** 16 pasadas bajo cero (14 por nube, 2 en las noches frías de septiembre), rango 54 a 95 °C con actividad, 3,2 °C o menos en noches nubladas, 12 noches despejadas y 11 nubladas, y las celdas por noche de la zona caliente.
- **El nombre del área** aparece en todos los títulos ("polígono del cráter enviado por el equipo, 113 celdas de 30 m") y el panel da los m²; al cambiar o dibujar un área, tabla, galería, gráfico y descarga se recalculan.
- **La temperatura de brillo se explica donde aparece** ("(de brillo)" en la ficha enlaza a la explicación; la columna de la tabla lo dice).
- **La descarga para Excel** se abre bien: punto y coma, coma decimal, BOM, una fila por pasada, y el conteo de pasadas al lado del selector (33, 18, 6, 12, etc.) avisa cuántas filas vendrán.
- **A 1366x768 la página funciona igual que a 1920:** mapa y panel lado a lado, gráfico legible, clic en una fila de la tabla vuelve arriba con la fecha elegida.
- **Los enlaces de referencias son enlaces de verdad** (DOI, GitHub y la carpeta de auditoría de nubes de noche responden).
