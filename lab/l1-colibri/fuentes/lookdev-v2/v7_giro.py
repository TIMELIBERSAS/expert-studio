"""ES-0020 · Giro de 8 vistas de un reparto. Cámara y luz fijas; gira el objeto 45° cada vez.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v7_giro.py -- <reparto>
Escribe /work/v2/out/09-giro-<reparto>.png y /work/v2/out/giro-<reparto>.json. Vistas a 320×320, mostradas a 160×160.
"""
import json
import math
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

reparto = sys.argv[sys.argv.index("--") + 1]
NOMBRES = ["perfil derecho", "3/4 delantero der.", "frente", "3/4 delantero izq.",
           "perfil izquierdo", "3/4 trasero izq.", "espalda", "3/4 trasero der."]

v.limpiar()
raiz, P = v.cargar("colibri_B_heroe")
v.vestir(P, reparto)
v.iluminar(v.LUZ_DE[reparto])
c.camara(lente=50, pos=(0.0, -5.6, 0.3), mira=(0, 0, 0), res=(320, 320))
medidas, t = {"reparto": reparto, "luz": v.LUZ_DE[reparto]}, []
for i, nombre in enumerate(NOMBRES):
    raiz.rotation_euler = (0, 0, math.radians(-45 * i))
    rgba = v.render(f"{v.TMP}/giro-{reparto}-{i}.png")
    m = v.medir(rgba)
    medidas[nombre] = m
    print("MEDIDA", nombre, m)
    t.append((v.reducir(c.sobre_fondo(rgba), 2), f"{nombre} · {v.n(m['objeto_pct_del_encuadre'], 0)} %"))
c.hoja(t, 4, f"{v.SAL}/09-giro-{reparto}.png", f"Giro de 8 vistas · {v.ROTULOS[reparto]} · % = superficie del encuadre")
with open(f"{v.SAL}/giro-{reparto}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
