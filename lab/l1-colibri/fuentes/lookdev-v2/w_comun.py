"""ES-0020 · segunda parte · módulo común para la malla V2 (/work/malla-v2/).

La malla V2 trae: «cuerpo» con dos ranuras de material (0 cuerpo, 1 tentáculo), «ala_izq» y
«ala_der» aparte, y dos vacíos de pivote. El archivo «_cristal» es un solo objeto con las mismas
dos ranuras (las alas van en la ranura 0). Aquí: carga, repartos por zona, núcleo, identificadores
por ranura y los materiales nuevos. Lo demás (luces, medidas, GLB) viene de v2_comun.py.
"""
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

SAL = "/work/v2/out-mallav2"
GLB = "/work/v2/out-mallav2/glb"
TMP = "/work/v2/tmp"

M = v.MATERIALES
# tentáculo translúcido: absorbe a media distancia (el tentáculo mide ~0,04–0,08 de grueso)
M["cristal-tentaculo"] = {"p": {"Base Color": (1, 1, 1, 1), "Roughness": 0.05, "IOR": 1.52, "Transmission Weight": 1.0},
                          "absorcion": ((0.02, 0.10, 0.70, 1.0), 0.020), "grosor": 0.04}
# volumen único: alas (delgadas) y cuerpo (grueso) comparten material; con la distancia del cuerpo
# de la primera parte (0,065) las alas salían incoloras (croma media 0,08). Distancia intermedia.
M["cristal-unico"] = {"p": dict(M["cristal"]["p"]), "absorcion": ((0.02, 0.10, 0.70, 1.0), 0.025), "grosor": 0.06}
# propuesta «navegador»: nada depende de refractar lo que hay detrás del colibrí
M["laca-honda"] = {"p": dict(M["laca"]["p"], **{"Emission Color": v.mezcla(v.TINTA, v.VIVO, 0.5), "Emission Strength": 0.12})}
M["ala-falsa"] = {"p": {"Base Color": v.mezcla(v.TINTA, v.VIVO, 0.6), "Metallic": 0.2, "Roughness": 0.35,
                        "Coat Weight": 1.0, "Coat Roughness": 0.08,
                        "Emission Color": v.VIVO, "Emission Strength": 0.12}}
M["nucleo-vivo"] = {"p": {"Base Color": v.mezcla(v.TINTA, v.VIVO, 0.7), "Roughness": 0.5,
                          "Emission Color": v.VIVO, "Emission Strength": 0.35}}

# reparto: zona -> material. «archivo»: sufijo de la malla que usa.
REPARTOS = {
    "laca": {"cuerpo": "laca", "tentaculo": "laca", "alas": "laca"},
    "cristal": {"cuerpo": "cristal-unico", "tentaculo": "cristal-unico", "archivo": "_cristal"},
    "hibrido-alas": {"cuerpo": "laca", "tentaculo": "laca", "alas": "cristal-fino"},
    "hibrido-nucleo": {"cuerpo": "piel", "tentaculo": "piel", "alas": "cristal-fino", "nucleo": "nucleo"},
    "hibrido-tentaculo": {"cuerpo": "laca", "tentaculo": "cristal-tentaculo", "alas": "laca"},
    # el núcleo solo existe bajo el tentáculo: bajo el cuerpo opaco no se vería
    "navegador": {"cuerpo": "laca-honda", "tentaculo": "piel", "alas": "ala-falsa", "nucleo": "nucleo-vivo",
                  "nucleo_solo_tentaculo": True},
}
NO_SON_MATERIAL = ("archivo", "nucleo_solo_tentaculo")
ORDEN = ["laca", "cristal", "hibrido-alas", "hibrido-nucleo", "hibrido-tentaculo", "navegador"]
ROTULOS = {
    "laca": "A · Laca",
    "cristal": "B · Cristal, volumen único",
    "hibrido-alas": "C1 · Alas de cristal",
    "hibrido-nucleo": "C2 · Núcleo bajo piel",
    "hibrido-tentaculo": "C3 · Tentáculo translúcido",
    "navegador": "N · Pensada para navegador",
}
CORTO = {"laca": "A", "cristal": "B", "hibrido-alas": "C1", "hibrido-nucleo": "C2", "hibrido-tentaculo": "C3", "navegador": "N"}
LUZ_DE = {"laca": "laca", "cristal": "cristal", "hibrido-alas": "hibrido", "hibrido-nucleo": "hibrido",
          "hibrido-tentaculo": "laca", "navegador": "laca"}
# sin nada luminoso detrás del colibrí: lo más parecido en Cycles a «refractar un fondo casi negro»
SIN_FONDO = {"principal", "vientre", "caja"}


def cargar(reparto, nivel="heroe", escala=v.ESCALA):
    """Importa la malla V2 que pide el reparto. Devuelve (raíz, O) con O = {cuerpo, alas, nucleo}.

    escala=None: sin vacío padre (para exportar con la jerarquía recibida). No toca la geometría.
    """
    archivo = f"colibri_v2_{nivel}{REPARTOS[reparto].get('archivo', '')}"
    bpy.ops.import_scene.gltf(filepath=f"/work/malla-v2/{archivo}.glb")
    todos = list(bpy.context.scene.objects)
    mallas = [o for o in todos if o.type == "MESH"]
    raiz = None
    if escala is not None:
        raiz = bpy.data.objects.new("raiz", None)
        bpy.context.scene.collection.objects.link(raiz)
        for o in todos:
            if o.parent is None:
                o.parent = raiz
        raiz.scale = (escala, escala, escala)
    O = {"cuerpo": [o for o in mallas if not o.name.startswith("ala")][0],
         "alas": [o for o in mallas if o.name.startswith("ala")], "nucleo": None, "archivo": archivo}
    assert len(O["cuerpo"].data.materials) == 2, [m.name for m in O["cuerpo"].data.materials]
    return raiz, O


def crear_nucleo(O, solo_tentaculo=False):
    """Copia soldada del cuerpo, retraída por la normal y limitada por el espesor local.
    solo_tentaculo: después de retraer se borran las caras de la ranura del cuerpo."""
    if O["nucleo"] is not None:
        return O["nucleo"]
    from mathutils.bvhtree import BVHTree
    src = O["cuerpo"]
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = "nucleo"
    ob.data.name = "nucleo"
    bpy.context.scene.collection.objects.link(ob)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.update()
    arbol = BVHTree.FromPolygons([x.co.copy() for x in me.vertices], [tuple(p.vertices) for p in me.polygons])
    nuevas = []
    for x in me.vertices:
        nrm = x.normal.copy()
        golpe = arbol.ray_cast(x.co - nrm * 1e-4, -nrm)
        espesor = golpe[3] if golpe[0] is not None else 0.0
        nuevas.append(x.co - nrm * min(v.RETRACCION_NUCLEO, v.RETRACCION_RELATIVA * espesor))
    for x, p in zip(me.vertices, nuevas):
        x.co = p
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    if solo_tentaculo:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 0], context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.update()
    O["nucleo"] = ob
    return ob


def vestir(O, reparto, escala=v.ESCALA, para_gltf=False):
    """Asigna materiales por ranura según REPARTOS[reparto]. Devuelve {clave: material}."""
    r = REPARTOS[reparto]
    hechos = {}

    def mat(clave):
        if clave not in hechos:
            hechos[clave] = v.material(clave, escala, para_gltf, nombre=clave)
        return hechos[clave]

    O["cuerpo"].data.materials[0] = mat(r["cuerpo"])
    O["cuerpo"].data.materials[1] = mat(r["tentaculo"])
    for a in O["alas"]:
        a.data.materials[0] = mat(r["alas"])
    if "nucleo" in r:
        n = crear_nucleo(O, r.get("nucleo_solo_tentaculo", False))
        n.data.materials[0] = mat(r["nucleo"])
        n.data.materials[1] = mat(r["nucleo"])
        n.hide_render = False
    elif O["nucleo"] is not None:
        O["nucleo"].hide_render = True
    return hechos


ID = {"cuerpo": 0.2, "tentaculo": 0.4, "alas": 0.6}


def _mat_id(valor):
    m = bpy.data.materials.new("id")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (valor, 0, 0, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def zonas(O):
    """Máscaras por zona del encuadre actual, por ranura de material (el tentáculo ya es una ranura).
    En el archivo de volumen único las alas van en la ranura del cuerpo."""
    sc = bpy.context.scene
    antes = (sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform, sc.cycles.filter_width)
    objs = [O["cuerpo"]] + O["alas"]
    guardados = {o.name: list(o.data.materials) for o in objs}
    ids = {k: _mat_id(x) for k, x in ID.items()}
    O["cuerpo"].data.materials[0] = ids["cuerpo"]
    O["cuerpo"].data.materials[1] = ids["tentaculo"]
    for a in O["alas"]:
        a.data.materials[0] = ids["alas"]
    oculto = None
    if O["nucleo"] is not None:
        oculto = O["nucleo"].hide_render
        O["nucleo"].hide_render = True
    sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform, sc.cycles.filter_width = 1, False, "Raw", 0.01
    sc.render.filepath = f"{TMP}/id-v2.png"
    bpy.ops.render.render(write_still=True)
    a = c.leer(sc.render.filepath)
    sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform, sc.cycles.filter_width = antes
    for o in objs:
        for i, m in enumerate(guardados[o.name]):
            o.data.materials[i] = m
    if oculto is not None:
        O["nucleo"].hide_render = oculto
    for m in ids.values():
        bpy.data.materials.remove(m)
    obj = a[..., 3] > 0.5
    return {k: obj & (np.abs(a[..., 0] - x) < 0.08) for k, x in ID.items()}
