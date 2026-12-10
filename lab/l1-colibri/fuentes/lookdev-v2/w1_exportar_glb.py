"""ES-0020 V2 · GLB de cada material sobre la malla V2 (héroe y móvil) y su portabilidad leída del JSON.

Importa la malla V2 sin vacío padre ni escala (conserva los pivotes de las alas), sustituye los
materiales por ranura y exporta con el exportador integrado. C2 y N añaden la malla «nucleo».
El cristal B usa el volumen único, que solo existe en héroe: no hay B móvil.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w1_exportar_glb.py
Escribe /work/v2/out-mallav2/glb/colibri_v2_{heroe,movil}_<material>.glb y /work/v2/out-mallav2/portabilidad-v2.json.
"""
import json
import os
import sys

sys.path.insert(0, "/work/v2")
import bpy  # noqa: E402
import v2_comun as v  # noqa: E402
import w_comun as w  # noqa: E402


def limpio(x):
    if isinstance(x, (tuple, list)):
        return [round(float(a), 5) for a in x]
    return round(float(x), 5) if isinstance(x, float) else x


os.makedirs(w.GLB, exist_ok=True)
informe = {"blender": bpy.app.version_string, "repartos": w.REPARTOS, "archivos": {}, "materiales_blender": {}}
usados = sorted({m for r in w.REPARTOS.values() for k, m in r.items() if k not in w.NO_SON_MATERIAL})
for clave in usados:
    d = v.MATERIALES[clave]
    e = {"principled": {k: limpio(val) for k, val in d["p"].items()}}
    if "absorcion" in d:
        col, dist = d["absorcion"]
        e.update({"absorcion_color_blender": limpio(col), "absorcion_color_convertido_gltf": limpio(v.conv_atenuacion(col)),
                  "absorcion_distancia_malla": dist, "grosor_malla": d.get("grosor")})
    informe["materiales_blender"][clave] = e

for reparto in w.ORDEN:
    for nivel in ("heroe", "movil"):
        if reparto == "cristal" and nivel == "movil":
            continue
        v.limpiar()
        _raiz, O = w.cargar(reparto, nivel, escala=None)
        w.vestir(O, reparto, escala=1.0, para_gltf=True)
        for m in [m for m in bpy.data.materials if m.users == 0]:
            bpy.data.materials.remove(m)
        archivo = f"colibri_v2_{nivel}_{reparto}.glb"
        bpy.ops.export_scene.gltf(filepath=f"{w.GLB}/{archivo}", export_format="GLB", export_materials="EXPORT")
        r = v.resumen_glb(f"{w.GLB}/{archivo}")
        r["malla_de_origen"] = O["archivo"] + ".glb"
        r["origen"] = {k: val for k, val in v.resumen_glb(f"/work/malla-v2/{O['archivo']}.glb").items()
                       if k in ("bytes", "triangulos", "vertices", "mallas", "nodos")}
        informe["archivos"][archivo] = r
        print("GLB", archivo, r["bytes"], "bytes", r["triangulos"], "tri", r["nodos"], "nodos", r["extensionsUsed"])
        for m in r["materiales"]:
            print("  MAT", m["name"], json.dumps(m.get("extensions", {}).get("KHR_materials_volume", {})), m.get("emissiveFactor"))

with open(f"{w.SAL}/portabilidad-v2.json", "w", encoding="utf-8") as f:
    json.dump(informe, f, indent=1, ensure_ascii=False, sort_keys=True)
