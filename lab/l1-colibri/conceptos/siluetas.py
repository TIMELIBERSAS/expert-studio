"""ES-0014 · Láminas de comparación a partir de los renders de conceptos.py (a, b y c ya generados).

Uso (dentro de la jaula):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/siluetas.py
Salida en /work/entrega/: siluetas.png, siluetas-lateral.png, giro-arcilla.png, union-tentaculo.png
"""
import json
import sys

sys.path.insert(0, "/work")
import numpy as np  # noqa: E402

import colibri_comun as K  # noqa: E402

K.preparar_escena()
K.asegurar("/work/entrega")
LETRAS = ["a", "b", "c"]
GIROS = ["g000", "g045", "g090", "g135", "g180", "g225", "g270", "g315"]
NEGRO = np.array([0.05, 0.05, 0.05])


def silueta(ruta, lado, factor):
    """Negro puro sobre blanco a partir del alfa del render, reducido por promedio."""
    alfa = K.reducir(K.leer(ruta, lado)[..., 3], factor)[..., None]
    return 1.0 - alfa * (1.0 - NEGRO)


def cabecera(img, y=0):
    for k, g in enumerate(GIROS):
        K.rotular(img, f"{int(g[1:])}", k * 80 + 4, y + 2, alto=10, color=(0.35, 0.35, 0.35))


# 1) Giro de 8 vistas en negro puro (0 = perfil derecho, 90 = de frente, 270 = desde atrás).
img = K.lienzo(640, 18 + 3 * 80)
cabecera(img)
for f, letra in enumerate(LETRAS):
    for k, g in enumerate(GIROS):
        K.pegar(img, silueta(f"{K.SALIDA}/{letra}/{g}.png", 320, 4), k * 80, 18 + f * 80)
    img[18 + f * 80, :, :] = 0.8
    K.rotular(img, letra.upper(), 4, 18 + f * 80 + 64, alto=11, color=(0.75, 0.1, 0.1))
K.guardar(img, "/work/entrega/siluetas.png")

# 2) Perfil superpuesto al isotipo (negro: coincide; rojo: isotipo sin cubrir; azul: volumen fuera)
#    y prueba de 64 px junto al isotipo.
img = K.lienzo(640, 640)
iso = K.tinta_isotipo(640).astype(np.float32)
K.pegar(img, K.reducir(1.0 - iso[..., None] * (1.0 - NEGRO), 4), 20, 30)   # isotipo a 160 px
K.rotular(img, "ISOTIPO (referencia, sin modificar)", 8, 6, alto=11)
K.rotular(img, "A 64 PX:", 8, 200, alto=11)
K.pegar(img, K.reducir(1.0 - iso[..., None] * (1.0 - NEGRO), 10), 8, 222)
K.rotular(img, "isotipo", 8, 290, alto=10, color=(0.35, 0.35, 0.35))
medidas = {}
for k, letra in enumerate(LETRAS):
    K.pegar(img, silueta(f"{K.SALIDA}/{letra}/perfil.png", 640, 10), 8 + (k + 1) * 76, 222)
    K.rotular(img, letra.upper(), 8 + (k + 1) * 76, 290, alto=10, color=(0.35, 0.35, 0.35))
    sobre, iou, falta, sobra = K.comparar_perfil(f"{K.SALIDA}/{letra}/perfil.png")
    medidas[letra] = {"iou": round(iou, 3), "isotipo_sin_cubrir": round(falta, 3), "volumen_fuera": round(sobra, 3)}
    x, y = [(320, 0), (0, 320), (320, 320)][k]
    K.pegar(img, K.reducir(sobre, 2), x, y)
    K.rotular(img, f"{letra.upper()} sobre isotipo  IoU {iou:.2f}", x + 170, y + 6, alto=11)
img[320, :, :] = img[:, 320, :] = 0.75
K.guardar(img, "/work/entrega/siluetas-lateral.png")
with open(f"{K.SALIDA}/medidas-perfil.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1)
print("MEDIDAS", json.dumps(medidas))

# 3) El mismo giro en arcilla gris.
img = K.lienzo(640, 18 + 3 * 80, 0.955)
cabecera(img)
for f, letra in enumerate(LETRAS):
    for k, g in enumerate(GIROS):
        rgba = K.reducir(K.leer(f"{K.SALIDA}/{letra}/{g}.png", 320), 4)
        K.pegar(img, K.sobre(K.lienzo(80, 80, 0.955), rgba), k * 80, 18 + f * 80)
    img[18 + f * 80, :, :] = 0.8
    K.rotular(img, letra.upper(), 4, 18 + f * 80 + 64, alto=11, color=(0.75, 0.1, 0.1))
K.guardar(img, "/work/entrega/giro-arcilla.png")

# 4) Unión cuerpo-tentáculo: tres cuartos trasero desde abajo.
img = K.lienzo(639, 213, 0.955)
for k, letra in enumerate(LETRAS):
    K.pegar(img, K.sobre(K.lienzo(213, 213, 0.955), K.leer(f"{K.SALIDA}/{letra}/inferior_trasera.png", 213)),
            k * 213, 0)
    img[:, k * 213, :] = 0.75
    K.rotular(img, letra.upper(), k * 213 + 6, 6, alto=11, color=(0.75, 0.1, 0.1))
K.guardar(img, "/work/entrega/union-tentaculo.png")
print("HECHO siluetas")
