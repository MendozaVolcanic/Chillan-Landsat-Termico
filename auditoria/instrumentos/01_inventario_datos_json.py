"""01_inventario_datos_json.py
Mide: que contiene docs/datos.json del commit auditado (escenas, tipos, origenes,
tamanos de los arreglos, rango de temperatura, fraccion de celdas sin dato).
Preguntas del instrumento:
 (1) Si lo que mide estuviera roto (p. ej. arreglos de largo distinto de N*N o
     base64 corrupto), esta prueba fallaria? Si: comprueba el largo y aborta.
 (2) Si el instrumento estuviera muerto, el resultado se veria distinto? Si: sin
     lectura no imprime ninguna fila (la cuenta de filas se imprime al final).
Uso: python -I 01_inventario_datos_json.py <ruta datos.json>
"""
import base64, json, sys, hashlib
import numpy as np
ruta = sys.argv[1]
raw = open(ruta, 'rb').read()
print('sha256', hashlib.sha256(raw).hexdigest(), 'bytes', len(raw))
D = json.loads(raw)
print('claves', list(D.keys()))
print('ancho', D['ancho'], 'alto', D['alto'], 'bounds', D['bounds'], 'generado', D['generado'])
print('area', json.dumps(D['area'])[:1500])
N = D['ancho']
n = 0
for e in D['escenas']:
    T = np.frombuffer(base64.b64decode(e['temp']), '<i2')
    assert T.size == N * N, (e['fecha'], T.size)
    v = T[T != -32768] / 10
    q = ''
    if 'qa' in e:
        Q = np.frombuffer(base64.b64decode(e['qa']), 'u1')
        assert Q.size == N * N
        q = 'qa_vals=' + str(sorted(set(Q.tolist())))
    otros = {k: e[k] for k in e if k not in ('temp', 'qa')}
    print(json.dumps(otros, ensure_ascii=False), '| validas %.4f' % (v.size / T.size),
          '| T min %.1f max %.1f media %.2f' % ((v.min(), v.max(), v.mean()) if v.size else (float('nan'),) * 3), q)
    n += 1
print('filas', n)
