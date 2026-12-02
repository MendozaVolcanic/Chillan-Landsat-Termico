# Noches nubladas en la banda térmica nocturna (U20, A25)

Fecha: 2-dic-2026. Script: `scripts/nubes_noche.py` (`bajar`, `medir`, `replica`).
Salidas en esta carpeta: `medicion_por_noche.csv` (todas las columnas), `medir_salida.txt`,
`replica_salida.txt`, `qa_pixel_valores.txt`, `bajar_log.txt`.
Datos nuevos (fuera de git, **hay que agregar `/datos_noche_extra/` a `.gitignore`**):
`datos_noche_extra/<escena>/qa_pixel.tif` y `lwir12.tif` (banda 11) de las 35 escenas, misma
ventana de 20 km que `lwir11.tif`, bajados por USGS M2M (35 de 35 «ok» en `bajar_log.txt`).

## 1. El problema físico

De noche nublada el satélite mide el tope de la nube. El criterio vigente (entorno bajo −25 °C)
es un umbral fijo de temperatura: no separa «noche fría y despejada» de «nube». Se buscó una
señal que no dependa del valor absoluto ni del cráter mismo.

## 2. Métodos y lo que mostró cada uno

**(e) MTL.** `CLOUD_COVER = -1` en las 35 escenas (comando sobre los MTL). USGS: «Cloud Cover
scores for nighttime (ascending) scenes are listed as -1»
(https://www.usgs.gov/landsat-missions/landsat-collections-land-cloud-cover). No distingue nada.

**(a) QA_PIXEL nocturno de USGS.** En las 35 escenas, todas las celdas valen 0 salvo el relleno
(valor 1): 15.569.982 celdas en 0 y 1.133 en 1 (`qa_pixel_valores.txt`). Según LSDS-1822 v7
(sec. 3.2, p. 16;
https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/LSDS-1822_Landsat8-9-OLI-TIRS_C2_L1_DataFormatControlBook-v7.pdf),
la QA sale de CFMask, los bits 8-9 en `00` significan «no confidence level set» y el bit 6
(despejado) vale 1 si no hay nube ni nube dilatada. Que el bit 6 también sea 0 en todo indica
que de noche no se evaluó la nube (inferencia mía de la tabla de bits; el documento no habla de
escenas nocturnas). La página de CFMask (https://www.usgs.gov/landsat-missions/cfmask-algorithm)
tampoco las menciona. **Veredicto: no sirve**, da lo mismo en las noches de nube espesa
(24-sep) y en las despejadas (17-sep).

**(b) Textura térmica y relieve.** DEM Copernicus GLO-30 (abierto, «No AWS account required»,
https://registry.opendata.aws/copernicus-dem/), llevado a la grilla del visor (1.444 a 3.190 m).
Por noche: recta de mínimos cuadrados temperatura contra altitud en toda la ventana de 10 km
(«gradiente», °C/km) y su correlación r. La dispersión sola (IQR) **no separa**: despejadas
2,5 a 5,5 °C, nubladas 1,3 a 5,7 °C. El gradiente **sí**: 12 noches entre −5,8 y −9,6 °C/km
(r de −0,65 a −0,89) y 11 noches entre −3,9 y +2,9 °C/km (r de −0,60 a +0,19), sin ninguna
noche en el hueco. Sacar las celdas >15 °C sobre la mediana (calor del volcán) no cambia ninguna
clasificación (columna `pendiente_sin_calientes`). El control con la fila vecina (159) da
valores idénticos (`replica_salida.txt`): son los mismos píxeles, no es una repetición
independiente.

**(c) Banda 10 menos banda 11.** Mediana en despejadas −0,55 a +0,21 °C; en nubladas −0,91 a
+1,45 °C. Se traslapan: **no separa**.

**(d) GOES-19 ABI, máscara de nubes ACM** (4 niveles: clear, probably_clear, probably_cloudy,
cloudy, según los atributos del propio archivo), imagen de disco completo que empieza a las 03:10 UTC para las
pasadas de 03:19, y la de 03:20 UTC para las de 03:25. Abierto sin cuenta
(https://registry.opendata.aws/noaa-goes/). Píxel del cráter ubicado con la proyección
geoestacionaria, comprobado contra pyproj (mismo x, y). En las 11 noches de gradiente plano marca
nube (2 o 3) en el cráter; en las 12 de gradiente marcado marca nube en 9 y despejado solo en 3
(16-sep, 17-sep, 28-nov), incluidas noches en que el cráter se ve a 79 °C. Sirve en un solo
sentido: «despejado» de GOES es creíble, «nublado» no. El requisito del algoritmo para tierra
nevada de noche es 85 % de aciertos (ATBD Enterprise Cloud Mask v1.2, tabla 1,
https://www.star.nesdis.noaa.gov/JPSS/documents/ATBD/ATBD_EPS_Cloud_Mask_v1.2.pdf). En qué minuto
del barrido de 10 min se observa Chillán: SOSPECHA (no lo verifiqué).

**Controles (no criterio):** exceso del área sobre el entorno («anomalía») y onda corta 2,2 µm
nocturna en el área (de noche solo emite lo incandescente). Fondo nocturno ~0,01 W/m²/sr/µm.

## 3. Veredicto por noche

GOES: nivel ACM en el cráter / celdas nubosas de 49 alrededor. Crit. actual: marcada hoy con −25 °C.

| Noche | Entorno °C | Gradiente °C/km | r | Anomalía °C | SWIR 2,2 máx | GOES | B10−B11 | Crit. actual | Veredicto |
|---|---|---|---|---|---|---|---|---|---|
| 01-sep | −22,9 | −3,9 | −0,32 | −0,1 | 0,00 | 3 / 48 | 0,30 | no | nublada |
| 08-sep | −10,1 | −6,7 | −0,86 | 10,0 | 0,01 | 2 / 4 | 0,13 | no | despejada |
| 09-sep | −11,8 | −9,6 | −0,88 | 9,7 | 0,01 | 2 / 26 | −0,23 | no | despejada |
| 16-sep | −4,4 | −6,6 | −0,87 | 8,1 | 0,01 | 1 / 0 | 0,19 | no | despejada |
| 17-sep | −5,5 | −6,2 | −0,88 | 7,7 | 0,01 | 0 / 0 | 0,00 | no | despejada |
| 24-sep | −34,7 | 0,2 | 0,07 | −0,2 | 0,01 | 3 / 49 | 0,21 | sí | nublada |
| 25-sep | −14,0 | 0,7 | 0,06 | −0,7 | 0,01 | 3 / 48 | −0,78 | no | nublada |
| 02-oct | −20,2 | 2,9 | 0,19 | −1,3 | 0,04 | 3 / 48 | 1,45 | no | nublada |
| 03-oct | −15,9 | −2,6 | −0,25 | −0,5 | 0,01 | 3 / 39 | −0,40 | no | nublada |
| 10-oct | −5,6 | −5,8 | −0,89 | 16,2 | 21,03 | 2 / 24 | 0,01 | no | despejada |
| 11-oct | −21,6 | −1,5 | −0,40 | −0,5 | 0,01 | 3 / 49 | −0,37 | no | nublada |
| 18-oct | −7,1 | −6,5 | −0,72 | 86,1 | 31,24 | 3 / 18 | −0,20 | no | despejada |
| 19-oct | −33,0 | −0,9 | −0,11 | −1,4 | 0,01 | 3 / 49 | 0,61 | sí | nublada |
| 26-oct | −2,8 | −5,9 | −0,73 | 65,6 | 31,41 | 3 / 42 | −0,03 | no | despejada |
| 27-oct | −5,0 | −7,8 | −0,82 | 77,4 | 31,40 | 2 / 26 | 0,21 | no | despejada |
| 03-nov | −9,1 | −3,4 | −0,55 | 0,2 | 0,20 | 3 / 49 | −0,01 | no | nublada |
| 04-nov | −7,0 | −3,0 | −0,60 | −1,8 | 15,45 | 2 / 49 | −0,39 | no | dudosa |
| 11-nov | −1,2 | −5,9 | −0,65 | 79,2 | 31,66 | 2 / 25 | 0,05 | no | despejada |
| 12-nov | −1,4 | −6,5 | −0,65 | 79,3 | 31,65 | 3 / 30 | −0,20 | no | despejada |
| 19-nov | −32,5 | −2,7 | −0,48 | 2,0 | 2,43 | 3 / 49 | −0,91 | sí | nublada |
| 20-nov | −8,4 | −1,6 | −0,24 | 3,2 | 21,65 | 3 / 49 | −0,07 | no | dudosa |
| 27-nov | −0,2 | −8,1 | −0,71 | 69,2 | 31,88 | 2 / 8 | −0,55 | no | despejada |
| 28-nov | −0,4 | −8,7 | −0,74 | 54,3 | 31,87 | 1 / 6 | −0,37 | no | despejada |

Lectura: las 11 noches de gradiente plano son también las 11 en que el cráter pierde su exceso
(≤3,2 °C, contra 7,7 a 86,1 °C en las despejadas) y en que GOES marca nube. Son dos líneas de
evidencia independientes del umbral de temperatura. **4-nov y 20-nov son dudosas en otro
sentido:** la banda térmica está tapada (gradiente plano, cráter sin exceso), pero la onda corta
ve incandescencia (15,45 y 21,65). Nube parcial o delgada: SOSPECHA. Para el geólogo, esas
noches el cráter siguió activo aunque el térmico lo muestre frío.

Contra el criterio vigente: sus 3 noches marcadas son nubladas (ningún falso positivo), pero deja
sin marca 8 (01-sep, 25-sep, 02-oct, 03-oct, 11-oct, 03-nov, 04-nov, 20-nov). **Ningún umbral fijo
de entorno separa los grupos:** hay una despejada a −11,8 °C (09-sep) y nubladas a −7,0, −8,4 y
−9,1 °C. U20 queda confirmado y ampliado: no 3 sino 8 noches sin aviso.

## 4. Criterio recomendado para la página

Necesita **un campo nuevo por escena nocturna en `datos.json`**: `gradiente_altitud` (°C por km,
pendiente de la recta temperatura de brillo contra altitud del DEM Copernicus GLO-30, en toda la
ventana de 10 km, sin las celdas >15 °C sobre la mediana). Con los campos actuales no se puede:
`fondo` y la dispersión del `temp` se traslapan entre grupos, y la anomalía separa pero es
circular (un cráter que de verdad se apagó quedaría marcado como nube).

```js
// noche nublada: la temperatura no sigue al relieve (umbral en el hueco medido entre -3,9 y -5,8 °C/km)
function nubladaNoche(e){return e.tipo==='noche'&&e.gradiente_altitud>-5}
// si además el área sale >15 °C sobre el entorno, el calor del cráter se alcanzó a ver pese a la nube
```

En `generar_plataforma.py` (no lo toqué): leer el DEM una vez con `a_grilla(DEM_URL, tr, n,
nearest=False)` y en `noche()` guardar `np.polyfit(dem[m]/1000, t[m], 1)[0]` con
`m = isfinite(t) & isfinite(dem) & (t - mediana < 15)`; el cálculo está en `medir()` de
`scripts/nubes_noche.py`. Opcional: un campo con el máximo de SWIR 2,2 µm en el área para avisar
«el infrarrojo de onda corta sí ve el cráter» (4-nov, 20-nov).

Límites: −5 °C/km sale de 23 noches de septiembre a noviembre. Una noche despejada con inversión
térmica fuerte (aire frío en los valles) aplanaría el gradiente y se marcaría como nublada: es un
error del lado prudente, pero conviene revisar el umbral con noches de invierno y verano. SOSPECHA,
no medido.

## 5. Texto para el geólogo

«Con cielo despejado, de noche el terreno se enfría con la altura: en las noches claras de
septiembre a noviembre la temperatura bajó entre 6 y 10 °C por cada kilómetro de subida. Cuando
una capa de nubes cubre el volcán, el satélite mide el tope de la nube y esa relación con el
relieve desaparece; por eso marcamos como nublada toda noche en que la temperatura baja menos de
5 °C por kilómetro. Esa noche, un cráter frío no significa que la actividad paró.»

## 6. Fuentes abiertas en esta tarea

- LSDS-1822 v7, Data Format Control Book L1 Landsat 8-9, sec. 3.2 p. 16 (bits de QA_PIXEL) y p. 26
  (SUN_ELEVATION negativo = escena nocturna).
- USGS, Landsat Collections Land Cloud Cover (−1 en nocturnas).
- USGS, CFMask Algorithm (pruebas térmicas; no menciona noche).
- NOAA, ATBD Enterprise Cloud Mask v1.2, tabla 1 (requisitos de aciertos día y noche).
- AWS Open Data: noaa-goes y copernicus-dem (acceso sin cuenta).
