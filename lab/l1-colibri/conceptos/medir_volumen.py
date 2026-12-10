"""ES-0014 · Cifras de volumen y de movimiento, sin láminas: solo números auditables.

Uso (dentro de la jaula, después de conceptos.py a, b y c):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/medir_volumen.py
Salida: /work/salida/medidas-volumen.json
  - caja de cada concepto en reposo (envergadura = extensión en Y), en unidades de 100 px del isotipo;
  - coincidencia a 64 px de cada perfil con el isotipo;
  - barridos de pose sobre A: IoU del perfil con el isotipo en cada paso, no solo en los extremos.
"""
import json
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import colibri_comun as K  # noqa: E402

sc = K.preparar_escena(muestras=4)
K.asegurar(f"{K.SALIDA}/barrido")
res = {"unidad": "100 px del isotipo", "cajas": {}, "perfil_64px": {}, "barridos_a": {}}


def caja(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for ob in objs:
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        M = np.array(ev.matrix_world)
        p = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        lo, hi = np.minimum(lo, p.min(axis=0)), np.maximum(hi, p.max(axis=0))
        ev.to_mesh_clear()
    return [round(float(v), 2) for v in (hi - lo)]


# 1) Cajas en reposo y 2) coincidencia a 64 px (con los perfiles ya renderizados por conceptos.py).
iso64 = K.reducir(K.tinta_isotipo(640).astype(np.float32), 10) > 0.5
for letra in ("a", "b", "c"):
    objs = K.CONSTRUIR[letra]()
    dx, dy, dz = caja(objs)
    res["cajas"][letra] = {"largo_x": dx, "envergadura_y": dy, "alto_z": dz,
                           "envergadura_sobre_ancho_isotipo": round(dy / 9.62, 2)}
    K.limpiar(objs)
    vol64 = K.reducir(K.leer(f"{K.SALIDA}/{letra}/perfil.png", 640)[..., 3], 10) > 0.5
    res["perfil_64px"][letra] = round(float((iso64 & vol64).sum()) / float((iso64 | vol64).sum()), 3)

# 3) Barridos de pose sobre A (grados respecto al reposo).
BARRIDOS = {
    "cabeza": [-25, -12.5, 0, 12.5, 25],
    "rizo": [-30, -20, -10, 0, 10, 20, 30, 40],
    "cola": [-10, 0, 10, 20],
    "ala": [-10, 0, 10, 20, 35, 50, 70],
}
for parte, valores in BARRIDOS.items():
    serie = {}
    for v in valores:
        objs = K.CONSTRUIR["a"]({parte: v})
        ruta = f"{K.SALIDA}/barrido/{parte}_{v}.png"
        K.render_vista(sc, K.direccion(0, 0), ruta, escala=10.24, res=320)
        _, iou, _, _ = K.comparar_perfil(ruta, 320)
        serie[str(v)] = round(iou, 3)
        K.limpiar(objs)
    res["barridos_a"][parte] = {"iou_por_grado": serie, "minimo": min(serie.values())}

with open(f"{K.SALIDA}/medidas-volumen.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
print("VOLUMEN", json.dumps(res))
