"""ES-0018 · 2 · Giro de 8 vistas con la laca: cámara y luces fijas, gira el objeto.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m2_giro.py
Escribe /work/out/05-giro-laca.png y /work/out/giro-medidas.json.
"""
import json
import math
import sys

sys.path.insert(0, "/work")
import comun as c  # noqa: E402
import malla_comun as mc  # noqa: E402

NOMBRES = {0: "perfil der.", 45: "3/4 tras.", 90: "espalda", 135: "3/4 tras. izq.",
           180: "perfil izq.", 225: "3/4 del. izq.", 270: "frente", 315: "3/4 del."}

c.limpiar()
raiz, principales, ventosas = mc.cargar("colibri_B_heroe")
mc.vestir(principales, ventosas, "laca", "azul")
c.iluminar("borde-y-clave", (0, 0, 0))
c.camara(lente=74, pos=(0.0, -9.0, 0.5), mira=(0.0, 0.0, 0.0), res=(320, 400))

teselas, medidas = [], {}
for ang in range(0, 360, 45):
    raiz.rotation_euler = (0, 0, math.radians(ang))
    rgba = c.leer(c.render(f"{c.TMP}/giro-{ang:03d}.png"))
    m = mc.medir(rgba)
    m["area_objeto_pct"] = round(100 - m.pop("encuadre_vacio_pct"), 1)
    medidas[f"{ang:03d}-{NOMBRES[ang]}"] = m
    print("MEDIDA", ang, m)
    teselas.append((mc.mitad(c.sobre_fondo(rgba)), f"{ang}° {NOMBRES[ang]} · {mc.n(m['objeto_fundido_pct'], 0)} %"))

c.hoja(teselas, 4, f"{c.SALIDA}/05-giro-laca.png", "Giro de 8 vistas · laca · luz fija · %: parte del objeto que se funde con el fondo")
with open(f"{c.SALIDA}/giro-medidas.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
