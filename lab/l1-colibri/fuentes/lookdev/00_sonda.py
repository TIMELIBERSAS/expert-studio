"""Sonda: qué ofrece este Blender (entradas del Principled, denoiser, motores)."""
import bpy

print("BLENDER", bpy.app.version_string)
m = bpy.data.materials.new("sonda")
m.use_nodes = True
p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for i in p.inputs:
    print("ENTRADA", repr(i.name), i.type, getattr(i, "default_value", None) if i.type == "VALUE" else "")
for prop in ("distribution", "subsurface_method"):
    print("PROP", prop, getattr(p, prop, "NO"))
sc = bpy.context.scene
print("MOTORES", [e.identifier for e in type(sc.render).bl_rna.properties["engine"].enum_items])
sc.render.engine = "CYCLES"
print("DENOISERS", [e.identifier for e in type(sc.cycles).bl_rna.properties["denoiser"].enum_items])
print("VISTAS", [e.identifier for e in type(sc.view_settings).bl_rna.properties["view_transform"].enum_items])
print("LOOKS", [e.identifier for e in type(sc.view_settings).bl_rna.properties["look"].enum_items][:12])
op = bpy.ops.export_scene.gltf.get_rna_type()
print("GLTF_OPS", [p.identifier for p in op.properties if "material" in p.identifier or "tangent" in p.identifier or "extension" in p.identifier or "extras" in p.identifier])
import os
print("HILOS", os.cpu_count())
