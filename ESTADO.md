# Estado del proyecto (traspaso)

## 0. Sesión 3 (2026-12-06): actualización automática

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Catálogo USGS al 6-dic | Revisado | 26-nov: solo L1TP RT, sin nivel 2. 28-nov noche: sigue RT. **Nuevas:** día 4-dic (L2 T1, 94 % de nubes en la escena), noche 5-dic (RT), noche 6-dic (T2, filas 158 y 159) |
| Pasadas nuevas en el sitio publicado | **Integradas** por el flujo: 4-dic día, 5-dic noche (RT), 6-dic noche; 36 pasadas | commit `2cbc4b5` del bot; sitio publicado con 36; issue n.º 2 con lo que hay que revisar a ojo |
| Generador que conserva lo publicado (`sumar_previas`) y prefiere T1/T2 sobre RT | Terminado | con los mismos crudos, `datos.json` sale idéntico salvo `generado` (commit `a228a5f`) |
| `scripts/actualizar.py` y `scripts/m2m.py` (cliente M2M propio) | Terminado | catálogo y 4 escenas bajadas en la simulación; sin token sale con error 1 |
| Flujo `.github/workflows/actualizar.yml`, diario 13:30 UTC | Subido (`17b3401`) | corrida 47718296694 sin secrets: falla en «Exigir credenciales» y abre el issue n.º 1 |
| Secrets `USGS_USERNAME` y `USGS_M2M_TOKEN` en el repo | Cargados el 2026-12-07 00:08 UTC (Claude, con autorización de Nicolás) | `gh secret list` |
| Ciclo positivo en Actions (bajar, pruebas en Linux, push, Pages, sitio) | **Probado** | corrida 47720456540 verde: 27 de 27 pruebas en Linux, Pages compilado, sitio comprobado, issue n.º 2 abierto. Su `datos.json` es idéntico celda a celda al de la simulación local; solo difieren `bounds`, `area` y `lava` en 3 nanómetros (redondeo de PROJ en Linux) |
| Textos del visor que envejecían (33, 23 noches, 216 celdas, «2-dic») | Terminado | calculados de `datos.json` o fechados «hasta el 28-nov» |
| Pruebas | 27 de 27 en la página real y en la simulada con 36 pasadas | `python -m pytest tests -q` |
| Registro de credenciales (fila 7b) y mapa del workspace | Actualizados en disco | esos dos archivos no se versionan (ignorados en workspace-guias) |

### b. Decisiones que espera el dueño

Siguen las tres de la sesión 2 (tabla b del bloque 0-prev): ámbito CPLT (recomendación: **sí**, más claro ahora que el visor se actualiza solo y clasifica noches nubladas), cortes de la línea (mantener) y umbral de 25 % (mantener). Nueva:

| # | Pregunta | Recomendación |
|---|---|---|
| 4 | Noche del 6-dic: gradiente −4,8 °C/km, la primera que cae en el tramo que separaba despejadas (−5,8 a −9,6) de nubladas (−3,9 a +2,9). La regla la marca nublada. La onda corta no ve nada (0,39 W/m²/sr/µm contra 15 a 32 en las noches activas, y 21,6 el 20-nov con nube delgada). | Dejarla nublada y mirarla junto a las próximas noches: con Landsat solo no se distingue nube espesa de una baja de actividad. Contrastar con otra fuente (OVDAS, MIROVA, VIIRS) antes de leerla como cambio. |

### c. Lo aprendido

- **(Proyecto)** USGS escribe la extensión en mayúsculas en el `entityId` de las descargas (`..._MTL_TXT`): por eso el MTL de nivel 2 «no siempre se emparejaba» (comentario de `descargar_bandas_m2m.py`). Se compara sin distinguir mayúsculas.
- **(Proyecto)** `datos.json` contiene todo lo que el visor usa de cada pasada: sirve de memoria para un flujo sin crudos, y la regeneración incremental da lo mismo que la completa.
- **(Proyecto)** Tres pruebas tenían conteos o listas fijas; con datos que crecen, una prueba tiene que leer lo esperado del mismo sitio que prueba. Las pruebas atraparon el problema antes de publicar: es la razón de correrlas en el flujo.
- **(Workspace)** `python -I` ignora `PYTHONIOENCODING`: un script que imprime «−» o «°» en Windows tiene que hacer `sys.stdout.reconfigure(encoding="utf-8")`.

### d. Problemas abiertos

- CONFIRMADO: sin secrets el flujo falla en voz alta (corrida 47718296694, issue n.º 1, ya cerrado).
- CONFIRMADO: el ciclo completo funciona en Actions (corrida 47720456540).
- No verificado con un caso real: el reemplazo de una RT por su T2 (la regla está probada en el generador; el primer caso será la noche del 28-nov o la del 5-dic).
- `scripts/escenas_omitidas.json` se crea solo si una escena del catálogo viene vacía en la ventana; no ocurrió.

### e. Qué le toca a Nicolás

1. Issue n.º 2: mirar el 4-dic en «Color real» y la noche del 6-dic (tramo dudoso).
2. Si rota el token M2M, actualizar los secrets de Landsat-v1 **y** de este repo (`REGISTRO_CREDENCIALES.md` fila 7b).

### f. Prompt para la próxima sesión

```text
Proyecto Chillan-Landsat-Termico (repo MendozaVolcanic/Chillan-Landsat-Termico, visor https://mendozavolcanic.github.io/Chillan-Landsat-Termico/). Usa /retomar: lee ESTADO.md bloque «0. Sesión 3».
1. Comprueba que el flujo diario «Actualizar pasadas Landsat» sigue verde (gh run list --workflow actualizar.yml) y que no hay issue «Falla la actualizacion» abierto.
2. Revisa los issues «Pasadas nuevas en el visor»: fechas de día a revisar a ojo (sumar a REVISION_VISUAL lo que Nicolás diga).
3. Cuando USGS publique el nivel 2 del 26-nov y la T2 del 28-nov, confirma que el flujo los integró y reemplazó la RT.
4. Decisiones abiertas: tabla b (CPLT, cortes, umbral, noche del 6-dic).
```

## 0-prev. Cierre de la sesión 2 (2026-12-06, histórico)

Estado fijado sin trabajo en vuelo: `main` en `7d8ac54`, igual al remoto; sin tareas ni procesos corriendo. 29 commits desde `ef7d158` (traspaso de la sesión 1).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Visor publicado | Terminado | https://mendozavolcanic.github.io/Chillan-Landsat-Termico/ ; Pages compilado desde `e97cea0` (el último commit solo toca ESTADO.md) |
| Sección «Por qué las imágenes de noche son distintas», con fuentes leídas | Terminado | LSDS-1619 v6 sec. 3.2; LSDS-1574 sec. 5.3; usgs.gov niveles y FAQ; Blackett 2014 |
| Noches nubladas por enfriamiento con la altura (campo `gradiente_altitud`) | Terminado | `auditoria/nubes_noche/`; verificación por dos caminos, diferencia 0,04 °C/km |
| Días con nubes: celda más caliente marcada y nube ≥ 25 % del área; `REVISION_VISUAL` manda (7 y 15-sep despejados, 18-nov nube) | Terminado | `docs/index.html`, función `nubladoDia` |
| Gráfico: pasadas con nubes huecas y sin unir; línea cortada tras 16 días sin dato; opciones día y noche juntos / ocultar nubes; fechas cada 5 días; leyenda con símbolos; descarga PNG | Terminado | commits `31b6e63` a `e97cea0` |
| Descarga de datos con selector de pasadas (8 opciones) y columnas de nubes y tipo de temperatura | Terminado | `tests/test_8_descarga_enlaces_ancho.py` |
| Pruebas de regresión | 27 de 27 verdes | `python -m pytest tests -q`, unos 3 minutos; rojo documentado en `tests/LINEA_BASE_ROJA*.txt` |
| Cuatro auditorías: valores, uso, comprensión 1 y 2 | Hechas; 13 hallazgos menores de la segunda revisión pendientes | `auditoria/`, lista en el bloque «cuarta parte» |
| Pasada de día del 26-nov (nivel 2) y noche del 28-nov en T2 | Esperando a USGS | catálogo M2M revisado el 2-dic: 26-nov solo L1TP RT, 3 % de nubes |
| Descarga automática de pasadas nuevas | No hecha | se encargó a la sesión 3 (ver f) |

### b. Decisiones que espera el dueño

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿El visor entra en el ámbito de la Resolución CPLT N°372 (transparencia algorítmica)? Clasifica noches como nubladas para apoyar la vigilancia y está público. | a) sí, hacer su ficha publicable; b) no, es un estudio puntual | **a)**: si queda con actualización automática deja de ser estudio puntual y la regla del CLAUDE.md («desplegado y público = en producción») lo incluye. |
| 2 | «Tiene muchos saltos» (pregunta del 2-dic): ¿se refería a los cortes de la línea? | a) mantener el corte tras 16 días sin dato; b) unir siempre | **a)**: entre el 18-sep y el 9-oct no hay medición; unir dibuja un calentamiento que nadie midió. |
| 3 | Umbral de nube sobre el área para un día hueco (25 %) | a) mantener y sumar fechas a `REVISION_VISUAL` a medida que se revisen; b) otro umbral | **a)**: la máscara de USGS falla sobre el volcán nevado; la revisión a ojo es la fuente de verdad. |

### c. Lo aprendido

- **(Workspace, reglas de auditoría)** Una auditoría de valores y una de uso no ven si la página comunica: hacen falta un eje de **comprensión** (un revisor que intente responder las preguntas del usuario final solo con la página) y, sobre todo, el **uso del dueño**. Cada defecto grave de esta sesión lo encontró Nicolás usando la página. Destino: memoria `feedback_auditoria_incluye_uso.md` (actualizada en este cierre).
- **(Proyecto)** Una curva que une datos inválidos con válidos produce una conclusión falsa aunque cada punto esté bien calculado: noches nubladas parecían apagones.
- **(Proyecto)** La máscara de nubes de USGS (CFMask) se equivoca sobre este volcán nevado (marca nube el 7-sep sin nube visible) y su versión nocturna viene vacía. Ningún umbral separó el 7-sep del 18-nov: la revisión a ojo manda.
- **(Proyecto)** Una afirmación «obvia» de teledetección (de noche el cráter resalta más en la banda térmica) resultó falsa en estos datos: medir sobre el producto antes de escribirla.
- **(Workspace)** Antes de commitear salidas de herramientas en un repo público, buscar rutas locales (`git grep "C:.Users" HEAD`).
- **(Workspace)** Una comparación de imágenes tiene que usar la zona común: `comun.dif` daba 1,0 por una diferencia de 2 px de alto.

### d. Problemas abiertos e hipótesis

- CONFIRMADO: el nivel 2 del 26-nov no estaba publicado el 2-dic. El 10-nov tardó dos semanas de RT a nivel 2. SOSPECHA: saldrá hacia el 10-dic (es una estimación por analogía).
- CONFIRMADO: la noche del 28-nov es versión RT (preliminar) de USGS.
- SOSPECHA: una inversión térmica en una noche despejada aplanaría el gradiente y se marcaría como nublada; no medido.
- SOSPECHA: el 4 y el 20-nov fueron nube delgada (la onda corta ve brillo en el cráter).
- SOSPECHA: brillo al norte del cráter el 27-nov, fuera del área; sin investigar.
- CONFIRMADO: una corrida de pytest dio «1 error» transitorio y la siguiente pasó entera; causa no investigada.
- No verificado: el CSV «para Excel» no se abrió en un Excel real.

### e. Cerrado, no rehacer

- Por qué no hay nivel 2 de noche: confirmado en LSDS-1619 v6 sec. 3.2 punto 6 (NDVI y NDSI de bandas reflectivas).
- El QA_PIXEL nocturno no sirve: todas las celdas válidas valen 0 en las 35 escenas (`auditoria/nubes_noche/`).
- Contraste día y noche en la banda térmica: dispersión del entorno 1,8 °C de día y 3,2 °C de noche, sin celdas con nube (`scripts/contraste_dia_noche.py`). La ventaja de la noche está en la onda corta.
- Elegir el área del cráter no elimina los valores bajo cero: 14 de 16 son nubes y 2 noches frías antes de la actividad.
- U01 a U27, C01 a C18 y D01 a D17 (parcial) respondidos en `auditoria/*/RESPUESTA*.md`.
- Limpieza (6-dic): borrados `datos_noche_extra/` y el temporal de la sesión; se conservan `datos/`, `datos_pc/`, `datos_noche/`.

### f. Prompt para la próxima sesión

```text
Proyecto Chillan-Landsat-Termico (carpeta del proyecto en el computador de Nicolás, repo MendozaVolcanic/Chillan-Landsat-Termico, rama main, visor https://mendozavolcanic.github.io/Chillan-Landsat-Termico/). Usa /retomar: lee ESTADO.md (bloque «0. Cierre de la sesión 2») y comprueba contra el código y el remoto antes de creerle.

Objetivo: que el visor se actualice solo cuando USGS publique pasadas nuevas sobre el cráter (día: nivel 2, path 233 row 085; noche: nivel 1, paths 119 y 120), sin que Nicolás tenga que pedirlo.
1. Revisa ahora el catálogo USGS M2M (token en ..\Landsat-v1\.env; cliente en ..\Landsat-v1\landsat_downloader.py): ¿salió el nivel 2 del 26-nov? ¿el 28-nov pasó a T2? Si sí, bájalos (scripts/descargar_pc.py o descargar_bandas_m2m.py, descargar_noche.py, descargar_mtl_noche.py), regenera con scripts/generar_plataforma.py, corre python -m pytest tests -q, commitea, sube y verifica en el sitio.
2. Diseña la automatización. Opciones: GitHub Actions programado (necesita el token M2M como secret: antes, fila en REGISTRO_CREDENCIALES.md §2; y los datos crudos no están en git, así que el flujo tendría que bajar solo ventanas recortadas) o una tarea programada local. Elige con argumento, implementa, y prueba un ciclo completo. Ojo: un secret ausente en Actions se lee como string vacío, no como error (detector de pipelines zombie del CLAUDE.md global).
3. Al integrar pasadas nuevas: nubes de día con nubladoDia y REVISION_VISUAL (pide a Nicolás revisar a ojo las nuevas en color real); noches con gradiente_altitud (> -5 °C/km = nublada); la escena RT se reemplaza por la T2 cuando exista.
4. Decisiones abiertas del dueño en la tabla b del traspaso (CPLT, cortes de línea, umbral).
Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; commit por cambio y push verificado; nada de rutas locales en el repo público; pruebas en verde antes de publicar.
```


## 0-prev. 2026-12-02, sesión 2, cuarta parte: pruebas nuevas y segunda revisión de comprensión (histórico)

**Verificado:** 27 de 27 pruebas (19 previas y 8 nuevas para los defectos que encontró Nicolás usando la página). Cada prueba nueva dio rojo contra la versión con su defecto (`tests/LINEA_BASE_ROJA_2.txt`). Una corrida dio «1 error» transitorio y la siguiente pasó entera: vigilar si se repite.

**Corregido de la segunda revisión** (`auditoria/comprension2_2026-12-02/INFORME_COMPRENSION_2.md`, 25 hallazgos):
- **D01:** el umbral de nube sobre el área bajó de 50 a 25 %. Con un área dibujada, el 18-nov tenía 38 % de nube y quedaba lleno.
- **D02:** la línea se corta tras más de 16 días sin pasada válida.
- **D03, D07, D17:** inicio del calor y del flujo por separado, y por qué la zona fija es más chica que la del 27-nov.
- **D04, D05, D06:** columnas nuevas en el archivo (tipo de temperatura, pasada con nubes, celdas calientes).
- **D10, D11, D16, D19:** filas con nubes en gris, celular, eje en día-mes.
- **Pedidos de Nicolás:** opción de día y noche en una sola línea, opción de ocultar las pasadas con nubes, y fechas cada 5 días en el eje.

**Pendientes de la segunda revisión, sin hacer:**
- **D08:** la baja del 28-nov (escena preliminar) sin referencia de variación normal.
- **D09:** el 10-oct se llama «débil», pero la onda corta lo ve claro.
- **D12:** «Marcar nubes» pinta todo el 7-sep como nubes altas.
- **D13:** sin incertidumbre para la noche ni para el área caliente.
- **D14:** el 7-sep tiene veredictos distintos según la vista.
- **D15:** el gráfico de nubes marca 81 % el día del máximo (2-nov).
- **D18:** en «Temperatura», un día cubierto parece mostrar el terreno.
- **D20:** textos largos.
- **D21:** punto decimal en la tabla y coma en la ficha.
- **D22:** enlaces que nombran un archivo y abren una carpeta.
- **D23:** «35 escenas».
- **D24:** explicaciones solo en texto emergente.
- **D25:** encabezado del archivo.

**Limpieza (6-dic):** se borró `datos_noche_extra/` (24 MB: QA_PIXEL nocturno vacío y banda 11, que el visor no usa; se baja de nuevo con `python -I scripts/nubes_noche.py bajar`) y el temporal de la sesión (401 MB, ya resguardado en `auditoria/` y `tests/`). Se conservan `datos/`, `datos_pc/` y `datos_noche/`, necesarios para regenerar cuando salga el 26-nov.

**Umbrales que son juicio, no medición:** nube ≥ 25 % del área para un día hueco; corte de línea a los 16 días; noche nublada si el terreno se enfría menos de 5 °C/km (este sí se midió, con 23 noches).

## 2026-12-02, sesión 2, tercera parte: comprensión (histórico)

**Verificado en el sitio publicado** (commit `e219a42`): 19 de 19 pruebas contra el sitio público. El gráfico se revisó en una captura.

**Origen:** al usar la página surgió la duda de por qué había noches con temperaturas altas y otras con valores bajo 0, si de noche no se calculaba temperatura. Dos auditorías (valores y uso) no habían visto esa confusión. Un revisor sin contexto usó la página como geólogo (`auditoria/comprension_2026-12-02/`, 18 hallazgos, 17 corregidos).

**Hecho:**
- **El gráfico no une las pasadas con nubes a la curva.** Van en una franja «nubes» al pie, sin valor. Antes la curva caía a −20 o −35 °C y parecía que la actividad se apagaba.
- Sobre el gráfico se explica que de noche sí se mide: es temperatura de brillo, sin corregir. Tabla, galería y botón lo dicen también.
- «¿Por qué hay valores bajo cero?» reescrito con datos. Con el polígono del cráter, 14 de los 16 máximos bajo cero son de nubes, y elegir el área no ayuda porque la nube tapa el cráter. Los otros 2 son noches frías antes de la actividad (8 y 9-sep). La columna «Entorno» no depende del área.
- **Se corrigió una afirmación falsa:** «no hubo actividad hasta el 3-oct». 5 de esas 9 noches estaban nubladas, así que el inicio quedó entre el 17-sep y el 10-oct.
- Evolución de la zona caliente noche a noche: 4 celdas el 10-oct, 134 el 18-oct y 228 el 27-nov. La ficha de cada noche lo muestra.
- La tabla marca las noches nubladas. La página abre en la última pasada despejada.
- Después (`32a4bb9`, `be241a2`): las referencias a la sección nocturna son enlaces; los títulos, la ficha y la tabla dicen el área elegida; la temperatura de brillo se define junto al gráfico. La descarga tiene un selector de qué pasadas bajar (todas, día, noche, despejadas, la tabla o la fecha seleccionada), con el conteo y una nota de las columnas.

**Pendientes:**
1. Hacia el 10-dic, nivel 2 del 26-nov y versión T2 del 28-nov. Al regenerar, correr `python -m pytest tests -q`.
2. C13: el 27-nov hay brillo al norte del cráter, fuera del área, sin investigar.
3. SOSPECHA: inversión térmica en noche despejada; 4 y 20-nov dudosas (bajo cero en la banda térmica, con brillo en la onda corta).
4. Abrir el CSV «para Excel» en un Excel real.

**Lección:** una auditoría de valores y una de uso no ven si la página comunica. Hace falta un tercer eje: un revisor que intente responder las preguntas del usuario final solo con la página. Una curva que une datos inválidos con válidos produce una conclusión falsa aunque cada punto esté bien calculado.

## 2026-12-02, sesión 2, segunda parte: pendientes cerrados (histórico)

**Verificado en el sitio publicado** (commit `1ca6849`): `python -m pytest tests -q` con `URL_VISOR` apuntando al sitio da 19 de 19, consola sin errores.

**Hecho:**
- **Noches nubladas (U20, A25).** El QA_PIXEL nocturno de USGS viene vacío (todas las celdas válidas en 0): no sirve. El criterio nuevo es el enfriamiento del terreno con la altura (DEM Copernicus GLO-30): nublada si baja menos de 5 °C por km. Las 12 noches despejadas dan entre −5,8 y −9,6, y las 11 nubladas entre −3,9 y +2,9, sin traslape. Lo confirma que en las nubladas el cráter pierde su exceso (3,2 °C o menos). Verificado por un segundo camino (`auditoria/nubes_noche/verificacion_independiente.py`, diferencia 0,04 °C/km). **El criterio viejo dejaba sin aviso 8 noches, entre ellas el 3 y el 4-nov, en pleno período activo.** Campo nuevo `gradiente_altitud` en `datos.json`, calculado por `scripts/generar_plataforma.py`. Al regenerar, solo cambió ese campo.
- **Pruebas de regresión (A22):** `tests/`, 19 pruebas pytest con clics reales y paridad numérica contra Python. La línea base roja contra `ef7d158` falla en 13 de 19. Tardan unos 2,5 minutos.
- U14 (botón para borrar el área dibujada), U19 (nota bajo el gráfico), U21 (botón «Descargar para Excel» con punto y coma y coma decimal; **no se abrió en Excel**), U24 (siglas explicadas donde aparecen).

**Pendientes:**
1. Hacia el 10-dic, nivel 2 del 26-nov y versión T2 del 28-nov (ver más abajo). Al regenerar, correr `python -m pytest tests -q`.
2. SOSPECHA sin medir: una inversión térmica en una noche despejada también aplanaría el gradiente. El 4 y el 20-nov quedaron como dudosas: en la banda térmica parecen nubladas, pero la onda corta ve brillo en el cráter.
3. Abrir el CSV «para Excel» en un Excel real con configuración chilena.

**Lecciones:**
- Un umbral de temperatura absoluta para detectar nubes confunde «noche fría» con «nube». La física del terreno (gradiente con la altitud) separó las noches sin traslape.
- El instrumento del auditor tenía un sesgo: `dif` daba 1,0 si las capturas difieren en 2 px de alto. Lo detectó quien escribió las pruebas. Cualquier diferencia de imágenes tiene que comparar la zona común.
- Antes de commitear salidas de herramientas, buscar rutas locales (`git grep "C:.Users" HEAD` tiene que dar vacío; el repo es público).

## 2026-12-02, cierre de la sesión 2 (primera parte, histórico)

**Verificado en el sitio publicado** (commit `6b670a4`, Pages "built", pruebas Playwright con clics reales contra la URL pública, consola sin errores).

**Hecho en esta sesión:**
1. **Sección «Por qué las imágenes de noche son distintas»** en `docs/index.html`, con fuentes leídas en la sesión: LSDS-1619 v6 sec. 3.2 puntos 5 y 6 (la hipótesis queda **confirmada**: USGS no produce temperatura de superficie de noche porque el ajuste de emisividad ASTER GED usa NDVI y NDSI de bandas reflectivas), LSDS-1574 v5.0 sec. 5.3 (temperatura de brillo = emisividad 1), páginas USGS de niveles (L1GT sin puntos de control, normalmente bajo 30 m) y FAQ (órbita ascendente, nubosidad −1), noticia EROS 13-abr-2026 y Blackett 2014 (onda corta de noche).
   - **Corrección de una creencia previa:** «sin sol el cráter resalta más en la banda térmica» no tenía fuente y los datos no la respaldan: la dispersión del entorno es 3,2 °C de mediana de día y de noche (`scripts/contraste_dia_noche.py`, salida en `auditoria/contraste_dia_noche_salida.txt`). Con entorno nevado el fondo diurno también es parejo. La ventaja real de la noche está en la onda corta. Se corrigieron las frases que lo afirmaban.
   - Ninguna fuente da la dirección neta del efecto atmosférico; la página dice que puede ir hacia arriba o hacia abajo. Lo de «queda bajo la real» se afirma solo por emisividad (por definición).
2. **Auditoría de uso** (`auditoria/uso_2026-12-02/`): revisor sin contexto, clics reales, línea base roja aprobada. 27 hallazgos; 23 corregidos, 2 en parte, U20 y U21 pendientes, U22 no es defecto. Detalle en `RESPUESTA_USO.md`. Los dos graves: escala fija que dejaba las noches negras (ahora automática por fecha, entorno −25 a +80 °C) y el criterio de nubes que mandaba descartar el 2-nov (95 °C); ahora decide si la **celda más caliente** está marcada como nube o borde.
3. **Catálogo USGS al 2-dic:** la pasada de día del **26-nov existe solo como L1TP RT** (3 % de nubes en la escena), **sin nivel 2**; la nocturna del **28-nov sigue RT**. No se regeneró nada (el método de día exige nivel 2). El 10-nov tardó dos semanas de RT a nivel 2: esperar ~10-dic.

**Pendientes, en orden:**
1. Hacia el 10-dic, revisar si salió `LC08_L2SP_233085_20261126_*` y si el 28-nov pasó a T2; si sí, bajar (`scripts/descargar_pc.py` o M2M) y regenerar con `scripts/generar_plataforma.py`. Actualizar el párrafo del 26-nov en «Cómo leer esto».
2. U20 (criterio de noche nublada: 3 noches con el mismo patrón quedan sin marca) y U21 (CSV con coma en Excel chileno).
3. De la auditoría de valores: A22 (pruebas de regresión; los scripts de `auditoria/uso_2026-12-02/reprueba/` sirven de base) y A25 (máscara de nubes nocturna sin medir).

**Lecciones:**
- Una afirmación «obvia» de teledetección (contraste nocturno) resultó falsa en estos datos: medir sobre el producto antes de escribirla.
- La primera escala automática (−10/+70) pasó mi prueba de diferencia media pero no la métrica del auditor (fracción de píxeles con cambio visible): el fondo quedaba morado casi negro. Validar una corrección visual con la métrica de quien encontró el defecto, y mirar la captura.
- Un control que se deshabilita rompe instrumentos que lo aprietan en bucle (`ir_a_primera`): ajustar el instrumento, no la página.

## 2026-12-02, cierre de la sesión 1 (histórico)

**Qué es:** visor térmico Landsat 8/9 de Nevados de Chillán, 1-sep a 28-nov 2026, publicado en https://mendozavolcanic.github.io/Chillan-Landsat-Termico/ (repo público `MendozaVolcanic/Chillan-Landsat-Termico`, rama `main`, Pages desde `docs/`). Último commit verificado en el sitio: `fb17bb3`.

**Qué tiene hoy (verificado en el navegador y contra Python):**
- 33 pasadas: 8 de día del equipo (OneDrive), 2 de día descargadas (7 y 15-sep), 23 de noche (USGS M2M).
- Botones de capa (temperatura, color real, falso color infrarrojo, solo mapa) que funcionan en todas las fechas; color real desactivado de noche con explicación.
- Galería con cada pasada recortada al área (color real de día, infrarrojo de noche).
- Tres áreas: polígono del equipo, zona de lava (anomalía nocturna, 216 celdas), dibujo manual.
- Tabla y gráficos: máximo (píxel más caliente), promedio, entorno, exceso sobre el entorno, margen de error (ST_QA), nubes por tipo dentro del área, celdas saturadas.
- Sección de método, controles, limitaciones y fuentes (verificadas en Crossref y en páginas USGS).
- Auditoría externa en `auditoria/` (25 hallazgos, ninguno grave; 22 corregidos) y `auditoria/RESPUESTA.md`.

**Datos locales (fuera de git):** `datos/`, `datos_pc/`, `datos_noche/` en esta carpeta. Las nocturnas y el 10-nov se bajan con el token M2M de `../Landsat-v1/.env`.

**Pendientes, en orden:**
1. **Explicar en la página por qué las nocturnas son distintas** (pedido de Nicolás). Hay que verificar con fuente, no de memoria, por qué USGS no produce nivel 2 (temperatura de superficie) de noche. Hipótesis a confirmar: el producto ST ajusta la emisividad con NDVI y nieve calculados de bandas reflectivas, que de noche no tienen señal (revisar Malakar y otros, 2018, y la guía de producto L2 de USGS, LSDS-1619). Explicar además: sin sol no hay calentamiento de laderas (más contraste); temperatura de brillo = sin corrección de atmósfera ni emisividad (queda bajo la real); otra órbita (paths 119/120, pasada ascendente) y nivel L1GT (ubicación sin puntos de control).
2. **Auditoría de uso** (nueva regla: memoria `feedback_auditoria_incluye_uso.md`): un revisor sin contexto que use la página como geólogo, apretando cada control en cada fecha, leyendo los textos. La primera auditoría solo revisó valores y no vio botones muertos.
3. Revisar si la pasada de día del 26-nov apareció en el catálogo USGS y si la nocturna del 28-nov (RT) pasó a T2; si es así, regenerar.
4. Hallazgos pendientes de la auditoría: A22 (pruebas de regresión), A25 (máscara de nubes nocturna sin medir).

**Lecciones de esta sesión:**
- El M2M de USGS entrega todas las bandas y el MTL de las nocturnas; la URL de descarga no trae el nombre del archivo, se empareja por `entityId` (ver `scripts/descargar_bandas_m2m.py`).
- Un Pages que se queda en "building" puede ser una caída de red de GitHub (falló bajando `jekyll-build-pages`); un nuevo push lo resuelve.
