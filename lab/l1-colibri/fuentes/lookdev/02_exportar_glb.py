"""ES-0016 · 2 · Portabilidad: exporta las familias con el exportador glTF integrado y lee el JSON del GLB.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/02_exportar_glb.py
Escribe /work/out/export-familias.glb (no se versiona) y /work/out/export-extensiones.json.
"""
import json
import os
import re
import struct
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402
import comun as c  # noqa: E402

c.limpiar()
base, acento = c.paleta("marca")
for i, fam in enumerate(c.FAMILIAS):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(i, 0, 0))
    ob = bpy.context.object
    ob.name = f"muestra-{fam}"
    vol = (c.hex_lin(c.AZUL_VIVO), 2.2) if fam == "vidrio" else None
    ob.data.materials.append(c.material(fam, base, fam, vol))

# variantes para comprobar extensiones que las seis familias no ejercitan
extras = {
    "x-pelicula-dielectrica": {"Base Color": base, "Roughness": 0.2, "Thin Film Thickness": 390.0, "Thin Film IOR": 1.45},
    "x-especular-tintado": {"Base Color": base, "Specular IOR Level": 0.9, "Specular Tint": (1.0, 0.6, 0.2, 1.0), "IOR": 1.33},
    "x-emisivo-fuerte": {"Base Color": base, "Emission Color": acento, "Emission Strength": 4.0},
    "x-subsuperficie-y-transmision": {"Base Color": base, "Subsurface Weight": 0.5, "Transmission Weight": 0.5},
}
for i, (nombre, params) in enumerate(extras.items()):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(i, 1, 0))
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in params.items():
        c._pon(p, k, v)
    bpy.context.object.data.materials.append(m)

# intento de KHR_materials_volume: vidrio + absorción + grupo «glTF Material Output» con Thickness
try:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(0, 2, 0))
    mv = c.material("vidrio", base, "x-vidrio-con-grosor", (c.hex_lin(c.AZUL_VIVO), 2.2))
    g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    n = mv.node_tree.nodes.new("ShaderNodeGroup")
    n.node_tree = g
    n.inputs["Thickness"].default_value = 0.3
    bpy.context.object.data.materials.append(mv)
except Exception as e:  # noqa: BLE001
    print("AVISO grupo glTF:", e)

glb = f"{c.SALIDA}/export-familias.glb"
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_tangents=True, export_materials="EXPORT")

with open(glb, "rb") as f:
    magia, version, total = struct.unpack("<4sII", f.read(12))
    largo, tipo = struct.unpack("<I4s", f.read(8))
    doc = json.loads(f.read(largo))
assert magia == b"glTF" and tipo == b"JSON", (magia, tipo)

# qué extensiones de material conoce el código del exportador integrado
import io_scene_gltf2  # noqa: E402

raiz = os.path.dirname(io_scene_gltf2.__file__)
conocidas = set()
for carpeta, _, archivos in os.walk(raiz):
    if os.sep + "imp" in carpeta:  # solo el lado exportador
        continue
    for a in archivos:
        if a.endswith(".py"):
            with open(os.path.join(carpeta, a), encoding="utf-8", errors="replace") as f:
                conocidas.update(re.findall(r"KHR_materials_[a-z_]+", f.read()))

info = bpy.context.preferences.addons.get("io_scene_gltf2")
resumen = {
    "blender": bpy.app.version_string,
    "generador": doc.get("asset", {}).get("generator"),
    "bytes_glb": os.path.getsize(glb),
    "extensionsUsed": sorted(doc.get("extensionsUsed", [])),
    "extensionsRequired": sorted(doc.get("extensionsRequired", [])),
    "extensiones_que_menciona_el_exportador": sorted(conocidas),
    "materiales": {},
}
for m in doc.get("materials", []):
    resumen["materiales"][m["name"]] = {
        "pbrMetallicRoughness": m.get("pbrMetallicRoughness", {}),
        "extensions": m.get("extensions", {}),
        "otros": {k: v for k, v in m.items() if k not in ("name", "pbrMetallicRoughness", "extensions")},
    }
texto = json.dumps(resumen, indent=1, ensure_ascii=False, sort_keys=True)
with open(f"{c.SALIDA}/export-extensiones.json", "w", encoding="utf-8") as f:
    f.write(texto + "\n")
print("extensionsUsed", resumen["extensionsUsed"])
for nombre, m in resumen["materiales"].items():
    print(nombre, "->", sorted(m["extensions"]) or "ninguna")
