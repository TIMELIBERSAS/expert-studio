"""ES-0018 · 3 · Primeros planos con luz rasante: unión ala–cuerpo y tentáculo con ventosas.

Laca en gris neutro 0,45 (misma familia que la propuesta) para que el reflejo delate la malla.
La cámara se coloca a partir de la geometría: no hay coordenadas puestas a mano.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m3_primer_plano.py
Escribe /work/out/06-primer-plano-rasante.png y /work/out/primer-plano-medidas.json.
"""
import json
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
import comun as c  # noqa: E402
import malla_comun as mc  # noqa: E402

c.limpiar()
raiz, principales, ventosas = mc.cargar("colibri_B_heroe")
bpy.context.view_layer.update()
gris = c.material("laca", (0.45, 0.45, 0.45, 1.0), "laca-neutra")
for o in principales + ventosas:
    o.data.materials.clear()
    o.data.materials.append(gris)


def mundo_de(o):
    co = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    no = np.array([tuple((o.matrix_world.to_3x3() @ v.normal).normalized()) for v in o.data.vertices])
    return co, no


def plano(nombre, objetivo, hacia_camara, ancho):
    """Cámara a 4 unidades del objetivo; luz rasante: casi perpendicular a la vista."""
    v = Vector(hacia_camara).normalized()
    der = Vector((0, 0, 1)).cross(v).normalized() * -1
    arriba = v.cross(der).normalized() * -1
    c.camara(lente=36 * 4.0 / ancho, pos=tuple(Vector(objetivo) + v * 4.0), mira=tuple(objetivo), res=(640, 300))
    for o in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    c.mundo_tenue(0.03)
    c._area("rasante", Vector(objetivo) + der * 3.2 + arriba * 1.0 + v * 0.45, 260, (0.5, 2.5), mira=tuple(objetivo))
    rgba = c.leer(c.render(f"{c.TMP}/pp-{nombre}.png"))
    return c.sobre_fondo(rgba), mc.medir(rgba)


datos = {}
# 1. unión ala–cuerpo: raíz del ala del lado de cámara (y < 0) = sus vértices más cercanos al eje del cuerpo
ala = min((o for o in principales if "ala" in o.name), key=lambda o: mundo_de(o)[0][:, 1].mean())
co, _ = mundo_de(ala)
cuerpo = next(o for o in principales if "cuerpo" in o.name)
cc, _ = mundo_de(cuerpo)
centro_cuerpo = cc.mean(axis=0)
d = np.linalg.norm(co - centro_cuerpo, axis=1)
raiz_ala = co[d <= np.percentile(d, 8)].mean(axis=0)
datos["union"] = {"ala": ala.name, "objetivo": [round(float(x), 3) for x in raiz_ala]}
img1, m1 = plano("union", raiz_ala, (0.25, -1.0, 0.55), 2.1)

# 2. tentáculo con ventosas: cámara sobre la normal media de las ventosas
co, no = mundo_de(ventosas[0])
centro_v = co.mean(axis=0)
normal_v = no.mean(axis=0)
datos["ventosas"] = {
    "objetivo": [round(float(x), 3) for x in centro_v],
    "normal_media": [round(float(x), 3) for x in normal_v / (np.linalg.norm(normal_v) + 1e-9)],
    "modulo_normal_media": round(float(np.linalg.norm(normal_v)), 3),
}
# tres cuartos: a medio camino entre la normal media de las ventosas y el lado de cámara (-Y)
hacia = (Vector(normal_v).normalized() * 0.7 + Vector((0, -1, 0)) * 0.7).normalized()
datos["ventosas"]["hacia_camara"] = [round(x, 3) for x in hacia]
img2, m2 = plano("ventosas", centro_v, tuple(hacia), 1.7)

datos["union"]["medidas"], datos["ventosas"]["medidas"] = m1, m2
print("DATOS", json.dumps(datos, ensure_ascii=False))
c.hoja([(img1, "Unión ala–cuerpo · laca neutra · luz rasante"),
        (img2, "Tentáculo y ventosas, tres cuartos hacia su normal media · laca neutra · luz rasante")],
       1, f"{c.SALIDA}/06-primer-plano-rasante.png")
with open(f"{c.SALIDA}/primer-plano-medidas.json", "w", encoding="utf-8") as f:
    json.dump(datos, f, indent=1, ensure_ascii=False)
