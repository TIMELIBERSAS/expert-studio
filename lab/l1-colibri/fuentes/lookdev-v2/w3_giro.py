"""ES-0020 V2 · Giro de 8 vistas de un reparto sobre la malla V2. Cámara y luz fijas; gira el objeto 45° cada vez.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w3_giro.py -- <reparto>
Escribe /work/v2/out-mallav2/13-v2-giro-<reparto>.png y giro-v2-<reparto>.json. Vistas a 320×320, mostradas a 160×160.
"""
import json
import math
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
import w_comun as w  # noqa: E402
from v2_comun import c  # noqa: E402

reparto = sys.argv[sys.argv.index("--") + 1]
NOMBRES = ["perfil derecho", "3/4 delantero der.", "frente", "3/4 delantero izq.",
           "perfil izquierdo", "3/4 trasero izq.", "espalda", "3/4 trasero der."]

v.limpiar()
raiz, O = w.cargar(reparto)
w.vestir(O, reparto)
v.iluminar(w.LUZ_DE[reparto])
c.camara(lente=50, pos=(0.0, -5.6, 0.3), mira=(0, 0, 0), res=(320, 320))
medidas, t = {"reparto": reparto, "luz": w.LUZ_DE[reparto], "malla": O["archivo"]}, []
for i, nombre in enumerate(NOMBRES):
    raiz.rotation_euler = (0, 0, math.radians(-45 * i))
    rgba = v.render(f"{w.TMP}/giro-v2-{reparto}-{i}.png")
    m = v.medir(rgba)
    medidas[nombre] = m
    print("MEDIDA", nombre, m["objeto_pct_del_encuadre"], "% encuadre · fundido", m["objeto_fundido_pct"], "· borde", m["contraste_borde_pct"])
    t.append((v.reducir(c.sobre_fondo(rgba), 2), f"{nombre} · {v.n(m['objeto_pct_del_encuadre'], 0)} %"))
c.hoja(t, 4, f"{w.SAL}/13-v2-giro-{reparto}.png", f"Malla V2 · giro de 8 vistas · {w.ROTULOS[reparto]} · % = superficie del encuadre")
with open(f"{w.SAL}/giro-v2-{reparto}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
