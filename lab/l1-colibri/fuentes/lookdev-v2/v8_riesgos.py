"""ES-0020 · Lámina de riesgos: dónde cada material se vuelve plástico, cromo, neón o ilegible.

Son fallos provocados a propósito, cambiando pocos parámetros respecto a A, B y C1. Ninguno es propuesta.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v8_riesgos.py
Escribe /work/v2/out/10-riesgos.png y /work/v2/out/riesgos-medidas.json. Encuadre héroe 16:9, mostrado a la mitad.
"""
import json
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

M, R = v.MATERIALES, v.REPARTOS
M["r-plastico"] = {"p": {"Base Color": v.VIVO, "Roughness": 0.55, "Coat Weight": 1.0, "Coat Roughness": 0.03}}
M["r-cromo"] = {"p": dict(M["laca"]["p"], **{"Metallic": 1.0, "Roughness": 0.08})}
M["r-incoloro"] = {"p": dict(M["cristal"]["p"]), "absorcion": ((0.98, 0.98, 0.98, 1.0), 10.0), "grosor": 0.09}
M["r-iris"] = {"p": dict(M["laca"]["p"], **{"Metallic": 1.0, "Roughness": 0.2, "Coat Weight": 0.0,
                                            "Thin Film Thickness": 420.0, "Thin Film IOR": 1.33})}
for k in ("r-plastico", "r-cromo", "r-incoloro", "r-iris"):
    R[k] = {"cuerpo": k, "alas": k, "cola": k}
R["r-neon"] = {"cuerpo": "cristal-fino", "alas": "cristal-fino", "cola": "cristal-fino"}
v.LUCES["r-plana"] = [("frontal", (0.5, -6.0, 1.5), 900, 6.0, v.NEUTRO)]

# (clave, rótulo, reparto, esquema de luz, opciones de luz)
CASOS = [
    ("laca-plastico", "A → plástico: azul vivo difuso, luz frontal plana", "r-plastico", "r-plana", {"mundo": 0.2}),
    ("laca-cromo", "A → cromo: fondo todo metal y pulido", "r-cromo", "laca", {}),
    ("cristal-ilegible", "B → ilegible: sin absorción y sin contraluz", "r-incoloro", "cristal", {"solo": {"caja", "vientre"}}),
    ("cristal-neon", "B → neón: absorción densa con el contraluz de la V1", "r-neon", "v1", {}),
    ("hibrido-alas-quemadas", "C1 → alas blancas: contraluz de laca tras el cristal", "hibrido-alas", "laca", {}),
    ("iridiscencia", "Iridiscencia de catálogo: película sobre metal", "r-iris", "laca", {}),
]

v.limpiar()
raiz, P = v.cargar("colibri_B_heroe")
v.camara_heroe("16x9")
z = v.zonas(P)
medidas, t = {}, []
for clave, rotulo, reparto, luz, kw in CASOS:
    v.vestir(P, reparto)
    v.iluminar(luz, **kw)
    rgba = v.render(f"{v.TMP}/riesgo-{clave}.png")
    m = v.medir(rgba, z)
    m.update(v.brillos(rgba))
    m.update({"reparto": reparto, "luz": luz, "materiales": {k: {kk: [round(float(x), 4) for x in vv] if isinstance(vv, tuple) else vv
                                                               for kk, vv in M[k]["p"].items()} for k in set(R[reparto].values())}})
    medidas[clave] = m
    print("MEDIDA", clave, m)
    t.append((v.reducir(c.sobre_fondo(rgba), 2), rotulo))
c.hoja(t, 2, f"{v.SAL}/10-riesgos.png", "Riesgos · fallos provocados a propósito · ninguno es propuesta")
with open(f"{v.SAL}/riesgos-medidas.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
