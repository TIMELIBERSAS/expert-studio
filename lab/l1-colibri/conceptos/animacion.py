"""ES-0014 · Rangos de movimiento sobre un concepto: siluetas superpuestas de reposo y extremos.

Uso (dentro de la jaula):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/animacion.py -- a
Salida: /work/entrega/animacion.png y /work/salida/animacion-<letra>.json
Negro = reposo; grises = poses intermedias y extremas. La cifra es la coincidencia (IoU)
de la silueta de perfil de cada pose con el isotipo.
"""
import json
import sys

sys.path.insert(0, "/work")
import numpy as np  # noqa: E402

import colibri_comun as K  # noqa: E402

letra = sys.argv[sys.argv.index("--") + 1].lower()
sc = K.preparar_escena(muestras=4)
carpeta = f"{K.SALIDA}/anim-{letra}"
K.asegurar(carpeta)
K.asegurar("/work/entrega")
ESCALA = 13.0
iso = None

# celda: (rótulo, vista, [(nombre, pose, gris)]) — se pinta del más claro al más oscuro
CELDAS = [
    ("ALAS: barrido +35 / +70 (perfil)", "perfil",
     [("ala70", {"ala": 70}, 0.78), ("ala35", {"ala": 35}, 0.55), ("reposo", {}, 0.05)]),
    ("ALAS: barrido +35 / +70 (desde arriba)", "superior",
     [("ala70", {"ala": 70}, 0.78), ("ala35", {"ala": 35}, 0.55), ("reposo", {}, 0.05)]),
    ("TENTACULO: rizo -30 / +40 (perfil)", "perfil",
     [("rizo-30", {"rizo": -30}, 0.78), ("rizo40", {"rizo": 40}, 0.55), ("reposo", {}, 0.05)]),
    ("CABEZA: giro 25 (perfil) y cola +20", "perfil",
     [("cola20", {"cola": 20}, 0.78), ("cabeza25", {"cabeza": 25}, 0.55), ("reposo", {}, 0.05)]),
]
DIRS = {"perfil": K.direccion(0, 0), "superior": (0, 0, 1)}

alfas, medidas = {}, {}
poses = {}
for _, vista, capas in CELDAS:
    for nombre, pose, _ in capas:
        poses.setdefault(nombre, (pose, set()))[1].add(vista)
        poses[nombre][1].add("perfil")
for nombre, (pose, vistas) in poses.items():
    objs = K.CONSTRUIR[letra](pose)
    for vista in sorted(vistas):
        ruta = f"{carpeta}/{nombre}-{vista}.png"
        K.render_vista(sc, DIRS[vista], ruta, escala=ESCALA, res=320)
        alfas[(nombre, vista)] = K.leer(ruta, 320)[..., 3]
    # coincidencia con el isotipo, con el perfil alineado (escala 10,24)
    ruta = f"{carpeta}/{nombre}-alineado.png"
    K.render_vista(sc, DIRS["perfil"], ruta, escala=10.24, res=320)
    _, iou, _, _ = K.comparar_perfil(ruta, 320)
    medidas[nombre] = round(iou, 3)
    K.limpiar(objs)
print("ANIMACION", json.dumps(medidas))
with open(f"{K.SALIDA}/animacion-{letra}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1)

img = K.lienzo(640, 640)
for k, (rotulo, vista, capas) in enumerate(CELDAS):
    x, y = (k % 2) * 320, (k // 2) * 320
    celda = K.lienzo(320, 320)
    for nombre, _, gris in capas:
        a = alfas[(nombre, vista)][..., None]
        celda = celda * (1 - a) + gris * a
    K.pegar(img, celda, x, y)
    K.rotular(img, rotulo, x + 8, y + 6, alto=11)
    pie = "  ".join(f"{n} {medidas[n]:.2f}" for n, _, _ in capas)
    K.rotular(img, "IoU con isotipo: " + pie, x + 8, y + 300, alto=10, color=(0.35, 0.35, 0.35))
img[320, :, :] = img[:, 320, :] = 0.75
K.guardar(img, "/work/entrega/animacion.png")
print("HECHO animacion", letra)
