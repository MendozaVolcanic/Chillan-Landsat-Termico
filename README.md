# Nevados de Chillán: térmico Landsat, septiembre a noviembre 2026

Visor de la banda térmica (banda 10) de Landsat 8 y 9 sobre el cráter de Nevados de Chillán, del 1 de septiembre al 28 de noviembre de 2026, con pasadas diurnas y nocturnas.

> Herramienta de análisis. No reemplaza los canales oficiales de SERNAGEOMIN/OVDAS.

## Qué tiene el visor (`docs/index.html`)

- Mapa con temperatura de la banda 10, falso color SWIR (7-6-5) y color natural, por fecha.
- **Origen de cada escena**: las que tenía el equipo y las que se descargaron después, al detectar que faltaban.
- **Nubosidad calculada sobre el área de análisis**, no sobre la escena completa, separada en nube, borde de nube, cirro, sombra y nieve, con un gráfico del porcentaje en cada pasada.
- **Tres áreas**: el polígono enviado por el equipo (cráter), la zona de lava (anomalía térmica nocturna, calculada de los datos) y una selección manual dibujada en el mapa. La tabla y los gráficos se recalculan para todas las fechas. El área y la tabla se pueden descargar (GeoJSON y CSV).
- **Anomalía**: temperatura máxima del área menos el fondo de la ventana, para comparar fechas y reconocer noches nubladas.
- **Incertidumbre** de la temperatura diurna (ST_QA de USGS) y celdas con SWIR saturado.
- Una sección de método en la misma página: cálculo paso a paso, controles, limitaciones y fuentes.

## Inventario de escenas

| Origen | Escenas | Fuente |
|---|---|---|
| Equipo (OneDrive) | 8 diurnas: 23-sep, 1, 9, 17 y 25-oct, 2, 10 y 18-nov | tar USGS L2SP |
| Descargadas: diurnas que faltaban | 7-sep y 15-sep (casi despejadas: 0,9 % y 4 % de nubes en la escena) | Microsoft Planetary Computer, copia del USGS Collection 2 L2 |
| Descargadas: nocturnas | 23 noches entre el 1-sep y el 28-nov | USGS M2M, nivel 1 |

Se revisó el catálogo USGS el 2-dic-2026: no hay más pasadas Landsat 8/9 sobre el cráter en el período. La pasada diurna esperada para el 26-nov no figuraba ese día ni en nivel 1 ni en nivel 2; puede publicarse después. La nocturna del 28-nov es de nivel RT (provisional).

Los píxeles de las diurnas del equipo se leen de Planetary Computer. Se comprobó con la escena del 18-nov que son idénticos bit a bit a los tar originales. La del 10-nov no está en Planetary Computer y se lee del tar.

## Cómo se calcula

**Por qué de día y de noche.** De día el producto USGS de nivel 2 entrega temperatura de superficie, corregida por atmósfera y emisividad. Pero el sol calienta las laderas, sobre todo las que miran al este, y eso compite con el calor del volcán. De noche ese calentamiento desaparece y lo caliente es calor propio del volcán. USGS solo procesa las nocturnas a nivel 1, así que para ellas se calcula **temperatura de brillo**, sin corrección atmosférica:

- Día: `T(K) = DN × TEMPERATURE_MULT_BAND_ST_B10 + TEMPERATURE_ADD_BAND_ST_B10`, con los coeficientes del MTL de cada escena. Validado contra `NChillan_LST_Celsius_20261119.tif`, con coincidencia exacta.
- Noche: `L = ML × DN + AL`, `T = K2 / ln(K1 / L + 1)`, con ML, AL, K1 y K2 del MTL de cada escena nocturna (`scripts/descargar_mtl_noche.py`).

Día y noche no se comparan en valor absoluto. Las nocturnas son L1GT (sin puntos de control en tierra), así que su ubicación es menos precisa.

**Nubes.** Se usa la máscara QA_PIXEL (bits 3 nube, 1 borde de nube o nube dilatada, 2 cirro, 4 sombra, 5 nieve), contada solo dentro del área. La sombra se informa aparte porque el algoritmo confunde la lava y la roca oscura con sombra de nube: marcó más de tres cuartos del cráter el 25-oct, con cielo despejado. De noche no se usa máscara; una noche nublada se reconoce por el fondo muy frío y la anomalía cercana a cero.

**Zona de lava.** Celdas que de noche superan en más de 15 °C a la mediana de la ventana en al menos 2 noches. Da 0 celdas en las 9 noches entre el 1-sep y el 3-oct (control negativo) y 216 celdas (unas 19 ha) en total. Por el píxel térmico de 100 m, el contorno es más ancho que la lava real.

**Resolución.** El sensor térmico tiene píxel nativo de 100 m, entregado remuestreado a 30 m. Un foco menor se mezcla con el entorno frío y se ve más tibio de lo que es.

**Descartado.** Se probó un índice automático de puntos calientes (tipo NHI, Marchese y otros, 2019) con reflectancia de superficie y dio falsos positivos masivos (146 mil píxeles el 7-sep, sin actividad). Hacerlo bien requiere nivel 1 diurno.

## Reproducir

```
python -I scripts/descargar_pc.py shape/area.shp datos_pc 2026-08-25 2026-12-03
# nocturnas: cargar ../Landsat-v1/.env (token M2M de USGS) en el entorno
python -I scripts/descargar_noche.py shape/area.shp datos_noche 2026-09-01 2026-12-02
python -I scripts/descargar_mtl_noche.py datos_noche
python -I scripts/extraer.py <carpeta_con_tars> shape/area.shp datos   # solo para el 10-nov
python -I scripts/generar_plataforma.py
```

`scripts/descargar_noche.py` reutiliza el cliente M2M del repositorio hermano `Landsat-v1`. Los datos descargados (`datos*/`) quedan fuera de git; el sitio usa solo `docs/`.

El área de interés (`shape/area.shp`, UTM 19S) la entregó el equipo.

## Auditoría externa

Un revisor sin contexto previo auditó el commit `2c917f9`: 25 hallazgos, ninguno de gravedad 4 o 5. Informe, scripts de medición y la respuesta a cada hallazgo en `auditoria/` (ver `auditoria/RESPUESTA.md`).
