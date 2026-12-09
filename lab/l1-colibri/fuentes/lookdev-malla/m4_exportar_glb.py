"""ES-0018 · 4 · Primer GLB con material: laca azul tinta sobre B héroe y B móvil.

Importa la malla recibida sin escalar ni tocar la geometría, sustituye el material por la laca
(un solo material para todas las piezas: el acento de las ventosas está sin decidir) y exporta con
el exportador glTF integrado. Después lee el JSON del GLB escrito.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m4_exportar_glb.py
Escribe /work/out/colibri_B_heroe_laca.glb, /work/out/colibri_B_movil_laca.glb y /work/out/glb-laca-informe.json.
"""
import json
import os
import struct
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402
import comun as c  # noqa: E402


def leer_glb(ruta):
    with open(ruta, "rb") as f:
        magia, _version, _total = struct.unpack("<4sII", f.read(12))
        largo, tipo = struct.unpack("<I4s", f.read(8))
        assert magia == b"glTF" and tipo == b"JSON", (magia, tipo)
        return json.loads(f.read(largo))


def resumen(ruta):
    doc = leer_glb(ruta)
    acc = doc.get("accessors", [])
    prims = [p for m in doc.get("meshes", []) for p in m.get("primitives", [])]
    return {
        "bytes": os.path.getsize(ruta),
        "generador": doc.get("asset", {}).get("generator"),
        "extensionsUsed": sorted(doc.get("extensionsUsed", [])),
        "extensionsRequired": sorted(doc.get("extensionsRequired", [])),
        "nodos": len(doc.get("nodes", [])),
        "mallas": len(doc.get("meshes", [])),
        "primitivas": len(prims),
        "triangulos": sum(acc[p["indices"]]["count"] // 3 for p in prims if "indices" in p),
        "vertices": sum(acc[p["attributes"]["POSITION"]]["count"] for p in prims),
        "atributos_por_malla": {m.get("name"): sorted(m["primitives"][0]["attributes"]) for m in doc.get("meshes", [])},
        "texturas": len(doc.get("textures", [])),
        "imagenes": len(doc.get("images", [])),
        "materiales": doc.get("materials", []),
    }


informe = {"blender": bpy.app.version_string, "archivos": {}}
for nombre in ("colibri_B_heroe", "colibri_B_movil"):
    c.limpiar()
    origen = f"/work/malla/{nombre}.glb"
    bpy.ops.import_scene.gltf(filepath=origen)
    laca = c.material("laca", c.hex_lin(c.AZUL_TINTA), "laca-azul-tinta")
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(laca)
    for m in [m for m in bpy.data.materials if m.users == 0]:
        bpy.data.materials.remove(m)
    destino = f"{c.SALIDA}/{nombre}_laca.glb"
    bpy.ops.export_scene.gltf(filepath=destino, export_format="GLB", export_materials="EXPORT")
    informe["archivos"][f"{nombre}_laca.glb"] = {"origen": resumen(origen), "exportado": resumen(destino)}
    e = informe["archivos"][f"{nombre}_laca.glb"]["exportado"]
    print("GLB", nombre, e["bytes"], "bytes", e["triangulos"], "tri", e["extensionsUsed"], e["atributos_por_malla"])
    print("MATERIALES", json.dumps(e["materiales"], ensure_ascii=False))

with open(f"{c.SALIDA}/glb-laca-informe.json", "w", encoding="utf-8") as f:
    json.dump(informe, f, indent=1, ensure_ascii=False, sort_keys=True)
