"""ES-0020 V2 · 0 · Sonda de la malla V2: objetos, ranuras de material, cierre, UV y jerarquía.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w0_sonda_v2.py
Escribe /work/v2/out-mallav2/sonda-v2.json.
"""
import json
import os
import sys

sys.path.insert(0, "/work")
import bmesh  # noqa: E402
import bpy  # noqa: E402
import comun as c  # noqa: E402

os.makedirs("/work/v2/out-mallav2", exist_ok=True)
info = {"blender": bpy.app.version_string, "archivos": {}}
for carpeta, nombre in (("malla-v2", "colibri_v2_heroe"), ("malla-v2", "colibri_v2_heroe_cristal"),
                        ("malla-v2", "colibri_v2_movil"), ("malla", "colibri_B_heroe")):
    c.limpiar()
    bpy.ops.import_scene.gltf(filepath=f"/work/{carpeta}/{nombre}.glb")
    objs = {}
    for o in bpy.context.scene.objects:
        e = {"tipo": o.type, "padre": o.parent.name if o.parent else None,
             "escala": [round(x, 4) for x in o.scale], "pos": [round(x, 4) for x in o.location]}
        if o.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(o.data)
            e["aristas_abiertas"] = sum(1 for ed in bm.edges if len(ed.link_faces) == 1)
            e["aristas_no_variedad"] = sum(1 for ed in bm.edges if len(ed.link_faces) > 2)
            e["volumen"] = round(bm.calc_volume(signed=True), 5)
            # el importador separa vértices en las costuras de UV: se cuenta otra vez soldando por posición
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            e["aristas_abiertas_soldando"] = sum(1 for ed in bm.edges if len(ed.link_faces) == 1)
            e["aristas_no_variedad_soldando"] = sum(1 for ed in bm.edges if len(ed.link_faces) > 2)
            bm.free()
            xs = [o.matrix_world @ v.co for v in o.data.vertices]
            e["vertices"] = len(o.data.vertices)
            e["triangulos"] = sum(len(p.vertices) - 2 for p in o.data.polygons)
            e["min"] = [round(min(p[i] for p in xs), 3) for i in range(3)]
            e["max"] = [round(max(p[i] for p in xs), 3) for i in range(3)]
            e["uv"] = [u.name for u in o.data.uv_layers]
            e["ranuras"] = [m.name if m else None for m in o.data.materials]
            cuenta = {}
            for p in o.data.polygons:
                cuenta[p.material_index] = cuenta.get(p.material_index, 0) + 1
            e["caras_por_ranura"] = cuenta
            e["atributos_color"] = [a.name for a in o.data.color_attributes]
        objs[o.name] = e
        print("OBJ", nombre, o.name, e.get("triangulos"), "abiertas", e.get("aristas_abiertas"),
              "soldando", e.get("aristas_abiertas_soldando"), "no variedad", e.get("aristas_no_variedad_soldando"))
    info["archivos"][nombre] = {"bytes": os.path.getsize(f"/work/{carpeta}/{nombre}.glb"), "objetos": objs}
with open("/work/v2/out-mallav2/sonda-v2.json", "w", encoding="utf-8") as f:
    json.dump(info, f, indent=1, ensure_ascii=False)
