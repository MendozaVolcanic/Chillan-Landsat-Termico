# Estado del proyecto (traspaso)

## 2026-12-02, cierre de la sesión 1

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
