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

# ----------------------------------------------------------------------------
# Medidas derivadas: cada cifra que cita conceptos.md sale de aquí, con su regla.
SEMILLA_CUERPO = (700, 420)   # un píxel de la cabeza
SEMILLA_MANTO = (300, 400)    # un píxel del ala
UMBRAL_BASE_PICO = 25         # px: el pico termina donde el grosor vertical supera este valor
RAIZ_ALA = (540, 470)         # elegido a mano: donde el borde superior del ala llega a la banda
FILAS_TRONCO = (500, 700, 880)
FILAS_BANDA = (480, 500, 520, 540, 560, 580)


def inundar(mascara, x0, y0):
    """Componente 4-conexa de `mascara` que contiene (x0, y0)."""
    hh, ww = mascara.shape
    out = np.zeros_like(mascara, dtype=bool)
    if not mascara[y0, x0]:
        return out
    cola = deque([(y0, x0)])
    out[y0, x0] = True
    while cola:
        y, x = cola.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < hh and 0 <= xx < ww and mascara[yy, xx] and not out[yy, xx]:
                out[yy, xx] = True
                cola.append((yy, xx))
    return out


cuerpo = inundar(tinta, *SEMILLA_CUERPO)
manto = inundar(tinta, *SEMILLA_MANTO)
total = float(tinta.sum())
der = {"reparto_tinta": {"manto": round(manto.sum() / total, 3), "cuerpo": round(cuerpo.sum() / total, 3)}}

# Pico: de la punta hacia atrás hasta que el grosor vertical supera el umbral.
grosor_col = cuerpo.sum(axis=0)
x_punta = int(np.flatnonzero(grosor_col).max())
x_base = next(x for x in range(x_punta, 0, -1) if grosor_col[x] > UMBRAL_BASE_PICO)


def centro_col(x):
    return float(np.flatnonzero(cuerpo[:, x]).mean())


der["pico"] = {
    "regla": f"columnas del cuerpo con grosor vertical <= {UMBRAL_BASE_PICO} px, desde la punta",
    "x_punta": x_punta, "x_base": x_base, "largo_px": x_punta - x_base,
    "largo_sobre_ancho_tinta": round((x_punta - x_base) / float(xs.max() - xs.min()), 3),
    "grosor_en_base_px": int(grosor_col[x_base + 1]), "grosor_a_12px_de_la_punta": int(grosor_col[x_punta - 12]),
    "inclinacion_grados": round(math.degrees(math.atan2(
        centro_col(x_punta - 12) - centro_col(x_base + 1), (x_punta - 12) - (x_base + 1))), 2),
}
ys_c, xs_c = np.nonzero(cuerpo)
der["corona_y"] = int(ys_c.min())
der["tronco_ancho_horizontal_px"] = {
    str(f): int(np.flatnonzero(cuerpo[f]).max() - np.flatnonzero(cuerpo[f]).min() + 1) for f in FILAS_TRONCO}
der["banda_px"] = {
    str(f): int(np.flatnonzero(cuerpo[f]).min() - np.flatnonzero(manto[f]).max() - 1) for f in FILAS_BANDA}

# Ala: de la punta más alta del manto a un punto de raíz declarado.
ys_m, xs_m = np.nonzero(manto)
i = ys_m.argmin()
punta_ala = (int(xs_m[i]), int(ys_m[i]))
dx, dy = RAIZ_ALA[0] - punta_ala[0], RAIZ_ALA[1] - punta_ala[1]
der["ala"] = {
    "regla": "distancia de la punta más alta del manto a RAIZ_ALA (punto elegido a mano)",
    "punta": punta_ala, "raiz": RAIZ_ALA, "largo_px": round(math.hypot(dx, dy), 1),
    "angulo_sobre_horizontal": round(math.degrees(math.atan2(dy, dx)), 1),
    "largo_en_picos": round(math.hypot(dx, dy) / (x_punta - x_base), 2),
}
i = ys_m.argmax()
der["cola_punta_mas_baja"] = [int(xs_m[i]), int(ys_m[i])]

# Ventosas: huecos blancos cerrados, clasificados por área.
anillos = [c for c in datos["huecos_blancos"] if 300 <= c["area"] <= 700]
puntos = [c for c in datos["huecos_blancos"] if c["area"] < 100]
diam = [max(c["bbox"][2] - c["bbox"][0], c["bbox"][3] - c["bbox"][1]) + 1 for c in anillos]
der["ventosas"] = {"regla": "huecos cerrados de 300 a 700 px de área = anillo; menos de 100 = punto",
                   "anillos": len(anillos), "puntos": len(puntos),
                   "diametro_px_min": min(diam), "diametro_px_max": max(diam)}

# Techo de coincidencia de un sólido: tapa los huecos cerrados (línea interior y anillos)
# pero respeta la banda y las ranuras, que están abiertas al exterior.
solido = ~inundar(~tinta, 0, 0)
der["techo_iou_solido"] = round(total / float(solido.sum()), 3)
datos["derivadas"] = der
print("DERIVADAS", json.dumps(der))

with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(datos, f, indent=1)

print("MEDICIONES", json.dumps({k: v for k, v in datos.items() if k not in ("filas", "columnas", "derivadas")}))
for y, t in datos["filas"].items():
    print("FILA", y, t)
for x, t in datos["columnas"].items():
    print("COL", x, t)
print("angulo pico-> punta ala (grados sobre la horizontal):",
      round(math.degrees(math.atan2(datos["punta_pico"][1] - datos["punta_ala_alta"][1],
                                    datos["punta_pico"][0] - datos["punta_ala_alta"][0])), 1))
