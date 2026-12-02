"""21_escribir_hallazgos_csv.py
No mide el visor: escribe hallazgos.csv con el modulo csv (comillas y comas bien escapadas) y lo
vuelve a leer para comprobar numero de filas y columnas.
Uso: python -I 21_escribir_hallazgos_csv.py <hallazgos.csv>
"""
import csv
import sys

sys.stdout.reconfigure(encoding="utf-8")
C = ["id", "titulo", "archivo_linea", "confianza", "gravedad", "eje", "comando_reproduccion", "salida_cruda"]
I08 = "python -I instrumentos/08_estadisticas_area_independiente.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor salidas/07_navegador_commit_auditado.json"
I10 = "python -I instrumentos/10_stac_usgs_inventario.py repo/shape/area.shp 2026-08-25T00:00:00Z 2026-12-03T00:00:00Z landsat-c2l1 salidas/10_stac_usgs_l1.json"
I16 = "python -I instrumentos/16_varios.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor salidas/10_stac_usgs_l2st.json"
SRV = "python -I -m http.server 8931 --bind 127.0.0.1 --directory repo/docs ; abrir http://127.0.0.1:8931/index.html ; consola: "
H = [
    ("A01", "Area dibujada fuera de la imagen por el este u oeste: el visor entrega la temperatura de una celda del lado opuesto",
     "docs/index.html:94", "CONFIRMADO", 3, "navegador",
     SRV + "dibujos.clearLayers();dibujos.addLayer(L.rectangle([[-36.86975774629773,-71.44705715759005],[-36.865757746297724,-71.44305715759005]]));calcular();",
     "centro_aPix [-29.656337893647542,166.45105729754678] info \"Área actual: 1 celdas de 30 m (≈ 0.09 ha)\" celdas_col_fila [[303,165]] \"máx 8.2 °C, media 8.2 °C; nube 100%\" | al ESTE: aPix col 362.66 -> celda [29,167]"),
    ("A02", "Nube en area cuenta solo el bit 3: deja fuera la nube dilatada (bit 1) y subestima lo que USGS no considera despejado",
     "scripts/generar_plataforma.py:124; docs/index.html:98; docs/index.html:72; README.md:35", "CONFIRMADO", 3, "nubes", I08,
     "2026-09-15 NAV nube 6% | NATIVO centro: nube b3 5.4%, nube_dilatada b1 40.5%, despejado b6 54.1% ; 2026-11-02 NAV nube 22% | nube b3 22.5%, nube_dilatada b1 56.8%, despejado b6 20.7% ; 2026-09-07 NAV nube 21% | nube_dilatada b1 52.3%, despejado b6 26.1%"),
    ("A03", "No se muestra la incertidumbre del producto de temperatura (ST_QA): 4,4 a 6,7 K dentro del area en dias despejados",
     "scripts/extraer.py:19; scripts/descargar_pc.py:22; scripts/generar_plataforma.py:111-136; docs/index.html:67", "CONFIRMADO", 3, "temperatura",
     I08 + " ; python -I instrumentos/13_pixel_caliente_saturacion.py repo/shape/area.shp datos_pc_auditor 20261102 20261017 20261025 20260915",
     "2026-10-25 ST_QA incert. K: media 5.20 max 6.07 ; 2026-11-02 media 5.76 max 6.29 ; 2026-09-07 media 6.37 max 6.72 ; pixel mas caliente 2-nov ST 95.00 C ST_QA 4.77 K ; 17-oct 77.74 C ST_QA 4.44 K"),
    ("A04", "Las noches nubladas se dibujan como puntos validos en el grafico y sin marca en la tabla",
     "docs/index.html:113; docs/index.html:104; scripts/generar_plataforma.py:151-169", "CONFIRMADO", 3, "nubes",
     "abrir el visor del commit con el area original; ver salidas/07_navegador_commit_auditado.json",
     "2026-09-24 | noche ~03:20 | ... | -34.9 | -35.0 | sin máscara ; 2026-10-19 | -34.4 | -34.8 | sin máscara ; 2026-11-19 | -30.5 | -31.3 | sin máscara"),
    ("A05", "No hay mas pasadas / la del 26-nov no figura en el catalogo: probablemente es una pasada Landsat 8 que sigue en RT",
     "README.md:22; docs/index.html:70", "SOSPECHA", 3, "origen", I10,
     "LC08 dias entre toma y procesamiento vigente: min 2 max 14 n 26 ; nocturnas del visor que NO estan en STAC USGS: [LC08_L1GT_119158_20261128_20261128_02_RT] ; con fecha >= 20261121: [LC09_L1GT_120158_20261127_20261127_02_T2]"),
    ("A06", "Los limites que recibe el navegador (10.000 m) no son los de la grilla real (9.990 m): corrimiento de hasta 10 m",
     "scripts/generar_plataforma.py:62-65; docs/index.html:89; docs/index.html:122; docs/index.html:137", "CONFIRMADO", 2, "georreferencia",
     "python -I instrumentos/04_grilla_vs_bounds.py repo/docs/datos.json repo/shape/area.shp ; python -I instrumentos/05_recalculo_celdas_dia.py repo/docs/datos.json repo/shape/area.shp datos_pc_auditor",
     "lado real grilla N*p = 12487.152384251649 diferencia con bounds (m Mercator) = 12.49965203710417 = en terreno 10.000000000653005 m ; centroide: columna real 166.66666666667757 columna navegador 166.5 = -5.000000000327134 m ; 2026-10-25 H_cod: T iguales 0.9783 | H_bounds: T iguales 0.8080"),
    ("A07", "El area se convierte en celdas por antialiasing del canvas (alfa > 100): 117 celdas contra 112,4 de area exacta; la media cambia segun la regla",
     "docs/index.html:90-96", "CONFIRMADO", 2, "navegador", I08,
     "celdas navegador 117 | suma de fracciones: H_bounds 112.40 ; mascara por cobertura H_bounds > 0.392: 117 celdas; difieren del navegador 0 ; 2026-09-07 NAV Tmed 0.4 | NATIVO centro Tmed 0.83 | ponderado 0.70 | toca 0.33"),
    ("A08", "La validacion de coincidencia exacta no corresponde a los numeros que muestra la tabla (18-nov: media 6,1 en el visor, 5,25 en la validacion)",
     "README.md:30; docs/index.html:74", "CONFIRMADO (diferencia de mascara); validacion contra el tif SIN DATO", 2, "documentacion",
     I08 + " ; grep -o \"136 celdas[^<]*\" sitio_publicado/index.html",
     "2026-11-18 NAV 26.2 | 6.1 | 83% ; NATIVO centro: n=111 Tmax 26.25 Tmed 5.90 ; NATIVO toca: n=136 Tmax 26.25 Tmed 5.25 ; publicado (b89d5d5): media 5,25 y máximo 26,25 °C en las mismas 136 celdas"),
    ("A09", "USGS no entrega el MTL nocturno como archivo suelto: el catalogo de USGS si lo lista; los coeficientes nocturnos se toman de escenas diurnas",
     "README.md:31; scripts/descargar_noche.py:8; scripts/generar_plataforma.py:139-148; scripts/generar_plataforma.py:159", "CONFIRMADO (asset listado); igualdad de coeficientes SIN DATO", 2, "documentacion",
     I10 + " ; python -I instrumentos/12_mtl_y_metadatos.py datos_pc_auditor",
     "LC09_L1GT_120158_20261127_20261127_02_T2 assets ANG.txt,MTL.json,MTL.txt,MTL.xml,... ; description: Collection 2 Level-1 Product Metadata File (MTL) ; intento sin login: final=https://ers.cr.usgs.gov/login?..."),
    ("A10", "La nocturna del 28-nov es de nivel RT (provisional) y el visor no muestra ni el nivel ni el tier",
     "scripts/generar_plataforma.py:167; docs/index.html:71", "CONFIRMADO", 2, "origen",
     "python -I instrumentos/01_inventario_datos_json.py repo/docs/datos.json | grep _RT ; grep -c nivel_proceso repo/docs/index.html",
     "escena LC08_L1GT_119158_20261128_20261128_02_RT, nivel_proceso L1GT | T max 53.9 ; grep nivel_proceso en index.html -> 0"),
    ("A11", "T max y T media incluyen las celdas que el QA marca como nube; el aviso solo aparece desde 50 %",
     "docs/index.html:97; docs/index.html:128", "CONFIRMADO", 2, "nubes", "tabla del visor; salidas/07_navegador_commit_auditado.json",
     "2026-11-02 | día 14:34 | equipo | ... | 95.0 | 30.1 | 22% | 2% | 78% | 0% | 17.94% ; 2026-09-07 | ... | 11.1 | 0.4 | 21% | 34% | 39% | 38% | 0.94%"),
    ("A12", "Un area que sale parcialmente de la imagen se recorta sin aviso", "docs/index.html:90-96", "CONFIRMADO", 2, "navegador",
     SRV + "dibujos.clearLayers();dibujos.addLayer(L.rectangle([[-36.86975774629773,-71.43905715759006],[-36.865757746297724,-71.43105715759005]]));calcular();",
     "centro_aPix [0,166.45105729754678] info \"Área actual: 180 celdas de 30 m (≈ 16.20 ha)\""),
    ("A13", "El sitio publicado ya no es el commit auditado (b89d5d5) y cita un informe de auditoria que no esta en el repositorio",
     "sitio publicado, commit b89d5d5 (fuera del commit fijado)", "CONFIRMADO", 2, "documentacion",
     "git -C repo fetch origin; git -C repo log --format='%H %ci %s' 2c917f9..origin/main; git -C repo ls-tree -r --name-only origin/main | grep -c -i audit; sha256sum sitio_publicado/datos.json repo/docs/datos.json",
     "b89d5d5d87942573ae033e2cf818109ccddeb152 2026-12-02 13:40:14 -0300 ; escenas identicas: True | bounds: True | area: True ; grep audit -> 0 ; Last-Modified: Wed, 02 Dec 2026 16:40:51 GMT"),
    ("A14", "La mascara del area depende de como el navegador dibuja el canvas (antialiasing, protecciones de privacidad)",
     "docs/index.html:90-93", "SOSPECHA", 2, "navegador", "abrir el visor en otro navegador y comparar el rotulo Área actual: N celdas",
     "solo Chromium 156: Área actual: 117 celdas de 30 m (≈ 10.53 ha); otros navegadores SIN DATO"),
    ("A15", "La hora de las nocturnas esta escrita a mano (~03:20); el path 120 pasa a las 03:25",
     "scripts/generar_plataforma.py:164-166", "CONFIRMADO", 1, "origen", I10, "horas path119: ['03:18', '03:19'] path120: ['03:25']"),
    ("A16", "QA_RADSAT se descarga y no se usa: los pixeles del foco estan saturados en SWIR y el visor no lo dice",
     "scripts/descargar_pc.py:22; scripts/generar_plataforma.py:129-135", "CONFIRMADO", 1, "imagenes",
     I08 + " ; python -I instrumentos/13_pixel_caliente_saturacion.py repo/shape/area.shp datos_pc_auditor 20261102 20261017 20261025",
     "2026-10-17 QA_RADSAT valores [0, 64] ; 2026-10-25 [0, 64] ; 2026-11-02 [0, 64, 96] ; bit offset 6 band7 | Band 7 radiometric saturation"),
    ("A17", "Poligonos con huecos o multipoligonos se rasterizan mal (hoy latente)", "docs/index.html:91", "CONFIRMADO (latente)", 1, "navegador",
     SRV + "L.geoJSON con hueco y con multipoligono; ver salidas/18_navegador_huecos_multipoligono.json",
     "solo_A: 396 celdas ; A_con_hueco: 396 celdas ; solo_hueco: 108 celdas ; multipoligono_A_y_B: 396 celdas ; solo_B: 396 celdas"),
    ("A18", "El 76 % de sombra el 25-oct del README y de la pagina no es lo que muestra la tabla (78 %)",
     "README.md:35; docs/index.html:72; scripts/generar_plataforma.py:27", "CONFIRMADO", 1, "documentacion", I16,
     "(iii) sombra 25-oct: centro 78.4% (n=111) | ponderado 78.6% | toca 76.5% (n=136) ; tabla: 2026-10-25 | ... | 0% | 9% | 78% | 0%"),
    ("A19", "El titulo dice septiembre a diciembre 2026 y los datos terminan el 28-nov", "README.md:1; docs/index.html:3", "CONFIRMADO", 1, "documentacion",
     "python -I instrumentos/01_inventario_datos_json.py repo/docs/datos.json", "ultima de 33 filas: fecha 2026-11-28"),
    ("A20", "El orden por (fecha, tipo) pondria el dia antes que la noche de una misma fecha UTC (hoy sin casos)",
     "scripts/generar_plataforma.py:183", "CONFIRMADO (latente)", 1, "origen",
     "consola del visor: ESC.map(e=>e.fecha).filter((f,i,a)=>a.indexOf(f)!==i)", "fechas_con_dia_y_noche: []"),
    ("A21", "El CSV descargado no dice sobre que area ni cuantas celdas se calculo", "docs/index.html:152-153", "CONFIRMADO (lectura de codigo)", 1, "navegador",
     "leer docs/index.html:152-153",
     "const h='fecha,pasada,hora_utc,satelite,origen,producto,escena,tmax_c,tmed_c,nube_pct,cirro_pct,sombra_pct,nieve_pct,nube_escena_pct';"),
    ("A22", "datos.json no lo puede regenerar un tercero y el repo no trae ninguna prueba",
     "README.md:44-51; scripts/generar_plataforma.py:181; scripts/descargar_noche.py:21-27; .gitignore", "CONFIRMADO", 1, "reproducibilidad",
     "cat repo/.gitignore; git -C repo ls-files", "/datos/ /datos_pc/ /datos_noche/ __pycache__/ .env *.shp.xml"),
    ("A23", "El campo escena de las diurnas de Planetary Computer no trae la fecha de procesamiento",
     "scripts/generar_plataforma.py:126-127", "CONFIRMADO", 1, "origen", I16,
     "(ii) LC09_L2SP_233085_20261118_02_T1 -> MTL en PC: LC09_L2SP_233085_20261118_20261119_02_T1 | en STAC USGS hoy: True"),
    ("A24", "Las nocturnas llevan fecha UTC; a comienzos de septiembre esa hora puede caer en el dia anterior en hora local",
     "scripts/generar_plataforma.py:158; docs/index.html:104", "SOSPECHA", 1, "origen", "no medido (huso horario SIN LOCALIZAR)",
     "LC09_L1GT_119158_20260901_20260901_02_T2 2026-09-01T03:19:00.630597Z"),
    ("A25", "De noche no hay mascara: el catalogo de USGS lista un asset QA_PIXEL para cada nocturna (utilidad sin medir)",
     "README.md:35; docs/index.html:72; scripts/generar_plataforma.py:23", "SOSPECHA", 1, "nubes", I10,
     "qa_pixel: https://landsatlook.usgs.gov/data/collection02/level-1/standard/oli-tirs/2026/120/158/LC09_L1GT_120158_20261127_20261127_02_T2/LC09_L1GT_120158_20261127_20261127_02_T2_QA_PIXEL.TIF ; noche 119/120: 34 items"),
]
with open(sys.argv[1], "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    w.writerow(C)
    w.writerows(H)
back = list(csv.reader(open(sys.argv[1], newline="", encoding="utf-8")))
assert all(len(r) == len(C) for r in back), [len(r) for r in back]
t = open(sys.argv[1], encoding="utf-8").read()
print("filas (sin encabezado)", len(back) - 1, "columnas", len(back[0]),
      "| guiones largos/medios", t.count(chr(0x2014)) + t.count(chr(0x2013)), "| gravedades", sorted({r[4] for r in back[1:]}))
