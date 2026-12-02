# Respuesta a la auditoría externa (2-dic-2026)

La auditoría la hizo un revisor sin contexto previo: recibió solo el repositorio en el commit `2c917f9` y los datos públicos. Su informe completo está en `INFORME.md`, la tabla en `hallazgos.csv` y sus scripts de medición en `instrumentos/`. Las rutas locales del revisor se reemplazaron por `<carpeta de auditoría>`.

**Resultado:** 25 hallazgos, ninguno de gravedad 4 o 5 (escala de 1 a 5, donde 5 es un valor físico equivocado que el geólogo no puede detectar). La conversión de temperatura, los bits de nubes y la georreferencia salieron correctos: el revisor recalculó por su cuenta las 9 diurnas de Planetary Computer, con 97,3 a 98,1 % de celdas idénticas y el resto igual al píxel vecino.

Cada hallazgo se comprobó antes de corregirlo. Las correcciones se verificaron recalculando en Python, de forma independiente del navegador, las estadísticas del polígono enviado para el 15-sep y el 25-oct: celdas, temperatura máxima y media, nube, borde, sombra, píxeles saturados e incertidumbre coinciden exactamente con lo que muestra el visor.

| ID | Gravedad | Hallazgo | Qué se hizo |
|---|---|---|---|
| A01 | 3 | Un área dibujada fuera de la imagen por el este o el oeste leía celdas del lado opuesto | Corregido. Cada celda se revisa contra los bordes de la grilla. Un área afuera da 0 celdas y un aviso. Probado con un rectángulo al este: 0 celdas y 1.073 marcadas como fuera. |
| A02 | 3 | «Nube» contaba solo el bit 3 y dejaba fuera la nube dilatada | Corregido. Nueva columna «borde» (bit 1), apilada en el gráfico de nubes. El aviso de dato dudoso usa nube más borde. |
| A03 | 3 | No se mostraba la incertidumbre de la temperatura (ST_QA) | Corregido. Se descarga ST_QA y la tabla muestra ± K en la celda más caliente (por ejemplo, 5,0 K el 25-oct). |
| A04 | 3 | Las noches nubladas se dibujaban como puntos válidos | Corregido. Nuevas columnas «fondo» (mediana de la ventana) y «anomalía» (T máx menos fondo), y gráfico de anomalía. Las noches con fondo bajo −25 °C se marcan como probable nube. |
| A05 | 3 | La pasada diurna del 26-nov podría estar en nivel RT (SOSPECHA) | Revisado el 2-dic en el catálogo de USGS: no aparece ni en nivel 1 ni en nivel 2. El texto ahora dice que puede publicarse después. |
| A06 | 2 | Los límites de la grilla en el navegador medían 10.000 m y la grilla 9.990 m | Corregido. Los límites salen del número exacto de celdas. |
| A07 | 2 | El área se convertía en celdas con el antialiasing del canvas | Corregido. Una celda pertenece al área si su centro cae dentro del polígono (regla par-impar). El polígono enviado pasa de 117 a 113 celdas (el revisor calculó 112,4 de área exacta). |
| A08 | 2 | La validación «exacta» no correspondía a los números de la tabla | Aclarado. La comparación se hizo en la grilla UTM original (136 celdas). El visor usa otra grilla y otra regla de celdas: el máximo coincide y la media no tiene por qué coincidir. |
| A09 | 2 | Se decía que USGS no entrega el MTL nocturno, pero sí lo entrega | Confirmado: el primer script no reconocía su nombre. Nuevo `scripts/descargar_mtl_noche.py`; cada nocturna usa su propio MTL. Los coeficientes de las 35 escenas son idénticos a los usados antes, así que las temperaturas no cambian. |
| A10 | 2 | La nocturna del 28-nov es nivel RT y no se mostraba | Corregido. La columna «producto, nivel» muestra el nivel (T1, T2, RT) y la ficha avisa cuando es RT. |
| A11 | 2 | T máx y T media incluían celdas con nube | Corregido con una opción: «excluir celdas con nube o borde de nube». |
| A12 | 2 | Un área que salía en parte de la imagen se recortaba sin aviso | Corregido. Se informa cuántas celdas quedaron fuera. |
| A13 | 2 | El sitio citaba una carpeta `auditoria/` que no existía | Corregido: es esta carpeta. |
| A14 | 2 | La máscara del área dependía del dibujo en canvas del navegador (SOSPECHA) | Resuelto con A07: ya no se usa canvas para el área. |
| A15 | 1 | Hora de las nocturnas escrita a mano | Corregido. Se lee del MTL de cada escena (03:18 a 03:25 UTC). |
| A16 | 1 | QA_RADSAT se bajaba y no se usaba | Corregido. Columna «SWIR sat.» y capa magenta en la máscara. |
| A17 | 1 | Polígonos con huecos o multipolígonos se rasterizaban mal | Corregido con la regla par-impar sobre todos los anillos. |
| A18 | 1 | El 76 % de sombra del texto no era el de la tabla | Corregido: el texto dice «más de tres cuartos». |
| A19 | 1 | El título decía «a diciembre» y los datos terminan el 28-nov | Corregido. |
| A20 | 1 | El orden pondría el día antes que la noche de la misma fecha | Corregido: la noche (03 UTC) va antes que el día (14 UTC). |
| A21 | 1 | El CSV no decía sobre qué área se calculó | Corregido. El CSV trae una cabecera con el área, el número de celdas, el GeoJSON y la fecha de los datos. |
| A22 | 1 | Un tercero no puede regenerar `datos.json` y no hay pruebas | Pruebas: resuelto el 2-dic con `tests/` (19 pruebas pytest con clics reales y paridad numérica contra Python; línea base roja: 13 fallan en la versión vieja). Regenerar sigue necesitando la credencial gratuita de USGS para las nocturnas. |
| A23 | 1 | El nombre de escena de Planetary Computer no trae la fecha de procesamiento | No se cambia: es el identificador que usa Planetary Computer. El tar original sí la trae. |
| A24 | 1 | Las nocturnas van en fecha UTC; en hora de Chile son la noche anterior (SOSPECHA) | Aclarado en «Limitaciones». |
| A25 | 1 | USGS publica QA_PIXEL nocturno (utilidad sin medir, SOSPECHA) | Medido el 2-dic: no sirve. En las 35 escenas nocturnas todas las celdas válidas valen 0 (confianza de nube «no asignada»). La nubosidad nocturna se estima con el gradiente de temperatura con la altitud (`auditoria/nubes_noche/`). |
