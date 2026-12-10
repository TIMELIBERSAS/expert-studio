# ES-0019 r2 · La malla de la RONDA 1 medida con las pruebas de la ronda 2, para comparar antes y después.
# Uso: blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_medir_r1.py
# Lee /work/v2/out/colibri_v2-r1.blend y /work/v2/v2_malla_r1.py (copias de la ronda 1). Escribe
# /work/v2/out/medidas_r1_misma_prueba.json.
import json
import math
import sys

sys.path.insert(0, "/work/v2")
sys.path.insert(0, "/work")
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import colibri_malla as M1
import v2_malla_r1 as V

bpy.ops.wm.open_mainfile(filepath="/work/v2/out/colibri_v2-r1.blend")
D = M1.leer()
E = V.Espina(D)
_, DAT = V.jaula_cuerpo(D, E)


def coords(ob):
    a = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def pesos(ob, grupo):
    w = np.zeros(len(ob.data.vertices))
    gi = ob.vertex_groups[grupo].index
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group == gi:
                w[v.index] = g.weight
    return w


def estiramiento(ob, X1):
    v0 = coords(ob)
    ed = np.array([e.vertices[:] for e in ob.data.edges])
    l0 = np.linalg.norm(v0[ed[:, 0]] - v0[ed[:, 1]], axis=1)
    l1 = np.linalg.norm(X1[ed[:, 0]] - X1[ed[:, 1]], axis=1)
    q = l1[l0 > 1e-9] / l0[l0 > 1e-9]
    return dict(aristas=int(len(q)), aristas_fuera_25=int(((q < 0.75) | (q > 1.25)).sum()),
                arista_min=round(float(q.min()), 3), arista_max=round(float(q.max()), 3))


ala, cu = bpy.data.objects["ala_izq_V2_heroe"], bpy.data.objects["cuerpo_V2_heroe"]
res = dict(nota="malla y pesos de prueba de la ronda 1; giro del ala sobre el eje +X en su pivote de entonces; "
                "cuello con una sola articulación en el centro de la sección 11,5", deformacion_heroe=[])
Xa, wa = V.de3(coords(ala)), pesos(ala, "prueba_aleteo")
for lineal in (1, 0):
    for ang in (80, 60, 40, -40):
        a = -math.radians(ang)
        if lineal:
            Y = Xa + wa[:, None] * (V.rotar(Xa, V.pivote_ala(1), (1, 0, 0), np.full(len(Xa), a)) - Xa)
        else:
            Y = V.rotar(Xa, V.pivote_ala(1), (1, 0, 0), a * wa)
        res["deformacion_heroe"].append(dict(pose=dict(aleteo=ang, lineal=lineal), pieza="ala_izq",
                                             **estiramiento(ala, V.a3(Y))))
Xc, wc = V.de3(coords(cu)), pesos(cu, "prueba_cuello")
c, _ = DAT["cu"](11.5)
for lineal in (1, 0):
    for ang in (32, -32):
        a = math.radians(ang)
        if lineal:
            Y = Xc + wc[:, None] * (V.rotar(Xc, (c[0], c[1], 0), (0, 0, 1), np.full(len(Xc), a)) - Xc)
        else:
            Y = V.rotar(Xc, (c[0], c[1], 0), (0, 0, 1), a * wc)
        res["deformacion_heroe"].append(dict(pose=dict(cabeceo=ang, lineal=lineal), pieza="cuerpo",
                                             **estiramiento(cu, V.a3(Y))))

# caras del ala casi apoyadas en la piel del cuerpo (misma definición que «roce» en v2_construir.py)
Xb = coords(cu)
ar = BVHTree.FromPolygons([tuple(p) for p in Xb], [p.vertices[:] for p in cu.data.polygons], epsilon=0.0)
res["roce"] = {}
for nom in ("ala_izq", "ala_der"):
    ob = bpy.data.objects[nom + "_V2_heroe"]
    n = par = opu = 0
    for p in ob.data.polygons:
        loc, nb, _, dist = ar.find_nearest(Vector(p.center), 1.0 * V.S)
        if loc is None:
            continue
        n += 1
        k = float(np.dot(np.array(nb), np.array(p.normal)))
        if abs(k) > math.cos(math.radians(12)):
            par += 1
            opu += k < 0
    ar_ = np.array([p.area for p in ob.data.polygons])
    res["roce"][nom] = dict(caras_a_menos_de_1u_de_la_piel=n, de_ellas_casi_paralelas=par,
                            de_ellas_con_normal_opuesta=int(opu), caras_area_menor_1e_8=int((ar_ < 1e-8).sum()))
with open("/work/v2/out/medidas_r1_misma_prueba.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
for d in res["deformacion_heroe"]:
    print("R1 deformación", d["pose"], d["aristas_fuera_25"], "de", d["aristas"], d["arista_min"], d["arista_max"])
print("R1 roce", json.dumps(res["roce"]))
