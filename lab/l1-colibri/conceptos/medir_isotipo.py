"""ES-0014 · Mide el isotipo (solo lectura) y escribe /work/mediciones.json.

Uso (dentro de la jaula):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/medir_isotipo.py
No modifica el isotipo: lo carga como imagen y cuenta píxeles.
"""
import json
import math
from collections import deque

import bpy
import numpy as np

REF = "/work/ref/colibri-negro.png"
SALIDA = "/work/mediciones.json"


def cargar_tinta(ruta):
    img = bpy.data.images.load(ruta)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[::-1]  # fila 0 = arriba
    lum = px[..., :3].mean(axis=2)
    return (px[..., 3] > 0.5) & (lum < 0.5)


def componentes(mascara):
    """Etiqueta componentes 4-conexas de `mascara`. Devuelve lista de dicts."""
    h, w = mascara.shape
    visto = np.zeros_like(mascara, dtype=bool)
    res = []
    for y0 in range(h):
        fila = np.flatnonzero(mascara[y0] & ~visto[y0])
        for x0 in fila:
            if visto[y0, x0]:
                continue
            cola = deque([(y0, x0)])
            visto[y0, x0] = True
            n = 0
            sx = sy = 0
            x_min = x_max = x0
            y_min = y_max = y0
            borde = False
            while cola:
                y, x = cola.popleft()
                n += 1
                sx += x
                sy += y
                x_min = min(x_min, x)
                x_max = max(x_max, x)
                y_min = min(y_min, y)
                y_max = max(y_max, y)
                if x == 0 or y == 0 or x == w - 1 or y == h - 1:
                    borde = True
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and mascara[yy, xx] and not visto[yy, xx]:
                        visto[yy, xx] = True
                        cola.append((yy, xx))
            res.append({"area": n, "cx": round(sx / n, 1), "cy": round(sy / n, 1),
                        "bbox": [int(x_min), int(y_min), int(x_max), int(y_max)],
                        "toca_borde": borde})
    return res


def tramos(linea):
    """Tramos de tinta [ini, fin] en una fila o columna."""
    idx = np.flatnonzero(np.diff(np.concatenate(([0], linea.astype(np.int8), [0]))))
    return [[int(a), int(b - 1)] for a, b in zip(idx[::2], idx[1::2]) if b - a >= 2]


tinta = cargar_tinta(REF)
h, w = tinta.shape
ys, xs = np.nonzero(tinta)
datos = {"imagen": [w, h], "bbox_tinta": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}

# Extremos
i = xs.argmax()
datos["punta_pico"] = [int(xs[i]), int(ys[i])]
i = ys.argmin()
datos["punta_ala_alta"] = [int(xs[i]), int(ys[i])]
i = xs.argmin()
datos["extremo_izquierdo"] = [int(xs[i]), int(ys[i])]
i = ys.argmax()
datos["extremo_inferior"] = [int(xs[i]), int(ys[i])]

datos["filas"] = {str(y): tramos(tinta[y]) for y in range(0, h, 20)}
datos["columnas"] = {str(x): tramos(tinta[:, x]) for x in range(0, w, 20)}

negros = [c for c in componentes(tinta) if c["area"] >= 6]
blancos = [c for c in componentes(~tinta) if c["area"] >= 6]
datos["componentes_negros"] = sorted(negros, key=lambda c: -c["area"])
datos["huecos_blancos"] = sorted([c for c in blancos if not c["toca_borde"]], key=lambda c: c["cy"])
datos["blancos_abiertos"] = len([c for c in blancos if c["toca_borde"]])

with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(datos, f, indent=1)

print("MEDICIONES", json.dumps({k: v for k, v in datos.items() if k not in ("filas", "columnas")}))
for y, t in datos["filas"].items():
    print("FILA", y, t)
for x, t in datos["columnas"].items():
    print("COL", x, t)
print("angulo pico-> punta ala (grados sobre la horizontal):",
      round(math.degrees(math.atan2(datos["punta_pico"][1] - datos["punta_ala_alta"][1],
                                    datos["punta_pico"][0] - datos["punta_ala_alta"][0])), 1))
