"""ES-0020 · F · Escalas del protagonista: el colibrí al 30 %, 11 % y 4 % del encuadre.

«% del encuadre» = superficie que cubre el objeto (cobertura de alfa), como en la V1. La cámara
conserva dirección y lente del plano héroe, centra el sujeto y solo cambia la distancia hasta
acertar la cobertura (±2 %). Cada material con su esquema de luz V2. Render a tamaño completo
(640×360 o 360×640): las medidas salen de ahí; la lámina lo muestra reducido.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- <16x9|9x16> <pct> [<pct> ...]
     blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- <16x9|9x16> lamina
Cada ejecución con porcentajes añade sus medidas a /work/v2/out/escalas-<formato>.json y deja los
renders en /work/v2/tmp/. «lamina» compone 07-escalas-16x9.png u 08-escalas-9x16.png con lo ya renderizado.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
formato, resto = args[0], args[1:]
assert formato in ("16x9", "9x16"), formato
REPARTOS = ["laca", "cristal", "hibrido-alas"]
CORTO = {"laca": "A laca", "cristal": "B cristal", "hibrido-alas": "C1 híbrido"}
ESCALAS = [30, 11, 4]
ruta_json = f"{v.SAL}/escalas-{formato}.json"
medidas = {}
if os.path.exists(ruta_json):
    with open(ruta_json, encoding="utf-8") as f:
        medidas = json.load(f)


def ruta(reparto, pct):
    return f"{v.TMP}/escala-{formato}-{pct}-{reparto}.png"


if resto != ["lamina"]:
    v.limpiar()
    raiz, P = v.cargar("colibri_B_heroe")
    for pct in [int(x) for x in resto]:
        dist, cov, recorta = v.camara_escala(formato, pct, P)
        for reparto in REPARTOS:
            v.vestir(P, reparto)
            v.iluminar(v.LUZ_DE[reparto])
            rgba = v.render(ruta(reparto, pct))
            m = v.medir(rgba)
            m.update({"objetivo_pct": pct, "distancia_camara": round(dist, 3), "cobertura_medida_pct": round(cov, 2),
                      "el_sujeto_toca_el_borde": recorta, "luz": v.LUZ_DE[reparto]})
            medidas[f"{reparto}@{pct}"] = m
            print("MEDIDA", formato, reparto, pct, m)
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(medidas, f, indent=1, ensure_ascii=False, sort_keys=True)
else:
    v.limpiar()
    if formato == "16x9":
        t = []
        for reparto in REPARTOS:
            for pct in ESCALAS:
                m = medidas[f"{reparto}@{pct}"]
                img = v.reducir(c.sobre_fondo(c.leer(ruta(reparto, pct))), 3)
                t.append((img, f"{CORTO[reparto].split(' ')[0]} · {pct} % · ΔL {v.n(m['delta_L_medio_objeto'], 2)} · fund. {v.n(m['objeto_fundido_pct'], 0)} %"))
        c.hoja(t, 3, f"{v.SAL}/07-escalas-16x9.png", "Escalas 16:9 · A laca, B cristal, C1 híbrido al 30, 11 y 4 % · ΔL = contraste medio con el fondo")
    else:
        # nueve teselas de 90×160 a la izquierda (material por fila, escala por columna) y las cifras a la derecha
        fondo = np.array(c.hex_srgb(c.PIZARRA_HUNDIDA), dtype=np.float32)
        filas, texto = [], []
        for reparto in REPARTOS:
            fila = []
            for pct in ESCALAS:
                fila.append(v.reducir(c.sobre_fondo(c.leer(ruta(reparto, pct))), 4))
            filas.append(np.hstack(fila))
            texto.append(c.etiqueta(f"{CORTO[reparto]} · columnas: 30 %, 11 %, 4 %", 370, 20, c.TIZA))
            for pct in ESCALAS:
                m = medidas[f"{reparto}@{pct}"]
                texto.append(c.etiqueta(f"{pct} %: ΔL {v.n(m['delta_L_medio_objeto'], 2)} · fundido {v.n(m['objeto_fundido_pct'], 0)} % · borde {v.n(m['contraste_borde_pct'], 0)} %", 370, 20))
            texto.append(np.zeros((160 - 80, 370, 3), dtype=np.float32) + fondo)
        lienzo = np.hstack([np.vstack(filas), np.vstack(texto)])
        lienzo = np.vstack([c.etiqueta("Escalas en 9:16 · 30, 11 y 4 % del encuadre · medido a 360×640, mostrado a 1/4", 640, 24, c.TIZA), lienzo])
        c.guardar(lienzo, f"{v.SAL}/08-escalas-9x16.png")
