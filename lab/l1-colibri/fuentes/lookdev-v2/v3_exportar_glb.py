"""ES-0020 · portabilidad · exporta A, B, C1 y C2 sobre B héroe y B móvil y lee el JSON de cada GLB.

Importa la malla recibida sin vacío padre ni escala, sustituye los materiales (Principled puro,
distancias en unidades de la malla, color de absorción convertido a la ley de glTF) y exporta con
el exportador integrado. C2 añade una malla: el núcleo (copia retraída del cuerpo).

También comprueba la conclusión de la V1 («iridiscente y translúcido no se exportan»): exporta
esferas con película delgada y subsuperficie hechas solo con el Principled y lista qué módulos
de extensión trae el exportador.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v3_exportar_glb.py
Escribe /work/v2/out/glb/colibri_B_{heroe,movil}_<material>.glb, /work/v2/out/glb/prueba-extensiones.glb
y /work/v2/out/portabilidad.json.
"""
import json
import os
import re
import sys

sys.path.insert(0, "/work/v2")
import bpy  # noqa: E402
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

REPARTOS = ["laca", "cristal", "hibrido-alas", "hibrido-nucleo"]


def limpio(x):
    if isinstance(x, (tuple, list)):
        return [round(float(a), 5) for a in x]
    return round(float(x), 5) if isinstance(x, float) else x


informe = {"blender": bpy.app.version_string, "repartos": {}, "archivos": {}, "materiales_blender": {}}
for clave, d in v.MATERIALES.items():
    e = {"principled": {k: limpio(val) for k, val in d["p"].items()}}
    if "absorcion" in d:
        col, dist = d["absorcion"]
        e["absorcion_color_blender"] = limpio(col)
        e["absorcion_color_convertido_gltf"] = limpio(v.conv_atenuacion(col))
        e["absorcion_distancia_malla"] = dist
        e["grosor_malla"] = d.get("grosor")
    informe["materiales_blender"][clave] = e

for reparto in REPARTOS:
    informe["repartos"][reparto] = v.REPARTOS[reparto]
    for nombre in ("colibri_B_heroe", "colibri_B_movil"):
        v.limpiar()
        _raiz, P = v.cargar(nombre, escala=None)
        v.vestir(P, reparto, escala=1.0, para_gltf=True)
        for m in [m for m in bpy.data.materials if m.users == 0]:
            bpy.data.materials.remove(m)
        archivo = f"{nombre}_{reparto}.glb"
        bpy.ops.export_scene.gltf(filepath=f"{v.GLB}/{archivo}", export_format="GLB", export_materials="EXPORT")
        r = v.resumen_glb(f"{v.GLB}/{archivo}")
        r["origen"] = {k: val for k, val in v.resumen_glb(f"/work/malla/{nombre}.glb").items()
                       if k in ("bytes", "triangulos", "vertices", "mallas", "nodos")}
        informe["archivos"][archivo] = r
        print("GLB", archivo, r["bytes"], "bytes", r["triangulos"], "tri", r["extensionsUsed"])
        print("MATERIALES", json.dumps(r["materiales"], ensure_ascii=False))

# --- comprobación de la V1: película delgada y subsuperficie, solo con el Principled
v.limpiar()
pruebas = {
    "pelicula-sobre-metal": {"Base Color": v.VIVO, "Metallic": 1.0, "Roughness": 0.22,
                             "Thin Film Thickness": 390.0, "Thin Film IOR": 1.45},
    "pelicula-sobre-dielectrico": {"Base Color": v.VIVO, "Roughness": 0.2,
                                   "Thin Film Thickness": 390.0, "Thin Film IOR": 1.45},
    "pelicula-sobre-cristal": {"Base Color": (1, 1, 1, 1), "Roughness": 0.05, "Transmission Weight": 1.0,
                               "Thin Film Thickness": 500.0, "Thin Film IOR": 1.33},
    "subsuperficie": {"Base Color": v.VIVO, "Roughness": 0.35, "Subsurface Weight": 1.0,
                      "Subsurface Radius": (1.0, 0.6, 0.4), "Subsurface Scale": 0.12},
    "capa-rugosidad-0,03": {"Base Color": v.TINTA, "Coat Weight": 1.0, "Coat Roughness": 0.03},
    "capa-rugosidad-0,06": {"Base Color": v.TINTA, "Coat Weight": 1.0, "Coat Roughness": 0.06},
}
for i, (nombre, params) in enumerate(pruebas.items()):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(i, 0, 0), segments=16, ring_count=8)
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    for k, val in params.items():
        c._pon(p, k, val)
    bpy.context.object.data.materials.append(m)
ruta = f"{v.GLB}/prueba-extensiones.glb"
bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", export_materials="EXPORT")
doc = v.leer_glb(ruta)

import io_scene_gltf2  # noqa: E402

raiz = os.path.dirname(io_scene_gltf2.__file__)
modulos, menciones = [], []
for carpeta, _, archivos in os.walk(os.path.join(raiz, "blender", "exp")):
    for a in sorted(archivos):
        if not a.endswith(".py"):
            continue
        rel = os.path.relpath(os.path.join(carpeta, a), raiz)
        if os.sep + "extensions" in carpeta and a != "__init__.py":
            modulos.append(rel)
        with open(os.path.join(carpeta, a), encoding="utf-8", errors="replace") as f:
            for num, linea in enumerate(f, 1):
                if re.search(r"iridescence|diffuse_transmission|KHR_materials_dispersion", linea):
                    menciones.append(f"{rel}:{num}: {linea.strip()}")
informe["comprobacion_v1"] = {
    "pregunta": "¿iridiscente y translúcido no se exportaban por usar nodos fuera del Principled?",
    "materiales_de_prueba": {k: {kk: limpio(vv) for kk, vv in p.items()} for k, p in pruebas.items()},
    "extensionsUsed": sorted(doc.get("extensionsUsed", [])),
    "escrito_por_material": {m["name"]: {"extensions": m.get("extensions", {}),
                                         "pbrMetallicRoughness": m.get("pbrMetallicRoughness", {})}
                             for m in doc.get("materials", [])},
    "modulos_de_extension_del_exportador": sorted(modulos),
    "menciones_de_iridescence_diffuse_transmission_dispersion_en_el_exportador": menciones,
}
print("PRUEBA extensionsUsed", informe["comprobacion_v1"]["extensionsUsed"])
for k, e in informe["comprobacion_v1"]["escrito_por_material"].items():
    print("PRUEBA", k, json.dumps(e["extensions"], ensure_ascii=False))
print("MODULOS", modulos)
print("MENCIONES", menciones)

with open(f"{v.SAL}/portabilidad.json", "w", encoding="utf-8") as f:
    json.dump(informe, f, indent=1, ensure_ascii=False, sort_keys=True)
