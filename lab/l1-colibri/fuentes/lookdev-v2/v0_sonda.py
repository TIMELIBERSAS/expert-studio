"""ES-0020 · 0 · Sonda: piezas de la malla B V1 (límites, cierre, UV) y entradas del Principled.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v0_sonda.py
Escribe /work/v2/out/sonda.json.
"""
import json
import os
import sys

sys.path.insert(0, "/work")
import bmesh  # noqa: E402
import bpy  # noqa: E402
import comun as c  # noqa: E402

c.limpiar()
os.makedirs("/work/v2/out", exist_ok=True)
info = {"blender": bpy.app.version_string, "piezas": {}}
for nombre in ("colibri_B_heroe", "colibri_B_movil"):
    c.limpiar()
    bpy.ops.import_scene.gltf(filepath=f"/work/malla/{nombre}.glb")
    piezas = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        abiertas = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        no_var = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        vol = bm.calc_volume(signed=True)
        bm.free()
        xs = [o.matrix_world @ v.co for v in o.data.vertices]
        piezas[o.name] = {
            "vertices": len(o.data.vertices),
            "caras": len(o.data.polygons),
            "min": [round(min(p[i] for p in xs), 3) for i in range(3)],
            "max": [round(max(p[i] for p in xs), 3) for i in range(3)],
            "aristas_abiertas": abiertas,
            "aristas_no_variedad": no_var,
            "volumen_con_signo": round(vol, 5),
            "uv": [u.name for u in o.data.uv_layers],
            "materiales": [m.name for m in o.data.materials if m],
        }
        print("PIEZA", nombre, o.name, piezas[o.name])
    info["piezas"][nombre] = piezas

m = bpy.data.materials.new("sonda")
m.use_nodes = True
p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
info["entradas_principled"] = [i.name for i in p.inputs]
print("ENTRADAS", info["entradas_principled"])
props = bpy.ops.export_scene.gltf.get_rna_type().properties
info["opciones_exportador"] = sorted(k for k in props.keys() if k.startswith("export_"))
print("EXPORT", info["opciones_exportador"])
with open("/work/v2/out/sonda.json", "w", encoding="utf-8") as f:
    json.dump(info, f, indent=1, ensure_ascii=False)
