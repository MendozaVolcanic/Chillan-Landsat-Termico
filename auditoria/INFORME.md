# Auditoría del visor térmico Landsat de Nevados de Chillán

## 1. Encabezado

- Hora del servidor (`date -u`): inicio `Wed Dec  2 16:37:04 UTC 2026`, última medición `Wed Dec  2 16:59:04 UTC 2026`.
- Commit medido: `2c917f998f10902a8a3869e915b31cbfc31e8139` de https://github.com/MendozaVolcanic/Chillan-Landsat-Termico, clonado en `<carpeta de auditoría>\repo` (HEAD separado en ese commit, sin modificar).
- Modelo: Claude Fable 5.2 (`claude-fable-5-2`). Esfuerzo: el arnés no me informó un nivel; lo declaro como una sola pasada, sin subagentes, sin segundo revisor.
- Carpeta de trabajo («CARPETA»): `<carpeta de auditoría>`. Instrumentos en `instrumentos\`, salidas crudas en `salidas\`, páginas de USGS leídas en `fuentes\`, ventanas bajadas de Planetary Computer en `datos_pc_auditor\`.
- Navegador usado para ejecutar `docs/index.html` del commit auditado: Chromium 156 embebido (`Claude/18.19841.1 Chrome/156.0.8078.100`), sirviendo `repo\docs` con `python -I -m http.server 8931`.

**Lo que NO miré:**

- Los píxeles de origen de las 23 nocturnas (nivel 1, requieren credencial USGS). De noche solo revisé código y `datos.json`.
- La diurna del 10-nov (viene de un tar que no está en el repo ni en Planetary Computer).
- Los tar del equipo, `NChillan_LST_Celsius_20261119.tif`, el catálogo M2M, el repositorio hermano `Landsat-v1` (solo comprobé que su URL responde 200).
- Otros navegadores (Firefox, Safari, móviles). Solo Chromium 156.
- La alineación del mapa base de Esri con el terreno.
- El dibujo del gráfico píxel a píxel (leí el código, no medí el canvas).
- La función «zona de lava» del commit posterior `b89d5d5` (ver A13): solo comprobé la forma del polígono.
- Aviso de procedimiento: en el puerto 8765 de este computador hay un servidor de otra sesión que expone lo que parece la carpeta de trabajo del autor (vi su listado de directorio por accidente al probar el puerto). No leí ningún archivo de ahí: no es material reproducible por un tercero.

## 2. En una pantalla

1. La conversión de temperatura diurna, los bits de QA, la georreferencia de la grilla y de los PNG, y la aritmética del navegador están bien: recalculé las 9 diurnas disponibles en Planetary Computer celda a celda (97,3 a 98,1 % idénticas, el resto es el píxel vecino a menos de 0,05 px del borde) y las 33 filas de la tabla coinciden con mi réplica.
2. No encontré ningún defecto de gravedad 4 o 5. Lo más serio (gravedad 3) es de interpretación: «nube en el área» cuenta solo el bit 3 y deja fuera la nube dilatada (el 15-sep el visor dice 6 % y USGS solo da 54 % de «clear»); no se muestra la incertidumbre del producto (4,4 a 6,7 K en el cráter); las noches nubladas (hasta -35 °C) se dibujan como puntos válidos.
3. Un defecto de código confirmado en el navegador: un área dibujada completamente fuera de la imagen por el este o el oeste devuelve la temperatura de una celda del lado opuesto de la grilla, a unos 10 km.
4. Georreferencia: los límites que usa el navegador miden 10.000 m y la grilla real 9.990 m. Corrimiento de 5 m al este y 5 m al sur en el cráter, y de 10 m y 10 m en la esquina sureste. El área se rasteriza con antialiasing: 117 celdas contra 112,4 de área exacta; la media cambia hasta 0,5 °C según la regla.
5. Afirmaciones del README que no se sostienen o no pude comprobar: «USGS no entrega el MTL nocturno» (el catálogo USGS lo lista como asset), «no hay más pasadas» (la del 26-nov probablemente sigue en nivel RT: SOSPECHA), validación «exacta» contra un tif que no está en el repo (SIN DATO). El sitio publicado ya no es el commit auditado.

## 3. Hallazgos (ordenados por gravedad)

Todos los comandos se corren desde «CARPETA» (`cd "<carpeta de auditoría>"`).

### A01. Área dibujada fuera de la imagen por el este u oeste: el visor entrega la temperatura de una celda del lado opuesto
- ARCHIVO:LÍNEA: `docs/index.html:94`
- QUÉ PASA: cuando el área no cubre ninguna celda, el respaldo toma la celda del centro con `i=Math.floor(b)*N+Math.floor(a)` y solo comprueba `i>=0&&i<N*N`. Si la columna `a` es negativa o mayor que 332, el índice cae en otra fila y en el borde contrario.
- CÓMO SE VE: dibujas un rectángulo 300 m al oeste de la imagen y el panel dice «Área actual: 1 celdas de 30 m» con T máx, T media y nube de una celda de la columna 303 (borde este, a unos 9 km). Nada avisa que el área está fuera. Por el norte y el sur sí da 0 celdas y «s/d».
- CÓMO REPRODUCIRLO: servir `repo\docs` (`python -I -m http.server 8931 --bind 127.0.0.1 --directory repo/docs`), abrir `http://127.0.0.1:8931/index.html` y en la consola: `dibujos.clearLayers();dibujos.addLayer(L.rectangle([[-36.86975774629773,-71.44705715759005],[-36.865757746297724,-71.44305715759005]]));calcular();` (lo mismo que hace el evento de dibujo, `index.html:142`). O dibujar a mano un rectángulo fuera del borde oeste.
- SALIDA CRUDA (`salidas\09_navegador_areas_fuera_de_grilla.json`):
```
T1 rect 300 m al OESTE fuera de la grilla  centro_aPix [-29.656337893647542,166.45105729754678]  info "Área actual: 1 celdas de 30 m (≈ 0.09 ha)"  celdas_col_fila [[303,165]]  ficha "...Área: máx 8.2 °C, media 8.2 °C; nube 100%..."
T2 rect al ESTE fuera de la grilla  centro_aPix [362.65633789364756,166.45105729754678]  celdas_col_fila [[29,167]]  ficha "...Área: máx 10.7 °C, media 10.7 °C; nube 0%"
T3 rect al SUR fuera  info "Área actual: 0 celdas de 30 m (≈ 0.00 ha)"  "máx s/d °C, media s/d °C"
T4 rect al NORTE fuera  info "Área actual: 0 celdas de 30 m (≈ 0.00 ha)"
```
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 3

### A02. «Nube en área» cuenta solo el bit 3: deja fuera la nube dilatada (bit 1) y subestima lo que USGS no considera despejado
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:124`, `docs/index.html:98`, texto en `docs/index.html:72` («la columna que importa es nube») y `README.md:35`
- QUÉ PASA: la máscara empaqueta los bits 3, 2, 4 y 5. El bit 1 (nube dilatada) y el bit 6 (despejado) no se usan. Según USGS, «Clear» vale 1 solo si «cloud and dilated cloud bits are not set».
- CÓMO SE VE: el 15-sep la tabla dice nube 6 % y la fecha parece limpia; con el criterio de USGS solo el 54 % del área está «clear» (40,5 % es nube dilatada). El 2-nov dice 22 % de nube sin aviso, y «clear» es 20,7 %. El 7-sep dice 21 %, «clear» 26,1 %.
- CÓMO REPRODUCIRLO: `python -I instrumentos/08_estadisticas_area_independiente.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor salidas/07_navegador_commit_auditado.json`
- SALIDA CRUDA (`salidas\08_estadisticas_area.txt`, regla de centro de píxel sobre los píxeles de origen):
```
2026-09-07 NAV 11.1 | 0.4 | 21% | 34% | 39% | 38%   NATIVO centro: n=111 ... nube b3 21.6%, cirro b2 36.9%, sombra b4 35.1%, nieve b5 40.5%, nube_dilatada b1 52.3%, despejado b6 26.1%, agua b7 0.9%
2026-09-15 NAV 18.4 | 7.2 | 6% | 0% | 5% | 47%      NATIVO centro: n=111 ... nube b3 5.4%, ... nube_dilatada b1 40.5%, despejado b6 54.1%, agua b7 29.7%
2026-11-02 NAV 95.0 | 30.1 | 22% | 2% | 78% | 0%    NATIVO centro: n=111 ... nube b3 22.5%, ... nube_dilatada b1 56.8%, despejado b6 20.7%
```
Fuente de los bits, leída en esta sesión: https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands, frase copiada: «1 Dilated Cloud 0 cloud is not dilated or no cloud 1 cloud dilation 2 Cirrus ... 3 Cloud 0 cloud confidence is not high 1 high confidence cloud 4 Cloud Shadow ... 5 Snow ... 6 Clear 0 cloud or dilated cloud bits are set 1 cloud and dilated cloud bits are not set 7 Water». Coincide con `classification:bitfields` del item STAC de Planetary Computer (`salidas\12_mtl_metadatos.txt`).
- Nota de contexto: en el recorte visual (`salidas\17_recortes_rgb_swir.png`) el 7-sep y el 15-sep se ven sin nubes sobre el cráter, así que parte de esa «nube» y «nube dilatada» pueden ser falsos positivos del algoritmo sobre nieve y roca. Eso no lo medí: SOSPECHA. El hallazgo es que el número del visor no es «lo que USGS marca como no despejado».
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 3

### A03. No se muestra la incertidumbre del producto de temperatura (ST_QA): 4,4 a 6,7 K dentro del área en días despejados
- ARCHIVO:LÍNEA: `scripts/extraer.py:19` (extrae `ST_QA.TIF`), `scripts/descargar_pc.py:22` (no baja el asset `qa`), `scripts/generar_plataforma.py:111-136` (no la usa), `docs/index.html:67` (tabla sin columna)
- QUÉ PASA: el producto L2 trae una banda de incertidumbre por píxel (kelvin, escala 0,01). El visor muestra temperaturas con un decimal y no informa esa incertidumbre.
- CÓMO SE VE: lees 73,8 °C el 25-oct y 77,7 °C el 17-oct y concluyes que bajó 4 °C; la incertidumbre que declara el propio producto en esos píxeles es de 4,4 a 5,0 K.
- CÓMO REPRODUCIRLO: `python -I instrumentos/08_estadisticas_area_independiente.py ...` (columna ST_QA) y `python -I instrumentos/13_pixel_caliente_saturacion.py repo/shape/area.shp datos_pc_auditor 20261102 20261017 20261025 20260915`
- SALIDA CRUDA:
```
2026-09-07 NATIVO toca: n=136 ... ST_QA incert. K: media 6.37 max 6.72
2026-10-17 NATIVO toca: n=136 ... ST_QA incert. K: media 5.40 max 6.19
2026-10-25 NATIVO toca: n=136 ... ST_QA incert. K: media 5.20 max 6.07
2026-11-02 NATIVO toca: n=136 ... ST_QA incert. K: media 5.76 max 6.29
2026-09-23 NATIVO toca: n=136 ... ST_QA incert. K: media 9.36 max 9.41   (100 % nube)
LC09_L2SP_233085_20261102_02_T1 fila 19 col 18 ST_DN 64117 = 95.00 C | ... | ST_QA 4.77 K
LC09_L2SP_233085_20261017_02_T1 fila 20 col 18 ST_DN 59067 = 77.74 C | ... | ST_QA 4.44 K
LC08_L2SP_233085_20261025_02_T1 fila 20 col 17 ST_DN 57906 = 73.77 C | ... | ST_QA 4.98 K
```
Fuente de la escala: item STAC de Planetary Computer leído en esta sesión, asset `qa`: `[{'unit': 'kelvin', 'scale': 0.01, 'nodata': -9999, 'data_type': 'int16', ...}] Surface Temperature Quality Assessment Band` (`salidas\12_mtl_metadatos.txt`). No leí el documento de USGS que define cómo se calcula esa incertidumbre: SIN LOCALIZAR.
- CONFIANZA: CONFIRMADO (que existe y no se usa; los valores salen de mi lectura de la banda)
- GRAVEDAD: 3

### A04. Las noches nubladas se dibujan como puntos válidos en el gráfico y sin marca en la tabla
- ARCHIVO:LÍNEA: `docs/index.html:113` (el círculo hueco exige `stats[i].nube!==null`), `docs/index.html:104`, `scripts/generar_plataforma.py:151-169` (las nocturnas no llevan `qa`)
- QUÉ PASA: de noche no hay máscara, así que `nube` es `null` y el punto se pinta relleno, igual que una noche despejada. El criterio para reconocer la nube queda solo en el texto explicativo (`index.html:72`).
- CÓMO SE VE: la serie nocturna de T máx baja a -34,9 °C (24-sep), -34,4 °C (19-oct) y -30,5 °C (19-nov) entre noches de 60 a 79 °C, con el mismo símbolo. En el CSV descargado no hay ninguna columna que lo distinga.
- CÓMO REPRODUCIRLO: abrir el visor del commit, mirar la tabla con el área original; o `salidas\07_navegador_commit_auditado.json`.
- SALIDA CRUDA:
```
2026-09-24 | noche ~03:20 | descargada, nocturna | L1 temperatura de brillo | -34.9 | -35.0 | sin máscara
2026-10-19 | noche ~03:20 | descargada, nocturna | L1 temperatura de brillo | -34.4 | -34.8 | sin máscara
2026-11-19 | noche ~03:20 | descargada, nocturna | L1 temperatura de brillo | -30.5 | -31.3 | sin máscara
2026-10-18 | noche ~03:20 | descargada, nocturna | L1 temperatura de brillo | 79.0 | 24.8 | sin máscara
```
- CONFIANZA: CONFIRMADO (el comportamiento). Que esas noches sean nube y no otra cosa es SOSPECHA: no tengo máscara ni imagen de origen.
- GRAVEDAD: 3

### A05. «No hay más pasadas» y «la del 26-nov no figura en el catálogo»: probablemente es una pasada Landsat 8 que sigue en nivel RT, sin producto L2 todavía
- ARCHIVO:LÍNEA: `README.md:22`, `docs/index.html:70`
- QUÉ PASA: las diurnas siguen una cadencia de 8 días alternando satélite; al 26-nov le toca Landsat 8. Los productos vigentes de Landsat 8 de este período se procesaron entre 2 y 14 días después de la toma (los de Landsat 9, entre 0 y 1), y la nocturna del 28-nov de Landsat 8 todavía es RT en `datos.json`, generado el 2-dic, 6 días después del 26-nov.
- CÓMO SE VE: el geólogo lee que no hubo pasada el 26-nov y no vuelve a buscarla; es posible que aparezca en L2 unos días después.
- CÓMO REPRODUCIRLO: `python -I instrumentos/10_stac_usgs_inventario.py repo/shape/area.shp 2026-08-25T00:00:00Z 2026-12-03T00:00:00Z landsat-c2l1 salidas/10_stac_usgs_l1.json`
- SALIDA CRUDA (`salidas\10_stac_usgs_l1.txt` y cruce):
```
LC08_L1TP_233085_20261110_20261124_02_T1 2026-11-10T14:34:39.447425Z   (procesada 14 días después)
LC08_L1GT_119158_20261027_20261109_02_T2   LC08_L1GT_119158_20261112_20261124_02_T2   LC08_L1GT_120158_20261119_20261201_02_T2
con fecha >= 20261121: ['LC09_L1GT_120158_20261127_20261127_02_T2']
LC08 dias entre toma y procesamiento vigente: min 2 max 14 n 26 [2, 4, 4, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 8, 8, 8, 8, 9, 10, 12, 12, 12, 13, 13, 14, 14]
LC09 dias entre toma y procesamiento vigente: min 0 max 1 n 30
nocturnas del visor que NO estan en STAC USGS: ['LC08_L1GT_119158_20261128_20261128_02_RT']
```
El STAC público de USGS no lista ninguna escena del 26-nov, pero tampoco lista la RT del 28-nov que el visor sí tiene, así que su ausencia no prueba que no exista. Sin credencial M2M no puedo confirmarlo.
- CONFIANZA: SOSPECHA
- GRAVEDAD: 3

### A06. Los límites que recibe el navegador (10.000 m) no son los de la grilla real (9.990 m): todo queda corrido hasta 10 m
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:62-65` (`n=int(round(2*m/p))` da 333 y los límites se calculan con `c.x+m`), consumido en `docs/index.html:89`, `:122`, `:137`
- QUÉ PASA: 10.000 / 30 = 333,33 celdas, se redondea a 333. La grilla cubre 9.990 m pero `bounds` declara 10.000 m. El navegador reparte esos 10.000 m en 333 celdas de 30,03 m.
- CÓMO SE VE: la imagen térmica, los PNG y la lectura del cursor quedan estirados 0,1 % desde la esquina noroeste: 5 m al este y 5 m al sur en el cráter, 10 m y 10 m en la esquina sureste. El área se evalúa sobre celdas corridas esos 5 m. No se nota a simple vista.
- CÓMO REPRODUCIRLO: `python -I instrumentos/04_grilla_vs_bounds.py repo/docs/datos.json repo/shape/area.shp` y `python -I instrumentos/05_recalculo_celdas_dia.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor`
- SALIDA CRUDA:
```
lado real grilla N*p = 12487.152384251649  diferencia con bounds (m Mercator) = 12.49965203710417  = en terreno 10.000000000653005 m; en celdas 0.3333333333551002
CONTROL n=2m/p: 333.3333333333333 -> diferencia 8.185452315956354e-10
centroide: columna real 166.66666666667757 columna navegador 166.5 dif celdas -0.16666666667757113 = -5.000000000327134 m
2026-10-25 | ... | H_cod: T iguales 0.9783 maxdif 5.7 | QA iguales 0.9969 | H_bounds: T iguales 0.8080 maxdif 8.0 | QA iguales 0.9734 | CTRL dx=+1: T iguales 0.3350 ...
```
(H_cod = grilla del código; H_bounds = la que cree el navegador. Los datos calzan con H_cod, no con H_bounds.)
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 2

### A07. El área se convierte en celdas por antialiasing del canvas (umbral alfa > 100): 117 celdas contra 112,4 de área exacta, y la media cambia según la regla
- ARCHIVO:LÍNEA: `docs/index.html:90-95` (umbral en `:93`), rótulo en `:96`
- QUÉ PASA: una celda entra si el polígono cubre más de 39,2 % de ella (100/255), no si contiene su centro. El rótulo «≈ ha» multiplica celdas por 0,09.
- CÓMO SE VE: «Área actual: 117 celdas de 30 m (≈ 10.53 ha)» para un polígono de 10,12 ha. La T máx no cambia, pero la media sí: 7-sep 0,4 °C en el visor contra 0,83 (centro de píxel) o 0,70 (ponderada por cobertura) sobre los píxeles de origen; 15-sep 7,2 contra 7,72 y 7,58. Sombra del 7-sep: 39 % contra 35,1 y 36,1 %.
- CÓMO REPRODUCIRLO: `python -I instrumentos/08_estadisticas_area_independiente.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor salidas/07_navegador_commit_auditado.json`
- SALIDA CRUDA:
```
celdas navegador 117 | suma de fracciones (area exacta en celdas): H_bounds 112.40 H_cod 112.62
  mascara por cobertura H_bounds > 0.392: 117 celdas; difieren del navegador 0
  mascara por cobertura H_bounds > 0.500: 109 celdas; difieren del navegador 8
  cobertura (H_bounds) de las celdas del navegador: min 0.402 ; max cobertura de celdas NO marcadas 0.378
  celdas del navegador con cobertura real (H_cod) < 0.5: 6 ; celdas con cobertura real >= 0.5 que el navegador omite: 2
2026-09-07 NAV 11.1 | 0.4 | ...  NATIVO centro: n=111 Tmax 11.08 Tmed 0.83   NATIVO ponderado: area=112.45 px Tmed 0.70   NATIVO toca: n=136 Tmax 11.08 Tmed 0.33
area shp m2 101200.69752238542 = celdas de 900 m2: 112.44521946931714
```
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 2

### A08. La validación «coincidencia exacta» no corresponde a los números que muestra la tabla
- ARCHIVO:LÍNEA: `README.md:30`, `docs/index.html:74`
- QUÉ PASA: el tif de validación no está en el repo, así que la coincidencia en sí es SIN DATO. Lo que sí medí: para el 18-nov la tabla del visor muestra máx 26,2 y media 6,1 °C (117 celdas). La página publicada hoy (commit posterior `b89d5d5`) dice que la validación dio «media 5,25 y máximo 26,25 °C en las mismas 136 celdas», y 136 celdas y media 5,25 es justo lo que obtengo con la regla «toca el polígono» sobre los píxeles de origen. Es decir, se validó otro cálculo, con otra máscara, no el del navegador.
- CÓMO SE VE: el lector cree que la media de la tabla está validada al centésimo; difiere 0,9 °C de la cifra validada.
- CÓMO REPRODUCIRLO: instrumento 08 (línea del 18-nov) y `grep -o "136 celdas[^<]*" sitio_publicado/index.html`
- SALIDA CRUDA:
```
2026-11-18 dia  NAV 26.2 | 6.1 | 83% | 0% | 17% | 0%
   NATIVO centro: n=111 Tmax 26.25 Tmed 5.90   NATIVO toca: n=136 Tmax 26.25 Tmed 5.25
publicado (b89d5d5): "mínimo −3,26, media 5,25 y máximo 26,25 °C en las mismas 136 celdas del polígono enviado"
```
Además, esa fecha tiene 83 % de nube en el área según el propio visor.
- CONFIANZA: CONFIRMADO (la diferencia de máscara y de media); la validación contra el tif es SIN DATO
- GRAVEDAD: 2

### A09. «USGS no entrega el MTL nocturno como archivo suelto»: el catálogo de USGS sí lo lista; los coeficientes nocturnos se toman de otras escenas
- ARCHIVO:LÍNEA: `README.md:31`, `scripts/descargar_noche.py:8`, `scripts/generar_plataforma.py:139-148` y `:159`
- QUÉ PASA: cada item nocturno del STAC público de USGS tiene un asset «Collection 2 Level-1 Product Metadata File (MTL)» (bajarlo exige login). El generador no lo usa: aplica ML, AL, K1 y K2 leídos de los MTL de las escenas diurnas L2. El `assert` de `generar_plataforma.py:147` compara los MTL diurnos entre sí, no contra los nocturnos.
- CÓMO SE VE: no se ve. Si alguna nocturna trajera otro reescalado, la temperatura de brillo saldría corrida sin aviso. No tengo evidencia de que ocurra.
- CÓMO REPRODUCIRLO: instrumento 10 (columna assets) y `python -I instrumentos/12_mtl_y_metadatos.py datos_pc_auditor`
- SALIDA CRUDA:
```
LC09_L1GT_120158_20261127_20261127_02_T2 ... assets ANG.txt,MTL.json,MTL.txt,MTL.xml,SAA,SZA,VAA,VZA,blue,...,lwir11,lwir12,...,qa_pixel,qa_radsat,...
{"title": "Product Metadata File", "description": "Collection 2 Level-1 Product Metadata File (MTL)", ... "href": "https://landsatlook.usgs.gov/data/collection02/level-1/standard/oli-tirs/2026/120/158/LC09_L1GT_120158_20261127_20261127_02_T2/LC09_L1GT_120158_20261127_20261127_02_T2_MTL.txt" ...
intento sin login: http=200 final=https://ers.cr.usgs.gov/login?redirectUrl=...
UNICIDAD por satelite: {'LC08': 1, 'LC09': 1}  LC08: ML 0.0003342 AL 0.1 K1 774.8853 K2 1321.0789 ; LC09: ML 0.00038 AL 0.1 K1 799.0284 K2 1329.2405
```
USGS dice que la conversión usa los factores «in the MTL file» de la escena (https://www.usgs.gov/landsat-missions/using-usgs-landsat-level-1-data-product: «Landsat Level-1 data can be converted to TOA spectral radiance using the radiance rescaling factors in the MTL file» y «Thermal band data can be converted from spectral radiance to top of atmosphere brightness temperature using the thermal constants in the MTL file: T = K2 / ln(K1/Lλ + 1)»).
- CONFIANZA: CONFIRMADO (el catálogo lista el MTL nocturno; la fórmula del código coincide con la de USGS). Que los coeficientes nocturnos sean iguales a los diurnos: SIN DATO.
- GRAVEDAD: 2

### A10. La nocturna del 28-nov es de nivel RT (provisional) y el visor no muestra ni el nivel ni el tier
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:167` (guarda `nivel_proceso`), `docs/index.html` (0 usos de `nivel_proceso`), texto en `docs/index.html:71`
- QUÉ PASA: `datos.json` trae `LC08_L1GT_119158_20261128_20261128_02_RT`. USGS: «Newly acquired Landsat 8 OLI/TIRS data are processed using initial TIRS line-of-sight model parameters, are placed in the Real-Time (RT) tier» y «After 3 to 10 days, the Landsat 8 RT Level-1 products are processed into Tier 1 or Tier 2 products» (https://www.usgs.gov/landsat-missions/landsat-collection-2-level-1-data).
- CÓMO SE VE: la fila del 28-nov (53,9 °C) se presenta igual que las demás. Su ubicación térmica es provisional y el valor puede cambiar cuando USGS la reprocese; el sitio no lo dice.
- CÓMO REPRODUCIRLO: `python -I instrumentos/01_inventario_datos_json.py repo/docs/datos.json | grep _RT` y `grep -c nivel_proceso repo/docs/index.html`
- SALIDA CRUDA:
```
{"fecha": "2026-11-28", ... "escena": "LC08_L1GT_119158_20261128_20261128_02_RT", "nivel_proceso": "L1GT"} | validas 1.0000 | T min -6.2 max 53.9 media 0.43
grep -n "nivel_proceso" repo/docs/index.html | wc -l -> 0
navegador: "usa_nivel_proceso_en_html": false, "niveles": ["L1GT T2", "L1GT RT"]
```
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 2

### A11. T máx y T media incluyen las celdas que el QA marca como nube; el aviso solo aparece desde 50 %
- ARCHIVO:LÍNEA: `docs/index.html:97` (suma todas las celdas con dato), `:128` (aviso si `s.nube>=50`), `:113`
- QUÉ PASA: la estadística de temperatura no excluye celdas con nube, cirro ni sombra.
- CÓMO SE VE: 2-nov: media 30,1 °C con 22 % de nube y sin aviso; 7-sep: media 0,4 °C con 21 % de nube y 34 % de cirro, sin aviso. El 18-nov (83 % de nube) sí avisa.
- CÓMO REPRODUCIRLO: tabla del visor (`salidas\07_navegador_commit_auditado.json`).
- SALIDA CRUDA:
```
2026-11-02 | día 14:34 | equipo | L2 temperatura de superficie | 95.0 | 30.1 | 22% | 2% | 78% | 0% | 17.94%
2026-09-07 | día 14:34 | descargada, diurna | L2 temperatura de superficie | 11.1 | 0.4 | 21% | 34% | 39% | 38% | 0.94%
```
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 2

### A12. Un área que sale parcialmente de la imagen se recorta sin aviso
- ARCHIVO:LÍNEA: `docs/index.html:90-96`
- QUÉ PASA: el canvas solo tiene las 333 x 333 celdas; lo que queda fuera se pierde y el rótulo informa las celdas que quedaron como si fueran el área completa.
- CÓMO SE VE: un rectángulo mitad dentro, mitad fuera del borde oeste informa «Área actual: 180 celdas de 30 m (≈ 16.20 ha)» y estadísticas de solo la mitad interior.
- CÓMO REPRODUCIRLO: consola del visor, `dibujos.clearLayers();dibujos.addLayer(L.rectangle([[-36.86975774629773,-71.43905715759006],[-36.865757746297724,-71.43105715759005]]));calcular();`
- SALIDA CRUDA: `T5 rect mitad dentro mitad fuera (borde oeste)  centro_aPix [0,166.45105729754678]  info "Área actual: 180 celdas de 30 m (≈ 16.20 ha)"`
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 2

### A13. El sitio publicado ya no es el commit auditado, y la página publicada cita un informe de auditoría que no está en el repositorio
- ARCHIVO:LÍNEA: sitio https://mendozavolcanic.github.io/Chillan-Landsat-Termico/ (commit `b89d5d5`), fuera del commit fijado
- QUÉ PASA: a las 16:43 UTC el remoto estaba en `b89d5d5` (publicado 16:40:51 GMT). Agrega «zona de lava», un gráfico de nubosidad y una sección de método. Las escenas, los límites y el área de `datos.json` son idénticos a los del commit auditado, así que A01 a A12 aplican a los datos publicados; no audité el código nuevo. La página nueva dice «Un revisor sin contexto previo auditó el código y los datos; ver el informe en el repositorio, carpeta auditoria/», y esa carpeta no existe en `origin/main`.
- CÓMO SE VE: quien abre el sitio lee que ya fue auditado.
- CÓMO REPRODUCIRLO: `git -C repo fetch origin; git -C repo log --format='%H %ci %s' 2c917f9..origin/main; git -C repo ls-tree -r --name-only origin/main | grep -c -i audit; sha256sum sitio_publicado/datos.json repo/docs/datos.json`
- SALIDA CRUDA:
```
b89d5d5d87942573ae033e2cf818109ccddeb152 2026-12-02 13:40:14 -0300 Visor: zona de lava por anomalia nocturna, nubosidad diaria en el area y seccion de metodo con fuentes
b61b8301dcdf...d1dc54 *datos.json (publicado)   305f6bf56598...990ff2 *../repo/docs/datos.json
escenas identicas: True | bounds: True | area: True
git ls-tree -r --name-only origin/main | grep -c -i audit -> 0
```
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 2

### A14. La máscara del área depende de cómo el navegador dibuja el canvas
- ARCHIVO:LÍNEA: `docs/index.html:90-93`
- QUÉ PASA: las celdas salen de leer el alfa de un canvas con `getImageData`. El antialiasing no está normado entre navegadores, y algunos modos de privacidad alteran o bloquean la lectura del canvas.
- CÓMO SE VE: dos personas con navegadores distintos podrían obtener distinto número de celdas y distinta media para la misma área. En Chromium 156 medí 117 celdas, exactamente las de cobertura > 39,2 %.
- CÓMO REPRODUCIRLO: abrir el visor en otro navegador y comparar «Área actual: N celdas».
- SALIDA CRUDA: solo tengo Chromium: `"info":"Área actual: 117 celdas de 30 m (≈ 10.53 ha)"`. Otros navegadores: SIN DATO.
- CONFIANZA: SOSPECHA
- GRAVEDAD: 2

### A15. La hora de las nocturnas está escrita a mano («~03:20»); el path 120 pasa a las 03:25
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:164-166`
- QUÉ PASA: la hora no sale del dato. Según el STAC de USGS, el path 119 pasa a las 03:18 a 03:19 UTC y el path 120 a las 03:25 UTC.
- CÓMO SE VE: 11 de las 23 noches (path 120) muestran «~03:20 UTC» cuando fueron a las 03:25. En el CSV la columna `hora_utc` trae el texto `~03:20`.
- CÓMO REPRODUCIRLO: instrumento 10 y el cruce de `salidas\10_stac_usgs_l1.json`.
- SALIDA CRUDA: `horas path119: ['03:18', '03:19'] path120: ['03:25']`
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 1

### A16. QA_RADSAT se descarga y no se usa: los píxeles del foco están saturados en SWIR y el visor no lo dice
- ARCHIVO:LÍNEA: `scripts/descargar_pc.py:22` (baja `qa_radsat`), `scripts/generar_plataforma.py:129-135` (no lo lee)
- QUÉ PASA: el 17-oct, 25-oct y 2-nov hay píxeles dentro del área con saturación de la banda 7 (valor 64) y de las bandas 6 y 7 (valor 96).
- CÓMO SE VE: el falso color SWIR muestra el foco, pero su brillo está topado; no sirve para comparar intensidad entre fechas y nada lo advierte. No afecta a la temperatura de banda 10.
- CÓMO REPRODUCIRLO: instrumentos 08 y 13.
- SALIDA CRUDA:
```
2026-10-17 ... QA_RADSAT valores [0, 64]    2026-10-25 ... QA_RADSAT valores [0, 64]    2026-11-02 ... QA_RADSAT valores [0, 64, 96]
fila 19 col 18 ST_DN 64117 = 95.00 C | TRAD 20.972 (83.9% del tope ...) | ... | RADSAT 64 | SR_B7 DN 63733
qa_radsat: bit offset 5 band6 | Band 6 radiometric saturation ; bit offset 6 band7 | Band 7 radiometric saturation
```
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 1

### A17. Polígonos con huecos o multipolígonos se rasterizan mal (hoy latente)
- ARCHIVO:LÍNEA: `docs/index.html:91`
- QUÉ PASA: `while(Array.isArray(rings[0][0]))rings=rings[0]` se queda con el primer polígono de un multipolígono, y cada anillo se rellena por separado, así que un hueco se rellena.
- CÓMO SE VE: hoy no se ve: `shape/area.shp` es un polígono simple sin huecos y las herramientas de dibujo no crean huecos. Aparecería si el área original (o la «zona de lava» del commit nuevo, que hoy es un polígono simple) pasara a tener varias partes o huecos.
- CÓMO REPRODUCIRLO: consola del visor, `L.geoJSON` con un polígono con hueco y con un multipolígono (ver `salidas\18_navegador_huecos_multipoligono.json`).
- SALIDA CRUDA:
```
"solo_A":"Área actual: 396 celdas..." "A_con_hueco":"Área actual: 396 celdas..." "solo_hueco":"Área actual: 108 celdas..." "multipoligono_A_y_B":"Área actual: 396 celdas..." "solo_B":"Área actual: 396 celdas..."
shp crs 32719 n geoms 1 tipo ['Polygon'] ... n anillos interiores [0]
```
- CONFIANZA: CONFIRMADO (latente)
- GRAVEDAD: 1

### A18. El «76 % de sombra el 25-oct» del README y de la página no es lo que muestra la tabla (78 %)
- ARCHIVO:LÍNEA: `README.md:35`, `docs/index.html:72`, `scripts/generar_plataforma.py:27`
- QUÉ PASA: 76 % sale de la regla «toca el polígono» (136 píxeles de origen); el visor, con su máscara de 117 celdas, da 78 %.
- CÓMO SE VE: el texto bajo la tabla dice 76 % y la fila del 25-oct dice 78 %.
- CÓMO REPRODUCIRLO: `python -I instrumentos/16_varios.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor salidas/10_stac_usgs_l2st.json`
- SALIDA CRUDA: `(iii) sombra 25-oct: centro 78.4% (n=111) | ponderado 78.6% | toca 76.5% (n=136)` y tabla `2026-10-25 | ... | 73.8 | 29.2 | 0% | 9% | 78% | 0% | 2.9%`
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 1

### A19. El título dice «septiembre a diciembre 2026» y los datos terminan el 28-nov
- ARCHIVO:LÍNEA: `README.md:1`, `docs/index.html:3`
- QUÉ PASA: no hay ninguna escena de diciembre.
- CÓMO SE VE: título de la pestaña y del README.
- CÓMO REPRODUCIRLO: instrumento 01 (última fila `2026-11-28`).
- SALIDA CRUDA: `{"fecha": "2026-11-28", ...}` es la última de 33 filas.
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 1

### A20. El orden por (fecha, tipo) pondría el día antes que la noche de una misma fecha UTC (hoy sin casos)
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:183`
- QUÉ PASA: `"dia" < "noche"` alfabéticamente, pero la nocturna (03:2x UTC) ocurre antes que la diurna (14:34 UTC) de la misma fecha.
- CÓMO SE VE: hoy no se ve; ninguna fecha tiene ambas.
- CÓMO REPRODUCIRLO: consola del visor, `ESC.map(e=>e.fecha).filter((f,i,a)=>a.indexOf(f)!==i)`
- SALIDA CRUDA: `"fechas_con_dia_y_noche":[]`
- CONFIANZA: CONFIRMADO (latente)
- GRAVEDAD: 1

### A21. El CSV descargado no dice sobre qué área ni cuántas celdas se calculó
- ARCHIVO:LÍNEA: `docs/index.html:152-153`
- QUÉ PASA: las columnas son fecha, pasada, hora_utc, satelite, origen, producto, escena, tmax_c, tmed_c y porcentajes. No incluye el número de celdas, el área ni la regla de máscara. `hora_utc` trae `~03:20` para las noches.
- CÓMO SE VE: dos CSV de áreas distintas son indistinguibles.
- CÓMO REPRODUCIRLO: leer `docs/index.html:152-153` o pulsar «Descargar tabla (CSV)».
- SALIDA CRUDA: `const h='fecha,pasada,hora_utc,satelite,origen,producto,escena,tmax_c,tmed_c,nube_pct,cirro_pct,sombra_pct,nieve_pct,nube_escena_pct';`
- CONFIANZA: CONFIRMADO (lectura de código; no descargué el archivo)
- GRAVEDAD: 1

### A22. `datos.json` no lo puede regenerar un tercero, y el repo no trae ninguna prueba
- ARCHIVO:LÍNEA: `README.md:44-51`, `scripts/generar_plataforma.py:181`, `scripts/descargar_noche.py:21-27`, `.gitignore`
- QUÉ PASA: el generador necesita `datos/` (tar del 10-nov), `datos_noche/` (credencial M2M y el cliente de `Landsat-v1`) y `datos_pc/`. Las tres carpetas están en `.gitignore`. No hay pruebas automáticas.
- CÓMO SE VE: quien clone el repo solo puede regenerar 9 de 33 fechas.
- CÓMO REPRODUCIRLO: `cat repo/.gitignore; git -C repo ls-files`
- SALIDA CRUDA: `/datos/  /datos_pc/  /datos_noche/  __pycache__/  .env  *.shp.xml`
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 1

### A23. El campo «escena» de las diurnas de Planetary Computer no trae la fecha de procesamiento
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:126-127` (`d.name`)
- QUÉ PASA: para 9 diurnas se guarda el id de Planetary Computer (`LC09_L2SP_233085_20261118_02_T1`), que no identifica la versión del producto; la del tar sí la trae (`LC08_L2SP_233085_20261110_20261124_02_T1`).
- CÓMO SE VE: en el CSV, la columna `escena` no permite saber qué versión de USGS se usó.
- CÓMO REPRODUCIRLO: instrumento 01; instrumento 16 parte (ii).
- SALIDA CRUDA: `(ii) LC09_L2SP_233085_20261118_02_T1 -> MTL en PC: LC09_L2SP_233085_20261118_20261119_02_T1 | en STAC USGS hoy: True`
- CONFIANZA: CONFIRMADO
- GRAVEDAD: 1

### A24. Las nocturnas llevan fecha UTC; a comienzos de septiembre esa hora cae en el día anterior en hora local
- ARCHIVO:LÍNEA: `scripts/generar_plataforma.py:158`, `docs/index.html:104` (la tabla no dice «UTC»; la ficha sí, `:129`)
- QUÉ PASA: 03:19 UTC es 23:19 del día anterior con UTC-4 y 00:19 del mismo día con UTC-3.
- CÓMO SE VE: al cruzar con la bitácora del observatorio en hora local, la noche del «2026-09-01» podría ser la del 31-ago.
- CÓMO REPRODUCIRLO: no medí el huso vigente en Chile en cada fecha.
- SALIDA CRUDA: `LC09_L1GT_119158_20260901_20260901_02_T2 2026-09-01T03:19:00.630597Z` (STAC USGS). El huso: SIN LOCALIZAR.
- CONFIANZA: SOSPECHA
- GRAVEDAD: 1

### A25. «De noche no hay máscara»: el catálogo de USGS lista un asset QA_PIXEL para cada nocturna
- ARCHIVO:LÍNEA: `README.md:35`, `docs/index.html:72`, `scripts/generar_plataforma.py:23`
- QUÉ PASA: los 34 items nocturnos del STAC L1 traen `qa_pixel` y `qa_radsat`. No pude leer su contenido (login), así que no sé si esa máscara sirve de noche. El docstring del generador dice «no entrega máscara útil», que es una afirmación distinta de la del README.
- CÓMO SE VE: relacionado con A04.
- CÓMO REPRODUCIRLO: instrumento 10.
- SALIDA CRUDA: `"qa_pixel": "https://landsatlook.usgs.gov/data/collection02/level-1/standard/oli-tirs/2026/120/158/LC09_L1GT_120158_20261127_20261127_02_T2/LC09_L1GT_120158_20261127_20261127_02_T2_QA_PIXEL.TIF"` ; `cloud None` en todas las nocturnas.
- CONFIANZA: SOSPECHA (existe el asset: confirmado; que sea utilizable: SIN DATO)
- GRAVEDAD: 1

## 4. Seguimientos, verificado limpio y sin dato

### SEGUIMIENTOS

- Cuando USGS reprocese la nocturna del 28-nov (RT), regenerar y comparar. Revisar si aparece la diurna del 26-nov (A05).
- Bajar el MTL de al menos una nocturna de cada satélite y comparar ML, AL, K1 y K2 con los diurnos (A09). El asset existe.
- Decidir una sola regla de máscara (centro de celda, cobertura o «toca») y que el README, la validación y el navegador usen la misma (A07, A08, A18).
- Corregir en origen la discrepancia grilla y límites (A06): o `bounds` con `n*p`, o `n` sin redondear.
- La función «zona de lava» de `b89d5d5` no está auditada. Si su polígono llega a tener huecos o varias partes, A17 deja de ser latente.
- USGS advierte sobre la emisividad del producto: «Since ASTER GED represents average emissivity for 2000-2008, the emissivity for any particular Landsat observation needs to be adjusted to the surface conditions at the time of Landsat overpass» y «C2 ST products may display areas of 'blockiness' over small surface targets» (https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature). En los píxeles del foco medí emisividad 0,958 a 0,960. No evalué cuánto sesga eso la temperatura sobre lava nueva.
- El 17-oct el 55,9 % del área tiene el bit de agua y el 15-sep el 29,7 % (instrumento 08). El visor no usa ese bit; lo anoto como indicio de que la máscara QA es poco fiable sobre el cráter.
- En el puerto 8765 de este computador hay un servidor de otra sesión exponiendo una carpeta de trabajo. No es parte de la auditoría, pero conviene que su dueño lo sepa.

### VERIFICADO LIMPIO (y contra qué vara)

- **Temperatura diurna, celda a celda, 9 fechas.** Vara: ventanas bajadas por mí de Planetary Computer, escala 0,00341802 y desplazamiento 149 del item STAC y de la página de USGS («Landsat Collection 2 surface temperature has a scale factor of 0.00341802 and an additional offset of 149.0 per pixel», https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products), muestreo propio con pyproj. Resultado: 97,3 a 98,1 % de las 110.889 celdas idénticas; el resto es el píxel vecino, con el centro de la celda a no más de 0,049 px del borde (transformador aproximado de GDAL). Control: desplazar 1 celda baja a 18 a 37 %; multiplicar el coeficiente por 1,01 baja a 0 %. (`salidas\05_recalculo_celdas.txt`, `salidas\06_discrepancias.txt`)
- **Bits de QA_PIXEL.** Vara: página de USGS y `classification:bitfields` de Planetary Computer. Bits 3, 2, 4 y 5 corresponden a nube, cirro, sombra y nieve. Máscara celda a celda: 99,7 a 100 % igual.
- **Aritmética del navegador** (decodificación int16, máximo, media, porcentajes, redondeo). Vara: mi réplica en Python sobre las celdas que marcó el navegador. 33 de 33 filas iguales. Control (máscara corrida 1 columna): lo detecta en 29 de 33; las 4 que no son noches planas donde el valor a 0,1 °C no cambia. (`salidas\08_estadisticas_area.txt`)
- **Conversión mapa a celda** (`aPix`). Vara: cobertura geométrica exacta del polígono sobre la grilla que declara `bounds`; predice exactamente las 117 celdas del navegador.
- **PNG SWIR y color natural.** Vara: recalculé el canal rojo de ambos con reflectancia `DN*2.75e-5-0.2` (primera coincidencia del regex en el MTL, que es la de nivel 2). 97,4 a 100 % de coincidencia sin desplazamiento; con 1 celda de desplazamiento cae a 19 a 66 % (salvo 23-sep y 1-oct, escenas casi uniformes por nube, donde la prueba discrimina poco). (`salidas\14_png_y_foco.txt`)
- **Coeficientes de banda 10 únicos por satélite** en los 10 MTL de Planetary Computer (4 de Landsat 8, 6 de Landsat 9, contando el 30-ago), como dice el README.
- **Inventario.** 10 diurnas y 23 nocturnas; las 23 noches calzan con la cadencia del STAC de USGS (22 presentes, la 23 es la RT); todas las nocturnas son L1GT; el 10-nov no está en Planetary Computer y sí en USGS; nube de escena 0,94 y 4,16 % el 7 y 15-sep; hora diurna 14:34; satélite correcto en las 33.
- **Versión del producto.** El `LANDSAT_PRODUCT_ID` de cada MTL servido por Planetary Computer es el que USGS lista hoy (10 de 10).
- **Sin saturación térmica de día.** Vara: banda ST_TRAD contra el tope del reescalado L1. Máximo 83,9 % del tope (2-nov), un solo píxel con el máximo en las 3 fechas calientes. De noche, derivado solo de `datos.json`: máximo único y margen de 15,9 °C o más al tope (parcial, sin DN).
- **Remuestreo de vecino más cercano.** 0,16 % de los píxeles de origen de la ventana quedan sin representar; 0 de los 136 que tocan el área. La T máx del área es igual a la nativa en las 9 fechas. Control con grilla de 15 m: 0 sin representar.
- **Tamaño de celda en terreno.** Geodésica WGS84: 30,04 m este a oeste y 29,91 m norte a sur en el centro. Error de área de 0,2 %.
- **Posición del foco nocturno.** La celda de máximo de las 8 noches calientes está a no más de 60 m (este a oeste) y 60 m (norte a sur) de la celda de máximo de las diurnas. Coherente con «algunas decenas de metros»; no es una medida de precisión.
- **Área.** `shape/area.shp`: 1 polígono sin huecos, EPSG:32719, 101.200,7 m². Sin celdas sin dato dentro del área en las diurnas.
- **Datos publicados.** Las 33 escenas de `datos.json` del sitio son idénticas a las del commit auditado.
- **«El script falla si alguno difiere».** Hay un `assert` en `generar_plataforma.py:147`. Leído, no ejecutado.

### SIN DATO

- Temperatura de brillo nocturna: no pude recalcular ninguna (sin DN ni MTL nocturnos).
- Diurna del 10-nov: no pude recalcularla (viene del tar).
- «Idénticos bit a bit al tar» (README:24): sin tar.
- «Validado contra NChillan_LST_Celsius_20261119.tif» (README:30): sin el archivo.
- «146 mil píxeles el 7-sep» del índice descartado (README:39): no hay código de eso en el repo.
- «Se revisó el catálogo USGS completo» (README:22): el catálogo M2M requiere login; solo vi el STAC público.
- Contenido de la máscara QA_PIXEL de las nocturnas.
- Comportamiento en navegadores distintos de Chromium 156.
- Si lo que el QA marca como sombra el 25-oct es roca oscura, ceniza o sombra real: miré el recorte RGB (`salidas\17_recortes_rgb_swir.png`) y se ve una zona oscura sin nubes, pero no lo medí.

## 5. Archivos

- Tabla de hallazgos: `<carpeta de auditoría>\hallazgos.csv`
- Instrumentos: `<carpeta de auditoría>\instrumentos\` (01 a 16; cada uno lleva en su encabezado las dos preguntas del instrumento y su control)
- Salidas crudas: `<carpeta de auditoría>\salidas\`
- Páginas de USGS leídas: `<carpeta de auditoría>\fuentes\`
