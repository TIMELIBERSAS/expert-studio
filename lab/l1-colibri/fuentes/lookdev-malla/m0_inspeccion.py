"""ES-0018 · 0 · Inspección de las mallas recibidas: objetos, triángulos, UV, materiales, caja.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m0_inspeccion.py
Escribe /work/out/malla-inspeccion.json y /work/out/malla-inspeccion.png (cuatro vistas en arcilla de B héroe).
"""
import json
import math
import os
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import comun as c  # noqa: E402

MALLAS = ["colibri_B_heroe", "colibri_A_heroe", "colibri_B_movil", "colibri_B_heroe_sin_ventosas"]
informe = {}
for nombre in MALLAS:
    c.limpiar()
    ruta = f"/work/malla/{nombre}.glb"
    bpy.ops.import_scene.gltf(filepath=ruta)
    objs = []
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in bpy.context.scene.objects:
        d = {"nombre": o.name, "tipo": o.type, "padre": o.parent.name if o.parent else None}
        if o.type == "MESH":
            me = o.data
            me.calc_loop_triangles()
            d.update({
                "vertices": len(me.vertices), "triangulos": len(me.loop_triangles),
                "capas_uv": [u.name for u in me.uv_layers],
                "atributos_color": [a.name for a in me.color_attributes],
                "materiales": [m.name if m else None for m in me.materials],
                "caras_suaves": int(sum(p.use_smooth for p in me.polygons)), "caras": len(me.polygons),
            })
            for v in me.vertices:
                w = o.matrix_world @ v.co
                lo = Vector((min(lo.x, w.x), min(lo.y, w.y), min(lo.z, w.z)))
                hi = Vector((max(hi.x, w.x), max(hi.y, w.y), max(hi.z, w.z)))
        objs.append(d)
    informe[nombre] = {
        "bytes": os.path.getsize(ruta), "objetos": objs,
        "triangulos_total": sum(o.get("triangulos", 0) for o in objs),
        "caja_min": [round(x, 4) for x in lo], "caja_max": [round(x, 4) for x in hi],
    }
    print("MALLA", nombre, json.dumps(informe[nombre], ensure_ascii=False))

    if nombre == "colibri_B_heroe":
        centro = (lo + hi) / 2
        radio = (hi - lo).length / 2
        arcilla = c.material("laca", (0.45, 0.45, 0.45, 1.0), "arcilla")
        arcilla.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.0
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(arcilla)
        teselas = []
        for rot, ang in (("desde -Y", -90), ("desde +X", 0), ("desde +Y", 90), ("desde -X", 180)):
            a = math.radians(ang)
            pos = centro + Vector((math.cos(a), math.sin(a), 0.15)) * radio * 6
            c.camara(lente=70, pos=tuple(pos), mira=tuple(centro), res=(320, 240))
            c.iluminar("estudio", tuple(centro))
            for L in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
                L.location = centro + (L.location - centro) * radio / 1.5
                L.data.energy *= (radio / 1.5) ** 2
            teselas.append((c.sobre_fondo(c.leer(c.render(f"{c.TMP}/insp-{ang}.png", 16))), rot))
        c.hoja(teselas, 2, f"{c.SALIDA}/malla-inspeccion.png", "B héroe en arcilla · cuatro vistas de orientación")

with open(f"{c.SALIDA}/malla-inspeccion.json", "w", encoding="utf-8") as f:
    json.dump(informe, f, indent=1, ensure_ascii=False)
