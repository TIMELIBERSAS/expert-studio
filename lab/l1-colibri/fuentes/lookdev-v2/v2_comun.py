"""ES-0020 · look development V2 · módulo común.

Reutiliza por importación comun.py (ES-0016) y malla_comun.py (ES-0018), que están en /work.
Aquí: materiales V2 (todos Principled BSDF puro, para que el exportador glTF los lea), repartos
por pieza, esquemas de luz por material, máscaras de zona, cámara por escala, medidas y lectura
de GLB. Rutas bajo /work/v2. La malla se lee de /work/malla/ y el archivo no se modifica.
"""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, "/work")
import comun as c  # noqa: E402
import malla_comun as mc  # noqa: E402

SAL = "/work/v2/out"
TMP = "/work/v2/tmp"
GLB = "/work/v2/out/glb"
HILOS = 4
ESCALA = mc.ESCALA

TINTA = c.hex_lin(c.AZUL_TINTA)
VIVO = c.hex_lin(c.AZUL_VIVO)


def limpiar():
    sc = c.limpiar()
    sc.render.threads = HILOS
    # el núcleo bajo piel de cristal solo recibe luz si esta cruza la piel
    sc.cycles.caustics_refractive = True
    sc.cycles.max_bounces = 12
    sc.cycles.transmission_bounces = 12
    sc.cycles.blur_glossy = 1.0
    for d in (SAL, TMP, GLB):
        os.makedirs(d, exist_ok=True)
    return sc


# ---------------------------------------------------------------- materiales

def mezcla(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3)) + (1.0,)


# Parámetros del Principled. Distancias de absorción y grosores en unidades de la malla (~0,9 de alto).
MATERIALES = {
    # laca de la V1, tal cual (comparación)
    "laca-v1": {"p": c.parametros("laca", TINTA)},
    # A · laca refinada: base más oscura y menos difusa, capa con tinte y algo de rugosidad
    # (fondo parcialmente metálico bajo la capa: el azul sale del reflejo del fondo, no de la difusa)
    "laca": {"p": {"Base Color": mezcla(TINTA, VIVO, 0.25), "Metallic": 0.40, "Roughness": 0.46,
                   "Coat Weight": 1.0, "Coat Roughness": 0.06, "Coat IOR": 1.55,
                   "Coat Tint": (0.60, 0.72, 1.0, 1.0)}},
    # variantes de A que se ensayaron en la exploración y no se eligieron
    "laca-sin-metal": {"p": {"Base Color": mezcla(TINTA, (0, 0, 0), 0.25), "Roughness": 0.36,
                             "Specular IOR Level": 0.5, "Coat Weight": 1.0, "Coat Roughness": 0.06,
                             "Coat IOR": 1.55, "Coat Tint": (0.60, 0.72, 1.0, 1.0)}},
    "laca-fondo-metal": {"p": {"Base Color": mezcla(TINTA, VIVO, 0.30), "Metallic": 0.55, "Roughness": 0.46,
                               "Coat Weight": 1.0, "Coat Roughness": 0.06, "Coat IOR": 1.55,
                               "Coat Tint": (0.60, 0.72, 1.0, 1.0)}},
    "laca-borde": {"p": {"Base Color": mezcla(TINTA, (0, 0, 0), 0.25), "Roughness": 0.36,
                         "Coat Weight": 1.0, "Coat Roughness": 0.06, "Coat IOR": 1.55,
                         "Coat Tint": (0.60, 0.72, 1.0, 1.0),
                         "Sheen Weight": 0.35, "Sheen Roughness": 0.40, "Sheen Tint": (0.20, 0.42, 1.0, 1.0)}},
    # B · cristal óptico azul profundo: el color lo da la absorción por espesor
    "cristal": {"p": {"Base Color": (1, 1, 1, 1), "Roughness": 0.04, "IOR": 1.52, "Transmission Weight": 1.0},
                "absorcion": ((0.02, 0.10, 0.70, 1.0), 0.065), "grosor": 0.09},
    # cristal para piezas delgadas (alas, cola): absorbe antes, para que no se vuelvan incoloras
    "cristal-fino": {"p": {"Base Color": (1, 1, 1, 1), "Roughness": 0.06, "IOR": 1.52, "Transmission Weight": 1.0},
                     "absorcion": ((0.02, 0.10, 0.70, 1.0), 0.005), "grosor": 0.015},
    # C2 · piel de cristal sobre un núcleo opaco
    "piel": {"p": {"Base Color": (1, 1, 1, 1), "Roughness": 0.03, "IOR": 1.52, "Transmission Weight": 1.0},
             "absorcion": ((0.10, 0.30, 0.90, 1.0), 0.060), "grosor": 0.02},
    "nucleo": {"p": {"Base Color": mezcla(TINTA, VIVO, 0.55), "Roughness": 0.50, "Metallic": 0.0}},
}

# reparto: grupo de piezas -> material. Las ventosas van siempre con el cuerpo (sin acento propio).
REPARTOS = {
    "laca-v1": {"cuerpo": "laca-v1", "alas": "laca-v1", "cola": "laca-v1"},
    "laca": {"cuerpo": "laca", "alas": "laca", "cola": "laca"},
    "laca-fondo-metal": {"cuerpo": "laca-fondo-metal", "alas": "laca-fondo-metal", "cola": "laca-fondo-metal"},
    "laca-sin-metal": {"cuerpo": "laca-sin-metal", "alas": "laca-sin-metal", "cola": "laca-sin-metal"},
    "laca-borde": {"cuerpo": "laca-borde", "alas": "laca-borde", "cola": "laca-borde"},
    "cristal": {"cuerpo": "cristal", "alas": "cristal-fino", "cola": "cristal-fino"},
    "hibrido-alas": {"cuerpo": "laca", "alas": "cristal-fino", "cola": "cristal-fino"},
    "hibrido-nucleo": {"cuerpo": "piel", "nucleo": "nucleo", "alas": "cristal-fino", "cola": "cristal-fino"},
}
ROTULOS = {
    "laca-v1": "Laca V1",
    "laca": "A · Laca azul tinta refinada",
    "cristal": "B · Cristal óptico azul profundo",
    "hibrido-alas": "C1 · Cuerpo de laca, alas y cola de cristal",
    "hibrido-nucleo": "C2 · Núcleo opaco bajo piel de cristal",
}


def conv_atenuacion(color):
    """Color de absorción de Blender -> attenuationColor de glTF con la misma transmitancia.

    Blender (Volume Absorption): T = exp(-(1 - color) · t / d). glTF (KHR_materials_volume):
    T = attenuationColor ^ (t / d). Igualando: attenuationColor = exp(-(1 - color)).
    Fórmulas de memoria, sin fuente verificada.
    """
    return tuple(math.exp(-(1 - color[i])) for i in range(3)) + (1.0,)


def _grupo_gltf():
    g = bpy.data.node_groups.get("glTF Material Output")
    if g is None:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        g.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    return g


def material(clave, escala=ESCALA, para_gltf=False, nombre=None):
    """Material Principled puro. escala: la del vacío del que cuelga la malla (1 al exportar).

    para_gltf: escribe en el nodo de absorción el color convertido a la ley de glTF.
    """
    d = MATERIALES[clave]
    m = bpy.data.materials.new(nombre or clave)
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in d["p"].items():
        c._pon(p, k, v)
    if "absorcion" in d:
        color, dist = d["absorcion"]
        salida = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        va = nt.nodes.new("ShaderNodeVolumeAbsorption")
        va.inputs["Color"].default_value = conv_atenuacion(color) if para_gltf else color
        va.inputs["Density"].default_value = 1.0 / (dist * escala)
        nt.links.new(va.outputs[0], salida.inputs["Volume"])
        n = nt.nodes.new("ShaderNodeGroup")
        n.node_tree = _grupo_gltf()
        n.inputs["Thickness"].default_value = d.get("grosor", 0.05)
    return m


# ---------------------------------------------------------------- malla

def cargar(nombre="colibri_B_heroe", escala=ESCALA):
    """Importa el GLB y devuelve (raíz, piezas por grupo). No toca la geometría.

    escala=None: sin vacío padre (para exportar con la misma jerarquía que el archivo recibido).
    """
    bpy.ops.import_scene.gltf(filepath=f"/work/malla/{nombre}.glb")
    mallas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    raiz = None
    if escala is not None:
        raiz = bpy.data.objects.new("raiz", None)
        bpy.context.scene.collection.objects.link(raiz)
        for o in mallas:
            o.parent = raiz
        raiz.scale = (escala, escala, escala)
    P = {"cuerpo": [], "alas": [], "cola": [], "ventosas": [], "nucleo": []}
    for o in mallas:
        for g in ("cuerpo", "ala", "cola", "ventosas"):
            if g in o.name:
                P["alas" if g == "ala" else g].append(o)
    assert all(P[g] for g in ("cuerpo", "alas", "cola", "ventosas")), {g: len(v) for g, v in P.items()}
    return raiz, P


RETRACCION_NUCLEO = 0.022   # máximo, en unidades de la malla
RETRACCION_RELATIVA = 0.35  # y nunca más de esta parte del espesor local


def crear_nucleo(P):
    """Copia del cuerpo retraída a lo largo de la normal: el núcleo opaco del híbrido C2.

    La retracción se limita con el espesor local (rayo hacia dentro) para que no se invierta
    en las partes delgadas (pico, punta del tentáculo).
    """
    if P["nucleo"]:
        return P["nucleo"][0]
    from mathutils.bvhtree import BVHTree
    src = P["cuerpo"][0]
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = src.name.replace("cuerpo", "nucleo")
    ob.data.name = ob.name
    bpy.context.scene.collection.objects.link(ob)
    me = ob.data
    arbol = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    nuevas = []
    for v in me.vertices:
        nrm = v.normal.copy()
        golpe = arbol.ray_cast(v.co - nrm * 1e-4, -nrm)
        espesor = golpe[3] if golpe[0] is not None else 0.0
        nuevas.append(v.co - nrm * min(RETRACCION_NUCLEO, RETRACCION_RELATIVA * espesor))
    for v, p in zip(me.vertices, nuevas):
        v.co = p
    me.update()
    P["nucleo"].append(ob)
    return ob


def vestir(P, reparto, escala=ESCALA, para_gltf=False):
    """Asigna materiales según REPARTOS[reparto]. Devuelve {clave de material: material}."""
    r = REPARTOS[reparto]
    if "nucleo" in r:
        crear_nucleo(P)
    for o in P["nucleo"]:
        o.hide_render = "nucleo" not in r
    hechos = {}
    for grupo, objs in P.items():
        clave = r.get("cuerpo" if grupo == "ventosas" else grupo)
        if clave is None:
            continue
        if clave not in hechos:
            hechos[clave] = material(clave, escala, para_gltf, nombre=f"{clave}")
        for o in objs:
            o.data.materials.clear()
            o.data.materials.append(hechos[clave])
    return hechos


# ---------------------------------------------------------------- luz

FRIO = (0.80, 0.90, 1.0)
NEUTRO = (1.0, 1.0, 1.0)
LIMA_LUZ = c.hex_srgb(c.LIMA)

# (nombre, posición, potencia en W, tamaño, color). Paneles de área; todos miran al origen.
_BORDES_V1 = [
    ("borde-izq", (-4.2, 3.6, 1.2), 2600, (3.0, 5.0), FRIO),
    ("borde-der", (3.8, 3.8, 2.4), 2000, (3.0, 5.0), FRIO),
    ("borde-alto", (0.0, 3.0, 4.5), 1200, (5.0, 2.0), FRIO),
]
LUCES = {
    # V1: contraluz de borde + principal baja (esquema «borde-y-clave» de ES-0016)
    "v1": _BORDES_V1 + [("principal", (-5.0, -1.6, 1.8), 320, 3.6, NEUTRO)],
    # V2 para la laca: lo mismo + franja baja delantera (vientre y tentáculo) + panel bajo trasero
    "laca": _BORDES_V1 + [
        ("principal", (-5.0, -1.6, 1.8), 320, 3.6, NEUTRO),
        ("vientre", (0.9, -3.4, -3.3), 130, (5.5, 0.7), NEUTRO),
        ("bajo-atras", (0.6, 3.4, -3.4), 600, (4.5, 1.6), FRIO),
    ],
    # V2 para el cristal: se ilumina desde atrás y desde abajo; delante solo una caja para el reflejo
    "cristal": [
        ("fondo-izq", (-4.2, 3.6, 1.2), 180, (3.0, 5.0), FRIO),
        ("fondo-der", (3.8, 3.8, 2.4), 140, (3.0, 5.0), FRIO),
        ("fondo-bajo", (0.4, 4.2, -2.6), 260, (5.0, 2.4), FRIO),
        ("caja", (-4.0, -3.0, 3.4), 200, 3.2, NEUTRO),
        ("vientre", (0.9, -3.4, -3.3), 130, (5.5, 0.7), NEUTRO),
    ],
    # V2 para los híbridos: bordes a un tercio (el cristal de las alas los deja pasar), resto como la laca
    "hibrido": [
        ("borde-izq", (-4.2, 3.6, 1.2), 900, (3.0, 5.0), FRIO),
        ("borde-der", (3.8, 3.8, 2.4), 700, (3.0, 5.0), FRIO),
        ("borde-alto", (0.0, 3.0, 4.5), 450, (5.0, 2.0), FRIO),
        ("principal", (-5.0, -1.6, 1.8), 320, 3.6, NEUTRO),
        ("vientre", (0.9, -3.4, -3.3), 130, (5.5, 0.7), NEUTRO),
        ("bajo-atras", (0.6, 3.4, -3.4), 400, (4.5, 1.6), FRIO),
    ],
}
LUZ_DE = {"laca-v1": "v1", "laca": "laca", "laca-fondo-metal": "laca", "laca-borde": "laca", "laca-sin-metal": "laca",
          "cristal": "cristal", "hibrido-alas": "hibrido", "hibrido-nucleo": "hibrido"}


def iluminar(esquema, mundo=0.004, solo=None, tam=1.0, color=None):
    """solo: nombres de las luces que se encienden. tam: factor de tamaño de los paneles
    (misma potencia). color: {nombre: color} para sustituir el de alguna luz."""
    for o in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    c.mundo_tenue(mundo)
    for nombre, pos, pot, t, col in LUCES[esquema]:
        if solo is not None and nombre not in solo:
            continue
        t = tuple(x * tam for x in t) if isinstance(t, tuple) else t * tam
        c._area(nombre, Vector(pos), pot, t, (color or {}).get(nombre, col), mira=(0, 0, 0))


def ajustar(mats, clave, entrada, valor):
    """Cambia una entrada del Principled de un material ya creado por vestir()."""
    p = next(nd for nd in mats[clave].node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    c._pon(p, entrada, valor)


# ---------------------------------------------------------------- cámara

def camara_heroe(formato):
    return mc.camara_heroe(formato)


def _direccion(guinada=20.0):
    a = math.radians(guinada)
    return Vector((math.sin(a), -math.cos(a), 0.06))


def camara_escala(formato, objetivo_pct, P):
    """Sujeto centrado ocupando objetivo_pct del encuadre (superficie). Devuelve (distancia, % medido, recorta)."""
    res, lente = ((640, 360), 56) if formato == "16x9" else ((360, 640), 47)
    hacia = _direccion()
    d = 9.0
    for _ in range(5):
        c.camara(lente=lente, pos=tuple(hacia * d), mira=(0, 0, 0), res=res)
        a = identificadores(P)[..., 3] > 0.5
        cov = float(a.mean() * 100)
        if abs(cov - objetivo_pct) / objetivo_pct < 0.02:
            break
        d *= math.sqrt(cov / objetivo_pct)
    recorta = bool(a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any())
    return d, cov, recorta


# ---------------------------------------------------------------- zonas

ID = {"cuerpo": 0.2, "alas": 0.4, "cola": 0.6, "ventosas": 0.8}
Z_MIN, Z_MAX = -0.5, 0.2      # altura de la malla que se codifica en el canal verde
Z_TENTACULO = -0.15           # por debajo, el cuerpo se cuenta como tentáculo (aproximación por altura)
Z_VIENTRE = -0.02             # entre ambos, vientre; por encima, cabeza y lomo


def identificadores(P):
    """Render de identificadores: R = grupo de pieza, G = altura en la malla, alfa = cobertura."""
    sc = bpy.context.scene
    antes = (sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform, sc.cycles.filter_width)
    mats = {}
    ocultos = {}
    for grupo, objs in P.items():
        for o in objs:
            mats[o.name] = list(o.data.materials)
            if grupo == "nucleo":
                ocultos[o.name] = o.hide_render
                o.hide_render = True
                continue
            m = bpy.data.materials.new("id")
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = Z_MIN * ESCALA
            mr.inputs["From Max"].default_value = Z_MAX * ESCALA
            comb = nt.nodes.new("ShaderNodeCombineXYZ")
            comb.inputs["X"].default_value = ID[grupo]
            em = nt.nodes.new("ShaderNodeEmission")
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(geo.outputs["Position"], sep.inputs[0])
            nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], comb.inputs["Y"])
            nt.links.new(comb.outputs[0], em.inputs["Color"])
            nt.links.new(em.outputs[0], out.inputs["Surface"])
            o.data.materials.clear()
            o.data.materials.append(m)
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Raw"
    sc.cycles.filter_width = 0.01
    ruta = f"{TMP}/id.png"
    sc.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    a = c.leer(ruta)
    sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform, sc.cycles.filter_width = antes
    for grupo, objs in P.items():
        for o in objs:
            usados = list(o.data.materials)
            o.data.materials.clear()
            for m in mats[o.name]:
                o.data.materials.append(m)
            if grupo == "nucleo":
                o.hide_render = ocultos[o.name]
            else:
                for m in usados:
                    if m.users == 0:
                        bpy.data.materials.remove(m)
    return a


def zonas(P):
    """Máscaras booleanas por zona del encuadre actual. El tentáculo se separa del cuerpo por altura."""
    a = identificadores(P)
    obj = a[..., 3] > 0.5
    r = a[..., 0]
    z = a[..., 1] * (Z_MAX - Z_MIN) + Z_MIN

    def es(g):
        return obj & (np.abs(r - ID[g]) < 0.08)

    cuerpo = es("cuerpo")
    return {
        "alas": es("alas"),
        "cola": es("cola"),
        "cabeza_y_lomo": cuerpo & (z >= Z_VIENTRE),
        "vientre": cuerpo & (z < Z_VIENTRE) & (z >= Z_TENTACULO),
        "tentaculo": es("ventosas") | (cuerpo & (z < Z_TENTACULO)),
    }


COLOR_ZONA = {"alas": (0.9, 0.8, 0.3), "cola": (0.4, 0.8, 0.5), "cabeza_y_lomo": (0.5, 0.6, 0.95),
              "vientre": (0.9, 0.5, 0.4), "tentaculo": (0.85, 0.4, 0.85)}


def mapa_zonas(z, forma):
    img = np.zeros(forma + (3,), dtype=np.float32) + np.array(c.hex_srgb(c.PIZARRA_HUNDIDA), dtype=np.float32)
    for k, m in z.items():
        img[m] = COLOR_ZONA[k]
    return img


# ---------------------------------------------------------------- medidas

L_FONDO = float(c.luma(np.array(c.hex_srgb(c.PIZARRA_HUNDIDA), dtype=np.float32)))
UMBRAL_FUNDIDO = 0.03


def medir(rgba, z=None):
    """Contraste figura/fondo sobre valores de pantalla. Indicadores de contraste, no de legibilidad."""
    comp = c.sobre_fondo(rgba)
    L = c.luma(comp)
    obj = rgba[..., 3] > 0.5
    pct, dl, sd = c.contraste_de_borde(rgba)
    d = np.abs(L[obj] - L_FONDO)
    m = {
        "objeto_pct_del_encuadre": round(float(obj.mean() * 100), 2),
        "objeto_fundido_pct": round(float((d < UMBRAL_FUNDIDO).mean() * 100), 1),
        "delta_L_medio_objeto": round(float(d.mean()), 3),
        "L_media_objeto": round(float(L[obj].mean()), 3),
        "L_fondo": round(L_FONDO, 3),
        "desviacion_L_interior": round(sd, 3),
        "contraste_borde_pct": round(pct, 1),
        "delta_L_borde": round(dl, 3),
        "lima_pct": round(c.porcentaje_lima(comp), 3),
        "croma_media_objeto": round(float(croma(comp)[obj].mean()), 3),
        "croma_p95_objeto": round(float(np.percentile(croma(comp)[obj], 95)), 3),
        "pixeles_quemados_pct": round(float((L[obj] > 0.95).mean() * 100), 2),
    }
    if z is not None:
        m["zonas"] = {}
        for k, mk in z.items():
            mk = mk & obj
            n = int(mk.sum())
            if n == 0:
                m["zonas"][k] = {"pixeles": 0}
                continue
            dz = np.abs(L[mk] - L_FONDO)
            m["zonas"][k] = {"pixeles": n,
                             "fundido_pct": round(float((dz < UMBRAL_FUNDIDO).mean() * 100), 1),
                             "delta_L_medio": round(float(dz.mean()), 3),
                             "L_media": round(float(L[mk].mean()), 3)}
    return m


UMBRAL_BRILLO = 0.60


def brillos(rgba):
    """Brillos del objeto (luma > UMBRAL_BRILLO): % del objeto y número de manchas separadas
    (componentes conexas, vecindad de 4). Muchas manchas pequeñas = reflejo roto."""
    L = c.luma(c.sobre_fondo(rgba))
    obj = rgba[..., 3] > 0.5
    m = obj & (L > UMBRAL_BRILLO)
    visto = np.zeros_like(m)
    h, w = m.shape
    manchas, pequenas = 0, 0
    for y0, x0 in zip(*np.nonzero(m)):
        if visto[y0, x0]:
            continue
        pila, tam = [(y0, x0)], 0
        visto[y0, x0] = True
        while pila:
            y, x = pila.pop()
            tam += 1
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not visto[yy, xx]:
                    visto[yy, xx] = True
                    pila.append((yy, xx))
        manchas += 1
        pequenas += tam < 6
    return {"brillo_pct_del_objeto": round(float(m.sum() / max(1, obj.sum()) * 100), 1),
            "manchas_de_brillo": manchas, "manchas_menores_de_6_px": int(pequenas),
            "umbral_luma": UMBRAL_BRILLO}


def croma(rgb):
    """Croma = máximo − mínimo de los tres canales (0..1), valores de pantalla.

    Se usa en lugar de la saturación HSV porque esta vale 1 en cualquier azul casi negro.
    """
    return rgb[..., :3].max(axis=-1) - rgb[..., :3].min(axis=-1)


def reducir(img, f):
    """Reduce por un factor entero promediando f×f."""
    h, w = img.shape[0] // f * f, img.shape[1] // f * f
    return img[:h, :w].reshape(h // f, f, w // f, f, -1).mean(axis=(1, 3))


def n(x, dec=1):
    return f"{x:.{dec}f}".replace(".", ",")


def render(ruta, muestras=32):
    return c.leer(c.render(ruta, muestras))


# ---------------------------------------------------------------- GLB

def leer_glb(ruta):
    with open(ruta, "rb") as f:
        magia, _version, _total = struct.unpack("<4sII", f.read(12))
        largo, tipo = struct.unpack("<I4s", f.read(8))
        assert magia == b"glTF" and tipo == b"JSON", (magia, tipo)
        return json.loads(f.read(largo))


def resumen_glb(ruta):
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
        "material_por_malla": {m.get("name"): doc["materials"][m["primitives"][0]["material"]]["name"]
                               for m in doc.get("meshes", []) if "material" in m["primitives"][0]},
        "texturas": len(doc.get("textures", [])),
        "imagenes": len(doc.get("images", [])),
        "materiales": doc.get("materials", []),
    }
