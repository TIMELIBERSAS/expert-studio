"""ES-0018 · apariencia sobre la malla real · módulo común.

Reutiliza por importación el módulo de ES-0016 (comun.py: materiales, luces, render, hojas,
indicadores). Aquí solo: carga de la malla recibida, las tres propuestas y utilidades de lámina.
Rutas bajo /work. La malla se lee de /work/malla/ y no se modifica.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import comun as c

ESCALA = 3.2  # la malla mide ~0,9; los esquemas de luz de ES-0016 están hechos para ~3 unidades
AZUL_VIVO_ACENTO = c.AZUL_VIVO

# (clave, rótulo, familia de material, esquema de luz)
PROPUESTAS = [
    ("laca", "Laca azul tinta · contraluz y principal baja", "laca", "borde-y-clave"),
    ("iridiscente", "Iridiscente contenido · entorno y borde", "iridiscente", "entorno-y-borde"),
    ("tallado", "Tallado: una materia oscura pulida · contraluz y principal baja", "tallado", "borde-y-clave"),
]


def cargar(nombre="colibri_B_heroe"):
    """Importa el GLB, lo cuelga de un vacío escalado y devuelve (raíz, principales, ventosas)."""
    bpy.ops.import_scene.gltf(filepath=f"/work/malla/{nombre}.glb")
    mallas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    raiz = bpy.data.objects.new("raiz", None)
    bpy.context.scene.collection.objects.link(raiz)
    for o in mallas:
        o.parent = raiz
    raiz.scale = (ESCALA, ESCALA, ESCALA)
    ventosas = [o for o in mallas if "ventosas" in o.name]
    principales = [o for o in mallas if o not in ventosas]
    return raiz, principales, ventosas


def _tallado(color, nombre):
    """Una sola materia oscura y pulida (dieléctrico, sin capa, sin metal)."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in {"Base Color": color, "Roughness": 0.14, "IOR": 1.60, "Specular IOR Level": 0.6}.items():
        c._pon(p, k, v)
    return m


TALLADO_BASE = (0.010, 0.013, 0.028, 1.0)  # casi negro, apenas azulado (lineal)


def vestir(principales, ventosas, clave, acento):
    """acento: 'lima', 'azul' (azul vivo de marca) o 'ninguno' (ventosas de la misma materia)."""
    if clave == "tallado":
        m1 = _tallado(TALLADO_BASE, "tallado")
        col = {"lima": c.hex_lin(c.LIMA), "azul": c.hex_lin(AZUL_VIVO_ACENTO)}.get(acento)
        m2 = _tallado(col, f"tallado-{acento}") if col else m1
    else:
        base = c.hex_lin(c.AZUL_TINTA) if clave == "laca" else c.hex_lin(c.AZUL_VIVO)
        m1 = c.material(clave, base, clave)
        col = {"lima": c.hex_lin(c.LIMA), "azul": c.hex_lin(AZUL_VIVO_ACENTO)}.get(acento)
        m2 = c.material(clave, col, f"{clave}-{acento}") if col else m1
    for o in principales:
        o.data.materials.clear()
        o.data.materials.append(m1)
    for o in ventosas:
        o.data.materials.clear()
        o.data.materials.append(m2)
    return m1, m2


def camara_heroe(formato, guinada=20.0):
    """Tres cuartos suave (el ave mira a +X). Mismo encuadre para todas las propuestas."""
    a = math.radians(guinada)
    hacia = Vector((math.sin(a), -math.cos(a), 0.06))
    der = Vector((math.cos(a), math.sin(a), 0.0))
    if formato == "16x9":
        res, lente, corr = (640, 360), 56, der * 1.0  # sujeto a la izquierda, mira hacia el vacío
    else:
        res, lente, corr = (360, 640), 47, Vector((0, 0, -0.85))  # sujeto arriba, vacío debajo
    pos = hacia * 9.0 + corr
    return c.camara(lente=lente, pos=tuple(pos), mira=tuple(corr), res=res)


def mitad(img):
    """Reduce a la mitad promediando 2×2 (para láminas)."""
    h, w = img.shape[0] // 2 * 2, img.shape[1] // 2 * 2
    return img[:h, :w].reshape(h // 2, 2, w // 2, 2, -1).mean(axis=(1, 3))


def medir(rgba):
    comp = c.sobre_fondo(rgba)
    pct, dl, sd = c.contraste_de_borde(rgba)
    obj = rgba[..., 3] > 0.5
    Lf = float(c.luma(np.array(c.hex_srgb(c.PIZARRA_HUNDIDA), dtype=np.float32)))
    return {
        # parte del objeto cuya luma dista menos de 0,03 de la del fondo: ahí no se distingue de él
        "objeto_fundido_pct": round(float((np.abs(c.luma(comp)[obj] - Lf) < 0.03).mean() * 100), 1),
        "lima_pct": round(c.porcentaje_lima(comp), 3),
        "encuadre_vacio_pct": round(float((rgba[..., 3] < 0.5).mean() * 100), 1),
        "contraste_borde_pct": round(pct, 1),
        "delta_L_borde": round(dl, 3),
        "desviacion_L_interior": round(sd, 3),
        "L_media_objeto": round(float(c.luma(comp)[rgba[..., 3] > 0.5].mean()), 3),
    }


def n(x, dec=1):
    return f"{x:.{dec}f}".replace(".", ",")
