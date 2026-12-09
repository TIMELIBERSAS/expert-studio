"""ES-0014 · Construye un concepto (a, b o c), lo renderiza en arcilla gris y arma su hoja de modelo.

Uso (dentro de la jaula):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/conceptos.py -- a
  (añadir --prueba para renderizar solo el perfil y su comparación con el isotipo)
Salida: /work/salida/<letra>/*.png, /work/salida/concepto-<letra>.blend,
        /work/entrega/hoja-de-modelo-<letra>.png
"""
import json
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402

import colibri_comun as K  # noqa: E402

letra = sys.argv[sys.argv.index("--") + 1].lower()
prueba = "--prueba" in sys.argv
carpeta = f"{K.SALIDA}/{letra}"
K.asegurar(carpeta)
K.asegurar("/work/entrega")

sc = K.preparar_escena()
objs = K.CONSTRUIR[letra]()

ESCALA_HOJA = 11.0  # las vistas de la hoja y del giro comparten escala
# nombre: (giro, elevación, resolución, escala ortográfica)
VISTAS = {
    "perfil": (0, 0, 640, 10.24),  # alineado píxel a píxel con el isotipo
    "g000": (0, 0, 320, ESCALA_HOJA), "g045": (45, 15, 320, ESCALA_HOJA),
    "g090": (90, 0, 320, ESCALA_HOJA), "g135": (135, 15, 320, ESCALA_HOJA),
    "g180": (180, 0, 320, ESCALA_HOJA), "g225": (225, 15, 320, ESCALA_HOJA),
    "g270": (270, 0, 320, ESCALA_HOJA), "g315": (315, 15, 320, ESCALA_HOJA),
    "superior": (0, 90, 320, ESCALA_HOJA), "inferior_trasera": (225, -35, 320, ESCALA_HOJA),
}
for nombre, (giro, elev, res, escala) in VISTAS.items():
    if prueba and nombre not in ("perfil", "g045", "g090", "superior"):
        continue
    dire = (0, 0, 1) if nombre == "superior" else K.direccion(giro, elev)
    K.render_vista(sc, dire, f"{carpeta}/{nombre}.png", escala=escala, res=res)

img, iou, falta, sobra = K.comparar_perfil(f"{carpeta}/perfil.png")
K.guardar(img, f"{carpeta}/sobre.png")
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for ob in objs:
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    ev.to_mesh_clear()
medida = {"concepto": letra, "iou_perfil": round(iou, 3), "isotipo_sin_cubrir": round(falta, 3),
          "volumen_fuera": round(sobra, 3), "triangulos": tris, "objetos": len(objs)}
print("MEDIDA", json.dumps(medida))

if not prueba:
    with open(f"{carpeta}/medida.json", "w", encoding="utf-8") as f:
        json.dump(medida, f)
    bpy.ops.wm.save_as_mainfile(filepath=f"{K.SALIDA}/concepto-{letra}.blend")
    # Hoja de modelo: 2 x 2, misma escala en las cuatro vistas (cuadrícula = 1 unidad = 100 px del isotipo).
    hoja = K.lienzo(640, 640)
    celdas = [("g000", "LATERAL", 0, 0), ("g090", "FRONTAL", 320, 0),
              ("superior", "SUPERIOR", 0, 320), ("g045", "TRES CUARTOS", 320, 320)]
    for nombre, rot, x, y in celdas:
        celda = K.sobre(K.cuadricula(320, ESCALA_HOJA), K.leer(f"{carpeta}/{nombre}.png", 320))
        celda[0, :, :] = celda[:, 0, :] = 0.7
        K.pegar(hoja, celda, x, y)
        K.rotular(hoja, rot, x + 8, y + 6, alto=12)
    K.rotular(hoja, K.NOMBRES[letra].upper(), 8, 296, alto=13)
    K.rotular(hoja, "cuadricula = 100 px del isotipo", 8, 620, alto=10, color=(0.4, 0.4, 0.4))
    K.guardar(hoja, f"/work/entrega/hoja-de-modelo-{letra}.png")
print("HECHO", letra)
